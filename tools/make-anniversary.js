// Draws the pictures of the boot screen "Anniversary": the three logos and the words at the end. Needs Playwright and the font Inter.
//   node tools/make-anniversary.js OUTDIR && python3 tools/blur-anniversary.py OUTDIR
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const OUT = process.argv[2] + '/', OLD = path.join(__dirname, '../files/usr/share/meridian/boot-screens/');
const m = '<svg viewBox="0 0 48 48" width=480 height=480><path d="M8.4 41.2Q1.7 24 8.4 6.8L24 27.3 39.6 6.8Q46.3 24 39.6 41.2" fill="none" stroke="#fff" stroke-width="6.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="24" cy="40.2" r="4" fill="#89afee"/></svg>';
const c = '<svg viewBox="0 0 48 48" width=480 height=480><path d="M22 7.1A17 17 0 0 0 22 40.9z" fill="#7fb0f3"/><path d="M26 7.1A17 17 0 0 1 26 40.9z" fill="#fff"/><path d="M24 3v42" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/></svg>';
const w = fs.readFileSync(OLD + 'v12/images/logo.svg', 'utf8').replace(/<svg /, '<svg style="position:absolute;left:10px;top:-70px;width:620px;height:620px" ');   // the wave of Meridian 1.2
const words = `<body style="margin:0;overflow:hidden;background:transparent"><svg style="display:block" width=1920 height=1080 viewBox="0 0 1920 1080" font-family="Inter" font-weight="800" fill="#fff"><g>
<g class=l><g transform="translate(-4 ${-44.4*2.72}) scale(2.72)"><path d="M8.4 41.2Q1.7 24 8.4 6.8L24 27.3 39.6 6.8Q46.3 24 39.6 41.2" fill="none" stroke="#fff" stroke-width="8.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="24" cy="40" r="4.6" fill="#89afee"/></g><text x="${47.6*2.72+2}" y="0" font-size="152" letter-spacing="-3" id="t">eridian OS</text><circle id="o" cy="-55" r="12.5" fill="#89afee"/></g>
<g class=l fill="#89afee"><text font-size="152" letter-spacing="-3">1 Month</text></g>
<g class=l fill="#89afee"><text font-size="152" letter-spacing="-3">Anniversary</text></g></g></svg></body>`;
(async () => {
  const b = await chromium.launch();
  for (const [n, h] of [['m', m], ['wave', w], ['circle', c]]) {   // 640 x 480 on a screen 1080 high
    const p = await b.newPage({ viewport: { width: 640, height: 480 }, deviceScaleFactor: 2 });
    await p.setContent('<body style="margin:0;display:grid;place-items:center;height:480px;overflow:hidden">' + h);
    await p.screenshot({ path: OUT + n + '.png', omitBackground: true });
  }
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  await p.setContent(words);
  await p.evaluate(async W => {
await document.fonts.ready;const t=document.getElementById('t'),e=t.getExtentOfChar(8);document.getElementById('o').setAttribute('cx',e.x+(e.width+3)/2-1.5);let y=165;for(const g of document.querySelectorAll('.l')){const x=g.getBBox(),m=!!g.querySelector('path'),k=(m?W-11.5:W)/(x.width-(m?8:14));y+=110.5*k;g.setAttribute('transform',`translate(${960-W/2+(m?11.5:0)-(x.x+(g.querySelector('path')?2:7))*k} ${y}) scale(${k})`);y+=52}
  }, 940);
  await p.screenshot({ path: OUT + 'words.png', omitBackground: true, clip: { x: 460, y: 130, width: 1000, height: 600 } });
  await b.close();
})();
