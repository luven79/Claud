# maska73.sh – celý přepočet hranice trávy z ortofota (po celek.sh u + tri73.py u): hraall ×4 → hrC/hrF → maska72 → hrexp zapis
cd /tmp/claude-0/s/296628641854/scratchpad; for k in 0 1 2 3; do python3 hraall.py $k 4 & done; wait
python3 - <<'P'
import numpy as np,glob,re,cv2
C=np.zeros((5000,5625,3),'u1');F=np.full((5000,5625),np.nan,'f4')
for f in glob.glob('hr/*.npz'):
    i,j=map(int,re.findall(r'-?\d+',f.split('/')[1])[:2]);d=np.load(f);r,c=j*125+3400,i*125+3625
    a,b=max(0,-r),max(0,-c);e,h=min(125,5000-r),min(125,5625-c)
    if a>=e or b>=h:continue
    g=np.unpackbits(d['g']);n=int(round(len(g)**.5));g=g[:n*n].reshape(n,n).astype('f4');F[r+a:r+e,c+b:c+h]=1-cv2.resize(g,(125,125),interpolation=cv2.INTER_AREA)[a:e,b:h];C[r+a:r+e,c+b:c+h]=d['c'][a:e,b:h]
np.save('hrCn.npy',C);np.save('hrFn.npy',F)
a,b=np.load('hrC.npy'),np.load('hrF.npy');print('proti minulé masce: barva',np.abs(a.astype(int)-C).mean(),'NaN',np.isnan(b).sum(),np.isnan(F).sum(),'rozdíl',np.nanmean(np.abs(b-F)))
P
mv hrCn.npy hrC.npy; mv hrFn.npy hrF.npy; python3 maska72.py && python3 hrexp.py zapis; echo KON
