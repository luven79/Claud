# python3 prkr.py s0,o0,s1,o1 … -> pkr.js: řez NAKRESLENOU geometrií (všechny plochy nad terénem s barvou), osa T. Bati Z
import sys,json
from tw1 import *
P=[]
for q in sys.argv[1:]:
    a,b,c,d=map(float,q.split(','));x0,z0=W.bod(a,b);x1,z1=W.bod(c,d);n=int(max(np.hypot(x1-x0,z1-z0)/.2,2))
    P.append([[round(float(x0+(x1-x0)*k/n),3),round(float(z0+(z1-z0)*k/n),3)] for k in range(n+1)])
s=open('kola.js').read();a=s.index('scene.traverse(');b=s.index('const mn=[]')
t=s[a:b].replace("if(y>q[5]&&y<q[3]+.75)q[5]=y","if(y<q[3]+1.2&&y>q[3]-.6){const h=+(y-q[3]).toFixed(3);if(!q[6].some(e=>e[0]===h)){const cl=o.geometry.attributes.color,ca=cl&&cl.array,s=cl?cl.itemSize:3,m=cl&&cl.normalized?255:1;q[6].push([h,ca?[0,1,2].map(e=>Math.round(ca[a/3*s+e]/m*255)).join():'',o.id,[ax,az,bx,bz,cx,cz].map(e=>+e.toFixed(1))])}}")
open('pkr.js','w').write("(()=>{scene.updateMatrixWorld();const P=[],G=new Map();"+json.dumps(P)+".forEach((L,l)=>L.forEach(([x,z])=>{const i=P.length;P.push([l,x,z,H(x,z),0,-1e9,[]]);const key=Math.floor(x/2)*100000+Math.floor(z/2);if(!G.has(key))G.set(key,[]);G.get(key).push(i)}));"+t+"return JSON.stringify(P.map(q=>[q[0],+q[1].toFixed(2),+q[2].toFixed(2),+q[3].toFixed(3),q[6].sort((a,b)=>b[0]-a[0]).slice(0,5)]))})()")
