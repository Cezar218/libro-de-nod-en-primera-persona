"""Índice fijo para la versión impresa.

Uso: python3 indice.py libro.md indice.md [libro.pdf]
Lee los títulos de libros (#) y capítulos (##) del manuscrito y escribe un
bloque OpenXML con un renglón por título, con puntos guía y número de página.
Sin PDF pone «000»; con PDF busca en qué página empieza cada título.
"""
import re, sys
from xml.sax.saxutils import escape

libro, salida = sys.argv[1], sys.argv[2]
pdf = sys.argv[3] if len(sys.argv) > 3 else None

titulos = []
for linea in open(libro, encoding="utf-8"):
    m = re.match(r"^(#{1,2}) (.+?)\s*$", linea)
    if m:
        titulos.append((len(m.group(1)), m.group(2).replace("*", "")))

def normal(t):
    return re.sub(r"\s+", " ", t).strip()

paginas = ["000"] * len(titulos)
if pdf:
    from pypdf import PdfReader
    textos = [normal(p.extract_text() or "") for p in PdfReader(pdf).pages]
    i = 0
    for n, (_, t) in enumerate(titulos):
        clave = normal(t)[:28]
        while i < len(textos) and not textos[i].startswith(clave):
            i += 1
        if i == len(textos):
            sys.exit(f"No encuentro en el PDF el título: {t}")
        paginas[n] = str(i + 1)

ANCHO = 6500  # ancho de la caja de texto en veinteavos de punto (6 - 0,875 - 0,6 pulgadas)
def renglon(nivel, texto, pagina):
    libro = nivel == 1
    antes = 240 if libro else 0
    cursiva = "<w:i/>" if libro else ""
    return (
        f'<w:p><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{ANCHO}"/></w:tabs>'
        f'<w:spacing w:before="{antes}" w:after="40" w:line="276" w:lineRule="auto"/>'
        f'<w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr>'
        f'<w:r><w:rPr>{cursiva}</w:rPr><w:t xml:space="preserve">{escape(texto)}</w:t></w:r>'
        f'<w:r><w:tab/></w:r><w:r><w:t>{pagina}</w:t></w:r></w:p>'
    )

with open(salida, "w", encoding="utf-8") as f:
    f.write('```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="1440" w:after="480"/></w:pPr>'
            '<w:r><w:rPr><w:sz w:val="40"/></w:rPr><w:t>Índice</w:t></w:r></w:p>\n')
    for (nivel, t), pag in zip(titulos, paginas):
        f.write(renglon(nivel, t, pag) + "\n")
    f.write('```\n')
