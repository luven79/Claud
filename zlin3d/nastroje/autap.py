import json,re
S='/tmp/claude-0/s/296628641854/scratchpad/';src=open(S+'autadup.py').read();exec(src[:src.index("for ax in")])
O=json.loads(json.loads(open(S+'autap.txt').read()[5:]));print('aut přes hranu',len(O));p=s=0;D=set()
for i,r,q in O:
    for x,z in q:
        n=[x,z]+C[i][2:]
        if not any(k!=i and k not in D and abs(C[k][0]-x)<60 and abs(C[k][1]-z)<60 and over(n,C[k]) for k in range(len(C))):C[i]=n;p+=1;break
    else:
        if r>.45:D.add(i);s+=1
print('posunuto',p,'odstraněno',s,'ponecháno',len(O)-p-s);a['a']=[v for k,c in enumerate(C) if k not in D for v in c];json.dump(a,open(Z,'w'),separators=(',',':'))
