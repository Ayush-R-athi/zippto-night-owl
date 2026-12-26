"""Reviewed model feasibility. No training or user lookup in this module."""
from dataclasses import dataclass
import csv
import re
import retrieval as r

@dataclass(frozen=True)
class Capability:
    name: str
    kind: str
    implemented: bool
    source: str
    fields: str
    objective: str
    limits: str
    validation: str
    evidence: str

OPS = 'analysis/operations.csv'
ARMS = 'analysis/arms.csv'
SQL = 'analysis/clean.sql'
REPORT = 'PUBLIC_ANALYSIS_REPORT'
HISTORY = ('Historical forecast for 23 November–20 December 2026, made at the 22 November 2026 cutoff. '
           'A new forward forecast needs updated observations, a new cutoff and fresh validation.')
REGISTRY = {
'economics': Capability('Day versus night economics, city profitability and hourly demand','descriptive',True,OPS,
    'city week hour deliveries variable equal_cost order_cost',
    'Compare night contribution across cities and hours and day versus night per delivery.',
    'Day comparison comes from the CFO memo. Actual operating profit needs overhead and avoidable costs.',
    'Reconcile each allocation separately to the network.', 'CFO_DECISION_MEMO-1'),
'buyers': Capability('Customer repeat behaviour and refund analysis','descriptive',True,SQL,
    'customer_id order_id created_at status gmv refund_amount',
    'Measure repeat night buying and refunded value relative to gross GMV.',
    'Report totals only. Longer retention requires follow-up history.',
    'Check distinct buyers and linked refunds.', REPORT+'-1'),
'trial': Capability('Free-delivery experiment','descriptive',True,ARMS,
    'experiment_group week assigned deliveries variable',
    'Compare orders and variable contribution per assigned user.',
    'Assignment protocol needed for causal claims.',
    'Keep non-buyers and check arm denominators.', REPORT+'-4'),
'decision': Capability('Evidence-backed management recommendations','interpretive',True,OPS,
    'deliveries variable equal_cost','Prioritize utilization tests before expansion.',
    'Confirm avoidable costs with operations.', 'Measure incremental contribution against a control.', 'CFO_DECISION_MEMO-0'),
'demand': Capability('Weekly demand forecast','predictive',True,'analysis/bonus_night_forecast.csv',
    'area week_start actual forecast low high Naive_mae Naive_wape_pct',
    'Use previous weekly deliveries to estimate the next four weeks of fulfilled night orders.',
    HISTORY+' Eight launch weeks cannot establish annual seasonality.',
    'Use rolling chronological splits, MAE and WAPE, then an untouched future holdout.', 'BONUS_FOUR_WEEK_FORECAST-0'),
'hourly': Capability('Store-hour demand','predictive',False,SQL,
    'store_id night_enabled created_at status',
    'Estimate next-week deliveries by store and hour from prior counts and IST placement times.',
    'Need original orders, confirmed opening calendars and more weeks. Public counts pool stores.',
    'Include zero slots, check store-hour coverage and test later weeks with MAE and WAPE.', 'BONUS_DATA_READINESS-1'),
'repeat': Capability('Repeat-order probability','predictive',False,SQL,
    'customer_id created_at status signup_date',
    'Estimate another delivery within four weeks using prior frequency, recency and tenure.',
    'Need linked histories and complete follow-up. Exclude censored buyers and future purchases from features.',
    'Split by cutoff date and check probability calibration and leakage.', 'BONUS_DATA_READINESS-1'),
'refund': Capability('Refund risk','predictive',False,SQL,
    'order_id status parent_order_id refund_amount created_at gmv discount',
    'At placement, estimate a linked refund within a proposed four-week window using basket and discount.',
    'Need mature linked refund labels and verified event timing. The published value ratio is not a probability.',
    'Check class imbalance, precision-recall and calibration on later orders. Keep refund outcomes out of features.', 'BONUS_DATA_READINESS-1'),
'delay': Capability('Delivery-delay risk','predictive',False,SQL,
    'created_at store_id city promised_minutes delivered_minutes',
    'At placement, estimate whether delivered_minutes will exceed promised_minutes on a delivered order.',
    'Need original durations, promise availability at scoring and coverage checks. Actual duration is label-only.',
    'Test later deliveries by store and check calibration and leakage.', 'BONUS_DATA_READINESS-1'),
'segments': Capability('Customer segmentation','descriptive',False,SQL,
    'customer_id created_at gmv status',
    'Group buyers at a cutoff by past recency, frequency and spending.',
    'Need authorized buyer histories. Clusters describe behaviour and do not predict treatment effects.',
    'Check stability over later periods and interpretability.', 'BONUS_DATA_READINESS-1'),
'effects': Capability('Experiment heterogeneity','exploratory',False,'analysis/answers.sql',
    'customer_id experiment_group city',
    'Compare eight-week assigned-user outcomes by pre-assignment segment.',
    'Need assignment integrity, baseline eligibility, non-buyers and sufficient segment sizes. Correlation cannot establish causation.',
    'Predefine segments, check balance and power, adjust for multiple tests and replicate.', REPORT+'-4'),
'scenario': Capability('Hypothetical financial scenarios','hypothetical',True,OPS,
    'deliveries rider variable equal_cost',
    'Stress-test volume, fixed expense or rider cost over the launch window.',
    'Future profitability needs validated demand and explicit future cost assumptions.',
    'Reconcile the unchanged baseline and vary one driver at a time.', 'CFO_DECISION_MEMO-1')
}
MODELS = ('demand','hourly','repeat','refund','delay','segments','effects','scenario')


def check_fields():
    for item in REGISTRY.values():
        path = r.ROOT / item.source
        if path.suffix == '.csv':
            with path.open(encoding='utf-8-sig',newline='') as f:
                fields = set(next(csv.reader(f)))
        else:
            fields = set(re.findall(r'\w+',path.read_text('utf8')))
        if not set(item.fields.split()) <= fields:
            raise ValueError('Schema mismatch')


def detail(item):
    status = 'Available' if item.implemented else 'Proposed only'
    return (f'{item.name} ({status}, {item.kind}). {item.objective} '
            f'Fields in {item.source} — {", ".join(item.fields.split())}. '
            f'{item.limits} {item.validation}')


def documentation():
    return ('# Night Owl capability registry\n\nThe app uses aggregate CSVs and reviewed reports. SQL references describe original input or derived fields only. '
            'They do not imply access to rows. Proposed horizons are study designs. No new model was fitted.\n\n'
            + '\n\n'.join('## '+i.name+'\n\n'+detail(i)+'\n\nEvidence — '+i.evidence for i in REGISTRY.values())+'\n')


def resolve(q,state):
    has = lambda p: re.search(p,q)
    previous = state.get('tools',[])
    active = previous in (['capabilities'],['prediction'],['fields'],['requirements'])
    subject = state.get('model_topic') if active else None
    if has(r'what (?:business )?problems can .*identify'):
        return 'overview', None
    if has(r'what (?:else )?can (?:you|we|i) (?:do|tell me|analy[sz]e|explore|learn|find out).*?(?:data|night owl|zippto)|(?:i mean|according to|specifically|i meant).*(?:night owl|this data|the data)|analytical opportunities|dataset capabilit|how can (?:we|you|i) use (?:this|the) data'):
        return 'capabilities', None
    if (active or has('models|predictions|modelling')) and has(r'additional data|missing|what (?:else|more) .*need|what data|what.*require|data.*need'):
        return 'requirements', None if has('others|these|models') else subject
    if has('existing columns|available columns|existing fields|available fields|what columns|which fields|which .*can .*train|which of these .*build'):
        return 'fields',subject
    if (active or has('retention')) and has('retention|repeat') and not has('retention after|churn|month|year') and not has('predict|model|train|estimate'):
        return 'retention',None
    if has('predict') and has('profit|margin|loss') and not has('scenario'):
        return 'profit_boundary',None
    if has('forecast') and has('profit|margin|loss') and not has('scenario'):
        return None
    subjects = [('hourly','store.hour|hourly|by hour'),('repeat','retention|repeat|another order|reorder'),
                ('refund','refund'),('delay','late deliver|delay|lateness|late arrival|on.time'),
                ('segments','segment|cluster'),('effects','heterogene|treatment effects?|subgroup|differing effects'),
                ('scenario','profitability scenario'),('demand','demand|order volume|sales volume|future orders|how many orders')]
    topic = next((key for key,pattern in subjects if has(pattern)),None)
    if has(r'predict|modelling opportunities|what (?:else )?can .*forecast|what .*could .*forecast|estimate future|forecasting opportunities|refund risk|risk of delay|repeat.order probability|\bmodels?\b|segmentation|heterogene|cluster customers|train (?:a|an)|forecast.*(?:next|future|new)|(?:new|future|fresh|forward).*forecast|leakage|insufficient labels') or (
          active and has('what about|how about|validate|those|which of|can we build|how would|what if.*labels')):
        if has(r'what is (?:a |an )?(?:predictive|regression|machine learning)|explain (?:a |an )?predictive analytics'):
            return None
        if has('stock|weather|lifetime value|market share|churn|salary|competitor|attrition|credit|fraud|rain|election|nps|revenue|individual buyer'):
            return 'unsupported',None
        if not topic and has(r'predict (?:the |my |our )?(?!that\b|with\b|using\b|from\b|about\b|beyond\b|what\b|in\b|outcomes\b|based\b|for this dataset\b)[a-z]+') and not has('what can .*predict.*(?:data|present)'):
            return 'unsupported',None
        return 'prediction',topic or (subject if has(r'\bit\b|that model|this model|validate|labels') else None)
    return None


def answer(question,route,state):
    import analyst as a
    intent,topic = route
    if intent=='profit_boundary':
        return a.unavailable('There is no validated operating profit prediction. The historical forecast covered fulfilled orders only. A profit estimate needs updated demand, overhead, staffing and avoidable cost assumptions.')
    if intent=='unsupported':
        return a.unavailable('No verified target or validated model supports that prediction. I would need matching historical labels and a future holdout.')
    if intent=='overview':
        return a.report(question,a.OVERVIEW,state)
    if intent=='retention':
        return a.report(question,['repeat'],state,note='Repeat purchasing is an observed proxy for retention. A four-week return probability needs complete follow-up histories and a chronological test.')
    manifest=r.verify()
    check_fields()
    path='docs/PHASE2_8_2_CAPABILITY_REGISTRY.md'
    if (r.ROOT/path).read_text('utf8')!=documentation():
        raise ValueError('Registry changed')
    keys = [topic] if topic else list(MODELS)
    if intent=='capabilities':
        keys=[k for k,v in REGISTRY.items() if v.implemented]
        names=[REGISTRY[k].name.lower() for k in keys]
        text='With the Night Owl data I can cover '+', '.join(names[:-1])+' and '+names[-1]+'. '+HISTORY
    elif topic:
        text=detail(REGISTRY[topic])
    elif intent=='fields':
        text=('The public tables can backtest weekly demand (area, week_start, actual) and city-hour deliveries (city, week, hour, deliveries). '
              'Only the original inputs support exploring store-hour counts (store_id, created_at), repeat and segmentation (customer_id, signup_date, gmv), '
              'linked refunds (parent_order_id, refund_amount), and delays (promised_minutes, delivered_minutes). Treatment comparisons need experiment_group and verified assignment.')
    elif intent=='requirements':
        text=('For store-hour demand obtain opening calendars and more weeks. For repeat and segmentation use authorized buyer histories and complete follow-up. '
              'Refund risk needs mature linked labels. Delays need valid durations and promises known at placement. '
              'Segment effects need documented assignment and adequate group sizes. Profit scenarios need cost and capacity assumptions.')
    else:
        text=('The existing weekly demand baseline estimates fulfilled deliveries. '+HISTORY+
              ' Proposed only, using authorized original rows: store-hour demand, repeat-order probability, refund risk and delivery-delay risk. '
              'These require opening calendars, linked buyer histories, mature refund labels and reliable duration fields respectively. '
              'Segmentation describes groups. Treatment differences need assignment checks. Financial scenarios test assumptions.')
    if intent!='capabilities':
        text+=' No new model was trained. Predictions are estimates. Test on unseen later data, exclude future information to prevent leakage and withhold estimates without sufficient labels.'
    docs=[r.Passage('Capability registry','registry',REGISTRY[k].name,None,path,'registry-'+k,'capability',r.digest(r.ROOT/path),detail(REGISTRY[k])) for k in keys]
    index={d.id:d for d in r.index().docs}
    for ref in dict.fromkeys(REGISTRY[k].evidence for k in keys):
        doc=index[ref]
        a.require(manifest[doc.path]==doc.version)
        docs.append(doc)
    ctx=a.context(question,intent,state,text)
    ctx['model_topic']=topic
    return dict(question=question,kind=intent,context=ctx,docs=docs,facts=[],
                claims=[dict(text=text,refs=['D'+str(i+1) for i in range(len(keys))])],
                window='Night Owl · published aggregates and documented source schema')
