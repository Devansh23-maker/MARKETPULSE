param([Parameter(Mandatory)][int]$Port)
$ErrorActionPreference='Stop'
$server=Get-NetTCPConnection -State Listen -LocalPort $Port -LocalAddress '127.0.0.1'
$engine=Get-CimInstance Win32_Process -Filter "ProcessId=$($server.OwningProcess)"
$desktop=Get-Process -Id $engine.ParentProcessId
if ($engine.Name -ne 'msmdsrv.exe' -or $desktop.ProcessName -ne 'PBIDesktop' -or $desktop.MainWindowTitle -notmatch 'MARKETPULSE Predictive') {throw 'Select the MARKETPULSE model only'}
$path='C:/Program Files/Microsoft Office/root/Office16/ADDINS/Microsoft Power Query for Excel Integrated/bin'
$asm=[Reflection.Assembly]::LoadFrom("$path\Microsoft.PowerBI.AdomdClient.dll")
$type=$asm.GetExportedTypes() | Where-Object Name -eq AdomdConnection
$conn=[Activator]::CreateInstance($type)
$conn.ConnectionString="Data Source=localhost:$Port"
$conn.Open()
function Export-MeasureCheck([string]$Name,[string]$Dax){
 $cmd=$conn.CreateCommand()
 $cmd.CommandText="EVALUATE $Dax"
 $rd=$cmd.ExecuteReader()
 $rows=while($rd.Read()){
   $values=[ordered]@{}
   for($j=0;$j -lt $rd.FieldCount;$j++){
     $key=$rd.GetName($j).Split('[')[-1].TrimEnd(']')
     $values[$key]=$rd.GetValue($j)
   }
   [pscustomobject]$values
 }
 $rd.Close()
 $rows | Export-Csv -Encoding utf8 -LiteralPath "artifacts/models/desktop-$Name.csv"
 Write-Output "$Name $(@($rows).Count)"
}
try {
 $metrics='"orders",[Orders],"buyers",[Customers],"gmv",[Delivered GMV],"aov",[AOV],"eligible",[Eligible],"late",[Late],"rate",[Late rate],"coverage",[Coverage],"cancel",[Cancellation],"exposure",[Late product value],"share",[Exposure share],"severe",[Severe],"holiday",[Holiday orders]'
 Export-MeasureCheck overall "ROW($metrics)"
 Export-MeasureCheck months "SUMMARIZECOLUMNS(Months[month],$metrics,`"growth`",[Growth])"
 Export-MeasureCheck states "SUMMARIZECOLUMNS(Regions[state],$metrics)"
 Export-MeasureCheck cross "SUMMARIZECOLUMNS(Regions[state],Months[month],$metrics)"
 Export-MeasureCheck category 'CALCULATETABLE(ROW("orders",[Category orders],"gmv",[Category GMV],"exposure",[Category exposure]),CategoryOrders[category] IN {"health_beauty","watches_gifts"})'
 Export-MeasureCheck empty "CALCULATETABLE(ROW($metrics),Regions[state]=`"ZZ`")"
 Export-MeasureCheck other 'ROW("conversion",[Conversion],"ranked",[Ranked sellers],"queue_value",[Queue exposure])'
 foreach($table in 'Cases','Checkpoints','Drift','Curve','Comparison','Calibration'){
  Export-MeasureCheck $table "'$table'"
 }
 Export-MeasureCheck scores 'ROW("Labelled",[Test Labelled],"Prevalence",[Test Prevalence],"ModelAP",[Test ModelAP],"HistoryAP",[Test HistoryAP])'
}finally{$conn.Close()}
