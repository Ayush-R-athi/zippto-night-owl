"""Run from the repository root with the external v1.1 folder as argument."""
import argparse
import csv
from pathlib import Path

import numpy as np

import reproduce

OUTPUT = Path(__file__).with_suffix(".csv")
METRICS = ["orders_per_customer", "day_buyer_pct", "gmv_per_customer", "aov", "cm_per_customer"]


def metrics(totals, n):
    orders, buyers, gmv, cm = totals.T
    return np.column_stack((orders/n, 100*buyers/n, gmv/n, gmv/orders, cm/n))


def sample(matrix, rng):
    # A draw resamples whole accounts. Derive basket value from sums, not mean user AOV.
    n = len(matrix)
    draws = []
    for _ in range(100):
        ix = rng.integers(n, size=(20, n))
        draws.append(matrix[ix].sum(axis=1))
    return metrics(np.vstack(draws), n)


def summarize(scope, groups, rng):
    output, estimates, draws = [], [], []
    for label, matrix in zip(("Night-active", "Day-only"), groups):
        n = len(matrix)
        assert n >= 100
        totals = matrix.sum(axis=0)
        estimate = metrics(totals, n)[0]
        row = dict(scope=scope, cohort=label, customers=n, day_orders=int(totals[0]),
                   day_buyers=int(totals[1]), day_gmv=round(totals[2], 2), day_cm=round(totals[3], 4))
        row.update(zip(METRICS, estimate))
        draws.append(sample(matrix, rng))
        estimates.append(estimate)
        output.append(row)
    for kind, fn in [('gap', lambda x, y: x-y), ('relative_pct', lambda x, y: 100*(x/y-1))]:
        point = fn(*estimates)
        lo, hi = np.quantile(fn(*draws), [.025, .975], axis=0)
        for i, name in enumerate(METRICS):
            for row in output:
                for suffix, value in zip(('', '_low', '_high'), (point[i], lo[i], hi[i])):
                    row[name+'_'+kind+suffix] = value
    for row, dist in zip(output, draws):
        row['orders_low'], row['orders_high'] = np.quantile(dist[:, 0], [.025, .975])
        yield {k: round(float(x), 6) if isinstance(x, np.floating) else x for k, x in row.items()}


def build(folder):
    db, _ = reproduce.prepare(folder)
    weekly = ','.join(f"countif(not is_night and (event_date-date '2026-09-28')//7={i})"
                      for i in range(8))
    records = db.execute(f"""
        SELECT customer_id, c.city, signup_date <= DATE '2026-09-28' - 180,
               bool_or(is_night), countif(not is_night), countif(not is_night)>0,
               sum(if(is_night,0,gmv)), sum(if(is_night,0,variable_cm)), {weekly}
        FROM sales JOIN customer_dimension c USING(customer_id)
        GROUP BY customer_id,c.city,signup_date ORDER BY customer_id
    """).fetchall()
    db.close()
    assert len(records) == 37580
    rng = np.random.default_rng(2401)
    for scope in ['Network', *sorted({u[1] for u in records}), 'Tenure 180+']:
        members = [u for u in records if scope == 'Network' or u[1] == scope
                   or (scope == 'Tenure 180+' and u[2])]
        arrays = [np.array([u[4:] for u in members if u[3] == night], dtype=float)
                  for night in (True, False)]
        for row, values in zip(summarize(scope, [a[:, :4] for a in arrays], rng), arrays):
            row.update({f'week_{i+1}': int(x) for i, x in enumerate(values[:, 4:].sum(axis=0))})
            yield row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    results = list(build(parser.parse_args().folder))
    with OUTPUT.open('w', newline='', encoding='utf8') as stream:
        writer = csv.DictWriter(stream, fieldnames=results[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
