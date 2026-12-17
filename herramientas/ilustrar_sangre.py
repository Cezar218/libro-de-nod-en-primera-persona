#!/usr/bin/env python3
"""Dibuja las 31 láminas de *La sangre de Set* como grabados vectoriales (SVG).

Uso: python3 herramientas/ilustrar_sangre.py CARPETA_SVG [NN ...]
Usa las mismas piezas que las láminas de *El primer hijo de la noche* (herramientas/ilustrar.py):
tinta negra, hueso, claroscuro, grano y marco. El acento rojo se cambia por cobre y verde de
óxido, el color de las cúpulas de Tartaria. herramientas/laminas_sangre.sh las pasa a JPG.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ilustrar as G  # noqa: E402
from ilustrar import (W, H, M, INK, NIGHT, DUSK, ASH, SEPIA, BONE, GOLD, BLOOD, RED,  # noqa: E402,F401
                      f, path, rect, circle, smooth, sky, glow, stars, moon, ridge, hatch_rect,
                      figure, flame, torch, smoke, pine, birch, house, onion_church, frame)

COPPER = "#b8733a"
COPPER_L = "#e8a868"
VERD = "#3f8f7a"
VERD_L = "#9ad8c2"
SNOW = "#d9d0bd"

EXTRA = f"""<radialGradient id="gCop"><stop offset="0" stop-color="{COPPER_L}" stop-opacity=".95"/><stop offset=".4" stop-color="{COPPER}" stop-opacity=".5"/><stop offset="1" stop-color="{COPPER}" stop-opacity="0"/></radialGradient>
<radialGradient id="gVerd"><stop offset="0" stop-color="{VERD_L}" stop-opacity=".85"/><stop offset=".4" stop-color="{VERD}" stop-opacity=".45"/><stop offset="1" stop-color="{VERD}" stop-opacity="0"/></radialGradient>
<pattern id="hc" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">
 <line x1="0" y1="0" x2="0" y2="9" stroke="{COPPER_L}" stroke-width="1.4" opacity=".6"/></pattern>
<pattern id="hv" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-30)">
 <line x1="0" y1="0" x2="0" y2="8" stroke="{VERD_L}" stroke-width="1.2" opacity=".5"/></pattern>
"""


def compose(body):
    d = G.defs().replace("</defs>", EXTRA + "</defs>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            + d + rect(0, 0, W, H, INK)
            + f'<g clip-path="url(#plate)"><g filter="url(#rough)">{body}</g>'
            + rect(0, 0, W, H, "url(#gVig)")
            + rect(0, 0, W, H, "#fff", 'filter="url(#grain)" opacity=".13" style="mix-blend-mode:overlay"')
            + "</g>" + frame() + "</svg>")


# ---------------------------------------------------------------- piezas nuevas
def dome(x, y, w, col=VERD, line=INK, lit=.55, g="gVerd", plates=True, base=True):
    """Cúpula de placas de cobre: media elipse con juntas de placas y halo."""
    h = w * .55
    out = [glow(x, y - h * .45, w * .95, g, lit)] if lit else []
    d = f"M{f(x-w/2)},{f(y)} A{f(w/2)},{f(h)} 0 0 1 {f(x+w/2)},{f(y)} Z"
    out.append(path(d, col, BONE, 1.6))
    out.append(f'<path d="M{f(x)},{f(y-h)} A{f(w/2)},{f(h)} 0 0 1 {f(x+w/2)},{f(y)} L{f(x)},{f(y)} Z" fill="url(#hi)" opacity=".45"/>')
    if plates:
        for t in (.25, .5, .72, .9):
            yy = y - h * t
            hw = w / 2 * math.sqrt(1 - t * t)
            out.append(path(f"M{f(x-hw)},{f(yy)} Q{f(x)},{f(yy+h*.06)} {f(x+hw)},{f(yy)}", "none", line, 1.2, 'opacity=".55"'))
        for k in (-3, -2, -1, 1, 2, 3):
            out.append(path(f"M{f(x+k*w/7)},{f(y)} Q{f(x+k*w/11)},{f(y-h*.75)} {f(x)},{f(y-h)}", "none", line, 1.1, 'opacity=".5"'))
    if base:
        out.append(rect(x - w / 2 - 8, y - 4, w + 16, 14, DUSK, f'stroke="{SEPIA}" stroke-width="1"'))
    return "".join(out)


def bell(x, y, s, col=COPPER, lit=True):
    out = [glow(x, y, s * 3, "gCop", .7)] if lit else []
    d = (f"M{f(x-s*.55)},{f(y+s*.45)} C{f(x-s*.5)},{f(y-s*.1)} {f(x-s*.45)},{f(y-s*.6)} {f(x)},{f(y-s*.62)}"
         f" C{f(x+s*.45)},{f(y-s*.6)} {f(x+s*.5)},{f(y-s*.1)} {f(x+s*.55)},{f(y+s*.45)} Z")
    return "".join(out) + path(d, col, BONE, 1.2)


def bare_tree(x, y, h, rng, fill=INK, rim=SEPIA, w=None):
    w = w or h * .035
    out = [path(f"M{f(x-w)},{f(y)} L{f(x-w*.35)},{f(y-h)} L{f(x+w*.35)},{f(y-h)} L{f(x+w)},{f(y)} Z", fill, rim, 1.2)]
    for _ in range(int(h / 70)):
        by = y - rng.uniform(h * .35, h * .95)
        side = rng.choice((-1, 1))
        ln = rng.uniform(h * .12, h * .3)
        out.append(path(f"M{f(x)},{f(by)} q{f(side*ln*.5)},-{f(ln*.2)} {f(side*ln)},-{f(ln*.6)}", "none", fill, 4))
        out.append(path(f"M{f(x)},{f(by)} q{f(side*ln*.5)},-{f(ln*.2)} {f(side*ln)},-{f(ln*.6)}", "none", rim, 1, 'opacity=".6"'))
    return "".join(out)


def snow_ground(y, op=1):
    d = f"M-60,{f(y)} C300,{f(y-20)} 800,{f(y+10)} 1260,{f(y-5)} L1260,1860 L-60,1860 Z"
    return path(d, SNOW, extra=f'opacity="{op}"') + path(d, "url(#hi)", extra='opacity=".3"')


def flakes(rng, n):
    return "".join(circle(rng.uniform(M, W - M), rng.uniform(M, H - M), rng.uniform(1, 3), BONE, 'opacity=".7"') for _ in range(n))


def horse_rider(x, y, s=1, spear=True, fill=INK, rim=SEPIA):
    k = s
    d = (f"M{f(x-60*k)},{f(y-60*k)} C{f(x-60*k)},{f(y-90*k)} {f(x+40*k)},{f(y-95*k)} {f(x+55*k)},{f(y-80*k)}"
         f" L{f(x+80*k)},{f(y-120*k)} L{f(x+92*k)},{f(y-110*k)} L{f(x+70*k)},{f(y-70*k)} C{f(x+70*k)},{f(y-55*k)}"
         f" {f(x+50*k)},{f(y-50*k)} {f(x+45*k)},{f(y-50*k)} L{f(x+48*k)},{f(y)} L{f(x+38*k)},{f(y)} L{f(x+32*k)},{f(y-48*k)}"
         f" L{f(x-38*k)},{f(y-48*k)} L{f(x-44*k)},{f(y)} L{f(x-54*k)},{f(y)} L{f(x-52*k)},{f(y-55*k)} Z")
    out = path(d, fill, rim, 1.3) + figure(x, y - 82 * k, 90 * k, "seat", cloak=True, rim=rim, fill=fill)
    if spear:
        out += rect(x + 22 * k, y - 260 * k, 3, 190 * k, rim)
    return out


def palisade(x0, x1, y, h, fill=INK, rim=SEPIA, step=26):
    out, x = [], x0
    while x < x1:
        out.append(path(f"M{f(x)},{f(y)} l0,-{f(h)} l{f(step/2)},-{f(step*.9)} l{f(step/2)},{f(step*.9)} l0,{f(h)} Z", fill, rim, 1.1))
        x += step
    return "".join(out)


def wooden_tower(x, y, w, h):
    return (rect(x - w / 2, y - h, w, h, INK, f'stroke="{SEPIA}" stroke-width="1.2"')
            + path(f"M{f(x-w/2-12)},{f(y-h)} L{f(x)},{f(y-h-w*.8)} L{f(x+w/2+12)},{f(y-h)} Z", INK, SEPIA, 1.2))


def crowd(rng, n, x0, x1, y0, y1, hmin, hmax, rim=SEPIA, fill=INK):
    out = []
    pts = sorted((rng.uniform(x0, x1), rng.uniform(y0, y1)) for _ in range(n))
    for x, y in sorted(pts, key=lambda p: p[1]):
        t = (y - y0) / max(1, (y1 - y0))
        out.append(figure(x, y, hmin + (hmax - hmin) * t, rng.choice(["stand", "stand", "walk"]),
                          cloak=rng.random() < .4, hair=rng.random() < .5, rim=rim, fill=fill, flip=rng.random() < .5))
    return "".join(out)


def scroll_shelves(x, y, w, h, rng, rows=7):
    out = [rect(x, y, w, h, NIGHT, f'stroke="{SEPIA}" stroke-width="1.2"')]
    rh = h / rows
    cols = [COPPER, VERD, BONE, "#8e5a3a", SEPIA, GOLD]
    for i in range(rows):
        yy = y + i * rh
        out.append(rect(x, yy + rh - 6, w, 6, DUSK))
        cx = x + 6
        while cx < x + w - 14:
            r = rng.uniform(6, 10)
            out.append(circle(cx + r, yy + rh - 6 - r, r, BONE, f'stroke="{INK}" stroke-width="1" opacity="{rng.uniform(.55,.95):.2f}"'))
            out.append(rect(cx + r - 1.5, yy + rh - 6 - 2 * r, 3, 2 * r, rng.choice(cols), 'opacity=".9"'))
            cx += 2 * r + rng.uniform(1, 5)
    return "".join(out)


def map_sheet(x, y, w, h, rng, rot=0, lines=VERD):
    out = [f'<g transform="rotate({rot} {f(x+w/2)} {f(y+h/2)})">',
           rect(x, y, w, h, BONE, f'stroke="{SEPIA}" stroke-width="1.2"')]
    for _ in range(4):
        pts = [(x + rng.uniform(.05, .95) * w, y + rng.uniform(.1, .9) * h) for _ in range(4)]
        out.append(path(smooth(pts), "none", SEPIA, 1.4, 'opacity=".8"'))
    pts = [(x + w * t, y + h * (.5 + .3 * math.sin(t * 7 + rng.random()))) for t in (.05, .3, .55, .8, .95)]
    out.append(path(smooth(pts), "none", lines, 2))
    for _ in range(5):
        out.append(circle(x + rng.uniform(.1, .9) * w, y + rng.uniform(.1, .9) * h, 3, COPPER))
    out.append("</g>")
    return "".join(out)


def kremlin_wall(x0, x1, y, h, fill=BONE):
    out = [rect(x0, y - h, x1 - x0, h, fill), rect(x0, y - h, x1 - x0, h, "url(#hi)", 'opacity=".3"')]
    x = x0
    while x < x1:
        out.append(rect(x, y - h - 14, 14, 14, fill))
        x += 28
    return "".join(out)


def minaret(x, y, w, h, fill=BONE):
    return (rect(x - w / 2, y - h, w, h, fill) + rect(x, y - h, w / 2, h, "url(#hi)")
            + path(f"M{f(x-w*.8)},{f(y-h)} L{f(x)},{f(y-h-w*2.2)} L{f(x+w*.8)},{f(y-h)} Z", fill)
            + rect(x - w * .8, y - h * .62, w * 1.6, 8, fill))


def boat(x, y, w, fill=INK, rim=SEPIA):
    return path(f"M{f(x-w/2)},{f(y-18)} L{f(x+w/2)},{f(y-18)} L{f(x+w/2-22)},{f(y)} L{f(x-w/2+22)},{f(y)} Z", fill, rim, 1.3)


def building(x, y, w, h, floors=3, wins=6, fill=DUSK, lit=None, rng=None):
    out = [hatch_rect(x, y - h, w, h, fill, "h3"), rect(x, y - h, w, h, "none", f'stroke="{BONE}" stroke-width="1.4" opacity=".7"')]
    for fl in range(floors):
        for k in range(wins):
            wx = x + (k + .5) * w / wins - 9
            wy = y - h + (fl + .3) * h / floors
            col = lit if (lit and rng and rng.random() < .5) else INK
            out.append(rect(wx, wy, 18, h / floors * .45, col, f'stroke="{SEPIA}" stroke-width=".8"'))
    return "".join(out)


def stakes(rng, x0, x1, y, hmin, hmax, n, rim=SEPIA):
    """Palos lejanos, sin nada en ellos: el bosque visto desde lejos."""
    out = []
    for _ in range(n):
        x = rng.uniform(x0, x1)
        hh = rng.uniform(hmin, hmax)
        out.append(rect(x, y - hh, 2.4, hh, INK, f'stroke="{rim}" stroke-width=".5"'))
    return "".join(out)


# ---------------------------------------------------------------- escenas
def s00(r):  # Portada interior: la cúpula bajo la nieve
    b = sky([(0, "#0f1418"), (.55, "#182026"), (1, INK)])
    b += stars(r, 120, 700)
    b += ridge(r, 900, 30, 90, NIGHT, SEPIA, 1.3, "h3")
    for _ in range(26):
        b += pine(r.uniform(M, W - M), 1000 + r.uniform(-20, 30), r.uniform(160, 300), INK, SEPIA)
    b += snow_ground(1080)
    b += dome(600, 1330, 760, VERD, lit=.75)
    b += path("M180,1330 C300,1180 450,1120 600,1110 C760,1112 900,1190 1020,1330 Z", SNOW, extra='opacity=".85"')
    for i in range(9):
        x = 270 + i * 80
        b += path(f"M{x},{1330 - 40 - abs(4-i)*20} l3,40", "none", VERD_L, 2.5, 'opacity=".9" filter="url(#glow)"')
    b += snow_ground(1420)
    b += figure(600, 1600, 170, "stand", cloak=True, hair=True)
    b += flakes(r, 120)
    return b


def s01(r):  # El bosque de estacas: en la nieve, junto al hayedo
    b = sky([(0, "#1a1c22"), (.45, "#4a3a35"), (.58, "#8a5a3a"), (.66, "#2a2220"), (1, INK)])
    b += glow(900, 980, 240, "gGold", .5)
    b += snow_ground(1000, .9)
    for i in range(7):
        b += horse_rider(760 + i * 55, 1010 + (i % 2) * 6, .28, rim=SEPIA)
    for x in (90, 190, 280, 1020, 1120):
        b += bare_tree(x, 1720, r.uniform(1100, 1500), r, w=r.uniform(26, 40))
    b += snow_ground(1350)
    b += glow(560, 1430, 260, "gCop", .55)
    b += figure(560, 1470, 300, "lie", hair=True)
    b += figure(410, 1480, 190, "kneel", hair=True, veil=True)
    b += figure(760, 1490, 230, "kneel", cloak=True, hair=True, flip=True)
    b += path("M719,1356 C722,1326 756,1324 760,1356 Z", COPPER, BONE, 1)  # gorro de zorro de Matvéi
    b += flakes(r, 90)
    return b


def s02(r):  # El aire de cobre: la habitación redonda
    b = sky([(0, "#1d2226"), (1, "#121416")])
    b += path("M60,700 A540,520 0 0 1 1140,700 L1140,1800 L60,1800 Z", "#2a2d2c", SEPIA, 2)
    b += path("M60,700 A540,520 0 0 1 1140,700", "none", VERD, 6, 'opacity=".6"')
    for k in range(-4, 5):
        b += path(f"M{600+k*120},700 Q{600+k*60},300 600,180", "none", SEPIA, 1.2, 'opacity=".5"')
    b += glow(600, 420, 300, "gBlue", .7) + circle(600, 420, 60, "#bfe6f5") + rect(598, 180, 4, 180, SEPIA)
    b += rect(150, 1300, 640, 110, "#3b2e22", f'stroke="{SEPIA}" stroke-width="1.5"')
    b += path("M170,1300 C300,1240 600,1250 770,1300 Z", "#5a4636", BONE, 1.2)
    b += figure(260, 1290, 230, "lie", hair=True)
    b += figure(930, 1420, 300, "seat", cloak=True, hair=True, flip=True)
    b += bell(860, 1210, 30)
    b += path("M-60,1520 L1260,1520 L1260,1860 L-60,1860 Z", "#1a1613")
    return b


def s03(r):  # La mujer que dibuja: la casa de los mapas
    b = sky([(0, "#1a1712"), (1, "#120f0c")])
    b += path("M60,560 A540,460 0 0 1 1140,560", "#3a2a1e", SEPIA, 2)
    b += path("M60,560 A540,460 0 0 1 1140,560 L1140,620 L60,620 Z", "#3a2a1e")
    for k in range(-4, 5):
        b += path(f"M{600+k*120},560 Q{600+k*60},250 600,110", "none", INK, 1.4, 'opacity=".5"')
    b += scroll_shelves(80, 620, 300, 900, r) + scroll_shelves(820, 620, 300, 900, r)
    b += scroll_shelves(400, 620, 400, 380, r, rows=3)
    b += glow(600, 1180, 380, "gGold", .45)
    b += path("M140,1300 L1060,1300 L1110,1380 L90,1380 Z", "#4a3524", BONE, 1.4)
    b += rect(110, 1380, 980, 30, "#2a1e14")
    b += map_sheet(220, 1250, 260, 110, r, -4) + map_sheet(700, 1255, 280, 110, r, 3)
    b += map_sheet(480, 1262, 220, 100, r, 1, COPPER)
    b += figure(600, 1300, 330, "seat", gown=True, hair=True)
    b += rect(560, 1170, 90, 8, BONE)  # pluma y brazos sobre la mesa
    b += path("M-60,1410 L1260,1410 L1260,1860 L-60,1860 Z", INK)
    return b


def s04(r):  # Por qué a él: el consejo bajo la Mayor
    b = sky([(0, "#0f1513"), (1, INK)])
    b += dome(600, 900, 1250, VERD, lit=.5, base=False)
    for i in range(5):
        y = 1050 + i * 90
        b += path(f"M{f(80+i*20)},{f(y)} Q600,{f(y+120)} {f(1120-i*20)},{f(y)}", "none", SEPIA, 2, 'opacity=".7"')
        for k in range(13):
            t = k / 12
            x = 120 + i * 20 + t * (960 - i * 40)
            yy = y + 120 * 4 * t * (1 - t) * .5 - 4
            b += figure(x, yy, 70 + i * 8, "seat", hair=True, rim=SEPIA, op=.85)
    b += glow(600, 1560, 220, "gVerd", .5)
    b += figure(600, 1600, 200, "seat", gown=True, hair=True, veil=True)
    b += figure(600, 1770, 300, "stand", cloak=True, hair=True, flip=True)
    return b


def s05(r):  # Kítezh bajo el agua: el lago al amanecer
    b = sky([(0, "#2a2e36"), (.5, "#6a6570"), (.62, "#b8a28a"), (.64, "#3a3a40"), (1, INK)])
    b += ridge(r, 1020, 25, 70, NIGHT, SEPIA, 1.2)
    for _ in range(30):
        b += pine(r.uniform(M, W - M), 1050, r.uniform(90, 200), INK, SEPIA)
    b += rect(0, 1050, W, 900, "#3d4048") + rect(0, 1050, W, 900, "url(#hw)")
    b += '<g transform="translate(0,2130) scale(1,-1)" opacity=".28">'
    for x, w, h in ((330, 110, 260), (480, 150, 360), (650, 170, 440), (830, 140, 320)):
        b += onion_church(x, 1050, w, h)
    b += "</g>"
    for _ in range(12):
        b += f'<ellipse cx="{r.uniform(M,W-M):.0f}" cy="{r.uniform(1000,1250):.0f}" rx="{r.uniform(150,320):.0f}" ry="20" fill="{BONE}" opacity=".16" filter="url(#blur)"/>'
    b += path("M-60,1560 C300,1530 700,1550 1260,1520 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.5)
    b += figure(470, 1560, 260, "stand", cloak=True, hair=True)
    b += figure(600, 1555, 240, "stand", gown=True, hair=True)
    return b


def s06(r):  # Kazán, 1552
    b = sky([(0, "#1d1a1c"), (.5, "#4a3328"), (.7, "#2a201b"), (1, INK)])
    b += smoke(520, 900, 700, r, True, 60) + smoke(760, 920, 600, r, True, 50)
    b += kremlin_wall(150, 1050, 1000, 140)
    for x, w, h in ((260, 40, 300), (420, 50, 380), (700, 46, 340), (900, 40, 280)):
        b += minaret(x, 860, w, h)
    b += path("M540,1000 L600,860 L650,1000 Z", INK)  # la brecha
    b += flame(600, 1000, 50, r)
    b += ridge(r, 1180, 20, 80, NIGHT, SEPIA, 1.4)
    b += crowd(r, 70, 100, 1100, 1200, 1350, 50, 90)
    for x in (250, 480, 820, 1000):
        b += rect(x, 1050, 3, 180, SEPIA) + path(f"M{x+3},1050 l70,15 l-70,15 Z", "#6a2a22", SEPIA, 1)
    b += path("M-60,1440 C300,1400 800,1420 1260,1400 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.4)
    b += figure(480, 1700, 300, "stand", cloak=True, hair=True)
    b += path("M462,1395 l6,-22 l6,14 l6,-18 l6,18 l6,-14 l6,22 Z", GOLD)  # corona del zar joven
    b += figure(640, 1720, 380, "stand", cloak=True, hood=True, rim=VERD_L, op=.75)
    return b


def s07(r):  # Yermak, 1582
    b = sky([(0, "#2a2c30"), (.6, "#4a4c50"), (1, INK)])
    b += path("M760,1000 L760,620 C850,600 980,610 1200,640 L1200,1000 Z", DUSK, SEPIA, 1.5)
    b += palisade(800, 1150, 640, 70)
    b += path("M760,640 C820,720 900,820 1000,900 C1080,950 1150,960 1200,970 L1200,640 Z", "#3a2a1c", extra='opacity=".9"')
    b += path("M760,640 C820,720 900,820 1000,900 C1080,950 1150,960 1200,970", "none", SEPIA, 2)
    b += rect(0, 1000, W, 900, "#33363c") + rect(0, 1000, W, 900, "url(#hw)")
    for i, (x, y) in enumerate(((300, 1150), (560, 1240), (240, 1400), (700, 1450))):
        b += boat(x, y, 260)
        for k in range(4):
            b += figure(x - 90 + k * 55, y - 18, 70, "seat", hair=True, rim=SEPIA)
    b += figure(560, 1222, 150, "stand", cloak=True, hair=True)
    return b


def s08(r):  # El precio de la piel: el ostrog
    b = sky([(0, "#161a20"), (.6, "#262a30"), (1, INK)])
    b += stars(r, 70, 600) + moon(900, 300, 50)
    b += snow_ground(1000)
    b += palisade(220, 980, 1050, 150)
    for x in (220, 980):
        b += wooden_tower(x, 1050, 70, 220)
    b += onion_church(600, 880, 80, 120, dome=SEPIA, body=DUSK)
    b += path("M300,1420 L620,1420 L600,1470 L320,1470 Z", INK, SEPIA, 1.3)
    for i in range(10):
        b += path(f"M{330+i*26},1420 q12,-40 24,0", "#3a2418", SEPIA, 1)
    for _ in range(40):
        b += pine(r.choice([r.uniform(M, 200), r.uniform(1000, W - M)]), r.uniform(1150, 1700), r.uniform(200, 420))
    b += figure(950, 1640, 260, "stand", cloak=True, hair=True, flip=True)
    b += flakes(r, 80)
    return b


def s09(r):  # La Smuta: la hambruna
    b = sky([(0, "#4a4a48"), (.5, "#8a8478"), (1, "#3a3630")])
    b += circle(320, 420, 60, "#e8e2d0", 'opacity=".6"')
    b += ridge(r, 1000, 15, 90, "#6a6458", SEPIA, 1)
    b += rect(0, 1000, W, 900, "#bdb5a4") + rect(0, 1000, W, 900, "url(#hi)", 'opacity=".25"')
    for i in range(14):
        y = 1040 + i * 50
        b += path(f"M-60,{y} L1260,{y+8}", "none", SEPIA, 1, 'opacity=".4"')
    b += smoke(1000, 990, 500, r, True, 40, INK)
    b += flame(1000, 990, 30, r)
    for x in (120, 230, 330):
        b += house(x, 1080, 80, 70, 40)
    for i in range(12):
        b += figure(380 + i * 52, 1130 - i * 9, 110 - i * 5, "walk", cloak=True, hood=i % 3 == 0, hair=True, rim=SEPIA)
    return b


def s10(r):  # El general sin ejército
    b = sky([(0, "#0f1513"), (1, INK)])
    b += dome(600, 900, 1250, VERD, lit=.35, base=False)
    for i in range(4):
        y = 1080 + i * 100
        b += path(f"M{f(80+i*20)},{f(y)} Q600,{f(y+120)} {f(1120-i*20)},{f(y)}", "none", SEPIA, 2, 'opacity=".6"')
        for k in range(11):
            t = k / 10
            x = 120 + i * 20 + t * (960 - i * 40)
            yy = y + 120 * 4 * t * (1 - t) * .5 - 4
            b += figure(x, yy, 80 + i * 8, "seat", rim=SEPIA, op=.35)
    b += glow(600, 1650, 200, "gCop", .5)
    b += figure(600, 1700, 330, "stand", cloak=True, hair=True)
    return b


def s11(r):  # La primera estaca: Lukomoria
    b = sky([(0, "#0c1014"), (.6, "#1a1e24"), (1, INK)])
    b += stars(r, 80, 600)
    for _ in range(18):
        b += pine(r.uniform(M, W - M), 900, r.uniform(120, 260))
    for x, w in ((260, 200), (520, 260), (820, 220)):
        b += dome(x, 920, w, VERD, lit=.4)
    b += snow_ground(960)
    b += rect(0, 1150, W, 200, "#9aa0a4", 'opacity=".6"') + rect(0, 1150, W, 200, "url(#hw)")
    for i in range(9):
        x = 300 + i * 80
        b += figure(x, 1520 + (i % 2) * 10, 160, "stand", cloak=True, rim=SEPIA, flip=True)
        b += rect(x - 30, 1400 + (i % 2) * 10, 60, 4, SEPIA, f'transform="rotate(-20 {x} 1410)"')
    b += figure(560, 1110, 210, "stand", cloak=True, hair=True)
    b += flakes(r, 60)
    return b


def s12(r):  # Nérchinsk, 1689
    b = sky([(0, "#2a3038"), (.6, "#6a6a6a"), (1, INK)])
    b += ridge(r, 900, 50, 120, DUSK, SEPIA, 1.4, "h3")
    b += rect(0, 1040, W, 120, "#4a5058") + rect(0, 1040, W, 120, "url(#hw)")
    b += ridge(r, 1180, 10, 100, "#2b2a26", SEPIA, 1.2)
    for x in (200, 360, 840, 1000):
        b += path(f"M{x-70},1250 L{x},1120 L{x+70},1250 Z", BONE, SEPIA, 1.2) + rect(x - 4, 1090, 3, 40, SEPIA)
    b += rect(420, 1270, 360, 20, "#5a4636", f'stroke="{SEPIA}" stroke-width="1"')
    b += map_sheet(470, 1235, 260, 40, r, 0)
    for k, x in enumerate((440, 500, 560)):
        b += figure(x, 1330, 160, "stand", cloak=True, hair=True, rim=SEPIA)
    for k, x in enumerate((640, 700, 760)):
        b += figure(x, 1330, 160, "stand", gown=True, hair=k != 1, hood=k == 1, rim=SEPIA, flip=True)
    b += path("M-60,1500 C200,1420 400,1400 600,1450 L600,1860 L-60,1860 Z", INK, SEPIA, 1.4)
    b += figure(240, 1460, 140, "stand", cloak=True, hair=True)
    b += figure(300, 1462, 130, "stand", gown=True, hair=True)
    return b


def s13(r):  # Pedro el Grande: los cañones de campana
    b = sky([(0, "#1a1410"), (1, "#0e0b09")])
    b += glow(300, 1150, 360, "gCop", .8) + flame(300, 1180, 80, r)
    b += path("M180,1180 L420,1180 L400,1260 L200,1260 Z", DUSK, SEPIA, 1.3)
    for x, y, s in ((680, 1350, 1), (900, 1400, .9)):
        b += bell(x, y - 40, 90 * s, COPPER, lit=False)
    for x, y in ((560, 1560), (820, 1600)):
        b += rect(x - 160, y - 40, 300, 50, "#3a2e26", f'stroke="{COPPER_L}" stroke-width="1.5"')
        b += circle(x - 100, y + 20, 40, INK, f'stroke="{SEPIA}" stroke-width="2"')
        b += circle(x + 80, y + 20, 40, INK, f'stroke="{SEPIA}" stroke-width="2"')
    b += figure(520, 1330, 560, "stand", arm="fwd", cloak=True, hair=True)
    b += figure(1050, 1300, 230, "stand", cloak=True, hair=True, flip=True, op=.85)
    return b


def s14(r):  # La ciudad sobre el pantano
    b = sky([(0, "#3a3e44"), (.6, "#8a8a88"), (1, "#4a4c4e")])
    for _ in range(8):
        b += f'<ellipse cx="{r.uniform(M,W-M):.0f}" cy="{r.uniform(700,1100):.0f}" rx="{r.uniform(200,380):.0f}" ry="30" fill="{BONE}" opacity=".2" filter="url(#blur)"/>'
    b += building(120, 1000, 380, 220, 3, 8, rng=r)
    b += hatch_rect(600, 840, 260, 160, DUSK, "h1") + rect(718, 600, 24, 240, DUSK) + path("M718,600 L730,430 L742,600 Z", GOLD)
    for i in range(24):
        b += rect(880 + i * 12, 940, 4, 60, INK)
    b += rect(0, 1000, W, 900, "#4a5050") + rect(0, 1000, W, 900, "url(#hw)")
    b += '<g opacity=".55">' + dome(600, 1480, 560, VERD, lit=.6) + "</g>"
    b += rect(0, 1000, W, 900, "#4a5050", 'opacity=".35"')
    return b


def s15(r):  # La Gran Expedición del Norte
    b = sky([(0, "#0a1012"), (.6, "#121a1c"), (1, INK)])
    for k in range(5):
        pts = [(x, 300 + k * 40 + 80 * math.sin(x / 180 + k)) for x in range(-60, 1300, 120)]
        b += path(smooth(pts), "none", VERD_L, 18 - k * 3, f'opacity="{.18-k*.025:.2f}" filter="url(#blur)"')
    b += stars(r, 80, 700)
    b += snow_ground(950)
    for i in range(8):
        x = 120 + i * 120
        b += path(f"M{x-40},{960-i*4} L{x+40},{960-i*4} L{x+30},{975-i*4} L{x-30},{975-i*4} Z", INK, SEPIA, 1)
        b += figure(x - 10, 960 - i * 4, 60, "walk", cloak=True, rim=SEPIA, flip=True)
    for _ in range(14):
        b += pine(r.uniform(M, W - M), 1000 + r.uniform(0, 80), r.uniform(150, 260))
    b += rect(560, 1150, 700, 500, DUSK, f'stroke="{SEPIA}" stroke-width="1.4"') + rect(560, 1150, 700, 500, "url(#h3)")
    for i in range(5):
        b += path(f"M{620+i*120},1650 l0,-260 a40,40 0 0 1 80,0 l0,260 Z", INK, SEPIA, 1)
    b += moon(300, 1200, 45)
    b += figure(420, 1700, 340, "stand", gown=True, hood=True, rim=BONE)
    return b


def s16(r):  # Yesenia en la Academia
    b = sky([(0, "#14110d"), (1, "#0e0b08")])
    b += rect(700, 300, 360, 520, "#2a3440", f'stroke="{SEPIA}" stroke-width="3"')
    b += rect(700, 640, 360, 180, "#c9c4b4", 'opacity=".5"')
    b += building(720, 640, 320, 150, 2, 6)
    b += rect(868, 400, 24, 100, DUSK) + circle(880, 380, 34, "none", f'stroke="{GOLD}" stroke-width="3"')
    b += path("M846,380 L914,380 M880,346 L880,414", "none", GOLD, 2)
    b += rect(876, 300, 8, 520, SEPIA) + rect(700, 556, 360, 8, SEPIA)
    b += glow(450, 1150, 300, "gGold", .7) + torch(300, 1200, r, 40)
    b += rect(140, 1200, 760, 40, "#4a3524", f'stroke="{SEPIA}" stroke-width="1.3"')
    b += rect(380, 1170, 260, 30, COPPER, f'stroke="{COPPER_L}" stroke-width="1.5"') + rect(380, 1170, 260, 30, "url(#hc)")
    b += figure(520, 1200, 320, "seat", gown=True, hair=True, veil=True)
    b += path("M-60,1240 L1260,1240 L1260,1860 L-60,1860 Z", INK)
    return b


def s17(r):  # La traición: la mesa vacía
    b = sky([(0, "#121418"), (1, INK)])
    b += rect(620, 260, 440, 680, "#1a2230", f'stroke="{SEPIA}" stroke-width="3"')
    b += path("M620,260 L520,300 L520,980 L620,940 Z", "#2a2a2a", SEPIA, 2)
    b += rect(560, 940, 540, 22, SNOW)
    for _ in range(40):
        b += circle(r.uniform(640, 1040), r.uniform(280, 920), r.uniform(1, 2.5), BONE, 'opacity=".7"')
    b += glow(420, 1200, 240, "gGold", .4) + torch(220, 1220, r, 30)
    b += rect(120, 1220, 820, 40, "#3a2a1c", f'stroke="{SEPIA}" stroke-width="1.3"')
    b += map_sheet(330, 1150, 380, 110, r, -2, VERD)
    b += path("M600,1180 Q640,1160 690,1170", "none", INK, 4)
    b += rect(700, 1230, 4, 30, INK) + circle(702, 1262, 4, INK)
    b += rect(820, 1060, 160, 18, DUSK, f'stroke="{SEPIA}" stroke-width="1"') + rect(840, 980, 120, 80, DUSK, f'stroke="{SEPIA}" stroke-width="1"')
    b += path("M860,1000 C860,960 940,960 940,1000 L930,1030 L870,1030 Z", BONE, SEPIA, 1)  # la cofia
    b += path("M-60,1260 L1260,1260 L1260,1860 L-60,1860 Z", INK)
    return b


def s18(r):  # La Britannica, 1771
    b = sky([(0, "#1a1c20"), (1, INK)])
    b += rect(760, 300, 320, 520, "#262c34", f'stroke="{SEPIA}" stroke-width="3"')
    for _ in range(50):
        x = r.uniform(770, 1070)
        b += path(f"M{f(x)},{f(r.uniform(310,780))} l-6,30", "none", BONE, 1, 'opacity=".4"')
    b += rect(200, 700, 420, 60, "#3a2e24", f'stroke="{SEPIA}" stroke-width="1.5"')
    b += rect(390, 500, 40, 220, DUSK, f'stroke="{SEPIA}" stroke-width="1.2"') + rect(260, 480, 300, 40, DUSK, f'stroke="{SEPIA}" stroke-width="1.2"')
    b += rect(120, 1050, 900, 40, "#3a2a1c", f'stroke="{SEPIA}" stroke-width="1.3"')
    b += glow(480, 980, 300, "gGold", .6)
    b += rect(250, 900, 230, 150, BONE, f'stroke="{SEPIA}" stroke-width="1.4"') + rect(480, 900, 230, 150, BONE, f'stroke="{SEPIA}" stroke-width="1.4"')
    pts = [(270, 980), (330, 940), (420, 960), (470, 930), (560, 950), (650, 920), (700, 960)]
    b += path(smooth(pts), "none", SEPIA, 2) + path("M300,1010 L690,1000", "none", SEPIA, 1.4)
    b += rect(470, 910, 20, 130, VERD, 'opacity=".4"')
    b += figure(880, 1500, 480, "stand", cloak=True, hair=True, flip=True)
    return b


def s19(r):  # Pugachov
    b = sky([(0, "#0e1014"), (.6, "#1c1e22"), (1, INK)])
    b += stars(r, 60, 600)
    b += snow_ground(980)
    b += '<g opacity=".7">' + dome(980, 1000, 200, VERD, lit=.35) + "</g>"
    b += path("M860,1000 C930,930 1040,930 1100,1000 Z", "#3a2a1c", extra='opacity=".85"')
    for i in range(28):
        x = 120 + i * 30
        y = 1250 + (i % 3) * 30
        b += horse_rider(x, y, .45, rim=SEPIA)
        if i % 4 == 0:
            b += torch(x + 14, y - 80, r, 30)
    b += horse_rider(160, 1450, 1.0, rim=BONE)
    b += path("M100,1350 C60,1400 60,1440 90,1450 L160,1440 Z", "#6a2a22", BONE, 1)
    b += flakes(r, 60)
    return b


def s20(r):  # Moscú arde, 1812
    b = sky([(0, "#1a0a08"), (.4, "#5a1a10"), (.7, "#a04020"), (1, "#2a0e08")])
    for x in (150, 380, 640, 900, 1080):
        b += flame(x, 980, r.uniform(80, 130), r) + smoke(x, 900, 600, r, True, 50, INK)
    for x, w, h in ((260, 100, 300), (560, 140, 420), (860, 110, 320)):
        b += onion_church(x, 1000, w, h, dome=INK, body="#2a120c")
    b += path("M-60,1000 L1260,1000 L1260,1860 L-60,1860 Z", "#140a08")
    b += rect(-10, 1000, 330, 860, "#2a1a14", f'stroke="{SEPIA}" stroke-width="1.5"')
    b += rect(880, 1000, 330, 860, "#2a1a14", f'stroke="{SEPIA}" stroke-width="1.5"')
    for x, y, s in ((470, 1620, 120), (720, 1680, 140)):
        b += bell(x, y, s, COPPER, lit=True)
        b += path(f"M{x-s*.8},{y+s*.5} L{x+s*.8},{y+s*.5} L{x+s*.7},{y+s*.7} L{x-s*.7},{y+s*.7} Z", "#4a3020", SEPIA, 1)
    b += figure(380, 1400, 300, "stand", cloak=True, hair=True, veil=True)
    b += figure(820, 1400, 320, "stand", cloak=True, hair=True, flip=True)
    return b


def s21(r):  # Las ventanas enterradas
    b = sky([(0, "#2a2c30"), (.5, "#4a4a4a"), (1, "#2a2a2a")])
    b += building(120, 800, 960, 420, 3, 7)
    b += rect(-60, 800, 1320, 30, "#5a5650")
    for k in range(7):
        x = 120 + (k + .5) * 960 / 7 - 30
        b += rect(x, 790, 60, 40, INK, f'stroke="{SEPIA}" stroke-width="1"')
    b += rect(-60, 830, 1320, 1100, "#2a2420") + rect(-60, 830, 1320, 1100, "url(#h3)")
    for k in range(6):
        b += path(f"M-60,{900+k*40} C300,{890+k*40} 800,{910+k*40} 1260,{900+k*40}", "none", SEPIA, 1, 'opacity=".5"')
    b += building(200, 1500, 800, 300, 2, 6, fill="#1a1614")
    b += path("M100,1500 L1100,1500", "none", BONE, 2, 'opacity=".6"')
    b += dome(1050, 1500, 180, VERD, lit=.45)
    b += figure(300, 1500, 150, "walk", cloak=True, hair=True, op=.9)
    return b


def s22(r):  # Los huérfanos: la cantora
    b = sky([(0, "#14120f"), (1, "#0c0a08")])
    for k in range(3):
        b += rect(160 + k * 340, 300, 200, 420, "#1e2430", f'stroke="{SEPIA}" stroke-width="2"')
        b += moon(260 + k * 340, 420, 22) if k == 1 else ""
    b += path("M-60,1000 L1260,1000 L1260,1860 L-60,1860 Z", "#1a1612")
    for row in range(3):
        for k in range(5):
            x = 110 + k * 210 + (row % 2) * 40
            y = 1080 + row * 210
            b += rect(x, y, 150, 60, "#3a2e24", f'stroke="{SEPIA}" stroke-width="1.2"')
            b += path(f"M{x},{y} L{x},{y+90} M{x+150},{y} L{x+150},{y+90}", "none", SEPIA, 2)
            b += path(f"M{x+20},{y} C{x+40},{y-24} {x+110},{y-24} {x+130},{y} Z", BONE, SEPIA, 1, 'opacity=".8"')
    b += glow(600, 1560, 260, "gCop", .65)
    b += figure(600, 1700, 260, "hunch", hair=True, veil=True)
    return b


def s23(r):  # La coronación, 1896: el campo de Jodynka
    b = sky([(0, "#5a5a60"), (.5, "#b0a898"), (1, "#5a5048")])
    b += rect(0, 820, W, 1100, "#8a7a64") + rect(0, 820, W, 1100, "url(#h3)")
    for x in (180, 360, 540, 720, 900, 1080):
        b += path(f"M{x-60},900 L{x},820 L{x+60},900 Z", BONE, SEPIA, 1.2)
    b += crowd(r, 380, 60, 1140, 930, 1700, 26, 90, rim=SEPIA)
    b += smoke(600, 900, 400, r, False, 60, BONE)
    b += rect(260, 200, 680, 400, "#2a2016", f'stroke="{GOLD}" stroke-width="4"')
    b += glow(600, 420, 300, "gGold", .7)
    b += figure(540, 560, 260, "stand", cloak=True, hair=True)
    b += figure(660, 560, 250, "stand", gown=True, hair=True)
    b += path("M525,285 l6,-18 l6,12 l6,-16 l6,16 l6,-12 l6,18 Z", GOLD)
    return b


def s24(r):  # La Exposición de Nizhni Nóvgorod
    b = sky([(0, "#1a1a24"), (.5, "#5a4a50"), (.7, "#a07050"), (1, INK)])
    # torre de Shújov (hiperboloide de vigas)
    cx, top, bot = 860, 250, 1150
    for k in range(18):
        a = k / 18 * math.pi * 2
        x0 = cx + 150 * math.cos(a)
        x1 = cx + 70 * math.cos(a + 1.2)
        b += path(f"M{f(x0)},{bot} L{f(x1)},{top}", "none", BONE, 1.6, 'opacity=".75"')
    for y in range(top, bot, 90):
        t = (y - top) / (bot - top)
        hw = 70 + 80 * t
        b += f'<ellipse cx="{cx}" cy="{y}" rx="{f(hw)}" ry="10" fill="none" stroke="{BONE}" stroke-width="1.4" opacity=".7"/>'
    for x, w, h in ((120, 220, 200), (520, 160, 150)):
        b += hatch_rect(x, 1150 - h, w, h, DUSK) + path(f"M{x-10},{1150-h} L{x+w/2},{1150-h-60} L{x+w+10},{1150-h} Z", DUSK, SEPIA, 1.2)
    b += dome(420, 1220, 260, COPPER, lit=.8, g="gCop")
    b += rect(300, 1220, 240, 120, COPPER, f'stroke="{COPPER_L}" stroke-width="1.5"') + rect(300, 1220, 240, 120, "url(#hc)")
    b += path("M-60,1340 L1260,1340 L1260,1860 L-60,1860 Z", "#1a1612")
    b += crowd(r, 60, 60, 1140, 1380, 1700, 90, 200, rim=SEPIA)
    return b


def s25(r):  # El Transiberiano: el andén que no existe
    b = sky([(0, "#0e1216"), (.6, "#1e2226"), (1, INK)])
    b += stars(r, 70, 700)
    b += snow_ground(900)
    for _ in range(30):
        b += pine(r.uniform(M, W - M), 940 + r.uniform(0, 40), r.uniform(120, 240))
    # locomotora y vagones
    y = 1250
    b += rect(-60, y + 10, 1320, 10, SEPIA)
    b += rect(80, y - 130, 260, 130, INK, f'stroke="{SEPIA}" stroke-width="1.4"') + rect(150, y - 200, 40, 70, INK, f'stroke="{SEPIA}" stroke-width="1.2"')
    b += smoke(170, y - 200, 600, r, True, 40, BONE)
    for k in range(3):
        b += rect(360 + k * 280, y - 150, 260, 150, DUSK, f'stroke="{SEPIA}" stroke-width="1.4"')
        for w in range(4):
            b += rect(380 + k * 280 + w * 60, y - 120, 40, 40, GOLD, 'opacity=".75"')
    for x in (130, 300, 450, 600, 760, 900, 1040):
        b += circle(x, y + 5, 26, INK, f'stroke="{SEPIA}" stroke-width="2"')
    b += path("M600,1300 L1200,1300 L1260,1380 L560,1380 Z", "#4a3a2c", VERD_L, 1.6, 'opacity=".9"')
    b += glow(900, 1320, 200, "gVerd", .5)
    b += figure(900, 1350, 230, "stand", gown=True, hair=True, rim=VERD_L)
    b += flakes(r, 60)
    return b


def s26(r):  # La última torre
    b = sky([(0, "#081012"), (.6, "#0e1a1c"), (1, INK)])
    for k in range(5):
        pts = [(x, 260 + k * 50 + 90 * math.sin(x / 200 + k * .7)) for x in range(-60, 1300, 120)]
        b += path(smooth(pts), "none", VERD_L, 20 - k * 3, f'opacity="{.2-k*.03:.2f}" filter="url(#blur)"')
    b += stars(r, 70, 600)
    b += glow(600, 700, 360, "gVerd", .6)
    b += path("M560,1200 L580,420 L600,200 L620,420 L640,1200 Z", COPPER, COPPER_L, 1.8)
    b += path("M600,200 L620,420 L640,1200 L600,1200 Z", "url(#hi)", extra='opacity=".5"')
    for y in range(460, 1180, 90):
        b += rect(570 + (y - 460) * .02, y, 60 - (y - 460) * .03, 6, VERD)
    b += snow_ground(1150)
    for i in range(9):
        x = 160 + i * 100 if i < 4 else 680 + (i - 4) * 100
        b += house(x, 1260 + (i % 2) * 30, 70, 60, 34, lit=True)
    for _ in range(30):
        b += pine(r.choice([r.uniform(M, 300), r.uniform(900, W - M)]), r.uniform(1300, 1720), r.uniform(200, 420))
    return b


def s27(r):  # Tunguska
    b = sky([(0, "#2a2a30"), (.4, "#c0a070"), (.55, "#f0e2b0"), (.65, "#5a4a3a"), (1, INK)])
    b += glow(600, 700, 600, "gGold", 1) + circle(600, 700, 90, "#fff7dc")
    b += rect(0, 900, W, 1000, "#3a3028")
    for k in range(140):
        a = r.uniform(-math.pi * .05, math.pi * 1.05)
        d0 = r.uniform(30, 120)
        ln = r.uniform(60, 180)
        x0 = 600 + math.cos(a) * d0 * 3
        y0 = 920 + math.sin(a) * d0 * .6 + 40
        x1 = x0 + math.cos(a) * ln
        y1 = y0 + abs(math.sin(a)) * ln * .5 + 20
        b += path(f"M{f(x0)},{f(y0)} L{f(x1)},{f(y1)}", "none", INK, r.uniform(3, 7))
    b += snow_ground(1450, .0)
    b += path("M-60,1460 C300,1440 800,1450 1260,1440 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.4)
    for i in range(7):
        x = 160 + i * 140
        y = 1600 + (i % 2) * 30
        b += path(f"M{x-50},{y} L{x+30},{y} L{x+20},{y+14} L{x-40},{y+14} Z", INK, SEPIA, 1)
        b += path(f"M{x+40},{y-50} l20,-10 l-6,40 l10,20 l-24,0 Z", INK, SEPIA, 1)
        b += path(f"M{x+50},{y-60} l-8,-28 M{x+56},{y-60} l10,-26", "none", SEPIA, 2)
        b += figure(x - 70, y + 10, 110, "walk", cloak=True, hood=True, rim=SEPIA, flip=True)
    return b


def s28(r):  # Rasputin: el salón
    b = sky([(0, "#1e1812"), (1, "#120e0a")])
    for x in (300, 900):
        b += glow(x, 330, 160, "gGold", .7)
        for k in range(-3, 4):
            b += circle(x + k * 30, 330 + abs(k) * 8, 6, GOLD)
        b += rect(x - 2, 120, 4, 200, GOLD)
    for _ in range(10):
        b += f'<ellipse cx="{r.uniform(M,W-M):.0f}" cy="{r.uniform(400,1200):.0f}" rx="{r.uniform(150,300):.0f}" ry="40" fill="{BONE}" opacity=".08" filter="url(#blur)"/>'
    b += path("M-60,1300 L1260,1300 L1260,1860 L-60,1860 Z", "#2a1a14")
    b += f'<ellipse cx="600" cy="1460" rx="420" ry="90" fill="#5a2a20" opacity=".8"/>'
    b += crowd(r, 18, 120, 1080, 1220, 1320, 220, 260, rim=SEPIA)
    b += glow(600, 1300, 200, "gCop", .4)
    b += figure(600, 1460, 300, "seat", hair=True, eyes=None)
    b += path("M586,1220 L614,1220 L616,1300 L584,1300 Z", "#8e1a18", BONE, 1)
    b += figure(1100, 1600, 380, "stand", cloak=True, hair=True, flip=True)
    return b


def s29(r):  # El hombre sin hilo: Petrogrado, 1917
    b = sky([(0, "#0e1014"), (.6, "#1a1c22"), (1, INK)])
    b += building(60, 1100, 520, 520, 4, 6, lit=GOLD, rng=r)
    b += building(640, 1100, 500, 480, 4, 6, lit=GOLD, rng=r)
    b += path("M-60,1100 L1260,1100 L1260,1860 L-60,1860 Z", "#1a1a1e")
    b += path("M100,1860 L560,1100 M1100,1860 L640,1100", "none", SEPIA, 2, 'opacity=".6"')
    b += path("M500,900 L700,900 M600,900 L600,1100", "none", SEPIA, 1.5)
    b += rect(470, 1040, 260, 110, "#6a5030", f'stroke="{BONE}" stroke-width="1.6"')
    for k in range(5):
        b += rect(485 + k * 48, 1060, 36, 40, GOLD, 'opacity=".85"')
    b += glow(600, 1100, 220, "gGold", .5) + circle(470, 1110, 12, INK) + circle(720, 1110, 12, INK)
    b += rect(260, 1560, 480, 30, ASH, f'stroke="{SEPIA}" stroke-width="1.3"')
    b += figure(380, 1560, 260, "seat", gown=True, hair=True, rim=VERD_L)
    b += figure(620, 1560, 280, "seat", cloak=True, hair=True, flip=True)
    return b


def s30(r):  # Ekaterimburgo: la cueva y la escalera
    b = sky([(0, "#0c0b0a"), (1, "#080706")])
    b += path("M80,1800 C40,1200 200,400 600,300 C1000,400 1160,1200 1120,1800 Z", "#1a1714", SEPIA, 2)
    b += path("M80,1800 C40,1200 200,400 600,300 C1000,400 1160,1200 1120,1800 Z", "url(#h3)")
    # escalera de caracol que baja
    for k in range(26):
        t = k / 25
        a = t * math.pi * 3.4
        x = 600 + math.cos(a) * (330 - 150 * t)
        y = 380 + t * 1000
        ww = 70 - 25 * t
        b += path(f"M{f(x-ww)},{f(y)} L{f(x+ww)},{f(y)} L{f(x+ww-8)},{f(y+22)} L{f(x-ww+8)},{f(y+22)} Z", ASH, BONE, 1.3)
    b += dome(600, 1640, 560, VERD, lit=.85)
    b += figure(900, 1720, 300, "seat", cloak=True, hair=True, flip=True)
    b += map_sheet(760, 1600, 220, 80, r, -6, VERD)
    b += path("M780,1650 l24,5 l24,-3 l24,5 l24,-3 l24,5 l24,-3", "none", COPPER_L, 2.5, 'stroke-dasharray="5 5"')
    return b


SCENES = [globals()["s%02d" % i] for i in range(31)]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    which = [int(a) for a in sys.argv[2:]] or range(31)
    for i in which:
        random.seed(2000 + i)
        rng = random.Random(i * 7919 + 29)
        (out / f"{i:02d}.svg").write_text(compose(SCENES[i](rng)), encoding="utf-8")
    print(f"{len(list(which))} láminas en {out}")


if __name__ == "__main__":
    main()
