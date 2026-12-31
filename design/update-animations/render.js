const {chromium}=require('playwright'),{spawn}=require('child_process');
(async()=>{const [,,k,secs,a,b,out]=process.argv,br=await chromium.launch(),p=await br.newPage({viewport:{width:1920,height:1080}});await p.goto('file://'+__dirname+'/animations.html');
if(a=='pic'){let i=0;for(const t of secs.split(',')){await p.evaluate(([k,t])=>show(k,t),[k,+t]);await p.screenshot({path:`${k}${i++}.png`})}}
else{const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-color_range','tv','-vf','scale=in_range=pc:out_range=tv',out],{stdio:['pipe','inherit','inherit']});
for(let n=+a;n<+b;n++){await p.evaluate(([k,t])=>show(k,t),[k,n/30]);f.stdin.write(await p.screenshot({type:'jpeg',quality:96}))}f.stdin.end();await new Promise(r=>f.on('close',r))}
await br.close()})();
