"""náhled: python3 kn.py out x,z,r …  snímek | výsledek ker79b"""
from ker79b import *
R=[]
for a in sys.argv[2:]:
    X,Y,r=map(float,a.split(','));i,j=int(X//250),int(Y//250);C,ok,x,z=dlaz(i,j,260);o=[]
    f=lambda X_,Z_:((X_-i*250)*2+260-.5,(Z_-j*250)*2+260-.5)
    I=np.ascontiguousarray(np.clip(C*1.7,0,255).astype('u1'));D=np.ascontiguousarray((I*.55).astype('u1'));n=len(C);P,B2,L=pokryti(i,j,n,260);D[P>0]=(60,120,60);D[L>0]=(120,220,120)
    for u in(-1,0,1):
        for v in(-1,0,1):
            if (i+u,j+v) in IX:
                q=dil(i+u,j+v)
                for t in q['t']:cv2.circle(D,tuple(int(w) for w in f(t[0],t[1])),int(t[3]*2),(60,160,255),-1)
                for t in q['b']:cv2.circle(D,tuple(int(w) for w in f(t[0],t[1])),max(1,int(round(t[2]*2))),(255,int(max(0,230-t[3]*50)),40),-1)
    cx,cy=map(int,f(X,Y));e=int(2*r);sl=np.s_[cy-e:cy+e,cx-e:cx+e];g=lambda I:cv2.resize(I[sl],(900,900),interpolation=cv2.INTER_NEAREST);R.append(np.hstack([g(I),g(D)]))
Image.fromarray(np.vstack(R)).save(sys.argv[1],quality=86)
