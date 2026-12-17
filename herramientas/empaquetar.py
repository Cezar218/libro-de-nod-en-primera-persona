#!/usr/bin/env python3
"""Reúne en entrega/Mis libros/ todo lo que hay que subir a Amazon KDP, una carpeta por libro,
y lo comprime en entrega/Mis-libros.zip. Ejecutar después de construir los tres libros y sus tapas.
Uso: python3 herramientas/empaquetar.py
"""
import re
import shutil
import sys
from pathlib import Path

from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))
import tapa, tapa_sangre, tapa_tercer  # noqa: E402

LIBROS = [
    dict(carpeta="El primer hijo de la noche", dir=RAIZ, nombre="El-primer-hijo-de-la-noche",
         titulo="El primer hijo de la noche", subtitulo="Memorias del primer padre", sinopsis=tapa.SINOPSIS,
         serie="Libro 2 (Caín). Se puede leer solo.",
         claves=["Caín y Abel", "vampiros", "novela gótica", "fantasía oscura", "memorias de un vampiro",
                 "Kítezh", "upyr"]),
    dict(carpeta="La sangre de Set", dir=RAIZ / "la-sangre-de-set", nombre="La-sangre-de-Set",
         titulo="La sangre de Set", subtitulo="Memorias del guardián de Tartaria", sinopsis=tapa_sangre.SINOPSIS,
         serie="Libro 3 (Vlad, 1476-1918). Se puede leer solo.",
         claves=["Vlad Drácula", "Tartaria", "Rusia imperial", "fantasía histórica", "vampiros",
                 "Siberia", "novela gótica"]),
    dict(carpeta="El tercer hijo", dir=RAIZ / "el-tercer-hijo", nombre="El-tercer-hijo",
         titulo="El tercer hijo", subtitulo="Memorias de Set", sinopsis=tapa_tercer.SINOPSIS,
         serie="Libro 1, la precuela (Set, de la tarde roja a 1476). Se puede leer solo.",
         claves=["Set hijo de Adán", "Génesis", "fantasía histórica", "escitas", "dacios",
                 "Vlad Drácula", "mitología"]),
]

GROSOR = {"crema": 0.0025}


def texto(html):
    return re.sub(r"<[^>]+>", "", html)


def datos(l, paginas):
    lomo = paginas * GROSOR["crema"]
    sinopsis = "\n\n".join(texto(p) for p in l["sinopsis"])
    claves = "\n".join(f"  {i}. {c}" for i, c in enumerate(l["claves"], 1))
    return f"""DATOS PARA AMAZON KDP: {l['titulo'].upper()}
{'=' * 60}

Título:      {l['titulo']}
Subtítulo:   {l['subtitulo']}
Autor:       Cesar Velandia
Idioma:      Español
Serie:       Saga del Libro de Nod. {l['serie']}

DESCRIPCIÓN (copiar en el campo "Descripción")
{'-' * 60}
{sinopsis}

PALABRAS CLAVE (KDP admite 7)
{'-' * 60}
{claves}

CATEGORÍAS SUGERIDAS
{'-' * 60}
  - Ficción > Fantasía > Histórica
  - Ficción > Fantasía > Oscura
  - Ficción > Terror > Vampiros

LIBRO ELECTRÓNICO (Kindle)
{'-' * 60}
  Manuscrito:  Libro-electronico.epub  (ya lleva la portada dentro)
  Portada:     Portada-Kindle.jpg  (1600 x 2560)

TAPA BLANDA
{'-' * 60}
  Tamaño:              6 x 9 pulgadas (15,24 x 22,86 cm)
  Tinta y papel:       Negro y blanco, papel CREMA
  Sangrado:            Sin sangrado
  Acabado de tapa:     Mate
  Manuscrito:          Interior-tapa-blanda.pdf  ({paginas} páginas)
  Portada:             Tapa-blanda-completa.pdf  (lomo de {lomo:.3f} pulgadas, para {paginas} páginas en papel crema)

  Si en KDP eliges papel blanco o tinta de color, el lomo cambia de grosor y hay que
  generar otra vez la tapa completa. La portada no sirve tal cual en ese caso.

  Manuscrito.docx es el mismo libro en Word, por si lo quieres revisar. No hace falta subirlo.
"""


LEEME = """MIS LIBROS: LISTOS PARA AMAZON KDP
==================================

Una carpeta por libro. En cada una:

  Libro-electronico.epub       -> Kindle: "Manuscrito"
  Portada-Kindle.jpg           -> Kindle: "Portada" (subir una portada que ya tienes)
  Interior-tapa-blanda.pdf     -> Tapa blanda: "Manuscrito"
  Tapa-blanda-completa.pdf     -> Tapa blanda: "Portada" (subir un PDF listo para imprimir)
  Datos para KDP.txt           -> Título, subtítulo, descripción, palabras clave y opciones
  Manuscrito.docx              -> Copia en Word para revisar (no hace falta subirla)
  Vista-previa-tapa.jpg        -> Cómo se ve la tapa completa

Orden de lectura de la saga:
  1. El tercer hijo (precuela)
  2. El primer hijo de la noche
  3. La sangre de Set

En KDP, en cada libro, usa el visor de vista previa antes de publicar: avisa si algo
no cumple las medidas.
"""


def main():
    base = RAIZ / "entrega" / "Mis libros"
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)
    (base / "LEEME.txt").write_text(LEEME, encoding="utf-8")
    for l in LIBROS:
        d = base / l["carpeta"]
        d.mkdir()
        sal, por = l["dir"] / "salida", l["dir"] / "portada"
        pdf = sal / f"{l['nombre']}.pdf"
        paginas = len(PdfReader(pdf).pages)
        for src, dst in ((pdf, "Interior-tapa-blanda.pdf"), (sal / f"{l['nombre']}.epub", "Libro-electronico.epub"),
                         (sal / f"{l['nombre']}.docx", "Manuscrito.docx"), (por / "portada-kindle.jpg", "Portada-Kindle.jpg"),
                         (por / "tapa-blanda.pdf", "Tapa-blanda-completa.pdf"), (por / "tapa-blanda.jpg", "Vista-previa-tapa.jpg")):
            shutil.copy2(src, d / dst)
        (d / "Datos para KDP.txt").write_text(datos(l, paginas), encoding="utf-8")
        print(f"{l['carpeta']}: {paginas} páginas")
    zipf = shutil.make_archive(str(RAIZ / "entrega" / "Mis-libros"), "zip", RAIZ / "entrega", "Mis libros")
    print("Listo:", zipf)


if __name__ == "__main__":
    main()
