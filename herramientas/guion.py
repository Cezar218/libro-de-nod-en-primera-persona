#!/usr/bin/env python3
"""Reparte el texto del audiolibro entre las voces.

Uso: python3 herramientas/guion.py
Lee audiolibro/texto/*.txt y audiolibro/voces.json y escribe audiolibro/guion/NN-nombre.txt
con una pieza por línea: «VOZ|texto». En cada línea de diálogo, lo que dice el personaje
va con su voz y los incisos del narrador («—me dijo—») van con la voz N. Las piezas
seguidas de la misma voz se juntan, hasta unos 4.000 caracteres por pieza.
"""
import glob, json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX = 2500  # piezas más cortas: la voz se mantiene más estable


def trozos_dialogo(linea, voz):
    """«—Habla —inciso—. Más habla.» -> [(voz, habla), ('N', inciso), (voz, más habla)]"""
    partes = linea[1:].split("—")
    out = []
    for i, p in enumerate(partes):
        p = p.strip()
        if i % 2 == 1:                      # inciso del narrador
            p = p.rstrip(".,;:") + "."
            out.append(("N", p[0].upper() + p[1:] if p else p))
        else:
            p = re.sub(r"^[.,;:]\s*", "", p)
            if p:
                if p[-1] not in ".?!…»":
                    p += "."
                out.append((voz, p))
    return [(v, t) for v, t in out if t.strip(". ")]


def main():
    cfg = json.load(open(os.path.join(RAIZ, "audiolibro", "voces.json"), encoding="utf-8"))
    dest = os.path.join(RAIZ, "audiolibro", "guion")
    os.makedirs(dest, exist_ok=True)
    resumen = {}
    for f in sorted(glob.glob(os.path.join(RAIZ, "audiolibro", "texto", "*.txt"))):
        nombre = os.path.basename(f)
        pista = nombre[:2]
        mapa = cfg.get(pista, {})
        lineas = open(f, encoding="utf-8").read().split("\n")
        piezas = []
        for i, l in enumerate(lineas):
            if not l.strip():
                continue
            if mapa == "M":
                piezas.append(("M", l))
            elif l.startswith("—"):
                piezas += trozos_dialogo(l, mapa.get(str(i), "N"))
            else:
                piezas.append(("N", l))
        juntas = []
        for v, t in piezas:
            if juntas and juntas[-1][0] == v and len(juntas[-1][1]) + len(t) < MAX:
                juntas[-1] = (v, juntas[-1][1] + "\n\n" + t)
            else:
                juntas.append((v, t))
        with open(os.path.join(dest, nombre), "w", encoding="utf-8") as g:
            for v, t in juntas:
                g.write(v + "|" + t.replace("\n\n", " ¶ ") + "\n")
        for v, t in juntas:
            resumen[v] = resumen.get(v, 0) + len(t)
        resumen["piezas"] = resumen.get("piezas", 0) + len(juntas)
    print("Piezas:", resumen.pop("piezas"), "| caracteres por voz:", resumen)


if __name__ == "__main__":
    main()
