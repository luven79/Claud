# pudz.py [zapis] : plochy vedené jako asfalt/dlažba, které jsou na ortofotu holá hlína (záhony, pole, výkopy) -> 2; travnaté -> 7
import numpy as np,json,sys
from PIL import Image,ImageDraw
from scipy import ndimage as nd
RP='/home/user/Claud/zlin3d/';P=json.loads(json.loads(open('cst2.txt').read()[5:]))
try:
    LO=json.loads(open('plo.txt').read()[5:]);LO=json.loads(LO) if isinstance(LO,str) else LO
except Exception as e:LO=[];print('bez parkovišť',e)
ns={};exec(open('chst0.py').read(),ns);BP=ns['B'];V=[]
for n,x0,f in(('m',-3500,'zlin_povrch.png'),('z',-7250,'zlin_zapad_povrch.png')):
    im=Image.open('zaloha64/'+f);p=np.array(im);H,W=p.shape;d=np.load(f't5/barva_{n}.npz');c=d['c'].astype('f4');K=4   # maska po 0,5 m
    M=Image.new('L',(W*2,H*2));g=ImageDraw.Draw(M);T=lambda l:[((x-x0),(z+6800)) for x,z in np.array(l).reshape(-1,2)]
    for q in P:
        if len(q[4])<4:continue
        if q[1]=='rail':g.line(T(q[4]),fill=1,width=14);continue
        g.line(T(q[4]),fill=1,width=int(round((q[2] or 4)+2.5)),joint='curve')
    for l in LO:g.polygon(T(l[2]),fill=1)
    for b in BP:
        for e in getattr(b,'geoms',[b]):
            if e.geom_type=='Polygon' and len(e.exterior.coords)>2:g.polygon([(x-x0,z+6800) for x,z in e.exterior.coords],fill=1)
    if n=='m':g.rectangle([(-560+3500),6800,(-430+3500),6920],fill=1)
    m=nd.binary_dilation(np.array(M)>0,iterations=1);m=m.reshape(H,2,W,2).any((1,3))
    lum=c.mean(2);rb=c[...,0]/(c[...,2]+1);rg=c[...,0]/(c[...,1]+1);ex=(2*c[...,1]-c[...,0]-c[...,2])/(c.sum(2)+1)
    cand=np.isin(p,(1,3))&~m&(lum>0);L,k=nd.label(cand);idx=np.arange(1,k+1);sz=nd.sum(cand,L,idx);sun=cand&(lum>78)
    ns_=nd.sum(sun,L,idx);hl=sun&(rb>1.19)&(rg>1.055)&(rb<1.7)&(lum<150)&(ex<.05);nh=nd.sum(hl,L,idx);tr=sun&(ex>.05);nt=nd.sum(tr,L,idx)
    # po shlucích: místní podíl hlíny v okně 14 m (velké plochy bývají smíšené)
    w=7;a=nd.uniform_filter(hl.astype('f4'),w);b=nd.uniform_filter(sun.astype('f4'),w);sh=a/np.maximum(b,1e-3)
    so=cand&(sh>.62)&(b*w*w>=8);L2,k2=nd.label(so);s2=nd.sum(so,L2,np.arange(1,k2+1));so&=np.isin(L2,np.flatnonzero(s2>=25)+1)
    gr=cand&~so&tr;L3,k3=nd.label(gr);s3=nd.sum(gr,L3,np.arange(1,k3+1));gr&=np.isin(L3,np.flatnonzero(s3>=6)+1)
    print(n,'kandidátů',cand.sum(),'hlína',so.sum()*4,'m2 v',(s2>=10).sum(),'tráva',gr.sum()*4,'m2 v',(s3>=6).sum())
    for lab,LL,ss,t in(('hlína',L2,s2,25),('tráva',L3,s3,6)):
        for i in np.flatnonzero(ss>=t):V.append((int(ss[i]),lab,n,int(i+1)))
    cm2=nd.center_of_mass(so,L2,np.arange(1,k2+1)) if k2 else [];cm3=nd.center_of_mass(gr,L3,np.arange(1,k3+1)) if k3 else []
    V=[(v+((round((cm2 if v[1]=='hlína' else cm3)[v[3]-1][1]*2+x0),round((cm2 if v[1]=='hlína' else cm3)[v[3]-1][0]*2-6800)),)) if v[2]==n and len(v)==4 else v for v in V]
    q=p.copy();q[so]=2
    if n=='m':
        def pl(r,v):
            I=Image.new('L',(W,H));ImageDraw.Draw(I).polygon([((x+3500)/2-.5,(z+6800)/2-.5) for x,z in r],fill=1);q[np.array(I)>0]=v
        pl([(-101.5,318),(-86.5,318),(-86.5,364),(-90,372),(-97,373),(-100.5,368)],7)
        pl([(446,-1161),(494,-1161),(497,-1150),(446,-1150)],7) if 0 else None
    np.save(f't5/pudz_{n}.npy',np.where(q!=p,q,0).astype('u1'))
    if 'zapis' in sys.argv:o=Image.fromarray(q,'P');o.putpalette(im.getpalette());o.save(RP+f,optimize=True,bits=4)
V.sort(key=lambda v:-v[0]);json.dump(V,open('pudz.json','w'))
for t in('hlína','tráva'):print(t,[(v[0]*4,*v[4]) for v in V if v[1]==t][:24])
