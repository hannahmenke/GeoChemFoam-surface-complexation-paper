"""Regression checks for manuscript, supplementary, and archived figure maps."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import audit_reproducibility as audit


class FigureMapTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.renderer = self.root / "render.py"
        self.renderer.write_text("pass\n")
        (self.root / "current.png").write_bytes(b"figure")
        (self.root / "evidence.json").write_text("{}\n")
        (self.root / "supplementary.tex").write_text(
            r"\begin{figure}\includegraphics{current.png}\end{figure}"
        )
        self.tracked = {"render.py", "current.png", "evidence.json", "supplementary.tex"}
        self.figure = {
            "number": 1,
            "output": "current.png",
            "case_ids": ["pb"],
            "render": "render.py",
            "evidence": ["evidence.json"],
        }
        for name in ("PAPER_ROOT", "REPO_ROOT"):
            patcher = patch.object(audit, name, self.root)
            patcher.start()
            self.addCleanup(patcher.stop)

    def check_map(self, figures):
        failures = []
        result = audit.check_figure_map(
            figures, "supplementary.tex", "supplementary", {"pb"}, set(),
            self.tracked, failures,
        )
        return failures, result

    def test_supplementary_figure_has_an_independent_number_and_case_map(self):
        failures, result = self.check_map([self.figure])
        self.assertEqual(failures, [])
        self.assertEqual(result[0], {"current.png"})
        self.assertEqual(result[2], {"pb": {1}})

    def test_omitted_supplementary_figure_fails(self):
        failures, _ = self.check_map([])
        self.assertTrue(any("figure order" in failure for failure in failures))

    def test_stale_supplementary_image_fails(self):
        (self.root / "old.png").write_bytes(b"old figure")
        self.tracked.add("old.png")
        self.figure["output"] = "old.png"
        failures, _ = self.check_map([self.figure])
        self.assertTrue(any("figure mismatch" in failure for failure in failures))

    def test_missing_supplementary_evidence_fails(self):
        (self.root / "evidence.json").unlink()
        failures, _ = self.check_map([self.figure])
        self.assertTrue(any("missing" in failure and "evidence" in failure for failure in failures))

    def test_invalid_supplementary_number_fails(self):
        self.figure["number"] = 2
        failures, _ = self.check_map([self.figure])
        self.assertTrue(any("manifest numbers" in failure for failure in failures))

    def test_unknown_supplementary_case_fails(self):
        self.figure["case_ids"] = ["unknown"]
        failures, _ = self.check_map([self.figure])
        self.assertTrue(any("unknown case" in failure for failure in failures))


if __name__ == "__main__":
    unittest.main()
