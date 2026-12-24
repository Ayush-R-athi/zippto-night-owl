# Zippto Night Owl | Should late-night delivery expand?

## Decision

**Optimize existing stores and pause expansion.** Zippto earned ₹1,429,286.57 before night-store expense. The ₹2,060,800 bill left a loss of ₹631,513.43. Each city lost money. Every hour made a positive contribution before fixed costs, so reducing hours could make the loss worse if the bill stays unchanged.

The question is whether midnight demand covers operating costs. The launch window runs from 28 September through 22 November 2026. Night covers placements from 00:00 up to 04:00 IST. Currency is INR. Contribution covers the specified costs only.

## Twelve KPI answers

| KPI | Approved result |
|---|---|
| Q1 · Delivered orders | 316,981 across 3 August–22 November 2026. |
| Q2 · Launch net GMV | Bengaluru ₹32,123,771.74, Mumbai ₹29,164,027.49, Gurugram ₹17,017,372.66, Hyderabad ₹16,815,852.52. Gross GMV less linked refunds. |
| Q3 · Night share | 29,343 of 173,726 launch deliveries, or 16.89%. |
| Q4 · Gross order value | Night ₹475.08 versus day ₹575.30 per delivery. |
| Q5 · Delivered by promise | Night 80.31% versus day 66.58%. Deliveries exactly on time qualify. |
| Q6 · Contribution per delivery | Night −₹21.52 versus day ₹97.17. Only nights carry the night-store charge. |
| Q7 · City contribution | All negative at night. Hyderabad had the largest loss per delivery. Gurugram had the largest total loss. See Cities. |
| Q8 · Night repeat rate | 7,687 of 8,968 active night buyers ordered at least twice, or 85.72%. |
| Q9 · Refunds / gross GMV | Night 2.72% versus day 1.81%, linked to original placement. |
| Q10 · Duplicate copies removed | 3,702 across all statuses before excluding tests. Of these, 1,133 were exact copies and 3,461 were non-test delivered copies. These groups overlap. |
| Q11 · UTC timestamps | 102,224 of 340,249 raw rows used the legacy UTC clock before cleaning. |
| Q12 · Free delivery | 0.74671 versus 0.65013 night orders per assigned user, an observed +14.85% relative difference. |

The analysis converted legacy timestamps to IST, retained local timestamps, standardized city labels, removed duplicate copies and excluded tests and cancellations from sales. A later refund does not erase a delivery. Q1 covers all delivery weeks. Q10 and Q11 cover the entire raw release. Other questions use the launch window.

## Cities

| Market | Deliveries | Total contribution | Per delivery | Orders per store-night | Static break-even |
|---|---:|---:|---:|---:|---:|
| Bengaluru | 10,070 | −₹17,815.72 | −₹1.77 | 44.96 | 46.57 |
| Mumbai | 8,973 | −₹84,421.58 | −₹9.41 | 40.06 | 47.91 |
| Gurugram | 5,239 | −₹265,379.95 | −₹50.65 | 23.39 | 48.23 |
| Hyderabad | 5,061 | −₹263,896.17 | −₹52.14 | 22.59 | 46.32 |

Bengaluru is closest to covering its nightly charge, followed by Mumbai. Gurugram and Hyderabad face the widest utilization gaps. The network averaged 32.75 deliveries per eligible store-night against a static break-even estimate of 47.22. The estimate divides ₹2,300 by observed variable contribution per delivery and assumes stable costs and mix. Demand at that volume is unproven.

## Hours

| Placement IST | Deliveries | Orders per store-hour | Variable contribution | After order allocation | After equal allocation |
|---|---:|---:|---:|---:|---:|
| 00:00–01:00 | 12,281 | 13.71 | ₹599,957.61 | −₹260,846.40 | ₹84,757.61 |
| 01:00–02:00 | 8,796 | 9.82 | ₹423,932.93 | −₹192,128.45 | −₹91,267.07 |
| 02:00–03:00 | 5,303 | 5.92 | ₹259,490.41 | −₹114,295.30 | −₹255,709.59 |
| 03:00–04:00 | 2,963 | 3.31 | ₹145,905.62 | −₹64,243.27 | −₹369,294.38 |

Each method allocates the same expense once across 896 eligible store-nights. One follows that store’s delivered orders that night. The other assigns ₹575 to every eligible hour, including 55 empty slots among 3,584. Never add the columns. Both yield **−₹631,513.4296** before display rounding. Rounded rows can differ by a paisa.

**Allocated fixed costs do not establish avoidable costs.** The final hour has the lowest utilization. Verify contract and staffing savings against lost variable contribution after allowing for orders that shift to other hours.

## Free delivery

Across 42,000 assignments, including non-orderers, the free-delivery group (21,098) recorded **+14.85%** more orders per assigned user than control (20,902). Variable contribution per assigned user differed by **−₹12.48**. The conversion difference was not statistically significant. Signup age differed at baseline and the randomization protocol was undocumented. The order-frequency gap per assigned user weakened in the last four weeks compared with the first four. These comparisons cannot establish causality or lasting demand.

## Actions and limits

Test reminders against holdouts in Bengaluru and Mumbai without blanket fee waivers. In Gurugram and Hyderabad, test shared coverage only where zones overlap. Track incremental contribution after promotion costs and displaced daytime demand, alongside on-time delivery. Reconsider expansion only when existing stores cover nightly costs and new capacity can justify its cost.

Primary contribution uses the stated revenue formula without an additional refund deduction. The operator’s refund liability is uncertain. Both approved refund sensitivities still show a night loss. This observation window cannot establish seasonal demand, spare capacity or savings from closure.
