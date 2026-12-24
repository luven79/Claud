# porovná uloženou barvu střechy (zlin_vysky.png) s ortofotem 0,5 m, dům po domu
import json,math,numpy as np
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))
V=np.array(Image.open('/home/user/Claud/zlin3d/zlin_vysky.png').convert('RGB'))
m=lambda q:V[1422+q//375,376+q%375].astype(int)
import glob,os
C={}
def hi(a,b):
    if (a,b) not in C:
        f=f'hi/{a}_{b}.jpg';C[(a,b)]=Image.open(f).convert('RGB').resize((1000,1000),Image.BILINEAR) if os.path.exists(f) and os.path.getsize(f)>30000 else None
        if len(C)>60:C.pop(next(iter(C)))
    return C[(a,b)]
O=sorted(range(min(15000,len(D['b']))),key=lambda i:(int(D['b'][i][4][0][0]//250),int(D['b'][i][4][0][1]//250)))
out=[];n0=nm=0
for i in O:
    b=D['b'][i];r=b[4][0];x=r[0::2];z=r[1::2];A=abs(sum(x[k]*z[(k+1)%len(x)]-x[(k+1)%len(x)]*z[k] for k in range(len(x))))/2
    if A<50:continue
    cx,cz=sum(x)/len(x),sum(z)/len(z);a,c=int(cx//250),int(cz//250);im=hi(a,c)
    if im is None:continue
    # střecha je na ortofotu posunutá asi o 2 m na V a 1 m na J; vezmi zmenšený půdorys
    P=[((cx+(u-cx)*.7+1.5-a*250)*4,(cz+(w-cz)*.7+.7-c*250)*4) for u,w in zip(x,z)]
    bx=[max(0,int(min(p[0] for p in P))),max(0,int(min(p[1] for p in P))),min(1000,int(max(p[0] for p in P))+1),min(1000,int(max(p[1] for p in P))+1)]
    if bx[2]-bx[0]<6 or bx[3]-bx[1]<6:continue
    k=Image.new('1',(bx[2]-bx[0],bx[3]-bx[1]));ImageDraw.Draw(k).polygon([(p[0]-bx[0],p[1]-bx[1]) for p in P],fill=1)
    q=np.array(im.crop(bx))[np.array(k)].astype(int)
    if len(q)<40:continue
    L=q.sum(1);q=q[L>=np.percentile(L,55)];o=np.median(q,0);s=m(i);nm+=1
    if s[0]==0:n0+=1
    h=lambda c:(c[0]-c[2])/(max(c)+1)   # míra červené
    red=lambda c:(c[0]-(c[1]+c[2])/2)/(max(c)+1)
    d=red(o)-red(s) if s[0] else red(o)
    dl=(o.sum()-s.sum())/3 if s[0] else 0
    out.append((i,round(cx),round(cz),round(A),[int(v) for v in o],[int(v) for v in s],round(float(d),2),round(float(dl))))
json.dump(out,open('strechy.json','w'))
print('měřeno',nm,'bez barvy',n0)
R=[t for t in out if abs(t[6])>.17];J=[t for t in out if t[5][0] and abs(t[7])>55 and abs(t[6])<=.17]
print('jiná červenost',len(R),'jiný jas',len(J))
for t in sorted(R,key=lambda t:-t[3])[:45]:print(t,D['b'][t[0]][3])
print();
for t in sorted(J,key=lambda t:-t[3])[:25]:print(t,D['b'][t[0]][3])
