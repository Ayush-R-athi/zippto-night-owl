"""Bounded operating-period and financial interpretation over the public launch data."""
from dataclasses import dataclass, asdict
from decimal import Decimal as D, ROUND_CEILING
from time import perf_counter
import re
import analyst as a
import metrics as m
import retrieval as r
import hybrid as h


@dataclass(frozen=True)
class Request:
    intent: str
    scope: str = 'Network'
    metric: str = 'contribution'
    period: str = 'night'
    secondary: str = ''
    hours: tuple = ()
    comparison: str = ''
    parameters: tuple = ()
    prior: str = ''
    clarify: str = ''


EXPLAIN = re.compile(
    r'(?:please )?(?:why(?: is that)?|how so|explain (?:that|it)(?: further| more| in detail)?|'
    r'tell me more|what does (?:that|it) mean|(?:can you )?give(?: me)? an example)'
)


def night_result(q):
    """Require both an operating scope and a financial outcome."""
    scope = r'\b(?:late[ -])?night(?:time)?[ -](?:deliver(?:y|ies)|service|operations?|orders?|business)\b|\bdeliver(?:y|ies) (?:at|during the) night\b'
    outcome = r'\b(?:profit\w*|unprofitable|(?:make|makes|making|lose|loses|losing) (?:a )?(?:money|loss)|breaks? even|in the (?:black|red)|cover\w* (?:its |their |the )?(?:fixed )?costs?)\b'
    return bool(re.search(scope, q) and re.search(outcome, q))


def follow_profit(q, state, aliases):
    """Resolve only short references to a verified night result."""
    if state.get('active_topic') != 'night_profit':
        return None
    area = state['profit_area']
    text = q.strip(' ?!.')
    if EXPLAIN.fullmatch(text) or re.fullmatch(r'is (?:that|it) still true after fixed (?:costs|expenses)', text):
        mode = 'drivers' if text.startswith(('why','how so')) else 'example'
        return Request('profitability', area, secondary=mode, comparison=state.get('profit_peer',''))
    match = re.fullmatch(r'(compare (?:it|that|this)(?: with| to| against)|what about|how about|and|same for) ([a-z]+)',text)
    if match and match[2] in aliases:
        other = aliases[match[2]]
        if match[1].startswith('compare'):
            if state.get('profit_peer') or area == other:
                return Request('clarify',clarify='Which market or the network should I compare with '+other+'?')
            return Request('profitability',area,comparison=other)
        return Request('profitability',other)
    if match and match[1].startswith('compare') and match[2] not in ('day','night','daytime','network','that','it'):
        return Request('clarify',clarify='Which supported city do you mean?')
    if (state.get('profit_peer') and '%' in text and not re.search(r'\b(network|overall)\b',text)
            and not set(re.findall(r'[a-z]+',text)).intersection(aliases)):
        return Request('clarify',clarify='Which of the two markets should I use for the scenario?')


def parse(q,state,aliases):
    q = q.replace('break-even','break even').replace('breakeven','break even')
    def has(p):
        return bool(re.search(p,q))
    names=list(dict.fromkeys(aliases[w] for w in re.findall(r'\b[a-z]+\b',q) if w in aliases))
    active = state.get('focus')
    prior = (state.get('tools') or [''])[0]
    all_cities = has(r'\b(cities|markets|all four|each city|every city|which city|any city)\b')
    explicit_network = has(r'\b(network|overall|company.wide|business as a whole)\b')
    follow = has(r'\b(its?|there|that city|this city|the same|how about|what about|instead|i meant|would (we|they) need)\b')
    city = names[0] if names else active if follow and active in m.CITIES and not explicit_network else 'Network'
    period = has(r'\b(day|days|daytime|daylight|daytime.s|day shift|sunlight|day.time|daylight hours)\b')
    profit = has(r'profit|contribut|margin|earn|mak(?:e|ing) money|loss|los(?:e|ing)|cover|better|economics|in the (?:red|black)|worth|doing|break even|pay for|cash positive|money|viable|paying|bring in|generate|surplus|running at a deficit|in the green|(?:in|into|out of) the (?:red|black)')
    cutoff = has(r'\b(till|until|what time|how late|cutoff|cut.off|at what point|when do we start|when do we stop|how early|at which point|how far into the night|what point|what clock time)\b')
    closure = has(r'\b(clos\w*|shut\w*|shorten|retai\w*|remov\w*|stop operating|stay open|keep open|worth operating|worth keeping|operating only|open only|stop at|cut back|drop the|end service)\b')
    timed = has(r'\bhours?\b|[0-9]\s*(?:am|a\.m\.|:\d\d)|\bmidnight\b')
    future = has(r'\b(when (?:will|can|could|would|might)|how long|how soon|next month|next quarter|future|first to|profitable first|profitability date|what date|by when|how many (?:months|weeks|years)|how far away)\b')
    threshold = has(r'break even|additional (?:night )?(?:orders|deliveries|volume)|more (?:orders|deliveries)|required (?:volume|orders)|volume alone|cover (?:the )?(?:fixed|night)|improvement in variable|close to profitability|assumptions.*profit|orders.*need.*profit')
    if has(r'experiment|free.delivery|cohort|repeat|refund|confidence|duplicates?|on.time|aov|average order|gross|customers?|revenue|gmv|discount|hourly demand patterns|what is a (?:profit|margin)'):
        return
    if has(r'\b(?:yesterday|next year|last quarter|last month|last week|previous year|q[1-4])\b') and profit:
        return Request('clarify',clarify='Only launch-window financials are verified. Would the full launch period help?')
    if has(r'\b(?:double[ds]?|twice as many)\b') and has(r'orders|volume|deliveries|demand'):
        if has('rider|fixed|%|fees|also') or period or timed or all_cities or len(names)>1:
            return Request('clarify',clarify='Which market and percentage changes should I model for volume and costs?')
        return Request('scenario',city,parameters=(('orders',100),),prior=prior)
    if has(r'%|percent|scenario') and not has('which percentage'):
        if period or timed:
            return Request('clarify',clarify='The sensitivity uses the full night window only. Which night volume or cost change should I test?')
        if has(r'%|percent') and has('volume|orders|fixed|rider|deliveries') and not names and (explicit_network or all_cities):
            if all_cities:
                return Request('clarify',clarify='Choose a single market or the pooled network for this sensitivity.')
            return Request('scenario',parameters=(('explicit',True),),prior=prior)
        return
    if has(r'\b(this|that|the same) hour\b') and prior in ('hourly','closure') and len(state.get('hours',()))!=1:
        return Request('clarify',clarify='Which night hour do you mean, starting at 00, 01, 02 or 03 IST?')
    if night_result(q) and re.search(r'\b(?:competitor|other compan|rival|another business)',q):
        return Request('clarify',clarify='Only Night Owl is covered. Other operators need their own cost and delivery evidence.')
    if (night_result(q) and not (period or future or closure or all_cities or timed or len(names)>1)
            and not has(r'forecast|scenario|compare|threshold|how many|additional|expand|should')):
        return Request('hourly',names[0] if names else 'Network','night contribution after fixed costs',
                       secondary='night_profit',hours=(0,1,2,3),prior=prior)
    if has('prioriti|expan|management|operational improvement|needs?.*attention|insights|overview|findings|business overall|summary'):
        return
    if prior=='day_night' and not names and has(r'\b(compare it|what about night|how about night|versus night|why is that|why the gap)\b|^why\??$'):
        period=profit=True
    if prior=='day_night' and not threshold and has('all cities|each market|every city') and not has('night|after fixed') and not timed and not cutoff and not future:
        period=profit=True
    if period and (profit or has(r'\b(compare|deliveries|night|nighttime|what about|how about)\b')):
        return Request('day_night','Network','per delivery','day and night',
                       'limited' if names or all_cities or has('operating costs|total|net profit|fixed costs') else '',
                       comparison='day vs night',prior=prior)
    if prior in ('closure','hourly') and has('what about|how about|instead|and in') and names and not period and not threshold:
        return Request('hourly',names[0],'hourly contribution',hours=tuple(state.get('hours') or range(4)),prior=prior)
    if (timed and (profit or closure or has('demand|volume|orders|save|fixed|variable|highest|lowest|keep|operate'))) or cutoff and (profit or closure):
        selected=()
        times = re.findall(r'\b(\d{1,2}):(\d\d)|\b(\d{1,2})\s*am\b',q)
        if times:
            start=int(times[0][0] or times[0][2])
            if start==12:
                start=0
            invalid = any(mm not in ('','00') for _,mm,_ in times)
            if len(times)>1:
                stop=int(times[1][0] or times[1][2])
                invalid |= not start<stop<=4 or len(times)>2
                selected=tuple(range(start,stop))
            elif start in range(4):
                selected=(start,)
            elif start!=4 or not cutoff:
                invalid=True
            if invalid:
                return Request('clarify',clarify='Only full IST night hours from 00:00 through 04:00 are available. Which band do you mean?')
        elif has('final hour|last hour|fourth hour'):
            selected=(3,)
        elif has('first hour'):
            selected=(0,)
        elif prior in ('hourly','closure') and has('that hour|same hour'):
            selected=tuple(state.get('hours',()))
        if len(names)>1:
            return Request('clarify',clarify='Which single market or network hour should I show?')
        return Request('closure' if closure else 'hourly',names[0] if names else 'Network','hourly contribution',
                       secondary='markets' if all_cities else 'cutoff' if cutoff else '',
                       hours=selected or (0,1,2,3),prior=prior)
    if future and profit:
        return Request('future',city,'profitability timing',secondary='markets' if all_cities or has('which city') else '',prior=prior)
    if has('forecast') and has('profit|losses|margin'):
        return Request('future',city,'profitability timing')
    if has('forecast') and not has('profit'):
        if not names and not has('compare|break even|versus|multiple|hour|cities'):
            return Request('forecast',period='four-week outlook',metric='weekly deliveries')
        return
    if has(r'closest|nearest') and threshold or has(r'(which city|which market).*(loses|largest total loss|highest total loss|biggest loss|worst loss|most money|most per|least per)') or all_cities and has(r'are |profitable|losses|positive contribution'):
        return Request('markets','All cities','total and per delivery',comparison='four cities')
    if prior in ('break_even','markets','future') and len(names)==1 and has('what about|how about|instead|i meant|same for'):
        threshold=True
    if threshold and not names and not explicit_network and active in m.CITIES and prior=='break_even' and has('additional|more orders|contribution per|improvement'):
        city=active
    if threshold and has('rider|fee change|costs change|changing costs'):
        return Request('clarify',clarify='What percentage change in unit rider cost or fees should be assumed? A fixed-mix threshold would be misleading.')
    if threshold and not has('forecast|versus|compare.*and|change.*rider|fees'):
        if len(names)>1 or (has(r'\b(it|its|that city)\b') and not active and not names and not explicit_network):
            return Request('clarify',clarify='Which city or the pooled network should I use for break-even?')
        return Request('break_even',city,'static volume',prior=prior)
    if not names and has(r'^(?:compare )?(?:it|that city|its)\b') and not active and not state.get('pair') and not state.get('scenario'):
        return Request('clarify',clarify='Which market or measure do you mean?')


def operating(area):
    row=m.ops(area)
    n,v,f = row['deliveries'],row['variable'],row['equal_cost']
    slots=sum(int(x['slots']) for x in m.read(m.OPS) if area=='Network' or x['city']==area)
    nights=D(slots)/4
    a.require(n>0 and v>0 and nights>0 and f==nights*2300 and abs(row['order_cost']-f)<D('.0001'))
    target=n*f/v
    return dict(orders=n,variable=v,fixed=f,nights=nights,actual=n/nights,required=target/nights,
                total=target,extra=target-n,unit=v/n,needed=f/n,improvement=(f-v)/n)


def ceil(x):
    return int(x.to_integral_value(rounding=ROUND_CEILING))


def day_values():
    rows=[x for x in m.read(m.TABLES[2]) if x['scope']=='Network']
    a.require(len(rows)==2 and {x['cohort'] for x in rows}=={'Night-active','Day-only'})
    n=sum(D(x['day_orders']) for x in rows)
    day=sum(D(x['day_cm']) for x in rows)/n
    op=operating('Network')
    night=-op['improvement']
    a.require(n+op['orders']==int(re.findall(r'[\d,]+',m.kpi(3))[1].replace(',','')))
    a.require(round(day,2)==D(str(m.get_network_kpis()[-1].value)) and day>0>night)
    return dict(day=day,night=night,gap=day-night,day_orders=n,**op)


def hours(area):
    rows=[m.ops(area,i) for i in range(4)]
    base=m.ops(area)
    for key in base:
        a.require(abs(sum(x[key] for x in rows)-base[key])<D('.00001'))
    return [dict(start=i,orders=x['deliveries'],variable=x['variable'],
                 equal=x['variable']-x['equal_cost'],allocated=x['variable']-x['order_cost']) for i,x in enumerate(rows)]


def record(q,out,request,tools,inputs,output,elapsed):
    docs=out.get('docs',[])
    facts=out.get('facts',[])
    for claim in out.get('claims',[]):
        for ref in claim['refs']:
            items=docs if ref.startswith('D') else facts
            a.require(ref[:1] in ('F','D') and 1<=int(ref[1:])<=len(items))
    out['trace']=dict(question=q,resolved=asdict(request),tools=tools,inputs=inputs,output=output,
                      sources=[dict(id=d.id,document=d.name,section=d.heading,page=d.page,version=d.version) for d in docs],
                      retrieval_ms=elapsed,verification='partial' if out.get('notice') or request.intent=='future' else 'verified')
    return out


ANGLE = """Interpret the question and select the most useful supported follow-up angle.
Return JSON with exactly one key angle, chosen from the supplied options. Do not give numbers or commentary."""


def render(q,req,state,call):
    if req.clarify:
        return a.unavailable(req.clarify)
    kind,area=req.intent,req.scope
    start=perf_counter()
    manifest=r.verify()
    idx={x.id:x for x in r.index().docs}
    retrieval_ms=(perf_counter()-start)*1000
    docs,claims,tools=[],[],[]
    note=''
    def cite(key,*terms):
        d=idx.get(key)
        a.require(d is not None and d.version==manifest[d.path] and all(t in ' '.join(d.text.split()) for t in terms))
        if d not in docs:
            docs.append(d)
        return 'D'+str(docs.index(d)+1)
    def add(text,*refs):
        claims.append(dict(text=text,refs=list(refs)))
    def rank():
        text,src=a.card('markets',manifest)
        tools.append('City rankings')
        add(text,cite(src[0].id))
        return text
    money=a.money
    options={}
    profit_turn = kind == 'profitability' or req.secondary == 'night_profit'

    def bottom_line(market):
        op = operating(market)
        total = op['variable'] - op['fixed']
        rate = -op['improvement']
        a.require(total < 0 and all(row['variable'] > 0 for row in hours(market)))
        source = cite(a.FIN if market == 'Network' else a.CITY, money(total), money(rate))
        threshold = cite('pdf-3', '₹2,300', f"{op['required']:.2f}", f"{op['actual']:.2f}")
        add(f"{market} did not cover its fixed costs. "
            f"Variable contribution of {money(op['variable'])} less {money(op['fixed'])} in fixed expense "
            f"left {money(total)} across {op['orders']:,.0f} deliveries ({money(rate)} each).", source, threshold)
        add(f"Static break-even for {market} requires {op['required']:.2f} orders per eligible store-night "
            f"versus {op['actual']:.2f} observed, or {ceil(op['total']):,} deliveries across the period "
            f"({ceil(op['extra']):,} more) at unchanged unit economics.", threshold, source)
        return op

    if profit_turn:
        tools.extend(['Static break-even','Night contribution'])
        op = bottom_line(area)
        if req.comparison:
            other = bottom_line(req.comparison)
            better = area if op['improvement'] < other['improvement'] else req.comparison
            add(f'{better} was closer to break-even per delivery. Both had negative contribution after fixed costs.',
                *dict.fromkeys(ref for claim in claims for ref in claim['refs']))
        if req.secondary == 'drivers':
            add(f"{area} averaged {money(op['unit'])} per delivery before fixed expense. "
                f"At observed volume it needed {money(op['needed'])} per delivery to cover the store bill. "
                "Fewer orders spread the same ₹2,300 charge across fewer deliveries.", *claims[0]['refs'])
        elif req.secondary == 'example':
            add(f"For example, {op['nights']:,.0f} eligible store-nights at ₹2,300 each cost "
                f"{money(op['fixed'])}. The order count changes how that bill is allocated, "
                "but shortening a shift saves money only if actual costs fall enough to cover lost contribution.",
                *claims[0]['refs'],cite(a.HOURS,'avoidable costs'))
        if req.secondary in ('drivers','example'):
            claims.insert(0,claims.pop())
        if kind == 'profitability':
            add('Every night hour generated positive variable contribution. That does not establish operating profit. '
                'Hourly results depend on the allocation. Allocated fixed expense is not automatically avoidable.',
                cite(a.HOURS,'avoidable costs'),cite('CFO_DECISION_MEMO-2','closing would save'))
            v = {area:op}
            if req.comparison:
                v[req.comparison] = other
            method = 'Use the full launch night window. Divide the fixed expense by observed variable contribution per delivery for static break-even. Round up only the pooled order target.'
    if kind=='day_night':
        v=day_values()
        day,night,gap=map(money,(v['day'],v['night'],v['gap']))
        refs=[cite(key,day,night) for key in (a.KPI,a.FIN,'pdf-6')]
        tools=['Day and night contribution per delivery']
        add(f'Daytime contributed {day} per delivery. Night deliveries averaged {night} after fixed store charges. '
            f'Daytime was {gap} ahead using unrounded inputs.',*refs)
        add('Daytime covers the measured variable costs. Only nights carry the fixed night-store charge. '
            'These figures measure contribution, not net operating profit. The displayed rates round separately.',refs[1],refs[2])
        if req.secondary:
            note='Only the network comparison is verified here. Daytime overhead and comparable store-city daytime profitability are unavailable.'
        method='Divide each period’s contribution by its deliveries. Pool the two network buyer groups for daytime. Use night costs once. Rounding before subtraction changes the gap by one paisa.'
        options={'costs':'Why the periods differ','comparison':'Compare the periods'}
    elif kind in ('hourly','closure'):
        v=hours(area)
        tools.append('Hourly economics')
        ref=cite(a.HOURS,'avoidable costs')
        if area=='Network':
            for x in v:
                a.require(f"{x['orders']:,} |" in idx[a.HOURS].text and all(money(x[k]) in idx[a.HOURS].text for k in ['variable','equal','allocated']))
        positive=all(x['variable']>0 for x in v)
        a.require(positive)
        lead=(f'{area} generated positive variable contribution in every night hour through 04:00 IST. '
              'There is no single profit cutoff. After allocated costs the result depends on the allocation method. Positive variable contribution does not establish actual operating profit. Allocated costs may persist after closure.')
        if kind=='closure':
            lead='The evidence does not establish a saving from closing early. '+lead
        add(lead,ref)
        for i in req.hours:
            x=v[i]
            add(f"{i:02}:00–{i+1:02}:00 · {x['orders']:,} orders · {money(x['variable'])} variable · "
                f"{money(x['equal'])} after equal allocation · {money(x['allocated'])} after order allocation.",ref)
        if len(req.hours)==4:
            high=max(v,key=lambda x:x['orders'])['start']
            low=min(v,key=lambda x:x['orders'])['start']
            add(f'Demand peaked at {high:02}:00 and was lowest at {low:02}:00 IST.',ref)
        if kind=='closure' or req.secondary:
            add('Allocated expense is not automatically avoidable. Verify staffing and contract savings against lost variable contribution, allowing for orders that shift hours.',ref,cite('CFO_DECISION_MEMO-2','closing would save'))
        if req.secondary=='markets':
            by_market={c:hours(c) for c in m.CITIES}
            a.require(all(x['variable']>0 for rows in by_market.values() for x in rows))
            add('Each of the four markets generated positive variable contribution in all four bands. That does not cover the full nightly bill.',ref)
            rank()
            add('No common profitable hour or future profitability date for every city can be established from network averages. The outlook estimates demand only.',cite('BONUS_FOUR_WEEK_FORECAST-0','without estimating profit'))
        if req.secondary or kind=='closure':
            options={'utilization':'Explain operating hours','costs':'Check avoidable costs'}
        method='Sum delivered orders and variable contribution by IST placement hour. Each allocation divides the same fixed expense once. Never add the two results.'
    elif kind=='markets':
        v={city:operating(city) for city in m.CITIES}
        rank()
        best=min(v,key=lambda c:v[c]['improvement'])
        add(f'{best} is closest to break-even per delivery. All four markets remain negative after store charges. Contribution does not establish actual operating profit.',cite(a.FIN,'closest to break-even'))
        method='Rank each city separately on total contribution and contribution per delivery after night expenses.'
    elif kind=='forecast':
        v=[f.value for f in m.get_night_forecast('Network')]
        tools=['Demand forecast']
        ref=cite('BONUS_FOUR_WEEK_FORECAST-0',f'{v[0]:,}',f'{4*v[0]:,}','without estimating profit')
        from capabilities import HISTORY
        add(HISTORY+' '+f'The four-week outlook used {v[0]:,} deliveries a week, or {4*v[0]:,} in total. '
            f'The weekly planning range was {v[1]:,}–{v[2]:,}. This forecasts demand, not profitability.',ref,cite('BONUS_FOUR_WEEK_FORECAST-2'))
        method='Carry forward the last observed week. The largest backtest miss sets the range. Eight weeks cannot establish seasonality.'
    elif kind in ('break_even','future'):
        v=operating(area)
        tools=['Static break-even']
        ref=cite('pdf-3','₹2,300',f"{v['required']:.2f}",f"{v['actual']:.2f}")
        if kind=='future':
            add('There is no reliable date for profitability. We would need future demand, unit costs and capacity by market. The historical four-week forecast covers deliveries only.',cite('BONUS_FOUR_WEEK_FORECAST-0','without estimating profit'))
            if req.secondary:
                rank()
        add(f"{area} needs {v['required']:.2f} orders per eligible store-night versus {v['actual']:.2f} observed "
            f"({v['required']-v['actual']:.2f} more). Across {v['nights']:,.0f} store-nights, that means "
            f"{ceil(v['total']):,} whole deliveries, or {ceil(v['extra']):,} additional orders.",ref,cite(a.CITY))
        add(f"At current volume, variable contribution must rise from {money(v['unit'])} to {money(v['needed'])} per delivery, "
            f"an improvement of {money(v['improvement'])}. Static sensitivity only. Mix, fees, unit costs and capacity must hold.",ref)
        method='Divide fixed expense by unrounded variable contribution per delivery. Round up only the total whole orders. Pooled break-even does not cover every city individually.'
    city=area if area in m.CITIES else None
    ctx=a.context(q,kind,state,claims[0]['text'],city)
    ctx.update(hours=req.hours,period=req.period)
    if profit_turn:
        ctx.update(active_topic='night_profit',profit_area=area,profit_peer=req.comparison,
                   result_metric='night contribution after fixed costs per delivery',
                   pair=[area,req.comparison] if req.comparison else [])
    if kind=='markets':
        ctx['focus']=best
    if state.get('insights'):
        ctx['insights']=state['insights']
    out=dict(question=q,claims=claims,docs=docs,facts=[],kind=kind,context=ctx,method=method,
             window='23 Nov–20 Dec 2026 IST · demand forecast' if kind=='forecast' else a.SCOPE)
    if note:
        out['notice']=note
    if kind in ('markets','hourly','break_even','future','closure'):
        out['next']={'markets':'How many more orders would Hyderabad need?',
                     'hourly':'Would closing the last hour help?',
                     'closure':'What is the network break-even volume?',
                     'future':'What does the four-week demand forecast show?',
                     'break_even':'What if volume increases by 15%?'}[kind]
    if options and call and (req.secondary=='markets' or re.search(r'\b(what about|how are|why|till|how late)\b',q,re.I)):
        try:
            choice=call(ANGLE,dict(question=q,options=options))
            if not isinstance(choice,dict) or set(choice)!={'angle'} or choice['angle'] not in options:
                raise ValueError
            out['next']={'costs':'What would change if fixed expenses fell by 10%?',
                         'comparison':'Which night hours generate positive variable contribution?',
                         'utilization':'Which city is closest to break-even?'}[choice['angle']]
        except (h.Unavailable,ValueError,TypeError,OSError):
            out['notice']=(note+' Optional AI interpretation unavailable. Showing the checked calculation.').strip()
    return record(q,out,req,tools,dict(area=area,period=req.period,window=out['window'],
                  source_hashes={k:v for k,v in manifest.items() if k.startswith('analysis/')}),
                  v,retrieval_ms)
