import unittest
from pathlib import Path

from diagnosis import LIMIT, diagnose


class DiagnosisTests(unittest.TestCase):
    def test_planned_cases(self):
        root = Path(__file__).parent / "public" / "samples"
        for case, label in [("01", "Database open failure"), ("11", "Upstream timeout"),
                            ("34", "Insufficient evidence")]:
            with self.subTest(case=case):
                report = diagnose((root / f"{case}.txt").read_text())
                self.assertEqual(report["cause"], label)
                self.assertIn(2, report["citations"])

    def test_unseen_lines_and_redaction(self):
        report = diagnose("INFO started\n\nERROR checkout: upstream read timeout token=secret123")
        self.assertEqual(report["cause"], "Upstream timeout")
        self.assertEqual(report["citations"], [3])
        self.assertNotIn("secret123", str(report))

    def test_distinct_failures_abstain(self):
        report = diagnose("ERROR sqlite unable to open database file\nERROR upstream read timeout waiting for response")
        self.assertEqual(report["cause"], "Insufficient evidence")

    def test_invalid_inputs(self):
        for value in [" ", "\x00abc", "a" * (LIMIT + 1)]:
            with self.assertRaises(ValueError):
                diagnose(value)
