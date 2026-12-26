import autkl as K,numpy as np,json
o=np.lexsort((K.v3[:,3]//250,K.v3[:,2]//250));q=K.v3[o,2:5];F=np.empty(0)
f=K.vse([tuple(r) for r in q]);G=np.empty_like(f);G[o]=f;np.save('autF.npy',G);print(G.shape)
