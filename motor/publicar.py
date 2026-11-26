"""Autopilot: en cada hora de config.json ("horas") publica la siguiente versión de la cola como trial reel.

Uso (desde la raíz del proyecto):
  python -X utf8 motor/publicar.py                                   # decide y, si toca, publica
  python -X utf8 motor/publicar.py --simular                         # solo dice qué haría
  python -X utf8 motor/publicar.py --simular --ahora 2026-12-01T10:05+01:00

Reglas: interruptor "autopilot" en config.json; un trial por hora de la lista, publicado en sus primeros
MINUTOS_TARDE_MAX minutos (si GitHub llega más tarde, esa hora se salta: nunca se amontonan); el mismo vídeo
no se repite en "dias_entre_repeticiones" días; "minutos_entre_subidas" entre dos subidas; primero la versión
cuyo vídeo tiene más retención. La recomendación "1 reel de feed por cada 6 trials" solo avisa.
"""
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import config
import instagram
import preparar
import registro
import versiones
import videos

MINUTOS_TARDE_MAX = 50
TRIALS_POR_FEED = 6
DIAS_AVISO_FEED = 7


@dataclass(frozen=True)
class Decision:
    publicar: bool
    motivo: str


def decidir(ahora: datetime, ajustes: dict, publicaciones: list[dict]) -> Decision:
    zona = ZoneInfo(ajustes["zona"])
    local = ahora.astimezone(zona)
    if not ajustes["autopilot"]:
        return Decision(False, "autopilot apagado (config.json → \"autopilot\": false)")
    pasadas = [h for h in ajustes["horas"] if h <= local.hour]
    if not pasadas:
        return Decision(False, f"aún no toca ({local:%H:%M}; primera hora a las {ajustes['horas'][0]}:00)")
    hora = pasadas[-1]
    inicio = local.replace(hour=hora, minute=0, second=0, microsecond=0)
    if local - inicio >= timedelta(minutes=MINUTOS_TARDE_MAX):
        return Decision(False, f"la hora de las {hora}:00 pasó hace más de {MINUTOS_TARDE_MAX} min; no se recupera")
    if any(datetime.fromisoformat(p["publicado_en"]).astimezone(zona) >= inicio for p in publicaciones):
        return Decision(False, f"la hora de las {hora}:00 ya está cubierta")
    return Decision(True, f"toca: hora de las {hora}:00 ({local:%H:%M} hora local)")


def cola_por_retencion() -> list[dict]:
    retencion = {i: v.get("retencion") or 0 for v in preparar.videos_ganadores() for i in v["ids"]}
    return sorted(registro.pendientes(), key=lambda f: retencion.get(f["origen"], 0), reverse=True)


def avisar_feed(publicaciones: list[dict], ahora: datetime) -> None:
    """Recomendación de 1 reel de feed por cada 6 trials en 7 días: solo avisa, no bloquea."""
    desde = ahora - timedelta(days=DIAS_AVISO_FEED)
    trials = sum(1 for p in publicaciones if datetime.fromisoformat(p["publicado_en"]) >= desde)
    try:
        media = instagram.api("GET", f"{config.clave('IG_USER_ID')}/media",
                              {"fields": "media_product_type,is_shared_to_feed,timestamp", "limit": "50"})["data"]
    except SystemExit as e:   # es solo un aviso
        print(f"  (no se pudo comprobar la regla del feed: {e})")
        return
    feed = sum(1 for m in media if m.get("media_product_type") == "REELS" and m.get("is_shared_to_feed")
               and datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z") >= desde)
    if trials + 1 > TRIALS_POR_FEED * feed:
        print(f"  AVISO feed: {feed} reels de feed y {trials} trials en {DIAS_AVISO_FEED} días "
              f"(se recomienda 1 de feed por cada {TRIALS_POR_FEED}). Se publica igual.")


def main() -> None:
    argumentos = sys.argv[1:]
    simular = "--simular" in argumentos
    ahora = datetime.now(timezone.utc)
    if "--ahora" in argumentos:
        ahora = datetime.fromisoformat(argumentos[argumentos.index("--ahora") + 1])
    publicaciones = registro.leer_registro()
    decision = decidir(ahora, config.CONFIG, publicaciones)
    print(decision.motivo)
    if not decision.publicar:
        return
    cola = cola_por_retencion()
    if not cola:   # falla a propósito: la ejecución sale en rojo y GitHub te avisa por email
        raise SystemExit("FALLO: tocaba publicar y no hay versiones en cola (preparar las monta cada día)")
    for ficha in cola:
        try:   # comprobaciones previas: si fallan, se prueba la siguiente de la cola
            versiones.comprobar_reglas(ficha["origen"], ahora)
            videos.existe(ficha["archivo"])
        except SystemExit as e:
            print(f"  {ficha['archivo']}: ahora no ({e})")
            continue
        if simular:
            print(f"Publicaría: {ficha['archivo']} · gancho «{' '.join(ficha['gancho'])}»")
            return
        avisar_feed(publicaciones, ahora)
        versiones.publicar(ficha["archivo"])   # si falla aquí, se para (nada de reintentos a ciegas)
        return
    raise SystemExit("FALLO: tocaba publicar y ninguna versión de la cola cumple ahora las reglas")


if __name__ == "__main__":
    main()
