# složí zlin_zahrady.json z částí za_*.json: python3 zahr.py "x0,z0,x1,z1;…" za_a.json …
import json,sys
S='/tmp/claude-0/s/296628641854/scratchpad/';K={'p':0,'h':1,'w':2,'g':3};o=[list(map(int,r.split(','))) for r in sys.argv[1].split(';')];p=[];k=[];b=[]
for f in sys.argv[2:]:
    j=json.load(open(S+f))
    for t,h,c in j['p']:
        q=[round(v*10) for v in c]
        if len(q)>=4:p.append([K[t[0]]+(10 if 's' in t else 0),round(h*10),*q])
    for r in j['k']:k+=[round(v*10) for v in r]
    b+=j['b']
ex=lambda f,d:json.load(open(S+f)) if __import__('os').path.exists(S+f) else d
m=ex('mostky.json',[]);m.append([-2370.8,71.8,.44,.9,4.]) if not any(abs(q[0]+2370.8)<4 and abs(q[1]-71.8)<4 for q in m) else 0
json.dump(dict(o=o,p=p,k=k,b=b,t=ex('toky.json',{}),tn=ex('toky_nove.json',[]),m=m,g=[[round(v*10) for v in r] for r in ex('ga_vse.json',[])]),open('/home/user/Claud/zlin3d/zlin_zahrady.json','w'),separators=(',',':'));print(len(p),len(k)//3,len(b))
