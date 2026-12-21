"""Cross-language checks for YAML, the compact grammar and the published tables."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

import jsonschema
import yaml

import api
import notation
import schema_en
import terse
from yaml_merge import load_model

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
SCHEMA = json.loads(schema_en.TARGET.read_text(encoding="utf-8"))


class NotationTests(unittest.TestCase):
    def test_schema_and_examples(self):
        self.assertEqual(schema_en.english_schema(), SCHEMA, "Run python3 tools/schema_en.py")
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


if __name__ == "__main__":
    unittest.main()
