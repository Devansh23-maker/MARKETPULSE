# Independent reconstruction and release review

The audit uses separate source parsing and aggregation logic within the project. No outside reviewer or production trial was involved.

| Review area | Weight | Evidence and conclusion |
|---|---|---|
| Correctness | 20% | Original CSV controls cover national, regional and monthly totals. Separate item and payment sums survive the 3 × 2 × 2 fixture. Count distinct orders across mixed categories, sum only selected lines. |
| Engineering | 15% | SHA-256 matched all eleven archive members and the calendar manifest. Native import needed enhanced metadata. A blank second instance was rejected. Reopening the Desktop-saved model and refreshing the corrected pages restored the verified totals. |
| Database | 10% | Loads 6 and 7 both produced 99,441 orders, 112,650 items, 99,224 reviews and 103,886 payments. The isolated cluster passed 29 failure checks and fixture assertions. |
| Statistics | 15% | Six exploratory contrasts use adjusted probabilities. Shared sellers and selective review coverage limit confidence. Eight delivered orders lack eligible timing. Follow-up requires mature cohorts. |
| Python | 10% | A pandas control and SQL CUBE matched 13 DAX measures in 618 cells of the grouping lattice including the total. Empty ratios stayed blank. For event counts only, no matching events count as zero. AOV tolerance is 0.000051 for four-decimal currency division. |
| Decisions | 10% | PostgreSQL independently rescored frozen memberships at three capacities in seven periods. Volume led every period at 25. Repeated sellers preclude treating them as independent trials. |
| Usability | 10% | Excel refreshed three queries, three relationships and three measures. RJ returned 12,350 eligible and BRL 1,759,651.13. Desktop rendered four pages. Acre returned 81 orders and BRL 15,930.97, reset restored 99,441, and drill-through showed 168 late orders. |
| Reproduction | 5% | Compare saved local evidence with the checkpoint before reuse. An unrefreshed PBIP is insufficient. A different machine requires a new ExportRoot and native checks. |
| Documentation | 5% | Executive brief, real page images, sampled interaction recording, runbook and interview guide. Keep the walkthrough private because it contains seller identifiers. |

The weights guide review. Gate failures cannot be averaged away. The federal calendar contains 1,096 consecutive dates and 27 national holidays. The date window excludes approval and includes promise. No observed carrier schedule is available. Missing seller mappings and non-random cancellation attribution limit the investigation queue.

## Release checklist

- Keep raw inputs, local logs, IDs, models, connection paths, workbook and imported report out of Git. Inspect staged files and aggregate images. Respect Olist attribution and ShareAlike terms.
- Recheck format portability on a second installation when available. Locale controls digit grouping. Scroll the category table horizontally for full amounts. The blank seller row includes orders without a single attributable seller.
- Review category labels and drill-through with an operator before deployment. Never treat an investigation as financial savings. External publication requires a separate owner decision.

## Interview evidence

- Built an order-grain PostgreSQL and pandas workflow and reconciled 8,034 Power BI measure values across 618 groups.
- Tested competing seller queues in seven disjoint purchase periods, increasing measured incident coverage from 13.31% to 21.42% at fixed capacity in the historical replay.

## Post-model audit and improvement priorities

The independent replay reconstructed every holdout label from original order records, checked 132 seller and lane histories against direct filters and regenerated 86,484 pre-test rows without the holdout. Reloaded probabilities and threshold decisions matched. Desktop returned the original 618 groups and the full six predictive tables. The historical extension is verified locally. The deployment decision is negative. See [model card](../model-card.md).

| Priority | Area | Next step | Benefit | Risk | Effort |
|---|---|---|---|---|---|
| 1 | Architecture | Version checkout promises and seller assignments | Establish feature provenance | Incomplete snapshots | Large |
| 2 | Decision quality | Run a prospective comparison of volume, history and value | Test stability and workload | Selection effects | Large |
| 3 | Statistics | Extend rolling windows and block resampling | Quantify shared shocks | Few independent periods | Medium |
| 4 | Reproduction | Validate on a second Desktop and Excel installation | Check version portability | Locale differences | Medium |
| 5 | Usability | Review compact columns and reset behaviour with operators | Reduce reading errors | Screen variation | Small |
| 6 | Automation | Capture evidence through a version-aware acceptance bundle | Simplify fresh setup | Native format drift | Medium |
| 7 | Performance | Repeat cold and warm query benchmarks | Separate cache effects | Measurement noise | Small |
