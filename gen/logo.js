// The logo: three ribbons side by side that roll along a swell and curl over in a logarithmic spiral.
const COLORS=['#35cff5','#3b82f6','#8b5cf6']; // inner, middle, outer
function ribbons({f=.25,q=.35,turns=1.42,len=1.5,crest=.4,drop=.62,tail=.62,overlap=.012,size=46}={}){
 // one turn shrinks the curl to f; q is the inner edge of the three ribbons as a share of the outer edge
 const N=150,T=70,b=-Math.log(f)/(2*Math.PI),mid=(1+q)/2,hw=(1-q)/2,pts=[];
 for(let i=0;i<=T;i++){const u=1-i/T,up=crest*Math.sin(Math.min(1,u/.68)*Math.PI/2)**2,dn=u>.68?drop*((u-.68)/.32)**2/2:0;
  pts.push([u*len,mid-up+dn,hw*(tail+(1-tail)*(1-u))])}
 for(let i=1;i<=N;i++){const e=i/N,a=e*turns*2*Math.PI,r=Math.exp(-b*a),t=e>.72?Math.sqrt(Math.max(0,1-((e-.72)/.28)**2)):1,c=r*(mid+hw*(1-t)*.55),th=Math.PI/2+a;
  pts.push([c*Math.cos(th),c*Math.sin(th),hw*r*t])}
 // blend the swell into the curl
 for(let k=0;k<60;k++)for(let i=T-34;i<T+34;i++){const g=Math.cos((i-T)/34*Math.PI/2)**2;for(const j of [0,1,2])pts[i][j]+=g*((pts[i-1][j]+pts[i+1][j])/2-pts[i][j])*.8}
 const n=pts.map((p,i)=>{const a=pts[Math.max(0,i-1)],c=pts[Math.min(pts.length-1,i+1)],dx=c[0]-a[0],dy=c[1]-a[1],l=Math.hypot(dx,dy)||1;return[-dy/l,dx/l]});
 const side=v=>pts.map((p,i)=>[p[0]+n[i][0]*p[2]*v,p[1]+n[i][1]*p[2]*v]),o=overlap;
 const bands=[[1/3-o,1],[-1/3-o,1/3+o],[-1,-1/3+o]].map(([a,c])=>[side(a),side(c)]),all=bands.flat(2),X=all.map(p=>p[0]),Y=all.map(p=>p[1]);
 const x0=Math.min(...X),x1=Math.max(...X),y0=Math.min(...Y),y1=Math.max(...Y),s=size/Math.max(x1-x0,y1-y0),F=p=>((p[0]-(x0+x1)/2)*s+24).toFixed(2)+' '+((p[1]-(y0+y1)/2)*s+24).toFixed(2);
 return bands.map(([a,c])=>{const r=(Math.hypot(a[0][0]-c[0][0],a[0][1]-c[0][1])*s/2).toFixed(2);return `M${a.map(F).join('L')}L${c.reverse().map(F).join('L')}A${r} ${r} 0 0 1 ${F(a[0])}z`})}
exports.COLORS=COLORS;
exports.mark=()=>ribbons().map((d,i)=>`<path d="${d}" fill="${COLORS[i]}"/>`).join('');
