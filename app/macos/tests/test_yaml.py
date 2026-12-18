"""Run with the bundled interpreter. All writes go to a temporary directory."""
import io
import os
import shutil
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
from yaml_merge import load_model_file

EXAMPLES = APP.parents[1] / "examples"
ORIGINALS = {"cech-1525", "italske-vezni", "orloj-astrolab", "praga-orloj-taborsky",
             "praga-orloj", "ukazka-jednoduchy", "vezni-jici-bici", "vezni-pocitadlo"}
PARTS = ["stroj", "prvky"]


def comments(text):
    return Counter(s.strip() for s in text.splitlines() if s.lstrip().startswith("#"))


class SourceTests(unittest.TestCase):
    def test_scalar_tags_reject_collections(self):
        for value in ("!!int {=: 96, =: 0}", "!!int {=: 96, bad: !!int invalid}",
                      "!!int {=: 96, a: &r [*r]}", "!!str {=: text}", "!!int [96]"):
            for fields in (f"zuby: {value}", f"<<: {{zuby: {value}}}, zuby: 96",
                           f"<<: [{{zuby: 96}}, {{zuby: {value}}}]"):
                source = f"wheel:\n  {{{fields}}}\n"
                for parse in (load_model, lambda s: Document.from_bytes(s.encode())):
                    with self.subTest(fields=fields, parser=parse.__name__):
                        with self.assertRaisesRegex(ValueError, "Expected a scalar for !!.* on line 2"):
                            parse(source)
        self.assertEqual(load_model("zuby: !!int 96"), {"zuby": 96})

    def test_tagged_scalar_diagnostics(self):
        for tag, value in (("timestamp", "invalid"), ("timestamp", "2026-02-31"),
                           ("bool", "invalid"), ("int", '""'), ("float", '""')):
            source = f"wheel:\n  <<:\n    zuby: !!{tag} {value}\n  zuby: 96\n"
            for parse in (load_model, lambda s: Document.from_bytes(s.encode())):
                with self.subTest(tag=tag, value=value, parser=parse.__name__):
                    with self.assertRaisesRegex(ValueError, f"Invalid !!{tag} on line 3"):
                        parse(source)

    def test_file_loader_preserves_exceptions(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.yaml"
            path.write_text("zuby: !!int {}\n")
            with self.assertRaisesRegex(ValueError, "Expected a scalar for !!int on line 1"):
                load_model_file(path)
            path.write_text("incomplete: [\n")
            with self.assertRaises(yaml.YAMLError):
                load_model_file(path)

    def test_equals_key(self):
        for fields, expected in (("=: 1", 1), ('"=": 1', 1),
                                 ('<<: [{=: 1}, {"=": 2}]', 1),
                                 ('<<: {"=": 1}, =: 2', 2)):
            source = f"x: {{{fields}}}\n"
            with self.subTest(fields=fields):
                self.assertEqual(load_model(source), {"x": {"=": expected}})
                self.assertEqual(Document.from_bytes(source.encode()).to_bytes(), source.encode())
        self.assertEqual(load_model("&key =: 1\ncopy: *key"), {"=": 1, "copy": "="})
        for fields in ('=: 1, "=": 2', '"=": 1, =: 2'):
            with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, "Duplicate key '=' on line 1"):
                load_model(f"x: {{{fields}}}")

    def test_equals_key_alias_from_merge(self):
        for merge in ("{&k =: 1}", "[{&k =: 1}]"):
            source = f"x: {{<<: {merge}, pozn: *k}}\n"
            with self.subTest(merge=merge):
                expected = {"x": {"=": 1, "pozn": "="}}
                self.assertEqual(load_model(source), expected)
                self.assertEqual(YAML(typ="rt").load(source), expected)
                self.assertEqual(Document.from_bytes(source.encode()).to_bytes(), source.encode())

    def test_equals_value_alias_as_key(self):
        for fields in ("pozn: &k =, *k : 1",
                       "pozn: &k =, <<: {*k : 1}",
                       "<<: {pozn: &k =}, *k : 1",
                       "<<: [{pozn: &k =}], *k : 1",
                       "<<: [{pozn: &k =}, {*k : 1}]",
                       "<<: {<<: {pozn: &k =}}, *k : 1"):
            source = f"x: {{{fields}}}\n"
            with self.subTest(fields=fields):
                self.assertEqual(load_model(source), {"x": {"pozn": "=", "=": 1}})
                self.assertEqual(Document.from_bytes(source.encode()).to_bytes(), source.encode())

        # A later key can refer to an anchor outside the mapping being read.
        source = "values: [&k =]\nx: {*k : 1}\n"
        self.assertEqual(load_model(source), {"values": ["="], "x": {"=": 1}})

    def test_equals_alias_scope(self):
        for fields in ('*k : 1, "=": 2', '"=": 2, *k : 1'):
            with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, "Duplicate key '='"):
                load_model(f"x: {{<<: {{pozn: &k =}}, {fields}}}")

        # An unrelated '=' used only as a value must keep its original tag.
        for fields in ("pozn: =", "pozn: &v =, copy: *v"):
            with self.subTest(fields=fields), self.assertRaises(yaml.YAMLError):
                load_model(f"x: {{=: 1, {fields}}}")
        self.assertEqual(load_model('pozn: "="'), {"pozn": "="})

    def test_duplicate_key_lines(self):
        for origin, key in (("{pozn: &k =}", "="), ("[{&k =: 0}]", "="),
                            ('{pozn: &k "="}', "="), ("{pozn: &k material}", "material")):
            literal = f'"{key}"'
            for first, second in ((literal, "*k"), ("*k", literal), ("*k", "*k")):
                # The second value starts one line below its key.
                source = f"x:\n  <<: {origin}\n  {first} : 1\n  {second} :\n    2\n"
                for parse in (load_model, lambda s: Document.from_bytes(s.encode())):
                    with self.subTest(source=source, parser=parse.__name__):
                        with self.assertRaisesRegex(ValueError, f"^Duplicate key {key!r} on line 4$"):
                            parse(source)

        # A later use of the same anchor must not move this diagnostic.
        source = "name: &k material\nx: {material: 1,\n    *k : 2}\ny: {*k : 3}\n"
        with self.assertRaisesRegex(ValueError, "Duplicate key 'material' on line 3$"):
            load_model(source)
        with self.assertRaisesRegex(ValueError, "Duplicate merge key on line 4$"):
            load_model("base: {&k <<: {}}\nx:\n  <<: {}\n  *k : {}\n")

    def test_merge_sources(self):
        for value in ("{zuby: 96, zuby: 97}", "[{zuby: 96, zuby: 97}]",
                      "[{id: a}, {<<: {zuby: 96, zuby: 97}}]", "{<<: {}, <<: {}}"):
            text = f"x: {{<<: {value}}}"
            with self.subTest(value=value):
                for parse in (load_model, lambda s: Document.from_bytes(s.encode())):
                    with self.assertRaisesRegex(ValueError, "Duplicate"):
                        parse(text)

    def test_shadowed_values_must_be_readable(self):
        for value in ("!!int invalid", '!!timestamp "2026-02-31"', r'"\uD800"',
                      "{<<: 14}", "[{zuby: !!int invalid}]", "{id: a, id: b}"):
            for fields in (f"<<: {{zuby: {value}}}, zuby: 96",
                           f"<<: [{{zuby: 96}}, {{zuby: {value}}}]"):
                source = f"x: {{{fields}}}"
                with self.subTest(source=source):
                    for parse in (load_model, lambda s: Document.from_bytes(s.encode())):
                        with self.assertRaises(ValueError):
                            parse(source)
        # A readable but schema-invalid inherited count may be overridden.
        for fields in ("<<: {zuby: 0}, zuby: 96", "<<: [{zuby: 96}, {zuby: 0}]"):
            source = f"x: {{{fields}}}"
            self.assertEqual(load_model(source)["x"], {"zuby": 96})
            self.assertEqual(Document.from_bytes(source.encode()).to_bytes(), source.encode())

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
x: {<<: &sources [*wheel, *other]}
y: {<<: [*other, *wheel]}
z: {<<: *sources}
"""
        model = load_model(source)
        self.assertEqual(model["x"], {"zuby": 96, "a": 1})
        self.assertEqual(model["y"], {"zuby": 97, "a": 2})
        self.assertEqual(model["z"], model["x"])
        self.assertEqual(model["base"], {"zuby": 95, "a": 0})
        self.assertEqual(model, YAML(typ="rt").load(source))

    def test_merge_input_types(self):
        for source in ("x: {<<: null}", "x: {<<: 96}", "x: {<<: [{zuby: 96}, 97]}"):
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

    def test_yaml_diagnostics_in_tools(self):
        # Exercise the real check.py without editing the repository's examples.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("tools", "schema"):
                shutil.copytree(EXAMPLES.parent / folder, root / folder,
                                ignore=shutil.ignore_patterns("__pycache__"))
            (root / "examples").mkdir()
            src = root / "examples/vezni-pocitadlo.yaml"
            tower = (EXAMPLES / src.name).read_text()

            def run(tool, *args):
                return subprocess.run([sys.executable, "-IB", root / "tools" / tool, *args],
                                      cwd=root, capture_output=True, text=True, timeout=15)

            def check_fields(target, fields, reason, line_offset=0):
                self.assertIn(target, tower)
                src.write_text(tower.replace(target, fields, 1))
                commands = [("check.py", ["--keep=out"]), ("terse.py", [src]),
                            ("render_svg.py", [src, root / "tower.svg"])]
                if reason:
                    commands.append(("periody.py", [src]))
                    for view in ("front", "dial", "prehled"):
                        commands.append((f"render_{view}.py", [src, root / "tower.svg"]))
                for tool, args in commands:
                    with self.subTest(fields=fields, tool=tool):
                        result = run(tool, *args)
                        if reason:
                            self.assertEqual(result.returncode, 1)
                            path = src.relative_to(root) if tool == "check.py" else src
                            line = tower[:tower.index(target)].count("\n") + 1 + line_offset
                            self.assertTrue(result.stderr.startswith(f"YAML {path}: {reason}"), result.stderr)
                            self.assertTrue(result.stderr.rstrip().endswith(f"on line {line}"), result.stderr)
                            self.assertNotIn("Traceback", result.stderr)
                        else:
                            self.assertEqual(result.returncode, 0, result.stderr)

            for fields, reason in (("<<: {zuby: 96, zuby: 0}", "Duplicate"),
                                   ("<<: [{zuby: 96, zuby: 0}]", "Duplicate"),
                                   ("<<: {zuby: !!int invalid}, zuby: 96", "Invalid !!int"),
                                   ("<<: &self {<<: *self}", "Cyclic"),
                                   ("zuby: !!int {=: 96, =: 0}", "Expected a scalar for !!int"),
                                   ("<<: {zuby: !!int {=: 96, bad: !!int invalid}}, zuby: 96",
                                    "Expected a scalar for !!int"),
                                   ("<<: {zuby: !!timestamp invalid}, zuby: 96", "Invalid !!timestamp"),
                                   ("<<: {zuby: !!bool invalid}, zuby: 96", "Invalid !!bool"),
                                   ('<<: {zuby: !!int ""}, zuby: 96', "Invalid !!int"),
                                   ("<<: [{zuby: 96}, {zuby: 0}]", None)):
                check_fields("zuby: 96", fields, reason)
            for fields in ("=: 1", "<<: {&k =: 1}, pozn: *k", "<<: [{&k =: 1}], pozn: *k",
                           "<<: {pozn: &k =}, *k : 1", "<<: [{pozn: &k =}], *k : 1"):
                check_fields("typ: klecovy-ram", f"typ: klecovy-ram, {fields}", None)
            check_fields("typ: klecovy-ram", 'typ: klecovy-ram, =: 1, "=": 2', "Duplicate key '='")
            for keys in ('"=": 1,\n    *k : 2', '*k : 1,\n    "=": 2'):
                fields = "typ: klecovy-ram,\n    <<: {pozn: &k =},\n    " + keys
                check_fields("typ: klecovy-ram", fields, "Duplicate key '='", line_offset=3)

            # A linked file outside the examples glob must name its own line.
            linked = src.parent / "part" / "ukazka-rozvod.yaml"
            linked.parent.mkdir()
            linked.write_text("stroj:\n  zuby: !!int invalid\n")
            model = (EXAMPLES / "ukazka-planetova.yaml").read_text()
            src.write_text(model.replace(linked.name, "part/" + linked.name))
            for tool, args in (("check.py", ["--keep=out"]), ("periody.py", ["--check", src])):
                with self.subTest(tool=tool, linked=linked.name):
                    result = run(tool, *args)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(f"{linked.name}: Invalid !!int on line 2", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)

    def test_standalone_imports(self):
        example = EXAMPLES / "ukazka-planetova.yaml"
        for tool in ("terse.py", "periody.py"):
            args = [EXAMPLES.parent / "tools" / tool, example]
            expected = subprocess.check_output([sys.executable, "-B", *args], timeout=15)
            for flags, env in (("-IB", {}), ("-PB", {}), ("-B", {"PYTHONSAFEPATH": "1"})):
                with self.subTest(tool=tool, flags=flags):
                    out = subprocess.check_output([sys.executable, flags, *args],
                                                  env={**os.environ, **env}, timeout=15)
                    self.assertEqual(out, expected)
        # The layer B parser must still work without site-packages.
        for option in ("--canon", "--parse"):
            out = subprocess.check_output([sys.executable, "-IBS", EXAMPLES.parent / "tools/terse.py",
                                           option, "96/12 - 90/12-Kk30"], timeout=15)
            self.assertTrue(out)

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
