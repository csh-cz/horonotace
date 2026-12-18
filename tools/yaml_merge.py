"""Shared, safe YAML reader for the command-line tools and both editors."""
import yaml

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
    def compose_mapping_node(self, anchor):
        node = super().compose_mapping_node(anchor)
        # An anchor and its aliases share one node. Normalize PyYAML's '='
        # tag wherever that node is a key, before constructing any values.
        for key, _ in node.value:
            if isinstance(key, yaml.ScalarNode) and key.tag == TAG + "value":
                key.tag = TAG + "str"
        return node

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
        for key_node, value_node in node.value:
            line = key_node.start_mark.line + 1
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


def load_model(stream):
    return yaml.load(stream, Loader=MergeLoader)


def load_model_file(path, *, cli=False):
    """Keep parser exceptions for callers and report input errors at the CLI."""
    with open(path, encoding="utf-8") as stream:
        try:
            return load_model(stream)
        except (yaml.YAMLError, ValueError) as error:
            if cli:
                raise SystemExit(f"YAML {path}: {error}") from None
            raise
