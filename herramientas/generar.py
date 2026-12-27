#!/usr/bin/env python3
"""Genera con ElevenLabs las piezas de audio del audiolibro.

Uso: python3 herramientas/generar.py [prefijos de pista...]   (p. ej. 00 01)
Lee audiolibro/guion/NN-nombre.txt (líneas "VOZ|texto") y audiolibro/voces.json,
y escribe audiolibro/piezas/NN-nombre/001.mp3, 002.mp3... (MP3 44,1 kHz, 192 kbps).
Salta las piezas que ya existen, así que se puede volver a ejecutar sin pagar dos veces.
La clave de la API la pone el proxy del entorno; si no, se lee de ELEVENLABS_API_KEY.
"""
import concurrent.futures as cf, glob, json, os, sys, time, urllib.request, urllib.error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELO = "eleven_v4"
URL = "https://api.elevenlabs.io/v1/text-to-speech/{}?output_format=mp3_44100_192"
CLAVE = os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")
HILOS = 4


def generar(voz, texto, destino):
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
        except (urllib.error.URLError, TimeoutError) as e:
            if intento < 5:
                time.sleep(15 * (intento + 1))
                continue
            raise RuntimeError(f"{destino}: {e}")


def main():
    conf = json.load(open(os.path.join(RAIZ, "audiolibro", "voces.json"), encoding="utf-8"))
    voces = conf["voces"]
    filtro = sys.argv[1:]
    tareas = []
    for g in sorted(glob.glob(os.path.join(RAIZ, "audiolibro", "guion", "*.txt"))):
        nombre = os.path.basename(g)[:-4]
        if filtro and not any(nombre.startswith(p) for p in filtro):
            continue
        carpeta = os.path.join(RAIZ, "audiolibro", "piezas", nombre)
        os.makedirs(carpeta, exist_ok=True)
        for i, linea in enumerate(l for l in open(g, encoding="utf-8").read().splitlines() if l):
            v, texto = linea.split("|", 1)
            destino = os.path.join(carpeta, f"{i + 1:03d}.mp3")
            if not os.path.exists(destino):
                tareas.append((voces[v], texto.replace(" ¶ ", "\n\n"), destino))
    total = sum(len(t[1]) for t in tareas)
    print(f"Piezas por generar: {len(tareas)} ({total} caracteres)", flush=True)
    hechos, errores = 0, []
    with cf.ThreadPoolExecutor(HILOS) as ex:
        futuros = {ex.submit(generar, *t): t for t in tareas}
        for n, fu in enumerate(cf.as_completed(futuros), 1):
            try:
                hechos += fu.result()
            except Exception as e:
                errores.append(str(e))
                print("ERROR", e, flush=True)
            if n % 10 == 0 or n == len(tareas):
                print(f"{n}/{len(tareas)} piezas, {hechos} caracteres", flush=True)
    print(f"Terminado: {hechos} caracteres generados, {len(errores)} errores.")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
