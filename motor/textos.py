"""Textos de cada versión: transcripción con Whisper y gancho + pie reescritos por Claude.

- El gancho es la frase que se ve en pantalla los primeros segundos.
- El pie es el texto de la publicación, reescrito con otras palabras.
- Si el pie original lleva "Comenta PALABRA" (o "Escribe PALABRA"), el nuevo tiene que llevar la misma palabra:
  así tu automatización de mensajes sigue funcionando. Si no lleva ninguna, no se exige nada.
- Claude aprende de tu cuenta: recibe los ganchos que más y menos visitas sacaron y cómo empiezan tus vídeos más virales.
"""
import json
import re
import subprocess
from pathlib import Path

import config
import montaje
import registro

INTENTOS_CLAUDE = 3
MODELO_WHISPER = "small"
TRANSCRIPCIONES = config.DATOS / "transcripciones"     # Whisper solo se ejecuta una vez por vídeo
MAX_LETRAS_GANCHO = montaje.LETRAS_POR_LINEA * montaje.LINEAS_GANCHO - 8

MIN_TRIALS_EJEMPLOS = 5           # con menos trials medidos a 24 h no se pasan ejemplos de ganchos
MEJORES_EJEMPLOS = 6
PEORES_EJEMPLOS = 4
ARRANQUES_VIRALES = 6
LETRAS_ARRANQUE = 150


def transcribir(media_id: str, video: Path) -> str:
    guardada = TRANSCRIPCIONES / f"{media_id}.txt"
    if guardada.exists():
        return guardada.read_text(encoding="utf-8")
    import numpy as np
    from faster_whisper import WhisperModel
    # El audio lo saca ffmpeg (16 kHz, mono): así no dependemos del paquete av, que choca de versión.
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "f32le", "-ac", "1",
                            "-ar", "16000", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(crudo, dtype=np.float32)
    modelo = WhisperModel(MODELO_WHISPER, device="cpu", compute_type="int8")
    segmentos, _ = modelo.transcribe(audio, language=config.CONFIG["idioma_audio"])
    texto = " ".join(s.text.strip() for s in segmentos)
    TRANSCRIPCIONES.mkdir(parents=True, exist_ok=True)
    guardada.write_text(texto, encoding="utf-8")
    return texto


def palabra_clave(pie: str) -> str | None:
    """La palabra de "Comenta PALABRA" / "Escribe PALABRA" del pie, o None si no hay."""
    encontrada = re.search(r"(?i:escribe|comenta)\s+(?i:la\s+palabra\s+)?[*\"“«]*([A-ZÁÉÍÓÚÑ0-9]{2,})\b", pie)
    return encontrada.group(1) if encontrada else None


def instrucciones() -> str:
    c = config.CONFIG
    prohibidas = (f"\n  Nunca uses en el gancho estas palabras (ni sus variantes): {', '.join(c['gancho_sin'])}."
                  if c.get("gancho_sin") else "")
    return f"""Escribes para el Instagram {c['cuenta']}: {c['tema']}, {c['idioma']}.
Te paso la transcripción de un reel, su pie original, su palabra clave (si tiene) y los ganchos que ya se usaron.

Devuelve dos textos:
- gancho: frase que se verá en pantalla durante los primeros {montaje.SEGUNDOS_GANCHO:.0f} segundos, encima del vídeo.
  Como mucho {MAX_LETRAS_GANCHO} caracteres, contando espacios. Sin emojis, sin comillas y sin hashtags.
  Tiene que dar curiosidad y ser fiel a lo que dice el vídeo: no prometas nada que el vídeo no cuente.
  Que sea distinto de los ganchos ya usados.{prohibidas}
- pie: el pie original reescrito con otras palabras, en 1 o 2 frases y de 3 a 5 hashtags relacionados.
  Si hay PALABRA CLAVE, mantén la llamada a la acción con esa palabra EXACTA y en mayúsculas, con el mismo verbo
  que el original (por ejemplo "comenta GUIA"). Puedes cambiar los emojis. Como mucho 300 caracteres.

Si te paso EJEMPLOS de esta cuenta (ganchos con sus visitas a las 24 h y cómo empiezan sus vídeos más virales), aprende
de ellos: imita la estructura y el tono de lo que más visitas sacó y evita el estilo de lo que menos. No los copies
palabra por palabra."""


def ejemplos_de_ganchos() -> str:
    """Los ganchos de esta cuenta que más y menos visitas sacaron a las 24 h."""
    por_archivo = {f["archivo"]: f for f in registro.todas_las_fichas()}
    medidos = sorted(((p["metricas_24h"].get("views", 0), " ".join(por_archivo[p["archivo"]]["gancho"]))
                      for p in registro.leer_registro() if "metricas_24h" in p and p["archivo"] in por_archivo),
                     reverse=True)
    if len(medidos) < MIN_TRIALS_EJEMPLOS:
        return ""
    mejores = medidos[:MEJORES_EJEMPLOS]
    peores = [m for m in medidos[-PEORES_EJEMPLOS:] if m not in mejores]
    linea = lambda m: f"- {m[1]} ({m[0]:,} visitas)"   # noqa: E731
    return ("GANCHOS QUE MÁS VISITAS SACARON (24 h):\n" + "\n".join(map(linea, mejores)) +
            "\n\nGANCHOS QUE MENOS SACARON:\n" + "\n".join(map(linea, peores)))


def arranques_virales() -> str:
    """Cómo empiezan a hablar los vídeos de la cuenta con más visitas (su gancho original)."""
    archivo = config.DATOS / "ganadores.json"
    if not archivo.exists():
        return ""
    vistos, lineas = set(), []
    for v in sorted(json.loads(archivo.read_text(encoding="utf-8"))["videos"], key=lambda v: -v["mejores_visitas"]):
        texto = TRANSCRIPCIONES / f"{v['mejor_id']}.txt"
        if not texto.exists():
            continue
        frase = re.split(r"(?<=[.!?])\s", texto.read_text(encoding="utf-8").strip(), maxsplit=1)[0][:LETRAS_ARRANQUE]
        if frase[:40].lower() in vistos:   # el mismo vídeo subido varias veces
            continue
        vistos.add(frase[:40].lower())
        lineas.append(f"- {frase} ({v['mejores_visitas']:,} visitas)")
        if len(lineas) == ARRANQUES_VIRALES:
            break
    if not lineas:
        return ""
    return "ASÍ EMPIEZAN A HABLAR LOS VÍDEOS MÁS VIRALES DE LA CUENTA (transcripción automática):\n" + "\n".join(lineas)


ESQUEMA_TEXTOS = {
    "type": "object",
    "properties": {"gancho": {"type": "string"}, "pie": {"type": "string"}},
    "required": ["gancho", "pie"],
    "additionalProperties": False,
}


def lleva_palabra(pie: str, palabra: str | None) -> bool:
    return palabra is None or re.search(rf"\b{re.escape(palabra)}\b", pie) is not None


def pedir_textos(transcripcion: str, pie: str, palabra: str | None, ganchos_usados: list[str]) -> tuple[list[str], str]:
    import anthropic
    cliente = anthropic.Anthropic(api_key=config.clave("ANTHROPIC_API_KEY"))
    ejemplos = "\n\n".join(e for e in (ejemplos_de_ganchos(), arranques_virales()) if e)
    peticion = (f"TRANSCRIPCIÓN:\n{transcripcion}\n\nPIE ORIGINAL:\n{pie}\n\n"
                f"PALABRA CLAVE: {palabra or 'ninguna'}\n\nGANCHOS YA USADOS: {ganchos_usados or 'ninguno'}"
                + (f"\n\nEJEMPLOS DE ESTA CUENTA:\n{ejemplos}" if ejemplos else ""))
    prohibidas_cfg = [p.lower() for p in config.CONFIG.get("gancho_sin") or []]
    for intento in range(1, INTENTOS_CLAUDE + 1):
        try:
            respuesta = cliente.beta.messages.create(
                model=config.CONFIG["modelo_claude"], max_tokens=16000, system=instrucciones(),
                messages=[{"role": "user", "content": peticion}],
                output_config={"effort": "medium", "format": {"type": "json_schema", "schema": ESQUEMA_TEXTOS}},
                betas=["server-side-fallback-2026-07-01"], fallbacks="default")
        except anthropic.APIConnectionError:
            raise SystemExit("ERROR: no hay conexión con la API de Claude") from None
        except anthropic.APIStatusError as e:
            raise SystemExit(f"ERROR de la API de Claude ({e.status_code}): {e.message}") from None
        if respuesta.stop_reason == "refusal":
            raise SystemExit("Claude rechazó la petición (refusal); no se monta esta versión")
        datos = json.loads(next(b.text for b in respuesta.content if b.type == "text"))
        lineas = montaje.partir_gancho(datos["gancho"])
        palabra_ok = lleva_palabra(datos["pie"], palabra)
        prohibidas = [p for p in prohibidas_cfg if p in datos["gancho"].lower()]
        if lineas and palabra_ok and not prohibidas:
            return lineas, datos["pie"].strip()
        motivo = [] if lineas else [f"gancho de {len(datos['gancho'])} letras no cabe: {datos['gancho']!r}"]
        motivo += [] if palabra_ok else [f"el pie no lleva {palabra}: {datos['pie']!r}"]
        motivo += [f"el gancho lleva {', '.join(prohibidas)}: {datos['gancho']!r}"] if prohibidas else []
        print(f"  intento {intento} rechazado ({'; '.join(motivo)}); repito")
    raise SystemExit(f"Claude no devolvió textos válidos en {INTENTOS_CLAUDE} intentos")
