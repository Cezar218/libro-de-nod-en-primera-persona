#!/usr/bin/env bash
# Une los capítulos de la secuela y genera, en salida/:
#   La-union-de-los-linajes.md    manuscrito completo en un solo archivo
#   La-union-de-los-linajes.docx  libro impreso para KDP (6 x 9 pulgadas)
#   La-union-de-los-linajes.pdf   el mismo libro en PDF (requiere LibreOffice)
#   La-union-de-los-linajes.epub  libro electrónico para Kindle
# Usa las mismas herramientas y el mismo estilo que el primer libro (../construir.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p salida
SALTO=$'\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'
nombre=La-union-de-los-linajes
libro=salida/$nombre.md
cat secuela/portada.md > "$libro"
printf '\n<!--INDICE-->\n' >> "$libro"
for f in secuela/capitulos/*.md; do
  printf '%s' "$SALTO" >> "$libro"
  # Si el capítulo abre un libro, el encabezado del libro va en su propia página.
  if head -1 "$f" | grep -q '^# ' && [ "$(sed -n 3p "$f" | cut -c1-3)" = "## " ]; then
    head -1 "$f" >> "$libro"; printf '%s' "$SALTO" >> "$libro"; tail -n +2 "$f" >> "$libro"
  else
    cat "$f" >> "$libro"
  fi
  printf '\n' >> "$libro"
done
pandoc -o salida/.base.docx --print-default-data-file reference.docx
python3 herramientas/referencia.py salida/.base.docx salida/.referencia.docx
portada=()
[ -f portada/secuela/portada-secuela.jpg ] && portada=(--epub-cover-image=portada/secuela/portada-secuela.jpg)
grep -v '^<!--INDICE-->$' "$libro" > salida/.epub-secuela.md
pandoc salida/.epub-secuela.md -o salida/$nombre.epub --toc --toc-depth=2 --split-level=2 \
  -M toc-title="Índice" --css=herramientas/epub.css "${portada[@]}"
impreso() {
  python3 herramientas/indice.py "$libro" salida/.indice-secuela.md "$@"
  python3 -c 'import sys; m=open(sys.argv[1]).read(); print(m.replace("<!--INDICE-->", open(sys.argv[2]).read()), end="")' "$libro" salida/.indice-secuela.md > salida/.impreso-secuela.md
  pandoc salida/.impreso-secuela.md -o salida/$nombre.docx --reference-doc=salida/.referencia.docx
}
impreso
if command -v soffice >/dev/null; then
  soffice --headless --convert-to pdf --outdir salida salida/$nombre.docx >/dev/null 2>&1 || echo "Aviso: no se pudo crear el PDF."
  impreso salida/$nombre.pdf
  soffice --headless --convert-to pdf --outdir salida salida/$nombre.docx >/dev/null 2>&1 || echo "Aviso: no se pudo crear el PDF."
  python3 - "$nombre" <<'PY' || echo "Aviso: no se pudo ajustar el tamaño de página."
import sys
from pypdf import PdfReader, PdfWriter
ruta = f"salida/{sys.argv[1]}.pdf"
w = PdfWriter(clone_from=PdfReader(ruta))
for pag in w.pages:
    alto = float(pag.mediabox.top)
    for caja in (pag.mediabox, pag.cropbox, pag.trimbox, pag.bleedbox, pag.artbox):
        caja.lower_left = (0, alto - 648)
        caja.upper_right = (432, alto)
w.write(ruta)
PY
fi
palabras=$(cat secuela/capitulos/*.md | wc -w)
echo "Listo: salida/$nombre.{md,docx,epub,pdf} ($palabras palabras)."
