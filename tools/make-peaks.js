// Draws the pictures of the boot screen of 3.0: the mountains that slide through, and the large ones at the end with the glowing outline of the M behind them.
//   python3 tools/make-peaks.py shape TMP && node tools/make-peaks.js TMP OUTDIR && python3 tools/make-peaks.py light TMP OUTDIR && python3 tools/blur-anniversary.py OUTDIR peaks
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [T, OUT] = process.argv.slice(2).map(a => a + '/');
const j = JSON.parse(fs.readFileSync(T + 'shape.json')), line = a => 'M' + a.map(p => p.map(v => v.toFixed(3)).join(' ')).join('L') + 'Z';
const peaks = fs.readFileSync(path.join(__dirname, '../design/3.0/logo-mountains.svg'), 'utf8').match(/<(path|circle)[^>]*\/>/g).join('');   // 22..178 wide, 35..156 high
const { K, MX, MY } = j, P = 3.62, PX = 960 - 100 * P, PY = MY + 33.4 * K - 156 * P;   // on a screen of 1920 x 1080
const words = fs.readFileSync(path.join(__dirname, '../files/usr/share/meridian/anniversary/words.png')).toString('base64');
(async () => {
  const b = await chromium.launch();
  const shot = async (n, w, h, html, clip, s = 2) => {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: s });
    await p.setContent('<body style="margin:0;overflow:hidden;background:transparent">' + html); await p.waitForTimeout(200);
    await p.screenshot({ path: (n === 'hills.png' ? T : OUT) + n, omitBackground: true, clip }); await p.close();
  };
  await shot('peaks.png', 640, 480, `<svg width=640 height=480><g transform="translate(320 240) scale(2.95) translate(-100 -96)">${peaks}</g></svg>`);
  const out = (w, c) => `<g transform="translate(${MX} ${MY}) scale(${K})" fill="none" stroke="${c}" stroke-width="${w / K}" stroke-linejoin="round"><path d="${line(j.m)}"/><path d="${line(j.d)}"/></g>`;
  const f = (i, s) => `<filter id=${i} filterUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><feGaussianBlur stdDeviation="${s}"/></filter>`;
  // cut out of the glow, so that it never shines through the mountains, also while they fade in
  const hills = `<g transform="translate(${PX} ${PY}) scale(${P})">${peaks.replace(/fill="[^"]*"/g, 'fill="#000"')}</g>`;
  await shot('hills.png', 1920, 1080, `<svg width=1920 height=1080>${hills}</svg>`, { x: 640, y: 78, width: 640, height: 600 }, 1);
  await shot('rim.png', 1920, 1080, `<svg width=1920 height=1080><defs>${f('a', 14)}${f('c', 5)}<mask id=m maskUnits="userSpaceOnUse" x=0 y=0 width=1920 height=1080><rect width=1920 height=1080 fill="#fff"/>${hills}</mask></defs><g mask="url(#m)"><g filter="url(#a)">${out(11, '#3b82f6')}</g><g filter="url(#c)">${out(6, '#5aa8ff')}</g>${out(2.6, '#cfe6ff')}</g></svg>`, { x: 600, y: 44, width: 720, height: 640 }, 1.5);
  await shot('summit.png', 1920, 1080, `<svg width=1920 height=1080><g transform="translate(${PX} ${PY}) scale(${P})">${peaks}</g></svg><img src="data:image/png;base64,${words}" style="position:absolute;width:820px;left:550px;top:${712 - .82 * 300}px">`, { x: 540, y: 10, width: 840, height: 930 });
  await b.close();
})();
