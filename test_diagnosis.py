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

    def test_unseen_uploaded_incidents(self):
        for text, expected in [
            ("ConnectionRefusedError: connection refused by warehouse host", "Connection refused"),
            ("ERROR archive pool in_use=7 max=7 waiting=2", "Database pool exhaustion"),
            ("ERROR archive pool in_use=3 max=7 waiting=0", "Insufficient evidence"),
            ("WARN enqueue_rate=2/s consume_rate=9/s oldest_age=2m", "Insufficient evidence"),
            ("ERROR files allocation consumed 9/20 GiB", "Insufficient evidence"),
            ("DB ERROR duplicate key value violates unique constraint", "Duplicate key"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(diagnose(text)["cause"], expected)

    def test_mixed_evidence(self):
        for boundary in ["; ", " but ", ". However "]:
            report = diagnose("ERROR upstream read timeout ruled out" + boundary + "database is locked")
            self.assertEqual(report["cause"], "Database lock contention")
            self.assertEqual(report["citations"], [1])

    def test_later_counterevidence(self):
        report = diagnose("ERROR upstream read timeout\nWARN upstream read timeout excluded")
        self.assertEqual(report["cause"], "Insufficient evidence")

    def test_timeout_paraphrase_and_errno(self):
        for text, label in [("Payment service failed to reply within 5 seconds", "Upstream timeout"),
                            ("OSError: ENOSPC while persisting snapshot", "Storage capacity exhausted")]:
            self.assertEqual(diagnose(text)["cause"], label)
