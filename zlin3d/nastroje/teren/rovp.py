import json,sys,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';L=lambda f:{(r[0],r[1]):r for r in json.loads(json.loads(open(S+f).read()[5:])) if None not in r}
a,b=L('rov_54.txt'),L('rov_n.txt')
for t,n in(('p','hřiště'),('k','parkoviště')):
    k=[q for q in b if q[0]==t and q in a];x=np.array([a[q][5] for q in k]);y=np.array([b[q][5] for q in k]);print(n,len(k),'odchylka od roviny cm p50/p90/max: dřív',np.percentile(x,[50,90,100]),'teď',np.percentile(y,[50,90,100]),'horší o >8 cm',((y-x)>8).sum())
    for q in sorted(k,key=lambda q:-b[q][5])[:14]:print('  ',b[q],'dřív',a[q][4:6])
