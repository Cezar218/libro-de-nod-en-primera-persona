#!/usr/bin/env python3
"""Portada cuadrada del audiolibro (3000x3000 PNG) para Spotify for Authors.

Uso: python3 herramientas/portada_audiolibro.py
Escribe audiolibro/portada/portada-audiolibro-3000.png
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTE = os.path.expanduser("~/.fonts/EBGaramond[wght].ttf")
CURSIVA = os.path.expanduser("~/.fonts/EBGaramond-Italic[wght].ttf")
if not os.path.exists(FUENTE):
    FUENTE = os.path.expanduser("~/.fonts/EBGaramond%5Bwght%5D.ttf")
    CURSIVA = os.path.expanduser("~/.fonts/EBGaramond-Italic%5Bwght%5D.ttf")
L = 3000
HUESO = (232, 222, 200)
ROJO = (176, 18, 24)


def fuente(ruta, tam, peso):
    f = ImageFont.truetype(ruta, tam)
    try:
        f.set_variation_by_axes([peso])
    except Exception:
        pass
    return f


def centrado(d, y, texto, f, color, espaciado=0):
    if espaciado:
        anchos = [d.textlength(c, font=f) for c in texto]
        total = sum(anchos) + espaciado * (len(texto) - 1)
        x = (L - total) / 2
        for c, a in zip(texto, anchos):
            d.text((x, y), c, font=f, fill=color)
            x += a + espaciado
    else:
        w = d.textlength(texto, font=f)
        d.text(((L - w) / 2, y), texto, font=f, fill=color)


def main():
    random.seed(7)
    # Fondo: negro con un resplandor rojo muy oscuro que sube desde abajo
    fondo = Image.new("RGB", (L, L), (8, 6, 7))
    brillo = Image.new("L", (L, L), 0)
    db = ImageDraw.Draw(brillo)
    for r in range(1500, 0, -20):
        db.ellipse((L / 2 - r * 1.3, 2350 - r, L / 2 + r * 1.3, 2350 + r), fill=int(70 * (1 - r / 1500) ** 1.6))
    brillo = brillo.filter(ImageFilter.GaussianBlur(60))
    fondo = Image.composite(Image.new("RGB", (L, L), (90, 8, 12)), fondo, brillo)

    # Hilos rojos que bajan desde arriba hacia la marca
    hilos = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hilos)
    cx, cy = L / 2, 1330
    for i in range(23):
        x0 = 150 + i * (L - 300) / 22 + random.uniform(-40, 40)
        pts = []
        for t in [k / 60 for k in range(61)]:
            x = x0 + (cx - x0) * t ** 1.4 + math.sin(t * 9 + i) * 18 * (1 - t)
            y = -20 + (cy - 150 + 20) * t
            pts.append((x, y))
        dh.line(pts, fill=ROJO + (int(60 + 70 * random.random()),), width=3)
    fondo.paste(hilos, (0, 0), hilos)

    # La marca: un trazo rojo vertical con un resplandor
    glow = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    dg.ellipse((cx - 260, cy - 300, cx + 260, cy + 300), fill=(200, 20, 30, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    fondo.paste(glow, (0, 0), glow)
    # La marca: un ojo rojo, almendrado, con pupila vertical
    marca = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    dm = ImageDraw.Draw(marca)
    an, al = 330, 150
    arriba = [(cx + an * math.cos(t), cy - al * math.sin(t)) for t in [math.pi * k / 80 for k in range(81)]]
    abajo = [(cx - an * math.cos(t), cy + al * math.sin(t)) for t in [math.pi * k / 80 for k in range(81)]]
    contorno = [(x, y + (-1 if y < cy else 1) * 0) for x, y in arriba + abajo]
    # puntas afiladas: estrechar los extremos
    contorno = [(x, cy + (y - cy) * (1 - (abs(x - cx) / an) ** 6)) for x, y in contorno]
    dm.polygon(contorno, fill=(30, 4, 6, 255))
    dm.line(contorno + [contorno[0]], fill=(214, 28, 36, 255), width=16, joint="curve")
    dm.ellipse((cx - 118, cy - 118, cx + 118, cy + 118), fill=(196, 22, 30, 255))
    dm.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(236, 48, 44, 255))
    dm.ellipse((cx - 22, cy - 98, cx + 22, cy + 98), fill=(6, 2, 3, 255))
    # recortar el iris al contorno del ojo
    mascara = Image.new("L", (L, L), 0)
    ImageDraw.Draw(mascara).polygon(contorno, fill=255)
    mascara = mascara.filter(ImageFilter.MaxFilter(17))
    marca.putalpha(Image.composite(marca.getchannel("A"), Image.new("L", (L, L), 0), mascara))
    suave = marca.filter(ImageFilter.GaussianBlur(1.5))
    fondo.paste(suave, (0, 0), suave)

    d = ImageDraw.Draw(fondo)
    # Texto
    f_tit = fuente(FUENTE, 250, 500)
    centrado(d, 1780, "EL PRIMER HIJO", f_tit, HUESO, espaciado=18)
    centrado(d, 2060, "DE LA NOCHE", f_tit, HUESO, espaciado=18)
    centrado(d, 2400, "Memorias del primer padre", fuente(CURSIVA, 120, 400), (200, 186, 160))
    d.line([(L / 2 - 260, 2610), (L / 2 + 260, 2610)], fill=ROJO, width=6)
    centrado(d, 2680, "CESAR VELANDIA", fuente(FUENTE, 130, 600), HUESO, espaciado=22)
    centrado(d, 150, "AUDIOLIBRO", fuente(FUENTE, 80, 500), (190, 175, 150), espaciado=30)

    salida = os.path.join(RAIZ, "audiolibro", "portada", "portada-audiolibro-3000.png")
    fondo.save(salida, optimize=True)
    fondo.resize((800, 800), Image.LANCZOS).save("/tmp/claude-0/s/888949918126/scratchpad/portada-vista.png")
    print(salida)


if __name__ == "__main__":
    main()
