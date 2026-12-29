import numpy as np,cv2
a=np.load('hrM_a.npy',mmap_mode='r');b=np.load('hrM.npy',mmap_mode='r');d=((np.asarray(b)>0)&(np.asarray(a)==0)).astype('u1')
q,lb,st,ce=cv2.connectedComponentsWithStats(d,connectivity=8);i=np.argsort(-st[1:,4])[:700]+1
DL=np.load('dl4.npy',mmap_mode='r');DI={tuple(t):k for k,t in enumerate(np.load('dl4_i.npy').tolist())};O=[]
CS={}
def T(k):
    if k not in CS:
        CS[k]=cv2.GaussianBlur(cv2.resize(np.array(DL[DI[k]]),(500,500),interpolation=cv2.INTER_AREA).astype('f4'),(0,0),.9) if k in DI else None
    return CS[k]
for c in i:
    x,y,w,h,n=st[c]
    if n<60:break
    Y,X=np.nonzero(lb[y:y+h,x:x+w]==c);Y+=y;X+=x;xm=X*.5-7250;zm=Y*.5-6800;v=[]
    I=np.floor(xm/250).astype(int);J=np.floor(zm/250).astype(int)
    for k in set(zip(I,J)):
        t=T(k)
        if t is None:continue
        m=(I==k[0])&(J==k[1]);v.append(t[((zm[m]-k[1]*250)*2).astype(int),((xm[m]-k[0]*250)*2).astype(int)])
    if not v:continue
    v=np.vstack(v);s=v.sum(1)/3;v=v[(s>10)&(s<62)]
    if len(v)<20:O.append((xm.mean(),zm.mean(),n/4,99,99,0));continue
    lg=np.log(v+6);ls=1.74*(lg[:,1]-lg[:,0])+20.8*(lg[:,1]-lg[:,2])-8.63*lg.mean(1)+35
    O.append((xm.mean(),zm.mean(),n/4,np.median(ls),np.percentile(ls,30),(v[:,1]-(v[:,0]+v[:,2])/2).mean()))
O=np.array(O);np.save('lsk.npy',O)
for r in O[:16]:print(np.round(r,1).tolist())
print(np.percentile(O[:,3],[10,25,50,75,90]))
