# Phase 2.8 | Local conversational analyst

## Scope and intake

Read the [baseline inventory and probes](../PHASE2_6_1_REPORT.md) alongside the [Phase 2.6 design](PHASE2_6_CHATBOT_ARCHITECTURE.md). There was no separate Phase 2.6.1 record at intake. The prior code handled market comparisons and bounded scenarios. Its project-only planner lacked a broad synthesis tool and an independent educational path. It could ask for unnecessary details or reject a complete answer over a prose error.

## Request flow

1. Streamlit screens input before storing a turn. Greetings, thanks and help stay local. Input screening allows ordinary concepts such as duplicate records while still blocking credential requests, direct code and customer identifiers. This is a heuristic. Only use public questions.
2. The analyst routes explicit measures, compound requests, broader decisions, business assumptions, external facts and follow-ups. It applies known market, period and unsupported-measure checks first. A broad question drops city focus. The numbered insight list records the sections actually returned so a follow-up can address one of them.
3. For unfamiliar wording Groq can select a supported intent. Its output can request an existing tool or evidence topic. It cannot supply a new calculation, document, query or table. The general-knowledge route sends no project evidence, can include the previous general explanation and labels replies as model knowledge. The app has no current-information feed. A mixed statistics question can show an educational explanation separately from experiment evidence.
4. The earlier hybrid planner remains available for specialized questions such as hourly comparisons, forecast methods and cohort tools. The earlier economic path handles controlled comparisons, cost assumptions and scenario recall. The Groq integration still uses openai/gpt-oss-20b through the existing HTTPS client. A model response must parse as JSON. User input never executes as Python or SQL.
5. Python composes findings from the approved aggregate data and source passages. Analysts can inspect nearby references and open the source panel to see document paths, section or page, IDs, abbreviated version hashes and text. The local manifest stores full hashes. Only the AI disclosure hash changed in this phase.

## Retrieval and support

The project uses a cached NumPy LSA index with keyword overlap and section metadata. The baseline specialist path retains its existing threshold. New reporting topics map to precise sections. Each section must match a subject query, pass a score gate, carry the approved version and contain the expected evidence. Score combines 60% semantic cosine, 40% lexical cosine and up to 0.06 for heading overlap. This gate checks a known section against a curated query. It does not measure user-intent accuracy.

Ten positive probes scored at least 0.6133 and eight unrelated probes scored at most 0.5476 after the disclosure update. The selected threshold of 0.58 separates this small calibration set. These probes informed tuning and are not independent held-out validation. Responses deduplicate source objects and include as many sections as required. The overview ordinarily has seven findings backed by nine distinct passages.

| Evidence | Checks |
|---|---|
| Network | Variable less fixed equals total and total divided by deliveries agrees with the average. Reconcile formatted figures to the memo. |
| Cities | Compare operating totals with the published table. Rank contribution per delivery separately from aggregate loss and delivery volume. |
| Demand and service | Reconcile all four hours to the launch denominator and night share. Compute differences using the published rates and gross basket values. |
| Customers | Check the repeat denominator and refund definition. Match cohort averages and explain buyer selection. |
| Experiment | Rebuild both arms from weekly aggregates, retain zero-order assignments, check group sizes, frequencies, contribution means and differences against the report. Intervals and tests come from page 4 of the PDF. No statistical refit. |
| Recommendations | Require the approved decision and limitations on avoidable charges. Keep interpretation distinct from the data. |
| Sensitivity | Preserve unrounded volume, adjust unit rider cost before scaling contribution, change the fixed bill independently, then compare with observed results. The static break-even gap assumes constant unit economics. |

If a required source check fails the affected topic is withheld. Independent overview topics can still be displayed. A missing or modified manifest input blocks verification of the corpus. The legacy machine-written prose path retains per-claim reference checks and a second model review. These checks do not prove semantic entailment for arbitrary paraphrases. Single-market optional prose can be withheld while validated results remain available.

## Memory and privacy

Streamlit retains 12 visible turns, recent successful context and bounded topic summaries. The selected metric, market pair, sensitivity and insight order support follow-ups. Clear resets visible history and the summary. A refresh starts a new session. No cross-session database exists. Live QA records contain only synthetic public questions and public responses. Streamlit secrets, local reports and QA logs remain ignored.

## Reproduction

Run from the submission root in PowerShell.

```powershell
.\.qa25\Scripts\python.exe -B -m unittest discover -s tests
.\.qa25\Scripts\python.exe -B -X utf8 tests/evaluate_chat.py
.\.qa25\Scripts\python.exe -B retrieval.py
.\.qa25\Scripts\python.exe -B -m streamlit run app.py
```

The automated commands use local or simulated providers. The interactive app needs the private local configuration for conversational mode. The free-plan acknowledgement cannot verify billing or remaining quota. No paid fallback or automatic retry is configured.
