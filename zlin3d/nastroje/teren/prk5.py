import json,numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw
J=json.loads(json.loads(open('auts2.txt').read()[5:]));G0=np.load('t5/G0.npy').astype('f8');G0=nd.gaussian_filter(G0,1.);sm=lambda x,z:nd.map_coordinates(G0,[(z+6800)/2-.5,(x+7250)/2-.5],order=1,mode='nearest');OUT=[];B=[[],[],[],[]];lot=[0,0,0];T=np.load('pasT.npy')
rd=nd.distance_transform_edt(np.isnan(T))*2
for i,q,P in J['k']:
    P=np.array(P,float).reshape(-1,3)
    if len(P)<12:continue
    D={(int(u),int(v)):w/100 for u,v,w in P};x0,z0=P[:,0].min()-4,P[:,1].min()-4
    im=np.zeros((int(P[:,1].max()-z0)//2+4,int(P[:,0].max()-x0)//2+4),bool);im[((P[:,1]-z0)//2).astype(int),((P[:,0]-x0)//2).astype(int)]=1;e=nd.distance_transform_edt(im)*2
    c=[]
    for (u,v),w in D.items():
        for a,b in((4,0),(0,4)):
            if (u+a,v+b) in D and (u-a,v-b) in D:c.append((abs(D[(u+a,v+b)]+D[(u-a,v-b)]-2*w)/2,e[int((v-z0)//2),int((u-x0)//2)]))
    if not c:continue
    c=np.array(c)
    LD=dict(zip([(int(u),int(v)) for u,v in P[:,:2]],sm(P[:,0],P[:,1])));lc=[];mc=[]
    for (u,v),w in D.items():
        if e[int((v-z0)//2),int((u-x0)//2)]<=6:continue
        for a,b in((4,0),(0,4)):
            if (u+a,v+b) in D and (u-a,v-b) in D:lc.append(abs(LD[(u+a,v+b)]+LD[(u-a,v-b)]-2*LD[(u,v)])/2);mc.append((abs(D[(u+a,v+b)]+D[(u-a,v-b)]-2*w)/2,u,v))
    if len(lc)>3:
        w_=max(mc);OUT.append((round(100*np.percentile([t[0] for t in mc],95)),round(100*np.percentile(lc,95)),i,w_[1],w_[2],len(P)*4))
    for h,(l,m) in zip(B,((0,4.1),(4.1,6.1),(6.1,10),(10,99))):h+=list(c[(c[:,1]>l)&(c[:,1]<=m),0])
    n=c[c[:,1]>6]
    lot[0]+=1;lot[1]+=np.percentile(c[:,0],95)>.08;lot[2]+=len(n)>3 and np.percentile(n[:,0],95)>.08
print('vzdálenost od okraje 0-4,4-6,6-10,>10: podíl >8 cm %',[round(100*np.mean(np.array(b)>.08),1) for b in B],[len(b) for b in B]);print('parkovišť, špatných, špatných i uvnitř (>6 m od okraje)',lot)

O=[o for o in OUT if o[0]>8 and o[0]>o[1]+4];print('uvnitř zvlněnější než laser:',len(O));[print(*o) for o in sorted(O,key=lambda o:-(o[0]-o[1])*o[5]**.5)[:30]]
