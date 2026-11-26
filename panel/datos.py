"""Datos de las pantallas Ganadores y Resultados (salen de datos/, el mismo sitio donde escribe GitHub)."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import config
import preparar
import registro
from instagram import portadas

HORAS_RESULTADO = 24


def _leer(ruta: Path, defecto: object) -> object:
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else defecto


def _fecha(iso: str) -> datetime:
    return datetime.fromisoformat(iso)


def _publicaciones() -> list[dict]:
    return sorted(registro.leer_registro(), key=lambda r: r["publicado_en"], reverse=True)


def _todos_los_videos() -> list[dict]:
    todos = _leer(preparar.GANADORES, {"videos": []})["videos"]
    vistos = {i for v in todos for i in v["ids"]}
    return todos + [m for m in _leer(preparar.MANUALES, []) if not set(m["ids"]) & vistos]


def ganadores() -> dict:
    corte = _leer(preparar.GANADORES, {}).get("corte_percentil")
    dias = config.CONFIG["dias_entre_repeticiones"]
    propias = _publicaciones()
    ahora = datetime.now(timezone.utc)
    lista = []
    for v in preparar.videos_ganadores():
        fechas = [v["ultima_publicacion"]] + [p["publicado_en"] for p in propias if p["origen"] in v["ids"]]
        ultima = max(fechas, key=_fecha)
        vuelve = _fecha(ultima) + timedelta(days=dias)
        lista.append({"id": v["mejor_id"], "titulo": v["pie"], "visitas": v["mejores_visitas"],
                      "retencion": v["retencion"], "duracion_s": v["duracion_s"],
                      "publicaciones": v["publicaciones"] + sum(1 for p in propias if p["origen"] in v["ids"]),
                      "ultima": ultima, "disponible_desde": vuelve.isoformat(), "disponible": vuelve <= ahora,
                      "manual": bool(v.get("manual"))})
    extra = portadas([g["id"] for g in lista]) if lista else {}
    for g in lista:
        g.update(extra.get(g["id"], {}))
    return {"corte": corte, "dias_minimos": dias, "ganadores": lista}


def resultados() -> dict:
    por_id = {i: v for v in _todos_los_videos() for i in v["ids"]}
    fichas = {f["archivo"]: f for f in registro.todas_las_fichas()}
    ahora = datetime.now(timezone.utc)
    lista = []
    for p in _publicaciones():
        # Métricas que guarda GitHub Actions: la foto de 24 h si ya existe; si no, la última.
        m = p.get("metricas_24h") or p.get("metricas_ultimas") or {}
        video = por_id.get(p["origen"], {})
        ficha = fichas.get(p["archivo"], {})
        cambios = ficha.get("cambios") or {"velocidad": 1.0, "inicio_s": 0.0}
        duracion = video.get("duracion_s")
        duracion_version = (duracion - cambios["inicio_s"]) / cambios["velocidad"] if duracion else None
        medio_s = (m.get("ig_reels_avg_watch_time") or 0) / 1000
        horas = (ahora - _fecha(p["publicado_en"])).total_seconds() / 3600
        lista.append({"id": p["publicacion"], "origen": p["origen"], "titulo": video.get("pie", ""),
                      "gancho": " ".join(ficha.get("gancho", [])), "publicado_en": p["publicado_en"],
                      "horas": round(horas, 1), "cumplio_24h": horas >= HORAS_RESULTADO,
                      "foto_24h": "metricas_24h" in p, "medido_en": m.get("en"), "horas_medida": m.get("horas"),
                      "visitas": m.get("views", 0), "alcance": m.get("reach", 0), "likes": m.get("likes", 0),
                      "comentarios": m.get("comments", 0), "compartidos": m.get("shares", 0),
                      "guardados": m.get("saved", 0), "tiempo_medio_s": round(medio_s, 1),
                      "retencion": round(medio_s / duracion_version, 3) if duracion_version and medio_s else None})
    extra = portadas([r["id"] for r in lista]) if lista else {}
    for r in lista:
        r.update(extra.get(r["id"], {}))
    return {"horas_resultado": HORAS_RESULTADO, "publicaciones": lista}
