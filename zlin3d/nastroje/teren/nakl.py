"""Body, kde okraj chodníku nebo příjezdu zasahuje do svahu či schodu vedle (mimo křižovatky): zlin_doplnky.json klíč na = [x,z,…]"""
import json,numpy as np,sys
from scipy.spatial import cKDTree
o,*_=json.loads(json.loads(open(f'pric_{sys.argv[1]}.txt').read()[5:]));a=np.array(o).reshape(-1,7);b=a[abs(a[:,4])>np.where(a[:,1]==1,55,45)]
R=json.loads(json.loads(open('rds2.txt').read()[5:]))[0];L=[]
for k,(c,w,l) in enumerate(R):
    p=np.array(l,float).reshape(-1,2)
    for q,r in zip(p,p[1:]):
        n=int(np.hypot(*(r-q)))+2;u=(r-q)/(np.hypot(*(r-q))+1e-9);L.append(np.c_[q+(r-q)*np.linspace(0,1,n)[:,None],np.tile([k,(w or 5)/2,u[0],u[1]],(n,1))])
L=np.vstack(L);t=cKDTree(L[:,:2]);ok=np.ones(len(b),bool)
for i,r in enumerate(b):
    m=L[t.query_ball_point(r[2:4],9)]
    if not len(m):continue
    d=np.hypot(*(m[:,:2]-r[2:4]).T);u=m[d.argmin(),4:6];an=abs(m[:,4]*u[0]+m[:,5]*u[1]);ok[i]=not((an<.75)&(d-m[:,3]<1.5)).any()
p=b[ok][:,2:4];p=p[~((p[:,0]>120)&(p[:,0]<330)&(p[:,1]>-470)&(p[:,1]<-290))];print('bodů',len(b),'mimo křižovatky',len(p));P=json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'));P['na']=[int(v) for v in p.ravel()];json.dump(P,open('/home/user/Claud/zlin3d/zlin_doplnky.json','w'),separators=(',',':'),ensure_ascii=False)
