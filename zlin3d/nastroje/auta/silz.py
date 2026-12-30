# zapíše srovnané natočení: 1) auta u ulice podle osy, 2) řady na parkovištích podle sousedů. Vstup vždy zaloha89/auta_pred.json
import json,math,numpy as np,sys
from scipy.spatial import cKDTree
A=json.load(open('zaloha89/auta_pred.json'));a=A['a'];n=len(a)//4
X=np.array(a[0::4])/10;Z=np.array(a[1::4])/10;T=np.array(a[2::4],float);T0=T.copy()
rz=lambda p,q:(p-q+90)%180-90
S={s[0]:s for s in json.load(open('cerp/sil.json'))};tr=cKDTree(np.c_[X,Z]);u=np.zeros(n,bool);k1=k2=0
for i,r,e,d in S.values():
    ok=abs(r)<=15
    if not ok:   # větší odchylka jen když před nebo za ním stojí auto podél ulice ve stejné řadě
        ax=math.radians(T0[i]-r);c,s=math.cos(ax),math.sin(ax)
        for j in tr.query_ball_point((X[i],Z[i]),9):
            if j==i or j not in S or abs(S[j][1])>8:continue
            f=(X[j]-X[i])*c+(Z[j]-Z[i])*s;g=-(X[j]-X[i])*s+(Z[j]-Z[i])*c
            if abs(f)>3.8 and abs(g)<1.2:ok=True;break
    if ok:
        u[i]=True;T[i]=T0[i]-r;k1+=abs(r)>1.5
B=T.copy()
for it in range(2):
    N=B.copy()
    for i in range(n):
        if u[i]:continue
        w=ws=0;m=0
        for j in tr.query_ball_point((X[i],Z[i]),8.5):
            d=rz(B[j],B[i])
            if abs(d)<13:q=1/(1+math.hypot(X[j]-X[i],Z[j]-Z[i])/3);w+=q;ws+=q*d;m+=1
        if m>=4:N[i]=B[i]+ws/w
    B=N
D=rz(B,T0);k2=((~u)&(abs(D)>1.5)).sum()
print('u ulice srovnáno',k1,'na parkovištích',k2,'max',abs(D).max().round(1),'posun >10°',(abs(D)>10).sum())
# rozptyl v řadách před a po (odchylka od nejbližšího souseda se stejným směrem do 6 m)
def roz(V):
    q=[]
    for i in range(0,n):
        dd,jj=tr.query((X[i],Z[i]),2)
        if dd[1]<6 and abs(rz(V[jj[1]],V[i]))<20:q.append(abs(rz(V[jj[1]],V[i])))
    return np.percentile(q,[50,75,90,97]).round(1)
print('soused proti sousedovi před',roz(T0),'po',roz(B))
if 'zapis' in sys.argv:
    for i in range(n):
        v=T0[i]+D[i];a[4*i+2]=int(round(v))%360
    json.dump(A,open('/home/user/Claud/zlin3d/zlin_auta.json','w'),separators=(',',':'));print('zapsáno')
