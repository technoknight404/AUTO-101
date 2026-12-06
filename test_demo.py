import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DemoJourney(unittest.TestCase):
    def test_failure_recovery_and_reset(self):
        app = AppTest.from_file(str(Path(__file__).with_name("app.py"))).run()

        def click(label):
            next(button for button in app.button if button.label == label).click().run()
            self.assertFalse(list(app.exception))

        click("Fetch order")
        self.assertIn("ORD-1042", app.success[0].value)
        click("Use missing database path")
        click("Fetch order")
        self.assertEqual(app.error[0].value, "Order service unavailable")
        self.assertIn("file=missing.db error=unable to open database file", app.code[0].value)
        first_failure = app.session_state["failed_at"]
        click("Fetch order")
        self.assertEqual(first_failure, app.session_state["failed_at"])
        click("Restore database path")
        self.assertFalse(list(app.metric))
        click("Verify recovery")
        self.assertIn("orders.recovery verified id=ORD-1042", app.code[0].value)
        self.assertEqual(app.metric[0].label, "Failed fetch to confirmed recovery")
        self.assertIn("ORD-1042", app.success[0].value)
        click("Reset demo")
        self.assertFalse(list(app.metric))
        self.assertFalse(list(app.code))
        click("Fetch order")
        self.assertTrue(app.code[0].value.startswith("001 "))
        self.assertIn("Ready to ship", app.success[0].value)


if __name__ == "__main__":
    unittest.main()
