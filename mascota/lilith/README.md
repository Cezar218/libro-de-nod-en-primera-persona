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
- `/lilith` la llama de vuelta si está escondida.

Las frases están al principio de `hooks/register.tsx`.
