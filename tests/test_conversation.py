import unittest
from unittest.mock import Mock, patch
from streamlit.testing.v1 import AppTest

import conversation as c
import hybrid as h
import metrics as m

PROMPTS = ["hi","Give me the night performance of Mumbai.","Why is Mumbai losing money?","Compare Mumbai and Hyderabad.","Which city should Zippto prioritize and why?","What happens if Mumbai night orders increase by 15%?","What is Mumbai's night contribution per delivery?","Why is it negative?","Compare it with Hyderabad.","Which of these two is better?","What if its orders increase by 15%?","Now compare that scenario with Mumbai."]


def service(instruction, payload):
    if 'options' in payload:
        return payload['candidates'][0]
    if instruction == c.EXPLAIN:
        return dict(intent=payload['scope'],text='Fixed costs matter for night deliveries.')
    return dict(supported=True)


class Conversation(unittest.TestCase):
    def chat(self, questions):
        turns = []
        for q in questions:
            turn = c.respond(q,turns,service)
            self.assertNotIn('error',turn,q)
            turns.append(turn)
        return turns

    def test_greetings(self):
        call = Mock()
        for q in ['Hi','Hello!', 'Thank you', 'Can you help me?']:
            with patch.object(h,'verify',side_effect=AssertionError):
                self.assertIn('message',c.respond(q,[],call))
        call.assert_not_called()

    def test_baseline_questions_and_sources(self):
        turns = self.chat(PROMPTS[:6])
        for t in turns[1:]:
            for claim in t['claims']:
                for r in claim['refs']:
                    record = (t['facts'] if r.startswith('F') else t['docs'])[int(r[1:])-1]
                    self.assertTrue(record)
        decision = turns[4]
        self.assertEqual(len(decision['facts']),32)
        self.assertEqual(decision['context']['focus'],'Bengaluru')
        self.assertIn('pause expansion',decision['claims'][0]['text'])
        self.assertIn('Hyderabad',decision['claims'][1]['text'])
        self.assertIn('pause expansion',decision['docs'][1].text)
        self.assertEqual([round(f.value,2) for f in decision['facts'][4:20:5]],[-1.77,-50.65,-52.14,-9.41])

    def test_exact_continuity(self):
        chat = self.chat(PROMPTS[6:])
        self.assertEqual([t['context']['focus'] for t in chat],['Mumbai']*6)
        self.assertEqual(chat[3]['context']['pair'],['Mumbai','Hyderabad'])
        self.assertEqual(chat[4]['facts'],chat[5]['facts'])
        self.assertEqual(chat[5]['context']['scenario'],dict(city='Mumbai',changes=dict(orders=15)))
        self.assertIn('observed Mumbai',chat[5]['claims'][1]['text'])

    def test_precision(self):
        values = [f.value for f in m.sensitivity('Mumbai',orders=15)]
        self.assertAlmostEqual(values[0],10318.95)
        self.assertEqual([round(x,2) for x in values],[10318.95,1345.95,495395.18,515200,-19804.82,-1.92])
        self.assertAlmostEqual(values[4],values[2]-values[3])
        self.assertAlmostEqual(values[5],values[4]/values[0])
        self.assertEqual([round(f.value,2) for f in m.get_city_economics('Mumbai')],[8973,430778.42,515200,-84421.58,-9.41])
        self.assertAlmostEqual(m.sensitivity('Network',orders=15)[4].value,m.scenario('Network',15)[0].value)

    def test_other_changes(self):
        a,b = self.chat(['What if fixed costs decrease by 10%?', 'What if Mumbai orders increase by 12% and rider costs rise by 5%?'])
        self.assertEqual(a['facts'][8].value,2060800*.9)
        self.assertLess(b['facts'][7].value,430778.42*1.12)
        self.assertEqual(b['context']['scenario']['changes'],{'orders':12,'rider':5})
        self.assertRaises(ValueError,m.sensitivity,'Mumbai',101)

    def test_switch(self):
        turns = self.chat([PROMPTS[3],'What about the other city?', 'What about its total contribution?',
                           'What about Bangalore?', 'Increase its orders by 10%.'])
        self.assertEqual(turns[1]['context']['focus'],'Hyderabad')
        self.assertEqual(turns[2]['context']['metric'],3)
        self.assertEqual(turns[3]['context']['focus'],'Bengaluru')
        self.assertEqual(turns[4]['context']['scenario']['city'],'Bengaluru')

    def test_followups_long(self):
        state = self.chat(PROMPTS[6:])[-1]['context']
        greetings = self.chat(['hi']*15)
        later = c.respond('Compare that scenario with Hyderabad.',greetings[-12:],service,state)
        self.assertIn('observed Hyderabad',later['claims'][1]['text'])
        self.assertEqual(later['context']['scenario']['city'],'Mumbai')
        self.assertIn('error',c.respond('Compare that scenario with Hyderabad.',[],service))

    def test_clarifications(self):
        for q in ['What if fixed expense changes?', 'What if orders increase but rider costs also rise?',
                  'Increase its orders by 10%.','What if orders increase by 110%?', 'Compare it.',
                  'What about the other city?', 'What if orders increase by -15%?']:
            self.assertIn('error',c.respond(q,[],service),q)

    def test_method_and_priority(self):
        for q in ['Explain the contribution margin calculation.','Why does fixed expense matter?']:
            self.assertIn('22%',self.chat([q])[0]['facts'][0].definition)
        for q in ['Should Zippto expand midnight delivery?', 'Which city needs operational improvement?']:
            self.assertEqual(self.chat([q])[0]['context']['tools'],['decision'])

    def test_missing_and_invalid(self):
        with patch.object(h.index(),'search',return_value=[]):
            self.assertIn('error',c.respond(PROMPTS[4],[],service))
        for response in [None,{},[],dict(intent='economics',text='Gained 95%'),
                         dict(intent='economics',text='See page X',refs=['D99']),
                         dict(intent='economics',text='Mumbai is profitable.')]:
            turn = c.respond(PROMPTS[1],[],Mock(return_value=response))
            self.assertIn('notice',turn)
            self.assertNotIn('explanation',turn)
            self.assertEqual(len(turn['facts']),5)

    def test_scenario_direction(self):
        result = self.chat([PROMPTS[5]])[0]
        self.assertIn('improve',result['explanation']['text'])
        bad = c.respond(PROMPTS[5],[],Mock(return_value=dict(intent='scenario',subject='Mumbai',angle='decline')))
        self.assertNotIn('explanation',bad)
        self.assertIn('19,804.82',bad['claims'][1]['text'])

    def test_reversed_comparison(self):
        for reply in [dict(intent='compare',subject='Hyderabad',angle='loss'),
                      dict(intent='compare',text='Mumbai has lower contribution than Hyderabad.'),
                      dict(intent='compare',subject='Mumbai',angle='unsupported')]:
            turn = c.respond(PROMPTS[3],[],Mock(return_value=reply))
            self.assertNotIn('explanation',turn)
            self.assertIn('Mumbai loses less',turn['claims'][1]['text'])
        self.assertIn('Mumbai has higher',self.chat([PROMPTS[3]])[0]['explanation']['text'])

    def test_quota_and_transport(self):
        for error in (TimeoutError(),OSError(),h.Unavailable('Rate limit reached. Try later.'),ValueError()):
            result = c.respond(PROMPTS[5],[],Mock(side_effect=error))
            self.assertIn('notice',result)
            self.assertIn('19,804.82',result['claims'][1]['text'])

    def test_sessions(self):
        def app():
            return AppTest.from_string('from assistant_ui import render_chat\nrender_chat()',default_timeout=30).run()
        with patch('assistant_ui.configured_key',return_value='mock'),patch('assistant_ui.groq',side_effect=service):
            a = app()
            for q in PROMPTS[6:]:
                a.chat_input[0].set_value(q).run()
                self.assertFalse(a.exception)
            self.assertEqual(len(a.session_state['night_history']),6)
            self.assertEqual(a.session_state['night_summary']['focus'],'Mumbai')
            self.assertIn('compare',a.session_state['night_summary']['conclusions'])
            b = app()
            self.assertFalse(b.session_state['night_history'] or b.session_state['night_summary'])
            a.button[2].click().run()
            self.assertFalse(a.session_state['night_history'] or a.session_state['night_summary'])
