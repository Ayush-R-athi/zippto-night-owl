# Bonus data readiness

**Decision • proceed with all three features.** This audit used the unchanged public runner at 7534838 and read-only v1.1 inputs. The original archive SHA-256 matched the recorded digest `51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e`. The runner verified the six required inputs.

## Inputs and coverage

- orders.csv contains order and customer keys, placement time and source, city, status, test flag, GMV, discounts and fees. customers.csv supplies customer city and signup date. stores.csv identifies enabled stores. cost_sheet.json and cost_rider_by_hour.csv supply costs. experiment_assignment.csv supplies free_delivery and control. The release also contains riders.csv, README.md and questions.md.
- The historical Python cleaning pipeline and its two accepted runs are reference material. The [public cleaning SQL](../analysis/clean.sql) checks conflicting order IDs, retains first equivalent occurrences, removes tests and selects DELIVERED. It trims city aliases, converts legacy UTC Z stamps to Asia/Kolkata and retains local app times. Linked negative refunds reduce net GMV without reversing a delivery.
- [Answer SQL](../analysis/answers.sql) reproduced 316,981 deliveries over 3 August–22 November 2026. The eight launch weeks from 28 September through 22 November contain 173,726 deliveries, including 29,343 night placements from 00:00 inclusive to 04:00 exclusive IST and 144,383 day placements. All 56 dates have night activity. Night contribution matched −₹631,513.4296.
- All 42,000 customer keys are unique. Launch sales have 37,580 buyers, no missing signup dates, no sales before signup and no order versus customer city conflicts. All signed up by 3 August. Day and night can be linked by account. Shared accounts and actual availability to shop are unknown.

## Feasibility

| Feature | Supported use | Boundary |
|---|---|---|
| Daytime comparison | 8,968 night buyers including 1,228 without day orders and 28,612 day-only buyers. Use fixed cohorts and a longer-tenure sensitivity. | Selection on launch activity prevents causal attribution. |
| Night forecast | Eight complete Monday–Sunday counts by city from the operating aggregates. | Short-range scenarios only. No independent future holdout, annual seasonality or reliable holiday effects. |
| Ask-the-Data | The six-view Streamlit app reads a Markdown report and operations and arms CSV summaries. A separate view can use these and reviewed bonus aggregates. | No customer lookup, open-ended code or causal estimation. |

No essential input is missing. The experiment assignment mechanism, refund funding, capacity constraints and avoidable store costs remain uncertain.
