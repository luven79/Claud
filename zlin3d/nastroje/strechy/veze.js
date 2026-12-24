const KRIZE=[[-6716.9,2669.0,0,0],[-1828.1,-6470.8,1.21,0],[-372.1,-4995.6,0,0],[3054.2,-4656.1,0,0],[3546.7,-4362.6,0,1],[3476.2,643.5,-2.66,0],[2539.1,1601.3,-0.29,1],[-1595.1,-1019.2,1.38,0],[-1494.1,-1668.3,1.11,0],[-3039.4,-2671.7,1.64,0],[2713.0,1770.9,-1.06,0],[-4894.8,2186.2,0,0],[-2597.5,399.6,0,1],[-918.5,3173.5,0,0],[1218.6,2483.1,-1.66,0],[-1131.8,-5309.7,-1.72,0],[-5225.3,2297.8,0,1],[-5228.9,2255.1,0,1],[-5265.5,2207.3,0,0],[-5248.4,2193.7,0,0],[1318.5,-6431.5,0,0],[-275.1,-2042.8,-0.81,0],[2309.3,2614.0,0,0],[3366.4,-56.4,0,0],[3063.7,3131.9,0,0],[2414.2,-3186.4,0,0],[2956.0,1819.9,-2.43,1],[-4236.9,930.4,0,0],[350.1,-626.9,-2.58,1],[-2161.7,459.9,1.77,0],[3566.6,-4655.6,0,1],[-6194.8,202.8,0,1],[-5505.0,752.2,0,0],[3370.9,-1114.3,0,1],[3200.2,-3826.3,0,1],[3148.6,1590.2,0.47,0],[2508.3,-3370.2,0,0],[263.3,-6736.3,0,0],[-3110.0,-5271.1,-0.57,0],[3440.8,-4974.0,0,0],[3579.5,-4018.0,0,1],[-3047.1,-6117.3,-1.14,0],[-1824.1,-5614.5,2.94,0],[3073.0,-1814.7,0.01,0],[3469.4,-4960.2,0,1],[3522.9,-4011.3,0,1],[3648.8,-4378.0,0,1],[3645.3,-4386.1,0,1],[-3781.9,719.8,0,0],[28.9,-6675.4,0,1],[-4934.7,2536.2,0,1],[99.7,147.8,-1.53,0],[-5728.6,1056.5,0,0],[3507.9,-3972.3,0,0],[3944.1,-3907.7,0,1],[32.1,-10.8,1.57,1],[256.1,235.0,2.64,1],[3538.3,3019.6,0,0],[-6178.0,275.1,0,0],[3584.8,-3990.4,0,1],[1068.5,1657.2,-1.35,0],[2259.9,-4362.4,0,1],[1277.0,-6473.1,0,1],[-7046.7,573.5,0,0],[31.6,-45.2,-2.43,1],[-5233.2,2223.5,0,0],[3880.5,-4197.8,0,0],[3298.0,282.8,1.07,0],[1008.5,-6082.2,0,0],[-5222.4,2249.5,0,1],[-5262.8,2222.5,0,1],[-1186.0,-4925.9,0,1],[-2372.0,431.4,0,0],[-319.7,2940.7,0,0],[-5203.9,2748.8,0,0],[35.2,-6675.9,0,0],[-256.4,-5332.5,0,0],[1676.3,-6351.7,0,0],[1345.3,-5940.2,0,0],[-3033.1,1897.4,0,1],[3816.1,2649.7,0,1],[-4764.0,-180.9,0,0],[-3930.5,1616.5,-2.72,0]],JEZY=[[-3280.0,993.1,-3273.1,1001.7,-0.78,0.626],[2221.2,-185.6,2222.9,-173.0,-0.991,0.134],[-4046.8,1274.4,-4038.8,1284.7,-0.79,0.613],[-5652.1,1543.9,-5642.3,1560.5,-0.861,0.508],[-4456.3,1640.4,-4453.1,1663.9,-0.991,0.135],[2707.1,51.0,2703.2,64.8,-0.962,-0.272],[1245.1,-319.8,1241.3,-302.1,-0.978,-0.21],[-1639.3,351.8,-1624.4,371.9,-0.803,0.596],[3104.9,204.9,3089.0,220.3,-0.696,-0.718],[1460.4,-1104.7,1468.1,-1101.1,-0.424,0.906],[-967.6,13.2,-966.8,34.7,-0.999,0.037],[-3045.2,779.2,-3032.4,802.2,-0.874,0.486],[826.2,-388.9,821.9,-371.8,-0.97,-0.244]];

// stožáry, jezy, kříže, sochy (polohy ZABAGED) a potrubní mosty teplárny (ortofoto 0,125 m, výšky z DMP)
function vezeJezy(){const o={p:[],n:[],c:[]},w={p:[],n:[],c:[]},fp={p:[],n:[],u:[]};
  const tri3=(o,a,b,c,col)=>{const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2];let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;const l=Math.hypot(nx,ny,nz)||1;for(const v of [a,b,c]){o.p.push(...v);o.n.push(nx/l,ny/l,nz/l);o.c.push(col.r,col.g,col.b)}};
  // nosník / trubka mezi dvěma body: n stěn, poloměry r0, r1
  const tr=(a,b,r0,r1,n,col,o2=o,cap=0)=>{const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],L=Math.hypot(...d)||1;for(let k=0;k<3;k++)d[k]/=L;let u=Math.abs(d[1])>.9?[1,0,0]:[-d[2],0,d[0]];const ul=Math.hypot(...u);u=u.map(v=>v/ul);const v=[d[1]*u[2]-d[2]*u[1],d[2]*u[0]-d[0]*u[2],d[0]*u[1]-d[1]*u[0]],R=[];
    for(let k=0;k<n;k++){const t=(k+.5)*2*Math.PI/n,c=Math.cos(t),s=Math.sin(t),q=[u[0]*c+v[0]*s,u[1]*c+v[1]*s,u[2]*c+v[2]*s];R.push([[a[0]+q[0]*r0,a[1]+q[1]*r0,a[2]+q[2]*r0],[b[0]+q[0]*r1,b[1]+q[1]*r1,b[2]+q[2]*r1],q])}
    const pu=(p,q)=>{o2.p.push(...p);o2.n.push(...q);o2.c.push(col.r,col.g,col.b)};
    for(let k=0;k<n;k++){const A=R[k],B=R[(k+1)%n],m=n<6?[0,1,2].map(e=>(A[2][e]+B[2][e])*.7):null;for(const [P,e] of [[A,0],[B,0],[B,1],[A,0],[B,1],[A,1]])pu(P[e],m||P[2]);if(cap){pu(A[1],d);pu(B[1],d);pu([b[0],b[1],b[2]],d)}}};
  const bx=(x,y0,y1,z,w,dd,ang,col,o2=o)=>{const c=Math.cos(ang),s=Math.sin(ang),P=(a,b,y)=>[x+a*c+b*s,y,z-a*s+b*c],h=w/2,g=dd/2,q=(A,B,CC,D2)=>{tri3(o2,A,B,CC,col);tri3(o2,A,CC,D2,col)};
    q(P(-h,g,y0),P(h,g,y0),P(h,g,y1),P(-h,g,y1));q(P(h,-g,y0),P(-h,-g,y0),P(-h,-g,y1),P(h,-g,y1));q(P(h,g,y0),P(h,-g,y0),P(h,-g,y1),P(h,g,y1));q(P(-h,-g,y0),P(-h,g,y0),P(-h,g,y1),P(-h,-g,y1));q(P(-h,g,y1),P(h,g,y1),P(h,-g,y1),P(-h,-g,y1))};
  // vodojem nad Mostní: tři betonové šachty na travnatých kopcích, vstup s betonovou čelní stěnou a křídly (laser + ortofoto)
  {const BE=C('#cfc4b6'),SV=C('#dfe0dd'),TM=C('#6d6b69'),KR=C('#aeb0b2');
   for(const [x,z] of [[1046.6,380.9],[1065.1,381.4],[1055.4,393.6]]){const y=H(x,z);tr([x,y-.4,z],[x,y+.45,z],1.05,1.05,18,SV,o,true)}
   const pl=(P,y0,y1,col)=>{const n=P.length;for(let k=0;k<n;k++){const a=P[k],b=P[(k+1)%n];tri3(o,[a[0],y0,a[1]],[a[0],y1,a[1]],[b[0],y1,b[1]],col);tri3(o,[a[0],y0,a[1]],[b[0],y1,b[1]],[b[0],y0,b[1]],col);tri3(o,[b[0],y0,b[1]],[a[0],y1,a[1]],[a[0],y0,a[1]],col);tri3(o,[b[0],y0,b[1]],[b[0],y1,b[1]],[a[0],y1,a[1]],col);if(k&&k<n-1){tri3(o,[P[0][0],y1,P[0][1]],[b[0],y1,b[1]],[a[0],y1,a[1]],col);tri3(o,[P[0][0],y1,P[0][1]],[a[0],y1,a[1]],[b[0],y1,b[1]],col)}}};
   pl([[1051.8,375.1],[1053.5,373.9],[1058.6,373.9],[1059.9,375.1],[1058,378.4],[1053.6,378.4]],48.8,53.45,BE);pl([[1053.6,378.4],[1058,378.4],[1058,384],[1053.6,384]],52,54.05,TM);
   for(const m of [1,-1]){const Q=[[-6.9,373.7],[-5.6,374.2],[-4.4,375],[-3.3,376.2],[-2.3,378.4]];for(let k=0;k<4;k++){const a=Q[k],b=Q[k+1],x0=1055.8+m*a[0],x1=1055.8+m*b[0],w=Math.hypot(x1-x0,b[1]-a[1]);bx((x0+x1)/2,48.8,53.7,(a[1]+b[1])/2,w+.1,.3,-Math.atan2(b[1]-a[1],x1-x0),KR)}}}
  const ST=C('#8e9498'),RED=C('#b2372c'),WH=C('#e4e4e0');
  // příhradové stožáry se sektorovými anténami, dva bíločervené trubkové
  const antena=(x,y,z,r)=>{for(let k=0;k<3;k++){const t=k*2.094+.4,ax=x+Math.sin(t)*r,az=z+Math.cos(t)*r;tr([x,y+.9,z],[ax,y+.9,az],.05,.05,4,ST);bx(ax,y,y+1.9,az,.32,.16,t,C('#dfe1e0'))}};
  for(const [x,z,h] of [[-1621,-1779,32],[2762.5,-3979.2,35],[3375.5,-853.1,43],[-2397.2,-6377.8,48]]){const g=H(x,z)-.3,n=Math.round(h/2.4),W=t=>1.25*(1-t)+.35*t,K=[[1,1],[1,-1],[-1,-1],[-1,1]],P=(k,t)=>[x+K[k][0]*W(t),g+h*t,z+K[k][1]*W(t)];
    for(let k=0;k<4;k++){tr(P(k,0),P(k,1),.09,.06,4,ST);for(let j=0;j<n;j++){tr(P(k,j/n),P((k+1)%4,(j+1)/n),.035,.035,3,ST);tr(P(k,(j+1)/n),P((k+1)%4,(j+1)/n),.035,.035,3,ST)}}
    antena(x,g+h-2.6,z,.95);antena(x,g+h-6,z,1.05);tr([x,g+h,z],[x,g+h+2.2,z],.03,.02,4,ST)}
  for(const [x,z,h] of [[-1292,-1065,30],[317,2678.6,40]]){const g=H(x,z)-.3;for(let k=0;k<8;k++)tr([x,g+h*k/8,z],[x,g+h*(k+1)/8,z],.55-.035*k,.55-.035*(k+1),10,k%2?WH:RED);antena(x,g+h-2.4,z,.8);antena(x,g+h-5.6,z,.85)}
  {const x=1845,z=-1529.9,h=30,g=H(x,z)-.3,GR=C('#6f9a98');tr([x,g,z],[x,g+h,z],.5,.25,10,GR);antena(x,g+h-2.4,z,.7)}
  {const x=312.2,z=2855.9,g=H(x,z)-.4;tr([x,g,z],[x,g+31,z],1.15,.75,14,C('#b79c80'));tr([x,g+30.2,z],[x,g+31.05,z],.88,.88,14,C('#8d7663'),o,1)}
  // nekryté betonové jímky na jižním okraji města
  for(const [x,z,r] of [[65,893,6.2],[50,886,4]]){const y=H(x,z)-.6;tr([x,y,z],[x,y+3,z],r,r,28,C('#9c9a92'));const N=28;for(let k=0;k<N;k++){const a=k*2*Math.PI/N,b=(k+1)*2*Math.PI/N,P=(t,q,yy)=>[x+Math.cos(t)*q,yy,z+Math.sin(t)*q];tri3(o,[x,y+2.6,z],P(b,r-.2,y+2.6),P(a,r-.2,y+2.6),C('#24443f'));tri3(o,P(a,r-.25,y+3),P(b,r,y+3),P(a,r,y+3),C('#b4b2aa'));tri3(o,P(a,r-.25,y+3),P(b,r-.25,y+3),P(b,r,y+3),C('#b4b2aa'));tri3(o,P(a,r-.25,y+2.5),P(b,r-.25,y+2.5),P(b,r-.25,y+3),C('#8d8b84'));tri3(o,P(a,r-.25,y+2.5),P(b,r-.25,y+3),P(a,r-.25,y+3),C('#8d8b84'))}}
  // kříže a sochy na podstavcích
  const S1=C('#c6bda9'),S2=C('#aaa18f'),IR=C('#4a4744');
  for(const [x,z,a,s] of KRIZE){if(x<DEM.x0+5||x>3995||z<-6795||z>3195||Math.hypot(x-31.6,z+45)<3)continue;const y=H(x,z)-.1;bx(x,y,y+.35,z,1.5,1.5,a,S2);bx(x,y+.35,y+.6,z,1.1,1.1,a,S1);bx(x,y+.6,y+1.7,z,.72,.72,a,S1);bx(x,y+1.7,y+1.84,z,.9,.9,a,S2);
    if(s){tr([x,y+1.84,z],[x,y+2.7,z],.27,.2,8,S1);tr([x,y+2.7,z],[x,y+3.12,z],.23,.12,8,S1);tr([x,y+3.1,z],[x,y+3.24,z],.09,.13,7,S1);tr([x,y+3.24,z],[x,y+3.4,z],.13,.03,7,S1,o,1)}
    else{bx(x,y+1.84,y+3.5,z,.16,.12,a,IR);bx(x,y+2.9,y+3.04,z,.95,.1,a,IR);const c=Math.cos(a),q=Math.sin(a);bx(x+q*.09,y+2.35,y+3.05,z+c*.09,.13,.07,a,C('#b9a26a'))}}
  // náměstí mezi Velkým kinem a internáty: 28 do kvádru stříhaných stromů a socha Koželuh (ortofoto, ZABAGED, výšky z DMP)
  {const LF=[C('#4f7a30'),C('#5b8838'),C('#446c29')];for(let r=0;r<4;r++)for(let k=0;k<7;k++){const x=-426.1+3.95*k+.15*r,z=495-.45*k+3.9*r,y=H(x,z);tr([x,y-.1,z],[x,y+2.6,z],.11,.08,6,C('#6a5a48'));
    // koruna: zaoblený kvádr s nerovným listím
    const g=new T.BoxGeometry(2.7,3.3,2.7,10,12,10).toNonIndexed(),P=g.attributes.position.array;for(let q=0;q<P.length;q+=9){const t=[];for(let e=0;e<3;e++){let a=P[q+e*3],b=P[q+e*3+1],c=P[q+e*3+2];const l=Math.pow(Math.pow(Math.abs(a)/1.35,6)+Math.pow(Math.abs(b)/1.65,6)+Math.pow(Math.abs(c)/1.35,6),1/6)||1,j=(.92+.15*rnd(Math.round(a*19)*7.1+Math.round(b*19)*3.3+Math.round(c*19)*5.7+k+r*9))/l;t.push([x+a*j,y+3.85+b*j,z+c*j])}tri3(o,...t,LF[(rnd(q*.37+k*3+r)*3)|0])}}
   const x=-419.4,z=487.2,y=H(x,z)-.1,BZ=C('#3a3630');bx(x,y,y+.45,z,1.7,1.3,.15,C('#b9b0a2'));for(const e of [-.16,.16])tr([x+e,y+.45,z],[x+e*.8,y+1.35,z],.12,.15,7,BZ);tr([x,y+1.3,z],[x,y+2.05,z],.25,.32,8,BZ);tr([x,y+2.05,z],[x,y+2.2,z],.32,.1,8,BZ);tr([x,y+2.2,z],[x,y+2.32,z],.1,.14,7,BZ);tr([x,y+2.32,z],[x,y+2.52,z],.14,.06,7,BZ,o,1);
   for(const e of [-1,1]){tr([x+e*.33,y+2,z],[x+e*.45,y+1.6,z+.25],.09,.08,6,BZ);tr([x+e*.45,y+1.6,z+.25],[x+e*.2,y+1.45,z+.55],.08,.07,6,BZ)}}
  // jezy: betonová přelivná hrana, šikmý skluz s bílou pěnou a zčeřená voda pod ním
  const CO=C('#8c897f'),FO=C('#dfe7e6'),F2=C('#a9b8b5');
  for(const [x0,z0,x1,z1,nx,nz] of JEZY){if(x0<DEM.x0+20)continue;const L=Math.hypot(x1-x0,z1-z0),n=Math.max(3,Math.round(L/.6)),Y=(x,z)=>H(x,z)-2.05-DEEP(x,z),ym=Math.min(Y((x0+x1)/2,(z0+z1)/2),Y((x0+x1)/2+nx*8,(z0+z1)/2+nz*8)),yt=ym+.6;
    const at=(t,d)=>[x0+(x1-x0)*t+nx*d,z0+(z1-z0)*t+nz*d],q=(o2,a,b,c,d,col)=>{tri3(o2,a,b,c,col);tri3(o2,a,c,d,col);tri3(o2,a,c,b,col);tri3(o2,a,d,c,col)};
    const p3=(t,d,y)=>{const [a,b]=at(t,d);return [a,y,b]};
    q(o,p3(0,-.9,yt),p3(1,-.9,yt),p3(1,.1,yt),p3(0,.1,yt),CO);q(o,p3(0,-.9,ym-1),p3(1,-.9,ym-1),p3(1,-.9,yt),p3(0,-.9,yt),CO);
    for(let k=0;k<n;k++){const a=k/n,b=(k+1)/n,j=rnd(k*3.7+x0),c=FO.clone().multiplyScalar(.82+.18*j);q(w,p3(a,.05,yt+.03),p3(b,.05,yt+.03),p3(b,1.9,ym+.04),p3(a,1.9,ym+.04),c);
}
    // zčeřená voda pod jezem: jemná pěna s průhledností, po proudu řídne
    const m=Math.ceil(L/3);for(let k=0;k<m;k++){const a=k/m,b=(k+1)/m,V=[[a,1.7,0],[b,1.7,0],[b,9.5,1],[a,9.5,1]];for(const e of [0,1,2,0,2,3,0,2,1,0,3,2]){const [t,d,v]=V[e];fp.p.push(...p3(t,d,ym+.05));fp.n.push(0,1,0);fp.u.push(t*L/8,1-v)}}}
  // ---- teplárna: potrubní mosty ----
  const PI=C('#c9ccca'),PR=C('#c98a7c'),RD=C('#a8483a'),BL=C('#8db4d4'),BR=C('#7d4c3e');
  const cesta=(P,ofs,r,col)=>{const N=P.map((p,k)=>{let x=0,z=0;for(const [a,b] of [[k-1,k],[k,k+1]]){if(!P[a]||!P[b])continue;const l=Math.hypot(P[b][0]-P[a][0],P[b][1]-P[a][1])||1;x-=(P[b][1]-P[a][1])/l;z+=(P[b][0]-P[a][0])/l}const l=Math.hypot(x,z)||1;return [x/l,z/l]});
      for(const f of ofs){const Q=P.map((p,k)=>[p[0]+N[k][0]*f,p[2],p[1]+N[k][1]*f]);for(let k=0;k+1<Q.length;k++)tr(Q[k],Q[k+1],r,r,8,col)}},
    most=(a,b,w,h,col,st=3)=>{const L=Math.hypot(b[0]-a[0],b[1]-a[1]),nx=-(b[1]-a[1])/L*w/2,nz=(b[0]-a[0])/L*w/2,n=Math.max(2,Math.round(L/st)),P=(t,s,u)=>[a[0]+(b[0]-a[0])*t+nx*s,a[2]+(b[2]-a[2])*t-u*h,a[1]+(b[1]-a[1])*t+nz*s];
      for(const s of [-1,1])for(const u of [0,1])tr(P(0,s,u),P(1,s,u),.13,.13,4,col);
      for(let k=0;k<=n;k++){const t=k/n;for(const s of [-1,1]){tr(P(t,s,0),P(t,s,1),.07,.07,4,col);if(k<n)tr(P(t,s,k%2),P((k+1)/n,s,1-k%2),.06,.06,4,col)}tr(P(t,-1,0),P(t,1,0),.08,.08,4,col);tr(P(t,-1,1),P(t,1,1),.08,.08,4,col)}},
    noha=(x,z,y,w,ang,col)=>{const c=Math.cos(ang)*w/2,s=Math.sin(ang)*w/2;for(const e of [-1,1])tr([x+c*e,H(x+c*e,z+s*e)-.4,z+s*e],[x+c*e,y,z+s*e],.16,.13,6,col);tr([x-c,y,z-s],[x+c,y,z+s],.12,.12,4,col)};
  {
   // červený most přes Dřevnici z kotelny do strojovny, uprostřed věž s kompenzátorem
   const A=[[-897.5,-32.5,3.2],[-887.5,-9.2,3.2],[-866.7,38.3,3.2]];most(A[0],A[1],4.4,2.2,RD);most(A[1],A[2],4.4,2.2,RD);cesta(A.map(p=>[p[0],p[1],p[2]+.45]),[-1.5,-.6,.4,1.4],.32,PR);
   for(const [dx,dz] of [[-3.6,-3.6],[3.6,-3.6],[3.6,3.6],[-3.6,3.6]]){const x=-886.8+dx,z=-7.5+dz;tr([x,H(x,z)-.5,z],[x,3.6,z],.2,.17,4,RD)}
   for(const y of [-7,-2,3.2])for(let k=0;k<4;k++){const K=[[-3.6,-3.6],[3.6,-3.6],[3.6,3.6],[-3.6,3.6]],p=K[k],q=K[(k+1)%4];tr([-886.8+p[0],y,-7.5+p[1]],[-886.8+q[0],y,-7.5+q[1]],.1,.1,4,RD);if(y<3)tr([-886.8+p[0],y,-7.5+p[1]],[-886.8+q[0],y+5,-7.5+q[1]],.07,.07,4,RD)}
   for(const e of [-1,1])cesta([[-889.3,-13.4,3.95],[-889.3+e*5.1,-11.2+(-e)*2,3.95],[-886.3+e*5.1,-4.2-e*2,3.95],[-885.3,-4,3.95]],[0],.32,PR);
   // bíločervený lem a červené světlíky kotelny
   const KO0=D.b[1203][4][0],KO=[-870.1,-71.6,-861.7,-50.5,-898.6,-36.3,-899.7,-38.9,-903.2,-37.5,-905.6,-36.5,-904.6,-33.9,-937.4,-21.2,-947.6,-47.5],yk=(()=>{const b=blds[1203];if(!b)return NaN;let m=1e9;for(let j=0;j<KO0.length;j+=2)m=Math.min(m,H(KO0[j],KO0[j+1]));return m+b.h})();
   // modrobílý most u jezu
   const B=[[-941.7,-26.7,-1.4],[-970,-14.2,-1.6],[-970,3.3,-1.8],[-986.6,5,-5.2],[-986,56.7,-5.2]];cesta(B,[-1.1,.1,1.2],.5,PI);most([-984.2,5,-5.6],[-983.4,42.5,-5.6],2.4,2.6,BL);most([-988.6,5,-5.6],[-987.9,42.5,-5.6],2.4,2.6,C('#c4c7c6'));
   for(const [x,z,y] of [[-956,-20.4,-2.1],[-970,-6,-2.2],[-986.3,4.6,-8.2],[-985.6,43.5,-8.2],[-985.5,55,-5.7]])noha(x,z,y,4.6,Math.abs(z+13)<9?1:0,ST);
   // hnědá lávka s potrubím podél jižního břehu a příčná přes řeku
   const D3=[[-1020,44.2,-7.6],[-996.7,42.5,-7.6],[-982.5,38.3,-7.6],[-940,39.2,-7.6],[-903.3,32.5,-7.6],[-881.7,25.8,-7.6]];for(let k=0;k+1<D3.length;k++){most(D3[k],D3[k+1],1.5,1.2,BR);const L=Math.hypot(D3[k+1][0]-D3[k][0],D3[k+1][1]-D3[k][1]),n=Math.max(1,Math.round(L/16));for(let j=0;j<n;j++){const t=(j+.5)/n;noha(D3[k][0]+(D3[k+1][0]-D3[k][0])*t,D3[k][1]+(D3[k+1][1]-D3[k][1])*t,-8.8,1.5,Math.PI/2-Math.atan2(0,1),BR)}}cesta(D3.map(p=>[p[0],p[1],p[2]-.6]),[-.35,.35],.2,PI);
   most([-1015,4,-8],[-1015,43,-7.8],1.7,1.7,BR);
   // horkovod (ZABAGED) kolem chladicí věže a přes řeku
   const T3=[[-946.2,-55.6,-1],[-959.9,-88.4,-8.4],[-851.5,-128.8,-8.8],[-848,-129.3,-8.8],[-830.8,-111.1,-8.6],[-791,-68.1,-8.2],[-791.9,-62,-8],[-757.4,-21.4,-6.2]];cesta(T3,[-.6,.6],.42,PI);most([-789,-58.6,-8.4],[-762,-26.8,-7],1.9,1.5,ST);
   for(let k=1;k+2<T3.length;k++){const a=T3[k],b=T3[k+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.floor(L/12);for(let j=1;j<=n;j++){const t=j/(n+1);noha(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t-.5,2.2,Math.atan2(b[1]-a[1],b[0]-a[0])+Math.PI/2,ST)}}
   // kouřovod u komína
   const F3=[[-970,77,2.2],[-950,71.7,2.2],[-936.7,65.8,2.2],[-923.3,86.7,2.2],[-896.7,73.3,2.2]];cesta(F3,[0],1.25,C('#a9adac'));for(const [x,z] of [[-961,74.6],[-943,68.6],[-930,76]])noha(x,z,1,3,.4,ST);
   if(yk===yk){for(let j=0;j+3<KO.length;j+=2){const k=j+2;tr([KO[j],yk+.25,KO[j+1]],[KO[k],yk+.25,KO[k+1]],.55,.55,4,RED)}
     for(const [x,z] of [[-932,-30.5],[-915,-37],[-892.5,-47],[-870.5,-55.5]])bx(x,yk-.2,yk+1.5,z,2.1,11,.36,RED)}}
  const me=mesh(o.p,o.n,o.c,null,new T.MeshLambertMaterial({vertexColors:true}));me.castShadow=me.receiveShadow=true;scene.add(me);
  const mw=mesh(w.p,w.n,w.c,null,new T.MeshLambertMaterial({vertexColors:true}));mw.receiveShadow=true;scene.add(mw);
  if(fp.p.length){const tx=cvTex(256,256,(g,W,h)=>{g.clearRect(0,0,W,h);for(let k=0;k<900;k++){const y=Math.pow(rnd(k*1.37),1.9)*h,x=rnd(k*2.71+5)*W,f=1-y/h,r=.8+rnd(k*3.1)*2.4;g.fillStyle=`rgba(${205+rnd(k)*40|0},${215+rnd(k)*35|0},${212+rnd(k)*35|0},${(.12+.6*f*f).toFixed(2)})`;g.fillRect(x,y,r*(1+f),r*(1.5+rnd(k*7.7)*3))}}),
    ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(fp.p,3));ge.setAttribute('normal',new T.Float32BufferAttribute(fp.n,3));ge.setAttribute('uv',new T.Float32BufferAttribute(fp.u,2));tx.wrapS=T.RepeatWrapping;tx.wrapT=T.ClampToEdgeWrapping;
    const mf=new T.Mesh(ge,new T.MeshLambertMaterial({map:tx,transparent:true,depthWrite:false}));mf.receiveShadow=true;scene.add(mf)}}
