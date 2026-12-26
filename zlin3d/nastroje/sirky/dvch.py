# dvojité chodníky po souvislých úsecích: kde, jak dlouhé, mezera, které pěšiny tam leží
import numpy as np,json,sys
S=np.load('rez_S.npy');P=json.loads(json.loads(open('cst2.txt').read()[5:]))
FT=[(p[0],p[1],np.array(p[4]).reshape(-1,2),p[2]) for p in P if p[1] in('footway','path','cycleway','pedestrian','steps')]
m=S[S[:,2]==1];g={}
for r in m:g.setdefault((int(r[4]),int(np.sign(r[5])*2+np.sign(r[6]))),[]).append(r)
O=[]
for (i,sd),v in g.items():
    v=np.array(v);u=np.ones(len(v),bool)
    while u.any():
        k=np.flatnonzero(u)[0];c=[k];u[k]=False;ch=True
        while ch:
            d=np.min(np.hypot(v[:,None,0]-v[c][:,0],v[:,None,1]-v[c][:,1]),1);n=np.flatnonzero(u&(d<7));ch=len(n)>0;c+=list(n);u[n]=False
        w=v[c];O.append((len(w)*2,i,w[:,0].mean(),w[:,1].mean(),w[:,3].mean(),w[0,5],w[0,6]))
O.sort(key=lambda t:-t[0])
def ds(p,x,z):
    a=p[:-1];b=p[1:];d=b-a;L=(d**2).sum(1)+1e-9;t=np.clip(((np.array([x,z])-a)*d).sum(1)/L,0,1);q=a+d*t[:,None];return np.hypot(q[:,0]-x,q[:,1]-z).min()
R=[]
for n,i,x,z,gp,nx,nz in O:
    W=(P[i][2] or 5)/2;f=[]
    for fi,c,p,w in FT:
        if abs(p[:,0].mean()-x)>400:continue
        d=min(ds(p,x+nx*(W+k),z+nz*(W+k)) for k in(1,3,5,7))
        if d<1.5:f.append((fi,c,w,round(float(d),1)))
    R.append((n,i,P[i][1],P[i][2],round(x),round(z),round(gp,1),f))
json.dump(R,open('dvch.json','w'))
print(len(R),'úseků; ≥10 m:',sum(r[0]>=10 for r in R),sum(r[0] for r in R if r[0]>=10),'m; bez pěšiny',sum(r[0] for r in R if not r[7]))
a=np.array([(r[0],r[6]) for r in R]);print('mezera <=.5',a[a[:,1]<=.5,0].sum(),'.5-1.5',a[(a[:,1]>.5)&(a[:,1]<=1.5),0].sum(),'>1.5',a[a[:,1]>1.5,0].sum())
for r in R[:70]:print(*r)
