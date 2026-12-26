import autkl as K,numpy as np,re
from sklearn.svm import SVC
from sklearn.ensemble import ExtraTreesClassifier,HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_predict
S=lambda t:list(map(int,t.split()))
k2=set(S(re.search(r'K="""(.*?)"""',open('autzap2.py').read(),re.S)[1]));f3=S(re.search(r'F="""(.*?)"""',open('autzap3.py').read(),re.S)[1])
v1=np.load('autvs.npy');v1=v1[np.argsort(v1[:,0])];v2=np.load('autvs2.npy');s1=np.load('slabe.npy');s2=np.load('slabe2.npy')
Q=[];Y=[]
for n,i in enumerate(s1):Q.append(v1[i,2:5]);Y.append(n in k2)
ff=set(f3)
for n,i in enumerate(s2):Q.append(v2[i,2:5]);Y.append(n not in ff)
AK=S("8 12 15 17 23 29 30 31 32 40 68 71 72 73 80 114 135 138 158 179 211 212 219 226 227 231 236 240 271 272 275")
AL=S("1 4 6 7 9 10 20 23 26 27 33 35 37 40 45 58 59 63 64 65 78 79 86 87 92 93 94 95 103 109 111 112 114 118 120 121 123 124 129 130 172 195 196 203 208 211 213 214 223 224 227 231 233 234 235 244 245 250 256 257 261 268 269 270 274 275")
AM=S("8 9 11 13 15 17 18 21 23 24 28 30 31 35 37 50 52 53 54 78 80 81 84 93 94 95 97 98 104 106 107 110 114 131 134 141 147 150 155 160 170 171 172 173 175 176 178 181 184 185 190 191 192 195 196 197 198 200 202 203 204 206 209 214 218 219 220 221 224 225 227 234 236 240 242 246 247 248 276")
ex=[]
for nm,f,mx in(('ak',AK,280),('al',AL,280),('am',AM,280)):
    L=np.load(nm+'.npy')[:mx]
    for n,i in enumerate(L):Q.append(K.v3[i,2:5]);Y.append(n not in f);ex.append((i,n not in f))
Q=np.array(Q);Y=np.array(Y).astype(int);o=np.lexsort((Q[:,1]//250,Q[:,0]//250));f=K.vse([tuple(r) for r in Q[o]]);X=np.empty_like(f);X[o]=f
print(X.shape,Y.mean());w=np.ones(len(Y));w[-840:]=2
m1=make_pipeline(StandardScaler(),SVC(C=3,gamma=.0008,class_weight='balanced',probability=False));m2=ExtraTreesClassifier(500,min_samples_leaf=2,max_features=40,class_weight='balanced',n_jobs=4,random_state=1)
p1=cross_val_predict(m1,X,Y,cv=5,method='decision_function',n_jobs=4);p2=cross_val_predict(m2,X,Y,cv=5,method='predict_proba')[:,1]
sm=lambda a,b:1/(1+np.exp(-1.5*a))*.5+b*.5
p=sm(p1,p2);t=slice(-840,None)
for h in(.25,.35,.45,.55):print(h,'zachyceno falešných',(p[t][Y[t]==0]<h).mean().round(3),'ztraceno pravých',(p[t][Y[t]==1]<h).mean().round(3),'| vše',(p[Y==0]<h).mean().round(3),(p[Y==1]<h).mean().round(3))
m1.fit(X,Y);m2.fit(X,Y);G=np.load('autF.npy');r=sm(m1.decision_function(G),m2.predict_proba(G)[:,1])
for i,y in ex:r[i]=y
# už ručně prověřená z pásem 1 a 2 jsou skutečná
np.save('autpr.npy',r);print([(h,int((r<h).sum())) for h in(.15,.25,.35,.45,.55,.65)])
