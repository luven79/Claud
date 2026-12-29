"""sraf.py – šrafované plochy: sraf(x,z) najde směr a rozteč pruhů a každý pruh obkreslí zvlášť -> [[x0,z0,x1,z1],…], šířka"""
import numpy as np,cv2,osy73m as M
M.init()
st=.1
def plocha(x,z,h):
    g=np.arange(-h,h+.01,st);X,Z=np.meshgrid(x+g,z+g);C=np.nan_to_num(M.smp(X,Z));L=np.log(C.mean(-1)+10);return L-cv2.GaussianBlur(L,(0,0),14),C
def gab(I,a,lam,s=9.):
    k=np.arange(-26,27);x,y=np.meshgrid(k,k);u=x*np.cos(a)+y*np.sin(a);g=np.exp(-(x*x+y*y)/(2*s*s));w=g*np.exp(1j*2*np.pi*u*st/lam);w-=g*w.sum()/g.sum();w/=np.abs(w).sum()/2
    return cv2.filter2D(I,-1,w.real.astype('f4'))+1j*cv2.filter2D(I,-1,w.imag.astype('f4'))
def sraf(x,z,h=14.,a0=None,rs=2.5,th=.42):
    I,C=plocha(x,z,h);I=I.astype('f4');n=I.shape[0];c=n//2;B=None;r=int(rs/st)
    for a in np.radians(np.arange(0,180,7.5)) if a0 is None else np.radians([a0-5,a0,a0+5]):
        for lam in(.85,1.,1.15,1.32,1.5):
            e=np.abs(gab(I,a,lam));m=np.percentile(e[c-r:c+r,c-r:c+r],80)*(1.15-.25*(lam>1.4))
            if B is None or m>B[0]:B=(m,a,lam)
    B=(0,B[1],B[2])
    for _ in range(2):
        _,a1,l1=B
        for a in a1+np.radians([-3,-1.5,0,1.5,3]):
            for lam in l1*np.array([.93,.97,1.,1.03,1.07]):
                m=np.percentile(np.abs(gab(I,a,lam))[c-r:c+r,c-r:c+r],80)
                if m>B[0]:B=(m,a,lam)
    sc,a,lam=B;w=gab(I,a,lam);e=np.abs(w);m=(e>th*sc).astype('u1');nn,lb,s,_=cv2.connectedComponentsWithStats(m,connectivity=4)
    v=lb[c-r:c+r,c-r:c+r];l=np.bincount(v[v>0]).argmax() if (v>0).any() else 0
    if l==0:return [],sc,a,lam
    R=cv2.dilate((lb==l).astype('u1'),np.ones((5,5),'u1'))>0
    # pruhy: souvislé světlé kusy (fáze Gaborovy odezvy blízko 0) v oblasti; každý nahrazen úsečkou
    ph=np.angle(w);b=(R&(np.abs(ph)<1.45)).astype('u1');bl=cv2.GaussianBlur(I,(0,0),1.6);nn,lb,s,_=cv2.connectedComponentsWithStats(b,connectivity=4);out=[]
    tx,ty=-np.sin(a),np.cos(a)
    for q in range(1,nn):
        if s[q,4]<25:continue
        yy,xx=np.nonzero(lb==q);p=xx*tx+yy*ty;o=xx*np.cos(a)+yy*np.sin(a);oo=np.median(o);
        if o.max()-o.min()>lam/st*1.3:continue
        t=np.arange(p.min()-4,p.max()+5);px,py=oo*np.cos(a)+t*tx,oo*np.sin(a)+t*ty;H=lam/st/2
        f=lambda d:cv2.remap(bl,(px+d*np.cos(a)).astype('f4')[None],(py+d*np.sin(a)).astype('f4')[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
        k=f(0)-np.maximum(f(H),f(-H));k=np.convolve(k,np.ones(3)/3,'same');g=np.nonzero(k>.045+.12*max(sc,.05))[0]
        if len(g)<4:continue
        i=np.split(g,np.nonzero(np.diff(g)>5)[0]+1);i=max(i,key=len)
        if len(i)*st<.5:continue
        t0,t1=t[i[0]]+1,t[i[-1]]-1;u0,v0=oo*np.cos(a),oo*np.sin(a);out.append([x+(u0+t0*tx-c)*st,z+(v0+t0*ty-c)*st,x+(u0+t1*tx-c)*st,z+(v0+t1*ty-c)*st])
    return out,sc,a,lam
if __name__=='__main__':
    import sys,json
    from PIL import Image,ImageDraw
    P=json.load(open(sys.argv[2]))[int(sys.argv[3]):int(sys.argv[4])];R=[];O=[]
    for n,(x,z) in enumerate(P):
        o,sc,a,lam=sraf(x,z);O.append([x,z,o,round(float(lam),2)]);s=14;I,C=plocha(x,z,14.);im=Image.fromarray(np.clip(255*(C/255)**.55,0,255).astype('u1')).resize((392,392));d=ImageDraw.Draw(im)
        A=np.array(im);
        for q in o:d.line([((q[0]-x+14)*s,(q[1]-z+14)*s),((q[2]-x+14)*s,(q[3]-z+14)*s)],fill=(255,0,0),width=2)
        d.text((3,3),f'{int(sys.argv[3])+n} {x:.0f},{z:.0f} l{lam:.2f} s{sc:.2f} n{len(o)}',fill=(255,255,0));R.append(np.array(im))
    while len(R)%5:R.append(np.zeros_like(R[0]))
    Image.fromarray(np.vstack([np.hstack(R[k:k+5]) for k in range(0,len(R),5)])).save(sys.argv[1],quality=86);json.dump(O,open(sys.argv[1][:-4]+'.json','w'))
