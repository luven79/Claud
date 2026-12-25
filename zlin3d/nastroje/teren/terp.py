import json,sys,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';a=np.array(json.loads(json.loads(open(S+sys.argv[1]).read()[5:]))).reshape(-1,4)
ns={};exec(open(S+'chst0.py').read(),ns);from scipy import ndimage as nd
GW=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,ns['G']])
x=a[:,1]/10;z=a[:,2]/10;g=nd.map_coordinates(GW,[(z+6800)/2-.5,(x+7250)/2-.5],order=1,mode='nearest');d=a[:,3]/100-g
print('bodů',len(a),'domů',len(set(a[:,0])),'posun',np.median(d).round(2),{t:round((abs(d)>t).mean()*100,1) for t in(.25,.5,1,1.5,2)})
import collections;m=collections.defaultdict(list)
for i,e,X,Z in zip(a[:,0],d,x,z):m[int(i)].append((e,X,Z))
R=[(max(v,key=lambda q:abs(q[0])),np.mean([abs(q[0]) for q in v]),i,len(v)) for i,v in m.items()]
print('domů s odchylkou >.5:',sum(abs(r[0][0])>.5 for r in R),'>1:',sum(abs(r[0][0])>1 for r in R),'>2:',sum(abs(r[0][0])>2 for r in R),'průměr domu >.5:',sum(r[1]>.5 for r in R))
for r in sorted(R,key=lambda r:-r[1])[:int(sys.argv[2])]:print(r[2],'prům',r[1].round(2),'max',r[0][0].round(2),'v',r[0][1].round(),r[0][2].round())
np.save(S+'ter_d.npy',np.c_[a,d*100])
