# r87: čerpací stanice (uživatel 30. 12. 2026: „Tady má být benzinka“) – popis v cerp/spec.json
import json as _j
_c=_j.dumps(_j.load(open('cerp/spec.json')),ensure_ascii=False,separators=(',',':'))
r98("function dily108(){","/* ---------- čerpací stanice ---------- */\nconst CERPY="+_c+""";
const CSH=new Map();
// najde budovy podle polohy a udělá z nich střechu na sloupech (VPR) nebo prosklenou prodejnu (CSH); čísla ostatních budov se nemění
function cerpDily(){let n=0;for(const S of CERPY){let i=-1;
  if(S.b)D.b.forEach((b,k)=>{const o=i<0&&b&&b[1]!==99&&(VPR[k]?VPR[k].r:b[4]&&b[4][0]);if(!o)return;let x=0,z=0;for(let j=0;j<o.length;j+=2){x+=o[j];z+=o[j+1]}if(Math.hypot(x/o.length*2-S.b[0],z/o.length*2-S.b[1])<1.2)i=k});
  else{const e=[4,0,'roof',null,null,0,0,'plain'];e[4]=[S.r];i=D.b.length;D.b.push(e)}
  if(i<0){console.log('čerpací stanice nenalezena',S.n,S.b);continue}
  S.i=i;
  const b=D.b[i];b[3]=S.n;b[1]=0;if(!S.vy){SPL.set(i,{t:1,y:S.y,k:0});CST.add(i)}n++;
  if(S.s)CSH.set(i,S);else{b[2]='roof';b[4]=[S.r];VPR[i]={r:S.r,p:[0,0,S.y],c:S.c,f:1,cs:S}}}
  console.log('čerpací stanice',n)}
function dily108(){""")
r98("if(i===-108)STENA.set(j,'#b9d3c0')}dily108();","if(i===-108)STENA.set(j,'#b9d3c0')}dily108();cerpDily();")
r98("st=VPR[i]?'velpr':FX?'house':S.st;","st=VPR[i]?VPR[i].cs?'cerpst':'velpr':CSH.has(i)?'cerpsh':FX?'house':S.st;")
r98("  for(const k in VPR)if(D.b[k]&&/shelter|roof/","""  // čerpací stanice: díly
  for(const S of CERPY)if(S.vy&&S.i&&VPR[S.i]){S.y=H0(S.r[0],S.r[1])+S.vy;VPR[S.i].p[2]=S.y;D.b[S.i][0]=S.vy}
  const CQ=(oo,i,a,b,c,d,k,h)=>{tri(oo,i,a,b,c,k,h);tri(oo,i,a,c,d,k,h)},cG=(x,z)=>H(x,z)+.2,DG=Math.PI/180;
  const CB=(t,i,x,z,a,hl,hw,y0,y1,k,top,sp)=>{const oo=buf(t,'lak'),c=Math.cos(a),s=Math.sin(a),P=[[-hl,-hw],[hl,-hw],[hl,hw],[-hl,hw]].map(([u,v])=>[x+u*c-v*s,z+u*s+v*c]);
    for(let j=0;j<4;j++){const A=P[j],B2=P[(j+1)%4];CQ(oo,i,[A[0],y0,A[1]],[B2[0],y0,B2[1]],[B2[0],y1,B2[1]],[A[0],y1,A[1]],k,[(A[0]+B2[0])/2-x,0,(A[1]+B2[1])/2-z])}
    CQ(oo,i,...P.map(q=>[q[0],y1,q[1]]),top||k,[0,1,0]);if(sp)CQ(oo,i,...P.map(q=>[q[0],y0,q[1]]),k,[0,-1,0])};
  const cPoly=(oo,i,r,Y,k,up)=>{const V=[];for(let j=0;j<r.length;j+=2)V.push(new T.Vector2(r[j],r[j+1]));for(const [a,b,c] of T.ShapeUtils.triangulateShape(V,[]))tri(oo,i,...[a,b,c].map(q=>[V[q].x,typeof Y==='function'?Y(V[q].x,V[q].y):Y,V[q].y]),k,[0,up,0])};
  const cIn=(r,d)=>{const P=[];for(let j=0;j<r.length;j+=2)P.push([r[j],r[j+1]]);const sg=Math.sign(area(r));return offRing(P,sg,d).flat()};
  // lem střechy nebo pás nad výlohou: vodorovné barevné pruhy a horní hrana
  const cLem=(t,i,r,y0,y1,L)=>{const oo=buf(t,'lak'),n=r.length,sg=Math.sign(area(r));for(const [a,b,k] of L)for(let j=0;j<n;j+=2){const e=(j+2)%n,A=y0+(y1-y0)*a,B2=y0+(y1-y0)*b;CQ(oo,i,[r[j],A,r[j+1]],[r[e],A,r[e+1]],[r[e],B2,r[e+1]],[r[j],B2,r[j+1]],C(k),[(r[e+1]-r[j+1])*sg,0,-(r[e]-r[j])*sg])}};
  const cTxt=(r,x,z,y,hm,txt,col)=>{let bd=1e9,e=null;const n=r.length;for(let j=0;j<n;j+=2){const a=[r[j],r[j+1]],b=[r[(j+2)%n],r[(j+3)%n]],d=segD([...a,...b],x,z);if(d<bd){bd=d;e=[a,b]}}if(!e)return;
    const [a,b]=e,L=Math.hypot(b[0]-a[0],b[1]-a[1])||1,ux=(b[0]-a[0])/L,uz=(b[1]-a[1])/L,s=(x-a[0])*ux+(z-a[1])*uz,w=Math.min(s,L-s,3.2),px=a[0]+ux*s,pz=a[1]+uz*s,q=(u,v)=>[px+ux*u-uz*v,pz+uz*u+ux*v],m=mrect([...q(-w,-.02),...q(w,-.02),...q(w,.02),...q(-w,.02)]);if(m)signs.push({m,y:y-.4,txt,col,wall:1,hm})};
  // ostrůvek: obrubník, výdejní stojany s hadicemi, sloupy střechy, ochranné oblouky
  const cOstr=(t,i,S,[x,z,ang,len,np],Yp)=>{const a=ang*DG,c=Math.cos(a),s=Math.sin(a),W=(u,v)=>[x+u*c-v*s,z+u*s+v*c],g=Math.max(cG(x,z),cG(...W(-len/2,0)),cG(...W(len/2,0)))+.17,h=len/2,wv=.62,oo=buf(t,'plain'),KK=C('#bdb9b0'),PC=C(S.pc||'#8b8f92'),ko=(u,v,hl,hw,y0,y1,k,top,sp)=>CB(t,i,...W(u,v),a,hl,hw,g+y0,g+y1,k,top,sp);
    const r=[[-h,-.3],[-h+.32,-wv],[h-.32,-wv],[h,-.3],[h,.3],[h-.32,wv],[-h+.32,wv],[-h,.3]].flatMap(q=>W(...q));ringWalls(t,i,[r],g-.9,g,KK,'plain');cPoly(oo,i,r,g,C('#c9c5bc'),1);
    const CK=C(S.k||'#d3d5d4'),us=len>5?[-h+.8,h-.8]:[h-.7];
    if(Yp)for(const u of us)for(const d of S.dbl?[-.3,.3]:[0]){const [px,pz]=W(u+d,0);CB(t,i,px,pz,a,S.dbl?.11:.16,S.dbl?.11:.16,g-.1,Yp,CK)}
    if(S.ms&&Yp){ko(0,0,h-.1,.8,2.75,2.95,C(S.ms[0]),null,1);ko(0,0,h-.1,.8,2.95,3.12,C(S.ms[1]))}
    for(let q=0;q<np;q++){const u=(q-(np-1)/2)*Math.min(3.4,(len-2.6)/Math.max(1,np-1)),BO=C('#e7e8e6'),DK=C('#23272b');
      ko(u,0,.52,.27,0,.12,C('#6b6f72'));ko(u,0,.48,.24,.12,1.95,BO);ko(u,0,.55,.3,1.95,2.2,PC,null,1);
      for(const sd of [-1,1]){ko(u-.12,sd*.245,.3,.012,1.38,1.78,DK);ko(u+.32,sd*.245,.09,.012,1.42,1.62,C('#3d4b57'));ko(u,sd*.245,.44,.012,.55,1.22,C('#3a3e42'));
        [['#2f8a3c',-.33],['#2f8a3c',-.11],['#1b1c1e',.11],['#1b1c1e',.33]].forEach(([k,e])=>{ko(u+e,sd*.29,.05,.05,.78,1.06,C(k));ko(u+e,sd*.32,.025,.03,.62,.8,DK)});
        for(const e of [-.53,.53]){ko(u+e,sd*.17,.022,.022,.35,1.9,DK)}}}
    // oblouky proti nárazu a koš s kbelíkem
    if(np)for(const e of [-1,1]){for(const v of [-.36,.36])ko(e*(h-.18),v,.035,.035,0,.72,PC);ko(e*(h-.18),0,.035,.395,.68,.75,PC,null,1)}
    if(len>5)ko(us[0]+.45,.2,.17,.17,0,.85,C('#5b6063'),C('#2c2f31'))};
  // ležatá nádrž na plyn
  const cNadrz=(t,i,[x,z,ang,len,R,k])=>{const oo=buf(t,'lak'),a=ang*DG,c=Math.cos(a),s=Math.sin(a),g=H(x,z),y=g+.55+R,K=C(k),N=14,pt=(u,rr,e)=>{const v=Math.cos(e)*rr;return[x+u*c-v*s,y+Math.sin(e)*rr,z+u*s+v*c]},h=len/2-R*.55,PR=[[-len/2,.02],[-len/2+R*.12,R*.55],[-len/2+R*.32,R*.87],[-h,R],[h,R],[len/2-R*.32,R*.87],[len/2-R*.12,R*.55],[len/2,.02]];
    for(let q=0;q+1<PR.length;q++)for(let e=0;e<N;e++){const e0=e/N*6.2832,e1=(e+1)/N*6.2832,A=pt(PR[q][0],PR[q][1],e0),B2=pt(PR[q+1][0],PR[q+1][1],e0),C3=pt(PR[q+1][0],PR[q+1][1],e1),D3=pt(PR[q][0],PR[q][1],e1),m=(e0+e1)/2,f=(PR[q][0]+PR[q+1][0])/2/len*(PR[q][1]===PR[q+1][1]?0:2.4),v=Math.cos(m);CQ(oo,i,A,B2,C3,D3,K,[f*c-v*s,Math.sin(m),f*s+v*c])}
    for(const u of [-len*.28,len*.28])CB(t,i,x+u*c,z+u*s,a,.12,R*.8,g-.3,y-R*.55,C('#8d918f'));CB(t,i,x,z,a,.28,.2,y+R-.05,y+R+.2,C('#9a9f9d'))};
  const cStrecha=(t,i,V,o)=>{const S=V.cs,oo=buf(t,'lak'),Y=S.y,F=S.F,rin=cIn(o,.16),LE=C(S.lf[S.lf.length-1][2]),Yp=Y-F+.06;
    if(S.gl){const m=mrect(o);for(const [a,b,c] of T.ShapeUtils.triangulateShape(o.reduce((q,v,j)=>(j%2?q[q.length-1].y=v:q.push(new T.Vector2(v,0)),q),[]),[]))SHGL.push(...[a,b,c].flatMap(q=>[o[2*q],Y,o[2*q+1]]));
      const al=m.a1-m.a0>=m.b1-m.b0,A0=al?m.a0:m.b0,A1=al?m.a1:m.b1,B0=al?m.b0:m.a0,B1=al?m.b1:m.a1,n=Math.round((A1-A0)/1.1);for(let q=0;q<=n;q++){const s0=A0+(A1-A0)*q/n,p=al?rpt(m,s0,(B0+B1)/2):rpt(m,(B0+B1)/2,s0);CB(t,i,p[0],p[1],al?Math.atan2(m.ux,-m.uz):Math.atan2(m.uz,m.ux),(B1-B0)/2,.05,Y-.16,Y-.03,LE,null,1)}
      for(const f of [.02,.98]){const s0=B0+(B1-B0)*f,p=al?rpt(m,(A0+A1)/2,s0):rpt(m,s0,(A0+A1)/2);CB(t,i,p[0],p[1],al?Math.atan2(m.uz,m.ux):Math.atan2(m.ux,-m.uz),(A1-A0)/2,.07,Y-.2,Y,LE,null,1)}}
    else{cLem(t,i,o,Y-F,Y+.06,S.lf);
      // horní hrana lemu, zapuštěná střecha a světlý podhled
      const n=o.length;for(let j=0;j<n;j+=2){const e=(j+2)%n;CQ(oo,i,[o[j],Y+.06,o[j+1]],[o[e],Y+.06,o[e+1]],[rin[e],Y+.06,rin[e+1]],[rin[j],Y+.06,rin[j+1]],LE,[0,1,0]);
        CQ(oo,i,[rin[j],Y-.1,rin[j+1]],[rin[e],Y-.1,rin[e+1]],[rin[e],Y+.06,rin[e+1]],[rin[j],Y+.06,rin[j+1]],C('#a5a6a4'),[rin[j]-o[j]+rin[e]-o[e],0,rin[j+1]-o[j+1]+rin[e+1]-o[e+1]])}
      cPoly(oo,i,rin,Y-.1,C(V.c),1);cPoly(oo,i,o,Yp-.04,C('#e4e5e2'),-1)}
    for(const [x0,z0,x1,z1,w,k] of S.pr||[]){const L=Math.hypot(x1-x0,z1-z0),ux=(x1-x0)/L*w/2,uz=(z1-z0)/L*w/2,y=Y-.07;CQ(oo,i,[x0-uz,y,z0+ux],[x1-uz,y,z1+ux],[x1+uz,y,z1-ux],[x0+uz,y,z0-ux],C(k),[0,1,0])}
    if(S.ob){const [x0,z0,x1,z1,w,hh,k]=S.ob,L=Math.hypot(x1-x0,z1-z0),ux=(x1-x0)/L,uz=(z1-z0)/L,P=(u,e)=>{const v=-Math.cos(e)*w/2;return[x0+ux*u-uz*v,Y-.1+Math.sin(e)*hh,z0+uz*u+ux*v]},N=7,M=Math.round(L/1.2);
      for(let q=0;q<M;q++)for(let e=0;e<N;e++){const a=e/N*Math.PI,b=(e+1)/N*Math.PI,m=(a+b)/2;CQ(oo,i,P(L*q/M,a),P(L*(q+1)/M,a),P(L*(q+1)/M,b),P(L*q/M,b),C(q%2?k:'#cbc3b2'),[uz*Math.cos(m),Math.sin(m),-ux*Math.cos(m)])}
      for(const u of [0,L])for(let e=0;e<N;e++)tri(oo,i,P(u,e/N*Math.PI),P(u,(e+1)/N*Math.PI),[x0+ux*u,Y-.1,z0+uz*u],C('#8f8b80'),[ux*(u?1:-1),0,uz*(u?1:-1)])}
    for(const q of S.is||[])cOstr(t,i,S,q,Yp);
    if(!(S.is||[]).length){const m=mrect(o);for(const a of [m.a0+.3,m.a1-.3])for(const b of [m.b0+.3,m.b1-.3]){const [x,z]=rpt(m,a,b);CB(t,i,x,z,Math.atan2(m.uz,m.ux),.07,.07,H(x,z)-.3,Yp,C('#8f9496'))}}
    if(S.tx)for(const q of S.tx.slice(2))cTxt(o,q[0],q[1],Y-F+.06+(F-S.hm)/2,S.hm,S.tx[0],S.tx[1]);cDopl(t,i,S)};
  // totem, bedny, nádrže, stoly, plot kolem nádrží
  const cDopl=(t,i,S)=>{const oo=buf(t,'plain');for(const q of S.na||[])cNadrz(t,i,q);
    for(const [x,z,hl,hw,h,k,ang] of S.kr||[]){const g=H(x,z);CB(t,i,x,z,(ang||0)*DG,hl,hw,g-.2,g+h+.2,C(k))}
    for(const [x,z,ang,w,h,k,tx,tc] of S.tot||[]){const a=ang*DG,g=H(x,z)+.1,c=Math.cos(a),s=Math.sin(a);CB(t,i,x,z,a,w/2,.2,g-.5,g+h,C(k));if(!tx)continue;const th=Math.min(1.5,h*.2);if(k==='#55595c')CB(t,i,x,z,a,w/2+.02,.22,g+h-1.5,g+h+.02,C('#f1f1ee'));
      for(const sd of [-1,1])for(let q=0;q<5;q++){const y=g+h-th-.75-q*.62;if(y<g+1)break;const X=x-s*sd*.215,Z=z+c*sd*.215;CB(t,i,X,Z,a,w/2-.13,.012,y,y+.5,C('#22262a'))}
      const p=(u,v)=>[x+u*c-v*s,z+u*s+v*c],m=mrect([...p(-w*.8,-.17),...p(w*.8,-.17),...p(w*.8,.17),...p(-w*.8,.17)]);if(m){const q=Math.min(1,w*.55);signs.push({m,y:g+h-th*.5-.4-q/2,txt:tx,col:tc,wall:1,hm:q})}}
    for(const [x,z,ang] of S.st||[]){const a=ang*DG,g=H(x,z)+.35,c=Math.cos(a),s=Math.sin(a),W=C('#6b4a32');CB(t,i,x,z,a,.75,.38,g+.68,g+.75,W,null,1);for(const v of [-.68,.68])CB(t,i,x-v*s,z+v*c,a,.75,.14,g+.4,g+.46,W,null,1);for(const u of [-.55,.55])CB(t,i,x+u*c,z+u*s,a,.04,.68,g-.3,g+.42,W)}
    for(const r of S.pl||[]){const n=r.length,K=C('#8c9a90');for(let j=0;j<n;j+=2){const e=(j+2)%n,L=Math.hypot(r[e]-r[j],r[e+1]-r[j+1]),a=Math.atan2(r[e+1]-r[j+1],r[e]-r[j]),m=Math.ceil(L/2.4);for(let q=0;q<m;q++){const X=r[j]+(r[e]-r[j])*q/m,Z=r[j+1]+(r[e+1]-r[j+1])*q/m,g=H(X,Z),X2=r[j]+(r[e]-r[j])*(q+.5)/m,Z2=r[j+1]+(r[e+1]-r[j+1])*(q+.5)/m;CB(t,i,X,Z,a,.03,.03,g-.2,g+1.75,K);for(const y of [.12,.45,.78,1.1,1.42,1.7])CB(t,i,X2,Z2,a,L/m/2,.012,g+y,g+y+.025,K,null,1)}}}};
  // prodejna: soklík, výlohy na straně ke stojanům, barevný pás, vrata myčky
  const cProdej=(t,i,S,yb)=>{const oo=buf(t,'plain');for(const p of S.s){const r=p.r,n=r.length,sg=Math.sign(area(r)),Yr=p.y,WC=C(p.c),hr=p.hr,ya=Yr-(hr?.95:.6),yh=Yr+(hr?-.25:.22);
      const hY=hr&&((x,z)=>{const [x0,z0,x1,z1,y,k]=hr,L=Math.hypot(x1-x0,z1-z0);return y-k*Math.abs(((x-x0)*(z1-z0)-(z-z0)*(x1-x0))/L)});
      let gm=0;for(let j=0;j<n;j+=2)gm+=cG(r[j],r[j+1])/(n/2);
      for(let j=0;j<n;j+=2){const e=(j+2)%n;let ax=r[j],az=r[j+1],bx=r[e],bz=r[e+1];if(sg>0){[ax,bx]=[bx,ax];[az,bz]=[bz,az]}const L=Math.hypot(bx-ax,bz-az);if(L<.05)continue;const ux=(bx-ax)/L,uz=(bz-az)/L,nx=-uz,nz=ux,mx=(ax+bx)/2,mz=(az+bz)/2;
        const P=(s,d)=>[ax+ux*s+nx*d,az+uz*s+nz*d],Q=(s0,s1,y0,y1,d,k)=>{const A=P(s0,d),B2=P(s1,d);CQ(oo,i,[A[0],y0,A[1]],[B2[0],y0,B2[1]],[B2[0],y1,B2[1]],[A[0],y1,A[1]],C(k),[nx,0,nz])},
          BX=(s0,s1,y0,y1,d0,d1,k)=>{const [X,Z]=P((s0+s1)/2,(d0+d1)/2);CB(t,i,X,Z,Math.atan2(uz,ux),(s1-s0)/2,(d1-d0)/2,y0,y1,C(k),null,1)};
        const vn=S.s.some(q=>q!==p&&inRing(q.r,...P(L/2,.4)));   // vnitřní dělicí stěna
        wall(oo,i,ax,az,bx,bz,yb,gm+.15,C('#85817a'),0,0,0,0);
        if(hr){const K=[0,L],d0=(q=>{const a=P(0,0),b=P(L,0),[x0,z0,x1,z1]=hr,f=w=>(w[0]-x0)*(z1-z0)-(w[1]-z0)*(x1-x0),fa=f(a),fb=f(b);return fa*fb<0?L*fa/(fa-fb):null})();if(d0!==null)K.splice(1,0,d0);
          for(let q=0;q+1<K.length;q++){const A=P(K[q],0),B2=P(K[q+1],0);CQ(oo,i,[A[0],gm+.15,A[1]],[B2[0],gm+.15,B2[1]],[B2[0],hY(...B2),B2[1]],[A[0],hY(...A),A[1]],WC,[nx,0,nz])}}
        else wall(oo,i,ax,az,bx,bz,gm+.15,Yr+.2,WC,0,0,0,0);
        if(vn)continue;const near=(()=>{let d=1e9;const c=S.can;if(inRing(c,mx+nx*.8,mz+nz*.8))return 0;for(let q=0;q<c.length;q+=2)d=Math.min(d,segD([c[q],c[q+1],c[(q+2)%c.length],c[(q+3)%c.length]],mx,mz));return d})();
        // barevný pás nad výlohami
        if(!hr)for(const [a,b,k] of S.lf)BX(-.02,L+.02,ya+(yh-ya)*a,ya+(yh-ya)*b,.02,.1,k);
        const gy=gm+.02,front=near<2.6&&L>3.5;
        if(p.v&&p.v.includes(j/2)){const w=Math.min(3.6,L-1),s0=(L-w)/2;Q(s0-.18,s0+w+.18,gy,gy+3.5,.03,'#c9ccca');Q(s0,s0+w,gy,gy+3.3,.05,'#aab4ba');for(let y=.4;y<3.2;y+=.42)Q(s0,s0+w,gy+y,gy+y+.03,.06,'#7e888e');Q(s0+.3,s0+w-.3,gy+1.35,gy+2,.07,'#46525b');if(p.vt){const m=mrect([...P(s0-.2,.11),...P(s0+w+.2,.11),...P(s0+w+.2,.13),...P(s0-.2,.13)]);if(m)signs.push({m,y:ya-.04-.4,txt:p.vt,col:'#ffffff',wall:1,hm:.9})}}
        else if(front){const gf=p.gf,gz=gf&&Math.hypot(ax-gf[0],az-gf[1])<1,G0=gf&&!gz?L-gf[2]:.4,G1=gz?gf[2]:L-.4,h1=Math.min(2.75,ya-gy-.1),m=Math.max(2,Math.round((G1-G0)/1.7)),w=(G1-G0)/m,dv=Math.floor(m/2);wall(buf(t,'glass'),i,...P(G0,.05),...P(G1,.05),gy+.2,gy+h1,C('#5c6a72'),0,m,0,1);
          for(let q=0;q<=m;q++)BX(G0+w*q-.035,G0+w*q+.035,gy+.2,gy+h1,.03,.12,'#4a4f53');BX(G0-.04,G1+.04,gy+.14,gy+.22,.02,.13,'#4a4f53');BX(G0-.04,G1+.04,gy+h1-.05,gy+h1+.06,.02,.13,'#4a4f53');BX(G0,G1,gy+2.12,gy+2.18,.03,.1,'#4a4f53');
          const s0=G0+w*dv;BX(s0+w/2-.03,s0+w/2+.03,gy+.05,gy+2.15,.06,.14,'#34383b');Q(s0+w/2-.16,s0+w/2-.1,gy+.9,gy+1.3,.16,'#c9ccce');Q(s0+w/2+.1,s0+w/2+.16,gy+.9,gy+1.3,.16,'#c9ccce');BX(s0-.1,s0+w+.1,gy-.05,gy+.03,.05,1.1,'#55585a');}
        else if(L>3.6&&!p.ow){const m=Math.max(1,Math.floor(L/4.2));for(let q=0;q<m;q++){const c=L*(q+.5)/m;if(q===(m>>1)&&!hr){BX(c-.52,c+.52,gy,gy+2.1,.01,.05,'#8b9196');BX(c+.3,c+.38,gy+.98,gy+1.04,.05,.1,'#2d3033')}else{BX(c-.62,c+.62,gy+1.55,gy+2.3,.01,.05,'#d9dad7');wall(buf(t,'glass'),i,...P(c-.55,.06),...P(c+.55,.06),gy+1.62,gy+2.23,C('#5c6a72'),0,1,0,1)}}}
        if(hr)for(const [a,b,k] of S.lf)BX(-.02,L+.02,gy+2.95+.5*a,gy+2.95+.5*b,.02,.12,k);
        for(const w of p.ow||[]){if(segD([ax,az,bx,bz],(w[0]+w[2])/2,(w[1]+w[3])/2)>.3)continue;let a=(w[0]-ax)*ux+(w[1]-az)*uz,b=(w[2]-ax)*ux+(w[3]-az)*uz;if(a>b)[a,b]=[b,a];BX(a-.07,b+.07,gm+w[4]-.07,gm+w[5]+.07,.01,.05,'#e6e7e4');wall(buf(t,'glass'),i,...P(a,.06),...P(b,.06),gm+w[4],gm+w[5],C('#5c6a72'),0,1,0,1);if(b-a>1.2)BX((a+b)/2-.04,(a+b)/2+.04,gm+w[4],gm+w[5],.05,.09,'#e6e7e4')}
        if(p.tx){const [tx,q]=p.tx;if(segD([ax,az,bx,bz],q[0],q[1])<.8)cTxt([ax+nx*.12,az+nz*.12,bx+nx*.12,bz+nz*.12],...[q[0],q[1]],ya-.09,1,tx,'#ffffff')}}
      if(hr){// sedlová plechová střecha podle laseru
        const [x0,z0,x1,z1,,k]=hr,L=Math.hypot(x1-x0,z1-z0),dx=(x1-x0)/L,dz=(z1-z0)/L,big=cIn(r,-.35),f=(x,z)=>(x-x0)*dz-(z-z0)*dx;
        for(const s of [1,-1]){const O2=[];for(let j=0;j<n;j+=2){const a=[big[j],big[j+1]],b=[big[(j+2)%n],big[(j+3)%n]],fa=f(...a)*s,fb=f(...b)*s;if(fa>=0)O2.push(...a);if(fa*fb<0){const q=fa/(fa-fb);O2.push(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q)}}
          if(O2.length<6)continue;cPoly(oo,i,O2,(x,z)=>hY(x,z)+.06,C(p.rf),1);cPoly(oo,i,O2,(x,z)=>hY(x,z)-.08,C('#6d6f71'),-1);
          for(let j=0;j<O2.length;j+=2){const e=(j+2)%O2.length,A=[O2[j],O2[j+1]],B2=[O2[e],O2[e+1]];if(Math.abs(f(...A))<.02&&Math.abs(f(...B2))<.02)continue;const yA=hY(...A),yB=hY(...B2);for(const h of [1,-1])CQ(oo,i,[A[0],yA-.2,A[1]],[B2[0],yB-.2,B2[1]],[B2[0],yB+.06,B2[1]],[A[0],yA+.06,A[1]],C('#8f9294'),[(B2[1]-A[1])*h,0,-(B2[0]-A[0])*h])}}
        CB(t,i,(x0+x1)/2-4*dx,(z0+z1)/2-4*dz,Math.atan2(dz,dx),.45,.35,hY((x0+x1)/2,(z0+z1)/2)-.5,hY((x0+x1)/2,(z0+z1)/2)+.75,C('#a9a294'))}
      else roofPoly(oo,i,[r],Yr,C(p.rf))}
    cDopl(t,i,S)};
  for(const k in VPR)if(D.b[k]&&/shelter|roof/""")
r98("    }else if(st==='velpr'){","    }else if(st==='cerpst'){cStrecha(t,i,VPR[i],o)\n    }else if(st==='cerpsh'){cProdej(t,i,CSH.get(i),yb)\n    }else if(st==='velpr'){")

r98("grainify(new T.MeshLambertMaterial({vertexColors:true}),'gplain',.28);","grainify(new T.MeshLambertMaterial({vertexColors:true}),'gplain',.28);\nMATS.lak=grainify(new T.MeshLambertMaterial({vertexColors:true}),'glak',.05);   // hladký lak: lemy střech, totemy, stojany")
# ORLEN Okružní: dlážděný ostrůvek s keřem mezi stanicí a řadou aut (ortofoto)
def _q(P):return [round(v,2) for a,b in P for v in(-40+a/25,-1145+b/25)]
_A=_q([(235,905),(262,878),(300,866),(350,872),(600,945),(870,1040),(890,1060),(1040,1125),(1078,1150),(1080,1215),(1050,1215),(1020,1172),(940,1150),(850,1110),(640,1035),(430,985),(330,960),(290,935),(232,930)])
_B=_q([(893,1003),(1120,1068),(1085,1215),(1078,1150),(1040,1125),(890,1060)])
_K=_q([(235,937),(290,942),(325,968),(318,1055),(285,1072),(243,1030),(228,985)])
_T=_q([(905,1285),(925,1170),(1035,1198),(1055,1228),(1000,1298)])
PLO=(_A,_B,_K,_T)
r98("  if(SIR){const G5='#4c5c31';","  if(SIR){(SIR.pl=SIR.pl||[]).push(['#b9a98f',%s],['#aaa294',%s]);(SIR.pi=SIR.pi||[]).push([3,%s],[1,%s]);const G5='#4c5c31';"%tuple(_j.dumps(v,separators=(',',':')) for v in PLO))
# noc: svítidla pod zastřešením (panely v podhledu, světlo na stojanech a dlažbě)
r98("  const glow=glowMesh(n,'#ffc880',2.2,2.6,9000);","""  {const V=[];for(const k in VPR){const S=VPR[k].cs;if(!S||S.gl)continue;const y=S.y-S.F-.015;for(const [x,z,ang,len] of S.is||[]){const a=ang*Math.PI/180,c=Math.cos(a),s=Math.sin(a);gp.push(x,y-1.1,z);
      for(const u of [-len*.28,len*.28])for(const v of [-1.5,1.5]){const q=(p,w)=>[x+(u+p)*c-(v+w)*s,y,z+(u+p)*s+(v+w)*c],A=q(-.6,-.22),B=q(.6,-.22),C2=q(.6,.22),D2=q(-.6,.22);V.push(...A,...B,...C2,...A,...C2,...D2)}}}
    if(V.length){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(V,3));const o=bulbM.clone();o.side=T.DoubleSide;const me=new T.Mesh(g,o);LAMPS_C=o;scene.add(me)}}
  const glow=glowMesh(n,'#ffc880',2.2,2.6,9000);""")
r98("M.compose(new T.Vector3(hx,H(hx,hz)+.32,hz),Q,","M.compose(new T.Vector3(hx,H(hx,hz)+.44,hz),Q,")   # světlo lampy i na vozovce (ta je .38 nad terénem), ne jen vedle ní
r98("const LMV=new T.Vector3();","let LAMPS_C=null;const LMV=new T.Vector3();")
r98("  L.bulbM.color.set('#5a5c5e').lerp(","  if(LAMPS_C)LAMPS_C.color.set('#d9dad6').lerp(new T.Color('#fff6e2').multiplyScalar(1.7),v);\n  L.bulbM.color.set('#5a5c5e').lerp(")
# u kamery svítí lampy přímo na povrchy (nearLamps); nalepený světelný kruh se tam sčítal s nimi do přesvícené skvrny s ostrým okrajem -> kruh jen v dálce
r98("pool=new T.InstancedMesh(pg,lodify(poolM,'lampp',true,220),n);","""pool=new T.InstancedMesh(pg,lodify(poolM,'lampp',true,220),n);
  {const o=poolM.onBeforeCompile;poolM.onBeforeCompile=sh=>{o(sh);sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\\nvarying float vPf;').replace('#include <project_vertex>','#ifdef USE_INSTANCING\\nvPf=smoothstep(30.,80.,distance(vec2(instanceMatrix[3][0],instanceMatrix[3][2]),uCam.xz));\\n#endif\\n#include <project_vertex>');
    sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\\nvarying float vPf;').replace('#include <map_fragment>','#include <map_fragment>\\ndiffuseColor.a*=vPf;')}}""")
