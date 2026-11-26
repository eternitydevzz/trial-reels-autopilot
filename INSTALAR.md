# Instalar Trial Reels Autopilot

Calculamos **1 hora** la primera vez (no lo hemos cronometrado; casi todo es crear cuentas). **Lo más fácil:** abre Claude Code en la carpeta del proyecto y dile *"instálame esto"*. Te irá diciendo lo que tienes que hacer tú y hará el resto, también lo de Meta y cron-job.org con Playwright.

## Contenido
- Antes de empezar
- 1. Tu copia del proyecto
- 2. Instalar en tu ordenador
- 3. Tus ajustes (config.json)
- 4. Tus claves (.env)
- 5. Comprobar
- 6. Subir las claves a GitHub
- 7. Primera prueba (sin publicar nada)
- 8. cron-job.org (que publique a su hora)
- 9. Encender el autopilot
- Actualizar
- Dónde queda cada cosa
- Problemas frecuentes

## Antes de empezar

Esto lo haces tú, una sola vez:

1. **Claude Code** instalado y con tu cuenta iniciada: https://code.claude.com/docs/en/setup
2. **Herramientas base**
   - Mac: **Homebrew** (te pedirá la contraseña del Mac): https://brew.sh
   - Windows: **Git for Windows** (obligatorio: sin él Claude Code no puede ejecutar los scripts): https://git-scm.com/downloads/win
3. **GitHub CLI** con tu cuenta de GitHub (si no tienes cuenta, créala gratis en https://github.com):
   - Mac: `brew install gh` · Windows: `winget install --id GitHub.cli -e`
   - Después, en una terminal: `gh auth login` y sigue los pasos (GitHub.com → HTTPS → navegador).
4. **Playwright para Claude Code** (para que Claude te guíe en Meta y cron-job.org): en una terminal, `claude mcp add playwright -- npx @playwright/mcp@latest`. Necesita Node.js (Mac: `brew install node` · Windows: `winget install --id OpenJS.NodeJS.LTS -e`).

## 1. Tu copia del proyecto

Cada alumno tiene **su propio repo en GitHub**: ahí GitHub Actions monta y publica tus vídeos, gratis.

```bash
gh repo create mis-trial-reels --template eternitydevzz/trial-reels-autopilot --public --clone
cd mis-trial-reels
```

- **Público** porque así GitHub Actions es gratis. Ten en cuenta que en `datos/` se guardará lo que publiques y sus visitas, y eso se verá. **Tus claves nunca se suben.**
- ¿Lo quieres privado? Cambia `--public` por `--private`. GitHub da 2.000 minutos de Actions al mes gratis en privado; no hemos medido cuántos gasta una cuenta.

## 2. Instalar en tu ordenador

Dentro de la carpeta del proyecto:

- **Mac:** `bash mac/instalar.sh`
- **Windows:** doble clic en `windows\instalar.cmd` (si Windows pregunta si confías en el script, di que sí: se lanza solo para esta vez).

Instala Python 3.12, ffmpeg y GitHub CLI si faltan, crea el Python propio del proyecto (`.venv`) y el archivo `.env` vacío. Se puede repetir: lo que ya está hecho se salta. Al final sale una comprobación: los ❌ se arreglan en los pasos siguientes.

## 3. Tus ajustes (config.json)

Abre `config.json` y cambia lo tuyo:

| Campo | Qué es | Ejemplo |
|---|---|---|
| `cuenta` | Tu usuario de Instagram | `"@mi_cuenta"` |
| `tema` | De qué va tu cuenta (Claude escribe los textos con esto) | `"recetas fáciles"` |
| `idioma` | Cómo escribe Claude los ganchos y pies | `"en español neutro, tono cercano (tutea al lector)"` |
| `idioma_audio` | Idioma en que hablas en los vídeos (código de 2 letras) | `"es"` |
| `zona` | Tu zona horaria | `"Europe/Madrid"`, `"America/Mexico_City"`, `"America/Bogota"` |
| `horas` | A qué horas publica (una por hora, de 0 a 23) | `[10, 14, 19]` |
| `autopilot` | Si publica solo. **Déjalo en `false`** hasta el paso 9 | `false` |
| `dias_entre_repeticiones` | Días mínimos antes de repetir el mismo vídeo | `4` |
| `minutos_entre_subidas` | Minutos mínimos entre dos publicaciones | `45` |
| `ubicacion_id` | Id de una ubicación de Facebook para cada trial (opcional) | `null` |
| `gancho_sin` | Palabras que el gancho no puede llevar | `["gratis"]` |
| `modelo_claude` | Modelo de Claude que escribe los textos | `"claude-opus-5-5"` |
| `graph_base` | Dirección de la API de Meta. No la cambies | |
| `token_cron_caduca` | Fecha en que caduca tu token de cron-job.org (paso 8) | `"2027-11-26"` |

Empieza con **3 horas al día**: Instagram puede bajar el alcance si se abusa, y cada vídeo solo se repite cada 4 días.

## 4. Tus claves (.env)

**Escríbelas tú en el archivo `.env`, nunca en el chat de Claude.** Ábrelo así:

- Mac: `open -e .env` · Windows: `notepad .env`

Son 5 líneas:

| Clave | De dónde sale |
|---|---|
| `IG_TOKEN` y `IG_USER_ID` | Meta: sigue [GUIA-META.md](GUIA-META.md) (unos 20 minutos) |
| `ANTHROPIC_API_KEY` | [platform.claude.com](https://platform.claude.com/settings/keys) → **Create Key**. Es de pago por uso: añade saldo en *Billing*. Cada versión hace una llamada a Claude (no hemos medido cuánto cuesta) |
| `SUPABASE_URL` y `SUPABASE_SECRET_KEY` | Supabase, ver abajo |

### Supabase (donde se dejan los vídeos para que Instagram los recoja)

Instagram solo publica vídeos que estén en una dirección pública. Cada versión se sube a Supabase al montarla y se borra al publicarla.

1. Crea una cuenta en [supabase.com](https://supabase.com) y un proyecto nuevo (**plan gratis**; apunta la contraseña de la base de datos aunque no la usamos).
2. **Storage** → **New bucket** → nombre **`videos`** → activa **Public bucket** → **Create**.
3. **Project Settings** → **Data API** (o **API**): copia la **Project URL** → `SUPABASE_URL`.
4. **Project Settings** → **API Keys**: copia la **secret key** (empieza por `sb_secret_`) → `SUPABASE_SECRET_KEY`. Es secreta: solo en `.env`.

> Estos pasos de Supabase no se han recorrido pantalla a pantalla el 26-nov-2026: si un botón tiene otro nombre, busca uno parecido. Los límites del plan gratis tampoco los hemos verificado.

## 5. Comprobar

- Mac: `.venv/bin/python -X utf8 motor/comprobar.py --sin-github`
- Windows: `.venv\Scripts\python.exe -X utf8 motor/comprobar.py --sin-github`

Tiene que salir **"Todo listo."**. Cada ❌ dice qué hacer.

## 6. Subir las claves a GitHub

GitHub Actions necesita tus claves para trabajar. Este script las sube a los *Secrets* de tu repo sin enseñarlas:

- Mac: `.venv/bin/python -X utf8 motor/subir_claves.py`
- Windows: `.venv\Scripts\python.exe -X utf8 motor/subir_claves.py`

Comprueba que salen los 5 con ✅. Repite el paso 5 sin `--sin-github`: ahora también mira GitHub.

## 7. Primera prueba (sin publicar nada)

1. Lanza la tarea que monta las versiones (tarda 5-10 minutos la primera vez):

   ```bash
   gh workflow run preparar
   gh run watch
   ```

2. Cuando termine en verde, baja lo que hizo y abre el panel:
   - Mac: `git pull` y `bash mac/arrancar.sh`
   - Windows: `git pull` y doble clic en `windows\arrancar.cmd`
3. En **Ganadores** salen tus mejores reels. En **Versiones**, los vídeos montados con su gancho.
4. Prueba que Instagram los acepta **sin publicar** (cambia el nombre por el de una versión del panel):

   ```bash
   .venv/bin/python -X utf8 motor/versiones.py probar <archivo.mp4>
   ```

   En Windows: `.venv\Scripts\python.exe` en vez de `.venv/bin/python`. Tiene que decir **"PRUEBA OK … NO se ha publicado"**.

## 8. cron-job.org (que publique a su hora)

GitHub tiene horario propio, pero avisa de que se puede retrasar o saltar cuando hay mucha carga. En nuestras pruebas, una tarea programada "cada hora" solo se ejecutó 5 veces en 43 horas. cron-job.org la lanza puntual, gratis.

**8.1 Un token de GitHub solo para esto**

1. GitHub → foto → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. Nombre: `trial-reels-cron`. Caducidad: la más larga que te deje. **Apunta la fecha** y ponla en `config.json` → `token_cron_caduca` (GitHub te avisará por email 14 días antes).
3. **Repository access** → *Only select repositories* → tu repo.
4. **Permissions** → **Actions**: *Read and write*. Nada más.
5. **Generate token** y cópialo (solo se ve una vez).

**8.2 Dos tareas en cron-job.org**

Crea una cuenta en [cron-job.org](https://cron-job.org) → **Create cronjob**, dos veces:

| | Tarea 1: autopilot | Tarea 2: preparar |
|---|---|---|
| URL | `https://api.github.com/repos/<tu-usuario>/<tu-repo>/actions/workflows/autopilot.yml/dispatches` | igual, con `preparar.yml` |
| Cuándo | cada hora, en el minuto 1 | 1 vez al día, 2 horas antes de tu primera hora |
| Zona horaria | la de `config.json` | la de `config.json` |

En las dos, pestaña **Advanced**:
- **Request method:** `POST`
- **Headers:** `Authorization` = `Bearer <tu token del paso 8.1>` · `Accept` = `application/vnd.github+json`
- **Request body:** `{"ref":"main"}`
- Activa los avisos por email si falla.

Pulsa **Test run** en cada una: tiene que responder **204**, y en GitHub (pestaña **Actions**) aparece la ejecución.

## 9. Encender el autopilot

Abre el panel y activa el interruptor **Autopilot** (arriba a la derecha). Desde ese momento GitHub publica un trial reel en cada una de tus horas, sin que tengas el ordenador encendido. Para pararlo, apágalo igual.

Mira el primer día en el panel (**Versiones** y **Resultados**) que todo sale a su hora.

## Actualizar

- Mac: `bash mac/actualizar.sh` · Windows: `windows\actualizar.cmd`

Baja lo último de tu repo (lo que guardó GitHub) y las librerías.

## Dónde queda cada cosa

| Qué | Dónde |
|---|---|
| Tus ajustes | `config.json` (se sube a tu repo) |
| Tus claves | `.env` en el PC y *Secrets* en GitHub (nunca en el repo) |
| Lo publicado, las métricas y la cola | `datos/` (en tu repo: lo escribe GitHub Actions) |
| Vídeos descargados y montados en tu PC | `trabajo/` (no se sube) |
| Tu nombre y gustos para Claude | `usuario.md` (no se sube) |

## Problemas frecuentes

- **`(#10) Application does not have permission`** al leer métricas: el token no tiene `instagram_manage_insights`. Ver la tabla del final de [GUIA-META.md](GUIA-META.md).
- **El panel tarda en abrir con `localhost`**: usa `http://127.0.0.1:8787` (Windows prueba primero IPv6 y tarda unos 2 s más).
- **La ejecución de GitHub sale en rojo con "tocaba publicar y no hay versiones en cola"**: no hay ganadores disponibles para hoy (cada vídeo descansa 4 días). Añade ganadores a mano en el panel (**Ganadores** → pega el enlace de un reel tuyo) o pon menos horas.
- **"Sin configurar (faltan los secretos…)"** en GitHub Actions: repite el paso 6.
- **Windows: «la carpeta del proyecto está en una ruta demasiado larga»** o pip dice *Long Path support*: mueve la carpeta a una ruta corta (por ejemplo `C:\trial-reels`) y repite el instalador. Windows no deja rutas de más de 260 caracteres.
- **En Windows dice que no encuentra `bash`**: instala Git for Windows y vuelve a abrir la terminal.
