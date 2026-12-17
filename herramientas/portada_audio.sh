#!/usr/bin/env bash
# Genera las portadas cuadradas de los audiolibros (3000 x 3000) en entrega/Audiolibros/<libro>/.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 herramientas/portada_audio.py "$tmp"
for h in "$tmp"/*.html; do
  libro=$(basename "$h" .html)
  mkdir -p "entrega/Audiolibros/$libro"
  node -e '
const { chromium } = require("playwright");
(async () => {
  const [html, png] = process.argv.slice(1);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 3000, height: 3000 } });
  await p.goto("file://" + html);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: png });
  await b.close();
})();' "$h" "$tmp/$libro.png"
  python3 -c 'import sys; from PIL import Image; Image.open(sys.argv[1]).convert("RGB").save(sys.argv[2], quality=92, dpi=(300, 300))' \
    "$tmp/$libro.png" "entrega/Audiolibros/$libro/Portada-audiolibro.jpg"
  echo "$libro"
done
