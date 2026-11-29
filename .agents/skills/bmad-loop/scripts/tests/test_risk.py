import tempfile
import unittest
from pathlib import Path

from _load import load

risk = load("risk")


class TestRisk(unittest.TestCase):
    def test_from_find(self):
        self.assertEqual(risk.risk_from_find({"risk": "high", "ref": "1.1"}), "high")
        self.assertEqual(risk.risk_from_find({}), "")

    def test_from_plan(self):
        text = "---\nstatus: built\nrisk: high\nticket: '1.1'\n---\n\n# Plan\n"
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "plan.md"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(risk.risk_from_plan(path), "high")

    def test_parse_frontmatter(self):
        fm = risk.parse_frontmatter('---\nrisk: "medium"\n---\nbody\n')
        self.assertEqual(fm.get("risk"), "medium")


if __name__ == "__main__":
    unittest.main()
