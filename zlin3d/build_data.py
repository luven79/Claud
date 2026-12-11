"""Převod dat Overture Maps (parquet) na kompaktní JSON pro 3D prohlížeč Zlína."""
import pyarrow.parquet as pq, json, math, sys
from shapely import wkb
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString
SRC = sys.argv[1]; OUT = sys.argv[2]; WIDE = sys.argv[3] if len(sys.argv)>3 else SRC  # WIDE: širší okolí (zeleň, voda, stromy)
LAT0, LON0 = 49.2263, 17.6670  # náměstí Míru
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def P(lon, lat): return [round((lon-LON0)*KX, 1), round(-(lat-LAT0)*KY, 1)]  # x=východ, z=jih
def ring(cs): return [c for xy in cs[:-1] for c in P(*xy[:2])]
def polys(g):
    if isinstance(g, Polygon): g=[g]
    elif isinstance(g, MultiPolygon): g=list(g.geoms)
    else: return []
    return [[ring(p.exterior.coords)]+[ring(i.coords) for i in p.interiors] for p in g if not p.is_empty]
def lines(g):
    if isinstance(g, LineString): g=[g]
    elif isinstance(g, MultiLineString): g=list(g.geoms)
    else: return []
    return [[c for xy in l.coords for c in P(*xy[:2])] for l in g]
def name(n):
    try: return n['primary'] if n else None
    except Exception: return None
def rows(f, d=None): return pq.read_table(f'{d or SRC}/{f}.parquet').to_pylist()

DEF = {'house':6.5,'garage':2.6,'residential':13,'apartments':16,'civic':11,'industrial':14,'warehouse':9,
       'shelter':3,'commercial':11,'school':12,'barn':6,'university':18,'roof':4,'retail':7,'hotel':18,
       'church':16,'train_station':9,'kindergarten':6,'office':16,'cabin':3,'parking':8}
out = {'b':[], 'r':[], 'w':[], 'wl':[], 'g':[], 'tp':[], 'tl':[]}
for r in rows('building'):
    if r.get('is_underground'): continue
    h = r['height'] or (r['num_floors']*3.1+0.8 if r['num_floors'] else DEF.get(r['class'] or '', None))
    if h is None:
        h = 9
    mh = r['min_height'] or 0
    kind = r['class'] or r['subtype'] or ''
    for p in polys(wkb.loads(r['geometry'])):
        # [výška, min. výška, typ, název, prstence, počet pater (0 = neznámý), 1 = výška změřená v mapě]
        out['b'].append([round(h,1), round(mh,1), kind, name(r['names']), p, r['num_floors'] or 0, 1 if r['height'] else 0])
RW = {'primary':12,'secondary':10,'tertiary':8,'residential':6,'unclassified':6,'service':4,'pedestrian':6,
      'living_street':5,'footway':2.2,'path':1.8,'cycleway':2.2,'steps':2,'track':3,'unknown':4,'standard_gauge':3}
for r in rows('segment'):
    c = r['class'] or 'unknown'
    for l in lines(wkb.loads(r['geometry'])):
        out['r'].append([c if r['subtype']=='road' else 'rail', RW.get(c,4), name(r['names']), l])
for r in rows('water', WIDE):
    g = wkb.loads(r['geometry'])
    for p in polys(g): out['w'].append(p)
    for l in lines(g): out['wl'].append([r['class'], 9 if r['class']=='river' else 2, l])
GREEN = {'grass','park','meadow','village_green','garden','recreation_ground','cemetery','forest','wood',
         'orchard','allotments','flowerbed','pitch','playground','golf_course','farmland','downhill'}
for r in rows('land_use', WIDE):
    if r['class'] in GREEN:
        for p in polys(wkb.loads(r['geometry'])): out['g'].append([r['class'], p])
for r in rows('land_cover', WIDE):
    if r['subtype'] in ('forest','shrub'):
        for p in polys(wkb.loads(r['geometry'])): out['g'].append([r['subtype'], p])
# areál Krajské nemocnice T. Bati (pro styl pavilonů)
out['hp'] = []
for r in rows('land_use', WIDE):
    nm = name(r['names']) or ''
    if r['class'] == 'hospital' and 'Bati' in nm:
        out['hp'].extend(polys(wkb.loads(r['geometry'])))
LAND = {'forest':'forest','wood':'forest','scrub':'shrub','grassland':'meadow','wetland':'meadow'}
for r in rows('land', WIDE):
    g = wkb.loads(r['geometry'])
    if r['class'] in LAND:
        for p in polys(g): out['g'].append([LAND[r['class']], p])
    elif r['class'] == 'tree' and g.geom_type == 'Point':
        out['tp'].append(P(g.x, g.y))
    elif r['class'] == 'tree_row':
        out['tl'].extend(lines(g))
json.dump(out, open(OUT,'w'), separators=(',',':'), ensure_ascii=False)
print({k:len(v) for k,v in out.items()})
