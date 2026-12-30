import numpy as np,json
from scipy import ndimage as nd
O=np.load('or05.npy',mmap_mode='r');B=np.load('skB.npy',mmap_mode='r');R=np.load('skR.npy',mmap_mode='r');P=np.load('parr.npy',mmap_mode='r')
Z=json.load(open('/home/user/Claud/zlin3d/zlin_zahrady.json'))['b']
A=json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'];A=np.array(A).reshape(-1,4)[:,:2]/10
from scipy.spatial import cKDTree
tb=cKDTree([[b[0],b[1]] for b in Z]);ta=cKDTree(A);C=[]
for y in range(0,20000,1000):
    a=np.asarray(O[y:y+1000]).astype(np.float32);r,g,b=a[...,0],a[...,1],a[...,2]
    m=(b>85)&(b>r*1.28)&(g>r*1.12)&(b>g*.92)&(np.maximum(g,b)-r>28)
    m&=~np.asarray(B[y:y+1000]).astype(bool)
    m=nd.binary_closing(m,iterations=1);l,n=nd.label(m)
    for k,s in enumerate(nd.find_objects(l),1):
        q=l[s]==k;ar=q.sum()/4
        if ar<4 or ar>160:continue
        yy,xx=np.nonzero(q);z=(y+s[0].start+yy.mean()+.5)/2-6800;x=(s[1].start+xx.mean()+.5)/2-7250
        p=np.stack([xx,yy],1)/2.;c=np.cov(p.T);w,v=np.linalg.eigh(c);a1,a2=np.sqrt(12*w[1]),np.sqrt(12*max(w[0],.02))
        pr=int(P[min(9999,int(z+6800)),min(P.shape[1]-1,int(x+7250))]);col=a[s][q].mean(0)
        C.append([round(x,1),round(z,1),round(float(ar),1),round(a1,1),round(a2,1),round(float(np.arctan2(v[1,1],v[0,1])),2),round(ar/(a1*a2),2),pr,[int(c) for c in col],round(tb.query([x,z])[0],1),round(ta.query([x,z])[0],1)])
print(len(C));C=[c for c in C if c[9]>4 and c[4]>1.8 and c[6]>.72];print('nove',len(C))
from collections import Counter;print(Counter(c[7] for c in C),'bez aut',sum(c[10]>3 for c in C))
json.dump(C,open('baz/kand.json','w'))
