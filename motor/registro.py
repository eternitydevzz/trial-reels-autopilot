"""Lo que se guarda en datos/ (en git, para que el PC y GitHub Actions vean lo mismo).

- datos/publicaciones.json: cada trial publicado (y sus métricas, que añade medir.py).
- datos/versiones/<clave>.json: la ficha de cada versión montada (gancho, pie, cambios).
"""
import json

import config

REGISTRO = config.DATOS / "publicaciones.json"
VERSIONES = config.DATOS / "versiones"


def leer_registro() -> list[dict]:
    return json.loads(REGISTRO.read_text(encoding="utf-8")) if REGISTRO.exists() else []


def guardar_registro(registro: list[dict]) -> None:
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(json.dumps(registro, ensure_ascii=False, indent=1), encoding="utf-8")


def todas_las_fichas() -> list[dict]:
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted(VERSIONES.glob("*.json"))]


def fichas(media_id: str) -> list[dict]:
    return [f for f in todas_las_fichas() if f["origen"] == media_id]


def guardar_ficha(ficha: dict) -> None:
    VERSIONES.mkdir(parents=True, exist_ok=True)
    (VERSIONES / f"{ficha['clave']}.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=1),
                                                       encoding="utf-8")


def borrar_ficha(clave: str) -> None:
    (VERSIONES / f"{clave}.json").unlink(missing_ok=True)


def pendientes() -> list[dict]:
    """Versiones montadas que aún no se han publicado (la cola)."""
    publicados = {p["archivo"] for p in leer_registro()}
    return [f for f in todas_las_fichas() if f["archivo"] not in publicados]
