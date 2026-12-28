"""car73u.py [zapis] – falešné čáry (vyjeté koleje, troleje, obrubníky) pryč; čáry vedené po tětivě zatáčky přichytit na skutečnou čáru (hledání hřebene ±2,6 m). Vždy ze zaloha73o."""
import json,sys,numpy as np,cv2
from shapely.geometry import LineString
from shapely import STRtree
N=json.load(open('zaloha73o/zlin_znaceni.json'));O=np.load('cary73.npy');W=np.load('cary73w.npy');OF=np.arange(-2.6,2.61,.125);C={}
def dl(a,b):
    if (a,b) not in C:
        if len(C)>60:C.clear()
        g=cv2.imread(f'hi/{a}_{b}.jpg',0);C[(a,b)]=None if g is None else cv2.GaussianBlur(g,(3,3),0)
    return C[(a,b)]
def body(l):
    x,z=l[1]/20,l[2]/20;P=[(x,z)]
    for k in range(3,len(l),2):x+=l[k]/20;z+=l[k+1]/20;P.append((x,z))
    return np.array(P)
def smp(x,z):
    v=np.zeros(x.shape,'f4');a=np.floor(x/250).astype(int);b=np.floor(z/250).astype(int)
    for i,j in {(i,j) for i,j in zip(a.ravel(),b.ravel())}:
        g=dl(i,j)
        if g is None:continue
        h,w=g.shape;m=(a==i)&(b==j);q=cv2.remap(g,((x-i*250)*w/250-.5).astype('f4'),((z-j*250)*h/250-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);v[m]=q[m]
    return v
def hreben(P):
    d=np.hypot(*np.diff(P,axis=0).T);s=np.r_[0,np.cumsum(d)];t=np.arange(0,s[-1]+.01,.5);c=np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])];h=2.;f=lambda a:np.c_[np.interp(a,s,P[:,0]),np.interp(a,s,P[:,1])];u=f(np.minimum(t+h,s[-1]))-f(np.maximum(t-h,0));u/=np.hypot(*u.T)[:,None];n=np.c_[-u[:,1],u[:,0]]
    X=c[:,0,None]+n[:,0,None]*OF;Y=c[:,1,None]+n[:,1,None]*OF;v=smp(X,Y);m=len(OF);k=np.full_like(v,-20);q=np.arange(5,m-5)
    k[:,q]=v[:,q]-np.maximum((v[:,q-5]+v[:,q-4]+v[:,q-3])/3,(v[:,q+5]+v[:,q+4]+v[:,q+3])/3);k=np.clip(k,-20,30)
    S=np.zeros_like(k);B=np.zeros(k.shape,int);S[0]=k[0]
    for i in range(1,len(k)):
        a=np.stack([np.r_[[-9e9]*max(0,-e),S[i-1][max(0,e):m+min(0,e)],[-9e9]*max(0,e)]-12*abs(e) for e in(-1,0,1)]);j=a.argmax(0);S[i]=k[i]+a[j,np.arange(m)];B[i]=np.arange(m)+np.array((-1,0,1))[j]
    p=[int(S[-1].argmax())]
    for i in range(len(k)-1,0,-1):p.append(int(np.clip(B[i][p[-1]],0,m-1)))
    p=np.array(p[::-1]);kk=k[np.arange(len(k)),p];o=OF[p];o=np.convolve(np.pad(o,2,'edge'),np.ones(5)/5,'valid');return c+n*o[:,None],float(np.median(kk)),float((kk>14).mean()),o
def rdp(p,e=.06):
    if len(p)<3:return p
    a,b=p[0],p[-1];d=b-a;l=np.hypot(*d) or 1;h=np.abs(d[0]*(p[:,1]-a[1])-d[1]*(p[:,0]-a[0]))/l;i=int(h.argmax());return np.r_[rdp(p[:i+1],e)[:-1],rdp(p[i:],e)] if h[i]>e else p[[0,-1]]
zp=lambda w,P:[w,*(lambda q:[int(q[0,0]),int(q[0,1]),*np.diff(q,axis=0).ravel().astype(int).tolist()])(np.round(P*20))]
pry=set();nov={};LS=[LineString(body(l)) if len(l)>=5 else None for l in N['l']];ok=[i for i,l in enumerate(LS) if l is not None];T=STRtree([LS[i] for i in ok]);KT={int(o[0]):o[2] for o in O};zz=0;Q=[]
for o,w in zip(O,W):
    i=int(o[0]);L,k,bg=o[1],o[2],o[5]
    fal=(k<19 and w[0]>.5 and L>6 and bg>70) or (k<9 and L>4 and bg>70) or (k<5 and L>2.5);slab=k<16 and L>4
    if not(fal or slab):continue
    P,m,pod,of=hreben(body(N['l'][i]));r=0
    if m>=22 and pod>.75 and abs(of).max()<2.4 and (k<6 or np.median(abs(of))<.9):
        g=LineString(P);ne=[ok[j] for j in T.query(g,predicate='dwithin',distance=.3) if ok[j]!=i and KT.get(ok[j],0)>12]
        kr=sum(g.intersection(LS[j].buffer(.35)).length for j in ne)
        if kr<.25*g.length:nov[i]=zp(N['l'][i][0],rdp(P));r=1
        else:zz+=1
    if not r and fal:pry.add(i)
    elif not r and m>=22 and pod>.75:pry.add(i)
    Q.append((i,L,k,r))
print('zkoušeno',len(Q),'přichyceno',len(nov),round(sum(LS[i].length for i in nov)),'m; vyřazeno',len(pry),round(sum(LS[i].length for i in pry)),'m (z toho už nakresleno jinou čarou',zz,')')
json.dump([sorted(pry),{str(k):v for k,v in nov.items()}],open('car73u.json','w'))
if "zapis" in sys.argv and "car73u" in sys.argv[0]:
    N['l']=[nov.get(i,l) for i,l in enumerate(N['l']) if i not in pry];json.dump(N,open('/home/user/Claud/zlin3d/zlin_znaceni.json','w'),separators=(',',':'));print('čar',len(N['l']))
