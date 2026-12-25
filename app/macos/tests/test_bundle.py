"""Integration tests against a built, signed .app, without a GUI session."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import unittest
from base64 import urlsafe_b64encode
from hashlib import sha256
from importlib.metadata import distributions
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
REPO = APP.parents[1]
BUNDLE = Path(os.environ.get("HORONOTACE_APP", APP / "build/DerivedData/Build/Products/Release/Horonotace.app")).resolve()
RES = BUNDLE / "Contents/Resources"
PYTHON = RES / "python/bin/python3.12"
ROOT = RES / "horonotace"
SITE = Path("lib/python3.12/site-packages")
# Always check the checkout, temporary interpreter and linker debug map.
BUILD_PREFIXES = (os.fsencode(REPO) + b"/", os.fsencode(APP / "build") + b"/",
                  b"/build/python.", b"/Build/Intermediates.noindex/")


def has_build_path(data, home, wheel_file=None):
    """Reject local paths, even in a dependency that also contains upstream paths."""
    if any(prefix in data for prefix in BUILD_PREFIXES):
        return True
    prefix = os.fsencode(home) + b"/"
    if prefix not in data:
        return False

    # A wheel may have been built under the same home as our CI job. Verify
    # the pre-signing copy against its wheel RECORD before trusting any paths.
    if wheel_file is None or not wheel_file.hash or wheel_file.hash.mode != "sha256":
        return True
    original = wheel_file.locate().read_bytes()
    digest = urlsafe_b64encode(sha256(original).digest()).decode().rstrip("=")
    if digest != wheel_file.hash.value:
        return True

    # Signing changes Mach-O bytes, but leaves embedded path strings in place.
    def references(content):
        return [(m.start(), m.group()) for m in re.finditer(re.escape(prefix) + rb"[^\0\r\n]*", content)]

    return references(data) != references(original)


class BundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workdir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.workdir.cleanup)

    def verify(self, path):
        subprocess.run(["codesign", "--verify", "--strict", "--deep", path], check=True)

    def test_signatures(self):
        binaries = [PYTHON, *(RES / "python").rglob("*.dylib"), *(RES / "python").rglob("*.so")]
        self.assertTrue(any(f.parent.name == "rpds" for f in binaries))
        for binary in binaries:
            self.verify(binary)
        self.verify(BUNDLE)
        print(f"Verified the app and {len(binaries)} nested binaries")

    def test_resources(self):
        self.assertEqual((ROOT / "slovnik-typu.md").read_bytes(), (REPO / "spec/slovnik-typu.md").read_bytes())
        tools = "render_svg render_front render_dial render_prehled styly i18n symboly terse notation yaml_merge yaml_source gear_counts periody vypocty api".split()
        sources = {
            "tools": [REPO / "tools" / (name + ".py") for name in tools],
            "core": list((APP / "core").glob("*.py")),
            "schema": [REPO / "schema/horonotace.schema.json", REPO / "schema/horonotace.en.schema.json"],
            "examples": list((REPO / "examples").glob("*.yaml")),
        }
        for folder, files in sources.items():
            target = ROOT / folder
            actual = {f.name for f in target.iterdir() if f.name != "__pycache__"}
            self.assertEqual(actual, {f.name for f in files})
            for file in files:
                self.assertEqual(file.read_bytes(), (target / file.name).read_bytes(), file.name)
            for bytecode in target.rglob("*.pyc"):
                self.assertIn(bytecode.name.split(".")[0] + ".py", actual)
        for path in RES.rglob("*"):
            self.assertFalse(path.stat().st_mode & 0o022, f"Writable by group or others: {path}")
            required = 0o005 if path.is_dir() or path == PYTHON else 0o004
            self.assertEqual(path.stat().st_mode & required, required, str(path))

    def test_wheel_home_collision(self):
        # Model signing a wheel built on another machine with the same home.
        home = Path("/Users/runner")
        original = b"\0/Users/runner/src/lib.rs\0"
        signed = original + b"signature"
        prepared = Path(self.workdir.name) / "prepared"
        info = prepared / "example-1.dist-info"
        info.mkdir(parents=True)
        source = prepared / "example.so"
        source.write_bytes(original)
        digest = urlsafe_b64encode(sha256(original).digest()).decode().rstrip("=")
        (info / "RECORD").write_text(f"example.so,sha256={digest},{len(original)}\n")
        dist, = distributions(path=[str(prepared)])
        entry, = dist.files

        self.assertFalse(has_build_path(signed, home, entry))
        self.assertTrue(has_build_path(signed, home))
        self.assertTrue(has_build_path(signed.replace(b"lib.rs", b"new.rs"), home, entry))
        self.assertTrue(has_build_path(b"x" + signed, home, entry))
        for extra in (b"/Users/runner/local", os.fsencode(REPO / "tools"),
                      b"/build/python.tmp", b"/Build/Intermediates.noindex/obj"):
            with self.subTest(extra=extra):
                self.assertTrue(has_build_path(signed + extra, home, entry))
        source.write_bytes(original + b"changed")
        self.assertTrue(has_build_path(signed, home, entry))

    def test_relocatable_runtime(self):
        runtime = RES / "python"
        site = runtime / SITE
        self.assertFalse((site / ".lock").exists())
        self.assertFalse((site / "bin/jsonschema").exists())
        library = runtime / "lib/libpython3.12.dylib"
        names = subprocess.check_output(["otool", "-D", library], text=True).splitlines()
        self.assertEqual(names[1:], ["@rpath/libpython3.12.dylib"])
        prepared = APP / "build/python" / SITE
        wheel_files = {site / entry: entry for dist in distributions(path=[str(prepared)])
                       for entry in dist.files or () if not entry.is_absolute() and ".." not in entry.parts}
        home = Path.home()
        for path in BUNDLE.rglob("*"):
            if path.is_file():
                self.assertFalse(has_build_path(path.read_bytes(), home, wheel_files.get(path)),
                                 f"Build path in {path.relative_to(BUNDLE)}")

        # A second location must work even when its path contains spaces.
        moved = Path(self.workdir.name) / "Moved Python"
        shutil.copytree(runtime, moved)
        code = ("import jsonschema, rpds, sysconfig, json; "
                "print(json.dumps(sysconfig.get_config_vars('prefix', 'BINDIR', 'LIBDIR')))")
        output = subprocess.check_output([moved / "bin/python3.12", "-IB", "-c", code], timeout=15)
        paths = [Path(p).resolve() for p in json.loads(output)]
        self.assertEqual(paths, [moved.resolve() / suffix for suffix in ("", "bin", "lib")])

    def test_protocol(self):
        with subprocess.Popen([PYTHON, "-IBu", ROOT / "core/horonotace_core.py"], cwd=self.workdir.name,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8") as child:
            # Bound the entire exchange, including the greeting and partial lines.
            watchdog = threading.Timer(60, child.kill)
            watchdog.start()
            self.addCleanup(watchdog.cancel)
            self.assertTrue(json.loads(child.stdout.readline())["ready"])

            def request(op, success=True, **args):
                print(json.dumps(dict(op=op, id=1, **args)), file=child.stdin, flush=True)
                reply = json.loads(child.stdout.readline())
                self.assertEqual(reply["id"], 1)
                self.assertEqual(reply["ok"], success, reply.get("error"))
                return reply

            info = request("info")
            self.assertEqual(Path(info["root"]), ROOT)
            self.assertTrue(info["dont_write_bytecode"])
            request("render", text="[", success=False)
            self.assertTrue(request("validate", text="{}")["errors"])
            mixed = 'horonotace: "0.1"\nmovement: {elements: [{id: foo, typ: kolo}]}'
            self.assertIn("movement/elements/0/type", request("validate", text=mixed)["errors"][0])
            self.assertEqual(request("validate", text=mixed.replace("typ: kolo", "type: wheel"))["errors"], [])
            models = {}
            for file in sorted((REPO / "examples").glob("*.yaml")):
                text = file.read_text()
                models[file.stem] = text
                result = request("validate", text=text)
                self.assertEqual(result["errors"], [], file.name)
                self.assertIn("jsonschema", result["validator"])
                converted = request("convert", text=text, target="en")["text"]
                self.assertEqual(request("validate", text=converted)["errors"], [], file.name)
                self.assertEqual(request("convert", text=converted, target="cs")["text"], text, file.name)
                original = (REPO / "examples/en" / file.name).read_text()
                translated = request("convert", text=original, target="cs")["text"]
                self.assertEqual(request("convert", text=translated, target="en")["text"], original, file.name)
            ambiguous = 'horonotace: "0.3"\nstroj: {prvky: [{typ: &t kolo, id: *t, zuby: 12}]}'
            request("convert", text=ambiguous, target="en", success=False)
            request("convert", text=mixed, target="cs", success=False)
            tower = models["vezni-pocitadlo"]
            report = request("inspect", text=models["cech-1525"])["calculations"]
            self.assertIn("2352 kyvů/h", str(report))
            self.assertIn("48 h", str(report))
            loose = models["vezni-jici-bici"].replace("id: p-stredni,", "id: p-stredni, ulozeni: volne,")
            loose = loose.replace('perioda: "1 h"', '').replace('perioda: "1 min"', '')
            report = request("inspect", text=loose, lang="en")["calculations"]
            self.assertIn("missing teeth or period", str(report))
            self.assertNotIn("h-barrel-j → h-krokove", str(report))
            self.assertIn("h-barrel-b → h-vetrnik", str(report))
            terminals = (REPO / "tools/fixtures/loose-endpoints.yaml").read_text()
            report = request("inspect", text=terminals, lang="en")["calculations"]
            train = next(s for s in report["sections"] if s["title"] == "Train ratio")
            self.assertEqual(train["rows"], [{"label": "drive → output", "value": "7"}])
            invalid = loose + "\n    - {typ: zaber, z: p-stredni, do: stredni-kolo}\n"
            report = request("inspect", text=invalid, lang="en")["calculations"]
            self.assertEqual(report["sections"], [])
            self.assertIn("same arbor (h-stredni)", report["warnings"][0])
            for layer in ("C", "E"):
                diagram = request("render", layer=layer, text=tower)
                self.assertIn("hlavni-kolo", {r["id"] for r in diagram["regions"]})
                self.assertNotIn("data-region", diagram["svg"])
            for text, message in (
                (tower.replace("zuby: 96", "zuby: 96, zuby: 97", 1), "Duplicate key"),
                (tower.replace("zuby: 96", "<<: {zuby: 96, zuby: 97}", 1), "Duplicate key"),
                (tower.replace("zuby: 96", "<<: [{zuby: 96, zuby: 97}]", 1), "Duplicate key"),
                (tower.replace("zuby: 96", "<<: &self {<<: *self}", 1), "Cyclic"),
                (tower.replace("zuby: 96", "<<: {zuby: !!int invalid}, zuby: 96", 1), "Invalid !!int"),
                (tower.replace("zuby: 96", "<<: [{zuby: 96}, {zuby: !!int invalid}]", 1), "Invalid !!int"),
                (tower.replace("zuby: 96", "zuby: !!int {=: 96, =: 0}", 1), "Expected a scalar for !!int"),
                (tower.replace("zuby: 96", "<<: {zuby: !!int {=: 96, a: &r [*r]}}, zuby: 96", 1),
                 "Expected a scalar for !!int"),
                (tower.replace("zuby: 96", "<<: [{zuby: 96}, {zuby: !!int {=: 96, bad: !!int invalid}}]", 1),
                 "Expected a scalar for !!int"),
                (tower.replace("zuby: 96", "<<: {zuby: !!timestamp invalid}, zuby: 96", 1), "Invalid !!timestamp"),
                (tower.replace("zuby: 96", "<<: {zuby: !!bool invalid}, zuby: 96", 1), "Invalid !!bool"),
                (tower.replace("zuby: 96", '<<: {zuby: !!int ""}, zuby: 96', 1), "Invalid !!int"),
                (tower.replace("zuby: 96", r'<<: {zuby: "\uD800"}, zuby: 96', 1), "Invalid Unicode"),
                (tower.replace("zuby: 96", "<<: [{zuby: 96}, {zuby: {<<: 14}}]", 1), "merge mapping"),
                (tower.replace('nazev: "', r'nazev: "\uD800', 1), "Invalid Unicode"),
            ):
                self.assertNotEqual(tower, text)
                for op in ("render", "terse", "validate"):
                    error = request(op, success=False, text=text)["error"]
                    self.assertIn(message, error)
                    self.assertIn("on line ", error)
                    request("info")
            for keys in ('"=": 1\n  *k : 2', '*k : 1\n  "=": 2'):
                text = "x:\n  <<: {pozn: &k =}\n  " + keys
                for op in ("render", "terse", "validate"):
                    with self.subTest(keys=keys, op=op):
                        error = request(op, success=False, text=text)["error"]
                        self.assertEqual(error, "ValueError: Duplicate key '=' on line 4")
            for fields in ("=: 1", "<<: {&k =: 1}, pozn: *k", "<<: [{&k =: 1}], pozn: *k",
                           "<<: {pozn: &k =}, *k : 1", "<<: [{pozn: &k =}], *k : 1"):
                annotated = tower.replace("typ: klecovy-ram", f"typ: klecovy-ram, {fields}", 1)
                self.assertNotEqual(annotated, tower)
                for op, key in (("render", "svg"), ("terse", "terse"), ("validate", "errors")):
                    with self.subTest(fields=fields, op=op):
                        self.assertEqual(request(op, text=annotated)[key], request(op, text=tower)[key])
            for fields, teeth in (("<<: {zuby: 96}, zuby: 97", 97),
                                  ("<<: [{zuby: 96}, {zuby: 97}]", 96),
                                  ("<<: [{zuby: 97}, {zuby: 96}]", 97),
                                  ("zuby: 98, <<: [{zuby: 96}, {zuby: 97}]", 98)):
                merged = tower.replace("zuby: 96", fields, 1)
                direct = tower.replace("zuby: 96", f"zuby: {teeth}", 1)
                for op, key in (("render", "svg"), ("terse", "terse"), ("validate", "errors")):
                    with self.subTest(fields=fields, op=op):
                        self.assertEqual(request(op, text=merged)[key], request(op, text=direct)[key])
            # Two valid counts cannot reveal which map the validator chose.
            for first, second in ((0, 96), (96, 0)):
                fields = f"<<: [{{zuby: {first}}}, {{zuby: {second}}}]"
                merged = tower.replace("zuby: 96", fields, 1)
                with self.subTest(fields=fields):
                    errors = request("validate", text=merged)["errors"]
                    self.assertEqual(bool(errors), first == 0)
                    if errors:
                        self.assertIn("/zuby:", errors[0])
            overview = models["ukazka-prehled"]
            large = overview.replace("id: jici,", "id: jici, misto: [0, 1.0e+30],")
            large = large.replace("id: biti,", "id: biti, misto: [1, 1.0e+30],")
            self.assertEqual(large.count("1.0e+30"), 2)
            self.assertFalse(request("validate", text=large)["errors"])
            self.assertIn("<svg", request("render", layer="overview", text=large)["svg"])
            request("render", layer="overview", text=large.replace("1.0e+30", "1.5"), success=False)
            self.assertTrue(request("terse", text=tower)["terse"])
            # This placeholder must never be treated as a measured dial.
            placeholder = request("render", text=tower, layer="D")["svg"]
            self.assertIn("není šablona číselníku", placeholder)
            self.assertIn('data-placeholder="dial"', placeholder)
            for name in ("cech-1525", "praga-orloj"):
                dial = request("render", text=models[name], layer="D")["svg"]
                self.assertEqual('data-scale="sunset"' in dial, name == "cech-1525")
                self.assertNotIn("není šablona číselníku", dial)
                self.assertNotIn("data-placeholder", dial)

            split = models["cech-1525"].replace("vnejsi: 195", "vnejsi: 189", 1).replace(
                "- druh: stupne", "- { druh: stupne, vnejsi: 195, vnitrni: 189, deleni: 10 }\n        - druh: stupne", 1)
            self.assertFalse(request("validate", text=split)["errors"])
            for source, aligned in ((split, True), (split.replace("u: 18", "u: 17"), False)):
                dial = request("render", text=source, layer="D")["svg"]
                self.assertEqual(dial.count('data-scale="sunset"'), 1)
                self.assertIn("dělení zvěrokruhu po 10°", dial)
                self.assertEqual("šipka u 18 pod XII" in dial, aligned)

            # An explicit ring template can pass schema validation without any rings.
            ring_model = models["vezni-jici-bici"].replace('horonotace: "0.1"', 'horonotace: "0.2"')
            ring_model = ring_model.replace("typ: cifernik,", "typ: cifernik, sablona: prstence,", 1)
            self.assertFalse(request("validate", text=ring_model)["errors"])
            for fields in ("", " prstence: [],"):
                text = ring_model.replace("sablona: prstence,", "sablona: prstence," + fields)
                for lang, hint in (("cs", "alespoň jeden prstenec"), ("en", "at least one ring")):
                    with self.subTest(fields=fields, lang=lang):
                        svg = request("render", text=text, layer="D", lang=lang)["svg"]
                        self.assertIn('data-placeholder="dial"', svg)
                        self.assertIn(hint, svg)
            filled = ring_model.replace("sablona: prstence,",
                                        "sablona: prstence, prstence: [{druh: hodiny, vnejsi: 240, pocet: 12}],")
            self.assertFalse(request("validate", text=filled)["errors"])
            dial = request("render", text=filled, layer="D")["svg"]
            self.assertNotIn("data-placeholder", dial)
            self.assertIn("<circle", dial)

            # Reuse a single helper across style/language changes to catch leaked globals.
            cases = {"symboly": ("S", "")}
            for name, text in models.items():
                for suffix, layer in [("", "C"), ("-front", "E"), ("-cifernik", "D"), ("-ustroji", "overview")]:
                    cases[name + suffix] = (layer, text)
            references = sorted((REPO / "render").rglob("*.svg"))
            self.assertTrue(references)
            for ref in references:
                with self.subTest(reference=ref.name, style=ref.parent.name):
                    layer, text = cases[ref.stem.removesuffix("-en")]
                    lang = "en" if ref.stem.endswith("-en") else "cs"
                    style = "web" if ref.parent.name == "render" else ref.parent.name
                    resp = request("render", text=text, layer=layer, lang=lang, styl=style)
                    self.assertTrue(resp["svg"].encode() == ref.read_bytes(), str(ref))
            child.stdin.close()
            self.assertEqual(child.wait(timeout=5), 0)
        self.verify(BUNDLE)
        print(f"Checked {len(models)} examples and {len(references)} SVG files")


if __name__ == "__main__":
    unittest.main()
