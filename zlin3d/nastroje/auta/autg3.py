# autg.py: kontaktní listy ortofota kolem vybraných aut (index řádku v zlin_auta.json)
import numpy as np,sys,math,functools
from PIL import Image,ImageDraw,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
import json
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4);q=np.c_[A[:,0]/10,A[:,1]/10,A[:,2]];v=np.load('autvs.npy');v=v[v[:,1]<.355];L=v[:,0].astype(int);np.save('slabe.npy',L)
@functools.lru_cache(4)
def T(a,b):
    try:return Image.open(f'hi/{a}_{b}.jpg').convert('RGB')
    except Exception:return None
def vyr(x,z,r,px):
    im=Image.new('RGB',(px,px));k=px/(2*r)
    for a in range(int((x-r)//250),int((x+r)//250)+1):
        for b in range(int((z-r)//250),int((z+r)//250)+1):
            t=T(a,b)
            if t is None:continue
            s=t.size[0]/250;X0,X1=max(x-r,a*250),min(x+r,a*250+250);Z0,Z1=max(z-r,b*250),min(z+r,b*250+250);w,h=int(round((X1-X0)*k)),int(round((Z1-Z0)*k))
            if w<1 or h<1:continue
            im.paste(t.crop((int((X0-a*250)*s),int((Z0-b*250)*s),int((X1-a*250)*s),int((Z1-b*250)*s))).resize((w,h),3),(int((X0-x+r)*k),int((Z0-z+r)*k)))
    return im
C,Rw,P,R=20,14,94,4.4
for p in range(0,len(L),C*Rw):
    S=Image.new('RGB',(C*P,Rw*P))
    for n,i in enumerate(L[p:p+C*Rw]):
        x,z,a=q[i,:3];im=vyr(x,z,R,P-2);im=im.point(lambda v:min(255,int((v/255)**.65*255)));d=ImageDraw.Draw(im);k=(P-2)/2/R;c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
        pt=[(k*(R+c*u-s*v),k*(R+s*u+c*v)) for u,v in((2.4,1.15),(2.4,-1.15),(-2.4,-1.15),(-2.4,1.15))]
        for g in range(4):
            A,B=pt[g],pt[(g+1)%4]
            for f0,f1 in((0,.2),(.8,1)):d.line([A[0]+(B[0]-A[0])*f0,A[1]+(B[1]-A[1])*f0,A[0]+(B[0]-A[0])*f1,A[1]+(B[1]-A[1])*f1],fill=(255,0,255))
        d.rectangle((0,0,20,10),fill=(0,0,0));d.text((1,-1),str(p+n),fill=(255,255,0));S.paste(im,(n%C*P,n//C*P))
    S.save(f'ai{p//(C*Rw)}.png')
print((len(L)-1)//(C*Rw)+1)
