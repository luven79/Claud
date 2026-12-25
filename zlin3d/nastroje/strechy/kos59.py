"""kos59.py: kde laser nesedí s vykreslenou střechou, zkusí střechu z kostry půdorysu (valby/štíty, případně seříznutý vrch) → kos59.json"""
import json,pickle,sys,re,math,warnings,numpy as np
from multiprocessing import Pool
from shapely.geometry import Polygon
from shapely import contains_xy
from skel import norm,kostra
warnings.filterwarnings('ignore')
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];G0=np.load('t5/G0.npy')
D={q[0]:q for q in json.loads(json.loads(open('dum59.txt').read()[5:]))};M=pickle.load(open('strv4_59.pkl','rb'))
OK={'house','plain','brick','shed','panelak','panel','bata','obec','hbrick','kgrey','kbrick','zs','segment','kntb'}
V='\n'.join(l for l in open('r58_vydano.html').read().split('\n') if len(l)<20000)
_r=set();[_r.update(int(x) for x in g if x) for g in re.findall(r"i===(\d+)\b|\[(\d+),(?=['\[])|(?<![\d.])(\d+):(?= ?[\d.'\"\[{])|D\.b\[(\d+)\]|\"[a-z]\",(\d+)\]",V)]
def lad(t,y):
    k=np.ones(len(y),bool)
    for _ in range(4):
        tt,yy=t[k],y[k]
        if tt.var()<.03 or k.sum()<8:return None
        s=((tt-tt.mean())*(yy-yy.mean())).mean()/tt.var();e=yy.mean()-s*tt.mean();r=abs(y-e-s*t);k=r<=max(.3,np.quantile(r,.85))
    return e,s
def one(i):
    d=D[i];a=np.array(M[i][1],float).reshape(-1,3);s=set(map(tuple,a[:,:2].astype(int)));c=np.array([all((x+p,z+q) in s for p in(-1,0,1) for q in(-1,0,1)) for x,z in a[:,:2].astype(int)])
    P=a[c][:,:2]+.5;y=a[c][:,2]/10;v=np.asarray(dsm(P[:,0],P[:,1]),float);n=np.isfinite(v);P,y,v=P[n],y[n],v[n]
    if len(v)<14:return None
    e0=float(np.mean(abs(y-v)))
    if e0<.3 or np.percentile(v,90)-np.percentile(v,10)<1:return None
    try:
        Q=Polygon(np.array(d[1][0]).reshape(-1,2),[np.array(q).reshape(-1,2) for q in d[1][1:]]).buffer(0)
        if Q.geom_type!='Polygon':return None
        R=norm(Q)
        if sum(map(len,R))>44:return [i,'složitý',e0]
        K=None
        for sd in(1,2,3,4):
            K=kostra(R,sd)
            if K and K[2]<.01 and all(f for _,f in K[0]):break
            K=None
        if not K:return [i,'kostra',e0]
    except Exception as ex:return [i,'chyba '+str(ex)[:40],e0]
    F,E,_=K;fi=np.full(len(v),-1);
    for j,(k,f) in enumerate(F):fi[contains_xy(Polygon([q[:2] for q in f]).buffer(.03),P[:,0],P[:,1])]=j
    ok=fi>=0;P,y,v,fi=P[ok],y[ok],v[ok],fi[ok]
    if len(v)<14:return None
    T=np.stack([P@e[1]-e[2] for e in E],1);t=T[np.arange(len(v)),fi]
    # štíty: trojúhelníkové plochy, sousední hrany skoro rovnoběžné
    G=[];n0=0
    for j,(k,f) in enumerate(F):
        if len(f)!=3:continue
        ed=E[k];nb=[q for q,(k2,f2) in enumerate(F) if q!=j and any(math.dist(p[:2],ed[3])<.05 for p in f2) and any(p[2]<.05 for p in f2) and (math.dist(E[k2][4],ed[3])<.05)]+[q for q,(k2,f2) in enumerate(F) if q!=j and math.dist(E[k2][3],ed[4])<.05]
        if len(nb)!=2:continue
        d1,d2=E[F[nb[0]][0]][0],E[F[nb[1]][0]][0]
        if d1@d2>-.985:continue
        G.append((j,nb))
    best=None
    for cap in[None]+[c for c in np.arange(1.,t.max()-.6,.5)]:
        tc=lambda q:q if cap is None else np.minimum(q,cap)
        g=set()
        for _ in range(3):
            tt=t.copy()
            for j,nb in G:
                if j in g:m=fi==j;tt[m]=np.minimum(T[m][:,nb[0]],T[m][:,nb[1]])
            r=lad(tc(tt),v)
            if r is None:break
            g2=set()
            for j,nb in G:
                m=fi==j
                if m.sum()<2:
                    if j in g:g2.add(j)
                    continue
                eh=abs(r[0]+r[1]*tc(t[m])-v[m]).mean();eg=abs(r[0]+r[1]*tc(np.minimum(T[m][:,nb[0]],T[m][:,nb[1]]))-v[m]).mean()
                if eg<eh:g2.add(j)
            if g2==g:break
            g=g2
        if r is None or not .12<r[1]<2.2:continue
        er=float(np.mean(abs(r[0]+r[1]*tc(tt)-v)))+(0 if cap is None else .04)
        if best is None or er<best[0]:best=(er,r[0],r[1],cap,sorted(g))
    if best is None:return [i,'sklon',e0]
    gz=float(np.median(G0[np.clip(((P[:,1]+6800)/2).astype(int),0,G0.shape[0]-1),np.clip(((P[:,0]+7250)/2).astype(int),0,G0.shape[1]-1)]))
    if best[1]-gz<1.7:return [i,'okap nízko',e0,best[0]]
    X,Z=P.mean(0)
    return [i,'ok' if best[0]<.5 and best[0]<.62*e0 else 'horší',round(e0,2),round(best[0],2),round(best[1],2),round(best[2],3),None if best[3] is None else float(best[3]),[(j,nb) for j,nb in G if j in best[4]],len(a),round(X,1),round(Z,1),d[2],1 if i in _r else 0,d[11],len(v),round(best[1]-gz,1),sd]
if __name__=='__main__':
    ids=[o[0] for o in json.load(open('plo59.json')) if o[5]>.3 and o[0] in D and D[o[0]][2] in OK and not D[o[0]][6]]
    ids+=[i for i,(st,l) in M.items() if 120<=len(l)*1 and 0]
    print(len(ids))
    with Pool(6) as p:R=[r for r in p.imap_unordered(one,ids,20) if r]
    json.dump(R,open('kos59.json','w'),default=float);import collections
    print(collections.Counter(r[1] for r in R));q=[r for r in R if r[1]=='ok'];print('m2',sum(r[8] for r in q),'ruční',sum(r[12] for r in q),'s cap',sum(r[6] is not None for r in q))
    q.sort(key=lambda r:-(r[2]-r[3])*r[8])
    for r in q[:30]:print(r)
