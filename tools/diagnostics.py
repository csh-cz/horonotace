"""Line-aware validation for the live editor. Never open referenced files."""
import difflib
import json
import re

import yaml

import api
import notation
import periody
from yaml_merge import MERGE, MergeLoader


def source_mark(node, path):
    """Follow a schema path, preferring explicit fields over merged defaults."""
    if not path:
        return node.start_mark
    key, *rest = path
    if isinstance(node, yaml.SequenceNode) and isinstance(key, int):
        return source_mark(node.value[key], rest) or node.value[key].start_mark
    if isinstance(node, yaml.MappingNode):
        inherited = []
        for field, value in node.value:
            if field.tag == MERGE:
                inherited.extend(value.value if isinstance(value, yaml.SequenceNode) else [value])
            elif field.value == key:
                if rest:
                    return source_mark(value, rest) or field.start_mark
                return field.start_mark
        for parent in inherited:
            mark = source_mark(parent, path)
            if mark:
                return mark
    return None


def syntax_issue(error, text, cs):
    mark = getattr(error, "problem_mark", None)
    match = re.search(r" on line (\d+)$", str(error))
    line = int(match[1]) if match else mark.line + 1 if mark else 1
    if line > len(text.splitlines()) and getattr(error, "context_mark", None):
        mark = error.context_mark
        line = mark.line + 1
    message = ("Neplatný YAML. Zkontrolujte odsazení, dvojtečky, uvozovky a závorky." if cs else
               "Invalid YAML. Check indentation, colons, quotes and brackets.")
    if isinstance(error, yaml.scanner.ScannerError) and "expected ':'" in str(error.problem):
        message = "Za názvem pole chybí dvojtečka." if cs else "Missing colon after a field name."
    if str(error).startswith("Duplicate"):
        message = "Duplicitní klíč YAML." if cs else "Duplicate YAML key."
    elif isinstance(error, ValueError):
        message = ("Neplatná hodnota, značka nebo odkaz YAML." if cs else
                   "Invalid YAML value, tag or alias.")
    issue = dict(level="error", line=line, column=mark.column if mark else 0, message=message)
    if isinstance(error, ValueError) and match:
        issue["detail"] = f"ValueError: {error}"
    return issue


class _LinkLoader(MergeLoader):
    """Keep alias locations without changing construction or validation."""

    def __init__(self, stream):
        super().__init__(stream)
        self.alias_spans = {}

    def compose_node(self, parent, index):
        event = self.peek_event()
        if index is not None and isinstance(event, yaml.AliasEvent):
            self.alias_spans[parent, index] = (event.start_mark.index, event.end_mark.index)
        return super().compose_node(parent, index)


def source_ranges(root, english, aliases=None):
    """Map original YAML nodes to IDs without reserializing or matching prose."""
    aliases = aliases or {}

    def fields(node):
        # The first merge source wins. Explicit keys always take precedence.
        result = {}
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if key.tag == MERGE:
                    parents = value.value if isinstance(value, yaml.SequenceNode) else [value]
                    for parent in parents:
                        for name, item in fields(parent).items():
                            result.setdefault(name, item)
                else:
                    result[key.value] = (node, key, value)
        return result

    def span(node):
        # A block ends at the next sibling's indentation, often after comments.
        if isinstance(node, yaml.MappingNode) and not node.flow_style:
            end = max((location(node, k, v)[1] for k, v in node.value), default=node.end_mark.index)
        elif isinstance(node, yaml.SequenceNode) and not node.flow_style:
            end = max((location(node, i, v)[1] for i, v in enumerate(node.value)), default=node.end_mark.index)
        else:
            end = node.end_mark.index
        return node.start_mark.index, end

    def location(parent, key, node):
        return aliases.get((parent, key)) or span(node)

    def value(data, name):
        return data[name][2] if name in data else None

    definitions, references = [], []

    def reference(item):
        if item and isinstance(item[2], yaml.ScalarNode):
            references.append((item[2].value, *location(*item)))

    machine = fields(value(fields(root), "movement" if english else "stroj"))
    for group in ("prvky", "hridele", "ustroji", "vazby"):
        records = value(machine, notation.FIELDS["stroj"][group] if english else group)
        if not isinstance(records, yaml.SequenceNode):
            continue
        for record in records.value:
            data = fields(record)
            ident = value(data, "id")
            if group != "vazby" and isinstance(ident, yaml.ScalarNode):
                definitions.append((ident.value, *span(record)))
            if group == "vazby":
                for key in ("from", "to", "via") if english else ("z", "do", "pres"):
                    reference(data.get(key))
            elif group == "hridele":
                carried = value(data, "carries" if english else "nese")
                if isinstance(carried, yaml.SequenceNode):
                    for i, element in enumerate(carried.value):
                        reference((carried, i, element))
                reference(data.get("carrier" if english else "unasec"))
            elif group == "prvky":
                reference(data.get("assembly" if english else "ustroji"))
                reads = fields(value(data, "reads" if english else "cte"))
                for key in ("scale", "pointer") if english else ("stupnice", "ukazatel"):
                    reference(reads.get(key))
                rings = value(data, "rings" if english else "prstence")
                if isinstance(rings, yaml.SequenceNode):
                    for ring in rings.value:
                        for key in ("element", "carrier") if english else ("prvek", "nosic"):
                            reference(fields(ring).get(key))
    return dict(definitions=definitions, references=references)


def diagnose(text, lang="cs", *, ranges=None):
    cs = lang == "cs"
    loader = None
    try:
        loader = _LinkLoader(text) if ranges is not None else MergeLoader(text)
        root = loader.get_single_node()
        doc = loader.construct_document(root) if root else None
    except (yaml.YAMLError, ValueError, RecursionError) as error:
        return [syntax_issue(error, text, cs)]
    finally:
        if loader:
            loader.dispose()

    issues = []
    english = notation.is_english(doc)
    checker = api.validator(english)

    def report(path, message, level="error"):
        mark = (source_mark(root, path) or root.start_mark) if root else None
        issues.append(dict(level=level, line=mark.line + 1 if mark else 1,
                           column=mark.column if mark else 0, message=message))

    errors = list(checker.iter_errors(doc))
    closed = {tuple(e.absolute_path) for e in errors if e.validator == "additionalProperties"}

    def fields(obj, kind="root", path=()):
        """Open records allow extensions. Keep free dial inscriptions opaque."""
        if isinstance(obj, list):
            for i, item in enumerate(obj):
                fields(item, kind, (*path, i))
        if not isinstance(obj, dict) or kind == "texty":
            return
        names = (notation.CS_FIELDS if english else notation.FIELDS)[kind]
        reverse = (notation.FIELDS if english else notation.CS_FIELDS)[kind]
        for key, value in obj.items():
            here = (*path, key)
            if not isinstance(key, str):
                report(here, "Klíč musí být text." if cs else "Field names must be strings.")
            elif key in names:
                child = notation.CHILDREN.get(kind, {}).get(names[key] if english else key)
                if child:
                    fields(value, child, here)
            elif key in reverse:
                expected = reverse[key]
                report(here, f"Místo „{key}“ použijte „{expected}“." if cs else
                       f"Use “{expected}” instead of “{key}”.")
            elif path in closed or not key.startswith("x-"):
                msg = f"Neznámé pole „{key}“." if cs else f"Unknown field “{key}”."
                close = difflib.get_close_matches(key, names, n=1, cutoff=.65)
                if close:
                    msg += f" Mysleli jste „{close[0]}“?" if cs else f" Did you mean “{close[0]}”?"
                report(here, msg, "error" if path in closed else "warning")

    fields(doc)
    for error in errors:
        path = tuple(error.absolute_path)
        if error.validator == "additionalProperties" or "propertyNames" in error.absolute_schema_path:
            continue  # Reported individually by fields(), with suggestions.
        if error.validator == "required":
            key = next(k for k in error.validator_value if error.message == f"{k!r} is a required property")
            report(path, f"Chybí povinné pole „{key}“." if cs else f"Missing required field “{key}”.")
        elif error.validator == "minItems" and path[-1] in ("prstence", "rings"):
            name = path[-1]
            report(path, f"Do pole „{name}“ doplňte alespoň jeden prstenec." if cs else
                   f"Add at least one ring to the “{name}” list.")
            issues[-1]["emptyDial"] = True
        else:
            label = str(path[-1]) + ": " if path else ""
            report(path, label + api.validation_message(error, lang, checker.schema))
    if any(i["level"] == "error" for i in issues):
        return issues

    model = notation.normalize(doc)
    machine = model["stroj"]
    paths = {id(machine): ("stroj",)}
    ids = {}
    groups = ("ustroji", "prvky", "hridele", "vazby")

    def field_path(record, field):
        path = (*paths.get(id(record), ("stroj",)), field)
        if english:
            path = tuple(int(k) if k.isdecimal() else k for k in
                         notation.english_path("/".join(map(str, path))).split("/"))
        return path

    def at(record, field, message, level="error", index=None):
        path = field_path(record, field)
        report(path if index is None else (*path, index), message, level)

    for group in groups:
        ids[group] = set()
        for i, item in enumerate(machine.get(group, [])):
            paths[id(item)] = ("stroj", group, i)
            if group == "vazby":
                continue
            name = item["id"]
            if any(name in seen for seen in ids.values()):
                at(item, "id", f"Opakované ID „{name}“." if cs else f"Duplicate ID “{name}”.")
            ids[group].add(name)

    parts, arbors, assemblies = ids["prvky"], ids["hridele"], ids["ustroji"]

    def reference(item, field, allowed, index=None):
        if field not in item:
            return
        value = item[field] if index is None else item[field][index]
        if value not in allowed:
            name = field_path(item, field)[-1]
            at(item, field, f"{name}: neznámé ID „{value}“." if cs else
               f"{name}: unknown ID “{value}”.", index=index)

    for item in machine.get("prvky", []):
        reference(item, "ustroji", assemblies)
        if item.get("sablona") == "prstence" and "prstence" not in item:
            at(item, "sablona", "Doplňte alespoň jeden prstenec číselníku." if cs else
               "Add at least one ring to the dial.", "warning")
        if "cte" in item:
            read = item["cte"]
            paths[id(read)] = (*paths[id(item)], "cte")
            for key in ("stupnice", "ukazatel"):
                reference(read, key, parts)
        for i, ring in enumerate(item.get("prstence", [])):
            paths[id(ring)] = (*paths[id(item)], "prstence", i)
            for key in ("prvek", "nosic"):
                reference(ring, key, parts)

    mounted = {}
    for item in machine.get("hridele", []):
        reference(item, "unasec", arbors)
        for i, name in enumerate(item["nese"]):
            reference(item, "nese", parts, i)
            if name in mounted:
                at(item, "nese", f"Prvek „{name}“ už je na hřídeli „{mounted[name]}“." if cs else
                   f"Element “{name}” is already on arbor “{mounted[name]}”.", index=i)
            mounted[name] = item["id"]
        if "perioda" in item and not periody.period(item["perioda"]):
            at(item, "perioda", "Pro výpočet použijte kladnou periodu, např. 1 h nebo 1/2 d." if cs else
               "Use a positive period for calculations, e.g. 1 h or 1/2 d.", "warning")

    endpoints = parts | assemblies
    allowed = {"tok": assemblies, "spousteni": endpoints, "pohon": endpoints, "blokuje": endpoints}
    for item in machine.get("vazby", []):
        for key in ("z", "do"):
            if key not in item:
                name = field_path(item, key)[-1]
                at(item, "typ", f"Ve vazbě chybí „{name}“." if cs else f"Link is missing “{name}”.", "warning")
            reference(item, key, allowed.get(item["typ"], parts))
        reference(item, "pres", parts)

    if not any(i["level"] == "error" for i in issues):
        solver = periody.Solver(model, lang)
        for message, (record, field) in zip(solver.problems, solver.problem_sources):
            at(record, field, message, "warning")
        for group in groups:
            for item in machine.get(group, []):
                if item.get("zuby_nejistota") or item.get("jistota") == "predpoklad":
                    key = "zuby_nejistota" if item.get("zuby_nejistota") else "jistota"
                    at(item, key, "Odhad. Výpočty používají jmenovité hodnoty." if cs else
                       "Estimate. Calculations use nominal values.", "info")
    if ranges is not None and not any(i["level"] == "error" for i in issues):
        ranges.update(source_ranges(root, english, loader.alias_spans))
    return issues


def editor_diagnostics_json(text, lang):
    ranges = {}
    issues = diagnose(text, lang, ranges=ranges)
    return json.dumps(dict(issues=issues, **ranges), ensure_ascii=False)


def diagnostics_json(text, lang):
    return json.dumps(diagnose(text, lang), ensure_ascii=False)
