"""Koleje podle ortofota (12,5 cm) a ZABAGED: k štěrk a pražce, t zarostlá, a zapuštěná v asfaltu, - zrušená. Vagony stojící na snímku. Auta rozpoznaná omylem na kolejích ven.
python3 koleje.py -> koleje.json (tabulka pro index.html) a zlin_auta.json bez falešných aut (záloha zaloha62)"""
import json,math,numpy as np
Z='/home/user/Claud/zlin3d/';D=json.load(open(Z+'zlin.json'))['r'];W=json.load(open(Z+'zlin_zapad.json'))['r']
M={2323:'-',2600:'-',2602:'-',2604:'575k 999-',2607:'273a 311- 999a',2730:'548k 556a 570k 999t',2776:'142a 230k 999a',2780:'22k 600a 999-',2789:'130k 999t',2812:'-',2814:'95t 105a 170t 999a',
3195:'999k',3208:'5k 999-',3222:'35k 55a 85t 108a 999k',3249:'37k 999-',3252:'999t',3253:'100k 220a 310k 322a 430k 445a 640k 655a 999k',3271:'230k 999a',3277:'88a 100t 110a 200k 212t 330a 999-',3280:'950k 999t',
3283:'93k 135a 214t 235a 270t 803a 900t 999k',3284:'40t 999-',3287:'190a 999-',3349:'-'}
V={55:'999t',56:'-',933:'130- 410t 999-',935:'170t 999-',936:'370- 999k',1052:'37k 270a 327k 999a',1064:'75t 999a',1065:'75- 595t 625a 770t 963a 992k 1003a 1300k',1066:'10k 28a 60t 999a',1115:'999t',1116:'-',1277:'37a 999t',1281:'50a 999t',
1296:'95- 999t',1338:'65k 180a 300k 312a 999t',1339:'999t',1340:'38t 410a 540k 550a 999t',1341:'18k 31a 155k 167a 187t 322a 370k 390a 999k',1343:'25k 999a',1386:'999a'}
# vagony: (kolej, začátky podél osy, druh o = otevřený červený, s = cisterna se 4 zásobníky, l = lokomotiva, délka)
VAG=[(2784,[27+14.04*k for k in range(13)],'o'),(3602,[128.6+14*k for k in range(6)],'o'),(2776,[170.4,184.4,199.5,213.4],'s'),(3277,[112.4,126.8,141.2,155.6,170.1,184.4],'s'),(2730,[485.3],'l')]
def useky(t):
    if t=='-':return None
    return [[int(q[:-1]),q[-1]] for q in t.split()]
T=[];S=[]
def pridej(R,i,t):
    l=R[i][3];u=useky(t);T.append([*l[:2],*l[-2:],u if u else 0,[[k,[round(v,1) for v in s]] for j,s,k in VAG if j==i and R is D]])
    return u
for R,K in((D,M),(W,V)):
    for i,r in enumerate(R):
        if r[0]!='rail':continue
        if i in K:u=pridej(R,i,K[i])
        else:
            u=[[99999,'k']]
            if R is D and any(j==i for j,_,_ in VAG):pridej(R,i,'999k')
        if not u:continue
        l=r[3];s=0
        for k in range(0,len(l)-3,2):
            d=math.hypot(l[k+2]-l[k],l[k+3]-l[k+1]);S.append([*l[k:k+4],s,d,i if R is D else 100000+i]);s+=d
json.dump(T,open('koleje.json','w'),separators=(',',':'),ensure_ascii=False);S=np.array(S,float)
KL={}
for R,K,o in((D,M,0),(W,V,100000)):
    for i,t in K.items():KL[i+o]=useky(t)
def druh(i,s):
    for e,c in KL.get(i,[[1e9,'k']]):
        if s<=e:return c
    return KL[i][-1][1]
# falešná auta v pásech zapuštěných kolejí (stín, hrana střechy) podle ortofota
FA={2607:[98,215],2776:[60,62,66,78],2780:[149,170,188,191.5,194.5,198,202.5,522.5],3283:[158,165,172,177.5,544.5,552,556],2814:[184],3271:[211,221],3287:[37,111],3208:[381]}
A=json.load(open('zaloha62/zlin_auta.json'));a=np.array(A['a']).reshape(-1,4);ok=np.ones(len(a),bool)
for n,q in enumerate(a):
    x,z=q[0]/10,q[1]/10;d=S[:,2:4]-S[:,:2];t=np.clip(((x-S[:,0])*d[:,0]+(z-S[:,1])*d[:,1])/((d**2).sum(1)+1e-9),0,1);e=np.hypot(S[:,0]+t*d[:,0]-x,S[:,1]+t*d[:,1]-z)
    for m in np.flatnonzero(e<2.4):
        i=int(S[m,6]);s=S[m,4]+t[m]*S[m,5];c=druh(i,s)
        if c in'kt' or any(abs(s-f)<1.6 for f in FA.get(i,[])):ok[n]=0
        if c=='a' and i==2780 and 140<s<205:ok[n]=ok[n] and e[m]>2.4 or abs(s-178)<2
# auta na nástupišti pod střechou skladu
for n in np.flatnonzero((abs(a[:,0]/10+667)<14)&(abs(a[:,1]/10-18)<10)&ok):
    x,z=a[n,0]/10,a[n,1]/10;l=D[2626][3]
    if min(np.hypot(l[k]+(l[k+2]-l[k])*t-x,l[k+1]+(l[k+3]-l[k+1])*t-z) for k in range(0,len(l)-3,2) for t in np.arange(0,1.01,.05))<2.4:ok[n]=0
# auta v rampě garáží (na snímku kontejnery) a na mostovce podjezdu
ok&=~((a[:,0]>-1545)&(a[:,0]<-1415)&(a[:,1]>3215)&(a[:,1]<3405))&~((abs(a[:,0]+13490)<120)&(abs(a[:,1]-4410)<110))
print('aut',len(a),'vyřazeno',(~ok).sum(),'tabulka',len(T));A['a']=a[ok].ravel().tolist();json.dump(A,open(Z+'zlin_auta.json','w'),separators=(',',':'))
