#!/usr/bin/env python3
"""Prepara los tres libros para narrarlos como audiolibros (ElevenLabs Studio → Spotify for Authors).

Uso: python3 herramientas/audiolibro.py
Escribe en entrega/Audiolibros/<libro>/:
  Guion-para-ElevenLabs.epub   el texto listo para importar en ElevenLabs Studio, un capítulo por pista
  texto/NN-....txt             el mismo texto, una pista por archivo, para revisar o pegar a mano
  Portada-audiolibro.jpg       portada cuadrada de 3000 x 3000 (la crea herramientas/portada_audio.sh)
  LEEME.txt                    pasos, voces y número de caracteres (créditos de ElevenLabs)

El texto de narración no es el del libro impreso: sin índice, sin láminas, sin marcas de formato,
con los números romanos, las citas y las abreviaturas escritas como se leen, los nombres extranjeros
escritos como se pronuncian en español, y los créditos de apertura y cierre que piden las tiendas.
"""
import re
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AUTOR = "Cesar Velandia"

LIBROS = [
    dict(carpeta="El tercer hijo", fuente=RAIZ / "el-tercer-hijo/capitulos",
         titulo="El tercer hijo", subtitulo="Memorias de Set"),
    dict(carpeta="El primer hijo de la noche", fuente=RAIZ / "capitulos",
         titulo="El primer hijo de la noche", subtitulo="Memorias del primer padre"),
    dict(carpeta="La sangre de Set", fuente=RAIZ / "la-sangre-de-set/capitulos",
         titulo="La sangre de Set", subtitulo="Memorias del guardián de Tartaria"),
]

# Nombres que una voz en español leería mal: se escriben como suenan. Solo afecta al audio.
PRONUNCIACION = {
    "Sighişoara": "Siguishoara", "Sighișoara": "Siguishoara",
    "Târgovişte": "Tirgovishte", "Târgoviște": "Tirgovishte",
    "Drăculea": "Dráculea", "Ţepeş": "Tsépesh", "Țepeș": "Tsépesh",
    "Karacadağ": "Karacadá", "Köten": "Kéten", "Eğrigöz": "Eirigós", "Bălteni": "Bálteni",
    "Orăștie": "Orashtie", "Miorița": "Mióritsa", "devşirme": "devshirme", "Mușat": "Mushat",
    "Argeş": "Árgesh", "Argeș": "Árgesh", "Braşov": "Brashov", "Brașov": "Brashov",
    "Mureș": "Múresh", "Bătrân": "Batrín", "Çayönü": "Chayoniú", "Çatalhöyük": "Chatal Jöyük",
    "Göbekli": "Guebekli", "Spała": "Spaua", "Kítezh": "Kítesh", "Arzhán": "Arshán",
    "Nizhni": "Nishni", "Müller": "Míuler", "Lübeck": "Líubek", "Würzburg": "Vúrtsburg",
    "Upyr": "Úpir", "upyr": "úpir", "Qashliq": "Kashlik", "Wampyr": "Vámpir", "Göldi": "Guéldi",
    "Flückinger": "Flíkinguer", "Swieten": "Suíten", "Croyère": "Cruayer",
}

UNIDADES = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez",
            "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho",
            "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro", "veinticinco",
            "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
DECENAS = {30: "treinta", 40: "cuarenta", 50: "cincuenta", 60: "sesenta", 70: "setenta", 80: "ochenta", 90: "noventa"}
ORDINALES = ["", "primero", "segundo", "tercero", "cuarto", "quinto", "sexto", "séptimo", "octavo",
             "noveno", "décimo"]


def palabras(n):
    if n < 30:
        return UNIDADES[n]
    if n < 100:
        d, u = divmod(n, 10)
        return DECENAS[d * 10] + (f" y {UNIDADES[u]}" if u else "")
    return str(n)


def romano(s):
    val = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    total = 0
    for i, ch in enumerate(s):
        v = val[ch]
        total += -v if i + 1 < len(s) and val[s[i + 1]] > v else v
    return total


ROM = r"(?:X{0,3})(?:IX|IV|V?I{0,3})"


def normalizar(t):
    t = re.sub(r"\ba\.\s?C\.", "antes de Cristo", t)
    t = re.sub(r"\bd\.\s?C\.", "después de Cristo", t)
    # siglos: «siglo XV», «siglos XI y XIII», «s. V»
    t = re.sub(r"\bs\.\s?(" + ROM + r")\b", lambda m: "siglo " + palabras(romano(m.group(1))), t)
    t = re.sub(r"\b(siglos?) (" + ROM + r")-(" + ROM + r")\b",
               lambda m: f"siglos {palabras(romano(m.group(2)))} a {palabras(romano(m.group(3)))}" if m.group(2) and m.group(3) else m.group(0), t)
    t = re.sub(r"\b(siglos?) (" + ROM + r")\b", lambda m: f"{m.group(1)} {palabras(romano(m.group(2)))}" if m.group(2) else m.group(0), t)
    t = re.sub(r"(siglos? [a-zé]+) y (el |del )?(" + ROM + r")\b",
               lambda m: f"{m.group(1)} y {m.group(2) or ''}{palabras(romano(m.group(3)))}" if m.group(3) else m.group(0), t)
    # «desde el siglo trece hasta bien entrado el XV»
    t = re.sub(r"(siglo [a-zé]+[^.]{0,60}?\b(?:el|del|al)) (" + ROM + r")\b",
               lambda m: f"{m.group(1)} {palabras(romano(m.group(2)))}" if m.group(2) else m.group(0), t)
    # reyes y papas: «Vlad III», «Iván VI», «Basarab I»
    def regio(m):
        n = romano(m.group(2))
        return f"{m.group(1)} {ORDINALES[n] if n <= 10 else palabras(n)}"
    t = re.sub(r"\b([A-ZÁÉÍÓÚ][a-záéíóúñ]+) (" + ROM + r")\b(?![a-záéíóú])", lambda m: regio(m) if m.group(2) else m.group(0), t)
    # citas de obras antiguas: «IV, 94-96», «I, 6», «libro IV»
    t = re.sub(r"\blibro (" + ROM + r")\b", lambda m: "libro " + palabras(romano(m.group(1))) if m.group(1) else m.group(0), t)
    t = re.sub(r"\b(" + ROM + r"), (\d+)", lambda m: f"libro {palabras(romano(m.group(1)))}, capítulo {m.group(2)}" if m.group(1) else m.group(0), t)
    # citas bíblicas: «4:25», «4:19-22»
    t = re.sub(r"\b(\d+):(\d+)-(\d+)\b", r"capítulo \1, versículos \2 a \3", t)
    t = re.sub(r"\b(\d+):(\d+)\b", r"capítulo \1, versículo \2", t)
    t = re.sub(r"\b(\d+)-(\d+)\b", r"\1 a \2", t)
    t = re.sub(r"\bcapítulo (\d+) a (\d+)", r"capítulos \1 a \2", t)
    for k, v in PRONUNCIACION.items():
        t = re.sub(rf"\b{re.escape(k)}\b", v, t)
    t = t.replace("©", "Copyright")
    return t


def limpiar(md):
    md = re.sub(r"```\{=openxml\}.*?```", "", md, flags=re.S)
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    md = re.sub(r"!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?", "", md)
    out = []
    for linea in md.splitlines():
        s = linea.strip()
        if s in ("\\*", "*", "* * *", "***", "---"):
            out.append("")  # cambio de escena: una pausa
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            nivel, txt = len(m.group(1)), m.group(2)
            cap = re.match(r"^(\d+)\.\s+(.*)$", txt)
            if nivel == 2 and cap:
                txt = f"Capítulo {palabras(int(cap.group(1)))}. {cap.group(2)}"
            out.append("")
            out.append(txt.rstrip(".") + ".")
            out.append("")
            continue
        s = re.sub(r"^[-*]\s+", "", s)               # viñetas
        s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)       # negrita
        s = re.sub(r"(?<![\w*])\*(.+?)\*(?![\w*])", r"\1", s)  # cursiva
        s = s.replace("\\*", "").replace("\\", "")
        out.append(s)
    txt = "\n".join(out)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return normalizar(txt)


def pistas(libro):
    """Devuelve [(titulo_pista, texto)]: créditos, un archivo por capítulo, créditos finales."""
    portada = (libro["fuente"] / "00-portada.md").read_text(encoding="utf-8")
    aviso = ""
    m = re.search(r"©.*", portada, flags=re.S)
    if m:
        aviso = limpiar(m.group(0))
    t, sub = libro["titulo"], libro["subtitulo"]
    res = [("Créditos iniciales",
            f"{t}. {sub}.\n\nEscrito por {AUTOR}.\n\nNarrado por una voz digital.\n\n{aviso}")]
    for f in sorted(libro["fuente"].glob("*.md")):
        if f.stem == "00-portada":
            continue
        md = f.read_text(encoding="utf-8")
        texto = limpiar(md)
        primera = next((l for l in texto.splitlines() if l.strip()), f.stem)
        # si el capítulo abre una parte, la pista se nombra por el capítulo
        caps = [l for l in texto.splitlines() if l.startswith("Capítulo ")]
        nombre = caps[0].rstrip(".") if caps else primera.rstrip(".")
        res.append((nombre, texto))
    res.append(("Créditos finales",
                f"Has escuchado {t}. {sub}. Escrito por {AUTOR}.\n\n"
                f"Copyright 2026, {AUTOR}. Todos los derechos reservados.\n\nFin."))
    return res


def slug(s):
    s = s.lower()
    for a, b in zip("áéíóúüñ", "aeiouun"):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]


def main():
    base = RAIZ / "entrega" / "Audiolibros"
    base.mkdir(parents=True, exist_ok=True)
    resumen = []
    for libro in LIBROS:
        d = base / libro["carpeta"]
        txtdir = d / "texto"
        if txtdir.exists():
            for p in txtdir.glob("*.txt"):
                p.unlink()
        txtdir.mkdir(parents=True, exist_ok=True)
        ps = pistas(libro)
        md = [f"---\ntitle: \"{libro['titulo']}\"\nsubtitle: \"{libro['subtitulo']}\"\nauthor: \"{AUTOR}\"\nlang: es-ES\n---\n"]
        total = 0
        for i, (nombre, texto) in enumerate(ps):
            (txtdir / f"{i:02d}-{slug(nombre)}.txt").write_text(texto + "\n", encoding="utf-8")
            cuerpo = texto
            # en el EPUB el título de la pista es el encabezado; no se repite en el cuerpo
            lineas = texto.splitlines()
            if lineas and lineas[0].rstrip(".") == nombre:
                cuerpo = "\n".join(lineas[1:]).strip()
            md.append(f"# {nombre}\n\n{cuerpo}\n")
            total += len(texto)
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as tmp:
            tmp.write("\n".join(md))
        subprocess.run(["pandoc", tmp.name, "-o", str(d / "Guion-para-ElevenLabs.epub"), "--split-level=1",
                        "--toc", "--toc-depth=1"], check=True)
        Path(tmp.name).unlink()
        horas = total / 15 / 60 / 60 * 1.0  # unos 15 caracteres por segundo de narración
        resumen.append((libro["carpeta"], len(ps), total, horas))
        print(f"{libro['carpeta']}: {len(ps)} pistas, {total:,} caracteres, unas {horas:.1f} horas".replace(",", "."))
    return resumen


if __name__ == "__main__":
    main()
