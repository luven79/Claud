import numpy as np,json,cv2,sys
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a']).reshape(-1,4)
D=np.load('dl4.npy',mmap_mode='r');I={tuple(q):n for n,q in enumerate(np.load('dl4_i.npy').tolist())}
M=np.load('hrM.npy',mmap_mode='r');R=np.load('hrR5.npy',mmap_mode='r');L=[]
for n,q in enumerate(A):
    x,z=q[0]/10,q[1]/10;i,j=int((x+7250)*2),int((z+6800)*2)
    if 3<i<M.shape[1]-4 and 3<j<M.shape[0]-4 and not R[j,i] and M[j-2:j+3,i-2:i+3].mean()>.5:L.append(n)
print(len(L));P=108
for s in range(0,len(L),180):
    out=[]
    for n in L[s:s+180]:
        x,z=A[n][0]/10,A[n][1]/10;i,j=int(np.floor(x/250)),int(np.floor(z/250));k=I.get((i,j));im=np.zeros((P,P,3),'u1')
        if k is not None:
            px,pz=int((x-i*250)*4),int((z-j*250)*4);t=np.zeros((48,48,3),'u1');y0,x0=max(0,pz-24),max(0,px-24);u=np.array(D[k][y0:pz+24,x0:px+24]);t[y0-pz+24:y0-pz+24+u.shape[0],x0-px+24:x0-px+24+u.shape[1]]=u;im=cv2.resize(t,(P,P),interpolation=3)[...,::-1].copy()
            if im.mean()<60:im=np.clip(im*2.2,0,255).astype('u1')
        a=np.radians(A[n][2]);c,w=np.cos(a),np.sin(a);sc=P/12;pts=[(P/2+(c*l-w*b)*sc,P/2+(w*l+c*b)*sc) for l,b in((2.2,.95),(2.2,-.95),(-2.2,-.95),(-2.2,.95))]
        cv2.polylines(im,[np.int32(pts)],True,(0,255,255),1);cv2.putText(im,str(n),(1,10),0,.36,(255,255,255),1);out.append(im)
    while len(out)%18:out.append(np.zeros((P,P,3),'u1'))
    cv2.imwrite(f'atr{s//180}.jpg',np.vstack([np.hstack(out[k:k+18]) for k in range(0,len(out),18)]),[1,88])
