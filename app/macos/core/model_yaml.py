"""Use the renderers' SafeLoader, with explicit checks shared by preview and editing."""
import yaml


class ModelLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        # Check explicit keys before PyYAML merges mappings or overwrites duplicates.
        seen = set()
        merged = False
        for key_node, _ in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                if merged:
                    raise ValueError(f"Duplicate merge key on line {key_node.start_mark.line + 1}")
                merged = True
                continue
            key = self.construct_object(key_node, deep=deep)
            if key in seen:
                raise ValueError(f"Duplicate key {key!r} on line {key_node.start_mark.line + 1}")
            seen.add(key)
        return super().construct_mapping(node, deep=deep)

    def construct_scalar(self, node):
        value = super().construct_scalar(node)
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as error:
            raise ValueError(f"Invalid Unicode on line {node.start_mark.line + 1}") from error
        return value


def load_model(text):
    return yaml.load(text, Loader=ModelLoader)
