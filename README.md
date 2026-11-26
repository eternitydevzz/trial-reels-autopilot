<div align="center">

# Trial Reels Autopilot

**Detecta tus reels ganadores, crea versiones nuevas con IA y las publica solas como Trial Reels de Instagram, cada día.**

![Mac](https://img.shields.io/badge/Mac-listo-000000?logo=apple&logoColor=white)
![Windows](https://img.shields.io/badge/Windows%2010%20%2F%2011-listo-0078D4)
![Claude](https://img.shields.io/badge/Claude-Code-D97757?logo=anthropic&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub-Actions-2088FF?logo=githubactions&logoColor=white)

El trabajo lo hace **GitHub Actions** (gratis en repos públicos): tu ordenador puede estar apagado.
En tu PC tienes un **panel** para ver la cola, editar ganchos y ver resultados.

<table>
  <tr>
    <th>📥 Tu reel ganador</th>
    <th>✨ La versión que publica</th>
  </tr>
  <tr>
    <td><img src="docs/img/antes.jpg" alt="Fotograma del reel original, sin texto encima" width="100%"></td>
    <td><img src="docs/img/despues.jpg" alt="El mismo reel con otro encuadre y el gancho ANALIZA LA BOLSA COMO WALL STREET en cajas negras" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>Reel de 121.627 visitas</sub></td>
    <td align="center"><sub>Otro encuadre, ritmo y color + gancho nuevo + pie reescrito por Claude</sub></td>
  </tr>
</table>

</div>

---

## Qué hace

- **Encuentra tus ganadores**: el 20 % de tus reels con más visitas de los últimos 180 días, más los que añadas a mano.
- **Crea versiones distintas de verdad**: cambia encuadre, ritmo, color y punto de inicio, pone un gancho en pantalla (estilo "Classic" de Instagram) y Claude reescribe el pie. Si tu pie lleva *"Comenta PALABRA"*, la palabra se mantiene.
- **Publica sola como Trial Reel** a tus horas, sin repetir el mismo vídeo en 4 días.
- **Mide cada trial a las 24 h** y Claude aprende de qué ganchos funcionan mejor en tu cuenta.
- **Panel en tu PC**: cola, publicar ahora, editar gancho y pie, rehacer, descartar, añadir ganadores y resultados.

## Cómo funciona

| Paso | Quién | Qué pasa |
|---|---|---|
| Cada día | GitHub Actions (`preparar`) | Recalcula ganadores cada 7 días, transcribe con Whisper, Claude escribe gancho y pie, ffmpeg monta la versión y la sube a Supabase |
| A cada hora tuya | GitHub Actions (`autopilot`), lanzado por cron-job.org | Publica la siguiente versión como Trial Reel con la API oficial de Instagram y la borra de Supabase |
| Cada hora | GitHub Actions | Guarda las visitas, alcance, compartidos y guardados de cada trial (foto de 24 h) en `datos/` |
| Cuando quieras | Tú, en el panel | Revisas, editas o publicas a mano. Enciendes o apagas el autopilot |

## Úsalo desde Claude

Abre Claude Code en la carpeta del proyecto y di:

> instálame esto

Claude sigue [INSTALAR.md](INSTALAR.md) y, con Playwright, te guía en Meta y cron-job.org. **Las contraseñas y claves las escribes siempre tú.**

Después, para el día a día: *"abre el panel"*, *"¿qué se publica hoy?"*, *"añade este reel como ganador"*.

## Mac y Windows

| | 🍎 Mac | 🪟 Windows 10 / 11 |
|---|---|---|
| **Guía de instalación** | [`INSTALAR.md`](INSTALAR.md) | [`INSTALAR.md`](INSTALAR.md) |
| **Instalar** | `bash mac/instalar.sh` | `windows\instalar.cmd` |
| **Abrir el panel** | `bash mac/arrancar.sh` | `windows\arrancar.cmd` |
| **Actualizar** | `bash mac/actualizar.sh` | `windows\actualizar.cmd` |
| **Herramientas** | Homebrew: python@3.12, ffmpeg, gh | winget: Python 3.12, FFmpeg, GitHub CLI + Git for Windows |

## Lo que necesitas

| | |
|---|---|
| 📸 **Instagram profesional** con la opción Trial Reels | La cuenta donde se publica |
| 🧩 **App de Meta** (gratis, en modo desarrollo) + porfolio empresarial | Da el token de Instagram que no caduca. Paso a paso en [GUIA-META.md](GUIA-META.md) |
| 🐙 **GitHub** (gratis) | Tu copia del proyecto; GitHub Actions hace el trabajo |
| 🔑 **API de Claude** (de pago por uso) | Escribe gancho y pie de cada versión. No hemos medido el coste por versión |
| 🗄️ **Supabase** (plan gratis) | Deja cada vídeo en una dirección pública mientras Instagram lo recoge |
| ⏰ **cron-job.org** (gratis) | Lanza GitHub a su hora (el horario propio de GitHub se retrasa o se salta) |
| 🤖 **Claude Code** | Te instala todo y te guía |

Cada alumno usa **sus propias cuentas**. Tus claves viven en `.env` (en tu PC) y en los *Secrets* de tu repo: **nunca se suben al código**.

## Estructura

```
config.json   lo que cambias tú: cuenta, idioma, horas, zona, autopilot
motor/        la lógica: ganadores, textos (Claude), montaje (ffmpeg), publicar, medir, comprobar
panel/        el panel de tu PC (http://127.0.0.1:8787)
datos/        lo que guarda GitHub: publicados, métricas, cola (en tu repo)
.github/      las dos tareas de GitHub Actions: preparar y autopilot
mac/ windows/ instalar, abrir el panel y actualizar
```

[`CLAUDE.md`](CLAUDE.md) es el manual del proyecto para Claude.

## Lo que no hace

- **No pasa los trials al feed**: con la API se publican como `MANUAL`; los pasas tú desde Instagram si quieres.
- **No garantiza visitas.** Que las versiones esquiven la detección de vídeos repetidos de Instagram es una **hipótesis**: se mide en Resultados.
- **No crea vídeos nuevos**: solo versiona los tuyos que ya funcionaron. Si un reel lleva música con derechos, Instagram no da el vídeo y hay que dejar el original en `datos/originales/<id>.mp4`.
- **No es para muchas cuentas**: una cuenta por copia del repo.
- Revisa la cola en el panel los primeros días: Claude escribe los ganchos y puede exagerar.

## Actualizar

```bash
bash mac/actualizar.sh
```

En Windows: `windows\actualizar.cmd`.

## Versiones probadas

Python **3.12.10**, ffmpeg **8.1.1**, GitHub CLI **2.103.3** y API de Instagram (Graph) **v27.0**, en **Windows 11**, el 26-nov-2026: instalador, panel y una pasada real (ganadores de una cuenta de 10.963 seguidores, 1 versión montada y procesada por Instagram **sin publicar**).
**No probado:** Mac (solo revisión de sintaxis de los scripts), publicar de verdad desde este repo y una instalación en un Windows limpio.

## Licencia

MIT, ver [LICENSE](LICENSE).
