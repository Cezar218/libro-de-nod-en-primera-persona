// Captura páginas HTML como JPG a un tamaño exacto con Chromium (Playwright).
// Uso: node herramientas/capturar.js trabajos.json
// trabajos.json: [{"html": "/ruta/a.html", "out": "/ruta/a.jpg", "w": 1080, "h": 1350}, ...]
const fs = require('fs');
const { chromium } = require('playwright');

(async () => {
  const trabajos = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  for (const t of trabajos) {
    const page = await browser.newPage({ viewport: { width: t.w, height: t.h }, deviceScaleFactor: 1 });
    await page.goto('file://' + t.html);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(150);
    await page.screenshot({ path: t.out, type: 'jpeg', quality: 92 });
    await page.close();
    process.stdout.write('.');
  }
  await browser.close();
  console.log(' ' + trabajos.length + ' imágenes');
})();
