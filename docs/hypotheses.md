# Exploratory analysis plan
Before inference, lock one family of six two-sided comparisons, alpha .05, Holm correction. Use Jan 2017 through Aug 2018 purchase cohorts, delivered with observable delays, single identifiable seller. Pairwise complete records. Repeat analysis uses first delivered purchases with mature follow-up. Random seed 2601. Independent order intervals are exploratory because sellers and customers recur. Report review coverage and use latest instead of mean as sensitivity.

| Contrast | Effect | Practical threshold | Main confounders |
|---|---|---|---|
| Late vs on time | Mean review stars | 0.3 | category, response |
| Interstate vs within state | Late proportion difference | .02 | distance, promise |
| Prefix distance and freight | Spearman rho | .2 | mass, volume |
| Largest category vs others | Late proportion difference | .02 | seller mix |
| National holiday in promise vs none | Late proportion difference | .02 | window length, season |
| Late vs on time | 90-day post-delivery repeat difference | .01 | buyer lifecycle, price |

Use Welch intervals for binary and star mean differences and bootstrap paired observations for correlation. Preserve extremes. Changes are associations. No causal interpretation or confirmatory decisions.
