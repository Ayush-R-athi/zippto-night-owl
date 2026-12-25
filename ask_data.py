"""Full-match aggregate questions. Never interpolate a question into code or a query."""
import re
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent / 'analysis'
WINDOW = '28 Sep–22 Nov 2026 · placement IST · night 00:00–04:00'
EXAMPLES = [
    'Which city had the worst night contribution per delivery?',
    'How many night orders occurred in Bengaluru?',
    'What was the contribution margin between 01:00 and 02:00?',
    'Did night users also order during the day?',
    "What is the forecast for next week's night orders?",
    'How did free delivery affect orders per assigned user?',
    'Which city is closest to break-even?',
    'What was the night repeat rate?',
]
UNKNOWN = 'Unavailable. Ask one of the example questions with a supported city or whole night hour.'


def money(x):
    return ('−' if x < 0 else '') + f'₹{abs(x):,.2f}'


def answer(question, data=DATA):
    if not question or not question.strip():
        return 'Enter a question or choose an example.'
    if len(question) > 220:
        return UNKNOWN
    q = ' '.join(question.lower().replace('’', "'").split()).rstrip('?.')
    if re.search(r'\b(id|ids|emails?|names?|phones?|individual|raw|records?|transactions?|addresses?)\b', q):
        return 'Private records are unavailable. Only aggregate results are supported.'
    if re.search(r'\b(cause\w*|prove\w*|why|because|incremental)\b', q):
        return 'Causality unavailable. The observed differences cannot establish cause.'
    q = re.sub(r'^(what (?:was|is|were|are) (?:the )?|show (?:me )?(?:the )?)', '', q)
    q = re.sub(r'\b(bangalore|gurgaon|bombay)\b', lambda m: {
        'bangalore': 'bengaluru', 'gurgaon': 'gurugram', 'bombay': 'mumbai'}[m[0]], q)

    def result(value, metric, source='operations.csv', period=WINDOW):
        return f'{value}\n\n{metric}\n\nSource · {source} | {period}'

    if re.fullmatch(r"(?:forecast (?:for )?next week'?s? night (?:orders|deliveries)|"
                    r"next week'?s? night (?:orders|deliveries|demand)(?: forecast)?|"
                    r"four[ -]week (?:night )?forecast)(?: in (\w+))?", q):
        path = data / 'bonus_night_forecast.csv'
        if not path.exists() or not path.stat().st_size:
            return 'Forecast unavailable.'
        fc = pd.read_csv(path)
        area = q.split(' in ')[-1] if ' in ' in q else 'network'
        rows = fc[(fc.area.str.lower() == area) & fc.forecast.notna()]
        if rows.empty:
            return 'Forecast unavailable for this area.'
        r = rows.iloc[0]
        four = q.startswith('four')
        period = '23 Nov–20 Dec 2026' if four else '23–29 Nov 2026'
        return result(f'{r.area} · {r.forecast:,.0f} night deliveries per week '
                      f'(weekly range {r.low:,.0f}–{r.high:,.0f}).',
                      'Last observed week carried forward. Range uses the largest backtest miss. '
                      'No guaranteed coverage.', path.name, period+' · IST, from launch cutoff')
    if re.fullmatch(r'(?:did|do) night (?:users|buyers|customers) (?:also )?order(?: more)? '
                    r'(?:during the day|in the daytime)(?: too)?|daytime cohort(?: comparison)?', q):
        c = pd.read_csv(data / 'bonus_daytime_cohort.csv')
        a, b = c[c.scope == 'Network'].itertuples(index=False)
        return result(f'{a.day_buyer_pct:.2f}% of night buyers also ordered by day. '
                      f'They averaged {a.orders_per_customer:.2f} daytime orders versus '
                      f'{b.orders_per_customer:.2f} for day-only buyers.',
                      'Day deliveries per launch buyer, including zero day orders. '
                      'The comparator must buy by day. Association only.', 'bonus_daytime_cohort.csv')
    if re.fullmatch(r'how did free delivery (?:affect|change) orders per assigned user|'
                    r'free delivery (?:lift|orders per assigned user|experiment)', q):
        arms = pd.read_csv(data / 'arms.csv').groupby('experiment_group').agg(
            {'assigned': 'first', 'deliveries': 'sum', 'variable': 'sum'})
        means = arms.deliveries / arms.assigned
        lift = (means.free_delivery / means.control - 1)*100
        cm = arms.variable / arms.assigned
        return result(f'Observed {lift:+.2f}% ({means.free_delivery:.5f} vs {means.control:.5f}). '
                      f'Variable contribution difference {money(cm.free_delivery-cm.control)} per user.',
                      'Night deliveries per assigned user, including non-buyers. '
                      'Randomization undocumented. No causal conclusion.', 'arms.csv')
    if q in ('night repeat rate', 'night repeat rate in the launch period'):
        report = (data.parent / 'docs' / 'PUBLIC_ANALYSIS_REPORT.md').read_text(encoding='utf8')
        value = next(line.split('|')[2].strip() for line in report.splitlines() if line.startswith('| Q8 '))
        return result(value, 'At least two night deliveries among buyers with one or more.',
                      'PUBLIC_ANALYSIS_REPORT.md · Q8')
    ops = pd.read_csv(data / 'operations.csv')
    cities = ops.groupby('city')[['variable', 'equal_cost', 'deliveries']].sum()
    margin = (cities.variable-cities.equal_cost)/cities.deliveries
    if re.fullmatch(r'(?:which city (?:had|has) the )?(?:worst|lowest) night '
                    r'(?:contribution(?: margin)?|cm) per (?:delivery|order)', q):
        return result(f'{margin.idxmin()} · {money(margin.min())} per delivery.',
                      'Lowest night contribution after store expense divided by deliveries.')
    if re.fullmatch(r'(?:which city is |city )?closest to break[ -]even', q):
        gap = 2300*cities.deliveries/cities.variable - cities.deliveries/(cities.equal_cost/2300)
        return result(f'{gap.idxmin()} · {gap.min():.2f} additional orders per store-night.',
                      'Smallest gap to static break-even at observed variable margin per order.')
    match = re.fullmatch(r'(?:how many )?night (?:orders|deliveries)(?: occurred| were there)?'
                         r'(?: in ([a-z]+))?', q)
    if match:
        city = (match[1] or 'network').title()
        if city != 'Network' and city not in cities.index:
            return 'Unknown city. Choose Bengaluru, Mumbai, Hyderabad or Gurugram.'
        n = ops.deliveries.sum() if city == 'Network' else cities.loc[city, 'deliveries']
        return result(f'{city} · {n:,} night deliveries.', 'Count of delivered orders placed at night.')
    match = re.fullmatch(r'(?:night )?(?:contribution(?: margin)?|cm) (?:between |from )?'
                         r'0?([0-3]):00(?: and | to |–|-)0?([1-4]):00(?: ist)?', q)
    if match and int(match[2]) == int(match[1])+1:
        h = ops[ops.hour == int(match[1])]
        return result(f'{int(match[1]):02}:00–{int(match[2]):02}:00 IST · '
                      f'{money(h.variable.sum()-h.equal_cost.sum())} equal hours or '
                      f'{money(h.variable.sum()-h.order_cost.sum())} order share.',
                      'Network variable contribution less one allocation. Never add these alternatives.')
    return UNKNOWN
