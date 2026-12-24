exec(open('/tmp/claude-0/s/296628641854/scratchpad/les.py').read().split("o=[]\nfor k,i,r in A:")[0])
src2=json.load(open(S+'dopl_pred.json'));print('drive',len(src2['n']),'ted',len(dp['n']))
u=[]
for k,i,r in A:
    if k!='dopl':continue
    a=np.array(r).reshape(-1,2);P=Polygon(a).buffer(0)
    if P.area<45 or P.bounds[0]<-3498 or P.bounds[2]>3990 or P.bounds[1]<-6798 or P.bounds[3]>3190:continue
    s=max([RU[j][0].intersection(P).area for j in TR.query(P)] or [0])/P.area
    if s<.3:u.append((i,round(float(P.centroid.x)),round(float(P.centroid.y)),round(P.area)))
print(len(u),sum(e[0]<len(src2['n']) for e in u));json.dump(u,open(S+'dreg.json','w'))
json.dump([[max(e[3]*1.4,150),e[1],e[2],e[0]] for e in u],open(S+'okl.json','w'))
