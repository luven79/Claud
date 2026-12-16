# Doplní k hřištím (D.g 'pitch') sport a povrch z OSM tagů v Overture land_use: [cl, rings, sport, surface]
import sys, json, duckdb
src, out = sys.argv[1], 'zlin.json'
LAT0, LON0, KX, KY = 49.2263, 17.6670, 72730, 110540
D = json.load(open(out, encoding='utf-8'))
con = duckdb.connect()
rows = con.sql(f"select source_tags, (bbox.xmin+bbox.xmax)/2, (bbox.ymin+bbox.ymax)/2 from read_parquet('{src}') where class='pitch'").fetchall()
pts = []
for tags, lon, lat in rows:
    t = dict(tags or {})
    pts.append(((lon-LON0)*KX, -(lat-LAT0)*KY, t.get('sport') or '', t.get('surface') or ''))
n = 0
for g in D['g']:
    if g[0] != 'pitch': continue
    r = g[1][0]; xs = r[0::2]; zs = r[1::2]; cx = (min(xs)+max(xs))/2; cz = (min(zs)+max(zs))/2
    best = min(pts, key=lambda p: (p[0]-cx)**2+(p[1]-cz)**2)
    del g[2:]
    if (best[0]-cx)**2+(best[1]-cz)**2 < 9 and (best[2] or best[3]):
        g += [best[2], best[3]]; n += 1
json.dump(D, open(out, 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
print('hřiště se sportem', n, 'z', sum(1 for g in D['g'] if g[0] == 'pitch'))
