#!/usr/bin/env python3
"""Portada del libro electrónico de *La sangre de Set* para Amazon KDP (1600 x 2560).

Uso: python3 herramientas/portada_sangre.py SALIDA.html
herramientas/portada_sangre.sh la convierte en la-sangre-de-set/portada/portada-kindle.jpg.
Mismo esquema que la portada de *El primer hijo de la noche*: arriba el título; en medio,
Vlad de pie en la nieve de Siberia; debajo, en corte, la cúpula de cobre enterrada y su canto
subiendo hacia él. Acento de cobre y verde de óxido en lugar del rojo.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ilustrar as il  # noqa: E402

W, H = 1600, 2560
il.W, il.H, il.M = W, H, 0
import ilustrar_sangre as ils  # noqa: E402

FUENTES = (Path(__file__).parent / "fuentes").resolve().as_uri()
ACENTO = ils.COPPER_L


def canto(r, x0, y0, x1, y1, w=2.2, bend=200, op=.85, col=None):
    """Hilo de canto: como los hilos rojos del primer libro, pero de cobre."""
    col = col or ils.COPPER_L
    c1x = x0 + r.uniform(-bend, bend)
    c2x = x1 + r.uniform(-bend, bend)
    d = f"M{x0:.0f},{y0:.0f} C{c1x:.0f},{y0+(y1-y0)*.35:.0f} {c2x:.0f},{y0+(y1-y0)*.65:.0f} {x1:.0f},{y1:.0f}"
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w:.1f}" opacity="{op:.2f}" filter="url(#glow)"/>'


def arte(r):
    b = il.sky([(0, "#070b0e"), (.3, "#0d1418"), (.5, "#121a1e"), (1, il.INK)])
    # aurora
    for k in range(5):
        pts = [(x, 820 + k * 46 + 110 * math.sin(x / 260 + k * .8)) for x in range(-80, W + 160, 140)]
        b += il.path(il.smooth(pts), "none", ils.VERD_L, 26 - k * 4,
                     f'opacity="{.2 - k * .03:.2f}" filter="url(#blur)"')
    b += il.stars(r, 120, 1180, 0)
    # bosque y nieve
    base = 1330
    b += il.ridge(r, base - 60, 25, 110, il.NIGHT, il.SEPIA, 1.3, "h3", -60, W + 60)
    for _ in range(46):
        x = r.uniform(-20, W + 20)
        if 560 < x < 1040:
            continue
        b += il.pine(x, base + r.uniform(-10, 30), r.uniform(170, 330), il.INK, il.SEPIA)
    snow = f"M-60,{base} C400,{base-24} 1100,{base+14} {W+60},{base-6} L{W+60},{base+90} L-60,{base+90} Z"
    b += il.path(snow, ils.SNOW) + il.path(snow, "url(#hi)", extra='opacity=".3"')
    # tierra en capas
    for k, y0 in enumerate((base + 80, 1600, 1830)):
        b += il.ridge(r, y0, 12, 100, [il.ASH, "#2a2420", il.DUSK][k], il.SEPIA, 1.4,
                      ["h1", "h3", "h1"][k], -60, W + 60)
    b += il.rect(0, 2000, W, H - 2000, "#0e0c0b")
    for _ in range(40):
        b += il.circle(r.uniform(0, W), r.uniform(1450, 2450), r.uniform(3, 12), "none",
                       f'stroke="{il.SEPIA}" stroke-width="1" opacity=".4"')
    # la cúpula enterrada y su canto
    b += il.glow(800, 2020, 660, "gVerd", .55)
    b += ils.dome(800, 2190, 680, ils.VERD, lit=.9)
    for i in range(26):
        x0 = 800 + (i - 12.5) * 22
        b += canto(r, x0, 1950, 800 + r.uniform(-14, 14), base - 10, r.uniform(1.4, 3.2), 260,
                   r.uniform(.45, .9))
    # Vlad, de pie en la nieve
    b += il.glow(800, base - 140, 180, "gCop", .55)
    b += il.figure(800, base + 4, 300, "stand", cloak=True, hair=True, rim=il.BONE)
    b += il.rect(0, 0, W, H, "url(#gVig)", 'opacity=".7"')
    b += il.rect(0, 0, W, H, "#fff", 'filter="url(#grain)" opacity=".12" style="mix-blend-mode:overlay"')
    return b


def svg_arte(extra=""):
    """El dibujo de la portada, sin textos, como SVG de 1600 x 2560."""
    r = random.Random(1476)
    random.seed(1476)
    d = il.defs().replace("</defs>", ils.EXTRA + "</defs>")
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
<div class="t titulo"><small>LA SANGRE</small>DE SET</div>
<div class="t linea"></div>
<div class="t sub">Memorias del guardián de Tartaria</div>
<div class="t autor">CESAR VELANDIA</div>
</div></body></html>"""


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(html(), encoding="utf-8")
