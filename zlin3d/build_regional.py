"""Regionální autobusové linky ze „Zlín, autobusové nádraží“ (ST_35872) z GTFS tangero/jizdni-rady-czech-republic (data/merged).

Vybere všechny autobusové spoje (route_type 3) jiných dopravců než DSZO, které na nádraží zastavují, doplní časy
zastávek bez času (spoj projíždí) lineární interpolací a uloží je ve formátu pro build_mhd.py (R, T, st, S, C, CD).

Použití: python3 build_regional.py regional.json   (cesta k GTFS v proměnné D)
"""
import csv, gzip, json, sys, collections
D='/home/user/tangero/jizdni-rady-czech-republic/data/merged/'
# ID dopravců a zastávek se mezi verzemi dat mění: hledají se podle jména
A={a['agency_id']:a['agency_name'] for a in csv.DictReader(open(D+'agency.txt',encoding='utf-8'))}
DSZO=next(k for k,v in A.items() if 'Zlín-Otrokovice' in v)
NADR=next(s['stop_id'] for s in csv.DictReader(open(D+'stops.txt',encoding='utf-8')) if s['stop_name']=='Zlín, autobusové nádraží')
R={r['route_id']:r for r in csv.DictReader(open(D+'routes.txt',encoding='utf-8'))}
T={t['trip_id']:t for t in csv.DictReader(open(D+'trips.txt',encoding='utf-8'))}
st=collections.defaultdict(list);hit=set()
with gzip.open(D+'stop_times.txt.gz','rt',encoding='utf-8') as f:
    rd=csv.reader(f);next(rd)
    for tid,sid,seq,a,d in rd:
        t=T.get(tid)
        if not t:continue
        r=R[t['route_id']]
        if r['agency_id']==DSZO or r['route_type']!='3':continue
        st[tid].append([int(seq),sid,a,d])
        if sid==NADR:hit.add(tid)
st={k:v for k,v in st.items() if k in hit}
# zastávky bez času (spoj projíždí / na znamení bez údaje): čas lineárně mezi sousedními časy
def sec(h): a,b,c=map(int,h.split(':'));return a*3600+b*60+c
def fmt(v): v=int(round(v/60))*60;return '%02d:%02d:00'%(v//3600,v%3600//60)
for k,v in st.items():
    v.sort();known=[i for i,s in enumerate(v) if s[2] or s[3]]
    for i,s in enumerate(v):
        if not s[2] and s[3]:s[2]=s[3]
        if not s[3] and s[2]:s[3]=s[2]
    for i,s in enumerate(v):
        if s[2]:continue
        a=max([j for j in known if j<i],default=None);b=min([j for j in known if j>i],default=None)
        if a is None or b is None:s[2]=s[3]=v[a if a is not None else b][3 if a is not None else 2];continue
        ta=sec(v[a][3]);tb=sec(v[b][2]);s[2]=s[3]=fmt(ta+(tb-ta)*(i-a)/(b-a))
Tk={k:T[k] for k in st};Rk={T[k]['route_id']:dict(R[T[k]['route_id']],agency_name=A.get(R[T[k]['route_id']]['agency_id'],'')) for k in st}
sids={s[1] for v in st.values() for s in v};svc={t['service_id'] for t in Tk.values()}
S={s['stop_id']:s for s in csv.DictReader(open(D+'stops.txt',encoding='utf-8')) if s['stop_id'] in sids}
C=[c for c in csv.DictReader(open(D+'calendar.txt',encoding='utf-8')) if c['service_id'] in svc]
CD=[c for c in csv.DictReader(open(D+'calendar_dates.txt',encoding='utf-8')) if c['service_id'] in svc]
json.dump({'R':Rk,'T':Tk,'st':st,'S':S,'C':C,'CD':CD},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
ag=collections.Counter(r['agency_id'] for r in Rk.values())
print(len(Rk),'linek',len(Tk),'spojů',len(S),'zastávek',ag.most_common(10))
