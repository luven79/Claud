import json,numpy as np
t=open('ploch.txt').read();o,inf=json.loads(json.loads(t[5:]));A=np.array(o,dtype=np.int32);np.save('ploch.npy',A);json.dump(inf,open('ploch_inf.json','w'))
for i in sorted(inf,key=lambda q:-q[2])[:14]:print(i)
