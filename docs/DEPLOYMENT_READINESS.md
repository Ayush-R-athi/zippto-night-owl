# Dashboard readiness

The aggregate dashboard has been tested locally on Windows. It has not been deployed. Hosting requires separate review and authorization.

## Verified locally in Phase 1.8.1

- **Installation.** A fresh Python 3.12.4 environment installed Streamlit 1.56.0, pandas 2.2.3 and Altair 6.4.0. `pip check` found no dependency conflicts.
- **Isolation.** A standalone copy ran without private project files. The [analysis report](PUBLIC_ANALYSIS_REPORT.md) supplies the dashboard text and rounded tables.
- **Functionality.** Python compilation and all three public unit tests passed. Application tests covered all five views and matched all 40 chart values to the report.
- **Startup.** The local Streamlit server started successfully. Both `/` and `/_stcore/health` returned HTTP 200.

Follow the [local setup instructions](../README.md) to run the dashboard. The charts depend on the report’s section headings, column order and number formats. Repeat the tests after any report revision.

## Still unverified

- Linux and macOS compatibility, cloud hosting and production TLS.
- Authentication and access policy. The app has no built-in sign-in.
- Concurrent-session capacity and long-running resource use.
- Third-party dependency vulnerabilities. The installation check covered dependency consistency only.

Complete the [release checklist](GITHUB_RELEASE_CHECKLIST.md) and obtain separate hosting and deployment authorization before making the app accessible online.
