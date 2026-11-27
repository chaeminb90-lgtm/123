// node ops/cardnews/render_variant.js <dir>  -> renders <dir>/card1..3.html to card1..3.png (1080x1350)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const D = path.resolve(process.argv[2]); const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  for (const n of ['card1', 'card2', 'card3']) {
    const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
    await p.goto('file://' + path.join(D, n + '.html'), { waitUntil: 'load' });
    await p.evaluate(async () => { const fams = new Set(); document.querySelectorAll('*').forEach(e => fams.add(getComputedStyle(e).fontFamily)); for (const f of fams) { for (const w of ['400', '700', '900']) { try { await document.fonts.load(`${w} 40px ${f}`, '하복당 가나다 0123 RECRUIT'); } catch (e) {} } } await document.fonts.ready; });
    await p.waitForTimeout(600);
    await p.screenshot({ path: path.join(D, n + '.png') });
    await p.close();
  }
  await b.close();
})();
