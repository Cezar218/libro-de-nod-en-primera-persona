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

- Botones **Mimos**, **Jugar** y **Esconder**.
- `/lilith` la llama de vuelta si está escondida y la hace saludar en voz alta (`voz/saludo.wav`).

La voz suena en macOS y en las apps que admiten el sonido de una sesión en la nube, en Linux o en Windows. En una terminal de Linux o Windows solo se lee el texto. La grabación es la voz «Lilith» del audiolibro, hecha con ElevenLabs; reproducirla no gasta créditos.

Las frases están al principio de `hooks/register.tsx`.
