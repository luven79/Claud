// střecha mimo půdorys a mezera mezi zdí a střechou, každá budova (trojúhelníky podle userData.f)
(()=>{const D=__X.D,nb=D.b.length,F=new Array(nb);__X.S.traverse(m=>{const f=m.userData&&m.userData.f;if(!f||!m.isMesh)return;const p=m.geometry.attributes.position.array,ix=m.geometry.index,n=f.length;
 for(let k=0;k<n;k++){const i=f[k];if(i<0||i>=nb)continue;const a=(ix?ix.array[k*3]:k*3)*3,b=(ix?ix.array[k*3+1]:k*3+1)*3,c=(ix?ix.array[k*3+2]:k*3+2)*3;(F[i]||(F[i]=[])).push(p[a],p[a+1],p[a+2],p[b],p[b+1],p[b+2],p[c],p[c+1],p[c+2])}});
const G=new Map();for(let i=0;i<nb;i++){const b=D.b[i];if(!b||b[1]===99||!b[4]||!b[4][0])continue;const r=b[4][0];let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let k=0;k<r.length;k+=2){x0=Math.min(x0,r[k]);x1=Math.max(x1,r[k]);z0=Math.min(z0,r[k+1]);z1=Math.max(z1,r[k+1])}for(let gx=Math.floor(x0/20);gx<=x1/20;gx++)for(let gz=Math.floor(z0/20);gz<=z1/20;gz++){const k=gx*100000+gz;let a=G.get(k);if(!a)G.set(k,a=[]);a.push(i)}}
const oth=(x,z,i)=>{for(const j of G.get(Math.floor(x/20)*100000+Math.floor(z/20))||[])if(j!==i&&inRing(D.b[j][4][0],x,z))return j;return -1};
const dR=(r,x,z)=>{let b=1e9;for(let k=0,n=r.length;k<n;k+=2){const ax=r[k],az=r[k+1],dx=r[(k+2)%n]-ax,dz=r[(k+3)%n]-az,L=dx*dx+dz*dz;if(L<1e-6)continue;const t=Math.max(0,Math.min(1,((x-ax)*dx+(z-az)*dz)/L)),d=(x-ax-t*dx)**2+(z-az-t*dz)**2;if(d<b)b=d}return Math.sqrt(b)};
const A=[],B=[];let nf=0;
for(let i=0;i<nb;i++){const q=F[i],b=D.b[i];if(!q||!b||b[1]===99||!b[4]||!b[4][0])continue;const r=b[4][0],n=q.length/9;let ar=0,mx=0,P=[];const R=[],W=[];
 for(let k=0;k<n;k++){const o=k*9,ax=q[o],ay=q[o+1],az=q[o+2],bx=q[o+3],by=q[o+4],bz=q[o+5],cx=q[o+6],cy=q[o+7],cz=q[o+8],nx=(by-ay)*(cz-az)-(bz-az)*(cy-ay),ny=(bz-az)*(cx-ax)-(bx-ax)*(cz-az),nz=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax),l=Math.hypot(nx,ny,nz);if(l<1e-4)continue;const u=ny/l;
  if(u>.25){R.push(o);if(l<.3)continue;const g=H(ax,az);if(Math.max(ay,by,cy)<g+2.2)continue;const L=Math.max(Math.hypot(bx-ax,bz-az),Math.hypot(cx-ax,cz-az),Math.hypot(cx-bx,cz-bz));if(L>120)continue;
   let far=0;for(const [x,z] of [[ax,az],[bx,bz],[cx,cz]])if(!inRing(r,x,z)){const d=dR(r,x,z);if(d>far)far=d}if(far<.85)continue;
   const m=Math.min(60,Math.ceil(L/.6)),da=l*u/2/(m*m);for(let a=0;a<m;a++)for(let c=0;c<m-a;c++)for(let e=0;e<(c<m-a-1?2:1);e++){const s=(a+(e?2/3:1/3))/m,t=(c+(e?2/3:1/3))/m,x=ax+(bx-ax)*s+(cx-ax)*t,z=az+(bz-az)*s+(cz-az)*t;if(inRing(r,x,z))continue;const d=dR(r,x,z);if(d<.85)continue;const y=ay+(by-ay)*s+(cy-ay)*t;if(y<H(x,z)+2.2)continue;if(oth(x,z,i)>=0)continue;ar+=da;if(d>mx)mx=d;if(P.length<400)P.push([Math.round(x*10),Math.round(z*10),Math.round(y*10),Math.round(d*10)])}}
  else if(Math.abs(u)<.2)W.push(o)}
 if(ar>1.2){const st=Math.ceil(P.length/14);A.push([i,+ar.toFixed(1),+mx.toFixed(1),P.filter((p,k)=>k%st===0)])}
 // mezera: vzorky po obvodu
 let ng=0,np=0,ns=0,mg=0,gp=null;const N=r.length;for(let k=0;k<N;k+=2){const ax=r[k],az=r[k+1],bx=r[(k+2)%N],bz=r[(k+3)%N],L=Math.hypot(bx-ax,bz-az);if(L<1.2)continue;const m=Math.max(1,Math.round(L/1.5)),ux=(bx-ax)/L,uz=(bz-az)/L;
  for(let s=0;s<m;s++){const t=(s+.5)/m*L;let x=ax+ux*t-uz*.12,z=az+uz*t+ux*.12;if(!inRing(r,x,z)){x=ax+ux*t+uz*.12;z=az+uz*t-ux*.12}if(oth(x+(ax+ux*t-x)*5,z+(az+uz*t-z)*5,i)>=0)continue;
   let y=-99;for(const o of R){const px=q[o],pz=q[o+2],qx=q[o+3]-px,qz=q[o+5]-pz,sx=q[o+6]-px,sz=q[o+8]-pz,de=qx*sz-qz*sx;if(Math.abs(de)<1e-6)continue;const a=((x-px)*sz-(z-pz)*sx)/de,c=((z-pz)*qx-(x-px)*qz)/de;if(a<-.001||c<-.001||a+c>1.001)continue;const v=q[o+1]+a*(q[o+4]-q[o+1])+c*(q[o+7]-q[o+1]);if(v>y)y=v}
   if(y<-90)continue;ns++;let w=-99;const X=ax+ux*t,Z=az+uz*t;
   for(const o of W){let lo=1e9,hi=-1e9,yt=-1e9;const V=[];for(let e=0;e<9;e+=3){const vx=q[o+e]-X,vz=q[o+e+2]-Z,p=vx*ux+vz*uz,d=-vx*uz+vz*ux;if(Math.abs(d)>.7){lo=1e9;V.length=0;break}V.push([p,q[o+e+1]]);if(p<lo)lo=p;if(p>hi)hi=p}if(V.length<3||lo>.02||hi<-.02)continue;for(let e=0;e<3;e++){const a=V[e],c=V[(e+1)%3];if((a[0]<=.02&&c[0]>=-.02)||(c[0]<=.02&&a[0]>=-.02)){const f=Math.abs(c[0]-a[0])<1e-3?0:Math.max(0,Math.min(1,-a[0]/(c[0]-a[0])));yt=Math.max(yt,a[1]+(c[1]-a[1])*f)}}if(yt>w)w=yt}
   const g=y-w;if(g>.45){ng++;if(g>mg){mg=g;gp=[+X.toFixed(1),+Z.toFixed(1)]}}else if(g<-1.6)np++}}
 if(ns>3&&(ng>=2||np>=3))B.push([i,ns,ng,+Math.min(99,mg).toFixed(1),np,gp])}
return {A,B,s:__X.B.map((q,i)=>q?i+' '+q.st:'').filter(q=>q).join(',')}})()
