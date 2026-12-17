#!/usr/bin/env python3
"""Narra con ElevenLabs un audiolibro de la saga, con varias voces.

Uso:
  python3 herramientas/narrar.py guion      herramientas/voces/el-tercer-hijo.json
  python3 herramientas/narrar.py generar    herramientas/voces/el-tercer-hijo.json [prefijos...]
  python3 herramientas/narrar.py ensamblar  herramientas/voces/el-tercer-hijo.json
  python3 herramientas/narrar.py masterizar herramientas/voces/el-tercer-hijo.json

Trabaja en entrega/Audiolibros/<libro>/ (lo crea herramientas/audiolibro.py):
  texto/NN-nombre.txt   -> guion/NN-nombre.txt  (una pieza por línea: «VOZ|texto»)
  guion/                -> piezas/NN-nombre/001.mp3, 002.mp3...
  piezas/               -> crudo/NN-nombre.mp3   (piezas unidas, con pausas)
  crudo/                -> final/NN-nombre.mp3 y final/muestra.mp3 (para Spotify)

El JSON dice qué voz dice cada línea de diálogo: N es el narrador, M las mujeres.
«generar» salta las piezas que ya existen: se puede repetir sin pagar dos veces.
La clave de la API la pone el proxy del entorno; si no, se lee de ELEVENLABS_API_KEY.
Es la misma técnica que herramientas/guion.py, generar.py y ensamblar.py de main
(El primer hijo de la noche), para que los tres libros suenen igual.
"""
import concurrent.futures as cf, glob, json, os, re, subprocess, sys, tempfile, time
import urllib.error, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX = 2500
MODELO = "eleven_v4"
URL = "https://api.elevenlabs.io/v1/text-to-speech/{}?output_format=mp3_44100_192"
CLAVE = os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")
HILOS = 4


def cargar(ruta):
    cfg = json.load(open(ruta, encoding="utf-8"))
    base = os.path.join(RAIZ, "entrega", "Audiolibros", cfg["libro"])
    return cfg, base


# ---------------------------------------------------------------- guion
def trozos_dialogo(linea, voz):
    """«—Habla —inciso—. Más habla.» -> [(voz, habla), ('N', inciso), (voz, más habla)]"""
    partes = linea[1:].split("—")
    out = []
    for i, p in enumerate(partes):
        p = p.strip()
        if i % 2 == 1:
            p = p.rstrip(".,;:") + "."
            out.append(("N", p[0].upper() + p[1:] if p else p))
        else:
            p = re.sub(r"^[.,;:]\s*", "", p)
            if p:
                if p[-1] not in ".?!…»":
                    p += "."
                out.append((voz, p))
    return [(v, t) for v, t in out if t.strip(". ")]


def cortar(texto):
    """Parte un párrafo demasiado largo por frases, en trozos de menos de MAX."""
    if len(texto) <= MAX:
        return [texto]
    trozos, actual = [], ""
    for frase in re.split(r"(?<=[.?!…])\s+", texto):
        if actual and len(actual) + len(frase) + 1 > MAX:
            trozos.append(actual)
            actual = frase
        else:
            actual = (actual + " " + frase).strip()
    return trozos + ([actual] if actual else [])


def guion(cfg, base):
    dest = os.path.join(base, "guion")
    os.makedirs(dest, exist_ok=True)
    resumen, total_piezas = {}, 0
    for f in sorted(glob.glob(os.path.join(base, "texto", "*.txt"))):
        nombre = os.path.basename(f)
        mapa = cfg.get(nombre[:2], {})
        piezas = []
        for i, l in enumerate(open(f, encoding="utf-8").read().split("\n")):
            if not l.strip():
                continue
            if mapa == "M":
                piezas += [("M", t) for t in cortar(l)]
            elif l.startswith("—"):
                piezas += trozos_dialogo(l, mapa.get(str(i), "N"))
            else:
                piezas += [("N", t) for t in cortar(l)]
        juntas = []
        for v, t in piezas:
            if juntas and juntas[-1][0] == v and len(juntas[-1][1]) + len(t) < MAX:
                juntas[-1] = (v, juntas[-1][1] + "\n\n" + t)
            else:
                juntas.append((v, t))
        with open(os.path.join(dest, nombre), "w", encoding="utf-8") as g:
            for v, t in juntas:
                g.write(v + "|" + t.replace("\n\n", " ¶ ") + "\n")
                resumen[v] = resumen.get(v, 0) + len(t)
        total_piezas += len(juntas)
    print("Piezas:", total_piezas, "| caracteres por voz:", resumen)


# ---------------------------------------------------------------- generar
def pedir(voz, texto, destino):
    datos = json.dumps({"text": texto, "model_id": MODELO}).encode()
    for intento in range(6):
        pet = urllib.request.Request(URL.format(voz), data=datos, method="POST", headers={
            "xi-api-key": CLAVE, "Content-Type": "application/json", "Accept": "audio/mpeg"})
        try:
            with urllib.request.urlopen(pet, timeout=600) as r:
                audio = r.read()
            with open(destino + ".tmp", "wb") as f:
                f.write(audio)
            os.replace(destino + ".tmp", destino)
            return len(texto)
        except urllib.error.HTTPError as e:
            cuerpo = e.read()[:300]
            if e.code in (429, 500, 502, 503, 504) and intento < 5:
                time.sleep(15 * (intento + 1))
                continue
            raise RuntimeError(f"{destino}: HTTP {e.code} {cuerpo!r}")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if intento < 5:
                time.sleep(15 * (intento + 1))
                continue
            raise RuntimeError(f"{destino}: {e}")


def generar(cfg, base, filtro):
    tareas = []
    for g in sorted(glob.glob(os.path.join(base, "guion", "*.txt"))):
        nombre = os.path.basename(g)[:-4]
        if filtro and not any(nombre.startswith(p) for p in filtro):
            continue
        carpeta = os.path.join(base, "piezas", nombre)
        os.makedirs(carpeta, exist_ok=True)
        for i, linea in enumerate(l for l in open(g, encoding="utf-8").read().splitlines() if l):
            v, texto = linea.split("|", 1)
            destino = os.path.join(carpeta, f"{i + 1:03d}.mp3")
            if not os.path.exists(destino):
                tareas.append((cfg["voces"][v], texto.replace(" ¶ ", "\n\n"), destino))
    print(f"Piezas por generar: {len(tareas)} ({sum(len(t[1]) for t in tareas)} caracteres)",
          flush=True)
    hechos, errores = 0, []
    with cf.ThreadPoolExecutor(HILOS) as ex:
        futuros = [ex.submit(pedir, *t) for t in tareas]
        for n, fu in enumerate(cf.as_completed(futuros), 1):
            try:
                hechos += fu.result()
            except Exception as e:
                errores.append(str(e))
                print("ERROR", e, flush=True)
            if n % 10 == 0 or n == len(tareas):
                print(f"{n}/{len(tareas)} piezas, {hechos} caracteres", flush=True)
    print(f"Terminado: {hechos} caracteres generados, {len(errores)} errores.")
    return 1 if errores else 0


# ---------------------------------------------------------------- ensamblar
def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def ensamblar(cfg, base):
    os.makedirs(os.path.join(base, "crudo"), exist_ok=True)
    tmp = tempfile.mkdtemp()
    pausas = {}
    for seg in (0.35, 0.9):
        pausas[seg] = os.path.join(tmp, f"p{seg}.wav")
        ff("-f", "lavfi", "-t", str(seg), "-i", "anullsrc=r=44100:cl=mono", pausas[seg])
    for g in sorted(glob.glob(os.path.join(base, "guion", "*.txt"))):
        nombre = os.path.basename(g)[:-4]
        voces = [l.split("|", 1)[0] for l in open(g, encoding="utf-8").read().splitlines() if l]
        carpeta = os.path.join(base, "piezas", nombre)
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
           os.path.join(base, "crudo", nombre + ".mp3"))
        print(f"{nombre}: listo ({len(voces)} piezas)")


# ---------------------------------------------------------------- masterizar
def masterizar(cfg, base):
    """MP3 constante de 192 kbps, 44,1 kHz, mono, volumen nivelado, 1 s de silencio
    al principio y 3 s al final; y una muestra de 5 minutos del prólogo."""
    final = os.path.join(base, "final")
    os.makedirs(final, exist_ok=True)
    for c in sorted(glob.glob(os.path.join(base, "crudo", "*.mp3"))):
        nombre = os.path.basename(c)
        ff("-i", c, "-af", "loudnorm=I=-19:TP=-3.5:LRA=11,adelay=1000,apad=pad_dur=3,aresample=44100",
           "-ac", "1", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "192k", "-write_xing", "0",
           "-metadata", f"title={nombre[:-4]}", "-metadata", "artist=Cesar Velandia",
           "-metadata", f"album={cfg.get('album', cfg['libro'])}",
           os.path.join(final, nombre))
        print("listo:", nombre)
    prologo = sorted(glob.glob(os.path.join(final, "01-*.mp3")))
    if prologo:
        ff("-i", prologo[0], "-t", "300", "-af", "afade=t=out:st=295:d=5",
           "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(final, "muestra.mp3"))
        print("listo: muestra.mp3")


def main():
    orden, ruta, *resto = sys.argv[1:]
    cfg, base = cargar(ruta)
    if orden == "guion":
        guion(cfg, base)
    elif orden == "generar":
        sys.exit(generar(cfg, base, resto))
    elif orden == "ensamblar":
        ensamblar(cfg, base)
    elif orden == "masterizar":
        masterizar(cfg, base)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
