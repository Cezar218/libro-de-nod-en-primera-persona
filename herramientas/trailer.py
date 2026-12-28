#!/usr/bin/env python3
"""Tráiler vertical de la segunda parte (1080 x 1920, 30 fps).

Uso: python3 herramientas/trailer.py
Necesita animacion/trailer/cain.mp3 y lilith.mp3 (las voces) y las imágenes de las
escenas. Escribe animacion/salida/trailer-secuela.mp4.

Cuatro escenas encadenadas con fundidos (Caín, Lilith, Set y Vlad), subtítulos al
ritmo de la voz y una pantalla final «La unión de los linajes · Próximamente». Reutiliza las
piezas de herramientas/animar.py para que tenga el mismo estilo que los capítulos.
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from animar import (CINZEL, CINZEL_B, GARAMOND_I, ENTRADA, FPS, H, HUESO, RAIZ, ROJO, SEPIA, W,  # noqa: E402
                    Brillos, Lluvia, Niebla, capa, con_sombra, degradado_inferior, espaciado, fuente,
                    mezclar, opacidad, preparar_imagen, subtitulo, suave)

T = RAIZ / "animacion" / "trailer"
FUNDIDO = 0.8

# trozos de voz: (archivo, desde, hasta, segundo del tráiler en que empieza)
VOCES = [("cain.mp3", 0.0, 13.4, 1.5),
         ("lilith.mp3", 0.0, 8.3, 15.6),
         ("cain.mp3", 13.6, 23.1, 24.6),
         ("cain.mp3", 23.1, 37.3, 34.6)]

# subtítulos en segundos del tráiler
FRASES = [(1.5, 5.74, "Dormí diez mil años bajo la tierra. Os lo conté todo."),
          (6.3, 10.46, "Os dije que la tierra sobre mi pecho era tan delgada que oía llover."),
          (11.34, 12.38, "Ya no la oigo."),
          (13.26, 14.46, "Ya no hay tierra."),
          (15.6, 17.92, "Has abierto los ojos, hijo de Adán.", "M"),
          (18.4, 20.32, "Te he esperado más que nadie.", "M"),
          (20.8, 23.84, "Me debes algo, y he venido a cobrarlo.", "M"),
          (24.92, 28.68, "Tengo un hermano al que nunca vi. Nació en lugar de Abel."),
          (29.24, 33.8, "Su gente lleva diez mil años esperándome, y no para darme la bienvenida."),
          (34.86, 40.38, "Y hay un príncipe que murió en 1476. Nunca encontraron su tumba."),
          (41.02, 43.5, "Esta noche he sentido que respira."),
          (44.14, 46.54, "Hasta ahora os conté lo que pasó."),
          (46.62, 48.62, "Ahora va a pasar.")]


def b(x, y, r, color, modo, desde=None):
    """Brillo en píxeles de una imagen de 1125 x 2000; desde, en segundos del tráiler."""
    v = (x / 1125, y / 2000, r, color, modo)
    return v + ((desde - ENTRADA),) if desde is not None else v


# escenas: imagen, inicio, fin, foco de cámara y efectos
ESCENAS = [
    {"img": T / "cain.jpg", "ini": 0.0, "fin": 15.2, "foco": (0.5, 0.36),
     "relampagos": [13.2], "brillos": [
         b(180, 270, 0.02, (255, 230, 170), "late", 1.5),
         b(375, 265, 0.02, (255, 230, 170), "late", 1.5),
         b(585, 155, 0.02, (255, 230, 170), "late", 1.5),
         b(745, 120, 0.02, (255, 230, 170), "late", 1.5),
         b(975, 100, 0.02, (255, 230, 170), "late", 1.5),
         b(500, 400, 0.02, (255, 230, 170), "late", 1.5),
         b(265, 385, 0.02, (255, 230, 170), "late", 1.5),
         b(600, 345, 0.02, (255, 230, 170), "late", 1.5),
         b(780, 285, 0.02, (255, 230, 170), "late", 1.5),
         b(100, 520, 0.02, (255, 230, 170), "late", 1.5),
         b(790, 480, 0.02, (255, 230, 170), "late", 1.5),
         b(589, 536, 0.018, (230, 40, 30), "late", 11.3)]},
    {"img": T / "lilith.jpg", "ini": 14.8, "fin": 24.4, "foco": (0.5, 0.42), "brillos": [
        b(494, 888, 0.012, (255, 170, 60), "titila", 15.6),
        b(650, 888, 0.012, (255, 170, 60), "titila", 15.6),
        b(725, 470, 0.16, (230, 230, 255), "late")]},
    {"img": T / "set.jpg", "ini": 24.0, "fin": 34.4, "foco": (0.5, 0.4), "brillos": [
        b(600, 260, 0.06, (150, 30, 60), "late", 29.2),
        b(60, 930, 0.05, (255, 200, 120), "fuego"),
        b(1070, 930, 0.05, (255, 200, 120), "fuego"),
        b(560, 1440, 0.05, (255, 200, 120), "fuego"),
        b(200, 1600, 0.05, (255, 200, 120), "fuego"),
        b(930, 1600, 0.05, (255, 200, 120), "fuego")]},
    {"img": T / "vlad.jpg", "ini": 34.0, "fin": 50.0, "foco": (0.5, 0.45), "niebla": (0.42, 0.70), "brillos": [
        b(840, 560, 0.12, (190, 210, 255), "late"),
        b(543, 941, 0.006, (220, 30, 30), "titila", 42.9),
        b(586, 939, 0.006, (220, 30, 30), "titila", 42.9)]},
]
TOTAL = 57.0
CARTEL = 49.6  # entra la pantalla final


def cartel():
    c = capa()
    d = ImageDraw.Draw(c)
    d.text((W / 2, 800), "EL PRIMER HIJO", font=fuente(CINZEL, 58), fill=(207, 196, 171), anchor="ms")
    d.text((W / 2, 910), "DE LA NOCHE", font=fuente(CINZEL_B, 88), fill=HUESO, anchor="ms")
    d.rectangle((W / 2 - 110, 965, W / 2 + 110, 968), fill=ROJO)
    espaciado(d, (W / 2, 1080), "LA UNIÓN DE LOS LINAJES", fuente(CINZEL, 42), HUESO, 8)
    espaciado(d, (W / 2, 1230), "CESAR VELANDIA", fuente(CINZEL, 36), SEPIA, 12)
    d.text((W / 2, 1420), "Próximamente", font=fuente(GARAMOND_I, 60), fill=HUESO, anchor="ms")
    return con_sombra(c, 12)


def cabecera():
    c = capa()
    espaciado(ImageDraw.Draw(c), (W / 2, 140), "LA UNIÓN DE LOS LINAJES", fuente(CINZEL, 28), HUESO, 7)
    return con_sombra(c, 8, 250)


def audio():
    """Monta las voces en sus sitios sobre un rumor grave, como en los capítulos."""
    sal = T / "voz-trailer.wav"
    piezas = []
    for i, (arch, a, z, en) in enumerate(VOCES):  # cada trozo, recortado y normalizado aparte
        w = T / f"pieza-{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(T / arch), "-af",
                        f"atrim={a}:{z},asetpts=PTS-STARTPTS,loudnorm=I=-18:TP=-2:LRA=11",
                        "-ar", "44100", "-ac", "1", str(w)], check=True)
        piezas.append((w, en))
    ent, fil = [], []
    for i, (w, en) in enumerate(piezas):
        ent += ["-i", str(w)]
        ms = int(en * 1000)
        fil.append(f"[{i}:a]adelay={ms}:all=1,apad,atrim=0:{TOTAL}[v{i}]")
    n = len(piezas)
    ent += ["-f", "lavfi", "-t", str(TOTAL), "-i", "anoisesrc=color=brown:amplitude=0.6:seed=5:sample_rate=44100"]
    fil.append(f"[{n}:a]lowpass=f=260,volume=0.12,afade=t=in:d=2,afade=t=out:st={TOTAL - 3}:d=3[f]")
    fil.append("".join(f"[v{i}]" for i in range(n)) + f"[f]amix=inputs={n + 1}:duration=longest:normalize=0,"
               f"atrim=0:{TOTAL}[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ent, "-filter_complex", ";".join(fil),
                    "-map", "[a]", "-ac", "1", str(sal)], check=True)
    for w, _ in piezas:
        w.unlink()
    return sal


def main():
    voz = audio()
    escenas = []
    for e in ESCENAS:
        fondo = preparar_imagen(e["img"])
        BW, BH = fondo.size
        escenas.append(dict(e, fondo=fondo, BW=BW, BH=BH,
                            brillos=Brillos(e.get("brillos", []), BW, BH),
                            lluvia=Lluvia() if e.get("lluvia") else None,
                            niebla=Niebla(*e["niebla"]) if "niebla" in e else None))
    subs = [(f[0], f[1], subtitulo(*f[2:])) for f in FRASES]
    sombra = degradado_inferior()
    velo = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    relampago = Image.new("RGBA", (W, H), (225, 230, 255, 255))
    capas = {"cartel": cartel(), "cabecera": cabecera()}

    mp4 = RAIZ / "animacion" / "salida" / "trailer-secuela.mp4"
    mp4.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(voz), "-map", "0:v", "-map", "1:a",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(TOTAL), str(mp4)],
                          stdin=subprocess.PIPE)

    def pintar(e, t):
        p = suave((t - e["ini"]) / (e["fin"] - e["ini"]))
        BW, BH, foco = e["BW"], e["BH"], e["foco"]
        z = 1.0 + 0.18 * p
        vw, vh = BW / z, BH / z
        cx = min(max(BW / 2 + (foco[0] - 0.5) * BW * 0.5 * p, vw / 2), BW - vw / 2)
        cy = min(max(BH / 2 + (foco[1] - 0.5) * BH * 0.5 * p, vh / 2), BH - vh / 2)
        x0, y0, esc = cx - vw / 2, cy - vh / 2, W / vw
        c = e["fondo"].resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh)).convert("RGBA")
        if e["niebla"]:
            e["niebla"].dibujar(c, t)
        if e["lluvia"]:
            e["lluvia"].dibujar(c, t)
        e["brillos"].dibujar(c, t, x0, y0, esc)
        for r in e.get("relampagos", []):
            d = t - r
            if -0.05 < d < 1.2:
                a = 0.42 * math.exp(-max(0, d) * 7) + 0.3 * math.exp(-max(0, d - 0.22) * 6) * (d > 0.22)
                c = mezclar(c, relampago, a)
        return c

    for k in range(int(TOTAL * FPS)):
        t = k / FPS
        cuadro = None
        for e in escenas:
            if e["ini"] - 0.01 <= t <= e["fin"] + 0.01:
                c = pintar(e, t)
                alfa = suave((t - e["ini"]) / FUNDIDO) if e is not escenas[0] else 1.0
                cuadro = c if cuadro is None else Image.blend(cuadro, c, alfa)
        if cuadro is None:
            cuadro = velo.copy()
        cuadro = Image.alpha_composite(cuadro, sombra)
        cuadro = mezclar(cuadro, velo, max(0.9 * (1 - suave(t / 1.5)), 0.85 * suave((t - (CARTEL - 0.8)) / 1.0)))
        cuadro = mezclar(cuadro, capas["cabecera"], opacidad(t, 1.0, CARTEL - 1.2, 0.8, 0.6) * 0.85)
        for i, (ini, fin, lienzo) in enumerate(subs):
            sig = subs[i + 1][0] if i + 1 < len(subs) else fin + 10
            hasta = max(ini, min(fin + 0.25, sig - 0.55))
            cuadro = mezclar(cuadro, lienzo, opacidad(t, ini - 0.15, hasta, 0.2, 0.25))
        cuadro = mezclar(cuadro, capas["cartel"], opacidad(t, CARTEL, TOTAL, 1.0, 0.1))
        cuadro = mezclar(cuadro, velo, suave((t - (TOTAL - 0.8)) / 0.8))
        ff.stdin.write(cuadro.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    voz.unlink()
    print(f"Listo: {mp4.relative_to(RAIZ)} ({TOTAL:.1f} s)")


if __name__ == "__main__":
    main()
