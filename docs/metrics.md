# Metric and decision contract

Marketplace operations owns the purchase cohort and investigation rules. Acquisition owns lead cohorts. Each ratio uses sums or distinct counts at the selected grain and is blank when undefined. The order population retains cancelled, unresolved and unavailable orders. Unresolved excludes delivered, canceled and unavailable. Complete is an analysis window assumption based on sparse edges. It does not guarantee every outcome has matured.

| Measure | SQL fields or expression | Excel equivalent | DAX measure | Validation |
|---|---|---|---|---|
| Orders and customers | count rows and distinct buyer | SUM of monthly orders, distinct buyer via model | Orders, Customers | raw CSV counts and customer match |
| GMV | sum ordered item price on delivered orders | SUM of monthly gmv | Delivered GMV | source cents and regional DAX |
| AOV | GMV / orders with known delivered value | SUM(gmv) / SUM(valued) | AOV | valued count and denominator |
| Cancellation | canceled / all orders | SUM(canceled) / SUM(orders) | Cancellation | status partition |
| Late rate | positive date differences / observed delivered differences | SUM(late) / SUM(eligible) | Late rate | early + same + late |
| Coverage | count(delay) / delivered | eligible / delivered | Coverage | missing arrival audit |
| Exposure | sum known late item prices | SUM(exposure) | Exposure | raw and category checks |
| Exposure share | exposure / eligible known value | ratio of exported totals | Exposure share | compare eligible item sum |
| Quality | mean order rating, reviewed only | mean reviewed scores | Mean review | repeat with latest score |
| Lead conversion | valid close by contact day + 90 / mature valid leads | weighted by mature lead counts | Conversion | preserve leads with no deals |

For Excel use guarded division such as IF(denominator=0,"",numerator/denominator). Monthly distinct customers and per-category order counts are nonadditive. Never sum them for totals. Purchased items include separate freight. Delivered product plus freight sums the two known components for delivered orders. Payments include every status. An order with unknown product value contributes no observed price. A partially valued order contributes only known items and should be flagged via priced < units. No such partial item records appeared here.

Seller reliability covers January 2017 through August 2018 eligible deliveries with one identifiable seller. Match by calendar quarter, destination state and order category, including a separate Mixed bucket. Leave out the seller's own observations. Require five other orders in a cell. Average observed late indicator minus matched cell rate over covered orders. Require at least 50% peer coverage, 30 eligible orders and 10 rated orders. The remaining eligible sellers enter insufficient.csv. Sellers with no eligible orders have no score. Wilson 95% limits are descriptive. Severity is mean days late among positive delays, defined as zero when there are no delays. Dissatisfaction uses order-average stars at most two.

164 cancellations lack a seller. Keep cancellation as a separate identified-seller diagnostic across all statuses. Remove its 10 points for everyone. For each component use (average ascending rank minus 0.5) divided by pool size. Priority = 100 × (25 gap + 25 exposure + 15 late volume + 15 severity + 10 dissatisfaction) / 90 on these percentiles. Driver is the largest weighted contribution. Break ties by seller ID. Use volume_queue.csv when incident coverage is the goal. Exposure and volume have Spearman correlation about 0.83, so the weighted score can count scale twice. Alternative weights, minimums and severe counts replace a component only in separately labelled runs. Overlap uses K as denominator. Shares cover the whole attributable eligible population. Pareto sorts by one measure at a time.

Confidence intervals use Wilson score limits for sellers, Welch mean differences for group contrasts and 399 paired row bootstrap samples for Spearman. The six raw probabilities are adjusted together with Holm. Floating-point underflow can display an extremely small p-value as zero. Repeated entities and unbalanced observation windows preclude causal or confirmatory claims. See the registered practical thresholds and review coverage.
