"""cary73.py – ověření každé nakreslené čáry proti ortofotu (8 bodů/m): kontrast proti okolí po 0,5 m, příčný posun do 0,4 m -> cary73.npy [index, délka, medián kontrastu, podíl délky s kontrastem > 9, posun, tmavost okolí]"""
import os,json,numpy as np,cv2
from multiprocessing import Pool
from collections import defaultdict
N=json.load(open(os.environ.get('ZN','/home/user/Claud/zlin3d/zlin_znaceni.json')));OF=np.arange(-1.5,1.51,.125)
B=defaultdict(list);LN=[]
for i,l in enumerate(N['l']):
    x,z=l[1]/20,l[2]/20;P=[(x,z)]
    for k in range(3,len(l),2):x+=l[k]/20;z+=l[k+1]/20;P.append((x,z))
    P=np.array(P);d=np.hypot(*np.diff(P,axis=0).T);s=np.r_[0,np.cumsum(d)];LN.append(s[-1])
    if s[-1]<.3:continue
    t=np.arange(.15,s[-1],.4);X=np.interp(t,s,P[:,0]);Y=np.interp(t,s,P[:,1]);j=np.clip(np.searchsorted(s,t)-1,0,len(d)-1);u=np.diff(P,axis=0)[j]/np.maximum(d[j],1e-6)[:,None]
    for a in range(len(t)):B[(int(X[a]//250),int(Y[a]//250))].append((i,X[a],Y[a],-u[a,1],u[a,0]))
def j(q):
    k,V=q;f=f'hi/{k[0]}_{k[1]}.jpg'
    if not os.path.exists(f):return None
    im=cv2.imread(f,0)
    if im is None:return None
    V=np.array(V);h,w=im.shape;x=(V[:,1,None]+V[:,3,None]*OF-k[0]*250)*w/250-.5;y=(V[:,2,None]+V[:,4,None]*OF-k[1]*250)*h/250-.5
    return V[:,0],cv2.remap(cv2.GaussianBlur(im,(3,3),0),x.astype('f4'),y.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f4')
if __name__=='__main__':
    cv2.setNumThreads(1)
    with Pool(4) as p:R=[r for r in p.imap_unordered(j,B.items(),chunksize=4) if r]
    I=np.concatenate([r[0] for r in R]).astype(int);V=np.vstack([r[1] for r in R]);o=np.argsort(I,kind='stable');I=I[o];V=V[o];e=np.flatnonzero(np.diff(I))+1;out=[]
    for a in np.split(np.arange(len(I)),e):
        v=V[a];m=v.mean(0);best=None
        for c in range(9,16):   # střed čáry -0,375..0,375 m
            ce=v[:,c-1:c+2].max(1) if 0 else v[:,c];s=(np.minimum(v[:,c-5:c-2].mean(1),1e9)+v[:,c+3:c+6].mean(1))/2;k=ce-np.maximum(v[:,c-5:c-2].mean(1),v[:,c+3:c+6].mean(1));q=np.median(k)
            if best is None or q>best[0]:best=(q,(k>5).mean(),OF[c],np.median(s))
        out.append((I[a[0]],LN[I[a[0]]],*best))
    O=np.array(out);np.save('cary73.npy',O);print(len(O),'čar',round(O[:,1].sum()),'m; kontrast p5..95',np.percentile(O[:,2],[5,10,25,50,75]).round(1))
    for a,b in((0,6075),(6075,9999)):
        m=(O[:,0]>=a)&(O[:,0]<b);print(a,m.sum(),round(O[m,1].sum()),'slabé <3:',(O[m,2]<3).sum(),round(O[m&(O[:,2]<3),1].sum()),'m; <6:',(O[m,2]<6).sum(),round(O[m&(O[:,2]<6),1].sum()))
    print('posun medián',np.median(O[O[:,2]>8,4]))
    # šířka hřebene (průměrný příčný profil) – vyjeté koleje jsou široké, čára má do 0,35 m
    PF=np.array([V[a].mean(0) for a in np.split(np.arange(len(I)),e)]);np.save('cary73p.npy',PF)
