# Zippto Night Owl

[Open the live dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/) | [GitHub repository](https://github.com/Ayush-R-athi/zippto-night-owl)

No sign-in is required. Explore city and hourly results, compare free delivery with control, or open **Twelve KPI answers** for definitions and the cleaning method.

**Should Zippto expand late-night delivery?** Optimize existing stores first. Positive variable contribution failed to cover nightly store costs. The [analysis report](docs/PUBLIC_ANALYSIS_REPORT.md) answers all twelve questions. The [CFO memo](docs/CFO_DECISION_MEMO.md) sets out the decision and proposed trials.

## Scope and method

The source covers orders, refunds, stores, operating calendars, costs and a free-delivery experiment. Delivery coverage spans 3 August–22 November 2026. Launch comparisons cover 28 September–22 November 2026. Night means placement from 00:00 up to 04:00 IST.

Python and DuckDB SQL normalized timestamps and cities, removed duplicate copies, excluded test orders and linked refunds to delivered orders. A delivery counts once even after a refund. Night share divides night deliveries by all launch deliveries. Average order value uses gross GMV. Net GMV deducts linked refunds. Repeat rate uses active night buyers.

Merchandise revenue equals 22% of gross GMV after discounts. Add delivery fees and subtract placement-hour rider and packaging costs to get variable contribution. Deduct ₹2,300 once per eligible store-night for total contribution. Hourly allocations are alternatives. Savings from closing an hour require separate evidence.

The free-delivery comparison includes every assigned user, even with no orders. Higher observed order frequency coincided with lower variable contribution per assigned user. Conversion was inconclusive, signup age differed and the randomization protocol was undocumented. The gap weakened later. Neither causality nor durable demand is established.

## Run the local aggregate dashboard

Use Python 3.12 in an isolated environment. From this folder, on Windows PowerShell, run

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m unittest discover -s tests
.\.venv\Scripts\python -m streamlit run app.py --server.address 127.0.0.1
```

These instructions were verified on Windows. Linux and macOS compatibility remains unverified. Open the local URL printed by Streamlit. Stop with Ctrl+C.

- `app.py` uses Streamlit, pandas and Altair to display the decision, city and hourly comparisons, experiment and KPI answers. Select a measure to change the chart.
- `docs/` contains the report, decision memo, [AI disclosure](docs/AI_USAGE.md), [pre-launch deployment assessment](docs/DEPLOYMENT_READINESS.md), [privacy and data availability](docs/PUBLICATION_PRIVACY_AUDIT.md) and [pre-launch release checklist](docs/GITHUB_RELEASE_CHECKLIST.md).
- `requirements.txt` pins direct dependencies. `.streamlit/config.toml` sets presentation and server options. `tests/` checks the snapshot and navigation.

## Privacy and reproducibility

The original customer-level dataset is excluded for privacy. The hosted and local apps read only the bundled report and chart its rounded aggregate tables. The export cannot reproduce the full cleaning pipeline, rerun private SQL, change the date range or repeat assignment-level analysis and statistical inference. Refund liability, demand displacement and spare capacity remain uncertain. Static break-even volumes assume unchanged mix and costs.

Codex assisted with implementation, verification and writing. Approval of the analysis does not authorize distribution.
