import unittest
from evaluate_capabilities import evaluate


class DatasetCapabilities(unittest.TestCase):
    def test_dataset(self):
        for row in evaluate('dataset'):
            with self.subTest(question=row['question']):
                self.assertEqual(row['failures'],[])
                self.assertEqual(row['provider_calls'],0)

    def test_conversation(self):
        for row in evaluate('conversation'):
            with self.subTest(question=row['question']):
                self.assertEqual(row['failures'],[])
                self.assertEqual(row['provider_calls'],0)
