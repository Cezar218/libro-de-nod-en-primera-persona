#!/usr/bin/env bash
# Une en un solo vídeo el prólogo (00), los capítulos 01-36 y el epílogo (37)
# que herramientas/animar.py deja en animacion/salida/.
#   completo.mp4       calidad original, 1080×1920 (unión sin recodificar)
#   completo-720p.mp4  copia ligera para compartir
set -euo pipefail
cd "$(dirname "$0")/../animacion/salida"
lista=$(mktemp)
for n in $(seq -w 0 37); do
  [ -f "$n.mp4" ] || { echo "Falta $n.mp4 (python3 herramientas/animar.py $n)"; exit 1; }
  echo "file '$PWD/$n.mp4'" >> "$lista"
done
ffmpeg -v error -y -f concat -safe 0 -i "$lista" -c copy -movflags +faststart completo.mp4
rm "$lista"
ffmpeg -v error -y -i completo.mp4 -vf scale=720:1280 -c:v libx264 -preset veryfast -crf 25 \
  -c:a aac -b:a 128k -movflags +faststart completo-720p.mp4
echo "Listo: animacion/salida/completo.mp4 y completo-720p.mp4"
