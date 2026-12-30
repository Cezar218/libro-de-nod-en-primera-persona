# Página de Lilith

Lilith con voz en una página web, para los sitios donde la mascota de Claude Code no suena, como la app del iPhone. Tiene mimos, el juego de la granada y sus 37 frases para escuchar.

- `index.html`: la página completa (dibujo, estilos y código).
- `voz/`: las grabaciones en MP3, con los mismos nombres que los WAV de `../lilith/voz/`.

Versión en línea, privada mientras su dueño no la comparta: https://claude.ai/artifact/UPFNf7T291RKNDzEPaaTvn

Para abrirla en el ordenador, desde la raíz del repositorio:

```bash
python3 -m http.server --directory mascota/pagina
```

y después http://localhost:8000 en el navegador.

Los cambios hechos aquí no llegan solos a la versión en línea: hay que volver a subirla. Si cambias una frase, vuelve a grabarla y actualiza también la mascota.
