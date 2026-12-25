"""porr.py NOVY: srovnání vykreslené střechy s r59 (strv4_60) jen u budov z rezy.json → rezy_bad.json"""
import pickle,json,sys,numpy as np
from shapely.geometry import Polygon
from shapely import contains_xy
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm']
def pole(f):
    G={}
    for i,(s,l) in pickle.load(open(f,'rb')).items():
        for x,z,y in np.array(l,float).reshape(-1,3):
            k=(int(x),int(z));y/=10
            if k not in G or y>G[k]:G[k]=y
    return G
a,b=pole('strv4_60.pkl'),pole(sys.argv[1]);D={q[0]:q for q in json.loads(json.loads(open('dum59.txt').read()[5:]))};R=[]
for r in json.load(open('rezy.json')):
    d=D[r[0]][1];P=Polygon(np.array(d[0]).reshape(-1,2),[np.array(h).reshape(-1,2) for h in d[1:]]).buffer(0);x0,z0,x1,z1=P.bounds;X,Z=np.meshgrid(np.arange(int(x0)-1,int(x1)+1),np.arange(int(z0)-1,int(z1)+1));X,Z=X.ravel(),Z.ravel();k=contains_xy(P,X+.5,Z+.5);X,Z=X[k],Z[k];v=np.asarray(dsm(X+.5,Z+.5),float)
    # díra v modelu (chybí střecha) se počítá jako chyba 2,5
    ea=[min(abs(a.get((x,z),-99)-h),2.5) for x,z,h in zip(X,Z,v) if h==h];eb=[min(abs(b.get((x,z),-99)-h),2.5) for x,z,h in zip(X,Z,v) if h==h]
    if ea and eb:R.append((r[0],D[r[0]][2],round(P.area),float(round(np.mean(ea),2)),float(round(np.mean(eb),2)),round(r[2],2),r[3]))
print(len(R),'součet',round(sum(r[2]*(r[4]-r[3]) for r in R)));bad=[r for r in R if r[4]>r[3]-.12];print(len(bad),bad[:40]);json.dump([r[0] for r in bad],open('rezy_bad.json','w'));json.dump(R,open('rezy_por.json','w'))
