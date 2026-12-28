# ruční záplata terénu u náměstí Práce: vozovka T. Bati a Štefánikovy podle hladké plochy z tbter.py, chodník až po korunu zdi se posune s ní
import numpy as np
from PIL import Image
from scipy import ndimage as nd
F=np.load('t5/F.npy',mmap_mode='r');M=np.load('t5/tbM.npy',mmap_mode='r');I=np.array(Image.open('zaloha76/t5/vysky0.png').convert('RGB')).astype(int);GM=1001
x0,z0,x1,z1,u,v=-530,260,-400,340,600,0
W=np.array([[-490,327.5],[-481.5,322.8],[-470,318.6],[-457.3,312.0],[-444.4,304.8],[-432.2,297.4],[-424.4,290.6]])
b=I[GM+v:GM+v+z1-z0+1,u:u+x1-x0+1];h=(b[...,0]*256+b[...,1]-32768)/100.;X,Z=np.meshgrid(np.arange(x0,x1+1.),np.arange(z0,z1+1.))
st=lambda A:np.stack([np.asarray(A[z0+6800+a:z1+6801+a,x0+7260+c:x1+7261+c],float) for a in(-1,0) for c in(-1,0)])
f=st(F);co=(st(M)==2).sum(0)>=3;fm=np.nanmean(np.where(st(M)==2,f,np.nan),0)
# vzdálenost od zdi a strana (horní = jih)
dw=np.full(X.shape,9e9);up=np.zeros(X.shape,bool);tt=np.zeros(X.shape)
for k,(a,c) in enumerate(zip(W[:-1],W[1:])):
    q=c-a;L=np.hypot(*q);t0=((X-a[0])*q[0]+(Z-a[1])*q[1])/L;t=np.clip(t0,0,L);d=np.hypot(X-a[0]-q[0]/L*t,Z-a[1]-q[1]/L*t);l=d<dw;dw[l]=d[l];up[l]=((X-a[0])*-q[1]+(Z-a[1])*q[0]>0)[l];tt[l]=np.where(((k==0)&(t0<0))|((k==len(W)-2)&(t0>L)),1,0)[l]
print('jádro uzlů',co.sum(),'v něm pod zdí',(co&~up&(tt==0)).sum(),'změna p50/max',np.median((fm-h)[co]).round(2),abs(fm-h)[co].max().round(2))
dc,ii=nd.distance_transform_edt(~co,return_indices=True);de=nd.gaussian_filter(np.where(co,fm-h,0),1.5)/np.maximum(nd.gaussian_filter(co.astype(float),1.5),1e-3);de=de[ii[0],ii[1]]
w=np.where(up&(tt==0)&(Z<np.interp(X,[W[0,0],W[-1,0]],[345,310])),1.,0)*(dw<14);w=np.where(w>0,np.clip((14-dc)/4,0,1),np.clip(1-dc/7,0,1)*(up|(tt==1)))
low=(~up)&(tt==0);w[low]=0
nw=np.where(co,fm,h+de*w)
# chodník mezi obrubníkem a zdí: rovně navazuje na vozovku (laser je tu rozmazaný zdí)
E_=np.where(co,fm,0);E_=E_[ii[0],ii[1]];E_=np.where(co,fm,nd.gaussian_filter(E_,1.2));LS=np.r_[0,np.cumsum(np.hypot(*np.diff(W,axis=0).T))];al=np.zeros(X.shape);dm=np.full(X.shape,9e9)
for k,(a,c) in enumerate(zip(W[:-1],W[1:])):
    q=c-a;L=np.hypot(*q);t=np.clip(((X-a[0])*q[0]+(Z-a[1])*q[1])/L,0,L);d=np.hypot(X-a[0]-q[0]/L*t,Z-a[1]-q[1]/L*t);l=d<dm;dm[l]=d[l];al[l]=(LS[k]+t)[l]
ws=np.clip(np.minimum(al,LS[-1]-al)/7,0,1)*(up&(tt==0)&(dc<14)&~co);nw=nw*(1-ws)+E_*ws
# trávník a schody u východní zdi parkovacího domu: trávník rovně podle laseru 6 m od zdi, plošina ve výšce chodníku, schody rovnoměrně dolů
aa=(X+569.4)*.93085-(Z-315.8)*.36539;bb=(X+569.4)*.36539+(Z-315.8)*.93085;pk=lambda a,b:nd.map_coordinates(nw,[315.8-a*.36539+b*.93085-z0,-569.4+a*.93085+b*.36539-x0],order=1,mode='nearest')
N0_=nw.copy();# pata zdi: náměstí pod ní rovně podle laseru 6,5 m před zdí
_gx=nd.sobel(nd.gaussian_filter(dw,1),1);_gz=nd.sobel(nd.gaussian_filter(dw,1),0);_l=np.hypot(_gx,_gz)+1e-9;_t=np.maximum(0,6.5-dw);_s=nd.map_coordinates(nw,[Z-z0+_gz/_l*_t,X-x0+_gx/_l*_t],order=1,mode='nearest');g=low&(dw<6.5)&(aa>80);_s=np.where(low,_s,0);_w=low.astype(float);_s=nd.gaussian_filter(_s*_w,1.5)/np.maximum(nd.gaussian_filter(_w,1.5),1e-6);print('pata max',abs(_s-nw)[g].max().round(2));nw=np.where(g,_s,nw)
g=(aa>70.6)&(aa<80)&(bb>9)&(bb<35.7);k=np.clip((bb-9)/3,0,1)*np.clip((80-aa)/2,0,1);nw=np.where(g,nw*(1-k)+pk(np.full(X.shape,80.),np.minimum(bb,31))*k,nw)
g=(aa>65.4)&(aa<=72.6)&(bb>36)&(bb<44.6);pl=pk(np.clip(aa,66,72),np.full(X.shape,44.6));nw=np.where(g,pl,nw)
g=(aa>72.6)&(aa<98)&(bb>8)&(bb<35.7)&((aa<80)|low);_w=g.astype(float);_s=nd.gaussian_filter(nw*_w,3)/np.maximum(nd.gaussian_filter(_w,3),1e-6);nw=np.where(g,nw+(_s-nw)*np.clip((98-aa)/5,0,1)*np.clip((bb-8)/5,0,1),nw)
y1_=float(pk(np.array([72.]),np.array([44.6]))[0]);y2_=float(pk(np.array([83.5]),np.array([34.]))[0]);g=(aa>72.6)&(aa<83.5)&(bb>=35.7)&(bb<38.4);nw=np.where(g,y1_+(y2_-y1_)*np.clip((aa-72.6)/10,0,1),nw);print('schody',y1_,y2_)
# okraj záplaty = výška sousedního terénu, dovnitř plynule 4 m (kromě míst u zdi)
_q=np.load('t5/hn.npz');_o=np.argsort(_q['U']);_U=_q['U'][_o];_hn=_q['hn'][_o];_P=_q['P']
def uz(x,z):
    k=np.int64(z+6800)*20000+np.int64(x+7260);i=np.searchsorted(_U,k);return _hn[i] if i<len(_U) and _U[i]==k else np.nan
def ven(x,z,sx,sz):   # výška těsně za hranou; sx,sz = směr ven
    c=_P[int((z+sz*.5+6800)//10),int((x+sx*.5+7260)//10)] if sx else _P[int((z+sz*.5+6800)//10),int((x+.01+7260)//10)]
    r={10:1,5:2,2:5,0:10}.get(int(c));
    if r is None:return np.nan
    if sx:z0_=np.floor((z+6800)/r)*r-6800;t=(z-z0_)/r;return uz(x,z0_)*(1-t)+(uz(x,z0_+r)*t if t else 0)
    x0_=np.floor((x+7260)/r)*r-7260;t=(x-x0_)/r;return uz(x0_,z)*(1-t)+(uz(x0_+r,z)*t if t else 0)
ED=np.full(X.shape,np.nan)
for i in range(X.shape[1]):ED[0,i]=ven(x0+i,z0,0,-1);ED[-1,i]=ven(x0+i,z1,0,1)
for j in range(X.shape[0]):ED[j,0]=ven(x0,z0+j,-1,0);ED[j,-1]=ven(x1,z0+j,1,0)
g=~np.isnan(ED);dd=ED-nw;print('okraj: uzlů',g.sum(),'rozdíl p50/90/max',np.percentile(abs(dd[g]),[50,90,100]).round(2));g&=abs(dd)<.8
jj=nd.distance_transform_edt(~g,return_distances=False,return_indices=True);e_=np.minimum.reduce([X-x0,x1-X,Z-z0,z1-Z]);nw=nw+np.where(e_<4,dd[jj[0],jj[1]],0)*np.clip(1-e_/4,0,1)*(np.hypot(X-X[jj[0],jj[1]],Z-Z[jj[0],jj[1]])<4.5);r=np.round(nw*100).astype(int)+32768;g=np.abs(np.diff(nw,axis=1)).max();print('změna mimo jádro max',abs(nw-h)[~co].max().round(2));b[...,0]=r>>8;b[...,1]=r&255
Image.fromarray(I.astype('u1')).save('t5/vysky0.png')
O=np.array(Image.open('/home/user/Claud/zlin3d/zlin_vysky.png'));k=O[...,:2] if O.ndim==3 else None;O[GM+v:GM+v+z1-z0+1,u:u+x1-x0+1,:2]=b[...,:2];Image.fromarray(O).save('/home/user/Claud/zlin3d/zlin_vysky.png',optimize=True)
