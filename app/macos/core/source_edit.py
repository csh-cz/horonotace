"""Apply a form transaction to UTF-8 YAML without serializing unrelated fields."""
import json

import yaml

from yaml_merge import MERGE, load_document


def unchanged(a, b, field=None):
    # YAML booleans and numbers can compare equal in Python.
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        # The dial legend reads free inscriptions in the order of the pairs.
        if field in ("texty", "texts") and list(a) != list(b):
            return False
        return a.keys() == b.keys() and all(unchanged(a[k], b[k], k) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(unchanged(x, y) for x, y in zip(a, b))
    return a == b


def inline(value):
    if isinstance(value, (dict, list)):
        encoded = yaml.safe_dump(value, allow_unicode=True, sort_keys=False,
                                 default_flow_style=True, width=10**8).strip()
        if "\n" in encoded:
            # JSON quoting keeps multiline strings inside a single YAML line.
            return json.dumps(value, ensure_ascii=False, allow_nan=False)
        return encoded
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def end(node):
    """Last content byte position in decoded text, before trailing comments."""
    if isinstance(node, yaml.ScalarNode) or node.flow_style or not node.value:
        return node.end_mark.index
    leaf = node.value[-1]
    return end(leaf[1] if isinstance(node, yaml.MappingNode) else leaf)


class Transaction:
    def __init__(self, source):
        self.text = source
        self.nl = "\r\n" if "\r\n" in source else "\n"
        self.changes = []
        self.comments = set()
        self.pending_order = False

    def scan(self):
        # A hash in scalar data is not a comment. A block scalar's first
        # line, however, may carry a comment after the | or > indicator.
        cursor = 0
        for token in yaml.scan(self.text):
            if isinstance(token, (yaml.tokens.AnchorToken, yaml.tokens.AliasToken, yaml.tokens.TagToken)):
                raise ValueError("Edit anchors, aliases and explicit tags in YAML")
            if isinstance(token, yaml.tokens.ScalarToken):
                start = token.start_mark.index
                if token.style in ("|", ">"):
                    start = self.after_line(start)
                self.comments.update(i for i in range(cursor, start) if self.text[i] == "#")
                cursor = token.end_mark.index
        self.comments.update(i for i in range(cursor, len(self.text)) if self.text[i] == "#")

    def has_comment(self, start, stop):
        return any(start <= i < stop for i in self.comments)

    def with_leading_comments(self, start, indent):
        # Only attach a contiguous run of comments at the item's own indent.
        while start > 0:
            previous = self.text.rfind("\n", 0, start - 1) + 1
            line = self.text[previous:start]
            padding = len(line) - len(line.lstrip(" "))
            if previous + padding not in self.comments:
                break
            if padding != indent:
                raise ValueError("Move this ambiguously indented comment in YAML")
            start = previous
        return start

    def after_line(self, index):
        newline = self.text.find("\n", index)
        return newline + 1 if newline >= 0 else len(self.text)

    def append_lines(self, node, lines):
        stop = end(node)
        pos = stop if self.text[:stop].endswith("\n") else self.after_line(stop)
        before = "" if self.text[:pos].endswith("\n") else self.nl
        after = self.nl if not before else ""
        self.changes.append((pos, pos, before + self.nl.join(lines) + after))

    def append(self, node, entries, *, expand_list=False):
        if not entries:
            return
        mapping = isinstance(node, yaml.MappingNode)
        if node.flow_style:
            pos = end(node) - 1
            if expand_list and not node.value:
                # Keep any list-level note on the header when expanding [].
                offset = node.start_mark.index
                start = self.text.rfind("\n", 0, offset) + 1
                header = self.text[start:offset]
                suffix = self.text[pos + 1:self.after_line(pos)].rstrip("\r\n")
                if (header.strip().rstrip(":").isidentifier() and header.endswith(": ")
                        and self.text[offset:pos] == "[" and (not suffix.strip() or suffix.lstrip().startswith("#"))):
                    indent = " " * (len(header) - len(header.lstrip()) + 2)
                    lines = "".join(self.nl + indent + "- " + value for value in entries)
                    self.changes.append((offset - 1, pos + 1 + len(suffix), suffix + lines))
                    return
            comma = ", " if node.value and not self.text[:pos].rstrip().endswith(",") else ""
            self.changes.append((pos, pos, comma + ", ".join(entries)))
        else:
            prefix = " " * node.start_mark.column + ("" if mapping else "- ")
            self.append_lines(node, [prefix + value for value in entries])

    def span(self, node, index):
        item = node.value[index]
        first, last = item if isinstance(node, yaml.MappingNode) else (item, item)
        start = first.start_mark.index
        stop = end(last)
        if node.flow_style:
            return start, stop
        start = self.text.rfind("\n", 0, start) + 1
        prefix = self.text[start:first.start_mark.index].strip(" \t\ufeff")
        if prefix != ("" if isinstance(node, yaml.MappingNode) else "-"):
            raise ValueError("This indentation needs a source edit")
        start = self.with_leading_comments(start, node.start_mark.column)
        return start, stop if self.text[:stop].endswith("\n") else self.after_line(stop)

    def replace_entries(self, node, index, last, entries=(), *, preserve_eof=False):
        """Replace an inclusive range, taking just one separator on deletion."""
        start, stop = self.span(node, index)
        if last != index:
            stop = self.span(node, last)[1]
        check_start, check_stop = start, stop
        replacement = ""
        if node.flow_style:
            # The separators on either side can carry a note about this
            # entry, including a trailing comment before the closing brace.
            check_start = self.span(node, index - 1)[1] if index else node.start_mark.index + 1
            check_stop = self.span(node, last + 1)[0] if last + 1 < len(node.value) else end(node) - 1
            if entries:
                replacement = ", ".join(entries)
            elif last < len(node.value) - 1:
                stop = check_stop
            elif index:
                start = check_start
            else:
                start, stop = check_start, check_stop
        elif entries or (index == 0 and last == len(node.value) - 1):
            if not entries:
                entries = ["{}" if isinstance(node, yaml.MappingNode) else "[]"]
            prefix = " " * node.start_mark.column
            replacement = self.nl.join(prefix + entry for entry in entries)
            if self.text[:stop].endswith("\n"):
                replacement += self.nl
        elif preserve_eof and stop == len(self.text) and not self.text.endswith("\n"):
            # At an unterminated EOF, remove the separator before the deleted tail.
            start -= 2 if self.text[:start].endswith("\r\n") else 1
        if self.has_comment(check_start, check_stop):
            raise ValueError("Move the comments in this entry to YAML before deleting it")
        self.changes.append((start, stop, replacement))

    def reorder(self, node, order, first=0):
        """Move entire entries, including their notes, within a contiguous range."""
        spans = [self.span(node, first + i) for i in range(len(order))]
        for (_, stop), (start, _) in zip(spans, spans[1:]):
            if self.has_comment(stop, start):
                raise ValueError("Move the intervening comments in YAML")
        for (start, stop), index in zip(spans, order):
            a, b = spans[index]
            if (start, stop) == (a, b):
                continue
            value = self.text[a:b]
            if not node.flow_style:
                value = value.removesuffix("\n").removesuffix("\r")
                if self.text[:stop].endswith("\n"):
                    value += self.nl
            self.changes.append((start, stop, value))

    def reorder_labels(self, node, old, new):
        """Recognize reordering in a comma-separated list of identifiers."""
        if old == new[:len(old)] or not all(isinstance(v, str) for v in old + new):
            return False
        indices = {value: i for i, value in enumerate(old)}
        if len(indices) == len(old) == len(new) and indices.keys() == set(new):
            if node.flow_style and self.has_comment(node.start_mark.index, end(node)):
                raise ValueError("Edit this commented list in YAML")
            self.reorder(node, [indices[v] for v in new])
            return True

        # A reference rename keeps its position and its comments. Mixed edits
        # and repeated names cannot reliably identify the owner of each note.
        changes = {(a, b) for a, b in zip(old, new) if a != b}
        if len(old) == len(new) and len(changes) == 1:
            before, after = changes.pop()
            if before not in new and after not in old:
                return False
        start = node.start_mark.index if node.flow_style else self.span(node, 0)[0]
        if self.has_comment(start, node.end_mark.index):
            raise ValueError("Edit this commented list in YAML")
        return False

    def shorten_labels(self, node, old, new, path):
        """Shorten a block list of IDs without transferring notes to another ID."""
        keep = set(new)
        if [value for value in old if value in keep] == new:
            # Pure deletions: leave every surviving line and its notes untouched.
            removed = [i for i, value in enumerate(old) if value not in keep]
        else:
            # Replacements, reordering and partial removal of duplicates can
            # make the owner of a note ambiguous. Only edit plain lists here.
            if self.has_comment(self.span(node, 0)[0], node.end_mark.index):
                raise ValueError("Edit this commented list in YAML")
            for i, value in enumerate(new):
                self.visit(node.value[i], old[i], value, (*path, i), None)
            removed = list(range(len(new), len(old)))

        # Delete adjacent lines together, including the last line's separator.
        while removed:
            first = last = removed.pop()
            while removed and removed[-1] == first - 1:
                first = removed.pop()
            self.replace_entries(node, first, last, preserve_eof=True)

    def visit(self, node, old, new, path, operation, *, in_flow=False):
        field = path[-1] if path else None
        # Equal records can have distinct source comments. Follow an explicit
        # move down to its sequence even when the resolved model is unchanged.
        on_target_path = operation and path == operation[0][:len(path)]
        if not on_target_path and unchanged(old, new, field):
            return
        if isinstance(node, yaml.MappingNode) and isinstance(new, dict):
            if field in ("texty", "texts") and list(old) != list(new):
                if unchanged(old, new):
                    # Move complete pairs, including quotes and attached comments.
                    if any(k.tag == MERGE for k, _ in node.value) or (
                            node.flow_style and self.has_comment(node.start_mark.index, end(node))):
                        raise ValueError("Reorder these inscriptions in YAML")
                    indices = {k.value: i for i, (k, _) in enumerate(node.value)}
                    self.reorder(node, [indices[k] for k in new])
                    return
                # Value edits, removals and appends must finish before moving
                # their spans. A second pass is only needed for a different order.
                self.pending_order = True
            removed = []
            for i, (key, child) in enumerate(node.value):
                # Merges disappear in the resolved model. Never interpret that
                # as a deletion. A quoted "<<" is an ordinary string key.
                if key.tag == MERGE:
                    continue
                name = key.value
                if name not in new:
                    # Adjacent deletions share separators. Remove each run as
                    # one span so its last comma is never consumed twice.
                    if removed and removed[-1][1] == i - 1:
                        removed[-1] = (removed[-1][0], i)
                    else:
                        removed.append((i, i))
                else:
                    self.visit(child, old[name], new[name], (*path, name), operation, in_flow=node.flow_style)
            added = [f"{inline(k) if field == 'texty' or not k.isidentifier() else k}: {inline(v)}"
                     for k, v in new.items() if k not in old]
            for first, last in removed:
                if last == len(node.value) - 1:
                    # Reuse the tail, including its separators and EOF convention.
                    self.replace_entries(node, first, last, added)
                    added = []
                else:
                    self.replace_entries(node, first, last)
            self.append(node, added)
        elif isinstance(node, yaml.SequenceNode) and isinstance(new, list):
            if operation and path == operation[0]:
                _, index, offset = operation
                if node.flow_style and self.has_comment(node.start_mark.index, end(node)):
                    raise ValueError("Edit this commented list in YAML")
                if offset == 0:
                    self.replace_entries(node, index, index)
                else:
                    order = list(range(abs(offset) + 1))
                    order[0], order[-1] = order[-1], order[0]
                    self.reorder(node, order, first=min(index, index + offset))
            elif len(new) >= len(old):
                if path[-1] in ("nese", "funkce", "carries", "functions") and self.reorder_labels(node, old, new):
                    return
                for i, child in enumerate(node.value):
                    self.visit(child, old[i], new[i], (*path, i), operation, in_flow=node.flow_style)
                self.append(node, [inline(v) for v in new[len(old):]], expand_list=not in_flow)
            elif (field in ("nese", "funkce", "carries", "functions") and not node.flow_style
                  and all(isinstance(value, str) for value in old + new)):
                self.shorten_labels(node, old, new, path)
            else:
                if "#" in self.text[node.start_mark.index:end(node)] or not node.flow_style:
                    raise ValueError("Edit this list in YAML to keep its formatting")
                self.changes.append((node.start_mark.index, end(node), inline(new)))
        elif isinstance(node, yaml.ScalarNode) and node.style not in ("|", ">"):
            self.changes.append((node.start_mark.index, end(node), inline(new)))
        else:
            raise ValueError("Edit this multiline or structured value in YAML")

    def _patch(self, old, new, operation=None):
        self.scan()
        tree = yaml.compose(self.text, Loader=yaml.SafeLoader)
        self.visit(tree, old, new, (), operation)
        result = self.text
        limit = len(result)
        # Multiple insertions at the end of nested block nodes go inside out.
        for start, stop, value in sorted(self.changes[::-1], key=lambda edit: edit[:2], reverse=True):
            if stop > limit:
                raise ValueError("Overlapping edits; change one field at a time")
            result = result[:start] + value + result[stop:]
            limit = start
        return result

    def apply(self, old, new, operation=None):
        if not operation and unchanged(old, new):
            return self.text
        result = self._patch(old, new, operation)
        actual = load_document(result)
        if self.pending_order and actual == new and not unchanged(actual, new):
            result = Transaction(result)._patch(actual, new)
            actual = load_document(result)
        if not unchanged(actual, new):
            raise ValueError("Unsafe change to document structure; use the YAML tab")
        return result
