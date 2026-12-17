"""Integration tests against a built, signed .app, without a GUI session."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
REPO = APP.parents[1]
BUNDLE = Path(os.environ.get("HORONOTACE_APP", APP / "build/DerivedData/Build/Products/Release/Horonotace.app")).resolve()
RES = BUNDLE / "Contents/Resources"
PYTHON = RES / "python/bin/python3.12"
ROOT = RES / "horonotace"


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

    def test_protocol(self):
        with subprocess.Popen([PYTHON, "-IBu", ROOT / "core/horonotace_core.py"], cwd=self.workdir.name,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8") as child:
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
            models = {}
            for file in sorted((REPO / "examples").glob("*.yaml")):
                self.assertEqual(file.read_bytes(), (ROOT / "examples" / file.name).read_bytes())
                text = file.read_text()
                models[file.stem] = text
                result = request("validate", text=text)
                self.assertEqual(result["errors"], [], file.name)
                self.assertIn("jsonschema", result["validator"])
            tower = models["vezni-pocitadlo"]
            self.assertTrue(request("terse", text=tower)["terse"])
            # This placeholder must never be treated as a measured dial.
            self.assertIn("není šablona číselníku", request("render", text=tower, layer="D")["svg"])
            for name in ("cech-1525", "praga-orloj"):
                self.assertNotIn("není šablona číselníku",
                                 request("render", text=models[name], layer="D")["svg"])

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
