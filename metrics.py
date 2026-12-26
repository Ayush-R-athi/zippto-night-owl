"""Only public aggregate files. No database connection or dynamic execution."""
from dataclasses import dataclass
from decimal import Decimal as D
import csv
import re

from retrieval import ROOT, TABLES, index, verify

CITIES = ('Bengaluru', 'Gurugram', 'Hyderabad', 'Mumbai')
WINDOW = '28 Sep–22 Nov 2026 IST'
OPS = TABLES[0]
KPI = 'PUBLIC_ANALYSIS_REPORT.md — Twelve KPI answers'
LIMIT = 'Specified costs only. Fixed allocations do not measure avoidable costs.'
METHOD = '22% × (gross GMV − discounts), plus fees less rider and packaging. Deduct one store charge per eligible night.'


@dataclass(frozen=True)
class Fact:
    name: str
    value: float
    unit: str
    definition: str
    source: str
    limitation: str
    period: str = WINDOW

    def display(self):
        number = f'{abs(self.value):,.2f}' if self.unit != 'orders' and self.unit != 'users' else f'{abs(self.value):,.0f}'
        return self.name+' · '+('−' if self.value < 0 else '') + (
            '₹'+number if self.unit == 'INR' else number+' '+self.unit)


def read(name):
    if name not in TABLES:
        raise ValueError('Source')
    with (ROOT/'analysis'/name).open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def market(city):
    if city not in (*CITIES, 'Network'):
        raise ValueError('City')
    return city


def ops(city, hour=None):
    market(city)
    if hour is not None and (type(hour) is not int or hour not in range(4)):
        raise ValueError('Hour')
    rows = [r for r in read(OPS) if (city == 'Network' or r['city'] == city)
            and (hour is None or int(r['hour']) == hour)]
    return {k: sum(D(r[k]) for r in rows) for k in ('variable','deliveries','equal_cost','order_cost')}


def get_city_economics(city):
    a = ops(city)
    n, v, f = a['deliveries'], a['variable'], a['equal_cost']
    return [Fact(city+' '+metric, float(x), unit, METHOD, OPS, LIMIT) for metric, x, unit in (
        ('night deliveries', n, 'orders'), ('variable contribution', v, 'INR'),
        ('fixed expense', f, 'INR'), ('total contribution', v-f, 'INR'),
        ('contribution per delivery', (v-f)/n, 'INR'))]


def compare_cities(city_a, city_b):
    if city_a == city_b or 'Network' in (city_a, city_b):
        raise ValueError('Select two distinct cities')
    return get_city_economics(city_a)+get_city_economics(city_b)


def kpi(n):
    doc = (ROOT/'docs/PUBLIC_ANALYSIS_REPORT.md').read_text('utf8')
    return next(line.split('|')[2].strip() for line in doc.splitlines() if line.startswith(f'| Q{n} '))


def get_quality():
    return [Fact(label, int(re.search(r'[0-9,]+', kpi(n))[0].replace(',', '')), 'rows',
                 definition, KPI+f' Q{n}', 'Full release, not the launch denominator.',
                 'v1.1 full release' if n!=1 else '3 Aug–22 Nov 2026 IST')
            for n,label,definition in [(1,'Delivered orders','Cleaned deliveries across sixteen weeks.'),
                (10,'Duplicate copies','Surplus copies before test exclusions.'),
                (11,'UTC rows','Legacy UTC timestamps in raw events.')]]


def get_network_kpis():
    return get_city_economics('Network') + [
        Fact('Night share', float(kpi(3).split()[-1].strip('%.')), '%',
             'Night deliveries divided by launch deliveries.', KPI+' Q3', 'Launch window only.'),
        Fact('Day contribution per delivery', float(re.search(r'day ₹(\d+\.\d+)', kpi(6))[1]), 'INR', 'Day variable margin per delivery.',
             KPI+' Q6', 'No night-store cost for day deliveries.')]


def get_hourly_economics(city, hour):
    if hour is None:
        raise ValueError('Specify one hour')
    a = ops(city, hour)
    return [Fact(f'{city} {hour:02}:00–{hour+1:02}:00 {metric}', float(x), 'INR',
                 'Placement IST. Each allocation splits the same fixed cost once.', OPS, LIMIT)
            for metric, x in [('variable', a['variable']), ('after equal hours', a['variable']-a['equal_cost']),
                              ('after order share', a['variable']-a['order_cost'])]]


def get_break_even_analysis(city):
    a = ops(city)
    n = a['deliveries']
    required = D(2300)*n/a['variable']
    actual = D(2300)*n/a['equal_cost']
    return [Fact(city+' '+m, float(x), 'orders/store-night',
                 'Static threshold = ₹2,300 / variable contribution per order. Gap = threshold less actual.',
                 OPS, 'Assumes constant mix and costs. Capacity unproven.')
            for m, x in [('observed', actual), ('static break-even', required), ('additional needed', required-actual)]]


def get_experiment_results():
    rows = read(TABLES[1])
    def means(arm):
        part = [r for r in rows if r['experiment_group'] == arm]
        n = int(part[0]['assigned'])
        return n, sum(int(r['deliveries']) for r in part)/n, sum(float(r['variable']) for r in part)/n
    n, t, tv = means('free_delivery')
    m, c, cv = means('control')
    if not c:
        raise ValueError('Undefined lift')
    note = 'Signup imbalance, undocumented randomization and a narrowing gap limit causal interpretation.'
    result = [Fact(k, x, u, 'Free delivery versus control, retaining assigned non-buyers.',
                   TABLES[1], note) for k,x,u in [('Assigned', n+m,'users'),
                   ('Observed orders/user lift',100*(t/c-1),'%'), ('Variable difference/user',tv-cv,'INR')]]
    page = ' '.join(next(d.text for d in index().docs if d.page == 4).split())
    limits = re.search(r'95% interval \+([\d.]+)% to \+([\d.]+)%', page)
    for i, label in enumerate(('lower', 'upper'), 1):
        result.append(Fact('Order lift 95% '+label, float(limits[i]), '%',
                           'Percentile bootstrap within arms, resampling users.',
                           'NIGHT_OWL_REPORT.pdf — Page 4', note))
    return result


def get_daytime_cohort_results(city):
    rows = [r for r in read(TABLES[2]) if r['scope'] == market(city)]
    return [Fact(city+' '+r['cohort']+' '+label, float(r[key]), unit,
                 'Day placements per launch buyer, including those with zero by day.', TABLES[2],
                 'Day-only buyers must buy by day. Association only.')
            for r in rows for label,key,unit in [('day orders/customer','orders_per_customer','orders/customer'),
                                                  ('day contribution/customer','cm_per_customer','INR')]]


def get_night_forecast(city):
    row = next(r for r in read(TABLES[3]) if r['area']==market(city) and r['forecast'])
    return [Fact(city+' weekly '+key, int(row[key]), 'orders',
                 'Carry forward the last observed week. Range uses the largest backtest miss.',
                 TABLES[3], 'Eight historical weeks. No guaranteed coverage or profit projection.',
                 '23 Nov–20 Dec 2026 IST') for key in ('forecast','low','high')]


def get_repeat_rate():
    return [Fact('Night repeat rate', float(kpi(8).split()[-1].strip('%.')), '%',
                 'At least two night deliveries among active night buyers.', KPI+' Q8', 'Excludes non-buyers.')]


def get_refund_metrics():
    return [Fact(t+' refund rate', float(x), '%', 'Refunded GMV / gross GMV by original placement.',
                 KPI+' Q9', 'Refund funding uncertain.') for t,x in zip(('Night','Day'),re.findall(r'([\d.]+)%',kpi(9)))]


def weeks(city):
    rows = [r for r in read(OPS) if market(city) == 'Network' or r['city']==city]
    return [Fact(city+' night deliveries',sum(int(r['deliveries']) for r in rows if
                 (int(r['week'])<=4)==early),'orders','Four Monday–Sunday weeks by placement.',
                 OPS,'Descriptive volume only.', period)
            for early,period in [(True,'28 Sep–25 Oct 2026 IST'),(False,'26 Oct–22 Nov 2026 IST')]]


def scenario(city, pct):
    if type(pct) not in (float,int) or not -50 <= pct <= 100:
        raise ValueError('Scenario')
    a = ops(city)
    value = a['variable']*(1+D(str(pct))/100)-a['equal_cost']
    return [Fact(f'{city} hypothetical night contribution ({pct:+g}% orders)',float(value),'INR',
                 'Scale variable contribution by the volume change and keep store charges fixed.',
                 OPS,'Static scenario only. No change in mix, capacity, rates or unit costs.')]


TOOLS = {'quality':get_quality, 'network': get_network_kpis, 'city': get_city_economics, 'hour': get_hourly_economics,
         'break_even': get_break_even_analysis, 'experiment': get_experiment_results,
         'cohort': get_daytime_cohort_results, 'forecast': get_night_forecast,
         'repeat': get_repeat_rate, 'refund': get_refund_metrics, 'weeks': weeks, 'scenario': scenario}
GLOBAL = {'quality','network','experiment','repeat','refund'}


def execute(plan):
    verify()
    result = []
    for tool in plan['tools']:
        fn = TOOLS[tool]
        if tool in GLOBAL:
            result.extend(fn())
            continue
        for area in plan['cities'] or ['Network']:
            extra = [plan['hour']] if tool=='hour' else [plan['pct']] if tool=='scenario' else []
            result.extend(fn(area, *extra))
    if len(result)>40:
        raise ValueError('Narrow the request')
    return result


def get_metric_definition(metric_name):
    """Definitions travel with the actual measure and its provenance."""
    options = {'contribution': get_network_kpis, 'repeat': get_repeat_rate,
               'refund': get_refund_metrics, 'lift': get_experiment_results}
    if metric_name not in options:
        raise ValueError('Unknown metric')
    return options[metric_name]()

def sensitivity(city, orders=0, fixed=0, rider=0):
    """Apply independent percentage changes to volume, fixed bill and rider rate."""
    verify()
    if any(type(x) not in (int, float) or not -50 <= x <= 100 for x in (orders, fixed, rider)):
        raise ValueError('Percentage outside the supported range')
    a = ops(city)
    scale, bill, rate = [1+D(str(p))/100 for p in (orders, fixed, rider)]
    rider_cost = sum(D(row['rider']) for row in read(OPS) if city == 'Network' or row['city'] == city)
    n = a['deliveries']*scale
    v = (a['variable']-rider_cost*(rate-1))*scale
    f = a['equal_cost']*bill
    note = ('Static sensitivity, not a forecast or guarantee. Constant mix and unit economics except '
            'specified changes. No extra capacity, store or operating costs. Actual constraints may change results.')
    method = (f'Orders {orders:+g}%, fixed expense {fixed:+g}%, rider cost per order {rider:+g}%. '
              'Scale variable contribution with volume after adjusting the rider rate. '
              'Use unrounded volume for calculations and display nearest whole orders.')
    return [Fact(f'{city} hypothetical {name}',float(value),unit,method,OPS,note)
            for name,value,unit in [('orders',n,'orders'),('incremental orders',n-a['deliveries'],'orders'),
                                    ('variable contribution',v,'INR'),('fixed expense',f,'INR'),
                                    ('total contribution',v-f,'INR'),('contribution per delivery',(v-f)/n,'INR')]]
