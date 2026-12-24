import json,numpy as np,math
S='/tmp/claude-0/s/296628641854/scratchpad/'
O=np.load(S+'o2m.npy').astype('i4');H=np.load(S+'h2m.npy').astype('f4');D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))
u=json.load(open('/home/user/Claud/zlin3d/zlin_ulice.json'));print({k:(type(v).__name__,len(v)) for k,v in u.items()} if isinstance(u,dict) else len(u))
print(D['r'][0][:3],str(D['r'][0])[:200])
from collections import Counter;print(Counter(r[0] for r in D['r']))
R=[('r',i,r[0],r[1] if isinstance(r[1],str) else '',r[3]) for i,r in enumerate(D['r'])]
R+=[('u',i,r[0],r[2] or '',r[3]) for i,r in enumerate(u)]
o=[]
for k,i,cl,nm,l in R:
    if cl in('track','path','footway','steps','cycleway','rail','bridleway','construction') or 'rail' in cl:continue
    n=g=SK=0;p=np.array(l).reshape(-1,2);run=0
    for a,b in zip(p[:-1],p[1:]):
        L=math.hypot(*(b-a));m=max(1,int(L/3))
        for q in range(m):
            x,z=a+(b-a)*(q+.5)/m;ix,iz=int((x+3500)/2),int((z+6800)/2)
            if not(1<=ix<3749 and 1<=iz<4999):continue
            w=O[iz-1:iz+2,ix-1:ix+2].reshape(-1,3);hh=H[iz-1:iz+2,ix-1:ix+2].max()
            SK+=1
            if hh>2 or w.sum(1).mean()<150:continue
            n+=1;gr=(2*w[:,1]-w[:,0]-w[:,2]);g+=(gr>10).mean()>.7
    if n>=4 and g/n>.5:o.append((round(float(g/n),2),n*3,SK*3,k,i,cl,nm,round(float(p[len(p)//2][0])),round(float(p[len(p)//2][1]))))
o.sort(key=lambda e:-e[1]);print(len(o));[print(e) for e in o[:70]]

json.dump([[max(e[2]*e[2]*.3,400),e[7],e[8],e[4],e[3]] for e in o],open(S+'okl.json','w'))
