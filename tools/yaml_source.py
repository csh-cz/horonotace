"""Translate Horonotace tokens in place, without serializing the YAML document."""
import re

import yaml

if __package__:
    from . import notation
    from .yaml_merge import MERGE, MergeLoader, load_document
else:
    import notation
    from yaml_merge import MERGE, MergeLoader, load_document


def _language(doc):
    if isinstance(doc, dict) and ("movement" in doc) != ("stroj" in doc):
        return "en" if "movement" in doc else "cs"
    return None


def source_language(text):
    return _language(load_document(text))


def convert_yaml(text, target):
    """Return a verified source edit, or raise without modifying the input."""
    if target not in ("cs", "en"):
        raise ValueError("Expected cs or en")
    loader = MergeLoader(text)
    try:
        root = loader.get_single_node()
        doc = loader.construct_document(root) if root else None
    finally:
        loader.dispose()
    source = _language(doc)
    if not source:
        raise ValueError("Expected a movement in one notation language")
    model = notation.normalize(doc)
    if source == target:
        return text
    english = target == "en"
    expected = notation.english_model(model) if english else model
    # Node ranges can include anchors and explicit tags. Only the scalar
    # token itself is editable. Aliases share the anchor's token range.
    tokens = {t.end_mark.index: t for t in yaml.scan(text) if isinstance(t, yaml.ScalarToken)}
    edits = {}

    def change(node, word):
        if node.value == word:
            return
        token = tokens[node.end_mark.index]
        start, end = token.start_mark.index, token.end_mark.index
        if token.style in ("|", ">"):
            # Keep block headers, comments, indentation and line endings.
            start = text.index("\n", start, end) + 1
            start = text.index(node.value, start, end)
            end = start + len(node.value)
        elif token.style:
            start += 1
            end -= 1
        if edits.setdefault((start, end), word) != word:
            raise ValueError("Conflicting YAML alias")

    def visit(node, obj):
        if isinstance(node, yaml.SequenceNode):
            for item in node.value:
                visit(item, obj)
        elif isinstance(node, yaml.MappingNode):
            fields = (notation.FIELDS if english else notation.CS_FIELDS)[obj]
            for key, value in node.value:
                if key.tag == MERGE:
                    visit(value, obj)
                    continue
                if obj == "texty":
                    other = (notation.CS_FIELDS if english else notation.FIELDS)[obj]
                    change(key, notation._open_word(key.value, fields, other))
                    continue
                name = fields.get(key.value, key.value)
                change(key, name)
                field = key.value if english else name
                child = notation.CHILDREN.get(obj, {}).get(field)
                if child:
                    visit(value, child)
                elif (obj, field) in notation.VALUES:
                    for item in value.value if isinstance(value, yaml.SequenceNode) else [value]:
                        if isinstance(item, yaml.ScalarNode):
                            change(item, notation.vocabulary_word(obj, field, item.value, english=english))

    visit(root, "root")
    # Restrict schema directives to the preamble. A literal block may contain
    # an identical line as part of a description.
    directive = (r"(?m)^[ \t]*#[ \t]*yaml-language-server:[ \t]*\$schema=(?:\S*/)?"
                 r"(horonotace(?:\.en)?\.schema\.json)(?=\s|$)")
    for match in re.finditer(directive, text[:root.start_mark.index]):
        edits[match.span(1)] = "horonotace.en.schema.json" if english else "horonotace.schema.json"

    chunks = []
    pos = 0
    for (start, end), word in sorted(edits.items()):
        chunks.extend((text[pos:start], word))
        pos = end
    chunks.append(text[pos:])
    result = "".join(chunks)
    # Incompatible uses of an alias (e.g. a keyword also used as an ID)
    # must never silently change identifiers or free text.
    converted = load_document(result)
    if converted != expected or notation.normalize(converted) != model:
        raise ValueError("Cannot preserve the YAML model")
    return result
