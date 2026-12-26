# skóre všech aut: jak výrazný je obrys auta na ortofotu blízko jeho polohy
import autsn as a,numpy as np,json
from multiprocessing import Pool
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)
if __name__=='__main__':
    # nejdřív známá falešná a skutečná
    q=np.load('autch.npy');L=np.load('autsel.npy').astype(int)
q=np.c_[A[:,0]/10,A[:,1]/10,A[:,2]];a.q=q;a.L=np.arange(len(A))
if __name__=='__main__':
    o=np.lexsort((A[:,1]//2500,A[:,0]//2500)).tolist()
    with Pool(4) as p:r=p.map(a.sn,o,chunksize=60)
    np.save('autvs.npy',np.array([[n,*b] for n,b in r]));b=np.array([b[0] for _,b in r]);print(np.percentile(b,[1,2,5,10,20,50]))
