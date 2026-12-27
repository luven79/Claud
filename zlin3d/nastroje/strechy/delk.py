"""delk.py: budovy, kde souvislá část střechy nesedí s laserem -> rozdělení obdélníkem v osách budovy. Výstup delk.json"""
import json,pickle,sys,numpy as np
from shapely.geometry import Polygon,MultiPolygon
from shapely import affinity
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];G0=np.load(S+'t5/G0.npy')
J=json.loads(open(S+'ringy2.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
B=pickle.load(open(S+sys.argv[1]+'.pkl','rb'));ok={'house','plain','panel','panelak','obec','bata','shed','brick','hbrick'}
def osa(P):
    m=P.minimum_rotated_rectangle.exterior.coords;e=[np.subtract(m[k+1][:2],m[k][:2]) for k in(0,1)];v=max(e,key=lambda q:np.hypot(*q));return np.arctan2(v[1],v[0])
R=[]
for i,(st,a) in B.items():
    if i<0 or st not in ok or len(a)<40 or not J[i]:continue
    rg=J[i][0];P=Polygon(np.reshape(rg[0],(-1,2)),[np.reshape(r,(-1,2)) for r in rg[1:]]).buffer(0)
    if P.geom_type!='Polygon':continue
    th=osa(P);c,s=np.cos(th),np.sin(th);x,z=a[:,0]+.5,a[:,1]+.5;h=a[:,2]/10
    y=np.stack([np.asarray(dsm(x+p,z+q),float) for p,q in((0,0),(.8,0),(-.8,0),(0,.8),(0,-.8))])
    bad=np.where(h-y.max(0)>2.2,1,np.where(y.min(0)-h>2.2,-1,0))
    for sg in(1,-1):
        k=bad==sg
        if k.sum()<30:continue
        x0,z0=a[:,0].min()-1,a[:,1].min()-1;M=np.zeros((a[:,1].max()-z0+3,a[:,0].max()-x0+3),bool);M[a[k,1]-z0,a[k,0]-x0]=1;lab,n=nd.label(M);sz=nd.sum(M,lab,range(1,n+1));l=1+int(np.argmax(sz))
        if sz[l-1]<30:continue
        q=lab[a[:,1]-z0,a[:,0]-x0]==l;yl=float(np.median(y[0][q]));sd=float(np.percentile(abs(y[0][q]-yl),80))
        u=x*c+z*s;v=-x*s+z*c;b=[np.percentile(u[q],2)-.5,np.percentile(u[q],98)+.5,np.percentile(v[q],2)-.5,np.percentile(v[q],98)+.5]
        E=affinity.rotate(P,-np.degrees(th),origin=(0,0)).bounds
        for j,(e,g) in enumerate(((E[0],-1),(E[2],1),(E[1],-1),(E[3],1))):
            j2=[0,1,2,3][j]
            if abs(b[j2]-e)<2.2:b[j2]=e+g*.2
        r=(u>b[0])&(u<b[1])&(v>b[2])&(v<b[3]);cis=float((abs(y[0][r]-yl)<1.3).mean());pok=float(r[q].mean());zb=~r
        g=float(np.median(G0[((z[q]+6800)/2).astype(int).clip(0,G0.shape[0]-1),((x[q]+7250)/2).astype(int).clip(0,G0.shape[1]-1)]))
        R.append(dict(i=i,st=st,sg=sg,n=len(a),nb=int(sz[l-1]),yl=round(yl,2),sd=round(sd,2),cis=round(cis,2),pok=round(pok,2),box=[round(float(w),2) for w in b],th=float(th),nadz=round(yl-g,1),celek=round(float(r.mean()),2),zbd=round(float(np.median(h[zb]-y[0][zb])),2) if zb.sum()>10 else None,x=int(x[q].mean()),z=int(z[q].mean()),dh=round(float(np.median((h-y[0])[q])),1)))
R.sort(key=lambda r:-r['nb']);json.dump(R,open(S+'delk.json','w'));print(len(R))
good=[r for r in R if r['sd']<.8 and r['cis']>.72 and r['pok']>.75]
print('dělitelné',len([r for r in good if r['celek']<.9]),'celé posunuté',len([r for r in good if r['celek']>=.9]),'bez střechy v laseru',len([r for r in good if r['nadz']<2]))
for r in R[:70]:print(r['i'],r['st'],r['n'],r['nb'],'dh',r['dh'],'sd',r['sd'],'cis',r['cis'],'pok',r['pok'],'cel',r['celek'],'nad',r['nadz'],'zb',r['zbd'],r['x'],r['z'])
