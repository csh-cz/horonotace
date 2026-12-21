"""Schema-driven records and atomic form transactions for the document editor."""
import copy
import json
import math
import re
from functools import lru_cache
from pathlib import Path

from model_yaml import ROOT
import api
import notation
from yaml_merge import load_document
from source_edit import Transaction
from terse import SLUG

GROUPS = {"ustroji": "ustroji", "prvky": "prvek", "hridele": "hridel", "vazby": "vazba"}
SINGLES = {"hlavicka": "hlavicka", "stroj/konstrukce": "konstrukce"}
IDS = ("ustroji", "prvky", "hridele")
NESTED = {"prstence": "prstenec", "znacky": "znacka"}
SCHEMA = json.loads((Path(ROOT) / "schema/horonotace.schema.json").read_text(encoding="utf-8"))
DEFS = SCHEMA["$defs"]


def resolve(field):
    return {**DEFS.get(field.get("$ref", "").split("/")[-1], {}), **field}


def dictionary(lang):
    root = Path(ROOT)
    path = (root / "spec" if (root / "spec").is_dir() else root) / "slovnik-typu.md"
    choices = {"typ": ["kolo", "krok", "krokove-kolo", "kotva", "indikace", "cifernik", "vstup", "vystup"],
               "role": [], "druh": []}
    labels = {key: {} for key in choices}
    column = None
    label_column = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## 7."):
            break
        if not line.startswith("|"):
            column = None
            label_column = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        key = cells[0]
        if len(cells) >= 2 and cells[1].startswith("cs"):
            label_column = 1 if lang == "cs" else (2 if "en" in cells[2:3] else None)
        for token in re.findall(r"\x60([^\x60]+)\x60", key):
            if token in choices:
                column = token
                continue
            field, sep, word = token.partition(": ")
            if not sep:
                field, word = column, token
            if field in choices and re.fullmatch("[a-z][a-z0-9-]*", word):
                choices[field].append(word)
                if label_column and label_column < len(cells):
                    label = cells[label_column].strip("* ")
                    if label and label not in ("—", word):
                        labels[field][word] = label
    return choices, labels


def schema_fields(definition, prefix=""):
    for name, raw in definition["properties"].items():
        if name in NESTED:
            continue
        field = resolve(raw)
        if field.get("properties"):
            yield from schema_fields(field, name + "/")
        else:
            yield prefix + name, field, name in definition.get("required", []) and not prefix


@lru_cache(maxsize=1)
def field_specs():
    definitions = {name: DEFS[name] for name in (*GROUPS.values(), *SINGLES.values(), "prstenec")}
    # These open schema extensions are already used by the bundled examples.
    for name, key in (("prvek", "perioda"), ("konstrukce", "prumer")):
        fields = definitions[name]["properties"].copy()
        fields.setdefault(key, {"type": "string"})
        definitions[name] = {**definitions[name], "properties": fields}
    definitions["znacka"] = DEFS["prstenec"]["properties"]["znacky"]["items"]
    definitions["reference"] = {"properties": {"reference": {"type": "string"}}, "required": ["reference"]}
    definitions["hlavicka"] = {**definitions["hlavicka"], "properties": {
        "horonotace": SCHEMA["properties"]["horonotace"], **definitions["hlavicka"]["properties"]}}
    return {kind: {key: (field, required) for key, field, required in schema_fields(d)}
            for kind, d in definitions.items()}


@lru_cache(maxsize=4)
def fields(lang, english=False):
    vocab, labels = dictionary(lang)
    result = {}
    for kind, specs in field_specs().items():
        result[kind] = []
        for key, (spec, required) in specs.items():
            description = spec.get("description", "").rsplit(" — ", 1)
            options = list(spec.get("enum", []))
            if kind == "prvek":
                options += vocab.get(key, [])
            if english and key == "doklad":
                # Evidence is free text. Localize suggestions only, never the saved value.
                options.extend(["drawing", "description", "object", "photograph", "drawing, sheet 3"])
            else:
                options.extend(x for x in spec.get("examples", []) if isinstance(x, str))
            if spec["type"] == "boolean":
                options = ["true", "false"]
            choices = labels.get(key, {}) if kind == "prvek" else {}
            if english and (kind, key) in notation.VALUES:
                words = notation.VALUES[kind, key]
                options = [words[x] for x in options if x in words]
                choices = {words[x]: label for x, label in choices.items() if x in words}
            source_key = notation.english_path(key, kind) if english else key
            result[kind].append(dict(key=key, sourceKey=source_key, required=required or key == "horonotace",
                                     type=spec["type"], options=list(dict.fromkeys(options)),
                                     labels=choices, help=description[-1 if lang == "en" else 0]))
    return result


def inscription_part(value, *, key=False):
    """Keep ordinary labels readable, quote ambiguous parts as JSON strings."""
    text = str(value)
    if (text != text.strip() or text.startswith('"') or "\n" in text or "\r" in text
            or (key and (not text or "=" in text))):
        return json.dumps(text, ensure_ascii=False)
    return text


def parse_inscriptions(text):
    result = {}
    # Allow one final LF or CRLF (strip removes the CR). Other Unicode
    # separators can occur inside labels, so do not use splitlines().
    for line in text.removesuffix("\n").split("\n"):
        line = line.strip()
        if line.startswith('"'):
            key, end = json.JSONDecoder().raw_decode(line)
            tail = line[end:].lstrip()
            sep, value = tail[:1], tail[1:]
        else:
            key, sep, value = line.partition("=")
            key = key.strip()
            if not key:
                raise ValueError("Missing key")
        if sep != "=" or key in result:
            raise ValueError("Expected unique key = value pairs")
        value = value.strip()
        result[key] = json.loads(value) if value.startswith('"') else value
    return result


def display(value):
    if isinstance(value, list):
        return ", ".join(map(str, value))
    if isinstance(value, dict):
        return "\n".join(f"{inscription_part(k, key=True)} = {inscription_part(v)}"
                         for k, v in value.items())
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def parse_value(spec, text):
    kind = spec["type"]
    if kind == "integer":
        return int(text)
    if kind == "number":
        value = float(text)
        if not math.isfinite(value):
            raise ValueError("Expected a finite number")
        return value
    if kind == "boolean":
        if text not in ("true", "false"):
            raise ValueError("Expected true or false")
        return text == "true"
    if kind == "array":
        # Ignore horizontal padding around commas, never a line break in an ID.
        # Stripping it could silently select a different element in the same file.
        item_spec = resolve(spec["items"])
        items = (item.strip(" \t") for item in text.split(","))
        return [parse_value(item_spec, item) for item in items if item]
    if kind == "object":
        return parse_inscriptions(text)
    return text


def rows(model):
    yield "hlavicka", "hlavicka", {**model.get("hlavicka", {}), "horonotace": model.get("horonotace", "")}
    machine = model.get("stroj", {})
    yield "stroj/konstrukce", "konstrukce", machine.get("konstrukce", {})
    for group, kind in GROUPS.items():
        for i, record in enumerate(machine.get(group, [])):
            path = f"stroj/{group}/{i}"
            yield path, kind, record
            if kind == "prvek":
                for j, ring in enumerate(record.get("prstence", [])):
                    child = f"{path}/prstence/{j}"
                    yield child, "prstenec", ring
                    for k, mark in enumerate(ring.get("znacky", [])):
                        yield f"{child}/znacky/{k}", "znacka", mark
    for i, value in enumerate(model.get("reference", [])):
        yield f"reference/{i}", "reference", {"reference": value}


def references(machine):
    """Only local ID references. osa is a grouping label, odkud/kam are external."""
    for group, kind in GROUPS.items():
        for i, row in enumerate(machine.get(group, [])):
            path = f"stroj/{group}/{i}"
            if kind == "prvek":
                yield path, row, "ustroji", ("ustroji",)
                for key in ("stupnice", "ukazatel"):
                    yield path + "/cte", row.get("cte", {}), key, ("prvky",)
                for j, ring in enumerate(row.get("prstence", [])):
                    for key in ("prvek", "nosic"):
                        yield f"{path}/prstence/{j}", ring, key, ("prvky",)
            if kind == "hridel":
                yield path, row, "unasec", ("hridele",)
                for j, _ in enumerate(row.get("nese", [])):
                    yield path + "/nese", row["nese"], j, ("prvky",)
            if kind == "vazba":
                for key in ("z", "do", "pres"):
                    yield path, row, key, ("prvky",) if key == "pres" else IDS


def ref_value(owner, key):
    return owner[key] if isinstance(key, int) else owner.get(key)


def identifiers(machine):
    return [entry["id"] for key in IDS for entry in machine.get(key, []) if entry.get("id")]


def axis_labels(machine):
    return {row["osa"] for row in machine.get("hridele", []) if isinstance(row.get("osa"), str)}


def unique_id(seed, used):
    seed = re.sub("[^a-z0-9]+", "-", seed.lower()).strip("-") or "id"
    result = seed
    number = 1
    while result in used:
        number += 1
        result = f"{seed}-{number}"
    return result


def issues_for(model, lang, schema_issues, english):
    issues = list(schema_issues)
    if not isinstance(model, dict) or not isinstance(model.get("stroj"), dict):
        return issues
    machine = model["stroj"]
    cs = lang == "cs"
    # The schema leaves element types open. Custom types still need to be
    # representable by the same <slug> tokens as the linear notation.
    for i, element in enumerate(machine.get("prvky", [])):
        typ = element.get("typ")
        if isinstance(typ, str) and not re.fullmatch(SLUG, typ):
            message = ("Použijte malá písmena a–z, číslice a pomlčky, například moje-kolo. "
                       "Na začátku musí být písmeno nebo číslice." if cs else
                       "Use lowercase a–z, digits and hyphens, for example my-wheel. "
                       "Start with a letter or digit.")
            issues.append(dict(path=f"stroj/prvky/{i}/typ", message=message))
    names = {key: set() for key in IDS}
    for key in IDS:
        for i, item in enumerate(machine.get(key, [])):
            value = item.get("id")
            if not value:
                continue
            if any(value in group for group in names.values()):
                message = "Duplicitní identifikátor" if cs else "Duplicate identifier"
                issues.append(dict(path=f"stroj/{key}/{i}/id", message=f"{message} · {value}"))
            names[key].add(value)
    for path, owner, key, groups in references(machine):
        value = ref_value(owner, key)
        if value is not None and not any(value in names[group] for group in groups):
            message = "Neznámý odkaz" if cs else "Unknown reference"
            issues.append(dict(path=f"{path}/{key}", message=f"{message} · {value}"))
    if english:
        for issue in issues[len(schema_issues):]:
            issue["path"] = notation.english_path(issue["path"])
    return issues


def inspect(document, lang):
    result = []
    english = notation.is_english(document)
    issues, _ = api.validate(document, lang)
    try:
        model = notation.form_model(document)
        for path, kind, data in rows(model):
            values = {}
            for key in field_specs()[kind]:
                obj = data
                for field in key.split("/"):
                    if not isinstance(obj, dict):
                        raise ValueError("Expected a mapping")
                    obj = obj.get(field, {})
                if obj != {}:
                    values[key] = display(obj)
            source_path = notation.english_path(path) if english else path
            result.append(dict(path=path, sourcePath=source_path, kind=kind, values=values))
        issues = issues_for(model, lang, issues, english)
    except (AttributeError, TypeError, ValueError, KeyError):
        if not issues:
            raise
        result = []
    return dict(records=result, issues=issues, fields=fields(lang, english), english=english,
                calculations=None if issues else api.calculations(document, lang))


def append_linear(model, line, cs, english):
    machine = model["stroj"]
    parsed = api.from_linear(line, "en" if english else "cs")
    if english:
        parsed = notation.form_model(notation.english_model(parsed))
    addition = parsed["stroj"]
    if not addition.get("prvky"):
        raise ValueError("Expected a train with elements")
    construction = addition.get("konstrukce", {}).get("typ")
    if construction:
        existing = machine.setdefault("konstrukce", {}).setdefault("typ", construction)
        if existing != construction:
            raise ValueError(f"Konstrukce {construction} se liší od zadané konstrukce {existing}." if cs else
                             f"Construction {construction} conflicts with the existing {existing}.")
    required = parsed["horonotace"]
    current = model.get("horonotace")
    if current is not None and (not isinstance(current, str) or not re.fullmatch(r"\d+\.\d+", current)):
        raise ValueError("Opravte verzi notace v hlavičce." if cs else "Correct the notation version in the header.")
    if current is None or tuple(map(int, current.split("."))) < tuple(map(int, required.split("."))):
        if current is not None and any(machine.get(group) for group in GROUPS):
            raise ValueError(f"V hlavičce nejprve nastavte verzi notace alespoň na {required}." if cs else
                             f"First set the notation version in the header to at least {required}.")
        model["horonotace"] = required

    # Renderers group arbors by their axis label, falling back to the arbor ID.
    # Reserve both namespaces, then map each incoming label once per insertion.
    used = set(identifiers(machine)) | axis_labels(machine)
    renamed = {}
    for key in IDS:
        for row in addition.get(key, []):
            old = row["id"]
            renamed[old] = row["id"] = unique_id(old, used)
            used.add(row["id"])
    axes = {}
    for arbor in addition.get("hridele", []):
        axis = arbor.get("osa")
        if axis:
            if axis not in axes:
                axes[axis] = unique_id(axis, used)
                used.add(axes[axis])
            arbor["osa"] = axes[axis]
    for _, owner, key, _ in references(addition):
        value = ref_value(owner, key)
        if value in renamed:
            owner[key] = renamed[value]
    for key in GROUPS:
        if addition.get(key):
            machine.setdefault(key, []).extend(addition[key])


def target(model, path):
    parts = tuple(int(k) if k.isdecimal() else k for k in path.split("/"))
    if path == "reference" or path.startswith("reference/"):
        kind = "reference"
    elif len(parts) >= 2 and parts[0] == "stroj" and parts[1] in GROUPS:
        kind = GROUPS[parts[1]]
    else:
        raise ValueError("Invalid record path")
    container = model
    for key in parts[:-1]:
        container = container[key]
    if isinstance(parts[-1], int):
        key = parts[-2]
        group, index = container, parts[-1]
    else:
        key = parts[-1]
        group, index = container.setdefault(key, []), None
    if key in NESTED:
        kind = NESTED[key]
    if not isinstance(group, list):
        raise ValueError("Expected a list")
    return kind, group, index, parts


def edit(source, document, change, lang):
    english = notation.is_english(document)
    model = notation.form_model(document)
    new = copy.deepcopy(model)
    machine = new.setdefault("stroj", {})
    action = change["action"]
    path = change.get("path", "")
    values = change.get("values", {})
    operation = None
    cs = lang == "cs"
    if action == "linear":
        append_linear(new, change["line"], cs, english)
    else:
        if path in SINGLES:
            kind = SINGLES[path]
            row = (new if kind == "hlavicka" else machine).setdefault(kind, {})
            index = None
        else:
            kind, group, index, parts = target(new, path)
            row = {} if index is None or kind == "reference" else group[index]
        old_id = row.get("id")
        if action in ("remove", "up", "down"):
            if index is None:
                raise ValueError("Select an existing record")
            offset = {"remove": 0, "up": -1, "down": 1}[action]
            # A filtered assembly can skip records belonging to another assembly.
            neighbor = change.get("neighbor")
            if neighbor is not None:
                parent, _, position = neighbor.rpartition("/")
                if parent != path.rsplit("/", 1)[0] or not position.isdecimal():
                    raise ValueError("Expected a neighbor in the same list")
                distance = int(position) - index
                if distance * offset <= 0:
                    raise ValueError("Wrong move direction")
                offset = distance
            if not 0 <= index + offset < len(group):
                raise ValueError("Cannot move beyond list")
            if offset:
                group[index], group[index + offset] = group[index + offset], group[index]
            else:
                if old_id and any(ref_value(o, k) == old_id for _, o, k, _ in references(machine)):
                    raise ValueError(("Položku stále používají odkazy" if cs else "Still referenced") + f" · {old_id}")
                group.pop(index)
                # The ring list is optional but must be nonempty when present.
                if kind == "prstenec" and not group:
                    del machine["prvky"][parts[2]]["prstence"]
            operation = (parts[:-1], index, offset)
        elif action == "save":
            problems = []
            for key, text in values.items():
                spec, _ = field_specs()[kind][key]
                if key == "horonotace":
                    new[key] = text
                    continue
                parent = row
                field_path = notation.english_path(key, kind) if english else key
                if "/" in key:
                    nested, key = key.split("/")
                    parent = row.setdefault(nested, {})
                if spec["type"] == "object" and isinstance(parent.get(key), dict):
                    if any(not isinstance(k, str) for k in parent[key]):
                        message = ("Upravte netextové klíče v záložce YAML." if cs else
                                   "Edit non-string keys in the YAML tab.")
                        problems.append(dict(path=field_path, message=message))
                        continue
                if text == "":
                    parent.pop(key, None)
                    continue
                try:
                    parent[key] = parse_value(spec, text)
                except (TypeError, ValueError):
                    message = "Zkontrolujte formát hodnoty" if cs else "Check the value format"
                    problems.append(dict(path=field_path, message=message))
            if problems:
                return dict(issues=problems)
            for key in list(row):
                if row[key] == {} and any(x.startswith(key + "/") for x in values):
                    del row[key]
            if kind in ("prvek", "hridel", "ustroji"):
                original = model.get("stroj", {})
                used = identifiers(original)
                axes = axis_labels(original) if kind == "hridel" else set()
                if not row.get("id"):
                    seed = "-".join(x for x in [row.get("role"), row.get("typ", "h")] if x)
                    row["id"] = unique_id(seed, set(used) | axes)
                if old_id != row["id"]:
                    if row["id"] in used:
                        return dict(issues=[dict(path="id", message="Duplicitní ID" if cs else "Duplicate ID")])
                    # The renderer uses the arbor ID as its implicit axis. Keep
                    # existing peers together without rewriting their labels.
                    if kind == "hridel" and not row.get("osa"):
                        if old_id in axes and "osa" not in values:
                            row["osa"] = old_id
                        elif row["id"] in axes:
                            axis = row["id"]
                            message = (f"ID {axis} by spojilo hřídele. Zvolte jiné ID nebo vyplňte pole Osa." if cs else
                                       f"ID {axis} would group arbors. Choose a different ID or specify the axis.")
                            return dict(issues=[dict(path="id", message=message)])
                    # A duplicate in the source is ambiguous. Keep its references
                    # pointing at the remaining record when repairing one ID.
                    if old_id and used.count(old_id) == 1:
                        for _, owner, key, _ in references(machine):
                            if ref_value(owner, key) == old_id:
                                owner[key] = row["id"]
            if path not in SINGLES:
                value = row
                if kind == "reference":
                    value = values.get("reference", group[index] if index is not None else "")
                if kind == "reference" and not value.strip():
                    return dict(issues=[dict(path="reference", message="Doplňte zdroj" if cs else "Enter a source")])
                if index is None:
                    path += f"/{len(group)}"
                    group.append(value)
                else:
                    group[index] = value
        else:
            raise ValueError("Unknown edit action")
    updated = notation.form_document(new, english)
    remaining = issues_for(new, lang, api.validate(updated, lang)[0], english)
    if action == "save":
        source_path = notation.english_path(path) if english else path
        local = [dict(path=i["path"].removeprefix(source_path + "/"), message=i["message"])
                 for i in remaining if i["path"] == source_path or i["path"].startswith(source_path + "/") or
                 (i["path"] == "horonotace" and "horonotace" in values)]
        if local:
            return dict(issues=local)
    if action == "linear" and remaining:
        return dict(issues=remaining)
    if operation and english:
        parts, index, offset = operation
        translated = notation.english_path("/".join(map(str, parts)))
        operation = (tuple(int(k) if k.isdecimal() else k for k in translated.split("/")), index, offset)
    return dict(text=Transaction(source).apply(document, updated, operation), path=path, issues=[],
                calculations=None if remaining else api.calculations(updated, lang))


def handle_form(req):
    source = req["text"]
    document = load_document(source)
    lang = req.get("lang", "cs")
    if req["op"] == "inspect":
        return inspect(document, lang)
    return edit(source, document, req["change"], lang)
