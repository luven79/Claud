"""chyu.py – přesné chybějící kusy: původní půdorys (OSM/RÚIAN) mínus všechno, co model kreslí; jen kde laser vidí střechu -> chyu.json"""
import sys;sys.argv=['x'];exec(open('chyz.py').read().split("ST=STRtree")[0])
exec(open('hra78.py').read().split("def rozhod")[0].replace("Z='/home","Z_='/home").replace("Z+'","Z_+'")) if 0 else None
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];G=np.load('t5/G0.npy')
import re
from shapely import contains_xy
hs=re.search(r"const HROM=new Set\(\[([\d,]+)\]",open('r55.html').read()).group(1);HR=set(map(int,hs.split(',')))
def dmr(x,z):
    i=np.clip(((z+6800)/2).round().astype(int),0,G.shape[0]-1);j=np.clip(((x+7250)/2).round().astype(int),0,G.shape[1]-1);return G[i,j]
RB=[r.buffer(.2) for r in R];O=[]
for s,i,P in S:
    if s=='n' and i in HR or P.area<14:continue
    U=P
    for j in RT.query(P):
        U=U.difference(RB[j])
        if U.is_empty:break
    U=U.buffer(-.75).buffer(.75,join_style=2)
    for g1 in getattr(U,'geoms',[U]):
        if g1.area<9:continue
        a,b,c,d=g1.bounds;X,Z1=np.meshgrid(np.arange(a+.25,c,.5),np.arange(b+.25,d,.5));m=contains_xy(g1.buffer(-.4),X,Z1)
        if m.sum()<8:continue
        x,z=X[m],Z1[m];h=np.asarray(dsm(x-.75,z+.35))-dmr(x,z)
        if np.median(h)>2.1:O.append([s,i,round(P.area),round(g1.area,1),round(float(np.median(h)),1),round(float(h.std()),1),[round(v,2) for q in g1.exterior.coords[:-1] for v in q]])
O.sort(key=lambda q:-q[3]);json.dump(O,open('chyu.json','w'));print(len(O),sum(q[3] for q in O))
for q in O:print(q[:6],round(np.mean(q[6][::2])),round(np.mean(q[6][1::2])))
