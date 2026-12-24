exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import collections
exec(open(S+'chvse.py').read().split("print('ručně vybrané'")[0].split('import collections')[1].split('O=json')[0]) if 0 else None
GW=np.load(S+'mal/dmr2w.npy')-224.4413;x0w=-3500-GW.shape[1]*2
O=json.load(open(S+'chok.json'));bad=[(-766,367),(-88,-180),(-1118,372),(-3480,579),(2658,1792)]
O=[o for o in O if not any(abs(o[9]-a)<2 and abs(o[10]-b)<2 for a,b in bad)]
STL=json.load(open(S+'stl.json'));B2=[]
for i,b in enumerate(json.load(open(Z+'zlin.json'))['b']+[[0,0,'',None,[[v/10 for v in (o[0] if isinstance(o[0][0],(int,float)) else o[0][0])]]] for o in json.load(open(Z+'zlin_domy.json'))['n']]):
    q=pg(b[4])
    if q is not None:B2.append((q,i))
TB2=STRtree([q for q,i in B2])
out=[];C=collections.Counter()
for o in O:
    P=pg([[v/10 for v in r] for r in o[0]]);t,y,k=1,o[2],0;A=P.area
    R=P.minimum_rotated_rectangle;cc=np.array(R.exterior.coords)[:4]
    e1,e2=cc[1]-cc[0],cc[2]-cc[1];l1,l2=np.hypot(*e1),np.hypot(*e2)
    if A>40 and A/R.area>.78 and min(l1,l2)>4.5 and max(l1,l2)<45:
        a,b,cx,d=P.bounds;X,Y=np.meshgrid(np.arange(math.floor(a)+.5,cx+1),np.arange(math.floor(b)+.5,d+1));m=contains_xy(P.buffer(-.5),X,Y);h=dsm(X[m],Y[m]);m0=cc.mean(0)
        if np.isnan(h).any() or len(h)<20:h=None
    else:h=None
    if h is not None:
        u=(X[m]-m0[0])*e1[0]/l1+(Y[m]-m0[1])*e1[1]/l1;v=(X[m]-m0[0])*e2[0]/l2+(Y[m]-m0[1])*e2[1]/l2
        lo=np.median(abs(h-np.median(h)));W,Lh=min(l1,l2),max(l1,l2);w_,l_=(u,v) if l1<=l2 else (v,u)
        res=[(lo,1,o[2]/10,0)]
        for ty,f in((2,1-abs(w_)/(W/2)),(3,1-abs(l_)/(Lh/2)),(4,np.minimum(1-abs(w_)/(W/2),(Lh/2-abs(l_))/(W/2)))):
            q=np.polyfit(f,h,1)
            for _ in range(2):
                r=abs(h-np.polyval(q,f));g=r<=np.percentile(r,85);q=np.polyfit(f[g],h[g],1)
            res.append((np.median(abs(h-np.polyval(q,f))),ty,q[1],q[0]/(Lh if ty==3 else W)))
        g=[r for r in res[1:] if .09<r[3]<.75]
        if g:
            r=min(g)
            if r[0]<lo*.5 and r[0]<.45:t,y,k=r[1],round(r[2]*10),round(float(r[3]),2)
    kd=o[1]
    if kd==3 and not(o[8] in(52,121) or abs(o[9]-2376)<2 and abs(o[10]+2968)<2):kd=2
    if t>1 and kd==2 and A<260:kd=1
    if kd==2 and o[6]>5 and t==1:
        bn=None
        for i in TB2.query(P.buffer(1.5)):
            q=B2[i][0]
            if q.distance(P)<1.5:
                ln=q.buffer(1).intersection(P.boundary).length
                if bn is None or ln>bn[0]:bn=(ln,B2[i][1])
        st=STL.get(str(bn[1]),['?'])[0] if bn else '-'
        at=[a for q,f,a in RU if 'RUIAN' in f and q.contains(P.representative_point())]
        kd={'bata':5,'panel':4,'panelak':3,'hbrick':6,'obec':4}.get(st,2)
        for a,b,q in((-3503,1450,2),(997,-6768,4),(1606,-6794,3)):
            if abs(o[9]-a)<2 and abs(o[10]-b)<2:kd=q
        print((round(o[9]),round(o[10])),o[6],o[4],st,kd,(at[0].get('zpusobvyuzitikod'),at[0].get('pocetpodlazi'),at[0].get('typstavebnihoobjektukod')) if at else '')
    C[(t,kd)]+=1;e=[o[0][0],kd,t,int(round(y)),k,o[3] or '8d8a86']
    if len(o[0])>1:e.append(o[0][1:])
    out.append(e)
print(len(out),C);D=json.load(open(S+'dopl_pred.json'));D['n']+=out;json.dump(D,open(Z+'zlin_doplnky.json','w'),separators=(',',':'),ensure_ascii=False)
