exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import re
from st4 import mrt
I={o[5]:o for o in []}
C=json.load(open(S+'delv.json'));sh=json.load(open(S+'delsh.json'))
DB=json.load(open(Z+'zlin.json'))['b'];d=json.load(open(S+'domy_pred.json'));n=0;parts={};vyr={2112,3616,2954,2457,2476,9637,8942,14660,14163,9993,2437}
def med(P,o=-.8):
    X0,Y0,X1,Y1=P.bounds;X,Y=np.meshgrid(np.arange(math.floor(X0)+.5,X1+1),np.arange(math.floor(Y0)+.5,Y1+1));m=contains_xy(P.buffer(o),X,Y);return X[m],Y[m]
_t=open(S+'r44.html').read();_a=_t.index('const VYS=');_b=_t.index('\n',_a);VYSI=set(map(int,re.findall(r'\[(\d{3,5}),\[-?[\d.]+,\[',_t[_a:_b])));print('VYS',len(VYSI))
def cist(r_):
    P=pg([[v/10 for v in r_]]) if Polygon(np.array(r_).reshape(-1,2)).is_valid else Polygon(np.array(r_).reshape(-1,2)/10.).buffer(0)
    q=P.buffer(-.25,join_style=2).buffer(.25,join_style=2)
    return [np.round(np.array(g.simplify(.08).exterior.coords)[:-1]*10).astype(int).ravel().tolist() for g in (q.geoms if q.geom_type!='Polygon' else [q]) if g.area>9]
for k,(st,ps) in C.items():
    if int(k) in VYSI:continue
    ps=[[c_,y] for r_,y in ps for c_ in cist(r_)]
    i=int(k);r=mrt(i)
    if i in vyr or st=='house' and r and r[0]!=1:continue
    q=[]
    for r_,y in ps:
        P=pg([[v/10 for v in r_]]);X,Y=med(P)
        if len(X)<5 or y/10-np.median(gr(X,Y))<1.7:continue
        q.append([r_,y]);
    if len(q)<2:continue
    d['v'][k]=[st,q];parts[i]=[(pg([[v/10 for v in r_]]),y/10) for r_,y in q];n+=1
json.dump(d,open(Z+'zlin_domy.json','w'),separators=(',',':'),ensure_ascii=False);print('rozděleno',n)
t=open(S+'r44.html').read();a=t.index('const NST=')+10;b=t.index(']];',a)+2;NSS=json.loads(re.sub(r"'(#[0-9a-f]{6})'",r'"\1"',t[a:b].replace(',-.',',-0.').replace(',.',',0.').replace('[.','[0.').replace('[-.','[-0.')))
al=[(P,y) for v in parts.values() for P,y in v];TA=STRtree([a for a,_ in al]);out=[];z=0
for q in NSS:
    pt=Point(q[0],q[1]);j=[k for k in TA.query(pt) if al[k][0].contains(pt)]
    if j:
        P,y=al[j[0]];v=dsm(np.array([q[0]+dx for dx in(-1,0,1) for _ in(0,1,2)]),np.array([q[1]+dz for _ in(0,1,2) for dz in(-1,0,1)]));h=float(np.median(v))-y
        if h<1.2 or q[3]*q[4]>.6*P.area:z+=1;continue
        q=q[:5]+[round(h,1)]+q[6:]
    out.append(q)
print('nástavby',len(NSS),'zrušeno',z);open(S+'py/nst2.js','w').write(json.dumps(out,separators=(',',':')).replace('"',"'"))
