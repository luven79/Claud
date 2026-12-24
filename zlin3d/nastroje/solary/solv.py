# kontaktní arch kandidátů: python3 solv.py od do soubor
import json,sys,math,os,numpy as np,cv2,collections
S='/tmp/claude-0/s/296628641854/scratchpad/'
A=[e for w in range(4) for e in json.load(open(S+f'sola/b{w}.json'))];A.sort(key=lambda e:-e[6]*min(2,(e[3]*e[4])**.25))
def sc(e):
    i,x,z,w,h,an,lm,lr,hb,hr,tex,sd,ar=e;return (hb-hr)/12+(lr-lm)/40


PP=np.load(S+'sola/pp.npy');OR=[int(k) for k in np.argsort(-PP)]
if __name__=='__main__':
    print(len(A));a,b=int(sys.argv[1]),int(sys.argv[2]);T={};C=16;s=118;o=np.zeros((((b-a+C-1)//C)*s,C*s,3),np.uint8)
    for k,e in enumerate([A[j] for j in OR[a:b]]):
        x,z=e[1],e[2];R=8 if max(e[3:5])<11 else 14;p=np.zeros((int(R*16),int(R*16),3),np.uint8)
        for ta in {math.floor((x-R)/250),math.floor((x+R)/250)}:
            for tb in {math.floor((z-R)/250),math.floor((z+R)/250)}:
                f=S+f'hi/{ta}_{tb}.jpg'
                if (ta,tb) not in T:T[ta,tb]=cv2.imread(f) if os.path.exists(f) else None
                t=T[ta,tb]
                if t is None:continue
                X0,Y0=round((ta*250-x+R)*8),round((tb*250-z+R)*8);xs,ys=max(0,X0),max(0,Y0);xe,ye=min(p.shape[1],X0+2000),min(p.shape[0],Y0+2000)
                if xe>xs and ye>ys:p[ys:ye,xs:xe]=t[ys-Y0:ye-Y0,xs-X0:xe-X0]
        p=cv2.resize(p,(s-2,s-2));q=(s-2)/(2*R);bx=cv2.boxPoints((((s-2)/2,(s-2)/2),((e[3]+.5)*q,(e[4]+.5)*q),e[5]));cv2.polylines(p,[bx.astype(np.int32)],True,(0,255,255),1)
        cv2.putText(p,str(OR[a+k]),(2,11),0,.38,(0,255,0),1);r,c=divmod(k,C);o[r*s:r*s+s-2,c*s:c*s+s-2]=p
    cv2.imwrite(S+sys.argv[3],o)
