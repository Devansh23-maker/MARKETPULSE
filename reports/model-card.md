# Conditional delivery lateness | Historical validation

**Decision. Keep the investigation queue based on volume. Do not deploy the approval model.** Smoothed seller history is the research comparator to retain for order ranking. Its observed advantage has substantial uncertainty. The best probability baseline by Brier score was constant prevalence.

## Scope and selection

Predict arrival after the estimated date conditional on eventual delivery with valid times. Olist has neither a real-time feature log nor an intervention trial. [Design](../docs/protocol.md) and [availability](../docs/availability.md) document assumptions. July and August 2018 include 12,796 approvals and 12,517 labelled examples with 600 late events. Exclude 109 shipped, 71 cancelled, 36 invoiced, 25 unavailable, one processing and 37 delivered records (three missing arrivals and 34 arrivals no later than approval). These exclusions can bias risk. Retain every approval in the queue simulation. There are 25 missing values for basket price, 237 without an attributable seller and 2,000 with an observed acquisition age. 12,788 estimates follow approval. Revised promises cannot be identified, so future promised-window features were excluded.

In three expanding validation months mean average precision rose from 16.04% for transaction features to 21.47% with destination and 21.70% with histories. Adding holidays yielded 21.43% and adding acquisition yielded 21.28%. Acquisition age had no observations in the earliest training data and the imputer dropped it there. These are diagnostics on matched cohorts. The six predeclared comparisons selected the full logistic model, ahead of forest 20.66%, boosting 20.47%, tree 18.11%, history 14.64% and prevalence 12.82%. Keep the three-block variant for future prospective testing. No reselection on the holdout.

The final fit used 53,266 rows. Sigmoid recalibration and F1 threshold selection used 13,538 April–May records with outcomes before July. The locked threshold is 0.0612800008. The holdout remained separate. Prior seller and seller–destination rates use (late + 1) / (observed + 15), with current ties excluded.

| Frozen approach | Holdout AP | Brier |
|---|---:|---:|
| Constant | 4.79% | 0.04572 |
| Seller history | 5.49% | 0.04678 |
| Logistic | 4.77% | 0.04961 |
| Decision tree | 4.66% | 0.04859 |
| Random forest | 4.51% | 0.04713 |
| Histogram boosting | 4.59% | 0.04847 |
| Calibrated logistic | 4.77% | 0.04614 |

## Why the threshold fails

132 true positives and 3,016 false positives give precision 4.19%. Missing 468 late cases gives recall 22%. True negatives total 8,901. F1 was 7.04%, ROC-AUC 0.493 and log loss 0.1978. Calibration reduced squared error but preserved the ranking. Mean score was 5.18% against 4.79% observed. Mean absolute decile calibration gap weighted by bin size was 1.68 percentage points.

July observed 3.21% against 5.38% predicted. August observed 6.27% against 4.99% predicted. AUC fell from 0.588 to 0.462. New identifiable sellers with no observed delivery history contributed 540 orders and 25 positives, with AUC 0.403. No mechanism for the shift is established. Permuting seller rate once reduced AP by only 0.16 percentage points. Negative permutation differences are possible with noise and correlated inputs.

300 calendar-week bootstrap replicates give a descriptive 95% AP range of 3.91–6.10% and an AP difference versus history of −2.60 to +0.83 percentage points. Few blocks and recurring sellers limit precision. The model cannot estimate unconditional failure, causal benefit or savings. Require versioned checkout snapshots and another future validation period before operational use.

The local models folder contains the immutable lock, parameters, versions, persisted estimators, validation and holdout metrics, prediction rows, calibration, PR curve, subgroup tables and independent replay audit. Load only trusted local artifacts with matching digests.
