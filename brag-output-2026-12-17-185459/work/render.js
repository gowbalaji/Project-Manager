// usage: node render.js stills t1 t2 ...   |   node render.js frames
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const mode = process.argv[2];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.fonts].map(f => f.load())); });
  await page.evaluate(async () => { await Promise.all([...document.images].map(i => i.decode())); });
  const shot = async (t, file) => {
    await page.evaluate(t => window.render(t), t);
    await page.evaluate(() => new Promise(r => requestAnimationFrame(() => r())));
    await page.screenshot({ path: file, type: 'png' });
  };
  if (mode === 'stills') {
    fs.mkdirSync(path.join(__dirname, 'stills'), { recursive: true });
    for (const t of process.argv.slice(3).map(Number))
      await shot(t, path.join(__dirname, 'stills', `t${t.toFixed(2)}.png`));
  } else {
    const dir = path.join(__dirname, 'frames'); fs.mkdirSync(dir, { recursive: true });
    for (let f = 0; f < 600; f++) await shot(f / 30, path.join(dir, `f${String(f).padStart(4, '0')}.png`));
  }
  await browser.close();
})();
