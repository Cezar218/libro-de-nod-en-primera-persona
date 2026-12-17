#!/usr/bin/env bash
# Genera portada/portada-kindle.jpg (1600 x 2560) para subir a Amazon KDP.
# Requiere Python 3 con Pillow y Node con Playwright (Chromium).
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 herramientas/portada.py "$tmp/portada.html"
node -e '
const { chromium } = require("playwright");
(async () => {
  const [html, png] = process.argv.slice(1);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 2560 } });
  await p.goto("file://" + html);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: png });
  await b.close();
})();' "$tmp/portada.html" "$tmp/portada.png"
mkdir -p portada
python3 -c 'import sys; from PIL import Image; Image.open(sys.argv[1]).convert("RGB").save("portada/portada-kindle.jpg", quality=92, dpi=(300, 300))' "$tmp/portada.png"
echo "Listo: portada/portada-kindle.jpg"
