"""Cross-language checks for YAML, the compact grammar and the published tables."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import jsonschema
import yaml

import api
from diagnostics import diagnose
import notation
import schema_en
import terse
from yaml_merge import load_model
from yaml_source import convert_yaml, source_language

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
SCHEMA = json.loads(schema_en.TARGET.read_text(encoding="utf-8"))


class NotationTests(unittest.TestCase):
    def test_schema_and_examples(self):
        self.assertEqual(schema_en.english_schema(), SCHEMA, "Run python3 tools/schema_en.py")
        definitions = api.validator().schema["$defs"]
        for obj, node in definitions.items():
            if node.get("additionalProperties") is True:
                names = notation.FIELDS[obj]
                self.assertEqual(node["propertyNames"]["not"]["enum"], sorted(set(names.values()) - names.keys()))
        mark = definitions["prstenec"]["properties"]["znacky"]["items"]
        names = notation.FIELDS["znacka"]
        self.assertEqual(mark["propertyNames"]["not"]["enum"], sorted(set(names.values()) - names.keys()))
        jsonschema.Draft202012Validator.check_schema(SCHEMA)
        validator = jsonschema.Draft202012Validator(SCHEMA)
        for path in EXAMPLES.glob("*.yaml"):
            with self.subTest(path=path.name):
                text = (EXAMPLES / "en" / path.name).read_text(encoding="utf-8")
                raw = yaml.safe_load(text)
                validator.validate(raw)
                doc = load_model(text)
                self.assertEqual(raw, notation.english_model(doc))
                self.assertEqual(api.validate(raw)[0], [])
                for lang in ("cs", "en"):
                    line = api.to_linear(text, lang)
                    parsed = api.from_linear(line, lang)
                    self.assertEqual(terse._signature(doc), terse._signature(parsed))
                    self.assertEqual(terse.to_terse(parsed, lines=True, lang=lang), line)
                    regenerated = api.linear_yaml(line, lang)
                    self.assertEqual(load_model(regenerated), parsed)
                    if lang == "en":
                        validator.validate(yaml.safe_load(regenerated))

    def test_source_conversion_all_examples(self):
        for path in EXAMPLES.rglob("*.yaml"):
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                lang, target = ("en", "cs") if path.parent.name == "en" else ("cs", "en")
                self.assertEqual(source_language(text), lang)
                converted = convert_yaml(text, target)
                self.assertEqual(source_language(converted), target)
                self.assertEqual(load_model(converted), load_model(text))
                self.assertEqual(api.validate_text(converted)[0], [])
                self.assertEqual(convert_yaml(converted, lang), text)
                self.assertEqual(convert_yaml(converted, target), converted)

    def test_source_conversion_preserves_yaml_syntax_and_user_data(self):
        text = """# yaml-language-server: $schema=../schema/horonotace.schema.json
# typ: kolo 🕰
horonotace: "0.3"
hlavicka:
  nazev: 'stroj: kolo # typ'
  pozn: |-
    stroj: {prvky: []}
    # yaml-language-server: $schema=horonotace.schema.json
  funkce: [hodiny, astronomicke]  # etc.
stroj:
  prvky:
    - &kolo {id: wheel, 'typ': "kolo", zuby: 012, x-note: {typ: kolo}}
    - {<<: *kolo, id: kolo, zuby: 42}  # kolo
    - {id: a, typ: worm}
    - id: b
      typ: cifernik
      prstence:
        - {druh: napis, texty: {beran: 'rak', aries: kolo}}
  hridele: [{id: h, nese: [wheel, kolo]}]
  vazby: [{typ: zaber, z: wheel, do: kolo}]
""".replace("\n", "\r\n")
        en = convert_yaml(text, "en")
        for literal in ("../schema/horonotace.en.schema.json", "# typ: kolo 🕰", "name: 'stroj: kolo # typ'",
                        "    stroj: {prvky: []}", "    # yaml-language-server: $schema=horonotace.schema.json",
                        "functions: [hours, astronomical]  # etc.",
                        """&kolo {id: wheel, 'type': "wheel", teeth: 012, x-note: {typ: kolo}}""",
                        "{<<: *kolo, id: kolo, teeth: 42}  # kolo", "type: x-worm",
                        "texts: {aries: 'rak', x-aries: kolo}", "carries: [wheel, kolo]",
                        "type: mesh, from: wheel, to: kolo"):
            self.assertIn(literal, en)
        self.assertEqual(convert_yaml(en, "cs"), text)

    def test_source_conversion_rejects_ambiguous_documents(self):
        for text in ("stroj: {}\nmovement: {}", "stroj: {prvky: [{typ: &t kolo, id: *t}]}",
                     "movement: {elements: [{id: a, type: wheel, zuby: 12}]}",
                     "stroj: {prvky: [{typ: kolo, typ: buben}]}"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                convert_yaml(text, "cs" if text.startswith("movement") else "en")

    def test_complete_keyword_inventory(self):
        # Walk the schema, including the inline reads and dial mark objects.
        source = api.validator().schema
        visited, slots = set(), set()

        def resolve(node):
            if "$ref" in node:
                return source["$defs"][node["$ref"].split("/")[-1]]
            return node

        def check(node, obj):
            visited.add(obj)
            fields = notation.FIELDS[obj]
            self.assertEqual(set(node["properties"]), set(fields), obj)
            for key, raw in node["properties"].items():
                spec = resolve(raw)
                child = notation.CHILDREN.get(obj, {}).get(key)
                nested = resolve(spec.get("items", spec))
                if nested.get("type") == "object":
                    self.assertIsNotNone(child, (obj, key))
                    if child != "texty":  # arbitrary labels keyed by sign or custom name
                        check(nested, child)
                else:
                    self.assertIsNone(child, (obj, key))
                slot = obj, key
                if "enum" in spec and obj != "root":
                    values = spec["enum"]
                elif slot in notation.OPEN_SLOTS or slot == ("prstenec", "nahore"):
                    values = spec["examples"]
                    if spec["type"] == "array":
                        values = [word for group in values for word in group]
                else:
                    continue
                slots.add(slot)
                self.assertEqual(set(values), set(notation.VALUES[slot]), slot)

        check(source, "root")
        self.assertEqual(visited | {"texty"}, set(notation.FIELDS))
        self.assertEqual(slots, set(notation.VALUES))
        self.assertEqual(schema_en.REFERENCE.read_text(encoding="utf-8"), schema_en.keyword_reference())

        shared_keys = {"horonotace", "id", "wikidata", "role", "material"}
        shared_values = {"foliot", "detent", "remontoir", "tellurium", "planetarium", "equation"}
        for obj, fields in notation.FIELDS.items():
            for cs, en in fields.items():
                with self.subTest(obj=obj, key=cs):
                    self.assertTrue(cs != en or cs in shared_keys)
                    self.assertEqual(notation.CS_FIELDS[obj][en], cs)
        for (obj, key), words in notation.VALUES.items():
            for cs, en in words.items():
                with self.subTest(obj=obj, key=key, word=cs):
                    self.assertTrue(cs != en or cs in shared_values)
                    array = (obj, key) == ("hlavicka", "funkce")
                    src = {key: [cs] if array else cs}
                    dst = {notation.FIELDS[obj][key]: [en] if array else en}
                    self.assertEqual(notation._translate(src, obj, target_en=True), dst)
                    self.assertEqual(notation._translate(dst, obj, source_en=True), src)

    def test_published_glossary_has_translations(self):
        # The glossary can gain entries before any example exercises them.
        glossary = (ROOT / "spec/slovnik-typu.md").read_text(encoding="utf-8")
        fields = set().union(*notation.FIELDS.values())
        symbols = set().union(*notation.VALUES.values())
        for line in glossary.splitlines():
            if not line.startswith("|"):
                continue
            for key in re.findall(r"`([a-z][a-z0-9_.-]*(?:: [a-z-]+)?)`", line.split("|")[1]):
                with self.subTest(key=key):
                    if ": " in key:
                        field, word = key.split(": ")
                        self.assertIn(word, notation.VALUES["prvek", field])
                    elif "." in key:
                        obj, field = key.split(".")
                        self.assertIn(field, notation.FIELDS[obj])
                    else:
                        self.assertIn(key, fields | symbols)

    def test_published_examples_use_registered_keywords(self):
        # A round trip alone cannot find missing translations in open vocabularies:
        # unknown names intentionally survive conversion unchanged.
        def audit(record, obj, english):
            if isinstance(record, list):
                for item in record:
                    audit(item, obj, english)
                return
            fields = notation.CS_FIELDS[obj] if english else notation.FIELDS[obj]
            vocab = notation.CS_VALUES if english else notation.VALUES
            for key, value in record.items():
                if obj == "texty":
                    # Month labels may be custom, but signs must use the source language.
                    self.assertNotIn(key, (notation.FIELDS if english else notation.CS_FIELDS)[obj])
                    continue
                self.assertIn(key, fields, obj)
                field = fields[key] if english else key
                slot = obj, field
                if slot in vocab:
                    for word in value if isinstance(value, list) else [value]:
                        if slot == ("prstenec", "nahore") and str(word).isdecimal():
                            continue
                        self.assertIn(word, vocab[slot], slot)
                child = notation.CHILDREN.get(obj, {}).get(field)
                if child:
                    audit(value, child, english)

        names = {path.name for path in EXAMPLES.glob("*.yaml")}
        self.assertEqual(names, {path.name for path in (EXAMPLES / "en").glob("*.yaml")})
        for name in sorted(names):
            for english in (False, True):
                path = (EXAMPLES / "en" if english else EXAMPLES) / name
                with self.subTest(path=path):
                    text = path.read_text(encoding="utf-8")
                    if english:
                        self.assertIn("$schema=../../schema/horonotace.en.schema.json", text)
                    audit(yaml.safe_load(text), "root", english)

    def test_astronomical_keywords(self):
        cs = {"horonotace": "0.3", "hlavicka": {"typ": "orloj"}, "stroj": {"prvky": [
            {"id": slug, "typ": "indikace", "druh": slug}
            for slug in ("drakonicky-mesic", "drakonicky-rok", "zatmeni", "delka-noci")
        ]}}
        en = notation.english_model(cs)
        self.assertEqual(en["header"]["type"], "astronomical-clock")
        self.assertEqual([row["kind"] for row in en["movement"]["elements"]],
                         ["draconic-month", "draconic-year", "eclipses", "night-length"])
        self.assertEqual(notation.normalize(en), cs)
        self.assertEqual(notation.english_model({"hlavicka": {"typ": "astronomicke"}}),
                         {"header": {"type": "astronomical"}})

    def test_context_and_user_data(self):
        text = """
horonotace: "0.3"
header: {name: wheel, place: drive}
movement:
  assemblies: [{id: drive, type: drive, position: [1, 2]}]
  elements:
    - {id: wheel, type: input, assembly: drive, from: {file: wheel.yaml, element: hand}}
    - {id: hand, type: hand, shows: wheel, custom: {type: wheel, teeth: 5}}
    - {id: x, type: dial, rings: [{kind: zodiac, top: cancer, texts: {aries: sun}}]}
  links: [{type: drive, from: wheel, to: hand}]
"""
        self.assertEqual(api.validate_text(text)[0], [])
        doc = load_model(text)
        self.assertEqual(doc["hlavicka"], {"nazev": "wheel", "misto": "drive"})
        st = doc["stroj"]
        self.assertEqual(st["ustroji"], [{"id": "drive", "typ": "pohon", "misto": [1, 2]}])
        a, b, c = st["prvky"]
        self.assertEqual(a["odkud"], {"soubor": "wheel.yaml", "prvek": "hand"})
        self.assertEqual(a["ustroji"], "drive")
        self.assertEqual(b["ukazuje"], "wheel")
        self.assertEqual(b["custom"], {"type": "wheel", "teeth": 5})
        self.assertEqual(c["prstence"], [{"druh": "zverokruh", "nahore": "rak", "texty": {"beran": "sun"}}])
        self.assertEqual(st["vazby"], [{"typ": "pohon", "z": "wheel", "do": "hand"}])
        self.assertEqual(notation.english_model(doc), yaml.safe_load(text))

    def test_duplicates_and_merge_precedence(self):
        prefix = "movement: {elements: [{id: a, type: wheel, "
        for fields in ("teeth: 8, zuby: 9", "zuby: 9, teeth: 8", "teeth: 8, teeth: 9"):
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_model(prefix + fields + "}]}")
        for first, second in [(12, 96), (96, 12)]:
            data = load_model(prefix + f"<<: [{{teeth: {first}}}, {{teeth: {second}}}]" + "}]}")
            self.assertEqual(data["stroj"]["prvky"][0]["zuby"], first)

    def test_free_inscription_keys_do_not_turn_into_signs(self):
        for lang, sign, free in (("en", "aries", "beran"), ("cs", "beran", "aries")):
            directory = EXAMPLES / "en" if lang == "en" else EXAMPLES
            src = (directory / "cech-1525.yaml").read_text(encoding="utf-8")
            for keys in ({free: "Free"}, {sign: "Zodiac", free: "Free", "x-" + free: "Other",
                                          "x-" + sign: "Note", "extra": "Literal"}):
                with self.subTest(lang=lang, keys=keys):
                    source = re.sub(r"(texts|texty): .*", r"\1: " + json.dumps(keys), src)
                    doc = yaml.safe_load(source)
                    self.assertFalse(api.validate(doc)[0])
                    translate = notation.normalize if lang == "en" else notation.english_model
                    reverse = notation.english_model if lang == "en" else notation.normalize
                    other = translate(doc)
                    self.assertEqual(reverse(other), doc)
                    self.assertFalse(api.validate(other)[0])
                    self.assertIn('"x-' + free + '": "Free"', json.dumps(other))
                    # A free key belongs only in the legend, never on a zodiac sector.
                    drawing = api.render(source, "D", lang)
                    self.assertEqual(drawing, api.render(yaml.safe_dump(other, sort_keys=False), "D", lang))
                    self.assertEqual(drawing.count("Free"), 1)

    def test_foreign_keys_are_reserved_in_both_schemas(self):
        for lang, prefix, key, good, foreign in (
                ("cs", "stroj: {prvky: [{id: a, typ: kolo, ", "stroj/prvky/0/teeth", "zuby", "teeth"),
                ("en", "movement: {elements: [{id: a, type: wheel, ", "movement/elements/0/zuby", "teeth", "zuby")):
            prefix = 'horonotace: "0.3"\n' + prefix
            for fields in (f"{foreign}: 96", f"{good}: 8, {foreign}: 96", f"{foreign}: 96, {good}: 8",
                           f"<<: {{{foreign}: 96}}"):
                with self.subTest(lang=lang, fields=fields):
                    src = prefix + fields + "}]}"
                    raw = yaml.safe_load(src)
                    self.assertFalse(api.validator(lang == "en").is_valid(raw))
                    for ui in ("en", "cs"):
                        issue = api.validate_text(src, ui)[0][0]
                        self.assertEqual(issue["path"], key)
                        self.assertIn(("Anglický" if lang == "cs" else "Český") if ui == "cs"
                                      else ("English field" if lang == "cs" else "Czech field"), issue["message"])
                    for convert in (load_model, api.to_linear):
                        with self.assertRaisesRegex(ValueError, good):
                            convert(src)
                    if lang == "cs":
                        with self.assertRaisesRegex(ValueError, good):
                            notation.english_model(raw)
            src = prefix + f"x-{foreign}: 96, extra: {{{foreign}: 96}}" + "}]}"
            self.assertFalse(api.validate_text(src)[0])
            self.assertEqual(notation.normalize(notation.english_model(load_model(src))), load_model(src))

    def test_yaml_counts_are_checked_before_drawing_or_printing(self):
        for prefix, field in (("stroj: {prvky: [{id: a, typ: kolo", "zuby"),
                              ("movement: {elements: [{id: a, type: wheel", "teeth"),
                              ("stroj: {prvky: [{id: a, typ: segment, zuby: 120", "zuby_segmentu"),
                              ("movement: {elements: [{id: a, type: sector, teeth: 120", "sector_teeth"),
                              ("stroj: {prvky: [{id: a, typ: sroub-bez-konce", "chody"),
                              ("movement: {elements: [{id: a, type: worm", "starts")):
            prefix = 'horonotace: "0.3"\n' + prefix
            for lang in ("cs", "en"):
                for count in ("0", "0.0", "-1", "1.5", "false"):
                    src = prefix + f", {field}: {count}" + "}]}"
                    with self.subTest(lang=lang, field=field, count=count):
                        with self.assertRaises(ValueError):
                            api.to_linear(src, lang)
                        for layer in ("C", "D", "E", "overview"):
                            with self.assertRaisesRegex(ValueError, "kladn" if lang == "cs" else "positive"):
                                api.render(src, layer, lang)
                for suffix in ("", f", {field}: 1.0"):
                    src = prefix + suffix + "}]}"
                    self.assertEqual(terse.canon(api.to_linear(src, lang), lang=lang), api.to_linear(src, lang))

    def test_linear_construction_uses_input_language(self):
        for lang, label, valid, foreign in (("en", "G", "plates", "desky"), ("cs", "J", "desky", "plates")):
            good = f"[{valid}] {label}: 96/12"
            self.assertEqual(terse.canon(good, lang=lang), good)
            for name in (foreign, "platse"):
                line = f"[{name}] {label}: 96/12"
                with self.assertRaisesRegex(terse.ParseError, valid):
                    api.linear_yaml(line, lang)
                for flag in ("--parse", "--canon"):
                    result = subprocess.run([sys.executable, "-IB", ROOT / "tools/terse.py",
                                             "--lang=" + lang, flag, line], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(valid, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    if lang == "en":
                        self.assertNotIn("chyba zápisu", result.stderr)

    def test_cli_reports_bad_counts_and_continues_checking(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "zero.yaml"
            for lang, body in (("cs", "stroj: {prvky: [{id: a, typ: sroub-bez-konce, chody: 0}]}"),
                               ("en", "movement: {elements: [{id: a, type: worm, starts: 0}]}")):
                path.write_text('horonotace: "0.3"\n' + body, encoding="utf-8")
                cmd = [sys.executable, "-IB", ROOT / "tools/terse.py", "--lang=" + lang]
                valid = EXAMPLES / "vezni-jici-bici.yaml"
                mixed = path.with_name("mixed.yaml")
                mixed.write_text('horonotace: "0.3"\nstroj: {prvky: [{id: a, typ: kolo, teeth: 96}]}',
                                 encoding="utf-8")
                for args in ([path], ["--check", path, mixed, valid]):
                    result = subprocess.run(cmd + args, capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertIn(path.name, result.stderr + result.stdout)
                    if "--check" in args:
                        self.assertIn("FAIL " + mixed.name, result.stdout)
                        self.assertIn("ok   " + valid.name, result.stdout)
                    else:
                        self.assertEqual(result.stdout, "")

    def test_reserved_names_survive_translation(self):
        for cs, en in (("worm", "x-worm"), ("x-worm", "x-x-worm"), ("wheel", "x-wheel"),
                       ("lever", "x-lever"), ("custom-wheel", "custom-wheel"),
                       ("x-custom", "x-custom"), ("x-kolo", "kolo")):
            with self.subTest(cs=cs, en=en):
                doc = terse.parse(f"J: <{cs}>3.minute:lever/96")
                english = notation.english_model(doc)
                item = english["movement"]["elements"][0]
                self.assertEqual((item["type"], item["role"], item["kind"]), (en, "x-minute", "x-lever"))
                self.assertEqual(notation.normalize(english), doc)
                line = f"G: <{en}>3.x-minute:x-lever/96"
                self.assertEqual(terse.to_terse(doc, lang="en"), line)
                self.assertEqual(terse.parse(line, "en"), doc)
                self.assertEqual(load_model(api.linear_yaml(line, "en")), doc)
        self.assertEqual(terse.canon("G: <worm>3/96", lang="en"), "G: Wo3/96")
        self.assertEqual(terse.parse("G: Wo3/96", "en")["stroj"]["prvky"][0]["chody"], 3)
        self.assertEqual(terse.parse("G: <x-worm>3/96", "en")["stroj"]["prvky"][0]["zuby"], 3)

    def test_open_vocabulary_round_trips_in_both_directions(self):
        for slot in notation.OPEN_SLOTS:
            vocabulary = notation.VALUES[slot]
            for word in vocabulary.keys() | set(vocabulary.values()):
                for prefix in ("", "x-", "x-x-"):
                    for english in (True, False):
                        value = prefix + word
                        other = notation.vocabulary_word(*slot, value, english=english)
                        self.assertEqual(notation.vocabulary_word(*slot, other, english=not english), value)

    def test_validation_uses_source_keys_and_enums(self):
        fields = ("typ: kolo", "type: wheel, mounting: loosee", "type: wheel, teeth: 0")
        for field, key in zip(fields, ("type", "mounting", "teeth")):
            text = 'horonotace: "0.1"\nmovement: {elements: [{id: foo, ' + field + '}]}'
            raw = yaml.safe_load(text)
            expected = next(jsonschema.Draft202012Validator(SCHEMA).iter_errors(raw))
            for lang in ("cs", "en"):
                with self.subTest(field=field, lang=lang):
                    errors, _ = api.validate(raw, lang)
                    self.assertEqual(errors[0]["path"], "movement/elements/0/" + key)
                    if lang == "en":
                        self.assertEqual(errors[0]["message"], expected.message)
                    if key == "mounting":
                        self.assertIn("loose", errors[0]["message"])
                        self.assertNotIn("volne", errors[0]["message"])
                    self.assertEqual(api.validate_text(text, lang)[0], errors)
        for fields in ("teeth: 8, zuby: 9", "zuby: 9, teeth: 8"):
            text = 'horonotace: "0.1"\nmovement: {elements: [{id: foo, type: wheel, ' + fields + '}]}'
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(yaml.safe_load(text), SCHEMA)
            self.assertEqual(api.validate_text(text)[0][0]["path"], "movement/elements/0/zuby")
        cs = {"horonotace": "0.1", "stroj": {"prvky": [{"id": "a", "typ": "kolo", "zuby": 0}]}}
        self.assertEqual(api.validate(cs, "en")[0][0]["path"], "stroj/prvky/0/zuby")
        with self.assertRaisesRegex(ValueError, "type"):
            load_model("movement: {elements: [{id: a, typ: kolo}]}")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            api.validate_text("movement: {elements: [{id: a, type: wheel, teeth: 3, teeth: 8}]}")

    def test_closed_vocabulary_is_checked_without_jsonschema(self):
        for prefix, field, invalid, valid in (
                ("stroj: {prvky: [{id: a, typ: kolo, ", "ulozeni", "loose", "volne"),
                ("movement: {elements: [{id: a, type: wheel, ", "mounting", "volne", "loose")):
            for value in (invalid, "loosee", "false", "null", "[loose]", "{}"):
                src = 'horonotace: "0.3"\n' + prefix + field + ": " + value + "}]}"
                with self.subTest(field=field, value=value):
                    for op in (api.to_linear, api.calculation_text, lambda s: api.render(s, "C")):
                        with self.assertRaisesRegex(ValueError, field + ".*" + valid):
                            op(src)
        for obj, record in (("ustroji", {"type": "going-train", "drive": "own"}),
                            ("hridel", {"motion": "pevny"}),
                            ("prstenec", {"numerals": "arabicx"}),
                            ("vazba", {"certainty": "unknown"})):
            with self.assertRaises(ValueError):
                notation._translate(record, obj, source_en=True)

    def test_zero_counts_are_not_missing_counts(self):
        for lang, train, worm, wheel in (("cs", "J", "Sk", "K"), ("en", "G", "Wo", "W")):
            for token in (worm + "0", wheel + "00", "0", "P0"):
                line = f"{train}: {token}/96"
                with self.subTest(line=line), self.assertRaises(terse.ParseError):
                    api.linear_yaml(line, lang)
            for count in ("", "1"):
                line = f"{train}: {worm}{count}/96"
                self.assertEqual(terse.canon(line, lang=lang), line)
            self.assertIn("{0}", terse.canon(f"{train}: 96{{0}}/12", lang=lang))

    def test_english_readme_train(self):
        md = (ROOT / "README.en.md").read_text(encoding="utf-8")
        line = re.search(r"`(96/12-96/12-90/12-[^`]+)`", md)[1]
        self.assertEqual(terse.parse(line, "en"), terse.parse("96/12-96/12-90/12-Kk30-Ko"))

    def test_same_train(self):
        cs = '[klecovy-ram] J: Zv>>Bu-96.hlavni/12-Kk30, Kr:kotvovy, Ky{2 s}, &J.pohon!&B2; B2: &B2!&Z; Z: Zn'
        en = '[birdcage] G: Wt>>Dr-96.great/12-Ew30, Es:recoil-anchor, Pd{2 s}, &G.drive!&S2; S2: &S2!&C; C: Be'
        self.assertEqual(terse.parse(cs), terse.parse(en, "en"))
        self.assertEqual(terse.parse("J: Sk2/<paka>"), terse.parse("G: Wo2/<lever>", "en"))
        self.assertEqual(terse.parse("J: K/P"), terse.parse("G: W/P", "en"))
        with self.assertRaises(terse.ParseError):
            terse.parse("G: Kk30", "en")
        with self.assertRaises(terse.ParseError):
            terse.parse("J: Ew30")

    def test_free_text_and_extension_slugs(self):
        line = 'G: Ha="Ky; G: Ew30", <custom-wheel>.experimental; S: Be'
        doc = terse.parse(line, "en")
        for lang in ("cs", "en"):
            printed = terse.to_terse(doc, lines=True, lang=lang)
            self.assertIn('="Ky; G: Ew30"', printed)
            self.assertIn("<custom-wheel>.experimental", printed)
            self.assertEqual(terse._signature(terse.parse(printed, lang)), terse._signature(doc))

    def test_published_symbols_and_full_example(self):
        symbols = dict(terse.SYMBOLS, kolo="K", pastorek="P")
        self.assertEqual(set(symbols), set(notation.SYMBOLS_EN))
        for filename in ("specifikace.md", "specification.en.md"):
            md = (ROOT / "spec" / filename).read_text(encoding="utf-8")
            for typ, symbol in symbols.items():
                english = notation.SYMBOLS_EN[typ]
                self.assertEqual(terse.parse(symbol), terse.parse(english, "en"))
                self.assertIn(f'| `{typ}` | `{symbol}` | `{notation.VALUES["prvek", "typ"][typ]}` | `{english}` |', md)
        md = (ROOT / "spec/specification.en.md").read_text(encoding="utf-8")
        example = re.search(r"### 8\.7 .*?```yaml\n(.*?)```", md, re.S)[1]
        jsonschema.validate(yaml.safe_load(example), SCHEMA)
        self.assertIn("Ew30", api.to_linear(example, "en"))

    def test_cli_without_yaml_dependency(self):
        cmd = [sys.executable, "-IBS", str(ROOT / "tools/terse.py"), "--lang=en"]
        line = "G: 96/12-90/12-Ew30"
        output = subprocess.check_output(cmd + ["--parse", line], text=True)
        self.assertIn("type: escape-wheel", output)
        self.assertEqual(load_model(output), terse.parse(line, "en"))
        canonical = subprocess.check_output(cmd + ["--canon", line], text=True)
        self.assertEqual(canonical.strip(), line)


class DiagnosticTests(unittest.TestCase):
    def test_examples_in_both_languages(self):
        for path in EXAMPLES.rglob("*.yaml"):
            with self.subTest(path=path):
                issues = diagnose(path.read_text(encoding="utf-8"))
                self.assertFalse([i for i in issues if i["level"] == "error"], issues)

    def test_yaml_marks_and_overrides(self):
        for text, line in [('stroj:\n  prvky: [', 2),
                           ('stroj: {}\nstroj: {}', 2),
                           ('stroj:\n  prvky:\n    - {id: a, typ: kolo, zuby: !!int bad}', 3)]:
            self.assertEqual(diagnose(text)[0]["line"], line)
        source = """horonotace: "0.3"
stroj:
  prvky:
    - id: a
      typ: kolo
      <<: &base
        zuby: -3
    - id: b
      typ: kolo
      <<: *base
      zuby: 10
"""
        self.assertEqual([i["line"] for i in diagnose(source)], [7])

    def test_schema_language_and_extensions(self):
        source = """horonotace: "0.3"
movement:
  elements:
    - id: a
      type: wheel
      x-local: 1
      teethXXX: 8
  arborrs: []
"""
        typo, closed = diagnose(source)
        self.assertIn("Mysleli jste „teeth“", typo["message"])
        self.assertEqual((typo["level"], typo["line"]), ("warning", 7))
        self.assertEqual((closed["level"], closed["line"]), ("error", 8))
        self.assertIn("arbors", closed["message"])
        self.assertIn("Use “teeth”", diagnose(source.replace("teethXXX", "zuby"), "en")[0]["message"])
        self.assertIn("required", diagnose("movement: {}", "en")[0]["message"])

    def test_reference_lines(self):
        source = """horonotace: "0.3"
movement:
  elements:
    - {id: a, type: wheel}
    - {id: a, type: wheel}
  arbors:
    - id: spindle
      axis: free-label
      carries:
        - a
        - missing
        - a
      carrier: missing
  links:
    - type: mesh
      from: a
      to: missing
"""
        issues = diagnose(source, "en")
        self.assertEqual(sorted(i["line"] for i in issues), [5, 11, 12, 13, 17])
        self.assertTrue(all(i["level"] == "error" for i in issues))

    def test_mechanical_locations(self):
        source = """horonotace: "0.3"
stroj:
  prvky:
    - {id: a, typ: kolo, zuby: 96}
    - {id: b, typ: pastorek, zuby: 12}
  hridele:
    - {id: h-a, nese: [a], perioda: 8 h, smysl: po-smeru}
    - id: h-b
      nese: [b]
      perioda: 2 h
      smysl: po-smeru
  vazby:
    - {typ: zaber, z: a, do: b}
"""
        issues = diagnose(source, "en")
        self.assertEqual([i["line"] for i in issues], [10, 11])
        self.assertTrue(all(i["level"] == "warning" for i in issues))
        self.assertIn("computed 1 h", issues[0]["message"])
        self.assertIn("sense of rotation", issues[1]["message"])
        self.assertEqual(diagnose(source.replace("2 h", "1 h").replace("smysl: po-smeru\n  vazby",
                                                                         "smysl: proti-smeru\n  vazby")), [])


if __name__ == "__main__":
    unittest.main()
