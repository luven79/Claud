# rozšířené vozovky (av) v celém městě: nakolik se cílová plocha F liší od laseru
import json,numpy as np,cv2
from scipy import ndimage as nd
F=np.load('t5/F.npy',mmap_mode='r');G=np.load('t5/G0.npy',mmap_mode='r');O=[]
for k,(c,r) in enumerate(json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))['av']):
    r=np.array(r).reshape(-1,2);x0,z0=np.floor(r.min(0)).astype(int)-2;x1,z1=np.ceil(r.max(0)).astype(int)+2
    if x0<-7240 or x1>3990 or z0<-6790 or z1>3190:continue
    m=np.zeros((z1-z0,x1-x0),'u1');cv2.fillPoly(m,[np.round((r-[x0,z0]-.5)*16).astype(np.int32)],1,shift=4)
    f=np.asarray(F[z0+6800:z1+6800,x0+7260:x1+7260]);X,Z=np.meshgrid(np.arange(x0,x1)+.5,np.arange(z0,z1)+.5)
    l=nd.map_coordinates(np.asarray(G),[(Z+6800)/2-.5,(X+7250)/2-.5],order=1) if 0 else None
    j=((Z+6800)/2).astype(int);i=((X+7250)/2).astype(int);l=np.asarray(G[j.min():j.max()+1,i.min():i.max()+1])[j-j.min(),i-i.min()]
    q=(f-l)[m>0];n=np.isnan(q).mean();q=q[~np.isnan(q)]
    if len(q)<20:continue
    O.append((np.percentile(abs(q),90),k,c,*r.mean(0).round(),len(q),n,np.median(q)))
O.sort(reverse=True);print(len(O),sum(o[0]>.2 for o in O))
for o in O[:40]:print('%.2f %d %s (%d,%d) n%d nan%.2f med%.2f'%o)
