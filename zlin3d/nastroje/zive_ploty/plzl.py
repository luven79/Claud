import sys,json,numpy as np,cv2
sys.argv=['x','/dev/null'];exec(open('svet75.py').read().split('L=[tuple')[0])
Z=json.load(open('zp.json'));Z.sort(key=lambda l:(round(l[2]/2500),l[1]));json.dump(Z,open('zpr.json','w'));o=[]
for k,l in enumerate(Z):
    P=np.array(l[1:]).reshape(-1,2)/10;c=(P.min(0)+P.max(0))/2;R=max(11,np.abs(P-c).max()+3);im=vyrez(c[0],c[1],R,186);q=np.round((P-c+R)*186/2/R*8).astype(np.int32)
    cv2.polylines(im,[q],False,(255,60,255),1,cv2.LINE_AA,shift=3);cv2.putText(im,str(k),(3,14),0,.45,(0,0,0),3);cv2.putText(im,str(k),(3,14),0,.45,(255,255,255),1);o.append(cv2.copyMakeBorder(im,0,4,0,4,cv2.BORDER_CONSTANT))
for s in range(0,len(o),80):
    a=o[s:s+80];a+=[np.zeros_like(o[0])]*(80-len(a));cv2.imwrite(f'pl_{s//80}.jpg',np.vstack([np.hstack(a[r*10:r*10+10]) for r in range(8)]))
print(len(o))
