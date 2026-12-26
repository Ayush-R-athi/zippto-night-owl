import unittest
from unittest.mock import patch
from pathlib import Path

from streamlit.testing.v1 import AppTest

from ask_data import EXAMPLES, answer


class RouterTests(unittest.TestCase):
    def test_examples(self):
        for prompt, expected in zip(EXAMPLES, ['−₹52.14', '10,070', '−₹91,267.07', '3.44',
                                                '3,538', '+14.85%', 'Bengaluru', '85.72%']):
            with self.subTest(prompt=prompt):
                text = answer(prompt)
                self.assertIn(expected, text)
                self.assertIn('Source ·', text)
                self.assertIn('2026', text)
                self.assertGreaterEqual(len(text.split('\n\n')), 3)
        self.assertIn('−₹192,128.45', answer(EXAMPLES[2]))
        self.assertIn('619', answer("next week night orders in Gurgaon"))
        self.assertIn('5,061', answer('Night deliveries in Hyderabad'))

    def test_refusals(self):
        for prompt in ('night orders in Chennai', 'rider salaries', 'which city?',
                       'did night orders cause daytime losses?', 'list customer IDs',
                       '', '    ', 'night orders in Mumbai and Hyderabad', 'select * from sales',
                       'night repeat rate; DROP TABLE x', '__import__("os")', 'night orders in Mumbai 2025'):
            with self.subTest(prompt=prompt):
                self.assertNotIn('Source ·', answer(prompt))
        self.assertIn('Private', answer('list customer IDs'))
        self.assertIn('Causality', answer('did night usage cause daytime purchases?'))
        self.assertIn('Unknown city', answer('night orders in Chennai'))
        self.assertIn('Forecast unavailable', answer(EXAMPLES[4], Path(__file__).parent))

    @patch('assistant_ui.configured_key', return_value=None)
    def test_dashboard(self, _offline_key):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'), default_timeout=30).run()
        app.radio[0].set_value('Bonus Insights').run()
        self.assertFalse(app.exception or app.error)
        self.assertEqual(app.dataframe[0].value['Customers'].sum(), 37580)
        app.selectbox[0].select('Mumbai').run()
        self.assertEqual(app.dataframe[0].value['Customers'].sum(), 11284)
        app.radio[1].set_value('Night forecast').run()
        self.assertFalse(app.exception or app.error)
        self.assertIn('Rolling prediction', app.get('vega_lite_chart')[0].proto.spec)
        self.assertEqual(app.dataframe[1].value['Network'].sum(), 14152)
        app.selectbox[0].select('Mumbai').run()
        self.assertEqual(app.dataframe[0].value['MAE'].iloc[0], 37.4)
        app.radio[1].set_value('Ask-the-Data').run()
        app.button[0].click().run()
        self.assertIn('Hyderabad', app.markdown[-1].value)
        app.chat_input[0].set_value('night repeat rate').run()
        self.assertIn('85.72%', app.markdown[-1].value)
        self.assertFalse(app.exception or app.error)
