import sys;sys.path.insert(0,'.')
from st3 import *
S=json.load(open('stl.json'));B=json.load(open('strev.json'))
h=open('r44.html').read();import re
rk=re.search(r'const RKOV=\{(.{0,6000})',h);print('RKOV',rk and rk.group(1)[:200])
for name,f in (('VYSOKÉ',lambda b:b[0]>2.2 and b[4]>35),('NÍZKÉ',lambda b:b[0]<-2.4 and b[4]>60)):
    L=[]
    for b in B:
        if not f(b):continue
        m=meas(b[1]);
        if m[1]-m[4]<1.8:continue           # v laseru ještě nestojí
        if name=='NÍZKÉ' and m[3]-m[0]>3.0:continue   # stromy, více úrovní
        L.append((b[1],S.get(str(b[1]),['?'])[0],b[2],b[3],b[4],b[0],Rm[b[1]][:2],m))
    print(name,len(L));L.sort(key=lambda t:-abs(t[5]))
    for t in L[:70 if name=='VYSOKÉ' else 60]:print(*t)
    json.dump(L,open('st5_%s.json'%name[:3],'w'),default=float)
