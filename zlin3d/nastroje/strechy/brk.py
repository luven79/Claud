import sys;sys.path.insert(0,'.')
from st4 import *
import os,random
S=json.load(open('stl.json'));B={b[1]:b for b in json.load(open('strev.json'))}
L=[]
for i in range(len(D)):
    s=S.get(str(i))
    if not s or s[0]!='brick':continue
    m=mrt(i)
    if m and m[0]>1 and m[0]!=7:L.append((i,m,B.get(i,[None])[0]))
n=sum(1 for i in range(len(D)) if S.get(str(i),['?'])[0]=='brick')
print('brick',n,'šikmá podle laseru',len(L),collections.Counter(l[1][0] for l in L)) if 'collections' in globals() else print('brick',n,len(L))
print(sorted(round(l[1][2],2) for l in L)[::max(1,len(L)//20)])
json.dump([l[0] for l in L],open('brk.json','w'));random.seed(2)
P2=random.sample(L,min(98,len(L)));s=140;nn=14;W=I2.new('RGB',(nn*s,-(-len(P2)//nn)*s))
for q,(i,m,d) in enumerate(P2):
    r=D[i][4][0];x=sum(r[::2])/(len(r)//2);z=sum(r[1::2])/(len(r)//2);R0=11;k=s/22;im=I2.new('RGB',(s,s))
    for a in range(int((x-R0)//250),int((x+R0)//250)+1):
        for c in range(int((z-R0)//250),int((z+R0)//250)+1):
            f=f'hi/{a}_{c}.jpg'
            if os.path.exists(f):
                b=[max(0,int((x-R0-a*250)*8)),max(0,int((z-R0-c*250)*8)),min(2000,int((x+R0-a*250)*8)+1),min(2000,int((z+R0-c*250)*8)+1)]
                if b[2]-b[0]>1 and b[3]-b[1]>1:
                    g=I2.open(f).convert('RGB').crop(b);im.paste(g.resize((round(g.width*k/8)+1,round(g.height*k/8)+1)),(round((a*250+b[0]/8-x+R0)*k),round((c*250+b[1]/8-z+R0)*k)))
    e=ID.Draw(im);e.rectangle((0,0,120,11),fill=0);e.text((1,0),f'{i} t{m[0]} k{m[2]:.2f} {d}',fill=(255,255,255));W.paste(im,(q%nn*s,q//nn*s))
W.save('m1.png')
