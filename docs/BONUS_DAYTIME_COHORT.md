# Do night buyers place more daytime orders?

**No in this comparison.** Night buyers placed 0.529 fewer daytime orders per customer (−13.34%). Their daytime baskets were similar in value. The result depends on how buyers enter the two groups.

## Who counts

Use delivered orders placed from 28 September through 22 November 2026 IST. An account enters the night-active group with any placement from 00:00 inclusive to 04:00 exclusive. Everyone else with a delivery enters the day-only group. Count placements from 04:00 through the rest of the day for both groups. Keep each account in the same group across all eight weeks. Exclude accounts with no launch deliveries.

| Daytime measure | Night-active | Day-only | Difference | Relative change | 95% interval for difference |
|---|---:|---:|---:|---:|---:|
| Customers | 8,968 | 28,612 | — | — | — |
| Deliveries | 30,842 | 113,541 | — | — | — |
| Orders per customer | 3.439 | 3.968 | −0.529 | −13.34% | −0.597 to −0.460 |
| With a daytime delivery | 86.31% | 100% | −13.69 pp | −13.69% | −14.40 to −12.98 pp |
| Gross GMV per customer | ₹1,976.54 | ₹2,283.59 | −₹307.04 | −13.45% | −₹348.99 to −₹265.03 |
| Gross AOV | ₹574.72 | ₹575.46 | −₹0.73 | −0.13% | −₹4.23 to ₹2.91 |
| Contribution per customer | ₹333.88 | ₹385.71 | −₹51.83 | −13.44% | −₹59.22 to −₹44.57 |
| Contribution | ₹2,994,253.27 | ₹11,036,060.49 | — | — | — |

Differences use unrounded night-active minus day-only values. Relative change divides the gap by the day-only value. Day contribution uses 22% of GMV after discounts plus fees less placement-hour rider and packaging costs. No night-store charge applies. AOV divides gross GMV by deliveries. Totals reflect unequal cohort sizes.

## Where and when

| City | Night-active buyers | Day-only buyers | Day orders per night buyer | Per day-only buyer | Gap (95% interval) |
|---|---:|---:|---:|---:|---:|
| Bengaluru | 3,089 | 9,729 | 3.408 | 3.921 | −0.514 (−0.634 to −0.400) |
| Gurugram | 1,583 | 5,193 | 3.308 | 3.954 | −0.647 (−0.808 to −0.476) |
| Hyderabad | 1,560 | 5,142 | 3.367 | 3.953 | −0.586 (−0.757 to −0.412) |
| Mumbai | 2,736 | 8,548 | 3.591 | 4.039 | −0.448 (−0.588 to −0.316) |

| Week starting | 28 Sep | 5 Oct | 12 Oct | 19 Oct | 26 Oct | 2 Nov | 9 Nov | 16 Nov |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Night-active day deliveries | 3,836 | 3,854 | 3,843 | 3,862 | 3,805 | 3,925 | 3,899 | 3,818 |
| Day-only deliveries | 14,172 | 14,289 | 14,334 | 14,235 | 14,079 | 14,232 | 14,082 | 14,118 |

The gap stayed negative every week using fixed denominators. All accounts signed up before launch. Restricting to at least 180 days of tenure left 6,233 versus 19,584 customers and a similar gap of −0.544 orders (95% interval −0.632 to −0.457). Signup age cannot establish actual shopping exposure.

## Uncertainty and selection

Within each group and scope, sample whole accounts with replacement at the original sample size, retaining each account’s full order history. Recompute ratios and differences over 2,000 draws with seed 2401. Percentiles 2.5 and 97.5 give pointwise intervals. The relative order gap interval is −15.00% to −11.62%. Intervals reflect account variability conditional on these groups. They cannot correct selection or shared shocks.

Day-only buyers must have a daytime delivery. The 1,228 night buyers without one remain in the denominator. This mechanical difference matters even when city and tenure patterns agree. Estimating incremental value requires a separate controlled comparison of all-day contribution, including displaced demand.

[Aggregate results](../analysis/bonus_daytime_cohort.csv) · [Computation](../analysis/bonus_daytime_cohort.py)
