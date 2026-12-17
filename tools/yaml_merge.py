"""Use the same YAML merge precedence in the tools and the preview."""
import yaml

MERGE = "tag:yaml.org,2002:merge"


class MergeLoader(yaml.SafeLoader):
    def flatten_mapping(self, node):
        # PyYAML 6.0.4 compares key identities. Compare constructed keys instead,
        # including when a source has overridden one of its own inherited keys.
        merges = [value for key, value in node.value if key.tag == MERGE]
        if not merges:
            return super().flatten_mapping(node)

        # Reserve local keys before visiting sources from left to right.
        node.value = [(k, v) for k, v in node.value if k.tag != MERGE]
        super().flatten_mapping(node)
        seen = {self.construct_object(key) for key, _ in node.value}
        inherited = []
        for merge in merges:
            sources = merge.value if isinstance(merge, yaml.SequenceNode) else [merge]
            for source in sources:
                if not isinstance(source, yaml.MappingNode):
                    raise ValueError(f"Expected a merge mapping on line {source.start_mark.line + 1}")
                self.flatten_mapping(source)
                for key, value in source.value:
                    name = self.construct_object(key)
                    if name not in seen:
                        seen.add(name)
                        inherited.append((key, value))
        node.value = inherited + node.value


def load_model(stream):
    return yaml.load(stream, Loader=MergeLoader)
