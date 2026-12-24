// kreslené povrchy: každá vrstva o 2,5 cm výš, po dílech 1 m na terén
function malby(){const o={p:[],n:[],c:[]};for(const [c,v,P] of MAL){const col=C(c),y=.07+v*.022;let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let j=0;j<P.length;j+=2){x0=Math.min(x0,P[j]);x1=Math.max(x1,P[j]);z0=Math.min(z0,P[j+1]);z1=Math.max(z1,P[j+1])}const s=(x1-x0)*(z1-z0)>400?2:1;
    for(let x=Math.floor(x0/s)*s;x<x1;x+=s)for(let z=Math.floor(z0/s)*s;z<z1;z+=s)cellClip(P,x,z,x+s,z+s,(a,b,d)=>dTri(o,a[0],a[1],b[0],b[1],d[0],d[1],y,col))}
  const m=mesh(o.p,o.n,o.c,null,grainify(new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),'groad',.3));m.receiveShadow=true;m.userData.lim=1500;scene.add(m)}
