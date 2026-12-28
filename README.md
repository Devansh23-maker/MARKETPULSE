# MARKETPULSE

## Interactive public demonstration

[Open MARKETPULSE Operations Intelligence](https://marketpulse-operations-intelligence.aheadcargo2048.chatgpt.site) · [Demo source](demo/README.md) · [Portable core setup](docs/portable-core.md)

Explore published historical seller comparison periods, regional and customer outcomes, and review capacity strategies. The dashboard uses only the approved v1.0.0 aggregate results; it is an interactive historical snapshot and does not connect to a live marketplace or expose private workbooks, reports, data or model artifacts.

The v1.1 development branch adds a portable SQL/Python runner and GitHub Actions synthetic checks while retaining v1.0's native Windows verification and locked ML evidence.

![At 25 seller reviews per window, late volume covered 485 more late orders than the weighted score across seven windows](docs/cover.svg)

**Which 25 sellers should operations investigate first?** Start with past late-order volume when the goal is to cover as many incidents as possible. Use the weighted score to flag high rates and poor customer outcomes for investigation.

[Release notes](RELEASE_NOTES.md) · [Executive brief](reports/executive/brief.md) · [Audit](reports/audit/core.md) · [Metric guide](docs/metrics.md) · [Model card](reports/model-card.md)

| Orders | Eligible deliveries | Late deliveries | Late product value |
|---:|---:|---:|---:|
| 99,441 | 96,470 | 6,534 (6.77%) | BRL 985,924.34 |


## The cost of a review slot

The two rules drew from the same candidate pool at each cutoff. Each selected 25 sellers before the next two months of purchases. A seller could receive no subsequent orders.

| Seven periods from July 2017 through August 2018 | Late volume | Weighted score |
|---|---:|---:|
| Subsequent eligible deliveries at selected sellers | 15,792 | 8,775 |
| Late orders covered out of 5,980 single-seller incidents | **1,281** | 796 |
| Share covered | **21.42%** | 13.31% |
| Late rate among selected deliveries | 8.11% | 9.07% |

The volume rule reached busier sellers. It covered more late orders in all seven windows despite a lower pooled late rate. Equal review slots did not imply equal delivery volume. Sellers recur across windows, so these are seven disjoint purchase periods with dependent observations. [Replay design](reports/methodology/forward-comparison.md) · [Evidence audit](reports/audit/core.md)

In the separate Excel snapshot, the first 25 sellers by volume account for **BRL 210,897.96** in late product value. This is exposure. No intervention, avoided delay or saving was measured.

## Walk through the decision

1. Start with the [executive brief](reports/executive/brief.md). The historical report counted 99,441 orders and 96,096 customers.
2. Check the [delivery definitions](docs/metrics.md). Of 6,534 late deliveries, 4,211 were at least five days late.
3. Review [Excel capacity scenarios](excel/README.md) and the [Power BI measures](powerbi/dax/measures.dax). Native reports require local inputs. Desktop screenshots are excluded.
4. Compare the [order model](reports/model-card.md) with the separate seller review decision.

## From sources to decisions

```mermaid
flowchart LR
  A["Olist commerce<br/>9 CSVs"] --> D
  B["Olist funnel<br/>2 CSVs"] --> D
  C["Federal calendar<br/>2016–18"] --> D
  D[("PostgreSQL 18<br/>order facts")] --> E["SQL marts"]
  A & B --> F["Independent pandas checks"]
  E & F --> G["Reconciliation"]
  G --> H["Excel<br/>capacity scenarios"]
  G --> I["Power BI<br/>5 pages"]
  G --> J["Historical replay"]
  classDef purple fill:#29164b,color:#faf6ff,stroke:#bb93ff
  class A,B,C,D,E,F,G,H,I,J purple
```

[Detailed architecture](docs/architecture.md) · [SQL checks](sql/check.sql) · [Power BI](powerbi/README.md) · [Interview guide](docs/learning/interview.md)

## Why the prediction model stayed offline

Seller review and order triage answer different questions. The order experiment used only features available at approval under the [documented assumptions](docs/availability.md). It predicted lateness conditional on eventual delivery with valid timestamps.

```mermaid
flowchart LR
  A["3 expanding validation folds"] --> B["Fit selected logistic model<br/>53,266 orders"]
  B --> C["Calibrate and set threshold<br/>13,538 orders"]
  C --> D["Freeze before evaluation"]
  D --> E["July–August 2018<br/>12,517 labelled deliveries"]
  D --> F["Operational replay<br/>12,796 approvals"]
  classDef purple fill:#29164b,color:#faf6ff,stroke:#bb93ff
  class A,B,C,D,E,F purple
```

The calibrated model achieved **4.77% average precision**, below seller history (5.49%) and prevalence (4.79%). Its Brier score of 0.04614 also trailed constant prevalence (0.04572, lower is better). Observed lateness rose from 3.21% to 6.27% while mean predictions fell. At 639 review slots across all approvals, history found **46** confirmed late orders versus **28** for the model. Results vary by capacity and the weekly bootstrap interval for the AP difference includes zero. There is insufficient evidence to deploy.

[Locked protocol](docs/protocol.md) · [Baselines, ablations and uncertainty](reports/model-card.md)

## Reproduce the core

Use a fresh Windows workspace with Python 3.13, PostgreSQL 18 binaries and the [11 original CSVs](data/README.md). Native verification requires Excel Desktop and Power BI Desktop. See the [Windows setup guide](docs/runbook.md).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-ml.txt
.\.venv\Scripts\python.exe -m src.pipeline --all
.\.venv\Scripts\python.exe -m src.history
.\.venv\Scripts\python.exe -m pytest -q
```

The core rebuild excludes native report acceptance and frozen prediction evidence. The original estimator, imported workbooks, Desktop files, logs and row-level data remain private. See [release scope](RELEASE_NOTES.md) for clean-run differences.

**Sources** · Olist [ecommerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and [marketing funnel](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist), adapted under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), plus Brazilian federal dates. [Attribution and changes](NOTICE.md)

## Author and licensing

[Devansh23-maker](https://github.com/Devansh23-maker) | v1.0.0

The [MIT License](LICENSE) covers original software. Olist-derived material, including the chart and analytical tables, remains under CC BY-NC-SA 4.0. See [credits and scope](NOTICE.md). This is a noncommercial educational analysis.
