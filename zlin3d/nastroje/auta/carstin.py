"""carstin.py [i,j …] – auta v hlubokém stínu: stín se nejdřív srovná jasem i barvou se sluncem, pak hledá stejná síť → autst.npy [x,z,úhel,p,jas]"""
import sys,time,numpy as np,cv2
V=sys.argv[1:];sys.argv=['carnet.py'];exec(open('carnet.py').read().split("if __name__")[0].split("\nif sys.argv")[0])
def srovnej(im):
    f=im.astype('f4');V=cv2.blur(f.mean(2),(5,5));t=((V<62)&(cv2.blur(f[...,2]-f[...,0],(5,5))>8)).astype('f4');s=cv2.GaussianBlur(cv2.dilate(cv2.erode(t,np.ones((9,9))),np.ones((9,9))),(0,0),4)
    if t.mean()<.002:return None,None
    # místní pozadí ve stínu po kanálech (jen stinné body)
    w=cv2.GaussianBlur(t,(0,0),22)+1e-3;b=np.stack([cv2.GaussianBlur(f[...,k]*t,(0,0),22)/w for k in range(3)],-1);b=np.maximum(b,[3,8,14]);g=np.array([112,110,106],'f4')/b;h=np.clip(cv2.GaussianBlur(f,(0,0),.8)*g,0,255)
    m=np.clip(s*1.3,0,1)[...,None];return (f*(1-m)+h*m).astype('u1'),s
def okraj(i,j):
    im=np.zeros((1064,1064,3),'u1')
    for a in(-1,0,1):
        for b in(-1,0,1):
            q=IX.get((i+a,j+b))
            if q is None:continue
            s=lambda d:(slice(0,32),slice(968,1000)) if d<0 else (slice(32,1032),slice(0,1000)) if d==0 else (slice(1032,1064),slice(0,32));(dy,sy),(dx,sx)=s(b),s(a);im[dy,dx]=T[q,sy,sx]
    return im
def var(im,sat,us,con,bl):
    f_=im.astype('f4');V=cv2.blur(f_.mean(2),(5,5));t=((V<62)&(cv2.blur(f_[...,2]-f_[...,0],(5,5))>8)).astype('f4');s=cv2.GaussianBlur(cv2.dilate(cv2.erode(t,np.ones((9,9))),np.ones((9,9))),(0,0),4)
    w=cv2.GaussianBlur(t,(0,0),22)+1e-3;b=np.stack([cv2.GaussianBlur(f_[...,k]*t,(0,0),22)/w for k in range(3)],-1);b=np.maximum(b,[3,8,14]);h=f_/b
    if bl:h=cv2.GaussianBlur(h,(0,0),bl)
    l=h@np.array([.2,.4,.4],'f4');h=l[...,None]*(1-sat)+h*sat
    if us:h=h+us*(h-cv2.GaussianBlur(h,(0,0),2.2))
    h=np.clip(np.maximum(h,.05)**con*108,0,255);m=np.clip(s*1.3,0,1)[...,None];return (f_*(1-m)+h*m).astype('u1'),s
if __name__=='__main__':
    P=[tuple(map(jn.asarray,q)) for q in np.load('carnet.npy',allow_pickle=True)];f=jax.jit(lambda x:net(P,x));R=[];t0=time.time()
    L=[tuple(map(int,v.split(','))) for v in V] or [tuple(map(int,v.split(','))) for v in open('stl.txt').read().split()]
    for k,(i,j) in enumerate(L):
        e=okraj(i,j);im,s=srovnej(e)
        if im is None:continue
        im=[var(e,*q)[0] for q in((.3,.8,1.4,.8),(.3,.8,1,.5),(0,1.5,1.2,.8))];X=np.stack([pre(q) for q in im]+[pre(q)[:,::-1] for q in im[:1]]+[pre(q)[::-1] for q in im[:1]]);o=np.concatenate([np.asarray(f(X[k9:k9+1])) for k9 in range(5)]).copy()
        o[3]=o[3][:,::-1]*[1,1,-1];o[4]=o[4][::-1]*[1,1,-1];o=o.mean(0);p=1/(1+np.exp(-o[...,0]));im=im[0];mx=cv2.dilate(p,np.ones((3,3),'u1'));y,x=np.nonzero((p>=mx)&(p>.2));l=(x>=16)&(x<516)&(y>=16)&(y<516);y,x=y[l],x[l]
        for r,c in zip(y,x):
            if s[r*2,c*2]<.5:continue
            w=p[r-1:r+2,c-1:c+2]**2;dy,dx=np.mgrid[-1:2,-1:2];R.append((i*250+(c-16+.5+(w*dx).sum()/w.sum())/2,j*250+(r-16+.5+(w*dy).sum()/w.sum())/2,np.degrees(np.arctan2(o[r,c,2],o[r,c,1]))/2%180,p[r,c],s[r*2,c*2]))
        if k%50==0:print(k,len(R),int(time.time()-t0),'s',flush=True)
        if V:cv2.imwrite(f'st_{i}_{j}.png',im[...,::-1])
    np.save('autst.npy' if not V else 'autst_z.npy',np.array(R));print('konec',len(R),(np.array(R)[:,3]>.45).sum(),int(time.time()-t0))
