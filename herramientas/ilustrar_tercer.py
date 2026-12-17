#!/usr/bin/env python3
"""Dibuja las 31 láminas de *El tercer hijo* como grabados vectoriales (SVG).

Uso: python3 herramientas/ilustrar_tercer.py CARPETA_SVG [NN ...]
Usa las piezas de *El primer hijo de la noche* (herramientas/ilustrar.py) y de *La sangre de Set*
(herramientas/ilustrar_sangre.py): tinta negra, hueso, claroscuro, grano y marco. El acento es el
color del trigo y del cobre: el canto de Set, que en las láminas sube en hilos dorados, como suben
en rojo los hilos de sangre de Caín. herramientas/laminas_tercer.sh las pasa a JPG.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ilustrar as G  # noqa: E402
import ilustrar_sangre as S  # noqa: E402
from ilustrar import (W, H, M, INK, NIGHT, DUSK, ASH, SEPIA, BONE, GOLD, BLOOD, RED,  # noqa: E402,F401
                      f, path, rect, circle, smooth, sky, glow, stars, moon, ridge, hatch_rect,
                      figure, flame, torch, smoke, pine, house, onion_church, altar, colonnade, frame)
from ilustrar_sangre import (COPPER, COPPER_L, VERD, VERD_L, SNOW, dome, bell, bare_tree,  # noqa: E402,F401
                             snow_ground, flakes, horse_rider, crowd, minaret, stakes)

WHEAT = "#d8b45e"
WHEAT_D = "#8a6a2e"
CANTO = "#f0c472"
CHALK = "#cfc6b0"

EXTRA = f"""<radialGradient id="gWheat"><stop offset="0" stop-color="#fbe3a0" stop-opacity=".95"/><stop offset=".4" stop-color="{WHEAT}" stop-opacity=".5"/><stop offset="1" stop-color="{WHEAT}" stop-opacity="0"/></radialGradient>
<pattern id="hwh" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(80)">
 <line x1="0" y1="0" x2="0" y2="8" stroke="{WHEAT}" stroke-width="1.3" opacity=".55"/></pattern>
"""


def compose(body):
    d = G.defs().replace("</defs>", S.EXTRA + EXTRA + "</defs>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            + d + rect(0, 0, W, H, INK)
            + f'<g clip-path="url(#plate)"><g filter="url(#rough)">{body}</g>'
            + rect(0, 0, W, H, "url(#gVig)")
            + rect(0, 0, W, H, "#fff", 'filter="url(#grain)" opacity=".13" style="mix-blend-mode:overlay"')
            + "</g>" + frame() + "</svg>")


# ---------------------------------------------------------------- piezas nuevas
def canto(x0, y0, x1, y1, rng, w=2.2, bend=120, op=.9, col=CANTO):
    """Hilo del canto de Set: como los hilos de sangre de Caín, pero de trigo y cobre."""
    c1x = x0 + rng.uniform(-bend, bend)
    c2x = x1 + rng.uniform(-bend, bend)
    d = f"M{f(x0)},{f(y0)} C{f(c1x)},{f(y0+(y1-y0)*.35)} {f(c2x)},{f(y0+(y1-y0)*.65)} {f(x1)},{f(y1)}"
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" filter="url(#glow)"/>'


def notes(x, y, rng, n=6, spread=60, col=CANTO):
    """Puntitos de luz alrededor de quien canta."""
    return "".join(circle(x + rng.uniform(-spread, spread), y + rng.uniform(-spread, spread * .4),
                          rng.uniform(1.5, 3.5), col, 'opacity=".85" filter="url(#glow)"') for _ in range(n))


def wheat(x, y, h, rng, col=WHEAT, lean=None):
    lean = rng.uniform(-.18, .18) if lean is None else lean
    tx, ty = x + h * lean, y - h
    out = [path(f"M{f(x)},{f(y)} Q{f(x+h*lean*.2)},{f(y-h*.5)} {f(tx)},{f(ty)}", "none", col, 1.6)]
    for k in range(6):
        t = k / 6
        ex, ey = tx + h * lean * .12 * t, ty - 6 - k * 7
        for side in (-1, 1):
            out.append(path(f"M{f(ex)},{f(ey)} q{f(side*4)},-5 {f(side*2)},-11 q{f(-side*4)},4 {f(-side*2)},11 Z", col))
    out.append(path(f"M{f(tx)},{f(ty-46)} l{f(lean*20)},-22", "none", col, .8))
    return "".join(out)


def wheat_field(rng, x0, x1, y0, y1, n, hmin=60, hmax=150, col=WHEAT, lean=None):
    pts = sorted(((rng.uniform(x0, x1), rng.uniform(y0, y1)) for _ in range(n)), key=lambda p: p[1])
    out = []
    for x, y in pts:
        t = (y - y0) / max(1, y1 - y0)
        out.append(wheat(x, y, hmin + (hmax - hmin) * t, rng, col, lean))
    return "".join(out)


def cave(x, y, w, h, rock=DUSK, mouth=INK, lit=None):
    """Una ladera de roca con la boca negra de una cueva."""
    d = (f"M{f(x-w)},{f(y)} C{f(x-w*.8)},{f(y-h*1.3)} {f(x-w*.2)},{f(y-h*1.7)} {f(x+w*.3)},{f(y-h*1.6)}"
         f" C{f(x+w*.8)},{f(y-h*1.5)} {f(x+w*1.1)},{f(y-h*.6)} {f(x+w*1.3)},{f(y)} Z")
    out = [path(d, rock, SEPIA, 1.6), path(d, "url(#h1)", extra='opacity=".6"')]
    md = (f"M{f(x-w*.32)},{f(y)} C{f(x-w*.34)},{f(y-h*.7)} {f(x-w*.1)},{f(y-h*.95)} {f(x+w*.05)},{f(y-h*.95)}"
          f" C{f(x+w*.25)},{f(y-h*.95)} {f(x+w*.42)},{f(y-h*.7)} {f(x+w*.4)},{f(y)} Z")
    if lit:
        out.append(glow(x + w * .04, y - h * .35, h * .9, lit, .75))
    out.append(path(md, mouth, BONE, 1.4))
    return "".join(out)


def yurt(x, y, w, h, fill=DUSK, rim=SEPIA, lit=False):
    out = [path(f"M{f(x-w/2)},{f(y)} L{f(x-w/2)},{f(y-h*.55)} Q{f(x)},{f(y-h*1.15)} {f(x+w/2)},{f(y-h*.55)} L{f(x+w/2)},{f(y)} Z",
                fill, rim, 1.4),
           path(f"M{f(x-w/2)},{f(y-h*.55)} Q{f(x)},{f(y-h*.7)} {f(x+w/2)},{f(y-h*.55)}", "none", rim, 1.2)]
    out.append(rect(x - w * .1, y - h * .42, w * .2, h * .42, GOLD if lit else INK, 'opacity=".85"'))
    return "".join(out)


def bells(x, y, w, n=7, s=16, lit=True):
    """Las siete campanillas sobre la cuna, colgadas de una vara."""
    out = [rect(x - w / 2, y - 3, w, 5, SEPIA)]
    for i in range(n):
        bx = x - w / 2 + w * (i + .5) / n
        ly = 20 + (i % 2) * 14
        out.append(rect(bx - .7, y, 1.4, ly, SEPIA))
        out.append(bell(bx, y + ly + s * .5, s, COPPER, lit))
    return "".join(out)


def cradle(x, y, w, fill="#3a2a1c"):
    return (path(f"M{f(x-w/2)},{f(y-w*.3)} Q{f(x)},{f(y+w*.15)} {f(x+w/2)},{f(y-w*.3)} L{f(x+w*.42)},{f(y-w*.3)}"
                 f" Q{f(x)},{f(y+w*.02)} {f(x-w*.42)},{f(y-w*.3)} Z", fill, SEPIA, 1.3)
            + path(f"M{f(x-w*.4)},{f(y-w*.3)} Q{f(x)},{f(y-w*.18)} {f(x+w*.4)},{f(y-w*.3)} Z", BONE, extra='opacity=".8"')
            + circle(x - w * .22, y - w * .3, w * .07, BONE))


def cofre(x, y, w, h, fill="#3a2a1c", open_=False, lit=False):
    out = []
    if lit:
        out.append(glow(x, y - h, w * 1.1, "gCop", .8))
    out.append(rect(x - w / 2, y - h, w, h, fill, f'stroke="{SEPIA}" stroke-width="1.4"'))
    for k in (.25, .75):
        out.append(rect(x - w / 2 + w * k - 3, y - h, 6, h, COPPER, 'opacity=".7"'))
    if open_:
        out.append(path(f"M{f(x-w/2)},{f(y-h)} L{f(x-w/2+10)},{f(y-h-w*.45)} L{f(x+w/2+10)},{f(y-h-w*.45)} L{f(x+w/2)},{f(y-h)} Z",
                        fill, SEPIA, 1.3))
        out.append(rect(x - w * .3, y - h - 6, w * .6, 10, COPPER_L))
    else:
        out.append(path(f"M{f(x-w/2)},{f(y-h)} Q{f(x)},{f(y-h-h*.5)} {f(x+w/2)},{f(y-h)} Z", fill, SEPIA, 1.3))
    return "".join(out)


def plate(x, y, w, h, rot=0, lit=True):
    """Placa de cobre de la bóveda de Naamá."""
    out = [f'<g transform="rotate({rot} {f(x)} {f(y)})">']
    if lit:
        out.append(glow(x, y, w * 1.4, "gCop", .8))
    out.append(path(f"M{f(x-w/2)},{f(y+h/2)} Q{f(x)},{f(y+h*.3)} {f(x+w/2)},{f(y+h/2)} L{f(x+w*.42)},{f(y-h/2)}"
                    f" Q{f(x)},{f(y-h*.65)} {f(x-w*.42)},{f(y-h/2)} Z", COPPER, COPPER_L, 1.4))
    out.append(path(f"M{f(x-w*.3)},{f(y-h*.2)} Q{f(x)},{f(y-h*.3)} {f(x+w*.3)},{f(y-h*.2)}", "none", COPPER_L, 1, 'opacity=".7"'))
    out.append("</g>")
    return "".join(out)


def ark(x, y, w, h, fill=DUSK):
    out = [path(f"M{f(x-w/2)},{f(y-h*.55)} L{f(x+w/2)},{f(y-h*.55)} L{f(x+w*.42)},{f(y)} L{f(x-w*.42)},{f(y)} Z", fill, BONE, 1.8),
           path(f"M{f(x-w/2)},{f(y-h*.55)} L{f(x+w/2)},{f(y-h*.55)} L{f(x+w*.42)},{f(y)} L{f(x-w*.42)},{f(y)} Z", "url(#h1)", extra='opacity=".5"'),
           rect(x - w * .3, y - h, w * .6, h * .45, INK, f'stroke="{SEPIA}" stroke-width="1.4"'),
           path(f"M{f(x-w*.34)},{f(y-h)} L{f(x)},{f(y-h*1.25)} L{f(x+w*.34)},{f(y-h)} Z", INK, SEPIA, 1.4)]
    for k in range(6):
        out.append(path(f"M{f(x-w*.47+k*3)},{f(y-h*.45+k*h*.08)} L{f(x+w*.47-k*3)},{f(y-h*.45+k*h*.08)}", "none", SEPIA, 1, 'opacity=".5"'))
    return "".join(out)


def mountain(x, y, w, h, fill=DUSK, rim=BONE, snow=False, hatch="h1"):
    d = (f"M{f(x-w/2)},{f(y)} L{f(x-w*.18)},{f(y-h*.72)} L{f(x-w*.08)},{f(y-h*.66)} L{f(x)},{f(y-h)}"
         f" L{f(x+w*.12)},{f(y-h*.7)} L{f(x+w*.2)},{f(y-h*.76)} L{f(x+w/2)},{f(y)} Z")
    out = [path(d, fill, rim, 1.6)]
    if hatch:
        out.append(path(f"M{f(x)},{f(y-h)} L{f(x+w*.12)},{f(y-h*.7)} L{f(x+w*.2)},{f(y-h*.76)} L{f(x+w/2)},{f(y)} L{f(x)},{f(y)} Z",
                        f"url(#{hatch})"))
    if snow:
        out.append(path(f"M{f(x-w*.1)},{f(y-h*.74)} L{f(x)},{f(y-h)} L{f(x+w*.1)},{f(y-h*.76)} L{f(x+w*.04)},{f(y-h*.8)} L{f(x-w*.03)},{f(y-h*.72)} Z", SNOW))
    return "".join(out)


def mud_house(x, y, w, h, lit=False):
    out = [rect(x - w / 2, y - h, w, h, "#4a3a2a", f'stroke="{SEPIA}" stroke-width="1.3"'),
           rect(x - w / 2 - 6, y - h - 10, w + 12, 12, "#2a2018", f'stroke="{SEPIA}" stroke-width="1"')]
    out.append(rect(x - w * .12, y - h * .55, w * .24, h * .55, GOLD if lit else INK, 'opacity=".85"'))
    return "".join(out)


def clock_tower(x, y, w, h, lit=False):
    out = [rect(x - w / 2, y - h, w, h, DUSK, f'stroke="{BONE}" stroke-width="1.4"'),
           rect(x, y - h, w / 2, h, "url(#hi)", 'opacity=".5"'),
           rect(x - w / 2 - 10, y - h - 30, w + 20, 30, INK, f'stroke="{SEPIA}" stroke-width="1.2"'),
           path(f"M{f(x-w/2-10)},{f(y-h-30)} L{f(x)},{f(y-h-30-w*1.8)} L{f(x+w/2+10)},{f(y-h-30)} Z", INK, BONE, 1.4)]
    for k in (-1, 1):
        out.append(path(f"M{f(x+k*(w/2+10))},{f(y-h-30)} l{f(-k*4)},-{f(w*.6)} l{f(-k*6)},{f(w*.6)} Z", INK, SEPIA, 1))
    out.append(circle(x, y - h * .78, w * .22, BONE if lit else ASH, f'stroke="{INK}" stroke-width="2"'))
    return "".join(out)


def gothic_window(x, y, w, h, col="#3a4a6a"):
    d = (f"M{f(x-w/2)},{f(y)} L{f(x-w/2)},{f(y-h+w*.6)} Q{f(x-w/2)},{f(y-h)} {f(x)},{f(y-h)}"
         f" Q{f(x+w/2)},{f(y-h)} {f(x+w/2)},{f(y-h+w*.6)} L{f(x+w/2)},{f(y)} Z")
    return (glow(x, y - h / 2, h * .7, "gBone", .25) + path(d, col, BONE, 2)
            + rect(x - 1.5, y - h + 10, 3, h - 10, INK) + rect(x - w / 2, y - h * .45, w, 3, INK))


def dragon_badge(x, y, s, col=GOLD):
    """La insignia de la Orden del Dragón: un dragón enroscado en anillo con una cruz."""
    out = [f'<g transform="translate({f(x)},{f(y)}) scale({s/100:.3f})">',
           glow(0, 0, 160, "gGold", .55),
           '<path d="M-60,0 C-60,-40 -20,-55 10,-50 C50,-44 64,-10 58,14 C52,38 20,52 -8,48 C-30,44 -44,30 -40,16"'
           f' fill="none" stroke="{col}" stroke-width="12" stroke-linecap="round"/>',
           f'<path d="M-40,16 l-22,-6 l10,18 Z" fill="{col}"/>',
           f'<path d="M10,-50 l14,-24 l6,22 l18,-14 l-4,22 Z" fill="{col}"/>',
           f'<path d="M-2,-22 L-2,30 M-22,0 L18,0" stroke="{BLOOD}" stroke-width="8"/>',
           "</g>"]
    return "".join(out)


def sheep(x, y, s, rng):
    out = [f'<ellipse cx="{f(x)}" cy="{f(y-s*.55)}" rx="{f(s*.62)}" ry="{f(s*.36)}" fill="{CHALK}" stroke="{SEPIA}" stroke-width="1"/>',
           f'<ellipse cx="{f(x+s*.6)}" cy="{f(y-s*.68)}" rx="{f(s*.17)}" ry="{f(s*.13)}" fill="{INK}"/>']
    for dx in (-.35, -.15, .2, .38):
        out.append(rect(x + s * dx, y - s * .25, 3, s * .25, INK))
    return "".join(out)


def water(y, col="#22282e", y1=H + 60):
    return rect(0, y, W, y1 - y, col) + rect(0, y, W, y1 - y, "url(#hw)")


def rain(rng, n, op=.35):
    out = []
    for _ in range(n):
        x, y = rng.uniform(M - 80, W), rng.uniform(M, H - M)
        ln = rng.uniform(40, 110)
        out.append(path(f"M{f(x)},{f(y)} l{f(-ln*.18)},{f(ln)}", "none", BONE, 1, f'opacity="{op}"'))
    return "".join(out)


def ground(y, col=INK, rim=SEPIA, wob=20):
    return path(f"M-60,{f(y)} C300,{f(y-wob)} 800,{f(y+wob*.5)} 1260,{f(y-wob*.3)} L1260,1860 L-60,1860 Z", col, rim, 1.4)


# ---------------------------------------------------------------- escenas
def s00(r):  # Portada interior: el anillo de trigo y el hilo que sube por los siglos
    b = sky([(0, "#0d0f14"), (.6, "#1c1a1a"), (1, INK)])
    b += stars(r, 160, 1000)
    b += ridge(r, 1100, 30, 90, NIGHT, SEPIA, 1.3, "h3")
    # a lo lejos, lo que vendrá: una cúpula de la estepa y la torre de Sighişoara
    b += dome(300, 1080, 170, VERD, lit=.35)
    b += clock_tower(930, 1090, 50, 150)
    b += ground(1180, INK, SEPIA, 14)
    b += glow(600, 1430, 380, "gWheat", .5)
    b += wheat_field(r, 330, 870, 1320, 1520, 120, 60, 120)
    b += altar(600, 1460, 210, 90)
    for i in range(7):
        b += canto(600, 1360, 300 + i * 100, 220 + (i % 2) * 120, r, 2.4 - i * .1, 160, .8)
    b += figure(600, 1720, 240, "stand", cloak=True, hair=True)
    return b


def s01(r):  # El nombre: la cueva nueva, el niño, el perro amarillo
    b = sky([(0, "#22201e"), (.6, "#5a4634"), (.72, "#2a221c"), (1, INK)])
    b += ridge(r, 1000, 40, 110, "#3a3028", SEPIA, 1.2)
    b += cave(560, 1380, 520, 380, "#3a3028", INK, "gGold")
    b += glow(580, 1250, 220, "gGold", .55)
    b += flame(580, 1365, 34, r)
    b += figure(470, 1370, 190, "seat", gown=True, hair=True, veil=True)
    b += path("M452,1268 q22,-14 40,4 q-10,16 -40,-4 Z", BONE)  # el recién nacido
    b += ground(1420, INK)
    b += figure(880, 1640, 300, "stand", cloak=True, hair=True, flip=True)
    b += rect(820, 1420, 5, 170, SEPIA) + path("M812,1420 l17,-26 l10,26 Z", ASH, BONE, 1)  # hacha de pedernal
    b += path("M1010,1640 c-10,-46 20,-58 54,-54 l18,-22 l8,26 c10,10 12,30 4,50 Z", "#b08a3a", SEPIA, 1.2)  # perro amarillo
    return b


def s02(r):  # El hermano del que no se hablaba: el invierno en la cueva
    b = sky([(0, "#1a1c20"), (1, "#0f1012")])
    b += path("M-60,-60 L1260,-60 L1260,520 C900,620 300,600 -60,520 Z", "#2a2420", SEPIA, 2)
    b += path("M-60,-60 L1260,-60 L1260,520 C900,620 300,600 -60,520 Z", "url(#h1)", extra='opacity=".5"')
    b += path("M-60,1860 L-60,520 C120,900 120,1300 60,1860 Z", "#2a2420", SEPIA, 2)
    b += path("M1260,1860 L1260,520 C1080,900 1080,1300 1140,1860 Z", "#2a2420", SEPIA, 2)
    # la boca de la cueva, nieve fuera
    b += path("M150,1260 C130,900 200,640 420,580 C600,540 820,560 960,640 C1080,720 1070,1000 1050,1260 Z", "#6a6c70")
    b += path("M150,1260 C180,1080 400,1040 600,1070 C800,1100 1000,1040 1050,1260 Z", SNOW)
    b += S.flakes(r, 160).replace(f'opacity=".7"', 'opacity=".55"')
    b += rect(60, 1260, 1080, 600, "#1d1815")
    b += figure(420, 1400, 260, "seat", cloak=True, hair=True)
    b += figure(760, 1400, 220, "seat", hair=True, flip=True)
    b += rect(520, 1260, 60, 6, BONE) + rect(640, 1270, 40, 5, ASH)  # la punta de lanza y el raspador
    b += glow(600, 1650, 200, "gRed", .35) + flame(600, 1700, 26, r)
    b += figure(260, 1690, 220, "lie", hair=True, op=.8)
    return b


def s03(r):  # El valle abandonado: el trigo alrededor del altar de Abel
    b = sky([(0, "#3a2c24"), (.45, "#8a5a36"), (.6, "#c98a4a"), (.68, "#3a2a20"), (1, INK)])
    b += glow(880, 860, 260, "gGold", .55)
    b += ridge(r, 900, 50, 110, "#5a3a28", SEPIA, 1.2)
    b += ridge(r, 1020, 40, 90, "#3a2a20", SEPIA, 1.2)
    b += cave(980, 1100, 160, 130, "#3a2a20")
    b += ground(1180, "#241a14")
    b += path("M100,1260 C300,1240 500,1300 700,1280 C900,1260 1000,1320 1200,1300", "none", "#4a6a7a", 5, 'opacity=".6"')
    b += glow(560, 1480, 330, "gWheat", .55)
    b += wheat_field(r, 280, 860, 1380, 1640, 190, 70, 150)
    b += altar(560, 1560, 240, 110)
    b += figure(900, 1720, 260, "kneel", hair=True, flip=True, arm=None)
    return b


def s04(r):  # El canto de la tierra: el oído contra el suelo, las raíces que suenan
    b = sky([(0, "#1c1d22"), (.5, "#2a2826"), (1, INK)])
    b += stars(r, 70, 700)
    b += moon(260, 340, 46)
    b += ridge(r, 860, 20, 100, NIGHT, SEPIA, 1.2)
    b += wheat_field(r, M, W - M, 880, 1010, 160, 50, 110)
    b += rect(-60, 1030, W + 120, 900, "#2a1f17") + rect(-60, 1030, W + 120, 900, "url(#h3)")
    b += path("M-60,1030 C300,1020 800,1040 1260,1025", "none", BONE, 2)
    # raíces y agua oscura bajo la tierra; el canto sube por ellas
    for _ in range(26):
        x = r.uniform(M, W - M)
        b += path(f"M{f(x)},1030 q{f(r.uniform(-30,30))},{f(r.uniform(80,180))} {f(r.uniform(-60,60))},{f(r.uniform(200,420))}",
                  "none", SEPIA, 1.2, 'opacity=".7"')
    b += path("M-60,1600 C300,1560 700,1640 1260,1590 L1260,1680 C800,1720 300,1650 -60,1690 Z", "#2a3a44", BONE, 1, 'opacity=".7"')
    for i in range(9):
        b += canto(150 + i * 110, 1600, 600 + r.uniform(-60, 60), 1010, r, 2, 120, .85)
    b += figure(600, 1030, 260, "lie", hair=True)
    b += notes(560, 990, r, 14, 90)
    return b


def s05(r):  # La primera canción: Set le canta a Enós antes de que hable
    b = sky([(0, "#14161c"), (.7, "#22201e"), (1, INK)])
    b += stars(r, 90, 800) + moon(900, 320, 52)
    b += cave(330, 1180, 300, 280, "#7a7264", INK)
    b += path(f"M{f(-60)},{f(1180)} C300,1150 600,1200 1260,1170 L1260,1860 L-60,1860 Z", "#2a2420", SEPIA, 1.4)
    for i in range(4):  # terrazas de trigo
        y = 1260 + i * 130
        b += path(f"M-60,{y} C300,{y-20} 800,{y+15} 1260,{y-10}", "none", CHALK, 3, 'opacity=".6"')
        b += wheat_field(r, M, W - M, y - 70, y - 5, 45, 30 + i * 12, 60 + i * 14)
    b += glow(640, 1500, 260, "gWheat", .5)
    b += figure(640, 1620, 290, "seat", cloak=True, hair=True)
    b += path("M612,1440 q34,-22 62,4 q-18,24 -62,-4 Z", BONE)  # el niño en brazos
    b += notes(660, 1390, r, 18, 110)
    for i in range(5):
        b += canto(645, 1430, 400 + i * 120, 600, r, 1.8, 140, .55)
    return b


def s06(r):  # Lo que anda en los campos de noche: Caín, de lejos, una sola vez
    b = sky([(0, "#0a0c10"), (.6, "#15161a"), (1, INK)])
    b += stars(r, 130, 900)
    b += ridge(r, 900, 30, 110, NIGHT, SEPIA, 1.2)
    b += path("M640,900 C760,820 900,800 1100,860 L1100,900 Z", INK, SEPIA, 1.2)
    b += glow(900, 790, 90, "gRed", .55)
    b += figure(900, 840, 90, "stand", cloak=True, eyes=BLOOD, mark=True, rim=SEPIA)
    b += wheat_field(r, M, W - M, 930, 1320, 260, 40, 130, WHEAT_D)
    for x in (160, 300, 420):
        b += mud_house(x, 1050, 90, 70, lit=True)
    b += wheat_field(r, M, W - M, 1350, 1700, 120, 140, 230, "#6a5428")
    b += figure(330, 1760, 360, "stand", cloak=True, hair=True)
    return b


def s07(r):  # Novecientos doce años: Set muere y no se va; se queda en el hilo
    b = sky([(0, "#1a1612"), (1, "#0e0c0a")])
    b += rect(80, 300, 1040, 1250, "#3a2c20", f'stroke="{SEPIA}" stroke-width="2"')
    b += rect(80, 300, 1040, 1250, "url(#h3)")
    b += rect(780, 420, 120, 140, "#c98a4a") + glow(840, 490, 200, "gGold", .5)  # la ventana al oeste
    b += rect(260, 1160, 680, 90, "#2a1e14", f'stroke="{SEPIA}" stroke-width="1.4"')
    b += figure(600, 1160, 420, "lie", hair=True)
    b += glow(600, 1100, 260, "gWheat", .55)
    for x, y, h in ((170, 1560, 260), (300, 1600, 300), (900, 1600, 300), (1040, 1560, 260),
                    (440, 1640, 330), (760, 1640, 330)):
        b += figure(x, y, h, "stand", cloak=r.random() < .5, hair=True, veil=r.random() < .4, flip=x > 600)
        b += canto(600, 1110, x, y - h * .9, r, 1.6, 90, .8)
    b += path("M-60,1560 L1260,1560 L1260,1860 L-60,1860 Z", "#120e0b")
    b += figure(600, 1800, 330, "seat", hair=True, veil=True, op=.9)
    for i in range(5):
        b += canto(600, 1110, 200 + i * 200, 80, r, 1.4, 200, .55)
    return b


def s08(r):  # El rey de la noche: los viejos en el tejado, con antorchas
    b = sky([(0, "#0b0c10"), (.55, "#1a1716"), (1, INK)])
    b += stars(r, 100, 700)
    for x, y, w, h in ((100, 1340, 220, 260), (330, 1320, 260, 290), (620, 1340, 260, 290), (880, 1320, 240, 280)):
        b += rect(x, y - h, w, h, DUSK, f'stroke="{SEPIA}" stroke-width="1.3"') + rect(x - 8, y - h - 12, w + 16, 14, INK)
    b += rect(150, 1040, 900, 50, INK, f'stroke="{SEPIA}" stroke-width="1.4"')
    for i in range(9):
        x = 200 + i * 100
        if 4 <= i <= 4:
            continue
        b += figure(x, 1040, 140, "seat", hair=True, rim=SEPIA, flip=x > 600)
        if i % 2 == 0:
            b += torch(x + 26, 1010, r, 60)
    b += glow(600, 880, 200, "gRed", .55)
    b += figure(640, 1040, 260, "stand", cloak=True, eyes=BLOOD, mark=True)
    b += figure(520, 1048, 130, "kneel", hair=True, rim=SEPIA)
    b += ground(1360, INK)
    b += wheat_field(r, M, W - M, 1400, 1720, 120, 80, 200, WHEAT_D)
    for i in range(4):
        b += canto(180 + i * 280, 1700, 180 + i * 280 + r.uniform(-80, 80), 1300, r, 1.4, 60, .5)
    return b


def s09(r):  # Enoc de Set: caminó con Dios, y desapareció
    b = sky([(0, "#2a2c34"), (.4, "#6a6a70"), (.6, "#c8b48a"), (.75, "#3a3430"), (1, INK)])
    b += glow(600, 480, 460, "gBone", .7)
    b += glow(600, 480, 200, "gWheat", .7)
    b += path("M-60,1300 C200,1200 400,900 560,620 L640,620 C800,900 1000,1200 1260,1300 L1260,1860 L-60,1860 Z", "#2a2420", SEPIA, 1.6)
    b += path("M600,1500 C580,1300 620,1000 600,640", "none", CHALK, 4, 'opacity=".5" stroke-dasharray="10 12"')
    for k, (y, h, op) in enumerate(((1300, 200, .95), (1060, 150, .7), (860, 110, .45), (720, 80, .22))):
        b += figure(600 + (k % 2) * 6, y, h, "walk", cloak=True, hair=True, op=op)
    b += wheat_field(r, M, W - M, 1500, 1720, 150, 90, 180)
    b += figure(260, 1740, 260, "stand", hair=True, cloak=True)
    return b


def s10(r):  # Los que bajaron con los metales: la campanilla canta en la mano de Naamá
    b = sky([(0, "#140f0c"), (1, "#0a0807")])
    b += rect(60, 260, 1080, 1300, "#2a1e16", f'stroke="{SEPIA}" stroke-width="2"') + rect(60, 260, 1080, 1300, "url(#h3)")
    b += glow(880, 1160, 340, "gRed", .6)
    b += path("M780,1300 L980,1300 L1000,1000 L760,1000 Z", "#3a2a20", SEPIA, 1.4)
    b += flame(880, 1160, 70, r)
    b += rect(560, 1300, 160, 40, ASH) + path("M540,1300 L740,1300 L720,1250 L560,1250 Z", ASH, BONE, 1.4)  # yunque
    b += figure(760, 1560, 360, "stand", hair=True, arm="raise", flip=True)
    for x in (130, 190, 250):
        b += bell(x, 420 + (x % 3) * 20, 22, COPPER, False) + rect(x - 1, 300, 2, 110, SEPIA)
    b += path("M-60,1560 L1260,1560 L1260,1860 L-60,1860 Z", "#120d0a")
    b += figure(300, 1640, 300, "seat", hair=True, gown=True)
    b += bell(345, 1440, 34, COPPER, True)
    b += notes(345, 1400, r, 20, 100)
    for i in range(5):
        b += canto(345, 1410, 180 + i * 70, 560, r, 1.6, 100, .6)
    return b


def s11(r):  # Naamá: la primera bóveda; el trigo se estira hacia ella
    b = sky([(0, "#1c1a1a"), (.6, "#3a2e24"), (1, INK)])
    b += stars(r, 70, 600)
    b += ridge(r, 900, 40, 120, NIGHT, SEPIA, 1.2)
    for x in (160, 1040):
        b += mud_house(x, 1080, 120, 90, lit=True)
    b += ground(1090, "#1a1510", SEPIA, 10)
    b += dome(600, 1180, 520, COPPER, lit=.0, g="gCop")
    b += glow(600, 1060, 420, "gCop", .55)
    for x in (360, 470, 600, 730, 840):
        b += rect(x - 4, 1180, 8, 260, "#3a2a1c", f'stroke="{SEPIA}" stroke-width="1"')
    b += crowd(r, 14, 400, 800, 1330, 1440, 110, 150)
    b += wheat_field(r, M, 330, 1300, 1700, 90, 80, 200, WHEAT, .25)
    b += wheat_field(r, 870, W - M, 1300, 1700, 90, 80, 200, WHEAT, -.25)
    b += figure(600, 1720, 300, "stand", gown=True, hair=True, veil=True)
    b += notes(600, 1100, r, 24, 240, COPPER_L)
    return b


def s12(r):  # El Diluvio
    b = sky([(0, "#0e1012"), (.5, "#22262a"), (1, "#0e1012")])
    b += f'<ellipse cx="600" cy="300" rx="800" ry="260" fill="#2e2a26" opacity=".8" filter="url(#blur)"/>'
    b += rain(r, 260, .3)
    b += water(1180, "#1c2226")
    for i in range(8):
        y = 1200 + i * 80
        b += path(f"M-60,{y} C200,{y-40} 400,{y+30} 600,{y-10} C800,{y-50} 1000,{y+30} 1260,{y-20}", "none", BONE, 1.6, 'opacity=".35"')
    b += ark(600, 1260, 760, 300)
    b += glow(600, 1110, 180, "gCop", .7)
    b += rect(560, 1080, 80, 40, COPPER_L, 'opacity=".9"')
    b += canto(600, 1080, 600, 120, r, 2.4, 40, .8)
    b += rain(r, 120, .45)
    return b


def s13(r):  # El reparto de la tierra: la barca encallada; tres caminos
    b = sky([(0, "#3a3e44"), (.5, "#8a8a84"), (.66, "#c8b48a"), (.72, "#4a4038"), (1, INK)])
    b += mountain(620, 1280, 1200, 660, "#3a3430", BONE, True)
    b += ark(625, 640, 280, 110)
    b += ridge(r, 1180, 30, 110, "#2a2420", SEPIA, 1.2)
    b += ground(1300, "#1a1612")
    # tres caminos: al este (Magog, la estepa), al oeste (Tiras), al sur
    b += path("M600,1320 C500,1450 260,1560 60,1600", "none", CHALK, 4, 'opacity=".55" stroke-dasharray="12 10"')
    b += path("M600,1320 C700,1450 940,1560 1140,1600", "none", CHALK, 4, 'opacity=".55" stroke-dasharray="12 10"')
    b += path("M600,1320 C610,1500 590,1650 600,1800", "none", CHALK, 4, 'opacity=".55" stroke-dasharray="12 10"')
    for k in range(4):
        b += figure(330 - k * 45, 1520 + k * 18, 120 + k * 10, "walk", cloak=True, hair=True, flip=True)
        b += figure(870 + k * 45, 1520 + k * 18, 120 + k * 10, "walk", cloak=True, hair=True)
    b += cofre(220, 1600, 70, 40, lit=True) + plate(980, 1550, 70, 50, 0, True)
    for x in (220, 980):
        b += canto(600, 700, x, 1560, r, 1.6, 200, .6)
    b += figure(600, 1760, 200, "walk", cloak=True, hair=True, op=.8)
    return b


def s14(r):  # Magog: los primeros jinetes que cantan a sus hijos
    b = sky([(0, "#1a1d24"), (.55, "#5a4a42"), (.64, "#c08a52"), (.7, "#2a2220"), (1, INK)])
    b += glow(300, 1030, 220, "gGold", .55)
    b += ground(1060, "#2a2418", SEPIA, 8)
    for i in range(6):
        b += horse_rider(640 + i * 95, 1075 + (i % 2) * 8, .42)
    b += yurt(250, 1300, 300, 230, lit=True)
    b += yurt(1000, 1220, 200, 160)
    b += path("M-60,1320 C300,1300 800,1330 1260,1310 L1260,1860 L-60,1860 Z", "#1a1510", SEPIA, 1.2)
    b += glow(560, 1500, 340, "gCop", .55)
    b += bells(560, 1390, 340, 7, 22)
    b += cradle(560, 1640, 300)
    b += figure(880, 1760, 400, "kneel", hair=True, veil=True, flip=True)
    b += notes(620, 1500, r, 20, 160)
    return b


def s15(r):  # El túmulo de Arzhán: la rueda de cámaras de alerce bajo la hierba
    b = sky([(0, "#2a3440"), (.5, "#6a7880"), (.65, "#b8b49c"), (1, "#3a3a30")])
    b += mountain(260, 760, 700, 340, "#4a5058", BONE, True, "h3")
    b += mountain(900, 760, 800, 420, "#3a4048", BONE, True, "h3")
    b += rect(-60, 760, W + 120, 260, "#4a5034")
    b += f'<ellipse cx="600" cy="900" rx="420" ry="70" fill="#5a5a44" stroke="{BONE}" stroke-width="2"/>'
    for k in range(28):
        a = 2 * math.pi * k / 28
        b += circle(600 + math.cos(a) * 420, 900 + math.sin(a) * 70, 9, CHALK, f'stroke="{INK}" stroke-width="1"')
    # corte: la tierra y la rueda de cámaras
    b += rect(-60, 1020, W + 120, 900, "#221c16") + rect(-60, 1020, W + 120, 900, "url(#h3)")
    b += path("M-60,1020 L1260,1020", "none", BONE, 2)
    cx, cy = 600, 1400
    for k in range(16):
        a = 2 * math.pi * k / 16
        x, y = cx + math.cos(a) * 400, cy + math.sin(a) * 260
        b += path(f"M{cx},{cy} L{f(x)},{f(y)}", "none", WHEAT_D, 3)
        b += rect(x - 34, y - 22, 68, 44, "#5a4028", f'stroke="{BONE}" stroke-width="1.2"')
        if k % 2:
            b += path(f"M{f(x-20)},{f(y+8)} q10,-22 30,-14 l8,-10 l2,12 q-8,14 -40,12 Z", INK)  # caballo
    b += glow(cx, cy, 200, "gGold", .55)
    b += rect(cx - 110, cy - 60, 220, 120, "#6a4a2c", f'stroke="{BONE}" stroke-width="1.6"')
    b += figure(cx - 60, cy + 30, 110, "lie", rim=GOLD) + figure(cx + 50, cy + 30, 100, "lie", rim=GOLD)
    for i in range(5):
        b += canto(cx, cy - 40, 200 + i * 200, 1020, r, 1.6, 80, .6)
    return b


def s16(r):  # La cúpula de la estepa: Uygu cuelga las placas sobre su hijo
    b = sky([(0, "#17120e"), (1, "#0d0a08")])
    b += path("M60,1000 L60,760 Q600,140 1140,760 L1140,1000 Z", "#3a2c20", SEPIA, 2)
    for k in range(-5, 6):
        b += path(f"M{600+k*100},780 Q{600+k*50},420 600,330", "none", SEPIA, 1.2, 'opacity=".6"')
    b += rect(60, 1000, 1080, 600, "#2a2018", f'stroke="{SEPIA}" stroke-width="2"')
    b += glow(600, 900, 440, "gCop", .75)
    # la bóveda de placas: una sobre otra, en anillos
    for rad, n in ((360, 14), (300, 12), (240, 10)):
        for k in range(n):
            a = math.pi * (k + .5) / n
            x = 600 - math.cos(a) * rad
            y = 1330 - math.sin(a) * rad * 1.05
            b += plate(x, y, 58, 42, math.degrees(a) - 90, False)
    b += rect(250, 1360, 700, 60, "#4a3424", f'stroke="{SEPIA}" stroke-width="1.4"')
    b += figure(600, 1360, 300, "lie", hair=True)
    b += figure(950, 1560, 300, "kneel", hair=True, flip=True, arm="raise")
    b += notes(600, 1100, r, 30, 300, COPPER_L)
    b += path("M-60,1600 L1260,1600 L1260,1860 L-60,1860 Z", "#120d0a")
    return b


def s17(r):  # Heródoto en Olbia: el que pregunta y no oye
    b = sky([(0, "#4a5868"), (.6, "#a8a898"), (1, "#5a5448")])
    b += water(820, "#4a5a64")
    b += path("M-60,980 L500,980 L620,900 L1260,900 L1260,1860 L-60,1860 Z", "#6a6050", BONE, 1.4)
    b += rect(560, 700, 640, 200, CHALK, f'stroke="{SEPIA}" stroke-width="1.4"') + rect(560, 700, 640, 200, "url(#hi)", 'opacity=".2"')
    for x in range(570, 1200, 40):
        b += rect(x, 680, 20, 20, CHALK)
    b += colonnade(760, 680, 300, 6, 160)
    b += path("M-60,1000 C300,980 500,1020 620,1000 L620,1860 L-60,1860 Z", "#4a4a34", SEPIA, 1.2)
    b += wheat_field(r, M, 560, 1050, 1250, 70, 50, 90, "#9a9a6a")
    b += horse_rider(280, 1440, 1.7)
    b += figure(800, 1560, 380, "stand", gown=True, hair=True, arm="reach", flip=True)
    b += path("M660,1400 l80,-10 l4,30 l-80,10 Z", BONE, SEPIA, 1)  # el rollo
    b += canto(300, 1130, 300, 640, r, 1.8, 60, .7)
    b += path("M-60,1620 L1260,1620 L1260,1860 L-60,1860 Z", "#3a3428")
    return b


def s18(r):  # Zalmoxis: tres años bajo tierra
    b = sky([(0, "#1a1c22"), (.5, "#2a2a2c"), (1, INK)])
    b += stars(r, 60, 500)
    b += mountain(600, 760, 1300, 560, "#2a2622", BONE, True)
    b += ground(760, "#1e1a16", BONE, 6)
    b += crowd(r, 16, 140, 1060, 700, 760, 60, 80)
    b += rect(-60, 800, W + 120, 1100, "#231d17") + rect(-60, 800, W + 120, 1100, "url(#h1)", 'opacity=".5"')
    # la cámara cavada a mano
    d = "M260,1180 C260,1060 380,1000 600,1000 C820,1000 940,1060 940,1180 L940,1520 L260,1520 Z"
    b += path(d, "#0f0c0a", BONE, 2)
    b += path("M560,800 L640,800 L630,1000 L570,1000 Z", "#0f0c0a", SEPIA, 1.2)
    b += glow(600, 1300, 280, "gCop", .55)
    b += plate(600, 1150, 110, 80)
    b += figure(600, 1500, 260, "seat", hair=True, cloak=True)
    b += notes(600, 1250, r, 20, 160, COPPER_L)
    for i in range(6):
        b += canto(600, 1150, 150 + i * 180, 760, r, 1.6, 90, .6)
    return b


def s19(r):  # El monte sagrado: el Kogaionon
    b = sky([(0, "#22262e"), (.5, "#4a4e58"), (.7, "#8a7a6a"), (1, INK)])
    b += moon(260, 300, 40)
    b += mountain(640, 1220, 1200, 900, "#2a2a2c", BONE, True)
    b += mountain(160, 1260, 600, 500, "#1e1e20", SEPIA, False, "h3")
    b += mountain(1080, 1260, 600, 460, "#1e1e20", SEPIA, False, "h3")
    b += cave(640, 700, 70, 70, "#2a2a2c", INK, "gCop")
    b += figure(700, 640, 60, "stand", cloak=True, hood=True, rim=COPPER_L)
    b += path("M-60,1440 C200,1380 400,1520 600,1460 C800,1400 1000,1520 1260,1450", "none", "#5a7a8a", 10, 'opacity=".6"')
    for _ in range(36):
        b += pine(r.uniform(M, W - M), r.uniform(1300, 1700), r.uniform(120, 300), INK, SEPIA)
    b += canto(640, 680, 300, 1500, r, 1.6, 120, .55) + canto(640, 680, 960, 1500, r, 1.6, 120, .55)
    return b


def s20(r):  # Trajano, 101-106: la columna y la familia que sube al monte
    b = sky([(0, "#1e1a1a"), (.5, "#5a3a2c"), (.7, "#2a201c"), (1, INK)])
    for x in (700, 900, 1080):
        b += smoke(x, 1000, 700, r, True, 50)
        b += flame(x, 1000, 40, r)
    b += ridge(r, 1000, 30, 90, "#2a2220", SEPIA, 1.2)
    # la columna, a la izquierda, con su cinta en espiral
    b += rect(140, 360, 200, 1300, CHALK, f'stroke="{SEPIA}" stroke-width="1.6"') + rect(240, 360, 100, 1300, "url(#hi)", 'opacity=".4"')
    for k in range(22):
        y = 380 + k * 60
        b += path(f"M140,{y+30} L340,{y}", "none", SEPIA, 1.6)
        for j in range(5):
            b += figure(160 + j * 38, y + 24 - j * 6, 26, "walk", rim=None, fill=SEPIA, op=.8)
    b += rect(120, 330, 240, 32, CHALK) + rect(110, 1660, 260, 40, CHALK)
    b += mountain(860, 1700, 900, 760, "#2a2420", BONE, True)
    b += path("M1060,1700 C980,1560 900,1420 860,1240", "none", CHALK, 3, 'opacity=".5" stroke-dasharray="10 10"')
    for k, (x, y, h) in enumerate(((1010, 1600, 120), (960, 1500, 104), (920, 1410, 90), (890, 1320, 76))):
        b += figure(x, y, h, "walk", cloak=True, hair=True, flip=True)
    b += cofre(1010, 1560, 34, 20, lit=True)
    return b


def s21(r):  # Mil años de pastores: el cofre sobre la cuna, los pueblos que pasan
    b = sky([(0, "#1e222a"), (.6, "#4a4a4c"), (1, INK)])
    b += mountain(300, 900, 900, 500, "#2a2a2c", BONE, True, "h3")
    b += mountain(940, 900, 800, 560, "#262628", BONE, True, "h3")
    b += rect(-60, 900, W + 120, 300, "#26261e")
    for i in range(10):  # los que pasan por el valle: jinetes y más jinetes
        b += horse_rider(120 + i * 105, 1020 + (i % 3) * 10, .28, rim=SEPIA)
    b += path("M-60,1100 C300,1060 700,1120 1260,1080 L1260,1860 L-60,1860 Z", "#1a1812", SEPIA, 1.2)
    b += path("M140,1640 L140,1300 L560,1300 L560,1640 Z", "#2a2018", SEPIA, 1.4)
    b += path("M100,1300 L350,1160 L600,1300 Z", "#3a2a1c", SEPIA, 1.4)
    b += glow(350, 1460, 240, "gGold", .55)
    b += cradle(350, 1600, 180)
    b += cofre(350, 1440, 110, 60, lit=True)
    b += figure(480, 1640, 220, "seat", hair=True, veil=True, flip=True)
    b += notes(420, 1460, r, 14, 80)
    for k in range(9):
        b += sheep(700 + (k % 5) * 95 + r.uniform(-20, 20), 1500 + (k // 5) * 120, 60, r)
    b += figure(1020, 1700, 260, "stand", cloak=True, hair=True, flip=True)
    b += rect(1050, 1440, 4, 260, SEPIA)
    return b


def s22(r):  # Los cumanos: del este al oeste, con las siete campanillas
    b = sky([(0, "#1a1e28"), (.45, "#4a4a58"), (.6, "#d0a060"), (.66, "#3a2c24"), (1, INK)])
    b += glow(1000, 960, 280, "gGold", .55)
    b += ridge(r, 1000, 14, 120, "#2a2420", SEPIA, 1.2)
    for x, w in ((900, 150), (1060, 110)):  # al este, las cúpulas
        b += dome(x, 1000, w, VERD, lit=.4)
    b += ground(1080, "#241e18", SEPIA, 8)
    for i in range(9):  # la caravana hacia el oeste
        x = 900 - i * 95
        b += horse_rider(x, 1240 + i * 22, .5 + i * .03, rim=SEPIA)
        b += canto(x + 30, 1160 + i * 22, x + 130, 1140 + i * 22, r, 1.2, 10, .5)
    b += yurt(980, 1360, 170, 120)
    b += path("M-60,1500 C300,1470 800,1520 1260,1480 L1260,1860 L-60,1860 Z", "#16120e", SEPIA, 1.2)
    b += glow(400, 1640, 180, "gCop", .5)
    b += bells(400, 1560, 180, 7, 13)
    b += cradle(400, 1720, 150)
    b += figure(580, 1760, 260, "kneel", hair=True, veil=True, flip=True)
    return b


def s23(r):  # Kítezh, 1238: la ciudad se hunde en el lago; los dos primos se separan
    b = sky([(0, "#1a1c24"), (.5, "#4a4a52"), (.62, "#8a7a6a"), (.66, "#2a2a30"), (1, INK)])
    b += ridge(r, 950, 20, 90, NIGHT, SEPIA, 1.2)
    for i in range(7):  # los jinetes mongoles, sus caballos que no quieren entrar
        b += horse_rider(120 + i * 60, 940, .3, rim=SEPIA)
    b += water(980, "#2a3038")
    b += '<g opacity=".55">'
    for x, w, h in ((420, 90, 200), (560, 130, 300), (720, 110, 240)):
        b += onion_church(x, 1220, w, h, dome=COPPER, body=CHALK)
    b += "</g>"
    b += rect(0, 1010, W, 300, "#2a3038", 'opacity=".72"')
    b += rect(0, 1010, W, 300, "url(#hw)")
    for _ in range(10):
        b += f'<ellipse cx="{r.uniform(M,W-M):.0f}" cy="{r.uniform(990,1200):.0f}" rx="{r.uniform(120,280):.0f}" ry="18" fill="{BONE}" opacity=".14" filter="url(#blur)"/>'
    b += path("M-60,1440 C300,1400 800,1430 1260,1400 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.4)
    for _ in range(10):
        b += pine(r.uniform(M, 360), r.uniform(1440, 1560), r.uniform(200, 340))
    b += figure(360, 1700, 270, "walk", gown=True, hair=True, veil=True, flip=True)  # Dariá, con el mapa
    b += S.map_sheet(250, 1530, 90, 60, r, -10)
    b += horse_rider(860, 1720, 1.1)  # Tugor, hacia el oeste
    b += bell(890, 1560, 16)
    b += canto(360, 1520, 820, 1560, r, 1.8, 60, .7)
    return b


def s24(r):  # Basarab: Posada, 1330
    b = sky([(0, "#1e2228"), (.6, "#4a4c50"), (1, INK)])
    b += rect(380, 700, 440, 1200, "#1a1816")
    b += path("M-60,-60 L420,-60 C460,300 380,700 470,1000 C520,1200 440,1500 480,1860 L-60,1860 Z", "#2a2622", BONE, 2)
    b += path("M1260,-60 L780,-60 C740,300 820,700 730,1000 C680,1200 760,1500 720,1860 L1260,1860 Z", "#2a2622", BONE, 2)
    for side in (0, 1):
        b += path("M-60,-60 L420,-60 C460,300 380,700 470,1000 C520,1200 440,1500 480,1860 L-60,1860 Z" if side == 0 else
                  "M1260,-60 L780,-60 C740,300 820,700 730,1000 C680,1200 760,1500 720,1860 L1260,1860 Z", "url(#h1)", extra='opacity=".5"')
    for _ in range(14):
        b += pine(r.choice([r.uniform(M, 360), r.uniform(840, W - M)]), r.uniform(300, 900), r.uniform(80, 160))
    for x, y in ((380, 820), (420, 700), (820, 760), (790, 880)):  # los valacos arriba, en las paredes
        b += figure(x, y, 70, "stand", arm="raise", rim=SEPIA, flip=x > 600)
    for _ in range(12):
        x, y = r.uniform(480, 720), r.uniform(900, 1300)
        b += circle(x, y, r.uniform(8, 16), ASH, f'stroke="{BONE}" stroke-width="1"')
    for i in range(9):  # los caballeros del rey de Hungría, abajo, atrapados
        x = 540 + (i % 3) * 70
        y = 1300 + (i // 3) * 190
        b += horse_rider(x, y, .6 + (i // 3) * .2, rim=BONE)
    b += figure(300, 1100, 200, "stand", cloak=True, hair=True)
    b += rect(250, 900, 4, 200, SEPIA)
    b += path("M254,900 l60,14 l-60,14 Z", "#3a5a8a", SEPIA, 1)
    b += canto(300, 960, 300, 100, r, 1.8, 60, .6)
    return b


def s25(r):  # Mircea el Viejo: Nicópolis, 1396
    b = sky([(0, "#2a2620"), (.5, "#7a6248"), (.64, "#c8a06a"), (.7, "#3a2e24"), (1, INK)])
    b += glow(300, 960, 200, "gGold", .55)
    b += path("M640,1000 L700,600 L1260,560 L1260,1000 Z", "#3a3028", BONE, 1.6)
    for x in range(720, 1200, 60):
        b += rect(x, 560, 34, 50, "#3a3028", f'stroke="{SEPIA}" stroke-width="1"')
    b += minaret(980, 560, 34, 160)
    b += water(1000, "#2a3036")
    b += path("M-60,1180 C300,1150 800,1200 1260,1160 L1260,1860 L-60,1860 Z", "#1e1a14", SEPIA, 1.2)
    for i in range(6):  # las tiendas de los cruzados
        x = 120 + i * 120
        b += path(f"M{x},1260 L{x+50},1180 L{x+100},1260 Z", CHALK, SEPIA, 1.2)
        b += rect(x + 48, 1140, 3, 40, SEPIA) + path(f"M{x+51},1140 l30,8 l-30,8 Z", BLOOD)
    b += crowd(r, 30, 100, 1100, 1300, 1420, 60, 90, rim=SEPIA)
    b += figure(520, 1720, 330, "stand", cloak=True, hair=True)
    b += path("M500,1388 l5,-18 l5,12 l5,-16 l5,16 l5,-12 l5,18 Z", GOLD)  # corona
    b += canto(520, 1400, 800, 300, r, 1.8, 120, .6)
    return b


def s26(r):  # Dracul, 1431: Núremberg; la cadena del Dragón
    b = sky([(0, "#14120f"), (1, "#0d0b09")])
    b += rect(60, 200, 1080, 1400, "#2a241e", f'stroke="{SEPIA}" stroke-width="2"') + rect(60, 200, 1080, 1400, "url(#h3)")
    for x in (260, 600, 940):
        b += gothic_window(x, 980, 150, 560)
    b += dragon_badge(600, 330, 90)
    b += rect(60, 1400, 1080, 300, "#1a1612")
    for i in range(12):
        b += path(f"M60,{1400+i*30} L1140,{1400+i*30}", "none", SEPIA, .8, 'opacity=".3"')
    b += crowd(r, 14, 100, 300, 1360, 1420, 140, 170, rim=SEPIA)
    b += crowd(r, 14, 900, 1100, 1360, 1420, 140, 170, rim=SEPIA)
    b += figure(720, 1560, 360, "stand", cloak=True, hair=True, arm="reach", flip=True)
    b += path("M700,1166 l6,-22 l6,14 l6,-18 l6,18 l6,-14 l6,22 Z", GOLD)  # Segismundo
    b += figure(500, 1560, 250, "kneel", cloak=True, hair=True)
    b += glow(560, 1400, 90, "gGold", .7)
    b += path("M530,1395 Q560,1440 590,1395", "none", GOLD, 4)
    b += dragon_badge(560, 1445, 18)
    return b


def s27(r):  # Sighişoara, 1431: la madre le canta debajo de la placa y la campanilla
    b = sky([(0, "#0e1016"), (.6, "#1c1c22"), (1, INK)])
    b += stars(r, 110, 700) + moon(980, 260, 44)
    b += ridge(r, 1000, 40, 100, NIGHT, SEPIA, 1.2)
    b += path("M-60,1100 C200,950 500,880 700,900 C900,920 1100,1000 1260,1060 L1260,1860 L-60,1860 Z", "#1a1714", SEPIA, 1.4)
    b += clock_tower(640, 900, 110, 420, lit=True)
    for x, y, w, h in ((180, 1080, 140, 150), (330, 1000, 130, 160), (830, 960, 140, 170), (990, 1020, 150, 160)):
        b += house(x, y, w, h, 60, lit=r.random() < .5, rng=r)
    # la casa de la plaza y la ventana de arriba, abierta
    b += rect(220, 1140, 760, 560, "#2a241e", f'stroke="{SEPIA}" stroke-width="1.6"')
    b += path("M190,1140 L600,980 L1010,1140 Z", "#1a1612", SEPIA, 1.6)
    b += rect(330, 1210, 540, 360, "#3a2c20", f'stroke="{BONE}" stroke-width="2"')
    b += glow(600, 1400, 320, "gCop", .7)
    b += plate(600, 1270, 120, 70)
    b += bell(600, 1330, 18)
    b += cradle(600, 1540, 200)
    b += figure(780, 1570, 230, "seat", gown=True, hair=True, veil=True, flip=True)
    b += notes(640, 1380, r, 20, 110, COPPER_L)
    b += cofre(420, 1570, 90, 50, open_=True)
    for i in range(6):
        b += canto(600, 1280, 150 + i * 180, 120, r, 1.6, 160, .6)
    return b


def s28(r):  # Rehenes, 1442: uno se dobla, el otro no
    b = sky([(0, "#2a2420"), (.55, "#8a6a4a"), (.66, "#d0a868"), (.72, "#3a2e24"), (1, INK)])
    b += glow(600, 1000, 300, "gGold", .5)
    for x, w, h in ((200, 40, 420), (1000, 40, 420)):
        b += minaret(x, 1040, w, h)
    b += dome(600, 1040, 420, CHALK, line=SEPIA, lit=0, plates=False)
    b += rect(320, 1040, 560, 160, CHALK) + rect(600, 1040, 280, 160, "url(#hi)", 'opacity=".4"')
    for x in range(360, 860, 70):
        b += path(f"M{x},1200 L{x},1100 Q{x+25},1070 {x+50},1100 L{x+50},1200 Z", INK)
    b += path("M-60,1260 L1260,1260 L1260,1860 L-60,1860 Z", "#2a221c")
    for i in range(14):
        b += path(f"M-60,{1260+i*40} L1260,{1260+i*40}", "none", SEPIA, .8, 'opacity=".3"')
    b += figure(900, 1640, 380, "stand", cloak=True, hood=False, hair=True, flip=True)
    b += path("M866,1290 C870,1246 930,1246 934,1290 Z", CHALK, SEPIA, 1)  # turbante
    b += figure(580, 1680, 230, "kneel", hair=True)  # Radu se inclina
    b += figure(330, 1680, 320, "stand", hair=True)  # Vlad, de pie
    b += canto(330, 1390, 330, 600, r, 2.2, 60, .8)
    return b


def s29(r):  # El niño que no se doblaba: el bosque de estacas, y algo bajo el hielo
    b = sky([(0, "#2a1e1c"), (.45, "#6a3a2c"), (.58, "#a86a3a"), (.64, "#2a2220"), (1, INK)])
    b += glow(600, 940, 260, "gRed", .45)
    b += ridge(r, 960, 20, 100, "#2a1e1a", SEPIA, 1.2)
    b += stakes(r, 120, 1080, 1060, 60, 160, 160)
    b += ground(1080, "#1a1210", SEPIA, 6)
    # el río helado y, debajo, el canto que se mueve una vez
    b += path("M-60,1300 C300,1260 800,1330 1260,1280 L1260,1520 C800,1560 300,1500 -60,1540 Z", "#9aa4aa", BONE, 1.6, 'opacity=".75"')
    b += path("M-60,1300 C300,1260 800,1330 1260,1280 L1260,1520 C800,1560 300,1500 -60,1540 Z", "url(#hw)")
    for _ in range(8):
        x = r.uniform(M, W - M)
        b += path(f"M{f(x)},{f(r.uniform(1310,1500))} l{f(r.uniform(-60,60))},{f(r.uniform(-20,20))} l{f(r.uniform(-40,40))},{f(r.uniform(10,30))}",
                  "none", INK, 1.2, 'opacity=".6"')
    b += glow(560, 1420, 160, "gCop", .7)
    b += path("M200,1430 C380,1380 460,1470 560,1420 C680,1360 760,1460 980,1410", "none", CANTO, 4, 'opacity=".85" filter="url(#glow)"')
    b += path("M-60,1560 C300,1540 800,1570 1260,1540 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.4)
    b += figure(820, 1800, 380, "stand", cloak=True, hair=True, flip=True)
    return b


def s30(r):  # La puerta de cobre: 1476, el campo nevado; Yesenia, guiada, llega hasta él
    b = sky([(0, "#101418"), (.5, "#1c2228"), (1, INK)])
    b += stars(r, 100, 800)
    # la puerta: un arco de hilos dorados que se abre en el cielo
    for k in range(9):
        w = 300 + k * 22
        b += path(f"M{600-w},1260 L{600-w},{760-k*6} A{w},{w*.9} 0 0 1 {600+w},{760-k*6} L{600+w},1260",
                  "none", CANTO, 2 - k * .15, f'opacity="{.75-k*.07:.2f}" filter="url(#glow)"')
    b += ridge(r, 1180, 20, 100, NIGHT, SEPIA, 1.2)
    for _ in range(14):
        b += bare_tree(r.choice([r.uniform(M, 240), r.uniform(960, W - M)]), 1260, r.uniform(240, 420), r)
    b += snow_ground(1240)
    b += glow(600, 1450, 300, "gCop", .55)
    b += figure(600, 1470, 300, "lie", hair=True)
    b += figure(430, 1500, 200, "kneel", hair=True, veil=True)
    b += figure(880, 1560, 260, "stand", cloak=True, hair=True, flip=True)
    b += bell(840, 1380, 14)
    for i in range(7):  # las dos mitades del canto: del este y del oeste
        b += canto(-40, 900 + i * 60, 600, 1440, r, 1.6, 80, .6)
        b += canto(1240, 900 + i * 60, 600, 1440, r, 1.6, 80, .6)
    b += flakes(r, 110)
    return b


SCENES = [globals()["s%02d" % i] for i in range(31)]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    which = [int(a) for a in sys.argv[2:]] or range(31)
    for i in which:
        random.seed(3000 + i)
        rng = random.Random(i * 7919 + 53)
        (out / f"{i:02d}.svg").write_text(compose(SCENES[i](rng)), encoding="utf-8")
    print(f"{len(list(which))} láminas en {out}")


if __name__ == "__main__":
    main()
