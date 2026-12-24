import json,numpy as np
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import substring
from shapely.strtree import STRtree
P='/tmp/claude-0/s/296628641854/scratchpad/'
Z={r[0]:r for r in json.load(open(P+'foto/zarov.json'))};U=json.load(open('/home/user/Claud/zlin3d/zlin_ulice.json'));N=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'))['n']
G={i+14730:Polygon(np.array(q[0]).reshape(-1,2)/10).buffer(0) for i,q in enumerate(N) if q[2]!=7};KK=list(G);TR=STRtree([G[k] for k in KK])
W={5:6.5,21:6.5};AX={n:LineString(np.array(U[n][3]).reshape(-1,2)) for n in(4,5,21,3)};HW={n:(W.get(n) or U[n][1])/2 for n in AX}
hit=lambda g:any(G[KK[j]].intersects(g) for j in TR.query(g))
sid={};out={'c':[],'r':[],'p':[],'v':[],'h':[]}
def off(n,s0,s1,d):          # rovnoběžka s osou, d>0 vpravo ve směru osy (x východ, z jih)
    L=AX[n];pts=[]
    for s in np.arange(s0,s1+.01,3 if s1-s0>3 else max(.5,s1-s0)):
        s=min(max(s,.01),L.length-.01);a=np.array(L.interpolate(max(0,s-.6)).coords[0]);b=np.array(L.interpolate(min(L.length,s+.6)).coords[0]);t=(b-a)/np.hypot(*(b-a));c=np.array(L.interpolate(s).coords[0]);pts.append(c+np.array([-t[1],t[0]])*d)
    return np.array(pts)
def S(n,k):return AX[n].project(Point(Z[k][1],Z[k][2]))
def side(n,k,R):             # strana ve směru jízdy -> znaménko vůči ose
    a=np.radians(Z[k][4]);s=S(n,k);L=AX[n];p=np.array(L.interpolate(max(0,s-1)).coords[0]);q=np.array(L.interpolate(min(L.length,s+1)).coords[0]);d=np.dot(q-p,[np.sin(a),-np.cos(a)]);return (1 if d>0 else -1)*(1 if R=='R' else -1)
def walk(n,ka,kb,R,gap=.12,w=1.7,col=0):
    s0,s1=sorted((S(n,ka),S(n,kb)));g=side(n,ka,R);pts=off(n,s0,s1,g*(HW[n]+gap+w/2));cur=[]
    for a,b in zip(pts,pts[1:]):
        if hit(LineString([a,b]).buffer(w/2-.25)):
            if len(cur)>1:out['c'].append([w,col,[round(float(v),2) for p in cur for v in p]])
            cur=[]
        else:
            if not cur:cur=[a]
            cur.append(b)
    if len(cur)>1:out['c'].append([w,col,[round(float(v),2) for p in cur for v in p]])
walk(5,126,142,'L');walk(21,195,221,'R');walk(21,221,223,'R',2.4);walk(21,223,231,'R');walk(21,225,229,'L',2.6,1.3,1)
walk(4,15,17,'R',2.2);walk(4,17,34,'R');walk(4,17,35,'L');walk(3,39,41,'L',1.8,1.6)
# ploty podle fotek: dům, silnice, druh, odsazení od chodníku (m), strana vjezdu (-1 vlevo při pohledu z ulice, 1 vpravo, 0 bez)
# druhy: 0-7 jako v Rackové, 8 světlá prkna + kamenné sloupky, 9 vodorovná prkna + kamenné sloupky, 10 plná betonová zeď 1,8, 11 tvarovky 1 m, 12 živý plot, 13 hnědé dílce + světlé sloupky, 14 kamenná zídka + tyče, 15 černé kované + šedé sloupky, 16 zelené pletivo s tkaninou
F=[(18547,5,14,.3,1),(17527,5,8,.3,1),(16486,5,8,.3,-1),(18801,5,0,.3,1),(18264,5,4,.3,-1),(18082,5,9,.3,-1),(17967,5,14,.3,1),(17906,5,2,.3,-1),(19385,5,11,.2,0),(17703,5,12,.3,-1),(17305,5,0,.6,0),(18887,5,3,.8,1),(17886,5,0,.6,1),(16952,5,1,.6,-1),
 (18675,21,10,1.6,-1),(18711,21,3,1.8,1),(18755,21,1,1.6,-1),(18680,21,16,.2,1),(19443,21,11,.2,-1),(17876,21,13,1.6,1),(16880,21,1,.8,1),(18342,4,0,1.2,1),(15564,4,0,.9,1),(18073,4,12,.5,0),(15303,21,3,2.5,1),
 (18431,21,15,1.4,1),(18006,21,15,1.4,1),(17859,21,2,1.2,0),(18156,21,2,1.6,-1),(18826,21,1,3,0),(18470,21,11,1.5,-1),(17420,4,2,.1,0),(18295,4,9,1,0),(18979,21,12,1,0),(18323,21,1,2,0),(18858,21,2,2.4,0),(16967,21,10,.6,0)]
for h,n,ty,od,vj in F:
    if h not in G:print('není',h);continue
    g=G[h];L=AX[n];s=[L.project(Point(p)) for p in g.exterior.coords];s0,s1=min(s)-2.5,max(s)+2.5;c=g.centroid;sm=L.project(c);a=np.array(L.interpolate(sm).coords[0]);q=np.array(L.interpolate(sm+1).coords[0]);t=q-a;sg=1 if -t[1]*(c.x-a[0])+t[0]*(c.y-a[1])>0 else -1
    front=g.distance(L);ch=any(LineString(np.array(x[2]).reshape(-1,2)).distance(c)<front+g.length/4 and np.sign(1)==1 for x in out['c'] if LineString(np.array(x[2]).reshape(-1,2)).distance(L.interpolate(sm))<HW[n]+4 and LineString(np.array(x[2]).reshape(-1,2)).distance(c)<c.distance(L))
    if any(np.isnan(v) for v in(sm,s0,s1)):print('nan',h);continue
    d=HW[n]+(1.95 if ch else .4)+od
    if d>front-.5:d=front-.45
    if d<HW[n]+(1.75 if ch else .3):print('bez plotu',h,round(front,1));continue
    # vlevo při pohledu z ulice: pro sg=1 (vpravo od osy) je to klesající s
    lo=sg*-1
    vg=None
    if vj:
        e=s0+2.6 if (vj*lo*-1<0) else s1-2.6;vg=(e-1.7,e+1.7)
    pts=[(s0,vg[0]),(vg[1],s1)] if vg else [(s0,s1)]
    for u0,u1 in pts:
        if u1-u0<1:continue
        for x0,x1 in zip(np.arange(u0,u1,3),list(np.arange(u0,u1,3)[1:])+[u1]):
            r=off(n,x0,x1,sg*d);p,q=r[0],np.array(off(n,x1,x1+.5,sg*d)[0])
            if not hit(LineString([p,q])):out['p'].append([*[round(float(v),2) for v in(*p,*q)],ty])
    if vg:
        m=sum(vg)/2;A=off(n,m,m+.5,sg*(HW[n]+.12))[0];cr=off(n,m,m+.5,sg*(d))[0];B=off(n,m,m+.5,sg*max(d+2,front+2.5))[0]
        if ch:C1=off(n,m,m+.5,sg*(HW[n]+1.82))[0];out['r'].append([round(float(v),2) for v in(*A,*C1)]+[3.6])
        k=1
        while k>.2 and hit(LineString([cr,cr+(B-cr)*k]).buffer(1.35)):k-=.1
        A2=off(n,m,m+.5,sg*(HW[n]+(1.82 if ch else .12)))[0];E=cr+(B-cr)*k;out['v'].append([round(float(v),2) for v in(*A2,*E)]+[3.2])
RUC=[(136,1.2,-2,-4.4,-9.2,4.5),(137,5.6,-2.6,8.4,-9.2,5)]   # vjezdy odečtené z ortofota
for k,ax,az,bx,bz,w in RUC:
    p=Z[k][1:3];L=np.hypot(bx-ax,bz-az);u=((bx-ax)/L,(bz-az)/L);a=(p[0]+ax,p[1]+az);m=(a[0]+u[0]*1.8,a[1]+u[1]*1.8)
    out['r'].append([round(float(v),2) for v in(*a,*m)]+[w]);out['v'].append([round(float(v),2) for v in(*m,p[0]+bx,p[1]+bz)]+[w-.6])
p=Z[31][1:3];out['p']+=[[round(float(p[0]+(-8.4+2.4*t/6)),2),round(float(p[1]-8.8+16.8*t/6),2),round(float(p[0]+(-8.4+2.4*(t+1)/6)),2),round(float(p[1]-8.8+16.8*(t+1)/6),2),17] for t in range(6)]
json.dump({**out,'w':W},open(P+'okoli42.json','w'),separators=(',',':'))
print({k:len(v) for k,v in out.items()},'chodníků m',round(sum(LineString(np.array(x[2]).reshape(-1,2)).length for x in out['c'])),'plotů m',round(sum(np.hypot(p[2]-p[0],p[3]-p[1]) for p in out['p'])))
