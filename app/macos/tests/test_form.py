"""Exercise the same form requests that the Swift document sends."""
import sys
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP / "core"))
from model_yaml import load_model
import api
from form import handle_form, rows, display

EXAMPLES = APP.parents[1] / "examples"
BLANK = '''horonotace: "0.1"
hlavicka:
  nazev: ""
stroj:
  ustroji: []
  prvky: []
  hridele: []
  vazby: []
'''


def inspect(text, lang="cs"):
    return handle_form(dict(op="inspect", text=text, lang=lang))


def apply(text, path, values=None, action="save", line=""):
    result = handle_form(dict(op="edit", text=text, change=dict(
        path=path, action=action, values=values or {}, line=line)))
    if result["issues"]:
        raise ValueError(result["issues"])
    return result["text"]


def build_simple():
    source = BLANK
    for path, kind, values in rows(load_model((EXAMPLES / "ukazka-jednoduchy.yaml").read_text())):
        if path.split("/")[-1].isdigit():
            path = path.rsplit("/", 1)[0]
        source = apply(source, path, {k: display(v) for k, v in values.items()})
    return source


class FormTests(unittest.TestCase):
    def test_from_blank(self):
        source = build_simple()
        expected = (EXAMPLES / "ukazka-jednoduchy.yaml").read_text()
        self.assertEqual(load_model(source), load_model(expected))
        self.assertFalse(inspect(source)["issues"])
        self.assertEqual(api.render(source, "C"), api.render(expected, "C"))
        self.assertEqual(api.to_linear(source), api.to_linear(expected))

    def test_all_examples(self):
        for file in sorted(EXAMPLES.glob("*.yaml")):
            with self.subTest(file=file.name):
                text = file.read_bytes().decode()
                data = inspect(text)
                self.assertFalse(data["issues"])
                self.assertTrue(data["records"])
                self.assertEqual(apply(text, "hlavicka"), text)
                changed = apply(text, "hlavicka", {"nazev": "Zkouška: #1"})
                self.assertEqual(load_model(changed)["hlavicka"]["nazev"], "Zkouška: #1")
                for line in text.splitlines():
                    if line.lstrip().startswith("#"):
                        self.assertIn(line, changed)

    def test_rename_and_validate(self):
        text = (EXAMPLES / "cech-1525.yaml").read_text()
        record = next(r for r in inspect(text)["records"] if r["values"].get("id") == "ukazatel-slunce")
        changed = apply(text, record["path"], {"id": "sun"})
        self.assertFalse(inspect(changed)["issues"])
        self.assertNotIn("ukazatel-slunce", str(load_model(changed)))
        with self.assertRaises(ValueError):
            apply(text, record["path"], {"id": "ukazatel-mesic"})
        with self.assertRaises(ValueError):
            apply(text, record["path"], action="remove")
        bad = apply(BLANK, "stroj/ustroji", {"typ": "pohon"})
        with self.assertRaisesRegex(ValueError, "ustroji"):
            apply(bad, "stroj/prvky", {"typ": "kolo", "ustroji": "missing"})
        with self.assertRaisesRegex(ValueError, "zuby"):
            apply(bad, "stroj/prvky", {"typ": "kolo", "zuby": "-1"})

    def test_edit_tooth_counts_with_evidence(self):
        count = 0
        for file in sorted(EXAMPLES.glob("*.yaml")):
            source = file.read_text()
            for record in inspect(source)["records"]:
                if "zuby" not in record["values"]:
                    continue
                count += 1
                with self.subTest(file=file.name, path=record["path"]):
                    updated = apply(source, record["path"], {
                        "zuby": "101", "zuby_nejistota": "1", "doklad": "catalogue #3"})
                    expected = load_model(source)
                    index = int(record["path"].split("/")[-1])
                    expected["stroj"]["prvky"][index].update(zuby=101, zuby_nejistota=1, doklad="catalogue #3")
                    self.assertEqual(load_model(updated), expected)
        self.assertGreater(count, 0)

    def test_linear_insert_is_additive(self):
        line = "96/12-96/12-90/12-Kk30-Ko"
        source = (EXAMPLES / "ukazka-jednoduchy.yaml").read_text()
        for _ in range(2):
            updated = apply(source, "", action="linear", line=line)
            before, after = load_model(source), load_model(updated)
            self.assertEqual(before["hlavicka"], after["hlavicka"])
            for key, items in before["stroj"].items():
                if isinstance(items, list):
                    self.assertEqual(items, after["stroj"][key][:len(items)])
            self.assertFalse(inspect(updated)["issues"])
            source = updated
        with self.assertRaises(ValueError):
            apply(source, "", action="linear", line="??")

    def test_optional_fields_and_lists(self):
        source = "\ufeff# note\r\n" + BLANK.replace("\n", "\r\n")
        source = apply(source, "hlavicka", {"typ": "stolni", "pozn": "ano", "autor": "Tom"})
        source = apply(source, "hlavicka", {"pozn": ""})
        for i in ("první", "druhý"):
            source = apply(source, "reference", {"reference": i})
        source = apply(source, "reference/0", action="down")
        self.assertEqual(load_model(source)["reference"], ["druhý", "první"])
        source = apply(source, "reference/1", action="remove")
        source = apply(source, "reference/0", action="remove")
        self.assertEqual(load_model(source)["reference"], [])
        self.assertTrue(source.startswith("\ufeff# note\r\n"))
        self.assertNotIn("\n", source.replace("\r\n", ""))
        self.assertNotIn("pozn", source)
        self.assertEqual(load_model(source)["hlavicka"]["autor"], "Tom")

    def test_dictionary_and_diagnostics(self):
        en = inspect(BLANK, "en")
        fields = {item["key"]: item for item in en["fields"]["prvek"]}
        self.assertIn("buben", fields["typ"]["options"])
        self.assertIn("hlavni", fields["role"]["options"])
        self.assertEqual(fields["role"]["labels"]["hlavni"], "great wheel")
        self.assertIn("kotvovy", fields["druh"]["options"])
        self.assertNotEqual(fields["typ"]["help"], inspect(BLANK)["fields"]["prvek"][1]["help"])
        self.assertTrue(inspect("stroj: {}")["issues"])
        self.assertTrue(inspect("stroj: {prvky: 4}")["issues"])

    def test_edit_reference_and_repair_duplicate(self):
        source = apply(BLANK, "reference", {"reference": "archive #2"})
        self.assertEqual(apply(source, "reference/0"), source)
        changed = apply(source, "reference/0", {"reference": "archive #3"})
        self.assertEqual(load_model(changed)["reference"], ["archive #3"])
        self.assertEqual(load_model(apply(changed, "reference/0", action="remove"))["reference"], [])
        broken = BLANK.replace("prvky: []", "prvky: [{id: a, typ: kolo}, {id: a, typ: kolo}]")
        broken = broken.replace("hridele: []", "hridele: [{id: h, nese: [a]}]")
        self.assertTrue(inspect(broken)["issues"])
        repaired = apply(broken, "stroj/prvky/1", {"id": "b"})
        self.assertFalse(inspect(repaired)["issues"])
        self.assertIn("nese: [a]", repaired)
        renamed = apply(repaired, "stroj/prvky/0", {"id": "c"})
        self.assertEqual(load_model(renamed)["stroj"]["hridele"][0]["nese"], ["c"])

    def test_comments_reorder_nested_and_multiline(self):
        source = apply(BLANK, "stroj/ustroji", {"typ": "pohon", "pozn": "a\nb"})
        source = apply(source, "stroj/ustroji", {"typ": "krok"})
        source = source.replace("id: krok}", "id: krok}  # original")
        self.assertIn("# original", source)
        with self.assertRaises(ValueError):
            apply(source, "stroj/ustroji/1", action="remove")
        moved = apply(source, "stroj/ustroji/0", action="down")
        self.assertIn("id: krok}  # original", moved)
        self.assertEqual(load_model(moved)["stroj"]["ustroji"][1]["pozn"], "a\nb")
        with self.assertRaisesRegex(ValueError, "anchors"):
            apply(BLANK.replace("stroj:", "stroj: &clock"), "hlavicka", {"nazev": "X"})
        dial = apply(BLANK, "stroj/prvky", {"typ": "cifernik", "sablona": "prstence"})
        path = "stroj/prvky/0/prstence"
        ring = apply(dial, path, {"druh": "hodiny", "pocet": "12"})
        mark = apply(ring, path + "/0/znacky", {"u": "3", "druh": "bod"})
        self.assertEqual(inspect(mark)["records"][-1]["values"]["druh"], "bod")

    def test_localized_schema_errors(self):
        broken = BLANK.replace("prvky: []", "prvky: [{id: a, typ: kolo, zuby: 0}]")
        self.assertIn("Nejmenší", inspect(broken)["issues"][0]["message"])
        self.assertIn("minimum", inspect(broken, "en")["issues"][0]["message"])


if __name__ == "__main__":
    unittest.main()
