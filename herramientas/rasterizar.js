// Convierte cada SVG de una carpeta en PNG de 1800 x 2700 con Chromium (Playwright).
// Uso: node herramientas/rasterizar.js CARPETA_SVG CARPETA_PNG
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const [src, dst] = process.argv.slice(2);
  fs.mkdirSync(dst, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 1800 }, deviceScaleFactor: 1.5 });
  for (const f of fs.readdirSync(src).filter((n) => n.endsWith('.svg')).sort()) {
    const svg = fs.readFileSync(path.join(src, f), 'utf8');
    await page.setContent(`<html><body style="margin:0;background:#0c0a09">${svg}</body></html>`);
    await page.screenshot({ path: path.join(dst, f.replace('.svg', '.png')), clip: { x: 0, y: 0, width: 1200, height: 1800 } });
    process.stdout.write(f + ' ');
  }
  await browser.close();
  console.log();
})();
