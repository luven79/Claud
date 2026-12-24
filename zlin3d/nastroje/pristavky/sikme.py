exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
from st4 import mrt
DB=json.load(open(Z+'zlin.json'))['b'];d=json.load(open(Z+'zlin_domy.json'));st=json.load(open(S+'stl.json'));o=[];O={r[1]:r for r in json.load(open(S+'strev.json'))}
for i,b in enumerate(DB):
    if str(i) in d['v'] or str(i) in d['c'] or i not in O:continue
    P=pg(b[4])
    if P is None or P.area<90:continue
    s=st.get(str(i),['?'])[0];r=mrt(i)
    if r and r[0]!=1 and s not in('bata','shed'):continue
    X0,Y0,X1,Y1=P.bounds;X,Y=np.meshgrid(np.arange(math.floor(X0)+.5,X1+1),np.arange(math.floor(Y0)+.5,Y1+1));m=contains_xy(P.buffer(-1.3),X,Y)
    if m.sum()<40:continue
    z=np.full((X.shape[0]+4,X.shape[1]+4),np.nan);z[2:-2,2:-2]=dsm(X,Y);z[2:-2,2:-2][~m]=np.nan
    gx=(z[2:-2,4:]-z[2:-2,:-4])/4;gz=(z[4:,2:-2]-z[:-4,2:-2])/4;s2=np.hypot(gx,gz);ok=~np.isnan(s2)
    if ok.sum()<25:continue
    f=float(((s2>.25)&(s2<1.3))[ok].mean())
    if f>.55:o.append([max(P.area,250),float(P.centroid.x),float(P.centroid.y),i,None,round(f,2),s,r,round(P.area)])
o.sort(key=lambda q:-q[8]);print(len(o),[(q[3],q[6],q[5],q[8],round(q[1]),round(q[2])) for q in o[:80]]);json.dump([q[:4] for q in o],open(S+'sikme.json','w'))
