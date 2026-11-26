"""Versiones: preparar (descargar + textos + montar + subir), publicar como trial reel y sus reglas.

Uso (desde la raíz del proyecto):
  python -X utf8 motor/versiones.py preparar <media_id> [<media_id> ...]
  python -X utf8 motor/versiones.py remontar <archivo.mp4>    (mismo gancho y pie, sin llamar a Claude)
  python -X utf8 motor/versiones.py probar   <archivo.mp4>    (Instagram procesa el vídeo pero NO se publica)
  python -X utf8 motor/versiones.py publicar <archivo.mp4>    (publica ya, si cumple las reglas)

Reglas antes de publicar: el mismo vídeo no sale dos veces en menos de "dias_entre_repeticiones" días
y entre dos subidas pasan al menos "minutos_entre_subidas" minutos (config.json).
"""
import json
import secrets
import subprocess
import sys
from dataclasses import asdict
from datetime import datetime, timedelta, timezone

import config
import instagram
import montaje
import registro
import textos
import videos

# Margen de 1 h en la regla de días: el mismo hueco N días después llega unos minutos antes de cumplirse.
MARGEN_REGLA_H = 1


def separacion_minima() -> timedelta:
    return timedelta(days=config.CONFIG["dias_entre_repeticiones"]) - timedelta(hours=MARGEN_REGLA_H)


def mismo_video(media_id: str) -> set[str]:
    """Todos los ids de publicaciones que son el mismo vídeo (según ganadores.json y manuales.json)."""
    for nombre in ("ganadores.json", "manuales.json"):
        archivo = config.DATOS / nombre
        if not archivo.exists():
            continue
        datos = json.loads(archivo.read_text(encoding="utf-8"))
        for v in datos["videos"] if isinstance(datos, dict) else datos:
            if media_id in v["ids"]:
                return set(v["ids"])
    return {media_id}


def preparar(media_id: str) -> dict:
    if not (config.carpeta(media_id) / "original.mp4").exists():
        instagram.descargar(media_id)
    original = config.carpeta(media_id) / "original.mp4"
    info = json.loads((config.carpeta(media_id) / "info.json").read_text(encoding="utf-8"))
    palabra = textos.palabra_clave(info["caption"])
    print(f"[{media_id}] transcribiendo…")
    transcripcion = textos.transcribir(media_id, original)
    usados = [" ".join(f["gancho"]) for f in registro.fichas(media_id)]
    print(f"[{media_id}] pidiendo gancho y pie a Claude…")
    lineas, pie = textos.pedir_textos(transcripcion, info["caption"], palabra, usados)
    clave = secrets.token_hex(4)
    semilla = secrets.randbits(32)
    ficha = {"origen": media_id, "archivo": f"{media_id}-{clave}.mp4", "clave": clave, "semilla": semilla,
             "cambios": asdict(montaje.sortear_cambios(semilla)), "gancho": lineas, "pie": pie, "palabra": palabra,
             "creada": datetime.now(timezone.utc).isoformat()}
    registro.guardar_ficha(ficha)
    montar_ficha(ficha)
    return ficha


def montar_ficha(ficha: dict) -> None:
    """Monta (o vuelve a montar) una versión con los cambios, gancho y pie de su ficha, y la sube a Supabase."""
    media_id, archivo, clave = ficha["origen"], ficha["archivo"], ficha["clave"]
    trabajo = config.carpeta(media_id)
    if not (trabajo / "original.mp4").exists():
        instagram.descargar(media_id)
    destino = trabajo / archivo
    segundos = montaje.montar(trabajo / "original.mp4", destino, montaje.Cambios(**ficha["cambios"]),
                              ficha["gancho"], trabajo / f"gancho_{clave}.png")
    vista = trabajo / f"vista_{clave}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1", "-i", str(destino), "-frames:v", "1", str(vista)],
                   check=True)
    _, _, _, duracion = montaje.medir(destino)
    videos.subir(destino, archivo)
    print(f"[{media_id}] versión: {videos.url_publica(archivo)} ({duracion:.1f} s, ffmpeg {segundos:.0f} s)")
    print(f"  cambios: {ficha['cambios']}")
    print(f"  gancho:  {' / '.join(ficha['gancho'])}")
    print(f"  pie:     {ficha['pie']}")
    print(f"  vista:   {vista}")


def comprobar_reglas(media_id: str, ahora: datetime | None = None) -> None:
    ahora = ahora or datetime.now(timezone.utc)
    publicaciones = registro.leer_registro()
    ids = mismo_video(media_id)
    del_video = [datetime.fromisoformat(r["publicado_en"]) for r in publicaciones if r["origen"] in ids]
    if del_video and ahora - max(del_video) < separacion_minima():
        raise SystemExit(f"Regla de {config.CONFIG['dias_entre_repeticiones']} días: {media_id} "
                         f"salió el {max(del_video):%d-%m %H:%M} UTC")
    minutos = config.CONFIG["minutos_entre_subidas"]
    todas = [datetime.fromisoformat(r["publicado_en"]) for r in publicaciones]
    if todas and ahora - max(todas) < timedelta(minutes=minutos):
        falta = timedelta(minutes=minutos) - (ahora - max(todas))
        raise SystemExit(f"Faltan {int(falta.total_seconds() // 60) + 1} min para cumplir los {minutos} min entre subidas")


def _ficha(archivo: str) -> dict:
    ficha = next((f for f in registro.todas_las_fichas() if f["archivo"] == archivo), None)
    if not ficha:
        raise SystemExit(f"No hay ficha de {archivo} en datos/versiones/")
    return ficha


def _contenedor(ficha: dict) -> str:
    """Crea el contenedor del trial reel en Instagram y espera a que procese el vídeo."""
    parametros = {
        "media_type": "REELS", "video_url": videos.url_publica(ficha["archivo"]), "caption": ficha["pie"],
        "share_to_feed": "false", "trial_params": json.dumps({"graduation_strategy": "MANUAL"}),
    }
    if config.CONFIG.get("ubicacion_id"):
        parametros["location_id"] = str(config.CONFIG["ubicacion_id"])
    contenedor = instagram.api("POST", f"{config.clave('IG_USER_ID')}/media", parametros)["id"]
    print(f"Contenedor creado: {contenedor}")
    instagram.esperar_procesado(contenedor)
    return contenedor


def probar(archivo: str) -> None:
    """Todo lo de publicar menos el último paso: sirve para comprobar la instalación sin publicar nada."""
    ficha = _ficha(archivo)
    videos.existe(archivo)
    _contenedor(ficha)
    print("PRUEBA OK: Instagram aceptó y procesó el vídeo como trial reel. NO se ha publicado.")


def publicar(archivo: str) -> dict:
    ficha = _ficha(archivo)
    comprobar_reglas(ficha["origen"])
    videos.existe(archivo)
    contenedor = _contenedor(ficha)
    publicado = instagram.api("POST", f"{config.clave('IG_USER_ID')}/media_publish", {"creation_id": contenedor})["id"]
    # Se apunta YA: si algo falla después, el autopilot no puede volver a publicar lo mismo.
    entrada = {"origen": ficha["origen"], "archivo": archivo, "publicacion": publicado, "enlace": None,
               "publicado_en": datetime.now(timezone.utc).isoformat()}
    anterior = registro.leer_registro()
    registro.guardar_registro([*anterior, entrada])
    try:
        enlace = instagram.api("GET", publicado, {"fields": "permalink"}).get("permalink")
    except SystemExit as e:   # el enlace es un extra; lo publicado ya está apuntado
        print(f"  (no se pudo leer el enlace: {e})")
        enlace = None
    if enlace:
        entrada = {**entrada, "enlace": enlace}
        registro.guardar_registro([*anterior, entrada])
    print(f"PUBLICADO como trial reel: {publicado} → {enlace}")
    try:   # Instagram ya tiene su copia: se libera el espacio
        videos.borrar(archivo)
    except SystemExit as e:   # no es grave: solo ocupa sitio en Supabase
        print(f"  (no se pudo borrar de Supabase: {e})")
    return entrada


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    comando, argumentos = sys.argv[1], sys.argv[2:]
    if comando == "preparar":
        for media_id in argumentos:
            preparar(media_id)
    elif comando == "remontar" and len(argumentos) == 1:
        montar_ficha(_ficha(argumentos[0]))
    elif comando == "probar" and len(argumentos) == 1:
        probar(argumentos[0])
    elif comando == "publicar" and len(argumentos) == 1:
        publicar(argumentos[0])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
