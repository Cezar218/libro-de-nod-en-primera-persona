#!/usr/bin/env python3
"""Audiolibro de «La primera. Memorias de Lilith».

  python3 herramientas/audiolibro_primera.py guion      texto/ -> guion/ (una pieza por línea: VOZ|texto)
  python3 herramientas/audiolibro_primera.py ensamblar  piezas/NN-nombre/001.mp3... -> final/NN-nombre.mp3

Trabaja en audiolibro/la-primera/. Solo une las pistas que tienen todas sus piezas.
"""
import glob, json, os, re, subprocess, sys, tempfile

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audiolibro", "la-primera")
MAX = 2500


def dialogo(linea, voz):
    """Separa lo que dice el personaje de los incisos, que son siempre de Lilith (M)."""
    out = []
    for i, p in enumerate(linea[1:].split("—")):
        p = re.sub(r"^[.,;:]\s*", "", p.strip())
        if not p.strip(". "):
            continue
        if i % 2:
            p = p[0].upper() + p[1:]
        if p[-1] not in ".?!…»":
            p = p.rstrip(",;:") + "."
        out.append(("M" if i % 2 else voz, p))
    return out


def guion():
    cfg = json.load(open(os.path.join(BASE, "voces.json"), encoding="utf-8"))
    os.makedirs(os.path.join(BASE, "guion"), exist_ok=True)
    total = {}
    for f in sorted(glob.glob(os.path.join(BASE, "texto", "*.txt"))):
        nombre = os.path.basename(f)
        mapa, juntas = cfg.get(nombre[:2], {}), []
        lineas = open(f, encoding="utf-8").read().split("\n")
        assert all(lineas[int(k)].startswith("—") for k in mapa), nombre
        for i, l in enumerate(lineas):
            if not l.strip():
                continue
            # si toda la línea es de Lilith, se deja con sus rayas: suena más natural sin partir
            piezas = dialogo(l, "N") if mapa.get(str(i)) == "N" else [("M", l)]
            for v, t in piezas:
                if juntas and juntas[-1][0] == v and len(juntas[-1][1]) + len(t) < MAX:
                    juntas[-1] = (v, juntas[-1][1] + " ¶ " + t)
                else:
                    juntas.append((v, t))
        with open(os.path.join(BASE, "guion", nombre), "w", encoding="utf-8") as g:
            for v, t in juntas:
                g.write(f"{v}|{t}\n")
                total[v] = total.get(v, 0) + len(t)
        total["piezas"] = total.get("piezas", 0) + len(juntas)
    print(total)


def ff(*a):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)


def ensamblar():
    os.makedirs(os.path.join(BASE, "final"), exist_ok=True)
    tmp = tempfile.mkdtemp()
    for g in sorted(glob.glob(os.path.join(BASE, "guion", "*.txt"))):
        nombre = os.path.basename(g)[:-4]
        voces = [l[0] for l in open(g, encoding="utf-8") if l.strip()]
        mp3 = [os.path.join(BASE, "piezas", nombre, f"{i + 1:03d}.mp3") for i in range(len(voces))]
        hay = sum(map(os.path.exists, mp3))
        if hay < len(mp3):
            if hay:
                print(f"{nombre}: faltan {len(mp3) - hay} de {len(mp3)} piezas")
            continue
        lista = os.path.join(tmp, nombre + ".txt")
        with open(lista, "w") as L:
            for i, m in enumerate(mp3):
                wav = os.path.join(tmp, f"{nombre}-{i}.wav")
                pausa = 0 if i + 1 == len(mp3) else 0.6
                ff("-i", m, "-af", f"loudnorm=I=-19:TP=-3.5,aresample=44100,apad=pad_dur={pausa}",
                   "-ar", "44100", "-ac", "1", wav)
                L.write(f"file '{wav}'\n")
        ff("-f", "concat", "-safe", "0", "-i", lista,
           "-af", "loudnorm=I=-19:TP=-3.5:LRA=11,adelay=1000,apad=pad_dur=3,aresample=44100",
           "-ac", "1", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "192k",
           "-metadata", f"title={nombre}", "-metadata", "album=La primera. Memorias de Lilith",
           os.path.join(BASE, "final", nombre + ".mp3"))
        print("listo:", nombre)


{"guion": guion, "ensamblar": ensamblar}[sys.argv[1]]()
