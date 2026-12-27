# r68: cyklostezka pod mostem Dlouhé – skutečná osa (ortofoto) a výška (laser DMP): pás na břehu se zábradlím, svahy, chůze po něm
import re
def r90(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r90("D.r[1014][3]=[225,-468,227,-469,243,-472,258,-478];D.r.push(['cycleway',2.2,null,[318,-501.4,325,-504,350,-511]]);TRENCH=[[258,-478],[263,-480],[283,-485],[294,-488.6],[304,-492],[315,-500],[318,-501.4]]}",
"D.r[1014][3]=[224.8,-467.8,227.2,-469.6,229.9,-471.4];D.r.push(['cycleway',2.6,null,[336.6,-507.8,339.6,-508.3,346.2,-510,350.3,-511.4]]);TRENCH=CYK.map(p=>[p[0],p[1]])}")
i=s.index("// zahloubený průjezd cyklostezky pod mostem Dlouhé");j=s.index("function riverBed()")
s=s[:i]+r'''// cyklostezka pod mostem Dlouhé: osa podle ortofota, výška vršku podle DMP (x, z, y)
const CYK=[[229.5,-471.3,-8.62],[237.3,-472.9,-8.76],[244.9,-474.1,-8.93],[252.5,-477.1,-9.17],[260.3,-480.7,-9.66],[267.1,-483,-10.25],[274.9,-484.9,-10.88],[282.6,-487.1,-11.35],[287.1,-488.7,-11.5],[294.2,-490.6,-11.55],[300.7,-492.4,-11.52],[305.6,-495.7,-11.4],[311.3,-499.3,-10.82],[317.1,-502.3,-10.12],[323.8,-504.8,-9.36],[331.7,-506.8,-8.58],[337,-507.9,-8.2]];
CYK.w=1.45;CYK.y=(x,z,m)=>{if(x<226||x>341||z<-512||z>-468)return null;let b=CYK.w+(m||0),y=null;for(let k=0;k+1<CYK.length;k++){const [ax,az,ay]=CYK[k],[bx,bz,by]=CYK[k+1],dx=bx-ax,dz=bz-az,t=((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),f=Math.max(0,Math.min(1,t)),d=Math.hypot(x-ax-dx*f,z-az-dz*f);if(d<b&&(t>=0||k)&&(t<=1||k<CYK.length-2)){b=d;y=ay+(by-ay)*f}}return y};
function cycleTrench(){if(!TRENCH)return;const p=[],n=[],c=[],AS=C('#b3aca0'),CO=C('#c2bcb0'),GR=C('#48622b'),RL=C('#8d9499'),W=CYK.w;
  const q=(a,b,d,e,col)=>{const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=e[0]-a[0],vy=e[1]-a[1],vz=e[2]-a[2];let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;const l=Math.hypot(nx,ny,nz)||1,f=ny<-1e-4?-1:1;for(const v of f>0?[a,b,d,a,d,e]:[a,d,b,a,e,d]){p.push(...v);n.push(nx/l*f,ny/l*f,nz/l*f);c.push(col.r,col.g,col.b)}};
  const P=[];for(let k=0;k+1<CYK.length;k++){const a=CYK[k],b=CYK[k+1],m=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/1.2);for(let i=0;i<m+(k===CYK.length-2?1:0);i++){const t=i/m;P.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t])}}
  // konce plynule na úroveň navazující cesty
  {const m=8,L=P.length-1,a=H(P[0][0],P[0][1])+.31-P[0][2],b=H(P[L][0],P[L][1])+.31-P[L][2];for(let k=0;k<m;k++){P[k][2]+=a*(1-k/m);P[L-k][2]+=b*(1-k/m)}for(const v of CYK){let e=1e9,y=0;for(const u of P){const d=Math.hypot(u[0]-v[0],u[1]-v[1]);if(d<e){e=d;y=u[2]}}v[2]=y}}
  const K=P.map((v,k)=>{const a=P[Math.max(0,k-1)],b=P[Math.min(P.length-1,k+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1]),nx=-(b[1]-a[1])/l,nz=(b[0]-a[0])/l,A=(o,y)=>[v[0]+nx*o,y,v[1]+nz*o],S={A,y:v[2]};
    for(const sg of [-1,1]){let d=W+1.35,h=H(v[0]+nx*sg*d,v[1]+nz*sg*d);if(h<v[2]-.25)for(;d<6;d+=.25){h=H(v[0]+nx*sg*d,v[1]+nz*sg*d);if(v[2]-h<(d-W)*.75)break}else if(h>v[2]+.4)for(;d<3.8;d+=.2){h=H(v[0]+nx*sg*d,v[1]+nz*sg*d);if(h-v[2]<(d-W)*.8)break}S[sg]=[d,h]}return S});
  for(const sg of [-1,1]){const e=K.map(k=>k[sg][0]);K.forEach((k,i)=>{const d=(e[Math.max(0,i-1)]+e[i]*2+e[Math.min(e.length-1,i+1)])/4;const u=k.A(sg*d,0);k[sg]=[d,H(u[0],u[2])]})}
  for(let k=0;k+1<K.length;k++){const a=K[k],b=K[k+1];q(a.A(-W,a.y),b.A(-W,b.y),b.A(W,b.y),a.A(W,a.y),AS);
    for(const sg of [-1,1]){q(a.A(sg*W,a.y+.05),b.A(sg*W,b.y+.05),b.A(sg*(W+.14),b.y+.05),a.A(sg*(W+.14),a.y+.05),CO);q(a.A(sg*W,a.y-.02),b.A(sg*W,b.y-.02),b.A(sg*W,b.y+.05),a.A(sg*W,a.y+.05),CO);
      const [da,ha]=a[sg],[db,hb]=b[sg];q(a.A(sg*(W+.14),a.y+.04),b.A(sg*(W+.14),b.y+.04),b.A(sg*db,hb+.04),a.A(sg*da,ha+.04),GR);
      q(a.A(sg*da,ha+.04),b.A(sg*db,hb+.04),b.A(sg*(db+.4),hb-.5),a.A(sg*(da+.4),ha-.5),GR)}
    if(k>12){for(const h of [.55,1.05]){q(a.A(W-.06,a.y+h),b.A(W-.06,b.y+h),b.A(W-.06,b.y+h+.05),a.A(W-.06,a.y+h+.05),RL);q(a.A(W-.11,a.y+h+.05),b.A(W-.11,b.y+h+.05),b.A(W-.06,b.y+h+.05),a.A(W-.06,a.y+h+.05),RL)}
      if(k%2===0){const u=a.A(W-.085,a.y);for(const [x,z] of [[.03,0],[0,.03]])q([u[0]-x,a.y,u[2]-z],[u[0]+x,a.y,u[2]+z],[u[0]+x,a.y+1.08,u[2]+z],[u[0]-x,a.y+1.08,u[2]-z],RL)}}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));
  const m=new T.Mesh(g,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}));m.receiveShadow=true;m.castShadow=true;scene.add(m)}
'''+s[j:]
r90("if(TRENCH){gc.lineWidth=3.6;gc.beginPath();","if(TRENCH){gc.lineWidth=4.6;gc.beginPath();")
r90("if(pq)return pq[0].f(pq[1]);","if(pq)return pq[0].f(pq[1]);const cy=TRENCH?CYK.y(x,z,.1):null;if(cy!==null&&feet<cy+1.9)return cy;")
# zeď vedle parkoviště: plocha nad zdí má barvu okolí (asfalt / tráva), ne béžovou
r90("top2=NR.includes(k)?null:GRN.includes(k)?GRS:PV;","top2=NR.includes(k)?null:GRN.includes(k)?GRS:wd.z&&wd.pv>1?PZD[wd.pv]:PV;")
r90("let TRENCH=null,SALG=null,BATG=null;","const PZD=[0,0,new T.Color('#6c6c6e'),new T.Color('#3a5220')];\nlet TRENCH=null,SALG=null,BATG=null;")
r90("gr:pv?[]:p.map((_,k)=>k),z:1,rl}","gr:pv?[]:p.map((_,k)=>k),z:1,rl,pv}")
r90("for(const q of pts){const [x,z]=filOut(q[0],q[1],.75);q[0]=x;q[1]=z}","for(const q of pts){const [x,z]=filOut(q[0],q[1],.75);q[0]=x;q[1]=z;if(TRENCH&&CYK.y(x,z,.5)!==null)for(let d=.4;d<4;d+=.3)if(CYK.y(x-0,z-d,.5)===null){q[1]=z-d;break}}")
