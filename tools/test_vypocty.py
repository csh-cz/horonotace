"""Regression cases for the in-memory calculator and interactive renderers."""
import hashlib
import itertools
import tempfile
import unittest
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

import yaml

import api
import diagnostics
import periody
import render_dial
import render_front
import render_svg
import vypocty
from yaml_merge import load_model_file

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
FIXTURES = Path(__file__).parent / "fixtures"


def example(name):
    return load_model_file(EXAMPLES / (name + ".yaml"))


def carrier_pair():
    return yaml.safe_load("""
horonotace: "0.3"
hlavicka: {nazev: x}
stroj:
  ustroji: [{id: poh, typ: pohon}]
  prvky:
    - {id: rameno, typ: rameno, ustroji: poh}
    - {id: a, typ: kolo, zuby: 24, ustroji: poh}
    - {id: b, typ: kolo, zuby: 12, ustroji: poh}
    - {id: buben, typ: buben, otacky: 6, ustroji: poh}
  hridele:
    - {id: h-rameno, nese: [rameno], perioda: "1 d", smysl: po-smeru}
    - {id: h-a, nese: [a], unasec: h-rameno, perioda: "2 h"}
    - {id: h-b, nese: [b, buben], unasec: h-rameno, perioda: "1 h", smysl: po-smeru}
  vazby: [{typ: zaber, z: a, do: b}]
""")


def sections(model):
    result = vypocty.calculate(model, "en")
    return {s["title"]: {r["label"]: r["value"] for r in s["rows"]} for s in result["sections"]}


class CalculationTests(unittest.TestCase):
    def test_fixed_frame_input_can_turn_either_way_relative_to_the_arm(self):
        model = load_model_file(FIXTURES / "moving-sun.yaml")
        machine = model["stroj"]
        drive, arm, planet, sun = machine["hridele"]
        gear = next(p for p in machine["prvky"] if p["id"] == "a")
        for rate, solar, teeth in itertools.product((1, 2, 3), (1, 2, 3, 4), (12, 24, 48)):
            drive["perioda"] = f"{24 // rate} h"
            sun["perioda"] = f"{24 // solar} h"
            gear["zuby"] = teeth
            ratio = Fraction(24, teeth)
            for direction, sign in periody.SENSE.items():
                arm["smysl"] = direction
                planet.pop("perioda", None)
                expected = [sign * rate + ratio * (sign * rate - s) for s in (solar, -solar)]
                solver = periody.Solver(model)
                self.assertFalse(solver.problems)
                self.assertCountEqual(solver.absolute("h-a"), expected)
                planet["perioda"] = f"{24 / (ratio * (rate + solar))} h"
                solver = periody.Solver(model)
                self.assertFalse(solver.problems)
                self.assertEqual(solver.absolute("h-sun"), [-sign * solar])
                self.assertEqual(solver.absolute("h-a"), [sign * (rate + ratio * (rate + solar))])

    def test_fixed_frame_arm_and_indirect_sun_drive_are_not_reference_directions(self):
        model = load_model_file(FIXTURES / "moving-sun.yaml")
        machine = model["stroj"]
        _, arm, _, sun = machine["hridele"]
        # Replace the bevel drive with two independent fixed-frame inputs.
        del machine["vazby"][0], arm["smysl"]
        arm["perioda"] = "1 d"
        sun["smysl"] = "po-smeru"
        solver = periody.Solver(model)
        self.assertFalse(solver.problems)
        self.assertEqual(solver.absolute("h-rameno"), [-1])
        self.assertEqual(solver.absolute("h-a"), [-4])

        # Drive the sun through a parallel gear pair with no stated direction.
        del sun["smysl"], sun["perioda"]
        arm["smysl"] = "proti-smeru"
        machine["prvky"].extend(dict(id=k, typ="kolo", zuby=24, ustroji="poh") for k in ("input", "wheel"))
        sun["nese"].append("wheel")
        machine["hridele"].append(dict(id="h-input", nese=["input"], perioda="12 h"))
        machine["vazby"].append(dict(typ="zaber", z="input", do="wheel"))
        for order in itertools.permutations(machine["hridele"]):
            machine["hridele"] = list(order)
            solver = periody.Solver(model)
            self.assertFalse(solver.problems)
            self.assertEqual(solver.absolute("h-input"), [-2])
            self.assertEqual(solver.absolute("h-a"), [-4])

    def test_direction_through_an_uncounted_wheel_filters_the_carrier(self):
        model = load_model_file(FIXTURES / "rolling-pair.yaml")
        machine = model["stroj"]
        _, arm, planet, _, driven = machine["hridele"]
        for teeth, polarity in (("celni", -1), ("vnitrni", 1)):
            machine["prvky"][-1]["ozubeni"] = teeth
            for direction, sign in periody.SENSE.items():
                driven["smysl"] = direction
                for order in itertools.permutations(machine["vazby"]):
                    machine["vazby"] = list(order)
                    arm.pop("smysl", None)
                    solver = periody.Solver(model)
                    self.assertFalse(solver.problems)
                    self.assertEqual(solver.absolute("h-rameno"), [sign * polarity])
                    self.assertEqual(solver.absolute("h-b"), [sign * (2 + polarity)])
                    arm["smysl"] = next(k for k, v in periody.SENSE.items() if v != sign * polarity)
                    self.assertIn("sense of rotation", str(periody.Solver(model).problems))
        # A direction without either local period is still informative.
        del arm["smysl"], planet["perioda"], driven["perioda"]
        driven["smysl"] = "proti-smeru"
        machine["prvky"][-1]["ozubeni"] = "vnitrni"
        solver = periody.Solver(model)
        self.assertEqual(solver.absolute("h-rameno"), [-1])
        self.assertIsNone(solver.absolute("h-b"))

    def test_uncounted_mesh_correlates_two_computed_senses(self):
        model = load_model_file(FIXTURES / "rolling-pair.yaml")
        machine = model["stroj"]
        del machine["hridele"][-1]["smysl"]
        # Both senses are open, but B must turn opposite to A and thus the arm.
        self.assertEqual(sections(model)["Revolution time in the fixed frame"]["h-b"], "1 d")
        machine["prvky"][-1]["ozubeni"] = "vnitrni"
        self.assertEqual(sections(model)["Revolution time in the fixed frame"]["h-b"], "8 h")

    def test_idler_transmits_direction_without_a_speed(self):
        for teeth, polarity in (("celni", -1), ("vnitrni", 1)):
            model = load_model_file(FIXTURES / "idler.yaml")
            machine = model["stroj"]
            _, arm, idler, _, driven = machine["hridele"]
            machine["prvky"][-1]["ozubeni"] = teeth
            for order in itertools.permutations(machine["vazby"]):
                machine["vazby"] = list(order)
                for direction, sign in [(None, None), *periody.SENSE.items()]:
                    arm["smysl"] = direction
                    solver = periody.Solver(model)
                    self.assertFalse(solver.problems)
                    self.assertIsNone(solver.absolute("h-a"))
                    self.assertEqual([abs(n) for n in solver.absolute("h-b")], [2 + polarity])
                    if sign:
                        self.assertEqual(solver.absolute("h-b"), [sign * (1 + 2 * polarity)])
            del arm["smysl"]
            idler["perioda"] = "6 h"
            self.assertEqual([abs(n) for n in periody.Solver(model).absolute("h-b")], [2 + polarity])
            machine["prvky"][3]["zuby"] = 6
            del idler["perioda"]
            self.assertEqual([abs(n) for n in periody.Solver(model).absolute("h-b")], [2 + polarity])
            del machine["prvky"][3]["zuby"], driven["perioda"]
            self.assertIsNone(periody.Solver(model).absolute("h-b"))

    def test_outside_contacts_constrain_an_unmeasured_train(self):
        model = load_model_file(FIXTURES / "idler.yaml")
        machine = model["stroj"]
        del machine["hridele"][-1]["perioda"]
        # Both wheels mesh with the fixed sun and must turn the same way.
        machine["vazby"].append(dict(typ="zaber", z="b", do="sun"))
        del machine["prvky"][-1]["zuby"]
        self.assertIn("sense of rotation", str(periody.Solver(model).problems))
        machine["prvky"][-1]["ozubeni"] = "vnitrni"
        # A separate ring reverses only the A-B contact.
        machine["prvky"].append(dict(id="pinion", typ="kolo", ustroji="poh"))
        machine["hridele"][-1]["nese"].append("pinion")
        machine["vazby"][-1]["z"] = "pinion"
        self.assertFalse(periody.Solver(model).problems)

    def test_locked_idler_train_requires_a_stationary_contact_in_its_frame(self):
        model = load_model_file(FIXTURES / "cycle.yaml")
        machine = model["stroj"]
        for arbor in machine["hridele"][1:]:
            del arbor["perioda"], arbor["smysl"]
        machine["prvky"].append(dict(id="sun", typ="kolo", ustroji="poh"))
        sun = dict(id="h-sun", nese=["sun"], perioda="1 d", smysl="po-smeru")
        machine["hridele"].append(sun)
        machine["vazby"].append(dict(typ="zaber", z="sun", do="b"))
        self.assertFalse(periody.Solver(model).problems)
        sun["smysl"] = "proti-smeru"
        self.assertIn("sense of rotation", str(periody.Solver(model).problems))

    def test_missing_count_across_frames_uses_the_local_direction_only(self):
        model = load_model_file(FIXTURES / "rolling.yaml")
        machine = model["stroj"]
        _, arm, planet, _ = machine["hridele"]
        del machine["prvky"][-1]["zuby"], planet["perioda"]
        planet["smysl"] = "proti-smeru"
        solver = periody.Solver(model)
        self.assertFalse(solver.problems)
        self.assertEqual(solver.absolute("h-rameno"), [-1])
        self.assertIsNone(solver.absolute("h-a"))
        arm["smysl"] = "po-smeru"
        self.assertIn("sense of rotation", str(periody.Solver(model).problems))

    def test_isolated_train_has_one_reference_even_without_a_tooth_count(self):
        model = carrier_pair()
        machine = model["stroj"]
        _, a, b = machine["hridele"]
        del a["unasec"], b["unasec"], b["smysl"], machine["prvky"][2]["zuby"]
        solver = periody.Solver(model)
        self.assertFalse(solver.problems)
        self.assertEqual(solver.absolute("h-a"), [12])
        self.assertEqual(solver.absolute("h-b"), [-24])

    def test_links_respect_directions_inferred_from_the_planet(self):
        for name, part, good, bad in (("moving-sun", "a", "6 h", "1 d"),
                                      ("rolling-pair", "b", "1 d", "8 h"),
                                      ("idler", "b", "1 d", "8 h")):
            source = dict(id="input", typ="vstup", odkud=dict(soubor=name + ".yaml", prvek=part))
            arbor = dict(id="h-input", nese=["input"], perioda=good)
            model = dict(stroj=dict(prvky=[source], hridele=[arbor]))
            self.assertFalse(periody.links(model, FIXTURES / "input.yaml")[1])
            arbor["perioda"] = bad
            self.assertTrue(periody.links(model, FIXTURES / "input.yaml")[1])

    def test_nested_arms_keep_the_outer_choice(self):
        model = load_model_file(FIXTURES / "nested.yaml")
        machine = model["stroj"]
        _, outer, inner, wheel = machine["hridele"]
        for order in itertools.permutations(machine["hridele"]):
            machine["hridele"] = list(order)
            for first, second in itertools.product(periody.SENSE, repeat=2):
                inner["smysl"], wheel["smysl"] = first, second
                expected = 12 * periody.SENSE[first] + 24 * periody.SENSE[second]
                for direction, sign in periody.SENSE.items():
                    outer["smysl"] = direction
                    self.assertEqual(periody.Solver(model).absolute("h-b"), [expected + sign])
                del outer["smysl"]
                solver = periody.Solver(model)
                self.assertFalse(solver.problems)
                self.assertCountEqual(solver.absolute("h-b"), [expected + 1, expected - 1])

    def test_nested_drum_uses_only_the_motion_below_the_common_arm(self):
        for known, reverse, direction in itertools.product((False, True), (False, True), periody.SENSE):
            model = load_model_file(FIXTURES / "nested-drum.yaml")
            machine = model["stroj"]
            outer, inner, _, wheel = machine["hridele"]
            if known:
                outer.update(perioda="1 d", smysl="po-smeru")
            if reverse:
                machine["vazby"][0].update(z="b", do="sun")
            inner["smysl"] = direction
            for order in itertools.permutations(machine["hridele"]):
                machine["hridele"] = list(order)
                solver = periody.Solver(model)
                self.assertFalse(solver.problems)
                sign = periody.SENSE[direction]
                self.assertEqual(solver.relative("h-b"), (24 * sign, True))
                self.assertEqual(solver.absolute("h-b"), [1 + 36 * sign] if known else None)
            self.assertEqual(sections(model)["Running time"]["drum"], "6 h")
            wheel["perioda"] = "4 h"
            self.assertIn("computed 1 h", str(periody.Solver(model).problems))
            self.assertEqual(sections(model)["Running time"]["drum"], "6 h")

    def test_nested_drum_preserves_shared_direction_choices(self):
        model = load_model_file(FIXTURES / "nested-drum.yaml")
        wheel = model["stroj"]["hridele"][-1]
        wheel["smysl"] = "proti-smeru"
        self.assertEqual(periody.Solver(model).relative("h-inner"), (-12, True))
        del model["stroj"]["prvky"][2]["zuby"]
        solver = periody.Solver(model)
        self.assertEqual(solver.relative("h-inner"), (-12, True))
        self.assertIsNone(solver.relative("h-b"))

    def test_sun_on_the_outer_arbor_does_not_need_its_absolute_speed(self):
        model = load_model_file(FIXTURES / "nested-drum.yaml")
        arbors = model["stroj"]["hridele"]
        arbors[0]["nese"].extend(arbors.pop(2)["nese"])
        self.assertEqual(sections(model)["Running time"]["drum"], "6 h")
        del arbors[1]["perioda"]
        self.assertIsNone(periody.Solver(model).relative("h-b"))

    def test_nested_input_checks_the_actual_alternatives(self):
        source = dict(id="input", typ="vstup", odkud=dict(soubor="nested.yaml", prvek="b"))
        arbor = dict(id="h-input", nese=["input"])
        model = dict(stroj=dict(prvky=[source], hridele=[arbor]))
        for period in ("1440/37 min", "288/7 min", "24/13 h"):
            arbor["perioda"] = period
            errors = periody.links(model, FIXTURES / "input.yaml")[1]
            self.assertEqual(bool(errors), period == "24/13 h", period)

    def test_inputs_share_one_solution_per_source_file(self):
        first = dict(id="in-a", typ="vstup", odkud=dict(soubor="nested.yaml", prvek="a"))
        second = dict(id="in-b", typ="vstup", odkud=dict(soubor="./nested.yaml", prvek="b"))
        a = dict(id="h-a", nese=["in-a"])
        b = dict(id="h-b", nese=["in-b"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.yaml"
            for name in ("nested.yaml", "independent.yaml"):
                path.with_name(name).write_bytes((FIXTURES / "nested.yaml").read_bytes())
            for order in ([first, second], [second, first]):
                model = dict(stroj=dict(prvky=order, hridele=[a, b]))
                for left, right, valid in (
                        ("24/13 h", "1440/37 min", True), ("24/11 h", "288/7 min", True),
                        ("24/13 h", "288/7 min", False), ("24/11 h", "1440/37 min", False)):
                    a["perioda"], b["perioda"] = left, right
                    path.write_text(yaml.safe_dump(model))
                    with patch("builtins.print"):
                        self.assertEqual(periody.main(["--check", str(path)]), 0 if valid else 1)
                a["perioda"] = "24/11 h"
                second["odkud"]["prvek"] = "a"
                b["perioda"] = "24/13 h"
                self.assertIn("no common", str(periody.links(model, path)[1]))
                second["odkud"]["soubor"] = "independent.yaml"
                self.assertFalse(periody.links(model, path)[1])
                second["odkud"] = dict(soubor="./nested.yaml", prvek="b")

    def test_linked_inputs_follow_file_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "target.yaml"
            source = path.with_name("nested.yaml")
            source.write_bytes((FIXTURES / source.name).read_bytes())
            path.with_name("hard.yaml").hardlink_to(source)
            path.with_name("soft.yaml").symlink_to(source.name)
            path.with_name("copy.yaml").write_bytes(source.read_bytes())
            upper = path.with_name("NESTED.yaml")
            if not upper.exists():
                upper.write_bytes(source.read_bytes())  # distinct on case-sensitive volumes
            for name in ("hard.yaml", "soft.yaml", "copy.yaml", upper.name):
                shared = source.samefile(path.with_name(name))
                first = dict(id="x", typ="vstup", odkud=dict(soubor=source.name, prvek="a"))
                second = dict(id="y", typ="vstup", odkud=dict(soubor=name, prvek="b"))
                x = dict(id="h-x", nese=["x"], perioda="24/13 h")
                y = dict(id="h-y", nese=["y"])
                for order in ([first, second], [second, first]):
                    model = dict(stroj=dict(prvky=order, hridele=[x, y]))
                    for part, period, compatible in (("b", "288/7 min", False), ("a", "24/11 h", False),
                                                      ("b", "1440/37 min", True), ("a", "24/13 h", True)):
                        second["odkud"]["prvek"], y["perioda"] = part, period
                        with self.subTest(name=name, period=period, first=order[0]["id"]):
                            errors = periody.links(model, path)[1]
                            self.assertEqual(bool(errors), shared and not compatible, errors)

    def test_inputs_share_one_solution_in_target(self):
        model = load_model_file(FIXTURES / "nested.yaml")
        for part in ("a", "b"):
            model["stroj"]["prvky"].append(dict(id="in-" + part, typ="vstup",
                                                odkud=dict(soubor="source.yaml", prvek=part)))
            arbor = next(h for h in model["stroj"]["hridele"] if part in h["nese"])
            arbor["nese"].append("in-" + part)
        a = dict(id="h-a", nese=["a"], perioda="24/13 h")
        b = dict(id="h-b", nese=["b"], perioda="288/7 min")
        source = dict(stroj=dict(prvky=[dict(id="a"), dict(id="b")], hridele=[a, b]))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "target.yaml"
            for period, valid in (("288/7 min", False), ("1440/37 min", True)):
                b["perioda"] = period
                path.with_name("source.yaml").write_text(yaml.safe_dump(source))
                self.assertEqual(bool(periody.links(model, path)[1]), not valid)

    def test_rolling_on_a_fixed_sun_uses_the_same_arm_sense_twice(self):
        for reverse in (False, True):
            model = load_model_file(FIXTURES / "rolling.yaml")
            machine = model["stroj"]
            _, arm, planet, _ = machine["hridele"]
            if reverse:
                machine["hridele"].reverse()
                machine["vazby"].reverse()
            for given in (True, False):
                if not given:
                    del planet["perioda"]
                for sense in (None, "po-smeru", "proti-smeru"):
                    for h in (arm, planet):
                        arm.pop("smysl", None)
                        planet.pop("smysl", None)
                        if sense:
                            h["smysl"] = sense
                        solver = periody.Solver(model)
                        self.assertFalse(solver.problems)
                        self.assertEqual([abs(n) for n in solver.absolute("h-a")], [2])
                        if sense:
                            self.assertEqual(solver.absolute("h-a"), [2 * periody.SENSE[sense]])
                        self.assertEqual(sections(model)["Revolution time in the fixed frame"]["h-a"], "12 h")

    def test_moving_sun_preserves_local_rates_until_a_period_selects_one(self):
        model = load_model_file(FIXTURES / "rolling.yaml")
        machine = model["stroj"]
        _, _, planet, sun = machine["hridele"]
        del planet["perioda"], sun["pohyb"]
        sun.update(perioda="12 h", smysl="po-smeru")
        machine["prvky"].extend([
            dict(id="drum", typ="buben", otacky=6, ustroji="poh"),
            dict(id="escape", typ="krokove-kolo", zuby=24, ustroji="poh"),
            dict(id="step", typ="krok", druh="kotvovy", ustroji="poh")])
        planet["nese"].extend(["drum", "escape"])
        report = sections(model)
        self.assertEqual(report["Revolution time on the carrier"]["h-a"], "1 d or 8 h")
        self.assertEqual(report["Running time"]["drum"], "144 h or 48 h")
        self.assertEqual(report["Escapement"]["escape"], "2 beats/h or 6 beats/h")
        for period, arm, speed in (("1 d", 1, 0), ("8 h", -1, -4)):
            planet["perioda"] = period
            solver = periody.Solver(model)
            self.assertFalse(solver.problems)
            self.assertEqual(solver.absolute("h-rameno"), [arm])
            self.assertEqual(solver.absolute("h-a"), [speed])

    def test_independent_arms_do_not_multiply_unrelated_choices(self):
        arms = [dict(id=str(i), perioda="1 d", unasec="base") for i in range(16)]
        model = dict(stroj=dict(hridele=[dict(id="base", perioda="1 d")] + arms))
        self.assertFalse(periody.Solver(model).problems)
        for parent, child in zip(arms, arms[1:]):
            child["unasec"] = parent["id"]
        with patch.object(periody, "MAX_VARIANTS", 8):
            report = vypocty.calculate(model, "en")
            self.assertFalse(report["sections"])
            self.assertIn("Too many direction", report["warnings"][0])

    def test_closing_mesh_checks_direction_without_teeth(self):
        model = load_model_file(FIXTURES / "cycle.yaml")
        machine = model["stroj"]
        for order in itertools.permutations(machine["vazby"]):
            machine["vazby"] = list(order)
            self.assertIn("closed train", str(periody.Solver(model).problems))
            self.assertTrue(vypocty.calculate(model)["warnings"])
        # A separate ring on the same arbor makes the closing mesh internal.
        machine["prvky"].append(dict(id="ring", typ="venec", ustroji="poh"))
        machine["hridele"][2]["nese"].append("ring")
        next(edge for edge in machine["vazby"] if edge["z"] == "b")["z"] = "ring"
        self.assertFalse(periody.Solver(model).problems)

    def test_locked_train_only_conflicts_when_driven(self):
        model = load_model_file(FIXTURES / "cycle.yaml")
        machine = model["stroj"]
        for h in machine["hridele"][1:]:
            del h["smysl"], h["perioda"]
        machine["prvky"].extend(dict(id=k, typ="kolo", zuby=24, ustroji="poh") for k in ("in", "out"))
        drive = dict(id="src", unasec="h-rameno", nese=["in"], pohyb="pevny")
        machine["hridele"].append(drive)
        machine["hridele"][1]["nese"].append("out")
        machine["vazby"].append(dict(typ="zaber", z="in", do="out", uhel=90))
        self.assertFalse(periody.Solver(model).problems)
        del drive["pohyb"]
        drive["perioda"] = "2 h"
        self.assertIn("closed train", str(periody.Solver(model).problems))

        # If the input can match the arm, only that resting solution survives.
        del drive["unasec"]
        drive.update(perioda="1 d", smysl="po-smeru")
        arm = machine["hridele"][0]
        del arm["smysl"], arm["perioda"]
        machine["prvky"].extend(dict(id=k, typ="kolo", zuby=24, ustroji="poh") for k in ("x", "y"))
        drive["nese"].append("x")
        arm["nese"].append("y")
        machine["vazby"].insert(0, dict(typ="zaber", z="x", do="y", uhel=90))
        solver = periody.Solver(model)
        self.assertFalse(solver.problems)
        self.assertEqual(solver.local_rates("h-a"), [0])
        self.assertEqual(solver.absolute("h-rameno"), [1])

    def test_unknown_carrier_sense_preserves_both_absolute_periods(self):
        model = load_model_file(Path(__file__).parent / "fixtures/carrier.yaml")
        machine = model["stroj"]
        source, arm, wheel, other = machine["hridele"]
        for order in ([source, arm, wheel, other], [other, wheel, arm, source]):
            machine["hridele"] = order
            for sense, local in periody.SENSE.items():
                wheel["smysl"] = sense
                arm.pop("smysl", None)
                solver = periody.Solver(model)
                self.assertEqual(solver.relative("h-a"), (12 * local, True))
                self.assertEqual(solver.relative("h-b"), (-24 * local, True))
                self.assertCountEqual(solver.absolute("h-a"), [12 * local + 1, 12 * local - 1])
                value = sections(model)["Revolution time in the fixed frame"]["h-a"]
                self.assertCountEqual([v.split()[0] for v in value.split(" or ")], ["24/13", "24/11"])
                for direction, sign in periody.SENSE.items():
                    arm["smysl"] = direction
                    self.assertEqual(periody.Solver(model).absolute("h-a"), [12 * local + sign])

    def test_link_accepts_either_possible_absolute_period(self):
        source = dict(id="input", typ="vstup", odkud=dict(soubor="carrier.yaml", prvek="a"))
        arbor = dict(id="h-input", nese=["input"])
        model = dict(stroj=dict(prvky=[source], hridele=[arbor]))
        path = Path(__file__).parent / "fixtures/input.yaml"
        for period in ("24/13 h", "24/11 h"):
            arbor["perioda"] = period
            self.assertEqual(periody.links(model, path)[1], [])
        arbor["perioda"] = "2 h"
        problems = periody.links(model, path)[1]
        self.assertEqual(len(problems), 1)
        self.assertIn("24/13 h", problems[0])
        self.assertIn("24/11 h", problems[0])

    def test_missing_teeth_still_constrain_direction_but_not_speed(self):
        for reverse in (False, True):
            model = carrier_pair()
            machine = model["stroj"]
            _, a, b = machine["hridele"]
            gear = machine["prvky"][2]
            del gear["zuby"]
            if reverse:
                machine["hridele"].reverse()
            for teeth, expected in (("celni", [-11]), ("vnitrni", [13]),
                                    ("kuzelove", [13, -11]), ("snekove", [13, -11])):
                gear["ozubeni"] = teeth
                solver = periody.Solver(model)
                self.assertEqual(solver.absolute("h-a"), expected)
                self.assertFalse(solver.problems)
                self.assertNotIn("Mesh ratios", sections(model))
            gear["ozubeni"] = "celni"
            del b["perioda"]
            self.assertIsNone(periody.Solver(model).relative("h-b"))
            b["perioda"] = "1 h"
            a["smysl"] = "po-smeru"
            self.assertIn("sense of rotation", periody.Solver(model).problems[0])
            del a["perioda"], b["perioda"]
            self.assertIn("sense of rotation", periody.Solver(model).problems[0])

    def test_sense_propagates_backwards_from_a_driven_wheel(self):
        model = carrier_pair()
        machine = model["stroj"]
        arm, a, b = machine["hridele"]
        for order in ([arm, a, b], [arm, b, a], [b, a, arm]):
            machine["hridele"] = order
            result = sections(model)["Revolution time in the fixed frame"]
            self.assertEqual(result["h-a"], "24/11 h (= 2.18182)")
            self.assertFalse(vypocty.calculate(model)["warnings"])
        # A sense with no period at the far end of a chain is enough.
        del b["perioda"], b["smysl"]
        machine["prvky"].append(dict(id="c", typ="kolo", zuby=12, ustroji="poh"))
        machine["hridele"].append(dict(id="h-c", nese=["c"], unasec="h-rameno", smysl="proti-smeru"))
        machine["vazby"].append(dict(typ="zaber", z="b", do="c"))
        for edges in (machine["vazby"], machine["vazby"][::-1]):
            machine["vazby"] = edges
            self.assertEqual(sections(model)["Revolution time in the fixed frame"]["h-a"], "24/11 h (= 2.18182)")
        machine["prvky"][-1]["ozubeni"] = "vnitrni"
        self.assertIn("24/13 h", sections(model)["Revolution time in the fixed frame"]["h-a"])
        machine["prvky"][-1]["ozubeni"] = "kuzelove"
        self.assertIn(" or ", sections(model)["Revolution time in the fixed frame"]["h-a"])

    def test_conflicting_directions_on_parallel_branches_are_always_reported(self):
        model = carrier_pair()
        machine = model["stroj"]
        arm, a, b = machine["hridele"]
        c = dict(b, id="h-c", nese=["c"], smysl="proti-smeru")
        machine["prvky"].append(dict(id="c", typ="kolo", zuby=12, ustroji="poh"))
        machine["vazby"].append(dict(typ="zaber", z="a", do="c"))
        for order in ([arm, a, b, c], [arm, b, a, c], [c, b, a, arm]):
            machine["hridele"] = order
            for edges in (machine["vazby"], machine["vazby"][::-1]):
                machine["vazby"] = edges
                self.assertIn("sense of rotation", periody.Solver(model).problems[0])
                self.assertIn("smysl otáčení", vypocty.calculate(model)["warnings"][0])

    def test_same_frame_mesh_works_without_an_absolute_time_base(self):
        model = carrier_pair()
        machine = model["stroj"]
        arm, a, b = machine["hridele"]
        del arm["perioda"], b["perioda"]
        for order in ([arm, a, b], [b, a, arm]):
            machine["hridele"] = order
            report = sections(model)
            self.assertEqual(report["Revolution time on the carrier"]["h-b"], "1 h")
            self.assertEqual(report["Running time"]["buben"], "6 h")
            self.assertEqual(set(report["Revolution time in the fixed frame"].values()), {"—"})
            self.assertFalse(periody.Solver(model).problems)
            b["perioda"] = "4 h"
            self.assertIn("computed 1 h", periody.Solver(model).problems[0])
            self.assertIn("v modelu je 4 h", vypocty.calculate(model)["warnings"][0])
            self.assertEqual(sections(model)["Running time"]["buben"], "6 h")
            del b["perioda"]
        # An unknown speed of a different arm must not count as the same frame.
        machine["hridele"].append(dict(id="other", nese=["carrier"]))
        machine["prvky"].append(dict(id="carrier", typ="rameno", ustroji="poh"))
        b["unasec"] = "other"
        self.assertIn("missing", sections(model)["Running time"]["buben"])

    def test_missing_assembly_is_not_a_shared_escapement(self):
        model = example("vezni-jici-bici")
        machine = model["stroj"]
        for part in machine["prvky"]:
            if part["id"] in ("krok-typ", "krokove-kolo"):
                del part["ustroji"]
        machine["prvky"].append(dict(id="extra", typ="krokove-kolo", zuby=40))
        machine["hridele"].append(dict(id="h-extra", nese=["extra"], perioda="2 min"))
        rates = sections(model)["Escapement"]
        self.assertIn("unknown", rates["extra"])
        self.assertIn("unknown", rates["krokove-kolo"])

    def test_examples_are_local(self):
        for path in EXAMPLES.glob("*.yaml"):
            model = load_model_file(path)
            with self.subTest(path=path), patch("builtins.open", side_effect=AssertionError):
                result = vypocty.calculate(model)
                self.assertEqual(bool(result["sections"]), bool(model["stroj"].get("hridele")))

    def test_estimate_warning_covers_all_record_types_once(self):
        for lang, message in (("cs", "Výpočet používá jmenovité hodnoty včetně odhadů."),
                              ("en", "Calculations use nominal values including estimates.")):
            model = load_model_file(FIXTURES / "nested-drum.yaml")
            machine = model["stroj"]
            gear = machine["prvky"][2]
            records = [gear, machine["hridele"][1], machine["vazby"][0], machine["ustroji"][0]]
            original = vypocty.calculate(model, lang)
            self.assertEqual(original["warnings"], [])
            expected = dict(original, warnings=[message])
            for record in records:
                for certainty in ("predpoklad", "dolozeno", "odvozeno", "chybi"):
                    with self.subTest(lang=lang, record=record, certainty=certainty):
                        record["jistota"] = certainty
                        self.assertEqual(vypocty.calculate(model, lang),
                                         expected if certainty == "predpoklad" else original)
                del record["jistota"]
            gear["zuby_nejistota"] = 1
            self.assertEqual(vypocty.calculate(model, lang), expected)
            for record in records:
                record["jistota"] = "predpoklad"
            self.assertEqual(vypocty.calculate(model, lang), expected)

    def test_estimated_assembly_without_calculations_needs_no_warning(self):
        self.assertEqual(vypocty.calculate(example("ukazka-prehled")), dict(sections=[], warnings=[]))

    def test_two_independent_trains(self):
        report = sections(example("vezni-jici-bici"))
        self.assertEqual(report["Train ratio"], {"h-barrel-j → h-krokove": "480", "h-barrel-b → h-vetrnik": "336"})
        self.assertEqual(report["Running time"], {"buben-j": "64 h", "buben-b": "missing revolution time"})
        self.assertEqual(report["Escapement"]["krokove-kolo"], "3600 beats/h")

    def test_loose_pinion_does_not_drive_its_arbor_in_either_direction(self):
        for seed in ("h-barrel-j", "h-krokove"):
            model = example("vezni-jici-bici")
            st = model["stroj"]
            for arbor in st["hridele"]:
                if arbor["id"] != seed:
                    arbor.pop("perioda", None)
            pinion = next(p for p in st["prvky"] if p["id"] == "p-stredni")
            baseline = sections(model)
            pinion["ulozeni"] = "treci"
            self.assertEqual(sections(model), baseline)
            pinion["ulozeni"] = "volne"
            self.assertFalse(api.validate(model)[0])
            result = sections(model)
            self.assertEqual(result["Train ratio"], {"h-barrel-b → h-vetrnik": "336"})
            self.assertEqual(result["Mesh ratios"], baseline["Mesh ratios"])
            if seed == "h-barrel-j":
                self.assertIn("missing", result["Escapement"]["krokove-kolo"])
                self.assertIsNone(periody.Solver(model).relative("h-stredni"))
            else:
                self.assertIn("missing", result["Running time"]["buben-j"])
                self.assertIsNone(periody.Solver(model).relative("h-barrel-j"))
            for a, b in (("p-stredni", "stredni-kolo"), ("stredni-kolo", "p-stredni")):
                st["vazby"].append(dict(typ="spojka", druh="pevna", z=a, do=b))
                self.assertEqual(sections(model), baseline)
                st["vazby"].pop()

    def test_loose_mesh_still_requires_two_physical_arbors(self):
        for left, right in (("volne", "pevne"), ("pevne", "volne"), ("volne", "volne")):
            model = example("vezni-jici-bici")
            st = model["stroj"]
            for part in st["prvky"]:
                if part["id"] == "p-stredni":
                    part["ulozeni"] = left
                if part["id"] == "stredni-kolo":
                    part["ulozeni"] = right
            st["vazby"].append(dict(typ="zaber", z="p-stredni", do="stredni-kolo"))
            self.assertFalse(api.validate(model)[0])
            for lang, message in (("cs", "stejné hřídeli"), ("en", "same arbor")):
                with self.subTest(left=left, right=right, lang=lang):
                    result = vypocty.calculate(model, lang)
                    self.assertFalse(result["sections"])
                    self.assertIn(message, result["warnings"][0])
                    self.assertIn("p-stredni → stredni-kolo", result["warnings"][0])
                    self.assertIn("(h-stredni)", result["warnings"][0])

    def test_loose_coupling_ignores_drawing_axis(self):
        model = example("vezni-jici-bici")
        st = model["stroj"]
        for h in st["hridele"]:
            if h["id"] != "h-barrel-j":
                h.pop("perioda", None)
        next(p for p in st["prvky"] if p["id"] == "p-stredni")["ulozeni"] = "volne"
        st["prvky"].append(dict(id="extra", typ="kolo", ustroji="jdouci", zuby=12, ulozeni="volne"))
        st["hridele"].append(dict(id="h-extra", nese=["extra"]))
        for z, d in (("p-stredni", "extra"), ("extra", "p-stredni")):
            st["vazby"].append(dict(typ="spojka", druh="pevna", z=z, do=d))
            for axis in (None, "common"):
                for h in st["hridele"]:
                    if h["id"] in ("h-extra", "h-stredni"):
                        h.pop("osa", None)
                        if axis:
                            h["osa"] = axis
                with self.subTest(z=z, axis=axis):
                    self.assertFalse(api.validate(model)[0])
                    solver = periody.Solver(model)
                    self.assertEqual(solver.local_rates(solver.on["extra"]), [24])
                    self.assertIsNone(solver.relative("h-stredni"))
                    self.assertIsNone(solver.relative("h-extra"))
                    report = sections(model)
                    self.assertEqual(report["Train ratio"], {"h-barrel-b → h-vetrnik": "336"})
                    self.assertIn("missing", report["Escapement"]["krokove-kolo"])
            st["vazby"].pop()

    def test_loose_idler_can_turn_on_a_stationary_arbor(self):
        model = example("vezni-jici-bici")
        st = model["stroj"]
        for arbor in st["hridele"]:
            if arbor["id"] != "h-barrel-j":
                arbor.pop("perioda", None)
            if arbor["id"] == "h-stredni":
                arbor["pohyb"] = "pevny"
        pinion = next(p for p in st["prvky"] if p["id"] == "p-stredni")
        pinion["ulozeni"] = "volne"
        onward = next(e for e in st["vazby"] if e["z"] == "stredni-kolo" and e["typ"] == "zaber")
        onward["z"] = pinion["id"]
        self.assertFalse(api.validate(model)[0])
        self.assertFalse(vypocty.calculate(model)["warnings"])
        result = sections(model)
        self.assertEqual(result["Revolution time in the fixed frame"]["h-stredni"], "fixed")
        # 96/12 × 12/12 × 90/12 = 60. The barrel makes one turn every 8 hours.
        self.assertEqual(result["Train ratio"]["h-barrel-j → h-krokove"], "60")
        self.assertEqual(result["Escapement"]["krokove-kolo"], "450 beats/h")

        # Move the bearing only. Neither endpoint of the striking train
        # should disappear, even if the meshes are listed in reverse order.
        shafts = {h["id"]: h for h in st["hridele"]}
        shafts["h-stredni"]["nese"].remove("p-stredni")
        for support in ("h-vetrnik", "h-barrel-b"):
            shafts[support]["nese"].append("p-stredni")
            for reverse in (False, True):
                with self.subTest(support=support, reverse=reverse):
                    if reverse:
                        st["vazby"].reverse()
                    self.assertFalse(api.validate(model)[0])
                    self.assertEqual(sections(model)["Train ratio"],
                                     {"h-barrel-j → h-krokove": "60", "h-barrel-b → h-vetrnik": "336"})
                    if reverse:
                        st["vazby"].reverse()
            shafts[support]["nese"].remove("p-stredni")

        # Both endpoints may also carry parts of the same loose train.
        shafts["h-barrel-b"]["nese"].append("p-stredni")
        st["prvky"].append(dict(id="extra", typ="kolo", ustroji="jdouci", zuby=12, ulozeni="volne"))
        shafts["h-vetrnik"]["nese"].append("extra")
        onward["z"] = "extra"
        st["vazby"].append(dict(typ="spojka", druh="pevna", z="p-stredni", do="extra"))
        self.assertFalse(api.validate(model)[0])
        self.assertEqual(sections(model)["Train ratio"],
                         {"h-barrel-j → h-krokove": "60", "h-barrel-b → h-vetrnik": "336"})

    def test_loose_terminal_wheels_do_not_hide_the_striking_train(self):
        for support in ("h-pocitadlo", "h-barrel-b", "h-vetrnik"):
            for driven in (True, False):
                model = example("vezni-jici-bici")
                st = model["stroj"]
                expected = sections(model)["Train ratio"]
                wheel = dict(id="extra", typ="kolo", zuby=24, ulozeni="volne")
                st["prvky"].append(wheel)
                next(h for h in st["hridele"] if h["id"] == support)["nese"].append("extra")
                if driven:
                    st["vazby"].append(dict(typ="zaber", z="hlavni-kolo-j", do="extra"))
                else:
                    st["prvky"].append(dict(id="next", typ="kolo", ustroji="jdouci", zuby=12))
                    st["hridele"].append(dict(id="h-next", nese=["next"]))
                    st["vazby"].append(dict(typ="zaber", z="extra", do="next"))
                for assembly in (None, "jdouci", "bici"):
                    with self.subTest(support=support, driven=driven, assembly=assembly):
                        if assembly:
                            wheel["ustroji"] = assembly
                        self.assertFalse(api.validate(model)[0])
                        self.assertEqual(sections(model)["Train ratio"], expected)

    def test_breaks_are_local_to_the_branch_at_each_endpoint(self):
        model = load_model_file(FIXTURES / "loose-endpoints.yaml")
        self.assertFalse(api.validate(model)[0])
        self.assertEqual(sections(model)["Train ratio"], {"drive → output": "7"})
        parts = {p["id"]: p for p in model["stroj"]["prvky"]}
        # An unresolved break in the same assembly must not produce a partial ratio.
        for name in ("loose-in", "loose-out"):
            parts[name]["ustroji"] = "strike"
            self.assertNotIn("Train ratio", sections(model))
            del parts[name]["ustroji"]
            self.assertNotIn("Train ratio", sections(model))
            parts[name]["ustroji"] = "going"
        # Locking both wheels onto their supports restores the entire path.
        for name in ("loose-in", "loose-out"):
            parts[name]["ulozeni"] = "pevne"
        self.assertEqual(sections(model)["Train ratio"], {"source → target": "56"})

    def test_loose_parts_keep_their_own_motion(self):
        model = example("vezni-jici-bici")
        st = model["stroj"]
        for p in st["prvky"]:
            if p["id"] in ("krokove-kolo", "buben-j"):
                p["ulozeni"] = "volne"
        result = sections(model)
        self.assertIn("missing", result["Running time"]["buben-j"])
        self.assertIn("missing", result["Escapement"]["krokove-kolo"])
        self.assertEqual(set(result["Revolution time in the fixed frame"]),
                         {h["id"] for h in st["hridele"]})

    def test_fixed_coupling_on_one_arbor_preserves_both_trains(self):
        model = example("vezni-jici-bici")
        edges = model["stroj"]["vazby"]
        expected = {"h-barrel-j → h-krokove": "480", "h-barrel-b → h-vetrnik": "336"}
        for a, b in (("buben-j", "hlavni-kolo-j"), ("p-stredni", "stredni-kolo"),
                     ("p-krokove", "krokove-kolo")):
            for start, end in ((a, b), (b, a)):
                with self.subTest(start=start, end=end):
                    edges.append(dict(typ="spojka", druh="pevna", z=start, do=end))
                    self.assertEqual(sections(model)["Train ratio"], expected)
                    edges.pop()

    def test_couplings_between_arbors_still_constrain_the_train(self):
        model = example("vezni-jici-bici")
        edges = model["stroj"]["vazby"]
        # A return to the input closes a cycle. A second input or a missing
        # source must also prevent reporting a simple product for this branch.
        for a, b in (("krokove-kolo", "buben-j"), ("pocitadlo", "p-stredni"),
                     ("zavazi-j", "p-stredni")):
            with self.subTest(start=a, end=b):
                edges.append(dict(typ="spojka", druh="pevna", z=a, do=b))
                self.assertEqual(sections(model)["Train ratio"], {"h-barrel-b → h-vetrnik": "336"})
                edges.pop()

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
        self.assertEqual(vypocty.calculate(model)["warnings"], [])
        model["stroj"]["hridele"][0]["perioda"] = "6 h"      # contradicts 96/12 and the 1 h centre arbor
        self.assertIn("45 min", vypocty.calculate(model)["warnings"][0])
        for h in model["stroj"]["hridele"]:
            h.pop("perioda", None)
        report = sections(model)
        self.assertEqual(report["Train ratio"]["h-barrel → h-krokove"], "480")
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

    def test_integer_valued_counts_are_exact_and_do_not_mutate_the_model(self):
        for name in ("vezni-jici-bici", "ukazka-rozvod"):
            model = example(name)
            expected = vypocty.calculate(model)
            fields = [(p, k) for p in model["stroj"]["prvky"] for k in ("zuby", "chody") if k in p]
            for part, key in fields:
                part[key] = float(part[key])
            with self.subTest(name=name):
                self.assertEqual(vypocty.calculate(model), expected)
                self.assertTrue(all(type(p[k]) is float for p, k in fields))
        for key in ("zuby", "chody"):
            for bad in (0, -1.0, 3.5, True, "12"):
                with self.subTest(key=key, bad=bad):
                    model = example("ukazka-rozvod")
                    next(p for p in model["stroj"]["prvky"] if key in p)[key] = bad
                    result = api.calculations(model)
                    self.assertTrue(result["warnings"])
                    self.assertEqual(result["sections"], [])

    def test_mesh_on_one_arbor_is_not_a_shorter_train(self):
        model = example("ukazka-jednoduchy")
        shafts = model["stroj"]["hridele"]
        shafts[0]["nese"].extend(shafts.pop(1)["nese"])
        for lang, message in (("en", "same arbor"), ("cs", "stejné hřídeli")):
            with self.subTest(lang=lang):
                result = vypocty.calculate(model, lang)
                self.assertEqual(result["sections"], [])
                self.assertIn(message, result["warnings"][0])
                self.assertIn("hlavni-kolo → p-stredni", result["warnings"][0])
                self.assertIn("h-barrel", result["warnings"][0])
                self.assertEqual(periody.Solver(model, lang).problems, result["warnings"])

    def test_local_period_survives_unknown_or_later_carrier(self):
        drum = dict(id="drum", nese=["barrel"], unasec="arm", perioda="2 h", smysl="po-smeru")
        arm = dict(id="arm", nese=["carrier"], smysl="po-smeru")
        parts = [dict(id="barrel", typ="buben", otacky=6), dict(id="carrier", typ="rameno")]
        for order in ([drum, arm], [arm, drum]):
            for known in (True, False):
                with self.subTest(first=order[0]["id"], known=known):
                    if known:
                        arm["perioda"] = "1 d"
                    else:
                        arm.pop("perioda", None)
                    model = dict(stroj=dict(prvky=parts, hridele=order))
                    report = sections(model)
                    self.assertEqual(report["Running time"]["barrel"], "12 h")
                    self.assertEqual(report["Revolution time on the carrier"]["drum"], "2 h · given")
                    absolute = report["Revolution time in the fixed frame"]["drum"]
                    self.assertEqual(absolute.split()[0], "24/13" if known else "—")

    def test_worm_sense_does_not_depend_on_the_seed(self):
        model = example("ukazka-planetova")
        machine = model["stroj"]
        machine["vazby"] = [v for v in machine["vazby"] if v["z"] != "kuzel-b"]
        annual = next(h for h in machine["hridele"] if h["id"] == "h-rocni")
        for reverse in (False, True):
            if reverse:
                machine["hridele"].reverse()
            for sense, expected in ((None, ["365/366", "365/364"]), ("po-smeru", ["365/366"]),
                                    ("proti-smeru", ["365/364"])):
                with self.subTest(reverse=reverse, sense=sense):
                    if sense:
                        annual["smysl"] = sense
                    else:
                        annual.pop("smysl", None)
                    report = sections(model)
                    absolute = report["Revolution time in the fixed frame"]["h-rocni"]
                    self.assertEqual([x.split()[0] for x in absolute.split(" or ")], expected)
                    self.assertTrue(report["Revolution time on the carrier"]["h-rocni"].startswith("365 d"))

    def test_worm_still_has_two_senses_without_an_explicit_angle(self):
        model = example("ukazka-planetova")
        machine = model["stroj"]
        arbors = {h["id"]: h for h in machine["hridele"]}
        arbors["h-sroub"]["smysl"] = "po-smeru"
        del arbors["h-rocni"]["smysl"]
        del next(v for v in machine["vazby"] if v["z"] == "sroub")["uhel"]
        periods = sections(model)["Revolution time in the fixed frame"]["h-rocni"]
        self.assertEqual([x.split()[0] for x in periods.split(" or ")], ["365/366", "365/364"])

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
        self.assertEqual(report["Train ratio"], {
            "h-snek → h-korunove": "336", "h-snek → h-signal": "6", "h-snek → h-slunce": "1/1476",
        })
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


class SiteTests(unittest.TestCase):
    def test_specification_pages_match_markdown(self):
        spec = EXAMPLES.parent / "spec"
        for source, target in [("specifikace.md", "index.html"), ("specification.en.md", "en.html")]:
            digest = hashlib.sha256((spec / source).read_bytes()).hexdigest()
            self.assertIn(digest, (spec / target).read_text().splitlines()[1], "Run python3 tools/spec_html.py")

    def test_english_examples_keep_the_same_mechanisms(self):
        def mechanism(value):
            if isinstance(value, list):
                return [mechanism(v) for v in value]
            if isinstance(value, dict):
                prose = {"nazev", "popis", "pozn", "ukazuje", "cil", "material", "lano",
                         "autor", "misto", "datace", "sbirka", "reference", "doklad"}
                return {k: (periody.period(v) if k == "perioda" else mechanism(v))
                        for k, v in value.items() if k not in prose}
            return value

        for path in EXAMPLES.glob("*.yaml"):
            with self.subTest(model=path.name):
                cs = path.read_text()
                en = (EXAMPLES / "en" / path.name).read_text()
                original, translated = api.load_model(cs), api.load_model(en)
                api.validator().validate(translated)
                self.assertNotEqual(original["hlavicka"]["nazev"], translated["hlavicka"]["nazev"])
                self.assertEqual(mechanism(original), mechanism(translated))
                self.assertEqual(api.calculation_text(cs, "en"), api.calculation_text(en, "en"))
                self.assertEqual(api.render(cs, "D", "en"), api.render(en, "D", "en"))
                api.to_linear(en)


class DiagramTests(unittest.TestCase):
    def test_carried_idler_stands_between_the_wheels_it_joins(self):
        built = render_svg.build(load_model_file(EXAMPLES / "olomouc-orloj-1811.yaml"))
        self.assertEqual(built["row"]["kolo-59"], built["row"]["p-6"])
        self.assertEqual(built["row"]["p-6"], built["row"]["kolo-30"])
        wheel, idler, planet = (built["corder"].index(built["col_of"](gear)) for gear in ("kolo-59", "p-6", "kolo-30"))
        self.assertIn(idler, range(min(wheel, planet) + 1, max(wheel, planet)))

    def test_prague_1866_train(self):
        for lang in ("cs", "en"):
            with self.subTest(lang=lang):
                path = EXAMPLES / ("en" if lang == "en" else "") / "praga-orloj.yaml"
                model = load_model_file(path)
                movement = model["stroj"]
                arbors = {a["id"]: a for a in movement["hridele"]}
                parts = {p["id"]: p for p in movement["prvky"]}
                mount = {e: a for a, h in arbors.items() for e in h["nese"]}
                meshes = [(v["z"], v["do"]) for v in movement["vazby"] if v["typ"] == "zaber"]
                self.assertCountEqual([(parts[a].get("zuby", parts[a].get("chody")), parts[b]["zuby"])
                                       for a, b in meshes],
                                      [(112, 7), (72, 12), (60, 61), (24, 365), (24, 366), (24, 379),
                                       (157, 26), (28, 169), (2, 57)])
                for a, b in meshes:
                    if a == "sroub-koule":
                        continue
                    distance = abs(arbors[mount[a]]["poloha"][1] - arbors[mount[b]]["poloha"][1])
                    self.assertAlmostEqual(parts[a]["roztecny_prumer"] + parts[b]["roztecny_prumer"],
                                           2 * distance)
                self.assertEqual(mount["p-y"], mount["p-x"])
                self.assertEqual(mount["kolo-w"], mount["p-slunce"])
                self.assertEqual(mount["p-zverokruh"], mount["p-slunce"])
                self.assertEqual(mount["kolo-v"], mount["p-mesic"])
                self.assertNotEqual(mount["kolo-v"], mount["kolo-w"])
                self.assertEqual(arbors[mount["kolo-v"]]["osa"], arbors[mount["kolo-w"]]["osa"])
                wheels = ["kolo-zverokruh", "kolo-slunce", "kolo-mesic"]
                self.assertEqual(len({arbors[mount[e]]["osa"] for e in wheels}), 1)
                self.assertEqual(len({mount[e] for e in wheels}), 3)
                self.assertEqual({parts[e]["vnejsi_prumer"] for e in wheels}, {1160})
                solver = periody.Solver(model)
                self.assertEqual(solver.problems, [])
                self.assertEqual(solver.absolute("h-slunce"), [1])
                self.assertEqual(solver.absolute("h-vetrnik"), [1440])
                speed = solver.absolute("h-trubka")[0] / solver.absolute("h-pastorek")[0]
                self.assertEqual(speed, Fraction(4396, 4394))
                moon = solver.absolute("h-mesic")[0]
                self.assertEqual(moon, Fraction(804468, 832663))
                self.assertAlmostEqual(1 / (solver.absolute("h-zverokruh")[0] - moon), 27.321685, places=6)
                self.assertEqual(moon - solver.absolute("h-koule")[0], moon * Fraction(2, 57))

    def test_italian_front_pairs_match_drawn_parts_and_live_edits(self):
        for city, count in (("cremona-torrazzo", 9), ("clusone-fanzago", 7)):
            for lang in ("cs", "en"):
                path = EXAMPLES / ("en" if lang == "en" else "") / f"{city}.yaml"
                suffix = "-en" if lang == "en" else ""
                published = EXAMPLES.parent / "render" / f"{city}-front{suffix}.svg"
                self.assertEqual(api.render(path.read_text(), "E", lang), published.read_text())
                model = load_model_file(path)
                st = model["stroj"]
                parts = {p["id"]: p for p in st["prvky"]}
                links = [(v["z"], v["do"]) for v in st["vazby"] if v["typ"] == "zaber"]
                self.assertEqual(len(links), count)
                st["vazby"].reverse()
                if "sroub-drak" in parts:
                    parts["sroub-drak"]["chody"] = 2
                else:
                    # Equal counts must not conflate the two ends of the conical pinion.
                    parts["kolo-mesic"]["zuby"] = 57
                for style in ("web", "tisk", "tisk-barva", "prezentace", "clanek"):
                    with self.subTest(city=city, lang=lang, style=style):
                        regions = []
                        svg = ET.fromstring(api.render(yaml.safe_dump(model), "E", lang, style, regions=regions))
                        drawn = {r["id"]: r for r in regions}
                        groups = svg.findall(".//{*}g[@class='astro-mesh']")
                        self.assertEqual(len({g.get("id") for g in groups}), count)
                        found = []
                        for group in groups:
                            self.assertEqual(group.get("display"), "none")
                            # The inset has its own local coordinates. Only check the main projection here.
                            shapes = group.findall("./*[@data-part]")
                            b, a = [shape.get("data-part") for shape in shapes]
                            found.append((a, b))
                            n = parts[a].get("chody") or parts[a]["zuby"]
                            self.assertEqual(group.get("data-teeth"), f'{n} → {parts[b]["zuby"]}')
                            for shape in shapes:
                                region = drawn[shape.get("data-part")]
                                if shape.tag.endswith("rect"):
                                    self.assertEqual(shape.get("data-part"), "sroub-drak")
                                    for axis, dim in (("x", "width"), ("y", "height")):
                                        half = float(shape.get(dim)) / 2
                                        self.assertEqual(half, region["r" + axis])
                                        self.assertAlmostEqual(float(shape.get(axis)) + half, region[axis])
                                else:
                                    coords = tuple(float(shape.get(k)) for k in ("cx", "cy", "r"))
                                    self.assertEqual(coords, (region["x"], region["y"], region["rx"]))
                        self.assertCountEqual(found, links)

    def test_italian_front_requires_a_matching_directed_link(self):
        model = example("clusone-fanzago")
        links = model["stroj"]["vazby"]
        link = next(v for v in links if v.get("z") == "p-19" and v.get("do") == "kolo-mesic")
        links.remove(link)
        svg = api.render(yaml.safe_dump(model), "E")
        self.assertNotIn('id="mesh-c3-4"', svg)
        self.assertIn('id="mesh-c3-5"', svg)
        self.assertIn('id="mesh-c-fg"', svg)
        # A partial model may still have links before the arbors are assigned.
        model["stroj"]["hridele"] = []
        self.assertNotIn("astro-mesh", api.render(yaml.safe_dump(model), "E"))

    def test_prague_selectable_meshes_follow_pitch_circles(self):
        pairs = {
            "going-1": ("going", "p-koruna"),
            "going-2": ("kolo-koruna", "p-mezi"),
            "going-3": ("kolo-mezi", "kolo-vetrnik"),
            "sun": ("p-slunce", "kolo-slunce"),
            "zodiac": ("p-zverokruh", "kolo-zverokruh"),
            "moon": ("p-mesic", "kolo-mesic"),
            "correction-1": ("kolo-w", "p-y"),
            "correction-2": ("p-x", "kolo-v"),
        }
        for lang in ("cs", "en"):
            model = example(("en/" if lang == "en" else "") + "praga-orloj")
            parts = {p["id"]: p for p in model["stroj"]["prvky"]}
            # Reordering links must not swap the two stages or the three going meshes.
            model["stroj"]["vazby"].reverse()
            parts["kolo-w"]["zuby"] = 158
            for style in ("web", "tisk", "tisk-barva", "prezentace", "clanek"):
                with self.subTest(lang=lang, style=style):
                    regions = []
                    svg = ET.fromstring(api.render(yaml.safe_dump(model), "E", lang, style, regions=regions))
                    discs = {r["id"]: (r["x"], r["y"], r["rx"]) for r in regions}
                    groups = svg.findall(".//{*}g[@class='astro-mesh']")
                    self.assertCountEqual([g.get("id") for g in groups], ["mesh-" + key for key in pairs])
                    for g in groups:
                        self.assertEqual(g.get("display"), "none")
                        key = g.get("id").removeprefix("mesh-")
                        a, b = pairs[key]
                        counts = f'{parts[a]["zuby"]} → {parts[b]["zuby"]}'
                        self.assertEqual(g.get("data-teeth"), counts)
                        self.assertIn(counts, list(g.itertext()))
                        self.assertIn(f"{a} → {b}", list(g.itertext()))
                        if key.startswith("correction"):
                            self.assertIn("Oprava Měsíce" if lang == "cs" else "Lunar correction", "".join(g.itertext()))
                        wheels = g.findall("{*}circle[@fill-opacity]")
                        self.assertEqual([tuple(float(c.get(k)) for k in ("cx", "cy", "r")) for c in wheels],
                                         [discs[a], discs[b]])
                        point = g.findall("{*}circle")[-1]
                        for part in (a, b):
                            x, y, radius = discs[part]
                            distance = ((float(point.get("cx"))-x)**2 + (float(point.get("cy"))-y)**2)**0.5
                            self.assertAlmostEqual(distance, radius, delta=0.02)

    def test_prague_diagrams_match_live_editor(self):
        for lang in ("cs", "en"):
            path = EXAMPLES / ("en" if lang == "en" else "") / "praga-orloj.yaml"
            source = path.read_text()
            for layer, view in (("C", ""), ("E", "-front"), ("D", "-cifernik")):
                with self.subTest(lang=lang, layer=layer):
                    regions = []
                    svg = api.render(source, layer, lang, regions=regions)
                    suffix = "-en" if lang == "en" else ""
                    published = EXAMPLES.parent / "render" / f"praga-orloj{view}{suffix}.svg"
                    self.assertEqual(svg.strip(), published.read_text().strip())
                    # The first region is the wheel. Later ones include its tooth-count label.
                    centers = {}
                    for r in regions:
                        centers.setdefault(r["id"], (r["x"], r["y"]))
                    if layer == "C":
                        for v in load_model_file(path)["stroj"]["vazby"]:
                            if v["typ"] == "zaber":
                                self.assertEqual(centers[v["z"]][1], centers[v["do"]][1])
                    if layer == "E":
                        for pair in ("157 → 26", "28 → 169", "24 → 379", "2 → 57"):
                            self.assertIn(pair, svg)
                        self.assertIn("Lunar correction" if lang == "en" else "Oprava Měsíce", svg)
                        self.assertEqual(centers["kolo-mesic"], centers["kolo-slunce"])
                        self.assertNotEqual(centers["kolo-w"], centers["kolo-v"])
                    if layer == "D":
                        self.assertEqual(svg.count(">XII</text>"), 2)
                        self.assertLess(svg.index('id="earth"'), svg.index(">Moon<" if lang == "en" else ">Měsíc<"))

    def test_astrolabe_wheels_turn_independently_on_one_axis(self):
        for lang in ("cs", "en"):
            path = EXAMPLES / ("en" if lang == "en" else "") / "orloj-astrolab.yaml"
            machine = load_model_file(path)["stroj"]
            wheels = {"kolo-hvezd", "kolo-slunce", "kolo-mesic"}
            carriers = {part: arbor for arbor in machine["hridele"] for part in arbor["nese"] if part in wheels}
            self.assertEqual(set(carriers), wheels)
            self.assertEqual(len({h["id"] for h in carriers.values()}), 3)
            self.assertEqual(len({h["osa"] for h in carriers.values()}), 1)
            source = path.read_text()
            self.assertEqual(api.to_linear(source, lang).count("@1"), 3)
            parts = {p["id"]: p for p in machine["prvky"]}
            meshes = [(v["z"], v["do"]) for v in machine["vazby"] if v["typ"] == "zaber" and v["do"] in wheels]
            drive = next(h for h in machine["hridele"] if h["id"] == "h-pohon")
            self.assertEqual(len(meshes), 3)
            self.assertEqual({w for _, w in meshes}, wheels)
            self.assertEqual({p for p, _ in meshes}, set(drive["nese"]))
            self.assertEqual(len(set(drive["nese"])), 3)
            self.assertEqual({parts[w]["zuby"] for w in wheels}, {365, 366, 379})
            regions = []
            svg = ET.fromstring(api.render(source, "E", lang, regions=regions))
            groups = {g.get("id"): g for g in svg.findall(".//{*}g[@class='astro-mesh']")}
            self.assertEqual(set(groups), {"mesh-sun", "mesh-zodiac", "mesh-moon"})
            for key, name, z in (("sun", "slunce", 366), ("zodiac", "hvezd", 365), ("moon", "mesic", 379)):
                group = groups["mesh-" + key]
                self.assertEqual(group.get("display"), "none")
                labels = list(group.itertext())
                self.assertIn(f"24 → {z}", labels)
                self.assertIn(f"p-{name} → kolo-{name}", labels)
            centers = {r["id"]: (r["x"], r["y"]) for r in regions}
            self.assertEqual(len({centers[w] for w in wheels}), 1)
            self.assertEqual(len({centers[p] for p in drive["nese"]}), 1)
            for pinion, wheel in meshes:
                p, w = parts[pinion], parts[wheel]
                self.assertEqual(p["zuby"], 24)
                self.assertNotEqual(centers[pinion], centers[wheel])
                self.assertAlmostEqual(p["roztecny_prumer"] / 24, w["roztecny_prumer"] / w["zuby"])
                self.assertAlmostEqual((p["roztecny_prumer"] + w["roztecny_prumer"]) / 2, 195)
            count, deviation = render_front.plan.report
            self.assertEqual(count, 4)
            self.assertAlmostEqual(deviation, 0)

    def test_sunset_scale_pairs_opposite_seasons_at_the_same_angle(self):
        source = (EXAMPLES / "cech-1525.yaml").read_text()
        for lang, style in itertools.product(("cs", "en"), ("web", "tisk", "tisk-barva", "prezentace", "clanek")):
            with self.subTest(lang=lang, style=style):
                svg = ET.fromstring(api.render(source, "D", lang, style))
                scale = svg.find(".//{*}g[@data-scale='sunset']")
                self.assertIsNotNone(scale)
                letters = scale.findall("{*}text")
                self.assertEqual("".join(t.text for t in letters), "CAPATGSSLVLC")
                angles = [float(t.get("transform").split()[0].removeprefix("rotate(")) for t in letters]
                for outer, inner in zip(angles[:6], angles[6:]):
                    self.assertAlmostEqual(inner - outer, 180)
                self.assertTrue(-30 < angles[0] < angles[2] < 0 < angles[3] < angles[5] < 30)

    def test_equinox_legend_requires_the_drawn_arrow_and_outer_xii(self):
        for lang, phrase in (("cs", "šipka u 18 pod XII"), ("en", "arrow at 18 under XII")):
            source = (EXAMPLES / ("en" if lang == "en" else "") / "cech-1525.yaml").read_text()
            self.assertIn(phrase, api.render(source, "D", lang))
            edits = {
                "cs": [("{ u: 18, druh: ukazatel }, ", ""), ("u: 18", "u: 17"),
                       ("pohyb: otocny", "pohyb: pevny"), ("nahore: rak", "nahore: lev"),
                       ('nahore: "12"', 'nahore: "9"'), ("cislice: rimske", "cislice: arabske")],
                "en": [("{ at: 18, kind: pointer }, ", ""), ("at: 18", "at: 17"),
                       ("motion: rotatable", "motion: fixed"), ("top: cancer", "top: leo"),
                       ('top: "12"', 'top: "9"'), ("numerals: roman", "numerals: arabic")],
            }
            for old, new in edits[lang]:
                with self.subTest(lang=lang, change=old):
                    changed = source.replace(old, new, 1)
                    self.assertNotEqual(source, changed)
                    api.validator().validate(api.load_model(changed))
                    svg = api.render(changed, "D", lang)
                    self.assertIn('data-scale="sunset"', svg)
                    self.assertNotIn(phrase, svg)

    def test_sunset_scale_uses_the_enabled_ring_touching_the_zodiac(self):
        def pointers(svg):
            # Neither the Sun nor the Moon should reach into the outer degree band.
            return [p.get("d") for p in ET.fromstring(svg).findall(".//{*}path[@fill-opacity='0.85']")]

        model = example("cech-1525")
        original = pointers(api.render(yaml.safe_dump(model), "D", "en"))
        self.assertEqual(len(original), 2)
        rings = next(p["prstence"] for p in model["stroj"]["prvky"] if "prstence" in p)
        inner = next(r for r in rings if r["druh"] == "stupne")
        outer = dict(druh="stupne", vnejsi=195, vnitrni=189, deleni=10)
        rings.insert(rings.index(inner), outer)
        inner["vnejsi"] = 189
        for inferred, first, second in itertools.product((False, True), repeat=3):
            with self.subTest(inferred=inferred, first=first, second=second):
                if inferred:
                    inner.pop("vnitrni", None)
                outer["stupnice_zapadu"] = first
                inner["stupnice_zapadu"] = second
                api.validator().validate(model)
                svg = api.render(yaml.safe_dump(model), "D", "en")
                self.assertEqual(svg.count('data-scale="sunset"'), int(second))
                self.assertIn("zodiac divided every 10°", svg)
                self.assertEqual("5° divisions and sunset scale" in svg, second)
                self.assertEqual("arrow at 18 under XII" in svg, second)
                if second:
                    self.assertEqual(pointers(svg), original)

    def test_integral_floats_preserve_linear_notation_drawings_and_hit_regions(self):
        for name in ("vezni-jici-bici", "cech-1525", "ukazka-rozvod", "ukazka-planetova"):
            model = example(name)
            original = yaml.safe_dump(model)
            for part in model["stroj"]["prvky"]:
                for key in ("zuby", "chody", "zuby_segmentu", "zuby_nejistota"):
                    if key in part:
                        part[key] = float(part[key])
            decimal = yaml.safe_dump(model)
            self.assertNotEqual(original, decimal)
            with self.subTest(name=name, layer="B"):
                self.assertEqual(api.to_linear(decimal), api.to_linear(original))
            for layer in ("C", "E"):
                with self.subTest(name=name, layer=layer):
                    before, after = [], []
                    self.assertEqual(api.render(decimal, layer, regions=after),
                                     api.render(original, layer, regions=before))
                    self.assertEqual(after, before)

    def test_blocked_leader_is_still_available_as_a_fallback(self):
        sheet = render_front.Sheet()
        sheet.W = 140
        owner = sheet.part(100, 50, 12)
        sheet.boxes.append((15, 30, 95, 90))
        sheet.put([(135, 50, "start")], "abc", 10, "black", owner=owner, leads=[(50, 50, "start")])
        self.assertEqual(len(sheet.leaders), 1)
        model = example("cech-1525")
        fusee = next(p for p in model["stroj"]["prvky"] if p["id"] == "snek")
        fusee.update(poloha=[40, 0], prumer="23 mm " + "x" * 124)
        self.assertIn(fusee["prumer"], api.render(yaml.safe_dump(model), "E"))

    def test_merged_gears_share_the_drawn_circle(self):
        model = example("cech-1525")
        original = api.render(yaml.safe_dump(model), "E")
        gear = next(p for p in model["stroj"]["prvky"] if p["id"] == "kolo-g")
        gear["roztecny_prumer"] = 93.8
        regions = []
        self.assertEqual(api.render(yaml.safe_dump(model), "E", regions=regions), original)
        circles = {r["id"]: (r["x"], r["y"], r["rx"]) for r in regions}
        self.assertEqual(circles["kolo-g"], circles["kolo-d"])

    def test_meshing_pin_circle_is_selectable_in_both_views(self):
        source = (EXAMPLES / "cech-1525.yaml").read_text()
        for layer in ("C", "E"):
            regions = []
            api.render(source, layer, regions=regions)
            ids = {r["id"] for r in regions}
            self.assertIn("kolicky-b", ids)
            self.assertNotIn("kolik-signalu", ids)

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

    def test_editor_links_match_original_sources_and_leave_svg_unchanged(self):
        for path in sorted(EXAMPLES.rglob("*.yaml")):
            lang = "en" if path.parent.name == "en" else "cs"
            text = "# 🕰 id: misleading\n" + path.read_text()
            ranges = {}
            issues = diagnostics.diagnose(text, lang, ranges=ranges)
            self.assertFalse([i for i in issues if i["level"] == "error"], path)
            definitions = {ident: text[a:b] for ident, a, b in ranges["definitions"]}
            for ident, record in definitions.items():
                self.assertIn(ident, record)
            for ident, a, b in ranges["references"]:
                self.assertEqual(yaml.safe_load(text[a:b]), ident)
            for layer in ("C", "E", "D", "overview"):
                with self.subTest(path=path, layer=layer):
                    regions = []
                    svg = api.render(text, layer, lang, regions=regions, editor=True)
                    self.assertEqual(svg, api.render(text, layer, lang))
                    for region in regions:
                        self.assertIn(region["id"], definitions)
                        self.assertGreater(region["rx"], 0)
                    if layer == "overview":
                        self.assertTrue(regions)

    def test_source_links_keep_alias_uses_separate_from_the_definition(self):
        for folder, lang, field in (("", "cs", "z"), ("en", "en", "from")):
            text = (EXAMPLES / folder / "ukazka-jednoduchy.yaml").read_text()
            text = text.replace("id: hlavni-kolo,", "id: &wheel hlavni-kolo,")
            text = text.replace("[buben, hlavni-kolo]", "[buben, *wheel]")
            text = text.replace(field + ": hlavni-kolo,", field + ": *wheel,")
            ranges = {}
            self.assertEqual(diagnostics.diagnose(text, lang, ranges=ranges), [])
            uses = [text[a:b] for ident, a, b in ranges["references"] if ident == "hlavni-kolo"]
            self.assertEqual(uses, ["*wheel", "*wheel"])
            self.assertIn("id: &wheel hlavni-kolo", next(text[a:b] for ident, a, b in ranges["definitions"]
                                                         if ident == "hlavni-kolo"))

    def test_link_ranges_follow_merge_precedence_and_stop_at_alias(self):
        text = """movement:
  elements:
    - &wheel {id: wheel, type: wheel}
    - &pin {id: pin, type: pinion}
  arbors:
    - id: shaft
      carries:
        - &name pin
        - *name
    # comment outside the record
  links:
    - {<<: [{from: wheel}, {from: pin}], to: *name}
"""
        loader = diagnostics._LinkLoader(text)
        try:
            root = loader.get_single_node()
            spans = diagnostics.source_ranges(root, True, loader.alias_spans)
        finally:
            loader.dispose()
        self.assertTrue(text[slice(*spans["definitions"][-1][1:])].endswith("- *name"))
        self.assertEqual([(ident, text[a:b]) for ident, a, b in spans["references"]],
                         [("pin", "&name pin"), ("pin", "*name"), ("wheel", "wheel"), ("pin", "*name")])

    def test_editor_uses_current_winding_geometry(self):
        for name, targets in (("cech-1525", {"ctyrhran", "klicek"}),
                              ("vezni-jici-bici", {"ctyrhran-j", "klika-j", "ctyrhran-b", "klika-b"})):
            regions = []
            api.render((EXAMPLES / (name + ".yaml")).read_text(), "C", regions=regions, editor=True)
            self.assertTrue(targets.issubset({r["id"] for r in regions}), name)

    def test_source_links_skip_comments_and_distinguish_inline_records(self):
        text = """# 🕰
movement:
  elements:
    - id: wheel
      type: wheel
      note: |
        id: pinion
    # id: other
    - {id: pinion, type: pinion}
  arbors: [{id: first, carries: [wheel]}, {id: second, carries: [pinion]}]
"""
        spans = diagnostics.source_ranges(yaml.compose(text), True)
        defs = {ident: text[a:b] for ident, a, b in spans["definitions"]}
        self.assertEqual(defs["wheel"], "id: wheel\n      type: wheel\n      note: |\n        id: pinion\n")
        self.assertEqual(defs["pinion"], "{id: pinion, type: pinion}")
        self.assertEqual(defs["second"], "{id: second, carries: [pinion]}")
        self.assertEqual([text[a:b] for _, a, b in spans["references"]], ["wheel", "pinion"])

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

    def test_eccentric_dial_rings_are_marked(self):
        doc = example("clusone-fanzago")
        rings = next(p for p in doc["stroj"]["prvky"] if p["id"] == "cifernik")["prstence"]
        eccentric = render_dial.render(doc)
        ET.fromstring(eccentric)
        for text in ("apogeum", "perigeum", "střed 38 mm mimo osu", "střed 27 mm k 270°"):
            self.assertIn(text, eccentric)
        for ring in rings:
            for key in ("vystrednost", "vystrednost_uhel", "apsidy"):
                ring.pop(key, None)
        concentric = render_dial.render(doc)
        self.assertNotIn("mimo osu", concentric)
        self.assertNotIn("apogeum", concentric)


if __name__ == "__main__":
    unittest.main()
