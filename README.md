# Zippto Night Owl

## Live Streamlit Dashboard

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://zippto-night-owl-ayush-r-athi.streamlit.app/)

[https://zippto-night-owl-ayush-r-athi.streamlit.app/](https://zippto-night-owl-ayush-r-athi.streamlit.app/)

Use **Explore** to filter night contribution by city, placement hour and launch week. Switch the breakdown or cost allocation to see what drives the loss. **Free delivery** compares weeks by experiment group using all assigned users.

**[Read the decision memo and analysis (PDF)](docs/NIGHT_OWL_REPORT.pdf)** · [Competition evidence](docs/COMPETITION_REQUIREMENT_MATRIX.md) · [Twelve SQL queries](analysis/answers.sql)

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

## Reproduce the twelve answers

Obtain the original Zippto Night Owl v1.1 download from the challenge and extract it outside this repository. Use Python 3.12. From the repository root in PowerShell, supply the folder containing the original files when prompted.

```powershell
$source = Read-Host 'Folder containing orders.csv'
python -m venv .analysis-env
.\.analysis-env\Scripts\python -m pip install duckdb==2.0.1 numpy==2.5.5
.\.analysis-env\Scripts\python -B analysis/reproduce.py "$source" --inference
.\.analysis-env\Scripts\python -B analysis/reproduce.py "$source" --dashboard
```

The [runner](analysis/reproduce.py) verifies a combined digest of orders, customers, stores, cost_rider_by_hour and experiment_assignment CSVs plus cost_sheet.json. Riders and descriptive files are unnecessary. A modified input stops the run. [Cleaning SQL](analysis/clean.sql) converts UTC before classifying orders and rejects conflicting IDs. [Answer SQL](analysis/answers.sql) creates the shared views and returns Q01–Q12 and separate cost scenarios. [Hourly SQL](analysis/hours.sql) builds the complete store calendar and alternative allocations.

The first command prints aggregate JSON including confidence intervals. Omit `--inference` for a faster check. The second prints two named CSV sections matching [operations](analysis/operations.csv) and [experiment arms](analysis/arms.csv). Neither command updates the dashboard. Check Q06 for 29,343 night deliveries and −₹631,513.4296 contribution. Day orders carry no night charge. See pages 2–4 of the report for cleaning counts, methodology and limitations.

## Privacy and reproducibility

The original customer-level dataset is excluded for privacy. The hosted and local apps read the bundled report and two aggregate tables. The snapshot alone cannot rerun cleaning or assignment-level inference. The separate runner requires the external inputs and covers this release only. Refund liability, demand displacement and spare capacity remain uncertain. Static break-even volumes assume unchanged mix and costs.

Codex assisted with implementation, verification and writing. Approval of the analysis does not authorize distribution.
