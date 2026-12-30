// ---- nemovitosti (vypínač: "z":0 v zlin_nemovitosti.json, nastroje/nemovitosti/prepnout.py): cedulky nabídek nad ulicí, karta, filtr a seznam (data zlin_nemovitosti.json, jen údaje a odkaz)
const NEM={d:null,on:false,f:{p:1,r:1,k:[1,1,1],c:0},L:[]};
function nemInit(q){NEM.d=q;const el=(t,a={},...c)=>{const e=document.createElement(t);for(const k in a)k==='text'?e.textContent=a[k]:k==='on'?e.addEventListener('click',a[k]):e.setAttribute(k,a[k]);e.append(...c);return e};
  const AG=[{n:q.n,w:q.w,d:q.d},...(q.a||[])];   // realitky: jméno, začátek odkazu, datum načtení
  NEM.o=q.o.map(([x,z,r,k,n,d,m,u,c,l,b,e,q,h,s])=>({s:AG[s||0],x,z,r,k,n,d,m,u,c,l,b:b===1?1:0,j:b===2,e,q,h}));
  const kc=(c,r)=>!c?'':r||c<1e6?c.toLocaleString('cs-CZ')+' Kč':(c/1e6).toLocaleString('cs-CZ',{maximumFractionDigits:2})+' mil. Kč';
  const nm=o=>o.d?(o.n==='Byt'?o.d:o.n+' '+o.d):o.n;
  const lay=el('div',{id:'nem'}),vidi=el('div',{id:'nemv'}),bar=el('div',{id:'nemf'}),card=el('div',{id:'nemk'}),btn=el('button',{id:'nemb',text:'Nemovitosti'});
  document.body.append(lay,bar,vidi,card);$('bar').prepend(btn);
  const ok=o=>(o.r?NEM.f.r:NEM.f.p)&&NEM.f.k[o.k]&&(!NEM.f.c||o.r||o.c&&o.c<=NEM.f.c);
  const kresliF=()=>{bar.textContent='';const T2=(t,c,g,s)=>{const b=el('button',{text:t,class:c+(g()?' on':''),'aria-pressed':String(!!g()),on:()=>{s();kresliF();NEM.t=0}});bar.append(b)};
    T2('Prodej','p',()=>NEM.f.p,()=>NEM.f.p^=1);T2('Pronájem','n',()=>NEM.f.r,()=>NEM.f.r^=1);bar.append(el('button',{text:'Seznam a filtr ('+NEM.o.filter(ok).length+')',on:seznam}))};
  const seznam=()=>karta(NEM.o.filter(ok).sort((a,b)=>a.b-b.b||Math.hypot(a.x-P.x,a.z-P.z)-Math.hypot(b.x-P.x,b.z-P.z)),NEM.o.filter(ok).length+' nabídek, nejbližší první',1);
  const filtr=()=>{const f=el('div',{class:'f'});['Byty','Domy','Ostatní'].forEach((t,i)=>f.append(el('button',{text:t,class:'k'+(NEM.f.k[i]?' on':''),'aria-pressed':String(!!NEM.f.k[i]),on:()=>{NEM.f.k[i]^=1;kresliF();seznam()}})));
    const s=el('select',{'aria-label':'Prodejní cena do'});for(const [v,t] of [[0,'Cena bez omezení'],[3e6,'Prodej do 3 mil. Kč'],[5e6,'Prodej do 5 mil. Kč'],[7e6,'Prodej do 7 mil. Kč'],[1e7,'Prodej do 10 mil. Kč']]){const p=el('option',{value:v,text:t});p.selected=v===NEM.f.c;s.append(p)}
    s.addEventListener('change',()=>{NEM.f.c=+s.value;kresliF();seznam()});f.append(s);return f};
  const zavri=()=>{card.classList.remove('on');document.body.classList.remove('nemo')};
  const karta=(L,t,sez)=>{card.textContent='';const l=el('div',{class:'l'});card.append(el('header',{},el('h2',{text:t}),el('button',{text:'✕','aria-label':'Zavřít',on:zavri})),l);if(sez)l.append(filtr());
    for(const o of L){const a=el('div',{class:'a'},el('a',{href:o.s.w+o.l,target:'_blank',rel:'noopener',text:'Otevřít nabídku'}));
      if(!o.b)a.append(el('button',{text:o.j?'Ukázat dům':cesty(o).L.length?'Ukázat ulici':'Ukázat místo',on:()=>{zavri();skok(o)}}));
      l.append(el('article',{},el('div',{class:'b'+(o.r?' r':''),text:o.r?'Pronájem':'Prodej'}),el('div',{class:'c'},o.c?kc(o.c,o.r):'Cena u makléře',o.r&&o.c?el('small',{text:[' měsíčně',' za m² měsíčně',' za m² ročně'][o.e]}):''),el('div',{class:'t',text:nm(o)+(o.m?', '+o.m+' m²':'')+(o.q?', podlaží '+o.q:'')}),el('div',{class:'d',text:kde(o)}),el('div',{class:'d',text:'Nabízí '+o.s.n}),a))}
    if(!L.length)l.append(el('p',{class:'d',text:'Filtru teď žádná nabídka neodpovídá. Zvyš cenu nebo zapni další druh.'}));
    card.append(el('footer',{text:'Načteno '+[...new Set(L.map(o=>o.s.d))].concat(L.length?[]:[q.d]).join(' a ')+', cenu a dostupnost ověř v nabídce.'}));card.classList.add('on');document.body.classList.add('nemo');l.scrollTop=0};
  // kde to je: dům, který nabídka jmenuje, jinak celá ulice (číslo domu nabídka neuvádí)
  const kde=o=>o.b?(o.u==='Zlín'?'Zlín':o.u)+', ulice není uvedená':o.j?'Přímo '+(o.h.length>1?'tyto domy: ':o.k===2?'tato budova: ':'tento dům: ')+o.u:cesty(o).L.length?'Někde v této ulici: '+o.u+' (číslo domu nabídka neuvádí)':o.u+', ulice není uvedená';
  const UC=new Map(),cesty=o=>{const key=o.u+'|'+o.l;let c=UC.get(key);if(c)return c;c={L:[],len:0};if(o.j||o.b||typeof D==='undefined'||!D||!D.r)return c;
    // jen souvislá část ulice u nabídky – stejně pojmenovaná ulice v jiné obci se nerozsvítí
    const V=D.r.filter(w=>w&&w[2]===o.u&&w[3]&&w[3].length>3),dm=(a,b)=>{let m=1e9;for(const [p,q] of [[a,b],[b,a]])for(const e of [0,p.length-2])for(let i=0;i<q.length-2;i+=2)m=Math.min(m,segD([q[i],q[i+1],q[i+2],q[i+3]],p[e],p[e+1]));return m};
    let b=null,bd=1500;for(const w of V)for(let i=0;i<w[3].length-2;i+=2){const d=segD([w[3][i],w[3][i+1],w[3][i+2],w[3][i+3]],o.x,o.z);if(d<bd){bd=d;b=w}}
    if(b){const F=[b],Z=new Set(V);Z.delete(b);while(F.length){const w=F.pop();c.L.push(w);for(const q of Z)if(dm(w[3],q[3])<70){Z.delete(q);F.push(q)}}
      for(const w of c.L)for(let i=0;i<w[3].length-2;i+=2)c.len+=Math.hypot(w[3][i+2]-w[3][i],w[3][i+3]-w[3][i+1])}
    UC.set(key,c);return c};
  const domy=o=>o.h||[];   // [výška střechy, půdorys]
  let SV=null;const zhas=()=>{if(SV){scene.remove(SV.g);SV.g.traverse(q=>{q.geometry&&q.geometry.dispose();q.material&&q.material.dispose()});SV=null}NEM.p2=null;vidi.classList.remove('on')};
  const sviti=(L,popis)=>{zhas();const g=new T.Group(),X=[],col=L.every(o=>o.r)?0x35c3f0:L.some(o=>o.r)?0xffd34d:0xff8a3c,hotovo=new Set(),pt=new Path2D();
    const pos=[],alf=[],q4=(a,b,c,d,aa,ab,ac,ad)=>{pos.push(...a,...b,...c,...a,...c,...d);alf.push(aa,ab,ac,aa,ac,ad)};
    const sesit=()=>{for(const [dt,op] of [[false,.3],[true,.75]]){const ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(pos,3));ge.setAttribute('a',new T.Float32BufferAttribute(alf,1));
      const m=new T.ShaderMaterial({transparent:true,depthWrite:false,depthTest:dt,side:T.DoubleSide,uniforms:{c:{value:new T.Color(col)},o:{value:op}},vertexShader:'#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute float a;varying float v;void main(){v=a;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);\n#include <logdepthbuf_vertex>\n}',fragmentShader:'#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 c;uniform float o;varying float v;void main(){\n#include <logdepthbuf_fragment>\ngl_FragColor=vec4(c,o*v);}'});
      m.userData.o=op;const me=new T.Mesh(ge,m);me.frustumCulled=false;me.renderOrder=dt?51:50;g.add(me)}};
    for(const o of L){if(o.b)continue;
      if(o.j){for(const h of domy(o)){if(hotovo.has(h))continue;hotovo.add(h);const r=h[1],n=r.length/2;let cx=0,cz=0,y0=1e9;for(let k=0;k<n;k++){cx+=r[2*k]/n;cz+=r[2*k+1]/n;y0=Math.min(y0,H(r[2*k],r[2*k+1]))}
          const yt=Math.max(h[0]+.6,y0+4),R=[];for(let k=0;k<n;k++){const dx=r[2*k]-cx,dz=r[2*k+1]-cz,l=Math.hypot(dx,dz)||1;R.push([r[2*k]+dx/l*.8,r[2*k+1]+dz/l*.8]);X.push([r[2*k],r[2*k+1]])}
          for(let k=0;k<n;k++){const a=R[k],b=R[(k+1)%n];q4([a[0],y0-1,a[1]],[b[0],y0-1,b[1]],[b[0],yt,b[1]],[a[0],yt,a[1]],.55,.55,.6,.6);q4([a[0],yt,a[1]],[b[0],yt,b[1]],[b[0],yt+18,b[1]],[a[0],yt+18,a[1]],.9,.9,0,0)}
          for(const t of T.ShapeUtils.triangulateShape(R.map(a=>new T.Vector2(a[0],a[1])),[]))for(const k of t){pos.push(R[k][0],yt,R[k][1]);alf.push(.62)}
          pt.moveTo(R[0][0],R[0][1]);for(const a of R)pt.lineTo(a[0],a[1]);pt.closePath()}continue}
      for(const w of cesty(o).L){if(hotovo.has(w))continue;hotovo.add(w);const f=w[3],e=Math.max(2.2,(w[1]||5)/2+.6),P2=[];
        for(let i=0;i<f.length-2;i+=2){const l=Math.hypot(f[i+2]-f[i],f[i+3]-f[i+1]),n=Math.max(1,Math.ceil(l/6));for(let k=i?1:0;k<=n;k++)P2.push([f[i]+(f[i+2]-f[i])*k/n,f[i+1]+(f[i+3]-f[i+1])*k/n])}
        pt.moveTo(f[0],f[1]);for(const a of P2)pt.lineTo(a[0],a[1]);
        const K=P2.map((a,i)=>{const p=P2[Math.max(0,i-1)],q=P2[Math.min(P2.length-1,i+1)];let dx=q[0]-p[0],dz=q[1]-p[1];const l=Math.hypot(dx,dz)||1;dx/=l;dz/=l;X.push(a);const hb=HB(a[0],a[1],dx,dz),y=Math.max(H(a[0],a[1]),typeof hb==='number'&&isFinite(hb)?hb:-1e9)+.75;return [[a[0]-dz*e,y,a[1]+dx*e],[a[0]+dz*e,y,a[1]-dx*e]]});
        for(let i=0;i<K.length-1;i++){const [a,b]=K[i],[c,d]=K[i+1],u=(p,h)=>[p[0],p[1]+h,p[2]];q4(a,b,d,c,.85,.85,.85,.85);q4(a,c,u(c,9),u(a,9),.8,.8,0,0);q4(b,d,u(d,9),u(b,9),.8,.8,0,0)}}}
    if(!X.length)return null;sesit();scene.add(g);SV={g,X};NEM.p2=pt;NEM.pc='#'+new T.Color(col).getHexString();
    if(popis){vidi.textContent='';vidi.append(el('i',{style:'background:'+NEM.pc}),el('span',{text:popis}),el('button',{text:'✕','aria-label':'Zhasnout',on:zhas}));vidi.classList.add('on')}return SV};
  const nad=(L)=>{const u=[...new Set(L.filter(o=>!o.b).map(o=>o.u))];return u.length===1?kde(L.find(o=>!o.b)):null};
  const skok=o=>{if(RIDE)alight();const s=sviti([o],(o.c?kc(o.c,o.r)+(o.r?[' měsíčně',' za m² měsíčně',' za m² ročně'][o.e]:'')+' · ':'')+kde(o));let X=s?s.X.filter(a=>Math.hypot(a[0]-o.x,a[1]-o.z)<900||s.X.length<40):[[o.x,o.z]];if(!X.length)X=s.X;
    let cx=0,cz=0;for(const a of X){cx+=a[0]/X.length;cz+=a[1]/X.length}let a=0,b=0,c=0;for(const p of X){const dx=p[0]-cx,dz=p[1]-cz;a+=dx*dx;b+=dz*dz;c+=dx*dz}
    let t=.5*Math.atan2(2*c,a-b);if(innerWidth<innerHeight)t+=0;else t+=Math.PI/2;let vx=Math.cos(t),vz=Math.sin(t);if(vz>0){vx=-vx;vz=-vz}   // pohled podél (telefon na výšku) nebo napříč ulicí, raději k severu
    let R=0,S2=0;for(const p of X){const dx=p[0]-cx,dz=p[1]-cz;R=Math.max(R,Math.abs(dx*vx+dz*vz));S2=Math.max(S2,Math.abs(-dx*vz+dz*vx))}
    const tv=Math.tan(cam.fov*Math.PI/360),d=Math.min(760,Math.max(95,1.15*Math.max(S2/(tv*cam.aspect),R*.85/tv)+R*.35));const sk=o.j?1.2:.85;P.x=cx-vx*d*Math.cos(sk);P.z=cz-vz*d*Math.cos(sk);setFly(true);P.y=Math.max(H(cx,cz)+(o.j?12:0)+d*Math.sin(sk),H(P.x,P.z)+30);P.yaw=Math.atan2(-vx,-vz);P.pitch=-sk;NEM.t=0};
  btn.addEventListener('click',()=>{NEM.on=!NEM.on;btn.classList.toggle('on',NEM.on);lay.classList.toggle('on',NEM.on);bar.classList.toggle('on',NEM.on);document.body.classList.toggle('nemz',NEM.on);if(!NEM.on){zavri();zhas()}else{kresliF();cancelAnimationFrame(NEM.r);NEM.r=NEM.r=requestAnimationFrame(NEM.sm)}});
  const stred=o=>{if(o.sx)return [o.sx,o.sz];const c=cesty(o);let b=null,m=1e9;if(c.L.length){let tx=o.x,tz=o.z;if(c.len<1300){let n=0;tx=tz=0;for(const w of c.L)for(let i=0;i<w[3].length;i+=2){tx+=w[3][i];tz+=w[3][i+1];n++}tx/=n;tz/=n}
      for(const w of c.L)for(let i=0;i<w[3].length-2;i+=2)for(let k=0;k<=4;k++){const x=w[3][i]+(w[3][i+2]-w[3][i])*k/4,z=w[3][i+1]+(w[3][i+3]-w[3][i+1])*k/4,d=Math.hypot(x-tx,z-tz);if(d<m){m=d;b=[x,z]}}}
    if(b){o.sx=b[0];o.sz=b[1];return b}return [o.x,o.z]};
  NEM.t_={cesty,domy,skok,sviti,kde};
  const V3=new T.Vector3(),pool=[];
  NEM.krok=now=>{if(!NEM.on)return;if(SV)for(const m of SV.g.children)m.material.uniforms.o.value=m.material.userData.o*(.82+.18*Math.sin(now/420));const W=innerWidth,Hh=innerHeight,G=new Map(),vys=cam.position.y-H(cam.position.x,cam.position.z),RAD=Math.min(2600,Math.max(380,260+vys*8));
    if(!NEM.zt||now-NEM.zt>400||now<NEM.zt){NEM.zt=now;NEM.Z=['mini','bar','nemf','nemv','joy','act','info'].map(i=>$(i)).filter(e=>e&&e.offsetWidth&&getComputedStyle(e).visibility!=='hidden').map(e=>e.getBoundingClientRect())}
    for(const o of NEM.o){if(o.b||!ok(o))continue;const D2=Math.hypot(o.x-cam.position.x,o.z-cam.position.z);if(D2>RAD)continue;const k=o.x+','+o.z;let g=G.get(k);if(!g){const [sx0,sz0]=stred(o),y=H(sx0,sz0);g={x:sx0,z:sz0,y,D:D2,L:[]};G.set(k,g)}g.L.push(o)}
    const B=[];for(const g of G.values()){V3.set(g.x,g.y+1,g.z).project(cam);const zb=V3.z,sx=(V3.x+1)/2*W,gy=(1-V3.y)/2*Hh;V3.set(g.x,g.y+20,g.z).project(cam);if(V3.z>1||zb>1||sx<-40||sx>W+40)continue;let sy=(1-V3.y)/2*Hh;const qx=Math.max(88,Math.min(W-88,sx));if(sy>Hh-30||gy<0)continue;sy=Math.max(sy,112);if(NEM.Z.some(q=>qx+66>q.left&&qx-66<q.right&&sy>q.top&&sy-46<q.bottom))continue;B.push({...g,sx:qx,px:sx-qx,sy,st:Math.min(260,Math.max(12,gy-sy))})}
    B.sort((a,b)=>a.D-b.D);const R=[];for(const b of B){const w=156,h=52,m=R.find(r=>Math.abs(r.sx-b.sx)<w&&Math.abs(r.sy-b.sy)<h);if(m)m.L=m.L.concat(b.L);else if(R.length<22)R.push(b)}
    while(pool.length<R.length){const b=el('button',{class:'np'}),i=pool.length;b.addEventListener('click',()=>{const r=NEM.R[i];if(r){karta(r.L,r.L.length>1?r.L.length+(r.L.length<5?' nabídky':' nabídek')+' v okolí':r.L[0].u);sviti(r.L,nad(r.L)||'Rozsvícené jsou ulice s nabídkami')}});lay.append(b);pool.push(b)}
    NEM.R=R;pool.forEach((b,i)=>{const r=R[i];if(!r){b.style.display='none';return}const n=r.L.length,o=r.L[0],s=new Set(r.L.map(q=>q.r));let k;
      if(n===1)k=nm(o)+'|'+(o.c?kc(o.c,o.r)+(o.r?[' měsíčně',' za m²',' za m² ročně'][o.e]:''):'cena u makléře');else{const c=r.L.filter(q=>q.c&&!q.e&&q.r===r.L[0].r).map(q=>q.c),m=c.length&&s.size===1?Math.min(...c):0;k=n+(n<5?' nabídky':' nabídek')+'|'+(m?'od '+kc(m,o.r):s.size>1?'prodej i pronájem':o.r?'pronájem':'prodej')}
      if(b._k!==k){b._k=k;const [a,c]=k.split('|');b.replaceChildren(document.createTextNode(n===1?c:a),el('small',{text:n===1?a:c}))}
      b.className='np'+(s.size>1?' m':s.has(1)?' r':'');b.style.display='';b.style.zIndex=1000-i;b.style.setProperty('--s',r.st+'px');b.style.setProperty('--x',r.px.toFixed(0)+'px');b.style.transform=`translate(${r.sx.toFixed(1)}px,${r.sy.toFixed(1)}px) translate(-50%,-100%) scale(${r.D<250?1:r.D<900?.92:.82})`;b.style.transformOrigin='50% 100%'})};
  NEM.sm=()=>{if(!NEM.on)return;NEM.krok(performance.now());NEM.r=requestAnimationFrame(NEM.sm)}}
fetch('zlin_nemovitosti.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()}).then(q=>{if(q.z!==0)nemInit(q)}).catch(e=>console.warn('Nabídky nemovitostí se nenačetly',e));
