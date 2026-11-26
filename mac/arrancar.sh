#!/usr/bin/env bash
# Abre el panel en el navegador (http://127.0.0.1:8787). Para cerrarlo: Ctrl+C en esta terminal.
# Uso:  bash mac/arrancar.sh
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
PY="$REPO/.venv/bin/python"
URL="http://127.0.0.1:8787"
[ -x "$PY" ] || { echo "NO SE PUEDE SEGUIR: falta instalar. Ejecuta: bash mac/instalar.sh" >&2; exit 1; }

"$PY" -X utf8 "$REPO/panel/servidor.py" &
SERVIDOR=$!
trap 'kill $SERVIDOR 2>/dev/null' EXIT

for _ in $(seq 1 30); do                       # espera hasta 15 s a que responda
  curl -fs -o /dev/null "$URL" && break
  sleep 0.5
done
curl -fs -o /dev/null "$URL" || { echo "El panel no arrancó: mira el error de arriba." >&2; exit 1; }
open "$URL"
echo "Panel abierto en $URL (Ctrl+C para cerrarlo)."
wait "$SERVIDOR"
