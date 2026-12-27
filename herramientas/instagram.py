#!/usr/bin/env python3
"""Kit de Instagram para la Saga del Libro de Nod.

Uso: python3 herramientas/instagram.py
Escribe en entrega/Instagram/:
  00-foto-de-perfil.jpg              1080 x 1080 (se ve recortada en círculo)
  01-saga.jpg                        1080 x 1350, los tres libros en orden de lectura
  NN-<libro>-portada.jpg             1080 x 1350, una por libro
  NN-<libro>-cita.jpg                1080 x 1350, una frase de cada libro
  NN-<libro>-historia.jpg            1080 x 1920, para historias y para el fondo del reel
  NN-<libro>-reel.mp4                1080 x 1920, 45 s de la muestra del audiolibro (reel, Short, TikTok)
  NN-<libro>-youtube.jpg / .mp4      1920 x 1080, la muestra entera de 5 minutos para YouTube
Los textos para copiar (bio, pies de foto, etiquetas) están en Textos.txt.
Las cuentas son de la saga, no del autor: el nombre del autor sólo aparece donde ya
lo llevan las portadas de los libros.
"""
import html, json, os, subprocess, tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "entrega" / "Instagram"
F = (RAIZ / "herramientas" / "fuentes").as_uri()
INK, BONE = "#0c0a09", "#e9dfc9"

LIBROS = [  # orden de lectura
    dict(n=1, slug="el-tercer-hijo", titulo="El tercer hijo", t1="EL TERCER", t2="HIJO",
         sub="Memorias de Set", acento="#f0c472", quien="Set",
         cita="Tuve miedo.<br>Y mandé a buscarlo de todas formas.",
         tapa=RAIZ / "el-tercer-hijo/portada/portada-kindle.jpg",
         audio=RAIZ / "entrega/Audiolibros/El tercer hijo/final/muestra.mp3",
         cuadrada=RAIZ / "entrega/Audiolibros/El tercer hijo/Portada-audiolibro.jpg"),
    dict(n=2, slug="el-primer-hijo-de-la-noche", titulo="El primer hijo de la noche",
         t1="EL PRIMER HIJO", t2="DE LA NOCHE", sub="Memorias del primer padre", acento="#c42a25",
         quien="Caín", cita="Yo soy el más viejo de todos.",
         tapa=RAIZ / "portada/portada-kindle.jpg",
         audio=RAIZ / "entrega/Audiolibros/El primer hijo de la noche/final/muestra.mp3",
         cuadrada=RAIZ / "entrega/Audiolibros/El primer hijo de la noche/Portada-audiolibro.jpg"),
    dict(n=3, slug="la-sangre-de-set", titulo="La sangre de Set", t1="LA SANGRE", t2="DE SET",
         sub="Memorias del guardián de Tartaria", acento="#e8a868", quien="Vlad",
         cita="Lo hice yo.<br>No tuve a nadie detrás.",
         tapa=RAIZ / "la-sangre-de-set/portada/portada-kindle.jpg",
         audio=RAIZ / "entrega/Audiolibros/La sangre de Set/final/muestra.mp3",
         cuadrada=RAIZ / "entrega/Audiolibros/La sangre de Set/Portada-audiolibro.jpg"),
]

BASE_CSS = f"""
@font-face {{ font-family: Cinzel; font-weight: 400; src: url({F}/Cinzel-normal-400.ttf); }}
@font-face {{ font-family: Cinzel; font-weight: 600; src: url({F}/Cinzel-normal-600.ttf); }}
@font-face {{ font-family: Garamond; font-style: normal; src: url({F}/EBGaramond-normal-400.ttf); }}
@font-face {{ font-family: Garamond; font-style: italic; src: url({F}/EBGaramond-italic-400.ttf); }}
html, body {{ margin: 0; width: 100%; height: 100%; background: {INK}; color: {BONE}; overflow: hidden; }}
body {{ position: relative; font-family: Garamond, serif; }}
.cinzel {{ font-family: Cinzel, serif; }}
.fondo {{ position: absolute; inset: -60px; background-size: cover; background-position: center;
          filter: blur(38px) brightness(.32) saturate(1.1); }}
.grano {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 40%, transparent 30%, rgba(0,0,0,.7)); }}
"""


def pagina(cuerpo, css=""):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{BASE_CSS}{css}</style></head><body>{cuerpo}</body></html>'


def perfil():
    css = """
    .c { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    .saga { font-size: 50px; letter-spacing: 18px; margin-left: 18px; color: #cfc6b0; }
    .nod { font-size: 250px; font-weight: 600; letter-spacing: 20px; margin: 6px 0 0 20px; line-height: 1; }
    .hilos { width: 520px; height: 170px; margin-top: 10px; }
    .fondo2 { position: absolute; inset: 0; background: radial-gradient(circle at 50% 50%, #2a1712 0%, #120d0b 55%, #070605 100%); }
    """
    hilos = "".join(
        f'<path d="M215 4 C {215 + d} 60, {215 + d * .8:.0f} 120, 215 166" stroke="{c}" stroke-width="2.6" fill="none" opacity=".9"/>'
        for d, c in [(-150, "#f0c472"), (-60, "#c42a25"), (40, "#f0c472"), (120, "#e8a868"), (180, "#c42a25")])
    return pagina(f"""<div class="fondo2"></div><div class="c">
      <div class="saga cinzel">LIBRO DE</div><div class="nod cinzel">NOD</div>
      <svg class="hilos" viewBox="-45 0 520 170">{hilos}</svg></div>""", css)


def saga():
    css = """
    .tit { position: absolute; top: 70px; width: 100%; text-align: center; }
    .tit .a { font-size: 34px; letter-spacing: 14px; color: #cfc6b0; }
    .tit .b { font-size: 78px; font-weight: 600; letter-spacing: 8px; margin-top: 8px; }
    .fila { position: absolute; top: 300px; left: 0; right: 0; display: flex; justify-content: center; gap: 34px; }
    .libro { width: 300px; text-align: center; }
    .libro img { width: 310px; height: 496px; object-fit: cover; box-shadow: 0 24px 60px rgba(0,0,0,.8); }
    .libro .n { font-family: Cinzel; font-size: 30px; margin-top: 26px; }
    .libro .t { font-size: 30px; font-style: italic; margin-top: 6px; line-height: 1.15; }
    .pie { position: absolute; bottom: 150px; width: 100%; text-align: center; font-size: 36px; font-style: italic; color: #cfc6b0; }
    """
    libros = "".join(
        f'<div class="libro"><img src="{b["tapa"].as_uri()}"><div class="n" style="color:{b["acento"]}">{b["n"]}</div>'
        f'<div class="t">{b["titulo"]}</div></div>' for b in LIBROS)
    return pagina(f"""<div class="fondo" style="background-image:url({LIBROS[1]['tapa'].as_uri()})"></div><div class="grano"></div>
      <div class="tit cinzel"><div class="a">SAGA DEL</div><div class="b">LIBRO DE NOD</div></div>
      <div class="fila">{libros}</div>
      <div class="pie">Diez mil años contados por quienes los vivieron</div>""", css)


def portada(b, alto):
    arriba = 70 if alto == 1350 else 260
    css = f"""
    .tapa {{ position: absolute; top: {arriba}px; left: 50%; transform: translateX(-50%); height: 1010px;
             box-shadow: 0 30px 80px rgba(0,0,0,.85), 0 0 0 1px rgba(255,255,255,.06); }}
    .pie {{ position: absolute; top: {arriba + 1060}px; width: 100%; text-align: center; }}
    .pie .a {{ font-family: Cinzel; font-size: 30px; letter-spacing: 8px; color: {b['acento']}; }}
    .pie .b {{ font-size: 40px; font-style: italic; margin-top: 10px; }}
    .pie .c {{ font-family: Cinzel; font-size: 30px; letter-spacing: 6px; margin-top: 70px; color: #cfc6b0; }}
    """
    extra = ('<div class="c">LIBRO · EBOOK · AUDIOLIBRO</div>' if alto == 1920 else "")
    return pagina(f"""<div class="fondo" style="background-image:url({b['tapa'].as_uri()})"></div><div class="grano"></div>
      <img class="tapa" src="{b['tapa'].as_uri()}">
      <div class="pie"><div class="a">SAGA DEL LIBRO DE NOD · {b['n']}</div>
      {extra}</div>""", css)


def cita(b):
    css = f"""
    .c {{ position: absolute; inset: 0 110px; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; }}
    .q span {{ color: {b['acento']}; font-style: normal; }}
    .q {{ font-size: 86px; font-style: italic; line-height: 1.22; }}
    .linea {{ width: 220px; height: 2px; background: {b['acento']}; box-shadow: 0 0 14px {b['acento']}; margin: 70px 0 40px; }}
    .quien {{ font-family: Cinzel; font-size: 34px; letter-spacing: 8px; color: #cfc6b0; }}
    .libro {{ font-family: Cinzel; font-size: 46px; font-weight: 600; letter-spacing: 4px; margin-top: 18px; }}
    """
    return pagina(f"""<div class="fondo" style="background-image:url({b['tapa'].as_uri()})"></div><div class="grano"></div>
      <div class="c"><div class="q"><span>«</span>{b['cita']}<span>»</span></div><div class="linea"></div>
      <div class="quien">{html.escape(b['quien']).upper()}, EN</div><div class="libro">{b['titulo'].upper()}</div></div>""", css)


def youtube(b):
    css = f"""
    .cuad {{ position: absolute; top: 120px; left: 130px; width: 840px; height: 840px;
             box-shadow: 0 30px 90px rgba(0,0,0,.85); }}
    .txt {{ position: absolute; top: 0; bottom: 0; left: 1060px; right: 90px; display: flex;
            flex-direction: column; justify-content: center; }}
    .a {{ font-family: Cinzel; font-size: 30px; letter-spacing: 8px; color: {b['acento']}; }}
    .t1 {{ font-family: Cinzel; font-size: 58px; letter-spacing: 4px; margin-top: 30px; }}
    .t2 {{ font-family: Cinzel; font-size: 104px; font-weight: 600; letter-spacing: 3px; line-height: 1.05; }}
    .s {{ font-size: 46px; font-style: italic; margin-top: 18px; }}
    .linea {{ width: 200px; height: 2px; background: {b['acento']}; margin: 44px 0; }}
    .au {{ font-family: Cinzel; font-size: 34px; letter-spacing: 8px; color: #cfc6b0; }}
    .m {{ font-size: 36px; font-style: italic; margin-top: 16px; color: #cfc6b0; }}
    """
    return pagina(f"""<div class="fondo" style="background-image:url({b['cuadrada'].as_uri()})"></div><div class="grano"></div>
      <img class="cuad" src="{b['cuadrada'].as_uri()}">
      <div class="txt"><div class="a">SAGA DEL LIBRO DE NOD · {b['n']}</div>
      <div class="t1">{b['t1']}</div><div class="t2">{b['t2']}</div><div class="s">{b['sub']}</div>
      <div class="linea"></div>
      <div class="m">Muestra del audiolibro · narrado con voz digital</div></div>""", css)


def video_youtube(b, imagen, destino):
    """La muestra entera (5 min) sobre una imagen fija de 1920 x 1080."""
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "24", "-i", str(imagen),
        "-i", str(b["audio"]), "-c:v", "libx264", "-tune", "stillimage", "-preset", "medium",
        "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1", "-shortest",
        "-movflags", "+faststart", str(destino)], check=True)


def reel(b, fondo, destino):
    """45 s de la muestra sobre la imagen de historia, con un acercamiento lento."""
    seg = 45
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "30", "-i", str(fondo),
        "-i", str(b["audio"]), "-t", str(seg),
        "-filter_complex",
        f"[0:v]scale=1188:2112,zoompan=z='1+0.06*on/({seg}*30)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        f":d={seg * 30}:s=1080x1920:fps=30,fade=t=in:st=0:d=1,fade=t=out:st={seg - 1.5}:d=1.5,format=yuv420p[v];"
        f"[1:a]afade=t=in:st=0:d=0.5,afade=t=out:st={seg - 2}:d=2[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
        "-c:a", "aac", "-b:a", "160k", "-map_metadata", "-1", "-shortest", "-movflags", "+faststart", str(destino)], check=True)


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    trabajos = []

    def poner(nombre, contenido, w, h):
        p = tmp / (nombre + ".html")
        p.write_text(contenido, encoding="utf-8")
        trabajos.append(dict(html=str(p), out=str(SALIDA / (nombre + ".jpg")), w=w, h=h))

    poner("00-foto-de-perfil", perfil(), 1080, 1080)
    poner("01-saga", saga(), 1080, 1350)
    for i, b in enumerate(LIBROS):
        k = f"{i + 2:02d}-{b['slug']}"
        poner(k + "-portada", portada(b, 1350), 1080, 1350)
        poner(k + "-cita", cita(b), 1080, 1350)
        poner(k + "-historia", portada(b, 1920), 1080, 1920)
        if b["cuadrada"].exists():
            poner(k + "-youtube", youtube(b), 1920, 1080)
    (tmp / "trabajos.json").write_text(json.dumps(trabajos), encoding="utf-8")
    subprocess.run(["node", str(RAIZ / "herramientas" / "capturar.js"), str(tmp / "trabajos.json")], check=True)

    for i, b in enumerate(LIBROS):
        k = f"{i + 2:02d}-{b['slug']}"
        if b["audio"].exists():
            reel(b, SALIDA / (k + "-historia.jpg"), SALIDA / (k + "-reel.mp4"))
            video_youtube(b, SALIDA / (k + "-youtube.jpg"), SALIDA / (k + "-youtube.mp4"))
            print("reel y video de YouTube:", k)
        else:
            print("sin muestra de audio, no hay reel:", b["titulo"])


if __name__ == "__main__":
    main()
