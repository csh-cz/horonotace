"""Apply a form transaction to UTF-8 YAML without serializing unrelated fields."""
import json

import yaml

from model_yaml import load_model


def unchanged(a, b):
    # YAML booleans and numbers can compare equal in Python.
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(unchanged(a[k], b[k]) for k in a)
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

    def append(self, node, values, *, quote_keys=False):
        if not values:
            return
        mapping = isinstance(node, yaml.MappingNode)
        entries = ([f"{inline(k) if quote_keys or not k.isidentifier() else k}: {inline(v)}" for k, v in values.items()] if mapping
                   else [inline(v) for v in values])
        if node.flow_style:
            pos = end(node) - 1
            if not mapping and not node.value:
                # The empty lists of a new document become readable block lists.
                offset = node.start_mark.index
                start = self.text.rfind("\n", 0, offset) + 1
                header = self.text[start:offset]
                if header.strip().rstrip(":").isidentifier() and header.endswith(": ") and self.text[offset:pos] == "[":
                    indent = " " * (len(header) - len(header.lstrip()) + 2)
                    lines = "".join(self.nl + indent + "- " + value for value in entries)
                    self.changes.append((offset - 1, pos + 1, lines))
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

    def remove(self, node, index):
        start, stop = self.span(node, index)
        if node.flow_style:
            if index < len(node.value) - 1:
                stop = self.span(node, index + 1)[0]
            elif index:
                start = self.span(node, index - 1)[1]
            else:
                start, stop = node.start_mark.index + 1, end(node) - 1
        # Keep comments outside removed values. Refuse ambiguous inline notes.
        if self.has_comment(start, stop):
            raise ValueError("Move the comments in this entry to YAML before deleting it")
        replacement = ""
        if len(node.value) == 1 and not node.flow_style:
            replacement = " " * node.start_mark.column
            replacement += "{}" if isinstance(node, yaml.MappingNode) else "[]"
            if self.text[:stop].endswith("\n"):
                replacement += self.nl
        self.changes.append((start, stop, replacement))

    def visit(self, node, old, new, path, operation):
        if unchanged(old, new):
            return
        if isinstance(node, yaml.MappingNode) and isinstance(new, dict):
            for i, (key, child) in enumerate(node.value):
                name = key.value
                if name not in new:
                    self.remove(node, i)
                else:
                    self.visit(child, old[name], new[name], (*path, name), operation)
            self.append(node, {k: v for k, v in new.items() if k not in old},
                        quote_keys=path[-1:] == ("texty",))
        elif isinstance(node, yaml.SequenceNode) and isinstance(new, list):
            if operation and path == operation[0]:
                _, index, offset = operation
                if node.flow_style and self.has_comment(node.start_mark.index, end(node)):
                    raise ValueError("Edit this commented list in YAML")
                if offset == 0:
                    self.remove(node, index)
                else:
                    a, b = self.span(node, index)
                    c, d = self.span(node, index + offset)
                    if self.has_comment(min(b, d), max(a, c)):
                        raise ValueError("Move the intervening comments in YAML")
                    for x, y, value in ((a, b, self.text[c:d]), (c, d, self.text[a:b])):
                        if not node.flow_style:
                            value = value.rstrip("\r\n") + (self.nl if self.text[:y].endswith("\n") else "")
                        self.changes.append((x, y, value))
            elif len(new) >= len(old):
                for i, child in enumerate(node.value):
                    self.visit(child, old[i], new[i], (*path, i), operation)
                self.append(node, new[len(old):])
            else:
                if "#" in self.text[node.start_mark.index:end(node)] or not node.flow_style:
                    raise ValueError("Edit this list in YAML to keep its formatting")
                self.changes.append((node.start_mark.index, end(node), inline(new)))
        elif isinstance(node, yaml.ScalarNode) and node.style not in ("|", ">"):
            self.changes.append((node.start_mark.index, end(node), inline(new)))
        else:
            raise ValueError("Edit this multiline or structured value in YAML")

    def apply(self, old, new, operation=None):
        if unchanged(old, new):
            return self.text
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
        if not unchanged(load_model(result), new):
            raise ValueError("Unsafe change to document structure; use the YAML tab")
        return result
