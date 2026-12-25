import json,sys,numpy as np
a=np.array(json.loads(json.loads(open(sys.argv[1]).read()[5:]))).reshape(-1,5);v=abs(a[:,4])
for c,n in enumerate(('ulice','příjezdy','chodníky')):q=v[a[:,1]==c];print(n,'průhyb na 16 m: p50/p90/p99 mm',np.percentile(q,[50,90,99]).round(),'>10 cm %.1f %%'%((q>100).mean()*100))
for k in np.argsort(-v)[:int(sys.argv[2])]:print(a[k])
