// Draws the logo, app icons and wallpapers into files/   (node gen/art.js, or node gen/art.js logo for the logo alone)
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const F=path.join(__dirname,'..','files');
const w=(p,d)=>{fs.mkdirSync(path.dirname(path.join(F,p)),{recursive:true});fs.writeFileSync(path.join(F,p),d)};
const svg=(b,s=48)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${s}" height="${s}" viewBox="0 0 48 48">${b}</svg>`;
const {mark,COLORS}=require('./logo');
const tile=(c1,c2,g)=>svg(`<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs><rect x="3" y="3" width="42" height="42" rx="10" fill="url(#a)"/><rect x="3.500" y="3.500" width="41" height="41" rx="9.500" fill="none" stroke="#fff" stroke-opacity=".14"/>${g}`);
const L='stroke="#fff" stroke-width="2.800" stroke-linecap="round" stroke-linejoin="round" fill="none"';
const apps={
 'system-file-manager,org.kde.dolphin':tile('#3f8ae6','#1f5fc4','<path d="M11 17a2.500 2.500 0 0 1 2.500-2.500h7l3.500 3.500h10.500A2.500 2.500 0 0 1 37 20.500V22H11z" fill="#bcd7fa"/><path d="M11 21h26v11.500a2.500 2.500 0 0 1-2.500 2.500h-21a2.500 2.500 0 0 1-2.500-2.500z" fill="#fff"/>'),
 'utilities-terminal,org.kde.konsole':tile('#3b424e','#1d2128',`<path d="M13 17l7 7-7 7M23.500 31.500H34" ${L}/>`),
 'kate,org.kde.kate,accessories-text-editor':tile('#f6f7f9','#d9dde3','<path d="M14 15h20M14 21h20M14 27h20M14 33h12" stroke="#5a6473" stroke-width="2.600" stroke-linecap="round"/>'),
 'kolourpaint,org.kde.kolourpaint':tile('#6b63d8','#463fae',`<path d="M33.500 12.500L22 24.500l3 3 11.500-11.500a2.200 2.200 0 0 0-3-3.500z" fill="#fff"/><path d="M20 26c-4 0-4.500 3-5 5-.4 1.600-1.600 2.700-3 3.200 5 2 11.300.6 11.300-4.700C23.300 27.500 21.800 26 20 26z" fill="#cfcbfb"/>`),
 'accessories-calculator,kcalc,org.kde.kcalc':tile('#5b6574','#363d48','<rect x="13" y="11" width="22" height="8" rx="2" fill="#fff"/><g fill="#c9d0da"><rect x="13" y="22" width="6" height="6" rx="1.500"/><rect x="21" y="22" width="6" height="6" rx="1.500"/><rect x="13" y="31" width="6" height="6" rx="1.500"/><rect x="21" y="31" width="6" height="6" rx="1.500"/></g><rect x="29" y="22" width="6" height="15" rx="1.500" fill="#4f97f0"/>'),
 'utilities-system-monitor,org.kde.plasma-systemmonitor':tile('#1f8a8a','#0f5c63',`<path d="M10 26h6l4-10 7 18 4-8h7" ${L}/>`),
 'preferences-system,systemsettings':tile('#8a94a3','#58616f',`<path d="M12 18h24M12 30h24" ${L}/><circle cx="30" cy="18" r="4.500" fill="#fff"/><circle cx="18" cy="30" r="4.500" fill="#fff"/>`),
 'falkon,org.kde.falkon,internet-web-browser':tile('#2aa0d8','#0f67a8',`<circle cx="24" cy="24" r="13" ${L}/><path d="M11 24h26M24 11c-8 8-8 18 0 26M24 11c8 8 8 18 0 26" stroke="#fff" stroke-width="2.200" fill="none"/>`),
 'plasmadiscover,org.kde.discover,system-software-install':tile('#2f73d9','#1a4aa0',`<path d="M24 12v15M17.500 21l6.500 6.500 6.500-6.500M13 31v4h22v-4" ${L}/>`),
 'meridian-mixer':tile('#24606e','#153f4b',`<path d="M12 24h24" ${L}/><circle cx="24" cy="24" r="5.500" fill="#fff"/><path d="M12 18v12M36 18v12" ${L}/>`),
 'spectacle,org.kde.spectacle':tile('#5b6574','#363d48',`<path d="M12 19v-6h6M30 13h6v6M36 29v6h-6M18 35h-6v-6" ${L}/><circle cx="24" cy="24" r="4.500" fill="#fff"/>`),
 'system-installer,meridian-install':tile('#2f73d9','#1a4aa0',`<rect x="12" y="27" width="24" height="9" rx="2.500" fill="#fff"/><circle cx="31.500" cy="31.500" r="1.700" fill="#1a4aa0"/><path d="M24 11v11M19.500 18l4.500 4.500 4.500-4.500" ${L}/>`),
 'meridian-logo':svg(mark()),'meridian-start':svg(mark())};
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
const horizon=d=>`<defs>${lg('s',d?'#04070d':'#dfe9f5',d?'#0d2a55':'#8db6e6')}<radialGradient id="p" cx=".5" cy="0" r=".6"><stop offset="0" stop-color="${d?'#1c5fc0':'#3f82d8'}"/><stop offset=".35" stop-color="${d?'#0a2550':'#1f5aad'}"/><stop offset="1" stop-color="${d?'#03060c':'#123e80'}"/></radialGradient>
 <radialGradient id="g"><stop offset="0" stop-color="${d?'#9fd0ff':'#fff'}" stop-opacity=".95"/><stop offset=".3" stop-color="${d?'#3f8cf0':'#e8f3ff'}" stop-opacity=".5"/><stop offset="1" stop-color="${d?'#0d2a55':'#8db6e6'}" stop-opacity="0"/></radialGradient><filter id="b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter></defs>
 <rect width="1600" height="1000" fill="url(#s)"/><ellipse cx="800" cy="640" rx="980" ry="300" fill="url(#g)"/><circle cx="800" cy="2440" r="1812" fill="none" stroke="${d?'#6fb4ff':'#ffffff'}" stroke-width="26" filter="url(#b)"/><circle cx="800" cy="2440" r="1800" fill="url(#p)"/><path d="M-200 940A1800 1800 0 0 1 1800 940" fill="none"/><circle cx="800" cy="2440" r="1800" fill="none" stroke="${d?'#d5e9ff':'#ffffff'}" stroke-width="2.500"/>`;
const ridge=d=>{const r=R(d?77:77),c=d?['#1c2c40','#17263a','#122032','#0d1928','#09121e','#060c15']:['#b9cadb','#94adc6','#6f8eae','#4f7093','#365474','#213a55'];let o='';
 c.forEach((f,i)=>{let y=430+i*88,p=`M-20 1020V${y}`,a=y;for(let x=0;x<=1640;x+=26+r()*46){a+= (r()-.5)*(66-i*4)+(y-a)*.16-Math.sin(x/330+i*1.7)*5;p+=`L${x.toFixed(0)} ${a.toFixed(0)}`}o+=`<path d="${p}V1020z" fill="${f}"/><rect y="${y+50}" width="1600" height="150" fill="url(#m)" opacity="${.42-i*.05}"/>`});
 return `<defs>${lg('s',d?'#0a111c':'#e9f0f7',d?'#33506f':'#c4d6e8')}<linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${d?'#33506f':'#eaf2f9'}" stop-opacity="0"/><stop offset="1" stop-color="${d?'#33506f':'#eaf2f9'}" stop-opacity=".8"/></linearGradient></defs><rect width="1600" height="1000" fill="url(#s)"/>${o}`};
const slate=d=>{const c=d?[['#1a1d23','#2b3039'],['#20242b','#363d48'],['#171a1f','#2a2f38'],['#22262e','#414a57'],['#14161b','#262b33']]:[['#eceff3','#cfd5dd'],['#f7f8fa','#d5dae2'],['#e4e8ed','#bfc7d1'],['#f3f5f7','#c9d0d9'],['#dfe3e9','#b4bdc9']];
 return `<defs>${c.map((x,i)=>lg('f'+i,x[1],x[0],.6,1)).join('')}<filter id="h" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="-10" dy="-6" stdDeviation="22" flood-color="#000" flood-opacity="${d?.6:.2}"/></filter></defs><rect width="1600" height="1000" fill="url(#f0)"/>
 ${[[520,0,1],[800,1,2],[1060,2,3],[1300,3,4]].map(([x,,k])=>`<path d="M${x+260} -60C${x-90} 260 ${x+210} 640 ${x-280} 1060H1700V-60z" fill="url(#f${k})" filter="url(#h)"/>`).join('')}`};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2560,height:1600}});
 // logo pictures, the name and the three dots of the boot screen
 const shot=async(f,W,H,body)=>{await p.setViewportSize({width:W,height:H});await p.setContent(`<style>@font-face{font-family:Inter;src:local('Inter')}body{margin:0;overflow:hidden;background:transparent}</style>${body}`);await p.evaluate(()=>document.fonts.ready);w(f,await p.screenshot({omitBackground:true}))};
 const B='usr/share/plymouth/themes/meridian/',full=(n,dark=true)=>svg(mark(dark)).replace(/width="48" height="48"/,`width="${n}" height="${n}" style="display:block"`);
 await shot(B+'logo.png',640,640,full(640));await shot(B+'logo-blue.png',640,640,full(640,false));await shot('etc/calamares/branding/meridian/logo.png',160,160,full(160));
 await shot(B+'name.png',560,110,'<div style="font:600 84px/110px Inter;letter-spacing:-1.5px;color:#fff;text-align:center">Meridian OS</div>');
 for(const i of [0,1,2])await shot(B+`dot${i}.png`,64,64,`<div style="width:64px;height:64px;border-radius:50%;background:${COLORS[i]}"></div>`);
if(process.argv[2]==='logo')return b.close(); // only the logo
 for(const [N,f] of [['Horizon',horizon],['Ridge',ridge],['Slate',slate]])for(const d of [0,1]){
  await p.setViewportSize({width:2560,height:1600});await p.setContent(`<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" style="display:block;width:100vw;height:100vh">${f(d)}</svg>`);
  const o=`usr/share/wallpapers/Meridian${N}/`;w(o+`contents/images${d?'_dark':''}/2560x1600.png`,await p.screenshot());
  if(!d){await p.setViewportSize({width:512,height:320});w(o+'contents/screenshot.png',await p.screenshot());w(o+'metadata.json',JSON.stringify({KPlugin:{Authors:[{Name:'Meridian OS'}],Id:'Meridian'+N,Name:'Meridian '+N,License:'CC-BY-SA-4.0'}},null,1))}}
 await b.close()})().catch(e=>{console.error(e);process.exit(1)});
