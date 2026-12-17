#!/usr/bin/env python3
"""Portada del libro electrónico para Amazon KDP (1600 x 2560, proporción 1:1,6).

Uso: python3 herramientas/portada.py SALIDA.html
herramientas/portada.sh la convierte en portada/portada-kindle.jpg.
Reutiliza el dibujo de las láminas (ilustrar.py): la ciudad moderna arriba,
la tierra en capas y los hilos rojos que bajan hasta Caín dormido.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ilustrar as il  # noqa: E402

W, H = 1600, 2560
il.W, il.H, il.M = W, H, 0
FUENTES = (Path(__file__).parent / "fuentes").resolve().as_uri()


def arte(r):
    b = il.sky([(0, "#0b0a10"), (.42, "#14111a"), (.5, il.NIGHT), (1, il.INK)])
    b += il.stars(r, 110, 1100, 0)
    # ciudad moderna
    base = 1240
    for i in range(36):
        x = -20 + i * 46 + r.uniform(-6, 6)
        h = r.uniform(60, 260) * (1.25 - abs(x - W / 2) / W)
        b += il.rect(x, base - h, 38, h, il.INK, f'stroke="{il.SEPIA}" stroke-width="1"')
        for _ in range(int(h / 18)):
            b += il.rect(x + r.choice([6, 16, 26]), base - h + r.uniform(8, h - 10), 5, 4, il.GOLD,
                         f'opacity="{r.uniform(.3, .9):.2f}"')
    b += il.rect(0, base, W, 10, il.ASH)
    # tierra en capas
    for k, y0 in enumerate((base + 10, 1430, 1640, 1850)):
        b += il.ridge(r, y0, 12, 90, [il.ASH, "#2a2420", il.DUSK, il.NIGHT][k], il.SEPIA, 1.4,
                      ["h1", "h3", "h1", "h3"][k], -60, W + 60)
    for _ in range(50):
        b += il.circle(r.uniform(0, W), r.uniform(1280, 2350), r.uniform(3, 13), "none",
                       f'stroke="{il.SEPIA}" stroke-width="1" opacity=".45"')
    # hilos que bajan desde la ciudad hasta la marca
    b += il.glow(800, 2120, 620, "gRed", .6)
    for i in range(34):
        b += il.thread(20 + i * 46, base + 6, 505 + r.uniform(-12, 12), 2080, r, r.uniform(1.4, 3.4), 230)
    # Caín dormido, con la Marca
    b += il.figure(830, 2160, 640, "lie", fill=il.INK, rim=il.BONE, mark=True)
    b += il.glow(510, 2105, 80, "gRed", 1)
    b += il.rect(0, 0, W, H, "url(#gVig)", 'opacity=".7"')
    b += il.rect(0, 0, W, H, "#fff", 'filter="url(#grain)" opacity=".12" style="mix-blend-mode:overlay"')
    return b


def svg_arte(extra=""):
    """El dibujo de la portada, sin textos, como SVG de 1600 x 2560."""
    r = random.Random(2030)
    random.seed(2030)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" {extra}>'
            + il.defs() + f'<g filter="url(#rough)">{arte(r)}</g></svg>')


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
.titulo {{ top: 210px; font: 600 150px/1.04 Cinzel; letter-spacing: 6px;
  text-shadow: 0 0 40px rgba(0,0,0,.9), 0 0 2px #000; }}
.titulo small {{ display: block; font-size: 96px; letter-spacing: 14px; margin-bottom: 18px; color: #cfc4ab; }}
.linea {{ top: 640px; left: 560px; right: 560px; height: 2px; background: {il.BLOOD}; box-shadow: 0 0 12px {il.BLOOD}; }}
.sub {{ top: 680px; font: italic 76px Garamond; color: #d8cdb5; text-shadow: 0 0 24px #000; }}
.autor {{ top: 2330px; font: 400 76px Cinzel; letter-spacing: 16px; text-shadow: 0 0 30px #000, 0 0 30px #000; }}
</style></head><body><div class="p">{svg}
<div class="t titulo"><small>EL PRIMER HIJO</small>DE LA NOCHE</div>
<div class="t linea"></div>
<div class="t sub">Memorias del primer padre</div>
<div class="t autor">CESAR VELANDIA</div>
</div></body></html>"""


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(html(), encoding="utf-8")
