"""Run with the bundled interpreter. All writes go to a temporary directory."""
import io
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import yaml
from ruamel.yaml import YAML

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP / "core"))
from yaml_edit import Document
from model_yaml import load_model

EXAMPLES = APP.parents[1] / "examples"
ORIGINALS = {"cech-1525", "italske-vezni", "orloj-astrolab", "praga-orloj-taborsky",
             "praga-orloj", "ukazka-jednoduchy", "vezni-jici-bici", "vezni-pocitadlo"}
PARTS = ["stroj", "prvky"]


def comments(text):
    return Counter(s.strip() for s in text.splitlines() if s.lstrip().startswith("#"))


class SourceTests(unittest.TestCase):
    def test_merge_sources(self):
        for value in ("{zuby: 96, zuby: 97}", "[{zuby: 96, zuby: 97}]",
                      "[{id: a}, {<<: {zuby: 96, zuby: 97}}]", "{<<: {}, <<: {}}"):
            text = f"x: {{<<: {value}}}"
            with self.subTest(value=value):
                for parse in (load_model, lambda s: Document.from_bytes(s.encode())):
                    with self.assertRaisesRegex(ValueError, "Duplicate"):
                        parse(text)

    def test_merge_priority(self):
        for first, second in ((96, 97), (97, 96)):
            sources = f"[{{zuby: {first}, id: k}}, {{zuby: {second}, typ: kolo}}]"
            for fields, teeth in ((f"<<: {sources}", first),
                                  (f"zuby: 98, <<: {sources}", 98),
                                  (f"<<: {sources}, zuby: 98", 98)):
                source = f"x: {{{fields}}}\n"
                with self.subTest(source=source):
                    expected = {"id": "k", "typ": "kolo", "zuby": teeth}
                    self.assertEqual(load_model(source)["x"], expected)
                    self.assertEqual(YAML(typ="rt").load(source)["x"], expected)
                    self.assertEqual(Document.from_bytes(source.encode()).to_bytes(), source.encode())

    def test_nested_merge_priority(self):
        source = """\
base: &base {zuby: 95, a: 0}
wheel: &wheel {<<: *base, zuby: 96, a: 1}
other: &other {zuby: 97, a: 2}
x: {<<: [*wheel, *other]}
y: {<<: [*other, *wheel]}
"""
        model = load_model(source)
        self.assertEqual(model["x"], {"zuby": 96, "a": 1})
        self.assertEqual(model["y"], {"zuby": 97, "a": 2})
        self.assertEqual(model["base"], {"zuby": 95, "a": 0})
        self.assertEqual(model, YAML(typ="rt").load(source))

    def test_merge_input_types(self):
        for source in ("x: {<<: 96}", "x: {<<: [{zuby: 96}, 97]}"):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, "merge mapping"):
                load_model(source)
        self.assertEqual(load_model('x: {"<<": 96}')["x"], {"<<": 96})

    def test_merge_priority_in_tools(self):
        tools = APP.parents[1] / "tools"
        tower = (EXAMPLES / "vezni-pocitadlo.yaml").read_text()
        with tempfile.TemporaryDirectory() as tmp:
            src, svg = Path(tmp) / "tower.yaml", Path(tmp) / "tower.svg"

            def render(fields):
                src.write_text(tower.replace("zuby: 96", fields, 1))
                subprocess.run([sys.executable, "-B", tools / "render_svg.py", src, svg],
                               check=True, capture_output=True, timeout=15)
                terse = subprocess.check_output([sys.executable, "-B", tools / "terse.py", src], timeout=15)
                data = svg.read_bytes()
                svg.unlink()
                return data, terse

            for first, second in ((96, 97), (97, 96)):
                with self.subTest(first=first):
                    merged = render(f"<<: [{{zuby: {first}}}, {{zuby: {second}}}]")
                    self.assertEqual(merged, render(f"zuby: {first}"))

    def test_merge_overrides_and_aliases(self):
        for source in ("x: {<<: {zuby: 96}, zuby: 97}",
                       "a: &a {zuby: 96}\nx: {<<: [*a], zuby: 97}\ny: *a"):
            with self.subTest(source=source):
                self.assertEqual(load_model(source)["x"], {"zuby": 97})
                self.assertEqual(Document.from_bytes(source.encode()).to_bytes(), source.encode())
        for source in ("x: &x {<<: *x}", "x: &x [*x]"):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, "Cyclic"):
                Document.from_bytes(source.encode())

    def test_invalid_source(self):
        for text in ('x: {zuby: 96, zuby: 97}', 'x: {<<: {a: 1}, <<: {b: 2}}', r'x: "Test\uD800"'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                Document.from_bytes(text.encode())

    def test_examples(self):
        files = sorted(EXAMPLES.glob("*.yaml"))
        self.assertTrue(ORIGINALS <= {f.stem for f in files})
        identical = lost = edits = saved = 0
        with tempfile.TemporaryDirectory() as tmp:
            for src in files:
                with self.subTest(file=src.name):
                    raw = src.read_bytes()
                    doc = Document.from_bytes(raw)
                    target = Path(tmp) / src.name
                    target.write_bytes(doc.to_bytes())
                    self.assertEqual(raw, target.read_bytes())
                    saved += 1

                    # Control experiment. Do not treat lossy output as a save path.
                    rt = YAML(typ="rt")
                    rt.preserve_quotes = True
                    rt.width = 4096
                    rt.indent(mapping=2, sequence=4, offset=2)
                    buf = io.StringIO()
                    rt.dump(rt.load(doc.source), buf)
                    out = buf.getvalue()
                    identical += out.encode() == raw
                    missing = comments(doc.source) - comments(out)
                    lost += missing.total()
                    if missing:
                        print(src.name, "lost:", list(missing.elements()))

                    expected = yaml.safe_load(raw)
                    for i, part in enumerate(expected["stroj"].get("prvky", [])):
                        if type(part.get("zuby")) is int:
                            part["zuby"] *= 10
                            doc = doc.set_value(PARTS + [i, "zuby"], part["zuby"])
                            edits += 1
                    self.assertEqual(yaml.safe_load(doc.source), expected)
                    self.assertEqual(comments(raw.decode()), comments(doc.source))
        print(f"ruamel dump: {identical}/{len(files)} identical, {lost} full-line comments lost")
        print(f"Source saves: {saved}/{len(files)} identical, tooth counts edited: {edits}")
        self.assertGreater(edits, 0)

    def test_only_requested_bytes_change(self):
        raw = ('\ufeffstroj:\r\n  prvky:\r\n    - { id: k, zuby: 9, pozn: měřeno  dvakrát }   # 9\r\n').encode()
        doc = Document.from_bytes(raw)
        changed = doc.set_value(PARTS + [0, "zuby"], 10)
        self.assertEqual(changed.to_bytes(), raw.replace(b"zuby: 9", b"zuby: 10"))
        self.assertEqual(doc.to_bytes(), raw)

    def test_append_and_add(self):
        for eol in ("", "\n", "\r\n"):
            source = "x:\n  - { id: k, typ: kolo } # source" + eol
            doc = Document.from_bytes(source.encode())
            doc = doc.set_value(["x", 0, "zuby"], 60)
            doc = doc.append_item(["x"], {"id": "p", "pozn": 'a: "b" # c'})
            self.assertTrue(doc.source.startswith(source.replace("kolo }", "kolo, zuby: 60 }")))
            self.assertEqual(yaml.safe_load(doc.source)["x"][1]["pozn"], 'a: "b" # c')
            self.assertEqual(doc.source.endswith("\n"), bool(eol))

    def test_append_after_block_mapping(self):
        raw = b"x:\n  - id: a\n    typ: kolo # note\n# next\ny: 1\n"
        doc = Document.from_bytes(raw).append_item(["x"], {"id": "b"})
        self.assertEqual(doc.to_bytes(), raw.replace(b"# next", b'  - { id: "b" }\n# next'))

    def test_unsafe_append_is_rejected(self):
        for source in ("x: [{ id: a }]\n", "x:\n  - id: a\n    pozn: |\n      source\n",
                       "x:\n  - id: a\n    pozn: >\n      source\n"):
            with self.subTest(source=source):
                doc = Document.from_bytes(source.encode())
                with self.assertRaises(ValueError):
                    doc.append_item(["x"], {"id": "b"})
                self.assertEqual(doc.source, source)

    def test_unsafe_replacements_are_rejected(self):
        for source in ("x: first\n  second\n", "x: >\n  note\n", "x: [a, b]", "a: &z 10\nx: *z\n"):
            with self.subTest(source=source):
                doc = Document.from_bytes(source.encode())
                with self.assertRaises(ValueError):
                    doc.set_value(["x"], 9)


if __name__ == "__main__":
    unittest.main()
