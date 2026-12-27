const {chromium,devices}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch({args:['--enable-precise-memory-info','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext(process.argv[2]?devices[process.argv[2]]:{viewport:{width:800,height:480}});const p=await ctx.newPage();
p.on('pageerror',e=>{console.log('pageerror',e.message);process.exit(1)});p.on('console',m=>{if(m.type()==='error'||/okraj|keře|štíty|obrub/.test(m.text()))console.log(m.text())});
await p.route('**/*',r=>{const u=r.request().url();
 if(u.includes('three.min.js'))return r.fulfill({path:'/tmp/claude-0/s/296628641854/scratchpad/three/package/build/three.min.js',contentType:'application/javascript'});
 if(u.endsWith('index.html'))return r.fulfill({contentType:'text/html',body:fs.readFileSync(process.env.FILE||'/home/user/Claud/zlin3d/index.html','utf8').replace('const keys={};','const keys={};window.__P=P;window.__R=R;window.__H=(x,z)=>H(x,z);window.__R=R;window.__G=()=>GRASS;window.__X={get CLK(){return CLK},get L(){return LAMPS},get S(){return scene},get PL(){return places},get B(){return blds},get D(){return D},get MV(){return MV},get C(){return cam},get TQ(){return TQ},get SGN(){return SGN}};')});
 if(u.startsWith('http://local/'))return r.fulfill({path:path.join(process.env.DATA||'/home/user/Claud/zlin3d',u.slice(13))});
 return r.abort()});
await p.addInitScript(()=>{const f=window.requestAnimationFrame.bind(window);const px=new Uint8Array(4);window.requestAnimationFrame=cb=>f(t=>{cb(t);const r=window.__R;if(r){const g=r.getContext();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)}})});
await p.goto('http://local/index.html');
await p.waitForFunction(()=>!document.getElementById('go').disabled,null,{timeout:300000});
await p.evaluate(()=>document.getElementById('go').click());await p.waitForTimeout(500);if(process.env.EVAL)console.log("EVAL",JSON.stringify(await p.evaluate(process.env.EVAL)));
if(process.env.SHOT){await p.waitForTimeout(4000);await p.screenshot({path:process.env.SHOT,timeout:180000});}
for(const [nm,x,z,yaw,dy,pitch] of JSON.parse(process.env.VIEWS)){const y=await p.evaluate(([x,z])=>__H(x,z),[x,z]);await p.evaluate(s=>Object.assign(__P,s),{fly:true,x,z,y:y+dy,yaw,pitch});await p.waitForTimeout(4000);await p.screenshot({path:nm+(process.argv[2]?'m':'')+'.png',timeout:180000});console.log(nm,JSON.stringify(await p.evaluate(()=>{const g=__R.getContext();return {snimku:__R.info.render.frame,glError:g.getError(),ztracen:g.isContextLost(),programu:__R.info.programs.length,vadnych:__R.info.programs.filter(q=>q.diagnostics&&!q.diagnostics.runnable).length}})))}
await b.close()})();
