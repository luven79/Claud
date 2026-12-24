# hromady zeminy, štěrku a suti: síť výšek 3 m z laseru (DMP − DMR) nad místy, která na ortofotu nejsou budova -> kopce v modelu
exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
from scipy import ndimage as NDI
u=json.load(open(S+'nreg.json'))[0];o2=np.load(S+'o2m.npy').astype(int);sel=[1,2,3,4,5,6,7,8,17,18,19,20,21,29,34,35,51,52,53,59,60,61,70,71,72,95,105,108,114,115,116,125,126,132,138,147,179,180,213,245]
pts=[(u[n][2],u[n][3],u[n][4]) for n in sel];used=[];out=[];BU=[]
D=json.load(open(Z+'zlin.json'));hr=set(json.load(open(S+'hromady.json')))
for b in D['b']:BU.append(Polygon(np.array(b[4][0]).reshape(-1,2)).buffer(1))
for i,o in enumerate(json.load(open(Z+'zlin_domy.json'))['n']):
    if i not in hr:
        r=o[0] if isinstance(o[0][0],(int,float)) else o[0][0];BU.append(Polygon(np.array(r).reshape(-1,2)/10).buffer(1))
BU=[b if b.is_valid else b.buffer(0) for b in BU];BT=STRtree(BU);KR=3
for x,z,ar_ in pts:
    if any(ax<=x<=bx and az<=z<=bz for ax,az,bx,bz in used):continue
    R=54;X=np.arange(round(x/KR)*KR-R,round(x/KR)*KR+R+1,KR);Y=np.arange(round(z/KR)*KR-R,round(z/KR)*KR+R+1,KR);XX,YY=np.meshgrid(X,Y);h=np.zeros(XX.shape)
    for dx in(-1,0,1):
        for dy in(-1,0,1):h+=dsm(XX+dx+.01,YY+dy+.01)-gr(XX+dx+.01,YY+dy+.01)
    h/=9
    q=o2[((YY+6800)/2).astype(int),((XX+3500)/2).astype(int)];green=(2*q[...,1]-q[...,0]-q[...,2])>16
    for b in BT.query(box(X[0],Y[0],X[-1],Y[-1])):h[contains_xy(BU[b],XX,YY)]=0
    h[(h>9)|(h<.5)|green]=0;m=NDI.binary_opening(h>.6,np.ones((2,2)));lb,n=NDI.label(m,np.ones((3,3)));cq=len(X)//2;near=lb[cq-3:cq+4,cq-3:cq+4];k=np.bincount(near[near>0]).argmax() if (near>0).any() else 0
    if not k or (lb==k).sum()<5:print('nic',x,z);continue
    m=NDI.binary_dilation(lb==k);m[0]=m[-1]=False;m[:,0]=m[:,-1]=False;h=np.where(lb==k,h,0);jj,ii=np.nonzero(m);j0,j1,i0,i1=jj.min()-1,jj.max()+1,ii.min()-1,ii.max()+1;j0=max(j0,0);i0=max(i0,0)
    s=h[j0:j1+1,i0:i1+1];mk=m[j0:j1+1,i0:i1+1];cc=np.median(q[lb==k],0).astype(int)
    used.append((X[i0],Y[j0],X[min(i1,len(X)-1)],Y[min(j1,len(Y)-1)]))
    out.append([int(X[i0]),int(Y[j0]),int(s.shape[1]),[int(round(v*10)) if q else -1 for v,q in zip(s.ravel(),NDI.binary_dilation(mk).ravel())],'%02x%02x%02x'%tuple(cc)]);print(x,z,s.shape,round(float(s.max()),1),out[-1][4])
json.dump(out,open(S+'hrom3.json','w'),separators=(',',':'));print(len(out),os.path.getsize(S+'hrom3.json'))
