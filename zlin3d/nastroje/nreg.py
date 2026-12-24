exec(open('/tmp/claude-0/s/296628641854/scratchpad/les.py').read().split("o=[]\nfor k,i,r in A:")[0])
u=[];lb=[]
for k,i,r in A:
    a=np.array(r).reshape(-1,2);P=Polygon(a).buffer(0);X0,Y0,X1,Y1=P.bounds
    if k=='dopl' or X0<-3498 or Y0<-6798 or X1>3990 or Y1>3190 or P.area<10:continue
    if k=='zlin' and str(i) not in st:continue
    s=max([RU[j][0].intersection(P).area for j in TR.query(P)] or [0])/P.area
    if s>.3:continue
    X,Y=np.meshgrid(np.arange(math.floor(X0)+.5,X1+1),np.arange(math.floor(Y0)+.5,Y1+1));q=contains_xy(P,X,Y)
    if q.sum()<6:continue
    x,z=X[q],Y[q];w=O[((z+6800)/2).astype(int),((x+3500)/2).astype(int)];g=float(((2*w[:,1]-w[:,0]-w[:,2])>12).mean());h=dsm(x,z)-gr(x,z)
    e=(k,i,round(float(P.centroid.x)),round(float(P.centroid.y)),round(P.area),round(g,2),*[round(float(v),1) for v in np.percentile(h,[10,50,90])],st.get(str(i),['',0])[1] if k=='zlin' else round(d['n'][i][3]/10-float(np.median(gr(x,z))),1) if len(d['n'][i])>3 else 0)
    (u if k=='n' else lb).append(e)
print(len(u),len(lb));json.dump([u,lb],open(S+'nreg.json','w'));print(u[:140]);print('VYS',[e for e in lb if e[9]>4.5 and e[4]<60 and e[8]-e[6]>3])
json.dump([[max(e[4]*1.6,150),e[2],e[3],e[1]] for e in u],open(S+'okl.json','w'))
