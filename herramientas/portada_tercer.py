#!/usr/bin/env python3
"""Portada del libro electrónico de *El tercer hijo* para Amazon KDP (1600 x 2560).

Uso: python3 herramientas/portada_tercer.py SALIDA.html
herramientas/portada_tercer.sh la convierte en el-tercer-hijo/portada/portada-kindle.jpg.
Mismo esquema que las portadas de los otros dos libros: arriba el título; en medio, Set de pie
en el trigo, junto al altar de Abel, bajo el cielo de la tarde roja; debajo, en corte, la tierra
de diez mil años, y el canto que baja por ella, capa a capa, hasta la cuna de Sighişoara.
Acento del trigo y del cobre.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ilustrar as il  # noqa: E402

W, H = 1600, 2560
il.W, il.H, il.M = W, H, 0
import ilustrar_sangre as ils  # noqa: E402
import ilustrar_tercer as it  # noqa: E402

FUENTES = (Path(__file__).parent / "fuentes").resolve().as_uri()
ACENTO = it.CANTO


def canto(r, x0, y0, x1, y1, w=2.2, bend=200, op=.85):
    c1x = x0 + r.uniform(-bend, bend)
    c2x = x1 + r.uniform(-bend, bend)
    d = f"M{x0:.0f},{y0:.0f} C{c1x:.0f},{y0+(y1-y0)*.35:.0f} {c2x:.0f},{y0+(y1-y0)*.65:.0f} {x1:.0f},{y1:.0f}"
    return f'<path d="{d}" fill="none" stroke="{ACENTO}" stroke-width="{w:.1f}" opacity="{op:.2f}" filter="url(#glow)"/>'


def arte(r):
    b = il.sky([(0, "#07080b"), (.22, "#120f10"), (.38, "#3a2418"), (.47, "#8a4a26"), (.52, "#c07a3a"), (.55, "#2a1a12"), (1, il.INK)])
    b += il.stars(r, 110, 820, 0)
    base = 1330
    b += il.glow(1150, base - 120, 330, "gGold", .6)
    b += il.ridge(r, base - 110, 40, 150, "#3a2418", il.SEPIA, 1.3, None, -60, W + 60)
    b += il.ridge(r, base - 40, 25, 110, il.NIGHT, il.SEPIA, 1.3, "h3", -60, W + 60)
    # el trigo y el altar
    b += il.path(f"M-60,{base} C400,{base-20} 1100,{base+14} {W+60},{base-6} L{W+60},{base+70} L-60,{base+70} Z", "#241a12")
    b += il.glow(800, base - 60, 420, "gWheat", .55)
    b += it.wheat_field(r, -20, W + 20, base - 70, base + 40, 330, 50, 120)
    b += il.altar(560, base + 20, 200, 90)
    # tierra en capas: diez mil años
    for k, y0 in enumerate((base + 70, 1590, 1800, 1990)):
        b += il.ridge(r, y0, 12, 100, [il.ASH, "#2a2420", il.DUSK, "#1a1512"][k], il.SEPIA, 1.4,
                      ["h1", "h3", "h1", "h3"][k], -60, W + 60)
    b += il.rect(0, 2160, W, H - 2160, "#0e0c0b")
    for _ in range(40):
        b += il.circle(r.uniform(0, W), r.uniform(1450, 2450), r.uniform(3, 12), "none",
                       f'stroke="{il.SEPIA}" stroke-width="1" opacity=".4"')
    # lo que el hilo dejó en cada capa
    b += it.plate(330, 1700, 110, 70)                 # la bóveda de Naamá
    b += ils.bell(1260, 1690, 34)                       # la campanilla de la estepa
    b += it.cofre(400, 1930, 120, 66, lit=True)       # el cofre de los pastores
    b += ils.dome(1200, 1950, 190, ils.VERD, lit=.5)   # una cúpula de Tartaria
    # el canto baja hasta la cuna
    b += il.glow(800, 2080, 300, "gCop", .7)
    for i in range(24):
        x1 = 800 + r.uniform(-30, 30)
        b += canto(r, 800 + (i - 11.5) * 8, base - 40, x1, 2075, r.uniform(1.2, 3), 330, r.uniform(.4, .85))
    b += it.cradle(800, 2140, 220)
    # Set, de pie en el trigo
    b += il.figure(800, base + 4, 300, "stand", cloak=True, hair=True, rim=il.BONE)
    b += it.wheat_field(r, 640, 960, base - 10, base + 50, 60, 70, 110)
    b += il.rect(0, 0, W, H, "url(#gVig)", 'opacity=".7"')
    b += il.rect(0, 0, W, H, "#fff", 'filter="url(#grain)" opacity=".12" style="mix-blend-mode:overlay"')
    return b


def svg_arte(extra=""):
    """El dibujo de la portada, sin textos, como SVG de 1600 x 2560."""
    r = random.Random(1431)
    random.seed(1431)
    d = il.defs().replace("</defs>", ils.EXTRA + it.EXTRA + "</defs>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" {extra}>'
            + d + f'<g filter="url(#rough)">{arte(r)}</g></svg>')


def html():
    svg = svg_arte(f'width="{W}" height="{H}"')
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Cinzel; font-weight: 400; src: url({FUENTES}/Cinzel-normal-400.ttf); }}
@font-face {{ font-family: Cinzel; font-weight: 600; src: url({FUENTES}/Cinzel-normal-600.ttf); }}
@font-face {{ font-family: Garamond; font-style: italic; src: url({FUENTES}/EBGaramond-italic-400.ttf); }}
html, body {{ margin: 0; background: {il.INK}; }}
.p {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; }}
.p svg {{ position: absolute; inset: 0; }}
.t {{ position: absolute; left: 0; right: 0; text-align: center; color: {il.BONE}; }}
.titulo {{ top: 210px; font: 600 190px/1.04 Cinzel; letter-spacing: 8px;
  text-shadow: 0 0 40px rgba(0,0,0,.9), 0 0 2px #000; }}
.titulo small {{ display: block; font-size: 104px; letter-spacing: 16px; margin-bottom: 14px; color: #cfc4ab; }}
.linea {{ top: 640px; left: 560px; right: 560px; height: 2px; background: {ACENTO}; box-shadow: 0 0 12px {ACENTO}; }}
.sub {{ top: 680px; font: italic 76px Garamond; color: #d8cdb5; text-shadow: 0 0 24px #000; }}
.autor {{ top: 2330px; font: 400 76px Cinzel; letter-spacing: 16px; text-shadow: 0 0 30px #000, 0 0 30px #000; }}
</style></head><body><div class="p">{svg}
<div class="t titulo"><small>EL TERCER</small>HIJO</div>
<div class="t linea"></div>
<div class="t sub">Memorias de Set</div>
<div class="t autor">CESAR VELANDIA</div>
</div></body></html>"""


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(html(), encoding="utf-8")
