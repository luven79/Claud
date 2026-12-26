# such.py [zapis] : větší plochy suché (žlutavé) trávy vedené jako dlažba nebo asfalt -> 7
import numpy as np,json,sys
from PIL import Image,ImageDraw
from scipy import ndimage as nd
RP='/home/user/Claud/zlin3d/';P=json.loads(json.loads(open('cst2.txt').read()[5:]));LO=json.loads(json.loads(open('plo.txt').read()[5:]));ns={};exec(open('chst0.py').read(),ns);BP=ns['B'];V=[]
AU=json.loads(json.loads(open('auts60.txt').read()[5:]))['k']
for n,x0,f in(('m',-3500,'zlin_povrch.png'),('z',-7250,'zlin_zapad_povrch.png')):
    im=Image.open('zaloha64/p2/'+f);p=np.array(im);H,W=p.shape;c=np.load(f't5/barva_{n}.npz')['c'].astype('f4');M=Image.new('L',(W*2,H*2));g=ImageDraw.Draw(M);T=lambda l:[((x-x0),(z+6800)) for x,z in np.array(l,float).reshape(-1,2)]
    for q in P:
        if len(q[4])>3:g.line(T(q[4]),fill=1,width=int(round((q[2] or 4)+1)) if q[1]!='rail' else 5,joint='curve')
    for l in LO:g.polygon(T(l[2]),fill=1)
    for l in AU:
        if len(l[1])>5:g.polygon(T(l[1]),fill=1)
    for b in BP:
        for e in getattr(b,'geoms',[b]):
            if e.geom_type=='Polygon' and len(e.exterior.coords)>2:g.polygon(T(np.array(e.exterior.coords)[:,:2]),fill=1)
    fr=np.array(M,'f4').reshape(H,2,W,2).mean((1,3));lum=c.mean(2);rb=c[...,0]/(c[...,2]+1);rg=c[...,0]/(c[...,1]+1);ex=(2*c[...,1]-c[...,0]-c[...,2])/(c.sum(2)+1)
    ca=np.isin(p,(1,3))&(fr<.5);h=ca&(ex>.022)&(rb>1.12)&(lum>60)&(lum<175)|ca&(ex>.05)&(lum>50);w=5;s=nd.uniform_filter(h.astype('f4'),w)/np.maximum(nd.uniform_filter(ca.astype('f4'),w),1e-3)
    I5=Image.new('L',(W,H));g5=ImageDraw.Draw(I5);[g5.line([((x-x0)/2-.5,(z+6800)/2-.5) for x,z in np.array(q[4],float).reshape(-1,2)],fill=1) for q in P if q[1]=='rail' and len(q[4])>3]
    dr=nd.distance_transform_edt(np.array(I5)==0)*2;h=ca&(dr>=5)&(dr<=17)&(fr<.1)&(rb>1.165)&(rg>1.02)&(lum>55)&(lum<160);s=nd.uniform_filter(h.astype('f4'),w)/np.maximum(nd.uniform_filter((ca&(dr>=5)&(dr<=17)).astype('f4'),w),1e-3)
    XX=np.arange(W)*2+x0+1.;ZZ=(np.arange(H)*2-6799.)[:,None];zap=(XX<-6300)&(ZZ>2100)&(ZZ<2420);OK=np.zeros((H,W),bool)
    for x_,z_ in((-1397,380),(-497,-99),(-1115,210),(-3292,1172),(-5379,1852),(-6962,1872)):OK|=(abs(XX-x_)<18)&(abs(ZZ-z_)<18)
    a=h&(s>.6)&OK|ca&zap&(dr>=4)&(dr<=20)&(rb>1.11)&(nd.uniform_filter(((rb>1.165)&(lum<165)).astype('f4'),5)>.45)&(lum<170);L,k=nd.label(a);z=nd.sum(a,L,np.arange(1,k+1));a&=np.isin(L,np.flatnonzero(z>=12)+1);L,k=nd.label(a);z=nd.sum(a,L,np.arange(1,k+1));cm=nd.center_of_mass(a,L,np.arange(1,k+1));print(n,'suchá tráva m2',a.sum()*4,'ploch',k)
    V+=[(int(z[q]*4),round(cm[q][1]*2+x0),round(cm[q][0]*2-6800)) for q in range(k)];np.save(f't5/pasy_{n}.npy',a)
    if n=='z':j,i=int((2205+6800)/2),int((-6480+7250)/2);print('u trati',p[j,i-3:i+4],c[j,i-3:i+4].astype(int).tolist())
    if 'zapis' in sys.argv:q=p.copy();q[a]=7;o=Image.fromarray(q,'P');o.putpalette(im.getpalette());o.save(RP+f,optimize=True,bits=4)
V.sort(reverse=True);json.dump(V,open('pasy.json','w'));print(V[:30])
