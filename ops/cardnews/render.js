const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const H = __dirname; const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  for (const n of ['card1', 'card2', 'card3']) {
    const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
    await p.goto('file://' + path.join(H, n + '.html'), { waitUntil: 'load' });
    await p.evaluate(async () => { for (const f of ['40px "Black Han Sans"', '700 40px PT']) { try { await document.fonts.load(f, '하복당 가나다 0123'); } catch (e) {} } await document.fonts.ready; });
    await p.waitForTimeout(500);
    await p.screenshot({ path: path.join(H, n + '.png') });
    await p.close();
  }
  await b.close();
})();
