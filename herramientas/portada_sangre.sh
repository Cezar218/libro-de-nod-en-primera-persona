#!/usr/bin/env bash
# Genera las portadas de La sangre de Set para Amazon KDP:
#   la-sangre-de-set/portada/portada-kindle.jpg  (1600 x 2560, libro electrónico)
#   la-sangre-de-set/portada/tapa-blanda.pdf     (tapa completa del libro impreso) y su vista previa .jpg
# Uso: herramientas/portada_sangre.sh [crema|blanco] [PAGINAS]
# Sin PAGINAS, las cuenta en la-sangre-de-set/salida/La-sangre-de-Set.pdf (ejecuta antes ./construir.sh).
# Requiere Python 3 con Pillow y pypdf, y Node con Playwright (Chromium).
set -euo pipefail
cd "$(dirname "$0")/.."
papel=${1:-crema}
paginas=${2:-$(python3 -c 'from pypdf import PdfReader; print(len(PdfReader("la-sangre-de-set/salida/La-sangre-de-Set.pdf").pages))')}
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
python3 herramientas/portada_sangre.py "$tmp/portada.html"
captura "$tmp/portada.html" "$tmp/portada.png" 1600 2560
read -r ancho alto < <(python3 herramientas/tapa_sangre.py "$tmp/tapa.html" "$paginas" "$papel")
captura "$tmp/tapa.html" "$tmp/tapa.png" "$ancho" "$alto"
mkdir -p la-sangre-de-set/portada
python3 - "$tmp" <<'PY'
import sys
from PIL import Image
t = sys.argv[1]
Image.open(f"{t}/portada.png").convert("RGB").save("la-sangre-de-set/portada/portada-kindle.jpg", quality=92)
im = Image.open(f"{t}/tapa.png").convert("RGB")
im.save("la-sangre-de-set/portada/tapa-blanda.pdf", resolution=300)
im.save("la-sangre-de-set/portada/tapa-blanda.jpg", quality=90, dpi=(300, 300))
PY
echo "Listo: la-sangre-de-set/portada/ ($paginas páginas, papel $papel, tapa de $ancho x $alto px a 300 ppp)"
