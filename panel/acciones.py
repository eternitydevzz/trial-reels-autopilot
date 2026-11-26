"""Acciones del panel que cambian cosas: ver la cola, publicar ahora, descartar, editar, rehacer con Claude,
encender/apagar el autopilot y añadir ganadores a mano. Cada cambio se sube a GitHub para que el autopilot lo vea.
"""
import json
import re
import secrets
import subprocess
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import config
import montaje
import preparar
import publicar as autopilot
import registro
import repo
import versiones as motor_versiones
import videos

URL_REEL = re.compile(r"instagram\.com/(?:[\w.]+/)?(?:reel|reels|p)/([A-Za-z0-9_-]+)")
MAX_PIE = 2200            # límite de Instagram para el pie
PAGINAS_BUSQUEDA = 5      # 5 × 50 = las últimas 250 publicaciones de la cuenta
PUBLICADAS_A_MOSTRAR = 30


class ErrorAccion(Exception):
    pass


def _pendiente(archivo: str) -> dict:
    ficha = next((f for f in registro.pendientes() if f["archivo"] == archivo), None)
    if not ficha:
        raise ErrorAccion("Esa versión ya no está en la cola (puede que el autopilot la haya publicado). Sincroniza.")
    return ficha


def _titulos() -> dict[str, str]:
    todos = preparar.videos_ganadores()
    if preparar.GANADORES.exists():
        todos = json.loads(preparar.GANADORES.read_text(encoding="utf-8"))["videos"] + todos
    return {i: v.get("pie", "") for v in todos for i in v["ids"]}


def proximo_hueco(ahora: datetime, ajustes: dict) -> str | None:
    """La próxima hora de la lista (un trial por hora)."""
    zona = ZoneInfo(ajustes["zona"])
    local = ahora.astimezone(zona)
    for dias in range(2):
        dia = (local + timedelta(days=dias)).date()
        for hora in ajustes["horas"]:
            momento = datetime(dia.year, dia.month, dia.day, hora, tzinfo=zona)
            if momento > local:
                return momento.isoformat()
    return None


def _resumen(ficha: dict, titulos: dict[str, str]) -> dict:
    return {"archivo": ficha["archivo"], "origen": ficha["origen"], "titulo": titulos.get(ficha["origen"], ""),
            "gancho": ficha["gancho"], "pie": ficha["pie"], "palabra": ficha.get("palabra"),
            "cambios": ficha["cambios"], "creada": ficha.get("creada"), "video": videos.url_publica(ficha["archivo"])}


def versiones() -> dict:
    ajustes = config.leer_config()
    titulos = _titulos()
    fichas = {f["archivo"]: f for f in registro.todas_las_fichas()}
    publicadas = []
    for p in list(reversed(registro.leer_registro()))[:PUBLICADAS_A_MOSTRAR]:
        ficha = fichas.get(p["archivo"], {})
        publicadas.append({"archivo": p["archivo"], "titulo": titulos.get(p["origen"], ""),
                           "gancho": ficha.get("gancho", []), "publicado_en": p["publicado_en"], "enlace": p.get("enlace"),
                           "visitas_24h": (p.get("metricas_24h") or {}).get("views"),
                           "visitas": (p.get("metricas_ultimas") or {}).get("views")})
    return {"cuenta": ajustes["cuenta"], "autopilot": ajustes["autopilot"],
            "huecos": [f"{h}:00" for h in ajustes["horas"]], "zona": ajustes["zona"],
            "proximo_hueco": proximo_hueco(datetime.now(timezone.utc), ajustes),
            "cola": [_resumen(f, titulos) for f in autopilot.cola_por_retencion()], "publicadas": publicadas}


def publicar_ahora(archivo: str) -> dict:
    _pendiente(archivo)
    try:
        return motor_versiones.publicar(archivo)
    except SystemExit as e:
        raise ErrorAccion(str(e)) from None
    finally:
        repo.guardar("panel: publicar ahora", ["datos"])


def descartar(archivo: str, subir: bool = True) -> None:
    ficha = _pendiente(archivo)
    registro.borrar_ficha(ficha["clave"])
    try:
        videos.borrar(archivo)
    except SystemExit as e:
        raise ErrorAccion(f"Versión descartada, pero no se pudo borrar su vídeo de Supabase: {e}") from None
    finally:
        if subir:
            repo.guardar("panel: descartar versión", ["datos"])


def editar(archivo: str, gancho: str, pie: str) -> dict:
    ficha = _pendiente(archivo)
    lineas = montaje.partir_gancho(gancho or "")
    if not lineas:
        raise ErrorAccion(f"El gancho tiene que caber en {montaje.LINEAS_GANCHO} líneas de {montaje.LETRAS_POR_LINEA} letras")
    pie = (pie or "").strip()
    palabra = ficha.get("palabra")
    if palabra and not re.search(rf"\b{re.escape(palabra)}\b", pie):
        raise ErrorAccion(f"El pie tiene que llevar la palabra clave {palabra} (tal cual, en mayúsculas)")
    if len(pie) > MAX_PIE:
        raise ErrorAccion(f"El pie pasa de {MAX_PIE} caracteres")
    clave = secrets.token_hex(4)
    nueva = {**ficha, "archivo": f"{ficha['origen']}-{clave}.mp4", "clave": clave, "gancho": lineas, "pie": pie,
             "creada": datetime.now(timezone.utc).isoformat(), "editada_de": archivo}
    try:
        motor_versiones.montar_ficha(nueva)
    except SystemExit as e:
        raise ErrorAccion(f"No se pudo montar: {e}") from None
    registro.guardar_ficha(nueva)
    descartar(archivo, subir=False)
    repo.guardar("panel: editar versión", ["datos"])
    return _resumen(nueva, _titulos())


def rehacer(archivo: str) -> None:
    ficha = _pendiente(archivo)
    descartar(archivo, subir=False)
    try:
        motor_versiones.preparar(ficha["origen"])
    except SystemExit as e:
        raise ErrorAccion(f"No se pudo rehacer: {e}") from None
    finally:
        repo.guardar("panel: rehacer versión", ["datos"])


def cambiar_autopilot(encendido: bool) -> dict:
    nuevos = {**config.leer_config(), "autopilot": bool(encendido)}
    config.guardar_config(nuevos)
    repo.guardar(f"panel: autopilot {'encendido' if encendido else 'apagado'}", ["config.json"])
    return nuevos


def _buscar_reel(codigo: str) -> dict:
    params = {"fields": "id,permalink,media_product_type,is_shared_to_feed,timestamp,caption,media_url", "limit": "50"}
    ruta = f"{config.clave('IG_USER_ID')}/media"
    for _ in range(PAGINAS_BUSQUEDA):
        pagina = _api("GET", ruta, params)
        for m in pagina.get("data", []):
            if f"/{codigo}/" in (m.get("permalink") or ""):
                return m
        siguiente = pagina.get("paging", {}).get("cursors", {}).get("after")
        if not siguiente or not pagina.get("paging", {}).get("next"):
            break
        params = {**params, "after": siguiente}
    raise ErrorAccion("No encuentro ese reel entre las últimas publicaciones de tu cuenta")


def _api(metodo: str, ruta: str, params: dict) -> dict:
    import instagram
    try:
        return instagram.api(metodo, ruta, params)
    except SystemExit as e:
        raise ErrorAccion(str(e)) from None


def anadir_ganador(enlace: str) -> dict:
    coincide = URL_REEL.search(enlace or "")
    if not coincide:
        raise ErrorAccion("Pega el enlace de un reel de Instagram (https://www.instagram.com/reel/XXXX/)")
    reel = _buscar_reel(coincide.group(1))
    if reel.get("media_product_type") != "REELS":
        raise ErrorAccion("Ese enlace no es un reel")
    if any(reel["id"] in v["ids"] for v in preparar.videos_ganadores()):
        raise ErrorAccion("Ese vídeo ya está en la lista de ganadores")
    valores = {d["name"]: (d.get("values") or [{}])[0].get("value") for d in _api(
        "GET", f"{reel['id']}/insights", {"metric": "views,ig_reels_avg_watch_time"}).get("data", [])}
    salida = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                             reel.get("media_url", "")], capture_output=True, text=True, check=False).stdout.strip()
    duracion = round(float(salida), 1) if salida.replace(".", "", 1).isdigit() else None
    medio_s = (valores.get("ig_reels_avg_watch_time") or 0) / 1000
    momento = datetime.strptime(reel["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(timezone.utc).isoformat()
    entrada = {"clave": reel["id"], "mejor_id": reel["id"], "mejor_enlace": reel["permalink"],
               "mejores_visitas": int(valores.get("views") or 0), "comentarios_mejor": 0, "publicaciones": 1,
               "alguna_en_feed": bool(reel.get("is_shared_to_feed")),
               "pie": (reel.get("caption") or "").replace("\n", " ")[:80], "ganador": True, "ids": [reel["id"]],
               "ultima_publicacion": momento, "duracion_s": duracion,
               "retencion": round(medio_s / duracion, 3) if duracion and medio_s else None,
               "manual": True, "anadido_en": datetime.now(timezone.utc).isoformat()}
    anteriores = json.loads(preparar.MANUALES.read_text(encoding="utf-8")) if preparar.MANUALES.exists() else []
    preparar.MANUALES.parent.mkdir(parents=True, exist_ok=True)
    preparar.MANUALES.write_text(json.dumps([*anteriores, entrada], ensure_ascii=False, indent=1), encoding="utf-8")
    repo.guardar("panel: añadir ganador a mano", ["datos/manuales.json"])
    return entrada
