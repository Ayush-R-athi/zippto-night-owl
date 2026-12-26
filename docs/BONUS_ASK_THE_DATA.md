# Ask-the-Data | Local configuration and evaluation

Open **Bonus Insights > Ask-the-Data** in the [AI-enabled dashboard](https://zippto-night-owl-preview.streamlit.app/) for assisted explanations. Without a configured provider, the dashboard offers local calculations, dataset guidance and the original lookup. Use Clear chat to reset the conversation.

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

Before enabling AI, first check [Groq limits](https://console.groq.com/docs/rate-limits), account billing and [data controls](https://console.groq.com/docs/your-data). Use a dedicated free organization with paid usage disabled. Only after confirming this, add the following two fields privately in the ignored local file `.streamlit/secrets.toml` or the app’s [Streamlit Secrets settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).

```toml
LLM_API_KEY = "<replace privately>"
LLM_FREE_PLAN_CONFIRMED = true
```

Never enter keys in chat, code, Git, screenshots or logs. Remove the confirmation if the plan changes. A flag records operator confirmation and cannot inspect the provider’s billing plan. No paid fallback is configured. If free access ends, disable the integration and request a new decision.

## Example review

Ask which market has the weakest night margin per order, follow with “Why?” and “Compare it with Bengaluru.” Verify Hyderabad at −₹52.14 versus Bengaluru at −₹1.77. Ask for the consequence of 15% higher night volume. A fixed-mix, fixed-store-cost scenario still loses ₹417,120.44. Check the evidence panel, periods and source passages. Test refusal of private data requests. Clear history after the check.

Only a configured session can call Groq. Screened input, selected context and relevant public evidence may leave the app. Keep personal and sensitive information out of chat. The app keeps up to twelve recent exchanges and a bounded summary in session memory. Provider processing and retention terms apply.

## Known constraints

Some paraphrases and mixed intents may be misunderstood. The evidence covers a fixed historical period. Static scenarios hold other assumptions constant. Provider limits and network failures can interrupt explanations. Check cited sources before using a result. See the [analyst design](PHASE2_8_CHATBOT_ARCHITECTURE.md).

## Original offline lookup

The original lookup handles standalone questions in the [dashboard](https://zippto-night-owl-preview.streamlit.app/) when AI is unavailable. The conversational tools also support follow-ups.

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
