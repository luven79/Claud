# r68: dva podchody pro pěší pod Gahurovou (ZABAGED propustek, OSM tunnel): zářez, portály, průchod, schody
def r88(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
J88=r'''
// podchody pro pěší: o,e = konce podle ZABAGED, s = roviny portálů (m od o), w = půlka šířky, y = terén v ústích, h = světlá výška, cut = zářezy [x,z,terén]
const PRU=[{o:[-367.4,-19.6],e:[-380.3,-30.1],s:[-1.1,16.75],w:1.5,y:[-9.72,-9.5],h:2.6,z:[1,0],cut:[{w:1.6,p:[[-367.4,-19.6,-9.72],[-366,-18.4,-9.72],[-361.9,-14.1,-9.9]]}]},
  {o:[-395.4,41.6],e:[-378.1,34.2],s:[-.95,19.3],w:1.5,y:[-8.55,-8.95],h:2.6,z:[0,1],cut:[{w:1.6,p:[[-377.65,34.01,-8.95],[-375.3,33.2,-8.95],[-369.9,31.4,-9.15]]},{w:1.15,p:[[-375.3,33.2,-8.95],[-374.87,34.1,-8.95],[-370.71,42.85,-5.42],[-370.5,43.3,-5.42]],st:1}]}];
for(const t of PRU){const dx=t.e[0]-t.o[0],dz=t.e[1]-t.o[1],L=Math.hypot(dx,dz);t.u=[dx/L,dz/L];t.P=(s,o)=>[t.o[0]+t.u[0]*s-t.u[1]*o,t.o[1]+t.u[1]*s+t.u[0]*o];t.S=(x,z)=>[(x-t.o[0])*t.u[0]+(z-t.o[1])*t.u[1],(z-t.o[1])*t.u[0]-(x-t.o[0])*t.u[1]];
  t.f=s=>t.y[0]+(t.y[1]-t.y[0])*Math.max(0,Math.min(1,(s-t.s[0])/(t.s[1]-t.s[0])))+.31;t.c=s=>t.f(s)+t.h}
// vzdálenost od osy zářezu a výška dna
PRU.osa=(c,x,z)=>{let b=[1e9,0];for(let k=0;k+1<c.p.length;k++){const [ax,az,ay]=c.p[k],[bx,bz,by]=c.p[k+1],dx=bx-ax,dz=bz-az,q=((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),f=Math.max(0,Math.min(1,q)),d=Math.hypot(x-ax-dx*f,z-az-dz*f);if(d<b[0])b=[d,ay+(by-ay)*f]}return b};
PRU.dno=(x,z,m)=>{let y=null;for(const t of PRU){if(Math.abs(x-t.o[0])>40||Math.abs(z-t.o[1])>40)continue;const [s]=t.S(x,z);for(const c of t.cut){const [d,h]=PRU.osa(c,x,z);if(d<c.w+m&&!(s>t.s[0]+m&&s<t.s[1]-m))y=y===null?h:Math.min(y,h)}}return y};
PRU.teren=()=>{const R=[];for(const [x0,z0] of [[-370,-20],[-370,-30],[-380,30],[-370,30],[-380,40]]){const h=new Float32Array(1681);for(let q=0;q<1681;q++)h[q]=H(Math.min(x0+(q%41)*.25,x0+9.9995),Math.min(z0+(q/41|0)*.25,z0+9.9995));R.push([x0,z0,h])}
  PRU.R=R.map(([x0,z0,h])=>({x0,z0,x1:x0+10,z1:z0+10,s:.25,nx:41,nz:41,h:Float32Array.from(h),W:[]}));PRU.big=[];
  for(const [x0,z0,h] of R){for(let q=0;q<1681;q++){const y=PRU.dno(x0+(q%41)*.25,z0+(q/41|0)*.25,.36);if(y!==null&&y<h[q])h[q]=y;else if(y===null){const x=x0+(q%41)*.25,z=z0+(q/41|0)*.25;for(const t of PRU){const [s,o]=t.S(x,z);if(s>t.s[0]&&s<t.s[1]&&Math.abs(o)<t.w+1.4)h[q]=Math.max(h[q],t.c(s)+.5-Math.max(0,Math.abs(o)-t.w-.4)*.5)}}}
    const a=Math.round((z0-DEM.z0)/GS)*GN+Math.round((x0-DEM.x0)/GS),P=GPI[a]?GPS[GPI[a]-1]:null;if(CELL&&!CELL[((a/GN|0)>>1)*((GN-1)/2)+((a%GN)>>1)])console.log('CHYBA podchod: hrubá buňka',x0,z0);
    if(P&&P.x1-P.x0===10){P.h=h;P.nx=P.nz=41;P.s=.25}else{if(P){PRU.big.push([P,x0,z0]);if(!PRU.O)PRU.O=[P,Float32Array.from(P.h)]}GPS.push({x0,z0,x1:x0+10,z1:z0+10,s:.25,nx:41,nz:41,h,W:[]});GPI[a]=GPS.length}}
  for(const q of TRHL)for(const p of [q[0],q[1]])for(const t of PRU){const [s,o]=t.S(p[0],p[1]);if(s>t.s[0]-1&&s<t.s[1]+1&&Math.abs(o)<t.w+1.2)for(const k of [2,3])p[k]=Math.max(p[k],t.c(s)+.15)}
  // ústí ve zdi nadjezdu: dno před zdí a pod prahem rovné, nic nesmí čnít do průchodu
  const F=PRU.O&&PRU.O[0];if(F)for(let j=0;j<F.nz;j++)for(let i=0;i<F.nx;i++){const x=F.x0+i,z=F.z0+j;for(const t of PRU)t.z.forEach((v,k)=>{if(v)return;const [s,o]=t.S(x,z),q=k?s-t.s[1]:t.s[0]-s;if(q<-.7||q>5||Math.abs(o)>(q<0?t.w+.9:3.2))return;const a=j*F.nx+i,y=t.y[k];if(F.h[a]>y)F.h[a]=y+(F.h[a]-y)*Math.max(0,Math.min(1,(q-2.5)/2.5))})}};
// původní terén (před zářezem)
PRU.n0=(x,z)=>{for(const p of PRU.R)if(x>=p.x0&&x<p.x1&&z>=p.z0&&z<p.z1)return fineH(x,z,p);const O=PRU.O;if(O&&x>=O[0].x0&&x<O[0].x1&&z>=O[0].z0&&z<O[0].z1)return fineH(x,z,{...O[0],h:O[1]});return H(x,z)};
// trojúhelníky terénu, které se nekreslí: buňky s jemnější sítí a svislé stěny napříč průchodem
PRU.ven=F=>{const B=PRU.big?PRU.big.filter(b=>b[0]===F):[],N=PRU.filter(t=>{const m=[(t.o[0]+t.e[0])/2,(t.o[1]+t.e[1])/2];return F.nx>1&&F.x0<m[0]+13&&F.x1>m[0]-13&&F.z0<m[1]+13&&F.z1>m[1]-13});if(!B.length&&!N.length)return null;
  return (i,j)=>{const x=F.x0+i*F.s,z=F.z0+j*F.s;for(const [,a,b] of B)if(x>=a&&x<a+10&&z>=b&&z<b+10)return true;for(const t of N){const [s,o]=t.S(x+F.s/2,z+F.s/2);if(s<t.s[0]-F.s||s>t.s[1]+F.s||Math.abs(o)>t.w+F.s*.5)continue;const a=j*F.nx+i,v=[F.h[a],F.h[a+1],F.h[a+F.nx],F.h[a+F.nx+1]];if(Math.min(...v)<t.c(s)-.1&&(Math.max(...v)-Math.min(...v)>.9||s>t.s[0]+.3&&s<t.s[1]-.3))return true}return false}};
// otvor v opěrné zdi: výška nadpraží, jinak null
PRU.otv=([x,z])=>{for(const t of PRU){const [s,o]=t.S(x,z);if(Math.abs(o)<t.w+.5&&s>t.s[0]-2&&s<t.s[1]+2)return t.c(s)}return null};
PRU.pod=(x,z,y,m)=>{for(const t of PRU){if(Math.abs(x-t.o[0])>30||Math.abs(z-t.o[1])>30)continue;const [s,o]=t.S(x,z);if(s>t.s[0]-m&&s<t.s[1]+m&&Math.abs(o)<t.w+.6&&y<t.c(s))return [t,s,o]}return null};
// nad průchodem se chodí po původním terénu, i když je síť pod ním proříznutá
PRU.nad=(x,z,y)=>{for(const t of PRU){if(Math.abs(x-t.o[0])>30||Math.abs(z-t.o[1])>30)continue;const [s,o]=t.S(x,z);if(s>t.s[0]&&s<t.s[1]&&Math.abs(o)<t.w+3&&y>t.c(s)-.3)return PRU.n0(x,z)}return -1e9};
PRU.drz=p=>{const q=PRU.pod(p.x,p.z,p.y,-.1);if(q&&Math.abs(q[2])>q[0].w-RAD){const [x,z]=q[0].P(q[1],Math.sign(q[2])*(q[0].w-RAD));p.x=x;p.z=z}};
function podchodyG(){const o={p:[],n:[],c:[]},l={p:[],n:[],c:[]},B=C('#a5a199'),B2=C('#9a968e'),ST=C('#c9c7c0'),DL=C('#8f8b84'),RL=C('#5d656b');
  const q=(O,a,b,c,d,n,k)=>{const e=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],f=[d[0]-a[0],d[1]-a[1],d[2]-a[2]],up=(e[1]*f[2]-e[2]*f[1])*n[0]+(e[2]*f[0]-e[0]*f[2])*n[1]+(e[0]*f[1]-e[1]*f[0])*n[2]>0;for(const v of up?[a,b,c,a,c,d]:[a,c,b,a,d,c]){O.p.push(...v);O.n.push(...n);O.c.push(k.r,k.g,k.b)}};
  // hranol nad půdorysem 4 bodů [x,z,y pata,y koruna]
  const ho=(Q,k)=>{const cx=(Q[0][0]+Q[2][0])/2,cz=(Q[0][1]+Q[2][1])/2,t=Q.map(p=>[p[0],p[3],p[1]]),b=Q.map(p=>[p[0],p[2],p[1]]);q(o,...t,[0,1,0],k);q(o,...b,[0,-1,0],k);for(let j=0;j<4;j++){const e=(j+1)%4,mx=(t[j][0]+t[e][0])/2-cx,mz=(t[j][2]+t[e][2])/2-cz;let nx=t[e][2]-t[j][2],nz=t[j][0]-t[e][0];const L=Math.hypot(nx,nz)||1,g=nx*mx+nz*mz<0?-1:1;q(o,b[j],b[e],t[e],t[j],[nx/L*g,0,nz/L*g],k)}};
  const tyc=(a,b,r)=>{const dx=b[0]-a[0],dz=b[2]-a[2],L=Math.hypot(dx,dz)||1,nx=-dz/L*r,nz=dx/L*r;for(const g of [1,-1])q(o,[a[0]+nx*g,a[1]-r,a[2]+nz*g],[b[0]+nx*g,b[1]-r,b[2]+nz*g],[b[0]+nx*g,b[1]+r,b[2]+nz*g],[a[0]+nx*g,a[1]+r,a[2]+nz*g],[nx/r*g,0,nz/r*g],RL);q(o,[a[0]+nx,a[1]+r,a[2]+nz],[b[0]+nx,b[1]+r,b[2]+nz],[b[0]-nx,b[1]+r,b[2]-nz],[a[0]-nx,a[1]+r,a[2]-nz],[0,1,0],RL)};
  const zab=(a,b)=>{for(const y of [.55,1.02])tyc([a[0],a[1]+y,a[2]],[b[0],b[1]+y,b[2]],.025)},slp=a=>{const r=.03;ho([[a[0]-r,a[2]-r,a[1]-.05,a[1]+1.04],[a[0]+r,a[2]-r,a[1]-.05,a[1]+1.04],[a[0]+r,a[2]+r,a[1]-.05,a[1]+1.04],[a[0]-r,a[2]+r,a[1]-.05,a[1]+1.04]],RL)};
  const sg=(a,b)=>{const m=[a[0],a[1],b[0],b[1]],K=new Set();for(const [x,z] of [a,b])for(const [e,h] of [[1,1],[1,-1],[-1,1],[-1,-1]])K.add(gk(x+e,z+h));for(const k of K)put(segGrid,k,m)};
  for(const t of PRU){const [s0,s1]=t.s,w=t.w,V=(s,d,y)=>{const p=t.P(s,d);return [p[0],y,p[1]]},n=Math.ceil((s1-s0)/2),U=t.u,N=[-U[1],U[0]];
    // zářezy: opěrné zídky s korunou podle původního svahu
    for(const c of t.cut)for(const g of [-1,1]){const P=c.p,M=P.map((_,k)=>{const d=j=>{const a=P[j],b=P[j+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]);return [-(b[1]-a[1])/L,(b[0]-a[0])/L]},a=d(Math.max(0,k-1)),b=d(Math.min(P.length-2,k));let x=a[0]+b[0],z=a[1]+b[1];const L=Math.hypot(x,z)||1;x/=L;z/=L;const m=1/Math.max(.5,x*b[0]+z*b[1]);return [x*m*g,z*m*g]}),X=[];
      for(let k=0;k+1<P.length;k++){const a=P[k],b=P[k+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]),m=Math.max(1,Math.round(L/.5));for(let j=k?1:0;j<=m;j++){const f=j/m,x=a[0]+(b[0]-a[0])*f,z=a[1]+(b[1]-a[1])*f,nx=M[k][0]+(M[k+1][0]-M[k][0])*f,nz=M[k][1]+(M[k+1][1]-M[k][1])*f,y=a[2]+(b[2]-a[2])*f,e=d=>[x+nx*d,z+nz*d],hv=Math.max(PRU.n0(...e(c.w+.75)),PRU.n0(...e(c.w+.3)));
        let ok=hv-y>.35||!!c.st,tp=hv+.14;if(c.st)tp=Math.max(tp,y+.31+.3);for(const d of t.cut)if(d!==c&&PRU.osa(d,...e(c.w+.25))[0]<d.w+.12)ok=null;X.push([e(c.w),e(c.w+.5),y-.6,tp,ok,y])}}
      // stěna je souvislá: za prvním koncem už nepokračuje
      {let j=0;while(j<X.length&&!X[j][4])j++;while(j<X.length&&X[j][4]!==false)j++;for(;j<X.length;j++)X[j][4]=false}
      let last=-9;for(let j=0;j+1<X.length;j++){const a=X[j],b=X[j+1];if(!a[4]||!b[4])continue;ho([[...a[0],a[2],a[3]],[...b[0],b[2],b[3]],[...b[1],b[2],b[3]],[...a[1],a[2],a[3]]],B);sg([(a[0][0]+a[1][0])/2,(a[0][1]+a[1][1])/2],[(b[0][0]+b[1][0])/2,(b[0][1]+b[1][1])/2]);
        if(a[3]-a[5]>1&&b[3]-b[5]>1){const r=v=>[(v[0][0]+v[1][0])/2,v[3],(v[0][1]+v[1][1])/2];zab(r(a),r(b));if(j-last>=4){slp(r(a));last=j}if(!X[j+2]||!X[j+2][4]||X[j+2][3]-X[j+2][5]<=1)slp(r(b))}}}
    for(const [a,b] of [[s0-1.9,s0],[s1,s1+1.9]]){const f=t.f(a),h=e=>H(...t.P(e,0))+.2,fa=a<s0?h(a):f+.004,fb=a<s0?f+.004:h(b);q(o,V(a,-w,fa),V(b,-w,fb),V(b,w,fb),V(a,w,fa),[0,1,0],DL);for(const [c,e,g,h2,m] of [[a,-w,b,-w,[-N[0],0,-N[1]]],[a,w,b,w,[N[0],0,N[1]]],[a<s0?a:b,-w,a<s0?a:b,w,[U[0]*(a<s0?-1:1),0,U[1]*(a<s0?-1:1)]]])q(o,V(c,e,f-.5),V(g,h2,f-.5),V(g,h2,g===a?fa:fb),V(c,e,c===a?fa:fb),m,DL)}
    // průchod
    for(let j=0;j<n;j++){const a=s0+(s1-s0)*j/n,b=s0+(s1-s0)*(j+1)/n,fa=t.f(a),fb=t.f(b),ca=t.c(a),cb=t.c(b);q(o,V(a,-w,fa),V(b,-w,fb),V(b,w,fb),V(a,w,fa),[0,1,0],DL);q(o,V(a,-w,ca),V(b,-w,cb),V(b,w,cb),V(a,w,ca),[0,-1,0],ST);
      for(const g of [-1,1])q(o,V(a,g*w,fa-.4),V(b,g*w,fb-.3),V(b,g*w,cb),V(a,g*w,ca),[-N[0]*g,0,-N[1]*g],ST);
      if(j%2===1){const m=(a+b)/2,y=t.c(m)-.03;q(l,V(m-.6,-.12,y),V(m+.6,-.12,y),V(m+.6,.12,y),V(m-.6,.12,y),[0,-1,0],C('#fff6e0'))}}
    // portály
    [s0,s1].forEach((s,k)=>{const g=k?-1:1,f=t.f(s),c=t.c(s),H8=(a,b,d,e,y0,y1,col)=>ho([[...t.P(a,d),y0,y1],[...t.P(b,d),y0,y1],[...t.P(b,e),y0,y1],[...t.P(a,e),y0,y1]],col);
      if(t.z[k]){// čelní zeď v zářezu
        const top=Math.max(c+.45,...[-w-.4,0,w+.4].map(d=>PRU.n0(...t.P(s+g*.85,d))+.16)),a=s,b=s+g*.85;H8(a,b,-w-.6,-w,f-.9,top,B);H8(a,b,w,w+.6,f-.9,top,B);H8(a,b,-w,w,c,top,B);H8(a-g*.06,b,-w-.6,w+.6,top,top+.1,B2);
        const r=[-w-.45,-.5,.5,w+.45].map(d=>V(s+g*.3,d,top+.1));for(let j=0;j<3;j++)zab(r[j],r[j+1]);r.forEach(slp);sg(t.P(s+g*.3,-w-.45),t.P(s+g*.3,w+.45));segGrid.forEach(L=>{const e=L[L.length-1];if(e&&e.length===4&&Math.abs(e[0]-t.P(s+g*.3,-w-.45)[0])<.01)e.push(c)})}
      else{// rám otvoru ve zdi nadjezdu
        const a=s-g*.14,b=s+g*1.3;H8(a,b,-w-.95,-w,f-.9,c+.35,B2);H8(a,b,w,w+.95,f-.9,c+.35,B2);H8(a,b,-w,w,c,c+.35,B2)}})}
  const m=mesh(o.p,o.n,o.c,null,grainify(new T.MeshLambertMaterial({vertexColors:true}),'gfwall',.6));m.castShadow=m.receiveShadow=true;scene.add(m);scene.add(mesh(l.p,l.n,l.c,null,new T.MeshBasicMaterial({vertexColors:true})))}
'''
r88("const PCH={P:(s,o)=>",J88.strip('\n')+"\nconst PCH={P:(s,o)=>")
r88("if(GPI){zacel();PCH.jemne()}","if(GPI){zacel();PCH.jemne();PRU.teren()}")
r88("for(let j=0;j<F.nz-1;j++)for(let i=0;i<n-1;i++){const a=F0+j*n+i;tr.push(","const ven=PRU.ven(F);for(let j=0;j<F.nz-1;j++)for(let i=0;i<n-1;i++){if(ven&&ven(i,j))continue;const a=F0+j*n+i;tr.push(")
r88("function walkH(x,z,feet){let best=H(x,z);","function walkH(x,z,feet){const pq=PRU.pod(x,z,feet+1,1.25);if(pq)return pq[0].f(pq[1]);let best=Math.max(H(x,z),PRU.nad(x,z,feet));")
r88("sfy=wh>H(P.x,P.z)+.05?0:","sfy=wh>H(P.x,P.z)+.05||PRU.pod(P.x,P.z,P.y-EYE+1,1.25)?0:")
r88("P.x+=dx/n;P.z+=dz/n;collide(P)}","P.x+=dx/n;P.z+=dz/n;collide(P);PRU.drz(P)}")
r88("for(const [ax,az,bx,bz] of segGrid.get(gk(p.x,p.z))||[]){const dx=bx-ax,dz=bz-az,L=dx*dx+dz*dz;let t=L?((p.x-ax)*dx+(p.z-az)*dz)/L:0;t=Math.max(0,Math.min(1,t));\n    const qx","for(const [ax,az,bx,bz,yo] of segGrid.get(gk(p.x,p.z))||[]){if(yo!==undefined&&p.y<yo)continue;const dx=bx-ax,dz=bz-az,L=dx*dx+dz*dz;let t=L?((p.x-ax)*dx+(p.z-az)*dz)/L:0;t=Math.max(0,Math.min(1,t));\n    const qx")
r88("       quadW(P(t0,f,g0),P(t1,f,g1),","       const ot=PRU.otv(at(k,(t0+t1)/2,-1.45));quadW(P(t0,f,ot===null?g0:ot),P(t1,f,ot===null?g1:ot),")
r88("       const A=at(k,t0,-1.45),B=at(k,t1,-1.45),sgm=[A[0],A[1],B[0],B[1]],ks=new Set();for(const [x,z] of [A,B])","       const A=at(k,t0,-1.45),B=at(k,t1,-1.45),sgm=ot===null?[A[0],A[1],B[0],B[1]]:[A[0],A[1],B[0],B[1],ot],ks=new Set();for(const [x,z] of [A,B])")
r88("  podchodInst();\n","  podchodInst();podchodyG();\n")
r88(",[-375.3,33.2,-366,30.1,null,[-375.3,33.2,-366,30.1],null]]","]")
# travnatý lem silnice se nesmí natáhnout do zářezu podchodu
r88("const skirt=(x0,z0,x1,z1,X0,Z0,X1,Z1,y,yk=-.04,y2=yk)=>{const a=","const skirt=(x0,z0,x1,z1,X0,Z0,X1,Z1,y,yk=-.04,y2=yk)=>{if(PRU.dno(X0,Z0,.6)!==null||PRU.dno(X1,Z1,.6)!==null)return;const a=")
