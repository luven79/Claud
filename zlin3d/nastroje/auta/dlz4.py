"""Ortofoto hi/ zmenšené na 4 px/m -> dl4.npz po dlaždicích (1000x1000x3)."""
import glob,re,numpy as np,cv2
from multiprocessing import Pool
def f(p):
    a,b=map(int,re.findall(r'(-?\d+)_(-?\d+)\.jpg',p)[0]);im=cv2.imread(p)
    if im is None:return None
    return a,b,cv2.resize(im[...,::-1],(1000,1000),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    cv2.setNumThreads(1)
    with Pool(4) as p:r=[x for x in p.imap_unordered(f,sorted(glob.glob('hi/*.jpg')),chunksize=8) if x]
    np.save('dl4_i.npy',np.array([x[:2] for x in r]));m=np.lib.format.open_memmap('dl4.npy','w+',np.uint8,(len(r),1000,1000,3))
    for k,x in enumerate(r):m[k]=x[2]
    print(len(r))
