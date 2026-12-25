"""Bottom-up delivery scenarios using only aggregate launch demand."""
import csv
from datetime import date, timedelta
from pathlib import Path
from statistics import linear_regression

DATA = Path(__file__).parent
MODELS = ('Naive', 'Smooth', 'Trend')


def predict(values, model, horizon):
    if model == 'Naive':
        return values[-1]
    if model == 'Smooth':
        level = values[0]
        for value in values[1:]:
            level = (level + value) / 2
        return round(level)
    slope, intercept = linear_regression(range(len(values)), values)
    return max(0, round(intercept + slope * (len(values) + horizon - 1)))


def build():
    history = {}
    with (DATA / 'operations.csv').open(encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            history.setdefault(row['city'], [0]*8)[int(row['week'])-1] += int(row['deliveries'])
    cities = sorted(history)
    history['Network'] = list(map(sum, zip(*history.values())))
    assert len(cities) == 4 and sum(history['Network']) == 29343
    origins = [(n, h) for n in range(4, 8) for h in range(1, 9-n)]

    def point(area, model, n, h):
        return sum(predict(history[c][:n], model, h)
                   for c in (cities if area == 'Network' else [area]))

    def errors(area, model):
        return [abs(point(area, model, n, h) - history[area][n+h-1]) for n, h in origins]

    best = min(MODELS, key=lambda m: sum(errors('Network', m)))
    for area, actual in history.items():
        denominator = sum(actual[n+h-1] for n, h in origins)
        scores = {}
        for model in MODELS:
            total = sum(errors(area, model))
            scores[model+'_mae'] = total/len(origins)
            scores[model+'_wape_pct'] = round(100*total/denominator, 4)
        width = max(errors(area, best))
        for i in range(12):
            future = i >= 8
            forecast = point(area, best, 8, i-7) if future else None
            yield dict(area=area, week_start=date(2026, 9, 28)+timedelta(weeks=i),
                       actual=None if future else actual[i],
                       one_step=point(area, best, i, 1) if 4 <= i < 8 else None,
                       forecast=forecast, low=max(0, forecast-width) if future else None,
                       high=forecast+width if future else None, model=best, **scores)


if __name__ == '__main__':
    rows = list(build())
    with Path(__file__).with_suffix('.csv').open('w', newline='', encoding='utf8') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
