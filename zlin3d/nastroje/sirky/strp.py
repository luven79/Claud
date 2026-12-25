import json,numpy as np,sys
from collections import Counter
from svrl import *
M=Mapa(sys.argv[1]);t=np.array(json.loads(json.loads(open('strp.txt').read()[5:])),float);print('stromů',len(t))
b=M.body(t[:,0],t[:,1]);c=Counter(b.tolist())
for k,n in c.most_common(40):print(k,n,M.L[k-1] if k else None)
np.save('strb.npy',b)
