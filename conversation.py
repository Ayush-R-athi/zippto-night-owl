"""Session-local dialogue over verified aggregate evidence."""
import re
import unicodedata

import hybrid as h
import metrics as m

SOCIAL = {
    'how are you|how are you doing': 'I am ready to help. What would you like to explore?',
    'hi|hello|hey|good morning|good evening': 'Hi! Ask me about night profitability, compare cities or try a change in order volume.',
    'thanks|thank you|thanks a lot': 'You’re welcome! We can also test a different assumption.',
    'help|can you help me|what can you do': 'I can compare launch markets, explain margins or test a percentage change in orders, fixed expense or rider cost per order.',
}
ALIASES = {'bangalore':'Bengaluru','gurgaon':'Gurugram','bombay':'Mumbai', **{c.lower():c for c in m.CITIES}}
METRICS = ('deliveries','variable contribution','fixed expense','total contribution','contribution per delivery')
DRIVERS = r'\b(orders?|deliveries|demand|volumes?|fixed(?: store)? (?:costs?|expenses?|charges?)|rider (?:rates?|costs?|fees?))\b'
CHANGE = r'\b(increas|ris|rais|higher|grow|grew|up|add|decreas|reduc|lower|fall|fell|declin|down|cut|chang|doubl)\w*\b'
PERCENT = r'([+-]?\d+(?:\.\d+)?)\s*(?:%|percent\b)'


def social(q):
    return next((s for pattern,s in SOCIAL.items() if re.fullmatch(pattern,q.lower().strip(' !?.'))),None)


def changes(q):
    drivers = list(re.finditer(DRIVERS,q))
    if not drivers or re.search(r'\b(discounts?|packaging|fees|prices?|gmv|revenue|tax|rent|capacity|subsid\w*)\b',q):
        raise h.Unavailable('Specify orders, fixed expense or rider cost per delivery and the percentage change for each.')
    result = {}
    # Ignore "per order" when it describes a rider rate.
    drivers = [d for d in drivers if not q[:d.start()].endswith('per ')]
    if len(re.findall(PERCENT,q)) != len(drivers) or not drivers:
        raise h.Unavailable('What percentage should each driver change by? For example, orders up 10% and rider cost per delivery up 5%.')
    for i,d in enumerate(drivers):
        name = 'fixed' if d[0].startswith('fixed') else 'rider' if d[0].startswith('rider') else 'orders'
        part = q[d.start():drivers[i+1].start() if i+1<len(drivers) else None]
        if len(drivers)==1:
            part = q
        values = re.findall(PERCENT,part)
        if len(values)!=1 or name in result:
            raise h.Unavailable('Give each driver once, followed by its signed percentage.')
        val = values[0]
        down = re.search(r'\b(decreas|reduc|lower|fall|fell|declin|down|cut)\w*',part)
        up = re.search(r'\b(increas|ris|rais|higher|grow|grew|up|add)\w*',part)
        if (not down and not up and val[0] not in '+-') or (down and up) or (down and val.startswith('+')) or (up and val.startswith('-')):
            raise h.Unavailable('Specify a consistent increase or decrease for each percentage.')
        result[name] = -abs(float(val)) if down else float(val)
        if not -50 <= result[name] <= 100:
            raise h.Unavailable('Supported changes range from −50% to +100%.')
    return result


def resolve(q, state):
    names = list(dict.fromkeys(ALIASES[x] for x in re.findall(r'\b(?:'+'|'.join(ALIASES)+r')\b',q)))
    pair, focus = state.get('pair',[]), state.get('focus')
    scenario = state.get('scenario')
    if re.search(r'\b(delhi|chennai|pune|kolkata|london|paris|noida)\b',q):
        raise h.Unavailable('Only Bengaluru, Gurugram, Hyderabad and Mumbai are available.')
    if re.search(r'\b20\d\d\b|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d',q):
        raise h.Unavailable('Only fixed reporting windows are available. Remove the date filter.')
    if re.search(r'\b(that|previous|this|the) (scenario|sensitivity|what.if)\b',q) and not re.search(PERCENT,q):
        if not scenario:
            raise h.Unavailable('Set a scenario first with a city, driver and percentage.')
        if len(names)>1:
            raise h.Unavailable('Which single baseline should I compare with the scenario?')
        return 'scenario', [scenario['city']], scenario['changes'], names[0] if names else scenario['city']
    if re.search(r'\b(worst night economics|best night economics|prioriti[sz]\w*|expan\w*|operational improvement|needs? attention|focus on|recommend\w*)\b',q) and not re.search(r'forecast|experiment|delivery fee|free delivery|cohort|hour|discount|refund|repeat|quality',q):
        return 'decision',list(m.CITIES),{},None
    if re.search(r'\b(other city|other one)\b',q):
        if len(pair)!=2 or focus not in pair:
            raise h.Unavailable('Which pair of cities and reference city do you mean?')
        names = [next(c for c in pair if c!=focus)]
    elif re.search(r'\b(these two|the two|both cities|which is better|compare them)\b',q) and not names:
        if len(pair)!=2:
            raise h.Unavailable('Which two cities should I compare?')
        names = pair
    elif re.search(r'\b(it|its|there|that city|this city)\b',q):
        if not focus:
            if state.get('tools') == ['network']:
                names = ['Network']
            elif not state.get('tools') or state.get('pair'):
                raise h.Unavailable('Which city do you mean?')
            else:
                return None
        elif focus not in names:
            names.insert(0,focus)
    if re.search(r'\b(network|overall|across all cities)\b',q) and not names:
        names = ['Network']
    if re.search(r'\b(why|how)\b',q) and re.search(r'calculation|calculated|fixed expense matter',q) and not names:
        names = [focus or 'Network']
    if re.search(PERCENT,q) or (re.search(DRIVERS,q) and re.search(r'what if|what happens|suppose|assume|scenario|^increase|^reduce|^decrease|changes?\b',q) and re.search(CHANGE,q)):
        if re.search(r'\b(week|hour|cohort|experiment|lift|refund|discount|daytime|conversion|share|forecast)\b',q):
            raise h.Unavailable('This sensitivity covers full-window night orders, fixed expense and rider rates only.')
        if len(names)>1 or (not names and pair and not focus):
            raise h.Unavailable('Select one market or the network for the scenario.')
        city = names[0] if names else focus or 'Network'
        delta = changes(q)
        if re.search(r'\b(also|additionally|on top)\b',q) and scenario and scenario['city']==city:
            delta = {**scenario['changes'],**delta}
        return 'scenario',[city],delta,city
    if re.search(r'forecast|experiment|free delivery|cohort|hour|:\d\d|week|break.even|refund|repeat|daytime|day\b|gmv|discount|rider|quality|fees?|revenue|conversion|test|duplicate|utc|confidence',q):
        return None
    if re.search(r'\b(worst|best|lowest|highest|closest)\b',q) and not names:
        return None
    if re.search(r'\bcompare\b',q) and len(names)<2:
        if len(names)==1 and names[0] in pair and len(pair)==2:
            names = pair
        else:
            raise h.Unavailable('Which cities should I compare?')
    if not names and re.search(r'what about|how about|fixed expense|variable contribution|total contribution',q) and focus:
        names = [focus]
    if names and re.match(r'^what about|^how about',q) and scenario and state.get('tools')==['scenario'] and not re.search('contribution|expense|baseline',q):
        return 'scenario',names,scenario['changes'],names[0]
    if not names and (re.match(r'^(why|explain that|how so)\b',q) and state.get('metric') is not None):
        names = [focus] if focus else pair
    if not names and re.search(r'contribution|fixed expense|night performance|night profit|losing money|margin calculation',q):
        names = ['Network']
    if not names or not re.search(r'margin|contribution|orders?|deliver|cost|fixed|expense|performance|economic|loss|losing|profit|negative|compare|better|versus|\bvs\b|what about|other city|^why|^how so|explain that|^how about|\bcm\b',q):
        return None
    return 'compare' if len(names)>1 else 'economics',names,{},None


def selected_metric(q, state):
    for pattern,i in [(r'per (order|delivery)|/order|/delivery',4),(r'variable contribution',1),
                      (r'total contribution|total loss',3),(r'fixed (cost|expense)',2),
                      (r'how many|delivery count|order volume|demand',0)]:
        if re.search(pattern,q):
            return i
    return state.get('metric',4) if re.search(r'\b(it|its|other|these|better|about|that|why)\b',q) else 4


def passages(q, decision, names):
    idx = h.index()
    hits = idx.search(q+' Cities delivery contribution fixed expense store night', ['economics'],k=5)
    cities = next((d for d in hits if d.heading=='Cities'),None)
    if not cities or any(c not in cities.text for c in names if c!='Network'):
        raise h.Unavailable('I could not verify the city table. No comparison is available.')
    docs = [cities]
    if decision or 'Network' in names:
        matches = idx.search('decision optimize existing stores pause expansion', ['decision'],k=5)
        memo = next((d for d in matches if d.name=='CFO_DECISION_MEMO.md' and 'pause expansion' in d.text.lower()),None)
        if not memo:
            raise h.Unavailable('The approved decision memo is unavailable.')
        docs.append(memo)
    return docs


def analysis(kind, names, delta, baseline, metric, docs):
    facts, claims = [], []

    def add(rows):
        start = len(facts)
        facts.extend(rows)
        return [f'F{i+1}' for i in range(start,len(facts))]

    def claim(text,refs):
        claims.append(dict(text=text, refs=refs))

    def money(v):
        return ('−' if v<0 else '')+f'₹{abs(v):,.2f}'

    rows = {city:m.get_city_economics(city) for city in names}
    ids = {city:add(row) for city,row in rows.items()}
    for area,row in rows.items():
        if area=='Network':
            continue
        line = next((line for line in docs[0].text.splitlines() if line.startswith('| '+area+' |')), '')
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if cells[1:4] != [f'{row[0].value:,.0f}',money(row[3].value),money(row[4].value)]:
            raise h.Unavailable('City deliveries or contributions disagree with the cited table.')
    city = names[0]
    focus = city
    if kind=='scenario':
        sim = m.sensitivity(city,**delta)
        sr = add(sim)
        base = rows.get(baseline) or m.get_city_economics(baseline)
        br = ids.get(baseline) or add(base)
        claim(f'Static sensitivity for {city}. {sim[0].value:,.0f} orders ({sim[1].value:+,.0f} versus baseline). {sim[0].definition} This is not a forecast.', [sr[0],sr[1],'D1'])
        claim(f'Hypothetical contribution is {money(sim[4].value)}, or {money(sim[5].value)} per delivery. '
              f'The observed {baseline} baseline was {money(base[3].value)}, or {money(base[4].value)} per delivery.',
              [sr[4],sr[5],br[3],br[4]])
        claim(f'Variable contribution of {money(sim[2].value)} less fixed expense of {money(sim[3].value)} '
              f'leaves a {"loss" if sim[4].value<0 else "surplus" if sim[4].value>0 else "break-even result"}. '
              'Capacity constraints or additional costs could change the outcome.',[sr[2],sr[3]])
    elif kind=='decision':
        ordered = sorted(names,key=lambda c:rows[c][4].value,reverse=True)
        top,last = ordered[0],ordered[-1]
        if not all(rows[c][3].value<0 for c in names):
            raise h.Unavailable('City results conflict with the approved memo. Review the evidence first.')
        gaps = {c:add(m.get_break_even_analysis(c)) for c in names}
        claim('Optimize existing stores and pause expansion. Every city lost money after fixed expense. '
              'Ranked by contribution per delivery, '+', '.join(c+' '+money(rows[c][4].value) for c in ordered)+'.',
              [ids[c][4] for c in ordered]+['D1','D2'])
        claim(f'{top} is closest to break-even per delivery but still unprofitable. Test utilization there first. '
              f'{last} has the largest loss per delivery and needs operating attention. '
              'Use the static store-night gaps to size tests, not as demand forecasts.',
              [gaps[top][2],gaps[last][2],'D1','D2'])
        focus = top
    elif kind=='compare':
        ordered = sorted(names,key=lambda c:rows[c][metric].value,reverse=metric!=2)
        focus = ordered[0] if rows[ordered[0]][metric].value!=rows[ordered[1]][metric].value else None
        summary = ', '.join(c+' '+rows[c][metric].display().split(' · ')[1] for c in ordered)
        claim(METRICS[metric].capitalize()+': '+summary+'.', [ids[c][metric] for c in ordered]+['D1'])
        if focus and metric in (3,4) and all(rows[c][metric].value<0 for c in names):
            claim(f'{focus} loses less on this measure. All compared markets remain below break-even.',
                  [ids[c][metric] for c in ordered])
    else:
        row,r = rows[city],ids[city]
        claim(row[metric].display()+'.', [r[metric],'D2' if city=='Network' else 'D1'])
        claim(f'{city} generated {money(row[1].value)} in variable contribution. Deducting {money(row[2].value)} '
              f'of fixed night expense left {money(row[3].value)} across {row[0].value:,.0f} deliveries. '
              'Divide that result by deliveries for the average. Individual orders can differ.',r[:4])
    return facts,claims,focus


EXPLAIN = """Identify the question's intent in light of the recent discussion and explain the most relevant
finding from the supplied verified results in a single short sentence. Allowed intent values are economics,
compare, decision, scenario or unsupported. Use unsupported for unrelated or unavailable measures.
Return JSON with intent and text only. Interpret a comparison between a scenario and baseline as scenario. Use the supplied scope if applicable. Do not include numbers, spelled quantities, source names or citations.
For a scenario use conditional language. Distinguish average from individual deliveries.
If a market loses less it still loses money. Do not introduce additional claims."""



def relation(call, packet, kind, facts, claims):
    """Constrain high-risk direction claims to independently checked relations."""
    if kind == 'compare':
        refs = [r for r in claims[0]['refs'] if r.startswith('F')]
        ranked = [facts[int(ref[1:])-1] for ref in refs]
        high, low = max(ranked,key=lambda f:f.value), min(ranked,key=lambda f:f.value)
        label = high.name.split(' ',1)[1]
        first, last = high.name.split()[0],low.name.split()[0]
        if high.value==low.value:
            options = {'equal':f'The compared cities have the same {label}.'}
        else:
            options = {'ranking':f'{first} has higher {label} than {last}.'}
            if label in ('contribution per delivery','total contribution') and high.value<0:
                options['loss'] = f'{first} has the smaller loss than {last} on this measure. The gap does not imply profitability.'
        expected = first if high.value!=low.value else None
    elif kind=='decision':
        relevant = [f for f in facts if f.name.endswith('contribution per delivery')]
        best = max(relevant,key=lambda f:f.value).name.split()[0]
        worst = min(relevant,key=lambda f:f.value).name.split()[0]
        expected = best
        options = {'utilization':f'Test whether more deliveries at existing {best} stores can cover the remaining gap.',
                   'attention':f'Investigate utilization in {worst} before committing more capacity.',
                   'expansion':'Require evidence that current stores cover the nightly charge before adding capacity.'}
    else:
        expected = facts[0].name.split()[0]
        change = facts[9].value - facts[3].value
        direction = 'improve' if change>0 else 'worsen' if change<0 else 'stay unchanged'
        options = {'effect':f'Against the observed {expected} baseline, total contribution would {direction}.',
                   'assumptions':'The result depends on the assumed cost rates and available capacity.'}
        if facts[9].value<0:
            options['gap'] = 'The modeled variable contribution would still fall short of the fixed bill.'
    # Only the chosen explanation ID determines presentation. Never render provider-supplied comparisons.
    answer = call("""Interpret this question and select the best supported explanation.
Return exactly one supplied candidate JSON object unchanged. Choose unsupported for an unrelated request.
Use the latest question, even if earlier turns had different topics. Do not invent fields or values.""",
                  dict(packet,options=options,candidates=[dict(intent=kind,subject=expected,angle=k)
                       for k in options]+[dict(intent='unsupported',subject=None,angle=None)]))
    if not isinstance(answer,dict) or set(answer)!={'intent','subject','angle'}:
        return None
    if answer['intent']=='unsupported':
        raise h.Unavailable('I cannot support that request with the available launch measures.')
    if answer['intent']!=kind or answer['subject']!=expected or answer['angle'] not in options:
        return None
    return dict(text=options[answer['angle']],refs=list(dict.fromkeys(r for c in claims for r in c['refs'])),
                selected=True)


def explain(call, question, recent, kind, claims, docs, facts):
    """A rejected paraphrase cannot erase or replace the verified calculation."""
    def qualitative(text):
        return re.sub(r'[+−\-₹]?\d[\d,.]*%?', '', text)

    # Separate the writer's qualitative context from the verifier's full evidence.
    public = [dict(question=qualitative(t['question']), focus=t.get('focus'),
                   conclusion=qualitative(t['summary'][0])) for t in recent]
    signals = [qualitative(c['text']) for c in claims]
    if kind=='economics':
        signals = [facts[0].name.rsplit(' night',1)[0],
                   'Fixed expense exceeds variable contribution. Average contribution after fixed costs is negative.'
                   if facts[3].value<0 else 'Variable contribution covers fixed costs.']

    packet = dict(question=qualitative(question),recent=public,scope=kind,results=signals,
                  methodology=qualitative(facts[0].definition) if kind!='scenario' else 'Static sensitivity')
    try:
        if kind in ('decision','compare','scenario'):
            return relation(call,packet,kind,facts,claims)
        answer = call(EXPLAIN,packet)
        if not isinstance(answer,dict) or answer.get('intent') not in ('economics','compare','decision','scenario','unsupported'):
            return None
        if answer['intent']=='unsupported':
            raise h.Unavailable('I cannot support that request with the available launch measures.')
        if set(answer)!={'intent','text'} or answer['intent']!=kind:
            return None
        text = answer['text']
        if not isinstance(text,str) or re.search(r'\b(profit|made money|gains?|breaks even|above break.even|positive|surplus|covers? (?:the )?fixed)\b',text,re.I):
            return None
        refs = list(dict.fromkeys(r for c in claims for r in c['refs']))
        records = {f'F{i}':h.asdict(f) for i,f in enumerate(facts,1)}
        records.update({f'D{i}':dict(passage=d.text) for i,d in enumerate(docs,1)})
        if not h.screen(text) or re.search(
                r'\b(each|every|variable revenue|always|profitable|thousand|half|doubled|guarantee|positive|percent)\b',text,re.I):
            return None
        if re.search(r'fixed (?:expenses?|costs?) (?:are lower|fall short|are below)|variable contribution (?:exceeds|outweighs)',text,re.I):
            return None
        if any(c.lower() in text.lower() and not any(c in f.name for f in facts) for c in m.CITIES):
            return None
        draft = dict(focus=None, claims=[dict(text=text,refs=refs)])
        h.validate_draft(draft,records,dict(cities=[],tools=['city']),max_refs=len(refs))
        review = call(h.REVIEW+'\nVerify the supplementary sentence against the supplied results. '
                      'The results already answer the question. Reject reversals and overgeneralizations.',
                      dict(packet,question=question,draft=text,results=[c['text'] for c in claims],
                           sources=[d.text[:900] for d in docs]))
        if isinstance(review,dict) and set(review)=={'supported'} and review['supported'] is True:
            return dict(text=text,refs=refs)
    except (ValueError,KeyError,TypeError,AttributeError):
        return None


def _financial(question, history, call, summary=None):
    if not h.screen(question):
        return {'error':'Ask a short public analytics question without credentials, private data or code.'}
    message = social(question)
    if message:
        return dict(question=question,message=message)
    q = unicodedata.normalize('NFKC',question).lower().strip()
    recent = [a['context'] for a in history if 'context' in a][-3:]
    state = dict(summary or {})
    if recent:
        state.update(recent[-1])
    try:
        route = None if q.rstrip('?')=='why' and state.get('tools')==['city'] else resolve(q,state)
        if route is None:
            if state and not recent:
                history = [dict(context=state),*history]
            result = h.ask(question,history,call)
            if 'context' in result:
                ctx = result['context']
                ctx['pair'] = ctx['cities'] if len(ctx['cities'])==2 else []
                ctx['scenario'] = state.get('scenario')
                if ctx['tools']==['city']:
                    ctx['metric'] = selected_metric(q,state)
                if len(ctx['cities'])==1:
                    ctx['focus'] = ctx['cities'][0]
            return result
        kind,names,delta,baseline = route
        manifest = h.verify()
        docs = passages(q,kind=='decision',names)
        if any(d.version!=manifest[d.path] for d in docs):
            raise h.Unavailable('The indexed documentation has changed. Rebuild the evidence index.')
        metric = selected_metric(q,state) if kind not in ('decision','scenario') else 4
        facts,claims,focus = analysis(kind,names,delta,baseline,metric,docs)
        for c in claims:
            for ref in c['refs']:
                (facts if ref.startswith('F') else docs)[int(ref[1:])-1]
        pair = names if len(names)==2 else state.get('pair',[]) if focus in state.get('pair',[]) else []
        scenario = dict(city=names[0],changes=delta) if kind=='scenario' else state.get('scenario')
        context = dict(question=question,focus=focus,cities=names,pair=pair,scenario=scenario,
                       metric=metric,tools=[kind],summary=[c['text'][:280] for c in claims[:2]])
        result = dict(question=question,claims=claims,docs=docs,facts=facts,context=context)
        try:
            extra = explain(call,question,recent or ([state] if state else []),kind,claims,docs,facts)
            if extra:
                result['explanation'] = extra
                context['summary'].append(extra['text'])
            else:
                result['notice'] = 'Showing verified calculations only. The AI explanation did not pass validation.'
        except h.Unavailable as exc:
            if str(exc).startswith('I cannot support'):
                raise
            result['notice'] = str(exc)+' Showing verified calculations only.'
        except (OSError,TimeoutError):
            result['notice'] = 'AI connection unavailable. Showing verified calculations only.'
        return result
    except h.Unavailable as exc:
        return {'error':str(exc)}
    except (ValueError,KeyError,OSError,IndexError,ArithmeticError,StopIteration):
        return {'error':'Required aggregate data or source checks failed. I cannot verify this result.'}

def remember(summary, turn):
    """Bounded state, separate from the visible transcript. Retain distinct analytical conclusions."""
    if 'context' not in turn:
        if turn.get('error'):
            summary['pending']=turn['error'][:180]
        return
    ctx = turn['context']
    notes = dict(summary.get('conclusions',{}))
    topic = '/'.join(ctx['tools']) or 'method'
    notes.pop(topic,None)
    notes[topic] = ctx['summary'][0][:200]
    summary.clear()
    summary.update(ctx)
    summary['conclusions'] = dict(list(notes.items())[-4:])

def respond(question,history,call,summary=None,provider_state=None):
    from provider_policy import Gate
    if not h.screen(question):
        return _respond(question,history,None,summary)
    gate=Gate(call,provider_state if provider_state is not None else {})
    out=_respond(question,history,gate,summary)
    if any('forecast' in f.source.lower() for f in out.get('facts',[])):
        from capabilities import HISTORY
        out['window']=HISTORY
    if gate.problem and 'error' in out:
        # Last chance for a specialist lookup. Only use exact aggregate matches.
        from ask_data import answer
        try:
            h.verify()
            reply=answer(question)
            if 'Source ·' in reply:
                from capabilities import HISTORY
                if 'forecast' in question.lower() or 'next week' in question.lower():
                    reply=HISTORY+'\n\n'+reply
                return dict(question=question,kind='offline',offline=reply,
                            notice=str(gate.problem)+' Conversational assistance is unavailable. Showing a verified local lookup.')
        except (OSError,ValueError,KeyError,IndexError):
            pass
    if out.get('claims') and 'context' in out:
        ctx=out['context']
        ctx.setdefault('active_topic',out['kind'])
        ctx['verified_result']=out['claims'][0]['text'][:280]
        ctx['sources']=[d.id for d in out.get('docs',[])][:16]
        ctx.pop('pending',None)
    return gate.finish(question,out)


def _respond(question,history,call,summary=None):
    import analyst
    if not h.screen(question):
        return analyst.unavailable('Please use a short public question without private details, credentials or executable instructions.')
    try:
        from finance import record, Request
        out=analyst.route(question,history,call,summary,_financial,social,ALIASES)
        if out.get('claims') and 'trace' not in out:
            ctx=out.get('context',{})
            scenario=ctx.get('scenario') if out['kind']=='scenario' else None
            focus=ctx.get('focus')
            areas=ctx.get('cities',[])
            scope='All cities' if set(areas)==set(m.CITIES) else ', '.join(areas) or focus or 'Network'
            facts=out.get('facts',[])
            if scenario and len(facts)>=11:
                change=facts[9].value-facts[3].value
                out['claims'].append(dict(text='Change in total contribution versus the original baseline: '+analyst.money(change)+'.',refs=['F10','F4']))
                out['method']=facts[5].definition
            request=Request(out['kind'],scope,metric=str(ctx.get('metric',out['kind'])),
                            period=out.get('window',facts[0].period if facts else 'project documentation'),
                            parameters=tuple((scenario or {}).get('changes',{}).items()))
            record(question,out,request,ctx.get('tools') or [out['kind']],scenario or dict(scope=scope),
                   [h.asdict(f) for f in facts] or [x['text'] for x in out['claims']],None)
        return out
    except h.Unavailable as exc:
        return analyst.unavailable(str(exc))
    except TimeoutError:
        return analyst.unavailable('Provider timeout. Retry later.')
    except OSError:
        return analyst.unavailable('The network or required project file is unavailable.')
    except (KeyError,ValueError,TypeError,StopIteration,IndexError,ArithmeticError,AttributeError):
        return analyst.unavailable('I could not validate the source or model response. Please check the evidence version or retry.')
