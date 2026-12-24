import json,numpy as np
from PIL import Image,ImageDraw
t=[l for l in open('strev.txt') if l.startswith('EVAL ')][0][5:].strip();j=json.loads(t);j=json.loads(j) if isinstance(j,str) else j
R,X=j;D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['b'];P={i:b[4][0] for i,b in enumerate(D)};K={i:b[2] for i,b in enumerate(D)}
for i,r,k in X:P[i]=r;K[i]=k
T={}
def dsm(x,z):
    px,pz=x+3500,z+6800
    if not(0<=px<7500 and 0<=pz<10000):return None
    k=(px//1250,pz//1250)
    if k not in T:T[k]=np.load(f'dsm/{k[0]}_{k[1]}.npy')/100
    return T[k]
bad=[];n=0
for i,top,med,A in R:
    r=P[i];xs,zs=r[::2],r[1::2]
    x0,z0,x1,z1=int(min(xs))-1,int(min(zs))-1,int(max(xs))+2,int(max(zs))+2
    im=Image.new('1',(x1-x0,z1-z0));ImageDraw.Draw(im).polygon([(x-x0,z-z0) for x,z in zip(xs,zs)],fill=1)
    v=[]
    for b,a in zip(*np.nonzero(np.array(im))):
        d=dsm(a+x0,b+z0)
        if d is not None:v.append(d[(b+z0+6800)%1250,(a+x0+3500)%1250])
    if len(v)<8:continue
    n+=1;h=np.percentile(v,88);bad.append((round(float(top-h),1),i,round(sum(xs)/len(xs)),round(sum(zs)/len(zs)),A,top,round(float(h),1),K[i]))
print('domů',n);q=np.array([b[0] for b in bad]);print('rozdíl: |d|<1:',(abs(q)<1).mean().round(3),'>3:',(q>3).sum(),'<-3:',(q<-3).sum())
json.dump(bad,open('strev.json','w'),default=float)
for b in sorted(bad)[::-1][:45]:print(b)
print('nízké');
for b in sorted(bad)[:30]:print(b)
