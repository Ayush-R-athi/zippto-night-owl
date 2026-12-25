# Competition evidence | Night Owl

Scope covers the supplied India AI Open Round 2 analyst requirements and the twelve questions in the official v1.1 download. The competition landing page did not expose a separate full scoring rubric to anonymous visitors. These are public evidence checks, not a judging decision. “Before” refers to public revision db82f7b. Page references use the [combined report](NIGHT_OWL_REPORT.pdf).

| Requirement and deliverable | Before | Current | Public evidence | Remediation taken or still needed |
|---|---|---|---|---|
| M1 · Show cleaning counts, rules and timestamp handling | PARTIAL | PASS | Page 2 and [cleaning SQL](../analysis/clean.sql) trace 340,249 events to 316,981 deliveries. | Added count reconciliation, ID checks, city aliases, refund rules and local time conversion. |
| M2 · Calculate city and hour economics | PASS | PASS | [City and hour tables](PUBLIC_ANALYSIS_REPORT.md), page 3, [hour SQL](../analysis/hours.sql) and Explore show both allocations. | Retained existing totals and added city × week × hour detail. |
| M3 · Pair all twelve answers with executable queries | PARTIAL | PASS | Pages 5–7, [Q01–Q12](../analysis/answers.sql) and [runner](../analysis/reproduce.py). | Added executable SQL and [instructions](../README.md) for external v1.1 data. |
| M4 · Evaluate free delivery, uncertainty, balance and novelty | PARTIAL | PASS | Page 4 and the runner’s experiment function use 42,000 assignments, user intervals and early versus late changes. | Added tests of differences, bootstrap intervals and limitations on causal interpretation. |
| M5 · Filter and drill down safely | PARTIAL | PASS | [Dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/) and [filter tests](../tests/test_explore.py). | Previously only measure selection. Explore filters city, hour and week and groups by any of them. Free delivery isolates group selection to retain assigned denominators. |
| M6 · One-page CFO decision with evidence and risks | PASS | PASS | [Memo](CFO_DECISION_MEMO.md) and page 1 cover store losses, late utilization, waiver economics and pilot criteria. | Preserved approved content and verified single-page layout. |
| M7 · Disclose AI assistance, an error and human checks | PASS | PASS | [AI usage](AI_USAGE.md) and page 2 identify the whitespace error, reconstruction and owner approvals. | Preserved the distinction between automated checks and human review. |
| Bonus · Day ordering by night users | MISSING | PASS | [Cohorts](BONUS_DAYTIME_COHORT.md) and Bonus Insights | Compared launch buyers including zero daytime orders with customer bootstrap and tenure checks. |
| Bonus · Four-week night forecast | MISSING | PASS | [Forecast](BONUS_FOUR_WEEK_FORECAST.md) and Night forecast | Compared three methods at rolling origins and reported four city series and network ranges. |
| Bonus · Ask-the-data chat | MISSING | PASS | [Question guide](BONUS_ASK_THE_DATA.md) and [tests](../tests/test_ask_data.py) | Added aggregate-only answers with source labels and refusals. |

The public app exposes [128 operating summaries](../analysis/operations.csv) and [16 group summaries](../analysis/arms.csv). The smallest operating cell covers 54 deliveries. Group rows use the entire arm each week. Operating filters cannot change experiment membership. Reproduction requires the official download. No row-level dataset is included.

The [bonus report](BONUS_ANALYSIS_REPORT.md) covers the additional 12 cohort and 60 forecast rows.
