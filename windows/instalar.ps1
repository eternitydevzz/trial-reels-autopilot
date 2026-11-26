# Instala Trial Reels Autopilot en Windows 10/11. Antes hay que haber hecho «Antes de empezar» de INSTALAR.md.
# Uso (doble clic o en una terminal):  windows\instalar.cmd
# Se puede repetir: lo que ya está hecho se salta.
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"   # sin barra de progreso, las descargas van mucho más rápido

# Programas: comando que debe existir e id de winget.
$Programas = @(
  @{cmd = "ffmpeg"; id = "Gyan.FFmpeg"},
  @{cmd = "gh"; id = "GitHub.cli"}
)

$Repo = (Resolve-Path "$PSScriptRoot\..").Path
$Venv = Join-Path $Repo ".venv"
$Py = Join-Path $Venv "Scripts\python.exe"

function Paso($t) { Write-Host "`n== $t" -ForegroundColor Cyan }
function Para($t) { Write-Host "`nNO SE PUEDE SEGUIR: $t" -ForegroundColor Red; exit 1 }
function Hay($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function RecargarPath {
  $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
function HayPython312 {
  if (-not (Hay "py")) { return $false }
  & py -3.12 -c "import sys" 2>$null
  return ($LASTEXITCODE -eq 0)
}

# Windows no deja rutas de más de 260 caracteres y alguna librería (anthropic) tiene archivos con nombres muy largos
$MaxRuta = 100
if ($Repo.Length -gt $MaxRuta) { Para "la carpeta del proyecto está en una ruta demasiado larga ($($Repo.Length) caracteres; máximo $MaxRuta) y Windows no dejaría instalar las librerías. Mueve la carpeta a una ruta corta (por ejemplo C:\trial-reels) y repite." }

Paso "1/5 Programas (Python 3.12, ffmpeg, gh)"
if (-not (Hay "git")) { Para "falta Git for Windows (obligatorio). Instálalo: winget install --id Git.Git -e  y vuelve a abrir la terminal." }
if (-not (Hay "winget")) { Para "falta winget. Actualiza «Instalador de aplicación» desde Microsoft Store." }
if (HayPython312) { Write-Host "Ya está: Python 3.12" }
else {
  Write-Host "Instalando Python 3.12…"
  winget install --id Python.Python.3.12 -e --silent --accept-package-agreements --accept-source-agreements
  RecargarPath
  if (-not (HayPython312)) { Para "Python 3.12 no aparece. Cierra esta ventana, ábrela otra vez y repite." }
}
foreach ($p in $Programas) {
  if (Hay $p.cmd) { Write-Host "Ya está: $($p.cmd)" }
  else {
    Write-Host "Instalando $($p.id)…"
    winget install --id $p.id -e --silent --accept-package-agreements --accept-source-agreements
    RecargarPath
    if (-not (Hay $p.cmd)) { Para "$($p.cmd) no aparece. Cierra esta ventana, ábrela otra vez y repite." }
  }
}

Paso "2/5 Python propio ($Venv)"
if (-not (Test-Path $Py)) { & py -3.12 -m venv $Venv }
& $Py -m pip install --quiet --disable-pip-version-check --upgrade pip
& $Py -m pip install --quiet --disable-pip-version-check -r (Join-Path $Repo "requirements.txt")
if ($LASTEXITCODE -ne 0) { Para "no se pudieron instalar las librerías de Python (mira el error de arriba)." }
Write-Host "Listo. Usar siempre: .venv\Scripts\python.exe"

Paso "3/5 Tu archivo de claves (.env)"
$ArchivoEnv = Join-Path $Repo ".env"
if (Test-Path $ArchivoEnv) { Write-Host "Ya existe: no se toca." }
else {
  Copy-Item (Join-Path $Repo ".env.example") $ArchivoEnv
  Write-Host "Creado .env vacío. Rellénalo tú (ver INSTALAR.md): notepad .env"
}

Paso "4/5 Tus datos (datos\)"
New-Item -ItemType Directory -Force -Path (Join-Path $Repo "datos") | Out-Null
Write-Host "Aquí guarda GitHub lo publicado y las métricas. Tus claves (.env) nunca se suben."

Paso "5/5 Comprobación"
& $Py -X utf8 (Join-Path $Repo "motor\comprobar.py") --sin-github
if ($LASTEXITCODE -ne 0) { Write-Host "(Lo que sale con ❌ se arregla siguiendo INSTALAR.md; luego repite este paso.)" -ForegroundColor Yellow }

Write-Host "`nHecho. Siguiente: rellena config.json y .env, y sigue INSTALAR.md (o dile a Claude Code «sigue con la instalación»)."
