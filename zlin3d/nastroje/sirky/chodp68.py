"""Chodníky u obrubníku (zv), do kterých zasáhla rozšířená vozovka, posune kolmo ven za její okraj. python3 chodp68.py [zapis]; po osy68+opr67+pp68."""
import json,sys,numpy as np
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
Z='/home/user/Claud/zlin3d/';C=json.loads(json.loads(open('cst.txt').read()[5:]));O=json.load(open('osy68.json'));S=json.load(open(Z+'zlin_sirky.json'));D=json.load(open(Z+'zlin.json'));N=len(D['r'])
ln=lambda c:np.array(c[4],float).reshape(-1,2)
RD=[(c[0],LineString(ln(c)),c[2]) for c in C if str(c[0]) in O and len(ln(c))>1 and c[1] in('residential','tertiary','primary','secondary','unclassified','service','living_street')]
AV=[Polygon(np.array(q[1]).reshape(-1,2)).buffer(0) for q in S['av']];AT=STRtree(AV);B=[Polygon(np.array(b[4][0]).reshape(-1,2)).buffer(0) for b in D['b'] if len(b[4][0])>7 and b[1]!=99];BT=STRtree(B)
RP=[r[1].buffer(r[2]/2,cap_style=2) for r in RD];RT=STRtree(RP);R,ZB,PP=json.loads(json.loads(open('rds2.txt').read()[5:]));ox={e[0]:e for e in S['ox']};n=0;M=0;UZ={578,691,900,1491,2093,3048,3049,3371,3939,3978,4310,4438,4455,4499,2052,4327};NH=[]
for c in C:
    if not c[5] or c[1] not in('footway','cycleway','path') or c[0]>=N or len(ln(c))<2:continue
    p=ln(c);L=LineString(p)
    if c[0] in(3655,959):continue
    w=.85 if c[0] in UZ else c[2]/2
    idx=RT.query(L.buffer(w))
    if not len(idx):continue
    s=np.linspace(0,L.length,max(2,int(L.length/3)+1));Q=np.array([L.interpolate(v).coords[0] for v in s]);s0=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    t=np.unique(np.r_[s,s0].round(3));Q=np.array([L.interpolate(v).coords[0] for v in t]);T=np.gradient(Q,t,axis=0);T/=np.hypot(*T.T)[:,None]+1e-9;sh=np.zeros(len(Q));dr=np.zeros((len(Q),2))
    for i in idx:
        a,W=RD[i][1],RD[i][2];ae=unary_union([RP[i]]+[AV[j] for j in AT.query(RP[i]) if AV[j].distance(RP[i])<.3])
        for k,q in enumerate(Q):
            P=Point(q);v=a.project(P);f=np.array(a.interpolate(v).coords[0]);d=np.hypot(*(q-f))
            if d>W/2+w+4 or d<1 or v<.01 or v>a.length-.01:continue
            g=np.array(a.interpolate(min(v+1,a.length)).coords[0])-np.array(a.interpolate(max(v-1,0)).coords[0]);g/=np.hypot(*g)
            if abs(g@T[k])<.93:continue
            u=(q-f)/d;y=0
            while y<3.2 and ae.distance(Point(q+u*y))<w+.12:y+=.05
            if y<3.2 and y>sh[k]:sh[k]=y;dr[k]=u
    if sh.max()<.3:continue
    k=np.exp(-.5*((t[:,None]-t[None])/2.5)**2);m=np.maximum(sh,(k@sh)/k.sum(1));
    for i in range(len(Q)):
        if not dr[i].any():j=np.argmin(np.where(sh>0,abs(t-t[i]),1e9));dr[i]=dr[j]
    X=Q+dr*m[:,None];li=LineString(X).simplify(.06);b=li.buffer(w);h=[j for j in BT.query(b) if B[j].intersection(b).area>1.5 and B[j].intersection(L.buffer(w)).area<B[j].intersection(b).area-1]
    print(c[0],'posun max',sh.max().round(2),'délka',int((sh>.2).sum()*3),'dům' if h else '',X[sh.argmax()].round(0).tolist())
    NH.append((c[0],*X[sh.argmax()],p,np.array(li.coords)))
    if h:continue
    new=np.round(np.array(li.coords),2).ravel().tolist();o=D['r'][c[0]];n+=1
    if c[0] in ox and len(ox[c[0]][5])==1:ox[c[0]][5]=[new]
    elif c[0] not in ox:S['ox'].append([c[0],o[3][0],o[3][1],0,0,[new]])
    else:print('   víc částí, vynechán');continue
    if c[0] in UZ:next(e for e in S['ox'] if e[0]==c[0])[4]=1.7
    z=0
    for r in R:
        q=np.array(r[2],float).reshape(-1,2)
        if r[0]!=0 or abs(q-Q[abs(q[0]-Q).sum(1).argmin()]).max()>L.length+9:continue
        PT=[Point(v) for v in q];dd=np.array([L.distance(v) for v in PT])
        if dd.max()>1.7 or LineString(q).length<4:continue
        y=np.array([L.project(v) for v in PT]);q=q+np.c_[np.interp(y,t,m*dr[:,0]),np.interp(y,t,m*dr[:,1])];r[2]=np.round(q,2).ravel().tolist();z+=1;M+=1
    if not z:print('   není v rds2')
print('chodníků',n,'v rds2',M)
if 'zapis' in sys.argv:json.dump(S,open(Z+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False);open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
if 'nahled' in sys.argv:
    import autg_f as g;from PIL import Image,ImageDraw
    V=json.load(open('/dev/shm/chp.json')) if 0 else NH;s=230;r=9;im=Image.new('RGB',(s*7,s*((len(V)+6)//7)))
    for i,(k,x,z,old,new) in enumerate(V):
        t=g.vyr(x,z,r,s).point(lambda v:min(255,int((v/255)**.7*255)));d=ImageDraw.Draw(t);f=lambda p:[(float((q[0]-x+r)*s/2/r),float((q[1]-z+r)*s/2/r)) for q in p]
        for j in RT.query(Point(x,z).buffer(15)):
            q=RP[j];[d.line(f(h.exterior.coords),fill=(0,200,255)) for h in getattr(q,'geoms',[q])]
        for j in AT.query(Point(x,z).buffer(15)):
            q=AV[j];[d.line(f(h.exterior.coords),fill=(255,0,255)) for h in getattr(q,'geoms',[q])]
        for q,c in((old,(255,60,60)),(new,(60,255,60))):
            b=LineString(q).buffer(1.1,cap_style=2);[d.line(f(h.exterior.coords),fill=c) for h in getattr(b,'geoms',[b])]
        d.text((2,1),str(k),fill=(255,255,0));im.paste(t,(i%7*s,i//7*s))
    im.save('chp.png')
if 'zapis' in sys.argv:
    # Gahurova: cyklopruh a chodník jsou na ortofotu jedna plocha, bez trávy mezi
    f=lambda i,p:[i,D['r'][i][3][0],D['r'][i][3][1],0,0,[p]]
    S['ox']+=[f(3510,[-288.8,222.5,-297.9,226.7,-310.8,234,-309.26,237.64,-288.86,285.14,-287.9,288]),f(3511,[-327.8,216.7,-322.9,224.9,-321.7,226.9,-320.1,229.3,-317.6,233,-315.3,234.4,-313,234.3,-310.8,234,-308,235.4,-304.74,242.86,-284.44,289.56])];json.dump(S,open(Z+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False)
