import json,numpy as np,cv2,sys
sys.argv=['x','/dev/null'];import re
src=open('svet75.py').read().split('L=[tuple')[0];exec(src)
O=json.load(open('lno.json'));N=json.load(open('lnl.json'))
S=296
for s in range(0,len(O),42):
    g=np.zeros((6*S,7*S,3),'u1')
    for q in range(42):
        k=s+q
        if k>=len(O):break
        x,z,r=O[k];r=max(13,r*.95);im=vyrez(x,z,r,S)
        a=N[k][1];p=np.array([[l[0],l[1]] for l in a]+[[l[2],l[3]] for l in a]);h=cv2.convexHull(((p-[x-r,z-r])/(2*r)*S).astype(np.int32));cv2.polylines(im,[h],True,(255,0,255),1)
        cv2.rectangle(im,(0,0),(34,14),(0,0,0),-1);cv2.putText(im,str(k),(2,11),0,.42,(255,255,255),1);im[-1]=im[:,-1]=0;g[(q//7)*S:(q//7+1)*S,(q%7)*S:(q%7+1)*S]=im
    cv2.imwrite(f'lns{s//42}.jpg',g,[1,88])
