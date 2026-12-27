import numpy as np,arch
M=np.load('dlm.npy',mmap_mode='r');I=np.load('dl4_i.npy');IX={tuple(q):k for k,q in enumerate(I.tolist())}
def tr(x,z):
    k=np.array([IX.get((int(a//250),int(b//250)),-1) for a,b in zip(x,z)]);return np.where(k>=0,M[k,(z%250).astype(int),(x%250).astype(int)],0)
T=arch.T
def pix(x,z):
    k=np.array([arch.IX.get((int(a//250),int(b//250)),0) for a,b in zip(x,z)]);return T[k,((z%250)*4).astype(int).clip(0,999),((x%250)*4).astype(int).clip(0,999)].astype('f4')
