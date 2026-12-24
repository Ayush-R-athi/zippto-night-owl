import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from app import sections, table


class SnapshotTests(unittest.TestCase):
    def test_totals(self):
        doc = sections()
        for name in ("Cities", "Hours"):
            frame = table(doc[name])
            self.assertEqual(len(frame), 4)
            self.assertEqual(sum(int(v.replace(",", "")) for v in frame["Deliveries"]), 29343)
        self.assertEqual(len(table(doc["Twelve KPI answers"])), 12)

    def test_controls(self):
        body = " ".join(sections().values())
        for token in ("29,343", "16.89%", "₹1,429,286.57", "₹2,060,800", "−₹631,513.4296",
                      "−₹21.52", "₹97.17", "+14.85%", "−₹12.48", "42,000"):
            self.assertIn(token, body)

    def test_navigation(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                                default_timeout=30).run()
        self.assertFalse(app.exception or app.error)
        for page in app.radio[0].options:
            app.radio[0].set_value(page).run()
            self.assertFalse(app.exception or app.error)
            self.assertTrue(app.markdown)
            if page in ("Cities", "Hours"):
                for option in app.selectbox[0].options:
                    app.selectbox[0].select(option).run()
                    self.assertFalse(app.exception or app.error)
                    plots = app.get("vega_lite_chart")
                    self.assertEqual(len(plots), 1)
                    self.assertIn(option, plots[0].proto.spec)
