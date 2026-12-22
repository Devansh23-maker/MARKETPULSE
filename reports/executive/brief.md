# Start the first 25 investigations with incident volume

For a team that wants to cover the most past late orders, sort the eligible sellers by late count. Keep the weighted queue as a second view for comparing sellers with their peers. Neither list predicts future incidents. A seller review should examine the handoff, promise and route before assigning responsibility.

## What the team can investigate

| Observation and evidence | Interpretation and limitation | Next investigation |
|---|---|---|
| Among 596 ranked sellers, the first 25 by volume covered 27.46% of attributable incidents and 21.44% of late value. Weighted priority covered 14.68% and 13.72%. Only eight names overlapped. | The composite puts more emphasis on severity and peer differences. Both lists were assessed on the same historical orders used to rank them. | Start with the volume list and sample the non-overlapping high-gap sellers for process differences. |
| Of 96,470 eligible deliveries, 6,534 arrived late. Associated known item prices totalled BRL 985,924.34. | Exposure is about 7.46% of eligible value. The dataset contains no intervention or loss estimate. | Examine the 2,092 orders over ten days late. They account for BRL 326,642.02 of exposure. |
| Rio de Janeiro had 1,495 late deliveries out of 12,350 eligible, or 12.11%. São Paulo had 1,820 out of 40,494, or 4.49%. | Rio had higher risk while São Paulo had more incidents. Route and category mixes differ. | Compare matched origin states, promised windows and pre-carrier durations before changing service targets. |
| Health and beauty had BRL 94,273.39 in late item value. Watches and gifts had BRL 91,298.05. | Item allocation avoids charging a whole mixed basket to each category. Order counts overlap. | Review high-price items in both categories by destination and seller. |
| Among reviewed, eligible single-seller orders in the analysis window, late orders averaged 2.27 stars against 4.31 on time. Latest reviews give 2.27 and 4.31. | Coverage differed, with 6,366 of 6,518 late and 87,936 of 88,413 on-time orders reviewed. Other service failures may affect ratings. | Sample delayed cases with low ratings and check the sequence of customer communications. |
| 691 of 7,999 chronology-valid leads closed within 90 days. Of 345 matched sellers with an observable post-close window, 290 had orders. | Missing seller matches limit generalisation. The 55 without observed orders may have activity elsewhere. | Check seller identifier coverage and onboarding by channel before allocating acquisition spend. |
| Interstate late rates were 8.16% against 4.57% within state. The holiday contrast was only 0.33 percentage points with an interval spanning zero. | Distance, region, promised window and seller differences remain confounded. The federal calendar is a proxy. | Audit interstate lanes first. Avoid changing promises based on holiday counts alone. |

## Evidence and scope

Olist ecommerce purchases span September 2016 through October 2018. Only January 2017 through August 2018 enter rankings and group comparisons. Full-history totals cover 99,441 orders from 96,096 observed customers. Delivered product value was BRL 13,221,498.11, or BRL 137.04 per valued delivery. Eight delivered orders lacked timing eligibility. No partial item prices were observed. Of 625 cancellations, 164 have unknown product value and no attributable seller.

Reproduce with the pipeline. Inspect monthly, regions, reviews, categories, acquisition, sensitivity, statistics and review_sensitivity in the local exports directory. Statistical results are exploratory. Repeated sellers and customers can narrow order-level intervals artificially. No deployment, savings or causality is established.
## Does the ranking travel forward?

At each cutoff we froze the prior six months of available evidence, then counted late orders in the next two months. Each row represents a different set of purchases. The denominator includes all eligible single-seller incidents in that period, including sellers outside the candidate pool.

| Purchase period | All incidents | Captured by volume | Captured by score |
|---|---:|---:|---:|
| Jul–Aug 2017 | 229 | 37 | 29 |
| Sep–Oct | 369 | 74 | 59 |
| Nov–Dec | 1,310 | 292 | 187 |
| Jan–Feb 2018 | 1,328 | 309 | 205 |
| Mar–Apr | 1,630 | 350 | 205 |
| May–Jun | 513 | 111 | 51 |
| Jul–Aug | 601 | 108 | 60 |

Volume covered 21.42% of incidents and 16.26% of late value against 13.31% and 12.85% for the score. Volume led on incidents in all seven windows at capacities 10, 25 and 50. At ten slots it led on value in six windows. Review the value-heavy exceptions before shrinking the team. The histories overlap and sellers recur. These are seven chronological comparisons, with no estimate of causal impact. See the [registered method](../methodology/forward-comparison.md).

## Approval-time decision

**Hold deployment.** The locked logistic model averaged 4.77% precision across the recall curve against 4.79% prevalence and 5.49% for seller history. July and August moved in different directions. [Model card](../model-card.md) · [Evaluation protocol](../../docs/protocol.md)

| Daily capacity | Review slots across 12,796 approvals | Random hits | Highest price | History | Model | Risk × price |
|---|---:|---:|---:|---:|---:|---:|
| 1% | 127 | 4 | 7 | 5 | 10 | 6 |
| 5% | 639 | 27 | 34 | 46 | 28 | 32 |
| 10% | 1,279 | 61 | 60 | 79 | 50 | 53 |
| 20% | 2,559 | 118 | 109 | 142 | 97 | 111 |

Hits count confirmed late deliveries. At 5%, history captured 46 of 600 known late cases with 13 unknown outcomes in the queue. That gives 7.35% precision among known outcomes, 7.20% per allocated slot and 1.54 times the overall confirmed yield. The advantage varied by month. History found 31 cases in July and 15 in August, while a single seeded random sample found eight and 19. The model led at the smallest capacity only. Treat this as a short, uncertain historical comparison.

For a value-focused review, the highest-price queue captured BRL 33,145.38 in confirmed late value at 5%, compared with BRL 30,368.63 for conditional risk times price. The highest-price queue led on this objective at all four capacities. High price alone cannot establish financial harm. Inspect costly exceptions separately and collect fresh outcomes before choosing an order-level policy.
