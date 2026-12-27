"""orez.py: ručně dělané budovy – části, které laser ukazuje níž (ořez) nebo výš (nadstavba). -> orez.json {ořez}, nadst.json"""
import json,pickle,math,sys,numpy as np
from shapely.geometry import Polygon,box,Point,LineString
from shapely import affinity
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];exec(open(S+'stin.py').read().split("M=json.load")[0]);G0=np.load(S+'t5/G0.npy')
gr=lambda x,z:G0[((np.asarray(z)+6800)/2).astype(int).clip(0,G0.shape[0]-1),((np.asarray(x)+7250)/2).astype(int).clip(0,G0.shape[1]-1)]
J=json.loads(open(S+'ringy2.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J;R=json.load(open(S+'delr.json'));B=pickle.load(open(S+sys.argv[1]+'.pkl','rb'))
T={}
for i,(st,a) in B.items():
    for x,z,h in a.tolist():T[x,z]=max(h/10,T.get((x,z),-1e4))
NE={14732,7843,7846,2946,2947,2469,1198,1190,2943,2944,1359,2529,1406,2543,14509,14477,3358,2630,7665,2925,2942,3289};O={};V=[]
r5=lambda v:math.floor(v*100+.5);KEY=lambda p:[r5(p[0]),r5(p[1]),(r5(p[2])+r5(p[3]))*100+len(p)]
def rg(P):return [[round(float(v),2) for p in list(r.coords)[:-1] for v in p] for r in [P.exterior,*P.interiors]]
for r in R:
    i=r['i']
    if i in NE or i>=14000 and i<14700:continue
    st,a=B[i];ring=J[i][0];P=Polygon(np.reshape(ring[0],(-1,2)),[np.reshape(q,(-1,2)) for q in ring[1:]]).buffer(0);b=r['box'];K=affinity.rotate(box(b[0],b[2],b[1],b[3]),math.degrees(r['th']),origin=(0,0));D=P.intersection(K);D=max(getattr(D,'geoms',[D]),key=lambda q:q.area)
    x,z,h=a[:,0]+.5,a[:,1]+.5,a[:,2]/10;y=np.asarray(dsm(x,z),float);u=x*math.cos(r['th'])+z*math.sin(r['th']);v=-x*math.sin(r['th'])+z*math.cos(r['th']);m=(u>b[0]+.6)&(u<b[1]-.6)&(v>b[2]+.6)&(v<b[3]-.6)
    if m.sum()<15:continue
    d=h[m]-y[m];w=[i,st,r['sg'],r['nb'],r['dh'],round(D.area)]
    if r['sg']>0:
        if r['pok']<.9 or (d>1.3).mean()<.8 or r['sd']>3.4:print('ne',w,round(float((d>1.3).mean()),2),r['sd']);continue
        yl=float(np.percentile(y[m],60));g=float(np.median(gr(x[m],z[m])))
        if yl-g<2:yl=max(yl,g+.05)
        W=[]
        ks=list(K.exterior.coords)
        for p,q in zip(ks[:-1],ks[1:]):
            s=LineString([p,q]).intersection(P.buffer(-.15))
            for e in getattr(s,'geoms',[s]):
                if e.is_empty or e.geom_type!='LineString' or e.length<.6:continue
                (ax,az),(bx,bz)=e.coords[0],e.coords[-1];L=e.length;nx,nz=(bz-az)/L,-(bx-ax)/L
                if K.contains(Point((ax+bx)/2+nx*.5,(az+bz)/2+nz*.5)):nx,nz=-nx,-nz
                n=max(1,round(L/2));H=[]
                for k in range(n+1):
                    t=min(max(k/n,.04),.96);c=[T.get((math.floor(ax+(bx-ax)*t+nx*o),math.floor(az+(bz-az)*t+nz*o))) for o in(1.2,.7,1.8)];c=[q0 for q0 in c if q0 is not None];H.append(c[0] if c else yl)
                for k in range(n):
                    if max(H[k],H[k+1])<yl+.3:continue
                    f0,f1=k/n,(k+1)/n;W.append([round(float(v0),2) for v0 in(ax+(bx-ax)*f0,az+(bz-az)*f0,ax+(bx-ax)*f1,az+(bz-az)*f1,max(yl,H[k]),max(yl,H[k+1]))])
        c=np.array([q for q in (px(x0+2,z0+1) for x0,z0 in zip(x[m],z[m])) if q is not None],float);lum=c.sum(1);c=np.median(c[lum>=np.percentile(lum,50)],0)
        O.setdefault(i,[]).append([rg(K)[0],round(yl,2),rg(D),W,'#%02x%02x%02x'%tuple(int(max(70,min(225,q))) for q in c)]);print('OŘEZ',w,'yl nad terénem',round(yl-g,1))
    else:
        if r['pok']<.9 or (d<-1.6).mean()<.8 or r['sd']>.85:print('ne',w,round(float((d<-1.6).mean()),2),r['sd']);continue
        D=D.intersection(box(90,-95,120,-74.3)) if i==2866 else D;yl=float(np.median(y[m]));g=float(np.median(gr(x[m],z[m])));Q=D.buffer(-.12,join_style=2).simplify(.05);V.append(KEY(ring[0])+[2,[[[[round(c*10) for c in q] for q in rg(Q)],round(yl*10),0,1]],'obec' if yl-g>9 else 'house',i]);print('NADST',w,'nad',round(yl-g,1))
json.dump(O,open(S+'orez.json','w'),separators=(',',':'));json.dump(V,open(S+'nadst.json','w'),separators=(',',':'));print(len(O),len(V),len(json.dumps(O)))
# 2866: nástavba ustoupená za průčelí
