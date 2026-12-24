# doplnky.py x0,z0,x1,z1 out : stavby z RÚIAN a ZABAGED (i jen jejich části), které v modelu chybí a laser je potvrzuje
import sys
S='/tmp/claude-0/s/296628641854/scratchpad/';h=open(S+'zahrady.py').read();h=h[:h.index("PA=[]")]+"PA=[]\n"+h[h.index("W=json.load"):h.index("# hrany pozemků")]+h[h.index("_c={}"):h.index("OF=np.arange")];exec(h)
VY={18:0,7:1,3:1,8:1,2:1,6:3,1:2,12:2,13:2,16:2,17:2,10:2,4:2,5:4,14:4,15:4,11:4,9:4,20:4,21:2}
WB=[pg(w[0]) for w in D['w']+W['w'] if len(w[0])>=6]
have=list(BU);C=collections.Counter();out=[]
def in1(P,n=60):
    x0,z0,x1,z1=P.bounds;st=max(1.,math.sqrt(P.area/400));X,Y=np.meshgrid(np.arange(x0+st/2,x1,st),np.arange(z0+st/2,z1,st));from shapely import contains_xy
    m=contains_xy(P,X.ravel(),Y.ravel());return X.ravel()[m],Y.ravel()[m]
import glob
SRC=[(d+'RUIAN_3.json','R') for d in('cuzkv/','mal/cuzkv/')]+[(d+f'ZABAGED_POLOHOPIS_{l}.json','Z'+str(l)) for l in(99,101,105,100) for d in('cuzkv/','mal/cuzkv/') if os.path.exists(S+d+f'ZABAGED_POLOHOPIS_{l}.json')]
sn=set()
for f,zd in SRC:
    T=STRtree(have);new=[]
    for a,g in json.load(open(S+f)):
        if not g or len(g[0])<6:continue
        try:P=Polygon(np.array(g[0]).reshape(-1,2),[np.array(q).reshape(-1,2) for q in g[1:] if len(q)>=8]).buffer(0)
        except Exception:continue
        c=P.representative_point()
        if P.area<20 or not BX.contains(c) or P.bounds[0]<-7235 and c.x<-3500:continue
        k=(round(c.x),round(c.y),round(P.area))
        if k in sn:continue
        sn.add(k);ne=[have[i] for i in T.query(P)];Q=P.difference(unary_union([q.buffer(.35) for q in ne])) if ne else P;Q=Q.buffer(-1.1).buffer(1.1,join_style=2)
        for q in getattr(Q,'geoms',[Q]):
            if q.is_empty or q.area<28 or q.area<.12*P.area and q.area<150:continue
            if q.area/q.length<1.3:continue
            X,Y=in1(q.buffer(-.8))
            if len(X)<8:continue
            hh=H(X,Y)-GR(X,Y)
            if np.median(hh)<2.3 or (hh>2).mean()<.7:C[zd+' laser ne']+=1;continue
            if zd!='R' and len(X)>20:
                v=smp(X,Y)
                if not np.isnan(v).any() and ((2*v[:,1]-v[:,0]-v[:,2]>12).mean()>.6 and np.std(hh)>1.2):C[zd+' stromy']+=1;continue
            if any(w.intersection(q).area>.3*q.area for w in WB):C[zd+' voda']+=1;continue
            q=q.simplify(.15);kd=VY.get(a.get('zpusobvyuzitikod'),-1)
            if kd<0:kd=0 if q.area<70 else 2 if q.area>300 else 1
            rg=[np.round(np.array(r.coords)[:-1],1).ravel().tolist() for r in [q.exterior,*[h for h in q.interiors if Polygon(h).area>6]]]
            new.append(q);out.append([rg,kd,'R',round(q.area,1),'',a.get('pocetpodlazi') or 0,zd,round(float(np.median(hh)),1)]);C[zd]+=1
    have+=new
out.sort(key=lambda o:-o[3]);print(len(out),C,round(sum(o[3] for o in out)))
for o in out[:60]:print(round(o[0][0][0]),round(o[0][0][1]),o[3],o[6],o[7],end=' | ')
json.dump(out,open(S+OUT,'w'))
