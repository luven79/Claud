import numpy as np,json,base64,sys
from scipy import ndimage as nd
L=lambda f:np.frombuffer(base64.b64decode(json.loads(open(f).read().strip()[5:])),'<i2').reshape(2500,2812)/50.
a,b=L('h_60.txt'),L(sys.argv[1] if len(sys.argv)>1 else 'h_n.txt');d=b-a;print('změna: medián',np.median(abs(d)),'p99',np.percentile(abs(d),99),'>0,5 m %.3f %%, >1 m %.3f %%'%((abs(d)>.5).mean()*100,(abs(d)>1).mean()*100))
m=nd.binary_dilation(abs(d)>1,iterations=2);l,n=nd.label(m);ix=np.arange(1,n+1);s=nd.sum(abs(d)>1,l,ix);c=nd.center_of_mass(m,l,ix);o=np.argsort(-s)
print('shluků',n);print([(int(-7248+c[i][1]*4),int(-6798+c[i][0]*4),int(s[i]*16),round(float(np.median(d[(l==i+1)&(abs(d)>1)])),1)) for i in o[:45] if s[i]>2])
np.save('hd.npy',d)
D=np.hstack([np.load('mal/dmr2w.npy')-224.4413,np.load('dmr2.npy')-224.4413]);jj=(np.arange(2500)*2+1).clip(0,4999);ii=(np.arange(2812)*2+1).clip(0,D.shape[1]-1);G=(D[jj][:,ii]+D[jj-1][:,ii]+D[jj][:,ii-1]+D[jj-1][:,ii-1])/4
ea,eb=abs(a-G),abs(b-G);np.save('hG.npy',G);k=abs(d)>.5
print('kde se změnilo >0,5 m: chyba proti laseru vydaná',ea[k].mean().round(2),'nová',eb[k].mean().round(2),'; horší o >0,5 m',((eb-ea)>.5).sum()*16,'m2, lepší',((ea-eb)>.5).sum()*16,'m2')
m=nd.binary_dilation((eb-ea)>.5,iterations=3);l,n=nd.label(m);ix=np.arange(1,n+1);w=(eb-ea)>.5;s=nd.sum(w,l,ix);c=nd.center_of_mass(m,l,ix);o=np.argsort(-s)
print('zhoršené shluky',n);print([(int(-7248+c[i][1]*4),int(-6798+c[i][0]*4),int(s[i]*16),*[round(float(np.median(q[(l==i+1)&w])),1) for q in(a,b,G)]) for i in o[:40]])
