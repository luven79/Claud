# posun.json -> vysk.json: oprava výšky domu, když je vykreslená střecha proti laseru jen posunutá
import json,math,collections
S='/tmp/claude-0/s/296628641854/scratchpad/';src=open(S+'slozw.py').read();M={m[0]:m for m in json.load(open(S+'strd.json'))}
ns={};exec(src.split('def fit(P)')[0],ns);RUC=ns['RUC'];V=[];c=collections.Counter()
for i,st,n,m,s,r,t,par,x,z,h in json.load(open(S+'posun.json')):
    if par or i not in M or i>=40000 or st not in('brick','panelak','house','plain','shed','panel','obec') or RUC(i):continue
    if not((.2 if st=='brick' else .45)<abs(m)<2.6) or (s>.4 if m<0 else s>.8) or h<2.2:continue
    p=M[i][4];V.append([round(p[0]*100),round(p[1]*100),(math.floor(p[2]*100+.5)+math.floor(p[3]*100+.5))*100+len(p),round(-m*100)]);c[st,m<0]+=1
import os
O=json.load(open(S+'strpo3.json'));hv={tuple(q[:3]) for q in V}
json.dump(V,open(S+'vysk.json','w'));print(len(V),c)
