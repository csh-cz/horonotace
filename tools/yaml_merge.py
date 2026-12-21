"""Shared, safe YAML reader for the command-line tools and both editors."""
import yaml

if __package__:
    from .notation import normalize
else:
    from notation import normalize

TAG = "tag:yaml.org,2002:"
MERGE = TAG + "merge"

# PyYAML's scalar constructors can raise Python exceptions for malformed
# explicit tags. Only translate errors from the corresponding constructor.
SCALAR_ERRORS = {
    TAG + "bool": (KeyError,),
    TAG + "int": (ValueError, IndexError),
    TAG + "float": (ValueError, IndexError, OverflowError),
    TAG + "timestamp": (ValueError, AttributeError, OverflowError),
}


class MergeLoader(yaml.SafeLoader):
    def __init__(self, stream):
        super().__init__(stream)
        self._alias_key_lines = {}

    def compose_node(self, parent, index):
        # PyYAML passes None for a mapping key and the key node for its value.
        if index is not None or not isinstance(parent, yaml.MappingNode):
            return super().compose_node(parent, index)

        # An alias shares its anchor's node and start mark. Keep the line of
        # each use by mapping and pair position, before the pair is appended.
        event = self.peek_event()
        if isinstance(event, yaml.AliasEvent):
            self._alias_key_lines[parent, len(parent.value)] = event.start_mark.line + 1
        key = super().compose_node(parent, index)
        # Normalize '=' on the shared node before constructing any values.
        if isinstance(key, yaml.ScalarNode) and key.tag == TAG + "value":
            key.tag = TAG + "str"
        return key

    def construct_object(self, node, deep=False):
        # Resolve aliases to complete objects, not deferred, still-empty maps.
        # Horonotace models cannot contain recursive references.
        if node in self.recursive_objects:
            raise ValueError(f"Cyclic YAML alias on line {node.start_mark.line + 1}")
        if not isinstance(node, yaml.ScalarNode):
            return super().construct_object(node, deep=True)
        try:
            return super().construct_object(node, deep=True)
        except UnicodeError as error:
            raise ValueError(f"Invalid Unicode on line {node.start_mark.line + 1}") from error
        except SCALAR_ERRORS.get(node.tag, ()) as error:
            raise ValueError(f"Invalid !!{node.tag[len(TAG):]} on line {node.start_mark.line + 1}") from error

    def construct_scalar(self, node):
        # SafeConstructor can otherwise take the first '=' from a tagged map
        # and silently skip all remaining keys, values and aliases.
        if not isinstance(node, yaml.ScalarNode):
            raise ValueError(f"Expected a scalar for !!{node.tag[len(TAG):]} on line {node.start_mark.line + 1}")
        value = super().construct_scalar(node)
        value.encode("utf-8")
        return value

    def construct_mapping(self, node, deep=False):
        if not isinstance(node, yaml.MappingNode):
            return super().construct_mapping(node, deep=deep)

        # Read each original map before merging. Even a value that loses to
        # another source or a local override must be well-formed YAML.
        local = {}
        inherited = None
        for position, (key_node, value_node) in enumerate(node.value):
            line = self._alias_key_lines.get((node, position), key_node.start_mark.line + 1)
            if not isinstance(key_node, yaml.ScalarNode):
                raise ValueError(f"Expected a scalar key on line {line}")
            if key_node.tag == MERGE:
                if inherited is not None:
                    raise ValueError(f"Duplicate merge key on line {line}")
                inherited = self._merge_sources(value_node)
                continue
            key = self.construct_object(key_node)
            if key in local:
                raise ValueError(f"Duplicate key {key!r} on line {line}")
            local[key] = self.construct_object(value_node)

        if inherited is None:
            return local
        inherited.update(local)
        return inherited

    def _merge_sources(self, merge):
        sources = self.construct_object(merge)
        if not isinstance(sources, list):
            sources = [sources]
        inherited = {}
        for source in sources:
            if not isinstance(source, dict):
                raise ValueError(f"Expected a merge mapping on line {merge.start_mark.line + 1}")
            for key, value in source.items():
                inherited.setdefault(key, value)
        return inherited


def load_document(stream):
    """Resolve YAML safely while retaining source spellings for validation."""
    return yaml.load(stream, Loader=MergeLoader)


def load_model(stream):
    return normalize(load_document(stream))


def load_model_file(path, *, cli=False):
    """Keep parser exceptions for callers and report input errors at the CLI."""
    with open(path, encoding="utf-8") as stream:
        try:
            return load_model(stream)
        except (yaml.YAMLError, ValueError) as error:
            if cli:
                raise SystemExit(f"YAML {path}: {error}") from None
            raise
