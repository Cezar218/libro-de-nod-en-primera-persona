#!/usr/bin/env bash
# Dibuja las láminas de La sangre de Set y las guarda en la-sangre-de-set/ilustraciones/NN.jpg
# (1800 x 2700, 300 ppp). Uso: herramientas/laminas_sangre.sh [NN ...]   (sin argumentos, las 31)
# Requiere Python 3 con Pillow y Node con Playwright (Chromium).
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 herramientas/ilustrar_sangre.py "$tmp/svg" "$@"
node herramientas/rasterizar.js "$tmp/svg" "$tmp/png"
mkdir -p la-sangre-de-set/ilustraciones
python3 - "$tmp/png" <<'PY'
import sys
from pathlib import Path
from PIL import Image
for p in sorted(Path(sys.argv[1]).glob("*.png")):
    Image.open(p).convert("RGB").save(f"la-sangre-de-set/ilustraciones/{p.stem}.jpg", quality=90, dpi=(300, 300))
PY
echo "Listo: la-sangre-de-set/ilustraciones/"
