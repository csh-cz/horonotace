"""Reproduce changes between Release builds without modifying the checkout."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
REPO = APP.parents[1]


class IncrementalBuildTests(unittest.TestCase):
    def test_signed_resources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "app/macos"
            for directory in ("app/macos", "tools", "examples", "schema", "LICENSES"):
                shutil.copytree(REPO / directory, root / directory,
                                ignore=shutil.ignore_patterns("build", "__pycache__", "xcuserdata"))
            (root / "spec").mkdir()
            shutil.copyfile(REPO / "spec/slovnik-typu.md", root / "spec/slovnik-typu.md")
            shutil.copyfile(REPO / "NOTICE", root / "NOTICE")
            (project / "build").mkdir()
            # Simulate the cached installer artefacts of a previous build.
            # Never write through a link into the developer's prepared runtime.
            cached = project / "build/python"
            shutil.copytree(APP / "build/python", cached)
            lib = Path("lib/python3.12")
            lock = lib / "site-packages/.lock"
            wrapper = lib / "site-packages/bin/jsonschema"
            stale = lib / "__pycache__/_sysconfigdata__darwin_darwin.cpython-312.opt-1.pyc"
            for path in (lock, wrapper, stale):
                (cached / path).parent.mkdir(exist_ok=True)
                (cached / path).write_text("stale build path")
            (cached / lock).chmod(0o777)
            (cached / lib / "sysconfig.py").chmod(0o666)
            bundle = project / "build/DerivedData/Build/Products/Release/Horonotace.app"
            resources = bundle / "Contents/Resources/horonotace"
            example = root / "examples/vezni-pocitadlo.yaml"
            probe = project / "core/obsolete_review.py"

            def build():
                subprocess.run(["xcodebuild", "-quiet", "-project", "Horonotace.xcodeproj", "-scheme",
                                "Horonotace", "-configuration", "Release", "-derivedDataPath",
                                "build/DerivedData", "-destination", "platform=macOS,arch=arm64", "build"],
                               check=True, cwd=project, timeout=180)
                subprocess.run(["codesign", "--verify", "--strict", "--deep", bundle], check=True, timeout=30)
                self.assertEqual(example.read_bytes(), (resources / "examples" / example.name).read_bytes())
                runtime = resources.parent / "python"
                for path in (lock, wrapper, stale):
                    self.assertFalse((runtime / path).exists(), str(path))
                    self.assertEqual((cached / path).read_text(), "stale build path")
                self.assertFalse((runtime / lib / "sysconfig.py").stat().st_mode & 0o022)

            probe.write_text("# Temporary module\n")
            build()
            self.assertTrue((resources / "core" / probe.name).is_file())
            self.assertTrue(list(resources.rglob("obsolete_review.*.pyc")))

            # Only YAML changed. The outer signature must be regenerated.
            with example.open("a") as stream:
                stream.write("\n# Incremental build\n")
            build()

            probe.unlink()
            build()
            self.assertEqual(list(resources.rglob("obsolete_review.*")), [])


if __name__ == "__main__":
    unittest.main()
