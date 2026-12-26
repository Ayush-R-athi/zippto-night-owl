"""Run from submission root with python -m unittest discover -s tests, or run this file."""
import json
import re
import sys
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import conversation as c
import analyst as a
import retrieval as r

CASES = json.loads(Path(__file__).with_name('chat_cases.json').read_text(encoding='utf8'))


def mock(prompt,payload):
    if prompt==a.GENERAL:
        return {'answer':'General explanation from the mocked teacher.'}
    if 'candidates' in payload:
        return payload['candidates'][0]
    if prompt==c.EXPLAIN:
        return {'intent':'economics','text':'Fixed charges exceeded variable contribution.'}
    if prompt.startswith('Independently'):
        return {'supported':True}
    return {'intent':'unsupported'}


def run():
    groups = {}
    rows = []
    index = {d.id:d for d in r.index().docs}
    for case in CASES:
        history,state = groups.setdefault(case['group'],([],{})) if case['group'] else ([],{})
        calls=[]
        def provider(prompt,payload):
            calls.append(1)
            return mock(prompt,payload)
        out = c.respond(case['question'],history,provider,state)
        c.remember(state,out)
        history.append(out)
        del history[:-12]
        claims = out.get('claims',[])
        docs = out.get('docs',[])
        text = ' '.join([out.get(k,'') for k in ('message','error','lead','notice','next')]+[x['text'] for x in claims])
        valid = all(index.get(d.id)==d and d.version==r.digest(ROOT/d.path) for d in docs)
        for claim in claims:
            valid &= bool(claim['refs']) and all(re.fullmatch('[DF][1-9][0-9]*',ref) and
                int(ref[1:])<=len(docs if ref[0]=='D' else out['facts']) for ref in claim['refs'])
        matches = not case['source'] or case['source'] in {d.id for d in docs}
        intent = case['expected']==out.get('kind')
        content = bool(re.search(case['pattern'].replace('.',r'\.'),text,re.I))
        if case['expected']=='overview':
            content &= len(claims)==7 and all(x in text for x in ('80.31','85.72','14.85','−₹12.48','Gurugram','pause expansion','2,963','29,343'))
        if case['expected']=='general':
            valid &= not docs
        rows.append(dict(**case,actual=out.get('kind'),response=text,sources=[d.id for d in docs],
                         mock_calls=len(calls),intent=intent,content=content,valid=valid,relevant=matches,
                         passed=bool(intent and content and valid and matches)))
    return rows


def calibration():
    idx = r.index()
    results = [(q,idx.ranked(q,section=k)[0][0],True) for k,q in a.ANCHORS.items()]
    results += [(q,idx.ranked(q)[0][0],False) for q in ('weather tomorrow','who won the football match',
        'stock price','quantum gravity','recipe for soup','satellite orbital period','medical diagnosis','how many airline flights')]
    return [dict(query=q,score=round(s,4),expected=target,accepted=s>=a.THRESHOLD) for q,s,target in results]


if __name__=='__main__':
    rows = run()
    print(len(rows),Counter(x['passed'] for x in rows))
    for row in rows:
        if not row['passed']:
            print(row['question'],row['actual'],row['response'][:110],row['relevant'])
    (ROOT/'PHASE2_8_EVALUATION.json').write_text(json.dumps(dict(rows=rows,calibration=calibration()),
            ensure_ascii=False,indent=2),encoding='utf8')
