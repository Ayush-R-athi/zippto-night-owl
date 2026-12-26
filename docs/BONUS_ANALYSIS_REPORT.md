# Bonus Insights | What changes the operating decision?

**Keep the approved recommendation to optimize existing stores and pause expansion.** The new evidence gives no reason to assume that night buyers generate incremental daytime revenue or that rising volume will absorb the nightly bill.

## Daytime behavior

Across the same eight launch weeks, 8,968 night buyers placed 3.44 daytime orders each versus 3.97 among 28,612 day-only buyers. The difference was −0.529 orders (−13.34%, customer bootstrap 95% interval for the absolute gap −0.597 to −0.460). Daytime contribution per buyer was ₹333.88 versus ₹385.71. Each city showed the same direction, including when the network comparison was restricted to longer-tenure buyers.

The day-only definition guarantees a daytime order while 1,228 night buyers had none. That selection rule limits interpretation. A controlled pilot should measure total contribution across hours before assigning incremental value to late-night access. [Cohort evidence and weekly results](BONUS_DAYTIME_COHORT.md)

## Demand planning

The network’s last week predicted subsequent weeks better in rolling backtests than smoothing or trend. Mean absolute errors were 45.4, 84.0 and 217.8 orders respectively. Carrying the latest city counts forward gives 3,538 deliveries each week from 23 November through 20 December 2026. The weekly stress range of 3,439–3,637 reflects past misses only. Ten overlapping comparisons include just one four-week lead. Avoid staffing commitments that depend on this range holding. [City forecasts and backtest](BONUS_FOUR_WEEK_FORECAST.md)

## Exploring the evidence

Use [Bonus Insights](https://zippto-night-owl-ayush-r-athi.streamlit.app/) to compare cohorts, inspect the shaded forecast and [ask supported questions](BONUS_ASK_THE_DATA.md). The deterministic router cites aggregate sources, rejects unsupported requests and cannot establish causality.

## Reproduction and checks

Start with the [official inputs and analysis environment](../README.md) and the same PowerShell source variable. The first two commands refresh only the bonus CSVs. The third audits them without writing individual records.

```powershell
.\.analysis-env\Scripts\python -B analysis/bonus_daytime_cohort.py "$source"
.\.analysis-env\Scripts\python -B analysis/bonus_night_forecast.py
.\.analysis-env\Scripts\python -B analysis/validate_bonus.py "$source"
```

The [validator](../analysis/validate_bonus.py) shares the approved cleaning layer, then rebuilds group membership and weekly demand from placement timestamps. It reconciled 144,383 daytime plus 29,343 night deliveries to 173,726, retained zero-day accounts and independently recalculated forecast errors using historical prefixes. Repeating both generators reproduced all 12 cohort and 60 forecast rows, including intervals. Eight dashboard and router tests passed, covering mandatory controls, filters, example answers and refusals. These are internal checks. See [input readiness](BONUS_DATA_READINESS.md) for limits.

## Historical Phase 2.5 design | Hybrid Ask-the-Data

The following describes the original prototype. See the [current guide](BONUS_ASK_THE_DATA.md) for conversational tools and provider fallback.

The existing bonus findings stand. The original prototype used Groq `openai/gpt-oss-20b` for JSON planning, qualitative explanation and a separate support check. The operator must confirm an unbilled plan. Each completed prototype turn used three requests subject to shared [free limits](https://console.groq.com/docs/rate-limits). Paid fallback is disabled.

The local LSA embedding uses TF-IDF, topic expansion and truncated SVD. NumPy searches a small cosine index with lexical reranking and topic filters. The seven PDF pages and eight Markdown sources cover finance, the memo, the bonus reports, input readiness, requirements and AI disclosure. A source hash, page or heading and passage ID accompany each result. Only the documentation allowlist and four aggregate files are eligible.

Python reads the published measures, validates city, hour and scenario scope, and supplies financial arithmetic. Claims cite document and fact IDs. The interface resolves these to real sections, values and periods. Input screening, bounded context, a fixed HTTPS endpoint, checked IDs and a second model review reduce risks. Neither model decisions nor automated support checks are infallible.

Local evaluation covered seven targeted top-ranked retrieval cases, all fifteen approved controls, mock conversations, refusals, unavailable evidence, timeouts, retries and the keyless interface. No live model accuracy, privacy guarantee or production availability is implied. See the [configuration guide](BONUS_ASK_THE_DATA.md) and [technical review](PHASE2_5_ARCHITECTURE.md).
