"""tri73.py JMENO – sv/JMENO -> trida3.npy (0,4 m): 0 terén, 1 budovy a předměty, 2 cesty a chodníky, 3 značení a objezdy"""
import numpy as np,sys
from multiprocessing import Pool
from svrl import Mapa
d='sv/'+sys.argv[1];M=Mapa(d);
c=np.zeros(65536,'u1')
for k,l in enumerate(M.L):c[k+1]=0 if l[4]=='TERÉN' else 3 if l[3]==-6 else 2 if l[3] in(-2,-4,-8) else 1
def f(q):return q,c[M._t(q%28,q//28)][::2,::2]
if __name__=='__main__':
    A=np.lib.format.open_memmap(d+'/trida3.npy','w+','u1',(25600,28672))
    with Pool(4) as p:
        for q,t in p.imap_unordered(f,range(700)):A[q//28*1024:q//28*1024+1024,q%28*1024:q%28*1024+1024]=t
    A.flush()
    if len(sys.argv)>2:
        B=np.load(f'sv/{sys.argv[2]}/trida3.npy',mmap_mode='r');print('shoda',(A[::3,::3]==B[::3,::3]).mean(),np.unique(A[::7,::7],return_counts=True)[1],np.unique(B[::7,::7],return_counts=True)[1])
