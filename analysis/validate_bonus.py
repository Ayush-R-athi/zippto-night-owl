"""External-input audit. No account-level files are written. Run without -O."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import numpy as np

import reproduce

HERE = Path(__file__).parent
START = date(2026, 9, 28)


def load(name):
    with (HERE / name).open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def verify(folder):
    db, q = reproduce.prepare(folder)
    result = reproduce.analysis(db, q)
    assert result['Q01'][0]['delivered'] == 316981
    assert round(result['Q03'][0]['night_pct'], 2) == 16.89
    night, day = result['Q06']
    assert (night['n'], day['n']) == (29343, 144383)
    assert night['variable_total'] == Decimal('1429286.5704')
    assert night['fixed_cost'] == 2060800 and night['total_cm'] == Decimal('-631513.4296')
    assert [round(x['cm_per_order'], 2) for x in (night, day)] == [-21.52, 97.17]
    control, free = result['Q12']
    assert control['assigned'] + free['assigned'] == 42000
    assert round(free['lift_pct'], 2) == 14.85
    assert round(free['variable_per_user']-control['variable_per_user'], 2) == -12.48
    # Reclassify by local timestamp independently of the SQL cohort and slot flags.
    accounts, nights, days, volume = {}, set(), defaultdict(Counter), Counter()
    sales = db.execute("""SELECT s.customer_id,s.city,signup_date,event_ist,gmv,variable_cm
                          FROM sales s JOIN customer_dimension USING(customer_id)""")
    for key, city, signup, stamp, gross, cm in sales.fetchall():
        week = (stamp.date()-START).days // 7
        assert 0 <= week < 8 and signup <= START
        assert accounts.setdefault(key, (city, signup)) == (city, signup)
        if stamp.hour < 4:
            nights.add(key)
            volume[city, week] += 1
        else:
            days[key][week] += 1
            days[key]['gmv'] += gross
            days[key]['cm'] += cm
    db.close()
    others = set(accounts)-nights
    assert others == set(days)-nights and nights.isdisjoint(others)
    assert len(nights-set(days)) == 1228 and len(nights) == 8968
    assert sum(volume.values()) == 29343
    assert sum(d[w] for d in days.values() for w in range(8)) == 144383
    assert sum(d['cm'] for d in days.values()) == day['total_cm']
    cities = sorted({city for city, _ in volume})
    rows = load('bonus_daytime_cohort.csv')
    assert len(rows) == 12
    for scope in ['Network', *cities, 'Tenure 180+']:
        means = []
        for label, group in [('Night-active', nights), ('Day-only', others)]:
            row, = [r for r in rows if r['scope'] == scope and r['cohort'] == label]
            members = [k for k in group if scope in ('Network', accounts[k][0])
                       or (scope == 'Tenure 180+' and (START-accounts[k][1]).days >= 180)]
            n = len(members)
            assert n == int(row['customers']) and n > 100
            eligible = [days[k] for k in members if k in days]
            totals = [sum(d[w] for d in eligible) for w in range(8)]
            assert totals == [int(row[f'week_{w+1}']) for w in range(8)]
            count = sum(totals)
            gross, cm = [sum(d[k] for d in eligible) for k in ('gmv', 'cm')]
            assert count == int(row['day_orders']) and len(eligible) == int(row['day_buyers'])
            assert gross == Decimal(row['day_gmv']) and cm == Decimal(row['day_cm'])
            values = [count/n, 100*len(eligible)/n, gross/n, gross/count, cm/n]
            names = ('orders_per_customer', 'day_buyer_pct', 'gmv_per_customer', 'aov', 'cm_per_customer')
            means.append(np.array(values, float))
            assert np.allclose(means[-1], [float(row[k]) for k in names], rtol=0, atol=1e-6)
            assert float(row['orders_low']) <= count/n <= float(row['orders_high'])
        for suffix, values in [('_gap', means[0]-means[1]), ('_relative_pct', 100*(means[0]/means[1]-1))]:
            for k, value in zip(names, values):
                name = k+suffix
                assert abs(float(row[name])-value) < 1e-6
                assert float(row[name+'_low']) <= value <= float(row[name+'_high'])
    forecasts = load('bonus_night_forecast.csv')
    assert len(forecasts) == 60
    for region in [*cities, 'Network']:
        subset = [r for r in forecasts if r['area'] == region]
        assert len(subset) == 12
        areas = cities if region == 'Network' else [region]
        actual = [sum(volume[c, w] for c in areas) for w in range(8)]
        assert actual == [int(r['actual']) for r in subset[:8]]
        errors = defaultdict(list)
        denom = 0
        for target in range(4, 8):
            assert int(subset[target]['one_step']) == actual[target-1]
            for cutoff in range(4, target+1):
                preds = Counter()
                for c in areas:
                    y = np.array([volume[c, w] for w in range(cutoff)])
                    weights = .5**np.arange(cutoff, 0, -1)
                    weights[0] *= 2
                    x = np.arange(cutoff)
                    beta = ((x-x.mean()) @ y) / ((x-x.mean()) @ (x-x.mean()))
                    preds['Naive'] += y[-1]
                    preds['Smooth'] += round(weights @ y)
                    preds['Trend'] += round(y.mean()+beta*(target-x.mean()))
                for name, p in preds.items():
                    errors[name].append(abs(actual[target]-p))
                denom += actual[target]
        for i, row in enumerate(subset):
            assert row['week_start'] == str(START+timedelta(weeks=i))
            assert row['model'] == 'Naive'
            for name, e in errors.items():
                assert float(row[name+'_mae']) == sum(e)/10
                assert float(row[name+'_wape_pct']) == round(100*sum(e)/denom, 4)
            if i >= 8:
                width = max(errors['Naive'])
                assert [int(row[k]) for k in ('low','forecast','high')] == [
                    max(0, actual[-1]-width), actual[-1], actual[-1]+width]
            else:
                assert not row['forecast']
        if region == 'Network':
            assert min(errors, key=lambda m: sum(errors[m])) == 'Naive'
    print('Verified mandatory controls, 12 cohort rows and 60 weekly rows from cleaned deliveries.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    verify(parser.parse_args().folder)
