# odchylka osy ulice: ortofoto (střed zpevněné plochy) proti ose ze ZABAGED
import json,math,numpy as np
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
S='/tmp/claude-0/s/296628641854/scratchpad/';A=np.load(S+'sir.npz');V=json.load(open(S+'sirv.json'));k,s,P=A['k'],A['s'],A['P']
L=[]
for n in(79,80,83,84):
    for a,g in json.load(open(S+f'cuzkv/ZABAGED_POLOHOPIS_{n}.json')):
        for r in g:
            for i in range(0,len(r)-3,2):
                if math.hypot(r[i+2]-r[i],r[i+3]-r[i+1])>.3:L.append(LineString([(r[i],r[i+1]),(r[i+2],r[i+3])]))
T=STRtree(L);D={}
for i in range(0,len(k),5):
    x,z,nx,nz=P[min(i+2,len(P)-1)];b=None
    for j in T.query(Point(x,z).buffer(7)):
        (ax,az),(bx,bz)=L[j].coords;l=math.hypot(bx-ax,bz-az);ux,uz=(bx-ax)/l,(bz-az)/l
        if abs(ux*nx+uz*nz)>.2:continue
        den=ux*nz-uz*nx;t=((ax-x)*uz-(az-z)*ux)/(nx*uz-nz*ux);px,pz=x+nx*t,z+nz*t;q=(px-ax)*ux+(pz-az)*uz
        if -.5<q<l+.5 and abs(t)<6.5 and(b is None or abs(t)<abs(b)):b=t
    if b is not None:D[k[min(i+2,len(k)-1)],round(float(s[min(i+2,len(s)-1)]),0)]=b
o=[];zz=[];kk=[];un=0
for key,v in V.items():
    for e in v:
        z=D.get((key,round(e[0],0)))
        if z is None:un+=1;continue
        if e[1] and e[2] and 3<e[1]+e[2]<8:o.append((e[2]-e[1])/2);zz.append(z);kk.append(key[0])
o,zz,kk=map(np.array,(o,zz,kk));print('bez ZABAGED',un,'dvojic',len(o))
for q in'duw':
    m=kk==q;print(q,m.sum(),'ortofoto |c| medián',np.median(abs(o[m])),'ZABAGED |z|',np.median(abs(zz[m])),'po srovnání',np.median(abs(o[m]-zz[m])),np.percentile(abs(o[m]-zz[m]),80),'posun',np.median(o[m]-zz[m]),'korelace',np.corrcoef(o[m],zz[m])[0,1])
allz=np.array([v for (kq,_),v in D.items() if kq[0]=='d']);print('d: ZABAGED odchylka percentily',np.percentile(abs(allz),[25,50,75,90,95]))
import pickle;pickle.dump(D,open(S+'osa.pkl','wb'))
