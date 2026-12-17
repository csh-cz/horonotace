"""Shared, safe YAML reader for the command-line tools and both editors."""
import yaml

MERGE = "tag:yaml.org,2002:merge"


class MergeLoader(yaml.SafeLoader):
    def construct_object(self, node, deep=False):
        # Resolve aliases to complete objects, not deferred, still-empty maps.
        # Horonotace models cannot contain recursive references.
        if node in self.recursive_objects:
            raise ValueError(f"Cyclic YAML alias on line {node.start_mark.line + 1}")
        try:
            return super().construct_object(node, deep=True)
        except ValueError as error:
            if not isinstance(node, yaml.ScalarNode):
                raise
            message = "Invalid Unicode" if isinstance(error, UnicodeError) else str(error)
            raise ValueError(f"{message} on line {node.start_mark.line + 1}") from error

    def construct_scalar(self, node):
        value = super().construct_scalar(node)
        value.encode("utf-8")
        return value

    def construct_mapping(self, node, deep=False):
        if not isinstance(node, yaml.MappingNode):
            return super().construct_mapping(node, deep=deep)

        # Read each original map before merging. Even a value that loses to
        # another source or a local override must be well-formed YAML.
        local = {}
        merge = None
        for key_node, value_node in node.value:
            line = key_node.start_mark.line + 1
            if key_node.tag == MERGE:
                if merge is not None:
                    raise ValueError(f"Duplicate merge key on line {line}")
                merge = value_node
                continue
            if not isinstance(key_node, yaml.ScalarNode):
                raise ValueError(f"Expected a scalar key on line {line}")
            key = self.construct_object(key_node)
            if key in local:
                raise ValueError(f"Duplicate key {key!r} on line {line}")
            local[key] = self.construct_object(value_node)

        if merge is None:
            return local
        sources = self.construct_object(merge)
        if not isinstance(sources, list):
            sources = [sources]
        inherited = {}
        for source in sources:
            if not isinstance(source, dict):
                raise ValueError(f"Expected a merge mapping on line {merge.start_mark.line + 1}")
            for key, value in source.items():
                inherited.setdefault(key, value)
        inherited.update(local)
        return inherited


def load_model(stream):
    return yaml.load(stream, Loader=MergeLoader)
