# Four weeks of night demand

**Use 3,538 deliveries per week as a planning baseline.** The forecast starts at the historical cutoff of 22 November 2026. All four weeks carry forward the last observation. The four-week total is 14,152 deliveries. This estimates fulfilled volume under similar operating conditions, without estimating profit or unconstrained demand.

| Week starting IST | Bengaluru | Gurugram | Hyderabad | Mumbai | Network | Network planning range |
|---|---:|---:|---:|---:|---:|---:|
| 23 Nov | 1,223 | 619 | 585 | 1,111 | 3,538 | 3,439–3,637 |
| 30 Nov | 1,223 | 619 | 585 | 1,111 | 3,538 | 3,439–3,637 |
| 7 Dec | 1,223 | 619 | 585 | 1,111 | 3,538 | 3,439–3,637 |
| 14 Dec | 1,223 | 619 | 585 | 1,111 | 3,538 | 3,439–3,637 |

City weekly ranges are Bengaluru 1,167–1,279, Gurugram 576–662, Hyderabad 541–629 and Mumbai 1,036–1,186. City points sum to the network. Each range uses its own historical errors, so endpoints need not add up.

## What changed during launch

Night deliveries were 3,946, 3,766, 3,791, 3,560, 3,538, 3,637, 3,567 and 3,538 across eight complete Monday–Sunday weeks. The opening week was highest, especially in Bengaluru and Mumbai. Gurugram peaked in week two. The largest network drop was 231 deliveries entering week four. Later demand moved within a 99-order range. All weeks were retained because eight observations cannot reliably separate outliers from a launch effect.

## Model choice

Use [delivered night orders](../analysis/operations.csv) by city only. At each cutoff after weeks 4–7, fit on that prefix and predict all remaining weeks up to lead four. Round each city prediction to whole deliveries and sum. Ten overlapping comparisons include four, three, two and one cases at leads one through four respectively.

| Method | Network MAE in orders | Network WAPE |
|---|---:|---:|
| Last observed week | 45.4 | 1.2730% |
| Exponential smoothing | 84.0 | 2.3553% |
| Linear trend | 217.8 | 6.1068% |

Smoothing starts at the first count and applies a fixed weight of 0.5 to each new week. Trend fits ordinary least squares on week index with a zero floor. MAE averages absolute errors. WAPE divides their sum by summed actuals for the same comparisons. Lowest network MAE selected the baseline across all cities. Mumbai alone favored smoothing (18.2 vs 37.4 MAE). The small sample offers little basis for tuning individual markets.

[Bonus Insights](https://zippto-night-owl-ayush-r-athi.streamlit.app/) plots actuals, one-step rolling predictions for weeks 5–8 and a shaded future band. Each band extends by the largest absolute backtest error across all leads for that series, floored at zero. This empirical stress range has no nominal coverage. It may miss structural breaks and longer-horizon risks. Model selection and evaluation share the same short history. A single four-week comparison cannot validate seasonal or holiday demand. Refresh as new weeks arrive.

[Forecast CSV](../analysis/bonus_night_forecast.csv) · [Model code](../analysis/bonus_night_forecast.py)
