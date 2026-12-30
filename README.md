# El primer hijo de la noche. Memorias del primer padre

Novela en primera persona, al estilo de unas memorias históricas, narrada por Caín desde su sueño bajo la tierra, poco antes de despertar en 2030. Edición propia pensada para publicar en Amazon KDP: unas 350 páginas en formato 6 × 9 pulgadas, con 37 ilustraciones a página completa.

## Estado

Primer borrador completo: prólogo, 36 capítulos y epílogo, unas 83.000 palabras. Sin ilustraciones, el PDF de 6 × 9 tiene 318 páginas, con índice y números de página; con las 37 láminas llega a unas 355.

Autor: Cesar Velandia. Las 37 láminas están hechas como grabados vectoriales provisionales (`herramientas/laminas.sh`); con ellas el PDF tiene 356 páginas en EB Garamond. Se pueden sustituir una a una por imágenes de Firefly o Gemini. Ya se hizo una primera revisión de coherencia (nombres, fechas, edades). La estructura completa, los nombres y las reglas de estilo están en [`BIBLIA.md`](BIBLIA.md); lo que queda para la segunda parte, en [`SECUELA.md`](SECUELA.md), y su estructura, en [`BIBLIA-SECUELA.md`](BIBLIA-SECUELA.md).

## Archivos

| Ruta | Contenido |
|---|---|
| `BIBLIA.md` | Reglas de la versión propia: tabla de nombres rusos, voz, extensión y los 36 capítulos |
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
