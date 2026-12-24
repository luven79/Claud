import re
exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
O=np.load(S+'o2m.npy').astype('i4');DB=json.load(open(Z+'zlin.json'))['b'];st=json.load(open(S+'stl.json'));src=open(S+'r46.html').read()
hid=set(map(int,re.findall(r'D\.b\[(\d+)\]\[1\]=99',src)))
for m in re.findall(r'for\(const i of \[([\d,]+)\]\)if\(D\.b\[i\]',src):hid|=set(map(int,m.split(',')))
d=json.load(open(Z+'zlin_domy.json'));dp=json.load(open(Z+'zlin_doplnky.json'));F=lambda o:[v/10 for v in (o[0] if isinstance(o[0][0],(int,float)) else o[0][0])]
A=[('zlin',i,b[4][0]) for i,b in enumerate(DB) if i not in hid and b[1]<3]+[('n',i,F(o)) for i,o in enumerate(d['n'])]+[('dopl',i,F(o)) for i,o in enumerate(dp['n'])]
o=[]
for k,i,r in A:
    a=np.array(r).reshape(-1,2);P=Polygon(a).buffer(0);X0,Y0,X1,Y1=P.bounds
    if P.area<10 or X0<-3498 or Y0<-6798 or X1>3990 or Y1>3190:continue
    X,Y=np.meshgrid(np.arange(math.floor(X0)+.5,X1+1),np.arange(math.floor(Y0)+.5,Y1+1));q=contains_xy(P,X,Y)
    if q.sum()<6:continue
    w=O[((Y[q]+6800)/2).astype(int),((X[q]+3500)/2).astype(int)];g=2*w[:,1]-w[:,0]-w[:,2];z=dsm(X[q],Y[q]);gf=float((g>12).mean())
    if gf<.6:continue
    s=max([RU[j][0].intersection(P).area for j in TR.query(P)] or [0])/P.area
    o.append((k,i,round(float(P.centroid.x)),round(float(P.centroid.y)),round(P.area),round(gf,2),round(float(s),2),round(float(np.std(z)),2)))
nr=[e for e in o if e[6]<.4];print(len(o),'mimo registr',len(nr));nr.sort(key=lambda e:-e[4])
json.dump([[max(e[4]*1.6,150),e[2],e[3],e[1]] for e in nr],open(S+'okl.json','w'));json.dump(nr,open(S+'les.json','w'));print([(n,*e) for n,e in enumerate(nr)][:110])
print('----')
dr=[(n,e) for n,e in enumerate(nr) if e[0]!='zlin' or str(e[1]) in st]
print(len(dr),[(n,e[0],e[1],e[2],e[3],e[4],e[7],st.get(str(e[1])) if e[0]=='zlin' else '') for n,e in dr])
for k,i,r in A:
    a=np.array(r).reshape(-1,2);P=Polygon(a).buffer(0)
    if P.distance(Point(-945,-2068))<8 or P.distance(Point(-905,-2070))<8:
        ov=[(RU[j][1],{q:v for q,v in RU[j][2].items() if v} if isinstance(RU[j][2],dict) else RU[j][2],round(RU[j][0].intersection(P).area/P.area,2)) for j in TR.query(P) if RU[j][0].intersection(P).area>.3*P.area]
        X0,Y0,X1,Y1=P.bounds;X,Y=np.meshgrid(np.arange(math.floor(X0)+.5,X1+1),np.arange(math.floor(Y0)+.5,Y1+1));q=contains_xy(P,X,Y);h=dsm(X[q],Y[q])-gr(X[q],Y[q])
        print(k,i,round(P.area),st.get(str(i)),np.round(np.percentile(h,[10,50,90]),1),str(ov)[:700])
