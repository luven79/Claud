exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
DB=json.load(open(Z+'zlin.json'))['b'];d=json.load(open(Z+'zlin_domy.json'));dp=json.load(open(Z+'zlin_doplnky.json'))
A=[('zlin',i,b[4][0]) for i,b in enumerate(DB)]+[('n',i,[v/10 for v in (o[0] if isinstance(o[0][0],(int,float)) else o[0][0])]) for i,o in enumerate(d['n'])]+[('dopl',i,[v/10 for v in (o[0] if isinstance(o[0][0],(int,float)) else o[0][0])]) for i,o in enumerate(dp['n'])]
o=[]
for k,i,r in A:
    a=np.array(r).reshape(-1,2);m=a.mean(0)
    if m[0]<-3500 or m[0]>3990 or m[1]<-6790 or m[1]>3190:continue
    P=Polygon(a).buffer(0)
    if P.is_empty or P.area<12:continue
    X0,Y0,X1,Y1=P.bounds;X,Y=np.meshgrid(np.arange(math.floor(X0)+.5,X1+1),np.arange(math.floor(Y0)+.5,Y1+1));q=contains_xy(P.buffer(-.4),X,Y)
    if q.sum()<4:continue
    h=dsm(X[q],Y[q])-gr(X[q],Y[q]);o.append((k,i,round(m[0]),round(m[1]),round(P.area),round(float(np.nanmedian(h)),1),round(float(np.nanpercentile(h,90)),1)))
bad=[e for e in o if e[5]<1.2 and e[6]<2.4]
print(len(o),len(bad));from collections import Counter;print(Counter(e[0] for e in bad))
print([e for e in o if abs(e[2]+1885)<25 and abs(e[3]+1520)<25])
json.dump(bad,open(S+'niz.json','w'))
