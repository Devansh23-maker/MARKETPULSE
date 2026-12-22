# Desktop project and local preview

**RC1** uses the private five-page `artifacts/rc/desktop/MARKETPULSE RC1.pbix`. The captures and native projects are excluded from this distribution. To recreate the presentation in a fresh RC workspace with the accepted predictive project present, run `python -m release.format_report` once. It requires an absent desktop target folder. Open the new PBIP, refresh, verify the filters, then save a separate PBIX. Keep all imported files private. The four-page instructions below describe the earlier core build.

Open artifacts/powerbi/MARKETPULSE.pbip on the same Windows machine in Power BI Desktop. This is a generated PBIR project with an import model. The verified local report is artifacts/powerbi/MARKETPULSE.pbix. The refreshed editable copy is artifacts/accepted/MARKETPULSE.pbip. Use these for review. The clean generated PBIP requires a first import and may open blank. The separate Operations.html file is an interactive wireframe using local aggregates. It can be opened without a server.

1. Confirm that Desktop shows the project name and four report pages. If file association fails, use File, Open, Browse. Record any load error before editing. The generated project can be regenerated with python -m src.bi.
2. Check ExportRoot in Transform data, Manage parameters. Use the absolute artifacts/exports directory. Refresh schema and data. Page styles are embedded. Verify readable foreground, page spacing, tooltips, navigation and empty states. Clear a selection with the slicer eraser or deselect the entry. Right-click a seller to drill through to Action Centre. Use the slicer headers for current date and state context.
3. Compare Executive with raw-audit.json. At all dates and states expect 99,441 orders, 96,096 buyers and BRL 13,221,498.11 GMV. RJ alone has 12,350 eligible deliveries and BRL 1,759,651.13 GMV. August 2018 has 6,512 orders. Check a sparse month and a state with no results.
4. Verify Delivery durations against stages.csv and review scores against reviews.csv. Stages are full-history summaries. Seller and Action Centre queue values use a fixed cohort. Check the top 25 against sensitivity.csv. Export visual data locally and compare to SQL. CategoryOrders groups item values by order and product category. Compare its distinct counts and additive prices against categories.csv. Select two categories and confirm the distinct union, including mixed baskets.
5. Save the verified report as artifacts/powerbi/MARKETPULSE.pbix. Capture clean report-only screenshots and a walkthrough after testing. No uploads.

```mermaid
flowchart LR
 Months --> Orders
 Regions --> Orders
 Months --> CategoryOrders
 Regions --> CategoryOrders
 Sellers --> Orders
 Sellers --> Queue
 Leads
 Stages
 Sensitivity
```

Each arrow is a single-direction one-to-many link. Months denote purchase month. Acquisition, stages and sensitivity are intentionally separate. State and purchase filters cannot re-score a fixed ranking or filter the leads. The report currently uses cards, selectors and comparison tables. Its chart presentation, dynamic controls and cross-filter behaviour still require desktop review.

[Microsoft report definition reference](https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/report-definition)

## Local cross-check
Run .\powerbi\reconcile.ps1 -Port <current-port> from the root with the intended MARKETPULSE Desktop model open. Use the loopback listener of its child msmdsrv process. Ports change at each launch. Then run .\.venv\Scripts\python.exe -m src.history followed by .\.venv\Scripts\python.exe -m src.desktop_audit. Reject an empty export. The audit requires PostgreSQL. Keep the captured gallery private. The nine recorded steps document the interaction test before final heading and table edits. Files 10 through 13 show the refreshed final pages.
