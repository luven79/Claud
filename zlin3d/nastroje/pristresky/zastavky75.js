(async()=>{let m=null;const c=[];scene.traverse(o=>{if(o.isInstancedMesh&&o.count>50&&o.count===MHD.stopPos.length&&o.material.vertexColors)c.push(o)});m=c[0];
const M=new T.Matrix4(),v=new T.Vector3(),out=[];const segs=[];for(const [cl,w,,l] of D.r)if(ROADCL.test(cl))for(let j=0;j+3<l.length;j+=2)segs.push([l[j],l[j+1],l[j+2],l[j+3],(w||5)/2,cl]);
const bb=[];D.b.forEach((b,i)=>{if((b[2]||'')==='shelter'&&b[1]!==99){const o=b[4][0];let x=0,z=0;for(let j=0;j<o.length;j+=2){x+=o[j];z+=o[j+1]}const n=o.length/2;if(Math.abs(area(o))<45)bb.push([x/n,z/n,i])}});
for(let k=0;k<m.count;k++){m.getMatrixAt(k,M);if(Math.abs(M.elements[0])+Math.abs(M.elements[8])<.1)continue;v.set(0,0,0).applyMatrix4(M);const e=M.elements;let best=1e9;for(const [a,b] of [[-1.8,-.8],[1.8,-.8],[-1.8,.8],[1.8,.8],[0,0]]){const x=v.x+e[0]*a+e[8]*b,z=v.z+e[2]*a+e[10]*b;for(const s of segs){if(Math.abs(s[0]-x)>250)continue;const d=segD(s,x,z)-s[4];if(d<best)best=d}if(vObr(x,z)&&best>-9)best=Math.min(best,-9)}
 let dup=null;for(const q of bb)if(Math.hypot(q[0]-v.x,q[1]-v.z)<9)dup=[q[2],+Math.hypot(q[0]-v.x,q[1]-v.z).toFixed(1)];
 const p=MHD.stopPos[k];out.push([MHD.stops[p[2]][0],+v.x.toFixed(1),+v.z.toFixed(1),+best.toFixed(2),dup,+p[0].toFixed(1),+p[1].toFixed(1),+e[8].toFixed(2),+e[10].toFixed(2)])}
return JSON.stringify({n:out.length,cesta:out.filter(q=>q[3]<0),dup:out.filter(q=>q[4])})})()
