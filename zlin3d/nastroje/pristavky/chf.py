exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
O=json.load(open(S+'chvse.json'));o2=[]
BB=STRtree(B);n=0
for o in O:
    P=pg([[v/10 for v in r] for r in o[0]])
    if P is None:continue
    c=np.array(P.minimum_rotated_rectangle.exterior.coords);w=min(np.hypot(*(c[1]-c[0])),np.hypot(*(c[2]-c[1])))
    t=any(B[i].distance(P)<1 for i in BB.query(P.buffer(1)))
    if o[8]<0 and (t and (w<4 and o[6]>5 or w<2.2) or w<1.8):n+=1;continue
    p=P.representative_point();o2.append(o+[round(p.x,1),round(p.y,1)])
print(len(O),len(o2),'proužky',n);json.dump(o2,open(S+'chf.json','w'))
P=[[o[9],o[10]] for o in o2];s=open(S+'py/chray.js').read();i=s.index('const P=')+8;j=s.index(',W=1000');s=s[:i]+json.dumps(P,separators=(',',':'))+s[j:]
s=s.replace('W=1000','W=1450').replace('v+3600','v+7300');open(S+'py/chray2.js','w').write(s)
