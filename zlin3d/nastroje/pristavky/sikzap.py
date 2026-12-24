import re
exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
src=open(Z+'build_domy.py').read();a=src.index("        def lin(f,v):");b=src.index("        out={};n=0;ids=[q for q in R if R[q][3]>.33")
import textwrap;exec(textwrap.dedent(src[a:b]))
DB=json.load(open(Z+'zlin.json'))['b'];d=json.load(open(Z+'zlin_domy.json'));prev=json.load(open(S+'domy_pred.json'))
def cist(r_):
    P=pg([[v/10 for v in r_]]) if Polygon(np.array(r_).reshape(-1,2)).is_valid else Polygon(np.array(r_).reshape(-1,2)/10.).buffer(0)
    q=P.buffer(-.25,join_style=2).buffer(.25,join_style=2)
    return [np.round(np.array(g.simplify(.08).exterior.coords)[:-1]*10).astype(int).ravel().tolist() for g in (q.geoms if q.geom_type!='Polygon' else [q]) if g.area>9]
DUM=[2647,5239,2275,9038,3739,3873,14190,3055,14308,8943,9022,14358,2434];HALA=[860,1117,1120]
for i in DUM+HALA:
    P=pg(DB[i][4]);X0,Y0,X1,Y1=P.bounds;X,Y=np.meshgrid(np.arange(math.floor(X0)+.5,X1+1),np.arange(math.floor(Y0)+.5,Y1+1));m=contains_xy(P.buffer(-.45),X,Y);x,z=X[m],Y[m];v=dsm(x,z)
    A=np.array(P.exterior.coords);e=np.diff(A,axis=0);L=np.hypot(e[:,0],e[:,1]);an=np.arctan2(e[:,1],e[:,0]);u=np.angle((L*np.exp(4j*an)).sum())/4;co,si=math.cos(u),math.sin(u);rt=lambda x,z:(x*co+z*si,-x*si+z*co)
    C,E=casti(Polygon(np.stack(rt(A[:,0],A[:,1]),1)),*rt(x,z),v);g=float(np.median(gr(x,z)));o=[]
    for q,t,y,k,ee in C:
        cc=np.array(q.simplify(.1).exterior.coords)[:-1];o.append([np.round(np.stack([cc[:,0]*co-cc[:,1]*si,cc[:,0]*si+cc[:,1]*co],1)*10).astype(int).ravel().tolist(),t,round(y*10),round(float(k),3)])
    F={3055:4,9022:4,14308:2}.get(i)
    if F:
        q=Polygon(np.stack(rt(A[:,0],A[:,1]),1));px,wz=rt(x,z);x0,y0,x1,y1=q.bounds;lx,ly=x1-x0,y1-y0;p_=abs(px-(x0+x1)/2);w_=abs(wz-(y0+y1)/2)
        if lx<ly:p_,w_,lx,ly=w_,p_,ly,lx
        f=1-w_/(ly/2) if F==2 else np.minimum(1-w_/(ly/2),(lx/2-p_)/(ly/2));cf,ee=lin(np.clip(f,0,1),v);o=[[np.round(A[:-1]*10).astype(int).ravel().tolist(),F,round(cf[0]*10),round(float(cf[1]/ly),3)]];C=[(q,F,cf[0],cf[1]/ly,ee)]
    o=[[c_,*q[1:]] for q in o for c_ in cist(q[0])]
    print(i,'teren',round(g,1),[(q[1],q[2]/10,q[3],round(ee[4]**.5,2)) for q,ee in zip(o,C)])
    if i in DUM:d['c'][str(i)]=o
    else:d['v'][str(i)]=['plain',[[q[0],q[2],q[1],q[3]] for q in o]]
json.dump(d,open(Z+'zlin_domy.json','w'),separators=(',',':'),ensure_ascii=False)
