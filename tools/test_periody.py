"""Reject new period discrepancies and broken links in the published examples."""
import unittest
from pathlib import Path

import periody

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
# Allow either discrepancy to be fixed independently. No other warning is expected.
KNOWN = {
    "ukazka-jednoduchy.yaml": "h-stredni: computed 45 min, the model states 1 h",
    "vezni-pocitadlo.yaml": "h-stredni: computed 3/2 h (= 1.5), the model states 1 h",
}


class PeriodTests(unittest.TestCase):
    def test_examples(self):
        files = sorted(EXAMPLES.glob("*.yaml"))
        self.assertTrue(files, "No YAML examples found")
        for path in files:
            with self.subTest(example=path.name):
                problems = periody.problems(path)
                if problems:
                    self.assertEqual(problems, [KNOWN[path.name]] if path.name in KNOWN else [])


if __name__ == "__main__":
    unittest.main()
