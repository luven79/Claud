exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import collections
O=json.load(open(S+'strev.json'));st=json.load(open(S+'stl.json'));d=json.load(open(Z+'zlin_domy.json'));hot=set(map(int,d['v']))
DB=json.load(open(Z+'zlin.json'))['b'];HAND='bata panel panelak plain obec hbrick shed house brick terasa'.split();out=[]
for r in O:
    dd,i,cx,cz,A,top,h,kind=r[:8]
    if i>=len(DB) or i in hot or A<140:continue
    P=pg(DB[i][4])
    if P is None:continue
    a,b,c1,e=P.bounds;X,Y=np.meshgrid(np.arange(math.floor(a)+.5,c1+1),np.arange(math.floor(b)+.5,e+1));m=contains_xy(P.buffer(-1.2),X,Y)
    if m.sum()<60:continue
    z=np.full(X.shape,np.nan);z[m]=dsm(X[m],Y[m]);T=max(top) if isinstance(top,(list,tuple)) else top
    y=float(np.nanmedian(z));lo=(z<T-3)&m;l,n=nd.label(nd.binary_opening(lo,iterations=1));s=sum(1 for q in range(1,n+1));big=max([(l==q).sum() for q in range(1,n+1)] or [0])
    hi=(z>T+3)&m;l2,n2=nd.label(nd.binary_opening(hi,iterations=1));b2=max([(l2==q).sum() for q in range(1,n2+1)] or [0])
    if big>40 or b2>40:out.append((int(big),int(b2),i,round(cx),round(cz),round(A),st.get(str(i),['?'])[0],round(T,1),round(y,1)))
out.sort(key=lambda o:-(o[0]+o[1]));C=collections.Counter(o[6] for o in out);print(len(out),C);print(out[:70]);json.dump(out,open(S+'viceur.json','w'))
