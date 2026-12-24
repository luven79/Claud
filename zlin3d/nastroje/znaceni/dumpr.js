const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const S='/tmp/claude-0/s/296628641854/scratchpad/';const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await (await b.newContext()).newPage();p.on('pageerror',e=>console.log('pageerror',e.message));
await p.route('**/*',r=>{const u=r.request().url();if(u.includes('three.min.js'))return r.fulfill({path:S+'three/package/build/three.min.js',contentType:'application/javascript'});
 if(u.endsWith('index.html'))return r.fulfill({contentType:'text/html',body:fs.readFileSync(S+'r50.html','utf8').replace("setTimeout(()=>{try{build();","setTimeout(()=>{try{window.__D=D;window.__OW=D.r.map((_,i)=>onewayDir(i));throw new Error('stop');build();")});
 if(u.startsWith('http://local/'))return r.fulfill({path:path.join('/home/user/Claud/zlin3d',u.slice(13))});return r.abort()});
await p.goto('http://local/index.html');await p.waitForFunction(()=>window.__OW,null,{timeout:80000});
fs.writeFileSync(S+'cesty.json',await p.evaluate(()=>JSON.stringify(__D.r.map((r,i)=>[r[0],r[1],r[2],r[3],__OW[i]]))));console.log('ok');await b.close()})()
