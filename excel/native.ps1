$ErrorActionPreference='Stop'
$path=(Resolve-Path artifacts/excel/MARKETPULSE_Operations_Intelligence.xlsx).Path
$root=(Resolve-Path artifacts/exports).Path
$app=New-Object -ComObject Excel.Application
try {
 $app.Visible=$false
 $app.DisplayAlerts=$false
 $book=$app.Workbooks.Open($path,0,$false)
 $region=$book.Worksheets.Item("Regions")
 $book.Queries.Add('ExportRoot',('"' + $root + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]')) | Out-Null
 $book.Queries.Add('RegionFeed',(Get-Content excel/power_query/Regions.m -Raw)) | Out-Null
 $region.Range("B36").Value2="Refresh check from Power Query"
 $connection='OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=RegionFeed;Extended Properties=""'
 $list=$region.ListObjects.Add(0,$connection,$null,1,$region.Range("B38"))
 $list.Name='RegionLive'
 $query=$list.QueryTable
 $query.CommandType=2
 $query.CommandText='SELECT * FROM [RegionFeed]'
 $query.BackgroundQuery=$false
 if (!$query.Refresh($false)) {throw 'Refresh failed'}
 Write-Output "RegionFeed $($list.ListRows.Count)"
 if ($list.ListRows.Count -ne 27) {throw 'Refresh size'}
 $book.Save()
 $region=$book.Worksheets.Item('Pareto')
 $cache=$book.PivotCaches().Create(1,'RegionLive',6)
 $pivot=$cache.CreatePivotTable($region.Range('B16'),'RegionPivot')
 $pivot.PivotFields('state').Orientation=1
 foreach($key in 'orders','eligible','late','exposure') {
   $field=$pivot.AddDataField($pivot.PivotFields($key),"Total $key",-4157)
   $field.NumberFormat='#,##0.00'
 }
 $region.Range("B14").Value2="Refreshable regional totals"
 $pivot.RefreshTable() | Out-Null
 $book.Save()
 Write-Output "Pivot $($pivot.TableRange2.Address())"
 $sc=$book.SlicerCaches.Add2($pivot,'state')
 $sc.Slicers.Add($region,[Type]::Missing,'RegionSelector','Destination',300,650,155,300) | Out-Null
 $book.Save()
 Write-Output 'Slicer saved'
 $scenario=$book.Worksheets.Item('Scenarios')
 $scenario.Range('B14').Value2='Target rate'
 $scenario.Range('C14').Formula='=C7'
 foreach($i in 15..21) {$scenario.Range("B$i").Value2=[double](($i-13)/100)}
 $scenario.Range('B15:B21').NumberFormat='0.00%'
 $scenario.Range('B14:C21').Table([Type]::Missing,$scenario.Range('C5')) | Out-Null
 $app.CalculateFull()
 Write-Output "Sensitivity $($scenario.Range('C15').Value2)"
 if ([math]::Abs($scenario.Range('C15').Value2-4604.6) -gt .01) {throw 'Sensitivity mismatch'}
 $scenario.Range('C15:C21').NumberFormat='#,##0.00'
 $book.Save()
 $app.CalculateFull()
 Write-Output "Highest count $($scenario.Range('C26').Text)"
 if ($scenario.Range('C26').Value2 -ne $app.WorksheetFunction.Max($book.Worksheets.Item('Actions').ListObjects.Item('MP_queue').ListColumns.Item('late').DataBodyRange)) {throw 'Volume ranking failed'}
 $book.Save()
} finally {
 if ($book) {$book.Close($false)}
 $app.Quit()
 [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($app)
}
