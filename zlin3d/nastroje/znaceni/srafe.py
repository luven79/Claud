"""srafe.py [zapis] – připíše očima potvrzené šrafy ze srafc/srafd do l (pouští se po srafz.py)"""
import json,sys,glob,numpy as np
F='/home/user/Claud/zlin3d/zlin_znaceni.json';q=json.load(open(F))
C={2,4,5,6,7,8,9,11,12,13,14,19,20,21,22,23,24,26,27,28,29,31,33,34,39,40,41,42,45,46,47,48,49,51,53,56,57,59,61,64,70,73,75,80,82,83,84,85,86,88,89,90,91,92,96,101};D={0,1,3,7,8,9,16,17,18,20,21,22,30,31,32,36,37,38,40,41,42}
E=[(l[1]/20+l[3]/40,l[2]/20+l[4]/40) for l in q['l'] if l[0]>=40 and len(l)==5]+[(q['r'][k]/20,q['r'][k+1]/20) for k in range(0,len(q['r']),5) if q['r'][k+3]>=40]
E+=[(p[0]/20+np.cumsum(p[2::2]).mean()/20,p[1]/20+np.cumsum(p[3::2]).mean()/20) for p in q['p'] if len(p)==8]
new=0
for f,ok in(('sh',C),('si',D)):
    for i,lam,R in sorted(sum([json.load(open(g)) for g in glob.glob(f'zeb/{f}?.json')],[])):
        if i not in ok or not R:continue
        R=np.array(R);m=(R[:,:2]+R[:,2:])/2;a=np.arctan2(R[:,3]-R[:,1],R[:,2]-R[:,0]);L=np.hypot(*(R[:,2:]-R[:,:2]).T);n=len(R);g=list(range(n))
        for u in range(n):
            for v in range(u):
                if np.hypot(*(m[u]-m[v]))<1.9*lam+.25*min(L[u],L[v]) and abs(np.sin(a[u]-a[v]))<.35:
                    x,y=g[u],g[v];g=[y if w==x else w for w in g]
        b=max(set(g),key=g.count);w=round(50*lam)
        for u in range(n):
            if (g[u]!=b and g.count(g[u])<4) or L[u]>9 or L[u]<.5:continue
            if any(abs(m[u][0]-e[0])<1 and np.hypot(m[u][0]-e[0],m[u][1]-e[1])<.5*lam for e in E):continue
            E.append(tuple(m[u]));x,z,X,Z=[round(float(t)*20) for t in R[u]];q['l'].append([w,x,z,X-x,Z-z]);new+=1
print('přidáno',new)
if 'zapis' in sys.argv:json.dump(q,open(F,'w'),separators=(',',':'))
