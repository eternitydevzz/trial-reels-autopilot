"""Recordatorio de renovar el token de GitHub que usa cron-job.org (lo lanza preparar cada día, al final).

Si pones la fecha de caducidad en config.json ("token_cron_caduca": "AAAA-MM-DD"), desde DIAS_AVISO días antes
la ejecución sale en rojo y GitHub te avisa por email. Si no la pones, no hace nada.
"""
from datetime import date, timedelta

import config

DIAS_AVISO = 14


def main() -> None:
    caduca_txt = config.CONFIG.get("token_cron_caduca")
    if not caduca_txt:
        print("Sin fecha de caducidad del token de cron-job.org en config.json: no se comprueba")
        return
    caduca = date.fromisoformat(caduca_txt)
    faltan = (caduca - date.today()).days
    if caduca - date.today() <= timedelta(days=DIAS_AVISO):
        raise SystemExit(f"RENUEVA EL TOKEN de cron-job.org: caduca el {caduca:%d-%m-%Y} (faltan {faltan} días). "
                         "GitHub → Settings → Developer settings → Fine-grained tokens → Regenerate; pégalo en tus "
                         "tareas de cron-job.org y pon la fecha nueva en config.json. Ver INSTALAR.md")
    print(f"Token de cron-job.org vigente hasta el {caduca:%d-%m-%Y} (faltan {faltan} días)")


if __name__ == "__main__":
    main()
