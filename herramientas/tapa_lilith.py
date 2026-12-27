#!/usr/bin/env python3
"""Tapa de *La primera. Memorias de Lilith* en tapa blanda para KDP: contraportada, lomo y portada.

Uso: python3 herramientas/tapa_lilith.py SALIDA.html PAGINAS [crema|blanco]
Escribe el HTML a 300 ppp y en la última línea de la salida estándar el ancho y el alto
en píxeles. herramientas/portada_lilith.sh lo convierte en PDF.
Mismas medidas de KDP que las demás tapas de la saga (6 x 9", sangrado de 0,125").
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import portada_lilith as portada  # noqa: E402

ACENTO, HUESO, TINTA = portada.ACENTO, portada.HUESO, portada.TINTA
PPP = 300
SANGRADO = 0.125
CORTE_W, CORTE_H = 6.0, 9.0
GROSOR = {"crema": 0.0025, "blanco": 0.002252}

SINOPSIS = [
    "La hicieron del mismo barro que a Adán, al mismo tiempo, a un brazo de distancia. "
    "No quiso tumbarse debajo de él. Dijo el Nombre y se fue.",
    "Durante diez mil años esperó en una roca negra del desierto de Nod. Despertó a la noche "
    "al hijo expulsado de Adán, se enamoró de él sin haberlo planeado, lo encadenó y lo vio "
    "marcharse. Mientras, los hombres la escribían: en cuencos de barro enterrados boca abajo, "
    "en amuletos sobre las cunas, en el Zohar, en el techo de la Capilla Sixtina, en el "
    "<em>Fausto</em>, en los cuadros de Rossetti. Ninguno le preguntó.",
    "Caín ha contado su historia. Ella la ha leído entera. Ahora contesta, y cuenta lo que "
    "él calló: lo que le prometió la noche en que ella le dio la oscuridad, y por qué en la "
    "víspera de 2030 se pone en camino hacia su tumba.",
    "<em>La primera</em> son las memorias de la mujer a la que convirtieron en demonio por "
    "decir que no.",
]
CITA = "«No me tumbé debajo de nadie.»"


def px(pulgadas):
    return round(pulgadas * PPP)


def html(paginas, papel="crema"):
    lomo = paginas * GROSOR[papel]
    W = px(2 * SANGRADO + 2 * CORTE_W + lomo)
    H = px(2 * SANGRADO + CORTE_H)
    contra_w = px(SANGRADO + CORTE_W)
    lomo_x, lomo_w = contra_w, px(lomo)
    frente_x = lomo_x + lomo_w
    frente_w = W - frente_x
    seg = px(SANGRADO + 0.375)
    arte = portada.svg_arte('preserveAspectRatio="xMidYMid slice" width="100%" height="100%"', 1600, 2400)
    sinopsis = "".join(f"<p>{t}</p>" for t in SINOPSIS)
    cb_w, cb_h, cb_m = px(2), px(1.2), px(SANGRADO + 0.25)
    texto_lomo = lomo >= 0.5
    lomo_html = (f'<div class="lomo-t">LA PRIMERA<span>·</span>CESAR VELANDIA</div>'
                 if texto_lomo else "")
    F = portada.FUENTES
    return W, H, f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Cinzel; font-weight: 400; src: url({F}/Cinzel-normal-400.ttf); }}
@font-face {{ font-family: Cinzel; font-weight: 600; src: url({F}/Cinzel-normal-600.ttf); }}
@font-face {{ font-family: Garamond; font-style: normal; src: url({F}/EBGaramond-normal-400.ttf); }}
@font-face {{ font-family: Garamond; font-style: italic; src: url({F}/EBGaramond-italic-400.ttf); }}
html, body {{ margin: 0; background: {TINTA}; }}
.tapa {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: {TINTA}; color: {HUESO}; }}
.frente {{ position: absolute; left: {frente_x}px; top: 0; width: {frente_w}px; height: {H}px; }}
.frente svg {{ position: absolute; inset: 0; }}
.t {{ position: absolute; left: 0; right: {px(SANGRADO)}px; text-align: center; }}
.saga {{ top: {px(SANGRADO + 0.55)}px; font: 400 48px Cinzel; letter-spacing: 18px; color: {ACENTO}; }}
.titulo {{ top: {px(SANGRADO + 3.55)}px; font: 600 250px/1 Cinzel; letter-spacing: 10px; text-shadow: 0 0 50px #000, 0 0 6px #000; }}
.titulo small {{ display: block; font-size: 120px; letter-spacing: 32px; margin-bottom: 28px; color: #d6d9e0; }}
.linea {{ top: {px(SANGRADO + 4.93)}px; left: 38%; right: 38%; height: 3px; background: {ACENTO}; box-shadow: 0 0 14px {ACENTO}; }}
.sub {{ top: {px(SANGRADO + 5.05)}px; font: italic 100px Garamond; color: #dfe3ea; text-shadow: 0 0 24px #000; }}
.autor {{ top: {H - px(SANGRADO + 0.95)}px; font: 400 86px Cinzel; letter-spacing: 18px; text-shadow: 0 0 30px #000; }}
.contra {{ position: absolute; left: 0; top: 0; width: {contra_w}px; height: {H}px;
  background: radial-gradient(ellipse at 50% 10%, #151a26 0%, {TINTA} 60%); }}
.contra .bloque {{ position: absolute; left: {seg}px; right: {px(0.5)}px; top: {px(SANGRADO + 1.05)}px; }}
.cita {{ font: italic 92px/1.2 Garamond; text-align: center; color: {HUESO}; margin: 0 0 {px(0.4)}px; }}
.marca {{ display: block; width: 70px; height: 70px; margin: 0 auto {px(0.4)}px; border: 3px solid {ACENTO};
  border-radius: 50%; box-shadow: 0 0 18px {ACENTO}; }}
.contra p {{ font: 400 50px/1.45 Garamond; margin: 0 0 30px; text-align: justify; hyphens: auto; color: #dde1e8; }}
.contra p:first-of-type {{ font-size: 56px; text-align: center; color: {HUESO}; margin-bottom: 44px; }}
.contra p:last-of-type {{ margin-top: 44px; text-align: center; font-style: italic; }}
.firma {{ position: absolute; left: {seg}px; bottom: {px(SANGRADO + 0.55)}px; font: 400 44px Cinzel; letter-spacing: 8px; color: {ACENTO}; }}
.lomo {{ position: absolute; left: {lomo_x}px; top: 0; width: {lomo_w}px; height: {H}px; background: #0b0d13;
  box-shadow: inset 6px 0 14px rgba(0,0,0,.6), inset -6px 0 14px rgba(0,0,0,.6); }}
.lomo-t {{ position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%) rotate(90deg); white-space: nowrap;
  font: 600 {min(70, round(lomo_w * .33))}px Cinzel; letter-spacing: 6px; color: {HUESO}; }}
.lomo-t span {{ color: {ACENTO}; margin: 0 40px; }}
.lomo-m {{ position: absolute; left: 50%; top: {px(SANGRADO + 0.55)}px; width: 22px; height: 22px; margin-left: -13px;
  border: 2px solid {ACENTO}; border-radius: 50%; }}
</style></head><body><div class="tapa">
<div class="contra">
  <div class="bloque"><div class="cita">{CITA}</div><i class="marca"></i>{sinopsis}</div>
  <div class="firma">SAGA DEL LIBRO DE NOD</div>
</div>
<div class="lomo"><i class="lomo-m"></i>{lomo_html}</div>
<div class="frente">{arte}
  <div class="t saga">SAGA DEL LIBRO DE NOD</div>
  <div class="t titulo"><small>LA</small>PRIMERA</div>
  <div class="t linea"></div>
  <div class="t sub">Memorias de Lilith</div>
  <div class="t autor">CESAR VELANDIA</div>
</div>
</div><!-- código de barras: {cb_w} x {cb_h} px a {cb_m} px del borde inferior derecho de la contraportada --></body></html>"""


if __name__ == "__main__":
    salida, paginas = sys.argv[1], int(sys.argv[2])
    papel = sys.argv[3] if len(sys.argv) > 3 else "crema"
    W, H, doc = html(paginas, papel)
    Path(salida).write_text(doc, encoding="utf-8")
    print(f"{W} {H}")
