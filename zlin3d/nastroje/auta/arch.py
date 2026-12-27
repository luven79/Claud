# python3 arch.py body.npy out.png [n sloupců] : arch výřezů 11×11 m kolem bodů [x,z,úhel,p]; číslo v rohu
import sys,numpy as np,cv2
T=np.load('dl4.npy',mmap_mode='r');I=np.load('dl4_i.npy');IX={tuple(q):k for k,q in enumerate(I.tolist())}
def vyr(x,z,r=5.5,P=110):
    n=int(r*8);o=np.zeros((n,n,3),'u1');gx=(x-r+(np.arange(n)+.5)/4);gz=(z-r+(np.arange(n)+.5)/4)
    for i in set((gx//250).astype(int)):
        for j in set((gz//250).astype(int)):
            k=IX.get((i,j))
            if k is None:continue
            a=np.flatnonzero(gx//250==i);b=np.flatnonzero(gz//250==j);xs=((gx[a]-i*250)*4).astype(int);zs=((gz[b]-j*250)*4).astype(int)
            o[b[0]:b[-1]+1,a[0]:a[-1]+1]=T[k,zs[0]:zs[-1]+1,xs[0]:xs[-1]+1]
    o=cv2.resize(o,(P,P),interpolation=cv2.INTER_CUBIC).astype('f4')/255;m=np.percentile(o,97);o=np.clip(o/max(m,.25),0,1)**.8;return (o*255).astype('u1')
def arch(Q,out,N=18,P=100,zn=False):
    M=(len(Q)+N-1)//N;im=np.zeros((M*P,N*P,3),'u1')
    for k,q in enumerate(Q):
        a=vyr(q[0],q[1],5.5,P-2).copy()
        if zn:
            c,s=np.cos(np.radians(q[2])),np.sin(np.radians(q[2]));L,W=2.2,.95;b=np.array([(P/2+(c*u-s*v)*P/11,P/2+(s*u+c*v)*P/11) for u,v in((L,W),(L,-W),(-L,-W),(-L,W))]).round().astype(int);cv2.polylines(a,[b],True,(255,255,0),1)
        cv2.putText(a,str(k),(1,10),0,.36,(255,255,0),1);y,x=k//N*P,k%N*P;im[y:y+P-2,x:x+P-2]=a
    cv2.imwrite(out,im[...,::-1])
if __name__=='__main__':arch(np.load(sys.argv[1]),sys.argv[2])
