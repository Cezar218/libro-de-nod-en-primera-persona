#!/usr/bin/env bash
# Deja las pistas del audiolibro listas para Spotify for Authors.
#
# Entrada:  audiolibro/crudo/NN-nombre.mp3  (lo que entrega ElevenLabs; una pista
#           puede venir en varias partes: NN-nombre.parte1.mp3, .parte2.mp3...)
# Salida:   audiolibro/final/NN-nombre.mp3
#           MP3 constante de 192 kbps, 44,1 kHz, mono, volumen nivelado
#           (unos -21 dB RMS, picos por debajo de -3 dB), 1 s de silencio
#           al principio y 3 s al final.
#           audiolibro/final/muestra.mp3: los primeros 5 minutos del prólogo.
# Requiere ffmpeg. Comprueba los requisitos vigentes en la guía de Spotify
# for Authors antes de subir.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p audiolibro/final

for base in $(ls audiolibro/crudo/*.mp3 | sed -E 's/(\.parte[0-9]+)?\.mp3$//' | sort -u); do
  nombre=$(basename "$base")
  partes=$(ls "$base".mp3 "$base".parte*.mp3 2>/dev/null | sort -V || true)
  lista=$(mktemp)
  for p in $partes; do echo "file '$PWD/$p'" >> "$lista"; done
  ffmpeg -loglevel error -y -f concat -safe 0 -i "$lista" \
    -af "loudnorm=I=-19:TP=-3.5:LRA=11,adelay=1000,apad=pad_dur=3,aresample=44100" \
    -ac 1 -ar 44100 -c:a libmp3lame -b:a 192k -write_xing 0 \
    -metadata title="$nombre" -metadata artist="Cesar Velandia" \
    -metadata album="El primer hijo de la noche" \
    "audiolibro/final/$nombre.mp3"
  rm -f "$lista"
  echo "listo: audiolibro/final/$nombre.mp3"
done

prologo=$(ls audiolibro/final/01-*.mp3 2>/dev/null | head -1 || true)
if [ -n "$prologo" ]; then
  ffmpeg -loglevel error -y -i "$prologo" -t 300 -af "afade=t=out:st=295:d=5" \
    -c:a libmp3lame -b:a 192k audiolibro/final/muestra.mp3
  echo "listo: audiolibro/final/muestra.mp3"
fi
