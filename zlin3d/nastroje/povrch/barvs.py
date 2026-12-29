"""barvs.py – složí bv/*.npz do map: ulice, chodníky, zpevněné, zeleň → bvm_{0..3}.npy (float, 2 m) a náhled"""
import numpy as np,cv2,glob,re
C=np.zeros((4,5000,5625,3),'f4');W=np.zeros((4,5000,5625),'f4')
for f in glob.glob('bv/*.npz'):
    i,j=map(int,re.findall(r'-?\d+',f[3:])[:2]);d=np.load(f);r0,c0=(j*250+6800)//2,(i*250+7250)//2;y=d['i']//125+r0;x=d['i']%125+c0;m=(y>=0)&(y<5000)&(x>=0)&(x<5625)
    C[d['k'][m],y[m],x[m]]=d['c'][m];W[d['k'][m],y[m],x[m]]=d['n'][m]/64
def cisti(k):
    c=C[k];w=W[k];r,g_,b=c[...,0],c[...,1],c[...,2];v=c.mean(2);bad=np.zeros(w.shape,bool)
    if k!=3:bad|=(g_>r+1)|(v>212)|(b>r+16)|(r-g_>42)|(g_-b>34)
    else:bad|=(b>g_+4)|(v>190)|(r-g_>34)
    if k==0:bad|=(r-b>44)
    if k<3:bad|=(g_-(r+b)/2>3.5)|((v<100)&(g_-b>11))
    else:bad|=(r>g_+13)|(v>172)
    w[bad&(w>0)]=0
    for _ in range(2):
        m=(w>0).astype('f4');G=lambda a:cv2.GaussianBlur(a,(0,0),2.2);n=G(m);z=1/(2*np.pi*2.2**2);q=np.maximum(n-z*m,1e-5);lm=(G(c*m[...,None])-z*c*m[...,None])/q[...,None]
        d=np.abs(c-lm).max(2);w[(m>0)&(((d>26)&(n>4*z))|(n<3*z))]=0
for k,nm in enumerate(('ulice','chodníky','zpevněné','zeleň')):
    cisti(k);m=W[k]>0;c=C[k][m].astype('f4');print(nm,int(m.sum()*4),'m²',np.percentile(c,[10,50,90],0).round().tolist())
    out=None;S=(1.6,4,12,40,160) if k!=3 else (2.2,6,20,60,200)
    if k<2:S=(2.4,6,16,50,160)
    for s in S:
        q=1 if s<=6 else 4 if s<=20 else 16;w=W[k];cc=C[k]*w[...,None]
        if q>1:
            H,V=5000//q*q,5625//q*q;w=cv2.resize(w[:H,:V],(V//q,H//q),interpolation=cv2.INTER_AREA);cc=cv2.resize(cc[:H,:V],(V//q,H//q),interpolation=cv2.INTER_AREA)
        g=lambda a:cv2.GaussianBlur(a,(0,0),s/q);w=g(w);cc=g(cc)
        if q>1:w=cv2.resize(w,(5625,5000));cc=cv2.resize(cc,(5625,5000))
        v=cc/np.maximum(w,1e-6)[...,None];a=np.clip(w/.2,0,1)[...,None]
        out=v*a if out is None else out+v*a*(1-A); A=a if s==S[0] else A+a*(1-A)
    v=out/np.maximum(A,1e-6);v[A[...,0]<1e-5]=np.median(c,0);np.save(f'bvm_{k}.npy',v.astype('f2'))
