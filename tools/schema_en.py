"""Generate the English schema from the same structural constraints as Czech."""
import json
from pathlib import Path

if __package__:
    from .notation import FIELDS, CHILDREN, VALUES, CERTAINTY
else:
    from notation import FIELDS, CHILDREN, VALUES, CERTAINTY

ROOT = Path(__file__).resolve().parents[1] / "schema"
TARGET = ROOT / "horonotace.en.schema.json"


def english_schema():
    source = json.loads((ROOT / "horonotace.schema.json").read_text(encoding="utf-8"))
    definitions = dict(FIELDS["root"], konstrukce="construction", prvek="element", hridel="arbor",
                       vazba="link", prstenec="ring", odkaz="reference", jistota="certainty",
                       doklad="evidence", soubor="file", id="id", ustroji="assembly")

    def convert(node, obj, vocab=None):
        result = {}
        fields = FIELDS.get(obj, {})
        for key, value in node.items():
            if key == "$defs":
                value = {definitions[k]: convert(v, k, CERTAINTY if k == "jistota" else None)
                         for k, v in value.items()}
            elif key == "$ref":
                value = "#/$defs/" + definitions[value.split("/")[-1]]
            elif key == "properties":
                value = {fields[k]: convert(v, CHILDREN.get(obj, {}).get(k), VALUES.get((obj, k)))
                         for k, v in value.items()}
            elif key == "items":
                value = convert(value, obj)
            elif key == "required":
                value = [fields[k] for k in value]
            elif key == "enum":
                value = [vocab[k] for k in value]
            elif key == "examples":
                if not vocab:
                    continue
                value = [[vocab[x] for x in item] if isinstance(item, list) else vocab[item]
                         for item in value]
            elif key == "propertyNames":
                # Reverse the reserved field names below for English input.
                continue
            elif key == "description":
                # The original descriptions quote Czech syntax. See the English specification.
                continue
            result[key] = value
        # Extensions are allowed, but a second spelling of a model field
        # would collide with the key used by the internal representation.
        if node.get("additionalProperties") is True and "properties" in node:
            reserved = sorted(fields.keys() - set(fields.values()))
            if reserved:
                result["propertyNames"] = {"not": {"enum": reserved}}
        return result

    schema = convert(source, "root")
    schema["$id"] += "/en"
    schema["title"] += " (English)"
    return schema


if __name__ == "__main__":
    TARGET.write_text(json.dumps(english_schema(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
