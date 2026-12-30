# Audiolibro de *La primera. Memorias de Lilith*

- `texto/`: una pista por capítulo (35, con los créditos), unos 372.000 caracteres.
- `voces.json`: quién habla. Narra Lilith, que hace también de las demás mujeres; la voz grave hace de los hombres.
- `guion/`: el texto repartido en 262 piezas, una por línea (`VOZ|texto`; `¶` es un cambio de párrafo).
- `piezas/NN-nombre/001.mp3`…: lo que sale de ElevenLabs (modelo `eleven_v4`). No se guarda en git.
- `final/`: pistas montadas, MP3 de 192 kbps, 44,1 kHz, mono. No se guarda en git.

`python3 herramientas/audiolibro_primera.py guion` rehace el guion; `… ensamblar` monta las pistas completas.

Coste medido: medio crédito por carácter, unos 187.000 créditos el libro entero.
