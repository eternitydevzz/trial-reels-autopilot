"""Prepara las versiones del día: elige ganadores y monta una versión de cada uno (lo lanza GitHub cada día).

Uso (desde la raíz del proyecto):
  python -X utf8 motor/preparar.py                 # prepara lo que falte hasta tener una versión por cada hora
  python -X utf8 motor/preparar.py --simular       # solo dice qué prepararía
  python -X utf8 motor/preparar.py <media_id> ...  # prepara esos vídeos concretos

Elige primero los ganadores con más retención (lo que más se ve de cada vídeo) que no tengan ya una versión
esperando y que cumplan la regla de días entre repeticiones dentro de las próximas 24 h.
"""
import json
import sys
from datetime import datetime, timedelta, timezone

import config
import registro
import versiones

GANADORES = config.DATOS / "ganadores.json"
MANUALES = config.DATOS / "manuales.json"     # ganadores que añades a mano desde el panel
HORIZONTE = timedelta(hours=24)               # lo que se prepara hoy tiene que poder salir en las próximas 24 h


def videos_ganadores() -> list[dict]:
    """Ganadores automáticos (motor/ganadores.py) + los añadidos a mano, sin repetir."""
    automaticos = []
    if GANADORES.exists():
        automaticos = [v for v in json.loads(GANADORES.read_text(encoding="utf-8"))["videos"] if v["ganador"]]
    vistos = {i for v in automaticos for i in v["ids"]}
    manuales = json.loads(MANUALES.read_text(encoding="utf-8")) if MANUALES.exists() else []
    return automaticos + [m for m in manuales if not set(m["ids"]) & vistos]


def ultima_publicacion(video: dict, publicaciones: list[dict]) -> datetime:
    fechas = [datetime.fromisoformat(video["ultima_publicacion"])]
    fechas += [datetime.fromisoformat(p["publicado_en"]) for p in publicaciones if p["origen"] in video["ids"]]
    return max(fechas)


def elegir(ahora: datetime) -> list[dict]:
    publicaciones = registro.leer_registro()
    en_cola = {f["origen"] for f in registro.pendientes()}
    limite = ahora + HORIZONTE - versiones.separacion_minima()
    aptos = [v for v in videos_ganadores()
             if not set(v["ids"]) & en_cola and ultima_publicacion(v, publicaciones) <= limite]
    return sorted(aptos, key=lambda v: v["retencion"] or 0, reverse=True)


def main() -> None:
    argumentos = sys.argv[1:]
    simular = "--simular" in argumentos
    pedidos = [a for a in argumentos if a != "--simular"]
    if any(not a.isdigit() for a in pedidos):
        raise SystemExit("Los ids de vídeo solo llevan números")
    if not pedidos and not videos_ganadores():
        raise SystemExit("No hay ganadores: ejecuta motor/ganadores.py o añade uno a mano desde el panel")
    listas = len(config.CONFIG["horas"])   # una versión por cada hora de publicación del día
    hueco = max(0, listas - len(registro.pendientes()))
    objetivo = pedidos or [v["mejor_id"] for v in elegir(datetime.now(timezone.utc))[:hueco]]
    print(f"En cola sin publicar: {len(registro.pendientes())} | a preparar: {objetivo or 'ninguno'}")
    if simular or not objetivo:
        return
    fallos = []
    for media_id in objetivo:
        try:
            versiones.preparar(media_id)
        except (SystemExit, Exception) as e:  # noqa: BLE001 — un vídeo que falla no para a los demás
            print(f"ERROR preparando {media_id}: {e}")
            fallos.append(media_id)
    if fallos:
        raise SystemExit(f"Fallaron {len(fallos)} de {len(objetivo)}: {fallos}")


if __name__ == "__main__":
    main()
