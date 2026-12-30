#!/usr/bin/env bash
# Genera la tapa completa del libro de tapa blanda para KDP:
#   portada/tapa-blanda.pdf  (para subir a KDP)
#   portada/tapa-blanda.jpg  (vista previa)
# Uso: herramientas/tapa.sh [crema|blanco] [PAGINAS]
# Sin PAGINAS, las cuenta en salida/El-primer-hijo-de-la-noche.pdf (ejecuta antes ./construir.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
papel=${1:-crema}
paginas=${2:-$(python3 -c 'from pypdf import PdfReader; print(len(PdfReader("salida/El-primer-hijo-de-la-noche.pdf").pages))')}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
read -r ancho alto < <(python3 herramientas/tapa.py "$tmp/tapa.html" "$paginas" "$papel")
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
})();' "$tmp/tapa.html" "$tmp/tapa.png" "$ancho" "$alto"
mkdir -p portada
python3 - "$tmp/tapa.png" <<'EOF'
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
im.save("portada/tapa-blanda.pdf", resolution=300)
im.save("portada/tapa-blanda.jpg", quality=90, dpi=(300, 300))
EOF
echo "Listo: portada/tapa-blanda.pdf ($paginas páginas, papel $papel, $ancho x $alto px a 300 ppp)"
