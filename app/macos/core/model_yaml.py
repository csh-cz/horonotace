"""Use the renderers' SafeLoader, with explicit checks shared by preview and editing."""
import yaml


class ModelLoader(yaml.SafeLoader):
    def construct_document(self, node):
        # PyYAML flattens merge sources without calling construct_mapping on
        # each one. Check the original graph before it can mutate any mapping.
        active, checked = set(), set()

        def visit(current):
            if current in checked or isinstance(current, yaml.ScalarNode):
                return
            if current in active:
                raise ValueError(f"Cyclic YAML alias on line {current.start_mark.line + 1}")
            active.add(current)
            if isinstance(current, yaml.MappingNode):
                self._check_keys(current)
                for _, value in current.value:
                    visit(value)
            else:
                for value in current.value:
                    visit(value)
            active.remove(current)
            checked.add(current)

        visit(node)
        return super().construct_document(node)

    def _check_keys(self, node):
        # An explicit key may override an inherited key, but cannot repeat locally.
        seen = set()
        merged = False
        for key_node, _ in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                if merged:
                    raise ValueError(f"Duplicate merge key on line {key_node.start_mark.line + 1}")
                merged = True
                continue
            if not isinstance(key_node, yaml.ScalarNode):
                raise ValueError(f"Expected a scalar key on line {key_node.start_mark.line + 1}")
            key = self.construct_object(key_node)
            if key in seen:
                raise ValueError(f"Duplicate key {key!r} on line {key_node.start_mark.line + 1}")
            seen.add(key)

    def construct_scalar(self, node):
        value = super().construct_scalar(node)
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as error:
            raise ValueError(f"Invalid Unicode on line {node.start_mark.line + 1}") from error
        return value


def load_model(text):
    return yaml.load(text, Loader=ModelLoader)
