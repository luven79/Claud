"""stl.py – kontrolní list aut nalezených ve stínu (astn.npy) na zesvětleném ortofotu"""
import numpy as np,cv2,sys
sys.argv=['x','x.jpg'];exec(open('svet.py').read().split("L=[tuple")[0]);import re
N=np.load('astn.npy');from scipy.spatial import cKDTree as K_;NI=np.flatnonzero(K_(np.load('stvid.npy')).query(N[:,:2])[0]>1.);P=108
def v2(x,z,r=6):
    n=int(r*8);i,j=int(np.floor(x/250)),int(np.floor(z/250));k=I.get((i,j))
    if k is None:return np.zeros((P,P,3),'u1')
    px,pz=int((x-i*250)*4),int((z-j*250)*4);t=np.zeros((n,n,3),'f4');y0,x0=max(0,pz-n//2),max(0,px-n//2);u=np.array(D[k][y0:pz+n//2,x0:px+n//2]);t[y0-pz+n//2:y0-pz+n//2+u.shape[0],x0-px+n//2:x0-px+n//2+u.shape[1]]=u
    b=np.maximum(np.median(t.reshape(-1,3),0),[3,8,14]);t=np.clip(t*(80/b),0,255);return cv2.resize(t.astype('u1'),(P,P),interpolation=3)[...,::-1].copy()
for s in range(0,len(NI),180):
    out=[]
    for n in NI[s:s+180]:
        q=N[n]
        im=v2(q[0],q[1]);a=np.radians(q[2]);c,w=np.cos(a),np.sin(a);sc=P/12
        cv2.polylines(im,[np.int32([(P/2+(c*l-w*b)*sc,P/2+(w*l+c*b)*sc) for l,b in((2.2,.95),(2.2,-.95),(-2.2,-.95),(-2.2,.95))])],True,(0,255,255),1);cv2.putText(im,str(n),(1,10),0,.36,(255,255,255),1);out.append(im)
    while len(out)%18:out.append(np.zeros((P,P,3),'u1'))
    cv2.imwrite(f'stl{s//180}.jpg',np.vstack([np.hstack(out[k:k+18]) for k in range(0,len(out),18)]),[1,86])
print(len(N),len(NI))
