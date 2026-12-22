$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$dir=New-Item -ItemType Directory -Force artifacts/powerbi/gallery
foreach($file in Get-ChildItem artifacts/runs/resume/captures/*.jpg){
 $img=[Drawing.Bitmap]::new($file.FullName)
 $canvas=$img.Clone([Drawing.Rectangle]::new(83,110,989,576),$img.PixelFormat)
 $canvas.Save((Join-Path $dir ($file.BaseName+'.png')),[Drawing.Imaging.ImageFormat]::Png)
 $canvas.Dispose()
 $img.Dispose()
}
$captions=@('Start with 99,441 orders across Brazil','Open the destination filter','Acre has 81 orders','Clear the filter to recover the national total','Check severity and corridor performance','Compare sellers on volume and uncertainty','Open the seller context menu','Choose the Action Centre drill-through','Examine the selected seller and 168 late orders')
$html=@'
<!doctype html><html lang="en"><meta charset="utf-8"><title>MARKETPULSE | Desktop walkthrough</title>
<style>body{background:#0b1220;color:white;max-width:990px;margin:2em auto;font:18px system-ui}img{width:100%}button{padding:.7em;background:#66e7dd;border:0;border-radius:.4em;margin-right:1em}small{color:#bdcee4}</style>
<h2>MARKETPULSE &nbsp; / &nbsp; Investigating a seller</h2><small>Recorded steps in Power BI Desktop • Sampled screen captures from the interaction test before final layout edits • Private</small>
<p id="caption"></p><img id="frame" alt="Power BI report"><p><button onclick="go(-1)">Previous</button><button onclick="toggle()" id="play">Play</button><button onclick="go(1)">Next</button></p>
<script>
'@
$html+='const captions='+($captions|ConvertTo-Json -Compress)+';'
$html+=@'
let i=0,timer
function go(step){i=(i+step+captions.length)%captions.length
document.querySelector('#frame').src='0'+(i+1)+'-'+['Executive','States','Acre','Reset','Delivery','Sellers','Context','Drill','Focus'][i]+'.png'
document.querySelector('#caption').textContent=(i+1)+' / 9    '+captions[i]}
function toggle(){if(timer){clearInterval(timer);timer=null}else{timer=setInterval(()=>{go(1);if(i===8)toggle()},4000)}
document.querySelector('#play').textContent=timer?'Pause':'Play'}
go(0)</script></html>
'@
Set-Content ($dir.FullName+'/walkthrough.html') $html -Encoding utf8
