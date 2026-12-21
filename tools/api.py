"""Common notation API for Pyodide and the macOS helper.

Calls are serialized by the host. Rendering must work without jsonschema.
"""
import json
from pathlib import Path

from gear_counts import check_counts
from notation import is_english, normalize
from yaml_merge import load_document, load_model
import i18n
import styly
import render_svg
import render_front
import render_dial
import symboly
import terse

_validators = {}
_validator_name = None


def validator(english=False):
    """Schema validator, created on first use (importing jsonschema costs time)."""
    global _validator_name
    if english not in _validators:
        filename = "horonotace.en.schema.json" if english else "horonotace.schema.json"
        with open(Path(__file__).resolve().parents[1] / "schema" / filename, encoding="utf-8") as f:
            schema = json.load(f)
        import jsonschema
        from importlib.metadata import version
        _validators[english] = jsonschema.Draft202012Validator(schema)
        _validator_name = "jsonschema " + version("jsonschema")
    return _validators[english]


def render(text, layer, lang="cs", styl="web", *, regions=None, editor=False):
    """Optionally collect hit regions in viewBox units, separate from the printable SVG."""
    render_svg.LANG = render_front.LANG = render_dial.LANG = symboly.LANG = lang
    styly.use(styl, "C" if layer == "overview" else layer)
    if layer == "S":
        return styly.finish(symboly.sheet())
    editor_regions = regions if editor else None
    doc = load_model(text)
    check_counts(doc, lang)
    if layer == "overview":
        import render_prehled
        render_prehled.LANG = lang
        return styly.finish(render_prehled.render(doc, editor_regions))
    if layer == "C":
        return styly.finish(i18n.localize(render_svg.render(render_svg.build(doc), regions, editor_regions), lang))
    if layer == "E":
        return styly.finish(i18n.localize(render_front.front(render_svg.build(doc), regions, editor_regions), lang))
    if layer == "D":
        return styly.finish(i18n.localize(render_dial.render(doc, editor_regions), lang))
    raise ValueError(f"unknown layer {layer!r}")


def to_linear(text, lang="cs"):
    document = load_document(text)
    if lang is None:
        lang = "en" if is_english(document) else "cs"
    return terse.to_terse(document, lines=True, lang=lang)


def calculations(model, lang="cs"):
    """Keep optional calculations independent of editing and exporting."""
    import vypocty
    try:
        return vypocty.calculate(normalize(model), lang)
    except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError):
        message = "Zkontrolujte údaje soukolí." if lang == "cs" else "Check the train data."
        return dict(sections=[], warnings=[message])


def calculation_text(text, lang="cs"):
    import vypocty
    return vypocty.lines(calculations(load_model(text), lang))


def from_linear(line, lang="cs"):
    return terse.parse(line, lang)


def linear_yaml(line, lang="cs"):
    """Build a temporary model for the preview without overwriting the user's YAML."""
    if not line.strip():
        raise ValueError("Empty linear notation" if lang == "en" else "Prázdný lineární zápis")
    return terse.to_yaml(from_linear(line, lang), lang=lang)


def validation_message(error, lang, schema):
    if error.validator == "pattern" and error.validator_value == schema["$defs"]["id"]["pattern"]:
        return ("Použijte pouze malá písmena a–z, číslice a pomlčky. Začněte písmenem nebo číslicí. "
                "Vynechte mezery i konce řádků." if lang == "cs" else
                "Use only lowercase a–z, digits and hyphens. Start with a letter or digit. "
                "Omit spaces and line breaks.")
    if lang != "cs":
        return error.message
    limit = error.validator_value
    if error.validator == "enum":
        return "Vyberte jednu z možností „" + "“, „".join(map(str, limit)) + "“."
    if error.validator == "type":
        types = {"array": "seznam", "object": "mapa", "boolean": "true / false",
                 "integer": "celé číslo", "number": "číslo", "string": "text"}
        return f"Očekávaný typ je {types.get(str(limit), limit)}."
    return {
        "required": "Vyplňte povinné pole.",
        "pattern": f"Hodnota musí odpovídat vzoru {limit}.",
        "minimum": f"Nejmenší povolená hodnota je {limit}.",
        "maximum": f"Největší povolená hodnota je {limit}.",
        "exclusiveMinimum": f"Hodnota musí být větší než {limit}.",
        "exclusiveMaximum": f"Hodnota musí být menší než {limit}.",
        "minItems": f"Minimální počet položek je {limit}.",
        "maxItems": f"Maximální počet položek je {limit}.",
        "uniqueItems": "Položky se nesmějí opakovat.",
    }.get(error.validator, error.message)


def validate_text(text, lang="en"):
    """Validate before normalization so diagnostics refer to the original YAML."""
    return validate(load_document(text), lang)


def validate(model, lang="en"):
    """The document selects the schema. The UI language selects message prose."""
    issues, foreign_keys = [], []
    english = is_english(model)
    checker = validator(english)
    for error in checker.iter_errors(model):
        path = list(error.absolute_path)
        if "propertyNames" in error.absolute_schema_path:
            path.append(error.instance)
            if lang == "cs":
                message = "Český klíč v anglickém zápisu." if english else "Anglický klíč v českém zápisu."
            else:
                message = "Czech field name in English YAML." if english else "English field name in Czech YAML."
            foreign_keys.append({"path": "/".join(map(str, path)), "message": message})
            continue
        if error.validator == "required":
            missing = next((name for name in error.validator_value
                            if error.message == f"{name!r} is a required property"), None)
            if missing:
                path.append(missing)
        issues.append({"path": "/".join(map(str, path)) or "(root)", "message": validation_message(error, lang, checker.schema)})
    # Show the required spelling before reporting the unexpected alias.
    issues.sort(key=lambda issue: issue["path"])
    foreign_keys.sort(key=lambda issue: issue["path"])
    return issues + foreign_keys, _validator_name
