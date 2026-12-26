import unittest
from evaluate_capabilities import evaluate


class ProfitabilityLanguage(unittest.TestCase):
    def test_profitability(self):
        for row in evaluate('profitability'):
            with self.subTest(question=row['question']):
                self.assertEqual(row['failures'],[])
                self.assertEqual(row['provider_calls'],0)
