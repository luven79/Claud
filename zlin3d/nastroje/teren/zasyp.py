import json,numpy as np
from scipy.spatial import cKDTree
from mezepov import vys
R=json.loads(json.loads(open('rds2.txt').read()[5:]))[0];na=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'))['na']).reshape(-1,2);t=cKDTree(na);O=[]
for c,w,l in R:
    p=np.array(l,float).reshape(-1,2)
    for q,r in zip(p,p[1:]):
        L=np.hypot(*(r-q));
        if L<.5:continue
        n=max(1,int(L/2));u=(r-q)/L;m=q+(r-q)*((np.arange(n)+.5)/n)[:,None];O.append(np.c_[m,np.tile([u[0],u[1],(w or 5)/2,L/n,{0:3,1:2}.get(int(c),1)],(n,1))])
O=np.vstack(O);O=O[(t.query(O[:,:2])[0]<4)&(abs(O[:,0]+1630)<5500)&(abs(O[:,1]+1800)<4900)&(O[:,6]>0)];h0=vys(O[:,0],O[:,1])
for k,n in((1,'ulice'),(2,'příjezdy'),(3,'chodníky')):
    q=O[:,6]==k;o=O[q];tot=o[:,5].sum();s=[]
    for f in(.5,.75,.95):
        z=np.zeros(q.sum(),bool);v=z.copy()
        for g in(1,-1):
            e=g*f*o[:,4];d=vys(o[:,0]-o[:,3]*e,o[:,1]+o[:,2]*e)-h0[q];z|=d>.035*abs(e)+.18;v|=d<-.035*abs(e)-.35
        s.append(f'{f}: zasypáno {o[z,5].sum():.0f} m, visí {o[v,5].sum():.0f} m')
        if k==3 and f==.5:np.save('zas.npy',o[z])
    print(n,round(tot),'m',s)
z=np.load('zas.npy');c={}
for r in z:c.setdefault((r[0]//30,r[1]//30),[]).append(r)
print([(np.mean(v,0)[:2].round().tolist(),round(sum(r[5] for r in v))) for v in sorted(c.values(),key=lambda v:-len(v))[:14]])
