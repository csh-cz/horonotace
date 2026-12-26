"""Exercise the same form requests that the Swift document sends."""
import json
import sys
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP / "core"))
from model_yaml import load_model
import api
import notation
import render_svg
import symboly
import web_form
from form import handle_form, rows, display, field_specs, fields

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


class WebFormTests(unittest.TestCase):
    def request(self, op, lang, **args):
        return json.loads(web_form.request(json.dumps(dict(op=op, lang=lang, **args))))

    def test_starters_render_in_both_languages(self):
        for lang in ("cs", "en"):
            for counts in (None, [72, 12]):
                text = self.request("new", lang, name="Čas #1: 12", teeth=counts)["text"]
                self.assertEqual(api.validate_text(text, lang)[0], [])
                model = load_model(text)
                self.assertEqual(model["hlavicka"]["nazev"], "Čas #1: 12")
                machine = model["stroj"]
                self.assertEqual([p["zuby"] for p in machine["prvky"]], counts or [])
                self.assertEqual(len(machine["hridele"]), 2 if counts else 0)
                self.assertEqual(len(machine["vazby"]), 1 if counts else 0)
                for layer in ("C", "E"):
                    self.assertIn("<svg", api.render(text, layer, lang, editor=True))
            for invalid in ([0, 12], [12, -1], [1.5, 6], [True, 1], []):
                result = self.request("new", lang, name="Test", teeth=invalid)
                self.assertNotIn("text", result)

    def test_catalogue_types_can_be_added_without_other_fields(self):
        for lang, ui in (("cs", "en"), ("en", "cs")):
            text = self.request("new", lang, name="Test")["text"]
            options = next(f["options"] for f in self.request("inspect", ui, text=text)["fields"]["prvek"]
                           if f["key"] == "typ")
            for slug, *_ in symboly.SYM:
                with self.subTest(lang=lang, slug=slug):
                    value = slug if lang == "cs" else notation.VALUES["prvek", "typ"][slug]
                    self.assertIn(value, options)
                    change = dict(action="save", path="stroj/prvky", values={"typ": value})
                    result = self.request("edit", ui, text=text, change=change)
                    self.assertEqual(result["issues"], [])
                    text = result["text"]
            parts = load_model(text)["stroj"]["prvky"]
            self.assertEqual([part["typ"] for part in parts], [row[0] for row in symboly.SYM])
            self.assertEqual(len({part["id"] for part in parts}), len(parts))
            self.assertEqual(api.validate_text(text, lang)[0], [])

    def test_all_examples_use_document_values_and_ui_labels(self):
        for folder, english in ((EXAMPLES, False), (EXAMPLES / "en", True)):
            for path in folder.glob("*.yaml"):
                for lang in ("cs", "en"):
                    with self.subTest(path=path.name, english=english, lang=lang):
                        data = self.request("inspect", lang, text=path.read_text())
                        self.assertEqual(data["issues"], [])
                        self.assertEqual(data["english"], english)
                        self.assertTrue(data["records"])
                        link = next(f for f in data["fields"]["vazba"] if f["key"] == "typ")
                        value = "mesh" if english else "zaber"
                        self.assertIn(value, link["options"])
                        self.assertEqual(link["labels"][value], "mesh" if lang == "en" else "záběr")


class FormTests(unittest.TestCase):
    def test_evidence_suggestions_follow_the_document_and_allow_free_text(self):
        for folder, key, expected in ((EXAMPLES, "doklad", ["výkres", "popis", "předmět", "fotografie", "výkres, list 3"]),
                                      (EXAMPLES / "en", "evidence", ["drawing", "description", "object", "photograph",
                                                                     "drawing, sheet 3"])):
            text = (folder / "ukazka-prehled.yaml").read_text()
            for ui in ("en", "cs"):
                result = inspect(text, ui)
                for kind in ("prvek", "hridel", "ustroji", "vazba"):
                    field = next(f for f in result["fields"][kind] if f["sourceKey"] == key)
                    self.assertEqual(field["options"], expected)
            for value in (expected[-1], "Archiv, fol. 2"):
                edited = apply(text, "stroj/vazby/0", {"doklad": value})
                self.assertIn(f'{key}: "{value}"', edited)
                self.assertFalse(inspect(edited)["issues"])

    def test_controlled_choices_match_schema_in_both_languages(self):
        enums = {(kind, key): set(spec["enum"])
                 for kind, group in field_specs().items()
                 for key, (spec, _) in group.items() if "enum" in spec}
        self.assertEqual(enums, {slot: set(notation.VALUES[slot]) for slot in notation.CLOSED_SLOTS})
        for lang in ("cs", "en"):
            for english in (False, True):
                groups = fields(lang, english)
                self.assertEqual(groups["reference"][0]["sourceKey"], "references" if english else "reference")
                for kind, group in groups.items():
                    for field in group:
                        slot = kind, field["key"]
                        if slot in notation.VALUES:
                            words = notation.VALUES[slot]
                            expected = set(words.values() if english else words)
                            self.assertEqual(set(field["options"]), expected, (lang, english, slot))

    def test_carrier_variants_and_closing_mesh_in_inspection(self):
        def calculations(name):
            source = (APP.parents[1] / "tools/fixtures" / (name + ".yaml")).read_text()
            result = inspect(source, "en")
            self.assertEqual(result["issues"], [])
            return result["calculations"]

        def fixed_frame(name, arbor):
            report = calculations(name)
            self.assertFalse(report["warnings"])
            return next(row["value"] for group in report["sections"]
                        if group["title"] == "Revolution time in the fixed frame"
                        for row in group["rows"] if row["label"] == arbor)

        nested = fixed_frame("nested", "h-b")
        self.assertCountEqual([v.split(" (")[0] for v in nested.split(" or ")], ["1440/37 min", "288/7 min"])
        self.assertEqual(fixed_frame("rolling", "h-a"), "12 h")
        self.assertEqual(fixed_frame("moving-sun", "h-a"), "6 h")
        self.assertEqual(fixed_frame("rolling-pair", "h-b"), "1 d")
        self.assertEqual(fixed_frame("idler", "h-b"), "1 d")
        self.assertIn("inconsistent directions in a closed train", calculations("cycle")["warnings"][0])

    def test_drum_period_edit_on_a_nested_carrier(self):
        source = (APP.parents[1] / "tools/fixtures/nested-drum.yaml").read_text()
        for period in (None, "4 h", "1 h"):
            if period:
                source = apply(source, "stroj/hridele/3", {"perioda": period})
            result = inspect(source, "en")
            self.assertFalse(result["issues"])
            report = result["calculations"]
            self.assertEqual(bool(report["warnings"]), period == "4 h")
            runs = next(s for s in report["sections"] if s["title"] == "Running time")
            self.assertEqual(runs["rows"], [dict(label="drum", value="6 h")])

    def test_arm_edit_conflicts_with_a_direction_inferred_without_teeth(self):
        source = (APP.parents[1] / "tools/fixtures/rolling-pair.yaml").read_text()
        conflict = apply(source, "stroj/hridele/1", {"smysl": "po-smeru"})
        self.assertIn("smysl otáčení", inspect(conflict)["calculations"]["warnings"][0])
        corrected = apply(conflict, "stroj/hridele/1", {"smysl": "proti-smeru"})
        self.assertFalse(inspect(corrected)["calculations"]["warnings"])

    def test_carrier_sense_in_an_edited_model(self):
        source = (APP.parents[1] / "tools/fixtures/carrier.yaml").read_text()
        original = inspect(source)
        self.assertEqual(original["issues"], [])
        self.assertIn("24/13 h", str(original["calculations"]))
        self.assertIn("24/11 h", str(original["calculations"]))
        fixed = apply(source, "stroj/hridele/1", {"smysl": "po-smeru"})
        report = inspect(fixed)["calculations"]
        self.assertFalse(report["warnings"])
        self.assertNotIn(" nebo ", str(report))
        conflict = apply(fixed, "stroj/hridele/3", {"smysl": "po-smeru"})
        self.assertIn("smysl otáčení", inspect(conflict)["calculations"]["warnings"][0])

    def test_estimate_warning_follows_form_edits(self):
        source = (APP.parents[1] / "tools/fixtures/nested-drum.yaml").read_text()
        original = inspect(source)["calculations"]
        for path in ("stroj/hridele/1", "stroj/vazby/0", "stroj/ustroji/0"):
            with self.subTest(path=path):
                change = dict(action="save", path=path, values={"jistota": "predpoklad"})
                proposed = handle_form(dict(op="edit", text=source, lang="cs", change=change))
                self.assertFalse(proposed["issues"])
                report = proposed["calculations"]
                self.assertEqual(report["warnings"], ["Výpočet používá jmenovité hodnoty včetně odhadů."])
                self.assertEqual(report["sections"], original["sections"])
                self.assertEqual(inspect(proposed["text"])["calculations"], report)
                restored = apply(proposed["text"], path, {"jistota": "dolozeno"})
                self.assertEqual(inspect(restored)["calculations"], original)

    def test_loose_endpoints_follow_form_changes(self):
        source = (APP.parents[1] / "tools/fixtures/loose-endpoints.yaml").read_text()
        expected = inspect(source, "en")["calculations"]
        self.assertIn("drive → output", str(expected))
        for index in (1, 2):
            path = f"stroj/prvky/{index}"
            change = dict(action="save", path=path, values={"ustroji": "strike"})
            proposal = handle_form(dict(op="edit", text=source, lang="en", change=change))
            self.assertFalse(proposal["issues"])
            self.assertNotIn("Train ratio", str(proposal["calculations"]))
            self.assertEqual(inspect(proposal["text"], "en")["calculations"], proposal["calculations"])
            restored = apply(proposal["text"], path, {"ustroji": "going"})
            self.assertEqual(inspect(restored, "en")["calculations"], expected)

    def test_loose_pinion_in_inspection_and_coupling_edit(self):
        source = (EXAMPLES / "vezni-jici-bici.yaml").read_text()
        source = source.replace('perioda: "1 h"', '').replace('perioda: "1 min"', '')
        source = source.replace('id: p-stredni,', 'id: p-stredni, ulozeni: volne,')
        result = inspect(source, "en")
        self.assertFalse(result["issues"])
        self.assertNotIn("3600 beats/h", str(result["calculations"]))
        self.assertNotIn("h-barrel-j → h-krokove", str(result["calculations"]))
        mesh = dict(action="save", path="stroj/vazby",
                    values=dict(typ="zaber", z="p-stredni", do="stredni-kolo"))
        invalid = handle_form(dict(op="edit", text=source, lang="en", change=mesh))
        self.assertFalse(invalid["issues"])
        self.assertEqual(invalid["calculations"]["sections"], [])
        self.assertIn("same arbor (h-stredni)", invalid["calculations"]["warnings"][0])
        self.assertEqual(inspect(invalid["text"], "en")["calculations"], invalid["calculations"])
        change = dict(action="save", path="stroj/vazby",
                      values=dict(typ="spojka", druh="pevna", z="p-stredni", do="stredni-kolo"))
        proposal = handle_form(dict(op="edit", text=source, lang="en", change=change))
        self.assertFalse(proposal["issues"])
        self.assertIn("3600 beats/h", str(proposal["calculations"]))
        self.assertEqual(inspect(proposal["text"], "en")["calculations"], proposal["calculations"])

    def test_fixed_coupling_edit_preserves_train_ratios(self):
        source = (EXAMPLES / "vezni-jici-bici.yaml").read_text()
        change = dict(action="save", path="stroj/vazby",
                      values=dict(typ="spojka", druh="pevna", z="p-stredni", do="stredni-kolo"))
        proposed = handle_form(dict(op="edit", text=source, lang="en", change=change))
        self.assertFalse(proposed["issues"])
        self.assertIn(change["values"], load_model(proposed["text"])["stroj"]["vazby"])
        self.assertEqual(proposed["calculations"], inspect(source, "en")["calculations"])
        self.assertEqual(proposed["calculations"], inspect(proposed["text"], "en")["calculations"])

    def test_candidate_calculations(self):
        source = (EXAMPLES / "vezni-jici-bici.yaml").read_text()
        original = inspect(source, "en")
        self.assertIn("3600 beats/h", str(original["calculations"]))
        decimal = source.replace("zuby: 96", "zuby: 96.0", 1)
        integral = inspect(decimal, "en")
        self.assertEqual(integral["issues"], [])
        self.assertEqual(integral["calculations"], original["calculations"])
        self.assertEqual(api.to_linear(source), api.to_linear(decimal))
        self.assertEqual(api.render(source, "C"), api.render(decimal, "C"))
        values = next(r["values"] for r in integral["records"] if r["values"].get("id") == "hlavni-kolo-j")
        self.assertEqual(values["zuby"], "96.0")
        wheel = next(r for r in original["records"] if r["values"].get("id") == "hlavni-kolo-j")
        change = dict(action="save", path=wheel["path"], values={"zuby": "97"})
        proposed = handle_form(dict(op="edit", text=source, lang="en", change=change))
        self.assertEqual(proposed["issues"], [])
        self.assertIn("7275/2 beats/h", str(proposed["calculations"]))
        self.assertEqual(proposed["calculations"], inspect(proposed["text"], "en")["calculations"])
        self.assertTrue(proposed["calculations"]["warnings"])
        change["values"]["zuby"] = "0"
        invalid = handle_form(dict(op="edit", text=source, lang="en", change=change))
        self.assertTrue(invalid["issues"])
        self.assertIsNone(invalid.get("calculations"))
        self.assertIsNone(inspect(source.replace("zuby: 96", "zuby: 0"))["calculations"])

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

    def test_sunset_scale_on_the_degree_ring(self):
        source = (EXAMPLES / "cech-1525.yaml").read_text()
        ring = next(r for r in inspect(source)["records"] if r["values"].get("druh") == "stupne")
        self.assertEqual(ring["values"]["stupnice_zapadu"], "true")
        plain = apply(source, ring["path"], {"stupnice_zapadu": "false"})
        self.assertNotIn('data-scale="sunset"', api.render(plain, "D"))
        restored = apply(plain, ring["path"], {"stupnice_zapadu": "true"})
        self.assertEqual(api.render(restored, "D"), api.render(source, "D"))
        self.assertEqual(api.render(plain, "C"), api.render(source, "C"))
        self.assertEqual(api.render(plain, "E"), api.render(source, "E"))

    def test_zodiac_rotation_updates_the_equinox_legend(self):
        source = (EXAMPLES / "cech-1525.yaml").read_text()
        zodiac = next(r for r in inspect(source)["records"] if r["values"].get("druh") == "zverokruh"
                      and r["values"].get("nahore") == "rak")
        changed = apply(source, zodiac["path"], {"nahore": "lev"})
        svg = api.render(changed, "D")
        self.assertIn('data-scale="sunset"', svg)
        self.assertNotIn("šipka u 18 pod XII", svg)
        restored = apply(changed, zodiac["path"], {"nahore": "rak"})
        self.assertEqual(api.render(restored, "D"), api.render(source, "D"))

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

    def test_identifiers_must_match_the_entire_value(self):
        source = apply(BLANK, "stroj/prvky", {"typ": "kolo", "id": "kolo", "zuby": "96"})
        source = apply(source, "stroj/prvky", {"typ": "kolo", "id": "male", "zuby": "24"})
        for ending in ("\n", "\r\n"):
            bad = "kolo" + ending
            for path, values in (("stroj/prvky", {"typ": "kolo", "id": bad}),
                                 ("stroj/prvky/1", {"id": bad}),
                                 ("stroj/ustroji", {"typ": "pohon", "id": bad}),
                                 ("stroj/hridele", {"id": bad, "nese": "male"})):
                with self.subTest(ending=ending, path=path):
                    with self.assertRaisesRegex(ValueError, "'id'"):
                        apply(source, path, values)
            broken = source.replace("id: male", "id: " + json.dumps(bad))
            for lang, hint in (("cs", "konce řádků"), ("en", "line breaks")):
                with self.subTest(ending=ending, lang=lang):
                    issues = inspect(broken, lang)["issues"]
                    self.assertEqual([i["path"] for i in issues], ["stroj/prvky/1/id"])
                    self.assertIn(hint, issues[0]["message"])
                    self.assertEqual(api.validate(load_model(broken), lang)[0], issues)
            repaired = apply(broken, "stroj/prvky/1", {"id": "male"})
            self.assertFalse(inspect(repaired)["issues"])
            self.assertEqual(load_model(repaired), load_model(source))

    def test_arbor_cannot_silently_switch_to_a_different_wheel(self):
        # A document can already contain an invalid ID that collides after trimming.
        source = BLANK.replace("prvky: []", 'prvky: [{id: kolo, typ: kolo, zuby: 96}, '
                               r'{id: "kolo\n", typ: kolo, zuby: 24}]')
        selected = next(r["values"]["id"] for r in inspect(source)["records"] if r["values"].get("zuby") == "24")
        self.assertEqual(selected, "kolo\n")
        for bad in (selected, "kolo\r\n", "kolo, kolo\n", "kolo\n, kolo"):
            with self.subTest(value=bad), self.assertRaisesRegex(ValueError, "nese"):
                apply(source, "stroj/hridele", {"nese": bad})
        fixed = apply(source, "stroj/prvky/1", {"id": "male"})
        added = apply(fixed, "stroj/hridele", {"nese": "kolo,  male "})
        renamed = apply(added, "stroj/prvky/1", {"id": "kolo-24"})
        self.assertEqual(load_model(renamed)["stroj"]["hridele"][0]["nese"], ["kolo", "kolo-24"])

    def test_element_type_diagnostics_and_recovery(self):
        path = "stroj/prvky/0"
        source = apply(BLANK, "stroj/prvky", {"id": "wheel", "typ": "kolo"})
        for value in ("Kolo", "kolo ", "část", "two words", "-wheel", "kolo\n"):
            invalid = source.replace("typ: kolo", "typ: " + json.dumps(value))
            for lang, hint in (("cs", "malá"), ("en", "lowercase")):
                with self.subTest(value=value, lang=lang):
                    problems = inspect(invalid, lang)["issues"]
                    self.assertEqual([i["path"] for i in problems], [path + "/typ"])
                    self.assertIn(hint, problems[0]["message"])
                    for text, where in ((source, path), (BLANK, "stroj/prvky")):
                        proposal = handle_form(dict(op="edit", text=text, lang=lang, change=dict(
                            path=where, action="save", values={"typ": value})))
                        self.assertNotIn("text", proposal)
                        self.assertEqual(proposal["issues"], [dict(path="typ", message=problems[0]["message"])])
            for valid in ("kolo", "moje-kolo", "24-hodin"):
                repaired = apply(invalid, path, {"typ": valid})
                self.assertFalse(inspect(repaired)["issues"])
                self.assertTrue(api.to_linear(repaired))
        # Invalid YAML types already have a schema error.
        self.assertEqual([i["path"] for i in inspect(source.replace("typ: kolo", "typ: 1"))["issues"]],
                         [path + "/typ"])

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

    def test_edit_all_published_models_in_their_source_language(self):
        for folder, name in ((EXAMPLES, "nazev"), (EXAMPLES / "en", "name")):
            paths = sorted(folder.glob("*.yaml"))
            self.assertEqual(len(paths), 15)
            for path in paths:
                with self.subTest(path=path):
                    source = path.read_text()
                    updated = apply(source, "hlavicka", {"nazev": "Updated"})
                    self.assertIn(name + ': "Updated"', updated)
                    self.assertFalse(inspect(updated, "en")["issues"])
                    expected = load_model(source)
                    expected["hlavicka"]["nazev"] = "Updated"
                    self.assertEqual(load_model(updated), expected)
                    self.assertEqual([x for x in source.splitlines() if not x.strip().startswith(name + ":")],
                                     [x for x in updated.splitlines() if not x.strip().startswith(name + ":")])

    def test_source_diagnostics_and_repairs_in_both_interfaces(self):
        for ui in ("en", "cs"):
            for value in ("loosee", "volne"):
                src = ('horonotace: "0.3"\nmovement: {elements: [{id: foo, type: wheel, '
                       f'mounting: {value}, teeth: 96' + '}]} # note\n')
                result = inspect(src, ui)
                self.assertEqual(result["issues"], api.validate_text(src, ui)[0])
                self.assertIsNone(result["calculations"])
                options = next(f for f in result["fields"]["prvek"] if f["key"] == "ulozeni")
                self.assertEqual(options["sourceKey"], "mounting")
                self.assertEqual(options["options"], ["fixed", "friction", "loose"])
                self.assertEqual(result["records"][2]["values"]["ulozeni"], value)
                fixed = apply(src, "stroj/prvky/0", {"ulozeni": "loose"})
                self.assertEqual(fixed, src.replace(value, '"loose"'))
                self.assertFalse(inspect(fixed, ui)["issues"])
                with self.assertRaisesRegex(ValueError, "loose"):
                    apply(fixed, "stroj/prvky/0", {"ulozeni": value})
                self.assertEqual(apply(fixed, "stroj/prvky/0", {"zuby": "97"}), fixed.replace("96", "97"))

    def test_english_edits_preserve_paths_comments_and_inscriptions(self):
        src = """horonotace: "0.3"
movement:
  elements:
    - {id: wheel, type: wheel, teeth: 96, extra: {type: clock}} # gear
    - {id: face, type: dial, rings: [{kind: inscription, texts: {aries: A, beran: B}}]} # dial
  arbors: [{id: shaft, carries: [wheel]}]
"""
        text = apply(src, "stroj/prvky/0", {"id": "gear"})
        self.assertIn("carries: [\"gear\"]", text)
        self.assertIn("extra: {type: clock}", text)
        text = apply(text, "stroj/prvky/1", action="up")
        self.assertLess(text.index("# dial"), text.index("# gear"))
        text = apply(text, "stroj/prvky/0/prstence/0", {"texty": "beran = B\naries = A"})
        self.assertIn("texts: {beran: B, aries: A}", text)
        text = apply(text, "stroj/prvky", {"typ": "pinion", "zuby": "12"})
        self.assertIn("type: pinion", text)
        text = apply(text, "stroj/prvky/2", action="remove")
        self.assertNotIn("pinion", text)
        self.assertFalse(inspect(text)["issues"])
        text = apply(text, "", action="linear", line="G: Wo2/96")
        self.assertIn("type: worm", text)
        self.assertIn("starts: 2", text)
        self.assertFalse(inspect(text)["issues"])

    def test_localized_schema_errors(self):
        broken = BLANK.replace("prvky: []", "prvky: [{id: a, typ: kolo, zuby: 0}]")
        self.assertIn("Nejmenší", inspect(broken)["issues"][0]["message"])
        self.assertIn("minimum", inspect(broken, "en")["issues"][0]["message"])

    def test_block_scalar_comment_on_removal(self):
        for marker in ("|", ">-", "|2-", ">+"):
            note = f"  pozn: {marker} # catalogue 123\n    See #2\n"
            source = BLANK.replace("stroj:", note + "stroj:")
            with self.subTest(marker=marker):
                with self.assertRaisesRegex(ValueError, "comment"):
                    apply(source, "hlavicka", {"pozn": ""})
                plain = source.replace(" # catalogue 123", "")
                self.assertEqual(apply(plain, "hlavicka", {"pozn": ""}), BLANK)
        item = "  ustroji:\n    - id: a\n      typ: pohon\n      pozn: | # keep me\n        Text"
        with self.assertRaisesRegex(ValueError, "comment"):
            apply(BLANK.replace("  ustroji: []", item), "stroj/ustroji/0", action="remove")
        with self.assertRaisesRegex(ValueError, "comment"):
            apply(BLANK.replace('  nazev:', '  # keep me\n  nazev:'), "hlavicka", {"nazev": ""})
        literal = BLANK + "reference:\n  - |\n    # actual data\n  - second\n"
        self.assertEqual(load_model(apply(literal, "reference/0", action="down"))["reference"],
                         ["second", "# actual data\n"])

    def test_leading_comments_follow_both_directions(self):
        source = (EXAMPLES / "cech-1525.yaml").read_text()
        item = next(r for r in inspect(source)["records"] if r["values"].get("id") == "signal")
        moved = apply(source, item["path"], action="up")
        i = moved.index("# Jeden úder")
        self.assertIn("id: signal,", moved[i:].splitlines()[1])
        path = next(r["path"] for r in inspect(moved)["records"] if r["values"].get("id") == "signal")
        self.assertEqual(apply(moved, path, action="down"), source)
        a = "  # A1\r\n  # A2\r\n  - alpha # inline"
        b = "  # B\r\n  - beta"
        prefix = BLANK.replace("\n", "\r\n") + "reference:\r\n"
        original = prefix + a + "\r\n" + b
        swapped = prefix + b + "\r\n" + a
        self.assertEqual(apply(original, "reference/0", action="down"), swapped)
        self.assertEqual(apply(swapped, "reference/1", action="up"), original)
        with self.assertRaisesRegex(ValueError, "comment"):
            apply(original, "reference/1", action="remove")
        with self.assertRaisesRegex(ValueError, "comment"):
            apply(BLANK + "reference: [a, # ambiguous\n  b]\n", "reference/0", action="down")

    def test_linear_axes_are_local_to_each_insertion(self):
        line = "J: 96@1/12, 72@1/10"
        source = apply(BLANK, "stroj/prvky", {"typ": "kolo", "id": "p"})
        source = apply(source, "stroj/hridele", {"id": "os-1", "nese": "p"})
        for i in (1, 2):
            source = apply(source, "", action="linear", line=line)
            columns = render_svg.build(load_model(source))["col_arbors"]
            self.assertEqual(columns["os-1"], ["os-1"])
            self.assertEqual(sorted(map(len, columns.values())), [1] * (1 + 2 * i) + [2] * i)
        # A generated arbor ID must not bind to an existing axis either.
        original = apply(BLANK, "stroj/prvky", {"typ": "kolo", "id": "p"})
        original = apply(original, "stroj/hridele", {"id": "root", "osa": "h-1", "nese": "p"})
        changed = apply(original, "", action="linear", line="96/12")
        self.assertEqual(render_svg.build(load_model(changed))["col_arbors"]["h-1"], ["root"])

    def test_linear_version_and_construction(self):
        line = "[klecovy-ram] Sk1/30"
        source = apply(BLANK, "", action="linear", line=line)
        self.assertEqual(load_model(source)["horonotace"], "0.3")
        self.assertEqual(load_model(source)["stroj"], api.from_linear(line)["stroj"])
        source = apply(source, "stroj/konstrukce", {"material": "mosaz"})
        for addition in (line, "96/12"):
            result = load_model(apply(source, "", action="linear", line=addition))
            self.assertEqual(result["horonotace"], "0.3")
            self.assertEqual(result["stroj"]["konstrukce"], {"typ": "klecovy-ram", "material": "mosaz"})
        with self.assertRaisesRegex(ValueError, "desky"):
            apply(source, "", action="linear", line="[desky] 96/12")
        older = apply(BLANK, "", action="linear", line="96/12")
        with self.assertRaisesRegex(ValueError, "0.3"):
            apply(older, "", action="linear", line=line)
        planet = api.to_linear((EXAMPLES / "ukazka-planetova.yaml").read_text())
        model = load_model(apply(BLANK, "", action="linear", line=planet))
        self.assertEqual(model["stroj"], api.from_linear(planet)["stroj"])
        self.assertEqual(model["horonotace"], "0.3")

    def test_insert_each_example_train_twice(self):
        def axis_sizes(machine):
            counts = {}
            for h in machine.get("hridele", []):
                axis = h.get("osa", h["id"])
                counts[axis] = counts.get(axis, 0) + 1
            return sorted(counts.values())

        for file in sorted(EXAMPLES.glob("*.yaml")):
            with self.subTest(file=file.name):
                line = api.to_linear(file.read_text())
                original = api.from_linear(line)["stroj"]
                if not original.get("prvky"):  # Overview with no train.
                    continue
                first = apply(BLANK, "", action="linear", line=line)
                self.assertEqual(load_model(first)["stroj"], original)
                second = apply(first, "", action="linear", line=line)
                self.assertFalse(inspect(second)["issues"])
                self.assertEqual(axis_sizes(load_model(second)["stroj"]), sorted(axis_sizes(original) * 2))

    def test_existing_ring_inscriptions_survive_an_addition(self):
        path = "stroj/prvky/0/prstence/0"
        source = apply(BLANK, "stroj/prvky", {"typ": "cifernik", "sablona": "prstence"})
        source = apply(source, path.rsplit("/", 1)[0], {"druh": "napis"})
        labels = {"x=y": "AB", "y": "  CD  ", "a": "one\nb = two", " key ": '"A"',
                  "q": "x=y", "empty": "", "line\nbreak": "a\\b", "u": "a\u2028b"}
        source = source.replace("druh: napis", "druh: napis, texty: " + json.dumps(labels))
        self.assertIn("texty:", source)
        shown = inspect(source)["records"][-1]["values"]["texty"]
        updated = apply(source, path, {"texty": shown + "\nthird = fgh"})
        ring = load_model(updated)["stroj"]["prvky"][0]["prstence"][0]
        self.assertEqual(ring["texty"], {**labels, "third": "fgh"})
        with self.assertRaises(ValueError):
            apply(source, path, {"texty": shown + "\na = duplicate"})
        entered = '"a=b" = "  text  "\nname = "one\\nb = two"\n"on" = ano'
        extra = apply(source, path, {"texty": shown + "\n" + entered})
        result = load_model(extra)["stroj"]["prvky"][0]["prstence"][0]["texty"]
        self.assertEqual(result, {**labels, "a=b": "  text  ", "name": "one\nb = two", "on": "ano"})
        numeric = source.replace(json.dumps(labels), "{1: first}")
        with self.assertRaisesRegex(ValueError, "YAML"):
            apply(numeric, path, {"texty": "1 = first\n2 = second"})

    def test_final_inscription_line_ending(self):
        path = "stroj/prvky/0/prstence/0"
        dial = apply(BLANK, "stroj/prvky", {"typ": "cifernik", "sablona": "prstence"})
        source = apply(dial, "stroj/prvky/0/prstence", {"druh": "napis", "vnejsi": "100", "vnitrni": "80",
                                                       "texty": "a = ALPHA\nb = BETA\nc = GAMMA"})
        shown = inspect(source)["records"][-1]["values"]["texty"]
        # Delete from the start of the second line, leaving the first line's terminator.
        kept = shown[:shown.index("b = BETA")]
        self.assertEqual(kept, "a = ALPHA\n")
        expected = apply(source, path, {"texty": "a = ALPHA"})
        for nl in ("\n", "\r\n"):
            with self.subTest(nl=nl):
                result = apply(source, path, {"texty": kept.replace("\n", nl)})
                self.assertEqual(result, expected)
                self.assertIn("nápisy: ALPHA<", api.render(result, "D"))
                self.assertEqual(apply(source, path, {"texty": shown.replace("\n", nl) + nl}), source)
                quoted = '"a=b" = "  text  "' + nl + 'x = "line\\nbreak"' + nl
                edited = apply(source, path, {"texty": quoted})
                ring = load_model(edited)["stroj"]["prvky"][0]["prstence"][0]
                self.assertEqual(ring["texty"], {"a=b": "  text  ", "x": "line\nbreak"})
        cleared = apply(source, path, {"texty": ""})
        self.assertNotIn("texty", load_model(cleared)["stroj"]["prvky"][0]["prstence"][0])

    def test_inscription_terminator_does_not_hide_invalid_entries(self):
        dial = apply(BLANK, "stroj/prvky", {"typ": "cifernik", "sablona": "prstence"})
        for nl in ("\n", "\r\n"):
            for entry in ("a = duplicate", "b", "= missing", ""):
                with self.subTest(nl=nl, entry=entry):
                    labels = nl.join(["a = ALPHA", entry, "c = GAMMA", ""])
                    with self.assertRaisesRegex(ValueError, "texty"):
                        apply(dial, "stroj/prvky/0/prstence", {"druh": "napis", "texty": labels})

    def test_free_inscription_order_matches_direct_yaml(self):
        path = "stroj/prvky/0/prstence/0"
        source = BLANK.replace("prvky: []", "prvky:\n    - id: dial\n      typ: cifernik\n"
                               "      sablona: prstence\n      prstence:\n        - druh: napis\n"
                               "          vnejsi: 100\n          vnitrni: 80\n          texty: {a: ALPHA, b: BETA}")
        for entries in ({"b": "BETA", "a": "ALPHA"},
                        {"c": "GAMMA", "a": "ALPHA", "b": "BETA"},
                        {"b": "changed", "c": "GAMMA", "a": "ALPHA"},
                        {"on": "first", "a": "last"}):
            with self.subTest(entries=entries):
                direct = source.replace("{a: ALPHA, b: BETA}", json.dumps(entries))
                result = apply(source, path, {"texty": display(entries)})
                self.assertEqual(inspect(result)["records"][-1]["values"]["texty"], display(entries))
                self.assertEqual(api.render(result, "D"), api.render(direct, "D"))
                self.assertIn("nápisy: " + " · ".join(entries.values()), api.render(result, "D"))

    def test_remove_runs_of_flow_mapping_entries(self):
        path = "stroj/prvky/0/prstence/0"
        dial = apply(BLANK, "stroj/prvky", {"typ": "cifernik", "sablona": "prstence"})
        ring = apply(dial, path.rsplit("/", 1)[0], {"druh": "napis", "vnejsi": "100", "vnitrni": "80"})
        template = ring.replace("druh: napis", "druh: napis, texty: LABELS")
        for tail in ("", ", "):
            source = template.replace("LABELS", "{'a': ALPHA, b: BETA, c: GAMMA, d: DELTA, e: EPS" + tail + "}")
            for keys in ("a", "e", "ae", "bd", "b", "ax", "xa", "yx", "on"):
                with self.subTest(keys=keys, tail=tail):
                    labels = {k: {"a": "ALPHA", "b": "BETA", "d": "DELTA", "e": "EPS"}.get(k, k) for k in keys}
                    result = apply(source, path, {"texty": display(labels)})
                    self.assertEqual(inspect(result)["records"][-1]["values"]["texty"], display(labels))
                    self.assertIn("nápisy: " + " · ".join(labels.values()), api.render(result, "D"))
                    if "a" in keys:
                        self.assertIn("'a': ALPHA", result)
        # Keep a merge source even when all local additions are removed.
        merged = template.replace("LABELS", "{<<: {a: ALPHA}, b: BETA, c: GAMMA}")
        self.assertIn("<<: {a: ALPHA}", apply(merged, path, {"texty": "a = ALPHA"}))
        for labels in ("{a: ALPHA, # before\n b: BETA, c: GAMMA}",
                       "{a: ALPHA, b: BETA, # between\n c: GAMMA}",
                       "{a: ALPHA, b: BETA, c: GAMMA # after\n }"):
            for change in ("a = ALPHA", "new = NEW"):
                with self.assertRaisesRegex(ValueError, "comment"):
                    apply(template.replace("LABELS", labels), path, {"texty": change})

    def test_replace_final_block_entries_preserves_line_endings(self):
        path = "stroj/prvky/0/prstence/0"
        prefix = ('horonotace: "0.3"\nstroj:\n  prvky:\n    - id: dial\n      typ: cifernik\n'
                  '      prstence:\n        - druh: napis\n          texty:\n')
        rows = "            a: ALPHA\n            b: BETA\n            c: GAMMA"
        for nl in ("\n", "\r\n"):
            for ending in ("", "\n"):
                source = (prefix + rows + ending).replace("\n", nl)
                for labels, keep in (("x = X\ny = Y", ""), ("a = ALPHA\nx = X\ny = Y", "            a: ALPHA\n")):
                    expected = prefix + keep + '            "x": "X"\n            "y": "Y"' + ending
                    self.assertEqual(apply(source, path, {"texty": labels}), expected.replace("\n", nl))

    def test_inscription_order_keeps_notes_and_quoting(self):
        path = "stroj/prvky/0/prstence/0"
        source = BLANK.replace("prvky: []", "prvky:\n    - id: dial\n      typ: cifernik\n"
                               "      prstence:\n        - druh: napis\n          texty: LABELS")
        a = "            # source\n            'a': ALPHA # first"
        b = '            "<<": "BETA" # second'
        c = '            "c": "GAMMA"'
        for nl in ("\n", "\r\n"):
            def block(*entries):
                return source.replace(" LABELS", "\n" + "\n".join(entries)).replace("\n", nl)
            moved = apply(block(a, b), path, {"texty": "<< = BETA\na = ALPHA"})
            self.assertEqual(moved, block(b, a))
            self.assertEqual(apply(moved, path, {"texty": "a = ALPHA\n<< = BETA"}), block(a, b))
            mixed = apply(block(a, b), path, {"texty": "c = GAMMA\n<< = BETA\na = NEW"})
            self.assertEqual(mixed, block(c, b, a.replace("ALPHA", '"NEW"')))
        for labels in ("{a: ALPHA, # first\n                   b: BETA}", "{<<: {a: ALPHA}, b: BETA}"):
            with self.assertRaisesRegex(ValueError, "YAML"):
                apply(source.replace("LABELS", labels), path, {"texty": "b = BETA\na = ALPHA"})

    def test_move_visible_records_across_hidden_rows(self):
        rows = ["    # " + name + "\n    - {id: " + name + ", typ: kolo} # " + name
                for name in ("first", "hidden", "other", "last")]
        source = BLANK.replace("prvky: []", "prvky:\n" + "\n".join(rows))
        def move(text, index, action, neighbor):
            result = handle_form(dict(op="edit", text=text, change=dict(
                action=action, path=f"stroj/prvky/{index}", neighbor=neighbor)))
            self.assertFalse(result["issues"])
            return result["text"]

        swapped = source.replace("\n".join(rows), "\n".join([rows[3], *rows[1:3], rows[0]]))
        for nl in ("\n", "\r\n"):
            text = source.replace("\n", nl)
            moved = move(text, 3, "up", "stroj/prvky/0")
            self.assertEqual(moved, swapped.replace("\n", nl))
            self.assertEqual(move(moved, 0, "down", "stroj/prvky/3"), text)
        # Equal links can still carry different notes in the source.
        links = ["    - {typ: zaber, z: first, do: last} # one",
                 "    - {typ: zaber, z: hidden, do: other} # hidden",
                 "    - {typ: zaber, z: first, do: last} # two"]
        document = source.replace("vazby: []", "vazby:\n" + "\n".join(links))
        self.assertFalse(inspect(document)["issues"])
        moved = handle_form(dict(op="edit", text=document, change=dict(
            path="stroj/vazby/2", action="up", neighbor="stroj/vazby/0")))
        self.assertEqual(moved["text"], document.replace("\n".join(links), "\n".join(reversed(links))))
        for neighbor in ("stroj/hridele/0", "stroj/prvky/3", "stroj/prvky/1", "stroj/prvky/99"):
            with self.assertRaises(ValueError):
                move(source, 1, "up", neighbor)
        with self.assertRaises(ValueError):
            move(source, 1, "down", "stroj/prvky/99")

    def test_manual_arbor_id_cannot_implicitly_join_an_axis(self):
        source = (EXAMPLES / "cech-1525.yaml").read_text()
        path = next(r["path"] for r in inspect(source)["records"] if r["values"].get("id") == "h-druhe")
        for lang in ("cs", "en"):
            result = handle_form(dict(op="edit", text=source, lang=lang, change=dict(
                action="save", path=path, values={"id": "stred"})))
            self.assertNotIn("text", result)
            self.assertEqual(result["issues"][0]["path"], "id")
            self.assertIn("stred", result["issues"][0]["message"])
        # A deliberate choice in the axis field still groups these arbors.
        joined = apply(source, path, {"id": "stred", "osa": "stred"})
        self.assertEqual(len(render_svg.build(load_model(joined))["col_arbors"]["stred"]), 4)

    def test_generated_id_and_rename_preserve_axis_groups(self):
        source = apply(BLANK, "", action="linear", line="96/12")
        source = apply(source, "stroj/hridele/1", {"osa": "h"})
        source = apply(source, "stroj/prvky", {"typ": "kolo", "id": "extra"})
        with self.assertRaisesRegex(ValueError, "id"):
            apply(source, "stroj/hridele", {"id": "h", "nese": "extra"})
        added = apply(source, "stroj/hridele", {"nese": "extra"})
        columns = render_svg.build(load_model(added))["col_arbors"]
        self.assertEqual(columns["h"], ["h-2"])
        self.assertEqual(len(columns), 3)
        # The second arbor's explicit label refers to the first implicit axis.
        shared = apply(source, "stroj/hridele/1", {"osa": "h-1", "unasec": "h-1"})
        renamed = apply(shared, "stroj/hridele/0", {"id": "new"})
        model = load_model(renamed)
        self.assertEqual(render_svg.build(model)["col_arbors"]["h-1"], ["new", "h-2"])
        self.assertEqual(model["stroj"]["hridele"][1]["unasec"], "new")
        separate = apply(shared, "stroj/hridele/0", {"id": "new", "osa": "other"})
        self.assertEqual(len(render_svg.build(load_model(separate))["col_arbors"]), 2)
        # A malformed label on a different arbor must not prevent a repair.
        invalid = source.replace('osa: "h"', "osa: [h]").replace("id: h-1", "id: BAD")
        repaired = apply(invalid, "stroj/hridele/0", {"id": "fixed"})
        self.assertEqual([i["path"] for i in inspect(repaired)["issues"]], ["stroj/hridele/1/osa"])

    def test_scalar_list_permutation_moves_comments_and_preserves_quotes(self):
        items = ["    # striking\n    - 'bici' # hammer", "    - hodiny # hands", "    - budik"]
        source = BLANK.replace('  nazev: ""', '  nazev: ""\n  funkce:\n' + "\n".join(items))
        for nl in ("\n", "\r\n"):
            text = source.replace("\n", nl)
            moved = apply(text, "hlavicka", {"funkce": "hodiny, budik, bici"})
            self.assertIn("\n".join(items[1:] + items[:1]).replace("\n", nl), moved)
            self.assertEqual(apply(moved, "hlavicka", {"funkce": "bici, hodiny, budik"}), text)
        for change in ("hodiny, bici, jine", "jine, bici, hodiny, budik"):
            with self.assertRaisesRegex(ValueError, "YAML"):
                apply(source, "hlavicka", {"funkce": change})

    def test_shorten_block_lists_created_or_opened_by_the_form(self):
        source = (EXAMPLES / "ukazka-jednoduchy.yaml").read_text()
        block = source.replace('- { id: h-barrel,  nese: [buben, hlavni-kolo], perioda: "8 h" }',
                               '- id: h-barrel\n      nese:\n        - buben\n        - hlavni-kolo\n      perioda: "8 h"')
        self.assertNotEqual(source, block)
        self.assertEqual(load_model(source), load_model(block))
        for nl in ("\n", "\r\n"):
            with self.subTest(nl=nl):
                header = BLANK.replace('  nazev: ""', '  nazev: ""\n  funkce: []').replace("\n", nl)
                filled = apply(header, "hlavicka", {"funkce": "bici, budik"})
                short = apply(filled, "hlavicka", {"funkce": "bici"})
                self.assertEqual(short, filled.replace('    - "budik"' + nl, ""))
                self.assertEqual(apply(short, "hlavicka", {"funkce": "bici, budik"}), filled)
                for remove, keep in (("buben", "hlavni-kolo"), ("hlavni-kolo", "buben")):
                    updated = apply(block.replace("\n", nl), "stroj/hridele/0", {"nese": keep})
                    self.assertEqual(updated, block.replace(f"        - {remove}\n", "").replace("\n", nl))
                    flow = apply(source, "stroj/hridele/0", {"nese": keep})
                    self.assertEqual(load_model(updated), load_model(flow))
                    self.assertFalse(inspect(updated)["issues"])

    def test_block_list_deletions_keep_source_and_protect_notes(self):
        prefix = 'horonotace: "0.2"\nstroj: {}\nhlavicka:\n  funkce: # list\n'
        kept = "    # source\n    - 'bici' # striking"
        entries = ["    - prvni", kept, "    - treti", "    - ctvrta"]
        for nl in ("\n", "\r\n"):
            for eof in ("", nl):
                with self.subTest(nl=nl, eof=eof):
                    text = (prefix + "\n".join(entries)).replace("\n", nl) + eof
                    result = apply(text, "hlavicka", {"funkce": "bici"})
                    self.assertEqual(result, (prefix + kept).replace("\n", nl) + eof)
                    with self.assertRaisesRegex(ValueError, "comment"):
                        apply(text, "hlavicka", {"funkce": "prvni, treti"})
        for note in ("    # source\n    - bici", "    - bici # source"):
            with self.assertRaisesRegex(ValueError, "comment"):
                apply(prefix + "    - prvni\n" + note + "\n    - treti\n", "hlavicka", {"funkce": "prvni, treti"})

    def test_shorter_block_list_with_replacements_or_duplicates(self):
        prefix = ('horonotace: "0.1"\nstroj:\n  prvky: [{id: a, typ: kolo}, {id: b, typ: kolo}]\n'
                  '  hridele:\n    - id: shaft\n      nese:\n')
        path = "stroj/hridele/0"
        for nl in ("\n", "\r\n"):
            source = (prefix + "        - a\n        - a\n        - b").replace("\n", nl)
            for labels in ("a, b", "b, a", "b"):
                with self.subTest(nl=nl, labels=labels):
                    result = apply(source, path, {"nese": labels})
                    lines = ["        - " + json.dumps(k) for k in labels.split(", ")]
                    expected = (prefix + "\n".join(lines)).replace("\n", nl)
                    self.assertEqual(load_model(result), load_model(expected))
                    self.assertFalse(result.endswith("\n"))
                    self.assertIn("nese:" + nl + "        - ", result)
            commented = source.replace("- a", "- a # preserve", 1)
            with self.assertRaisesRegex(ValueError, "comment"):
                apply(commented, path, {"nese": "a, b"})

    def test_commented_arbor_references_and_flow_lists(self):
        source = BLANK.replace("prvky: []", "prvky: [{typ: kolo, id: k1}, {typ: kolo, id: k2}]")
        base = source.replace("hridele: []", "hridele:\n    - id: shaft\n      nese:")
        path = "stroj/hridele/0"
        block = base.replace("nese:", "nese:\n        - k1 # wheel 1\n        - k2 # wheel 2")
        moved = apply(block, path, {"nese": "k2, k1"})
        self.assertIn("- k2 # wheel 2\n        - k1 # wheel 1", moved)
        flow = base.replace("nese:", "nese: [k1, # wheel 1\n             k2]")
        with self.assertRaisesRegex(ValueError, "YAML"):
            apply(flow, path, {"nese": "k2, k1"})
        for text in (block, flow):
            renamed = apply(text, "stroj/prvky/0", {"id": "gear"})
            self.assertIn('"gear"', next(line for line in renamed.splitlines() if "# wheel 1" in line))
        plain = flow.replace(" # wheel 1", "")
        self.assertEqual(load_model(apply(plain, path, {"nese": "k2, k1"}))["stroj"]["hridele"][0]["nese"],
                         ["k2", "k1"])

    def test_inline_merge_is_preserved_and_distinct_from_a_literal_key(self):
        for merge in ("{nazev: Source}", "[{nazev: First}, {nazev: Second, autor: Author}]"):
            source = BLANK.replace('  nazev: ""', f"  <<: {merge}\n  nazev: Copy")
            edited = apply(source, "hlavicka", {"datace": "2026"})
            self.assertEqual(edited, source.replace("stroj:", '  datace: "2026"\nstroj:'))
            with self.assertRaisesRegex(ValueError, "YAML"):
                apply(source, "hlavicka", {"nazev": ""})
        # A quoted << in a ring is an ordinary editable label.
        dial = apply(BLANK, "stroj/prvky", {"typ": "cifernik", "sablona": "prstence"})
        ring = apply(dial, "stroj/prvky/0/prstence", {"druh": "napis"})
        ring = ring.replace("druh: napis", 'druh: napis, texty: {"<<": "old"}')
        edited = apply(ring, "stroj/prvky/0/prstence/0", {"texty": "<< = new"})
        self.assertIn('"<<": "new"', edited)

    def test_remove_final_ring_drops_optional_list_and_keeps_template(self):
        dial = apply(BLANK, "stroj/prvky", {"typ": "cifernik", "sablona": "prstence"})
        path = "stroj/prvky/0/prstence"
        single = apply(dial, path, {"druh": "hodiny", "pocet": "12"})
        pair = apply(single, path, {"druh": "minuty"})
        self.assertEqual(load_model(apply(pair, path + "/1", action="remove")), load_model(single))
        removed = apply(single, path + "/0", action="remove")
        self.assertEqual(load_model(removed), load_model(dial))
        self.assertFalse(inspect(removed)["issues"])
        self.assertIn('data-placeholder="dial"', api.render(removed, "D"))
        block = BLANK.replace("prvky: []", "prvky:\n    - id: dial\n      typ: cifernik\n"
                              "      prstence:\n        - druh: hodiny")
        self.assertNotIn("prstence", apply(block, path + "/0", action="remove"))
        with self.assertRaisesRegex(ValueError, "comment"):
            apply(block.replace("prstence:", "prstence: # source"), path + "/0", action="remove")
        # A note before the closing brace must not migrate to the preceding field.
        commented = single.replace("]}", "] # last ring\n      }")
        self.assertIn("# last ring", commented)
        with self.assertRaisesRegex(ValueError, "comment"):
            apply(commented, path + "/0", action="remove")

    def test_first_insert_keeps_comment_on_list_header(self):
        source = BLANK.replace("prvky: []", "prvky: [] # inventory")
        one = apply(source, "stroj/prvky", {"typ": "kolo"})
        many = apply(source, "", action="linear", line="96/12")
        for edited in (one, many, apply(many, "stroj/prvky/0", action="down")):
            line = next(line for line in edited.splitlines() if "# inventory" in line)
            self.assertEqual(line, "  prvky: # inventory")
        for nl in ("\n", "\r\n"):
            text = BLANK.replace("\n", nl) + "reference: []  # bibliography"
            self.assertEqual(apply(text, "reference", {"reference": "archive"}),
                             text.replace("reference: []", "reference:") + nl + '  - "archive"')
        self.assertIn("prvky:\n    - ", apply(BLANK, "stroj/prvky", {"typ": "kolo"}))
        # Inside a flow mapping a nested list must keep its brackets.
        flow = 'horonotace: "0.1"\nstroj: {\n  prvky: [] # inventory\n}\n'
        edited = apply(flow, "stroj/prvky", {"typ": "kolo"})
        self.assertIn("] # inventory\n}", edited)
        self.assertFalse(inspect(edited)["issues"])


if __name__ == "__main__":
    unittest.main()
