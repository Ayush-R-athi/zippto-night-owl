import unittest
from unittest.mock import Mock, patch

import conversation as chat
import finance
from provider_policy import failure

from evaluate_capabilities import evaluate


class ProfitabilityLanguage(unittest.TestCase):
    def test_profitability(self):
        for row in evaluate('profitability'):
            with self.subTest(question=row['question']):
                self.assertEqual(row['failures'],[])
                self.assertEqual(row['provider_calls'],0)


# Verbatim Phase 2.9 Cloud sequence. Test local answers even if the provider fails.
SEQUENCE = [
    ('Hi', 'social', 'Hi!'),
    ('What can you do with this data?', 'capabilities', 'Night Owl'),
    ('What insights can you give me?', 'overview', '29,343'),
    ('What can you predict that is not already present in the data?', 'prediction', 'Proposed only'),
    ('Which models can we build with the available columns?', 'fields', 'week_start'),
    ('What additional data would we need?', 'requirements', 'opening calendars'),
    ('Explain customer retention.', 'repeat', '85.72%'),
    ('Compare Mumbai and Hyderabad.', 'compare', 'Hyderabad −₹52.14'),
    ('What happens if Mumbai night orders increase by 15%?', 'scenario', '−₹19,804.82'),
    ('When is night delivery actually profitable?', 'hourly', '−₹631,513.43'),
    ('Why?', 'profitability', '₹48.71'),
    ('Explain that further.', 'profitability', '896 eligible store-nights'),
    ('Compare it with Bengaluru.', 'profitability', '−₹1.77'),
]
WORDINGS = [
    SEQUENCE[9][0],
    'At what time does night delivery become profitable?',
    'When does night delivery stop being profitable?',
    'Until what time is night delivery profitable?',
    'Is night delivery profitable throughout the night?',
    'Does night delivery make money after fixed costs?',
    'At what point does night delivery break even?',
    'Can late-night deliveries cover their fixed costs?',
    'Are nighttime operations in the black?',
]


def body(turn):
    return turn.get('message') or ' '.join(x['text'] for x in turn.get('claims',[]))


class Session:
    def __init__(self, provider=None):
        self.history, self.summary, self.provider = [], {}, provider

    def send(self, question):
        out = chat.respond(question, self.history, self.provider, self.summary)
        chat.remember(self.summary, out)
        self.history.append(out)
        del self.history[:-12]
        return out


class PreviewRegression(unittest.TestCase):
    def test_cloud_sequence(self):
        for provider in (None, Mock(side_effect=failure('rate')), Mock(side_effect=TimeoutError()),
                         Mock(return_value={'bad':'unsupported'})):
            session = Session(provider)
            for i, (question, kind, expected) in enumerate(SEQUENCE):
                with self.subTest(turn=i+1, question=question):
                    calls = provider.call_count if provider else 0
                    result = session.send(question)
                    self.assertEqual(result['kind'],kind)
                    self.assertIn(expected,body(result))
                    if i>=9:
                        self.assertEqual(calls,provider.call_count if provider else 0)
                        self.assertNotIn('Mumbai',body(result))
                        self.assertIn('−₹21.52',body(result))
                        self.assertNotIn('confidence interval',body(result).lower())
                        self.assertTrue(result['context']['sources'])
                        self.assertEqual(result['trace']['verification'],'verified')
            self.assertEqual(len(session.history),12)

    def test_financial_distinctions(self):
        provider = Mock(side_effect=AssertionError('No inference needed'))
        for question in WORDINGS:
            with self.subTest(question=question):
                out = Session(provider).send(question)
                for value in ('positive variable contribution','₹1,429,286.57','₹2,060,800.00',
                              '−₹631,513.43','−₹21.52','42,308','12,965','47.22','32.75',
                              'not automatically avoidable','no single profit cutoff'):
                    self.assertIn(value,body(out))
                self.assertTrue(all(row['refs'] for row in out['claims']))

    def test_scope_and_followups(self):
        s = Session()
        s.send(WORDINGS[0])
        for q in ('What does that mean?', 'Can you give an example?', 'Is that still true after fixed costs?'):
            self.assertIn('−₹631,513.43',body(s.send(q)))
        self.assertIn('−₹9.41',body(s.send('What about Mumbai?')))
        self.assertIn('−₹19,804.82',body(s.send('What if orders increase by 15%?')))

    def test_reset_and_ambiguity(self):
        s = Session()
        s.send(WORDINGS[0])
        self.assertIn('error',Session().send('Compare it with Bengaluru.'))
        comparison = s.send('Compare it with Bengaluru.')
        self.assertIn('−₹17,815.72',body(comparison))
        self.assertIn('error',s.send('Compare it with Mumbai.'))
        self.assertTrue(s.summary['pending'])
        s.history.clear()
        s.summary.clear()
        self.assertIn('error',s.send('Why?'))

    def test_topic_switch(self):
        s = Session(Mock(side_effect=AssertionError('No generic fallback')))
        s.send(WORDINGS[0])
        self.assertEqual(s.send('What is the night repeat rate?')['kind'],'repeat')
        turn = s.send('Explain that further.')
        self.assertIn('85.72%',body(turn))
        self.assertIn('denominator',turn['notice'])
        self.assertNotIn('profit',body(turn))
        self.assertIn('error',s.send('Compare it with Bengaluru.'))

    def test_source_failure_and_unrelated_topics(self):
        s = Session(Mock(side_effect=AssertionError('Do not guess')))
        s.send(WORDINGS[0])
        with patch('retrieval.index',return_value=Mock(docs=())):
            self.assertIn('error',s.send('Why?'))
        self.assertIn('error',s.send('Explain that further.'))
        self.assertIn('error',s.send('Is night delivery profitable for a competitor?'))
        for q in ('when is a bank profitable?', 'how does night delivery work?',
                  'is the night sky black?', 'what time is my flight?'):
            self.assertFalse(finance.night_result(q))
