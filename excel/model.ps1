$ErrorActionPreference='Stop'
$path=(Resolve-Path artifacts/excel/MARKETPULSE_Operations_Intelligence.xlsx).Path
$app=New-Object -ComObject Excel.Application
try {
 $app.Visible=$false
 $app.DisplayAlerts=$false
 $book=$app.Workbooks.Open($path,0,$false)
 $model=$book.Model
 $model.Initialize()
 if ($model.ModelMeasures.Count -eq 0) {
 foreach ($name in 'MP_regions','MP_monthly','MP_queue') {
   $cn=$book.Connections.Add2("Model $name","Local snapshot","WORKSHEET;$path",$name,7,$true,$false)
   Write-Output $cn.Name
 }
 $model.Refresh()
 foreach ($t in $model.ModelTables) {Write-Output "$($t.Name) $($t.RecordCount)"}
 $mt=$model.ModelTables.Item('MP_monthly')
 $model.ModelMeasures.Add("Late share",$mt,"DIVIDE(SUM(MP_monthly[late]),SUM(MP_monthly[eligible]))",$model.ModelFormatPercentageNumber($true,2)) | Out-Null
 $model.ModelMeasures.Add("Product GMV",$mt,"SUM(MP_monthly[gmv])",$model.ModelFormatDecimalNumber($true,2)) | Out-Null
 $book.Save()
 Write-Output "Model measures $($model.ModelMeasures.Count)"
 }
 $book.Queries.Add('OrderFeed',(Get-Content powerbi/power_query/Orders.m -Raw)) | Out-Null
 $connection='OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=OrderFeed;Extended Properties=""'
 $book.Connections.Add2('Query - OrderFeed','Local orders',$connection,'SELECT * FROM [OrderFeed]',2,$true,$false) | Out-Null
 $app.CalculateUntilAsyncQueriesDone()
 foreach ($t in $model.ModelTables) {Write-Output "$($t.Name) $($t.RecordCount)"}
 $fact=$model.ModelTables.Item('Query')
 $mt=$model.ModelTables.Item('MP_monthly')
 if ($fact.RecordCount -ne 99441) {throw 'Check order feed'}
 $model.ModelRelationships.Add($fact.ModelTableColumns.Item('state'),$model.ModelTables.Item('MP_regions').ModelTableColumns.Item('state')) | Out-Null
 $model.ModelRelationships.Add($fact.ModelTableColumns.Item('month'),$mt.ModelTableColumns.Item('month')) | Out-Null
 $model.ModelRelationships.Add($fact.ModelTableColumns.Item('seller_id'),$model.ModelTables.Item('MP_queue').ModelTableColumns.Item('seller_id')) | Out-Null
 $model.ModelMeasures.Add('Live GMV',$fact,"SUM('Query'[gmv])",$model.ModelFormatDecimalNumber($true,2)) | Out-Null
 Write-Output "Relationships $($model.ModelRelationships.Count)"
 $book.Save()
} finally {
 if ($book) {$book.Close($false)}
 $app.Quit()
 [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($app)
}
