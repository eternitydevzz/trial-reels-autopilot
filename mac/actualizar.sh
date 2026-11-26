#!/usr/bin/env bash
# Actualiza Trial Reels Autopilot en un Mac: baja lo último de tu repo y las librerías.
# Uso: bash mac/actualizar.sh
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
PY="$REPO/.venv/bin/python"

echo "== 1/2 Repo (lo último que guardó GitHub Actions)"
git -C "$REPO" pull --ff-only

echo "== 2/2 Librerías"
[ -x "$PY" ] || { echo "NO SE PUEDE SEGUIR: falta instalar. Ejecuta: bash mac/instalar.sh" >&2; exit 1; }
"$PY" -m pip install --quiet --disable-pip-version-check -r "$REPO/requirements.txt"

echo "Hecho."
