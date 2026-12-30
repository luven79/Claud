# r89: dveře ve výšce (uživatel 30. 12. 2026) – řadovky a novější domy nejsou baťovské domky, dveře mají schody / terasu / balkon
import json as _j
_D=_j.load(open(S+'cerp/rada0.json'));_RG={q[0]:q for q in _j.loads(_j.loads(open(S+'cerp/ring.txt').read()[5:]))}
def _ce(i):
    r=_RG[i][1];n=len(r)//2;return round(sum(r[::2])/n*10),round(sum(r[1::2])/n*10)
_nb=[v for i in _D['non'] for v in _ce(i)];_pb=[v for i in sorted(set(_D['blk'])|set(_D['tall'])) for v in _ce(i)]
_RA=[v for q in _j.load(open(S+'cerp/rada1.json')) for v in q]
r98("function rokoDily(){","const NEBATA="+_j.dumps(_nb,separators=(',',':'))+",BYTOV="+_j.dumps(_pb,separators=(',',':'))+",RADOV="+_j.dumps(_RA,separators=(',',':'))+",PLOCH="+open(S+'cerp/ploch.json').read()+""";
function typDily(){const G=new Map(),g=(x,z)=>Math.round(x/4)*100000+Math.round(z/4);D.b.forEach((b,i)=>{if(!b||b[1]===99||!b[4]||!b[4][0]||b[4][0].length<6)return;const o=b[4][0];let x=0,z=0;for(let j=0;j<o.length;j+=2){x+=o[j];z+=o[j+1]}x/=o.length/2;z/=o.length/2;put(G,g(x,z),[x,z,i])});
  const naj=(x,z,m)=>{let i=-1;for(let a=-1;a<=1;a++)for(let c=-1;c<=1;c++)for(const q of G.get(g(x,z)+a*100000+c)||[]){const d=Math.hypot(q[0]-x,q[1]-z);if(d<m){m=d;i=q[2]}}return i};let n=[0,0,0];
  for(let k=0;k<NEBATA.length;k+=2){const i=naj(NEBATA[k]/10,NEBATA[k+1]/10,.6);if(i>=0){D.b[i][7]='house';n[0]++}}
  for(let k=0;k<BYTOV.length;k+=2){const i=naj(BYTOV[k]/10,BYTOV[k+1]/10,.6);if(i>=0&&!FDI.has(i)){D.b[i][7]='panelak';n[1]++}}
  const W=['#efece4','#e9e2d2','#f3f1ec','#dcd7cc','#e8dcc0','#e2ddd2'];
  for(let k=0;k<RADOV.length;k+=3){const x=RADOV[k]/10,z=RADOV[k+1]/10,i=naj(x,z,.8),a=RADOV[k+2]*Math.PI/180;if(i>=0&&!FDI.has(i)){FDI.set(i,{w:W[Math.abs(Math.round(x*3.1+z*1.7))%W.length],b:0,e:{},rada:[Math.sin(a),-Math.cos(a)]});n[2]++}}
  for(let k=0;k<PLOCH.length;k+=3){const i=naj(PLOCH[k]/10,PLOCH[k+1]/10,.6);if(i>=0){SPL.set(i,{t:1,y:PLOCH[k+2]/100,k:0});CST.add(i)}}
  console.log('typy domů: nebaťovské',n[0],'bytové',n[1],'řadovky',n[2])}
function rokoDily(){""")
r98("rokoDily();vyuDily();","rokoDily();vyuDily();typDily();")

# řadovka ve svahu: od ulice dveře v úrovni ulice, dole do zahrady dveře na terasu, nad nimi balkon (laser: konstrukce před jižní stěnou ve výšce obytného patra)
r98("  const fotoWall=(t,i,ax,az,bx,bz,yt,J,FX,m)=>{","""  const radaE=(i,o,yt,F)=>{const e={},sg=Math.sign(area(o)),n=o.length/2,FH=2.85,TP=.35,NJ=[0,-1,-1],ND=[0,0,0];
    for(let j=0;j<n;j++){const x=o[(2*j+2)%o.length]-o[2*j],z=o[(2*j+3)%o.length]-o[2*j+1],L=Math.hypot(x,z)||1,f=(z*F[0]-x*F[1])/L*sg,q=f>.7?1:f<-.7?2:0;if(q&&L>ND[q]){ND[q]=L;NJ[q]=j}}
    for(let j=0;j<n;j++){let ax=o[2*j],az=o[2*j+1],bx=o[(2*j+2)%o.length],bz=o[(2*j+3)%o.length];if(sg>0){[ax,bx]=[bx,ax];[az,bz]=[bz,az]}
      const L=Math.hypot(bx-ax,bz-az),J=[];e[j]=[sg>0?1:0,J];if(L<2)continue;const ux=(bx-ax)/L,uz=(bz-az)/L,nx=-uz,nz=ux,mx=(ax+bx)/2,mz=(az+bz)/2;if(BLDAT(mx+nx*1.2,mz+nz*1.2,i))continue;
      const G=s=>Math.max(H0(ax+ux*(s-.6)+nx*.6,az+uz*(s-.6)+nz*.6),H0(ax+ux*(s+.6)+nx*.6,az+uz*(s+.6)+nz*.6)),f=nx*F[0]+nz*F[1],ty=f>.7?1:f<-.7?2:0,sD=L*.24,sW=L*.72,ww=Math.min(1.9,L*.24),gD=G(sD),gm=Math.min(gD,G(sW)),lv=[];
      for(let k=1;k<7;k++){const y=yt-TP-k*FH;if(y<gm-1.6)break;lv.push(y)}
      if(!lv.length)continue;let kD=0;lv.forEach((y,k)=>{if(Math.abs(y-gD)<Math.abs(lv[kD]-gD))kD=k});
      const okno=(s,y,w)=>J.push(['w',s-w/2,s+w/2,yt-y-2.35,yt-y-.95]);
      if(!ty||NJ[ty]!==j){if(ty?L>2.2:L>5)for(const y of lv)okno(L*.5,y,1.2);continue}
      lv.forEach((y,k)=>{if(L>4)okno(sW,y,ww);
        if(k===kD){const h=Math.min(2.1,yt-gD-.5);if(h<1.9)return;ty===1?J.push(['d',sD-.5,sD+.5,yt-gD-.06-h,yt-gD-.06]):J.push(['s',sD-.85,sD+.85,yt-gD-.08-h,yt-gD-.08])}
        else if(ty===2&&k===kD-1&&y-gD>1.6){J.push(['s',sD-.8,sD+.8,yt-y-2.15,yt-y-.04]);J.push(['b',Math.max(.25,sD-1.5),sD+1.5,yt-y-.98,yt-y+.16,'#d9d6cf'])}
        else okno(sD,y,ww)})}
    return e};
  // schodiště od podesty před dveřmi až na zem; u překážky nebo silnice vede podél stěny
  const schodD=(t,i,cx,cz,nx,nz,hw,yT,d0)=>{const ux=-nz,uz=nx,gd=H0(cx+nx*(d0+.15),cz+nz*(d0+.15));if(yT-gd<.27||yT-gd>4.5)return;const r=(yT-gd)/.17*.28+d0;let vp=BLDAT(cx+nx*r,cz+nz*r,i)||BLDAT(cx+nx*(r*.6),cz+nz*(r*.6),i);
    if(!vp){const gx=Math.floor(cx/25),gz=Math.floor(cz/25);for(let a=-1;a<=1&&!vp;a++)for(let b=-1;b<=1&&!vp;b++)for(const [px,pz] of RPG.get((gx+a)*100000+gz+b)||[]){const f=(px-cx)*nx+(pz-cz)*nz,u=(px-cx)*ux+(pz-cz)*uz;if(f>.5&&f<r+2.6&&Math.abs(u)<3){vp=true;break}}}
    const sd=vp&&BLDAT(cx+ux*(hw+r)+nx*.5,cz+uz*(hw+r)+nz*.5,i)?-1:1,pl=buf(t,'plain'),R=(s0,s1,a,b)=>[[s0,a],[s1,a],[s1,b],[s0,b]].flatMap(([s,d])=>[cx+ux*s+nx*d,cz+uz*s+nz*d]);
    for(let k=0;k<26;k++){const y=yT-(k+1)*.17,q=vp?(sd>0?R(hw+k*.28,hw+k*.28+.29,.02,d0):R(-hw-k*.28-.29,-hw-k*.28,.02,d0)):R(-hw,hw,d0+k*.28,d0+k*.28+.29),gy=H0((q[0]+q[4])/2,(q[1]+q[5])/2);if(y<gy+.03)break;ringWalls(t,i,[q],gy-.3,y,C('#b5b0a6'),'plain');roofPoly(pl,i,[q],y,C('#c2bdb3'))}};
  const fotoWall=(t,i,ax,az,bx,bz,yt,J,FX,m)=>{""")
r98("const H8=yt-ga,yt8=FX.H?ga+FX.H:yt;","const H8=yt-ga,yt8=FX.H?ga+FX.H:yt;if(FX.rada)FX.e=radaE(i,o,yt8,FX.rada);")

# baťovský domek: dveře ve svahu – do asi 2 m schody, výš vchod v úrovni terénu (suterén)
r98("const BDY=(ga,yt,...P)=>{const g=Math.max(...P.map(([x,z])=>H0(x,z)));return g>yt-2.12?-60:","const BDY=(ga,yt,...P)=>{const g=Math.max(...P.map(([x,z])=>H0(x,z)));if(ga+.45-g>2.15)return g+.06;return g>yt-2.12?-60:")
r98("const ends=(S1-S0)>10?[[S0,-1],[S1,1]]:[[rnd(i+5)<.5?S0:S1,0]],","const eS=se=>{const sg=se===S0?-1:1,[x,z]=along?rpt(m,se+sg*.8,(W0+W1)/2):rpt(m,(W0+W1)/2,se+sg*.8);return (BLDAT(x,z,i)?9:0)+Math.max(0,ga-H0(x,z)-.25)+((rnd(i+5)<.5)===(se===S0)?0:.3)},ends=(S1-S0)>10?[[S0,-1],[S1,1]]:[[eS(S0)<=eS(S1)?S0:S1,0]],")
r98("Math.min(yd-.45,H(...(along?rpt(m,se+sg*.6,wc):rpt(m,wc,se+sg*.6)))),yd-.02,C('#bdb8af'))}}","Math.min(yd-.45,H(...(along?rpt(m,se+sg*.6,wc):rpt(m,wc,se+sg*.6)))),yd-.02,C('#bdb8af'));if(yd>-50){const c=along?rpt(m,se,wc):rpt(m,wc,se),e=along?rpt(m,se+sg,wc):rpt(m,wc,se+sg);schodD(t,i,c[0],c[1],e[0]-c[0],e[1]-c[1],.6,yd-.02,.9)}}}")
r98("B(u-.65,u+.65,.95,Math.min(yp-.45,H0(gx,gz)-.3),yp-.02,C('#bdb8af'))}}","B(u-.65,u+.65,.95,Math.min(yp-.45,H0(gx,gz)-.3),yp-.02,C('#bdb8af'));if(yp>-50){const c=k?PT(e,u):PT(u,e),q=k?PT(e+g,u):PT(u,e+g);schodD(t,i,c[0],c[1],q[0]-c[0],q[1]-c[1],.65,yp-.02,.95)}}}")
# obecný dům: když je pod přízemím celé odkryté podlaží, je vchod dole
r98("g0=Math.max(ga,GZ(cx2,cz2,nx,nz,dw/2))+.02;\n          // dveře otočené ven","gz0=GZ(cx2,cz2,nx,nz,dw/2),g0=!VT&&ga-gz0>2.15?gz0+.04:Math.max(ga,gz0)+.02;DVS.push([cx2,cz2]);\n          // dveře otočené ven")
r98("ZHD=VT===2?zarH(o):null;\n","ZHD=VT===2?zarH(o):null;DVS.length=0;\n")
r98("if(ga-gl<2.35||BLDAT(wx+nx*1.2,wz+nz*1.2,i))continue;","if(ga-gl<2.35||BLDAT(wx+nx*1.2,wz+nz*1.2,i)||DVS.some(d=>Math.hypot(d[0]-wx,d[1]-wz)<1.9))continue;")
r98("  const wallQ=(o,i,ax,","  const DVS=[];\n  const wallQ=(o,i,ax,")
# štíty bytovek bez doložené barvy: jen odstín stěny, ne oranžová
r98("D.b[i][7]='panelak';n[1]++","D.b[i][7]='panelak';BYTO.add(i);n[1]++")
r98("const NEBATA=","const BYTO=new Set(),NEBATA=")
r98(",acc=jv?C('#e3894e'):",",acc=jv?C('#e3894e'):BYTO.has(i)?col.clone().multiplyScalar(.94):")

# bytovky z registru: výška přesně podle laseru (atika je 0,6 m nad stěnou)
r98("const n=Math.max(1,Math.round((H9-1.8)/2.8));return {...S,h:1.2+n*2.8,","const n=Math.max(1,Math.round((H9-1.8)/2.8));if(BYTO.has(i))return {...S,h:H9-.6,floors:n,fh:(H9-1.8)/n,mr:r};return {...S,h:1.2+n*2.8,")
r98("PFH=CST.has(i)?S.fh:2.8","PFH=CST.has(i)||BYTO.has(i)?S.fh:2.8")
# vrata garáží a dveře kůlen: v úrovni terénu před nimi, ne v průměrné výšce kolem stavby
r98("g0=Math.max(ga,GZ(cx2,cz2,nx,nz,dw/2))+.02;\n          const p1=","g0=(gz=>gz>-900&&gz<ga?Math.max(gz,ga-2.6):Math.max(ga,gz))(GZ(cx2,cz2,nx,nz,dw/2))+.02;\n          const p1=")
# domy podle fotek: dveře nad zemí mají podestu a schody (pokud před nimi není balkon nebo schod), vrata dosáhnou k zemi
r98("const D9=k==='B'?0:dz(s0,s1);\n","""const D9=k==='B'?0:dz(s0,s1);
      if((k==='d'||k==='g')&&y1-y0>1.6&&!J.some(q=>'bpB'.includes(q[0])&&q[1]<s1&&q[2]>s0&&Math.abs(yt-q[4]-y0)<(q[0]==='b'?.8:9))){const sm=(s0+s1)/2,[X,Z]=p(sm,0),g=Math.min(H0(...p(s0,.7)),H0(...p(s1,.7)),H0(...p(sm,1.1))),v=y0-g;
        if(k==='g'){if(v>.12&&v<1.3)y0=g+.03}
        else if(v>.3&&v<4.5&&!BLDAT(X-uz*.9,Z+ux*.9,i)){SDF[0]++;const w=(s1-s0)/2+.25;box(sm-w,sm+w,g-.4,y0+.02,.01,1,'#bdb8ae');schodD(t,i,X,Z,-uz,ux,w-.1,y0+.02,1)}}
""")
r98("  const schodD=(t,i,","  const SDF=[0];self.SDF=SDF;const schodD=(t,i,")
# auto napůl na okraji vozovky (povrch o 15–35 cm výš než dvůr vedle): rovná zpevněná plocha pod celým autem a auto vodorovně (uživatel 30. 12. 2026 „dost šikmé stání“)
r98("const Y=povrchV(X,Z);let mx=0;A.forEach((q,k)=>{const h=[0,1,2,3].map(j=>Y[k*4+j]),a=q[7],c=Math.cos(a),s=Math.sin(a),","""const Y=povrchV(X,Z),pp=[],pn=[],pc=[],PLC=C('#505256'),PLB=C('#6b665f');let mx=0,nP=0;const SOU=new Map();for(const q of A)put(SOU,Math.floor(q[0]/8)*1e5+Math.floor(q[1]/8),q);A.forEach((q,k)=>{const h=[0,1,2,3].map(j=>Y[k*4+j]),a=q[7],c=Math.cos(a),s=Math.sin(a),T4=[0,1,2,3].map(j=>H(X[k*4+j],Z[k*4+j])),S4=h.map((v,j)=>v-T4[j]),sm=Math.max(...S4);
    const kl=(h[0]+h[3]-h[1]-h[2])/2;q[9]=[kl,...S4].map(v=>+v.toFixed(2));if(sm-Math.min(...S4)>.12||Math.abs(kl)>.16){nP++;for(let j=0;j<4;j++)h[j]=T4[j]+sm;
      // rovina kol z terénu, deska o 1,5 cm nad vyšším povrchem, na nižší straně šikmý okraj až k zemi
      const g0=(h[0]+h[3]-h[1]-h[2])/2/(2*w),gx=Math.max(-.04,Math.min(.04,g0)),m0=(h[0]+h[1]+h[2]+h[3])/4+Math.abs(g0-gx)*w,gz=(h[0]+h[1]-h[2]-h[3])/2/(2*f),lo=S4.map((v,j)=>v<sm-.06||Math.abs(g0-gx)>.03&&(j===0||j===3?g0<0:g0>0)),oR=lo[0]||lo[3],oL=lo[1]||lo[2],oF=lo[0]||lo[1],oB=lo[2]||lo[3],R=oR?1.12:.85,L=oL?1.12:.85,F=oF?2.35:1.6,B=oB?2.35:1.6,LM=[9,9,9,9];
      // okraj plochy nesmí pod kola sousedních aut
      const gx0=Math.floor(q[0]/8),gz0=Math.floor(q[1]/8);for(let u=-1;u<2;u++)for(let v=-1;v<2;v++)for(const o of SOU.get((gx0+u)*1e5+gz0+v)||[]){if(o===q)continue;const dx=o[0]-q[0],dz=o[1]-q[1],al=dx*s+dz*c,la=dx*c-dz*s;if(Math.abs(la)>1.6&&Math.abs(al)<3.6){const j=la>0?0:1;LM[j]=Math.min(LM[j],Math.max(.86,Math.abs(la)-.9))}else if(Math.abs(la)<=1.9&&Math.abs(al)>3){const j=al>0?2:3;LM[j]=Math.min(LM[j],Math.max(1.62,Math.abs(al)-1.6))}}
      const R1=Math.min(R,LM[0]),L1=Math.min(L,LM[1]),F1=Math.min(F,LM[2]),B1=Math.min(B,LM[3]),RU=Math.min(R1+(oR?.9:.02),Math.max(R1+.02,LM[0])),LU=Math.min(L1+(oL?.9:.02),Math.max(L1+.02,LM[1])),FU=Math.min(F1+(oF?.9:.02),Math.max(F1+.02,LM[2])),BU=Math.min(B1+(oB?.9:.02),Math.max(B1+.02,LM[3])),
        W=(e,g,y)=>{const x=q[0]+s*e+c*g,z=q[1]+c*e-s*g;return [x,y===undefined?m0+gx*g+gz*e+.015:Math.min(H(x,z)-.03,m0+gx*g+gz*e),z]},V=[W(F1,R1),W(F1,-L1),W(-B1,-L1),W(-B1,R1)],U=[W(FU,RU,0),W(FU,-LU,0),W(-BU,-LU,0),W(-BU,RU,0)],
        tr=(A1,B2,C1,co)=>{const ux=B2[0]-A1[0],uy=B2[1]-A1[1],uz=B2[2]-A1[2],vx=C1[0]-A1[0],vy=C1[1]-A1[1],vz=C1[2]-A1[2];let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;const l=Math.hypot(nx,ny,nz)||1,g=ny<0?-1:1;for(const v of g>0?[A1,B2,C1]:[A1,C1,B2]){pp.push(...v);pn.push(g*nx/l,g*ny/l,g*nz/l);pc.push(co.r,co.g,co.b)}};
      tr(V[0],V[1],V[2],PLC);tr(V[0],V[2],V[3],PLC);for(let j=0;j<4;j++){const j2=(j+1)%4;tr(V[j],V[j2],U[j2],PLB);tr(V[j],U[j2],U[j],PLB)}for(let j=0;j<4;j++)h[j]=m0+gx*(j===0||j===3?w:-w)+gz*(j<2?f:-f)+.015}
    const """)
r98("hL=(h[1]+h[2])/2,m=(hF+hB)/2;\n    // rovina kol","hL=(h[1]+h[2])/2,m=(hF+hB)/2;\n    // rovina kol")
r98("  console.log('auta na povrchu',A.length,","  if(pp.length){const g=mesh(pp,pn,pc,null,grainify(new T.MeshLambertMaterial({vertexColors:true}),'groad',.35));g.receiveShadow=true;g.name='plochyaut';scene.add(g)}console.log('plochy pod auty',nP);self.__nP=nP;\n  console.log('auta na povrchu',A.length,")
# u rohu s pruhem stání má obrubník pruh, oblouk nároží by trčel do ulice (Lešetín V, uživatel 30. 12. 2026)
r98("if(ok){const f={K,C:C2,R,t,","if(ok&&PRH.length)for(const [d2,n2] of [[a.d,na],[b.d,nb]])for(const h of [.5,1.5,2.5,3.5,4.5,5.5,6.5])if(ok&&vPrh(K[0]+d2[0]*h+n2[0]*.9,K[1]+d2[1]*h+n2[1]*.9)){self.__nF=(self.__nF||0)+(k?0:1);ok=false}if(ok){const f={K,C:C2,R,t,")
# dvě místa, kde auta stála ve svahu: rovné parkoviště za opěrnou zdí (695,−1335) a horní dvůr nad příjezdem (−4997,2410) – laser + ortofoto
r98("[KSTR.p,KSTR.y],[OVAL.pl,","[ZR89.a,ZR89.fa],[ZR89.b,ZR89.fb],[ZR89.c,-13.8],[ZR89.d,-15.75],[KSTR.p,KSTR.y],[OVAL.pl,")
r98("function zonyTeren(L){","""const ZR89={ip:(t,v)=>q=>{let k=0;while(k<t.length-2&&q>t[k+1])k++;const u=Math.max(0,Math.min(1,(q-t[k])/(t[k+1]-t[k])));return v[k]+(v[k+1]-v[k])*u},
  a:[694.4,-1344.9,703.6,-1344.9,702.2,-1338,700.6,-1331,699.2,-1325,689.4,-1325,691.6,-1334],b:[693.6,-1344.9,690.8,-1334,688.6,-1325,686.6,-1325,687.8,-1334,690.6,-1344.9],c:[-5000.6,2405.5,-4993.6,2405,-4993.6,2416,-5000,2417],d:[-5008,2406,-5002.6,2406,-5002.2,2414.5,-5008,2414.5]};
{const f=ZR89.ip([-1345,-1342,-1334,-1325],[91.7,91.65,91.3,91.3]),g=ZR89.ip([-1345,-1342,-1338,-1334,-1330,-1325],[94.4,94,93.6,93.2,92.3,91.5]);ZR89.fa=(x,z)=>f(z);ZR89.fb=(x,z)=>g(z)}
function zonyTeren(L){""")
r98("for(const l of LIPA.w)ZDI.w.push([l,0,1,1])}","for(const l of LIPA.w)ZDI.w.push([l,0,1,1]);ZDI.w.push([[703,-1345,694,-1345,691.2,-1334,689.4,-1327],0,0,1])}")
