import unittest
from evaluate_capabilities import evaluate


class PredictiveCapabilities(unittest.TestCase):
    def test_prediction(self):
        for row in evaluate('prediction'):
            with self.subTest(question=row['question']):
                self.assertEqual(row['failures'],[])
                self.assertEqual(row['provider_calls'],0)
