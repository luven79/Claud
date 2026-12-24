# zápis barev střech, které v datech chyběly: 'n' v zlin_domy/doplnky/zapad, budovy zlin.json -> zlin_doplnky.json klíč r
import json,glob
Z='/home/user/Claud/zlin3d/';A=[e for f in glob.glob('strn/?.json') for e in json.load(open(f))]
F={f:json.load(open(Z+f'zlin_{f}.json')) for f in('domy','doplnky','zapad')}
OK={('zapad',761),('zapad',1144),('zapad',1830),('zapad',1243),('zapad',3238),('domy',8604)}   # skutečné zelené střechy s porostem (ortofoto)
r=F['doplnky']['r'];ov=set(r[::4]);n=[0,0]
for f,i,ar,old,c,lit,sd,x,z,pit in A:
    L=sum(c)/3;tree=(c[1]>c[0]+3 and c[1]>c[2]+9 and L<135) or (c[1]>=c[0]-3 and c[2]<c[0]-18 and L<118)
    if L<60 or sd<38 or lit<.12 or c[2]>c[0]+7 and L<85 or tree and (f,i) not in OK or f=='b' and i in ov:n[1]+=1;continue
    c=[min(214,max(34,v)) for v in c];n[0]+=1
    if f=='b':r+=[i,*c]
    else:
        e=F[f]['n'][i];e+=[None]*(6-len(e));e[5]='%02x%02x%02x'%tuple(c)
print('zapsáno',n[0],'vynecháno',n[1])
for f in F:json.dump(F[f],open(Z+f'zlin_{f}.json','w'),separators=(',',':'),ensure_ascii=False)
