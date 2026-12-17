# Ilustraciones de *La sangre de Set*

31 ilustraciones a página completa: una portada interior y una por capítulo. Siguen el mismo sistema que *El primer hijo de la noche*, para que los dos libros parezcan de la misma colección.

## Cómo generarlas

1. En Adobe Firefly (texto a imagen), elige formato **vertical 2:3**, a 1800 × 2700 píxeles si se puede (300 ppp en 6 × 9 pulgadas). El mínimo aceptable es 1600 × 2400.
2. Pega la indicación de la tabla y, al final, el **estilo común**. Si en la escena sale un personaje, añade también su descripción de la lista de personajes.
3. Guarda cada imagen en `la-sangre-de-set/ilustraciones/` con el número de la tabla: `00.jpg`, `01.jpg`… `30.jpg`. Sirven `.jpg` o `.png`.
4. Ejecuta `./construir.sh` dentro de `la-sangre-de-set/`. El script coloca cada imagen en una página propia antes de su capítulo y salta las que falten, así que se pueden ir añadiendo poco a poco.

**Orden recomendado:** genera primero la **03** (Yesenia) y la **01** (Vlad). En las demás, usa esas dos como *referencia de estilo* y de *composición* en Firefly para que las caras y el tono se mantengan.

**Regla del libro:** nada de sangre explícita ni de víctimas a la vista. La violencia se sugiere con siluetas, distancia y sombras, igual que en el texto.

## Láminas vectoriales (ya incluidas)

`ilustraciones/` ya contiene las 31 láminas dibujadas por código, en el mismo estilo que las de *El primer hijo de la noche*: grabado de siluetas en tinta negra y hueso, con acentos de cobre y verde de óxido en lugar del rojo, a 1800 × 2700 píxeles y 300 ppp. Se generan con:

```bash
herramientas/laminas_sangre.sh          # las 31
herramientas/laminas_sangre.sh 03 30    # solo algunas
```

Cada escena es una función `sNN` en `herramientas/ilustrar_sangre.py`, que reutiliza las piezas de `herramientas/ilustrar.py`. Para usar una imagen de IA en lugar de una lámina, basta con sobrescribir `ilustraciones/NN.jpg` y no volver a dibujar ese número.

## Generarlas todas de una vez con IA

El script `herramientas/generar_ilustraciones.py` lee esta tabla, monta cada indicación completa (escena, personajes que salen y estilo común) y las genera y descarga en `ilustraciones/` sin pasar por la web:

```bash
cd la-sangre-de-set
python3 ../herramientas/generar_ilustraciones.py --ver                    # ver las 31 indicaciones completas
export GEMINI_API_KEY=...                                                  # o las dos claves de Firefly
python3 ../herramientas/generar_ilustraciones.py --motor google           # todas las que falten
python3 ../herramientas/generar_ilustraciones.py --motor google --solo 03 --variantes 4
./construir.sh
```

Si prefieres copiarlas y pegarlas en la web de Firefly, las 31 indicaciones ya montadas están en [`indicaciones-completas.txt`](indicaciones-completas.txt).

## Estilo común

> dark literary book illustration, ink and charcoal engraving style, black and bone palette with burnished copper and verdigris green accents, faint glow of copper light, dramatic chiaroscuro, grain texture, no text, no letters

## Personajes

- **Vlad:** a lean man in his mid-forties who looks older, long dark hair streaked with grey, long drooping dark moustache, gaunt face, very pale green eyes, scar on the side of his neck. Siglos XV-XVII: dark fur-trimmed kaftan and fur hat. Siglos XVIII-XX: plain dark coat, no hat.
- **Yesenia:** a slender woman who looks about thirty, pale ice-blue eyes, dark hair in a single braid under a simple linen cap, ink-stained fingers, plain grey-blue dress, calm and severe expression.
- **Matvéi:** a huge bearded man with a rust-red beard, fox-fur hat, sheepskin coat, a small copper bell without clapper hanging from a leather cord.
- **Marfa:** an extremely old woman with a face wrinkled like a winter apple, fine white hair loose on her shoulders, deep-sunk eyes, brown wool shawl.
- **Ania:** a small, very pale woman with almost white hair and large grey eyes (de niña tiene nueve años; luego crece).
- **Teodoro, el hombre sin hilo:** an old monk-like man with a white beard and very light blue eyes, plain dark cassock, utterly calm face.

## Lista

| Archivo | Capítulo | Indicación |
|---|---|---|
| 00 | Portada interior | A great copper dome half buried under the snow of a Siberian forest at night, faint green light leaking from the cracks between its plates, a lone man in a dark coat standing before it, seen from far away |
| — | Prólogo (sin lámina) | — |
| 01 | El bosque de estacas | A dying man lying in the snow at the edge of a beech forest at dusk, seen from above, two kneeling figures beside him, one a huge red-bearded man in a fox-fur hat; in the far distance, on a snowy field, small dark silhouettes of horsemen; no blood visible |
| 02 | El aire de cobre | A round whitewashed room with no windows under a small dome, a sphere of cold bluish light hanging from the ceiling, a gaunt man waking in a low wooden bed under bear furs, a red-bearded man sitting beside him rubbing the rim of a small copper bell |
| 03 | La mujer que dibuja | Interior of a huge round library under a dark brown copper dome, shelves to the ceiling filled with thousands of scrolls tied with coloured ribbons, a long cedar table covered with maps held by lead weights, a woman with ink-stained fingers looking up from a map |
| 04 | Por qué a él | A semicircular council hall under a vast green copper dome, tiers of seated people in shadow, an ancient white-haired woman in a brown shawl in the centre, a man standing alone before her |
| 05 | Kítezh bajo el agua | A still forest lake at dawn in mist, the faint reflection of white churches with golden domes in the water where there are none on the shore, a man and a woman standing on the bank listening |
| 06 | Kazán, 1552 | The siege of a Tatar fortress city with white walls and minarets, smoke rising from a breach in the wall, a Russian army with banners and icons, a tall pale figure standing behind a crowned young tsar, seen from a distant hill |
| 07 | Yermak, 1582 | Cossack boats on a wide grey Siberian river under a heavy sky, a bearded ataman standing at the prow, a wooden town on a cliff ahead half covered by a slide of dark mud |
| 08 | El precio de la piel | A Russian wooden fort (ostrog) of sharpened logs on a frozen riverbank, piles of sable furs on a sledge, a man in a fur hat and a trader's sledge watching from the treeline |
| 09 | La Smuta de los hombres | A frozen Russian village in famine under a pale sun, empty fields covered in early frost, a column of ragged people walking toward a distant burning town, no bodies shown |
| 10 | El general sin ejército | A man in a dark kaftan standing alone in the centre of a copper-domed council hall, every seat around him turned away from him |
| 11 | La primera estaca | A small Siberian town of copper domes among larch forests and lagoons in the far north in deep winter, a lone man standing at the edge of the frozen river facing a line of Cossacks with arquebuses in the twilight, tense standoff, no violence shown |
| 12 | Nérchinsk, 1689 | Two embassies meeting in a riverside camp of tents on the Siberian–Chinese frontier, Russian envoys and Qing officials with Jesuit translators at a table, a map spread between them, a man and a woman watching from a hill |
| 13 | Pedro el Grande | A towering young tsar in a green coat with enormous calloused hands, standing among cannons cast from church bells, a man in a dark kaftan watching from the shadows of a foundry |
| 14 | La ciudad sobre el pantano | A new city of wooden piles and half-built stone palaces rising from a misty swamp at the mouth of a great river, an old green copper dome barely visible beneath the water |
| 15 | La Gran Expedición del Norte | A convoy of scientists and soldiers with instruments and sledges crossing endless Siberian taiga under the northern lights; in the foreground, an old white-bearded monk standing calm by a monastery wall under the moon |
| 16 | Yesenia en la Academia | A candlelit engraving workshop in an eighteenth-century academy, a woman in a linen cap bent over a copper printing plate, a tower with an armillary sphere seen through the window over a frozen river |
| 17 | La traición | An empty study at night, a window wide open to the November cold, a little snow on the sill, a half-finished map on the desk with the ink still wet and a linen cap left on the chair |
| 18 | La Britannica, 1771 | A grey Edinburgh printing house at night, a huge folio open on a press showing a map of Asia, a gaunt man in a dark coat looking at it, rain on the window |
| 19 | Pugachov, 1773-1775 | A Cossack rebel army with torches crossing the snowy steppe of the southern Urals, a pretender in a tsar's cloak at its head, in the distance a small copper-domed town quietly being covered by snow and mud |
| 20 | Moscú arde, 1812 | Moscow burning at night seen from a narrow lane of bell-founders' workshops, great bronze bells lying in their clay moulds, an old white-bearded founder and a gaunt man in the doorway lit by the fire |
| 21 | Las ventanas enterradas | Old Russian stone merchant houses with their lower windows sunk below the pavement, and beneath the street, in cross-section, the buried rooms and the streets of an older city |
| 22 | Los huérfanos | The great yellow foundling house of Moscow by the river at night, its wooden turning cradle at the gate; inside, a small, bent, white-haired old woman singing with closed eyes among rows of cribs |
| 23 | La coronación, 1896 | A vast field outside Moscow at dawn filled with a crowd, gift tents and a row of tables, an enormous crowd pressing forward, seen from a distance; far above, a young tsar and tsarina in coronation robes in a gilded hall |
| 24 | La Exposición de Nizhni Nóvgorod | A nineteenth-century world's fair with a tall steel lattice tower, and among the wooden pavilions a small, strange pavilion of copper plates glowing softly at dusk, crowds passing by without noticing |
| 25 | El Transiberiano | A steam train crossing a Siberian bridge in winter, and at a small wooden station a platform that should not exist, where a calm old man with a white beard steps down from the train |
| 26 | La última torre | A tall slender copper tower in the middle of the dark taiga, humming toward the sky, a small village of log houses at its foot under the northern lights |
| 27 | Tunguska | A blinding light over the Siberian taiga at dawn, millions of trees flattened in a radial pattern, a column of reindeer sledges and people walking away in the foreground, their backs turned |
| 28 | Rasputin | A smoky aristocratic salon in Saint Petersburg, a long-haired bearded peasant in a red silk shirt and dirty boots sitting on a low chair, ladies in veils and old generals around him, a gaunt man watching from the doorway |
| 29 | El hombre sin hilo | Petrograd at night in October 1917, a lit tram passing along the Nevsky Prospect, a white-bearded old man with light blue eyes sitting on a stone bench beside a gaunt man in a dark coat |
| 30 | Ekaterimburgo | A stone spiral staircase descending into a cave beneath a city, an old green copper dome the size of a village church at the bottom, faintly glowing; a man sitting on the last step with an old map unrolled on his knees, a dotted line on it crossing an ocean |

## Ilustraciones que piden más cuidado

- **01** y **11**: son las escenas más violentas del libro. Si Firefly añade sangre o cuerpos, quita de la indicación las palabras *dying*, *Cossacks* o *arquebuses* y prueba de nuevo.
- **23** (Jodynka): mejor que se vea la multitud de lejos y que no se vean víctimas.
- **06**, **13**, **23** y **28** muestran a personajes históricos (Iván IV, Pedro I, Nicolás II, Rasputin). No hace falta que se parezcan a los retratos: basta con el vestuario y la escena.
