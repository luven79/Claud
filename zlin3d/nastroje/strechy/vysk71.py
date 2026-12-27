# budovy s velkou plochou střechy mimo laser (|rozdíl| > 3 m), bez okrajů a stromů
import pickle,sys,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
B=pickle.load(open(S+sys.argv[1]+'.pkl','rb'));R=[]
for i,(st,a) in B.items():
    if i<0 or len(a)<40:continue
    x,z=a[:,0],a[:,1];x0,z0=x.min()-1,z.min()-1;M=np.zeros((z.max()-z0+2,x.max()-x0+2),bool);M[z-z0,x-x0]=1
    I=M.copy();I[1:-1,1:-1]=M[1:-1,1:-1]&M[:-2,1:-1]&M[2:,1:-1]&M[1:-1,:-2]&M[1:-1,2:]
    k=I[z-z0,x-x0]
    if k.sum()<20:continue
    y=np.stack([np.asarray(dsm(x[k]+.5+p,z[k]+.5+q),float) for p,q in((0,0),(.8,0),(-.8,0),(0,.8),(0,-.8))]);h=a[k,2]/10
    hi=h-y.max(0);lo=y.min(0)-h;nh=(hi>2.5).sum();nl=(lo>2.5).sum()
    if max(nh,nl)>35 or max(nh,nl)>.35*k.sum():
        w=hi>2.5 if nh>nl else lo>2.5;R.append((i,st,int(k.sum()),int(nh),int(nl),round(float(np.median((h-y[0])[w])),1),round(float(y[0][w].std()),1),int(x[k][w].mean()),int(z[k][w].mean())))
R.sort(key=lambda r:-max(r[3],r[4]));print(len(R));print('vyšší než laser');[print(*r) for r in [q for q in R if q[3]>q[4]][:45]];print('nižší');[print(*r) for r in [q for q in R if q[3]<=q[4]][:30]]
