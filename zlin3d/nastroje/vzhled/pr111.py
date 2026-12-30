# r88: Roko-Motor, Sokolská 5613 – rozdělení budov podle výšek přebilo ručně dělaný autosalon obecným domem
r98("cerpDily();","cerpDily();rokoDily();") if s.count("cerpDily();")==1 else None
r98("function cerpDily(){","""// Roko-Motor: díly se hledají podle polohy; výšky z laseru, střechy z ortofota, průčelí je typický autosalon (fotka z ulice není)
const ROKO=new Map();
function rokoDily(){for(const [k,x,z] of [['sal',1571.1,-1457.7],['pris',1566.2,-1472.8],['dil',1555.4,-1464.8],['pris',1555.7,-1451.6],['stani',1556.9,-1433]]){let i=-1;D.b.forEach((b,j)=>{const o=i<0&&b&&b[1]!==99&&b[4]&&b[4][0];if(!o)return;let a=0,c=0;for(let q=0;q<o.length;q+=2){a+=o[q];c+=o[q+1]}if(Math.hypot(a/o.length*2-x,c/o.length*2-z)<1)i=j});
  if(i<0||!SPL.has(i)){console.log('Roko-Motor: díl nenalezen',k,i);continue}ROKO.set(i,k);const b=D.b[i];b[7]='roko';if(k==='sal')b[3]='ROKO-MOTOR';CST.add(i)}}
function cerpDily(){""")
i0=s.index("    }else if(st==='roko'){");i1=s.index("    }else if(st==='radk'){",i0)
s=s[:i0]+"""    }else if(st==='roko'){
      const k=ROKO.get(i)||'sal',Y=SPL.get(i).y,oo=buf(t,'plain'),K=(j)=>C(j),wl=(ax,az,bx,bz)=>{const L=Math.hypot(bx-ax,bz-az),ux=(bx-ax)/L,uz=(bz-az)/L,an=Math.atan2(uz,ux),P=(s,d)=>[ax+ux*s+uz*d,az+uz*s-ux*d];   // d ven ze zdi
        return{L,P,bx:(s0,s1,y0,y1,d0,d1,c)=>{const [x,z]=P((s0+s1)/2,(d0+d1)/2);CB(t,i,x,z,an,(s1-s0)/2,(d1-d0)/2,y0,y1,K(c),null,1)},gl:(s0,s1,y0,y1,d,n)=>wall(buf(t,'glass'),i,...P(s1,d),...P(s0,d),y0,y1,C('#5d6b73'),0,n,0,1)}};
      const BE='#cfc6bb',AN='#3b3e42',AN2='#33363a';
      if(k==='sal'){
        const a=[1567.2,-1433.1],b=[1587.1,-1477],c=[1575.1,-1482.3],d=[1555.1,-1438.3],yg=5.35;ringWalls(t,i,rings,yb,Y,C(BE),'plain');
        // průčelí k Sokolské: výlohy přes celou délku, nad nimi antracitový plechový plášť, který obaluje i štíty
        for(const [p,q,s0,s1] of [[b,a,0,1],[a,d,0,.56]]){const w=wl(...p,...q),A=w.L*s0+.35,B=w.L*s1-.35,n=Math.round((B-A)/1.75),g0=.12;
          w.bx(A-.35,B+.35,-.6,g0+.18,.02,.1,'#8d8a85');w.gl(A,B,g0+.18,yg,.06,n);
          for(let e=0;e<=n;e++){const u=A+(B-A)*e/n,h=e%4?.03:.07;w.bx(u-h,u+h,g0+.18,yg,.05,e%4?.13:.2,'#2a2d30')}
          for(const y of [2.55,2.75+1.05])w.bx(A,B,y,y+.06,.05,.12,'#2a2d30');
          if(!s0&&p===b){const u=A+(B-A)*12/n,v=A+(B-A)*14/n;w.bx(u-.12,v+.12,g0,2.95,.06,.24,AN2);w.gl(u,v,g0+.05,2.75,.26,2);w.bx((u+v)/2-.03,(u+v)/2+.03,g0,2.75,.26,.3,'#c4c8ca');for(const e of [-.16,.1])w.bx((u+v)/2+e,(u+v)/2+e+.05,1,1.5,.3,.36,'#d4d7d8');w.bx(u-.6,v+.6,3,3.16,.05,1.5,AN);w.bx(u-.3,v+.3,-.1,g0+.03,.1,1.6,'#77726b')}}
        for(const [p,q,o0] of [[b,a,yg],[a,d,yg],[c,b,-.6]]){const w=wl(...p,...q),y0=o0<0?yb:o0;w.bx(-.12,w.L+.12,y0,Y+.32,.02,.16,AN);
          const n=Math.round(w.L/2.2),m=o0<0?4:3;for(let e=1;e<n;e++)w.bx(w.L*e/n-.012,w.L*e/n+.012,y0,Y+.3,.15,.166,'#25282b');for(let e=1;e<m;e++){const y=Math.max(y0,0)+(Y+.32-Math.max(y0,0))*e/m;w.bx(0,w.L,y-.012,y+.012,.15,.166,'#25282b')}}
        {const w=wl(...b,...a),q=(s,d)=>w.P(s,d),m0=mrect([...q(w.L*.5-5.4,.17),...q(w.L*.5+5.4,.17),...q(w.L*.5+5.4,.2),...q(w.L*.5-5.4,.2)]);if(m0)signs.push({m:m0,y:6.55-.4,txt:'ROKO-MOTOR',wall:1,hm:1.25,col:'#f4f5f5'})}
        // zadní stěna do dvora: okna patra tam, kde ji nezakrývá dílna
        {const w=wl(...d,...c);for(const u of [2,5,43.4,46])w.bx(u-.95,u+.95,5.35,6.95,.02,.07,'#e9e9e6'),w.gl(u-.87,u+.87,5.43,6.87,.08,2)}
        // střecha podle ortofota: tmavý lem na průčelí a štítech, světlá krytina se šedým západním pruhem a dvěma příčnými spárami
        roofPoly(oo,i,rings,Y,C('#efece8'));{const W2=(f,e)=>{const u=[a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f],v=[d[0]+(c[0]-d[0])*f,d[1]+(c[1]-d[1])*f];return[v[0]+(u[0]-v[0])*e,v[1]+(u[1]-v[1])*e]},Q=(f0,f1,e0,e1,y,c2)=>{const A=W2(f0,e0),B=W2(f0,e1),C2=W2(f1,e1),D2=W2(f1,e0);CQ(oo,i,[A[0],y,A[1]],[B[0],y,B[1]],[C2[0],y,C2[1]],[D2[0],y,D2[1]],C(c2),[0,1,0])};
          Q(0,1,.04,.36,Y+.02,'#d5d9dd');for(const f of [.32,.66])Q(f-.002,f+.002,.04,.9,Y+.035,'#b9b4ad');
          for(const [f0,f1,e0,e1,cc,hh] of [[0,1,.895,1,AN2,.32],[0,.02,.04,1,AN2,.32],[.98,1,.04,1,AN2,.32],[0,1,0,.04,BE,.2]]){Q(f0,f1,e0,e1,Y+hh,cc);const p=e1===1&&f1-f0>.5?[W2(f0,e0),W2(f1,e0)]:f1-f0>.5?[W2(f0,e1),W2(f1,e1)]:f0===0?[W2(f1,0),W2(f1,1)]:[W2(f0,0),W2(f0,1)];for(const sg of [1,-1])CQ(oo,i,[p[0][0],Y,p[0][1]],[p[1][0],Y,p[1][1]],[p[1][0],Y+hh,p[1][1]],[p[0][0],Y+hh,p[0][1]],C(cc),[(p[1][1]-p[0][1])*sg,0,-(p[1][0]-p[0][0])*sg])}
          for(const [f,e] of [[.02,.02],[.34,.88],[.66,.85]]){const p=W2(f+.03,e<.1?.1:e-.04);CB(t,i,p[0],p[1],.42,.22,.22,Y,Y+.45,C('#c9ccce'))}}
      }else{
        ringWalls(t,i,rings,yb,Y+.22,C(k==='stani'?'#c9beb2':BE),'plain');roofPoly(oo,i,rings,Y,C(k==='stani'?'#a59d94':k==='dil'?'#c9bfb7':'#c6b8ab'));
        {const n=o.length,sg=Math.sign(area(o));for(let j=0;j<n;j+=2){const e=(j+2)%n,L=Math.hypot(o[e]-o[j],o[e+1]-o[j+1]),nx=(o[e+1]-o[j+1])/L*-sg*.28,nz=(o[e]-o[j])/L*sg*.28,dn=k==='stani'&&Math.abs((o[j]+o[e])/2-1553.3)<.6;if(dn)continue;   // atika; stání na střeše je od dvora otevřené
          CQ(oo,i,[o[j],Y+.22,o[j+1]],[o[e],Y+.22,o[e+1]],[o[e]+nx,Y+.22,o[e+1]+nz],[o[j]+nx,Y+.22,o[j+1]+nz],C('#d9cfc4'),[0,1,0]);CQ(oo,i,[o[j]+nx,Y,o[j+1]+nz],[o[e]+nx,Y,o[e+1]+nz],[o[e]+nx,Y+.22,o[e+1]+nz],[o[j]+nx,Y+.22,o[j+1]+nz],C('#bfb4a9'),[nx,0,nz])}}
        const vr=(w,s0,s1,h)=>{const g=Math.max(H(...w.P(s0,.6)),H(...w.P(s1,.6)))+.25;w.bx(s0-.12,s1+.12,g-.4,g+h+.12,.02,.06,'#8b9095');w.bx(s0,s1,g-.4,g+h,.05,.09,'#c3c8cb');for(let y=.45;y<h;y+=.5)w.bx(s0,s1,g+y,g+y+.025,.08,.1,'#8f969b');w.gl(s0+.3,s1-.3,g+1.45,g+1.95,.11,2)};
        if(k==='dil'){const n=wl(1548,-1478.1,1561.2,-1472.1),z=wl(1552.3,-1456.1,1540.4,-1461.5);for(const [s0,s1] of [[1.6,5],[6.6,10]])vr(n,s0,s1,3.1);for(const [s0,s1] of [[1.4,4.8],[6.8,10.2]])vr(z,s0,s1,3.1)}
        if(k==='stani'){const r=Math.atan2(.91,.41);DECK_CARS.push([1556.9,-1434.9,r,2,Y+.02],[1556,-1432,r,0,Y+.02])}
      }
"""+s[i1:]
# dlažba před výlohami a na předprostoru u jižního štítu (ortofoto)
r98("if(SIR){(SIR.pl=SIR.pl||[]).push(","if(SIR){(SIR.pl=SIR.pl||[]).push(['#c4b7aa',[1567.2,-1433.1,1587.1,-1477,1587.95,-1476.6,1568.05,-1432.75,1565.4,-1424.8,1559.7,-1427.2,1561.9,-1434.9]],")

# stání před salonem: skutečná auta stojí kolmo k silnici a jsou ve zlin_auta.json – ruční šikmá řada by byla podruhé
i0=s.index("    if(roko){\n");i1=s.index("      continue}\n",i0)+len("      continue}\n")
s=s[:i0]+"    if(roko)continue;   // povrch je v SIR.pl, auta z ortofota\n"+s[i1:]
r98("if(A<40||ARCHI.has(i)||","if(A<40||ROKO.has(i)||ARCHI.has(i)||")

# příjezd, stání a dvory = asfalt (ortofoto)
r98("if(D.pk&&I34>=0&&D.pk[491]&&D.pk[491][0]===-737.9)D.pk[491].bare=1;","if(D.pk)for(const [c,r] of [[null,[1587.95,-1478.2,1598,-1477.6,1597.3,-1481.5,1595.2,-1487.6,1591.2,-1484.6,1589,-1486.7,1585,-1489.3,1577.3,-1490,1569.3,-1489.5,1560.4,-1489.5,1555.1,-1478.7,1551.2,-1476.7,1561.2,-1472.1,1563.4,-1476.9,1571,-1473.4,1574.5,-1482.3,1569.3,-1485.3,1577.3,-1486.1,1583.4,-1484.7,1586.6,-1482.3,1588,-1479]],[null,[1587.95,-1478.2,1592.8,-1477.9,1571.5,-1425,1565.4,-1424.8]],['#8f8b86',[1592.8,-1477.9,1598,-1477.6,1575.5,-1425,1571.5,-1425]],[null,[1541.5,-1460.8,1537.9,-1440.8,1541.9,-1439.6,1542.7,-1433.6,1549.1,-1427.6,1554.4,-1425,1559.6,-1425,1551.6,-1430.9,1554.9,-1437.9,1555.1,-1438.3,1559,-1447,1550.2,-1451.1,1552.3,-1456.1]]]){r.bare=1;if(c)r.col=c;D.pk.push(r)}\nif(D.pk&&I34>=0&&D.pk[491]&&D.pk[491][0]===-737.9)D.pk[491].bare=1;")

# stavby, které při dělení a doplňování dostaly omylem vzhled rodinného domu: vzhled podle způsobu využití z RÚIAN a sousední budovy (cerp/vyu*.py)
import json as _j
_V=_j.load(open(S+'cerp/vyud.json'));_K=['bata','obec','plain','panel','hbrick','house']
r98("function rokoDily(){","const VYU="+_j.dumps([v for q in _V for v in (q[0],q[1],_K.index(q[2]),q[3])],separators=(',',':'))+""";
function vyuDily(){const G=new Map(),g=(x,z)=>Math.round(x/4)*100000+Math.round(z/4);D.b.forEach((b,i)=>{if(!b||b[1]===99||!b[4]||!b[4][0]||b[4][0].length<6)return;const o=b[4][0];let x=0,z=0;for(let j=0;j<o.length;j+=2){x+=o[j];z+=o[j+1]}x/=o.length/2;z/=o.length/2;put(G,g(x,z),[x,z,i])});
  const K=['bata','obec','plain','panel','hbrick','house'];let n=0;for(let k=0;k<VYU.length;k+=4){const x=VYU[k]/10,z=VYU[k+1]/10;let m=.6,i=-1;for(let a=-1;a<=1;a++)for(let c=-1;c<=1;c++)for(const q of G.get(g(x,z)+a*100000+c)||[]){const d=Math.hypot(q[0]-x,q[1]-z);if(d<m){m=d;i=q[2]}}
    if(i<0)continue;n++;const b=D.b[i],q=SPL.get(i),s=K[VYU[k+2]];b[7]=s;if(s!=='house'){b[2]=VYU[k+3]?'garage':s==='obec'||s==='hbrick'?'civic':'industrial';b[5]=0;if(q&&typeof q==='object'&&q.t===1)CST.add(i)}}
  console.log('vzhled podle registru',n,'z',VYU.length/4)}
function rokoDily(){""")
r98("cerpDily();rokoDily();","cerpDily();rokoDily();vyuDily();")
