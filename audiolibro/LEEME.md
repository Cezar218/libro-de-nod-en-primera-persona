# Audiolibro

Narración con ElevenLabs y publicación en Spotify for Authors.

1. `python3 herramientas/narracion.py` crea en `audiolibro/texto/` una pista por capítulo (40 en total, unos 444.000 caracteres), más los créditos iniciales y finales.
2. `python3 herramientas/guion.py` reparte el texto entre las voces según `audiolibro/voces.json` (la voz diseñada «Caín», un anciano grave y lento, narra y hace de Caín y los hombres; la voz diseñada «Lilith», etérea y serena, hace de Lilith y las demás mujeres; B es Baba Yagá; el epílogo lo narra entero la voz de mujer) y escribe `audiolibro/guion/`, una pieza por línea: 354 piezas en total.
3. Cada pieza se narra en ElevenLabs con su voz y se guarda en `audiolibro/piezas/NN-nombre/001.mp3`, `002.mp3`…; `python3 herramientas/ensamblar.py` une las piezas de cada pista en `audiolibro/crudo/`.

   (Con una sola voz: cada pista se narra en ElevenLabs con la misma voz y el mismo modelo, y el MP3 se guarda en `audiolibro/crudo/` con el mismo nombre que su `.txt` (`02-el-valle.mp3`). Si una pista sale en varias partes, se guardan como `02-el-valle.parte1.mp3`, `02-el-valle.parte2.mp3`…)
4. `herramientas/masterizar.sh` nivela el volumen y deja en `audiolibro/final/` los MP3 a 192 kbps, 44,1 kHz, mono, con silencio al principio y al final, y una `muestra.mp3` de 5 minutos.
5. En Spotify for Authors: subir las pistas de `final/` en orden, la muestra y la portada cuadrada (2400 × 2400), y declarar que la narración es con voz de IA.

Los MP3 no se guardan en el repositorio, porque pesan demasiado.
