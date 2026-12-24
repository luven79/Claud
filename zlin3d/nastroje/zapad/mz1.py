import json,re,numpy as np,collections
from shapely.geometry import LineString,Point
from shapely.ops import substring
Z='/home/user/Claud/zlin3d/';M='/tmp/claude-0/s/296628641854/scratchpad/mal/'
ls=lambda r:LineString(np.array(r).reshape(-1,2))
W=json.load(open(M+'zapad.json'));RL=[(ls(r[3]),r,q) for q,r in enumerate(W['r'])]
D=json.load(open(Z+'zlin.json'));RL+=[(ls(r[3]),r,-1-q) for q,r in enumerate(D['r']) if len(r[3])>=4 and min(r[3][::2])<-3450]
S=np.vstack([np.hstack([np.load(M+f'dsm/{i}_{j}.npy') for i in(-3,-2,-1)]) for j in(5,6,7)]).astype('f4')/100;G=np.load(M+'dmr2.npy')-224.4413
out=[]
for l in(73,67,77):
    for a,g in json.load(open(M+f'cuzkv/ZABAGED_POLOHOPIS_{l}.json')):
        for r in g:
            if len(r)<4:continue
            L=ls(r);c=L.centroid;n=L.length
            if not(-7200<c.x<-3440 and -520<c.y<3180):continue
            e0,e1=Point(L.coords[0]),Point(L.coords[-1]);b=None
            for p,rr,q in RL:
                if p.distance(c)>14:continue
                t0,t1=p.project(e0),p.project(e1)
                if abs(t1-t0)<.55*n:continue
                d=(p.interpolate(t0).distance(e0)+p.interpolate(t1).distance(e1)+p.distance(c))/3
                if d>5:continue
                if b is None or d<b[0]:b=(d,rr,q,min(t0,t1),max(t0,t1),p)
            smp=[(S[int(z+550),int(x+7250)],G[int((z+550)/2),int((x+7250)/2)]) for x,z in [L.interpolate(t,normalized=True).coords[0] for t in(.1,.3,.5,.7,.9)]]
            out.append(dict(l=l,L=[list(v) for v in L.coords],n=n,r=b and dict(d=round(b[0],1),cl=b[1][0],w=b[1][1],nm=b[1][2],q=b[2],L=[list(v) for v in substring(b[5],b[3],b[4]).coords],F=b[1][3])))
            print(len(out)-1,l,round(c.x),round(c.y),'L',round(n,1),b and(b[1][:3],round(b[0],1),b[2]),'nad dnem',[round(float(p-q),1) for p,q in smp],{k:v for k,v in a.items() if 'typ' in k and k.endswith('_p')})
json.dump(out,open(M+'mostz.json','w'))
RU=json.load(open(M+'cuzkv/RUIAN_4.json'));RO=json.load(open('/tmp/claude-0/s/296628641854/scratchpad/cuzkv/RUIAN_4.json'))
C=collections.Counter()
for a,g in RU+RO:
    for r in g:
        if len(r)<4:continue
        L=ls(r);m=sum(Point(p).y>3180 for p in L.coords)/len(L.coords)
        if m>0:C[(a['nazev'],round(L.centroid.x,-2),round(L.centroid.y,-2),round(L.length*m))]+=1
for k in sorted(C,key=lambda k:k[1]):print(k)
