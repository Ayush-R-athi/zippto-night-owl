# Night Owl capability registry

The app uses aggregate CSVs and reviewed reports. SQL references describe original input or derived fields only. They do not imply access to rows. Proposed horizons are study designs. No new model was fitted.

## Day versus night economics, city profitability and hourly demand

Day versus night economics, city profitability and hourly demand (Available, descriptive). Compare night contribution across cities and hours and day versus night per delivery. Fields in analysis/operations.csv — city, week, hour, deliveries, variable, equal_cost, order_cost. Day comparison comes from the CFO memo. Actual operating profit needs overhead and avoidable costs. Reconcile each allocation separately to the network.

Evidence — CFO_DECISION_MEMO-1

## Customer repeat behaviour and refund analysis

Customer repeat behaviour and refund analysis (Available, descriptive). Measure repeat night buying and refunded value relative to gross GMV. Fields in analysis/clean.sql — customer_id, order_id, created_at, status, gmv, refund_amount. Report totals only. Longer retention requires follow-up history. Check distinct buyers and linked refunds.

Evidence — PUBLIC_ANALYSIS_REPORT-1

## Free-delivery experiment

Free-delivery experiment (Available, descriptive). Compare orders and variable contribution per assigned user. Fields in analysis/arms.csv — experiment_group, week, assigned, deliveries, variable. Assignment protocol needed for causal claims. Keep non-buyers and check arm denominators.

Evidence — PUBLIC_ANALYSIS_REPORT-4

## Evidence-backed management recommendations

Evidence-backed management recommendations (Available, interpretive). Prioritize utilization tests before expansion. Fields in analysis/operations.csv — deliveries, variable, equal_cost. Confirm avoidable costs with operations. Measure incremental contribution against a control.

Evidence — CFO_DECISION_MEMO-0

## Weekly demand forecast

Weekly demand forecast (Available, predictive). Use previous weekly deliveries to estimate the next four weeks of fulfilled night orders. Fields in analysis/bonus_night_forecast.csv — area, week_start, actual, forecast, low, high, Naive_mae, Naive_wape_pct. Historical forecast for 23 November–20 December 2026, made at the 22 November 2026 cutoff. A new forward forecast needs updated observations, a new cutoff and fresh validation. Eight launch weeks cannot establish annual seasonality. Use rolling chronological splits, MAE and WAPE, then an untouched future holdout.

Evidence — BONUS_FOUR_WEEK_FORECAST-0

## Store-hour demand

Store-hour demand (Proposed only, predictive). Estimate next-week deliveries by store and hour from prior counts and IST placement times. Fields in analysis/clean.sql — store_id, night_enabled, created_at, status. Need original orders, confirmed opening calendars and more weeks. Public counts pool stores. Include zero slots, check store-hour coverage and test later weeks with MAE and WAPE.

Evidence — BONUS_DATA_READINESS-1

## Repeat-order probability

Repeat-order probability (Proposed only, predictive). Estimate another delivery within four weeks using prior frequency, recency and tenure. Fields in analysis/clean.sql — customer_id, created_at, status, signup_date. Need linked histories and complete follow-up. Exclude censored buyers and future purchases from features. Split by cutoff date and check probability calibration and leakage.

Evidence — BONUS_DATA_READINESS-1

## Refund risk

Refund risk (Proposed only, predictive). At placement, estimate a linked refund within a proposed four-week window using basket and discount. Fields in analysis/clean.sql — order_id, status, parent_order_id, refund_amount, created_at, gmv, discount. Need mature linked refund labels and verified event timing. The published value ratio is not a probability. Check class imbalance, precision-recall and calibration on later orders. Keep refund outcomes out of features.

Evidence — BONUS_DATA_READINESS-1

## Delivery-delay risk

Delivery-delay risk (Proposed only, predictive). At placement, estimate whether delivered_minutes will exceed promised_minutes on a delivered order. Fields in analysis/clean.sql — created_at, store_id, city, promised_minutes, delivered_minutes. Need original durations, promise availability at scoring and coverage checks. Actual duration is label-only. Test later deliveries by store and check calibration and leakage.

Evidence — BONUS_DATA_READINESS-1

## Customer segmentation

Customer segmentation (Proposed only, descriptive). Group buyers at a cutoff by past recency, frequency and spending. Fields in analysis/clean.sql — customer_id, created_at, gmv, status. Need authorized buyer histories. Clusters describe behaviour and do not predict treatment effects. Check stability over later periods and interpretability.

Evidence — BONUS_DATA_READINESS-1

## Experiment heterogeneity

Experiment heterogeneity (Proposed only, exploratory). Compare eight-week assigned-user outcomes by pre-assignment segment. Fields in analysis/answers.sql — customer_id, experiment_group, city. Need assignment integrity, baseline eligibility, non-buyers and sufficient segment sizes. Correlation cannot establish causation. Predefine segments, check balance and power, adjust for multiple tests and replicate.

Evidence — PUBLIC_ANALYSIS_REPORT-4

## Hypothetical financial scenarios

Hypothetical financial scenarios (Available, hypothetical). Stress-test volume, fixed expense or rider cost over the launch window. Fields in analysis/operations.csv — deliveries, rider, variable, equal_cost. Future profitability needs validated demand and explicit future cost assumptions. Reconcile the unchanged baseline and vary one driver at a time.

Evidence — CFO_DECISION_MEMO-1
