import numpy as np,json
from scipy import ndimage as nd
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/';W0,Z0=-7250,-6800
q=np.load(S+'t5/zem.npz');zem=q['zem'];M=q['M'];Y=np.load(S+'t5/Y1.npy')
A=np.array(Image.open(Z+'zlin_povrch.png'));B=np.array(Image.open(Z+'zlin_zapad_povrch.png'))
P=np.zeros((5000,5625),'u1');P[:,1875:]=A;P[:,:1875]=B
pv=np.kron(P==1,np.ones((2,2),bool))
z=zem&(nd.uniform_filter(zem.astype('f4'),3)>.6)
hi=nd.maximum_filter(np.where(z,Y,-99),7);lo=nd.minimum_filter(np.where(z,Y,99),7)
# u hrany musí být zpevněno aspoň na jedné straně
e=(hi>-90)&(lo<90)&(hi-lo>1.7)&(hi-lo<7)&(M==0)&nd.binary_dilation(pv&zem,iterations=4)
l,k=nd.label(e,np.ones((3,3)));o=nd.find_objects(l);a=np.bincount(l.ravel());a[0]=0
ex=Image.new('L',(e.shape[1],e.shape[0]),0);d=ImageDraw.Draw(ex)
D=json.load(open(Z+'zlin_zdi.json'))
for w in D['w']:r=w[0];d.line([(r[i]-W0,r[i+1]-Z0) for i in range(0,len(r),2)],fill=1,width=9)
import re
for m in re.finditer(r'\{x0:(-?\d+),z0:(-?\d+),x1:(-?\d+),z1:(-?\d+)',open(S+'r55.html').read()):
    x0,z0,x1,z1=map(int,m.groups());d.rectangle([x0-W0,z0-Z0,x1-W0,z1-Z0],fill=1)
ex=np.asarray(ex)>0;R=[]
for j in range(1,k+1):
    if a[j]<14:continue
    s_=o[j-1];h,w=s_[0].stop-s_[0].start,s_[1].stop-s_[1].start;L=np.hypot(h,w)
    if L<10:continue
    m=l[s_]==j;v=ex[s_][m].mean();R.append((j,round(L),int((s_[1].start+s_[1].stop)/2+W0),int((s_[0].start+s_[0].stop)/2+Z0),int(a[j]),round(float(np.median((hi-lo)[s_][m])),1),round(float(v),1)))
N=[r for r in R if r[6]<.4];print(len(R),'z toho nové',len(N),'délka',sum(r[1] for r in N))
N.sort(key=lambda r:-r[1]*r[5]);print([r[1:6] for r in N[:60]])
np.savez_compressed(S+'t5/hrany.npz',l=l,N=np.array([r[0] for r in N]))
