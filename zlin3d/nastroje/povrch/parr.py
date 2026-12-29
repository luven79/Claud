"""parr.py – parcely → parr.npy (1 m; x od -7250, z od -6800): 1 zahrada/sad/TTP/orná/les, 2 zastavěná plocha a nádvoří, 3 ostatní zeleň, 4 ostatní zpevněné a komunikace, 5 jiné ostatní, 6 voda"""
import json,glob,numpy as np,cv2
O=np.zeros((10000,11250),'u1');n={}
for f in glob.glob('parc/*.json'):
    for o,d,v,g in json.load(open(f)):
        k=7 if d==2 else 1 if d in(3,4,5,6,7,10) else 2 if d==13 else 6 if d==11 else 3 if v in(19,20,21,27,30) else 4 if v in(14,15,16,17,18,23) else 5
        n[d,v]=n.get((d,v),0)+1
        if g:cv2.fillPoly(O,[np.round((np.array(r).reshape(-1,2)+[7250,6800]-.5)*16).astype(np.int32) for r in g],k,shift=4)
np.save('parr.npy',O);print(np.bincount(O[::3,::3].ravel())/O[::3,::3].size,sorted(n.items(),key=lambda q:-q[1])[:14])
