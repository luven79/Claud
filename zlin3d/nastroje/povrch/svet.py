import numpy as np,cv2,sys
D=np.load('dl4.npy',mmap_mode='r');I={tuple(q):n for n,q in enumerate(np.load('dl4_i.npy').tolist())}
def vyrez(x,z,r,S=900):
    n=int(r*8);xs=x-r+(np.arange(n)+.5)/4;zs=z-r+(np.arange(n)+.5)/4;o=np.zeros((n,n,3),'u1')
    for i in np.unique(np.floor(xs/250).astype(int)):
        for j in np.unique(np.floor(zs/250).astype(int)):
            k=I.get((int(i),int(j)))
            if k is None:continue
            a=np.flatnonzero(np.floor(xs/250)==i);b=np.flatnonzero(np.floor(zs/250)==j);o[np.ix_(b,a)]=np.array(D[k])[np.ix_(((zs[b]-j*250)*4).astype(int),((xs[a]-i*250)*4).astype(int))]
    f=o.astype('f4');wb=np.array([2.6,1.55,1.05]);d=np.clip(1-f.mean(2,keepdims=True)/90,0,1);f=f*(1-d)+f*wb*2.0*d;im=cv2.resize(np.clip(f,0,255).astype('u1'),(S,S),interpolation=3)[...,::-1].copy()
    st=10 if r<60 else 20
    for v in range(int(np.ceil((x-r)/st))*st,int(x+r)+1,st):
        p=int((v-x+r)/(2*r)*S);cv2.line(im,(p,0),(p,S),(0,255,255),1) if v%(st*5)==0 else cv2.line(im,(p,0),(p,8),(0,255,255),1);cv2.putText(im,str(v),(p+1,20),0,.32,(0,255,255),1)
    for v in range(int(np.ceil((z-r)/st))*st,int(z+r)+1,st):
        p=int((v-z+r)/(2*r)*S);cv2.line(im,(0,p),(8,p),(0,255,255),1);cv2.putText(im,str(v),(10,p+4),0,.32,(0,255,255),1)
    return im
L=[tuple(map(float,q.split(','))) for q in sys.argv[2:]];cv2.imwrite(sys.argv[1],np.hstack([vyrez(*q) for q in L]))
