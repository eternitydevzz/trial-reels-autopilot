"""Sube las claves del archivo .env a los secretos de tu repo de GitHub (los usa GitHub Actions).

Uso (desde la raíz del proyecto, con "gh auth login" hecho):
  python -X utf8 motor/subir_claves.py

Cada clave se pasa a "gh secret set" por dentro (entrada estándar): nunca se imprime ni queda en el historial.
Se puede repetir cuando cambies una clave.
"""
import shutil
import subprocess

import config


def main() -> None:
    if not shutil.which("gh"):
        raise SystemExit("Falta GitHub CLI (gh): ejecuta el instalador de tu sistema")
    claves = config.claves()
    faltan = [k for k in config.CLAVES if not claves.get(k)]
    if faltan:
        raise SystemExit(f"Faltan claves en .env: {', '.join(faltan)}. Rellénalas antes de subirlas.")
    for nombre in config.CLAVES:
        r = subprocess.run(["gh", "secret", "set", nombre], input=claves[nombre], cwd=config.RAIZ,
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"No se pudo subir {nombre}: {r.stderr.strip()[-300:]}\n"
                             "¿Hiciste «gh auth login» y esta carpeta es tu copia del repo? Ver INSTALAR.md")
        print(f"✅ {nombre} subido")
    print("Listo: GitHub Actions ya tiene tus claves.")


if __name__ == "__main__":
    main()
