# Release checklist

**Never push the original private Git repository or make it public.** Any public repository must be created outside the private working tree, contain only the approved standalone export and inherit no private Git history.

## Candidate files

- `.gitignore`, `.streamlit/config.toml`, `requirements.txt`, `app.py`, `tests/test_public.py`
- [README](../README.md)
- [Analysis report and dashboard input](PUBLIC_ANALYSIS_REPORT.md)
- [Approved CFO decision memo](CFO_DECISION_MEMO.md)
- [AI assistance](AI_USAGE.md)
- [Dashboard readiness](DEPLOYMENT_READINESS.md)
- [Privacy and data availability](PUBLICATION_PRIVACY_AUDIT.md)
- [This checklist](GITHUB_RELEASE_CHECKLIST.md)

## Completed locally

- [x] Checked the export inventory, relative links and aggregate data scope.
- [x] Installed dependencies in a fresh Windows environment and passed `pip check`.
- [x] Compiled Python, passed all three public tests and verified local startup and HTTP responses.
- [x] Tested the isolated dashboard and compared chart values with the report.

## Pending before publication

- [ ] Confirm distribution rights, branding permission and license terms.
- [ ] Complete the final privacy and disclosure review of the exact candidate.
- [ ] Review third-party dependencies for security vulnerabilities.
- [ ] Review the rendered documents and dashboard and obtain final human approval.
- [ ] Obtain explicit authorization for repository creation. Confirm the destination and access settings, create an independent repository outside the private working tree and verify its contents and history.
- [ ] Obtain explicit publication authorization before uploading files or changing visibility.

## Pending before hosting

- [ ] Complete the outstanding checks in the [deployment assessment](DEPLOYMENT_READINESS.md).
- [ ] Obtain separate hosting and deployment authorization.
