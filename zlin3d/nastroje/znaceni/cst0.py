import json,numpy as np,cv2
Z='/home/user/Claud/zlin3d/';A=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4);G=json.load(open(Z+'zlin.json'))['g']
K=np.zeros((20000,22500),'u1')
for x,z in A[:,:2]/10:cv2.circle(K,(int((x+7250)*2),int((z+6800)*2)),18,1,-1)
import collections;print(collections.Counter(g[0] for g in G).most_common(30))
n=0
for g in G:
    if 'park' in g[0] and g[0]!='park':n+=1;cv2.fillPoly(K,[((np.array(g[1][0],float).reshape(-1,2)+[7250,6800])*32).round().astype('i4')],1,8,4)
S=json.load(open(Z+'zlin_sirky.json'));print(n,K.mean(),{k:len(v) for k,v in S.items()});np.save('cstK.npy',K)
w=json.loads(json.loads(open('wk2.txt').read().strip()[5:]))['r'];Q=np.zeros_like(K);C=np.zeros_like(K)
f=lambda l:((np.array(l,float).reshape(-1,2)+[7250,6800])*32).round().astype('i4')
for c,wd,l in w:
    if c in('path','footway','steps','track','cycleway','rail','pedestrian'):continue
    cv2.polylines(Q,[f(l)],False,1,48,8,4);cv2.polylines(C,[f(l)],False,1,8,8,4)
M=np.load('hrM.npy',mmap_mode='r');P=((np.array(M)==0)|(np.load('skR.npy')>0)).astype('u1');P=cv2.morphologyEx(P,cv2.MORPH_CLOSE,np.ones((9,9),'u1'));W=cv2.morphologyEx(P,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(15,15)));K=(K|(Q&W))&(1-C);print(K.mean());np.save('cstK.npy',K)
