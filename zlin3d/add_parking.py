"""Doplní do zlin.json plochy parkovišť (Overture infrastructure, class=parking) jako klíč 'pk'.
Použití: python3 add_parking.py <infrastructure.parquet>"""
import json, math, sys
import pyarrow.parquet as pq, shapely.wkb as wkb
LAT0, LON0 = 49.2263, 17.6670
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def P(lon, lat): return [round((lon-LON0)*KX, 1), round(-(lat-LAT0)*KY, 1)]
t = pq.read_table(sys.argv[1]).to_pandas()
out = []
for g in t[t['class'] == 'parking']['geometry']:
    g = wkb.loads(g)
    if g.geom_type != 'Polygon' or g.area * KX * KY < 40: continue
    g = g.simplify(0.000006)
    pts = [v for lon, lat in list(g.exterior.coords)[:-1] for v in P(lon, lat)]
    if -3400 < pts[0] < 3900 and -2900 < pts[1] < 3100: out.append(pts)
d = json.load(open('zlin.json')); d['pk'] = out
json.dump(d, open('zlin.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print(len(out), 'parkovišť')
