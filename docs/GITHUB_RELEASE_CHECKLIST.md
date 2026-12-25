# Public release checklist

## Repository and evidence

- [x] Created an independent repository with its own initial commit and no inherited private history.
- [x] Committed and pushed the reviewed public files to [GitHub](https://github.com/Ayush-R-athi/zippto-night-owl) on `main`.
- [x] Published the [seven-page report](NIGHT_OWL_REPORT.pdf) with the [CFO memo](CFO_DECISION_MEMO.md) on page one.
- [x] Published [Q01–Q12](../analysis/answers.sql) and an [external-input runner](../analysis/reproduce.py).
- [x] Checked the public inventory and history for private files, credentials, local paths and row-level data. Only aggregate results accompany the code. See [privacy review](PUBLICATION_PRIVACY_AUDIT.md).
- [x] Checked the [AI disclosure](AI_USAGE.md) and [competition matrix](COMPETITION_REQUIREMENT_MATRIX.md).

## Hosting and verification

- [x] Deployed the [dashboard](https://zippto-night-owl-ayush-r-athi.streamlit.app/) on Streamlit Community Cloud.
- [x] Verified anonymous access, live filters and both expense allocations. See [deployment evidence](DEPLOYMENT_READINESS.md).
- [x] Ran the five public tests and checked the pinned dashboard installation for dependency conflicts.
- [x] Verified the public report download against the repository copy.

## Separate reviews

- [ ] Confirm any additional licensing, redistribution or branding permissions needed for reuse. This checklist grants no license.
- [ ] Complete a documented dependency vulnerability review. The installation check only verifies dependency compatibility.

Keep future releases separate from private Git history. Review any change in data scope before publication.
