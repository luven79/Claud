(()=>{const o=[];for(let i=0;i<D.r.length;i++){const r=D.r[i];if(r[4]||!/^(prim|sec|ter|resi|unc|living|serv|foot|ped|cyc)/.test(r[0]))continue;const l=r[3],c=/^(serv)/.test(r[0])?1:/^(foot|ped|cyc)/.test(r[0])?2:0;let P=[],rest=0;
 for(let j=0;j+3<l.length;j+=2){const dx=l[j+2]-l[j],dz=l[j+3]-l[j+1],L=Math.hypot(dx,dz);let t=rest;for(;t<L;t+=2)P.push([l[j]+dx*t/L,l[j+1]+dz*t/L]);rest=t-L}
 const h=P.map(p=>H0(p[0],p[1]));for(let k=4;k+4<h.length;k+=2)o.push(i,c,Math.round(P[k][0]),Math.round(P[k][1]),Math.round((h[k]-(h[k-4]+h[k+4])/2)*1000))}return JSON.stringify(o)})()
