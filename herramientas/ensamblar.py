#!/usr/bin/env python3
"""Une las piezas narradas de cada pista en un solo MP3 crudo.

Uso: python3 herramientas/ensamblar.py
Para cada audiolibro/guion/NN-nombre.txt espera las piezas en
audiolibro/piezas/NN-nombre/001.mp3, 002.mp3... (una por línea del guion, en orden).
Iguala el volumen de cada pieza, pone una pausa entre ellas (más larga cuando
cambia la voz) y escribe audiolibro/crudo/NN-nombre.mp3. Después se ejecuta
herramientas/masterizar.sh. Avisa de las piezas que faltan.
"""
import glob, os, subprocess, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def main():
    os.makedirs(os.path.join(RAIZ, "audiolibro", "crudo"), exist_ok=True)
    tmp = tempfile.mkdtemp()
    pausas = {}
    for seg in (0.35, 0.9):
        pausas[seg] = os.path.join(tmp, f"p{seg}.wav")
        ff("-f", "lavfi", "-t", str(seg), "-i", "anullsrc=r=44100:cl=mono", pausas[seg])
    for g in sorted(glob.glob(os.path.join(RAIZ, "audiolibro", "guion", "*.txt"))):
        nombre = os.path.basename(g)[:-4]
        voces = [l.split("|", 1)[0] for l in open(g, encoding="utf-8").read().splitlines() if l]
        carpeta = os.path.join(RAIZ, "audiolibro", "piezas", nombre)
        faltan = [i + 1 for i in range(len(voces))
                  if not os.path.exists(os.path.join(carpeta, f"{i + 1:03d}.mp3"))]
        if faltan:
            print(f"{nombre}: faltan {len(faltan)} de {len(voces)} piezas")
            continue
        lista = os.path.join(tmp, nombre + ".txt")
        with open(lista, "w") as L:
            for i, v in enumerate(voces):
                wav = os.path.join(tmp, f"{nombre}-{i + 1:03d}.wav")
                ff("-i", os.path.join(carpeta, f"{i + 1:03d}.mp3"),
                   "-af", "loudnorm=I=-19:TP=-3.5", "-ar", "44100", "-ac", "1", wav)
                if i:
                    L.write(f"file '{pausas[0.9 if v != voces[i - 1] else 0.35]}'\n")
                L.write(f"file '{wav}'\n")
        ff("-f", "concat", "-safe", "0", "-i", lista, "-c:a", "libmp3lame", "-b:a", "192k",
           os.path.join(RAIZ, "audiolibro", "crudo", nombre + ".mp3"))
        print(f"{nombre}: listo ({len(voces)} piezas)")


if __name__ == "__main__":
    main()
