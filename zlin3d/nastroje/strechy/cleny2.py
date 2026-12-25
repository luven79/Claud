"""Velké složité budovy: volnější řezy (bez podmínky skoku), jen když to výrazně pomůže."""
import cleny,json,pickle,sys
from cleny import *
cleny.VOLNE=True
def d2(a):
    r=cleny.dum(a);return r
M=pickle.load(open(S+'strv4_55.pkl','rb'));Dm={q[0]:q for q in json.loads(json.loads(open(S+'dum55.txt').read()[5:]))};R=json.load(open(S+'cleny.json'));T=[]
for i,t,e in R:
    if e and e[8]>500 and e[5]>.75 and i in Dm and t!='díl u země':T.append((i,Dm[i][1],M[i][1],Dm[i][4]['t'] if Dm[i][4] else 0))
print(len(T))
with Pool(4) as pl:N={r[0]:r for r in pl.imap_unordered(d2,T)}
n=0
for k,(i,t,e) in enumerate(R):
    r=N.get(i)
    if r and r[2] and r[1]=='díly' and r[2][5]<.8*(e[5] if t=='díly' else e[0]) and (t=='díly' or e[0]-r[2][5]>.3):print(i,Dm[i][2],t,e[0],e[5],'->',r[2][5],r[2][7]);R[k]=r;n+=1
json.dump(R,open(S+'cleny.json','w'));print('nahrazeno',n)
