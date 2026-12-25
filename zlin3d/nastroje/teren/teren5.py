"""Jemnější terén kolem domů a cest: buňky 10 m, kde se síť liší od DMR 5G o víc než MEZ, dostanou uzly po 5 m.
Vstup: t5/vysky0.png, t5/zvysky0.png (původní sítě), dmr2.npy, mal/dmr2w.npy, hg55.txt (maska jemných buněk), ter55.txt (body u zdí), pric.npy (body na cestách)
Výstup: zlin_vysky.png, zlin_zapad_vysky.png (rohy buněk na laser), zlin_teren5.png (dva pixely na buňku: odstup indexu, střed; hrana vpravo, hrana dole)"""
import json,base64,numpy as np,sys
from scipy import ndimage as nd
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/';MEZ=float(sys.argv[1]);W0=-7250
GN,GM,X0,Z0,h,g=json.loads(json.loads(open(S+'hg55.txt').read()[5:]));P=np.frombuffer(base64.b64decode(g),'u1').reshape(GM,GN)>0
A=np.array(Image.open(S+'t5/vysky0.png').convert('RGB')).astype(int);B=np.array(Image.open(S+'t5/zvysky0.png').convert('RGB')).astype(int)
de=lambda q:q[...,0]*256+q[...,1]-32768
H=np.hstack([de(B[:GM])[:,:376],de(A[:GM])])/100.;assert H.shape==(GM,GN),H.shape
G=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,np.load(S+'dmr2.npy')-224.4413]).astype('f8');D=json.load(open(Z+'zlin.json'));ZW=json.load(open(Z+'zlin_zapad.json'))
hh,ww=G.shape;T=lambda r,s=1:[((r[k]*s-W0)/2,(r[k+1]*s+6800)/2) for k in range(0,len(r),2)]
im=Image.new('L',(ww,hh),0);d=ImageDraw.Draw(im);rv=Image.new('L',(ww,hh),0);e=ImageDraw.Draw(rv)
W=[(r,1) for r in D['w']]+[(r,.1) for r in ZW['w']];WL=[(q,1) for q in D['wl']]+[(q,.1) for q in ZW['wl']]
for r,s in W:e.polygon(T(r[0],s),fill=1);e.line(T(r[0],s)+T(r[0],s)[:1],fill=1,width=5)
for q,s in WL:
    if len(q)>3 and q[3]:continue
    if q[0]=='river':e.line(T(q[2],s),fill=1,width=int((q[1]+14)/2))
    else:d.line(T(q[2],s),fill=1,width=4)
for r in([200.8,-294.6,212.8,-321.2,225.8,-347.3,252.4,-401.5,260.3,-417.9],):e.line(T(r),fill=1,width=24)
m=np.asarray(im)>0;RV=np.asarray(rv)>0
# koryto potoka hloubí model sám: výška pod ním se doplní z okolí
o=~m;num=np.zeros_like(G);den=np.zeros_like(G)
for sg,w in((2,1),(5,1e-3)):num+=w*nd.gaussian_filter(G*o,sg);den+=w*nd.gaussian_filter(o.astype('f8'),sg)
G=np.where(m,num/np.maximum(den,1e-9),G)
np.save(S+'t5/G0.npy',G.astype('f4'))
G=np.load(S+'t5/Gz.npy').astype('f8')   # opravená zem, hladká parkoviště a stání (zemni.py)
# hřiště na deskách a násypech: výška z povrchového laseru (deska.py)
for r,y in json.load(open(S+'t5/hrdes.json')):
    r=np.array(r).reshape(-1,2);a,b=np.floor((r.min(0)-[W0,-6800])/2).astype(int)-1;c,e_=np.ceil((r.max(0)-[W0,-6800])/2).astype(int)+1;jj,ii=np.mgrid[b:e_+1,a:c+1];x=ii*2+1+W0;z=jj*2+1-6800;m_=np.zeros(x.shape,bool)
    for (p,q),(p2,q2) in zip(r,np.roll(r,-1,0)):
        if q!=q2:m_^=((q>z)!=(q2>z))&(x<(p2-p)*(z-q)/(q2-q)+p)
    G[jj[m_],ii[m_]]=y
np.save(S+'t5/G.npy',G.astype('f4'));Gs=nd.uniform_filter(G,2,origin=0)
smp=lambda F,x,z:nd.map_coordinates(F,[(z+6800)/2-.5,(x-W0)/2-.5],order=1,mode='nearest')
nod=lambda x,z:sum(smp(G,x+a,z+b) for a in(-1.2,0,1.2) for b in(-1.2,0,1.2))/9
near=np.zeros((hh,ww),bool);pt=np.array(json.loads(json.loads(open(S+'ter55.txt').read()[5:]))).reshape(-1,4);pr=np.load(S+'pric.npy')
near[np.clip(((pt[:,2]/10+6800)/2).astype(int),0,hh-1),np.clip(((pt[:,1]/10-W0)/2).astype(int),0,ww-1)]=1;near[np.clip((pr[:,3]+6800)//2,0,hh-1),np.clip((pr[:,2]-W0)//2,0,ww-1)]=1;near=nd.binary_dilation(near,iterations=2)
i,j=np.meshgrid(np.arange(GN-1),np.arange(GM-1));x0=X0+i*10.;z0=Z0+j*10.
cell=lambda M:np.any([M[np.clip(((z0+v+6800)/2).astype(int),0,hh-1),np.clip(((x0+u-W0)/2).astype(int),0,ww-1)] for u in(1,3,5,7,9) for v in(1,3,5,7,9)],0)
nb=cell(near);riv=cell(RV);PC=P[:-1,:-1]
np.save(S+'t5/riv.npy',riv);fl=(x0>-7240)&~PC&~riv
# stadion Letná, přehrada a Stadion mládeže mají vlastní rovinu
for a,b,c,q in((230,300,340,400),(130,-690,290,-470)):fl&=~((x0>a-10)&(x0<c)&(z0>b-10)&(z0<q))
NX,NZ=np.meshgrid(X0+np.arange(GN)*10.,Z0+np.arange(GM)*10.);tgt=nod(NX,NZ)
fr=np.zeros((GM,GN),bool)
for a in(0,1):
    for b in(0,1):fr[a:GM-1+a,b:GN-1+b]|=PC|riv
qs=[(u,v) for u in(.1,.3,.5,.7,.9) for v in(.1,.3,.5,.7,.9)];Y=[smp(G,x0+u*10,z0+v*10) for u,v in qs];Nq=[near[np.clip(((z0+v*10+6800)/2).astype(int),0,hh-1),np.clip(((x0+u*10-W0)/2).astype(int),0,ww-1)] for u,v in qs]
def err(H):
    a,b,c,q=H[:-1,:-1],H[:-1,1:],H[1:,:-1],H[1:,1:];E=0
    for (u,v),y,n in zip(qs,Y,Nq):E=np.maximum(E,np.where(n,abs((a+(b-a)*u+(c-a)*v if u+v<=1 else q+(c-q)*(1-u)+(b-q)*(1-v))-y),0))
    return E
# svažité pásy ulic a cest souvisle, aby šly srovnat napříč
rm=Image.new('L',(ww,hh),0);e=ImageDraw.Draw(rm)
for b,w,l in json.loads(json.loads(open(S+'rds.txt').read()[5:])):e.line(T(l),fill=1,width=int(round(((w or 5)+(5 if b else 2))/2)))
gy,gx=np.gradient(nd.gaussian_filter(G,1.5),2.);RC_=cell((np.asarray(rm)>0)&(np.hypot(gx,gy)>.05));print('svažité ulice buněk',(RC_&fl).sum())
C=RC_&fl;H1=H.copy()
for k in range(6):
    n=C|C|(err(H1)>MEZ)&fl&nb;c=np.zeros((GM,GN),bool)
    for a in(0,1):
        for b in(0,1):c[a:GM-1+a,b:GN-1+b]|=n
    H1=np.where(c&~fr,tgt,H);print('kolo',k,'buněk',n.sum());
    if k and n.sum()-C.sum()<200:C=n;break
    C=n
H1=np.round(H1*100)/100
sys.path.insert(0,S);np.savez(S+'t5/stav.npz',H1=H1,C=C,ce=nod(x0+5,z0+5),ri=nod(x0+10,z0+5),bo=nod(x0+5,z0+10));exec(open(S+'teren5z.py').read());zapis(H1,C,nod(x0+5,z0+5),nod(x0+10,z0+5),nod(x0+5,z0+10))
