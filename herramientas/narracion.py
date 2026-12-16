#!/usr/bin/env python3
"""Prepara el texto del audiolibro: un archivo por pista en audiolibro/texto/.

Uso: python3 herramientas/narracion.py

Quita las marcas de formato (cursivas, bloques OpenXML, separadores),
convierte los títulos en frases que se leen en voz alta y escribe
las pistas de créditos iniciales y finales. Los años y números se dejan
en cifras: la voz de ElevenLabs los lee bien en español; si alguno suena
mal, se corrige a mano en el .txt de esa pista.
"""
import glob
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "audiolibro", "texto")

TITULO = "El primer hijo de la noche"
SUBTITULO = "Memorias del primer padre"
AUTOR = "Cesar Velandia"


def limpiar(md: str) -> str:
    md = re.sub(r"^---\n.*?\n---\n", "", md, flags=re.S)          # YAML
    md = re.sub(r"```\{=openxml\}.*?```", "", md, flags=re.S)       # saltos de página
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    md = re.sub(r"^\s*((\\?\*)\s*)+\s*$|^\s*-{3,}\s*$", "", md, flags=re.M)  # separadores
    md = re.sub(r"\\([*_\[\]#])", r"\1", md)
    lineas = []
    for l in md.splitlines():
        m = re.match(r"^(#+)\s*(.*)$", l)
        if m:
            t = m.group(2).strip()
            # «## 7. La casa en la oscuridad» -> «Capítulo 7. La casa en la oscuridad.»
            c = re.match(r"^(\d+)\.\s*(.*)$", t)
            if c:
                t = f"Capítulo {c.group(1)}. {c.group(2)}"
            l = t.rstrip(".") + "."
        lineas.append(l)
    txt = "\n".join(lineas)
    txt = re.sub(r"[*_]{1,3}([^*_\n]+)[*_]{1,3}", r"\1", txt)        # cursivas
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip() + "\n"


def main():
    os.makedirs(SALIDA, exist_ok=True)
    pistas = []
    pistas.append(("00-creditos-iniciales",
                   f"{TITULO}. {SUBTITULO}.\n\nEscrito por {AUTOR}.\n\n"
                   "Narrado con voz generada por inteligencia artificial.\n"))
    for f in sorted(glob.glob(os.path.join(RAIZ, "capitulos", "*.md"))):
        nombre = os.path.basename(f)[:-3]
        if nombre == "00-portada":
            continue
        pistas.append((nombre, limpiar(open(f, encoding="utf-8").read())))
    pistas.append(("99-creditos-finales",
                   f"Fin de {TITULO}, escrito por {AUTOR}.\n\n"
                   f"Copyright dos mil veintiséis, {AUTOR}. Todos los derechos reservados.\n\n"
                   "La historia continuará en la segunda parte.\n"))
    total = 0
    for i, (nombre, texto) in enumerate(pistas):
        ruta = os.path.join(SALIDA, f"{i:02d}-{nombre.split('-', 1)[1]}.txt")
        open(ruta, "w", encoding="utf-8").write(texto)
        total += len(texto)
    print(f"{len(pistas)} pistas en audiolibro/texto/, {total} caracteres en total.")


if __name__ == "__main__":
    main()
