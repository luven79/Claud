import json,sys,cv2,numpy as np
sys.argv=['x','/dev/null'];exec(open('svet75.py').read().split("L=[tuple")[0])
c=json.load(open('mal_c.json'));a,b=int(__import__('os').environ['A']),int(__import__('os').environ['B']);R=[]
for q in c[a:b]:
    r=max(7,q[3]**.5*.9+3);im=vyrez(q[1],q[2],r,150)[:, :];im=im.copy();cv2.rectangle(im,(0,0),(149,13),(0,0,0),-1);cv2.putText(im,f"{q[0]} {q[4][:5]} {q[5]:.1f} {q[3]} {q[9]:.2f}",(2,10),0,.33,(255,255,0),1);R.append(im)
while len(R)%14:R.append(np.zeros((150,150,3),'u1'))
cv2.imwrite(f'malk_{a}.jpg',np.vstack([np.hstack(R[i:i+14]) for i in range(0,len(R),14)]))
