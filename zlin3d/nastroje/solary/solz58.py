"""solz58.py: zápis ze solh.json do zlin_doplnky.json – nová pole jen u ručně ověřených budov (kontrolní listy solh_N.png), u vysokých budov posun podle náklonu ortofota"""
import json
S='/tmp/claude-0/s/296628641854/scratchpad/';F='/home/user/Claud/zlin3d/zlin_doplnky.json'
A=json.load(open(S+'doplnky_pred58.json'));o=json.load(open(S+'solh.json'));P=[list(e) for e in A['p']]
NOVE={1124:None,2517:None,8700:None,1392:110,3050:None};POS=[885,869,1389,870,1153,1154,3201,2680]
drop=set();add=[]
for i,mx in NOVE.items():
    q=o[str(i)];ps=[p for p in q['p'] if not mx or p[2]*p[3]/100<mx]
    if i==3050: # skleněný jehlan uprostřed není panel
        import statistics as st
        D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['b'][i][4][0];cx=(min(D[::2])+max(D[::2]))*5;cz=(min(D[1::2])+max(D[1::2]))*5
        ps=[p for p in ps if not(abs(p[0]-cx)<75 and abs(p[1]-cz)<75)]
    ang0={}
    f=st_f=None
    from collections import Counter
    c=Counter()
    for k in q['k']:
        e=P[k];d=round(((e[4]-(ps[0][4] if ps else 0))/10)/90)%2;c[(e[5]+d)%2]+=e[2]*e[3]
    f=c.most_common(1)[0][0];drop|=set(q['k']);add+=[p+[f] for p in ps];print(i,q['old'],'->',round(sum(p[2]*p[3] for p in ps)/100),'f',f)
for i in POS:
    q=o[str(i)];dx,dz=q['sh']
    for k in q['k']:P[k][0]=round(P[k][0]-dx*10);P[k][1]=round(P[k][1]-dz*10)
A['p']=[e for k,e in enumerate(P) if k not in drop]+add
json.dump(A,open(F,'w'),separators=(',',':'),ensure_ascii=False);print(len(P),'->',len(A['p']))
