# Lilith, mascota para Claude Code

Una Lilith tierna que vive encima del cuadro de texto. Habla sola, acompaña mientras Claude trabaja, consuela cuando algo falla, recibe mimos y juega a esconder una granada. Sus frases están escritas de antemano: no usa otra IA ni gasta tokens, y no envía nada fuera de la sesión.

## Instalar

Desde Claude Code en una terminal, cuando esta carpeta esté en la rama principal:

```
/plugin install lilith --marketplace Cezar218/libro-de-nod-en-primera-persona
```

O desde una copia local del repositorio:

```bash
claude --plugin-dir ./mascota/lilith
```

## Usar

- Botones **Mimos**, **Jugar**, **Silenciar** (o **Con voz**) y **Esconder**.
- `/lilith` la llama de vuelta si está escondida y la hace saludar en voz alta.

Todas sus frases están grabadas en `voz/`. Contesta en voz alta a los botones, a `/lilith` y a palabras como «hola» o «gracias», y también avisa cuando Claude termina o algo falla. Cuando habla sola se la oye como mucho cada dos minutos; el resto solo se lee. Escondida o silenciada no suena.

La voz suena en macOS y en las apps que admiten el sonido de una sesión en la nube, en Linux o en Windows. En una terminal de Linux o Windows solo se lee el texto. Las grabaciones son de la voz «Lilith» del audiolibro, hechas con ElevenLabs; reproducirlas no gasta créditos.

Las frases están al principio de `hooks/register.tsx`. Cada grabación se llama como su lista y su posición (`mimos-03.wav`): si cambias o mueves una frase, hay que volver a grabar su archivo.
