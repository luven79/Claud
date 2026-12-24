import json,math,os,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';exec(open(S+'toky.py').read().split("out={}")[0])
T0=json.load(open(S+'toky.json')) if os.path.exists(S+'toky.json') else {}
_c={}
def tile(a,b):
    if (a,b) not in _c:
        f=S+f'hi/{a}_{b}.jpg';_c[a,b]=np.asarray(Image.open(f).convert('RGB').resize((2000,2000))).astype('f4') if os.path.exists(f) and os.path.getsize(f)>30000 else None
    return _c[a,b]
def smp(X,Y):
    o=np.full(X.shape+(3,),np.nan,'f4');A=np.floor(X/250).astype(int);B=np.floor(Y/250).astype(int)
    for a,b in set(zip(A.ravel(),B.ravel())):
        t=tile(a,b)
        if t is None:continue
        m=(A==a)&(B==b);o[m]=t[np.clip(((Y[m]-b*250)*8).astype(int),0,1999),np.clip(((X[m]-a*250)*8).astype(int),0,1999)]
    return o
U=json.load(open(Z+'zlin_ulice.json'));RD=[LineString(np.array(r[3]).reshape(-1,2)) for r in D['r']+U+W['r'] if len(r[3])>=4 and r[0]!='rail'];RW=[(r[1] or 3)/2 for r in D['r']+U+W['r'] if len(r[3])>=4 and r[0]!='rail'];TR=STRtree(RD)
res=[]
for i,w in enumerate(MD):
    runs=T0.get(str(i)) or [[int(bool(len(w)>3 and w[3])),w[2]]]
    if w[0]=='river':continue
    for tu,l in runs:
        if tu or len(l)<4:continue
        L=LineString(np.array(l,float).reshape(-1,2));n=int(L.length/.5)
        if n<8:continue
        g=[];P=[]
        for k in range(n):
            s=k*.5;a=L.interpolate(max(0,s-1.5));b=L.interpolate(min(L.length,s+1.5));d=math.hypot(b.x-a.x,b.y-a.y) or 1;u=((b.x-a.x)/d,(b.y-a.y)/d);p=L.interpolate(s);P.append((p.x,p.y,*u));o=np.arange(-2,2.01,.25)
            v=smp(p.x-u[1]*o,p.y+u[0]*o);g.append(0 if np.isnan(v).any() else float(((2*v[:,1]-v[:,0]-v[:,2]<9)&(v.sum(1)>250)).mean()))
        g=np.array(g);on=g>.85;s=0
        while s<n:
            if not on[s]:s+=1;continue
            e=s
            while e+1<n and (on[e+1] or e+2<n and on[e+2]):e+=1
            ln=(e-s+1)*.5;m=P[(s+e)//2]
            if 2<=ln<=9:
                p=Point(m[:2]);q=[j for j in TR.query(p.buffer(14)) if RD[j].distance(p)<RW[j]+7]
                if q and not any(RD[j].distance(p)<RW[j]+.3 for j in q):res.append([round(m[0],1),round(m[1],1),round(m[2],2),round(m[3],2),ln])
            s=e+1
print(len(res));[print(r) for r in res if -2700<r[0]<-1900];json.dump(res,open(S+'mostky.json','w'))
