#!/usr/bin/env bash
# Genera las portadas de La primera. Memorias de Lilith para Amazon KDP:
#   lilith/portada/portada-kindle.jpg  (1600 x 2560, libro electrónico)
#   lilith/portada/tapa-blanda.pdf     (tapa completa del libro impreso) y su vista previa .jpg
# Uso: herramientas/portada_lilith.sh [crema|blanco] [PAGINAS]
# Sin PAGINAS, las cuenta en lilith/salida/La-primera.pdf (ejecuta antes ./construir.sh).
# Requiere Python 3 con Pillow y pypdf, y Node con Playwright (Chromium).
set -euo pipefail
cd "$(dirname "$0")/.."
papel=${1:-crema}
paginas=${2:-$(python3 -c 'from pypdf import PdfReader; print(len(PdfReader("lilith/salida/La-primera.pdf").pages))')}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
captura() {  # captura HTML PNG ANCHO ALTO
node -e '
const { chromium } = require("playwright");
(async () => {
  const [html, png, w, h] = process.argv.slice(1);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.goto("file://" + html);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: png });
  await b.close();
})();' "$@"
}
python3 herramientas/portada_lilith.py "$tmp/portada.html"
captura "$tmp/portada.html" "$tmp/portada.png" 1600 2560
read -r ancho alto < <(python3 herramientas/tapa_lilith.py "$tmp/tapa.html" "$paginas" "$papel")
captura "$tmp/tapa.html" "$tmp/tapa.png" "$ancho" "$alto"
mkdir -p lilith/portada
python3 - "$tmp" <<'PY'
import sys
from PIL import Image
t = sys.argv[1]
Image.open(f"{t}/portada.png").convert("RGB").save("lilith/portada/portada-kindle.jpg", quality=92)
im = Image.open(f"{t}/tapa.png").convert("RGB")
im.save("lilith/portada/tapa-blanda.pdf", resolution=300)
im.save("lilith/portada/tapa-blanda.jpg", quality=90, dpi=(300, 300))
PY
echo "Listo: lilith/portada/ ($paginas páginas, papel $papel, tapa de $ancho x $alto px a 300 ppp)"
