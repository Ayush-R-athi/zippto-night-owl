import unittest
from unittest.mock import Mock, patch
import analyst as a
import conversation as c
import evaluate_chat as ev
from streamlit.testing.v1 import AppTest


class GeneralChat(unittest.TestCase):
    def test_evaluation(self):
        rows = ev.run()
        self.assertGreaterEqual(len(set(x['question'] for x in rows)),50)
        self.assertEqual([x['question'] for x in rows if not x['passed']],[])

    def test_calibration(self):
        for item in ev.calibration():
            self.assertEqual(item['expected'],item['accepted'],item)

    def test_social_and_overview_no_quota(self):
        provider=Mock()
        self.assertEqual(c.respond('How are you?',[],provider)['kind'],'social')
        out=c.respond('What are the main findings?',[],provider)
        self.assertEqual(len(out['claims']),7)
        self.assertEqual(len(set(d.id for d in out['docs'])),len(out['docs']))
        self.assertIn('−₹631,513.43',out['claims'][0]['text'])
        self.assertIn('−₹12.48',out['claims'][5]['text'])
        provider.assert_not_called()

    def test_semantic_route(self):
        call=Mock(return_value={'intent':'overview'})
        out=c.respond('Give the board the gist of Zippto.',[],call)
        self.assertEqual(out['kind'],'overview')
        self.assertEqual(call.call_args.args[0],a.CLASSIFY)

    def test_general_and_project(self):
        general=c.respond('What is a confidence interval?',[],ev.mock)
        self.assertNotIn('docs',general)
        project=c.respond('What was the interval in our experiment?',[general],ev.mock)
        self.assertIn('+10.03%',project['claims'][0]['text'])
        mixed=c.respond('Explain confidence intervals and our experiment.',[],ev.mock)
        self.assertIn('education',mixed)
        self.assertIn('pdf-4',[d.id for d in mixed['docs']])

    def test_financial_arithmetic(self):
        self.assertIn('−₹100.22',a.card('aov',a.r.verify())[0])
        self.assertIn('+13.73',a.card('service',a.r.verify())[0])
        self.assertIn('14.47',a.card('break_even',a.r.verify())[0])
        (n,t,tv),(k,b,cv)=a.experiment()
        self.assertEqual(n+k,42000)
        self.assertEqual(round((t/b-1)*100,2),14.85)
        self.assertEqual(round(tv-cv,2),-12.48)

    def test_rolling_overview(self):
        state={}
        result=c.respond('Tell me about the dataset',[],ev.mock)
        c.remember(state,result)
        for _ in range(18):
            c.remember(state,c.respond('Thank you',[],ev.mock,state))
        more=c.respond('Explain the sixth insight.',[],ev.mock,state)
        self.assertEqual(more['kind'],'experiment')

    def test_ui_labels_clear(self):
        with patch('assistant_ui.configured_key',return_value='mock'),patch('assistant_ui.groq',side_effect=lambda key,instruction,data:ev.mock(instruction,data)):
            app=AppTest.from_string('from assistant_ui import render_chat\nrender_chat()',default_timeout=30).run()
            app.chat_input[0].set_value('Explain machine learning.').run()
            self.assertTrue(any('General model' in x.value for x in app.caption))
            app.chat_input[0].set_value('What insights can you give?').run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.session_state['night_summary']['insights']),7)
            app.button[2].click().run()
            self.assertFalse(app.session_state['night_history'] or app.session_state['night_summary'])
