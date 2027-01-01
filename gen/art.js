// Draws the logo, folders and wallpapers into files/   (node gen/art.js, or node gen/art.js logo for the logo alone)
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const F=path.join(__dirname,'..','files');
const w=(p,d)=>{fs.mkdirSync(path.dirname(path.join(F,p)),{recursive:true});fs.writeFileSync(path.join(F,p),d)};
const svg=(b,s=48)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${s}" height="${s}" viewBox="0 0 48 48">${b}</svg>`;
const {mark,COLORS}=require('./logo');
// the app icons: gen/icons.js
const apps={'meridian-logo':svg(mark()),'meridian-start':svg(mark())};
for(const k in apps)for(const n of k.split(','))w(`usr/share/icons/Meridian/apps/scalable/${n}.svg`,apps[k]);
const G={'':'','-documents':'<path d="M19 25h10M19 29.500h10" stroke="#fff" stroke-width="2.200" stroke-linecap="round"/>','-download':'<path d="M24 22.500v8M20.500 27.500l3.500 3.500 3.500-3.500" stroke="#fff" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round" fill="none"/>','-pictures':'<path d="M18 32l5-6 3 3.500 2-2 3.500 4.500z" fill="#fff"/><circle cx="29" cy="24" r="1.800" fill="#fff"/>','-music':'<path d="M22 31v-8l6-1.500V29" stroke="#fff" stroke-width="2" fill="none"/><circle cx="20.500" cy="31" r="2" fill="#fff"/><circle cx="26.500" cy="29.500" r="2" fill="#fff"/>','-videos':'<path d="M21 22.500v9l7.500-4.500z" fill="#fff"/>'};
const folder=g=>svg(`<path d="M5 13a3.500 3.500 0 0 1 3.500-3.500h10L23 14h16.500A3.500 3.500 0 0 1 43 17.500V24H5z" fill="#1f5cb8"/><path d="M5 18.500h38V36a3.500 3.500 0 0 1-3.500 3.500h-31A3.500 3.500 0 0 1 5 36z" fill="#4a90ea"/><path d="M5 18.500h38v1H5z" fill="#8bbaf5"/>${g}`);
const names={'':['folder','inode-directory','folder-open','user-home','user-desktop','folder-publicshare','folder-templates'],'-documents':['folder-documents'],'-download':['folder-download','folder-downloads'],'-pictures':['folder-pictures','folder-images'],'-music':['folder-music'],'-videos':['folder-videos','folder-video']};
for(const k in names)for(const n of names[k])w(`usr/share/icons/Meridian/places/scalable/${n}.svg`,folder(G[k]));
w('usr/share/icons/MeridianDark/apps/scalable/meridian-logo.svg',svg(mark(true)));w('usr/share/icons/MeridianDark/apps/scalable/meridian-start.svg',svg(mark(true)));
w('usr/share/plymouth/themes/meridian/logo.svg',svg(mark(true)));
// wallpapers: name -> [light, dark]
const R=(s)=>()=>{s=(s*16807)%2147483647;return s/2147483647};
const lg=(id,a,b,x2=0,y2=1)=>`<linearGradient id="${id}" x1="0" y1="0" x2="${x2}" y2="${y2}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
const ridge=d=>{const r=R(d?77:77),c=d?['#1c2c40','#17263a','#122032','#0d1928','#09121e','#060c15']:['#b9cadb','#94adc6','#6f8eae','#4f7093','#365474','#213a55'];let o='';
 c.forEach((f,i)=>{let y=430+i*88,p=`M-20 1020V${y}`,a=y;for(let x=0;x<=1640;x+=26+r()*46){a+= (r()-.5)*(66-i*4)+(y-a)*.16-Math.sin(x/330+i*1.7)*5;p+=`L${x.toFixed(0)} ${a.toFixed(0)}`}o+=`<path d="${p}V1020z" fill="${f}"/><rect y="${y+50}" width="1600" height="150" fill="url(#m)" opacity="${.42-i*.05}"/>`});
 return `<defs>${lg('s',d?'#0a111c':'#e9f0f7',d?'#33506f':'#c4d6e8')}<linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${d?'#33506f':'#eaf2f9'}" stop-opacity="0"/><stop offset="1" stop-color="${d?'#33506f':'#eaf2f9'}" stop-opacity=".8"/></linearGradient></defs><rect width="1600" height="1000" fill="url(#s)"/>${o}`};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2560,height:1600}});
 // logo pictures, the name and the three dots of the boot screen
 const shot=async(f,W,H,body)=>{await p.setViewportSize({width:W,height:H});await p.setContent(`<style>@font-face{font-family:Inter;src:local('Inter')}body{margin:0;overflow:hidden;background:transparent}</style>${body}`);await p.evaluate(()=>document.fonts.ready);w(f,await p.screenshot({omitBackground:true}))};
 const B='usr/share/plymouth/themes/meridian/',full=(n,dark=true)=>svg(mark(dark)).replace(/width="48" height="48"/,`width="${n}" height="${n}" style="display:block"`);
 await shot(B+'logo.png',640,640,full(640));await shot(B+'logo-blue.png',640,640,full(640,false));await shot('etc/calamares/branding/meridian/logo.png',160,160,full(160));
 await shot(B+'name.png',560,110,'<div style="font:600 84px/110px Inter;letter-spacing:-1.5px;color:#fff;text-align:center">Meridian OS</div>');
 for(const i of [0,1,2])await shot(B+`dot${i}.png`,64,64,`<div style="width:64px;height:64px;border-radius:50%;background:${COLORS[i]}"></div>`);
if(process.argv[2]==='logo')return b.close(); // only the logo
 for(const [N,f] of [['Ridge',ridge]])for(const d of [0,1]){
  await p.setViewportSize({width:2560,height:1600});await p.setContent(`<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" style="display:block;width:100vw;height:100vh">${f(d)}</svg>`);
  const o=`usr/share/wallpapers/Meridian${N}/`;w(o+`contents/images${d?'_dark':''}/2560x1600.png`,await p.screenshot());
  if(!d){await p.setViewportSize({width:512,height:320});w(o+'contents/screenshot.png',await p.screenshot());w(o+'metadata.json',JSON.stringify({KPlugin:{Authors:[{Name:'Meridian OS'}],Id:'Meridian'+N,Name:'Meridian '+N,License:'CC-BY-SA-4.0'}},null,1))}}
 await b.close()})().catch(e=>{console.error(e);process.exit(1)});
