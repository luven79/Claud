import json,math,os,numpy as np,collections
from PIL import Image,ImageDraw,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
D=json.load(open(Z+'zlin.json'));W=json.load(open(Z+'zlin_zapad.json'));R=json.load(open(S+'tok/cuzkv/ZABAGED_POLOHOPIS_93.json'))
G=[(LineString(np.array(l).reshape(-1,2)),a['typtoku_p'][:3]=='pod') for a,g in R for l in g if len(l)>=4];T=STRtree([g for g,_ in G])
MD=D['wl']+W['wl'];nz=len(D['wl']);print(len(D['wl']),len(W['wl']),W['wl'][0][:2]);out={};ch=[0,0]
for i,w in enumerate(MD):
    if w[0]=='river' or len(w[2])<4:continue
    L=LineString(np.array(w[2],float).reshape(-1,2));tu=bool(len(w)>3 and w[3]);n=max(1,round(L.length/4));st=[]
    for k in range(n):
        p=L.interpolate((k+.5)/n,normalized=True);c=[(G[j][0].distance(p),G[j][1]) for j in T.query(p.buffer(9))];c=[q for q in c if q[0]<9]
        st.append(min(c)[1] if c else tu)
    if n>=5:                                       # krátké výkyvy vyhladit
        for k in range(1,n-1):
            if st[k-1]==st[k+1]!=st[k]:st[k]=st[k-1]
    if all(s==tu for s in st):continue
    runs=[];s=0
    while s<n:
        e=s
        while e+1<n and st[e+1]==st[s]:e+=1
        a,b=L.length*s/n,L.length*(e+1)/n;pts=[L.interpolate(a),*[Point(c) for c in L.coords if a+.3<L.project(Point(c))<b-.3],L.interpolate(b)]
        runs.append([int(st[s]),[round(v,1) for p in pts for v in(p.x,p.y)]]);ch[int(st[s])]+=b-a if st[s]!=tu else 0;s=e+1
    out[i]=runs
print('změněno toků',len(out),'nově otevřeno m',round(ch[0]),'nově pod zemí m',round(ch[1]))
M=STRtree([LineString(np.array(w[2],float).reshape(-1,2)) for w in MD if len(w[2])>=4]);MG=M.geometries;mi=0
for g,u in G:
    if u:continue
    n=max(1,int(g.length/10));miss=sum(1 for k in range(n) if not len([1 for j in M.query(g.interpolate((k+.5)/n,normalized=True).buffer(10)) if MG[j].distance(g.interpolate((k+.5)/n,normalized=True))<10]))*g.length/n
    if miss>40:mi+=miss;print('chybí',round(miss),[round(v) for v in(*g.coords[0],*g.coords[-1])])
print('chybí m',round(mi));json.dump(out,open(S+'toky.json','w'),separators=(',',':'))
# chybějící otevřené potoky (mimo Rackovou): doplnit, pod silnicemi a domy vynechat
U=json.load(open(Z+'zlin_ulice.json'));ND=json.load(open(Z+'zlin_domy.json'))['n']+W['n']
from shapely.geometry import Polygon,box
from shapely.ops import unary_union,substring
RB=[LineString(np.array(r[3]).reshape(-1,2)).buffer((r[1] or 3)/2+1.3,cap_style=2) for r in D['r']+U+W['r'] if len(r[3])>=4];BB=[Polygon(np.array(b[4][0]).reshape(-1,2)).buffer(1.5) for b in D['b'] if len(b[4][0])>=6]+[Polygon(np.array(b[0]).reshape(-1,2)/10).buffer(1.5) for b in ND]
OB=RB+BB;TO=STRtree(OB);AR=box(-3480,-6780,3980,3180).union(box(-7240,-540,-3400,3180)).difference(box(-3800,-6350,-2350,-4850));WA=[Polygon(np.array(w[0]).reshape(-1,2)).buffer(1) for w in D['w']+W['w'] if len(w[0])>=6];TW=STRtree(WA)
new=[];tot=0
for g,u in G:
    if u or not g.intersects(AR):continue
    h=g.intersection(AR);near=[MG[j].buffer(10) for j in M.query(h.buffer(10))]
    if near:h=h.difference(unary_union(near))
    q=[OB[j] for j in TO.query(h)]+[WA[j] for j in TW.query(h)]
    if q:h=h.difference(unary_union(q))
    for l in getattr(h,'geoms',[h]):
        if l.geom_type=='LineString' and l.length>12:new.append([round(v,1) for c in l.simplify(.4).coords for v in c]);tot+=l.length
print('doplněno potoků',len(new),round(tot),'m')
out={k:v for k,v in out.items() if not all(-3800<x<-2350 and -6350<z<-4850 for r in v for x,z in [r[1][:2]])}
json.dump(out,open(S+'toky.json','w'),separators=(',',':'));json.dump(new,open(S+'toky_nove.json','w'),separators=(',',':'))
