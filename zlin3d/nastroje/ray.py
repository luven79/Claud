import json,numpy as np
l=[x for x in open('srv_out.txt',errors='ignore') if x.startswith('EVAL')][0];V=json.loads(l[5:]);V=json.loads(V) if isinstance(V,str) else V;T={}
def t(x,z):
    x-=.75;z+=.35;i,j=int((x+3500)//1250),int((z+6800)//1250)
    if (i,j) not in T:T[i,j]=np.load(f'dsm/{i}_{j}.npy',mmap_mode='r')
    return T[i,j][int(z+6800-j*1250),int(x+3500-i*1250)]/100
for i,y in V:
    if not y:print(i,'-');continue
    m=np.array([a[2] for a in y]);L=np.array([t(a[0],a[1]) for a in y]);print(i,'model',np.percentile(m,[10,50,90]).round(1),'laser',np.percentile(L,[10,50,90]).round(1),'  rozdíl',round(float(np.median(m-L)),1))
