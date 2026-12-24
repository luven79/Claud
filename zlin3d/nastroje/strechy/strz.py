# zápis barev: zlin_domy/doplnky/zapad 'n'[5], budovy ze zlin.json -> zlin_doplnky.json klíč r [i,r,g,b,...]
import json,glob,numpy as np,re,math,sys
from shapely.geometry import Polygon
from shapely import STRtree
Z='/home/user/Claud/zlin3d/';A=[e for f in glob.glob('strb/?.json') for e in json.load(open(f))]
F={f:json.load(open(Z+f'zlin_{f}.json')) for f in('domy','doplnky','zapad')};B=json.load(open(Z+'zlin.json'))['b']
from shapely.geometry import Point
SP=STRtree([Point(e[0]/10,e[1]/10) for e in F['doplnky']['p']])
s=open('r49_vydano.html').read();i=s.index('for(const [i,...c] of [[2489');HR={int(v) for v in re.findall(r'\[(\d+),\d+,\d+,\d+\]',s[i:s.index('for(let k=0;k<3;k++)MRC[i*3+k]=c[k]',i)])};print('ruční',len(HR))
out=[];n=sk=0
for f,i,ar,old,new,lit,sd,x,z in A:
    d=np.mean(new)-np.mean(old);df=np.mean(np.abs(np.array(new)-old))
    if df<9 or lit<.12 or (new[2]>new[0]+7 and np.mean(new)<85) or (f=='b' and i in HR):continue
    g=[v/10 for v in F[f]['n'][i][0]] if f!='b' else B[i][4][0];P=Polygon(np.array(g,float).reshape(-1,2)).buffer(0)
    if len(SP.query(P,predicate='intersects')) and d<-10 or sd<28:sk+=1;continue
    new=[min(214,max(34,v)) for v in new];n+=1
    if f=='b':out+=[i,*new]
    else:F[f]['n'][i][5]='%02x%02x%02x'%tuple(new)
F['doplnky']['r']=out;print('změněno',n,'z toho zlin.json',len(out)//4,'vynecháno',sk)
for f in F:json.dump(F[f],open(Z+f'zlin_{f}.json','w'),separators=(',',':'),ensure_ascii=False)
