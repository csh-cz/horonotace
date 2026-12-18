"""Phase-0 editing experiment. Keep the UTF-8 source, including BOM and newlines.

Use ruamel.yaml's source spans for a single splice. Never re-emit the document.
Unsupported edits fail before saving. PyYAML checks what the renderers will read.
"""
import json
import re
from dataclasses import dataclass

from model_yaml import load_model
from ruamel.yaml import YAML
from ruamel.yaml.nodes import MappingNode, ScalarNode, SequenceNode


def _check(node):
    if node.anchor is not None:
        raise ValueError("Editing anchors and aliases is unsupported")
    if isinstance(node, MappingNode):
        seen = set()
        for key, child in node.value:
            if not isinstance(key, ScalarNode) or key.anchor or key.value in seen or key.value == "<<":
                raise ValueError("Expected unique, simple keys without merges")
            seen.add(key.value)
            _check(child)
    elif isinstance(node, SequenceNode):
        for child in node.value:
            _check(child)


def _node(node, path):
    for key in path:
        if isinstance(node, MappingNode):
            node = {k.value: v for k, v in node.value}[key]
        elif isinstance(node, SequenceNode) and type(key) is int:
            node = node.value[key]
        else:
            raise ValueError("Invalid path")
    return node


def _scalar(value):
    if type(value) not in (str, int, float, bool, type(None)):
        raise ValueError("Expected a scalar")
    # JSON strings are valid double-quoted YAML and avoid implicit type changes.
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def _field(key, value):
    if not isinstance(key, str) or not re.fullmatch(r"[a-z_][a-z_0-9]*", key):
        raise ValueError("Expected a field name")
    return f"{key}: {_scalar(value)}"


def _single_line(node):
    if node.start_mark.line != node.end_mark.line:
        raise ValueError("Cannot edit a multiline value")


@dataclass(frozen=True)
class Document:
    source: str

    @classmethod
    def from_bytes(cls, data):
        source = data.decode("utf-8")
        load_model(source)
        YAML(typ="rt").load(source)
        return cls(source)

    def to_bytes(self):
        return self.source.encode("utf-8")

    def _target(self, path):
        tree = YAML(typ="rt").compose(self.source)
        _check(tree)
        expected = load_model(self.source)
        parent = expected
        for key in path:
            parent = parent[key]
        return _node(tree, path), parent, expected

    def _splice(self, start, end, replacement, expected):
        result = self.source[:start] + replacement + self.source[end:]
        if load_model(result) != expected:
            raise ValueError("Edit would change other fields")
        return Document.from_bytes(result.encode("utf-8"))

    def set_value(self, path, value):
        """Replace one scalar or add a field to a single-line flow mapping."""
        parent, data, expected = self._target(path[:-1])
        key = path[-1]
        if isinstance(parent, MappingNode) and key not in data:
            _single_line(parent)
            if not parent.flow_style:
                raise ValueError("New fields require a flow mapping")
            end = parent.end_mark.index - 1
            start = len(self.source[:end].rstrip(" \t"))
            sep = ", " if parent.value and self.source[start - 1] != "," else " "
            replacement = sep + _field(key, value)
            end = start
        else:
            node = _node(parent, [key])
            _single_line(node)
            if not isinstance(node, ScalarNode) or node.style in ("|", ">"):
                raise ValueError("Expected a single-line scalar")
            start, end = node.start_mark.index, node.end_mark.index
            if start == end or self.source[start] == "!":
                raise ValueError("Cannot replace implicit nulls or tagged values")
            replacement = _scalar(value)
        data[key] = value
        return self._splice(start, end, replacement, expected)

    def append_item(self, path, item):
        """Append after the last complete line of a block list of mappings."""
        seq, data, expected = self._target(path)
        if not isinstance(seq, SequenceNode) or seq.flow_style or not seq.value or not item:
            raise ValueError("Expected a non-empty block list and a new item")
        last = seq.value[-1]
        if not isinstance(last, MappingNode) or not last.value:
            raise ValueError("Expected a non-empty mapping")
        # A block map's own end mark can point past comments to the next key.
        # Only accept a final scalar whose content ends on its starting line.
        tail = last if last.flow_style else last.value[-1][1]
        if tail is not last and (not isinstance(tail, ScalarNode) or tail.style in ("|", ">")):
            raise ValueError("Cannot append after nested or block values")
        _single_line(tail)
        at = last.start_mark.index
        prefix = self.source[self.source.rfind("\n", 0, at) + 1:at]
        if not re.fullmatch(r" *- +", prefix):
            raise ValueError("Unsupported list indentation")
        fields = ", ".join(_field(k, v) for k, v in item.items())
        line = prefix + "{ " + fields + " }"
        end = self.source.find("\n", tail.end_mark.index)
        newline = "\r\n" if "\r\n" in self.source else "\n"
        if end == -1:
            at, addition = len(self.source), newline + line
        else:
            at, addition = end + 1, line + newline
        data.append(item)
        return self._splice(at, at, addition, expected)
