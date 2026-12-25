# buňky 2 m pro parkoviště, kde se model odchyluje od hladké plochy
import json,numpy as np
from scipy import ndimage as nd
J=json.loads(json.loads(open('auts2.txt').read()[5:]));q=np.load('t5/plocha.npz');G=q['G'].astype('f8');M=q['M'];s=lambda x,z:nd.map_coordinates(G,[(z+6800)/2-.5,(x+7250)/2-.5],order=1,mode='nearest');B={};R={'r':[],'m':[]}
RIV=np.load('t5/riv.npy')
for i,_,P in J['k']:
    P=np.array(P,float).reshape(-1,3)
    l=M[np.clip(((P[:,1]+6800)/2).astype(int),0,4999),np.clip(((P[:,0]+7250)/2).astype(int),0,5624)];e=abs(P[:,2]/100-s(P[:,0],P[:,1]))
    for (x,z,_),d in zip(P[l],e[l]):
        if d>.07:k=(int((x+7260)//10),int((z+6800)//10));B.setdefault(k,[]).append(d)
b=[k for k,v in B.items() if len(v)>=2 and not RIV[k[1],k[0]]];print('buněk s odchylkou',len(B),'k doplnění',len(b),'v říčním pásu',sum(bool(RIV[k[1],k[0]]) for k in B))
np.save('sikme_park.npy',np.array([(k[0]*10-7255,k[1]*10-6795) for k in b],float))
