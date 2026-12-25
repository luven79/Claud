import json,sys
S='/tmp/claude-0/s/296628641854/scratchpad/';src=open(S+'autadup.py').read();exec(src[:src.index("for ax in")])
import numpy as np
from PIL import Image
ZD='/home/user/Claud/zlin3d/';TT=~np.isnan(np.load(S+'pasT.npy'));PP=np.zeros((5000,5625),'u1');PP[:,1875:]=np.array(Image.open(ZD+'zlin_povrch.png'));PP[:,:1875]=np.array(Image.open(ZD+'zlin_zapad_povrch.png'))
def OKP(x,z,X,Y):   # nové místo: dlažba/asfalt nebo stejný povrch jako dřív; ne nově do jízdního pruhu
    a=(int((z+6800)//2),int((x+7250)//2));b=(int((Y+6800)//2),int((X+7250)//2));return (PP[a]==1 or PP[a]==PP[b]) and (not TT[a] or TT[b])
O=json.loads(json.loads(open(S+sys.argv[1]).read()[5:]));print('šikmých',len(O));p=s=0;D=set();LIM=float(sys.argv[2])
for i,r,q in O:
    for x,z in q:
        n=[x,z]+C[i][2:]
        if not any(k!=i and k not in D and abs(C[k][0]-x)<60 and abs(C[k][1]-z)<60 and over(n,C[k]) for k in range(len(C))) and OKP(x/10,z/10,C[i][0]/10,C[i][1]/10):C[i]=n;p+=1;break
    else:
        if r>LIM:D.add(i);s+=1
print('posunuto',p,'odstraněno',s,'ponecháno',len(O)-p-s);a['a']=[v for k,c in enumerate(C) if k not in D for v in c]
if len(sys.argv)>3:json.dump(a,open(Z,'w'),separators=(',',':'));print('zapsáno')
