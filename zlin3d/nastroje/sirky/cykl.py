import json,numpy as np,math
from PIL import Image,ImageFile
from functools import lru_cache
ImageFile.LOAD_TRUNCATED_IMAGES=True
a=json.loads(json.loads(open('cst.txt').read()[5:]))
@lru_cache(12)
def T(i,j):
    try:return np.asarray(Image.open(f'hi/{i}_{j}.jpg').convert('RGB').resize((1000,1000),Image.BOX)).astype('f4')
    except Exception:return None
P=[]
for q in a:
    if q[1]!='cycleway':continue
    r=np.array(q[4]).reshape(-1,2);X=[]
    for u,v in zip(r,r[1:]):
        L=np.hypot(*(v-u));k=max(1,int(L/1.5));X.append(u+(v-u)*((np.arange(k)+.5)/k)[:,None])
    P.append((q[0],q[3],np.vstack(X)))
P.sort(key=lambda p:tuple((p[2][0]//250)))
out=[]
for i,n,X in P:
    C=[]
    for x,z in X:
        t=T(math.floor(x/250),math.floor(z/250))
        if t is None:continue
        c=t[int((z%250)*4),int((x%250)*4)];C.append(c)
    if not C:continue
    C=np.array(C);s=C.sum(1);g=(2*C[:,1]-C[:,0]-C[:,2])/s;ok=(s>280)&(g<.02)
    if ok.sum()<5:out.append((i,len(X)*1.5,None,X[len(X)//2].round().tolist()));continue
    R=(C[ok,0]-C[ok,1])/C[ok].sum(1)
    out.append((i,len(X)*1.5,round(float(np.median(R)),3),X[len(X)//2].round().tolist(),round(float(np.percentile(R,75)),3)))
v=[o for o in out if o[2] is not None];print(len(P),len(v),sum(o[1] for o in out))
h=np.histogram([o[2] for o in v],bins=np.arange(-.02,.2,.01),weights=[o[1] for o in v]);print([(round(b,2),int(c)) for b,c in zip(h[1],h[0])])
json.dump(out,open('cykl.json','w'))
for o in sorted(v,key=lambda o:-o[2])[:14]:print(o)
print([o for o in v if o[0] in(4015,)])
