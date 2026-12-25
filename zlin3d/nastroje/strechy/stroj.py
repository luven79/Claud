"""stroj.py: strojovny na střechách paneláků podle laseru → zlin_doplnky.json klíč "q": [x dm, z dm, úhel×1000, délka dm, šířka dm, výška dm]"""
import json,pickle,re,numpy as np
from scipy import ndimage as N
from nost import D,mrect,pt,dsm,G0
M=pickle.load(open('strv4_60.pkl','rb'));t=open('r55.html').read();l=[x for x in t.split('\n') if x.startswith('  const NST=')][0]
NS=np.array([[float(a),float(b)] for a,b in re.findall(r'\[(-?[\d.]+),(-?[\d.]+),-?[\d.]+,[\d.]+,[\d.]+,[\d.]+,',l)])
from shapely import contains_xy
from shapely.geometry import Polygon
class Path:
    def __init__(s,r):s.p=Polygon(r).buffer(0)
    def contains_points(s,P,radius=0):return contains_xy(s.p,P[:,0],P[:,1])
O=[];nb=0;sk=0
for i,d in D.items():
    if d[2] not in('panelak','panel','segment','kvb') or i not in M:continue
    a=np.array(M[i][1],float).reshape(-1,3);x0,z0=a[:,0].min(),a[:,1].min();s=(int(a[:,1].max()-z0)*2+2,int(a[:,0].max()-x0)*2+2)
    gx,gz=np.meshgrid(x0+(np.arange(s[1])+.5)/2,z0+(np.arange(s[0])+.5)/2);ring=np.array(d[1][0]).reshape(-1,2);ins=Path(ring).contains_points(np.c_[gx.ravel(),gz.ravel()],radius=0).reshape(s)
    cel=np.zeros((s[0]//2,s[1]//2),bool);cel[(a[:,1]-z0).astype(int),(a[:,0]-x0).astype(int)]=1;ins&=np.repeat(np.repeat(cel,2,0),2,1)
    if ins.sum()<200:continue
    v=np.asarray(dsm(gx.ravel(),gz.ravel()),float).reshape(s);med=np.nanmedian(v[ins]);g=G0[int(np.clip((z0+6800)/2,0,G0.shape[0]-1)),int(np.clip((x0+7250)/2,0,G0.shape[1]-1))]
    if med-g<10:continue
    if d[3] and isinstance(d[3],dict) and d[3].get('sz') or d[4] and d[4]['t']>1:continue
    if (np.nanpercentile(v[ins],25)<med-1.2):continue   # víc výšek, řeší zlin_casti
    if len(NS) and Path(ring).contains_points(NS).any():sk+=1;continue
    hi=ins&(v>med+1.2);lab,n=N.label(hi);m=mrect(d[1][0]);u=m[1];k=0
    for c in range(1,n+1):
        q=lab==c;A=q.sum()/4
        if A<5 or A>.45*ins.sum()/4:continue
        P=np.c_[gx[q],gz[q]];p=P@u;w=P@np.array([-u[1],u[0]]);p0,p1=np.percentile(p,[4,96]);w0,w1=np.percentile(w,[4,96]);L=p1-p0+.4;W=w1-w0+.4;h=np.nanpercentile(v[q],60)-med
        if A<.55*L*W or min(L,W)<1.8 or h>7:continue
        x,z=pt(m,(p0+p1)/2,(w0+w1)/2);O.append([round(x*10),round(z*10),round(float(np.arctan2(u[1],u[0]))*1000),round(L*10),round(W*10),round(h*10)]);k=1
    nb+=k
P=json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'));P['q']=O;json.dump(P,open('/home/user/Claud/zlin3d/zlin_doplnky.json','w'),separators=(',',':'),ensure_ascii=False)
print('strojoven',len(O),'na domech',nb,'už měly',sk,O[:5])
