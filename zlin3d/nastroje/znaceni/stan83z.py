"""stan83z.py [zapis] – výška povrchu pod každou čárou (cary83.txt) -> klíč s v zlin_znaceni.json: x,z,dx,dz (1/20 m), pološířka 1/200 m, 3× výška nad terénem (1/200 m)"""
import json,sys,numpy as np,collections
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/';t=open(S+'cary83.txt').read().strip();D=json.loads(json.loads(t[5:]));N=json.load(open(S+'stan83n.json'))
A=np.array(json.load(open(Z+'zlin_auta.json'))['l'],float).reshape(-1,3);H={}
for k,y in D['R']:H.setdefault(k,[]).append(y)
LN=[q[:4]+[q[4]/2] for q in N]
for x,z,a in A:c,s=np.cos(np.radians(a))*2.5,np.sin(np.radians(a))*2.5;LN.append([x/10-c,z/10-s,x/10+c,z/10+s,12/2])
out=[];h_=collections.Counter();skr=0;mim=0
for n,q in enumerate(LN):
    y=[]
    for k in range(3):
        v=[a for a in H.get(n*10+k,[]) if a>-5];y.append(max(v) if v else None)
    y=[a if a is not None else 0 for a in y]
    if n>=D['n']:
        if max(y)>.275 and max(y)<.6:skr+=1
    h_.update(round(a,2) for a in y)
    if max(y)>.6:mim+=1;y=[min(a,.45) for a in y]
    y=[(a if a>.15 else 0)+(.09 if a>.15 else .12) for a in y]
    out+=[round(q[0]*20),round(q[1]*20),round((q[2]-q[0])*20),round((q[3]-q[1])*20),max(6,round(q[4]))]+[round(a*200) for a in y]
print(D['n'],'nových',len(A),'starých; staré pod povrchem',skr,'nad .6',mim,h_.most_common(25))
if 'zapis' in sys.argv:
    p=Z+'zlin_znaceni.json';J=json.load(open(p));J['s']=out;json.dump(J,open(p,'w'),separators=(',',':'),ensure_ascii=False);print(len(out)//8)
