#!/usr/bin/env python3
"""Tapa de *El tercer hijo* en tapa blanda para KDP: contraportada, lomo y portada en una pieza.

Uso: python3 herramientas/tapa_tercer.py SALIDA.html PAGINAS [crema|blanco]
Escribe el HTML a 300 ppp y en la última línea de la salida estándar
el ancho y el alto en píxeles. herramientas/tapa_tercer.sh lo convierte en PDF.

Medidas de KDP para 6 x 9 pulgadas, con sangrado de 0,125" por cada lado:
  lomo = páginas x 0,0025" (papel crema) o x 0,002252" (papel blanco)
  ancho = 0,125 + 6 + lomo + 6 + 0,125;  alto = 0,125 + 9 + 0,125
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ilustrar as il  # noqa: E402
import portada_tercer as portada  # noqa: E402

ACENTO = portada.ACENTO
PPP = 300
SANGRADO = 0.125
CORTE_W, CORTE_H = 6.0, 9.0
GROSOR = {"crema": 0.0025, "blanco": 0.002252}

SINOPSIS = [
    "Nació para ocupar el sitio de un muerto. Set, el tercer hijo de Adán y Eva, creció "
    "en una casa donde nadie nombraba al hermano mayor.",
    "Un día subió al valle abandonado y encontró trigo creciendo alrededor del altar de "
    "Abel. Entonces oyó cantar a la tierra. Ese canto, que solo despierta en un niño si "
    "alguien se lo canta antes de que hable, es lo contrario de la sangre de Caín: no ata "
    "a los muertos, une a los vivos.",
    "Set murió a los novecientos doce años y no se fue. Desde dentro de los suyos oyó el "
    "Diluvio, los jinetes de la estepa, las cúpulas de cobre y la ciudad que se hundió en "
    "un lago, hasta que el hilo llegó, más fuerte que nunca, a un niño de Sighişoara.",
    "<em>El tercer hijo</em> es la precuela de <em>La sangre de Set</em>: diez mil años "
    "contados por el hermano al que Caín nunca conoció.",
]
CITA = "«Tuve miedo.<br>Y mandé a buscarlo de todas formas.»"


def px(pulgadas):
    return round(pulgadas * PPP)


def html(paginas, papel="crema"):
    lomo = paginas * GROSOR[papel]
    W = px(2 * SANGRADO + 2 * CORTE_W + lomo)
    H = px(2 * SANGRADO + CORTE_H)
    contra_w = px(SANGRADO + CORTE_W)      # contraportada, con su sangrado
    lomo_x, lomo_w = contra_w, px(lomo)
    frente_x = lomo_x + lomo_w
    frente_w = W - frente_x                 # portada, con su sangrado
    seg = px(SANGRADO + 0.375)              # margen de seguridad para textos
    arte = portada.svg_arte('preserveAspectRatio="xMidYMid slice" width="100%" height="100%"')
    sinopsis = "".join(f"<p>{t}</p>" for t in SINOPSIS)
    # Hueco para el código de barras que pone KDP: 2 x 1,2" a 0,25" del corte.
    cb_w, cb_h, cb_m = px(2), px(1.2), px(SANGRADO + 0.25)
    texto_lomo = lomo >= 0.5  # KDP solo admite texto en lomos de más de 79 páginas; con holgura
    lomo_html = (f'<div class="lomo-t">EL TERCER HIJO<span>·</span>CESAR VELANDIA</div>'
                 if texto_lomo else "")
    F = portada.FUENTES
    return W, H, f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Cinzel; font-weight: 400; src: url({F}/Cinzel-normal-400.ttf); }}
@font-face {{ font-family: Cinzel; font-weight: 600; src: url({F}/Cinzel-normal-600.ttf); }}
@font-face {{ font-family: Garamond; font-style: normal; src: url({F}/EBGaramond-normal-400.ttf); }}
@font-face {{ font-family: Garamond; font-style: italic; src: url({F}/EBGaramond-italic-400.ttf); }}
html, body {{ margin: 0; background: {il.INK}; }}
.tapa {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: {il.INK}; color: {il.BONE}; }}
.frente {{ position: absolute; left: {frente_x}px; top: 0; width: {frente_w}px; height: {H}px; }}
.frente svg {{ position: absolute; inset: 0; }}
.t {{ position: absolute; left: 0; right: {px(SANGRADO)}px; text-align: center; }}
.titulo {{ top: {px(SANGRADO + 0.62)}px; font: 600 172px/1.04 Cinzel; letter-spacing: 7px; text-shadow: 0 0 40px #000, 0 0 2px #000; }}
.titulo small {{ display: block; font-size: 110px; letter-spacing: 16px; margin-bottom: 20px; color: #cfc4ab; }}
.linea {{ top: {px(SANGRADO + 2.1)}px; left: 37%; right: 37%; height: 3px; background: {ACENTO}; box-shadow: 0 0 14px {ACENTO}; }}
.sub {{ top: {px(SANGRADO + 2.22)}px; font: italic 88px Garamond; color: #d8cdb5; text-shadow: 0 0 24px #000; }}
.autor {{ top: {H - px(SANGRADO + 0.95)}px; font: 400 86px Cinzel; letter-spacing: 18px; text-shadow: 0 0 30px #000, 0 0 30px #000; }}
.contra {{ position: absolute; left: 0; top: 0; width: {contra_w}px; height: {H}px;
  background: radial-gradient(ellipse at 50% 12%, #2a1c0c 0%, {il.INK} 55%); }}
.hilos {{ position: absolute; left: 0; top: 0; width: {contra_w}px; height: {px(2.4)}px; opacity: .55; }}
.contra .bloque {{ position: absolute; left: {seg}px; right: {px(0.5)}px; top: {px(SANGRADO + 1.55)}px; }}
.cita {{ font: italic 80px/1.25 Garamond; text-align: center; color: {il.BONE}; margin: 0 0 {px(0.45)}px; }}
.marca {{ display: block; width: 26px; height: 26px; margin: 0 auto {px(0.4)}px; background: {ACENTO};
  transform: rotate(45deg); box-shadow: 0 0 22px {ACENTO}; }}
.contra p {{ font: 400 50px/1.45 Garamond; margin: 0 0 30px; text-align: justify; hyphens: auto; color: #e3d9c3; }}
.contra p:first-of-type {{ font-size: 56px; text-align: center; color: {il.BONE}; margin-bottom: 44px; }}
.contra p:last-of-type {{ margin-top: 44px; }}
.firma {{ position: absolute; left: {seg}px; bottom: {px(SANGRADO + 0.55)}px; font: 400 44px Cinzel; letter-spacing: 8px; color: {il.SEPIA}; }}
.lomo {{ position: absolute; left: {lomo_x}px; top: 0; width: {lomo_w}px; height: {H}px; background: #100d0c;
  box-shadow: inset 6px 0 14px rgba(0,0,0,.6), inset -6px 0 14px rgba(0,0,0,.6); }}
.lomo-t {{ position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%) rotate(90deg); white-space: nowrap;
  font: 600 {min(70, round(lomo_w * .33))}px Cinzel; letter-spacing: 6px; color: {il.BONE}; }}
.lomo-t span {{ color: {ACENTO}; margin: 0 40px; }}
.lomo-m {{ position: absolute; left: 50%; top: {px(SANGRADO + 0.55)}px; width: 18px; height: 18px; margin-left: -9px;
  background: {ACENTO}; transform: rotate(45deg); box-shadow: 0 0 14px {ACENTO}; }}
</style></head><body><div class="tapa">
<div class="contra">
  <svg class="hilos" viewBox="0 0 {contra_w} {px(2.4)}" preserveAspectRatio="none">{hilos(contra_w, px(2.4))}</svg>
  <div class="bloque"><div class="cita">{CITA}</div><i class="marca"></i>{sinopsis}</div>
  <div class="firma">CESAR VELANDIA</div>
</div>
<div class="lomo"><i class="lomo-m"></i>{lomo_html}</div>
<div class="frente">{arte}
  <div class="t titulo"><small>EL TERCER</small>HIJO</div>
  <div class="t linea"></div>
  <div class="t sub">Memorias de Set</div>
  <div class="t autor">CESAR VELANDIA</div>
</div>
</div><!-- código de barras: {cb_w} x {cb_h} px a {cb_m} px del borde inferior derecho de la contraportada --></body></html>"""


def hilos(w, h):
    import random
    r = random.Random(7)
    out = []
    for i in range(22):
        x0 = r.uniform(0, w)
        d = (f"M{x0:.0f},0 C{x0 + r.uniform(-200, 200):.0f},{h * .4:.0f} "
             f"{w / 2 + r.uniform(-300, 300):.0f},{h * .7:.0f} {w / 2 + r.uniform(-60, 60):.0f},{h:.0f}")
        out.append(f'<path d="{d}" fill="none" stroke="{ACENTO}" stroke-width="{r.uniform(1.5, 3.5):.1f}" opacity="{r.uniform(.3, .8):.2f}"/>')
    return "".join(out)


if __name__ == "__main__":
    salida, paginas = sys.argv[1], int(sys.argv[2])
    papel = sys.argv[3] if len(sys.argv) > 3 else "crema"
    W, H, doc = html(paginas, papel)
    Path(salida).write_text(doc, encoding="utf-8")
    print(f"{W} {H}")
