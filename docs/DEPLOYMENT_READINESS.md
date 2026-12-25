# Dashboard deployment

[Open the live dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/) · [Public GitHub repository](https://github.com/Ayush-R-athi/zippto-night-owl)

Streamlit Community Cloud serves `app.py` from the independent public repository’s `main` branch. The app reads the [analysis report](PUBLIC_ANALYSIS_REPORT.md) and four aggregate CSVs. It requires no source dataset or user credentials.

## Cloud evidence

A private browser window opened the deployed app without signing in during Phase 2.2. Phase 2.3 checked all six live views.

| View | What to verify |
|---|---|
| Overview | The recommendation and night loss of ₹631,513.43 |
| Explore | City, placement hour and week filters with a selectable breakdown and both fixed-cost allocations |
| Cities | Four city results and a selectable chart measure |
| Hours | Four placement bands and alternative expense allocations |
| Free delivery | Weekly chart and table by group with a separate full-study comparison |
| Twelve KPI answers | All answers, definitions and cleaning methodology |

For Bengaluru, 00:00–01:00 IST in the week starting 28 September, the live dashboard showed 606 deliveries. Switching from equal hours to order share changed allocated expense from ₹16,100.00 to ₹27,999.81. Selecting control in Free delivery retained the reference to all 42,000 assignments.

The seventh view, **Bonus Insights**, adds [daytime cohorts, forecast and aggregate questions](BONUS_ANALYSIS_REPORT.md).

## Local evidence and limits

The original Windows test in Phase 1.8.1 covered five views, three tests and local startup. Phase 2.3 covered six views in five tests. The bonus suite expands coverage to seven views and eight tests. See [local instructions](../README.md) and [pinned dependencies](../requirements.txt). Local tests and dependency checks do not certify cloud runtime versions, security, concurrent load or continuous availability. The public snapshot covers the original launch window only.
