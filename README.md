# Zippto Night Owl

### Should late-night grocery delivery expand?

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://zippto-night-owl-ayush-r-athi.streamlit.app/)

**[Live dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/) · [AI demo](https://zippto-night-owl-preview.streamlit.app/) · [PDF report](https://github.com/Ayush-R-athi/zippto-night-owl/blob/main/docs/NIGHT_OWL_REPORT.pdf) · [SQL queries](https://github.com/Ayush-R-athi/zippto-night-owl/blob/main/analysis/answers.sql) · [Competition requirement matrix](https://github.com/Ayush-R-athi/zippto-night-owl/blob/main/docs/COMPETITION_REQUIREMENT_MATRIX.md)**

Does delivery from midnight to 4 AM generate profitable growth? Across four cities, each night delivery lost **₹21.52** after store expenses.

> **Optimize existing stores and pause expansion.** Test whether existing stores can serve enough additional orders to cover their nightly costs.

## Key findings

| Measure | Result | Scope |
|---|---:|---|
| Cleaned deliveries | 316,981 | All 16 weeks |
| Night deliveries | 29,343 | 16.89% of 173,726 launch deliveries |
| Night variable contribution | ₹1,429,286.57 | Before fixed store expense |
| Fixed store expense | ₹2,060,800 | 896 eligible store-nights |
| **Night contribution** | **−₹631,513.43** | **−₹21.52 per delivery** |
| Night orders per assigned user | +14.85% | Observed free delivery vs control |
| Variable contribution per assigned user | −₹12.48 | Observed free delivery minus control |

## Executive decision

Every city lost money after store expenses. Yet even the quietest hour, 03:00–04:00, generated ₹145,905.62 before fixed costs. Shortening hours could deepen the loss if that expense stays in place.

Test reminders against a holdout in Bengaluru and Mumbai. Pilot shared coverage in overlapping zones in Gurugram and Hyderabad. Measure incremental contribution and delivery reliability before adding capacity.

## Project overview

The analysis covers 3 August–22 November 2026. It compares day and night deliveries during the eight weeks from launch on **28 September through 22 November**. Night means placement from 00:00 up to 04:00 IST. The free-delivery experiment asks whether more frequent orders offset the fees forgone.

### Technology stack

| Task | Tools |
|---|---|
| Cleaning and financial analysis | Python 3.12, DuckDB SQL |
| Experiment inference | NumPy, Welch tests and user-level bootstrap |
| Interactive reporting | pandas, Streamlit and Altair |

### Analytical workflow

Ingest data → Clean city labels → Normalize to IST → Resolve duplicates and refunds → Calculate KPIs → Compare unit economics → Evaluate the experiment → Explore the dashboard → Recommend action to the CFO

## Dashboard features

Open the [dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/) without signing in. Start in **Explore** and filter by city, hour band and launch week. Break the result down by any of those dimensions. Switch between equal hourly costs and each hour’s share of store-night orders.

**Cities** and **Hours** compare the full period. **Free delivery** filters the weekly chart and table by experiment group while preserving the full study summary. **Twelve KPI answers** explains the cleaning method.

## Business questions

The [12 executable queries](analysis/answers.sql) cover demand, net GMV, order value, punctuality, contribution, repeat buying, refunds, data quality and free delivery. Pages 5–7 of the [report](docs/NIGHT_OWL_REPORT.pdf) pair each answer with its SQL.

## Data quality and methodology

- **Time and place.** Trim and standardize city aliases. Convert 102,224 legacy UTC timestamps to IST and retain local app times. Classify by placement hour.
- **Orders.** Check duplicate IDs for conflicts and retain the first equivalent record. Remove 3,702 surplus copies and 900 remaining tests. Only delivered orders count as sales.
- **Refunds.** Link refunds to the original purchase. A refund reduces net GMV while the delivery still counts. Average order value (AOV) uses gross GMV.
- **Contribution.** Apply 22% to gross GMV less discounts. Add delivery fees and deduct placement-hour rider costs and packaging. Subtract ₹2,300 once per eligible store-night. Equal allocation assigns ₹575 to each hour, including empty hours. Use either allocation on its own.

## Experiment findings

The intention-to-treat comparison includes **42,000 assigned users**, including non-buyers. The free-delivery arm recorded 0.74671 orders per user versus 0.65013 for control. The observed relative lift had a 95% bootstrap interval of **+10.03% to +19.96%**.

| Outcome | Free delivery | Control | Interpretation |
|---|---:|---:|---|
| Conversion | 21.53% | 21.18% | Inconclusive (p = 0.377) |
| Orders per active buyer | 3.47 | 3.07 | Descriptive among buyers |
| Gross AOV | ₹475.54 | ₹474.54 | Similar basket values |
| Variable contribution per user | ₹27.82 | ₹40.30 | 95% difference interval −₹14.16 to −₹10.80 (p < 0.001) |

The order gap fell from 0.07213 per user in weeks 1–4 to 0.02445 in weeks 5–8. Fading novelty is one possible explanation. Signup age differed and the randomization protocol is undocumented. These comparisons cannot establish causality.

## Bonus Insights

Open **Bonus Insights** in the [live dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/) or read the [bonus report](docs/BONUS_ANALYSIS_REPORT.md).

- [Daytime behavior](docs/BONUS_DAYTIME_COHORT.md) compares 3.44 daytime orders per night buyer with 3.97 per day-only buyer. Selection limits causal interpretation.
- [Night forecast](docs/BONUS_FOUR_WEEK_FORECAST.md) projects 3,538 deliveries a week for four weeks from the launch cutoff, with backtests and uncertainty bands.
- [Ask-the-Data](docs/BONUS_ASK_THE_DATA.md) answers supported questions from published aggregates and cites each source.

### Try a conversation

Open the [AI demo](https://zippto-night-owl-preview.streamlit.app/) and choose **Bonus Insights > Ask-the-Data**. Ask "When is night delivery actually profitable?" followed by "Why?" and "Compare it with Bengaluru." Check the cited figures and the assumptions behind the break-even estimate.

Python calculates financial results from published aggregates. The AI demo can send screened questions, context and public evidence to Groq. Use public information only. The main dashboard supports local calculations and dataset guidance without an API key. See [setup, privacy and limits](docs/BONUS_ASK_THE_DATA.md).

## Project structure

<details>
<summary>View the 34 published baseline files</summary>

```text
zippto-night-owl/
├── .gitignore
├── .streamlit/
│   └── config.toml
├── README.md
├── analysis/
│   ├── answers.sql
│   ├── arms.csv
│   ├── bonus_daytime_cohort.csv
│   ├── bonus_daytime_cohort.py
│   ├── bonus_night_forecast.csv
│   ├── bonus_night_forecast.py
│   ├── clean.sql
│   ├── hours.sql
│   ├── operations.csv
│   ├── reproduce.py
│   └── validate_bonus.py
├── app.py
├── ask_data.py
├── bonus_views.py
├── docs/
│   ├── AI_USAGE.md
│   ├── BONUS_ANALYSIS_REPORT.md
│   ├── BONUS_ASK_THE_DATA.md
│   ├── BONUS_DATA_READINESS.md
│   ├── BONUS_DAYTIME_COHORT.md
│   ├── BONUS_FOUR_WEEK_FORECAST.md
│   ├── CFO_DECISION_MEMO.md
│   ├── COMPETITION_REQUIREMENT_MATRIX.md
│   ├── DEPLOYMENT_READINESS.md
│   ├── GITHUB_RELEASE_CHECKLIST.md
│   ├── NIGHT_OWL_REPORT.pdf
│   ├── PUBLICATION_PRIVACY_AUDIT.md
│   └── PUBLIC_ANALYSIS_REPORT.md
├── requirements.txt
└── tests/
    ├── test_ask_data.py
    ├── test_explore.py
    └── test_public.py
```

</details>

## Reproduction instructions

Use Python 3.12 and Windows PowerShell from the repository root.

For the conversational analyst, see [routing](analyst.py), [financial calculations](finance.py), [session context](conversation.py) and [evidence checks](retrieval.py).

### Run the aggregate dashboard

The app reads the [public report](docs/PUBLIC_ANALYSIS_REPORT.md), [operating summaries](analysis/operations.csv) and [group totals](analysis/arms.csv). Bonus Insights adds [cohort](analysis/bonus_daytime_cohort.csv) and [forecast](analysis/bonus_night_forecast.csv) summaries. No download of customer data is required.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m unittest discover -s tests
.\.venv\Scripts\python -m streamlit run app.py --server.address 127.0.0.1
```

Open the printed local URL. Stop with Ctrl+C.

### Reproduce the analysis from official inputs

Download **Zippto Night Owl v1.1** from the [India AI Open](https://indiaaiopen.acciojob.com/aiopen/) Round 2 analyst challenge using your authorized access. Extract it outside the repository. No verified direct download URL is available. Raw data is excluded for privacy.

```powershell
$source = Read-Host 'Folder containing orders.csv'
python -m venv .analysis-env
.\.analysis-env\Scripts\python -m pip install duckdb==2.0.1 numpy==2.5.5
.\.analysis-env\Scripts\python -B analysis/reproduce.py "$source" --inference
.\.analysis-env\Scripts\python -B analysis/reproduce.py "$source" --dashboard
```

The [runner](analysis/reproduce.py) checks the original orders, customers, stores, rider-hour costs and assignment CSVs plus `cost_sheet.json` against a combined digest. It runs [cleaning](analysis/clean.sql), [KPI](analysis/answers.sql) and [hourly](analysis/hours.sql) SQL. The first run prints aggregate JSON with inference. The second prints two CSV sections. Neither changes the dashboard.

## Reports and documentation

[Combined PDF](docs/NIGHT_OWL_REPORT.pdf) · [CFO memo](docs/CFO_DECISION_MEMO.md) · [AI disclosure](docs/AI_USAGE.md) · [Requirement matrix](docs/COMPETITION_REQUIREMENT_MATRIX.md) · [Privacy audit](docs/PUBLICATION_PRIVACY_AUDIT.md) · [SQL](analysis/answers.sql) · [Deployment](docs/DEPLOYMENT_READINESS.md) · [Release checklist](docs/GITHUB_RELEASE_CHECKLIST.md)

## AI assistance and human verification

Codex assisted with code, verification and writing. An early city mapping missed trailing spaces. Geography and quarantine checks exposed the issue, and trimming labels before mapping corrected it. A separate Python calculation checked the answers. The project owner reviewed and approved the analysis, dashboard and memo. No external audit is claimed.

## Limitations

- Refund liability, displaced daytime orders and spare capacity remain uncertain. Allocated store costs do not prove savings from closure. Static break-even estimates assume unchanged costs and mix.
- The aggregate files cannot reproduce individual-level inference without the official inputs. Analysis approval alone does not grant distribution rights.
- Forecast ranges rely on eight weeks of history. The chat supports a limited set of aggregate questions.

---

**[Dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/) · [Report](docs/NIGHT_OWL_REPORT.pdf) · [SQL](analysis/answers.sql) · [Documentation](docs/COMPETITION_REQUIREMENT_MATRIX.md)**
