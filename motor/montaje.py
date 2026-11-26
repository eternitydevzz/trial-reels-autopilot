"""Montaje de cada versión con ffmpeg: cambios suaves de imagen y ritmo + gancho en pantalla.

Instagram reconoce los vídeos repetidos por su imagen y su sonido. Por eso cada versión cambia varias cosas
a la vez (encuadre, ritmo, color y punto de inicio) dentro de márgenes suaves, sorteados en cada versión.
El gancho imita el texto "Classic" de Instagram: letra blanca en mayúsculas sobre cajas negras redondeadas,
arriba de la zona segura y solo los primeros segundos.
"""
import json
import random
import subprocess
import textwrap
import time
from dataclasses import dataclass
from pathlib import Path

import config

SEGUNDOS_GANCHO = 3.0
LETRAS_POR_LINEA = 22
LINEAS_GANCHO = 2
PESO_FUENTE = 700                 # Bold (el máximo de Instrument Sans)
ZONA_SEGURA_ARRIBA = 0.14         # las guías de reels piden dejar libre el 14 % de arriba (lo tapa la interfaz)
ZONA_SEGURA_LADO = 0.06           # y el 6 % de cada lado
ANCHO_MAX_GANCHO = 0.80           # la línea más larga ocupa como mucho el 80 % del ancho del vídeo
TAM_LETRA = 0.075                 # tamaño de letra = 7,5 % del ancho del vídeo (se reduce si no cabe)
ALTO_LINEA = 1.45                 # alto de cada caja, en veces el tamaño de letra
MARGEN_CAJA = 0.42                # margen del texto dentro de la caja, en veces el tamaño de letra
RADIO_CAJA = 0.32                 # radio de las esquinas, en veces el tamaño de letra

# Márgenes de los cambios suaves (se sortea un valor dentro de cada uno).
MARGEN_ZOOM = (1.04, 1.10)
MARGEN_DESPLAZAR_Y = (0.35, 0.45)
MARGEN_VELOCIDAD = (1.00, 1.05)
MARGEN_SATURACION = (1.00, 1.08)
MARGEN_CONTRASTE = (1.00, 1.04)
MARGEN_INICIO_S = (0.0, 0.5)


@dataclass(frozen=True)
class Cambios:
    zoom: float
    desplazar_y: float
    velocidad: float
    saturacion: float
    contraste: float
    inicio_s: float


def sortear_cambios(semilla: int) -> Cambios:
    azar = random.Random(semilla)

    def valor(margen: tuple[float, float]) -> float:
        return round(azar.uniform(*margen), 3)

    return Cambios(valor(MARGEN_ZOOM), valor(MARGEN_DESPLAZAR_Y), valor(MARGEN_VELOCIDAD),
                   valor(MARGEN_SATURACION), valor(MARGEN_CONTRASTE), valor(MARGEN_INICIO_S))


def medir(video: Path) -> tuple[int, int, str, float]:
    """Ancho, alto, fotogramas por segundo y duración de un vídeo."""
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(video)],
        capture_output=True, text=True, check=True)
    j = json.loads(salida.stdout)
    s = j["streams"][0]
    return int(s["width"]), int(s["height"]), s["r_frame_rate"], float(j["format"]["duration"])


def partir_gancho(gancho: str) -> list[str] | None:
    """Parte el gancho en líneas lo más parecidas posible en largo (queda mejor que llenar la primera)."""
    texto = gancho.strip()
    ancho_minimo = max(1, -(-len(texto) // LINEAS_GANCHO))
    for ancho in range(ancho_minimo, LETRAS_POR_LINEA + 1):
        lineas = textwrap.wrap(texto, ancho)
        if 0 < len(lineas) <= LINEAS_GANCHO:
            return lineas
    return None


def fuente_gancho(tam: int):
    from PIL import ImageFont
    fuente = ImageFont.truetype(str(config.FUENTE), tam)
    ejes = fuente.get_variation_axes()   # fuente variable: ancho normal y grosor Bold
    fuente.set_variation_by_axes([PESO_FUENTE if "eight" in str(e["name"]) else e["maximum"] if "idth" in str(e["name"])
                                  else e["default"] for e in ejes])
    return fuente


def dibujar_gancho(lineas: list[str], ancho_video: int, destino: Path) -> None:
    """PNG transparente con el gancho: cajas negras redondeadas unidas, texto blanco a la izquierda."""
    from PIL import Image, ImageDraw
    textos = [t.upper() for t in lineas]
    tam = int(ancho_video * TAM_LETRA)
    fuente = fuente_gancho(tam)
    while max(fuente.getlength(t) for t in textos) > ancho_video * ANCHO_MAX_GANCHO and tam > 12:
        tam -= 2
        fuente = fuente_gancho(tam)
    alto, margen, radio = int(tam * ALTO_LINEA), int(tam * MARGEN_CAJA), int(tam * RADIO_CAJA)
    anchos = [int(fuente.getlength(t)) + 2 * margen for t in textos]
    imagen = Image.new("RGBA", (max(anchos) + 2, alto * len(textos) + 2), (0, 0, 0, 0))
    lapiz = ImageDraw.Draw(imagen)
    for i, ancho in enumerate(anchos):
        lapiz.rounded_rectangle((0, i * alto, ancho, (i + 1) * alto), radio, fill="black")
        if i:   # se une con la caja de arriba, sin muescas en la junta (como en Instagram)
            lapiz.rectangle((0, i * alto - radio, min(ancho, anchos[i - 1]), i * alto + radio), fill="black")
    for i, texto in enumerate(textos):
        lapiz.text((margen, i * alto + alto / 2), texto, font=fuente, fill="white", anchor="lm")
    imagen.save(destino)


def montar(original: Path, destino: Path, cambios: Cambios, lineas_gancho: list[str], png_gancho: Path) -> float:
    """Monta la versión y devuelve cuántos segundos tardó ffmpeg."""
    ancho, alto, _, _ = medir(original)
    dibujar_gancho(lineas_gancho, ancho, png_gancho)
    x, y = int(ancho * ZONA_SEGURA_LADO), int(alto * ZONA_SEGURA_ARRIBA) + 8
    filtro = (f"[0:v]scale=iw*{cambios.zoom}:ih*{cambios.zoom},"
              f"crop={ancho}:{alto}:(iw-{ancho})/2:(ih-{alto})*{cambios.desplazar_y},"
              f"eq=saturation={cambios.saturacion}:contrast={cambios.contraste},"
              f"setpts=PTS/{cambios.velocidad}[base];"
              f"[base][1:v]overlay={x}:{y}:enable='between(t,0,{SEGUNDOS_GANCHO})',format=yuv420p[v]")
    orden = ["ffmpeg", "-y", "-v", "error", "-ss", str(cambios.inicio_s), "-i", str(original), "-i", str(png_gancho),
             "-filter_complex", filtro, "-map", "[v]", "-map", "0:a:0?", "-af", f"atempo={cambios.velocidad}",
             "-map_metadata", "-1", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-profile:v", "high", "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
             "-movflags", "+faststart", "-use_editlist", "0", str(destino)]
    inicio = time.time()
    subprocess.run(orden, check=True)
    return time.time() - inicio
