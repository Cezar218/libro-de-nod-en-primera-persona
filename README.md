# El primer hijo de la noche. Memorias del primer padre

Novela en primera persona, al estilo de unas memorias históricas, narrada por Caín desde su sueño bajo la tierra, poco antes de despertar en 2030. Edición propia pensada para publicar en Amazon KDP: unas 350 páginas en formato 6 × 9 pulgadas, con 37 ilustraciones a página completa.

## Estado

Primer borrador completo: prólogo, 36 capítulos y epílogo, unas 83.000 palabras. Sin ilustraciones, el PDF de 6 × 9 tiene 318 páginas, con índice y números de página; con las 37 láminas llega a unas 355.

Autor: Cesar Velandia. Las 37 láminas están hechas como grabados vectoriales provisionales (`herramientas/laminas.sh`); con ellas el PDF tiene 356 páginas en EB Garamond. Se pueden sustituir una a una por imágenes de Firefly o Gemini. Ya se hizo una primera revisión de coherencia (nombres, fechas, edades). La estructura completa, los nombres y las reglas de estilo están en [`BIBLIA.md`](BIBLIA.md); lo que queda para la segunda parte, en [`SECUELA.md`](SECUELA.md).

## Los otros dos libros del mismo mundo

| Carpeta | Libro | Estado |
|---|---|---|
| `la-sangre-de-set/` | *La sangre de Set*: memorias de Vlad, de 1476 a 1918 (Tartaria y la Rusia imperial) | Completo: prólogo, 30 capítulos y nota histórica, unas 67.900 palabras, 307 páginas en 6 × 9 |
| `el-tercer-hijo/` | *El tercer hijo. Memorias de Set*: precuela, de la tarde roja a 1476 | Completo: prólogo, 30 capítulos y nota histórica, unas 46.000 palabras, 225 páginas en 6 × 9 con 31 láminas |

Las indicaciones para las 31 ilustraciones de *La sangre de Set* están en [`la-sangre-de-set/ILUSTRACIONES.md`](la-sangre-de-set/ILUSTRACIONES.md); las imágenes van en `la-sangre-de-set/ilustraciones/`.

Las 31 láminas de *El tercer hijo* son grabados vectoriales en el mismo estilo que los otros dos libros, con el acento del trigo y del cobre (el canto de Set sube en hilos dorados, como los hilos rojos de Caín). Se dibujan con `herramientas/ilustrar_tercer.py` y se generan con `herramientas/laminas_tercer.sh [NN ...]`; quedan en `el-tercer-hijo/ilustraciones/`.

Las portadas de *La sangre de Set* (Kindle y tapa blanda) se generan con `herramientas/portada_sangre.sh` y quedan en `la-sangre-de-set/portada/`.

Las de *El tercer hijo*, con `herramientas/portada_tercer.sh [crema|blanco] [PAGINAS]`; quedan en `el-tercer-hijo/portada/`.

Cada carpeta tiene su propio `construir.sh`, que usa las mismas herramientas de `herramientas/`. *El tercer hijo* termina exactamente donde empieza *La sangre de Set*.

## Archivos

| Ruta | Contenido |
|---|---|
| `BIBLIA.md` | Reglas de la versión propia: tabla de nombres rusos, voz, extensión y los 36 capítulos |
| `PRECUELA-SET.md` | Bosquejo de la precuela *El tercer hijo*: cómo la sangre de Set llega hasta Vlad III |
| `TARTARIA.md` | Bosquejo de *La sangre de Set*: Vlad, Tartaria y la Rusia imperial (1476-1918) |
| `ILUSTRACIONES.md` | Las 37 indicaciones para Adobe Firefly y cómo guardar las imágenes |
| `capitulos/` | El texto del libro, un archivo por capítulo |
| `ilustraciones/` | Las imágenes generadas (`00.jpg` a `36.jpg`) |
| `borrador-v1/` | Primera versión, de aficionado, con los nombres originales del Libro de Nod; solo de referencia, no se publica |
| `herramientas/epub.css` | Estilo del libro electrónico |
| `construir.sh` | Genera el libro. El índice impreso se calcula en dos pasadas: la primera mide en qué página cae cada título y la segunda pone los números |
| `herramientas/indice.py` | Escribe el índice impreso con puntos guía y números de página |
| `herramientas/laminas.sh` | Dibuja las 37 láminas vectoriales (`ilustrar.py`) y las guarda como JPG de 1800 × 2700 en `ilustraciones/` |
| `herramientas/portada.sh` | Genera `portada/portada-kindle.jpg` (1600 × 2560) para el libro electrónico en KDP |
| `herramientas/tapa.sh` | Genera la tapa del libro impreso (contraportada, lomo y portada) en `portada/tapa-blanda.pdf`. Uso: `herramientas/tapa.sh crema` o `blanco`, después de `./construir.sh` |
| `herramientas/fuentes/` | EB Garamond y Cinzel (licencia SIL OFL), usadas en la portada |
| `herramientas/referencia.py` | Plantilla de Word para KDP (6 × 9, márgenes en espejo, EB Garamond) |

## Generar el libro

Requiere [pandoc](https://pandoc.org), Python con `python-docx` y `pypdf`, LibreOffice y la fuente EB Garamond instalada (está en `herramientas/fuentes/`).

```bash
./construir.sh
```

Crea en `salida/` (esa carpeta no se guarda en el repositorio):

- `El-primer-hijo-de-la-noche.docx` y `El-primer-hijo-de-la-noche.pdf`: libro impreso para KDP, con las ilustraciones que haya en `ilustraciones/`.
- `El-primer-hijo-de-la-noche.epub`: libro electrónico para Kindle, con la portada incluida y las láminas reducidas (unos 4,7 MB). Pasa EPUBCheck sin errores.

## Derechos

Esta versión solo usa material de dominio público (el Génesis, las leyendas de Lilith, los arcángeles, el folclore eslavo) y nombres y linajes propios. No usa nombres ni términos de *El Libro de Nod* ni de *Vampire: The Masquerade*, que pertenecen a Paradox Interactive. La carpeta `borrador-v1/` sí los usa y no debe publicarse.

## Audiolibros (Spotify)

- `python3 herramientas/audiolibro.py` prepara en `entrega/Audiolibros/<libro>/` el guion para narrar: un `.txt` por pista y un `Guion-para-ElevenLabs.epub`, con números, siglos y citas escritos para leerse en voz alta.
- `bash herramientas/portada_audio.sh` crea la portada cuadrada de 3000 × 3000 de cada libro.
- Flujo: ElevenLabs Studio (importar el EPUB, elegir la voz, generar) → Export → Publish → Spotify → Spotify for Authors.
