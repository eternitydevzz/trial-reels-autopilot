# Abre el panel en el navegador (http://127.0.0.1:8787). Para cerrarlo: cierra esta ventana.
# Uso (doble clic o en una terminal):  windows\arrancar.cmd
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path "$PSScriptRoot\..").Path
$Py = Join-Path $Repo ".venv\Scripts\python.exe"
$Url = "http://127.0.0.1:8787"   # con "localhost" Windows tarda ~2 s más (prueba IPv6 primero)
if (-not (Test-Path $Py)) { Write-Host "NO SE PUEDE SEGUIR: falta instalar. Ejecuta: windows\instalar.cmd" -ForegroundColor Red; exit 1 }

$Servidor = Start-Process -FilePath $Py -ArgumentList @("-X", "utf8", (Join-Path $Repo "panel\servidor.py")) -WorkingDirectory $Repo -NoNewWindow -PassThru
$listo = $false
for ($i = 0; $i -lt 30; $i++) {                 # espera hasta 15 s a que responda
  try { Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2 | Out-Null; $listo = $true; break } catch { Start-Sleep -Milliseconds 500 }
}
if (-not $listo) { Write-Host "El panel no arrancó: mira el error de arriba." -ForegroundColor Red; Stop-Process -Id $Servidor.Id -ErrorAction SilentlyContinue; exit 1 }
Start-Process $Url
Write-Host "Panel abierto en $Url (cierra esta ventana para pararlo)."
Wait-Process -Id $Servidor.Id
