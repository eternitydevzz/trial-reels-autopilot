"""Comprueba que todo está bien configurado. No publica nada ni gasta nada.

Uso (desde la raíz del proyecto):
  python -X utf8 motor/comprobar.py            # todo (PC + GitHub)
  python -X utf8 motor/comprobar.py --sin-github

Cada línea sale con ✅ (bien), ⚠️ (aviso) o ❌ (hay que arreglarlo) y, si falla, qué hacer.
Las claves nunca se imprimen.
"""
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

import config

PERMISOS_NECESARIOS = ("instagram_basic", "instagram_content_publish", "instagram_manage_insights")
SECRETOS = ("IG_TOKEN", "IG_USER_ID", "ANTHROPIC_API_KEY", "SUPABASE_URL", "SUPABASE_SECRET_KEY")
fallos = 0


def bien(texto: str) -> None:
    print(f"✅ {texto}")


def aviso(texto: str) -> None:
    print(f"⚠️  {texto}")


def mal(texto: str, arreglo: str) -> None:
    global fallos
    fallos += 1
    print(f"❌ {texto}\n   → {arreglo}")


def comprobar_config() -> None:
    c = config.CONFIG
    if c["cuenta"] in ("@tu_cuenta", "", None):
        mal("config.json: \"cuenta\" sigue con el ejemplo", "Pon tu usuario de Instagram, por ejemplo \"@mi_cuenta\"")
    else:
        bien(f"config.json: cuenta {c['cuenta']}, horas {c['horas']} ({c['zona']}), autopilot "
             f"{'ENCENDIDO' if c['autopilot'] else 'apagado'}")


def comprobar_programas() -> None:
    for programa in ("ffmpeg", "ffprobe"):
        if shutil.which(programa):
            bien(f"{programa} instalado")
        else:
            mal(f"falta {programa}", "Ejecuta el instalador de tu sistema (ver INSTALAR.md)")


def comprobar_claves() -> bool:
    faltan = [k for k in SECRETOS if not config.claves().get(k)]
    if faltan:
        mal(f"faltan claves en .env: {', '.join(faltan)}", "Abre el archivo .env y rellénalas (ver INSTALAR.md)")
        return False
    bien("las 5 claves están en .env")
    return True


def comprobar_instagram() -> None:
    import instagram
    try:
        cuenta = instagram.pedir(config.clave("IG_USER_ID"), {"fields": "username"})
    except instagram.ErrorInstagram as e:
        mal(f"Instagram no acepta el token o el IG_USER_ID: {e}", "Repite el paso 5 de GUIA-META.md")
        return
    usuario = cuenta.get("username", "?")
    esperado = config.CONFIG["cuenta"].lstrip("@").lower()
    if usuario.lower() != esperado:
        aviso(f"el token es de @{usuario}, pero config.json dice {config.CONFIG['cuenta']}")
    else:
        bien(f"Instagram: token válido para @{usuario}")
    try:
        datos = instagram.pedir("me/permissions", {}).get("data", [])
    except instagram.ErrorInstagram as e:
        aviso(f"no pude leer los permisos del token ({e})")
        return
    concedidos = {p["permission"] for p in datos if p.get("status") == "granted"}
    faltan = [p for p in PERMISOS_NECESARIOS if p not in concedidos]
    if faltan:
        mal(f"al token le faltan permisos: {', '.join(faltan)}", "Paso 4.4 y 5 de GUIA-META.md")
    else:
        bien(f"permisos del token: {', '.join(PERMISOS_NECESARIOS)}")


def comprobar_claude() -> None:
    try:
        import anthropic
    except ImportError:
        mal("falta el paquete anthropic", "Ejecuta el instalador de tu sistema")
        return
    try:   # listar modelos no gasta tokens
        anthropic.Anthropic(api_key=config.clave("ANTHROPIC_API_KEY")).models.list(limit=1)
        bien("clave de Claude válida")
    except anthropic.AuthenticationError:
        mal("la clave de Claude no es válida", "Crea otra en https://platform.claude.com/settings/keys")
    except anthropic.APIError as e:
        aviso(f"no pude comprobar la clave de Claude: {e}")


def comprobar_supabase() -> None:
    base = config.clave("SUPABASE_URL").rstrip("/")
    clave = config.clave("SUPABASE_SECRET_KEY")
    peticion = urllib.request.Request(f"{base}/storage/v1/bucket/videos",
                                      headers={"apikey": clave, "Authorization": f"Bearer {clave}"})
    try:
        with urllib.request.urlopen(peticion, timeout=30) as r:
            bucket = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (400, 404):
            mal("en Supabase no existe el bucket \"videos\"", "Créalo público (paso de Supabase en INSTALAR.md)")
        else:
            mal(f"Supabase respondió {e.code}", "Revisa SUPABASE_URL y SUPABASE_SECRET_KEY en .env")
        return
    except urllib.error.URLError as e:
        mal(f"no puedo conectar con Supabase ({e.reason})", "Revisa SUPABASE_URL en .env")
        return
    if bucket.get("public"):
        bien("Supabase: bucket \"videos\" público")
    else:
        mal("el bucket \"videos\" de Supabase no es público", "Supabase → Storage → videos → Edit → Public bucket")


def comprobar_github() -> None:
    if not shutil.which("gh"):
        mal("falta GitHub CLI (gh)", "Ejecuta el instalador de tu sistema")
        return
    sesion = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True)
    if sesion.returncode != 0:
        mal("gh no tiene sesión iniciada", "Ejecuta: gh auth login")
        return
    lista = subprocess.run(["gh", "secret", "list"], cwd=config.RAIZ, capture_output=True, text=True)
    if lista.returncode != 0:
        mal("no puedo leer los secretos del repo", "¿Esta carpeta es tu copia del repo en GitHub? Ver INSTALAR.md")
        return
    subidos = {linea.split()[0] for linea in lista.stdout.splitlines() if linea.strip()}
    faltan = [s for s in SECRETOS if s not in subidos]
    if faltan:
        mal(f"faltan secretos en GitHub: {', '.join(faltan)}", "Ejecuta: python -X utf8 motor/subir_claves.py")
    else:
        bien("GitHub: los 5 secretos están subidos")


def main() -> None:
    comprobar_config()
    comprobar_programas()
    if comprobar_claves():
        comprobar_instagram()
        comprobar_claude()
        comprobar_supabase()
    if "--sin-github" not in sys.argv[1:]:
        comprobar_github()
    print()
    if fallos:
        raise SystemExit(f"Hay {fallos} cosa(s) que arreglar (las ❌ de arriba).")
    print("Todo listo.")


if __name__ == "__main__":
    main()
