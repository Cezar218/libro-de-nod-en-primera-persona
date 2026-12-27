#!/usr/bin/env python3
"""Fichas de personaje para redes: la foto con su descripción dentro.

Uso: python3 herramientas/personajes.py
Lee entrega/Instagram/personajes/originales/<clave>.jpg (3:4) y escribe
entrega/Instagram/personajes/<NN>-<clave>.jpg a 1080 x 1440, el formato vertical 3:4
que admite Instagram, con el nombre, quién es, una frase suya y su libro.
"""
import json, subprocess, tempfile
from pathlib import Path
import instagram as ig

CARPETA = ig.SALIDA / "personajes"

PERSONAJES = [  # en orden de la saga
    dict(clave="set", nombre="SET", papel="El tercer hijo", acento="#f0c472",
         texto="Nació para ocupar el sitio de Abel. Un día encontró trigo creciendo "
               "alrededor del altar de su hermano y oyó cantar a la tierra. Murió a los "
               "novecientos doce años y no se fue: sigue cantando dentro de los suyos.",
         cita="Tuve miedo. Y mandé a buscarlo de todas formas.",
         libro="EL TERCER HIJO · MEMORIAS DE SET"),
    dict(clave="cain", nombre="CAÍN", papel="El primer hijo de la noche", acento="#e0483f",
         texto="Mató a su hermano antes de que existieran las ciudades. Lilith lo despertó a "
               "la noche; fue rey de barro y padre de los upyr. Duerme bajo la tierra desde "
               "el Diluvio, y va a despertar.",
         cita="Yo soy el más viejo de todos.",
         libro="EL PRIMER HIJO DE LA NOCHE · MEMORIAS DEL PRIMER PADRE"),
    dict(clave="vlad", nombre="VLAD DRĂCULEA", papel="El guardián de Tartaria", acento="#e8a868",
         texto="Murió en la nieve en diciembre de 1476. O eso creyeron todos. Despertó al otro "
               "lado de los Urales, en una ciudad de cúpulas de cobre que cantan, y la defendió "
               "durante cuatro siglos de los hijos de Caín.",
         cita="Lo hice yo. No tuve a nadie detrás.",
         libro="LA SANGRE DE SET · MEMORIAS DEL GUARDIÁN DE TARTARIA"),
    dict(clave="lilith", nombre="LILITH", papel="La primera", acento="#b8c6dc",
         texto="Hecha del mismo barro que Adán, al mismo tiempo. Salió del jardín por su propio "
               "pie y ganó su libertad en la oscuridad. Le dio a Caín la noche, y él le prometió "
               "una hija.",
         cita="No me tumbé debajo de nadie.",
         libro="LA PRIMERA · MEMORIAS DE LILITH · PRÓXIMAMENTE"),
]


def ficha(p):
    foto = (CARPETA / "originales" / f"{p['clave']}.jpg").as_uri()
    css = f"""
    .foto {{ position: absolute; inset: 0; background: url({foto}) center / cover; }}
    .velo {{ position: absolute; left: 0; right: 0; bottom: 0; height: 64%;
             background: linear-gradient(to bottom, rgba(8,7,6,0) 0%, rgba(8,7,6,.78) 30%, rgba(8,7,6,.94) 60%, rgba(8,7,6,.97) 100%); }}
    .saga {{ position: absolute; top: 46px; left: 0; right: 0; text-align: center; font-family: Cinzel;
             font-size: 24px; letter-spacing: 9px; color: #e9dfc9; text-shadow: 0 2px 12px rgba(0,0,0,.9); }}
    .bloque {{ position: absolute; left: 76px; right: 76px; bottom: 64px; }}
    .papel {{ font-family: Cinzel; font-size: 28px; letter-spacing: 7px; color: {p['acento']}; }}
    .nombre {{ font-family: Cinzel; font-weight: 600; font-size: {96 if len(p['nombre']) < 8 else 76}px;
               letter-spacing: 4px; line-height: 1.02; margin-top: 10px; }}
    .linea {{ width: 150px; height: 2px; background: {p['acento']}; margin: 26px 0 24px; }}
    .texto {{ font-size: 33px; line-height: 1.38; color: #e9dfc9; }}
    .cita {{ font-size: 37px; font-style: italic; line-height: 1.3; margin-top: 26px; color: #fff; }}
    .cita b {{ font-weight: 400; color: {p['acento']}; }}
    .libro {{ font-family: Cinzel; font-size: 20px; letter-spacing: 4px; margin-top: 30px; color: #b5ac98; }}
    """
    return ig.pagina(f"""<div class="foto"></div><div class="velo"></div>
      <div class="saga">SAGA DEL LIBRO DE NOD</div>
      <div class="bloque"><div class="papel">{p['papel'].upper()}</div><div class="nombre">{p['nombre']}</div>
      <div class="linea"></div><div class="texto">{p['texto']}</div>
      <div class="cita"><b>«</b>{p['cita']}<b>»</b></div><div class="libro">{p['libro']}</div></div>""", css)


if __name__ == "__main__":
    tmp = Path(tempfile.mkdtemp())
    trabajos = []
    for i, p in enumerate(PERSONAJES, 1):
        h = tmp / f"{p['clave']}.html"
        h.write_text(ficha(p))
        trabajos.append(dict(html=str(h), out=str(CARPETA / f"{i:02d}-{p['clave']}.jpg"), w=1080, h=1440))
    (tmp / "j.json").write_text(json.dumps(trabajos))
    subprocess.run(["node", str(ig.RAIZ / "herramientas/capturar.js"), str(tmp / "j.json")], check=True)
