import json,numpy as np
G=np.load('t5/Gz.npy',mmap_mode='r');G=np.asarray(G)
L=json.loads(json.loads(open('cerp/uz.txt').read()[5:]));print(len(L));R=[]
def lz(x,z):
    a=(z+6800)/2;b=(x+7250)/2;i=np.clip(np.floor(a).astype(int),0,G.shape[0]-2);j=np.clip(np.floor(b).astype(int),0,G.shape[1]-2);u=a-i;v=b-j;return G[i,j]*(1-u)*(1-v)+G[i,j+1]*(1-u)*v+G[i+1,j]*u*(1-v)+G[i+1,j+1]*u*v
S={}
for x0,z0,n,h in L:
    h=np.array(h).reshape(n,n)/100;s=10/(n-1);X,Z=np.meshgrid(x0+np.arange(n)*s,z0+np.arange(n)*s);d=h-lz(X,Z)
    # odchylka od laseru na okraji proti odchylce o krok uvnitř
    for nm,a,b in(('N',d[0],d[1]),('S',d[-1],d[-2]),('W',d[:,0],d[:,1]),('E',d[:,-1],d[:,-2])):
        e=a-b;k=np.argmax(abs(e))
        if abs(e[k])>.7 and abs(a[k])>.6 and abs(a[k])>2*abs(b[k]):
            x=x0+(k*s if nm in'NS' else(0 if nm=='W' else 10));z=z0+(k*s if nm in'WE' else(0 if nm=='N' else 10));R.append((round(float(abs(e[k])),2),x,z,n,nm,round(float(a[k]),2),round(float(b[k]),2)))
R.sort(reverse=True);print(len(R));[print(r) for r in R[:70]]
