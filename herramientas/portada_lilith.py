#!/usr/bin/env python3
"""Portada tipográfica de *La primera. Memorias de Lilith* para Amazon KDP (1600 x 2560).

Uso: python3 herramientas/portada_lilith.py SALIDA.html
herramientas/portada_lilith.sh la convierte en lilith/portada/portada-kindle.jpg.
Sin ilustración: noche de desierto, estrellas y, detrás del título, la espiral de los
cuencos de conjuro de Nipur, que escribían su nombre para que se perdiera dando vueltas.
Acento plata azulada, el de Lilith en las fichas de personajes.
"""
import math
import random
import sys
from pathlib import Path

W, H = 1600, 2560
FUENTES = (Path(__file__).parent / "fuentes").resolve().as_uri()
ACENTO = "#b8c6dc"
HUESO = "#e8e2d4"
TINTA = "#06070b"


def estrellas(r, n, w, h, y_max):
    out = []
    for _ in range(n):
        x, y = r.uniform(0, w), r.uniform(0, y_max) ** 1.15 / y_max ** .15
        rad = r.choice((.8, 1, 1.2, 1.6, 2.2))
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad}" fill="#dfe6f2" opacity="{r.uniform(.25, .9):.2f}"/>')
    return "".join(out)


def espiral(cx, cy, r0, r1, vueltas, col, w, op):
    """Espiral hacia dentro, como las inscripciones de los cuencos."""
    pts = []
    n = 900
    for i in range(n + 1):
        t = i / n
        a = t * vueltas * 2 * math.pi
        rad = r1 - (r1 - r0) * t
        pts.append(f"{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}")
    return (f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="{w}" '
            f'stroke-dasharray="2 9" stroke-linecap="round" opacity="{op}"/>')


def svg_arte(extra="", w=W, h=H):
    """Fondo de la portada, sin textos, como SVG de w x h."""
    r = random.Random(1972)
    cx, cy = w / 2, h * .53
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" {extra}>
<defs>
 <radialGradient id="cielo" cx="50%" cy="38%" r="75%">
  <stop offset="0" stop-color="#151a26"/><stop offset=".55" stop-color="#0b0d14"/><stop offset="1" stop-color="{TINTA}"/>
 </radialGradient>
 <radialGradient id="halo" cx="50%" cy="50%" r="50%">
  <stop offset="0" stop-color="{ACENTO}" stop-opacity=".22"/><stop offset="1" stop-color="{ACENTO}" stop-opacity="0"/>
 </radialGradient>
 <linearGradient id="arena" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#0d0f15" stop-opacity="0"/><stop offset=".4" stop-color="#0a0b10"/><stop offset="1" stop-color="#050609"/>
 </linearGradient>
 <filter id="brillo"><feGaussianBlur stdDeviation="3"/></filter>
 <filter id="grano"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>
  <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .5 0"/></filter>
</defs>
<rect width="{w}" height="{h}" fill="url(#cielo)"/>
{estrellas(r, 520, w, h, h * .8)}
<circle cx="{cx}" cy="{cy}" r="{w * .48}" fill="url(#halo)"/>
{espiral(cx, cy, w * .03, w * .40, 9, ACENTO, 3, .55)}
<circle cx="{cx}" cy="{cy}" r="{w * .42}" fill="none" stroke="{ACENTO}" stroke-width="2.5" opacity=".7"/>
<circle cx="{cx}" cy="{cy}" r="{w * .42}" fill="none" stroke="{ACENTO}" stroke-width="10" opacity=".25" filter="url(#brillo)"/>
<circle cx="{cx}" cy="{cy}" r="{w * .44}" fill="none" stroke="{ACENTO}" stroke-width="1" opacity=".35"/>
<path d="M0,{h * .86} C{w * .3},{h * .83} {w * .7},{h * .88} {w},{h * .845} L{w},{h} L0,{h} Z" fill="url(#arena)"/>
<rect width="{w}" height="{h}" filter="url(#grano)" opacity=".08"/>
</svg>"""


def html():
    svg = svg_arte(f'width="{W}" height="{H}"')
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Cinzel; font-weight: 400; src: url({FUENTES}/Cinzel-normal-400.ttf); }}
@font-face {{ font-family: Cinzel; font-weight: 600; src: url({FUENTES}/Cinzel-normal-600.ttf); }}
@font-face {{ font-family: Garamond; font-style: italic; src: url({FUENTES}/EBGaramond-italic-400.ttf); }}
html, body {{ margin: 0; background: {TINTA}; }}
.p {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; }}
.p svg {{ position: absolute; inset: 0; }}
.t {{ position: absolute; left: 0; right: 0; text-align: center; color: {HUESO}; }}
.saga {{ top: 190px; font: 400 46px Cinzel; letter-spacing: 18px; color: {ACENTO}; }}
.titulo {{ top: 1080px; font: 600 230px/1 Cinzel; letter-spacing: 10px;
  text-shadow: 0 0 50px rgba(0,0,0,.95), 0 0 6px #000; }}
.titulo small {{ display: block; font-size: 110px; letter-spacing: 30px; margin-bottom: 26px; color: #d6d9e0; }}
.linea {{ top: 1470px; left: 600px; right: 600px; height: 2px; background: {ACENTO}; box-shadow: 0 0 12px {ACENTO}; }}
.sub {{ top: 1505px; font: italic 92px Garamond; color: #dfe3ea; text-shadow: 0 0 24px #000; }}
.cita {{ top: 2120px; font: italic 58px Garamond; color: #c9ced8; }}
.autor {{ top: 2340px; font: 400 76px Cinzel; letter-spacing: 16px; text-shadow: 0 0 30px #000; }}
</style></head><body><div class="p">{svg}
<div class="t saga">SAGA DEL LIBRO DE NOD</div>
<div class="t titulo"><small>LA</small>PRIMERA</div>
<div class="t linea"></div>
<div class="t sub">Memorias de Lilith</div>
<div class="t cita">«No me tumbé debajo de nadie.»</div>
<div class="t autor">CESAR VELANDIA</div>
</div></body></html>"""


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(html(), encoding="utf-8")
