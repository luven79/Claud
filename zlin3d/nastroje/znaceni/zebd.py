import json,numpy as np,sraf as S
from PIL import Image,ImageDraw
P=[(-753,-192),(65.1,-991),(149,284),(-5380,2152),(-634.5,632.6),(-772,-271),(-5742,2249.8),(-5736.4,2247.6),(-978.6,-147.4),(-978.6,-140),(1916,-271),(-1939.6,634.6),(-6947,2399.3),(-4692,1850),(158,-989),(-3132.9,1161.5),(-4118.5,1680),(-512,-284),(-3851.9,1380.7),(-3840,1392),(1828,90),(-1001.6,-284),(-6922.5,2353.2),(666.2,-267),(-2340,898)]
O=[];R=[]
for n,(x,z) in enumerate(P):
    o,sc,a,lam=S.sraf(x,z,10.,rs=1.8);B=None
    if len(o)>=3:
        A=np.array(o);L=np.hypot(A[:,2]-A[:,0],A[:,3]-A[:,1]);A=A[L>.6*np.median(L)];L=L[L>.6*np.median(L)];t=a+np.pi/2;c,s=np.cos(t),np.sin(t);m=(A[:,:2]+A[:,2:])/2;u=m[:,0]*c+m[:,1]*s;v=-m[:,0]*s+m[:,1]*c;k=np.abs(u-np.median(u))<1.;u,v,L=u[k],v[k],L[k]
        i=np.argsort(v);v=v[i];gr=np.split(v,np.nonzero(np.diff(v)>2.4)[0]+1);cv=-x*s+z*c;g=min(gr,key=lambda g:np.abs(g-cv).min());U=np.median(u);V=(g[0]+g[-1])/2;B=[U*c-V*s,U*s+V*c,t%np.pi,g[-1]-g[0]+.5,float(np.median(L))+.15,float(lam)]
    O.append(B);I,C=S.plocha(x,z,10.);im=Image.fromarray(np.clip(255*(C/255)**.55,0,255).astype('u1')).resize((300,300));d=ImageDraw.Draw(im)
    if B:
        c,s=np.cos(B[2]),np.sin(B[2]);q=[((B[0]+p*B[4]/2*c-r*B[3]/2*s-x+10)*15,(B[1]+p*B[4]/2*s+r*B[3]/2*c-z+10)*15) for p,r in((-1,-1),(1,-1),(1,1),(-1,1))];d.polygon(q,outline=(255,0,0))
    d.text((3,3),f'{n} {x:.0f},{z:.0f} s{sc:.2f} n{len(o)}',fill=(255,255,0));R.append(np.array(im))
json.dump([None if b is None else [round(float(v),3) for v in b] for b in O],open('zeb/d.json','w'))
while len(R)%6:R.append(np.zeros_like(R[0]))
Image.fromarray(np.vstack([np.hstack(R[k:k+6]) for k in range(0,len(R),6)])).save('zd.jpg',quality=88)
