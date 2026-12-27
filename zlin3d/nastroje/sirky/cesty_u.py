# python3 cesty_u.py "x z r …" : cesty z modelu kolem bodu (id, třída, šířka, body v okolí)
import json,sys,numpy as np
J=json.loads(json.loads(open('cst.txt').read()[5:]));a=list(map(float,sys.argv[1].split()))
for i in range(0,len(a),3):
    x,z,r=a[i:i+3];print('##',x,z)
    for p in J:
        l=np.array(p[4],float).reshape(-1,2);s=[]
        for k in range(len(l)-1):
            d=l[k+1]-l[k];t=np.clip(((x-l[k][0])*d[0]+(z-l[k][1])*d[1])/(d@d+1e-9),0,1);s.append(np.hypot(*(l[k]+d*t-(x,z))))
        if s and min(s)<r:
            q=[k for k in range(len(s)) if s[k]<r+6];print(p[0],p[1],p[2],p[3] or '','zv' if p[5] else '','n%d'%len(l),f'[{q[0]}-{q[-1]+1}]',l[q[0]:q[-1]+2].round(1).tolist()[:9])
