import re,json,concurrent.futures as F
s=open('reka84/z.py').read().split("O={}")[0];exec(s)
B=[(x,z,x+1500,z+1500) for x in range(-7300,4100,1500) for z in range(-6900,3300,1500)]
O={}
with F.ThreadPoolExecutor(4) as e:
    for R in e.map(lambda b:q(93,b),B):
        for t in R:
            a=t['attributes'];O[a['objectid'] if 'objectid' in a else a['OBJECTID']]=[a.get('typtoku_p') or a.get('TYPTOKU_P'),a.get('typtoku_k'),a.get('typcevt_p'),a.get('jmeno'),[f(p) for p in t['geometry']['paths']]]
json.dump(O,open('tok/zt.json','w'),ensure_ascii=False)
from collections import Counter
print(len(O),Counter((v[0],v[1],v[2]) for v in O.values()))
