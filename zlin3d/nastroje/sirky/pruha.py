# samostatná podélně stojící auta, která přesahují přes kraj vozovky do trávy: posun do vozovky (jednou, ze zálohy)
import json,numpy as np
Z='/home/user/Claud/zlin3d/zlin_auta.json';D=json.load(open('zaloha61/auta_r62a.json'));a=D['a'];P=np.array(a,float).reshape(-1,4)[:,:2]/10;n=0
for i,dx,dz in json.load(open('pruhy_auta.json')):
    q=P[i]+(dx,dz);d=np.hypot(*(P-q).T);d[i]=99
    if d.min()<2.6:continue
    a[4*i]=round(q[0]*10);a[4*i+1]=round(q[1]*10);P[i]=q;n+=1
json.dump(D,open(Z,'w'),separators=(',',':'));print('posunuto',n)
