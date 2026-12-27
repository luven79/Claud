# změna výšky střech proti staré verzi, všechny budovy, chyba oříznutá na 4 m
import pickle,sys,numpy as np,collections
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
A=pickle.load(open(S+sys.argv[1]+'.pkl','rb'));B=pickle.load(open(S+sys.argv[2]+'.pkl','rb'));R=[]
for i,(st,a) in A.items():
    if i<0 or i not in B:continue
    b=B[i][1]
    if len(a)==len(b) and (a==b).all():continue
    e=lambda p:float(np.minimum(np.abs(p[:,2]/10-np.asarray(dsm(p[:,0]+.5,p[:,1]+.5),float)),4).mean())
    # společné body + rozdíl
    R.append((i,B[i][0] or st,len(a),len(b),round(e(a),2),round(e(b),2),int(b[:,0].mean()),int(b[:,1].mean())))
print('změněných',len(R),'zmizelo',[i for i in A if i not in B][:20],'nové',[i for i in B if i not in A][:20]);q=np.array([(r[4],r[5]) for r in R]);print('chyba dřív/teď',q.mean(0).round(3),'lepších',(q[:,1]<q[:,0]-.1).sum(),'horších',(q[:,1]>q[:,0]+.1).sum())
R.sort(key=lambda r:r[4]-r[5]);[print(*r) for r in R[:24]]
print('BEZ BODŮ/málo',[r for r in R if r[3]<.75*r[2]][:20])
