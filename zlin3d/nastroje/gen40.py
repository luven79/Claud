import json
H=json.load(open('hroby.json'))
q=lambda P:[round(v,1) for x,y in P for v in(3385+x/6,-5040+y/6)]
PK=[q(p) for p in([(240,700),(300,650),(430,640),(480,730),(470,800),(420,850),(560,1060),(725,1415),(640,1455),(560,1290),(480,1100),(390,950),(300,820)],
 [(700,440),(780,390),(950,495),(820,700),(755,690),(650,640),(720,520)],[(625,900),(660,860),(940,1060),(880,1110),(770,1150),(690,1100)],[(965,180),(1085,60),(1410,275),(1290,430)])]
for a,g in json.load(open('cuzkv/ZABAGED_POLOHOPIS_123.json')):
    for r in g:
        x=sum(r[::2])/len(r)*2;z=sum(r[1::2])/len(r)*2
        if any(abs(x-a)<9 and abs(z-b)<9 for a,b in((1237,-6486),(2410,-3068),(2059,-100),(3947,-105))):PK.append([round(v,1) for v in(r[:-2] if r[:2]==r[-2:] else r)])
RD=[q(p) for p in([(130,740),(240,920),(370,1100),(450,1250),(540,1390)],[(-20,960),(100,1170),(210,1360),(300,1530),(345,1535),(540,1410)],[(-20,890),(150,780)],[(0,990),(205,870)],[(55,1080),(265,945)],[(100,1165),(310,1030)],[(150,1250),(365,1105)],[(190,1315),(410,1195)],[(235,1395),(455,1270)],[(285,1470),(495,1345)],
 [(790,1225),(860,1360),(930,1500),(945,1555)],[(790,1225),(965,1120),(930,1060)],[(900,1050),(1060,1185),(1240,1290),(1400,1370)],[(835,1310),(1060,1195)],[(915,1480),(1215,1325)],[(945,1555),(1330,1375)])]
print(len(PK),len(RD))
J=lambda o:json.dumps(o,separators=(',',':'))
# hroby: přírůstky v dm kvůli velikosti
E=[]
for u,p,c,pr in H:
    d=[p[0],p[1]]+[p[k]-p[k-2] for k in range(2,len(p))];E.append([u,d,c,pr])
open('zlin_hroby_tmp.json','w').write(J(E))
open('py/pr40a.py','w').write('''# hřbitovy: hroby podle ortofota, falešné domky pryč; parkoviště a štěrkové cesty z ortofota a ZABAGED
rep("let OBLK=[];","""const HROBY='''+J(E)+''';\\nlet OBLK=[];""")
rep("{const D0=new Map();D.b.forEach(","""for(const [,d,,pr] of HROBY){for(let k=2;k<d.length;k++)d[k]+=d[k-2];for(const [,q,[x,z]] of pr){const b=D.b[q];if(b&&Math.abs(b[4][0][0]-x)<.2&&Math.abs(b[4][0][1]-z)<.2){b[4]=[[x,z,x+.1,z,x+.1,z+.1]];SPL.set(q,{t:7,y:0,k:0})}}}
for(const r of '''+J(PK)+''')D.pk.push(r);for(const l of '''+J(RD)+''')D.r.push(['service',3.6,null,l]);
{const D0=new Map();D.b.forEach(""")
rep("function arches(){","""function graves(){const SL=new T.BoxGeometry(1.12,.3,2.05),HD=new T.BoxGeometry(.95,.85,.14),mt=new T.MeshLambertMaterial({}),CO=[['#3b3a3c','#2c2b2e'],['#857369','#5f4a43'],['#b9b5ad','#a8a49c'],['#8b8883','#77746f']].map(a=>a.map(c=>C(c))),FL=['#b8433f','#d9b545','#d8d4cf','#a65a8c'].map(c=>C(c)),M=new T.Matrix4(),Q=new T.Quaternion(),ax=new T.Vector3(0,1,0),V=new T.Vector3(),ON=new T.Vector3(1,1,1),FG9=new T.BoxGeometry(.34,.26,.3);SL.translate(0,.05,0);HD.translate(0,.5,0);FG9.translate(0,.32,0);
  for(const [u,d,c] of HROBY){const n=c.length,ang=-Math.atan2(u[1],u[0]);Q.setFromAxisAngle(ax,ang);let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9,y0=1e9,y1=-1e9;for(let k=0;k<n;k++){const x=d[2*k]/10,z=d[2*k+1]/10,y=H(x,z);x0=Math.min(x0,x);x1=Math.max(x1,x);z0=Math.min(z0,z);z1=Math.max(z1,z);y0=Math.min(y0,y);y1=Math.max(y1,y)}
    const sph=new T.Sphere(new T.Vector3((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),Math.hypot(x1-x0,z1-z0,y1-y0)/2+3),FX=[...Array(n).keys()].filter(k=>rnd(k*3.7+n)<.42);
    const mk=(g0,cnt,f)=>{const g=g0.clone();g.boundingSphere=sph;const im=new T.InstancedMesh(g,mt,cnt);for(let k=0;k<cnt;k++)f(k,im);im.castShadow=im.receiveShadow=true;im.instanceMatrix.needsUpdate=true;scene.add(im)},cl=(im,k,c,q)=>im.setColorAt(k,c.clone().multiplyScalar(.85+.3*rnd(q*2.3))),at=(k,b)=>{const x=d[2*k]/10-u[1]*b,z=d[2*k+1]/10+u[0]*b;return V.set(x,H(d[2*k]/10,d[2*k+1]/10),z)};
    mk(SL,n,(k,im)=>{im.setMatrixAt(k,M.compose(at(k,0),Q,ON));cl(im,k,CO[+c[k]][0],k)});
    mk(HD,n,(k,im)=>{const s=.8+.5*rnd(k*1.9);im.setMatrixAt(k,M.compose(at(k,-.95),Q,new T.Vector3(.85+.2*rnd(k*4.1),s,1)));cl(im,k,CO[+c[k]][1],k+.5)});
    if(!touch)mk(FG9,FX.length,(k,im)=>{im.setMatrixAt(k,M.compose(at(FX[k],-.55),Q,ON));cl(im,k,FL[k%4],k)})}}
function arches(){""")
rep("arches();pitches();","graves();arches();pitches();")
# hřbitov = tráva mezi hroby (kromě Lukova, kde je dlažba)
rep("for(const [cl,r] of D.g){if(cl!=='pitch'&&cl!=='playground')continue;g.fillStyle=GC[cl];poly(r)}}","for(const [cl,r] of D.g){if(cl!=='pitch'&&cl!=='playground'&&!(cl==='cemetery'&&Math.abs(area(r[0]))<2e4&&r[0][1]>-6500))continue;g.fillStyle=GC[cl];poly(r)}}")
''')
open('py/pr40b.py','w').write('''# železniční most vlečky přes Dřevnici u Svitu (ortofoto + laser: ocelová mostovka v rovině -14,8 m, šířka 5,5 m)
rep("return Math.max(g,viaY*(1-t*t*(3-2*t))+g*t*t*(3-2*t))}return g});","return Math.max(g,viaY*(1-t*t*(3-2*t))+g*t*t*(3-2*t))}if(RBR(x,z,3))return -15.12;return g});")
rep("onB=Math.abs((sa+sb)/2-sB)<=VIA.half;","onB=Math.abs((sa+sb)/2-sB)<=VIA.half||RBR((ax+bx)/2,(az+bz)/2,-.8);")
rep("  let viaY=0;{viaY=","""  const RB={a:[-1835.6,469.4],b:[-1824.9,495]},RBL=Math.hypot(RB.b[0]-RB.a[0],RB.b[1]-RB.a[1]),RBU=[(RB.b[0]-RB.a[0])/RBL,(RB.b[1]-RB.a[1])/RBL],RBR=(x,z,m)=>{const dx=x-RB.a[0],dz=z-RB.a[1],s=dx*RBU[0]+dz*RBU[1],w=-dx*RBU[1]+dz*RBU[0];return s>-m&&s<RBL+m&&Math.abs(w)<4};
  {const [ux,uz]=RBU,R2=C('#6b4433'),R3=C('#58382b'),at=(s,w)=>[RB.a[0]+ux*s-uz*w,RB.a[1]+uz*s+ux*w],yt=-14.78,yb=yt-1.75,n=10,e=RBL/n,
     dg=(s0,y0,s1,y1,w,t)=>{const [x0,z0]=at(s0,w),[x1,z1]=at(s1,w),nx=-uz*t,nz=ux*t;for(const q of [-1,1])quad([x0+nx*q,y0-t,z0+nz*q],[x1+nx*q,y1-t,z1+nz*q],[x1+nx*q,y1+t,z1+nz*q],[x0+nx*q,y0+t,z0+nz*q],R2,[nx*q,0,nz*q]);quad([x0-nx,y0+t,z0-nz],[x1-nx,y1+t,z1-nz],[x1+nx,y1+t,z1+nz],[x0+nx,y0+t,z0+nz],R2,[0,1,0])};
   for(const w of [-2.45,2.45]){const [mx,mz]=at(RBL/2,w);box(mx,mz,ux,uz,RBL,.3,yt-.28,yt,R2);box(mx,mz,ux,uz,RBL-2,.3,yb-.14,yb+.14,R2);
     for(let k=0;k<=n;k++){const [x,z]=at(k*e,w);box(x,z,ux,uz,.18,.22,yb,yt-.2,R3);if(k<n)k<n/2?dg(k*e,yt-.2,(k+1)*e,yb,w,.08):dg(k*e,yb,(k+1)*e,yt-.2,w,.08)}}
   for(let k=0;k<=n*2;k++){const [x,z]=at(Math.min(RBL-.1,Math.max(.1,k*e/2)),0);box(x,z,ux,uz,.22,5,yt-.36,yt-.1,k%2?R3:R2)}
   for(const w of [-.72,.72]){const [mx,mz]=at(RBL/2,w);box(mx,mz,ux,uz,RBL,.2,yt-.42,yt-.12,R3)}
   for(const s of [-.7,RBL+.7]){const [x,z]=at(s,0);box(x,z,ux,uz,1.8,6.6,-20.4,yt-.36,C('#a39e94'))}}
  let viaY=0;{viaY=""")
''')
R=json.load(open('duch_r.json'));K={61,72,87,101,102,118,133,138,141,161,162,176,190,191,202,272,277,324,336,386,389,427,445,490,491,501,540,20,132,148,112,103}
ids=sorted(r[1] for k,r in enumerate(R) if r[0]=='b' and k not in K and r[1] not in(2943,11314,2916))
A=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'));nn=[A['n'][r[1]][0][:2] for r in R if r[0]=='n']+[A['n'][9501][0][:2]]
df=[ids[0]]+[b-a for a,b in zip(ids,ids[1:])];print('pryč',len(ids),len(nn));json.dump([ids,nn],open('pryc.json','w'))
open('py/pr40c.py','w').write('''# domy, které podle laseru, ortofota a RÚIAN nestojí (zbourané, podzemní garáže, kurty, bazény)
rep("for(const [,d,,pr] of HROBY){","""{const kill=q=>{const b=D.b[q];if(!b)return;const [x,z]=b[4][0];b[3]='';b[4]=[[x,z,x+.1,z,x+.1,z+.1]];SPL.set(q,{t:7,y:0,k:0})};let q=0;for(const d of '''+J(df)+''')kill(q+=d);\\n const N9=new Set('''+J([f'{x},{z}' for x,z in nn])+''');for(let i=14730;i<D.b.length;i++){const r=D.b[i][4][0];if(N9.has(Math.round(r[0]*10)+','+Math.round(r[1]*10)))kill(i)}}\\nfor(const [,d,,pr] of HROBY){""")
''')
