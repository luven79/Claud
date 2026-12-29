// ---- nemovitosti (vypínač: "z":0 v zlin_nemovitosti.json, nastroje/nemovitosti/prepnout.py): cedulky nabídek nad ulicí, karta, filtr a seznam (data zlin_nemovitosti.json, jen údaje a odkaz)
const NEM={d:null,on:false,f:{p:1,r:1,k:[1,1,1],c:0},L:[]};
function nemInit(q){NEM.d=q;const el=(t,a={},...c)=>{const e=document.createElement(t);for(const k in a)k==='text'?e.textContent=a[k]:k==='on'?e.addEventListener('click',a[k]):e.setAttribute(k,a[k]);e.append(...c);return e};
  NEM.o=q.o.map(([x,z,r,k,n,d,m,u,c,l,b,e,q])=>({x,z,r,k,n,d,m,u,c,l,b:b===1?1:0,j:b===2,e,q}));
  const kc=(c,r)=>!c?'':r||c<1e6?c.toLocaleString('cs-CZ')+' Kč':(c/1e6).toLocaleString('cs-CZ',{maximumFractionDigits:2})+' mil. Kč';
  const nm=o=>o.d?(o.n==='Byt'?o.d:o.n+' '+o.d):o.n;
  const lay=el('div',{id:'nem'}),bar=el('div',{id:'nemf'}),card=el('div',{id:'nemk'}),btn=el('button',{id:'nemb',text:'Nemovitosti'});
  document.body.append(lay,bar,card);$('bar').prepend(btn);
  const ok=o=>(o.r?NEM.f.r:NEM.f.p)&&NEM.f.k[o.k]&&(!NEM.f.c||o.r||o.c&&o.c<=NEM.f.c);
  const kresliF=()=>{bar.textContent='';const T2=(t,c,g,s)=>{const b=el('button',{text:t,class:c+(g()?' on':''),'aria-pressed':String(!!g()),on:()=>{s();kresliF();NEM.t=0}});bar.append(b)};
    T2('Prodej','p',()=>NEM.f.p,()=>NEM.f.p^=1);T2('Pronájem','n',()=>NEM.f.r,()=>NEM.f.r^=1);bar.append(el('button',{text:'Seznam a filtr ('+NEM.o.filter(ok).length+')',on:seznam}))};
  const seznam=()=>karta(NEM.o.filter(ok).sort((a,b)=>a.b-b.b||Math.hypot(a.x-P.x,a.z-P.z)-Math.hypot(b.x-P.x,b.z-P.z)),NEM.o.filter(ok).length+' nabídek, nejbližší první',1);
  const filtr=()=>{const f=el('div',{class:'f'});['Byty','Domy','Ostatní'].forEach((t,i)=>f.append(el('button',{text:t,class:'k'+(NEM.f.k[i]?' on':''),'aria-pressed':String(!!NEM.f.k[i]),on:()=>{NEM.f.k[i]^=1;kresliF();seznam()}})));
    const s=el('select',{'aria-label':'Prodejní cena do'});for(const [v,t] of [[0,'Cena bez omezení'],[3e6,'Prodej do 3 mil. Kč'],[5e6,'Prodej do 5 mil. Kč'],[7e6,'Prodej do 7 mil. Kč'],[1e7,'Prodej do 10 mil. Kč']]){const p=el('option',{value:v,text:t});p.selected=v===NEM.f.c;s.append(p)}
    s.addEventListener('change',()=>{NEM.f.c=+s.value;kresliF();seznam()});f.append(s);return f};
  const zavri=()=>{card.classList.remove('on');document.body.classList.remove('nemo')};
  const karta=(L,t,sez)=>{card.textContent='';const l=el('div',{class:'l'});card.append(el('header',{},el('h2',{text:t}),el('button',{text:'✕','aria-label':'Zavřít',on:zavri})),l);if(sez)l.append(filtr());
    for(const o of L){const a=el('div',{class:'a'},el('a',{href:q.w+o.l,target:'_blank',rel:'noopener',text:'Otevřít nabídku'}));
      if(sez&&!o.b)a.append(el('button',{text:'Ukázat ve městě',on:()=>{zavri();skok(o)}}));
      l.append(el('article',{},el('div',{class:'b'+(o.r?' r':''),text:o.r?'Pronájem':'Prodej'}),el('div',{class:'c'},o.c?kc(o.c,o.r):'Cena u makléře',o.r&&o.c?el('small',{text:o.e?' za m² měsíčně':' měsíčně'}):''),el('div',{class:'t',text:nm(o)+(o.m?', '+o.m+' m²':'')+(o.q?', podlaží '+o.q:'')}),el('div',{class:'d',text:o.b?(o.u==='Zlín'?'Zlín':o.u)+', ulice není uvedená':o.j?o.u:o.u+' · přibližně tady'}),a))}
    if(!L.length)l.append(el('p',{class:'d',text:'Filtru teď žádná nabídka neodpovídá. Zvyš cenu nebo zapni další druh.'}));
    card.append(el('footer',{text:'Nabízí '+q.n+'. Načteno '+q.d+', cenu a dostupnost ověř v nabídce.'}));card.classList.add('on');document.body.classList.add('nemo');l.scrollTop=0};
  const skok=o=>{if(RIDE)alight();P.x=o.x;P.z=o.z+75;setFly(true);P.y=Math.max(H(o.x,o.z),H(P.x,P.z))+42;P.yaw=0;P.pitch=-.32;NEM.t=0};
  btn.addEventListener('click',()=>{NEM.on=!NEM.on;btn.classList.toggle('on',NEM.on);lay.classList.toggle('on',NEM.on);bar.classList.toggle('on',NEM.on);document.body.classList.toggle('nemz',NEM.on);if(!NEM.on)zavri();else{kresliF();cancelAnimationFrame(NEM.r);NEM.r=NEM.r=requestAnimationFrame(NEM.sm)}});
  const V3=new T.Vector3(),pool=[];
  NEM.krok=now=>{if(!NEM.on)return;const W=innerWidth,Hh=innerHeight,G=new Map(),vys=cam.position.y-H(cam.position.x,cam.position.z),RAD=Math.min(2600,Math.max(380,260+vys*8));
    if(!NEM.zt||now-NEM.zt>400||now<NEM.zt){NEM.zt=now;NEM.Z=['mini','bar','nemf','joy','act','info'].map(i=>$(i)).filter(e=>e&&e.offsetWidth&&getComputedStyle(e).visibility!=='hidden').map(e=>e.getBoundingClientRect())}
    for(const o of NEM.o){if(o.b||!ok(o))continue;const D2=Math.hypot(o.x-cam.position.x,o.z-cam.position.z);if(D2>RAD)continue;const k=o.x+','+o.z;let g=G.get(k);if(!g){const y=H(o.x,o.z);g={x:o.x,z:o.z,y,D:D2,L:[]};G.set(k,g)}g.L.push(o)}
    const B=[];for(const g of G.values()){V3.set(g.x,g.y+1,g.z).project(cam);const zb=V3.z,sx=(V3.x+1)/2*W,gy=(1-V3.y)/2*Hh;V3.set(g.x,g.y+20,g.z).project(cam);if(V3.z>1||zb>1||sx<-40||sx>W+40)continue;let sy=(1-V3.y)/2*Hh;const qx=Math.max(76,Math.min(W-76,sx));if(sy>Hh-30||gy<0)continue;sy=Math.max(sy,112);if(NEM.Z.some(q=>qx+66>q.left&&qx-66<q.right&&sy>q.top&&sy-46<q.bottom))continue;B.push({...g,sx:qx,px:sx-qx,sy,st:Math.min(260,Math.max(12,gy-sy))})}
    B.sort((a,b)=>a.D-b.D);const R=[];for(const b of B){const w=128,h=50,m=R.find(r=>Math.abs(r.sx-b.sx)<w&&Math.abs(r.sy-b.sy)<h);if(m)m.L=m.L.concat(b.L);else if(R.length<22)R.push(b)}
    while(pool.length<R.length){const b=el('button',{class:'np'}),i=pool.length;b.addEventListener('click',()=>{const r=NEM.R[i];if(r)karta(r.L,r.L.length>1?r.L.length+(r.L.length<5?' nabídky':' nabídek')+' v okolí':r.L[0].u)});lay.append(b);pool.push(b)}
    NEM.R=R;pool.forEach((b,i)=>{const r=R[i];if(!r){b.style.display='none';return}const n=r.L.length,o=r.L[0],s=new Set(r.L.map(q=>q.r));let k;
      if(n===1)k=nm(o)+'|'+(o.c?kc(o.c,o.r)+(o.r?o.e?' za m²':' měsíčně':''):'cena u makléře');else{const c=r.L.filter(q=>q.c&&!q.e&&q.r===r.L[0].r).map(q=>q.c),m=c.length&&s.size===1?Math.min(...c):0;k=n+(n<5?' nabídky':' nabídek')+'|'+(m?'od '+kc(m,o.r):s.size>1?'prodej i pronájem':o.r?'pronájem':'prodej')}
      if(b._k!==k){b._k=k;const [a,c]=k.split('|');b.replaceChildren(document.createTextNode(n===1?c:a),el('small',{text:n===1?a:c}))}
      b.className='np'+(s.size>1?' m':s.has(1)?' r':'');b.style.display='';b.style.zIndex=1000-i;b.style.setProperty('--s',r.st+'px');b.style.setProperty('--x',r.px.toFixed(0)+'px');b.style.transform=`translate(${r.sx.toFixed(1)}px,${r.sy.toFixed(1)}px) translate(-50%,-100%) scale(${r.D<250?1:r.D<900?.92:.82})`;b.style.transformOrigin='50% 100%'})};
  NEM.sm=()=>{if(!NEM.on)return;NEM.krok(performance.now());NEM.r=requestAnimationFrame(NEM.sm)}}
fetch('zlin_nemovitosti.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()}).then(q=>{if(q.z!==0)nemInit(q)}).catch(e=>console.warn('Nabídky nemovitostí se nenačetly',e));
