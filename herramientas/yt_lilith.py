#!/usr/bin/env python3
"""Imagen de YouTube (1920 x 1080) para el prólogo de las Memorias de Lilith.

Uso: python3 herramientas/yt_lilith.py
Escribe entrega/Instagram/05-lilith-prologo-youtube.jpg
La ilustración (desierto de noche, la roca negra con la puerta encendida y el hilo
fino que sale de ella) está dibujada aquí mismo en SVG, a la espera de la portada.
"""
import json, random, subprocess, tempfile
from pathlib import Path
import instagram as ig

ACENTO = "#b8c6dc"  # plata de luna; el oro, el rojo y el ámbar ya son de los otros tres libros
SALIDA = ig.SALIDA / "05-lilith-prologo-youtube.jpg"


def ilustracion():
    r = random.Random(7)
    estrellas = "".join(
        f'<circle cx="{r.uniform(0, 840):.0f}" cy="{r.uniform(0, 470):.0f}" r="{r.choice([0.8, 1, 1.2, 1.6]):.1f}" '
        f'fill="#e9dfc9" opacity="{r.uniform(.35, .95):.2f}"/>' for _ in range(170))
    estratos = "".join(
        f'<path d="M0 {y} C 200 {y - 14}, 420 {y + 12}, 840 {y - 6} L840 840 L0 840 Z" fill="{c}"/>'
        for y, c in [(640, "#2a221c"), (705, "#221b16"), (770, "#1a1512")])
    rayas = "".join(
        f'<path d="M{x} {y} l 26 -4" stroke="#6b5a48" stroke-width="1" opacity=".45"/>'
        for x, y in [(r.uniform(0, 820), r.uniform(650, 830)) for _ in range(90)])
    return f"""
<svg viewBox="0 0 840 840" width="840" height="840" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="cielo" cx="50%" cy="30%" r="80%">
      <stop offset="0" stop-color="#1c2233"/><stop offset=".6" stop-color="#0e1019"/><stop offset="1" stop-color="#07080c"/>
    </radialGradient>
    <radialGradient id="luna" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#f3efe4"/><stop offset=".7" stop-color="#d9d6cc"/><stop offset="1" stop-color="#d9d6cc" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="fuego" cx="50%" cy="60%" r="60%">
      <stop offset="0" stop-color="#ffd38a"/><stop offset=".5" stop-color="#d96a2b"/><stop offset="1" stop-color="#5a1d0e"/>
    </radialGradient>
    <radialGradient id="halo" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#d96a2b" stop-opacity=".55"/><stop offset="1" stop-color="#d96a2b" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="840" height="840" fill="url(#cielo)"/>
  {estrellas}
  <circle cx="640" cy="150" r="46" fill="url(#luna)"/>
  <circle cx="657" cy="140" r="40" fill="#10131d"/>
  <path d="M0 560 C 150 520, 260 540, 380 555 C 520 572, 650 520, 840 545 L840 840 L0 840 Z" fill="#3a2f26"/>
  <path d="M0 600 C 180 575, 330 610, 470 598 C 610 586, 720 610, 840 596 L840 840 L0 840 Z" fill="#30271f"/>
  <path d="M300 600 L318 330 C 330 300, 360 285, 400 282 L452 286 C 500 292, 520 318, 528 345 L560 600 Z"
        fill="#050506" stroke="#2c3040" stroke-width="2"/>
  <path d="M330 600 L345 380 L380 340 M520 600 L506 400 L470 330" stroke="#1a1d28" stroke-width="2" fill="none"/>
  <circle cx="430" cy="548" r="90" fill="url(#halo)"/>
  <path d="M410 600 L410 520 C 410 500, 450 500, 450 520 L450 600 Z" fill="url(#fuego)"/>
  {estratos}{rayas}
  <path d="M430 598 C 470 640, 560 650, 610 690 C 660 730, 700 760, 840 770" stroke="{ACENTO}" stroke-width="2.4" fill="none" opacity=".95"/>
  <path d="M430 598 C 380 650, 250 670, 190 720 C 140 760, 70 790, 0 800" stroke="{ACENTO}" stroke-width="1.4" fill="none" opacity=".55"/>
  <path d="M200 566 C 205 548, 222 540, 250 541 C 275 542, 288 552, 292 568 Z" fill="#0b0b0d"/>
  <g transform="translate(231 498) scale(.8)" fill="#050506">
    <path d="M0 22 C 0 6, 12 0, 20 0 C 28 0, 40 6, 40 22 C 40 40, 30 52, 20 56 C 10 52, 0 40, 0 22 Z"/>
    <path d="M6 4 L2 -8 L12 1 Z M34 4 L38 -8 L28 1 Z"/>
  </g>
</svg>"""


def pagina():
    css = f"""
    .fondo2 {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 28% 50%, #1a1d29 0%, #0c0d12 55%, #060608 100%); }}
    .cuad {{ position: absolute; top: 120px; left: 130px; width: 840px; height: 840px;
             box-shadow: 0 30px 90px rgba(0,0,0,.85); }}
    .txt {{ position: absolute; top: 0; bottom: 0; left: 1060px; right: 90px; display: flex;
            flex-direction: column; justify-content: center; }}
    .a {{ font-family: Cinzel; font-size: 30px; letter-spacing: 8px; color: {ACENTO}; }}
    .t2 {{ font-family: Cinzel; font-size: 118px; font-weight: 600; letter-spacing: 3px; line-height: 1.05; margin-top: 34px; }}
    .s {{ font-size: 52px; font-style: italic; margin-top: 10px; }}
    .linea {{ width: 200px; height: 2px; background: {ACENTO}; margin: 44px 0; }}
    .p {{ font-family: Cinzel; font-size: 34px; letter-spacing: 6px; color: #e9dfc9; }}
    .q {{ font-size: 44px; font-style: italic; margin-top: 10px; color: #cfc6b0; }}
    .m {{ font-size: 32px; font-style: italic; margin-top: 40px; color: #9a927f; }}
    """
    return ig.pagina(f"""<div class="fondo2"></div><div class="grano"></div>
      <div class="cuad">{ilustracion()}</div>
      <div class="txt"><div class="a">SAGA DEL LIBRO DE NOD</div>
      <div class="t2">LA PRIMERA</div><div class="s">Memorias de Lilith</div>
      <div class="linea"></div><div class="p">PRÓLOGO</div>
      <div class="q">Lo que Caín no os contó</div>
      <div class="m">Narrado con voz digital</div></div>""", css)


if __name__ == "__main__":
    tmp = Path(tempfile.mkdtemp())
    (tmp / "p.html").write_text(pagina())
    (tmp / "j.json").write_text(json.dumps([dict(html=str(tmp / "p.html"), out=str(SALIDA), w=1920, h=1080)]))
    subprocess.run(["node", str(ig.RAIZ / "herramientas/capturar.js"), str(tmp / "j.json")], check=True)
    print(SALIDA)
