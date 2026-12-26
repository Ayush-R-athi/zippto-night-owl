"""Local checks with a fail-on-use provider. Run from the submission root."""
import json
import sys
from pathlib import Path
from unittest.mock import Mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import conversation as c

CASES={
'dataset':[
 ('What can you do?', 'social','compare'),
 ('I mean what can you do with this data?', 'capabilities','Night Owl|refund|hourly|free-delivery|management'),
 ('I mean according to the Night Owl dataset.', 'capabilities','city profitability|repeat'),
 ('What can you tell me from this dataset?', 'capabilities','night economics|scenarios'),
 ('What insights can you generate?', 'overview','29,343|Hyderabad'),
 ('What insights can you give me?', 'overview','29,343|14.85'),
 ('What can we analyse using this data?', 'capabilities','forecast|experiment'),
 ('What business problems can you identify?', 'overview','fixed|Gurugram'),
 ('What other analytical opportunities exist?', 'capabilities','scenarios|forecast'),
 ('Which city is the worst-performing city?', 'markets','Hyderabad|Gurugram'),
 ('What is our night refund rate?', 'refund','refund'),
 ('What is our repeat rate?', 'repeat','85.72'),
],
'conversation':[
 ('What can you do with this data?', 'capabilities','management|forecast'),
 ('What can you predict?', 'prediction','proposed|store-hour|refund|delay|repeat-order'),
 ('Which of these can we build with the existing columns?', 'fields','store_id|promised_minutes|public'),
 ('What additional data do we need for the others?', 'requirements','opening calendars|labels|assignment'),
 ('What about customer retention?', 'repeat','85.72|retention|follow-up'),
 ('Compare day and night contribution.', 'day_night','97.17|21.52'),
],
'prediction':[
 ("What can you predict that isn't present in this data?",'prediction','historical|unseen|estimates'),
 ('What can you predict that is not already present in the data?', 'prediction','future|proposed|repeat-order'),
 ('What predictions can you make using this dataset?', 'prediction','proposed|unseen'),
 ('What additional models can we build?', 'prediction','store-hour|repeat-order'),
 ('What other models can we build?', 'prediction','segmentation|labels'),
 ('Which models can we train using the available columns?', 'fields','actual|customer_id|delivered_minutes'),
 ('Can we predict future demand?', 'prediction','WAPE|MAE|fresh validation'),
 ('Store-hour demand prediction', 'prediction','store_id|zero slots|opening'),
 ('Can we predict repeat orders?', 'prediction','customer_id|four weeks|leakage'),
 ('Can we predict refunds?', 'prediction','class imbalance|parent_order_id|labels'),
 ('Predict delivery delays.', 'prediction','promised_minutes|label-only'),
 ('Customer segmentation', 'prediction','stability|descriptive'),
 ('Experiment heterogeneity', 'prediction','assignment integrity|multiple tests'),
 ('Can we predict operating profit?', 'unavailable','overhead|historical forecast'),
 ('Can we predict competitor prices?', 'unavailable','target'),
 ('Can you predict stock prices?', 'unavailable','target'),
 ('What is the four-week demand forecast?', 'forecast','Historical|23 November|20 December|3,538|14,152|fresh validation'),
 ('How do we prevent leakage in repeat prediction?', 'prediction','future purchases|leakage'),
 ('What if we have insufficient labels for refunds?', 'prediction','withhold|mature'),
 ('Can we model profitability scenarios?', 'prediction','hypothetical|cost assumptions'),
],
'profitability':[
 ('Until what time is night delivery profitable?', 'hourly','04:00|no single profit cutoff|operating profit'),
 ('Which hour is profitable?', 'hourly','allocated|variable contribution|operating profit'),
 ('Is the last hour profitable?', 'hourly','145,905.62|allocated|operating profit'),
 ('Is any city profitable at night?', 'markets','negative|Hyderabad|operating profit'),
 ('When will Hyderabad become profitable?', 'future','no reliable date|5,315'),
 ('Should we close the last hour?', 'closure','avoidable|does not establish|operating profit'),
]}


def evaluate(group):
    history,state=[],{}
    rows=[]
    for q,intent,pattern in CASES[group]:
        if group not in ('conversation','dataset'):
            history,state=[],{}
        provider=Mock(side_effect=AssertionError('Unexpected external call'))
        out=c.respond(q,history,provider,state)
        history.append(out)
        c.remember(state,out)
        body='\n'.join(v for v in [out.get('error'),out.get('message'),out.get('lead'),
                  *[i['text'] for i in out.get('claims',[])],out.get('notice'),out.get('next')] if v)
        failures=[v for v in pattern.split('|') if v.lower() not in body.lower()]
        if out['kind']!=intent:
            failures.append('intent '+out['kind'])
        if intent not in ('social','unavailable') and not out.get('docs'):
            failures.append('missing evidence')
        rows.append(dict(question=q,expected_intent=intent,expected_properties=pattern.split('|'),
            actual_intent=out['kind'],response=body,sources=[d.id for d in out.get('docs',[])],
            provider_calls=provider.call_count,passed=not failures,failures=failures))
    return rows


if __name__=='__main__':
    result={k:evaluate(k) for k in CASES}
    for k,rows in result.items():
        print(k,len(rows),[(i['question'],i['failures'],i['response'][:80]) for i in rows if not i['passed']])
    (ROOT/'PHASE2_8_2_TARGETED.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    sys.exit(int(any(not i['passed'] for rows in result.values() for i in rows)))
