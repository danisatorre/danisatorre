"""Genera los títulos del README como imágenes SVG en assets/titulos/.

GitHub elimina los atributos `style` del README, así que los títulos se
dibujan como SVG para que se vean igual en GitHub y en la vista previa.

Uso (requiere Pillow y las fuentes Segoe UI de Windows para medir el texto):
    python scripts/generar_titulos.py
"""

import os
import unicodedata

from PIL import ImageFont

# Texto del título -> nombre del archivo SVG
TITULOS = {
    "Perfil Profesional": "perfil-profesional",
    "Habilidades Técnicas": "habilidades-tecnicas",
    "🖥️ Proyectos Destacados": "proyectos-destacados",
    "🎓 Formación Académica": "formacion-academica",
    "🌐 Idiomas": "idiomas",
    "📈 Estadísticas de GitHub": "estadisticas-github",
}

# Mismo estilo que tenían los <h3>
TAMANO_FUENTE = 25
COLOR_TEXTO = "#0000FF"  # blue
COLOR_FONDO = "#F0F8FF"  # aliceblue
RADIO = 10
PADDING = 5
ALTO_LINEA = round(TAMANO_FUENTE * 1.25)
FUENTES = '-apple-system, BlinkMacSystemFont, &quot;Segoe UI&quot;, &quot;Noto Sans&quot;, Helvetica, Arial, sans-serif, &quot;Apple Color Emoji&quot;, &quot;Segoe UI Emoji&quot;'

DIR_FUENTES = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
FUENTE_TEXTO = ImageFont.truetype(os.path.join(DIR_FUENTES, "segoeuib.ttf"), TAMANO_FUENTE)
FUENTE_EMOJI = ImageFont.truetype(os.path.join(DIR_FUENTES, "seguiemj.ttf"), TAMANO_FUENTE)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, "assets", "titulos")


def es_emoji(caracter):
    return unicodedata.category(caracter) == "So" or ord(caracter) > 0xFFFF


def medir(texto):
    """Ancho en píxeles del texto, usando la fuente de emojis para los emojis."""
    ancho = 0.0
    for caracter in texto:
        if caracter == "\ufe0f":  # selector de variación: no ocupa espacio
            continue
        fuente = FUENTE_EMOJI if es_emoji(caracter) else FUENTE_TEXTO
        ancho += fuente.getlength(caracter)
    return round(ancho)


def svg_titulo(texto):
    ancho_texto = medir(texto)
    ancho = ancho_texto + PADDING * 2
    alto = ALTO_LINEA + PADDING * 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}" role="img" aria-label="{texto}">
  <title>{texto}</title>
  <rect width="{ancho}" height="{alto}" rx="{RADIO}" ry="{RADIO}" fill="{COLOR_FONDO}"/>
  <text x="{PADDING}" y="{alto / 2}" dominant-baseline="central" textLength="{ancho_texto}" lengthAdjust="spacingAndGlyphs" font-family="{FUENTES}" font-size="{TAMANO_FUENTE}" font-weight="bold" fill="{COLOR_TEXTO}">{texto}</text>
</svg>
"""


def main():
    os.makedirs(DESTINO, exist_ok=True)
    for texto, nombre in TITULOS.items():
        ruta = os.path.join(DESTINO, f"{nombre}.svg")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(svg_titulo(texto))
        print(f"Generado {os.path.relpath(ruta, RAIZ)}")


if __name__ == "__main__":
    main()
