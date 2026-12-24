# hroby na hřbitovech z ortofota: směr a rozteč řad z projekce kamenných ploch, hrob = buňka v řadě s převahou kamene
import json,numpy as np,shapely
from PIL import Image,ImageDraw
from shapely.geometry import Polygon,LineString,Point
from scipy import ndimage as nd
a2=lambda r:np.array(r,float).reshape(-1,2);Z='/home/user/Claud/zlin3d/';D=json.load(open(Z+'zlin.json'));U=json.load(open(Z+'zlin_ulice.json'));N=json.load(open(Z+'zlin_domy.json'))
S={}
def dsm(x,z):
    i,j=int((x+3500)//1250),int((z+6800)//1250)
    if (i,j) not in S:S[i,j]=np.load(f'dsm/{i}_{j}.npy')/100.
    return S[i,j][min(1249,int(z+6800-j*1250)),min(1249,int(x+3500-i*1250))]
G=np.load('dmr2.npy',mmap_mode='r');gh=lambda x,z:float(G[int((z+6800)/2),int((x+3500)/2)])-224.4413
O=[];MM=[]
for n,(a,g) in enumerate(json.load(open('cuzkv/ZABAGED_POLOHOPIS_116.json'))):
    P=Polygon(a2(g[0])).buffer(0)
    if P.area>50000:continue
    x0,z0,x1,z1=[int(v) for v in P.bounds];x0-=6;z0-=6;x1+=6;z1+=6;im=Image.new('RGB',((x1-x0)*2,(z1-z0)*2))
    for j in range(8):
        for i in range(6):
            a=-3500+i*1250;b=-6800+j*1250
            if a<x1 and a+1250>x0 and b<z1 and b+1250>z0:im.paste(Image.open(f'ort/{i}_{j}.jpg'),(int((a-x0)*2),int((b-z0)*2)))
    A=np.asarray(im).astype(float);R,Gc,B=A[...,0],A[...,1],A[...,2];lum=A.mean(2);gr=Gc-(R+B)/2
    pm=np.zeros(lum.shape,bool);YY,XX=np.mgrid[0:lum.shape[0],0:lum.shape[1]];pm=shapely.contains_xy(P,x0+(XX+.5)/2,z0+(YY+.5)/2);hh,ed=np.histogram(gr[pm&(lum>75)],80);ce=(ed[1:]+ed[:-1])/2;w1=np.cumsum(hh);w2=w1[-1]-w1;m1=np.cumsum(hh*ce)/np.maximum(w1,1);m2=(np.sum(hh*ce)-np.cumsum(hh*ce))/np.maximum(w2,1);T=max(4,ce[np.argmax(w1*w2*(m1-m2)**2)]);print('  práh zeleně',round(T,1))
    st=((gr<T)&(lum>88))|((gr<T-3)&(lum>40)&(lum<=88));H,W=lum.shape;X,Y=np.meshgrid(x0+(np.arange(W)+.5)/2,z0+(np.arange(H)+.5)/2)
    cest=[LineString(a2(r[3])).buffer((r[1] or 2)/2+.5) for r in D['r']+U if len(r[3])>=4 and LineString(a2(r[3])).intersects(P)]
    dom=[(q,b) for q,b in enumerate(D['b']) if len(b[4][0])>5 and Polygon(a2(b[4][0])).buffer(0).centroid.within(P.buffer(2))];dn=[(q,b) for q,b in enumerate(N['n']) if Polygon(a2(b[0])/10).centroid.within(P)]
    pryc=[]
    for t,L in(('b',[(q,a2(b[4][0])) for q,b in dom]),('n',[(q,a2(b[0])/10) for q,b in dn])):
        for q,r in L:
            c=Polygon(r).buffer(0);x,z=c.centroid.x,c.centroid.y;h=np.median([dsm(u.x,u.y)-gh(u.x,u.y) for u in(Point(x+dx,z+dz) for dx in(-1,0,1) for dz in(-1,0,1))]);print('   ',t,q,round(c.area),'výška',round(float(h),1),[round(x),round(z)]);
            if h<2:pryc.append([t,q,[round(float(v),1) for v in r[0]]])
            else:cest.append(c.buffer(.6))
    M=P.buffer(-1);bez=shapely.unary_union(cest) if cest else Point(0,0);M=M.difference(bez);m=shapely.contains_xy(M,X,Y);w=(st&m).astype(float);det=w-nd.gaussian_filter(w,6)/np.maximum(nd.gaussian_filter(m.astype(float),6),.05);det[~m]=0
    xs,ys=X[m],Y[m];d=det[m];best=(0,)
    cx,cz=P.centroid.x,P.centroid.y
    for ang in range(0,180,1):
        t=np.radians(ang);v=-(xs-cx)*np.sin(t)+(ys-cz)*np.cos(t);b=np.bincount(((v-v.min())/.25).astype(int),weights=d);c=np.bincount(((v-v.min())/.25).astype(int));p=b/np.maximum(c,20);f=np.abs(np.fft.rfft(p-p.mean(),4096));fr=np.fft.rfftfreq(4096,.25);k=(fr>1/6.5)&(fr<1/1.9);q=f[k].max()*1
        if q>best[0]:best=(q,ang,1/fr[k][f[k].argmax()])
    _,ang,roz=best;ang={4:144,5:5}.get(n,ang);t=np.radians(ang);u=(np.cos(t),np.sin(t));print(n,round(P.area),'směr řad',ang,'rozteč',round(roz,2))
    # řady: maxima projekce v pruzích po 12 m (řady nejsou všude stejně)
    s=(X-cx)*u[0]+(Y-cz)*u[1];v=-(X-cx)*u[1]+(Y-cz)*u[0];H9=[]
    wf=nd.gaussian_filter(w,.8);L=[]
    f=lambda ss,vv:nd.map_coordinates(wf,[((cz+ss*u[1]+vv*u[0])-z0)*2-.5,((cx+ss*u[0]-vv*u[1])-x0)*2-.5],order=1)
    sm,sM,vm,vM=s[m].min(),s[m].max(),v[m].min(),v[m].max();vs=np.arange(vm,vM,.25)
    # hladově bez překryvu: buňka 1,35 × 2,3 m s největším podílem kamene
    ss=np.arange(sm,sM,.25);vg=np.arange(vm,vM,.25);SS,VV=np.meshgrid(ss,vg);F9=nd.map_coordinates(w,[((cz+SS*u[1]+VV*u[0])-z0)*2-.5,((cx+SS*u[0]-VV*u[1])-x0)*2-.5],order=1);sc=nd.uniform_filter(F9,(8,5));sc+=.02*nd.gaussian_filter(F9,(3,20))
    ox=np.argsort(-sc.ravel());ob=np.zeros(sc.shape,bool);ME=M.buffer(-.5)
    for o9 in ox:
        a9,b9=divmod(int(o9),sc.shape[1])
        if sc[a9,b9]<.56:break
        if ob[a9,b9]:continue
        q,vv0=ss[b9],vg[a9];p=(cx+q*u[0]-vv0*u[1],cz+q*u[1]+vv0*u[0])
        if not shapely.contains_xy(ME,*p):continue
        ob[max(0,a9-9):a9+10,max(0,b9-5):b9+6]=True
        uu,vv=np.meshgrid(q+np.linspace(-.4,.4,3),vv0+np.linspace(-.7,.7,4));yy=((cz+uu*u[1]+vv*u[0])-z0)*2;xx=((cx+uu*u[0]-vv*u[1])-x0)*2;C=np.median(A[np.clip(yy.astype(int),0,H-1).ravel(),np.clip(xx.astype(int),0,W-1).ravel()],0);H9.append((*p,C))
    print('  hrobů',len(H9),'pryč',pryc);MM.append((n,A,x0,z0,H9,u))
    cl=[0 if c.mean()<85 else 1 if c[0]-c[2]>16 else 2 if c.mean()>165 else 3 for _,_,c in H9]
    O.append([[round(float(u[0]),3),round(float(u[1]),3)],[int(round(v*10)) for x,z,_ in H9 for v in(x,z)],''.join(map(str,cl)),pryc])
json.dump(O,open('hroby.json','w'),separators=(',',':'));import os;print(os.path.getsize('hroby.json'))
o=Image.new('RGB',(1800,1800))
for k,(n,A,x0,z0,H9,u) in enumerate(MM):
    im=Image.fromarray(A.astype('u1')).resize((A.shape[1]*3,A.shape[0]*3),3);d=ImageDraw.Draw(im)
    for x,z,_ in H9:
        q=[((x+u[0]*a-u[1]*b-x0)*6,(z+u[1]*a+u[0]*b-z0)*6) for a,b in((-.5,-1),(.5,-1),(.5,1),(-.5,1))];d.polygon(q,outline=(255,0,0))
    im.thumbnail((600,900));o.paste(im,(k%3*600,k//3*900))
o.save('hroby.png')
