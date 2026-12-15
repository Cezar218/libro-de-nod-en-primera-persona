#!/usr/bin/env bash
# Une los capítulos y genera el libro en Word con su índice.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p salida
cat capitulos/*.md > salida/Yo-Cain-libro-completo.md
pandoc salida/Yo-Cain-libro-completo.md -o salida/Yo-Cain-primera-parte.docx \
  --toc --toc-depth=2 -M toc-title="Índice"
echo "Listo: salida/Yo-Cain-primera-parte.docx"
