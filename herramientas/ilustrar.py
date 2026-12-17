#!/usr/bin/env python3
"""Dibuja las 37 láminas del libro como grabados vectoriales (SVG).

Uso: python3 herramientas/ilustrar.py CARPETA_SVG [NN ...]
Escribe CARPETA_SVG/NN.svg (1200 x 1800, proporción 2:3). construir_laminas.sh
las pasa a JPG de 1800 x 2700 en ilustraciones/.
Estilo: tinta negra, hueso y acentos rojos, claroscuro, grano, sin texto.
"""
import math
import random
import sys
from pathlib import Path

W, H = 1200, 1800
INK = "#0c0a09"
NIGHT = "#16120f"
DUSK = "#2b231d"
ASH = "#4a4138"
SEPIA = "#8f8270"
BONE = "#e9dfc9"
RED = "#8e1618"
BLOOD = "#c42a25"
GOLD = "#c9a24e"
BLUE = "#6cc4f0"
M = 52  # margen interior del marco


# ---------------------------------------------------------------- utilidades
def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def path(d, fill=INK, stroke="none", sw=0, extra=""):
    s = f'<path d="{d}" fill="{fill}"'
    if stroke != "none":
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
    return s + f" {extra}/>"


def rect(x, y, w, h, fill=INK, extra=""):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}" {extra}/>'


def circle(x, y, r, fill=INK, extra=""):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" {extra}/>'


def smooth(pts, close_to=None):
    """Curva suave por una lista de puntos; close_to=y cierra hacia abajo."""
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(1, len(pts) - 1):
        mx = (pts[i][0] + pts[i + 1][0]) / 2
        my = (pts[i][1] + pts[i + 1][1]) / 2
        d += f" Q{f(pts[i][0])},{f(pts[i][1])} {f(mx)},{f(my)}"
    d += f" L{f(pts[-1][0])},{f(pts[-1][1])}"
    if close_to is not None:
        d += f" L{f(pts[-1][0])},{f(close_to)} L{f(pts[0][0])},{f(close_to)} Z"
    return d


def defs():
    return f"""<defs>
<pattern id="h1" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
 <line x1="0" y1="0" x2="0" y2="11" stroke="{BONE}" stroke-width="1.3" opacity=".55"/></pattern>
<pattern id="h2" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-40)">
 <line x1="0" y1="0" x2="0" y2="6" stroke="{BONE}" stroke-width="1.2" opacity=".6"/></pattern>
<pattern id="h3" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(60)">
 <line x1="0" y1="0" x2="0" y2="16" stroke="{BONE}" stroke-width="1" opacity=".3"/></pattern>
<pattern id="hw" width="40" height="9" patternUnits="userSpaceOnUse">
 <line x1="0" y1="4" x2="28" y2="4" stroke="{BONE}" stroke-width="1.2" opacity=".45"/></pattern>
<pattern id="hr" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">
 <line x1="0" y1="0" x2="0" y2="9" stroke="{BLOOD}" stroke-width="1.6" opacity=".7"/></pattern>
<pattern id="hi" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
 <line x1="0" y1="0" x2="0" y2="7" stroke="{INK}" stroke-width="1.6" opacity=".55"/></pattern>
<radialGradient id="gRed"><stop offset="0" stop-color="{BLOOD}" stop-opacity=".95"/><stop offset=".4" stop-color="{RED}" stop-opacity=".5"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<radialGradient id="gBone"><stop offset="0" stop-color="{BONE}" stop-opacity=".9"/><stop offset=".35" stop-color="{BONE}" stop-opacity=".3"/><stop offset="1" stop-color="{BONE}" stop-opacity="0"/></radialGradient>
<radialGradient id="gGold"><stop offset="0" stop-color="#f3d68a" stop-opacity="1"/><stop offset=".4" stop-color="{GOLD}" stop-opacity=".55"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
<radialGradient id="gBlue"><stop offset="0" stop-color="{BLUE}" stop-opacity=".7"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="gVig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="blur"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="rough" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" seed="11"/><feColorMatrix type="saturate" values="0"/></filter>
<clipPath id="plate"><rect x="{M}" y="{M}" width="{W-2*M}" height="{H-2*M}"/></clipPath>
</defs>"""


def sky(stops):
    """stops: lista de (offset, color)."""
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    gid = "sky%d" % random.randint(0, 10**9)
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'
            + rect(0, 0, W, H, f"url(#{gid})"))


def glow(x, y, r, g="gRed", op=1):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(r)}" ry="{f(r)}" fill="url(#{g})" opacity="{op}"/>'


def stars(rng, n, y1=H * 0.55, y0=M):
    out = []
    for _ in range(n):
        x, y = rng.uniform(M, W - M), rng.uniform(y0, y1)
        r = rng.choice([0.9, 1.2, 1.5, 1.5, 2.2, 3])
        out.append(circle(x, y, r, BONE, f'opacity="{rng.uniform(.4, 1):.2f}"'))
    return "".join(out)


def moon(x, y, r):
    return (glow(x, y, r * 3.2, "gBone", .55) + circle(x, y, r, BONE)
            + circle(x + r * .25, y - r * .1, r * .9, "url(#hi)", 'opacity=".5"')
            + circle(x - r * .3, y + r * .3, r * .18, SEPIA, 'opacity=".5"')
            + circle(x + r * .35, y - r * .35, r * .12, SEPIA, 'opacity=".5"'))


def ridge(rng, y0, amp, step=60, fill=INK, rim=BONE, sw=2.2, hatch=None, x0=-60, x1=W + 60):
    pts, x = [], x0
    while x < x1:
        pts.append((x, y0 + rng.uniform(-amp, amp)))
        x += step * rng.uniform(.6, 1.4)
    pts.append((x1, y0 + rng.uniform(-amp, amp)))
    d = smooth(pts, H + 60)
    s = path(d, fill)
    if hatch:
        s += path(d, f"url(#{hatch})")
    if rim:
        s += path(smooth(pts), "none", rim, sw, 'opacity=".8"')
    return s


def hatch_rect(x, y, w, h, base=DUSK, hatch="h1"):
    return rect(x, y, w, h, base) + rect(x, y, w, h, f"url(#{hatch})")


# ---------------------------------------------------------------- figuras
POSES = {
    "stand": ("M-6,-80 C-13,-77 -16,-62 -15,-44 C-15,-28 -17,-12 -19,0 L19,0 C17,-12 15,-28 15,-44 C16,-62 13,-77 6,-80 Z", (0, -89)),
    "walk": ("M-5,-80 C-13,-76 -14,-58 -12,-42 L-23,0 L-12,0 L-1,-27 L9,0 L21,0 L13,-42 C14,-60 12,-76 5,-80 Z", (3, -89)),
    "kneel": ("M0,-52 C-12,-48 -17,-32 -16,-18 L-30,0 L24,0 L18,-7 C15,-22 15,-40 9,-50 Z", (9, -57)),
    "seat": ("M-7,-72 C-16,-68 -18,-50 -18,-36 L-23,-35 L-23,-29 L-14,-29 L-15,0 L15,0 L14,-29 L23,-29 L23,-35 L18,-36 C18,-50 16,-68 7,-72 Z", (0, -81)),
    "lie": ("M-43,-1 L-43,-9 C-40,-14 -34,-15 -28,-15 C-18,-16 -10,-19 -2,-19 C4,-19 8,-15 14,-14 "
            "C26,-13 36,-11 46,-10 C49,-16 53,-19 56,-15 C58,-11 58,-5 58,0 L-43,0 Z", (-50, -8)),
    "hunch": ("M-9,-58 C-21,-52 -24,-30 -22,0 L20,0 C17,-18 19,-38 12,-52 C9,-60 1,-63 -6,-61 Z", (13, -58)),
}
ARMS = {
    "reach": "M5,-74 C20,-70 34,-64 47,-62 L47,-57 C32,-58 18,-62 7,-64 Z",
    "raise": "M5,-74 L19,-108 L25,-106 L12,-69 Z",
    "sow": "M6,-72 C18,-62 26,-52 32,-44 L28,-41 C20,-50 12,-58 5,-63 Z",
    "face": "M-6,-74 L-2,-90 L6,-90 L7,-74 Z",
    "fwd": "M5,-74 C14,-64 22,-56 30,-52 L28,-48 C18,-52 10,-58 5,-62 Z",
}


def figure(x, y, h, pose="stand", arm=None, cloak=False, hood=False, fill=INK, rim=BONE,
           flip=False, eyes=None, mark=False, hair=False, veil=False, gown=False, op=1):
    s = h / 100.0
    tr = f"translate({f(x)},{f(y)}) scale({'-' if flip else ''}{s:.4f},{s:.4f})"
    body, (hx, hy) = POSES[pose]
    ne = 'vector-effect="non-scaling-stroke"'
    parts = []
    stroke = f'stroke="{rim}" stroke-width="2" {ne}' if rim else ""
    if cloak:
        if pose == "walk":
            cl = "M-4,-80 C-28,-64 -46,-32 -60,-6 C-42,-11 -26,-9 -13,-3 Z"
        elif pose == "kneel":
            cl = "M2,-52 C-22,-44 -36,-20 -44,0 L-10,0 Z"
        else:
            cl = "M-7,-80 C-25,-64 -30,-30 -34,0 L34,0 C30,-30 25,-64 7,-80 Z"
        parts.append(f'<path d="{cl}" fill="{fill}" {stroke}/>')
    if gown:
        parts.append(f'<path d="M-7,-80 C-16,-70 -18,-40 -26,0 L26,0 C18,-40 16,-70 7,-80 Z" fill="{fill}" {stroke}/>')
    parts.append(f'<path d="{body}" fill="{fill}" {stroke}/>')
    if arm:
        parts.append(f'<path d="{ARMS[arm]}" fill="{fill}" {stroke}/>')
    if hood:
        parts.append(f'<path d="M{hx-10},{hy+11} C{hx-12},{hy-3} {hx-6},{hy-15} {hx},{hy-19} C{hx+6},{hy-15} {hx+12},{hy-3} {hx+10},{hy+11} Z" fill="{fill}" {stroke}/>')
    else:
        if hair or veil:
            ln = 22 if veil else 16
            parts.append(f'<path d="M{hx-9},{hy-2} C{hx-11},{hy+8} {hx-11},{hy+ln-4} {hx-9},{hy+ln} L{hx+9},{hy+ln} C{hx+11},{hy+ln-4} {hx+11},{hy+8} {hx+9},{hy-2} Z" fill="{fill}" {stroke}/>')
        parts.append(f'<circle cx="{hx}" cy="{hy}" r="8" fill="{fill}" {stroke}/>')
        if veil:
            parts.append(f'<path d="M{hx-10},{hy-3} C{hx-8},{hy-12} {hx+8},{hy-12} {hx+10},{hy-3} C{hx+16},{hy+20} {hx+18},{hy+50} {hx+22},{hy+75} L{hx-22},{hy+75} C{hx-18},{hy+50} {hx-16},{hy+20} {hx-10},{hy-3} Z" fill="{fill}" {stroke} opacity=".9"/>')
    if eyes:
        ex = hx + (2 if pose in ("walk", "kneel", "hunch") else 0)
        parts.append(f'<g filter="url(#glow)"><circle cx="{ex-3}" cy="{hy-1}" r="1.7" fill="{eyes}"/><circle cx="{ex+3}" cy="{hy-1}" r="1.7" fill="{eyes}"/></g>')
    if mark:
        parts.append(f'<g filter="url(#glow)"><path d="M{hx},{hy-7} l2.2,3 l-2.2,3 l-2.2,-3 Z" fill="{BLOOD}"/></g>')
    return f'<g transform="{tr}" opacity="{op}">' + "".join(parts) + "</g>"


def wings(x, y, span, up=True, fill=INK, rim=BONE, op=1):
    """Dos alas negras de plumas largas desde (x, y)."""
    out = []
    for side in (-1, 1):
        for i in range(9):
            a = math.radians((-160 if side < 0 else -20) + side * (i * 13 - 10) * (1 if up else -1))
            ln = span * (0.55 + 0.45 * math.sin(math.pi * (i + 1) / 10))
            ex, ey = x + math.cos(a) * ln, y + math.sin(a) * ln
            px, py = -math.sin(a) * span * .06, math.cos(a) * span * .06
            d = (f"M{f(x)},{f(y)} Q{f((x+ex)/2+px)},{f((y+ey)/2+py)} {f(ex)},{f(ey)}"
                 f" Q{f((x+ex)/2-px*1.6)},{f((y+ey)/2-py*1.6)} {f(x)},{f(y)} Z")
            out.append(path(d, fill, rim, 1.4, f'opacity="{op}"'))
    return "".join(out)


def flame(x, y, s, rng):
    out = [glow(x, y - s * .6, s * 2.6, "gRed", .9)]
    for col, k in ((BLOOD, 1), ("#e8632f", .7), (BONE, .38)):
        for _ in range(3):
            w = s * .5 * k
            hgt = s * rng.uniform(1.1, 1.6) * k
            dx = rng.uniform(-s * .2, s * .2) * k
            d = (f"M{f(x-w)},{f(y)} C{f(x-w)},{f(y-hgt*.5)} {f(x+dx-w*.2)},{f(y-hgt*.7)} {f(x+dx)},{f(y-hgt)}"
                 f" C{f(x+dx+w*.3)},{f(y-hgt*.6)} {f(x+w)},{f(y-hgt*.45)} {f(x+w)},{f(y)} Z")
            out.append(path(d, col, extra='opacity=".85"'))
    return "".join(out)


def torch(x, y, rng, h=60):
    return rect(x - 2.5, y - h, 5, h, INK, f'stroke="{SEPIA}" stroke-width="1"') + flame(x, y - h, 11, rng)


def thread(x0, y0, x1, y1, rng, w=2.2, bend=120, op=.9):
    c1x = x0 + rng.uniform(-bend, bend)
    c2x = x1 + rng.uniform(-bend, bend)
    d = f"M{f(x0)},{f(y0)} C{f(c1x)},{f(y0+(y1-y0)*.35)} {f(c2x)},{f(y0+(y1-y0)*.65)} {f(x1)},{f(y1)}"
    return f'<path d="{d}" fill="none" stroke="{BLOOD}" stroke-width="{w}" opacity="{op}" filter="url(#glow)"/>'


def smoke(x, y, length, rng, rising=True, width=34, color=BONE):
    pts, out = [], []
    for i in range(14):
        t = i / 13
        if rising:
            pts.append((x + math.sin(t * 6 + rng.random()) * 10 * t, y - length * t))
        else:
            pts.append((x + length * t, y - 30 * t + math.sin(t * 9) * 12))
    for k, (wd, op) in enumerate(((width * 2.4, .12), (width * 1.4, .2), (width * .6, .35))):
        out.append(f'<path d="{smooth(pts)}" fill="none" stroke="{color}" stroke-width="{wd}" stroke-linecap="round" opacity="{op}" filter="url(#blur)"/>')
    out.append(f'<path d="{smooth(pts)}" fill="none" stroke="{color}" stroke-width="2" opacity=".5"/>')
    return "".join(out)


def altar(x, y, w, h):
    out = []
    rows = 3
    for r in range(rows):
        ry = y - h + r * h / rows
        inset = (rows - r) * 6
        out.append(hatch_rect(x - w / 2 + inset - 6, ry, w - 2 * inset + 12, h / rows, ASH, "h1"))
        out.append(rect(x - w / 2 + inset - 6, ry, w - 2 * inset + 12, h / rows, "none",
                        f'stroke="{BONE}" stroke-width="1.6" opacity=".8"'))
    return "".join(out)


def ziggurat(x, y, w, levels=4, hlev=70, shade="h1", lit=None):
    out = []
    for i in range(levels):
        ww = w * (1 - i * .2)
        yy = y - (i + 1) * hlev
        out.append(hatch_rect(x - ww / 2, yy, ww, hlev, DUSK, shade))
        out.append(rect(x - ww / 2, yy, ww, hlev, "none", f'stroke="{BONE}" stroke-width="1.8" opacity=".85"'))
        # escalera central
        out.append(rect(x - 14, yy, 28, hlev, INK, f'stroke="{SEPIA}" stroke-width="1"'))
        for k in range(5):
            out.append(rect(x - 14, yy + k * hlev / 5, 28, 1.4, SEPIA))
        if lit:
            for side in (-1, 1):
                out.append(rect(x + side * ww * .3 - 6, yy + hlev * .35, 12, 18, lit, 'opacity=".8"'))
    return "".join(out)


def colonnade(x, y, w, n, ch, fill=BONE, shade=True):
    out = []
    step = w / n
    out.append(rect(x - 20, y, w + 40, 18, fill))
    out.append(rect(x - 20, y - ch - 30, w + 40, 30, fill))
    out.append(path(f"M{f(x-30)},{f(y-ch-30)} L{f(x+w/2)},{f(y-ch-110)} L{f(x+w+30)},{f(y-ch-30)} Z", fill))
    out.append(path(f"M{f(x+10)},{f(y-ch-40)} L{f(x+w/2)},{f(y-ch-96)} L{f(x+w-10)},{f(y-ch-40)} Z", "url(#hi)"))
    for i in range(n):
        cx = x + step * (i + .5)
        out.append(rect(cx - step * .18, y - ch, step * .36, ch, fill))
        if shade:
            out.append(rect(cx + step * .02, y - ch, step * .16, ch, "url(#hi)"))
        out.append(rect(cx - step * .26, y - ch, step * .52, 10, fill))
    return "".join(out)


def pine(x, y, h, fill=INK, rim=SEPIA):
    d = f"M{f(x)},{f(y-h)}"
    tiers = 5
    for i in range(1, tiers + 1):
        yy = y - h + h * i / tiers
        ww = h * .09 * i + 6
        d += f" L{f(x+ww)},{f(yy)} L{f(x+ww*.45)},{f(yy-4)}"
    for i in range(tiers, 0, -1):
        yy = y - h + h * i / tiers
        ww = h * .09 * i + 6
        d += f" L{f(x-ww*.45)},{f(yy-4)} L{f(x-ww)},{f(yy)}"
    return path(d + " Z", fill, rim, 1.2)


def birch(x, y, h, w, rng):
    out = [rect(x - w / 2, y - h, w, h, BONE)]
    for _ in range(int(h / 30)):
        yy = rng.uniform(y - h, y)
        out.append(rect(x - w / 2 + rng.uniform(0, w * .4), yy, w * rng.uniform(.3, .7), rng.uniform(2, 6), INK))
    out.append(rect(x + w * .1, y - h, w * .4, h, "url(#hi)"))
    return "".join(out)


def house(x, y, w, h, roof=40, lit=False, rng=None):
    out = [rect(x, y - h, w, h, INK, f'stroke="{SEPIA}" stroke-width="1.3"'),
           path(f"M{f(x-6)},{f(y-h)} L{f(x+w/2)},{f(y-h-roof)} L{f(x+w+6)},{f(y-h)} Z", INK, SEPIA, 1.3)]
    if lit:
        out.append(rect(x + w * .35, y - h * .7, w * .3, h * .3, GOLD, 'opacity=".75"'))
    return "".join(out)


def onion_church(x, y, w, h, dome=GOLD, body=BONE):
    out = [rect(x - w / 2, y - h, w, h, body), rect(x, y - h, w / 2, h, "url(#hi)")]
    dw = w * .55
    dy = y - h - w * .3
    out.append(rect(x - dw * .4, dy, dw * .8, w * .3, body))
    out.append(path(f"M{f(x-dw/2)},{f(dy)} C{f(x-dw/2-10)},{f(dy-dw*.6)} {f(x-4)},{f(dy-dw*.8)} {f(x)},{f(dy-dw*1.25)}"
                    f" C{f(x+4)},{f(dy-dw*.8)} {f(x+dw/2+10)},{f(dy-dw*.6)} {f(x+dw/2)},{f(dy)} Z", dome))
    top = dy - dw * 1.25
    out.append(rect(x - 1.5, top - 30, 3, 30, dome) + rect(x - 9, top - 22, 18, 3, dome))
    for i in range(3):
        out.append(path(f"M{f(x-w*.32+i*w*.32-7)},{f(y-h*.35)} v-{f(h*.25)} a7,7 0 0 1 14,0 v{f(h*.25)} Z", INK))
    return "".join(out)


def frame():
    return (rect(M - 14, M - 14, W - 2 * M + 28, H - 2 * M + 28, "none", f'stroke="{BONE}" stroke-width="3"')
            + rect(M - 4, M - 4, W - 2 * M + 8, H - 2 * M + 8, "none", f'stroke="{BONE}" stroke-width="1" opacity=".7"'))


def compose(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            + defs() + rect(0, 0, W, H, INK)
            + f'<g clip-path="url(#plate)"><g filter="url(#rough)">{body}</g>'
            + rect(0, 0, W, H, "url(#gVig)")
            + rect(0, 0, W, H, "#fff", 'filter="url(#grain)" opacity=".13" style="mix-blend-mode:overlay"')
            + "</g>" + frame() + "</svg>")


# ---------------------------------------------------------------- escenas
def s00(r):
    b = sky([(0, "#1d1a1f"), (.3, NIGHT), (1, INK)])
    b += stars(r, 60, 330)
    # ciudad moderna arriba
    for i in range(26):
        x = M + i * 43 + r.uniform(-6, 6)
        h = r.uniform(80, 260)
        b += rect(x, 430 - h, 36, h, INK, f'stroke="{SEPIA}" stroke-width="1"')
        for _ in range(int(h / 18)):
            b += rect(x + r.choice([6, 15, 24]), 430 - h + r.uniform(8, h - 10), 5, 4, BONE, f'opacity="{r.uniform(.3,.9):.2f}"')
    # capas de tierra
    for k, y0 in enumerate((440, 640, 860, 1100)):
        b += ridge(r, y0, 14, 80, [ASH, DUSK, NIGHT, INK][k], SEPIA, 1.5, ["h3", "h1", "h3", None][k])
    for _ in range(40):
        b += circle(r.uniform(M, W - M), r.uniform(470, 1250), r.uniform(3, 12), "none", f'stroke="{SEPIA}" stroke-width="1" opacity=".5"')
    # hilos
    for i in range(16):
        b += thread(M + 40 + i * 70, 430, 600 + r.uniform(-60, 60), 1420, r, r.uniform(1.4, 3), 160)
    b += glow(600, 1450, 420, "gRed", .55)
    b += figure(620, 1500, 460, "lie", fill=INK, rim=BONE, mark=True)
    b += glow(390, 1455, 40, "gRed", .9)
    return b


def s01(r):
    b = sky([(0, "#3a2a22"), (.45, "#6b4a33"), (.62, "#2a1f19"), (1, INK)])
    b += glow(170, 1000, 260, "gGold", .7)
    b += ridge(r, 1000, 40, 90, DUSK, SEPIA, 1.6, "h3")
    b += ridge(r, 1180, 25, 70, INK, BONE, 2)
    b += flame(640, 1330, 60, r)
    b += figure(380, 1350, 300, "stand", cloak=True, hair=True, flip=True)
    b += figure(790, 1360, 220, "seat", gown=True, hair=True)
    b += figure(880, 1360, 140, "stand", hair=True)
    b += figure(560, 1365, 120, "seat")
    for _ in range(8):
        b += path(f"M{f(r.uniform(M,W-M))},{f(r.uniform(1450,1700))} l20,-40 l6,30 l14,-50 l10,52", "none", SEPIA, 1.4)
    return b


def s02(r):
    b = sky([(0, "#2a2a33"), (.5, "#a3482c"), (.62, "#d98a4a"), (.68, "#3a231a"), (1, INK)])
    b += glow(900, 1080, 300, "gGold", .9) + circle(900, 1080, 70, "#f3d68a")
    b += ridge(r, 1090, 30, 90, DUSK, SEPIA, 1.5, "h3")
    b += path(smooth([(-60, 1180), (300, 1170), (700, 1200), (1260, 1185)], H + 60), RED) + rect(0, 1180, W, 700, "url(#hi)")
    for i in range(18):
        x, y = r.uniform(M, W - M), r.uniform(1260, 1720)
        b += path(f"M{f(x)},{f(y)} l{r.uniform(-60,60):.0f},{r.uniform(10,40):.0f}", "none", INK, 2.5)
    for i in range(30):
        x = r.choice([r.uniform(M, 260), r.uniform(940, W - M)])
        y = r.uniform(1220, 1700)
        hh = r.uniform(70, 150)
        b += path(f"M{f(x)},{f(y)} q-6,-{f(hh/2)} 4,-{f(hh)}", "none", INK, 3)
        b += path(f"M{f(x+4)},{f(y-hh)} q-8,10 -2,24 q10,-8 2,-24", INK)
    b += figure(560, 1500, 380, "walk", arm="sow", cloak=True, hair=True)
    b += rect(640, 1300, 6, 200, INK, f'transform="rotate(22 640 1300)" stroke="{BONE}" stroke-width="1.5"')
    for i in range(8):
        b += circle(700 + r.uniform(-30, 60), 1440 + i * 12 + r.uniform(0, 30), 4, INK, f'stroke="{BLOOD}" stroke-width="1.5"')
    return b


def s03(r):
    b = sky([(0, "#24283a"), (.4, "#3b3a44"), (.7, "#2b231d"), (1, INK)])
    b += glow(330, 260, 260, "gGold", .6)
    b += ridge(r, 1250, 20, 80, DUSK, SEPIA, 1.5, "h3")
    b += smoke(350, 1060, 900, r, rising=True)
    b += smoke(800, 1050, 420, r, rising=False, color=BONE, width=46)
    b += altar(350, 1100, 230, 150) + flame(350, 1000, 32, r)
    b += altar(830, 1110, 230, 150) + flame(830, 1012, 24, r)
    b += ridge(r, 1420, 15, 80, INK, BONE, 2)
    b += figure(270, 1640, 330, "stand", hair=True, cloak=True)
    b += figure(930, 1640, 340, "stand", hair=True, cloak=True, flip=True)
    b += rect(212, 1310, 5, 330, INK, f'stroke="{BONE}" stroke-width="1.4"')
    return b


def s04(r):
    b = sky([(0, "#2a0607"), (.35, RED), (.6, "#d0452f"), (.75, "#5a120f"), (1, INK)])
    b += circle(600, 820, 160, "#f08a56", 'opacity=".55"') + glow(600, 820, 400, "gRed", .7)
    b += ridge(r, 1180, 20, 100, "#1a0b0a", None)
    b += altar(600, 1330, 260, 170)
    b += path("M-60,1330 L1260,1330 L1260,1860 L-60,1860 Z", INK)
    b += figure(380, 1360, 420, "stand", hair=True, cloak=True, rim=None)
    b += figure(830, 1360, 430, "stand", arm="fwd", hair=True, cloak=True, rim=None, flip=True)
    # hoz de pedernal en la mano de Caín (figura derecha)
    b += path("M712,1150 C690,1120 700,1090 728,1080 C712,1098 712,1120 722,1140 Z", BONE)
    b += rect(718, 1140, 6, 50, INK, f'stroke="{BLOOD}" stroke-width="1.2"')
    for i in range(9):
        b += path(f"M{f(100+i*120)},{f(1400+r.uniform(0,300))} l0,-{f(r.uniform(20,60))}", "none", "#1c0c0b", 3)
    return b


def s05(r):
    b = sky([(0, INK), (.45, "#2a2321"), (.6, "#6a3c26"), (.64, "#2a1d17"), (1, INK)])
    b += glow(600, 1030, 220, "gGold", .45)
    b += ridge(r, 1050, 12, 140, NIGHT, SEPIA, 1.2)
    # llanura en perspectiva
    for i in range(14):
        y = 1060 + (i ** 1.6) * 9
        b += path(f"M-60,{f(y)} L1260,{f(y + r.uniform(-4,4))}", "none", SEPIA, 1 + i * .12, f'opacity="{.15+i*.03:.2f}"')
    b += figure(600, 1150, 90, "walk", cloak=True, hair=True)
    # sombra larga hacia el espectador
    b += path("M588,1150 L612,1150 L700,1760 L470,1760 Z", "#000", extra='opacity=".85"')
    return b


def s06(r):
    b = sky([(0, INK), (.6, NIGHT), (1, "#1b1612")])
    b += stars(r, 140, 900)
    b += path("M-60,1240 C120,1000 260,880 420,850 C520,830 560,900 590,1000 L640,1240 Z", INK, BONE, 1.6)
    b += path("M-60,1240 C120,1000 260,880 420,850 C520,830 560,900 590,1000 L640,1240 Z", "url(#h3)")
    b += ridge(r, 1260, 18, 90, "#120f0d", SEPIA, 1.5)
    b += glow(420, 1020, 170, "gRed", .55)
    b += figure(430, 1440, 520, "stand", arm="reach", gown=True, hair=True, eyes=BLOOD, rim=BONE)
    b += figure(790, 1450, 290, "kneel", arm="face", cloak=True, hair=True, flip=True)
    for i in range(5):
        b += circle(770 - i * 6, 1290 + i * 22, 2.4, BONE, 'opacity=".8"')
    return b


def s07(r):
    b = sky([(0, INK), (.5, NIGHT), (1, INK)])
    b += stars(r, 90, 520)
    b += path("M-60,1860 L-60,560 C200,460 400,430 600,450 C850,470 1050,520 1260,600 L1260,1860 Z", "#100d0b", BONE, 1.6)
    b += path("M-60,1860 L-60,560 C200,460 400,430 600,450 C850,470 1050,520 1260,600 L1260,1860 Z", "url(#h3)")
    # puerta en arco con luz cálida
    b += path("M330,1500 L330,900 C330,760 870,760 870,900 L870,1500 Z", "#3a2314")
    b += glow(600, 1150, 380, "gGold", .75)
    b += path("M330,1500 L330,900 C330,760 870,760 870,900 L870,1500 Z", "none", BONE, 3)
    # telas tejidas
    for k, x in enumerate((345, 760)):
        b += path(f"M{x},{820 if k==0 else 820} L{x+95},{820} C{x+80},{1100} {x+100},{1300} {x+90},1500 L{x},1500 Z", RED)
        b += path(f"M{x},{820} L{x+95},{820} C{x+80},{1100} {x+100},{1300} {x+90},1500 L{x},1500 Z", "url(#hi)")
        for j in range(8):
            b += rect(x, 860 + j * 80, 92, 4, GOLD, 'opacity=".6"')
    # mesa y cuenco
    b += rect(480, 1290, 240, 22, INK, f'stroke="{BONE}" stroke-width="1.5"')
    b += rect(500, 1312, 14, 188, INK) + rect(686, 1312, 14, 188, INK)
    b += path("M555,1290 C555,1240 645,1240 645,1290 Z", "#6a4a32", BONE, 1.5)
    b += path("M563,1262 C580,1254 620,1254 637,1262 Z", "#3a0405")
    b += ridge(r, 1520, 10, 90, INK, SEPIA, 1.2)
    return b


def s08(r):
    b = sky([(0, INK), (.55, NIGHT), (.72, "#5a3a1c"), (.8, "#d7a550"), (.86, "#3a2517"), (1, INK)])
    b += glow(600, 1330, 520, "gGold", .7)
    b += stars(r, 60, 700)
    b += ridge(r, 1340, 12, 120, "#1a130e", GOLD, 1.5)
    # arcángel de fuego
    b += glow(600, 740, 420, "gRed", .8)
    for i in range(14):
        a = -90 + (i - 6.5) * 11
        ln = r.uniform(300, 520)
        x2 = 600 + math.cos(math.radians(a)) * ln
        y2 = 820 + math.sin(math.radians(a)) * ln
        b += path(f"M600,820 Q{f((600+x2)/2+r.uniform(-40,40))},{f((820+y2)/2)} {f(x2)},{f(y2)} Q{f((600+x2)/2+30)},{f((820+y2)/2+30)} 600,840 Z",
                  r.choice([BLOOD, "#e8632f", RED]), extra='opacity=".75"')
    b += figure(600, 1260, 760, "stand", arm="raise", fill="#e8632f", rim=BONE, gown=True)
    b += figure(600, 1260, 760, "stand", fill="url(#hr)", rim=None, gown=True)
    b += f'<g filter="url(#glow)"><rect x="773" y="160" width="14" height="420" fill="{BONE}" transform="rotate(14 780 560)"/></g>'
    b += figure(600, 1720, 300, "stand", cloak=True, hair=True, rim=BONE)
    return b


def s09(r):
    b = sky([(0, "#0a0b14"), (.6, NIGHT), (1, INK)])
    b += stars(r, 260, 1000)
    # camino de estrellas hacia la ciudad escondida
    for i in range(70):
        t = i / 69
        x = 600 + math.sin(t * 4) * 120 * (1 - t) + r.uniform(-12, 12)
        y = 900 - t * 720
        b += circle(x, y, 3.5 - t * 2.2, BONE, 'filter="url(#glow)"')
    for i in range(7):
        x = 540 + i * 20
        b += rect(x, 150 - (i % 3) * 12, 14, 40 + (i % 3) * 12, BONE, 'opacity=".55"')
    b += glow(600, 170, 110, "gBone", .5)
    b += ridge(r, 1450, 25, 110, INK, SEPIA, 1.5)
    b += wings(600, 1020, 520, up=True, fill="#060505", rim=SEPIA)
    b += figure(600, 1480, 440, "stand", hood=True, cloak=True, rim=SEPIA, fill="#060505")
    b += figure(600, 1480, 330, "stand", hair=True, cloak=True, rim=BONE)
    return b


def s10(r):
    b = sky([(0, "#2b1d22"), (.5, "#7a3a26"), (.58, "#c26a3a"), (.64, "#2b1d17"), (1, INK)])
    b += ridge(r, 1010, 15, 120, DUSK, SEPIA, 1.4)
    for i in range(9):
        x = 160 + i * 115
        b += path(f"M{x},{1060+i%2*30} L{x+260},1760 L{x+200},1760 Z", "#000", extra='opacity=".55"')
    # roca negra con puerta a la izquierda
    b += path("M-60,1500 L-60,900 C60,830 200,820 300,900 L330,1500 Z", INK, BONE, 1.5)
    b += path("M120,1500 L120,1180 C120,1110 230,1110 230,1180 L230,1500 Z", "#3a2314")
    b += glow(175, 1300, 120, "gGold", .5)
    b += figure(175, 1500, 230, "stand", gown=True, hair=True, eyes=BLOOD, rim=BONE)
    b += path("M-60,1500 L1260,1490 L1260,1860 L-60,1860 Z", INK)
    b += figure(780, 1500, 360, "walk", cloak=True, hair=True, flip=True)
    # cadenas rotas de sombra
    for k in range(2):
        for i in range(6):
            cx = 700 - i * 38 - k * 10
            cy = 1330 + k * 60 + i * 9
            b += f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="9" fill="none" stroke="#000" stroke-width="7" transform="rotate({i*25} {cx} {cy})"/>'
            b += f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="9" fill="none" stroke="{SEPIA}" stroke-width="1.3" transform="rotate({i*25} {cx} {cy})"/>'
    return b


def s11(r):
    b = sky([(0, "#0d0e17"), (.5, NIGHT), (1, INK)])
    b += stars(r, 160, 700) + moon(950, 260, 48)
    b += ridge(r, 760, 30, 120, "#141210", SEPIA, 1.2, "h3")
    # río
    b += path("M-60,1060 C300,1010 500,1080 700,1050 C900,1020 1100,1060 1260,1040 L1260,1110 C1050,1130 900,1090 700,1120 C500,1150 300,1080 -60,1130 Z", "#2a2b33")
    b += path("M-60,1060 C300,1010 500,1080 700,1050 C900,1020 1100,1060 1260,1040 L1260,1110 C1050,1130 900,1090 700,1120 C500,1150 300,1080 -60,1130 Z", "url(#hw)")
    for i in range(22):
        x, y = r.uniform(250, 1050), r.uniform(880, 1010)
        w = r.uniform(30, 60)
        b += rect(x, y, w, 28, DUSK, f'stroke="{SEPIA}" stroke-width="1"') + rect(x + w * .4, y + 10, 8, 10, GOLD)
        b += glow(x + w * .45, y + 15, 26, "gGold", .5)
    b += path("M-60,1860 L-60,1300 C200,1250 380,1260 520,1330 C640,1390 700,1500 760,1860 Z", INK, BONE, 1.8)
    b += figure(330, 1290, 330, "stand", cloak=True, hair=True)
    return b


def s12(r):
    b = sky([(0, "#0c0c14"), (.6, NIGHT), (1, INK)])
    b += stars(r, 170, 600)
    b += ziggurat(600, 1350, 900, 4, 130, lit=GOLD)
    b += figure(600, 830, 200, "seat", cloak=True, hair=True, mark=True)
    b += rect(540, 830, 120, 18, BONE)
    b += path("M560,700 L560,830 L640,830 L640,700 C630,680 570,680 560,700 Z", "none", BONE, 3)
    for x in (360, 840, 470, 730):
        b += torch(x, 1350 - (440 if x in (470, 730) else 300), r, 70)
    for i in range(40):
        x = M + 20 + (i % 20) * 56 + (i // 20) * 28
        y = 1500 + (i // 20) * 120
        b += figure(x, y, 120, "kneel", fill=INK, rim=SEPIA)
    return b


def s13(r):
    b = sky([(0, "#0c0a10"), (.6, NIGHT), (1, INK)])
    b += ziggurat(820, 980, 520, 3, 90)
    b += wings(820, 620, 560, up=True, fill="#060505", rim=SEPIA, op=.9)
    b += path("M-60,1260 L1260,1260 L1260,1860 L-60,1860 Z", "#100d0b")
    b += path("M-60,1260 L1260,1260 L1260,1860 L-60,1860 Z", "url(#h3)")
    # trono
    b += rect(700, 1020, 230, 30, INK, f'stroke="{BONE}" stroke-width="2"')
    b += path("M720,1020 L720,800 C720,770 910,770 910,800 L910,1020 Z", INK, BONE, 2)
    b += figure(815, 1290, 300, "seat", cloak=True, hair=True, mark=True)
    b += path("M760,950 L790,935 L800,955 L830,935 L840,955 L870,935 L860,960 L770,960 Z", GOLD)
    b += figure(470, 1500, 260, "kneel", cloak=True, hair=True)
    # flor oscura
    b += path("M300,1500 C305,1400 290,1330 300,1250", "none", INK, 5)
    for i in range(7):
        a = i * 360 / 7
        b += f'<path d="M300,1240 C285,1200 300,1170 300,1160 C300,1170 315,1200 300,1240 Z" fill="{RED}" stroke="{BONE}" stroke-width="1" transform="rotate({a:.0f} 300 1240)"/>'
    b += circle(300, 1240, 9, INK) + glow(300, 1240, 70, "gRed", .6)
    return b


def s14(r):
    b = rect(0, 0, W, H, "#120e0b")
    for x in (130, 1070):
        b += hatch_rect(x - 40, 200, 80, 1300, DUSK, "h1")
        b += torch(x, 700, r, 80)
    b += glow(600, 900, 600, "gGold", .35)
    b += path("M-60,1450 L1260,1450 L1260,1860 L-60,1860 Z", "#0c0907")
    for i in range(12):
        b += path(f"M-60,{1460+i*30} L1260,{1460+i*30}", "none", SEPIA, 1, 'opacity=".2"')
    b += figure(600, 1480, 640, "stand", veil=True, gown=True, fill=INK, rim=BONE)
    b += figure(600, 1480, 640, "stand", veil=True, gown=True, fill="url(#h3)", rim=None)
    # regalos
    for x, w, h, c in ((380, 90, 60, GOLD), (470, 60, 90, RED), (720, 110, 50, GOLD), (820, 50, 70, BONE)):
        b += rect(x, 1500 - h, w, h, c, f'stroke="{INK}" stroke-width="2"') + rect(x, 1500 - h, w, h, "url(#hi)")
    b += path("M560,1530 C560,1500 640,1500 640,1530 L620,1560 L580,1560 Z", GOLD)
    for i in range(10):
        b += circle(520 + i * 18, 1560 + (i % 2) * 6, 6, BONE)
    b += figure(1000, 1760, 360, "stand", cloak=True, hair=True, mark=True, op=.95)
    return b


def s15(r):
    b = sky([(0, "#11131a"), (.6, NIGHT), (1, INK)])
    b += moon(600, 560, 330)
    for i in range(16):
        x = r.uniform(M, W - M)
        b += pine(x, 1500, r.uniform(500, 900), "#070606", SEPIA)
    # isba sobre patas de gallina
    hx, hy = 860, 1210
    b += path(f"M{hx-40},{hy} L{hx-60},{hy+130} L{hx-90},{hy+150} M{hx-60},{hy+130} L{hx-40},{hy+155} M{hx+40},{hy} L{hx+50},{hy+130} L{hx+20},{hy+150} M{hx+50},{hy+130} L{hx+80},{hy+150}", "none", BONE, 7)
    b += rect(hx - 110, hy - 150, 220, 150, INK, f'stroke="{BONE}" stroke-width="2"')
    for j in range(6):
        b += rect(hx - 110, hy - 150 + j * 25, 220, 2, SEPIA)
    b += path(f"M{hx-130},{hy-150} L{hx},{hy-260} L{hx+130},{hy-150} Z", INK, BONE, 2)
    b += rect(hx - 25, hy - 105, 50, 45, GOLD, 'opacity=".8"')
    b += path("M-60,1500 C300,1460 800,1480 1260,1470 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.4)
    b += figure(520, 1520, 380, "hunch", arm="raise", hair=True, rim=BONE)
    for i in range(14):
        a = r.uniform(0, math.pi * 2)
        b += path(f"M{f(570+math.cos(a)*30)},{f(1300+math.sin(a)*28)} l{f(math.cos(a)*30)},{f(math.sin(a)*30)}", "none", SEPIA, 2)
    for i in range(3):
        b += path(f"M{560+i*30},{1250-i*40} q20,-30 50,-10", "none", BONE, 1.5, 'opacity=".6"')
    b += figure(150, 1560, 380, "walk", cloak=True, hair=True, flip=False, op=.85, rim=SEPIA)
    return b


def s16(r):
    b = sky([(0, "#0e1018"), (.6, NIGHT), (1, INK)])
    b += moon(860, 330, 90) + stars(r, 80, 600)
    for i in range(18):
        x = r.uniform(M, W - M)
        b += birch(x, 1460, r.uniform(700, 1300), r.uniform(16, 34), r)
    b += path("M-60,1440 C300,1420 800,1440 1260,1430 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.4)
    for i in range(30):
        x, y = r.uniform(M, W - M), r.uniform(1240, 1700)
        b += path(f"M{f(x)},{f(y)} l{f(r.uniform(-20,20))},{f(r.uniform(-40,-10))}", "none", BONE, 1.2, 'opacity=".25"')
    b += figure(380, 1580, 470, "stand", arm="raise", cloak=True, hair=True, mark=True)
    b += f'<rect x="474" y="900" width="12" height="230" fill="{BONE}" transform="rotate(18 480 1110)"/>'
    b += f'<path d="M474,900 L480,860 L486,900 Z" fill="{BONE}" transform="rotate(18 480 1110)"/>'
    b += figure(820, 1580, 360, "hunch", hair=True, flip=True)
    return b


def s17(r):
    b = sky([(0, "#050506"), (.4, "#1c1d22"), (1, INK)])
    for i in range(9):
        x = r.uniform(M, W - M)
        b += path(f"M{f(x)},{M} l-30,120 l25,0 l-40,160", "none", BONE, 2.5, 'filter="url(#glow)"' if i < 3 else 'opacity=".3"')
    for i in range(80):
        x = r.uniform(M, W - M)
        b += path(f"M{f(x)},{f(r.uniform(M,900))} l-12,60", "none", SEPIA, 1, 'opacity=".4"')
    b += ziggurat(600, 1000, 700, 4, 110)
    # ola colosal
    b += path("M-60,560 C200,480 380,520 520,640 C600,710 560,800 470,780 C540,740 520,690 450,690 C300,700 200,900 -60,1000 Z", "#262830", BONE, 2)
    b += path("M-60,560 C200,480 380,520 520,640 C600,710 560,800 470,780 C540,740 520,690 450,690 C300,700 200,900 -60,1000 Z", "url(#hw)")
    b += path("M-60,860 C300,820 600,900 900,860 C1050,840 1150,850 1260,830 L1260,1860 L-60,1860 Z", "#14161c")
    b += path("M-60,860 C300,820 600,900 900,860 C1050,840 1150,850 1260,830 L1260,1860 L-60,1860 Z", "url(#hw)")
    b += path("M-60,860 C300,820 600,900 900,860 C1050,840 1150,850 1260,830", "none", BONE, 2)
    b += figure(600, 1580, 300, "walk", cloak=True, hair=True, mark=True, rim=SEPIA)
    for i in range(12):
        b += circle(560 + r.uniform(-80, 120), 1300 - i * 22, r.uniform(3, 7), "none", f'stroke="{BONE}" stroke-width="1" opacity=".5"')
    return b


def s18(r):
    b = sky([(0, "#120607"), (.5, "#3a0f0c"), (.7, "#1a0b0a"), (1, INK)])
    b += glow(600, 900, 600, "gRed", .7)
    # templo en ruinas
    for x, h in ((300, 380), (420, 260), (760, 420), (880, 200)):
        b += hatch_rect(x, 1050 - h, 70, h, DUSK, "h1")
    b += rect(280, 650, 280, 40, DUSK, f'stroke="{BONE}" stroke-width="1.5"')
    b += flame(330, 1050, 90, r) + flame(900, 1060, 70, r)
    b += ridge(r, 1150, 15, 100, INK, None)
    poses = [("walk", "raise", False), ("stand", "fwd", True), ("walk", "fwd", False), ("stand", "raise", True), ("walk", "raise", True)]
    for i, (p, a, fl) in enumerate(poses):
        x = 160 + i * 220
        b += figure(x, 1500 + (i % 2) * 120, 330, p, arm=a, cloak=True, flip=fl, eyes=BLOOD if i % 2 else None)
    for i in range(6):
        x = 120 + i * 200
        b += f'<rect x="{x}" y="1150" width="8" height="180" fill="{GOLD}" transform="rotate({r.uniform(-50,50):.0f} {x} 1330)"/>'
    for _ in range(40):
        b += circle(r.uniform(M, W - M), r.uniform(200, 1100), r.uniform(1.5, 3.5), "#f08a56", 'opacity=".8"')
    return b


def s19(r):
    b = sky([(0, "#0d0f18"), (.6, "#17151a"), (1, INK)])
    b += stars(r, 120, 500) + moon(220, 250, 60)
    b += colonnade(140, 980, 920, 9, 360)
    for i in range(14):
        x = r.uniform(M, W - M)
        b += path(f"M{f(x)},1010 C{f(x-30)},900 {f(x-10)},860 {f(x)},820 C{f(x+10)},860 {f(x+30)},900 {f(x)},1010 Z", "#0e1a12", SEPIA, 1)
    # escalinata
    for i in range(8):
        b += rect(260 + i * 25, 1000 + i * 40, 680 - i * 50, 40, BONE if i % 2 else "#cfc4ab")
        b += rect(260 + i * 25, 1032 + i * 40, 680 - i * 50, 8, "url(#hi)")
    for x in (470, 600, 730):
        b += figure(x, 1010, 190, "stand", gown=True, fill=BONE, rim=INK)
    for i in range(9):
        x = 120 + i * 120
        b += figure(x, 1700, 240, "kneel", arm="fwd", fill=INK, rim=SEPIA, flip=x > 600)
        b += circle(x + (-34 if x > 600 else 34), 1600, 12, GOLD)
    return b


def s20(r):
    b = rect(0, 0, W, H, "#0f0c0a")
    b += colonnade(80, 1500, 1040, 7, 1100, fill=DUSK)
    b += glow(600, 1180, 380, "gBone", .25)
    b += f'<ellipse cx="600" cy="1260" rx="480" ry="170" fill="{INK}" stroke="{BONE}" stroke-width="2"/>'
    b += f'<ellipse cx="600" cy="1260" rx="480" ry="170" fill="url(#h3)"/>'
    b += circle(600, 1260, 30, "none", f'stroke="{BLOOD}" stroke-width="2" filter="url(#glow)"')
    pos = []
    for i in range(13):
        a = math.radians(-90 + i * 360 / 13)
        pos.append((600 + math.cos(a) * 430, 1260 + math.sin(a) * 150, a))
    pos.sort(key=lambda p: p[1])
    for x, y, a in pos:
        sc = .75 + (y - 1110) / 300 * .35
        b += figure(x, y + 40, 260 * sc, "stand", hood=True, cloak=True, rim=SEPIA)
        b += glow(x, y - 170 * sc, 26 * sc, "gRed", .7)
        b += circle(x, y - 170 * sc, 6 * sc, BLOOD)
    return b


def s21(r):
    b = sky([(0, INK), (.5, NIGHT), (1, "#1c1410")])
    b += stars(r, 70, 700)
    b += ridge(r, 1150, 25, 100, INK, BONE, 2)
    b += path("M-60,1150 L1260,1150 L1260,1860 L-60,1860 Z", "#0a0807")
    # mano gigante de sombra
    hand = ("M180,1860 C200,1600 230,1400 300,1250 C330,1180 360,1120 380,1000 C390,940 430,930 440,990 L430,1180 "
            "C470,1000 490,880 510,800 C525,740 570,740 570,800 L540,1120 C580,960 610,860 640,810 C660,770 700,780 695,830 "
            "L640,1130 C690,1000 730,930 760,900 C790,870 830,890 815,940 L730,1220 C780,1180 840,1150 880,1170 C910,1190 900,1220 870,1240 "
            "C790,1290 720,1380 680,1500 C650,1600 640,1700 650,1860 Z")
    b += path(hand, "#000", BLOOD, 2.2, 'filter="url(#glow)"')
    b += path(hand, "url(#h3)", extra='opacity=".4"')
    b += figure(950, 900, 300, "stand", arm="face", hood=True, cloak=True, rim=BONE)
    return b


def s22(r):
    b = sky([(0, "#0d0b0f"), (.55, "#1a1514"), (1, INK)])
    b += stars(r, 60, 500)
    for x, h in ((120, 620), (260, 420), (900, 700), (1030, 380), (700, 260)):
        b += rect(x, 1200 - h, 66, h, BONE) + rect(x + 34, 1200 - h, 32, h, "url(#hi)")
        b += path(f"M{x},{1200-h} l20,-18 l14,22 l20,-12 l12,8 Z", BONE)
    b += path("M-60,1180 C300,1150 900,1170 1260,1160 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.4)
    for _ in range(18):
        x, y = r.uniform(M, W - M), r.uniform(1220, 1700)
        b += rect(x, y, r.uniform(30, 90), r.uniform(14, 30), "#cfc4ab", f'transform="rotate({r.uniform(-30,30):.0f} {x:.0f} {y:.0f})" opacity=".85"')
    b += figure(560, 1600, 300, "lie", fill=INK, rim=SEPIA, flip=True)
    b += figure(820, 1600, 470, "stand", cloak=True, hair=True, eyes=BLOOD)
    b += f'<rect x="900" y="1150" width="10" height="200" fill="{BONE}" transform="rotate(25 905 1350)"/>'
    # rosa roja
    b += path("M330,1600 C340,1520 320,1460 335,1400", "none", "#2a3a22", 6)
    b += path("M335,1460 C360,1440 380,1450 390,1430 C370,1420 350,1430 335,1460 Z", "#2a3a22")
    b += glow(335, 1380, 110, "gRed", .8)
    for i in range(10):
        a = i * 36
        b += f'<path d="M335,1390 C305,1360 315,1330 335,1325 C355,1330 365,1360 335,1390 Z" fill="{BLOOD if i%2 else RED}" stroke="{INK}" stroke-width="1.5" transform="rotate({a} 335 1370) scale(1)"/>'
    b += circle(335, 1370, 14, RED, f'stroke="{INK}" stroke-width="2"')
    return b


def s23(r):
    b = sky([(0, "#14090a"), (.45, "#3a1410"), (.55, "#a3361f"), (.6, "#2a1210"), (1, INK)])
    for x in (180, 520, 900):
        b += glow(x, 960, 220, "gRed", .9)
        for i in range(5):
            b += rect(x - 80 + i * 35, 960 - r.uniform(40, 130), 30, 200, "#1a0c0a")
        b += flame(x, 960, 60, r)
    b += path("M-60,980 L1260,980 L1260,1860 L-60,1860 Z", "#120c0a")
    b += path("M-60,980 L1260,980 L1260,1860 L-60,1860 Z", "url(#h3)")
    for row in range(4):
        for i in range(10 - row):
            x = 80 + i * (110 + row * 15) + row * 40
            y = 1180 + row * 160
            h = 130 + row * 55
            b += figure(x, y, h, "walk", arm="raise", flip=True, rim=SEPIA)
            b += flame(x - h * .2, y - h * 1.03, 6 + row * 2, r)
    # ojos rojos en ruinas
    for x, y in ((100, 760), (1080, 720), (980, 820)):
        b += rect(x - 50, y - 60, 100, 200, INK)
        b += f'<g filter="url(#glow)">{circle(x-8,y,3.5,BLOOD)}{circle(x+8,y,3.5,BLOOD)}</g>'
    return b


def s24(r):
    b = sky([(0, "#0c0c12"), (.2, NIGHT), (1, INK)])
    b += stars(r, 40, 230)
    # rey coronado arriba
    b += ridge(r, 470, 8, 120, DUSK, SEPIA, 1.4, "h3")
    b += figure(600, 470, 230, "seat", gown=True, rim=BONE)
    b += path("M575,232 L585,212 L595,230 L605,208 L615,230 L625,212 L632,234 Z", GOLD)
    # tierra
    for k, y0 in enumerate((520, 760, 1000)):
        b += ridge(r, y0, 12, 90, [ASH, DUSK, NIGHT][k], SEPIA, 1.2, ["h3", "h1", "h3"][k])
    # cripta
    b += path("M150,1720 L150,1280 C150,1120 1050,1120 1050,1280 L1050,1720 Z", "#1b1714", BONE, 2)
    b += path("M150,1720 L150,1280 C150,1120 1050,1120 1050,1280 L1050,1720 Z", "url(#h1)")
    b += rect(260, 1500, 680, 110, ASH, f'stroke="{BONE}" stroke-width="2"') + rect(260, 1500, 680, 110, "url(#hi)")
    b += figure(560, 1500, 400, "lie", fill=INK, rim=BONE, mark=True)
    for i in range(9):
        b += thread(400 + i * 40, 1480, 580 + r.uniform(-30, 30), 400, r, r.uniform(1.5, 2.6), 120)
    return b


def s25(r):
    b = rect(0, 0, W, H, "#100c0a")
    b += colonnade(60, 1120, 1080, 8, 700, fill=DUSK)
    b += glow(600, 900, 500, "gGold", .25)
    # gradas semicirculares
    for k in range(4):
        y = 1180 + k * 140
        b += path(f"M{M},{y} Q600,{y+120} {W-M},{y} L{W-M},{y+30} Q600,{y+150} {M},{y+30} Z", "#2a2420", BONE, 1.2)
        for i in range(9 - k):
            x = 120 + i * (960 / (8 - k + .001)) * (1 if k < 8 else 0)
            yy = y + 60 * (1 - abs((x - 600) / 540) ** 2) + 10
            b += figure(x, yy + 20, 170 + k * 25, "seat", cloak=True, fill=BONE, rim=INK)
            b += figure(x, yy + 20, 170 + k * 25, "seat", cloak=True, fill="url(#hi)", rim=None)
            b += thread(x + r.uniform(-100, 100), M, x + 10, yy + 20 - (170 + k * 25) * .75, r, 1.6, 60)
    return b


def s26(r):
    b = sky([(0, "#11141c"), (.6, "#1a1c22"), (1, INK)])
    b += stars(r, 90, 600) + moon(280, 300, 55)
    # fortaleza de madera
    fx, fy = 820, 980
    for i in range(16):
        b += path(f"M{fx-220+i*28},{fy} l0,-160 l14,-24 l14,24 l0,160 Z", INK, SEPIA, 1.2)
    b += rect(fx - 60, fy - 300, 120, 140, INK, f'stroke="{SEPIA}" stroke-width="1.2"')
    b += path(f"M{fx-75},{fy-300} L{fx},{fy-380} L{fx+75},{fy-300} Z", INK, SEPIA, 1.2)
    b += rect(fx - 12, fy - 260, 24, 30, GOLD, 'opacity=".8"') + glow(fx, fy - 245, 60, "gGold", .5)
    b += path("M-60,1000 C300,980 800,990 1260,985 L1260,1860 L-60,1860 Z", "#d9d0bd")
    b += path("M-60,1000 C300,980 800,990 1260,985 L1260,1860 L-60,1860 Z", "url(#hi)", extra='opacity=".35"')
    for i in range(22):
        b += birch(r.uniform(M, W - M), 1700 + r.uniform(-20, 60), r.uniform(900, 1500), r.uniform(14, 30), r)
    for i in range(6):
        x = 120 + i * 120
        y = 1500 - i * 70
        b += figure(x, y, 260 - i * 25, "walk", cloak=True, hood=True, rim=SEPIA)
    for _ in range(140):
        b += circle(r.uniform(M, W - M), r.uniform(M, H - M), r.uniform(1, 3), BONE, 'opacity=".7"')
    return b


def s27(r):
    b = sky([(0, "#101218"), (.5, "#2a2c33"), (1, INK)])
    b += stars(r, 50, 400) + moon(950, 230, 50)
    # ciudad que se hunde
    for x, w, h in ((260, 110, 280), (420, 150, 380), (600, 170, 470), (780, 140, 340), (940, 110, 260)):
        b += onion_church(x, 1000, w, h)
    b += rect(0, 990, W, 900, "#1b1d24", 'opacity=".96"')
    b += rect(0, 990, W, 900, "url(#hw)")
    # reflejo
    b += f'<g transform="translate(0,1990) scale(1,-1)" opacity=".18">'
    for x, w, h in ((260, 110, 280), (420, 150, 380), (600, 170, 470), (780, 140, 340), (940, 110, 260)):
        b += onion_church(x, 1000, w, h)
    b += "</g>"
    for _ in range(10):
        b += f'<ellipse cx="{r.uniform(M,W-M):.0f}" cy="{r.uniform(900,1150):.0f}" rx="{r.uniform(150,300):.0f}" ry="18" fill="{BONE}" opacity=".12" filter="url(#blur)"/>'
    # orilla y jinetes
    b += path("M-60,1560 C300,1520 700,1540 1260,1520 L1260,1860 L-60,1860 Z", INK, SEPIA, 1.5)
    for i in range(5):
        x = 180 + i * 200
        y = 1560 - (i % 2) * 10
        b += path(f"M{x-60},{y-60} C{x-60},{y-90} {x+40},{y-95} {x+55},{y-80} L{x+80},{y-120} L{x+92},{y-110} L{x+70},{y-70} C{x+70},{y-55} {x+50},{y-50} {x+45},{y-50} L{x+48},{y} L{x+38},{y} L{x+32},{y-48} L{x-38},{y-48} L{x-44},{y} L{x-54},{y} L{x-52},{y-55} Z", INK, SEPIA, 1.4)
        b += figure(x, y - 82, 90, "seat", cloak=True, rim=SEPIA)
        b += rect(x + 22, y - 260, 4, 190, SEPIA)
    return b


def s28(r):
    b = sky([(0, "#1d1c1b"), (1, "#2c2925")])
    for side in (-1, 1):
        for i in range(5):
            x = 600 + side * (250 + i * 30) - (60 if side < 0 else 0)
            y = 1400 - i * 110
            w = 260 - i * 30
            hx = x - w if side < 0 else x
            b += house(hx, y, w, 520 - i * 70, 120 - i * 10)
            b += rect(hx + w * .3, y - 300 + i * 30, w * .2, 60, "url(#h1)")
    b += path("M450,1860 L560,1000 L640,1000 L750,1860 Z", "#3a3530")
    b += path("M450,1860 L560,1000 L640,1000 L750,1860 Z", "url(#h3)")
    # carreta
    b += rect(680, 1380, 200, 70, INK, f'stroke="{SEPIA}" stroke-width="1.5"')
    b += circle(710, 1470, 34, "none", f'stroke="{INK}" stroke-width="8"') + circle(850, 1470, 34, "none", f'stroke="{INK}" stroke-width="8"')
    b += path("M680,1400 L600,1440", "none", INK, 6)
    b += figure(470, 1560, 300, "walk", cloak=True, hood=True, rim=SEPIA)
    for _ in range(14):
        b += f'<ellipse cx="{r.uniform(-100,W+100):.0f}" cy="{r.uniform(400,1800):.0f}" rx="{r.uniform(200,500):.0f}" ry="{r.uniform(40,90):.0f}" fill="#bdb3a0" opacity=".14" filter="url(#blur)"/>'
    return b


def s29(r):
    b = sky([(0, "#0e0909"), (.6, "#2a110c"), (1, INK)])
    # catedral
    cx = 600
    b += rect(cx - 280, 400, 560, 900, "#1b1512", f'stroke="{SEPIA}" stroke-width="1.5"')
    for sx in (-210, 210):
        b += rect(cx + sx - 70, 250, 140, 1050, "#1b1512", f'stroke="{SEPIA}" stroke-width="1.5"')
        b += path(f"M{cx+sx-70},250 L{cx+sx},40 L{cx+sx+70},250 Z", "#1b1512", SEPIA, 1.5)
        for k in range(4):
            b += path(f"M{cx+sx-20},{400+k*200} v80 a20,20 0 0 1 40,0 v-80 Z", "#000", SEPIA, 1)
    b += circle(cx, 640, 110, "none", f'stroke="{SEPIA}" stroke-width="3"')
    for i in range(12):
        a = math.radians(i * 30)
        b += path(f"M{cx},640 L{f(cx+math.cos(a)*110)},{f(640+math.sin(a)*110)}", "none", SEPIA, 2)
    b += path(f"M{cx-90},1300 L{cx-90},950 C{cx-90},850 {cx+90},850 {cx+90},950 L{cx+90},1300 Z", "#000", SEPIA, 1.5)
    b += glow(600, 1300, 520, "gRed", .9)
    b += flame(600, 1360, 150, r)
    b += path("M-60,1360 L1260,1360 L1260,1860 L-60,1860 Z", INK)
    for row in range(3):
        for i in range(16):
            x = 40 + i * 75 + row * 30 + r.uniform(-10, 10)
            y = 1440 + row * 110
            h = 160 + row * 60
            b += figure(x, y, h, "stand", arm="raise" if r.random() < .4 else None, cloak=True, hood=r.random() < .5, rim=BLOOD if row == 0 else SEPIA)
            if r.random() < .3:
                b += flame(x + h * .23, y - h * 1.07, 6 + row * 2, r)
    return b


def s30(r):
    b = rect(0, 0, W, H, "#0d0a09")
    for i in range(4):
        x = 100 + i * 340
        b += path(f"M{x},1860 L{x},500 C{x},250 {x+340},250 {x+340},500", "none", DUSK, 40)
        b += path(f"M{x},1860 L{x},500 C{x},250 {x+340},250 {x+340},500", "none", SEPIA, 1.5)
    b += glow(600, 1180, 520, "gGold", .5)
    # mesa
    b += path("M150,1300 L1050,1300 L1150,1460 L50,1460 Z", "#2a1d14", BONE, 2)
    b += path("M150,1300 L1050,1300 L1150,1460 L50,1460 Z", "url(#hi)")
    b += path("M440,1340 L760,1340 L790,1420 L410,1420 Z", BONE)
    for i in range(6):
        b += rect(460 + 0, 1355 + i * 10, 300 - i * 6, 2, SEPIA)
    b += circle(700, 1405, 14, RED) + glow(700, 1405, 30, "gRed", .6)
    for x in (300, 900):
        b += rect(x - 10, 1230, 20, 70, BONE) + flame(x, 1232, 18, r)
    for i, x in enumerate((220, 420, 600, 780, 980)):
        b += figure(x, 1300, 420, "stand", cloak=True, hair=True, flip=x > 600, arm="fwd" if i == 2 else None)
        hx = x + (3 if x <= 600 else -3)
        b += f'<ellipse cx="{hx}" cy="{1300-4.2*89}" rx="26" ry="15" fill="{BONE}"/>'
        b += circle(hx - 9, 1300 - 4.2 * 89, 3.5, INK) + circle(hx + 9, 1300 - 4.2 * 89, 3.5, INK)
        for k in range(3):
            b += thread(x + r.uniform(-60, 60), M, x + r.uniform(-30, 30), 1300 - 4.2 * 80, r, 1.4, 60, .6)
    return b


def s31(r):
    b = sky([(0, "#0a0c14"), (.5, "#14171f"), (1, INK)])
    b += stars(r, 120, 520) + moon(220, 220, 40)
    # montaña de plata
    b += path("M640,820 L860,420 L940,520 L1010,380 L1260,820 Z", "#c9c6c0", BONE, 2)
    b += path("M640,820 L860,420 L940,520 L1010,380 L1260,820 Z", "url(#hi)")
    b += path("M-60,800 L1260,800 L1260,1860 L-60,1860 Z", "#0f1118")
    b += path("M-60,800 L1260,800 L1260,1860 L-60,1860 Z", "url(#hw)")
    # barco en corte
    b += path("M140,1000 L1060,1000 L960,1420 L240,1420 Z", "#1c140e", BONE, 2.5)
    b += path("M140,1000 L1060,1000 L960,1420 L240,1420 Z", "url(#h3)")
    b += rect(180, 1000, 840, 20, BONE)
    for x, h in ((420, 640), (760, 560)):
        b += rect(x - 7, 1000 - h, 14, h, INK, f'stroke="{SEPIA}" stroke-width="1"')
        b += path(f"M{x-170},{1000-h+60} Q{x},{1000-h+30} {x+170},{1000-h+60} L{x+150},{1000-h*.35} Q{x},{1000-h*.4} {x-150},{1000-h*.35} Z", "#cfc6b0")
        b += path(f"M{x-170},{1000-h+60} Q{x},{1000-h+30} {x+170},{1000-h+60} L{x+150},{1000-h*.35} Q{x},{1000-h*.4} {x-150},{1000-h*.35} Z", "url(#hi)")
    # bodega con ataúd
    b += glow(560, 1250, 260, "gGold", .7)
    b += rect(548, 1080, 6, 60, SEPIA) + rect(540, 1140, 22, 30, GOLD) + glow(551, 1155, 50, "gGold", .8)
    b += path("M380,1360 L460,1250 L720,1250 L800,1360 Z", "#3a2416", BONE, 2)
    b += path("M440,1270 L740,1270 L770,1300 L410,1300 Z", "#2a1a10")
    for _ in range(14):
        b += circle(r.uniform(450, 740), r.uniform(1262, 1290), r.uniform(4, 9), "#4a3322")
    return b


def s32(r):
    b = sky([(0, "#4a5266"), (.4, "#8d8c95"), (.55, "#c9b9a5"), (.62, "#3a3a44"), (1, "#151820")])
    # palacio
    b += rect(60, 560, 1080, 420, "#2a2d36", f'stroke="{BONE}" stroke-width="1.5"')
    for i in range(14):
        x = 90 + i * 75
        b += rect(x, 640, 40, 120, GOLD, 'opacity=".9"') + glow(x + 20, 700, 50, "gGold", .5)
        b += rect(x, 820, 40, 110, GOLD, 'opacity=".9"')
        b += rect(x + 50, 560, 14, 420, BONE, 'opacity=".5"')
    b += rect(40, 540, 1120, 24, BONE)
    for i in range(7):
        x = 130 + i * 150
        b += figure(x + 20, 755, 90, "stand", gown=i % 2 == 0, fill=INK, rim=None)
    # canal helado
    b += path("M-60,1000 L1260,1000 L1260,1860 L-60,1860 Z", "#cfd4d8")
    b += path("M-60,1000 L1260,1000 L1260,1860 L-60,1860 Z", "url(#hi)", extra='opacity=".25"')
    for i in range(12):
        b += path(f"M{f(r.uniform(-60,W))},{f(r.uniform(1050,1800))} l{f(r.uniform(80,300))},{f(r.uniform(-30,30))} l{f(r.uniform(30,90))},{f(r.uniform(10,50))}", "none", "#8a96a3", 1.5)
    b += rect(60, 980, 1080, 30, "#3a3d46")
    b += f'<g transform="translate(0,1990) scale(1,-1)" opacity=".2">' + rect(60, 560, 1080, 420, GOLD) + "</g>"
    b += figure(780, 1600, 520, "stand", cloak=True, gown=True, fill="#e9e6df", rim=INK, eyes=BLOOD)
    b += f'<ellipse cx="760" cy="1610" rx="200" ry="20" fill="#000" opacity=".25"/>'
    return b


def s33(r):
    b = sky([(0, "#1a1512"), (.5, "#4a3022"), (.7, "#a35b2c"), (.76, "#2a1d16"), (1, INK)])
    b += glow(330, 1100, 240, "gGold", .8) + circle(330, 1100, 50, "#f6dc98")
    b += glow(900, 1080, 320, "gBone", .9) + circle(900, 1080, 70, "#fff6e0", 'filter="url(#glow)"')
    for i in range(6):
        b += path(f"M{f(r.uniform(100,1100))},1100 C{f(r.uniform(0,1200))},800 {f(r.uniform(0,1200))},500 {f(r.uniform(0,1200))},{f(r.uniform(100,300))}", "none", "#1b1410", r.uniform(60, 140), 'opacity=".55" filter="url(#blur)"')
    for x, h in ((80, 520), (210, 340), (420, 600), (560, 300), (760, 460), (980, 560), (1100, 300)):
        b += rect(x, 1180 - h, 110, h, INK, f'stroke="{SEPIA}" stroke-width="1.2"')
        b += path(f"M{x},{1180-h} l30,-40 l20,30 l25,-60 l35,70 Z", INK)
        for k in range(int(h / 70)):
            b += rect(x + 20, 1180 - h + 30 + k * 70, 22, 28, "#000") + rect(x + 64, 1180 - h + 30 + k * 70, 22, 28, "#2a1d16")
    b += path("M-60,1180 L1260,1180 L1260,1860 L-60,1860 Z", "#120e0b")
    for _ in range(50):
        x, y = r.uniform(M, W - M), r.uniform(1200, 1750)
        b += path(f"M{f(x)},{f(y)} l{f(r.uniform(20,60))},{f(r.uniform(-20,10))} l{f(r.uniform(10,40))},{f(r.uniform(10,30))} Z", "#2a2420", SEPIA, 1)
    b += figure(600, 1560, 330, "stand", cloak=True, fill="#ded6c6", rim=INK)
    return b


def s34(r):
    b = rect(0, 0, W, H, "#0f0d0c")
    # bóveda de la estación
    for i in range(7):
        y = 200 + i * 60
        b += path(f"M{M},{y+420} Q600,{y-200} {W-M},{y+420}", "none", SEPIA, 2, 'opacity=".5"')
    for i in range(8):
        x = 100 + i * 145
        b += path(f"M{x},700 L{x},200", "none", SEPIA, 1.4, 'opacity=".4"')
    b += path("M-60,1000 L1260,1000 L1260,700 L-60,700 Z", "#16130f")
    for i in range(6):
        b += rect(80 + i * 190, 760, 150, 90, "#2a2620", f'stroke="{SEPIA}" stroke-width="1"') + rect(80 + i * 190, 760, 150, 90, GOLD, 'opacity=".25"')
    b += path("M-60,1000 L1260,1000 L1260,1860 L-60,1860 Z", "#0c0a09")
    for i in range(10):
        b += path(f"M{600-i*130},1860 L600,1000", "none", SEPIA, 1, 'opacity=".25"')
        b += path(f"M{600+i*130},1860 L600,1000", "none", SEPIA, 1, 'opacity=".25"')
    b += glow(600, 980, 260, "gBone", .3) + circle(600, 300, 40, "none", f'stroke="{BONE}" stroke-width="3"')
    b += path("M600,300 L600,275 M600,300 L618,308", "none", BONE, 3)
    # mesas
    for x in (360, 840):
        b += f'<ellipse cx="{x}" cy="1330" rx="150" ry="34" fill="#2a2420" stroke="{BONE}" stroke-width="2"/>'
        b += rect(x - 8, 1340, 16, 300, INK)
    b += figure(300, 1600, 420, "seat", hair=True, fill="#1b1714", rim=BONE)
    b += path("M372,1290 L392,1290 L389,1318 L375,1318 Z", BONE) + path("M383,1288 q4,-20 -2,-36 M388,1288 q6,-18 0,-34", "none", BONE, 1.4, 'opacity=".6"')
    phone = rect(392, 1300, 26, 40, "#0a0a0a", f'stroke="{SEPIA}" stroke-width="1"')
    b += f'<g transform="rotate(-10 410 1320)">{phone}</g>'
    b += glow(405, 1320, 60, "gBlue", .9) + rect(398, 1306, 16, 28, BLUE, 'opacity=".8"')
    b += figure(900, 1600, 430, "seat", gown=True, hair=True, fill="#e3ddd2", rim=INK, eyes=BLOOD, flip=True)
    b += glow(810, 1300, 50, "gBlue", .7) + rect(800, 1286, 22, 30, BLUE, 'opacity=".8"')
    return b


def s35(r):
    b = sky([(0, "#dfe7ee"), (.06, "#9fb4c4"), (.12, "#1a2430"), (1, "#05080c")])
    for i in range(10):
        b += path(f"M{f(r.uniform(0,W))},{M} l{f(r.uniform(-80,80))},{f(r.uniform(60,140))}", "none", "#e9f2f8", 2, 'opacity=".6"')
    # nervaduras de bóveda
    for i in range(9):
        x = 600 + (i - 4) * 150
        b += path(f"M{x},1860 L{f(600+(x-600)*.25)},760 Q600,300 {f(600-(x-600)*.25)},760", "none", "#2a3644", 3, 'opacity=".7"')
    # filas de servidores en perspectiva
    vp = (600, 820)
    for side in (-1, 1):
        for row in range(3):
            xa = 600 + side * (90 + row * 160)
            xb = 600 + side * (520 + row * 520)
            b += path(f"M{f(600+side*(30+row*45))},{vp[1]-200+row*10} L{f(xb)},{-60+row*200} L{f(xb)},{1860} L{f(600+side*(30+row*45))},{vp[1]+40} Z", "#0b1118", "#2c3a4a", 1.5)
            for k in range(60):
                t = r.random() ** 1.6
                x = 600 + side * (30 + row * 45) + (xb - 600 - side * (30 + row * 45)) * t
                ytop = vp[1] - 200 + row * 10 + ((-60 + row * 200) - (vp[1] - 200 + row * 10)) * t
                ybot = vp[1] + 40 + (1860 - vp[1] - 40) * t
                y = r.uniform(ytop, ybot)
                b += circle(x, y, 1 + 3 * t, BLUE, 'filter="url(#glow)"')
    b += glow(600, 800, 160, "gBlue", .6)
    b += path("M-60,1500 L1260,1500 L1260,1860 L-60,1860 Z", "#0a0f15")
    for i in range(12):
        b += path(f"M{600-i*110},1860 L600,1500 L{600+i*110},1860", "none", "#1d2a38", 1)
    # rosa roja en el suelo
    b += glow(600, 1640, 160, "gRed", .9)
    b += path("M430,1660 C500,1640 560,1650 590,1640", "none", "#2a3a22", 6)
    for i in range(10):
        b += f'<path d="M620,1650 C590,1620 600,1595 620,1590 C640,1595 650,1620 620,1650 Z" fill="{BLOOD if i%2 else RED}" stroke="{INK}" stroke-width="1.5" transform="rotate({i*36} 620 1630)"/>'
    b += circle(620, 1630, 14, RED, f'stroke="{INK}" stroke-width="2"')
    return b


def s36(r):
    b = sky([(0, "#0e1220"), (.2, "#1a1626"), (1, INK)])
    b += stars(r, 30, 160)
    for i in range(24):
        x = M + i * 47
        h = r.uniform(60, 220)
        b += rect(x, 380 - h, 40, h, INK, f'stroke="{SEPIA}" stroke-width="1"')
        for _ in range(int(h / 20)):
            b += rect(x + r.choice([6, 17, 28]), 380 - h + r.uniform(8, h - 10), 5, 4, GOLD, f'opacity="{r.uniform(.3,.9):.2f}"')
    b += rect(0, 380, W, 12, ASH)
    for k, y0 in enumerate((392, 560, 760, 980, 1180)):
        b += ridge(r, y0, 10, 80, [ASH, "#2a2420", DUSK, NIGHT, INK][k], SEPIA, 1.3, ["h1", "h3", "h1", "h3", None][k])
    b += glow(600, 1450, 520, "gRed", .7)
    for i in range(30):
        b += thread(M + 10 + i * 37, 388, 600 + r.uniform(-30, 30), 1360, r, r.uniform(1.2, 3), 200)
    # rostro gigante con ojos que se abren
    b += f'<ellipse cx="600" cy="1460" rx="400" ry="230" fill="#0a0707" stroke="{BONE}" stroke-width="2"/>'
    b += f'<ellipse cx="600" cy="1460" rx="400" ry="230" fill="url(#h3)"/>'
    b += path("M300,1600 C360,1700 840,1700 900,1600", "none", SEPIA, 1.5, 'opacity=".5"')
    b += path("M600,1420 L585,1530 L615,1530", "none", SEPIA, 2, 'opacity=".7"')
    for ex in (470, 730):
        b += f'<path d="M{ex-70},1440 Q{ex},1410 {ex+70},1440 Q{ex},1452 {ex-70},1440 Z" fill="{BLOOD}" filter="url(#glow)"/>'
        b += path(f"M{ex-80},1440 Q{ex},1400 {ex+80},1440", "none", BONE, 2)
    b += f'<g filter="url(#glow)"><path d="M600,1330 l18,26 l-18,26 l-18,-26 Z" fill="{BLOOD}"/></g>'
    b += glow(600, 1356, 70, "gRed", 1)
    b += path("M555,1590 L645,1590", "none", BONE, 2, 'opacity=".5"')
    return b


SCENES = [globals()["s%02d" % i] for i in range(37)]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    which = [int(a) for a in sys.argv[2:]] or range(37)
    for i in which:
        random.seed(1000 + i)
        rng = random.Random(i * 7919 + 13)
        (out / f"{i:02d}.svg").write_text(compose(SCENES[i](rng)), encoding="utf-8")
    print(f"{len(list(which))} láminas en {out}")


if __name__ == "__main__":
    main()
