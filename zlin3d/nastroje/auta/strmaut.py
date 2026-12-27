"""Auta, která po výpočtu terénu stojí strmě: kde je svah i v laseru, zůstanou; kde ho dělá jen hrana v modelu, vyřadit.
strmaut.py [zapis] – čte auts_sl.npy (sklon vykreslené plochy pod koly), t5/G0.npy (DMR), rds2 přes t5/voz1.npy"""
import numpy as np,json,sys
a=np.load('auts_sl.npy',allow_pickle=True).astype(float);sl=np.hypot(a[:,3],a[:,4]);G=np.load('t5/G0.npy',mmap_mode='r')
def g(x,z):
    u=(z+6800)/2;v=(x+7250)/2;j,i=int(u),int(v);p,q=u-j,v-i;return float(G[j,i]*(1-p)*(1-q)+G[j+1,i]*p*(1-q)+G[j,i+1]*(1-p)*q+G[j+1,i+1]*p*q)
out=[];st=[]
for k in np.flatnonzero(sl>.16):
    x,z,an=a[k,:3];c,s=np.cos(np.radians(an)),np.sin(np.radians(an))
    if 0<x<162 and 458<z<468:continue   # řada u zdi na Hradské se posunula k silnici
    d=np.hypot((g(x+c*2.5,z+s*2.5)-g(x-c*2.5,z-s*2.5))/5,(g(x-s*1.5,z+c*1.5)-g(x+s*1.5,z-c*1.5))/3)
    (st if d>.62*sl[k] and sl[k]<.3 else out).append((round(x,1),round(z,1),round(sl[k]*100),round(d*100)))
print('skutečný svah',len(st),st[:20]);print('hrana v modelu',len(out),out)
json.dump([[float(v) for v in q[:2]]+[float(a[np.argmin(abs(a[:,0]-q[0])+abs(a[:,1]-q[1])),2])] for q in out],open('strm_in.json','w'))
if 'zapis' in sys.argv:
    f='/home/user/Claud/zlin3d/zlin_auta.json';J=json.load(open(f));A=np.array(J['a']).reshape(-1,4);O=np.array([q[:2] for q in out]);m=np.ones(len(A),bool)
    for x,z in O:m&=~((abs(A[:,0]/10-x)<.06)&(abs(A[:,1]/10-z)<.06))
    print('vyřazeno',(~m).sum(),'zbývá',m.sum());J['a']=A[m].ravel().tolist();json.dump(J,open(f,'w'),separators=(',',':'))
