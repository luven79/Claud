"""delz.py: delk.json -> druhé kolo dělení budov podle laseru (cast2.json, vloží se do zlin_casti.json za značku 0)"""
import json,pickle,math,collections,re,numpy as np
from shapely.geometry import Polygon,box
from shapely import affinity
S='/tmp/claude-0/s/296628641854/scratchpad/';R=json.load(open(S+'delk.json'));J=json.loads(open(S+'ringy2.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
B=pickle.load(open(S+'strv4_71.pkl','rb'));ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];G0=np.load(S+'t5/G0.npy')
src=open(S+'r55.html').read();FOTO=set(map(int,json.JSONDecoder().raw_decode(src,src.index('const FOTOD=')+12)[0].keys()))
r5=lambda v:math.floor(v*100+.5);KEY=lambda p:[r5(p[0]),r5(p[1]),(r5(p[2])+r5(p[3]))*100+len(p)];dup=collections.Counter(tuple(KEY(q[0][0])) for q in J if q and len(q[0][0])>3)
g=[r for r in R if r['sd']<.8 and r['cis']>.72 and r['pok']>.75 and r['nadz']>=2 and r['i'] not in(867,1390)];by=collections.defaultdict(list);[by[r['i']].append(r) for r in g];O=[];c=collections.Counter();ID=[]
gr=lambda x,z:G0[((np.asarray(z)+6800)/2).astype(int).clip(0,G0.shape[0]-1),((np.asarray(x)+7250)/2).astype(int).clip(0,G0.shape[1]-1)]
def rg(P):return [[round(v*10) for p in list(r.coords)[:-1] for v in p] for r in [P.exterior,*P.interiors]]
for i,L in by.items():
    st,a=B[i];ring=J[i][0]
    if i in FOTO:c['fasáda z fotek']+=1;continue
    if dup[tuple(KEY(ring[0]))]>1:c['dvojí klíč']+=1;continue
    x,z,h=a[:,0]+.5,a[:,1]+.5,a[:,2]/10;P=Polygon(np.reshape(ring[0],(-1,2)),[np.reshape(r,(-1,2)) for r in ring[1:]]).buffer(0)
    if L[0]['celek']>=.86:
        if np.percentile(h,90)-np.percentile(h,25)>.9:c['šikmá celá']+=1;continue
        O.append(KEY(ring[0])+[0,[round(L[0]['yl']*10),1,0]]);ID.append(i);c['posun']+=1;continue
    Q=[];M=P;zb=np.ones(len(x),bool)
    for r in L:
        b=r['box'];K=affinity.rotate(box(b[0],b[2],b[1],b[3]),math.degrees(r['th']),origin=(0,0));d=M.intersection(K);M=M.difference(K)
        for p in getattr(d,'geoms',[d]):
            if p.geom_type=='Polygon' and p.area>12:Q.append((p,r['yl']))
        u=x*math.cos(r['th'])+z*math.sin(r['th']);v=-x*math.sin(r['th'])+z*math.cos(r['th']);zb&=~((u>b[0]-.5)&(u<b[1]+.5)&(v>b[2]-.5)&(v<b[3]+.5))
    if zb.sum()<15 or np.percentile(h[zb],85)-np.percentile(h[zb],20)>.6:c['šikmý zbytek']+=1;print('šikmý',i,st,L[0]['nb'],L[0]['dh'],L[0]['x'],L[0]['z']);continue
    ym=float(np.median(h[zb]));M=M.buffer(-.25,join_style=2).buffer(.25,join_style=2);T=[(p,ym) for p in getattr(M,'geoms',[M]) if p.area>4]
    out=[]
    for p,y in sorted(T,key=lambda q:-q[0].area)+Q:
        p=p.simplify(.05);e=np.array(p.exterior.coords);hh=y-float(gr(e[:,0],e[:,1]).mean());out.append([rg(p),round(y*10),0,1 if hh>4.2 or hh>2.9 and p.area>70 else 0])
    O.append(KEY(ring[0])+[1,out]);ID.append(i);c['díly']+=1
json.dump(O,open(S+'cast2.json','w'),separators=(',',':'));json.dump(ID,open(S+'cast2i.json','w'));print(len(O),c)
