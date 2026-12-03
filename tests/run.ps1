# Lance la suite de tests dans Edge sans fenêtre. Usage : powershell -File tests\run.ps1
$d = $PSScriptRoot
python -I "$d\mk_test.py" "$d\..\index.html" "$d\test.html" | Out-Null
if (Test-Path "$d\out.html") { Remove-Item "$d\out.html" }
$prof = Join-Path $env:TEMP 'carnet-street-edge'
$p = Start-Process -FilePath 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe' -ArgumentList '--headless=new','--disable-gpu','--no-first-run',"--user-data-dir=$prof",'--virtual-time-budget=5000','--dump-dom',"file:///$($d -replace '\\','/')/test.html" -RedirectStandardOutput "$d\out.html" -PassThru -WindowStyle Hidden
$p.WaitForExit(60000) | Out-Null
python -I "$d\check.py" "$d\out.html"
