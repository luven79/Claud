# doložené chodníky u obrubníku -> zlin_sirky.json klíč o: {ulice:[strana,od,do,…]} v metrech podél ulice
import json,numpy as np
Z='/home/user/Claud/zlin3d/';P={a[0]:a for a in json.loads(json.loads(open('cst.txt').read()[5:]))};z=np.load('chovo.npz');Q,ok=z['Q'],z['ok']
K={}
for k,f in(('d','zlin.json'),('u','zlin_ulice.json'),('w','zlin_zapad.json')):
    J=json.load(open(Z+f));J=J if isinstance(J,list) else J['r']
    for i,r in enumerate(J):
        l=r[3];K.setdefault((round(l[0],1),round(l[1],1),round(l[-2],1),round(l[-1],1)),[]).append(k+str(i))
O={};mis=0;q=Q[ok]
for i in np.unique(q[:,0]).astype(int):
    l=P[i][4];k=K.get((round(l[0],1),round(l[1],1),round(l[-2],1),round(l[-1],1)))
    if not k:mis+=1;print('nenalezeno',i,P[i][1:4],l[:4]);continue
    o=[]
    for sd in(1,-1):
        s=np.sort(q[(q[:,0]==i)&(q[:,2]==sd)][:,1])
        if not len(s):continue
        b=np.split(s,np.flatnonzero(np.diff(s)>4.5)+1)
        for g in b:o+=[sd,int(max(0,g[0]-1)),int(g[-1]+2)]
    O[k[0]]=o
J=json.load(open(Z+'zlin_sirky.json'));J['o']=O;json.dump(J,open(Z+'zlin_sirky.json','w'),separators=(',',':'));print('ulic',len(O),'nenalezeno',mis,'km',sum(v[a+2]-v[a+1] for v in O.values() for a in range(0,len(v),3))/1000)
