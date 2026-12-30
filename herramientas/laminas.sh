#!/usr/bin/env bash
# Dibuja las láminas vectoriales y las guarda como ilustraciones/NN.jpg (1800 x 2700, 300 ppp).
# Uso: herramientas/laminas.sh [NN ...]   (sin argumentos, las 37)
# Requiere Python 3 con Pillow y Node con Playwright (Chromium).
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 herramientas/ilustrar.py "$tmp/svg" "$@"
node herramientas/rasterizar.js "$tmp/svg" "$tmp/png"
mkdir -p ilustraciones
python3 - "$tmp/png" <<'EOF'
import sys
from pathlib import Path
from PIL import Image
for p in sorted(Path(sys.argv[1]).glob("*.png")):
    Image.open(p).convert("RGB").save(f"ilustraciones/{p.stem}.jpg", quality=90, dpi=(300, 300))
EOF
echo "Listo: ilustraciones/"
