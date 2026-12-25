# Privacy and data availability

The dashboard uses the [analysis report](PUBLIC_ANALYSIS_REPORT.md), [operating summaries](../analysis/operations.csv) and [weekly group totals](../analysis/arms.csv). The original datasets remain private. This export contains no customer-level or transaction-level records, and the dashboard cannot reconstruct individual records from the published totals.

The snapshot combines rounded report tables with aggregate filter results. Separate reproduction code requires the official external dataset. It does not support rerunning data cleaning, changing the observation period or independently calculating statistical estimates from individual observations.

Any future data release requires a separate privacy and disclosure review. Publication depends on applicable distribution rights and explicit authorization. See the [release checklist](GITHUB_RELEASE_CHECKLIST.md).

Bonus Insights reads [cohort summaries](../analysis/bonus_daytime_cohort.csv) and [forecast results](../analysis/bonus_night_forecast.csv). The smallest cohort contains 1,560 accounts. The chat reads only public summaries. Do not enter personal information.
