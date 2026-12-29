"""nnl.py VSTUP.npy PŘEDPONA pmin pmax – listy výřezů 10 × 10 m, 20 × 15 na list, směr auta je nahoru/dolů"""
import sys,numpy as np,cv2,osy73m as M
M.init();S=np.load(sys.argv[1]);S=S[(S[:,3]>float(sys.argv[3]))&(S[:,3]<=float(sys.argv[4]))];S=S[np.lexsort((S[:,0],np.floor(S[:,1]/250),))];np.save(sys.argv[2]+'.npy',S)
n=92;g=(np.arange(n)+.5)/n*10-5;U,V=np.meshgrid(g,g);O=[]
for k,s in enumerate(S):
    im=np.nan_to_num(np.asarray(M.smp((s[0]+U).ravel(),(s[1]+V).ravel()),float)).reshape(n,n,3)
    m=np.percentile(im[22:70,22:70].mean(2),60)+1;im=255*np.clip(im*max(1,min(3.2,125/m))/255,0,1)**.9;im=im[:,:,::-1].astype(np.uint8).copy()
    a=np.radians(s[2]);c=np.array([np.cos(a),np.sin(a)]);
    for e in(-1,1):p=(np.array([0,0])+c*e*3)*9.2+n/2;q=p+c*e*9;cv2.line(im,tuple(p.astype(int).tolist()),tuple(q.astype(int).tolist()),(255,0,255),1)
    cv2.putText(im,str(k),(1,9),0,.33,(0,0,0),2);cv2.putText(im,str(k),(1,9),0,.33,(0,255,255),1);O.append(cv2.copyMakeBorder(im,0,2,0,2,cv2.BORDER_CONSTANT))
for f in range(0,len(O),300):
    a=O[f:f+300];a+=[np.zeros_like(O[0])]*(300-len(a));cv2.imwrite(f'{sys.argv[2]}_{f//300}.jpg',np.vstack([np.hstack(a[r*20:r*20+20]) for r in range(15)]),[1,90])
print(len(S))
