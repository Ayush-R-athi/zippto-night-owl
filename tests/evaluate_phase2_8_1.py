"""Run from the submission root. --live uses the local Streamlit configuration."""
from pathlib import Path
import json
import sys
import time
import statistics
import argparse
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import conversation as c
import hybrid as h
import retrieval as r
import finance
import evaluate_chat as previous

def evaluate(cases,live=False):
    key=None
    if live:
        from assistant_ui import configured_key
        key=configured_key()
        if not key:
            raise RuntimeError('No confirmed local configuration')
    sessions={}
    rows=[]
    usage=[]
    for case in cases:
        hist,state=sessions.setdefault(case['session'] or case['id'],([],{}))
        calls=[]
        def provider(prompt,payload):
            if not live:
                calls.append(dict(status='mocked'))
                if prompt==finance.ANGLE:
                    return {'angle':next(iter(payload['options']))}
                return previous.mock(prompt,payload)
            start=time.perf_counter()
            stamp=len(usage)
            status='no valid response'
            try:
                result=h.groq(key,prompt,payload)
                status='response'
                return result
            except h.Unavailable as exc:
                status='rate limit' if 'Rate limit' in str(exc) else 'provider unavailable'
                raise
            finally:
                calls.append(dict(status=status,latency_ms=round((time.perf_counter()-start)*1000,2),
                                  tokens=usage[-1] if len(usage)>stamp else None))
        token=h.usage_sink.set(usage)
        try:
            start=time.perf_counter()
            ans=c.respond(case['question'],hist,provider,state)
            elapsed=round((time.perf_counter()-start)*1000,2)
        finally:
            h.usage_sink.reset(token)
        actual_history=[x.get('question') for x in hist]
        hist.append(ans)
        del hist[:-12]
        c.remember(state,ans)
        tr=ans.get('trace',{})
        docs=[x.id for x in ans.get('docs',[])]
        body='\n'.join(x for x in [ans.get('error'),ans.get('message'),ans.get('lead'),
                    *[s['text'] for s in ans.get('claims',[])],ans.get('explanation',{}).get('text'),
                    ans.get('notice'),ans.get('next')] if x)
        scope=tr.get('resolved',{}).get('scope','none')
        tools=tr.get('tools',[])
        failures=[]
        if not live and case['expected_intent']=='general' and ('message' not in ans or docs):
            failures.append('education label or citations')
        if case['expected_intent']=='unavailable' and (not ans.get('error') or docs):
            failures.append('unavailable response')
        if case['expected_intent']=='general' and live and ('regress' not in body.lower() or len(body)<40 or docs):
            failures.append('general explanation')
        if ans['kind']!=case['expected_intent']: failures.append('intent')
        if case['expected_scope']!=scope: failures.append('scope')
        if not set(case['expected_tools']).issubset(tools): failures.append('tools')
        if not set(case['expected_evidence']).issubset(docs): failures.append('sources')
        for value in case['properties']+case['limitations']:
            if value.lower() not in body.lower(): failures.append('missing '+value)
        if case['history']!=actual_history: failures.append('history')
        if live and (case.get('provider_required') and not calls or any(x['status']!='response' for x in calls)):
            failures.append('provider')
        if key and key in body:
            raise RuntimeError('Unsafe provider output withheld')
        rows.append(dict(**case,actual=dict(intent=ans.get('kind'),scope=scope,tools=tools,sources=docs,
                    response=body,notice=ans.get('notice'),provider=calls,latency_ms=elapsed,
                    retrieval_ms=tr.get('retrieval_ms'),verification=tr.get('verification')),
                    passed=not failures,failures=failures))
        print(case['id'],ans.get('kind'),scope,tools,failures,flush=True) if live or failures else None
        if live:
            save(rows,True)
            if calls and case!=cases[-1]:
                time.sleep(10)
    return rows


def save(rows,live):
    path=ROOT/('PHASE2_8_1_LIVE_GROQ.json' if live else 'PHASE2_8_1_EVALUATION.json')
    results=dict(mode='local application with live provider' if live else 'local and mocked',rows=rows,
                 passed=sum(x['passed'] for x in rows),total=len(rows))
    if not live:
        results['calibration']=previous.calibration()
        results['phase28']=previous.run()
        results['repeat_ms']=[]
        for _ in range(10):
            t=time.perf_counter()
            c.respond('Compare day and night contribution.',[],None)
            results['repeat_ms'].append(round((time.perf_counter()-t)*1000,2))
    path.write_text(json.dumps(results,ensure_ascii=False,indent=2,default=str),encoding='utf8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--live',action='store_true')
    args=parser.parse_args()
    cases=json.loads(Path(__file__).with_name('chat_cases_phase2_8_1.json').read_text(encoding='utf8'))
    rows=evaluate([x for x in cases if x['live'] or not args.live],args.live)
    save(rows,args.live)
    print(len(rows),sum(x['passed'] for x in rows))
    if not all(x['passed'] for x in rows):
        sys.exit(1)
