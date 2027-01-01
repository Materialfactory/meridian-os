// Draws the end of the boot screen of 3.1: the large M with its dot, a thin glowing line around it, and the name below.
//   python3 tools/make-peaks.py shape-m TMP && node tools/make-m.js TMP OUTDIR && python3 tools/make-peaks.py light-m TMP OUTDIR && python3 tools/blur-anniversary.py OUTDIR peaks down
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [T, OUT] = process.argv.slice(2).map(a => a + '/');
const j = JSON.parse(fs.readFileSync(T + 'shape.json')), line = a => 'M' + a.map(p => p.map(v => v.toFixed(3)).join(' ')).join('L') + 'Z';
const { K, MX, MY } = j, at = `transform="translate(${MX} ${MY}) scale(${K})"`;   // on a screen of 1920 x 1080, as in make-peaks.js
const words = fs.readFileSync(path.join(__dirname, '../files/usr/share/meridian/anniversary/words.png')).toString('base64');
(async () => {
  const b = await chromium.launch();
  const shot = async (n, html, clip, s) => {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: s });
    await p.setContent('<body style="margin:0;overflow:hidden;background:transparent">' + html); await p.waitForTimeout(200);
    await p.screenshot({ path: OUT + n, omitBackground: true, clip }); await p.close();
  };
  const out = (w, c) => `<g ${at} fill="none" stroke="${c}" stroke-width="${w / K}" stroke-linejoin="round"><path d="${line(j.m)}"/><path d="${line(j.d)}"/></g>`;
  const f = (i, s) => `<filter id=${i} filterUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><feGaussianBlur stdDeviation="${s}"/></filter>`;
  await shot('rim-m.png', `<svg width=1920 height=1080><defs>${f('a', 14)}${f('c', 5)}</defs><g filter="url(#a)">${out(11, '#3b82f6')}</g><g filter="url(#c)">${out(6, '#5aa8ff')}</g>${out(2.6, '#cfe6ff')}</svg>`, { x: 600, y: 44, width: 720, height: 640 }, 1.5);
  await shot('summit-m.png', `<svg width=1920 height=1080><g ${at}>${require('../gen/logo').mark(true)}</g></svg><img src="data:image/png;base64,${words}" style="position:absolute;width:820px;left:550px;top:${712 - .82 * 300}px">`, { x: 540, y: 10, width: 840, height: 930 }, 2);
  await b.close();
})();
