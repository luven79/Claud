exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
from shapely import affinity
V=json.load(open(S+'viceur.json'));DB=json.load(open(Z+'zlin.json'))['b'];dom=json.load(open(Z+'zlin_domy.json'))
OKS={'bata','panelak','panel','obec','house','hbrick','plain'};BAD={2078,8564,867,923,7532,1349,14477,13892,7616,3299}
bez=set(map(int,dom['c']))|BAD
def sq(v):
    if len(v)<3:return 0.
    m=np.median(v);r=np.minimum(abs(v-m),3.);return float((r**2).sum())
def rek(P,p,w,v,hl):
    b=[(P,p,w,v)];E=sq(v)
    if hl>=5 or len(v)<60 or E/len(v)<.55:return b
    x0,y0,x1,y1=P.bounds;best=None
    for ax,(a0,a1,q) in enumerate(((x0,x1,p),(y0,y1,w))):
        for c in np.arange(a0+3,a1-2.99,1.):
            A=q<c;n=A.sum()
            if n<30 or len(v)-n<30:continue
            s=sq(v[A])+sq(v[~A])
            if best is None or s<best[0]:best=(s,ax,c,A)
    if best is None:return b
    # i když první řez moc nepomůže, zkusit hlouběji
    s,ax,c,A=best;Pa=P.intersection(box(x0-1,y0-1,c,y1+1) if ax==0 else box(x0-1,y0-1,x1+1,c));Pb=P.difference(Pa)
    if Pa.geom_type!='Polygon' or Pb.geom_type!='Polygon':
        return b
    L=rek(Pa,p[A],w[A],v[A],hl+1)+rek(Pb,p[~A],w[~A],v[~A],hl+1)
    return L if sum(sq(l[3]) for l in L)<.6*E or s<.7*E else b
out={};info=[]
for big,b2,i,cx,cz,A,st,T,y in V:
    if st not in OKS or i in bez or len(DB[i][4])>1:continue
    P=pg(DB[i][4]);X0,Y0,X1,Y1=P.bounds;X,Y=np.meshgrid(np.arange(math.floor(X0)+.5,X1+1),np.arange(math.floor(Y0)+.5,Y1+1));m=contains_xy(P.buffer(-1.),X,Y);x,z=X[m],Y[m];v=dsm(x,z)
    a=np.array(P.exterior.coords);d=np.diff(a,axis=0);L=np.hypot(d[:,0],d[:,1]);an=np.arctan2(d[:,1],d[:,0]);u=np.angle((L*np.exp(4j*an)).sum())/4;co,si=math.cos(u),math.sin(u)
    rt=lambda x,z:(x*co+z*si,-x*si+z*co);Q=Polygon(np.stack(rt(a[:,0],a[:,1]),1));p,w=rt(x,z);gm=float(np.median(gr(x,z)))
    C=rek(Q,p,w,v,0);C=[[c[0],float(np.median(c[3])),len(c[3]),sq(c[3])] for c in C]
    # sloučit sousední díly se stejnou výškou
    ch=True
    while ch and len(C)>1:
        ch=False
        for g in range(len(C)):
            for h in range(g+1,len(C)):
                if abs(C[g][1]-C[h][1])<1.3 and C[g][0].buffer(.05).intersection(C[h][0]).length>3:
                    U=unary_union([C[g][0].buffer(.02),C[h][0].buffer(.02)]).buffer(-.02,join_style=2)
                    if U.geom_type!='Polygon' or len(U.interiors):continue
                    n=C[g][2]+C[h][2];C[g]=[U,(C[g][1]*C[g][2]+C[h][1]*C[h][2])/n,n,C[g][3]+C[h][3]];C.pop(h);ch=True;break
            if ch:break
    if len(C)<2:continue
    E0=sq(v);E1=sum(c[3] for c in C)
    if E1>.62*E0:continue
    if max(c[1] for c in C)-min(c[1] for c in C)<2.4:continue
    C.sort(key=lambda c:-c[0].area)
    if any(c[0].area<14 for c in C):C=[c for c in C if c[0].area>=14]
    if min(c[1]-gm for c in C)<-6:continue
    ps=[]
    for q,yy,n,e in C:
        q=q.simplify(.12);cc=np.array(q.exterior.coords)[:-1];ps.append([np.round(np.stack([cc[:,0]*co-cc[:,1]*si,cc[:,0]*si+cc[:,1]*co],1)*10).astype(int).ravel().tolist(),round(yy*10)])
    out[i]=[st,ps];info.append([A,cx,cz,T,ps,i,st,[round(c[1],1) for c in C],round(E1/E0,2)])
print(len(out),[(o[5],o[6],o[7],o[3],o[8]) for o in info[:200]])
json.dump(out,open(S+'delv.json','w'));json.dump([[o[0]*1.3,o[1],o[2],o[5],o[4]] for o in info],open(S+'delsh.json','w'))
