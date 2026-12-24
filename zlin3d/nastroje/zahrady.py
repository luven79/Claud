# ploty.py x0,z0,x1,z1 : hranice pozemků -> kandidáti na plot a důkaz z detailního ortofota a laseru -> ploty_{jm}.json
import sys,json,math,os,collections,numpy as np
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
from shapely.geometry import LineString,Polygon,box,Point
from shapely.strtree import STRtree
from shapely.ops import linemerge,unary_union
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
BX=box(*map(float,sys.argv[1].split(',')));OUT=(sys.argv+[''])[2]
import glob
PA=[]
for fn in sorted(glob.glob(S+'par/*/cuzkv/RUIAN_5.json')):
    for a,g in json.load(open(fn)):
        if g:PA.append((a['id'],a['druhpozemkukod'],a.get('zpusobyvyuzitipozemku'),g))
seen=set();PA=[p for p in PA if not(p[0] in seen or seen.add(p[0]))]
W=json.load(open(Z+'zlin_zapad.json'));D=json.load(open(Z+'zlin.json'));N=json.load(open(Z+'zlin_domy.json'))['n'];U=json.load(open(Z+'zlin_ulice.json'))
pg=lambda r,k=1:Polygon((np.array(r,float)/k).reshape(-1,2)).buffer(0)
BU=[p for p in [pg(b[4][0]) for b in D['b'] if len(b[4][0])>=6]+[pg(b[0],10) for b in N+W['n']] if p.intersects(BX)];TB=STRtree(BU)
RD=[LineString(np.array(r[3]).reshape(-1,2)).buffer((r[1] or 3)/2-.2) for r in D['r']+U+W['r'] if len(r[3])>=4 and r[0]!='rail'];RD=[r for r in RD if r.intersects(BX)];TR=STRtree(RD)
# hrany pozemků: klíč podle konců (cm)
E=collections.defaultdict(list)
for q,(i,dr,vy,g) in enumerate(PA):
    for r in g:
        P=[(round(r[k],2),round(r[k+1],2)) for k in range(0,len(r),2)]
        for a,b in zip(P,P[1:]+P[:1]):
            if a!=b and BX.contains(Point(a)):E[(min(a,b),max(a,b))].append(q)
SUK={5,13,10,6}                                    # zahrada, zastavěná plocha a nádvoří, sad
kom=lambda q:PA[q][1]==14 and PA[q][2] in(16,17,15,14,18)
def druh(q):
    return 's' if PA[q][1] in SUK else 'k' if kom(q) else 'o'
# pletivo jen u zahrad a u dvorů rodinných domů, chat a usedlostí; jinde (centrum, areály) jen zdi a živé ploty, které vidí laser
RD3={}
for d in('cuzkv/','mal/cuzkv/'):
    for a,g in json.load(open(S+d+'RUIAN_3.json')):
        if a.get('zpusobvyuzitikod') in(2,7,8) and a.get('identifikacniparcela'):RD3[int(a['identifikacniparcela'])]=1
GOOD={q for q,p in enumerate(PA) if p[1] in(5,6) or p[1]==13 and int(p[0]) in RD3}
cand=[]
for (a,b),qs in E.items():
    t=''.join(sorted(druh(q) for q in set(qs)))
    if 's' not in t:continue
    cand.append((a,b,t,qs))
print('pozemků',len(PA),'hran',len(E),'kandidátů',len(cand))
# spojit hrany do čar podle dvojice pozemků
G=collections.defaultdict(list)
for a,b,t,qs in cand:G[tuple(sorted(set(qs)))+(t,)].append(LineString([a,b]))
L=[]
for k,v in G.items():
    m=linemerge(v) if len(v)>1 else v[0]
    for l in getattr(m,'geoms',[m]):L.append((l,k[-1],k[:-1]))
_c={}
def tile(a,b):
    if (a,b) not in _c:
        f=S+f'hi/{a}_{b}.jpg';_c[a,b]=np.asarray(Image.open(f).convert('RGB').resize((2000,2000))).astype('f4') if os.path.exists(f) and os.path.getsize(f)>30000 else None
        if len(_c)>40:_c.pop(next(iter(_c)))
    return _c[a,b]
def smp(X,Y):
    o=np.full(X.shape+(3,),np.nan,'f4');A=np.floor(X/250).astype(int);B=np.floor(Y/250).astype(int)
    for a,b in set(zip(A.ravel(),B.ravel())):
        t=tile(a,b)
        if t is None:continue
        m=(A==a)&(B==b);o[m]=t[np.clip(((Y[m]-b*250)*8).astype(int),0,1999),np.clip(((X[m]-a*250)*8).astype(int),0,1999)]
    return o
_d={}
def H(X,Y):
    i=np.floor((X+3500)/1250).astype(int);j=np.floor((Y+6800)/1250).astype(int);o=np.zeros(X.shape,'f4')
    for a,b in set(zip(i.ravel(),j.ravel())):
        if (a,b) not in _d:
            f=(S+'mal/dsm/' if a<0 else S+'dsm/')+f'{a}_{b}.npy';_d[a,b]=np.load(f,mmap_mode='r') if os.path.exists(f) else np.zeros((1250,1250),'i2')
        m=(i==a)&(j==b);o[m]=_d[a,b][np.clip((Y[m]+6800-b*1250).astype(int),0,1249),np.clip((X[m]+3500-a*1250).astype(int),0,1249)]/100.
    return o
GE=np.load(S+'dmr2.npy',mmap_mode='r');GW=np.load(S+'mal/dmr2w.npy',mmap_mode='r')
def GR(X,Y):
    w=X<-3500;return np.where(w,GW[np.clip(((Y+6800)/2).astype(int),0,4999),np.clip(((X+7250)/2).astype(int),0,1874)],GE[np.clip(((Y+6800)/2).astype(int),0,4999),np.clip(((X+3500)/2).astype(int),0,3749)])-224.4413
OF=np.arange(-14,15)*.125;res=[];TG=[]
green=lambda v:(2*v[...,1]-v[...,0]-v[...,2]>14)
gray=lambda v:(2*v[...,1]-v[...,0]-v[...,2]<9)&(v.sum(-1)>235)&(v[...,0]-v[...,2]<45)
C=collections.Counter()
for l,t,qs in L:
    n=l.length
    if n<2:continue
    m=max(1,round(n/3));ch=[]
    ty=''.join(sorted(str(PA[q][1]) for q in set(qs))) if t=='ss' else t
    for s in range(m):
        a,b=l.interpolate(n*s/m),l.interpolate(n*(s+1)/m);d=math.hypot(b.x-a.x,b.y-a.y);sg=LineString([a,b]) if d>.3 else None
        if sg is None:ch.append(('x',0));continue
        c=sg.centroid;bi=TB.query(sg.buffer(1.6))
        if any(BU[i].buffer(1.15).intersection(sg).length>.6*d or BU[i].intersection(sg).length>.25*d for i in bi) or any(RD[i].intersection(sg).length>.4*d for i in TR.query(sg)):ch.append(('x',0));continue
        nb=any(BU[i].distance(sg)<1.6 for i in bi)
        ux,uz=(b.x-a.x)/d,(b.y-a.y)/d;T=np.arange(.1,d,.125);X=a.x+ux*T[:,None]-uz*OF[None];Y=a.y+uz*T[:,None]+ux*OF[None];v=smp(X,Y)
        if np.isnan(v).any():ch.append(('?',0));continue
        p=np.median(v.sum(2),0);k=np.arange(9,20);lo=np.minimum(p[k-4],p[k+4]);hi=np.maximum(p[k-4],p[k+4]);rr=np.maximum(lo-p[k],p[k]-hi);r=float(rr.max());of=int(rr.argmax())
        W2=np.array([-3,-2,-1,0,1,2,3.]);tt=np.array([.2,.5,.8])*d;XX=(a.x+ux*tt)[:,None]-uz*W2;YY=(a.y+uz*tt)[:,None]+ux*W2;hh=np.median(H(XX,YY)-GR(XX,YY),0);hc=float(hh[2:5].max());ri=hc-float(max(hh[0],hh[6]))
        gc=float(green(v[:,9:20]).mean());gl=float(gray(v[:,:9]).mean());gr=float(gray(v[:,20:]).mean())
        e=1. if r>=18 or ri>.6 and not nb else .5 if r>=10 else 0.
        if .9<=hc<=3.1 and ri>.5 and not nb:kind='h' if gc>.45 else 'w' if gc<.25 else 'p'
        else:kind='p'
        if 'k' in t and min(gl,gr)>.72 and kind=='p':kind='g'
        ch.append((kind,e,hc,gc,of,r,float(np.std(v.sum(2)))))
    V=[c for c in ch if c[0] not in 'x?']
    if not V:continue
    F=np.mean([c[1] for c in V]);lim=.45 if 'k' in t or 'o' in t else .68 if ty in('135','513') or '13' in ty and '5' in ty else .52
    ofs=np.array([c[4] for c in V]);co=float((np.abs(ofs-np.median(ofs))<=2).mean());la=np.mean([c[0] in 'hw' for c in V])
    bl=min((BU[i].distance(l) for i in TB.query(l.buffer(22))),default=99)
    if len(V)>=4 and co<(.5 if bl<15 else .62) and la<.5:C['nesouvislé '+t]+=n;continue
    if len(V)<4 and n<9 and co<.6 and 'k' not in t:C['nesouvislé '+t]+=n;continue
    if bl>=22 and F<.8:C['v divočině '+t]+=n;continue
    if F<lim or len(V)*n/m<3:C['slabé '+t]+=1;continue
    K=[c[0] for c in ch]
    for s in range(1,m-1):                    # osamocený úsek jiného druhu srovnat se sousedy (vrata zůstanou)
        if K[s] in 'hwp' and K[s-1]==K[s+1] and K[s-1] in 'hwp':K[s]=K[s-1]
    s=0
    while s<m:
        if K[s] in 'x?':s+=1;continue
        e=s
        while e+1<m and K[e+1]==K[s]:e+=1
        kk=K[s];ln=(e-s+1)*n/m
        if kk in 'pg' and not any(q in GOOD for q in qs):kk='-'
        if kk=='g' and ln>7:kk='-'            # dlouhý zpevněný předěl = volná plocha, ne vrata
        if kk!='-':
            pp=[l.interpolate(n*q/m) for q in(s,e+1)];mid=[Point(c) for c in l.coords if n*s/m+.05<l.project(Point(c))<n*(e+1)/m-.05];pt=LineString([pp[0],*mid,pp[1]]).simplify(.12)
            hv=float(np.median([ch[q][2] for q in range(s,e+1) if len(ch[q])>2] or [0]));C[kk+' '+t]+=ln
            res.append([kk+('s' if 'k' in t or 'o' in t else ''),round(min(3.,max(1.,hv)),1) if kk in 'hw' else 0,[round(v,1) for c in pt.coords for v in c]])
        s=e+1
print({k:round(v) for k,v in C.items()})
# keře: zeleň 0,8–2,6 m na zahradách a v zástavbě, mimo ploty, domy a vozovky; bazény: tyrkysová plocha na zahradě
HB=[LineString(np.array(r[2]).reshape(-1,2)).buffer(1.1) for r in res if r[0][0]=='h'];TH=STRtree(HB) if HB else None
ZA=[(pg(g[0]),dr) for i,dr,vy,g in PA if dr in(5,13,10,6)];ZA=[z for z in ZA if z[0].intersects(BX)];from PIL import ImageDraw
x0,z0,x1,z1=[int(v) for v in BX.bounds];wi,he=x1-x0,z1-z0
def rast(P,k=1):
    im=Image.new('L',(wi*k,he*k));d=ImageDraw.Draw(im)
    for q in P:
        for g in getattr(q,'geoms',[q]):
            if g.geom_type=='Polygon':d.polygon([((x-x0)*k,(y-z0)*k) for x,y in g.exterior.coords],fill=1)
    return np.asarray(im)>0
zah=rast([z[0] for z in ZA]);dom=rast([b.buffer(1.2) for b in BU]);sil=rast([r.buffer(.6) for r in RD]);hed=rast(HB) if HB else zah*0>0
xx,yy=np.meshgrid(np.arange(wi)+x0+.5,np.arange(he)+z0+.5);h=H(xx,yy)-GR(xx,yy);ke=[];ba=[];gm=np.zeros((he,wi),'f4');tu=np.zeros((he*4,wi*4),bool)
for a in range(x0//250,(x1-1)//250+1):
    for b in range(z0//250,(z1-1)//250+1):
        v=tile(a,b)
        if v is None:continue
        X,Y=max(x0,a*250),max(z0,b*250);X2,Y2=min(x1,a*250+250),min(z1,b*250+250);q=v[(Y-b*250)*8:(Y2-b*250)*8,(X-a*250)*8:(X2-a*250)*8]
        gm[Y-z0:Y2-z0,X-x0:X2-x0]=green(q).reshape(Y2-Y,8,X2-X,8).mean((1,3));q=q.reshape((Y2-Y)*4,2,(X2-X)*4,2,3).mean((1,3))
        tu[(Y-z0)*4:(Y2-z0)*4,(X-x0)*4:(X2-x0)*4]=(q[...,2]>q[...,0]+17)&(q[...,1]>q[...,0]+15)&(q.sum(-1)>330)&(q[...,2]<q[...,1]+32)
ok=(h>.8)&(h<2.7)&(gm>.5)&zah&~dom&~sil&~hed&(nd.maximum_filter(h,5)<3.2);s=nd.gaussian_filter(np.where(ok,h,0),.7);pk=(nd.maximum_filter(s,3)==s)&ok&(s>.5)
for j,i in zip(*np.nonzero(pk)):ke.append([round(float(xx[j,i]),1),round(float(yy[j,i]),1),round(float(h[j,i]),1)])
zk=zah.repeat(4,0).repeat(4,1);dk=rast(BU,4);tu=nd.binary_opening(tu&zk&~dk,iterations=2);lb,nn=nd.label(nd.binary_closing(tu,iterations=2))
from shapely.geometry import MultiPoint
for q,sl in enumerate(nd.find_objects(lb)):
    j,i=np.nonzero(lb[sl]==q+1);A=len(j)/16
    if not 4.5<A<75:continue
    P=MultiPoint(np.c_[i,j][::max(1,len(j)//400)]/4.).convex_hull
    if P.geom_type!='Polygon':continue
    R=P.minimum_rotated_rectangle;c=np.array(R.exterior.coords);e0,e1=np.hypot(*(c[1]-c[0]))+.25,np.hypot(*(c[2]-c[1]))+.25;fi=A/(e0*e1)
    if fi<.62 or max(e0,e1)>3.4*min(e0,e1) or min(e0,e1)<2.2:continue
    cx,cz=R.centroid.x+sl[1].start/4+x0+.1,R.centroid.y+sl[0].start/4+z0+.1;an=math.atan2(*(c[1]-c[0])[::-1]);hh=float(np.median(H(np.array([cx,cx+1,cx-1]),np.array([cz,cz,cz+1]))-GR(np.array([cx,cx+1,cx-1]),np.array([cz,cz,cz+1]))))
    if hh>1.7:continue
    ro=int(fi<.86 and max(e0,e1)<1.25*min(e0,e1));ba.append([round(cx,1),round(cz,1),round(float(e0),1),round(float(e1),1),round(an,2),ro,round(max(0,hh),1)])
json.dump(dict(p=res,k=ke,b=ba),open(S+OUT,'w'));print(len(res),'plotů, keřů',len(ke),'bazénů',len(ba),ba[:6])
