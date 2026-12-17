"""Crea la plantilla de Word para KDP: 6 x 9 pulgadas, márgenes en espejo, EB Garamond."""
import sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

base, salida = sys.argv[1], sys.argv[2]
doc = Document(base)

for s in doc.sections:
    s.page_width, s.page_height = Inches(6), Inches(9)
    # KDP, 151 a 300 páginas pide 0,5" de medianil; 301 a 500, 0,625". LibreOffice no
    # respeta los márgenes en espejo al exportar a PDF, así que se usan márgenes iguales
    # de 0,75" a cada lado: cumplen como medianil en páginas pares e impares.
    s.left_margin, s.right_margin = Inches(0.75), Inches(0.75)
    s.top_margin, s.bottom_margin = Inches(0.75), Inches(0.75)
    s.header_distance = s.footer_distance = Inches(0.4)

ajustes = doc.settings.element
if ajustes.find(qn("w:mirrorMargins")) is None:
    ajustes.insert(0, OxmlElement("w:mirrorMargins"))

FUENTE = "EB Garamond"

def fuente(estilo, tam, negrita=None, cursiva=None):
    f = estilo.font
    f.name, f.size = FUENTE, Pt(tam)
    rpr = estilo.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FUENTE)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        rf.attrib.pop(qn(a), None)
    if negrita is not None: f.bold = negrita
    if cursiva is not None: f.italic = cursiva
    f.color.rgb = None

# Fuente por defecto del documento (la usan saltos de página y textos sin estilo):
# sin esto queda la del tema, Cambria, que LibreOffice cambia por Caladea.
rf_def = doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr")).find(qn("w:rFonts"))
for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
    rf_def.attrib.pop(qn(a), None)
for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
    rf_def.set(qn(a), FUENTE)

est = {e.name: e for e in doc.styles}
for nombre in ("Normal", "Body Text", "First Paragraph", "Compact"):
    if nombre in est:
        e = est[nombre]; fuente(e, 11.5)
        p = e.paragraph_format
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.space_before, p.space_after = Pt(0), Pt(0)
        p.line_spacing = 1.4
        p.first_line_indent = Inches(0) if nombre == "First Paragraph" else Inches(0.25)

for nombre, tam in (("Title", 26), ("Subtitle", 14), ("Heading 1", 20), ("Heading 2", 15), ("Figure", 11), ("Captioned Figure", 11)):
    e = est[nombre]; fuente(e, tam, negrita=False, cursiva=(nombre == "Subtitle"))
    p = e.paragraph_format
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.space_before = Pt(120 if nombre == "Heading 1" else 72 if nombre == "Heading 2" else 0)
    p.space_after = Pt(36)
    p.first_line_indent = Inches(0)

# Subtítulos dentro de las notas finales (###): EB Garamond en cursiva, no la fuente del tema.
if "Heading 3" in est:
    e = est["Heading 3"]; fuente(e, 13, negrita=False, cursiva=True)
    p = e.paragraph_format
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.space_before, p.space_after = Pt(18), Pt(8)
    p.first_line_indent = Inches(0)

# Número de página centrado al pie, en todas las páginas.
for s in doc.sections:
    pie = s.footer
    pie.is_linked_to_previous = False
    par = pie.paragraphs[0] if pie.paragraphs else pie.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    campo = OxmlElement("w:fldSimple")
    campo.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), FUENTE)
    tam = OxmlElement("w:sz"); tam.set(qn("w:val"), "20")
    rpr.append(rf); rpr.append(tam); r.append(rpr)
    t = OxmlElement("w:t"); t.text = "1"; r.append(t)
    campo.append(r); par._p.append(campo)

doc.save(salida)
