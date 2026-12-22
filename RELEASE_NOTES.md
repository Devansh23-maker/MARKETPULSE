# MARKETPULSE v1.0.0

This source snapshot is derived from the privately audited revision `7c4a85f6bd506d49d7a12c4c3fe739e30a35880b`. It starts a separate publication history. The original audit and private evidence stay with the maintainer.

## What changed in RC1

- Excel Scenarios now uses late volume for the displayed list and total. The first 25 sellers account for BRL 210,897.96 in late product value.
- The five-page Power BI report gained clearer titles, description text and tab ordering. The underlying model definitions were preserved.
- The private Windows rebuild passed 33 tests with three pandas deprecation warnings. The audit reconciled 8,034 values in 618 reporting groups. These are historical results from the maintainer’s environment.

## What the evidence supports

The volume ranking covered 1,281 of 5,980 subsequent late orders compared with 796 for the weighted rule across seven two-month windows at 25 seller slots. Higher delivery volume explains why incident coverage and late rate can move in opposite directions. Exposure does not measure savings.

The approval-time model remains offline. Its locked average precision of 4.77% trailed seller history at 5.49%. The [model card](reports/model-card.md) explains the uncertainty, calibration, baselines and capacity dependence. No experiment was repeated to prepare this distribution.

## Scope

The source includes the pipeline, SQL, tests, notebook code, private-build utilities, original chart and aggregate reports. Acquire the [inputs](data/README.md) separately. [Rebuild instructions](docs/runbook.md) describe the Windows setup. Scripts for native acceptance and predictive verification depend on private evidence. A new checkout cannot certify the historical run by itself.

The gallery, screenshots, datasets, row-level exports, fitted estimator, database, native reports, workbooks and Git history are excluded. See [attribution and terms](NOTICE.md).
