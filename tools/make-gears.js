// Draws the pictures of the "gears" boot screen (files/usr/share/meridian/gears) with the functions of design/update-animations/animations.html
//     node tools/make-gears.js        needs Playwright, and python3 with Pillow
// Every gear repeats itself after three teeth, so 24 pictures of it are enough to turn it for ever. gears.script puts them on the screen.
const {chromium} = require('playwright'), fs = require('fs'), {execFileSync} = require('child_process');
const out = __dirname + '/../files/usr/share/meridian/gears/', STEPS = 8, LOOP = 24;
const KINDS = [[36, '#33435f'], [30, '#2c4a78'], [24, '#28566f'], [18, '#453f72'], [15, '#3d4a63'], [12, '#6b552c']];
// the gears: each new one grips into one that is there already and touches no other
let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, P = Math.PI, all = [{x: 960, y: 500, k: 1, a: 0, d: 1}];
for (const [kinds, tries] of [[[0, 0, 1, 1, 2], 5000], [[3, 3, 2], 9000], [[3, 4, 4], 14000], [[5], 20000]]) for (let i = 0; i < tries; i++) {
  const p = all[Math.floor(rnd() * all.length)], k = kinds[Math.floor(rnd() * kinds.length)], N = KINDS[k][0], M = KINDS[p.k][0], f = rnd() * 2 * P, R = 5 * (N + M), x = p.x + R * Math.cos(f), y = p.y + R * Math.sin(f);
  if (x < -150 || x > 2070 || y < -150 || y > 1230) continue;
  if (all.every(g => g === p || Math.hypot(g.x - x, g.y - y) > 5 * (KINDS[g.k][0] + N) + 19)) all.push({x, y, k, a: f + P + P / N - M / N * (p.a - f), d: -p.d});
}
const holes = N => N / 3;
const gear = (N, a, c) => { const r = 5 * N, ro = r + 8, ri = r - 10, m = Math.ceil(ro + 3); let d = '';
  for (let i = 0; i < N; i++) { const f = (k, R) => { const q = a + (i + k) * 2 * P / N; return (m + R * Math.cos(q)).toFixed(2) + ' ' + (m + R * Math.sin(q)).toFixed(2) }; d += (i ? 'L' : 'M') + f(-.29, ri) + 'L' + f(-.15, ro) + 'L' + f(.15, ro) + 'L' + f(.29, ri) }
  let h = ''; const n = holes(N), q = Math.min(r * .19, r * .55 * Math.sin(P / n) * .62);
  for (let i = 0; i < n; i++) h += `<circle cx="${m + r * .57 * Math.cos(a + i * 2 * P / n)}" cy="${m + r * .57 * Math.sin(a + i * 2 * P / n)}" r="${q}" fill="#0b0f16"/>`;
  return [2 * m, `<path d="${d}Z" fill="${c}" stroke="#0b0f16" stroke-width="3"/>${h}<circle cx="${m}" cy="${m}" r="${Math.max(8, r * .17)}" fill="#0b0f16"/>`] };
(async () => {
  fs.mkdirSync(out, {recursive: true}); for (const n of fs.readdirSync(out)) if (n.endsWith('.png')) fs.unlinkSync(out + n);
  for (const n of ['dot0.png', 'dot1.png', 'dot2.png']) fs.copyFileSync(__dirname + '/../files/usr/share/plymouth/themes/meridian/' + n, out + n);   // the three dots
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1920, height: 1080}});
  await p.goto('file://' + __dirname + '/../design/update-animations/animations.html');
  const shot = async (name, w, h, svg, x = 0, y = 0) => { await p.evaluate(([w, h, x, y, s]) => { document.body.style.background = 'transparent'; const e = document.getElementById('s'); e.setAttribute('width', w); e.setAttribute('height', h); e.setAttribute('viewBox', `${x} ${y} ${w} ${h}`); e.innerHTML = s }, [w, h, x, y, svg]);
    await p.screenshot({path: out + name + '.png', omitBackground: true, clip: {x: 0, y: 0, width: w, height: h}}) };
  for (let k = 0; k < KINDS.length; k++) for (let i = 0; i < LOOP; i++) { const [m, s] = gear(KINDS[k][0], i / STEPS * 2 * P / KINDS[k][0], KINDS[k][1]); await shot(`g${k}-${i}`, m, m, s) }
  const parts = await p.evaluate(() => ({hammer, brush: brush(), ALL}));
  const T = `translate(${960 - 24 * 12} ${545 - 24 * 12 - 85}) scale(12)`, line = 'fill="none" stroke-linecap="round" stroke-linejoin="round"';
  await shot('mark', 860, 1080, `<defs><radialGradient id="a"><stop offset="0" stop-color="#0b0f16" stop-opacity=".95"/><stop offset=".65" stop-color="#0b0f16" stop-opacity=".88"/><stop offset="1" stop-color="#0b0f16" stop-opacity="0"/></radialGradient></defs>
   <g transform="${T}"><path d="${parts.ALL}" stroke="#0b0f16" stroke-opacity=".85" stroke-width="9" ${line}/></g><circle cx="960" cy="667" r="150" fill="url(#a)"/><ellipse cx="960" cy="958" rx="400" ry="165" fill="url(#a)"/>
   <g transform="${T}"><path d="${parts.ALL}" stroke="#fff" stroke-width="6.4" ${line}/></g>`, 530, 0);
  for (let i = 0; i < 12; i++) { const t = i / 12, hit = t < .75 ? -9 * (1 - Math.cos(P * t / .75)) / 2 : -9 + 9 * ((t - .75) / .25) ** 2, bs = 5 * Math.sin(2 * P * t);
    await shot('tools' + i, 300, 300, `<g transform="translate(150 150)"><g transform="rotate(${-42 + hit}) translate(0 -96) scale(.8)">${parts.hammer}</g><g transform="rotate(${42 + bs}) translate(0 -106) scale(.85)">${parts.brush}</g></g>`) }
  const words = (t, z, w, c) => `<text x="4" y="${z}" font-family="Inter" font-size="${z}" font-weight="${w}" fill="${c}">${t}</text>`;
  const wide = t => p.evaluate(s => { const e = document.getElementById('s'); e.innerHTML = s; return Math.ceil(e.querySelector('text').getComputedTextLength()) + 8 }, t);
  for (const [n, t] of [['update0', 'Finishing the update'], ['update1', 'Getting your desktop ready'], ['install0', 'Starting Meridian OS for the first time'], ['install1', 'Getting your desktop ready']]) { const s = words(t, 25, 500, '#a9b6cc'); await shot(n, await wide(s), 34, s) }
  for (const c of '0123456789%') { const s = words(c, 46, 700, '#fff').replace('x="4"', 'x="0"'); await shot('n' + (c == '%' ? 'p' : c), await wide(s) - 8, 50, s) }
  await b.close();
  const D = []; for (const g of all) { const n = KINDS[g.k][0]; let f = Math.round(g.a / (2 * P / n) * STEPS) % LOOP; if (f < 0) f += LOOP; const m = Math.ceil(5 * n + 11); D.push(`gear(${g.k}, ${Math.round(g.x - 960 - m)}, ${Math.round(g.y - 540 - m)}, ${f}, ${g.d});`) }
  const t = out + 'gears.script', old = fs.readFileSync(t, 'utf8'); fs.writeFileSync(t, old.replace(/(\/\/ GEARS\n)[^]*?(\/\/ END)/, (_, a, z) => a + D.join(' ').replace(/(.{1,150}) /g, '$1\n') + '\n' + z));
  console.log(all.length, 'gears');
  execFileSync('python3', ['-c', `
import sys, glob
from PIL import Image
for f in glob.glob(sys.argv[1] + '*.png'):
    if f.endswith('/mark.png'): continue   # its soft edges need all colours
    a = Image.open(f).convert('RGBA'); a.quantize(96 if '/g' in f.replace('/gears/', '/') else 200, method=Image.Quantize.FASTOCTREE).save(f, optimize=True)`, out]);
})();
