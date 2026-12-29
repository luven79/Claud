import json,numpy as np
from PIL import Image,ImageDraw
import osy73m as M;M.init()
from scipy.spatial import cKDTree
R=np.load('srfnn.npy');q=json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'))
K=[(l[1]/20,l[2]/20) for l in q['l'] if l[0]>=40]+[(q['r'][k]/20,q['r'][k+1]/20) for k in range(0,len(q['r']),5) if q['r'][k+3]>=40]
R=R[R[:,3]>.42];R=R[cKDTree(np.array(K)).query(R[:,:2])[0]>5];R=R[np.argsort(-R[:,3])];S=[]
for r in R:
    if all(np.hypot(r[0]-s[0],r[1]-s[1])>12 for s in S):S.append(r)
S=np.array(S);print(len(R),len(S));np.save('srfk.npy',S);S=S[:260]
O=[]
for n,(x,z,a,p) in enumerate(S):
    g=np.arange(-9,9,.15);X,Z=np.meshgrid(x+g,z+g);I=Image.fromarray(np.clip(255*(np.nan_to_num(M.smp(X,Z))/255)**.55,0,255).astype('u1'));ImageDraw.Draw(I).text((2,2),str(n),fill=(255,255,0));O.append(np.pad(np.array(I),((0,2),(0,2),(0,0))))
w=16
while len(O)%w:O.append(np.zeros_like(O[0]))
Image.fromarray(np.vstack([np.hstack(O[k:k+w]) for k in range(0,len(O),w)])).save('srfk.jpg',quality=85)
