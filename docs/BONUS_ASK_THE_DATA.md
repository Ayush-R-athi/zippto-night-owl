# Ask-the-Data

Open **Bonus Insights → Ask-the-Data** in the [dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/). Choose **Ask example** or enter a supported question. Each question stands alone. Successful replies include a metric, source and period. The five most recent exchanges are held in session state. Avoid entering personal information.

| Try asking | Aggregate source and definition |
|---|---|
| Which city had the worst night contribution per delivery? | Operations, contribution after store expense divided by deliveries |
| How many night orders occurred in Bengaluru? | Operations, delivered placements from midnight to 04:00 IST |
| What was the contribution margin between 01:00 and 02:00? | Operations, network totals under each of two alternative allocations |
| Did night users also order during the day? | Cohorts, participation and daytime orders per launch buyer |
| What is the forecast for next week's night orders? | Forecast, week of 23 November 2026 relative to the dataset cutoff |
| How did free delivery affect orders per assigned user? | Arm totals, observed frequency and contribution differences with non-buyers included |
| Which city is closest to break-even? | Operations, smallest gap to static orders per store-night |
| What was the night repeat rate? | Report Q8, repeat buyers divided by active night buyers |

The [router](../ask_data.py) normalizes text and matches whole questions against an allowlist. It supports city substitutions and single whole night hours. It reads only bundled aggregates and runs no user-supplied code, SQL, external model or paid API. The rest of the dashboard’s filters do not change answers. Unsupported wording, unknown locations, private records and causal requests receive no inferred figures. Missing forecast data returns an unavailable message.

[Regression tests](../tests/test_ask_data.py)
