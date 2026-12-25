# okraje červených ploch vedené v rastru jako hlína (2) → tráva nebo dlažba podle ortofota
import numpy as np,json
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/';F='/home/user/Claud/zlin3d/zlin_povrch.png'
im=Image.open(F);A=np.array(im);A0=A.copy()
import re
s=open(S+'r55.html').read()
SK=json.loads(re.search(r'const SKH=(\{.*?\});\n',s).group(1));MA=json.loads(re.search(r'const MAL=\[\.\.\.(\[.*?\]\]),\.\.\.\[\[',s).group(1)+'') if 0 else None
def kap(c1,c2,r):
    import math
    L=math.hypot(c1[0]-c2[0],c1[1]-c2[1]);v=[-(c1[1]-c2[1])/L,(c1[0]-c2[0])/L];a0=math.atan2(v[1],v[0]);l=[]
    for c,b in((c1,a0),(c2,a0-math.pi)):
        for k in range(25):t=b-math.pi*k/24;l+=[c[0]+math.cos(t)*r,c[1]+math.sin(t)*r]
    return l
P=[kap(*SK['A'][:3]),kap(*SK['B'][:3]),SK['As'],SK['Bw'],SK['Bn'],SK['Cg'],SK['E']]
i=s.index('const MAL=[...')+len('const MAL=[...');d=0
for k in range(i,i+20000):
    d+=(s[k]=='[')-(s[k]==']')
    if d==0:break
P+=[q[2] for q in json.loads(s[i:k+1])];print(len(P))
M=Image.new('L',(3750,5000));D=ImageDraw.Draw(M)
for p in P:D.polygon([((p[j]+3500)/2,(p[j+1]+6800)/2) for j in range(0,len(p),2)],fill=1)
M=np.asarray(M)>0;near=nd.distance_transform_edt(~M)<=4.5
t=near&((A==2)|(A==3)&M)
gi=nd.distance_transform_edt(~((A>=4)&(A<=9)),return_distances=False,return_indices=True)
ys,xs=np.nonzero(t);ch=[0,0];C={}
for y,x in zip(ys,xs):
    X=x*2;Z=y*2;a,b=X//1250,Z//1250
    if (a,b) not in C:C[a,b]=np.asarray(Image.open(S+f'ort/{a}_{b}.jpg').convert('RGB')).astype(float)
    c=C[a,b][(Z%1250)*2:(Z%1250)*2+4,(X%1250)*2:(X%1250)*2+4].mean((0,1));e=(2*c[1]-c[0]-c[2])/(c.sum()+12);red=(c[0]-c[1])/(c.sum()+12)
    if M[y,x] or red>.06 or e>.018 or c.sum()<170:A[y,x]=A[gi[0][y,x],gi[1][y,x]];ch[0]+=1
    else:A[y,x]=1;ch[1]+=1
print(ch,(A!=A0).sum());o=Image.fromarray(A,'P');o.putpalette(im.getpalette());o.save(F,optimize=True)
