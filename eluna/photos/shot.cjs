const { chromium } = require('playwright');
(async () => {
const [file, outdir, ...ids] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
await p.goto('file://' + file, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
for (const id of ids) await (await p.$('#' + id)).screenshot({ path: `${outdir}/${id}.png` });
await b.close();
})();
