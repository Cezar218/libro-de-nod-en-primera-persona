# Ilustraciones

37 ilustraciones a página completa: una portada interior y una por capítulo.

## Láminas vectoriales (ya incluidas)

`ilustraciones/` ya contiene las 37 láminas dibujadas por código, en estilo grabado (tinta negra, hueso y rojo, siluetas, sin texto), a 1800 × 2700 píxeles y 300 ppp. Se generan con:

```bash
herramientas/laminas.sh          # las 37
herramientas/laminas.sh 06 36    # solo algunas
```

Cada escena es una función `sNN` en `herramientas/ilustrar.py`. Requiere Python con Pillow y Node con Playwright. Para usar una imagen de IA en lugar de una lámina vectorial, basta con sobrescribir `ilustraciones/NN.jpg` (y no volver a ejecutar `laminas.sh` para ese número).

## Cómo generarlas con IA

1. En Adobe Firefly, elige formato **vertical 2:3** (1600 × 2400 píxeles o más, para impresión a 300 ppp en 6 × 9 pulgadas: 1800 × 2700 es lo ideal).
2. Pega el texto de la ilustración y, al final, el estilo común.
3. Guarda cada imagen en `ilustraciones/` con el nombre exacto de la tabla (por ejemplo, `ilustraciones/01.jpg`). Sirven `.jpg` o `.png`.
4. Ejecuta `./construir.sh`: el script coloca cada imagen frente a su capítulo. Si una falta, la omite.

Los rostros de Caín y Lilith deben ser los mismos en todas: genera primero la 01 y la 06 y úsalas como referencia de estilo y de personaje en Firefly.

## Estilo común

> dark literary book illustration, ink and charcoal engraving style, black and bone palette with blood-red accents, dramatic chiaroscuro, grain texture, no text, no letters

## Personajes

- **Caín:** gaunt man, long black hair, short black beard, pale face, deep-set eyes, ragged dark wool robe, tattered black cloak. Tras su Despertar: a faint glowing red mark on his forehead.
- **Abel:** gentle young shepherd, curly light-brown hair, pale undyed robe, wooden staff.
- **Lilith:** tall dark-haired woman, long black modest gown, glowing crimson eyes.
- **Baba Yagá:** ancient hunched woman, wild grey hair like a nest of twigs, bone-white hands.

## Lista

| Archivo | Capítulo | Indicación |
|---|---|---|
| 00 | Portada interior | A vast sleeping figure deep beneath the earth, a glowing red mark on his forehead, thin red threads descending to him from a modern city far above |
| 01 | El valle al este del jardín | A small family of the first humans around a fire in a barren valley at dusk, the father staring west toward a faint distant light |
| 02 | La primera semilla | Cain sowing dark seeds in cracked red earth at dawn with a fire-hardened digging stick, wild wheat around him |
| 03 | El humo que no subía | Two stone altars side by side: smoke rising straight to heaven from one, smoke crawling along the ground from the other, two brothers watching |
| 04 | La tarde roja | Two brothers in silhouette before a stone altar under a blood-red sky, one holding a flint sickle, the moment before, no violence shown |
| 05 | El destierro | Cain walking alone into an endless dark wasteland, his shadow long behind him, the last light fading |
| 06 | La mujer de la roca negra | Lilith reaching her hand toward Cain, who kneels weeping in the desert night, her crimson eyes the only light |
| 07 | La casa en la oscuridad | A dwelling carved into black rock in a dark desert, warm glow inside, woven cloths at the door, a clay bowl of dark liquid on a table |
| 08 | El fuego y el sol | The archangel Michael as a towering figure of living flame with a burning sword facing Cain in the night desert, a golden dawn breaking behind |
| 09 | El segador y el camino de estrellas | The angel of death with vast black wings wrapped around Cain under the stars, and far above a path of stars leading to a hidden city |
| 10 | Las cadenas de Lilith | Cain breaking chains of shadow at dusk and walking away into a desert of long shadows, Lilith watching from a black rock doorway |
| 11 | Las luces del valle | Cain on a hill at night looking down at the lights of an early mud-brick village beside a river |
| 12 | El rey de barro | Cain enthroned atop a stepped mud-brick temple, a crowd bowing under the stars, torches |
| 13 | La flor oscura | A dark flower blooming beside a throne, a young man kneeling before a crowned Cain, black wings spread over the city behind |
| 14 | Zillah | Zillah, a woman with pale eyes and a long veil, turning her back on Cain, costly gifts at her feet in a torchlit hall |
| 15 | Baba Yagá | Baba Yaga singing to a huge full moon in a dark forest, her hut on chicken legs behind her, Cain approaching from the shadows |
| 16 | La estaca de álamo | Cain raising a sharpened aspen stake in a moonlit grove, Baba Yaga before him, tense moment, no gore |
| 17 | El Diluvio | A colossal flood swallowing a stepped mud-brick city under a black storm, a lone figure walking beneath the water |
| 18 | La guerra de los hijos | A night battle of ancient warriors with fire, bronze swords and wooden stakes before a ruined temple |
| 19 | La ciudad de columnas | A beautiful ancient city of white columns and gardens at night, worshippers bringing offerings to pale figures on a stair |
| 20 | Las trece casas | Thirteen hooded figures in a circle in a columned hall, each holding a different symbol: crown, bear claw, moon, mask, wheel, rose, shadow, clay, serpent, skull, open eye, knife, book |
| 21 | Las maldiciones del durmiente | A gigantic shadow hand reaching from under the earth toward a hooded figure who covers his face |
| 22 | La rosa de Dmitri | A single blood-red rose blooming among the ruins of a great city of columns, a young man standing over a fallen elder |
| 23 | La Smuta | Waves of Bronze Age soldiers with torches crossing a dark plain toward burning cities, red eyes watching from ruins |
| 24 | Los que sueñan | An ancient figure asleep in a stone crypt, thin red threads rising from his body through the earth to a crowned king above |
| 25 | Las manos del Imperio | A Roman senate chamber at night, red threads descending from the darkness onto each senator's shoulders |
| 26 | Hacia el norte | A line of cloaked figures crossing a snowy birch forest at night toward a wooden Slavic fortress |
| 27 | Kítezh | A city of white churches with golden domes sinking into a misty lake at night while Mongol riders arrive on the shore |
| 28 | La peste | A deserted medieval town in fog during the plague, a lone cloaked figure walking past a cart |
| 29 | Los años de la hoguera | A medieval crowd with torches around a great bonfire before a cathedral, seen from far away, no victims visible |
| 30 | El Pacto del Silencio | Masked nobles signing a treaty by candlelight in a vaulted hall, faint red threads above their shoulders |
| 31 | Mares de plata | A sailing ship on a dark sea at night, a coffin full of earth in its lantern-lit hold, a silver mountain on the far shore |
| 32 | La ciudad de los zares | Saint Petersburg in the white nights, a palace ballroom seen from a frozen canal, a pale figure watching from the ice |
| 33 | El siglo sin noche | A ruined city after a great war, smoke in the sky, an impossible second sunrise on the horizon, a lone pale figure in the rubble |
| 34 | Tres noches | A woman drinking coffee alone at a train station at night while a pale woman watches her from the next table, phone screens glowing |
| 35 | La Tercera Ciudad | A cathedral-like data center under Arctic ice, endless rows of servers with tiny blue lights, a blood-red rose on the floor |
| 36 | La tierra se vuelve delgada | A cross-section of the earth beneath a modern city at night, all the red threads converging on a giant sleeping figure whose eyes are beginning to open |
