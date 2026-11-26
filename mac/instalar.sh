#!/usr/bin/env bash
# Instala Trial Reels Autopilot en un Mac. Antes hay que haber hecho «Antes de empezar» de INSTALAR.md.
# Uso:  bash mac/instalar.sh
# Se puede repetir: lo que ya está hecho se salta.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$REPO/.venv"
PYTHON_BREW="python@3.12"     # versión probada; el python3 que trae el Mac puede ser demasiado viejo

paso() { printf '\n== %s\n' "$1"; }
para() { printf '\nNO SE PUEDE SEGUIR: %s\n' "$1" >&2; exit 1; }

paso "1/5 Homebrew y programas (python 3.12, ffmpeg, gh, git)"
command -v brew >/dev/null || para "falta Homebrew. Instálalo tú (pide la contraseña del Mac): https://brew.sh"
faltan=()
brew list "$PYTHON_BREW" >/dev/null 2>&1 || faltan+=("$PYTHON_BREW")
for par in ffmpeg:ffmpeg gh:gh git:git; do
  command -v "${par%%:*}" >/dev/null || faltan+=("${par#*:}")
done
if [ ${#faltan[@]} -gt 0 ]; then
  echo "Instalando: ${faltan[*]}"
  brew install "${faltan[@]}"
else
  echo "Ya están todos."
fi
PY_BASE="$(brew --prefix "$PYTHON_BREW")/bin/python3.12"
[ -x "$PY_BASE" ] || para "no encuentro $PY_BASE después de instalar $PYTHON_BREW"

paso "2/5 Python propio ($VENV)"
[ -x "$VENV/bin/python" ] || "$PY_BASE" -m venv "$VENV"
"$VENV/bin/python" -m pip install --quiet --disable-pip-version-check --upgrade pip
"$VENV/bin/python" -m pip install --quiet --disable-pip-version-check -r "$REPO/requirements.txt"
echo "Listo. Usar siempre: .venv/bin/python"

paso "3/5 Tu archivo de claves (.env)"
if [ -f "$REPO/.env" ]; then
  echo "Ya existe: no se toca."
else
  cp "$REPO/.env.example" "$REPO/.env"
  echo "Creado .env vacío. Rellénalo tú (ver INSTALAR.md): open -e .env"
fi
chmod 600 "$REPO/.env"

paso "4/5 Tus datos (datos/)"
mkdir -p "$REPO/datos"
echo "Aquí guarda GitHub lo publicado y las métricas. Tus claves (.env) nunca se suben."

paso "5/5 Comprobación"
"$VENV/bin/python" -X utf8 "$REPO/motor/comprobar.py" --sin-github || echo "(Lo que sale con ❌ se arregla siguiendo INSTALAR.md; luego repite este paso.)"

echo
echo "Hecho. Siguiente: rellena config.json y .env, y sigue INSTALAR.md (o dile a Claude Code «sigue con la instalación»)."
