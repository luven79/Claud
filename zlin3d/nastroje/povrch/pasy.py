# pasy.py [zapis] : zelené pruhy hned u silnic (dělicí pásy, předzahrádky), které mapa vede jako dlažbu nebo asfalt -> 7 (tráva); koruny stromů vynechány podle laseru
import numpy as np,json,sys
from PIL import Image,ImageDraw
from scipy import ndimage as nd
RP='/home/user/Claud/zlin3d/';P=json.loads(json.loads(open('cst2.txt').read()[5:]));LO=json.loads(json.loads(open('plo.txt').read()[5:]))
ns={};exec(open('chst0.py').read(),ns);BP=ns['B'];dsm=ns['dsm'];V=[]
from scipy.ndimage import map_coordinates as mc
G=np.load('t5/G0.npy')
for n,x0,f in(('m',-3500,'zlin_povrch.png'),('z',-7250,'zlin_zapad_povrch.png')):
    im=Image.open(RP+f);p=np.array(im);H,W=p.shape;c=np.load(f't5/barva_{n}.npz')['c'].astype('f4')
    M=Image.new('L',(W*4,H*4));g=ImageDraw.Draw(M);T=lambda l:[((x-x0)*2,(z+6800)*2) for x,z in np.array(l).reshape(-1,2)]
    for q in P:
        if len(q[4])<4:continue
        g.line(T(q[4]),fill=1,width=max(2,int(round(((q[2] or 4)+.2)*2))) if q[1]!='rail' else 16,joint='curve')
    for l in LO:g.polygon(T(l[2]),fill=1)
    for b in BP:
        for e in getattr(b,'geoms',[b]):
            if e.geom_type=='Polygon' and len(e.exterior.coords)>2:g.polygon(T(np.array(e.exterior.coords)[:,:2]),fill=1)
    fr=np.array(M,dtype='f4').reshape(H,4,W,4).mean((1,3));lum=c.mean(2);ex=(2*c[...,1]-c[...,0]-c[...,2])/(c.sum(2)+1);rb=c[...,0]/(c[...,2]+1)
    cand=np.isin(p,(1,3))&(fr<.35)&(lum>45);j,i=np.nonzero(cand);x=i*2+x0+1.;z=j*2-6799.
    h=np.asarray(dsm(x,z),float)-mc(G,[(z+6800)/2-.5,(x+7250)/2-.5],order=1,mode='nearest');lo=np.zeros_like(cand);lo[j,i]=h<1.2
    MM=Image.new('L',(W,H));g2=ImageDraw.Draw(MM);[g2.line([((x-x0)/2,(z+6800)/2) for x,z in np.array(q[4]).reshape(-1,2)],fill=1,width=int(((q[2] or 6)+12)/2),joint='curve') for q in P if q[1][:3] in('pri','sec','ter','tru') and len(q[4])>3]
    hla=np.array(MM)>0;rg=c[...,0]/(c[...,1]+1)
    a=cand&lo&(ex>.03)|cand&lo&hla&(rb>1.2)&(rb<1.7)&(lum>50)&(lum<150)&(ex>-.012);L,k=nd.label(a,np.ones((3,3)));s=nd.sum(a,L,np.arange(1,k+1));a&=np.isin(L,np.flatnonzero(s>=5)+1)
    # zacelit díry po jedné buňce uvnitř pruhu
    a|=cand&lo&(nd.uniform_filter(a.astype('f4'),3)>.6)&(ex>.02)
    I4=Image.new('L',(W,H));g3=ImageDraw.Draw(I4);[g3.line([((x-x0)/2-.5,(z+6800)/2-.5) for x,z in np.array(q[4]).reshape(-1,2)],fill=1,width=max(1,int(round((q[2] or 6)/2))),joint='curve') for q in P if q[1][:3] in('pri','sec','tru') and len(q[4])>3]
    ro=np.array(I4)>0;stred=nd.binary_closing(np.pad(ro,8),nd.generate_binary_structure(2,1),iterations=4)[8:-8,8:-8]
    veg=((ex>.03)|((rb>1.2)&(rb<1.7)&(ex>-.012)))&(lum>45)&(lum<152);po=nd.uniform_filter(nd.maximum_filter(veg.astype('f4'),3),9);st_=stred&np.isin(p,(1,3))&(fr<.75)&nd.binary_dilation(veg,iterations=2);dl=nd.uniform_filter((stred&(fr<.75)).astype('f4'),11);ve=nd.uniform_filter((stred&(fr<.75)&veg).astype('f4'),11);st_&=ve>.3*dl;print('středové pásy m2',st_.sum()*4);a|=st_
    a|=nd.binary_closing(np.pad(a&hla,6),np.ones((3,3)),iterations=3)[6:-6,6:-6]&np.isin(p,(1,3))&(fr<.6)&hla&(lum<158)&(rb>1.1)
    L,k=nd.label(a,np.ones((3,3)));s=nd.sum(a,L,np.arange(1,k+1));cm=nd.center_of_mass(a,L,np.arange(1,k+1));print(n,'kandidátů',cand.sum(),'zelených',a.sum()*4,'m2 v',k,'ploškách');V+=[(int(s[q]*4),round(cm[q][1]*2+x0),round(cm[q][0]*2-6800)) for q in range(k)]
    np.save(f't5/pasy_{n}.npy',a)
    if 'zapis' in sys.argv:q=p.copy();q[a]=7;o=Image.fromarray(q,'P');o.putpalette(im.getpalette());o.save(RP+f,optimize=True,bits=4)
V.sort(reverse=True);print(V[:40]);json.dump(V,open('pasy.json','w'))
