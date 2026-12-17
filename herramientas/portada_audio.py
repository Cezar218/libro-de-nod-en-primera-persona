#!/usr/bin/env python3
"""Portadas cuadradas (3000 x 3000) de los tres audiolibros, para Spotify for Authors.

Uso: python3 herramientas/portada_audio.py CARPETA   (escribe un HTML por libro)
herramientas/portada_audio.sh los captura en entrega/Audiolibros/<libro>/Portada-audiolibro.jpg.
Usa el mismo dibujo que la portada de cada libro, recortado al cuadrado, con el título encima.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ilustrar as il  # noqa: E402
import portada  # noqa: E402
import portada_sangre  # noqa: E402
import portada_tercer  # noqa: E402

L = 3000
LIBROS = [
    ("El primer hijo de la noche", portada, "EL PRIMER HIJO", "DE LA NOCHE", "Memorias del primer padre", il.BLOOD),
    ("La sangre de Set", portada_sangre, "LA SANGRE", "DE SET", "Memorias del guardián de Tartaria", portada_sangre.ACENTO),
    ("El tercer hijo", portada_tercer, "EL TERCER", "HIJO", "Memorias de Set", portada_tercer.ACENTO),
]


def html(mod, pequeno, grande, sub, acento):
    # Recorte cuadrado de la franja de abajo (y 560-2160): la figura y lo que hay bajo tierra.
    svg = mod.svg_arte('width="100%" height="100%"').replace('viewBox="0 0 1600 2560"', 'viewBox="0 560 1600 1600"', 1)
    F = portada_tercer.FUENTES
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Cinzel; font-weight: 400; src: url({F}/Cinzel-normal-400.ttf); }}
@font-face {{ font-family: Cinzel; font-weight: 600; src: url({F}/Cinzel-normal-600.ttf); }}
@font-face {{ font-family: Garamond; font-style: italic; src: url({F}/EBGaramond-italic-400.ttf); }}
html, body {{ margin: 0; background: {il.INK}; }}
.p {{ position: relative; width: {L}px; height: {L}px; overflow: hidden; }}
.p svg {{ position: absolute; inset: 0; }}
.sombra {{ position: absolute; left: 0; right: 0; top: 0; height: 1000px;
  background: linear-gradient(rgba(0,0,0,.8), rgba(0,0,0,0)); }}
.t {{ position: absolute; left: 0; right: 0; text-align: center; color: {il.BONE}; }}
.autor {{ top: 80px; font: 400 92px Cinzel; letter-spacing: 26px; color: #cfc4ab; text-shadow: 0 0 40px #000; }}
.titulo {{ top: 250px; font: 600 270px/1.0 Cinzel; letter-spacing: 10px; text-shadow: 0 0 60px #000, 0 0 4px #000; }}
.titulo small {{ display: block; font-size: 150px; letter-spacing: 24px; margin-bottom: 18px; color: #e3d9c3; }}
.linea {{ top: 735px; left: 1200px; right: 1200px; height: 4px; background: {acento}; box-shadow: 0 0 20px {acento}; }}
.sub {{ top: 760px; font: italic 96px Garamond; color: #d8cdb5; text-shadow: 0 0 40px #000; }}
</style></head><body><div class="p">{svg}<div class="sombra"></div>
<div class="t autor">CESAR VELANDIA</div>
<div class="t titulo"><small>{pequeno}</small>{grande}</div>
<div class="t linea"></div>
<div class="t sub">{sub}</div>
</div></body></html>"""


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for carpeta, mod, a, b, sub, acento in LIBROS:
        (out / f"{carpeta}.html").write_text(html(mod, a, b, sub, acento), encoding="utf-8")
