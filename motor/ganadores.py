"""Detector de reels ganadores: los vídeos de tu cuenta que más visitas sacaron.

Uso (desde la raíz del proyecto):
  python -X utf8 motor/ganadores.py             # recalcula ahora y enseña la lista
  python -X utf8 motor/ganadores.py --si-toca   # solo si la lista tiene más de 7 días (lo usa GitHub cada día)

Regla: un VÍDEO gana si su mejor publicación (feed o trial) está en el top 20 % por visitas (percentil 80)
o supera UMBRAL_FIJO. Solo cuentan publicaciones de los últimos DIAS_CANDIDATOS días y con al menos
HORAS_MINIMAS de vida. Los trials publicados por este proyecto no cuentan.
Las publicaciones del mismo vídeo se agrupan si sus fotogramas de los segundos 3 y 8 se parecen
(huella dHash). La portada y el pie no sirven para esto: el mismo vídeo puede llevar portadas y pies distintos.
Resultado: datos/ganadores.json.
"""
from __future__ import annotations

import json
import statistics
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone

import config
import registro

SALIDA = config.DATOS / "ganadores.json"

PERCENTIL = 80
UMBRAL_FIJO: int | None = None   # p. ej. 10_000 para que gane también todo lo que pase de 10.000 visitas
DIAS_CANDIDATOS = 180
HORAS_MINIMAS = 48
MIN_VIDEOS = 5                   # con menos vídeos no se puede calcular el percentil
SEGUNDOS_HUELLA = (3, 8)         # fotogramas que forman la huella del vídeo
UMBRAL_HUELLA = 8                # distancia media (0-64) para decir "mismo vídeo"
DIAS_VALIDEZ = 7                 # con --si-toca, la lista se recalcula si tiene más de 7 días


@dataclass(frozen=True)
class Publicacion:
    id: str
    fecha: str
    momento: str                  # fecha y hora completas (ISO, UTC) de Instagram
    en_feed: bool
    visitas: int
    comentarios: int
    pie: str
    enlace: str
    huella: tuple[int, ...] | None
    tiempo_medio_s: float | None  # tiempo medio visto (ig_reels_avg_watch_time)
    duracion_s: float | None


@dataclass(frozen=True)
class Video:
    clave: str
    mejor_id: str
    mejor_enlace: str
    mejores_visitas: int
    comentarios_mejor: int
    publicaciones: int
    alguna_en_feed: bool
    pie: str
    ganador: bool
    ids: tuple[str, ...]          # todas las publicaciones de este vídeo
    ultima_publicacion: str       # ISO, UTC
    duracion_s: float | None
    retencion: float | None       # tiempo medio visto / duración, de la mejor publicación


def pedir(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error = json.loads(e.read().decode("utf-8") or "{}").get("error", {})
        raise SystemExit(f"ERROR de Instagram ({error.get('code')}): {error.get('message')}") from None


def _base() -> str:
    return config.CONFIG["graph_base"].rstrip("/")


def listar_reels() -> list[dict]:
    campos = "id,media_product_type,is_shared_to_feed,timestamp,permalink,comments_count,caption,media_url"
    params = urllib.parse.urlencode({"fields": campos, "limit": 100, "access_token": config.clave("IG_TOKEN")})
    url: str | None = f"{_base()}/{config.clave('IG_USER_ID')}/media?{params}"
    todos: list[dict] = []
    while url:
        resp = pedir(url)
        todos.extend(resp.get("data", []))
        url = resp.get("paging", {}).get("next")
    return [m for m in todos if m.get("media_product_type") == "REELS"]


def metricas_de(media_id: str) -> tuple[int, float | None]:
    """Visitas y tiempo medio visto (en segundos) de una publicación."""
    params = urllib.parse.urlencode({"metric": "views,ig_reels_avg_watch_time", "access_token": config.clave("IG_TOKEN")})
    resp = pedir(f"{_base()}/{media_id}/insights?{params}")
    valores = {d["name"]: (d.get("values") or [{}])[0].get("value") for d in resp.get("data", [])}
    medio_ms = valores.get("ig_reels_avg_watch_time")
    return int(valores.get("views") or 0), (medio_ms / 1000 if medio_ms else None)


def duracion_de(url: str | None) -> float | None:
    if not url:
        return None
    salida = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", url],
                            capture_output=True, text=True, check=False).stdout.strip()
    try:
        return round(float(salida), 1)
    except ValueError:
        return None


def dhash_fotograma(url: str, segundo: int) -> int | None:
    """Huella de 64 bits de un fotograma: cada bit dice si un píxel es más claro que el de al lado."""
    crudo = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(segundo), "-i", url, "-frames:v", "1",
         "-vf", "scale=9:8,format=gray", "-f", "rawvideo", "-"],
        capture_output=True, check=False).stdout
    if len(crudo) != 72:
        return None
    return sum(1 << i for i in range(64) if crudo[(i // 8) * 9 + i % 8] > crudo[(i // 8) * 9 + i % 8 + 1])


def huella_de(url: str | None) -> tuple[int, ...] | None:
    if not url:
        return None
    partes = [dhash_fotograma(url, s) for s in SEGUNDOS_HUELLA]
    return None if None in partes else tuple(partes)  # type: ignore[arg-type]


def distancia(a: tuple[int, ...], b: tuple[int, ...]) -> float:
    return sum(bin(x ^ y).count("1") for x, y in zip(a, b)) / len(a)


def candidatas() -> list[Publicacion]:
    ahora = datetime.now(timezone.utc)
    desde, hasta = ahora - timedelta(days=DIAS_CANDIDATOS), ahora - timedelta(hours=HORAS_MINIMAS)
    excluir = {p["publicacion"] for p in registro.leer_registro()}   # los trials de este proyecto no cuentan
    lista: list[Publicacion] = []
    for m in listar_reels():
        fecha = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        if m["id"] in excluir or not (desde <= fecha <= hasta):
            continue
        visitas, tiempo_medio_s = metricas_de(m["id"])
        lista.append(Publicacion(
            id=m["id"], fecha=m["timestamp"][:10], momento=fecha.astimezone(timezone.utc).isoformat(),
            en_feed=bool(m.get("is_shared_to_feed")), visitas=visitas,
            comentarios=int(m.get("comments_count") or 0),
            pie=(m.get("caption") or "").replace("\n", " ")[:80], enlace=m["permalink"],
            huella=huella_de(m.get("media_url")), tiempo_medio_s=tiempo_medio_s,
            duracion_s=duracion_de(m.get("media_url"))))
    return lista


def mismo_video(a: Publicacion, b: Publicacion) -> bool:
    """Sin huella (vídeo que no se pudo leer) nunca se junta con otro: mejor separado que mal unido."""
    return a.huella is not None and b.huella is not None and distancia(a.huella, b.huella) <= UMBRAL_HUELLA


def agrupar(pubs: list[Publicacion]) -> dict[str, list[Publicacion]]:
    """Unión de conjuntos: si A se parece a B y B a C, los tres son el mismo vídeo."""
    jefe = list(range(len(pubs)))

    def raiz(i: int) -> int:
        while jefe[i] != i:
            jefe[i] = jefe[jefe[i]]
            i = jefe[i]
        return i

    for i in range(len(pubs)):
        for j in range(i + 1, len(pubs)):
            if mismo_video(pubs[i], pubs[j]):
                jefe[raiz(i)] = raiz(j)
    grupos: dict[str, list[Publicacion]] = {}
    for i, p in enumerate(pubs):
        grupos.setdefault(str(raiz(i)), []).append(p)
    # Nombre del grupo = id de su mejor publicación (único; con el pie se pisaban grupos distintos).
    return {max(v, key=lambda p: p.visitas).id: v for v in grupos.values()}


def decidir(grupos: dict[str, list[Publicacion]]) -> tuple[list[Video], float]:
    mejores = {k: max(v, key=lambda p: p.visitas) for k, v in grupos.items()}
    visitas = [p.visitas for p in mejores.values()]
    corte = statistics.quantiles(visitas, n=100)[PERCENTIL - 1] if len(visitas) >= MIN_VIDEOS else float("inf")
    videos = []
    for clave, mejor in mejores.items():
        gana = mejor.visitas >= corte or (UMBRAL_FIJO is not None and mejor.visitas >= UMBRAL_FIJO)
        retencion = (round(mejor.tiempo_medio_s / mejor.duracion_s, 3)
                     if mejor.tiempo_medio_s and mejor.duracion_s else None)
        videos.append(Video(
            clave=clave, mejor_id=mejor.id, mejor_enlace=mejor.enlace, mejores_visitas=mejor.visitas,
            comentarios_mejor=mejor.comentarios, publicaciones=len(grupos[clave]),
            alguna_en_feed=any(p.en_feed for p in grupos[clave]), pie=mejor.pie, ganador=gana,
            ids=tuple(p.id for p in grupos[clave]), ultima_publicacion=max(p.momento for p in grupos[clave]),
            duracion_s=mejor.duracion_s, retencion=retencion))
    return sorted(videos, key=lambda v: v.mejores_visitas, reverse=True), corte


def toca(ahora: datetime) -> bool:
    if not SALIDA.exists():
        return True
    generado = json.loads(SALIDA.read_text(encoding="utf-8")).get("generado_en")
    return generado is None or ahora - datetime.fromisoformat(generado) >= timedelta(days=DIAS_VALIDEZ)


def calcular() -> None:
    pubs = candidatas()
    if not pubs:
        raise SystemExit(f"No hay reels candidatos (hacen falta reels de los últimos {DIAS_CANDIDATOS} días "
                         f"con al menos {HORAS_MINIMAS} h de vida)")
    videos, corte = decidir(agrupar(pubs))
    if len(videos) < MIN_VIDEOS:
        print(f"AVISO: solo hay {len(videos)} vídeos; con menos de {MIN_VIDEOS} no hay ganadores automáticos. "
              "Añádelos a mano desde el panel.")
    ganadores = [v for v in videos if v.ganador]
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps({"corte_percentil": corte if corte != float("inf") else None,
                                  "umbral_fijo": UMBRAL_FIJO, "generado_en": datetime.now(timezone.utc).isoformat(),
                                  "videos": [asdict(v) for v in videos]}, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    print(f"Publicaciones candidatas: {len(pubs)} | vídeos distintos: {len(videos)} | "
          f"corte P{PERCENTIL}: {corte:,.0f} visitas | GANADORES: {len(ganadores)}")
    for v in videos:
        marca = "GANA" if v.ganador else "    "
        feed = "feed" if v.alguna_en_feed else "trial"
        print(f"{marca} {v.mejores_visitas:>9,} vis | {v.comentarios_mejor:>5} com | {v.publicaciones} pub ({feed:<5}) | {v.pie[:50]}")


def main() -> None:
    if "--si-toca" in sys.argv[1:] and not toca(datetime.now(timezone.utc)):
        print(f"La lista de ganadores tiene menos de {DIAS_VALIDEZ} días: no se recalcula")
        return
    calcular()


if __name__ == "__main__":
    main()
