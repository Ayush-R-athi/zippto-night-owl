# Ask-the-Data | Local configuration and evaluation

**Local candidate only.** The public site still uses the Phase 2.4 deterministic lookup. The new interface lives under Bonus Insights → Ask-the-Data. With no verified key, it displays a warning and offers only the original lookup. No model runs in that mode.

## Setup

Use Python 3.12 from the repository root. In Windows PowerShell, run

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -B retrieval.py
.\.venv\Scripts\python -B -m unittest discover -s tests
.\.venv\Scripts\python -B -m streamlit run app.py --server.address 127.0.0.1
```

The retrieval command verifies the reviewed input hashes and builds the in-memory index. Streamlit builds its own copy on demand. Restart the server after a reviewed evidence change. Inspect source differences and update only the corresponding SHA-256 entries in evidence_manifest.json after approval. Text files use LF normalization. No vector archive is loaded.

For a future authorized preview, first check [Groq limits](https://console.groq.com/docs/rate-limits), account billing and [data controls](https://console.groq.com/docs/your-data). Use a dedicated free organization with paid usage disabled. Only after confirming this, add the following two fields privately in the ignored local file `.streamlit/secrets.toml` or the preview app’s [Streamlit Secrets settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).

```toml
LLM_API_KEY = "<replace privately>"
LLM_FREE_PLAN_CONFIRMED = true
```

Never enter keys in chat, code, Git, screenshots or logs. Remove the confirmation if the plan changes. A flag records operator confirmation and cannot inspect the provider’s billing plan. No paid fallback is configured. If free access ends, disable the integration and request a new decision.

## Example review

Ask which market has the weakest night margin per order, follow with “Why?” and “Compare it with Bengaluru.” Verify Hyderabad at −₹52.14 versus Bengaluru at −₹1.77. Ask for the consequence of 15% higher night volume. A fixed-mix, fixed-store-cost scenario still loses ₹417,120.44. Check the evidence panel, periods and source passages. Test refusal of private data requests. Clear history after the check.

Only a configured session calls Groq. Screened input, up to three successful prior turns and relevant public evidence may leave the app. Do not send sensitive information. Five turns remain in session memory. A manual retry repeats a request. No prompt is intentionally logged by this code. Provider processing and retention terms apply. Use [architecture notes](PHASE2_5_ARCHITECTURE.md) before any deployment.

## Known constraints

The English index is small. Some paraphrases, mixed intents and follow-ups may be refused or misinterpreted. Scope is fixed to the published windows, single placement hours and supported markets. The model may request multiple tools, with up to four operation types and forty evidence rows. Static order scenarios require an explicit signed change between −50% and +100%. Ranking questions can be limited by response size. Three API calls may exhaust shared quota quickly. Missing inputs, rejected plans, unverifiable claims, network timeouts and rate limits are surfaced without raw API errors. Model-based review is fallible.

## Original offline lookup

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
