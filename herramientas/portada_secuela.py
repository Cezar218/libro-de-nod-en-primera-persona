#!/usr/bin/env python3
"""Imagen tipo portada de la segunda parte, con los cuatro personajes en 2030.

Uso: python3 herramientas/portada_secuela.py
Lee portada/secuela/cuatro.jpg y escribe portada/secuela/portada-secuela.jpg (1440 x 2560).
Mismo diseño que la saga: Cinzel en versalitas espaciadas, cursiva EB Garamond y línea roja.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
F = RAIZ / "herramientas" / "fuentes"
DIR = RAIZ / "portada" / "secuela"
W, H = 1440, 2560
HUESO = (233, 223, 201)
SEPIA = (190, 176, 152)
ROJO = (196, 42, 37)


def fuente(nombre, tam):
    return ImageFont.truetype(str(F / nombre), tam)


def espaciado(d, cx, y, texto, f, color, sep):
    anchos = [d.textlength(c, font=f) for c in texto]
    x = cx - (sum(anchos) + sep * (len(texto) - 1)) / 2
    for c, a in zip(texto, anchos):
        d.text((x, y), c, font=f, fill=color, anchor="ls")
        x += a + sep


def degradado(alto_ini, alto_fin, fuerza, desde_arriba=False):
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        yy = H - 1 - y if desde_arriba else y
        t = max(0.0, min(1.0, (yy - alto_ini) / (alto_fin - alto_ini)))
        g.putpixel((0, y), int(fuerza * t ** 1.4))
    negro = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    negro.putalpha(g.resize((W, H)))
    return negro


def main():
    im = Image.open(DIR / "cuatro.jpg").convert("RGB")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS).crop((0, 0, W, H)).convert("RGBA")
    im = Image.alpha_composite(im, degradado(H * 0.70, H * 0.93, 245))          # suelo oscuro para el título
    im = Image.alpha_composite(im, degradado(H * 0.90, H * 1.0, 170, True))     # un poco de sombra arriba

    texto = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(texto)
    espaciado(d, W / 2, 150, "CESAR VELANDIA", fuente("Cinzel-normal-400.ttf", 54), HUESO, 16)
    d.text((W / 2, 2105), "EL PRIMER HIJO", font=fuente("Cinzel-normal-400.ttf", 92), fill=(214, 203, 178), anchor="ms")
    d.text((W / 2, 2250), "DE LA NOCHE", font=fuente("Cinzel-normal-600.ttf", 140), fill=HUESO, anchor="ms")
    d.rectangle((W / 2 - 150, 2300, W / 2 + 150, 2305), fill=ROJO)
    espaciado(d, W / 2, 2395, "SEGUNDA PARTE", fuente("Cinzel-normal-400.ttf", 60), HUESO, 20)
    d.text((W / 2, 2480), "Memorias del primer padre", font=fuente("EBGaramond-italic-400.ttf", 62),
           fill=SEPIA, anchor="ms")
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sombra.putalpha(texto.getchannel("A").filter(ImageFilter.GaussianBlur(12)).point(lambda v: min(255, v * 2)))
    im = Image.alpha_composite(Image.alpha_composite(im, sombra), texto)
    sal = DIR / "portada-secuela.jpg"
    im.convert("RGB").save(sal, quality=94)
    print(f"Listo: {sal.relative_to(RAIZ)} ({W} x {H})")


if __name__ == "__main__":
    main()
