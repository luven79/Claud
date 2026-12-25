import json,math,re,numpy as np
from shapely.geometry import Polygon
S='/tmp/claude-0/s/296628641854/scratchpad/';D={q[0]:q for q in json.loads(json.loads(open(S+'dum59.txt').read()[5:]))}
V='\n'.join(l for l in open('r58_vydano.html').read().split('\n') if len(l)<20000)
_r=set();[_r.update(int(x) for x in g if x) for g in re.findall(r"i===(\d+)\b|\[(\d+),(?=['\[])|(?<![\d.])(\d+):(?= ?[\d.'\"\[{])|D\.b\[(\d+)\]|\"[a-z]\",(\d+)\]",V)]
def cist(r):
    p=[(r[j],r[j+1]) for j in range(0,len(r),2)];n0=len(p);ch=True
    while ch and len(p)>3:
        ch=False
        for k in range(len(p)):
            a,b,c=p[k-1],p[k],p[(k+1)%len(p)];u=(a[0]-b[0],a[1]-b[1]);v=(c[0]-b[0],c[1]-b[1]);lu,lv=math.hypot(*u),math.hypot(*v)
            if lu<.02 or lv<.02:p.pop(k);ch=True;break
            if u[0]*v[0]+u[1]*v[1]>0 and abs(u[0]*v[1]-u[1]*v[0])/max(lu,lv)<.16 and min(lu,lv)>.3:p.pop(k);ch=True;break
    return p,n0-len(p)
if __name__=='__main__':
    n=0;bad=[];ex=[];ru=[]
    for i,d in D.items():
        r=d[1][0];p,k=cist(r);A=Polygon(np.array(r).reshape(-1,2));B=Polygon(p)
        if k:
            n+=1
            if abs(A.area-B.area)>1.5 or not B.is_valid:ex.append((i,k,round(A.area,1),round(B.area,1),B.is_valid))
            if i in _r:ru.append((i,k,d[2]))
        elif not A.is_valid:bad.append(i)
    print('s jehlou',n,'divné',len(ex),ex[:30],'\nneplatné bez jehly',len(bad),bad[:15],'\nruční',len(ru),ru)
