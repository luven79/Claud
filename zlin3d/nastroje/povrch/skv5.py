"""skv5.py – falešná 'dlažba' ve stínu (bez ostré hrany proti trávě) zpět na trávu; po maska78.py spustit znovu a pak hrexp.py zapis"""
import numpy as np,json,os
M=np.load('hrM.npy')
if not os.path.exists('skz_ix.npy'):
    L=np.load('skL.npy',mmap_mode='r');K=[]
    for q,e,sh,p,w,bd,g,tx in json.load(open('skv4.json')):
        if q[7]<=1 or g>.2 or p==4 or w<=1.5 or sh<.55:continue
        if (q[3]<=8 and e<2.05) or (q[3]>8 and e<1.1 and p in(1,3)):K.append(q[0])
    for a,b in((2384,132),(285,458)):pass
    T=np.zeros(int(L.max())+1,bool);T[K]=1;ix=np.flatnonzero(T[np.array(L)].ravel());np.save('skz_ix.npy',ix.astype('i8'));print('kusů',len(K))
ix=np.load('skz_ix.npy');print('m2',len(ix)/4,'dosud 0:',(M.ravel()[ix]==0).sum()/4);M.ravel()[ix]=1;np.save('hrM.npy',M)
