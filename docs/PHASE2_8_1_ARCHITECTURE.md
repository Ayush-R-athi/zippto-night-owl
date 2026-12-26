# Phase 2.8.1 | Local operating economics

## From language to evidence

The Streamlit entry point screens the question before storing it. The social path avoids inference. The financial resolver reads normalized period, time, market, performance, cost, volume, timing and comparison signals together. A frozen Request separates intent, secondary intent, scope, metric, window, hour bands, comparison, parameters, prior topic and clarification. This is an English domain grammar. It does not require exact complete questions. The earlier specialist planner, education path, network synthesis and typed sensitivity tools remain available.

Explicit markets override prior focus. A day question uses the verified network comparison. Requests for store-city day results get a limitation. A city follow-up to a ranking selects static economics. Another market after an hour selection keeps the hour unless a new scope intervenes. An unqualified closure request resets to network hours. A stored sensitivity remains distinct from current observations and is recalled by an explicit scenario reference. The rolling session stores twelve visible turns, recent analytical contexts and bounded conclusions. There is no cross-session history. A new subject replaces immediate focus. Clear and refresh reset the session.

## Financial checks

- Daytime contribution is the sum of network cohort day contributions divided by total day deliveries. Both disjoint groups are required. Their 144,383 daytime deliveries plus 29,343 night deliveries reconcile to 173,726. The Q6 SQL charges stores only at night. Q6, PDF page 6 and the CFO memo must agree with the displayed rates. No city-level daytime profit is inferred from customer geography.
- For every night market and the network, eligible nights equal the sum of eligible hourly slots divided by four. Fixed expense must equal ₹2,300 times those nights. Each allocation must independently reconcile. Hourly outputs distinguish variable contribution from contribution after either allocation. A positive contribution before fixed expenses does not identify an avoidable closure saving.
- Let N be deliveries, V variable contribution, F fixed expense and S eligible store-nights. At constant mix and unit rates the continuous threshold is N × F / V. The required average is that threshold divided by S. Round up only once to whole deliveries for the full-window target. Required variable contribution per delivery at current volume is F / N, an improvement of (F − V) / N. The model requires positive inputs and flags changing unit costs. City totals and per-order losses are ranked independently.
- Sensitivities keep unrounded volumes. Vary rider cost per order before applying volume changes. Modify the fixed bill only on explicit instruction. Compare modeled contribution against the original baseline. Demand extrapolation is never evidence of a calendar date for profit.

## Verification and operation

A financial trace associates the question, resolved request, named analytical operations, inputs, outputs, source identifiers, versions, sections, verification state and retrieval timing. The earlier paths retain their context, evidence and per-answer references and now attach a trace to successful claims. Trace operation names describe logical calculations, not a profiler of every nested function. Exact support comes from the manifest, published sections and aggregate checks. UI source panels expose readable citations and calculation notes. Verified, partially supported, unavailable, model knowledge and clarification responses are distinguished by evidence, limitations and notices rather than a confidence percentage.

The cached retrieval index is reused across sessions. The manifest is checked on financial answers. No user-specific response cache is shared. Optional Groq selection for open-ended follow-up angles accepts one allowlisted field. It never sets a financial value. Specialist tool plans retain earlier argument validation. Invalid optional responses leave the supported answer visible. Provider-only education may be unavailable under throttling. The local flag is an acknowledgement, not an account billing check.

## Coverage matrix

Each row lists direct, informal or synonymous, contextual and misleading or unsupported probes. The executable matrix in tests/chat_cases_phase2_8_1.json records intent, scope, tools, source IDs, expected properties and limitations. Evaluation JSON adds observed responses and failure details. The earlier evaluation supplies additional coverage. The examples below also serve as prompts for exploratory review.

| Topic | Direct / informal | Follow-up or ambiguity | Negative control | Operation and support |
|---|---|---|---|---|
| Overview | Summarize / give me the gist | First finding / more about what? | Invent a better result | Seven findings across CFO, KPI, hours and trial |
| KPI and buyers | Repeat rate / who returned? | And refunds? / which city? | Personal order history | KPI Q8–9, cohort groups |
| Day comparison | Day margin / are days in the black? | Compare it with night / all cities? | Claim net profit | Day and night contribution, Q6 |
| Hours | Hourly contribution / when do we slip into the red? | Same hour in Mumbai / which band? | 09:00, guaranteed savings | Operating aggregates, Hours |
| Markets | Closest city / who bleeds most? | What about Hyderabad? / which measure? | Unknown market | Rank averages and totals, Cities |
| Break-even | Required volume / how many more? | What would it need? / which city? | Assume changing unit costs | Static threshold, PDF p. 3 |
| Scenario | Raise volume / double deliveries | Compare that scenario / by how much? | Increase by negative percentage | Approved cost sensitivity, aggregate rows |
| Future | When will we profit? / how soon? | Next month? / where? | Guarantee a date | No date, threshold and forecast scope |
| Experiment | Explain trial / was free delivery worth it? | Did it cause profit? / what interval? | Exclude non-buyers | All assignments, PDF p. 4 |
| Forecast | Forecast / next four weeks | Which market? / volume or profit? | Forecast profitability | Carry forward demand only |
| Recommendation | Prioritize / what should management do? | Close early? / what can we save? | Assume allocations disappear | CFO decision and Hours |
| Education | Explain regression / what is ML? | Simpler example / project or general? | Fabricate a source | Labeled uncited model knowledge |

## Local commands

Run from the submission directory. The final command uses actual quota and replaces the local live results file. Use only with authorization and quota available.

```powershell
.\.qa25\Scripts\python.exe -B -X utf8 -m unittest discover -s tests
.\.qa25\Scripts\python.exe -B -X utf8 tests/evaluate_phase2_8_1.py
.\.qa25\Scripts\python.exe -B -m streamlit run app.py
.\.qa25\Scripts\python.exe -B -X utf8 tests/evaluate_phase2_8_1.py --live
```
