"""Regression cases for the in-memory calculator and interactive renderers."""
import unittest
from pathlib import Path
from unittest.mock import patch

import api
import render_front
import vypocty
from yaml_merge import load_model_file

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def example(name):
    return load_model_file(EXAMPLES / (name + ".yaml"))


def sections(model):
    result = vypocty.calculate(model, "en")
    return {s["title"]: {r["label"]: r["value"] for r in s["rows"]} for s in result["sections"]}


class CalculationTests(unittest.TestCase):
    def test_examples_are_local(self):
        for path in EXAMPLES.glob("*.yaml"):
            model = load_model_file(path)
            with self.subTest(path=path), patch("builtins.open", side_effect=AssertionError):
                result = vypocty.calculate(model)
                self.assertEqual(bool(result["sections"]), bool(model["stroj"].get("hridele")))

    def test_two_independent_trains(self):
        report = sections(example("vezni-jici-bici"))
        self.assertEqual(report["Train ratio"], {"h-barrel-j → h-krokove": "480", "h-barrel-b → h-vetrnik": "336"})
        self.assertEqual(report["Running time"], {"buben-j": "64 h", "buben-b": "missing revolution time"})
        self.assertEqual(report["Escapement"]["krokove-kolo"], "3600 beats/h")

    def test_from_escape_period_and_fractional_turns(self):
        model = example("vezni-jici-bici")
        for h in model["stroj"]["hridele"]:
            if h["id"] != "h-krokove":
                h.pop("perioda", None)
        drum = next(p for p in model["stroj"]["prvky"] if p["id"] == "buben-j")
        drum["otacky"] = 2.1
        self.assertEqual(sections(model)["Running time"]["buben-j"], "84/5 h")
        drum["otacky"] = -1
        self.assertEqual(sections(model)["Running time"]["buben-j"], "missing turn count")

    def test_no_assumed_time_base_or_unknown_escapement(self):
        model = example("ukazka-jednoduchy")
        self.assertIn("45 min", vypocty.calculate(model)["warnings"][0])
        for h in model["stroj"]["hridele"]:
            h.pop("perioda", None)
        report = sections(model)
        self.assertEqual(report["Train ratio"]["h-barrel → h-krokove"], "60")
        self.assertIn("missing", report["Escapement"]["krokove-kolo"])
        self.assertIn("missing", report["Running time"]["buben"])
        model["stroj"]["hridele"][0]["perioda"] = "6 h"
        for p in model["stroj"]["prvky"]:
            if p["typ"] == "krok":
                p["druh"] = "chronometrovy"
        self.assertIn("unsupported", sections(model)["Escapement"]["krokove-kolo"])

    def test_missing_teeth_do_not_shorten_a_train(self):
        model = example("italske-vezni")
        self.assertEqual(sections(model)["Running time"]["buben"], "80 h")
        del next(p for p in model["stroj"]["prvky"] if p["id"] == "p-treti")["zuby"]
        report = sections(model)
        self.assertNotIn("Train ratio", report)
        self.assertIn("missing", report["Escapement"]["korunove-kolo"])

    def test_invalid_inputs_without_a_schema_validator(self):
        for error in ("duplicate", "double mount", "negative", "boolean"):
            machine = example("ukazka-jednoduchy")["stroj"]
            if error == "duplicate":
                machine["prvky"].append(machine["prvky"][0])
            elif error == "double mount":
                machine["hridele"][1]["nese"].append("buben")
            else:
                machine["prvky"][2]["zuby"] = -3 if error == "negative" else True
            with self.subTest(error=error):
                result = api.calculations({"stroj": machine})
                self.assertEqual(result["sections"], [])
                self.assertTrue(result["warnings"])

    def test_fusee_and_worm(self):
        report = sections(example("cech-1525"))
        self.assertEqual(report["Escapement"]["korunove-kolo"], "2352 beats/h")
        self.assertEqual(report["Train ratio"]["h-snek → h-korunove"], "336")
        self.assertIn("48 h · assuming", report["Running time"]["snek"])
        self.assertNotIn("pero", report["Running time"])
        worm = sections(example("ukazka-rozvod"))
        self.assertEqual(worm["Mesh ratios"]["sroub → denni-kolo"], "1/24")
        self.assertEqual(worm["Train ratio"]["h-minuta → h-tyden"], "1/168")

    def test_carrier_and_cycles(self):
        model = example("ukazka-planetova")
        report = sections(model)
        self.assertNotIn("Train ratio", report)
        self.assertEqual(report["Revolution time on the carrier"]["h-rocni"], "365 d")
        fixed = report["Revolution time in the fixed frame"]
        self.assertIn("365/366 d", fixed["h-rocni"])
        self.assertEqual(fixed["h-sroub"], "tilted axis")
        self.assertEqual(fixed["h-paka"], "rocks")
        # A stated period on an arm belongs to its moving frame only.
        model["stroj"]["vazby"] = []
        isolated = sections(model)
        self.assertIn("given", isolated["Revolution time on the carrier"]["h-rocni"])
        self.assertNotIn("given", isolated["Revolution time in the fixed frame"]["h-rocni"])
        model["stroj"]["hridele"][0]["unasec"] = "h-rocni"
        invalid = vypocty.calculate(model)
        self.assertTrue(invalid["warnings"])
        self.assertEqual(invalid["sections"], [])


class DiagramTests(unittest.TestCase):
    def test_regions_are_optional_and_do_not_change_svg(self):
        for name in ("cech-1525", "vezni-jici-bici", "ukazka-planetova", "ukazka-rozvod"):
            source = (EXAMPLES / (name + ".yaml")).read_text()
            ids = {p["id"] for p in example(name)["stroj"]["prvky"]}
            for layer in ("C", "E", "D", "overview"):
                with self.subTest(name=name, layer=layer):
                    regions = []
                    svg = api.render(source, layer, "en", "tisk", regions=regions)
                    self.assertEqual(svg, api.render(source, layer, "en", "tisk"))
                    self.assertEqual(bool(regions), layer in ("C", "E"))
                    for region in regions:
                        self.assertIn(region["id"], ids)
                        self.assertGreater(region["rx"], 0)
                    if name == "cech-1525" and layer == "E":
                        crown = next(r for r in regions if r["id"] == "korunove-kolo")
                        self.assertGreater(crown["ry"], crown["rx"])

    def test_label_work_is_local(self):
        sheet = render_front.Sheet()
        # A part seen edge-on may be wider than its nominal bounding disc.
        part = sheet.part(0, 0, 3, True, [(-5, -2), (5, -2), (5, 2), (-5, 2)])
        self.assertTrue(sheet.closer((4, -1, 4.5, 1), part, 0.1))
        with patch.object(sheet, "ring_dist", side_effect=AssertionError):
            self.assertFalse(sheet.closer((50, 50, 60, 60), part, 3))
        owner = sheet.part(100, 100, 20)
        with patch.object(sheet, "outline_pt", side_effect=AssertionError):
            sheet.put([(125, 100, "start")], "12", 10, "black", owner=owner, leads=[(160, 100, "start")])
        self.assertFalse(sheet.leaders)


if __name__ == "__main__":
    unittest.main()
