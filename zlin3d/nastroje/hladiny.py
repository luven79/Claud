# budovy s více výškami (haly, školy, Svit): rozřezání půdorysu podle skoků v laseru; -> hladiny.json {id:[styl,[[obrys dm],výška okapu dm],…]}
import json,math,sys,numpy as np,shapely,re,os
from PIL import Image
from shapely.geometry import Polygon,box
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'));N=1250;S=np.empty((8*N,6*N),np.int16)
for j in range(8):
    for i in range(6):S[j*N:(j+1)*N,i*N:(i+1)*N]=np.load(f'dsm/{i}_{j}.npy')
G=np.load('dmr2.npy',mmap_mode='r');MST={'house','plain','shed','brick','panelak','bata','panel','obec','hbrick','kgrey','kbrick'}
A9=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'));PR=set(json.load(open('pryc.json'))[0]);J=open('r40.html').read()
DILY=set(map(int,re.findall(r'\d+',re.search(r'DILY=new Set\(\[(.*?)\]',J).group(1)))) if re.search(r'DILY=new Set\(\[',J) else set();print('DILY',len(DILY))
OT={}
def ort(xs,zs):
    o=np.zeros((len(xs),3));X=((xs+3500)*2).astype(int);Z=((zs+6800)*2).astype(int)
    for i in np.unique(X//2500):
        for j in np.unique(Z//2500):
            m=(X//2500==i)&(Z//2500==j)
            if not m.any():continue
            if (i,j) not in OT:OT[i,j]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB'))
            o[m]=OT[i,j][Z[m]-j*2500,X[m]-i*2500]
    return o
def cena(v):
    m=np.median(v);return float(np.minimum(np.abs(v-m),6).sum())
def rez(P,p,w,v,hl):
    E=cena(v)
    if hl>=5 or len(v)<40 or E/len(v)<.55:return [(P,v)]
    x0,y0,x1,y1=P.bounds;best=None
    for ax,(a0,a1,q) in enumerate(((x0,x1,p),(y0,y1,w))):
        for c in np.arange(a0+3,a1-2.9,1.):
            A=q<c;n=int(A.sum())
            if n<14 or len(v)-n<14:continue
            s=cena(v[A])+cena(v[~A])
            if best is None or s<best[0]:best=(s,ax,c,A)
    if best is None or E-best[0]<max(.13*E,28):return [(P,v)]
    _,ax,c,A=best;Pa=P.intersection(box(x0-1,y0-1,c,y1+1) if ax==0 else box(x0-1,y0-1,x1+1,c));Pb=P.difference(Pa);o=[]
    for Q,k in((Pa,A),(Pb,~A)):
        gs=[g for g in(Q.geoms if hasattr(Q,'geoms') else [Q]) if g.geom_type=='Polygon' and g.area>3]
        if len(gs)==1:o+=rez(gs[0],p[k],w[k],v[k],hl+1);continue
        for g in gs:
            kk=k&shapely.contains_xy(g,p,w)
            if kk.sum()>=8:o+=rez(g,p[kk],w[kk],v[kk],hl+1)
    return o
V=json.load(open('vyska_all.json'));out={};cnt=[0]*5
for r in V:
    q,st,h,m,_,df,mr,t,ar,cx,cz=r[:11]
    if st not in MST or mr or q in PR or q in DILY or q==1399 or q==867 and 0:continue
    if cx<-2400 and cz<-4600 or str(q) in A9['c']:continue
    g=D['b'][q][4]
    if len(g)>1 or D['b'][q][1]>.5:cnt[4]+=1;continue
    P=Polygon(np.array(g[0]).reshape(-1,2)).buffer(0)
    if P.geom_type!='Polygon':continue
    a=np.array(P.exterior.coords);d=np.diff(a,axis=0);L=np.hypot(d[:,0],d[:,1]);u=np.angle((L*np.exp(4j*np.arctan2(d[:,1],d[:,0]))).sum())/4;co,si=math.cos(u),math.sin(u)
    x0,z0,x1,z1=P.bounds;xs,zs=np.meshgrid(np.arange(math.floor(x0)+.5,x1),np.arange(math.floor(z0)+.5,z1));k=shapely.contains_xy(P.buffer(-.7),xs,zs);xs,zs=xs[k],zs[k]
    if len(xs)<8:continue
    xl,zl=xs-.75,zs+.35;v=S[(zl+6800).astype(int),(xl+3500).astype(int)]/100.;gr=np.array([G[int((z+6800)/2),int((x+3500)/2)]-224.44 for x,z in zip(xs,zs)]);C=ort(xl,zl);ok=~((C[:,1]>C[:,0]+7)&(C[:,1]>C[:,2]+4)&(C.sum(1)<390)&(v-gr>3));
    if ok.sum()<max(8,.35*len(v)):cnt[3]+=1;continue
    xs,zs,v,gr=xs[ok],zs[ok],v[ok],gr[ok];gm=float(np.median(gr))
    R=Polygon([(x*co+z*si,-x*si+z*co) for x,z in P.exterior.coords]);c=rez(R,xs*co+zs*si,-xs*si+zs*co,v,0)
    while len(c)>1:      # úzké proužky (posun obrysu proti laseru) patří k sousedovi s nejdelší společnou stěnou
        bad=[k for k,(Q,_) in enumerate(c) if Q.buffer(-1.7).is_empty]
        if not bad:break
        k=min(bad,key=lambda k:c[k][0].area);Q=c[k][0];sh=[(Q.buffer(.05).intersection(c[l][0].boundary).length if l!=k else -1) for l in range(len(c))];l=int(np.argmax(sh));U=Q.union(c[l][0]).buffer(.02,join_style=2).buffer(-.02,join_style=2)
        if U.geom_type!='Polygon' or len(U.interiors):U=c[l][0]
        c[l]=(U,c[l][1]);c.pop(k)
    o=[]
    for Q,vv in c:
        y=float(np.median(vv));gg=gm if len(c)==1 else float(np.median(gr))
        if y-gg<1.8:continue
        Q2=Q.buffer(-.4,join_style=2).buffer(.4,join_style=2);Q2=max(Q2.geoms,key=lambda g:g.area) if hasattr(Q2,'geoms') and len(Q2.geoms) else Q2
        if Q2.is_empty:continue
        cc=np.array(Q2.simplify(.15).exterior.coords)[:-1];o.append([np.round(np.stack([cc[:,0]*co-cc[:,1]*si,cc[:,0]*si+cc[:,1]*co],1)*10).astype(int).ravel().tolist(),int(round(y*10)),round(Q.area)])
    if not o:cnt[2]+=1;print('nic',q,st,ar,m);continue
    if len(o)==1 and len(c)==1 and abs(df)<1.2:cnt[0]+=1;continue
    o.sort(key=lambda e:-e[2]*(e[1]/10-gm));out[q]=[st,[e[:2] for e in o]];cnt[1]+=1
TEP=[[386,[-1102.2,175.7,-1073,164.3,-1083.3,138.2,-1112.5,149.6]],[272,[-1102.2,175.7,-1073,164.3,-1070.4,170.8,-1099.6,182.2]],[207,[-1099.6,182.2,-1077.3,173.5,-1075.5,178.1,-1097.8,186.9]],[161,[-1077.3,173.5,-1070.4,170.8,-1067.1,179.3,-1090.7,188.5,-1092.2,184.7,-1075.5,178.1]],[75,[-1067.1,179.3,-1090.7,188.5,-1084.9,203.4,-1061.2,194.1]],[163,[-1097.8,186.9,-1092.2,184.7,-1087.8,196,-1093.4,198.2]],[125,[-1093.4,198.2,-1087.8,196,-1082.2,210.2,-1087.8,212.3]],[-36,[-1084.9,203.4,-1061.2,194.1,-1058.5,201,-1082.2,210.2]]]
out[1163]=['bata',[[[int(round(v*10)) for v in r],y] for y,r in TEP]]   # teplárna Svit: části odečtené z laseru ručně
json.dump(out,open('hladiny.json','w'),separators=(',',':'));import collections
print('beze změny',cnt[0],'nově',cnt[1],'pryč',cnt[2],'strom',cnt[3],'dvůr/průjezd',cnt[4],sorted(collections.Counter(len(o[1]) for o in out.values()).items()),os.path.getsize('hladiny.json'))
