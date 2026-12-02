// node ops/poster_menu/render.js <dir>  -> renders <dir>/poster.html to <dir>/poster.png (1600 x page height, max 4000)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const D = path.resolve(process.argv[2]); const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1600, height: 4000 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(D, 'poster.html'), { waitUntil: 'load' });
  await p.evaluate(async () => { const fams = new Set(); document.querySelectorAll('*').forEach(e => fams.add(getComputedStyle(e).fontFamily)); for (const f of fams) { for (const w of ['400', '600', '700', '800', '900']) { try { await document.fonts.load(`${w} 40px ${f}`, '하복당 오늘도 과일은 FRUIT & DESSERT 0123'); } catch (e) {} } } await document.fonts.ready; });
  await p.waitForTimeout(800);
  await p.screenshot({ path: path.join(D, 'poster.png'), clip: { x: 0, y: 0, width: 1600, height: 4000 } });
  await b.close();
})();
