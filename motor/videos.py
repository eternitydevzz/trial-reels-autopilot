"""Vídeos en Supabase Storage (bucket público "videos").

Instagram solo publica vídeos que estén en una URL pública. Cada versión se sube al montarla y se borra
después de publicarla (Instagram ya tiene su copia), así casi no ocupa sitio.
La clave sale de SUPABASE_SECRET_KEY (.env o secreto de GitHub) y nunca se imprime.
"""
import json
import urllib.error
import urllib.request
from pathlib import Path

import config

BUCKET = "videos"


def _base() -> str:
    return config.clave("SUPABASE_URL").rstrip("/")


def url_publica(archivo: str) -> str:
    return f"{_base()}/storage/v1/object/public/{BUCKET}/{archivo}"


def _pedir(metodo: str, ruta: str, cuerpo: bytes | None, tipo: str, extra: dict | None = None) -> None:
    clave = config.clave("SUPABASE_SECRET_KEY")
    peticion = urllib.request.Request(f"{_base()}/storage/v1/{ruta}", data=cuerpo, method=metodo,
                                      headers={"apikey": clave, "Authorization": f"Bearer {clave}",
                                               "Content-Type": tipo, **(extra or {})})
    try:
        with urllib.request.urlopen(peticion, timeout=300):
            return
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Supabase {metodo} {ruta}: {e.code} {e.read().decode(errors='replace')[:200]}") from None
    except urllib.error.URLError as e:
        raise SystemExit(f"Sin conexión con Supabase: {e.reason}") from None


def subir(local: Path, archivo: str) -> None:
    """Sube el vídeo (si ya existe, lo sustituye: sirve para volver a montar una versión)."""
    _pedir("POST", f"object/{BUCKET}/{archivo}", local.read_bytes(), "video/mp4", {"x-upsert": "true"})


def borrar(archivo: str) -> None:
    _pedir("DELETE", f"object/{BUCKET}", json.dumps({"prefixes": [archivo]}).encode(), "application/json")


def existe(archivo: str) -> None:
    """Para si el vídeo no responde en su URL pública (Instagram no podría descargarlo)."""
    url = url_publica(archivo)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
            if r.status == 200:
                return
    except Exception as e:  # noqa: BLE001 — cualquier fallo de red significa "no está"
        raise SystemExit(f"El vídeo no está en su URL pública ({url}): {e}") from None
    raise SystemExit(f"El vídeo no está en su URL pública ({url})")
