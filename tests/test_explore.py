import unittest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from app import DATA


class ExplorationTests(unittest.TestCase):
    def test_reconcile(self):
        df = pd.read_csv(DATA / "operations.csv")
        self.assertEqual(len(df.drop_duplicates(["city", "week", "hour"])), 128)
        self.assertEqual(len(df), 128)
        self.assertEqual((df.deliveries.sum(), df.slots.sum(), df["empty"].sum()), (29343, 3584, 55))
        self.assertAlmostEqual(df.variable.sum(), 1429286.5704)
        self.assertTrue(((df.merchandise - (df.gmv-df.discounts)*.22).abs() < .000001).all())
        self.assertTrue(((df.variable-df.merchandise-df.fees+df.rider+df.packaging).abs() < .000001).all())
        for key in ("equal_cost", "order_cost"):
            self.assertAlmostEqual(df[key].sum(), 2060800)
            self.assertAlmostEqual((df.variable-df[key]).sum(), -631513.4296)
            self.assertTrue(((df.groupby(["city", "week"])[key].sum()-64400).abs() < .000001).all())
        arms = pd.read_csv(DATA / "arms.csv")
        self.assertEqual(arms.groupby("experiment_group").assigned.first().sum(), 42000)
        for key in ("variable", "deliveries"):
            self.assertTrue(((arms.groupby("week")[key].sum()-df.groupby("week")[key].sum()).abs()<.000001).all())

    def test_filters(self):
        app = AppTest.from_file(str(DATA.parent / "app.py"), default_timeout=30).run()
        app.radio[0].set_value("Explore").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[3].value, "−₹631,513.43")
        for i, name in enumerate(app.selectbox[0].options[1:]):
            app.selectbox[0].select(name)
            app.selectbox[1].select_index(i+1)
            app.selectbox[2].select_index(2*i+1)
            app.selectbox[3].select_index(i%3)
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.dataframe[0].value), 1)
            self.assertEqual(app.metric[2].value, "₹16,100.00")
            if i == 0:
                self.assertEqual(app.metric[0].value, "606")
                app.radio[1].set_value("Order share").run()
                self.assertEqual(app.metric[2].value, "₹27,999.81")
                app.radio[1].set_value("Equal hours").run()
        app.radio[0].set_value("Free delivery").run()
        for arm, count in (("free_delivery", 21098), ("control", 20902)):
            app.selectbox[0].select(arm).run()
            self.assertFalse(app.exception)
            rows = app.dataframe[0].value
            self.assertEqual(len(rows), 8)
            self.assertTrue((rows.assigned == count).all())
