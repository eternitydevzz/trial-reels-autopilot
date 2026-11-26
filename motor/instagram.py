"""Llamadas a la API de Instagram (Graph API de Meta). El token nunca sale en errores ni respuestas.

- api(): para los scripts; si Instagram da error, se para con un mensaje claro.
- pedir(), metricas(), portadas(): para el panel y la medición; si falla, lanza ErrorInstagram.
"""
import json
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, TypeVar

import config

METRICAS = "views,reach,likes,comments,shares,saved,ig_reels_avg_watch_time"
LLAMADAS_A_LA_VEZ = 8
ESPERA_ESTADO_S = 20   # cada cuánto se mira si Instagram ha procesado el vídeo
INTENTOS_ESTADO = 30   # 30 × 20 s = 10 min como mucho
T = TypeVar("T")


class ErrorInstagram(Exception):
    pass


def _url(ruta: str) -> str:
    return f"{config.CONFIG['graph_base'].rstrip('/')}/{ruta}"


def _mensaje_error(e: urllib.error.HTTPError) -> str:
    try:
        error = json.loads(e.read().decode("utf-8") or "{}").get("error", {})
    except json.JSONDecodeError:
        return f"Instagram respondió {e.code}"
    return f"Instagram ({error.get('code')}): {error.get('message')}"


def api(metodo: str, ruta: str, params: dict) -> dict:
    datos = urllib.parse.urlencode({**params, "access_token": config.clave("IG_TOKEN")}).encode()
    if metodo == "GET":
        peticion = urllib.request.Request(_url(ruta) + "?" + datos.decode())
    else:
        peticion = urllib.request.Request(_url(ruta), data=datos, method="POST")
    try:
        with urllib.request.urlopen(peticion, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ERROR de {_mensaje_error(e)}") from None
    except urllib.error.URLError as e:
        raise SystemExit(f"ERROR: sin conexión con Instagram ({e.reason})") from None


def pedir(ruta: str, params: dict[str, str]) -> dict:
    consulta = urllib.parse.urlencode({**params, "access_token": config.clave("IG_TOKEN")})
    try:
        with urllib.request.urlopen(f"{_url(ruta)}?{consulta}", timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise ErrorInstagram(_mensaje_error(e)) from None
    except urllib.error.URLError as e:
        raise ErrorInstagram(f"Sin conexión con Instagram: {e.reason}") from None


def en_paralelo(funcion: Callable[[str], T], ids: list[str]) -> dict[str, T]:
    """Una llamada por reel, varias a la vez (la consulta `?ids=` ya no existe en la API)."""
    with ThreadPoolExecutor(max_workers=LLAMADAS_A_LA_VEZ) as grupo:
        return dict(zip(ids, grupo.map(funcion, ids)))


def portadas(ids: list[str]) -> dict[str, dict[str, str]]:
    """Miniatura y enlace de cada reel (las URLs de miniatura caducan: se piden cada vez)."""
    def una(media_id: str) -> dict[str, str]:
        d = pedir(media_id, {"fields": "thumbnail_url,permalink"})
        return {"miniatura": d.get("thumbnail_url", ""), "enlace": d.get("permalink", "")}
    return en_paralelo(una, ids)


def metricas(media_id: str) -> dict[str, float]:
    datos = pedir(f"{media_id}/insights", {"metric": METRICAS}).get("data", [])
    return {d["name"]: (d.get("values") or [{}])[0].get("value") or 0 for d in datos}


def descargar(media_id: str) -> None:
    """Baja el vídeo original del reel y su pie a trabajo/<id>/."""
    m = api("GET", media_id, {"fields": "media_url,caption,permalink,timestamp,media_product_type"})
    if m.get("media_product_type") != "REELS":
        raise SystemExit(f"{media_id} no es un reel ({m.get('media_product_type')})")
    insights = api("GET", f"{media_id}/insights", {"metric": "views"})
    visitas = insights["data"][0]["values"][0]["value"]
    destino = config.carpeta(media_id) / "original.mp4"
    a_mano = config.DATOS / "originales" / f"{media_id}.mp4"   # Instagram no da el vídeo si lleva música con derechos
    if m.get("media_url"):
        urllib.request.urlretrieve(m["media_url"], destino)
    elif a_mano.exists():
        shutil.copyfile(a_mano, destino)
    else:
        raise SystemExit(f"{media_id}: Instagram no da el vídeo (suele pasar con música con derechos). "
                         f"Pon el archivo original en datos/originales/{media_id}.mp4")
    info = {"id": media_id, "permalink": m["permalink"], "timestamp": m["timestamp"],
            "visitas": visitas, "caption": m.get("caption") or ""}
    (config.carpeta(media_id) / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1),
                                                         encoding="utf-8")
    print(f"Descargado: {destino.name} ({destino.stat().st_size / 1e6:.1f} MB) | {visitas:,} visitas")


def esperar_procesado(contenedor: str) -> None:
    for _ in range(INTENTOS_ESTADO):
        estado = api("GET", contenedor, {"fields": "status_code,status"})
        codigo = estado.get("status_code")
        print(f"  estado del vídeo en Instagram: {codigo}")
        if codigo == "FINISHED":
            return
        if codigo in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Instagram no pudo procesar el vídeo: {estado.get('status')}")
        time.sleep(ESPERA_ESTADO_S)
    raise SystemExit("Instagram tardó demasiado en procesar el vídeo")
