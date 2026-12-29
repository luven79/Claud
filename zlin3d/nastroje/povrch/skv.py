"""skv.py – šedé skvrny ve stínu: souvislé kusy 'dlažby' v masce, které leží převážně ve stínu a nedotýkají se žádné cesty"""
import numpy as np,json,cv2
M=np.load('hrM.npy',mmap_mode='r');H,Wd=M.shape
w=json.loads(json.loads(open('wk2.txt').read().strip()[5:]))
# cesty, budovy a zpevněné plochy z modelu
R=np.zeros((H,Wd),'u1')
f=lambda l:((np.array(l,float).reshape(-1,2)+[7250,6800])*2*16).round().astype('i4')
for c,wd,l in w['r']:cv2.polylines(R,[f(l)],False,1,max(1,int(round((wd+1.6)*2))),cv2.LINE_8,4)
B=np.zeros((H,Wd),'u1')
for l in w['b']:cv2.fillPoly(B,[f(l)],1,cv2.LINE_8,4)
np.save('skR.npy',R);np.save('skB.npy',B);print(R.mean(),B.mean())
