#!/usr/bin/env python3
"""Genera y descarga en lote las ilustraciones de un libro a partir de su ILUSTRACIONES.md.

Lee la tabla de ILUSTRACIONES.md (columnas Archivo | Capítulo | Indicación), monta cada
indicación completa (escena + personajes que salen + estilo común) y la manda al generador.
Guarda cada imagen como ilustraciones/NN.jpg, que es donde la busca construir.sh.

Uso (desde la carpeta del libro, por ejemplo la-sangre-de-set/):

    python3 ../herramientas/generar_ilustraciones.py --ver            # solo muestra las indicaciones
    python3 ../herramientas/generar_ilustraciones.py --motor google   # Google Imagen (Gemini API)
    python3 ../herramientas/generar_ilustraciones.py --motor firefly  # Adobe Firefly Services
    python3 ../herramientas/generar_ilustraciones.py --motor google --solo 01,03 --variantes 3

Claves (nunca en el repositorio; se leen del entorno):
    google:  GEMINI_API_KEY  (de https://aistudio.google.com/apikey)
    firefly: FIREFLY_SERVICES_CLIENT_ID y FIREFLY_SERVICES_CLIENT_SECRET
             (de un proyecto de Firefly Services en https://developer.adobe.com/console)

Las imágenes que ya existen no se regeneran salvo con --forzar. Con --variantes N la primera
va a ilustraciones/NN.jpg y las demás a ilustraciones/variantes/NN-2.jpg, NN-3.jpg..., para
elegir y copiar a mano la que guste más.
Solo usa la biblioteca estándar de Python 3.
"""
import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

# Qué personajes salen en cada lámina (nombre tal como aparece en la sección «Personajes»).
# Si una lámina no figura aquí, no se añade ninguna descripción de personaje.
PERSONAJES_POR_LAMINA = {
    "01": ["Vlad", "Matvéi"], "02": ["Vlad", "Matvéi"], "03": ["Yesenia"],
    "04": ["Vlad", "Marfa"], "05": ["Vlad", "Yesenia"], "10": ["Vlad"], "11": ["Vlad"],
    "12": ["Vlad", "Yesenia"], "13": ["Vlad"], "15": ["Teodoro"], "16": ["Yesenia"],
    "18": ["Vlad"], "20": ["Vlad"], "25": ["Teodoro"], "28": ["Vlad"],
    "29": ["Vlad", "Teodoro"], "30": ["Vlad"],
}
NEGATIVO = "text, letters, watermark, signature, gore, blood, corpses, modern objects"
LIMITE_FIREFLY = 1024  # caracteres máximos de una indicación en Firefly


def leer_ilustraciones(ruta):
    texto = open(ruta, encoding="utf-8").read()
    estilo = re.search(r"## Estilo común\s+>\s*(.+)", texto).group(1).strip()
    personajes = {}
    bloque = re.search(r"## Personajes\n(.+?)\n## ", texto, re.S).group(1)
    for m in re.finditer(r"- \*\*([^:*]+?)(?:,[^:*]*)?:\*\*\s*(.+)", bloque):
        # Se queda con la parte en inglés (antes de cualquier aclaración en castellano).
        desc = re.split(r"\s(?:Siglos|Tras|\(de niña)", m.group(2))[0].strip().rstrip(".")
        personajes[m.group(1).strip()] = desc
    laminas = []
    for m in re.finditer(r"^\|\s*(\d\d)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$", texto, re.M):
        laminas.append((m.group(1), m.group(2), m.group(3)))
    return estilo, personajes, laminas


def montar(num, escena, estilo, personajes, limite=None):
    partes = [escena]
    for nombre in PERSONAJES_POR_LAMINA.get(num, []):
        clave = next((k for k in personajes if k.startswith(nombre)), None)
        if clave:
            partes.append(personajes[clave])
    partes.append(estilo)
    prompt = ". ".join(p.rstrip(". ") for p in partes)
    if limite and len(prompt) > limite:  # si no cabe, se quitan personajes antes que el estilo
        prompt = ". ".join(p.rstrip(". ") for p in [escena, estilo])
    return prompt


def pedir(url, datos=None, cabeceras=None, metodo=None, form=False):
    if datos is not None:
        cuerpo = urllib.parse.urlencode(datos).encode() if form else json.dumps(datos).encode()
    else:
        cuerpo = None
    req = urllib.request.Request(url, data=cuerpo, headers=cabeceras or {}, method=metodo)
    if datos is not None and not form:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.reason}: {e.read().decode(errors='replace')[:500]}")


# ---------- Google Imagen (Gemini API) ----------
def generar_google(prompt, n):
    clave = os.environ.get("GEMINI_API_KEY") or sys.exit("Falta la variable GEMINI_API_KEY.")
    modelo = os.environ.get("IMAGEN_MODELO", "imagen-4.0-generate-001")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:predict"
    cuerpo = {"instances": [{"prompt": prompt}],
              "parameters": {"sampleCount": n, "aspectRatio": "3:4", "imageSize": "2K",
                             "personGeneration": "allow_adult"}}
    r = json.loads(pedir(url, cuerpo, {"x-goog-api-key": clave}))
    imagenes = [base64.b64decode(p["bytesBase64Encoded"]) for p in r.get("predictions", [])
                if "bytesBase64Encoded" in p]
    if not imagenes:
        raise RuntimeError("Imagen no devolvió ninguna imagen (puede haberla filtrado): "
                           + json.dumps(r)[:300])
    return imagenes


# ---------- Adobe Firefly Services ----------
_token = {}


def firefly_token():
    cid = os.environ.get("FIREFLY_SERVICES_CLIENT_ID")
    secreto = os.environ.get("FIREFLY_SERVICES_CLIENT_SECRET")
    if not (cid and secreto):
        sys.exit("Faltan FIREFLY_SERVICES_CLIENT_ID y FIREFLY_SERVICES_CLIENT_SECRET.")
    if not _token or _token["caduca"] < time.time() + 60:
        r = json.loads(pedir("https://ims-na1.adobelogin.com/ims/token/v3", {
            "grant_type": "client_credentials", "client_id": cid, "client_secret": secreto,
            "scope": "openid,AdobeID,read_organizations,firefly_enterprise,firefly_api,ff_apis",
        }, form=True))
        _token.update(valor=r["access_token"], caduca=time.time() + int(r.get("expires_in", 3600)))
    return cid, _token["valor"]


def subir_referencia_firefly(ruta):
    cid, token = firefly_token()
    tipo = "image/png" if ruta.lower().endswith(".png") else "image/jpeg"
    req = urllib.request.Request("https://firefly-api.adobe.io/v2/storage/image",
                                 data=open(ruta, "rb").read(), method="POST",
                                 headers={"Authorization": f"Bearer {token}", "x-api-key": cid,
                                          "Content-Type": tipo})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["images"][0]["id"]


def generar_firefly(prompt, n, referencia=None):
    cid, token = firefly_token()
    cab = {"Authorization": f"Bearer {token}", "x-api-key": cid}
    cuerpo = {"prompt": prompt, "contentClass": "art", "numVariations": n,
              "size": {"width": 1792, "height": 2304}, "negativePrompt": NEGATIVO}
    if referencia:
        cuerpo["style"] = {"imageReference": {"source": {"uploadId": referencia}}, "strength": 60}
    trabajo = json.loads(pedir("https://firefly-api.adobe.io/v3/images/generate-async", cuerpo, cab))
    while True:
        time.sleep(3)
        estado = json.loads(pedir(trabajo["statusUrl"], cabeceras=cab))
        if estado.get("status") == "succeeded":
            break
        if estado.get("status") in ("failed", "cancelled"):
            raise RuntimeError("Firefly no pudo generarla: " + json.dumps(estado)[:300])
    return [pedir(o["image"]["url"]) for o in estado["result"]["outputs"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--motor", choices=["google", "firefly"], help="generador que se usa")
    ap.add_argument("--ver", action="store_true", help="solo muestra las indicaciones completas")
    ap.add_argument("--solo", help="láminas concretas, por ejemplo 01,03,15")
    ap.add_argument("--variantes", type=int, default=1, help="imágenes por lámina (1-4)")
    ap.add_argument("--forzar", action="store_true", help="regenera aunque la imagen ya exista")
    ap.add_argument("--referencia", help="(firefly) imagen de referencia de estilo, p. ej. ilustraciones/03.jpg")
    ap.add_argument("--archivo", default="ILUSTRACIONES.md")
    a = ap.parse_args()

    estilo, personajes, laminas = leer_ilustraciones(a.archivo)
    if a.solo:
        pedidas = {x.strip().zfill(2) for x in a.solo.split(",")}
        laminas = [l for l in laminas if l[0] in pedidas]
    limite = LIMITE_FIREFLY if a.motor == "firefly" else None

    if a.ver or not a.motor:
        for num, cap, escena in laminas:
            p = montar(num, escena, estilo, personajes, limite)
            print(f"\n### {num} · {cap}  ({len(p)} caracteres)\n{p}")
        if not a.motor:
            print("\n(Para generarlas, añade --motor google o --motor firefly.)")
        return

    os.makedirs("ilustraciones/variantes", exist_ok=True)
    referencia = subir_referencia_firefly(a.referencia) if (a.referencia and a.motor == "firefly") else None
    hechas, fallos = 0, []
    for num, cap, escena in laminas:
        existentes = [f"ilustraciones/{num}.{e}" for e in ("jpg", "jpeg", "png")]
        if not a.forzar and any(os.path.exists(f) for f in existentes):
            print(f"{num} ya existe, la salto.")
            continue
        prompt = montar(num, escena, estilo, personajes, limite)
        print(f"{num} · {cap}…", flush=True)
        try:
            if a.motor == "google":
                imagenes = generar_google(prompt, max(1, min(a.variantes, 4)))
            else:
                imagenes = generar_firefly(prompt, max(1, min(a.variantes, 4)), referencia)
        except Exception as e:  # sigue con las demás y avisa al final
            print(f"   error: {e}")
            fallos.append(num)
            continue
        for i, datos in enumerate(imagenes):
            ext = "png" if datos[:8] == b"\x89PNG\r\n\x1a\n" else "jpg"
            ruta = f"ilustraciones/{num}.{ext}" if i == 0 else f"ilustraciones/variantes/{num}-{i + 1}.{ext}"
            open(ruta, "wb").write(datos)
            print(f"   guardada {ruta}")
        hechas += 1
    print(f"\nListo: {hechas} láminas generadas." + (f" Fallaron: {', '.join(fallos)}." if fallos else ""))
    print("Ejecuta ./construir.sh para meterlas en el libro.")


if __name__ == "__main__":
    main()
