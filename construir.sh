#!/usr/bin/env bash
# Une los capítulos, coloca las ilustraciones y genera:
#   salida/El-primer-hijo-de-la-noche.docx  libro impreso para KDP (6 x 9 pulgadas)
#   salida/El-primer-hijo-de-la-noche.pdf   el mismo libro en PDF (requiere LibreOffice y la fuente EB Garamond)
#   salida/El-primer-hijo-de-la-noche.epub  libro electrónico para Kindle
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p salida
SALTO=$'\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'
libro=salida/El-primer-hijo-de-la-noche.md
: > "$libro"
imagen() {  # imagen NN -> ruta de la ilustración, si existe
  for ext in jpg jpeg png; do [ -f "ilustraciones/$1.$ext" ] && { echo "ilustraciones/$1.$ext"; return; }; done
}
lamina() {  # lamina NN [antes]: ilustración a página completa; "antes" añade el salto previo
  local img; img=$(imagen "$1") || true
  [ -n "${img:-}" ] && printf '%s![](%s){width=4.5in}\n%s' "${2:+$SALTO}" "$img" "$SALTO" >> "$libro"
  return 0
}
cat capitulos/00-portada.md >> "$libro"
printf '\n<!--INDICE-->\n' >> "$libro"
lamina 00 antes
for f in capitulos/*.md; do
  base=$(basename "$f" .md)
  [ "$base" = "00-portada" ] && continue
  printf '%s' "$SALTO" >> "$libro"
  num=${base%%-*}
  if [[ "$num" =~ ^[0-9]+$ ]] && [ "$num" -ge 1 ] && [ "$num" -le 36 ]; then
    # Si el capítulo abre un libro, el encabezado del libro va antes de la lámina.
    if head -1 "$f" | grep -q '^# '; then head -1 "$f" >> "$libro"; printf '%s' "$SALTO" >> "$libro"; tail -n +2 "$f" > salida/.cap; else cp "$f" salida/.cap; fi
    lamina "$num"
    cat salida/.cap >> "$libro"
  else
    cat "$f" >> "$libro"
  fi
  printf '\n' >> "$libro"
done
rm -f salida/.cap
pandoc -o salida/.base.docx --print-default-data-file reference.docx
python3 herramientas/referencia.py salida/.base.docx salida/.referencia.docx
# Libro electrónico: sin el índice fijo; el lector de Kindle usa el suyo.
# Las láminas van reducidas (1000 x 1500) para que el archivo pese poco: Amazon cobra la entrega por MB.
rm -rf salida/.epub-img && mkdir -p salida/.epub-img
python3 - <<'EOF'
from pathlib import Path
from PIL import Image
for p in sorted(Path("ilustraciones").glob("*.*")):
    if p.suffix.lower() in (".jpg", ".jpeg", ".png"):
        im = Image.open(p).convert("RGB")
        im.thumbnail((1000, 1500))
        im.save(f"salida/.epub-img/{p.stem}.jpg", quality=78, optimize=True, progressive=True)
EOF
grep -v '^<!--INDICE-->$' "$libro" | sed -E 's#!\[\]\(ilustraciones/([0-9]+)\.[a-z]+\)\{width=4.5in\}#![](salida/.epub-img/\1.jpg){width=100%}#' > salida/.epub.md
portada=()
[ -f portada/portada-kindle.jpg ] && portada=(--epub-cover-image=portada/portada-kindle.jpg)
pandoc salida/.epub.md -o salida/El-primer-hijo-de-la-noche.epub --toc --toc-depth=2 --split-level=2 \
  -M toc-title="Índice" --css=herramientas/epub.css "${portada[@]}"
# Libro impreso: índice fijo con números de página, en dos pasadas.
impreso() {  # impreso [pdf]: pone el índice en el manuscrito y genera el docx
  python3 herramientas/indice.py "$libro" salida/.indice.md "$@"
  python3 -c 'import sys; m=open(sys.argv[1]).read(); print(m.replace("<!--INDICE-->", open(sys.argv[2]).read()), end="")' "$libro" salida/.indice.md > salida/.impreso.md
  pandoc salida/.impreso.md -o salida/El-primer-hijo-de-la-noche.docx --reference-doc=salida/.referencia.docx
}
impreso
if command -v soffice >/dev/null; then
  soffice --headless --convert-to pdf --outdir salida salida/El-primer-hijo-de-la-noche.docx >/dev/null 2>&1 || echo "Aviso: no se pudo crear el PDF."
  impreso salida/El-primer-hijo-de-la-noche.pdf
  soffice --headless --convert-to pdf --outdir salida salida/El-primer-hijo-de-la-noche.docx >/dev/null 2>&1 || echo "Aviso: no se pudo crear el PDF."
  # LibreOffice redondea el alto a 649,16 pt; KDP exige 6 x 9 pulgadas exactas (432 x 648 pt).
  # Se recorta 1,16 pt del margen inferior, que está en blanco.
  python3 - <<'EOF' || echo "Aviso: no se pudo ajustar el tamaño de página (falta pypdf)."
from pypdf import PdfReader, PdfWriter
ruta = "salida/El-primer-hijo-de-la-noche.pdf"
w = PdfWriter(clone_from=PdfReader(ruta))
for pag in w.pages:
    alto = float(pag.mediabox.top)
    for caja in (pag.mediabox, pag.cropbox, pag.trimbox, pag.bleedbox, pag.artbox):
        caja.lower_left = (0, alto - 648)
        caja.upper_right = (432, alto)
w.write(ruta)
EOF
else
  echo "Aviso: sin LibreOffice, el índice del libro impreso queda sin números de página."
fi
palabras=$(cat capitulos/*.md | wc -w)
echo "Listo: salida/El-primer-hijo-de-la-noche.docx, salida/El-primer-hijo-de-la-noche.epub y salida/El-primer-hijo-de-la-noche.pdf ($palabras palabras)."
