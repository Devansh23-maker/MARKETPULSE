# Operations workbook

**RC1 uses late volume throughout Scenarios.** At capacity 25, C8 and D26:D50 both give BRL 210,897.96. The earlier workbook mixed the weighted total of BRL 134,902.49 with the volume list. C7 remains a continuous estimate. At 5%, a reduction of 1,710.5 implies at least 1,711 whole incidents at fixed volume.

Open the verified RC1 copy under `artifacts/rc/excel` in Excel Desktop. Its queries reference the isolated rebuild exports. Fresh builds write to `artifacts/excel`. Compare Control with Reconciliation, then use Seller Lookup and Scenarios. Edit only yellow inputs. The scenario table tests targets from 2% to 8%. Sort or filter Actions without changing rank values.

Control is based on MP_monthly. The source snapshot is rebuilt by the pipeline. Power Query uses ExportRoot, an absolute local folder. To relocate, change ExportRoot under Data, Queries & Connections, Edit, Manage Parameters. Refresh All reloads RegionFeed and OrderFeed. The Regions table near row 38 feeds the Pareto pivot. Its state slicer filters that pivot only. The upper regional snapshot and the other exported tables require a pipeline rebuild for new source files. Close Excel before rebuilding.

The local Excel model links Query[state] to MP_regions[state], Query[month] to MP_monthly[month] and Query[seller_id] to MP_queue[seller_id]. The latter table has only ranked sellers. Blank members include other sellers and orders lacking attribution. Live GMV sums the query rows. Product GMV and Late share are monthly snapshot measures. Use Live GMV for regional filtering.

Run excel/verify.ps1 from PowerShell after generation. Test edits are discarded. The script requires the verified Olist snapshot. Update source control totals after independently reviewing a new release. Native scripts require a Windows Excel edition with model access. XlsxWriter alone creates the offline workbook.
