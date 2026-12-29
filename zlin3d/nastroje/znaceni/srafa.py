"""srafa.py k n – obkreslí všechny šrafované plochy (seznam zeb/sr.json + SEED), dlouhé sleduje po celé délce -> zeb/sf{k}.json"""
import json,sys,numpy as np,sraf as S
o=json.load(open('zeb/sr.json'));BAD={1,3,16,21,23,34,39,44,48,50}
P=[(i,*q,None) for i,q in enumerate(o) if i not in BAD]+[(100,-7168.5,2390,None),(101,-558,627,None),(102,-392,170.5,None),(103,-203.5,424,None),(104,-196,440,None),(105,236,483,None),(106,-1131,406,None),(107,-1141,414,None),(108,-5254,1956,None),(109,559,-646,None),(110,658.5,-671,None),(111,546,-636,None),(112,482,-596,None),(113,-865,-850,None),(114,-2356,1147,None),(115,962.5,-602,None),(116,-859,-900,None),(117,1614,-2491,None),(118,-6646,2224,None),(119,-572,635,None)]
k,n=map(int,sys.argv[1:]);R=[]
for i,x,z,a0 in P[k::n]:
    fr=[(x,z)];done=[];L=[];lam0=None
    while fr and len(done)<9:
        x,z=fr.pop()
        if any(np.hypot(x-a,z-b)<7 for a,b in done):continue
        done.append((x,z));s,sc,a,lam=S.sraf(x,z,14.,None if lam0 is None else np.degrees(a1),rs=2.5 if lam0 is None else 1.5)
        if lam0 is None:lam0,a1=lam,a
        elif abs(lam-lam0)>.12*lam0 or abs(np.sin(a-a1))>.2:continue
        if len(s)<3:continue
        new=[q for q in s if not any(np.hypot((q[0]+q[2]-t[0]-t[2])/2,(q[1]+q[3]-t[1]-t[3])/2)<.45*lam for t in L)];L+=new
        if len(new)>=3:
            for q in new:
                m=((q[0]+q[2])/2,(q[1]+q[3])/2)
                if max(abs(m[0]-x),abs(m[1]-z))>10.5 and all(np.hypot(m[0]-a,m[1]-b)>9 for a,b in done):fr.append(m)
    R.append([i,float(lam0),float(a1),[[round(float(v),2) for v in q] for q in L]])
json.dump(R,open(f'zeb/sf{k}.json','w'))
