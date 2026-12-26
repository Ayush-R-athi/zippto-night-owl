import json
import time
import unittest
from unittest.mock import patch

import conversation as c
import hybrid as h
from provider_policy import retry_seconds


def simulate(code,body=b'',error=None):
    with patch('hybrid.HTTPSConnection') as connection:
        client=connection.return_value
        response=client.getresponse.return_value
        response.status=code
        response.getheader.return_value='30' if code==429 else None
        response.read.return_value=body
        if error:
            client.getresponse.side_effect=error
        state={}
        def call(prompt,data):
            return h.groq('dummy',prompt,data)
        q='Explain regression.'
        out=c.respond(q,[],call,{},state)
        if code==429:
            assert out['retry_at']>time.time()+25
            c.respond(q,[],call,{},state)
        local=c.respond('Which city is the worst-performing city?',[],call,{},state)
        assert 'Hyderabad' in str(local['claims'])
        assert 'dummy' not in str(out) and q==out['question']
        assert client.request.call_count==1
        return out


CASES=[('rate',429),('auth',401),('permission',403),('server',500),
       ('timeout',200,b'',TimeoutError()),('network',200,b'',ConnectionError()),
       ('json',200,b'bad'),('empty',200,b''),('invalid',200,b'{}'),
       ('empty',200,b'{"choices":[{"finish_reason":"stop","message":{"content":""}}]}'),
       ('json',200,b'{"choices":[{"finish_reason":"stop","message":{"content":"no"}}]}')]


class ProviderTests(unittest.TestCase):
    def test_failures(self):
        for expected,*args in CASES:
            with self.subTest(expected=expected):
                out=simulate(*args)
                self.assertEqual(out['failure'],expected)
                self.assertIn('unavailable',out['error'])
                self.assertEqual(out['retry'],expected not in ('permission','auth'))

    def test_retry_date(self):
        with patch('provider_policy.time.time',return_value=0):
            self.assertEqual(retry_seconds('Thu, 01 Jan 1970 00:01:00 GMT'),60)
            self.assertEqual(retry_seconds('invalid'),0)

    def test_specialist_fallback(self):
        from ask_data import EXAMPLES
        def down(*args):
            raise TimeoutError()
        out=c.respond(EXAMPLES[0],[],down)
        self.assertIn('Hyderabad',str(out))
        self.assertIn('unavailable',out['notice'])

    def test_ui_throttling(self):
        from streamlit.testing.v1 import AppTest
        from provider_policy import failure
        with patch('assistant_ui.configured_key',return_value='dummy'), patch('assistant_ui.groq',side_effect=failure('rate',60)) as provider:
            app=AppTest.from_string('from assistant_ui import render_chat\nrender_chat()',default_timeout=30).run()
            app.chat_input[0].set_value('Explain regression.').run()
            self.assertFalse(app.exception)
            self.assertIn('rate-limited',app.warning[-1].value)
            self.assertNotIn('Retry',[b.label for b in app.button])
            app.chat_input[0].set_value('What can you predict?').run()
            self.assertEqual(app.session_state['night_history'][-1]['kind'],'prediction')
            self.assertEqual(app.session_state['night_history'][0]['question'],'Explain regression.')
            self.assertEqual(provider.call_count,1)

    def test_no_invented_values(self):
        out=c.respond('Explain regression.',[],None)
        self.assertFalse(out.get('retry'))
        self.assertNotIn('claims',out)
        self.assertIn('error',c.respond('Predict stock prices',[],None))
