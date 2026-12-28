"""orto73.py – ortofoto má polohu bez opravy; dlaždice hi/ byly stažené s posunem -0,75/+0,35 m navíc. hi_st/ -> hi/ (+ dl4.npy)"""
import os,numpy as np,cv2,sys
from multiprocessing import Pool
cv2.setNumThreads(1);A='hi_st/';B='hi/'
def rd(a,b):
    f=f'{A}{a}_{b}.jpg';im=cv2.imread(f) if os.path.exists(f) else None
    return im if im is None or im.shape[:2]==(2014,2000) else cv2.resize(im,(2000,2014))
def job(n):
    a,b=map(int,n[:-4].split('_'));T=rd(a,b);O=np.empty_like(T);O[3:,:-6]=T[:-3,6:]
    E=rd(a+1,b);N=rd(a,b-1);NE=rd(a+1,b-1)
    O[3:,-6:]=E[:-3,:6] if E is not None else T[:-3,-1:]
    O[:3,:-6]=N[-3:,6:] if N is not None else T[:1,6:]
    O[:3,-6:]=NE[-3:,:6] if NE is not None else O[3:4,-6:]
    cv2.imwrite(B+n,O,[cv2.IMWRITE_JPEG_QUALITY,93]);return a,b,cv2.resize(O,(1000,1000),interpolation=cv2.INTER_AREA)[...,::-1]
if __name__=='__main__':
    if not os.path.exists('hi_st'):os.rename('hi','hi_st');os.mkdir('hi')
    L=np.load('dl4_i.npy').tolist();M=np.lib.format.open_memmap('dl4n.npy','w+','u1',(len(L),1000,1000,3))
    with Pool(4) as p:
        for k,(a,b,t) in enumerate(p.imap(job,[f'{a}_{b}.jpg' for a,b in L],chunksize=8)):assert [a,b]==L[k];M[k]=t
    M.flush();rest=set(os.listdir('hi_st'))-set(os.listdir('hi'));print('zbývá',len(rest),list(rest)[:4])
