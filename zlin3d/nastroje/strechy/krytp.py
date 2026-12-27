import json,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];G=np.load(S+'t5/G0.npy')
J=json.loads(open(S+'kryt.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
R=[]
for i,st,ni,nr,s,x0,z0,nx,nz,O in J:
    O=np.array(O).reshape(nz,nx,2);X,Z=np.meshgrid(x0+(np.arange(nx)+.5)*s,z0+(np.arange(nz)+.5)*s);y=np.asarray(dsm(X.ravel(),Z.ravel()),float).reshape(X.shape)
    a,b=((Z+6800)/2).astype(int).clip(0,G.shape[0]-1),((X+7250)/2).astype(int).clip(0,G.shape[1]-1);h=y-G[a,b];M=O[:,:,1]/10.;ro=M>-90;inn=O[:,:,0]>0
    las=h>2.2;chy=(inn&las&~ro).sum()*s*s;nav=(ro&~las&~inn).sum()*s*s;d=(M-y)[ro&inn];
    R.append((i,st,round(ni*s*s),round(chy),round(nav),round(float(np.mean(np.abs(d))),1) if len(d) else 0,round(float(np.median(d)),1) if len(d) else 0,round(x0+nx*s/2),round(z0+nz*s/2)))
print(len(R));R.sort(key=lambda r:-(r[3]+r[4])/max(r[2],60));print('chybí/navíc');[print(*r) for r in R[:28]]
R.sort(key=lambda r:-r[5]);print('výška');[print(*r) for r in R[:28]]
