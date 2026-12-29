import numpy as np,cv2,json
from skl import list_
O=np.load('or05.npy',mmap_mode='r');L=np.load('skL.npy',mmap_mode='r');M=np.load('hrM.npy',mmap_mode='r');R=np.load('skR.npy',mmap_mode='r');B=np.load('skB.npy',mmap_mode='r');P=np.load('parr.npy',mmap_mode='r')
Q=json.load(open('skv.json'));out=[];k3=np.ones((3,3),'u1')
G=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['g'];W=np.zeros(M.shape,'u1')
f=lambda l:((np.array(l,float).reshape(-1,2)+[7250,6800])*32).round().astype('i4')
for g in G:
    if g[0] in('pitch','playground','track') and len(g[1][0])>5:cv2.fillPoly(W,[f(g[1][0])],1,8,4)
for q in Q:
    if q[7]<=1:continue
    y0=max(0,int((q[13]+6800-60)*2));x0=max(0,int((q[12]+7250-60)*2));s=np.s_[y0:y0+240,x0:x0+240];l=L[s];m=(l==q[0]).astype('u1')
    if not m.any():continue
    o=O[s].astype('f4');v=o.mean(2);lg=np.log(o+5);F=np.stack([lg.mean(2)/.16,(lg[...,1]-lg[...,0])/.06,(lg[...,1]-lg[...,2])/.08],-1);F=cv2.GaussianBlur(F,(0,0),.8)
    in1=m&~cv2.erode(m,k3,iterations=3)&cv2.erode(m,k3);d1=cv2.dilate(m,k3);ou=cv2.dilate(m,k3,iterations=4)&~d1&(M[s]==1)&(B[s]==0)
    if in1.sum()<8 or ou.sum()<12:continue
    # každý vnější bod proti nejbližšímu vnitřnímu
    _,li=cv2.distanceTransformWithLabels((1-in1).astype('u1'),2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(in1);T=np.zeros(li.max()+1,int);T[li[ys,xs]]=np.arange(len(ys))
    a=ou>0;j=T[li[a]];E=F[ys[j],xs[j]]-F[a];e=float(np.linalg.norm(np.median(E,0)));sh=float((v[a]<62).mean())
    p=int(np.bincount(P[y0//2:y0//2+120,x0//2:x0//2+120][m[::2,::2][:120,:120]>0],minlength=9).argmax()) if m[::2,::2].any() else 0
    w=cv2.distanceTransform(m,2,3).max();bd=(d1&(B[s]==1)).sum()/d1.sum()
    g=(W[s][m>0]>0).mean();tx=float(v[m>0].std()/max(8,v[m>0].mean()))
    out.append((q,e,sh,p,float(w),float(bd),float(g),tx))
json.dump(out,open('skv4.json','w'));A=[e for e in out if e[0][3]<=8 and e[4]>1.9 and e[6]<.2 and e[3]!=4 and e[2]>.55]
print(len(out),len(A),np.percentile([e[1] for e in A],[5,25,50,75,95]).round(2))
A.sort(key=lambda e:e[1]);n=len(A)
for k,(a,b) in enumerate(((0,.25),(.25,.5),(.5,.8))):
    S=A[int(a*n):int(b*n)];z=[S[i] for i in np.linspace(0,len(S)-1,63).astype(int)];print(k,z[0][1],z[-1][1],len(S),sum(e[0][1] for e in S)/4)
    for e in z:e[0][4]=e[1]
    list_([e[0] for e in z],f'skF{k}.jpg',9)
