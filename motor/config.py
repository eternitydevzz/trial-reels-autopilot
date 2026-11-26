"""Ajustes del proyecto.

- config.json (raíz): lo que eliges tú (cuenta, idioma, horas...). Se explica en INSTALAR.md.
- Claves: en el PC, del archivo .env (nunca se sube); en GitHub, de los secretos del repo.
Las claves nunca se imprimen.
"""
import json
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_CONFIG = RAIZ / "config.json"
DATOS = RAIZ / "datos"          # en git: GitHub Actions guarda aquí lo publicado, las métricas y la cola
TRABAJO = RAIZ / "trabajo"      # fuera de git: vídeos descargados y montados
FUENTE = RAIZ / "recursos" / "fuentes" / "InstrumentSans.ttf"

CLAVES = ("IG_TOKEN", "IG_USER_ID", "ANTHROPIC_API_KEY", "SUPABASE_URL", "SUPABASE_SECRET_KEY")
OBLIGATORIOS = ("cuenta", "tema", "idioma", "idioma_audio", "zona", "horas", "autopilot",
                "dias_entre_repeticiones", "minutos_entre_subidas", "modelo_claude", "graph_base")


def leer_config() -> dict:
    if not ARCHIVO_CONFIG.exists():
        raise SystemExit("Falta config.json en la raíz del proyecto")
    try:
        datos = json.loads(ARCHIVO_CONFIG.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"config.json tiene un error de formato (línea {e.lineno}): {e.msg}") from None
    faltan = [c for c in OBLIGATORIOS if c not in datos]
    if faltan:
        raise SystemExit(f"Faltan estos campos en config.json: {', '.join(faltan)}")
    horas = datos["horas"]
    if not horas or any(not isinstance(h, int) or not 0 <= h <= 23 for h in horas) or horas != sorted(set(horas)):
        raise SystemExit("En config.json, \"horas\" tiene que ser una lista de horas enteras de 0 a 23, "
                         "ordenadas y sin repetir. Ejemplo: [10, 14, 19]")
    return datos


def guardar_config(nuevos: dict) -> None:
    ARCHIVO_CONFIG.write_text(json.dumps(nuevos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _leer_dot_env() -> dict[str, str]:
    archivo = RAIZ / ".env"
    if not archivo.exists():
        return {}
    pares = (linea.split("=", 1) for linea in archivo.read_text(encoding="utf-8-sig").splitlines()
             if "=" in linea and not linea.lstrip().startswith("#"))
    return {k.strip(): v.strip() for k, v in pares if v.strip()}


def claves() -> dict[str, str]:
    """Las claves del .env y, por encima, las del entorno (secretos de GitHub Actions)."""
    valores = {k: v for k, v in _leer_dot_env().items() if k in CLAVES}
    valores.update({k: v for k, v in os.environ.items() if k in CLAVES and v})
    return valores


def clave(nombre: str) -> str:
    valor = claves().get(nombre)
    if not valor:
        raise SystemExit(f"Falta la clave {nombre}: ponla en el archivo .env (en el PC) "
                         "o en los secretos del repo de GitHub (en Actions). Ver INSTALAR.md")
    return valor


def carpeta(media_id: str) -> Path:
    """Carpeta de trabajo de un reel (descarga, gancho, vista previa)."""
    c = TRABAJO / media_id
    c.mkdir(parents=True, exist_ok=True)
    return c


CONFIG = leer_config()
