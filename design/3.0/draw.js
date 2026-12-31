const {chromium}=require('playwright'),fs=require('fs');const j=JSON.parse(fs.readFileSync('b30/shape.json')),pa=a=>'M'+a.map(p=>p.map(v=>v.toFixed(3)).join(' ')).join('L')+'Z';
// the mountains: 22..178 wide, 43..156 high
const peaks='<path d="M22 156L74 58a7 7 0 0 1 12 0L138 156Z" fill="#3b6ef6"/><path d="M80 156L124 80a7 7 0 0 1 12 0L178 156Z" fill="#7fb0f7"/><circle cx="118" cy="50" r="15" fill="#fff"/>';
const K=12.4,MX=960-24*K,MY=126-3.6*K, P=3.62,PX=960-100*P,PY=MY+33.4*K-156*P;
const words=fs.readFileSync('/home/user/meridian-3.0/files/usr/share/meridian/anniversary/words.png').toString('base64');
(async()=>{const b=await chromium.launch();const shot=async(n,w,h,s,html)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:s});await p.setContent('<body style="margin:0;overflow:hidden;background:transparent">'+html);await p.waitForTimeout(150);await p.screenshot({path:n,omitBackground:true});await p.close()};
await shot('b30/ic-peaks.png',640,640,1,`<svg width=640 height=640><g transform="translate(320 320) scale(2.95) translate(-100 -96)">${peaks}</g></svg>`);
const out=(w,c,f)=>`<g transform="translate(${MX} ${MY}) scale(${K})" fill="none" stroke="${c}" stroke-width="${w/K}" stroke-linejoin="round" ${f||''}><path d="${pa(j.m)}"/><path d="${pa(j.d)}"/></g>`;
await shot('b30/outline.png',1920,1080,1,`<svg width=1920 height=1080><defs><filter id=a filterUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><feGaussianBlur stdDeviation="14"/></filter><filter id=c filterUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><feGaussianBlur stdDeviation="5"/></filter></defs><g filter="url(#a)">${out(11,'#3b82f6')}</g><g filter="url(#c)">${out(6,'#5aa8ff')}</g>${out(2.6,'#cfe6ff')}</svg>`);
await shot('b30/top.png',1920,1080,1,`<svg width=1920 height=1080><g transform="translate(${PX} ${PY}) scale(${P})">${peaks}</g></svg><img src="data:image/png;base64,${words}" style="position:absolute;width:820px;left:550px;top:${712-0.82*300}px">`);
fs.writeFileSync('b30/place.json',JSON.stringify({K,MX,MY}));await b.close()})()
