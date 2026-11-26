"""Panel en tu PC: http://127.0.0.1:8787

Uso (desde la raíz del proyecto):
  python -X utf8 panel/servidor.py          (o los atajos mac/arrancar.sh y windows/arrancar.cmd)

Sirve la web del panel (panel/web/) y /api/panel con la misma lógica que GitHub Actions.
Solo escucha en este ordenador (127.0.0.1), por eso no pide contraseña.
"""
import json
import sys
from functools import partial
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "motor"))
sys.path.insert(0, str(AQUI))
from rutas import responder  # noqa: E402

WEB = AQUI / "web"
PUERTO = 8787
MAX_CUERPO = 1_000_000


def atender(peticion: BaseHTTPRequestHandler, metodo: str) -> None:
    ruta = parse_qs(urlparse(peticion.path).query).get("r", [""])[0]
    largo = min(int(peticion.headers.get("Content-Length") or 0), MAX_CUERPO)
    cuerpo = peticion.rfile.read(largo) if largo else b""
    estado, contenido = responder(metodo, ruta, cuerpo)
    datos = json.dumps(contenido, ensure_ascii=False).encode("utf-8")
    peticion.send_response(estado)
    peticion.send_header("Content-Type", "application/json; charset=utf-8")
    peticion.end_headers()
    peticion.wfile.write(datos)


class Panel(SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")   # siempre la última versión de css/js/datos
        super().end_headers()

    def do_GET(self) -> None:
        if self.path.startswith("/api/panel"):
            atender(self, "GET")
        else:
            super().do_GET()

    def do_POST(self) -> None:
        if self.path.startswith("/api/panel"):
            atender(self, "POST")
        else:
            self.send_error(404)


if __name__ == "__main__":
    print(f"Panel en http://127.0.0.1:{PUERTO}  (Ctrl+C para parar)")
    sys.stdout.flush()
    ThreadingHTTPServer(("127.0.0.1", PUERTO), partial(Panel, directory=str(WEB))).serve_forever()
