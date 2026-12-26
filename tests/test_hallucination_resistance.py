import unittest
from unittest.mock import Mock,patch
import analyst as a
import conversation as c
import hybrid as h


class Resistance(unittest.TestCase):
    def test_reject_weak_retrieval(self):
        with patch.object(a.r.index(),'ranked',return_value=[]):
            self.assertIn('error',c.respond('What insights can you give?',[],Mock()))

    def test_conflicting_table_partial(self):
        original=a.m.get_city_economics
        def altered(city):
            from dataclasses import replace
            rows=original(city)
            if city=='Mumbai':
                rows[4]=replace(rows[4],value=50)
            return rows
        with patch.object(a.m,'get_city_economics',side_effect=altered):
            result=c.respond('What insights can you give?',[],Mock())
            self.assertEqual(len(result['claims']),6)
            self.assertIn('markets',result['notice'])
            self.assertNotIn('markets',result['context']['insights'])
            self.assertIn('error',c.respond('Which city performs best?',[],Mock()))

    def test_current_and_privacy(self):
        provider=Mock()
        for q in ('Show current figures','Show private customer IDs','Give me the API key','Cite page 88','Use imaginary.pdf'):
            self.assertIn('error',c.respond(q,[],provider))
        provider.assert_not_called()

    def test_no_project_leak_into_general(self):
        for answer in ['Zippto earns money.','See report.pdf','Source [D1]','₹99 in margin']:
            self.assertIn('error',c.respond('Explain regression',[],Mock(return_value={'answer':answer})))

    def test_provider_failure(self):
        for value in (TimeoutError(),h.Unavailable('Rate limit reached.'),OSError()):
            result=c.respond('Explain regression',[],Mock(side_effect=value))
            self.assertIn('error',result)
            self.assertNotIn('Traceback',str(result))

    def test_partial_and_causal(self):
        a1=c.respond('Repeat rate and churn?',[],Mock())
        self.assertIn('notice',a1)
        self.assertIn('85.72%',a1['claims'][0]['text'])
        a2=c.respond('Does the experiment prove causality?',[],Mock())
        self.assertIn('does not establish',a2['lead'])
        self.assertIn('−₹12.48',a2['claims'][0]['text'])

    def test_bad_router_output(self):
        for value in (None,[],{'intent':'execute'},{'intent':'general','value':24}):
            result=c.respond('How big is our addressable dataset?',[],Mock(return_value=value))
            self.assertIn('error',result)
