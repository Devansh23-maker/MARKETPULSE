param([string]$Workbook='artifacts/excel/MARKETPULSE_Operations_Intelligence.xlsx')
$ErrorActionPreference='Stop'
$path=(Resolve-Path $Workbook).Path
$app=New-Object -ComObject Excel.Application
try {
 $app.Visible=$false
 $app.DisplayAlerts=$false
 $book=$app.Workbooks.Open($path,0,$true)
 $app.CalculateFullRebuild()
 foreach ($s in $book.Worksheets) {
   Write-Output "$($s.Name) $($s.UsedRange.Rows.Count) $($s.Range('C6').Text)"
   if ($s.UsedRange.Find('####') -ne $null) {Write-Output 'Check widths'}
 }
 $control=$book.Worksheets.Item('Control')
 $cases=$book.Worksheets.Item('Scenarios')
 $lookup=$book.Worksheets.Item('Seller Lookup')
 foreach($r in 5..11) {Write-Output "$r $($control.Range("C$r").Text) $($cases.Range("C$r").Text) $($lookup.Range("C$r").Text)"}
 if ($control.Range('C5').Value2 -ne 99441 -or [math]::Abs($control.Range('C8').Value2-13221498.11) -gt 0.001 -or $lookup.Range('C6').Value2 -ne 1) {throw 'Totals or lookup'}
 if ($cases.Range('C26').Value2 -ne 168 -or $cases.Range('C50').Text -eq '' -or $cases.Range('C51').Text -ne '') {throw 'Initial seller list'}
 $queue=@(Import-Csv artifacts/exports/volume_queue.csv)
 if ($queue.Count -ne 596) {throw 'Unexpected reference cohort'}
 foreach($cap in 25,1,10,50,596,0) {
   $cases.Range('C6').Value2=[double]$cap
   $app.CalculateFull()
   $rows=$cases.Range('B26:D621').Value2
   $sum=[decimal]0
   for ($i=1; $i -le $queue.Count; $i++){
     if ($i -gt $cap) {
       if ($rows[$i,1] -or $rows[$i,2] -or $rows[$i,3]) {throw "Unexpected row $i at $cap"}
       continue
     }
     $expected=$queue[$i-1]
     $amount=[decimal]::Parse($expected.exposure,[cultureinfo]::InvariantCulture)
     if ($rows[$i,1] -ne $expected.seller_id) {throw "Seller $i at $cap"}
     if ([int]$rows[$i,2] -ne [int]$expected.late) {throw "Incident count $i at $cap"}
     if ($rows[$i,3] -isnot [double] -or [math]::Abs($rows[$i,3]-[double]$amount) -gt 0.000001) {throw "Exposure $i at $cap"}
     $sum+=$amount
   }
   $value=$cases.Range('C8').Value2
   if ($value -isnot [double] -or [math]::Abs($value-[double]$sum) -gt .0001) {throw "Scenario total mismatch at $cap"}
   Write-Output "Volume order and exposure verified for $cap slots, BRL $sum"
 }
 foreach($bad in -1,1.5,597,'missing',$null) {
   if ($null -eq $bad) {$cases.Range('C6').ClearContents() | Out-Null}
   elseif ($bad -is [string]) {$cases.Range('C6').Value2=[string]$bad}
   else {$cases.Range('C6').Value2=[double]$bad}
   $app.CalculateFull()
   if ($cases.Range('C8').Text -ne '' -or $cases.Range('B26').Text -ne '') {throw 'Invalid capacity exposed a result'}
 }
 $cases.Range('C6').Value2=10.0
 $app.CalculateFull()
 if ($cases.Range('C35').Text -eq '' -or $cases.Range('C36').Text -ne '') {throw 'Seller list failed to resize'}
 $cases.Range('C5').Value2=0.15
 $cases.Range('C6').Value2=0.0
 $app.CalculateFull()
 if ($cases.Range('C7').Value2 -ne 0 -or $cases.Range('C8').Value2 -ne 0) {throw 'Boundary'}
 $cases.Range('C5').ClearContents() | Out-Null
 $app.CalculateFull()
 if ($cases.Range('C7').Text -ne '') {throw 'Missing target'}
 Write-Output "Excel $($app.Version) recalculated. Queries $($book.Queries.Count)"
 if ($book.Queries.Count -lt 3) {throw 'Incomplete native queries'}
 $book.RefreshAll()
 $app.CalculateUntilAsyncQueriesDone()
 $pivot=$book.Worksheets.Item('Pareto').PivotTables('RegionPivot')
 $pivot.RefreshTable() | Out-Null
 $sc=$book.SlicerCaches.Item(1)
 foreach ($item in $sc.SlicerItems) {
   if ($item.Name -ne 'RJ') {$item.Selected=$false}
 }
 $rj=$pivot.GetPivotData('Total eligible').Value2
 if ($rj -ne 12350) {throw "RJ filter $rj"}
 $sc.ClearManualFilter()
 if ($pivot.GetPivotData('Total eligible').Value2 -ne 96470) {throw 'Clear filter'}
 $model=$book.Model
 Write-Output "RJ $rj. Model relationships $($model.ModelRelationships.Count). Measures $($model.ModelMeasures.Count)"
 if ($model.ModelRelationships.Count -ne 3) {throw 'Missing relationships'}
 $cn=$model.DataModelConnection.ModelConnection.ADOConnection
 $rs=$cn.Execute('EVALUATE ROW("All",[Live GMV],"RJ",CALCULATE([Live GMV],MP_regions[state]="RJ"),"Late",[Late share])')
 Write-Output "DAX $($rs.Fields.Item(0).Value) $($rs.Fields.Item(1).Value) $($rs.Fields.Item(2).Value)"
 if ([math]::Abs($rs.Fields.Item(0).Value-13221498.11) -gt .001 -or [math]::Abs($rs.Fields.Item(1).Value-1759651.13) -gt .001) {throw 'DAX totals'}
} finally {
 if ($book) {$book.Close($false)}
 $app.Quit()
 [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($app)
}
