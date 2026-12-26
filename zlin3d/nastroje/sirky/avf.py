"""Vyřadí plochy av, které nejsou asfalt (tráva, stromy, hlína), leží na mostě nebo visí přes zeď. zapis = přepíše klíč av"""
import json,numpy as np,cv2,sys
from asfo import dl
Zf='/home/user/Claud/zlin3d/zlin_sirky.json';J=json.load(open(Zf));AV=J['av'];C=json.loads(json.loads(open('cst2.txt').read()[5:]))
bad={b[0]:b for b in json.load(open('avbad.json'))}
RB=[(np.array(c[4],float).reshape(-1,2),(c[2] or 5)) for c in C if c[6] and c[1] in('primary','secondary','tertiary','residential','unclassified','service','motorway','trunk')]
D=json.load(open('/home/user/Claud/zlin3d/zlin_mosty.json'))
S=[];O={}
for q,(cl,r) in enumerate(AV):
    r=np.array(r,float).reshape(-1,2);a=np.floor(r.min(0)-1);w,h=(np.ceil(r.max(0)+1-a)*4).astype(int);X,Z=np.meshgrid(a[0]+(np.arange(w)+.5)/4,a[1]+(np.arange(h)+.5)/4);o=np.zeros((h,w,3),'u1');A=np.floor(X/250).astype(int);B=np.floor(Z/250).astype(int)
    for u,v in {(u,v) for u,v in zip(A.ravel(),B.ravel())}:
        m=(A==u)&(B==v);im=dl(u,v)
        if im is not None:o[m]=im[np.clip(((Z-v*250)*4).astype(int),0,999)[m],np.clip(((X-u*250)*4).astype(int),0,999)[m]]
    M=np.zeros((h,w),'u1');cv2.fillPoly(M,[np.round((r-a)*64).astype('i4')],1,shift=4);M=M>0;L=cv2.cvtColor(o,cv2.COLOR_BGR2LAB).astype('f4');l,aa,bb=[L[...,k][M] for k in range(3)]
    G=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype('f4');s=np.sqrt(np.maximum(cv2.blur(G*G,(5,5))-cv2.blur(G,(5,5))**2,0))[M]
    zel=((aa<126)&(bb>128)).mean();hli=((bb>141)|(aa>133)).mean();mo=0
    c=r.mean(0)
    for p,wd in RB:
        if abs(p-c).max(1).min()>150:continue
        for e,f in zip(p[:-1],p[1:]):
            t=np.clip(((r-e)@(f-e))/max(((f-e)**2).sum(),1e-9),0,1);d=np.hypot(*(e+(f-e)*t[:,None]-r).T);mo=max(mo,(d<wd/2+4).mean())
    S.append((zel,hli,np.median(s),np.median(l),np.percentile(l,90)-np.percentile(l,10),mo))
S=np.array(S)
kz=[94,119,291,292,255,315,113,9,13,65,240,40,183,184,185];ok=[120,155,52,369,202,245,79,46,34,205,281,148,391,30,266,274,141,399,423,54,134,109,328,426,417,247,297,312,313,271]
if len(AV)>428:
    print('špatné');[print(q,S[q].round(2)) for q in kz];print('dobré');[print(q,S[q].round(2)) for q in ok]
np.save('avS.npy',S)
from chst0 import dsm
from scipy import ndimage as nd
Gz=np.load('t5/Gz.npy');V=[]
for cl,r in AV:
    r=np.array(r,float).reshape(-1,2);a=r.min(0);x,z=np.meshgrid(np.arange(a[0],r[:,0].max(),1),np.arange(a[1],r[:,1].max(),1));M=np.zeros((x.shape[0]+2,x.shape[1]+2),'u1');cv2.fillPoly(M,[np.round((r-a)*16).astype('i4')],1,shift=4);m=M[:x.shape[0],:x.shape[1]]>0
    if not m.any():V.append(0);continue
    x,z=x[m],z[m];d=np.asarray(dsm(x,z),float)-nd.map_coordinates(Gz,[(z+6800)/2-.5,(x+7250)/2-.5],order=1,mode='nearest');V.append(np.median(d))
V=np.array(V);off=np.median(V);print('posun',off);V-=off
print('kryté/most',[(q,round(float(V[q]),1)) for q in kz if q<len(V)],'| dobré',[(q,round(float(V[q]),1)) for q in ok if q<len(V)])
R=(S[:,0]>.45)|(S[:,0]>.18)&(S[:,3]<95)|(V>1.2)|((S[:,1]>.28)&(S[:,3]<140))
for q,b in bad.items():
    if b[1]>.5 and q!=426:R[q]=1
R[[247,297,312]]=0;R[[13,40,113]]=1   # ručně podle ortofota
print('vyřazeno',R.sum(),'z',len(AV));print(*np.flatnonzero(R))
if 'zapis' in sys.argv:J['av']=[v for v,x in zip(AV,R) if not x];open(Zf,'w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));print('zapsáno',len(J['av']))
