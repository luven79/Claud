(()=>{const A=PCARS.filter(q=>q[7]!==null&&q[7]!==undefined),X=[],Z=[],w=.75,f=1.3,O=[-1.6,-1.2,-.8,-.4,0,.4,.8,1.2,1.6];
for(const q of A){const c=Math.cos(q[7]),s=Math.sin(q[7]);for(const g of O)for(const e of [f,-f]){X.push(q[0]+s*e+c*g*.9375);Z.push(q[1]+c*e-s*g*.9375)}}
const Y=povrchV(X,Z),R=[];A.forEach((q,k)=>{const n=O.length,r=[];for(let j=0;j<n;j++){const i=(k*n+j)*2;r.push(Math.round((Y[i]-H(X[i],Z[i]))*100),Math.round((Y[i+1]-H(X[i+1],Z[i+1]))*100))}
const c=Math.cos(q[7]),s=Math.sin(q[7]),t=H(q[0]+c*w,q[1]-s*w)-H(q[0]-c*w,q[1]+s*w);R.push([+q[0].toFixed(1),+q[1].toFixed(1),+q[7].toFixed(3),Math.round(t*100),r])});return JSON.stringify(R)})()
