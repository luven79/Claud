# výběr věrohodných aut z auta/*.json (parkoviště, okraje ulic, skupiny) -> zlin_auta.json; python3 autas.py [-zapis]
exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import sys,glob,collections
D=json.load(open(Z+'zlin.json'));ZP=json.load(open(Z+'zlin_zapad.json'));D['r']+=ZP['r'];D['pk']+=ZP['pk'];C=[];dark=[]
for f in sorted(glob.glob(S+'auta/*.json')):
    a,b=map(int,os.path.basename(f)[:-5].split('_'));j=json.load(open(f))
    if isinstance(j,list):continue
    C+=j['a'];dark+=[[a*10+q%10,b*10+q//10] for q in j['t']]
C=np.array(C);print('nálezů',len(C),'tmavých buněk',len(dark))
XY=C[:,:2];A=C[:,2]%math.pi;SC=C[:,3]
from scipy.spatial import cKDTree
from shapely.geometry import LineString
T=cKDTree(XY);da=lambda a,b:abs((a-b+math.pi/2)%math.pi-math.pi/2)
PKP=[Polygon(np.array(p).reshape(-1,2)).buffer(1.5) for p in D['pk'] if len(p)>=6];PT=STRtree(PKP)
RD=[(LineString(np.array(l).reshape(-1,2)),c,w or 5) for c,w,_,l in D['r'] if len(l)>=4 and c not in('rail',)];RT=STRtree([r[0] for r in RD]);W={'primary':0,'secondary':0,'tertiary':0,'motorway':0,'residential':1,'service':2,'unclassified':1,'unknown':2,'living_street':1}
nb=T.query_ball_point(XY,8.5);WH={};SU={};BAD=set();keep=np.zeros(len(C),bool);why=collections.Counter();lot=np.full(len(C),-1)
for i in range(len(C)):
    p=Point(*XY[i]);L=[int(q) for q in PT.query(p) if PKP[q].contains(p)];sup=0
    for q in nb[i]:
        if q!=i and da(A[q],A[i])<.24 and SC[q]>.16:
            dx,dz=XY[q]-XY[i];u=abs(dx*math.cos(A[i])+dz*math.sin(A[i]));v=abs(-dx*math.sin(A[i])+dz*math.cos(A[i]))
            if (u<1.6 and v>1.9) or (v<1 and u>4.3):sup+=1
    lane=False;edge=False;PR=False;foot=False
    for q in RT.query(p.buffer(9)):
        l,c,w=RD[q];d=l.distance(p);t=l.project(p);a,b=l.interpolate(max(0,t-1)),l.interpolate(min(l.length,t+1));th=math.atan2(b.y-a.y,b.x-a.x);k=W.get(c);par=da(th,A[i])
        if k is None:
            foot|=c in('footway','path','cycleway','pedestrian') and d<.9 and SC[i]<.3
            continue
        if k==0 and d<w/2-.3:lane=True
        if k==1 and d<min(1.3,w/2-1.3):lane=True
        if k==2 and d<.8 and not L and sup==0:lane=True
        if k>=1 and w/2-2.4<d<w/2+3.8 and (par<.3 or par>1.0):edge=True;PR=PR or par<.27
        if k==0 and w/2-.3<=d<w/2+4.2 and (par<.25 or par>1.2) and (C[i][5]==9 and SC[i]>.42):edge=True;PR=PR or par<.25
        if k==0 and d<w/2+6 and par<.3 and C[i][5]!=9:lane=True
    if lane:why['v pruhu']+=1;BAD.add(i);continue
    s=SC[i]
    if L and (s>.2 if sup>1 else s>.26 if sup else s>.42):ok='parkoviště'
    elif foot and sup==0:ok=None
    elif edge and (s>.4 if PR and not sup else s>.3 if PR else s>.36 if sup else s>.55):ok='u ulice'
    elif sup>=2 and s>.3 or sup and s>.36:ok='skupina'
    elif s>.68 and C[i][5]>.12:ok='volně'
    else:ok=None
    why[ok]+=1
    if ok:keep[i]=True;lot[i]=L[0] if L else -1;WH[i]=ok[0];SU[i]=sup
print(why)
BLD=[]
def _pb(r):
    q=Polygon(np.array(r,float).reshape(-1,2));BLD.append(q if q.is_valid else q.buffer(0))
for e in D['b']:
    if len(e[4][0])>=6 and e[1]<3:_pb(e[4][0])
for fn in('zlin_domy.json','zlin_doplnky.json','zlin_zapad.json'):
    for e in json.load(open(Z+fn))['n']:
        if len(e[0])>=6:_pb([v/10 for v in e[0]])
BT=STRtree(BLD)
for i in np.nonzero(keep)[0]:   # auto nesmí zasahovat do domu
    c_,s_=math.cos(A[i]),math.sin(A[i]);bx=Polygon([(XY[i][0]+c_*u-s_*v,XY[i][1]+s_*u+c_*v) for u,v in((1.9,.75),(1.9,-.75),(-1.9,-.75),(-1.9,.75))])
    if any(BLD[int(q)].intersection(bx).area>.5 for q in BT.query(bx)):keep[i]=False;why['v domě']+=1;continue
    if SC[i]<.6:   # stín podél zdi: dlouhá strana těsně u domu
        for sg in(1,-1):
            q0=Point(XY[i][0]-s_*sg*1.7+c_*1.6,XY[i][1]+c_*sg*1.7+s_*1.6);q1=Point(XY[i][0]-s_*sg*1.7-c_*1.6,XY[i][1]+c_*sg*1.7-s_*1.6)
            if any(BLD[int(q)].distance(q0)<.5 for q in BT.query(q0.buffer(.5))) and any(BLD[int(q)].distance(q1)<.5 for q in BT.query(q1.buffer(.5))):keep[i]=False;why['stín zdi']+=1;break
for i in sorted(np.nonzero(keep)[0],key=lambda i:SU[i]+SC[i]*2):   # překrývající se nálezy: slabší pryč
    if any(j!=i and keep[j] and ((math.hypot(*(XY[j]-XY[i]))<(3.3 if da(A[j],A[i])>.35 else 1.9)) ) for j in nb[i]):keep[i]=False;why['překryv']+=1
for it in range(6):   # slabší nálezy uvnitř rozpoznané řady
    add=[]
    for i in np.nonzero(keep)[0]:
        ax,az=math.cos(A[i]),math.sin(A[i])
        if not any(j!=i and keep[j] and da(A[j],A[i])<.2 and abs(-(XY[j]-XY[i])[0]*az+(XY[j]-XY[i])[1]*ax)>1.9 for j in nb[i]):continue
        for j in nb[i]:
            if keep[j] or SC[j]<.11 or da(A[j],A[i])>.3 or int(j) in BAD:continue
            d=XY[j]-XY[i];u=abs(d[0]*ax+d[1]*az);v=abs(-d[0]*az+d[1]*ax)
            if 2.1<v<6 and u<.28*v+.35 and not any(keep[k] and math.hypot(*(XY[k]-XY[j]))<2.05 for k in nb[j]):add.append((SC[j],j,i))
    n0=0
    for s,j,i in sorted(add,reverse=True):
        if not keep[j] and not any(keep[k] and math.hypot(*(XY[k]-XY[j]))<2.05 for k in nb[j]):
            c_,s_=math.cos(A[j]),math.sin(A[j]);bx=Polygon([(XY[j][0]+c_*u-s_*v,XY[j][1]+s_*u+c_*v) for u,v in((1.9,.75),(1.9,-.75),(-1.9,-.75),(-1.9,.75))])
            if any(BLD[int(q)].intersection(bx).area>.5 for q in BT.query(bx)):BAD.add(int(j));continue
            keep[j]=True;n0+=1;WH[j]='r';SU[j]=1;lot[j]=lot[i]
    why['doplněno v řadě']+=n0
    if not n0:break
print(why)
K=np.nonzero(keep)[0];A2=A.copy()
for i in K:   # úhel podle sousedů v řadě
    q=[j for j in nb[i] if keep[j] and da(A[j],A[i])<.45]
    if len(q)>=3:
        w=SC[q];A2[i]=(math.atan2((w*np.sin(2*A[q])).sum(),(w*np.cos(2*A[q])).sum())/2)%math.pi
PAL=np.array([[200,204,208],[242,242,240],[42,44,48],[141,147,154],[179,38,43],[47,79,134],[230,228,220],[93,102,112]],float)
def colr(e):
    r=e[6:9]/(e[9])*112;r=np.clip(r,0,255);mx,mn=r.max(),r.min();s=(mx-mn)/(mx+20);m=r.mean()
    if s>.38 and r[0]==mx:return 4
    if s>.3 and r[2]==mx:return 5
    return 1 if m>205 else 0 if m>150 else 3 if m>105 else 7 if m>68 else 2
out=[]
for i in K:out.append([round(XY[i][0]*10),round(XY[i][1]*10),round(math.degrees(A2[i]))%180,colr(C[i])])
print('aut',len(out),collections.Counter(o[3] for o in out))
json.dump([[float(XY[i][0]),float(XY[i][1]),WH[i],SU[i],float(SC[i]),float(C[i][4]),*[float(v) for v in C[i][10:]]] for i in K],open(S+'auta_dbg.json','w'))
# čáry stání mezi auty v řadě
TK=cKDTree(XY[K]);L2=[];seen=set()
for n,i in enumerate(K):
    a=A2[i];ax,az=math.cos(a),math.sin(a);best=None
    for m in TK.query_ball_point(XY[i],16):
        j=K[m]
        if j==i or da(A2[j],a)>.2:continue
        dx,dz=XY[j]-XY[i];u=dx*ax+dz*az;v=-dx*az+dz*ax
        if v>1.9 and abs(u)<min(1.8,.35*v+.5) and (best is None or v<best[0]):best=(v,u,j)
    if best:
        v,u,j=best;nn=max(1,round(v/2.55))
        if v/nn<2.15 or v/nn>3.4:continue
        for k in range(nn):
            f=(k+.5)/nn;PT.query(Point(*(XY[i]+(XY[j]-XY[i])*f)),predicate='within').size and L2.append([round((XY[i][0]+(XY[j][0]-XY[i][0])*f)*10),round((XY[i][1]+(XY[j][1]-XY[i][1])*f)*10),round(math.degrees(a))%180])
print('čar',len(L2));lc=collections.Counter(int(q) for q in lot[K] if q>=0);full=[q for q,v in lc.items() if v>=3];print('parkovišť s auty',len(lc),'plných',len(full))
fl=lambda L:[v for e in L for v in e]
R={'a':fl(out),'l':fl(L2),'t':fl(dark),'x':sorted({(int(math.floor(os_[0])),int(math.floor(os_[1]))) for os_ in [tuple(map(int,os.path.basename(f)[:-5].split('_'))) for f in glob.glob(S+'auta/*.json')]})}
R['x']=fl(R['x']);json.dump(R,open(S+'zlin_auta.json','w'),separators=(',',':'));print(os.path.getsize(S+'zlin_auta.json'))
if '-zapis' in sys.argv:json.dump(R,open(Z+'zlin_auta.json','w'),separators=(',',':'))
