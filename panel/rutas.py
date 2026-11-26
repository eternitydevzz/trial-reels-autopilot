"""Rutas del panel: /api/panel?r=<ruta>. Devuelven (código HTTP, datos en JSON)."""
import json

import acciones
import datos
import repo
from instagram import ErrorInstagram

LECTURAS = {"ganadores": datos.ganadores, "resultados": datos.resultados, "versiones": acciones.versiones}


def _cuerpo(cuerpo: bytes) -> dict:
    try:
        peticion = json.loads(cuerpo or b"{}")
    except json.JSONDecodeError:
        return {}
    return peticion if isinstance(peticion, dict) else {}


def _texto(peticion: dict, campo: str) -> str:
    valor = peticion.get(campo, "")
    return valor if isinstance(valor, str) else ""


def _accion(ruta: str, peticion: dict) -> object:
    archivo = _texto(peticion, "archivo")
    if ruta == "sincronizar":
        repo.sincronizar()
        return {"ok": True}
    if ruta == "publicar":
        return acciones.publicar_ahora(archivo)
    if ruta == "descartar":
        acciones.descartar(archivo)
        return {"ok": True}
    if ruta == "editar":
        return acciones.editar(archivo, _texto(peticion, "gancho"), _texto(peticion, "pie"))
    if ruta == "rehacer":
        acciones.rehacer(archivo)
        return {"ok": True}
    if ruta == "autopilot":
        return acciones.cambiar_autopilot(peticion.get("encendido") is True)
    if ruta == "anadir":
        return acciones.anadir_ganador(_texto(peticion, "enlace"))
    return None


def responder(metodo: str, ruta: str, cuerpo: bytes) -> tuple[int, object]:
    try:
        if metodo == "GET" and ruta in LECTURAS:
            return 200, LECTURAS[ruta]()
        if metodo == "POST":
            resultado = _accion(ruta, _cuerpo(cuerpo))
            if resultado is not None:
                return 200, resultado
    except acciones.ErrorAccion as e:
        return 400, {"error": str(e)}
    except repo.ErrorRepo as e:
        return 500, {"error": f"No se pudo sincronizar con GitHub: {e}"}
    except ErrorInstagram as e:
        return 502, {"error": str(e)}
    except SystemExit as e:   # mensajes claros del motor (falta una clave, config.json mal...)
        return 500, {"error": str(e)}
    return 404, {"error": "Esa ruta no existe"}
