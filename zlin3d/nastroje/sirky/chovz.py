import numpy as np
from scipy import ndimage as nd
A=[2,3,5,6,7,8,10,12,15,16,22,24,26,27,29,31,33,35,38,45,56,57,58,59,60,63,64,65,66,69, 72,74,75,79,80,82,83,86,89,92,93,95,100,101,104,106,108,114,115,121,122,123,127,131,132,133,139,
143,144,145,148,149,153,157,160,163,167,171,172,173,176,182,184,186,190,191,193,196,199,201,203,209, 210,211,212,217,218,219,221,224,238,239,248,255,261,263,265,267,272,278,279,282,284,292,294,295,300,303,309,311,313,315,325,326,332,337,340,345,352,356,367,368,382,383,385,387]
B=[int(v) for v in open('chovB.txt').read().split()] if __import__('os').path.exists('chovB.txt') else []
Z=np.load('chov2.npz');Q,sk=Z['Q'],Z['sk'];key=(Q[:,0]*4+(Q[:,2]>0)).astype(int);R=np.load('chovk.npy');R2=np.load('chovk2.npy') if B else [];n=len(Q)
ok=np.zeros(n,bool);seen=np.zeros(n,bool)
for r in R:seen[int(r[0]):int(r[1])+1]=1
for r in (R2 if len(R2) else []):seen[int(r[0]):int(r[1])+1]=1
fr=np.zeros(n);b=np.flatnonzero(np.r_[True,(np.diff(key)!=0)|(np.diff(Q[:,1])>4.1),True])
seg=np.zeros(n,int)
for k,(s,e) in enumerate(zip(b,b[1:])):fr[s:e]=nd.uniform_filter1d((sk[s:e]>.8).astype(float),13,mode='nearest');seg[s:e]=k
for r in [R[a] for a in A]+[R2[a] for a in B]:
    a,c=int(r[0]),int(r[1])
    while a>0 and seg[a-1]==seg[int(r[0])] and fr[a-1]>.38:a-=1
    while c+1<n and seg[c+1]==seg[int(r[0])] and fr[c+1]>.38:c+=1
    ok[a:c+1]=1
# mezery do 50 m mezi doloženými úseky téže strany
i=np.flatnonzero(ok)
for a,c in zip(i,i[1:]):
    if key[a]==key[c] and Q[c,1]-Q[a,1]<=50:ok[a:c+1]=1
print('ponecháno km',ok.sum()*2/1000);np.savez('chovo.npz',ok=ok,seen=seen,Q=Q)
R=[]
q0=np.load('chov.npz')['Q'];K={tuple(v[:3]):i for i,v in enumerate(q0)}
for s,e in zip(b,b[1:]):
    if e-s<10:continue
    m=(nd.uniform_filter1d((sk[s:e]>1.3).astype(float),9,mode='nearest')>.5)&~ok[s:e]&~seen[s:e];l,nn=nd.label(m)
    for r in range(1,nn+1):
        q=np.flatnonzero(l==r)
        if len(q)*2>=20:
            ii=s+q;g=ii[sk[ii]>1.3]
            if np.std(Z['inf'][g])<=.6:R.append((ii[0],ii[-1],len(q)*2,np.median(sk[ii]),0,0))
R.sort(key=lambda r:-r[2]*r[3]);print('další kandidáti',len(R),sum(r[2] for r in R))
if not B:
    np.save('chovk2.npy',np.array(R));I=[K[tuple(Q[int((r[0]+r[1])//2)][:3])] for r in R]
    for n in range(0,min(len(I),420),70):open(f'chovj{n//70}.txt','w').write(' '.join(map(str,I[n:n+70])))
