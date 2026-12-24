# znaceni.json -> zlin_znaceni.json (celá čísla, 5 cm)
import json,math
S='/tmp/claude-0/s/296628641854/scratchpad/';D=json.load(open(S+'znaceni.json'));q=lambda v:int(round(v*20))
def dl(P):
    o=[q(P[0]),q(P[1])];x,z=o
    for i in range(2,len(P),2):a,b=q(P[i]),q(P[i+1]);o+=[a-x,b-z];x,z=a,b
    return o
o=dict(d=open(S+'znac_dl.txt').read().split(),l=[[int(round(l[0]*100))]+dl(l[1:]) for l in D['l']],r=[v for r in D['r'] for v in(q(r[0]),q(r[1]),q(r[2]),int(round(r[3]*100)),int(round((r[4]%math.pi)*1000)))],p=[dl(p) for p in D['p']],z=[v for r in D['z'] for v in(q(r[0]),q(r[1]),int(round((r[2]%math.pi)*1000)),q(r[3]),q(r[4]))])
s=json.dumps(o,separators=(',',':'));open('/home/user/Claud/zlin3d/zlin_znaceni.json','w').write(s);import gzip;print(len(s),len(gzip.compress(s.encode())))
