# přechod přes Březnickou ve stínu (−546, 580), stop čára a dělicí čára za ním
import json,numpy as np
F='/home/user/Claud/zlin3d/zlin_znaceni.json';N=json.load(open(F));a=-1.456
for i in range(15):x=-553.4+i;z=579.3+i*.125;N['r']+=[round(x*20),round(z*20),round(4.2*20),50,round(a*1000)]
N['z']+=[round(-546.4*20),round(580.2*20),round(a*1000),round(15*20),round(4.2*20)]
def c(w,*P):q=np.round(np.array(P,float).reshape(-1,2)*20).astype(int);N['l'].append([w,int(q[0,0]),int(q[0,1]),*np.diff(q,axis=0).ravel().tolist()])
c(50,-546.5,587.4,-539.9,588.2);c(25,-546.5,587.4,-547.4,593,-548.3,600)
json.dump(N,open(F,'w'),separators=(',',':'))
