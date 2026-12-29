"""strmo78.py [zapis] – strmá auta (sklon > 12 %): najde do 2,4 m rovnější místo na stejném povrchu bez kolize s jiným autem"""
import json,sys,numpy as np
P=json.load(open('strmo78.json'));R=np.array(json.loads(json.loads(open('strmo78.txt').read()[5:])),float)/100
F='/home/user/Claud/zlin3d/zlin_auta.json';J=json.load(open(F));A=np.array(J['a'],float).reshape(-1,4)
OLD=np.array(json.load(open('aut_pred78.json'))['a'],float).reshape(-1,4)
G=np.load('t5/G0.npy',mmap_mode='r')
def g(x,z):
    u=(z+6800)/2;v=(x+7250)/2;j,i=int(u),int(v);p,q=u-j,v-i;return float(G[j,i]*(1-p)*(1-q)+G[j+1,i]*p*(1-q)+G[j,i+1]*(1-p)*q+G[j+1,i+1]*p*q)
U=[(u,v) for u in np.arange(-2.4,2.41,.4) for v in np.arange(-2,2.01,.4)]
h=R;p=(h[...,0]+h[...,1]-h[...,2]-h[...,3])/2/3.2;r=(h[...,0]+h[...,3]-h[...,1]-h[...,2])/2/1.6;tw=abs(h[...,0]+h[...,2]-h[...,1]-h[...,3])/2;S=np.hypot(p,r)+tw*1.0
def rect(x,z,a):
    t=np.radians(a);c,s=np.cos(t),np.sin(t);return np.array([[x+c*u-s*v,z+s*u+c*v] for u in np.linspace(-2.1,2.1,8) for v in np.linspace(-.85,.85,4)])
def kol(x,z,a,i):
    n=np.flatnonzero((np.hypot(A[:,0]/10-x,A[:,1]/10-z)<4.7)&(np.arange(len(A))!=i));pt=rect(x,z,a)
    for j in n:
        t=np.radians(A[j,2]);c,s=np.cos(t),np.sin(t);dx,dz=pt[:,0]-A[j,0]/10,pt[:,1]-A[j,1]/10
        if ((abs(dx*c+dz*s)<2.15)&(abs(-dx*s+dz*c)<.92)).any():return True
    return False
c0=U.index(min(U,key=lambda q:abs(q[0])+abs(q[1])));kde={'posun':0,'svah':0,'pryč':0,'nechat':0};X=[];ven=np.ones(len(A),bool)
for k,(x,z,a) in enumerate(P):
    if 0<x<165 and 458<z<468:continue   # řada u zdi na Hradské (vlastní rovina)
    i=np.argmin(abs(A[:,0]/10-x)+abs(A[:,1]/10-z))
    if abs(A[i,0]/10-x)+abs(A[i,1]/10-z)>.15:continue
    s0=S[k,c0];t=np.radians(a);c,s=np.cos(t),np.sin(t);nov=np.min(abs(OLD[:,0]-A[i,0])+abs(OLD[:,1]-A[i,1]))>.5
    d=np.hypot((g(x+c*2.5,z+s*2.5)-g(x-c*2.5,z-s*2.5))/5,(g(x-s*1.5,z+c*1.5)-g(x+s*1.5,z-c*1.5))/3)
    if s0<.15:kde['nechat']+=1;continue
    co=[(np.hypot(u,v)+max(0,S[k,q]-.08)*12,q) for q,(u,v) in enumerate(U) if S[k,q]<min(.125,s0*.7)]
    done=False
    for w,q in sorted(co)[:12]:
        u,v=U[q];X2,Z2=x+c*u-s*v,z+s*u+c*v
        if not kol(X2,Z2,a,i):A[i,0]=round(X2*10);A[i,1]=round(Z2*10);kde['posun']+=1;done=True;break
    if done:continue
    if d>.62*s0 and s0<.2:kde['svah']+=1;continue
    if not nov and s0<.3 and d>.5*s0:kde['svah']+=1;continue
    X.append((round(x,1),round(z,1),round(s0*100),round(d*100),int(nov)));ven[i]=False;kde['pryč']+=1
print(kde);X.sort();print(X)
if 'zapis' in sys.argv:J['a']=[int(v) for v in A[ven].ravel()];json.dump(J,open(F,'w'),separators=(',',':'));print('zapsáno',ven.sum())
