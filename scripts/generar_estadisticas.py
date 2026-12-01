"""Genera assets/estadisticas.svg: la tabla de estadísticas de GitHub.

GitHub no permite dar estilo a las tablas del README, así que la tabla
(marco, cabeceras y las dos tarjetas) se dibuja como una sola imagen SVG.
Las tarjetas se descargan y se incrustan dentro del SVG, por eso el
GitHub Action .github/workflows/estadisticas.yml lo regenera cada día.

Uso (solo librería estándar):
    python scripts/generar_estadisticas.py
"""

import base64
import os
import re
import urllib.request

USUARIO = "danisatorre"
TEMA = "dracula"
BASE = "https://github-profile-summary-cards.vercel.app/api/cards"

# (cabecera, color de la cabecera, tarjeta)
COLUMNAS = [
    ("Mis Estadísticas de GitHub", "#0052CC", "stats"),
    ("Mis lenguajes más usados", "#0747A6", "repos-per-language"),
]

COLOR_BORDE = "#0052CC"
COLOR_FONDO = "#F0F8FF"  # aliceblue
BORDE = 2
RADIO = 10
PADDING = 10
ALTO_CABECERA = 40
FUENTES = '-apple-system, BlinkMacSystemFont, &quot;Segoe UI&quot;, &quot;Noto Sans&quot;, Helvetica, Arial, sans-serif'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, "assets", "estadisticas.svg")


def descargar_tarjeta(tarjeta):
    url = f"{BASE}/{tarjeta}?username={USUARIO}&theme={TEMA}"
    peticion = urllib.request.Request(url, headers={"User-Agent": "readme-stats-builder"})
    with urllib.request.urlopen(peticion, timeout=60) as respuesta:
        contenido = respuesta.read()
    if b"<svg" not in contenido[:200]:
        raise RuntimeError(f"La respuesta de {url} no es un SVG")
    cabecera = contenido[:300].decode("utf-8", "replace")
    ancho = int(float(re.search(r'width="([\d.]+)"', cabecera).group(1)))
    alto = int(float(re.search(r'height="([\d.]+)"', cabecera).group(1)))
    return base64.b64encode(contenido).decode("ascii"), ancho, alto


def main():
    tarjetas = [descargar_tarjeta(tarjeta) for _, _, tarjeta in COLUMNAS]

    ancho_celda = max(t[1] for t in tarjetas) + PADDING * 2
    alto_cuerpo = max(t[2] for t in tarjetas) + PADDING * 2
    ancho_interior = ancho_celda * len(COLUMNAS)
    alto_interior = ALTO_CABECERA + alto_cuerpo
    ancho = ancho_interior + BORDE * 2
    alto = alto_interior + BORDE * 2

    partes = []
    for i, ((titulo, color, _), (datos, ancho_t, alto_t)) in enumerate(zip(COLUMNAS, tarjetas)):
        x = BORDE + i * ancho_celda
        partes.append(
            f'    <rect x="{x}" y="{BORDE}" width="{ancho_celda}" height="{ALTO_CABECERA}" fill="{color}"/>\n'
            f'    <text x="{x + ancho_celda / 2}" y="{BORDE + ALTO_CABECERA / 2}" text-anchor="middle" dominant-baseline="central" '
            f'font-family="{FUENTES}" font-size="16" font-weight="bold" fill="#FFFFFF">{titulo}</text>\n'
            f'    <image x="{x + (ancho_celda - ancho_t) / 2}" y="{BORDE + ALTO_CABECERA + PADDING}" width="{ancho_t}" height="{alto_t}" '
            f'href="data:image/svg+xml;base64,{datos}"/>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}" role="img" aria-label="Estadísticas de GitHub de {USUARIO}">
  <title>Estadísticas de GitHub de {USUARIO}</title>
  <defs>
    <clipPath id="interior">
      <rect x="{BORDE}" y="{BORDE}" width="{ancho_interior}" height="{alto_interior}" rx="{RADIO - BORDE}" ry="{RADIO - BORDE}"/>
    </clipPath>
  </defs>
  <rect x="{BORDE / 2}" y="{BORDE / 2}" width="{ancho - BORDE}" height="{alto - BORDE}" rx="{RADIO}" ry="{RADIO}" fill="{COLOR_FONDO}" stroke="{COLOR_BORDE}" stroke-width="{BORDE}"/>
  <g clip-path="url(#interior)">
{chr(10).join(partes)}
  </g>
</svg>
"""
    os.makedirs(os.path.dirname(DESTINO), exist_ok=True)
    with open(DESTINO, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"Generado {os.path.relpath(DESTINO, RAIZ)} ({ancho}x{alto})")


if __name__ == "__main__":
    main()
