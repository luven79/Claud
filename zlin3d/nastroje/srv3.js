// renderovací server: stránka zůstává načtená, další pohledy jsou rychlé. Příkaz v srv_in.json, výsledek v srv_out.txt
const {chromium,devices}=require('playwright');const fs=require('fs'),path=require('path');const S=__dirname;
let b,p,key='',log=[];const say=m=>{log.push(m)};
async function open(q){if(b)await Promise.race([b.close().catch(()=>{}),new Promise(r=>setTimeout(r,5000))]);
 b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--js-flags=--expose-gc','--disable-gpu-shader-disk-cache']});const ctx=await b.newContext(q.dev?devices[q.dev]:{viewport:{width:1000,height:600}});p=await ctx.newPage();
 await p.addInitScript(()=>{let q=[];window.__load=true;window.requestAnimationFrame=f=>{if(window.__load)setTimeout(()=>f(performance.now()),100);else q.push(f);return 0};
  window.__step=async(n,k)=>{const R=window.__R,r=window.__rr;const run=()=>{const a=q;q=[];for(const f of a)f(performance.now())};R.render=()=>{};for(let i=0;i<n;i++){run();await new Promise(r=>setTimeout(r,20))}R.render=r;for(let i=0;i<(k||1);i++)run();const g=R.getContext();g.finish()}});
 let bad;const badP=new Promise((_,r)=>bad=r);badP.catch(()=>{});p.on('pageerror',e=>{say('pageerror '+e.message);bad(e)});p.on('console',m=>{if(m.type()==='error'||/THREE|^MP /.test(m.text()))say(m.text().slice(0,1500))});
 await p.route('**/*',r=>{const u=r.request().url();
  if(u.includes('three.min.js'))return r.fulfill({path:S+'/three/package/build/three.min.js',contentType:'application/javascript'});
  if(u.endsWith('index.html')){let h=fs.readFileSync(q.file,'utf8').replace('P.y=Math.max(H(P.x,P.z)+2,','P.y=Math.max(H(P.x,P.z)-50,').replace('const keys={};','const keys={};window.__P=P;window.__PD=()=>PEDS;window.__SF=(x,z)=>[surfH(x,z),SURF.y];window.__R=R;window.__rr=R.render;R.render=()=>{};window.__H=(x,z)=>H(x,z);window.__X={get CLK(){return CLK},get cls(){return classify},get H0(){return H0},get mr(){return mroof},get S(){return scene},get D(){return D},get B(){return blds},get C(){return cam},get GU(){return GU},get T(){return T}};');
   if(q.nopost)h=h.replace('const POST=(()=>{if(touch||','const POST=(()=>{if(true||');return r.fulfill({contentType:'text/html',body:h})}
  if(u.startsWith('http://local/'))return r.fulfill({path:path.join('/home/user/Claud/zlin3d',u.slice(13))});return r.abort()});
 await p.goto('http://local/index.html');await Promise.race([badP,p.waitForFunction(()=>!document.getElementById('go').disabled,null,{timeout:200000,polling:500})]);
 await p.evaluate(()=>{document.getElementById('go').click();window.__load=false})}
(async()=>{for(;;){if(!fs.existsSync(S+'/srv_in.json')){await new Promise(r=>setTimeout(r,200));continue}
 let q;try{q=JSON.parse(fs.readFileSync(S+'/srv_in.json','utf8'))}catch(e){await new Promise(r=>setTimeout(r,100));continue}fs.unlinkSync(S+'/srv_in.json');log=[];const t=Date.now();
 try{const k=q.file+fs.statSync(q.file).mtimeMs+(q.dev||'')+(q.nopost||'');if(k!==key){key='';await open(q);key=k;say('nacteno '+(Date.now()-t)/1000)}
  await p.evaluate(([c,f])=>{__X.CLK.ms=Date.parse(c);__X.C.fov=f;__X.C.updateProjectionMatrix()},[q.clock,q.fov]);if(q.eval)say('EVAL '+JSON.stringify(await p.evaluate(q.eval)));
  for(const [nm,x,z,yaw,dy,pitch] of q.views){const t1=Date.now(),y=await p.evaluate(([x,z])=>__H(x,z),[x,z]);await p.evaluate(s=>Object.assign(__P,s),{fly:true,x,z,y:y+dy,yaw,pitch});await p.evaluate(()=>__step(8));await p.screenshot({path:S+'/'+nm+'.png',timeout:120000});say(nm+' '+(Date.now()-t1)/1000)}
 }catch(e){say('CHYBA '+e.message.slice(0,500))}
 fs.writeFileSync(S+'/srv_out.txt',log.join('\n')+'\nKONEC\n')}})();
