<div align="center">

# 🎬 Trial Reels Autopilot

### Tus reels ganadores, convertidos en Trial Reels nuevos cada día. Solos.

**Detecta lo que mejor te funcionó · crea versiones distintas con IA · las publica como Trial Reels · mide qué funciona**

![Mac](https://img.shields.io/badge/Mac-listo-000000?logo=apple&logoColor=white)
![Windows](https://img.shields.io/badge/Windows%2010%20%2F%2011-listo-0078D4)
![Claude](https://img.shields.io/badge/Claude-Code-D97757?logo=anthropic&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-gratis-2088FF?logo=githubactions&logoColor=white)
![Instagram](https://img.shields.io/badge/API_oficial-Instagram-E4405F?logo=instagram&logoColor=white)
![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green)

<br>

<table>
  <tr>
    <th>📥 Tu reel ganador</th>
    <th>➡️</th>
    <th>✨ La versión que se publica</th>
  </tr>
  <tr>
    <td><img src="docs/img/antes.jpg" alt="Fotograma del reel original, sin texto encima" width="260"></td>
    <td align="center"><b>Otro encuadre<br>Otro ritmo<br>Otro color<br>Gancho nuevo<br>Pie nuevo</b></td>
    <td><img src="docs/img/despues.gif" alt="El mismo reel con otro encuadre y el gancho ANALIZA LA BOLSA COMO WALL STREET apareciendo en cajas negras" width="260"></td>
  </tr>
  <tr>
    <td align="center"><sub>Reel original · 121.627 visitas</sub></td>
    <td></td>
    <td align="center"><sub>Montado por este proyecto, con el gancho estilo "Classic" de Instagram</sub></td>
  </tr>
</table>

**🖥️ Tu ordenador puede estar apagado:** el trabajo lo hace GitHub Actions, gratis.

[**🚀 Instalar**](INSTALAR.md) · [**📸 Guía de Meta**](GUIA-META.md) · [**🤖 Manual para Claude**](CLAUDE.md) · [**📝 Cambios**](CHANGELOG.md)

</div>

---

## ⚡ En 30 segundos

<table>
  <tr>
    <td align="center" width="25%"><h1>🏆</h1><b>1. Detecta</b><br><sub>El 20 % de tus reels con más visitas de los últimos 180 días, más los que añadas a mano</sub></td>
    <td align="center" width="25%"><h1>✂️</h1><b>2. Versiona</b><br><sub>Cambia encuadre, ritmo y color, pone un gancho en pantalla y Claude reescribe el pie</sub></td>
    <td align="center" width="25%"><h1>🚀</h1><b>3. Publica</b><br><sub>Como Trial Reel, a tus horas, sin repetir el mismo vídeo en 4 días</sub></td>
    <td align="center" width="25%"><h1>📊</h1><b>4. Mide</b><br><sub>Visitas a las 24 h de cada trial. Claude aprende qué ganchos funcionan en tu cuenta</sub></td>
  </tr>
</table>

> 💬 Si tu pie lleva **"Comenta PALABRA"**, la palabra se mantiene en cada versión: tu automatización de mensajes sigue funcionando.

## 🔄 Cómo funciona

```mermaid
flowchart LR
    A["📸 Tus reels<br/>en Instagram"] --> B["🏆 Ganadores<br/>top 20 %"]
    B --> C["🎙️ Whisper<br/>transcribe"]
    C --> D["🧠 Claude<br/>gancho + pie"]
    D --> E["✂️ ffmpeg<br/>monta la versión"]
    E --> F["🗄️ Supabase<br/>enlace público"]
    F --> G["🚀 Trial Reel<br/>publicado"]
    G --> H["📊 Visitas<br/>a las 24 h"]
    H -. aprende .-> D
```

| | Quién | Cuándo | Qué hace |
|:-:|---|---|---|
| 🛠️ | GitHub Actions · `preparar` | 1 vez al día | Monta una versión por cada hora de publicación y la deja en Supabase |
| 🚀 | GitHub Actions · `autopilot` | Cada hora | Si toca, publica la siguiente versión como Trial Reel y la borra de Supabase |
| 📊 | GitHub Actions · `autopilot` | Cada hora | Guarda visitas, alcance, compartidos y guardados de cada trial |
| ⏰ | cron-job.org | A su hora | Lanza las dos tareas puntuales (el horario de GitHub se retrasa o se salta) |
| 👀 | Tú, en el panel | Cuando quieras | Revisas, editas o publicas a mano. Enciendes o apagas el autopilot |

## 🗓️ Un día con el autopilot

Ejemplo con `"horas": [10, 14, 19]` en hora de Madrid:

| Hora | | Qué pasa |
|:-:|:-:|---|
| **08:00** | 🛠️ | `preparar` monta 3 versiones nuevas (Whisper + Claude + ffmpeg) |
| **10:01** | 🚀 | Sale el 1.er Trial Reel |
| **14:01** | 🚀 | Sale el 2.º |
| **19:01** | 🚀 | Sale el 3.º |
| **cada hora** | 📊 | Se miden los trials; a las 24 h queda su "foto" en **Resultados** |
| **cada 7 días** | 🏆 | Se recalculan tus ganadores con los reels nuevos |

## 🖥️ El panel de tu PC

Se abre con `bash mac/arrancar.sh` o `windows\arrancar.cmd` en **http://127.0.0.1:8787**.

| Pestaña | Qué ves | Qué puedes hacer |
|---|---|---|
| 🎞️ **Versiones** | La cola, con el vídeo, el gancho y el pie | Publicar ahora · Editar gancho y pie · Rehacer con Claude · Descartar |
| 🏆 **Ganadores** | Tus mejores reels con su retención y cuándo vuelven a estar disponibles | Añadir un ganador pegando el enlace de un reel |
| 📊 **Resultados** | Cada trial con visitas, alcance, retención, compartidos y guardados | Ver qué ganchos funcionan |
| 🔘 **Autopilot** | Interruptor arriba a la derecha | Encender o apagar la publicación automática |

## 🚀 Instalar en 9 pasos

**Lo más fácil:** abre Claude Code en la carpeta y dile:

> **instálame esto**

Claude sigue [INSTALAR.md](INSTALAR.md) y, con Playwright, te guía en Meta y cron-job.org. **Las contraseñas y claves las escribes siempre tú.**

| # | Paso | Quién | Tiempo |
|:-:|---|:-:|:-:|
| 1 | 🐙 Crear tu copia del repo (`gh repo create --template`) | 🤖 Claude | 1 min |
| 2 | 💻 Instalar (Python, ffmpeg, gh) | 🤖 Claude | 1-2 min (medido en Windows) |
| 3 | ⚙️ Tus ajustes: cuenta, idioma, horas (`config.json`) | 🙋 Tú dices · 🤖 Claude escribe | 2 min |
| 4 | 🔑 Claves: Meta, Claude y Supabase (`.env`) | 🙋 Tú pegas · 🤖 Claude guía | 30 min aprox. |
| 5 | ✅ Comprobar | 🤖 Claude | 10 s |
| 6 | 🔐 Subir las claves a GitHub | 🤖 Claude | 10 s |
| 7 | 🧪 Primera prueba, **sin publicar** | 🤖 Claude | 5-10 min |
| 8 | ⏰ cron-job.org | 🙋 Tú pegas · 🤖 Claude guía | 10 min aprox. |
| 9 | 🟢 Encender el autopilot | 🙋 Tú decides | 1 clic |

<sub>Los tiempos marcados "aprox." son estimados, no cronometrados.</sub>

| | 🍎 Mac | 🪟 Windows 10 / 11 |
|---|---|---|
| **Instalar** | `bash mac/instalar.sh` | `windows\instalar.cmd` |
| **Abrir el panel** | `bash mac/arrancar.sh` | `windows\arrancar.cmd` |
| **Actualizar** | `bash mac/actualizar.sh` | `windows\actualizar.cmd` |
| **Herramientas** | Homebrew: python@3.12, ffmpeg, gh | winget: Python 3.12, FFmpeg, GitHub CLI + Git for Windows |

## 🧰 Lo que necesitas

| | Para qué | Coste |
|---|---|:-:|
| 📸 **Instagram profesional** con la opción Trial Reels | La cuenta donde se publica | Gratis |
| 🧩 **App de Meta** + porfolio empresarial | El token de Instagram que no caduca ([GUIA-META.md](GUIA-META.md)) | Gratis |
| 🐙 **GitHub** | Tu copia del proyecto; GitHub Actions hace el trabajo | Gratis (repo público) |
| 🧠 **API de Claude** | Escribe gancho y pie de cada versión | De pago por uso · sin medir por versión |
| 🗄️ **Supabase** | Deja cada vídeo en un enlace público mientras Instagram lo recoge | Plan gratis |
| ⏰ **cron-job.org** | Lanza GitHub a su hora | Gratis |
| 🤖 **Claude Code** | Te instala todo y te guía | Tu plan de Claude |

> 🔒 Cada alumno usa **sus propias cuentas**. Tus claves viven en `.env` (en tu PC) y en los *Secrets* de tu repo: **nunca se suben al código**.

## ⚠️ Lo que no hace

| | Límite |
|:-:|---|
| ❌ | **No pasa los trials al feed**: se publican como `MANUAL`; los pasas tú desde Instagram si quieres |
| ❌ | **No garantiza visitas.** Que las versiones esquiven la detección de vídeos repetidos de Instagram es una **hipótesis**: se mide en Resultados |
| ❌ | **No crea vídeos nuevos**: versiona los tuyos que ya funcionaron. Si un reel lleva música con derechos, Instagram no da el vídeo: deja el original en `datos/originales/<id>.mp4` |
| ❌ | **Una sola cuenta** por copia del repo |
| 👀 | Revisa la cola los primeros días: Claude escribe los ganchos y puede exagerar |

<details>
<summary><b>📁 Estructura del proyecto</b></summary>

```
config.json   lo que cambias tú: cuenta, idioma, horas, zona, autopilot
motor/        la lógica: ganadores, textos (Claude), montaje (ffmpeg), publicar, medir, comprobar
panel/        el panel de tu PC (http://127.0.0.1:8787)
datos/        lo que guarda GitHub: publicados, métricas, cola (en tu repo)
.github/      las dos tareas de GitHub Actions: preparar y autopilot
mac/ windows/ instalar, abrir el panel y actualizar
```

[`CLAUDE.md`](CLAUDE.md) es el manual del proyecto para Claude.

</details>

<details>
<summary><b>💬 Qué decirle a Claude en el día a día</b></summary>

- *"abre el panel"*
- *"¿qué se publica hoy?"*
- *"añade este reel como ganador: https://www.instagram.com/reel/…"*
- *"comprueba que todo está bien"*
- *"apaga el autopilot"*

</details>

<details>
<summary><b>🧪 Versiones probadas</b></summary>

Python **3.12.10**, ffmpeg **8.1.1**, GitHub CLI **2.103.3** y API de Instagram (Graph) **v27.0**, en **Windows 11**, el 26-nov-2026: instalador (también desde cero, clonando el repo), panel y una pasada real (ganadores de una cuenta de 10.963 seguidores, 1 versión montada y procesada por Instagram **sin publicar**).

**No probado:** Mac (solo revisión de sintaxis de los scripts), publicar de verdad desde este repo y una instalación en un Windows sin Python, ffmpeg ni gh.

</details>

## 🔄 Actualizar

```bash
bash mac/actualizar.sh
```

En Windows: `windows\actualizar.cmd`.

---

<div align="center">

Hecho para los alumnos de **MaestrIA** · Licencia [MIT](LICENSE)

</div>
