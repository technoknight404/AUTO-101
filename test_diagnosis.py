import unittest
from pathlib import Path

from diagnosis import LIMIT, diagnose, review_excerpt


class DiagnosisTests(unittest.TestCase):
    def test_explicitly_absent_library_signatures(self):
        for status in ["retry succeeded", "lookup result=ok", "INFO orders.recovery verified id=ORD-1042"]:
            self.assertEqual(diagnose(f'WARN "{status}" did not occur.')["cause"], "Insufficient evidence")
        for case in range(1, 34):
            path = Path(__file__).parent / "public" / "samples" / f"{case:02}.txt"
            signature = path.read_text().splitlines()[1].split(" ", 3)[-1]
            with self.subTest(case=case):
                report = diagnose(f'ERROR checkout returned 500\nINFO diagnostic check: "{signature}" did not occur.')
                self.assertEqual(report["cause"], "Insufficient evidence")

    def test_denial_scope_preserves_separate_confirmation(self):
        for suffix in ["did not occur", "didn’t happen", "never occurred"]:
            text = f'ERROR "upstream read timeout; database is locked" {suffix}; confirmed EADDRINUSE'
            with self.subTest(suffix=suffix):
                self.assertEqual(diagnose(text)["cause"], "Port already in use")
        self.assertEqual(diagnose("WARN dependency did not respond before its deadline")["cause"],
                         "Upstream timeout")
    def test_retry_burst_keeps_original_source_numbers(self):
        retries = [f"{i:03d}  18:00:{i % 60:02d}Z  WARN checkout retry pending" for i in range(1, 101)]
        log = "\n".join(retries + ["INFO new deployment", "ERROR upstream read timeout", "INFO trace closed"])
        report = diagnose(log)
        self.assertEqual(report["cause"], "Upstream timeout")
        self.assertEqual(report["citations"], [102])
        self.assertEqual(report["repeated"], [list(range(1, 101))])
        excerpt = review_excerpt(report)
        self.assertTrue({1, 101, 102, 103} <= excerpt.keys())
        self.assertLessEqual(len(excerpt), 80)

    def test_distinct_errors_after_retry_storm(self):
        report = diagnose("\n".join(["WARN retry pending"] * 90 +
                          ["ERROR orders.database unable to open database file", "ERROR upstream read timeout"]))
        self.assertEqual(report["cause"], "Insufficient evidence")
        self.assertTrue({91, 92} <= set(report["citations"]))
        self.assertEqual(len(report["repeated"][0]), 90)

    def test_different_metric_values_remain_separate(self):
        report = diagnose("ERROR pool in_use=1 max=9 waiting=0\nERROR pool in_use=9 max=9 waiting=3")
        self.assertEqual(report["citations"], [2])
        self.assertEqual(report["repeated"], [])
    def test_earlier_success_cannot_hide_later_failure(self):
        for text in [
            "INFO orders lookup result=ok id=1\nValueError: invalid amount",
            "WARN upstream read timeout; retry succeeded id=4\nCRITICAL unexpected shutdown",
            "ERROR database is locked\nINFO database lock contention ruled out",
        ]:
            with self.subTest(text=text):
                self.assertEqual(diagnose(text)["cause"], "Insufficient evidence")

    def test_verified_order_recovery_is_scoped(self):
        timeline = ("ERROR orders.database file=missing.db error=unable to open database file\n"
                    "INFO orders.lookup result=ok id=ORD-1042\n"
                    "INFO orders.recovery verified id=ORD-1042 elapsed_seconds=2.00")
        self.assertEqual(diagnose(timeline)["citations"], [3])
        self.assertEqual(diagnose(timeline)["cause"], "Recovery verified")
        for text in ["ERROR shipping connection refused\n" + timeline,
                     timeline + "\nERROR shipping connection refused"]:
            self.assertEqual(diagnose(text)["cause"], "Connection refused")
        self.assertEqual(diagnose(timeline + "\nERROR orders.database file=missing.db error=unable to open database file")["cause"],
                         "Database open failure")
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
