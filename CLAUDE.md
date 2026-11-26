# Trial Reels Autopilot · manual para Claude

App local con motor de scripts: detecta los reels ganadores de **una** cuenta de Instagram, monta versiones con ffmpeg (gancho en pantalla + pie reescrito por la API de Claude) y GitHub Actions las publica solas como Trial Reels a las horas de `config.json`. El panel del PC (`panel/`) sirve para revisar y controlar.

**Habla siempre en español**, claro y sencillo.

## Al empezar cada conversación

1. Lee **`usuario.md`** (en la raíz; no se sube a git) y llama al usuario por su nombre.
2. Si no existe (recién instalado), pregúntale cómo se llama y créalo con esta forma:

   ```markdown
   # Usuario
   nombre: <su nombre>

   ## Gustos
   - <lo que le gusta o no, en cuanto lo diga>

   ## Cambios que ha pedido
   - <fecha> · <qué pidió cambiar>
   ```

3. Cada vez que diga algo que le gusta o no, o pida un cambio, apúntalo ahí en el momento.

## Python del proyecto

Usa **siempre** el Python del `.venv` (lo crea el instalador):

- Mac: `.venv/bin/python -X utf8 <script>`
- Windows (Git Bash): `.venv/Scripts/python.exe -X utf8 <script>`

Si no existe `.venv`, la instalación no está hecha: ve a «Si te piden instálame esto».

## Si te piden «instálame esto»

Sigue [INSTALAR.md](INSTALAR.md) **en orden**, un paso cada vez, y comprueba cada uno antes de seguir.

1. Mira si es Mac o Windows. Comprueba «Antes de empezar» y **pide a la persona** lo que solo puede hacer ella: Homebrew (pide su contraseña), Git for Windows, `gh auth login`, añadir Playwright.
2. Paso 1: crea su copia con `gh repo create … --template` y trabaja **dentro de esa carpeta**. Pregúntale antes si público o privado (público = Actions gratis, pero `datos/` se ve).
3. Paso 2: ejecuta el instalador y cuenta lo que imprime. Si falla, di en qué paso y qué quedó hecho.
4. Paso 3: pregúntale cuenta, tema, idioma, zona y horas, y escribe `config.json`. Deja `"autopilot": false`.
5. Paso 4: **las claves nunca se escriben en el chat.** Dale el comando que abre `.env` (`open -e .env` / `notepad .env`) y que las pegue ella.
   - Meta: guíala con [GUIA-META.md](GUIA-META.md) usando Playwright (ver abajo).
6. Pasos 5 y 6: `motor/comprobar.py --sin-github`, luego `motor/subir_claves.py` y `motor/comprobar.py`. Hasta que no salga «Todo listo.» no se sigue.
7. Paso 7: `gh workflow run preparar`, espera con `gh run watch`, `git pull`, abre el panel y `motor/versiones.py probar <archivo>` (**no publica**).
8. Paso 8: cron-job.org con Playwright (ver abajo).
9. Paso 9: **solo con su sí explícito**, enciende el autopilot (interruptor del panel o `"autopilot": true` + commit + push).

## Guiar con Playwright (Meta y cron-job.org)

- **Contraseñas, códigos de verificación y el clic en «Copiar» de un token los hace la persona.** Tú le dices dónde está y esperas a que diga «listo».
- **Nunca leas ni escribas un token o una clave en el chat**, ni en capturas: si una pantalla puede mostrar un token, no hagas captura.
- En Meta, los clics normales de Playwright a menudo se quedan esperando («waiting for element to be stable»). Lo que funciona: buscar el elemento por su texto con `page.evaluate`, llevarlo a la vista con `scrollIntoView`, leer su posición con `getBoundingClientRect()` y pulsar con `page.mouse.click(x, y)`.
- Abre una pestaña nueva y no toques otras pestañas de la persona.
- Si una pantalla no coincide con la guía, descríbesela, busca el botón con un nombre parecido y apunta la diferencia para mejorar la guía.

## Cómo funciona

| Paso | Quién | Qué pasa |
|---|---|---|
| Ganadores | `motor/ganadores.py` (cada 7 días, en `preparar`) | Top 20 % por visitas de los últimos 180 días, agrupando el mismo vídeo por huella de fotogramas → `datos/ganadores.json` |
| Preparar | `motor/preparar.py` (GitHub, 1 vez al día) | Una versión por cada hora de `config.json`: Whisper → Claude (gancho + pie) → ffmpeg → Supabase. Ficha en `datos/versiones/` |
| Publicar | `motor/publicar.py` (GitHub, cada hora) | Si toca una hora (en sus primeros 50 min), publica la primera de la cola que cumpla las reglas → `datos/publicaciones.json` |
| Medir | `motor/medir.py` (GitHub, cada hora) | Métricas de cada trial y foto a las 24 h |
| Panel | `panel/servidor.py` (PC) | Lee y cambia `datos/` y `config.json`, y sube cada cambio a GitHub |

Reglas al publicar: el mismo vídeo (todos sus ids) no se repite en `dias_entre_repeticiones` días; entre dos subidas, `minutos_entre_subidas`; una publicación por hora de la lista; si GitHub llega tarde, esa hora se salta.

## Comandos útiles

| Para | Comando (con el Python del `.venv`) |
|---|---|
| Comprobar todo | `motor/comprobar.py` |
| Recalcular ganadores | `motor/ganadores.py` |
| Qué prepararía / prepararlo | `motor/preparar.py --simular` · `motor/preparar.py` · `motor/preparar.py <id>` |
| Qué publicaría ahora | `motor/publicar.py --simular` |
| Probar una versión sin publicar | `motor/versiones.py probar <archivo.mp4>` |
| Publicar una versión ya (con las reglas) | `motor/versiones.py publicar <archivo.mp4>` (**solo con su sí**) |
| Abrir el panel | `mac/arrancar.sh` · `windows\arrancar.cmd` (http://127.0.0.1:8787) |

## Dónde está cada cosa

- `config.json`: ajustes del usuario.
- `motor/`: la lógica. `config.py` lee `config.json` y las claves; `instagram.py`, la API; `textos.py`, Whisper y Claude; `montaje.py`, ffmpeg y el gancho; `versiones.py`, preparar/publicar/reglas; `registro.py`, lo que hay en `datos/`.
- `panel/`: servidor local (`servidor.py`, `rutas.py`, `acciones.py`, `datos.py`, `repo.py`) y la web (`panel/web/`).
- `datos/`: **en git** (GitHub Actions lo usa como base de datos). Si cambias algo aquí desde el PC, haz commit y push o GitHub no lo verá.
- `trabajo/`, `.venv/`, `.env`, `usuario.md`: solo en el PC, nunca en git.

## Reglas para trabajar aquí

- **Nunca publiques en Instagram sin su sí explícito.** Para probar, `probar` (no publica).
- **Las claves solo en `.env` y en los Secrets de GitHub** (`motor/subir_claves.py`). Nunca en el código, en el chat ni en un commit.
- **Un solo código para Mac y Windows.** Rutas con `/`; en Windows los comandos van por Git Bash.
- **Antes de subir cambios de `datos/`**, recuerda que GitHub Actions también escribe ahí: `git pull --rebase` antes de `git push`.
- **Versiones:** cada cambio que deba llegar a los alumnos sube la versión y se apunta en CHANGELOG.md.

## Lo que no hay que hacer

- No encender el autopilot ni subir horas al día sin preguntar: Instagram puede bajar el alcance si se abusa.
- No borrar `datos/publicaciones.json`: es lo que impide repetir un vídeo antes de tiempo.
- No cambiar `graph_base` salvo que Meta retire esa versión de la API (lo dirá el error).
