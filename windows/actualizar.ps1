# Actualiza Trial Reels Autopilot en Windows: baja lo último de tu repo y las librerías.
# Uso: windows\actualizar.cmd
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path "$PSScriptRoot\..").Path
$Py = Join-Path $Repo ".venv\Scripts\python.exe"

Write-Host "== 1/2 Repo (lo último que guardó GitHub Actions)"
git -C $Repo pull --ff-only

Write-Host "== 2/2 Librerías"
if (-not (Test-Path $Py)) { Write-Host "NO SE PUEDE SEGUIR: falta instalar. Ejecuta: windows\instalar.cmd" -ForegroundColor Red; exit 1 }
& $Py -m pip install --quiet --disable-pip-version-check -r (Join-Path $Repo "requirements.txt")

Write-Host "Hecho."
