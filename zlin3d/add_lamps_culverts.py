"""Doplní do zlin.json: pouliční lampy z mapových dat (Overture infrastructure, class=street_lamp) jako klíč 'sl'
a příznak zatrubnění (OSM tunnel=culvert/yes) jako 4. prvek u vodních linií 'wl'.
Použití: python3 add_lamps_culverts.py <infrastructure.parquet> <water.parquet>"""
import json, math, sys
import pyarrow.parquet as pq, shapely.wkb as wkb
from shapely.geometry import LineString, MultiLineString
LAT0, LON0 = 49.2263, 17.6670
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def P(lon, lat): return [round((lon-LON0)*KX, 1), round(-(lat-LAT0)*KY, 1)]
def lines(g):
    g = [g] if isinstance(g, LineString) else list(g.geoms) if isinstance(g, MultiLineString) else []
    return [[c for xy in l.coords for c in P(*xy[:2])] for l in g]
d = json.load(open('zlin.json'))
sl = []
for r in pq.read_table(sys.argv[1]).to_pylist():
    if r['class'] != 'street_lamp': continue
    g = wkb.loads(r['geometry'])
    if g.geom_type == 'Point': sl.extend(P(g.x, g.y))
d['sl'] = sl
tun = set()
for r in pq.read_table(sys.argv[2]).to_pylist():
    t = dict(r['source_tags'] or {})
    if t.get('tunnel') in ('yes', 'culvert'):
        for l in lines(wkb.loads(r['geometry'])): tun.add(tuple(l))
n = 0
for e in d['wl']:
    del e[3:]
    if tuple(e[2]) in tun: e.append(1); n += 1
json.dump(d, open('zlin.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print(len(sl)//2, 'lamp,', n, 'zatrubněných úseků')
