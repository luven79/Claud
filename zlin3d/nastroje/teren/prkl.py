# odkud je příčný sklon chodníků: cílová plocha F, nebo řešení sítě?
import json,numpy as np
from scipy import ndimage as nd
F=np.load('t5/F.npy',mmap_mode='r');C=json.loads(json.loads(open('cst.txt').read()[5:]));cs={p[0]:p for p in C}
def rd(f):
    o,nm,fl,w=json.loads(json.loads(open(f).read()[5:]));return np.array(o).reshape(-1,7),w
a,w=rd('pric_66.txt');b,w5=rd('pric_65.txt');B={(r[0],r[2],r[3]):r[4] for r in b};a=a[a[:,1]==3]
c65=np.array([B.get((r[0],r[2],r[3]),9999) for r in a]);t=abs(a[:,4])>35;print('shodných bodů',(c65<9999).mean(),'nově nakloněné',(t&(abs(c65)<35)).sum(),'z',t.sum())
FF=np.asarray(F,'f4');nan=np.isnan(FF);r_=[]
for r,c in zip(a[t],c65[t]):
    p=cs.get(r[0])
    if p is None:continue
    l=np.array(p[4],float).reshape(-1,2);q=np.array([r[2],r[3]],float);u,v=l[:-1],l[1:];d=v-u;s=np.clip(((q-u)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1);k=np.argmin(np.hypot(*(u+d*s[:,None]-q).T));n=d[k]/np.hypot(*d[k]);e=max(.9,(p[2] or 5)/2)
    c_=u[k]+d[k]*s[k];A=c_+np.array([-n[1],n[0]])*e;B_=c_-np.array([-n[1],n[0]])*e
    P=[nd.map_coordinates(FF[int(y+6800)-3:int(y+6800)+4,int(x+7260)-3:int(x+7260)+4],[[y+6799.5-(int(y+6800)-3)],[x+7259.5-(int(x+7260)-3)]],order=1)[0] for x,y in(A,B_)]
    r_.append((r[0],r[2],r[3],r[4],c,(P[1]-P[0])/(2*e)*1000))
r_=np.array(r_);k=~np.isnan(r_[:,5]);print('v F:',k.mean(),'sklon F >35 u',(abs(r_[k,5])>35).mean(),'medián |F|',np.median(abs(r_[k,5])),'medián model',np.median(abs(r_[k,3])));np.save('prkl.npy',r_)
o=np.argsort(-abs(r_[:,3]))
for r in r_[o][5:400:22]:print([int(v) if v==v else None for v in r])
