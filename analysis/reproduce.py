"""Reproduce the challenge from the unmodified v1.1 files. Only aggregate output leaves memory."""
import argparse
import csv
from datetime import date, timedelta
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
LAUNCH = date(2026, 9, 28)
INPUTS = ('orders', 'customers', 'stores', 'cost_rider_by_hour', 'experiment_assignment')
INPUT_HASH = '4a2d987cfccb0304fb72a577cd5a5164ff30adc983d6dd5ffa6c5cc5f09f894c'


def check(condition, message):
    if not condition:
        raise ValueError(message)


def prepare(folder):
    files = [folder / (name + '.csv') for name in INPUTS]
    costs = folder / 'cost_sheet.json'
    digest = hashlib.sha256()
    for path in files + [costs]:
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    check(digest.hexdigest() == INPUT_HASH, 'Use the original v1.1 inputs without edits')
    db = duckdb.connect(':memory:')
    db.execute("SET threads=1; SET preserve_insertion_order=true; SET temp_directory=''")
    for name, path in zip(INPUTS, files):
        db.read_csv(str(path), all_varchar=True, parallel=False).create_view(name + '_input')
    params = json.loads(costs.read_text(encoding='utf8'), parse_float=Decimal)
    db.execute("""CREATE TEMP TABLE cost_parameters AS SELECT
        ?::DECIMAL(9,4) AS gross_margin_on_goods,
        ?::DECIMAL(9,2) AS packaging_cost_per_order,
        ?::DECIMAL(9,2) AS night_store_cost_per_store_per_night_inr""",
        [params[k] for k in ('gross_margin_on_goods', 'packaging_cost_per_order',
                             'night_store_cost_per_store_per_night_inr')])
    db.execute((HERE / 'clean.sql').read_text(encoding='utf8'))
    sql = (HERE / 'answers.sql').read_text(encoding='utf8')
    setup, *parts = re.split(r'^-- (Q\d\d|Fixed|Sensitivity)$', sql, flags=re.M)
    db.execute(setup)
    db.execute((HERE / 'hours.sql').read_text(encoding='utf8'))
    return db, dict(zip(parts[::2], parts[1::2]))


def rows(db, query):
    cur = db.execute(query)
    return [dict(zip([d[0] for d in cur.description], values)) for values in cur.fetchall()]


def analysis(db, queries):
    results = {key: rows(db, query) for key, query in queries.items()}
    results['Quality'] = rows(db, """SELECT count(*) AS raw_events,
        countif(raw_city<>city) AS city_changes, countif(is_test) AS raw_tests,
        countif(occurrence=1) AS canonical, countif(occurrence=1 AND is_test) AS removed_tests,
        countif(occurrence=1 AND NOT is_test) AS retained,
        countif(occurrence=1 AND NOT is_test AND status='CANCELLED') AS cancelled,
        countif(occurrence=1 AND NOT is_test AND status='REFUNDED') AS linked_refunds FROM normalized""")
    results['Hours'] = rows(db, 'SELECT * FROM hourly_economics ORDER BY region,hr')
    results['Utilization'] = rows(db, 'SELECT * FROM utilization ORDER BY region')
    check(db.execute("""SELECT count(*) FROM sales s LEFT JOIN experiment_assignment a USING(customer_id)
        WHERE a.customer_id IS NULL OR (is_night AND delivery_fee<>if(experiment_group='free_delivery',0,25))""").fetchone()[0] == 0, 'Fee or assignment mismatch')
    check(db.execute('SELECT count(*)=count(DISTINCT customer_id) FROM users_itt').fetchone()[0],
          'Nonunique assignments')
    check(db.execute("""SELECT count(*) FROM slots""").fetchone()[0] == 3584, 'Coverage mismatch')
    return results


def inference(db):
    counts = ', '.join(f'countif(is_night AND (event_date - DATE \'2026-09-28\')//7={i})' for i in range(8))
    users = rows(db, f"""WITH activity AS (
        SELECT customer_id, countif(event_date<DATE '2026-09-28') AS pre,
        [{counts}] AS weeks FROM full_period GROUP BY customer_id
    ) SELECT u.*, DATE '2026-09-28'-c.signup_date AS tenure,
        coalesce(pre,0) AS pre, coalesce(weeks,[0,0,0,0,0,0,0,0]) AS weeks
        FROM users_itt u JOIN customer_dimension c USING(customer_id)
        LEFT JOIN activity USING(customer_id) ORDER BY customer_id""")
    return experiment(users)


def dashboard(db):
    # These are separate populations. No user data or store identifiers are exported.
    operations = rows(db, """SELECT city,1+((operating_date-DATE '2026-09-28')//7) AS week,
        hr AS hour,sum(orders) AS deliveries,sum(gross) AS gmv,sum(discounts) AS discounts,
        sum(merchandise) AS merchandise,sum(fees) AS fees,sum(rider_cost) AS rider,
        sum(pack_cost) AS packaging,sum(variable_cm) AS variable,sum(fixed_equal) AS equal_cost,
        round(fsum(fixed_numerator/fixed_denominator ORDER BY operating_date,store_id),10) AS order_cost,
        count(*) AS slots,countif(orders=0) AS empty
        FROM slots GROUP BY city,week,hr ORDER BY city,week,hr""")
    arms = rows(db, """WITH totals AS (
        SELECT experiment_group,count(*) AS assigned FROM users_itt GROUP BY experiment_group
    ) SELECT experiment_group,1+((event_date-DATE '2026-09-28')//7) AS week,
        assigned,count(*) AS deliveries,sum(variable_cm) AS variable
        FROM sales JOIN experiment_assignment USING(customer_id) JOIN totals USING(experiment_group)
        WHERE is_night GROUP BY experiment_group,week,assigned ORDER BY experiment_group,week""")
    check(len(operations) == 128 and len(arms) == 16, 'Unexpected coverage')
    check(all(x['deliveries'] >= 20 for x in operations + arms), 'Review small groups')
    return {'operations': operations, 'arms': arms}


def welch(x,y):
    from math import atan, sqrt, pi, exp, lgamma
    delta=float(x.mean()-y.mean())
    a,b=x.var(ddof=1)/len(x), y.var(ddof=1)/len(y)
    se=sqrt(a+b)
    df=(a+b)**2/(a*a/(len(x)-1)+b*b/(len(y)-1))
    check(df>1000,'small-sample inference requires review')
    z=1.95996398454
    critical=z+(z**3+z)/(4*df)+(5*z**5+16*z**3+3*z)/(96*df**2)
    nodes,weights=np.polynomial.legendre.leggauss(160)
    start=atan(abs(delta/se)/sqrt(df))
    half=(pi/2-start)/2
    scale=exp(lgamma((df+1)/2)-lgamma(df/2))/sqrt(pi)
    p=float(2*scale*half*(weights @ np.cos(start+half*(1+nodes))**(df-1)))
    check(0<=p<=1,'invalid probability')
    return {'difference':delta,'lo':delta-critical*se,'hi':delta+critical*se,'p':p}


def experiment(users):
    rng=np.random.default_rng(584)
    arms=[[u for u in users if u['experiment_group']==g] for g in ('free_delivery','control')]
    def matrix(arm):
        return np.array([[u['n'],u['n']>0,u['gross'],u['contribution'],u['pre'],u['tenure'],*u['weeks']] for u in arm],float)
    t,c=map(matrix,arms)
    stats=[]
    for i,k in enumerate(('orders/user','conversion (pp)','GMV/user','variable CM/user','prelaunch orders/user','signup age (days)')):
        scale=100 if i==1 else 1
        x,y=t[:,i]*scale,c[:,i]*scale
        stats.append(dict(metric=k,treatment=float(x.mean()),control=float(y.mean()),**welch(x,y)))
    # Each draw selects complete customers, including all their orders and non-orders.
    def bootstrap(a):
        totals=[]
        for _ in range(100):
            ix=rng.integers(0,len(a),size=(30,len(a)))
            totals.append(a[ix,:3].sum(axis=1))
        n,active,gross=np.vstack(totals).T
        check(np.all(active>0),'undefined bootstrap ratios')
        return n/len(a),n/active,gross/n
    tn,tf,ta=bootstrap(t)
    cn,cf,ca=bootstrap(c)
    intervals=[]
    for label,values in [('orders/user lift (%)',(tn/cn-1)*100),('frequency difference',tf-cf),('AOV difference',ta-ca)]:
        lo,hi=np.quantile(values,[.025,.975])
        intervals.append(dict(metric=label,lo=float(lo),hi=float(hi)))
    detail=[]
    for city in sorted({u['city'] for u in users}):
        x,y=[np.array([u['n'] for u in arm if u['city']==city],float) for arm in arms]
        detail.append(dict(segment=city,t_users=len(x),c_users=len(y),t_mean=float(x.mean()),c_mean=float(y.mean()),**welch(x,y)))
    for w in range(8):
        x,y=t[:,6+w],c[:,6+w]
        detail.append(dict(segment=str(LAUNCH+timedelta(days=w*7)),t_users=len(t),c_users=len(c),
                           t_mean=float(x.mean()),c_mean=float(y.mean()),**welch(x,y)))
    # Paired within-user early versus late changes, compared between arms.
    def change(a):
        return a[:,10:14].sum(axis=1)-a[:,6:10].sum(axis=1)
    stats.append(dict(metric='last four minus first four orders/user',treatment=float(change(t).mean()),
                      control=float(change(c).mean()),**welch(change(t),change(c))))
    return {'Welch':stats,'Bootstrap':intervals,'Exploratory':detail}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--dashboard', action='store_true', help='Print only aggregate dashboard tables as CSV')
    parser.add_argument('--inference', action='store_true', help='Include user-level resampling summaries')
    args = parser.parse_args()
    db, queries = prepare(args.folder)
    result = analysis(db, queries)
    if args.dashboard:
        for name, records in dashboard(db).items():
            print(name)
            writer = csv.DictWriter(sys.stdout, fieldnames=records[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
    else:
        if args.inference:
            result['Experiment'] = inference(db)
        print(json.dumps(result, default=str, indent=2))
    db.close()


if __name__ == '__main__':
    main()
