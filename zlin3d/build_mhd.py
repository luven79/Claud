"""Jízdní řády MHD Zlín (DSZO) -> zlin_mhd.json pro 3D model.

Vstup: GTFS z repozitáře tangero/jizdni-rady-czech-republic (data CIS JŘ),
       vyfiltrovaný na dopravce DSZO (build_dszo.py) do dszo.json
       (klíče R=routes, T=trips, st=stop_times, S=stops, C=calendar, CD=calendar_dates),
       a silniční síť ze zlin.json.
GTFS neobsahuje tvary tras (shapes.txt), proto se trasa mezi dvěma po sobě jdoucími
zastávkami dopočítá jako nejkratší cesta po silnicích modelu (hlavní silnice mají přednost).

Volitelný 4. argument: osm_stops.json – nástupiště zastávek z OpenStreetMap (přes Overture, base/infrastructure,
třídy bus_stop a platform) jako [název, lon, lat, přístřešek, lavička, trolejbus]. CIS JŘ má jednu souřadnici na název
zastávky pro oba směry; podle OSM se zastávka umístí na skutečné nástupiště po pravé straně ve směru jízdy.

Použití: python3 build_mhd.py dszo.json[,regional.json] zlin.json zlin_mhd.json [osm_stops.json]
regional.json = spoje jiných dopravců (route_type 3), které zastavují na „Zlín, autobusové nádraží“ (ST_35872), ve stejném formátu
"""
import sys, json, math, heapq, collections

SRC, ZL, OUT = sys.argv[1:4]  # SRC může být víc souborů oddělených čárkou (DSZO + regionální linky z autobusového nádraží)
OSM = json.load(open(sys.argv[4], encoding='utf-8')) if len(sys.argv) > 4 else []
LAT0, LON0 = 49.2263, 17.6670
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def P(lon, lat): return ((lon - LON0) * KX, -(lat - LAT0) * KY)

G = {'R': {}, 'T': {}, 'st': {}, 'S': {}, 'C': [], 'CD': []}
for f in SRC.split(','):
    g = json.load(open(f, encoding='utf-8'))
    for k in ('R', 'T', 'st', 'S'): G[k].update(g[k])
    seen = {c['service_id'] for c in G['C']}; G['C'] += [c for c in g['C'] if c['service_id'] not in seen]
    seenD = {(c['service_id'], c['date']) for c in G['CD']}; G['CD'] += [c for c in g['CD'] if (c['service_id'], c['date']) not in seenD]
Z = json.load(open(ZL, encoding='utf-8'))

# --- silniční graf -------------------------------------------------------
COST = {'primary': 1.0, 'secondary': 1.0, 'tertiary': 1.05, 'unclassified': 1.25, 'residential': 1.35,
        'unknown': 1.6, 'service': 2.6, 'living_street': 2.0}
# jednosměrné úseky (OSM/Overture je v datech modelu nemají): název, začátek, konec ve směru jízdy
# třída T. Bati u nám. T. G. Masaryka: severní větev jen ven z města (na západ), Štefánikova jen zpět do centra
ONEWAY = [('třída Tomáše Bati', (-304, 214), (-530, 368)), ('Štefánikova', (-530, 368), (-260, 310)),
          ('Štefánikova', (-260, 310), (-147, 304)), ('Štefánikova', (-147, 304), (52, 293)), ('Štefánikova', (52, 293), (130, 288))]
def oneway(name, l):
    a, b = (l[0], l[1]), (l[-2], l[-1])
    for n, s, e in ONEWAY:
        if name != n: continue
        if math.dist(a, s) < 4 and math.dist(b, e) < 4: return 1
        if math.dist(a, e) < 4 and math.dist(b, s) < 4: return -1
    return 0
ONE = set()  # orientované hrany (A, B), po kterých se smí jen z A do B
nid = {}; XY = []; adj = collections.defaultdict(list); EDGES = []
def node(p):
    k = (round(p[0], 1), round(p[1], 1))
    if k not in nid: nid[k] = len(XY); XY.append(k)
    return nid[k]
for q in Z['r']:
    cl, w, name, l = q[:4]
    if cl not in COST: continue
    pts = [(l[j], l[j + 1]) for j in range(0, len(l), 2)]; ow = (q[4] if len(q) > 4 else 0) or oneway(name, l)  # 5. položka = směr jednosměrky
    for a, b in zip(pts, pts[1:]):
        A, B = node(a), node(b); L = math.dist(a, b)
        if A == B or L < .01: continue
        if ow: A2, B2 = (A, B) if ow > 0 else (B, A); ONE.add((A2, B2)); adj[A2].append((B2, L * COST[cl]))
        else: adj[A].append((B, L * COST[cl])); adj[B].append((A, L * COST[cl]))
        EDGES.append((A, B, cl, w))
print('jednosměrné hrany', len(ONE))

# mřížka hran pro hledání nejbližší silnice k zastávce
CS = 50; grid = collections.defaultdict(list)
for ei, (A, B, cl, _) in enumerate(EDGES):
    (ax, az), (bx, bz) = XY[A], XY[B]
    for gx in range(int(math.floor(min(ax, bx) / CS)), int(math.floor(max(ax, bx) / CS)) + 1):
        for gz in range(int(math.floor(min(az, bz) / CS)), int(math.floor(max(az, bz) / CS)) + 1):
            grid[(gx, gz)].append(ei)
PEN = {'primary': 0, 'secondary': 0, 'tertiary': 0, 'unclassified': 4, 'residential': 6, 'unknown': 8, 'service': 18, 'living_street': 12}
def snap(x, z, maxd=70):
    best = None
    gx, gz = int(math.floor(x / CS)), int(math.floor(z / CS))
    for a in (-1, 0, 1):
        for c in (-1, 0, 1):
            for ei in grid.get((gx + a, gz + c), ()):
                A, B, cl, _ = EDGES[ei]; (ax, az), (bx, bz) = XY[A], XY[B]
                dx, dz = bx - ax, bz - az; L2 = dx * dx + dz * dz
                t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / L2))
                px, pz = ax + t * dx, az + t * dz; d = math.hypot(x - px, z - pz)
                if d > maxd: continue
                s = d + PEN[cl]
                if not best or s < best[0]: best = (s, ei, t, px, pz, d)
    return best

# --- zastávky -------------------------------------------------------------
stops = {}; SN = {}; ALT = {}
def addStop(ei, px, pz):
    A, B, cl, _ = EDGES[ei]
    k = len(XY); XY.append((round(px, 1), round(pz, 1)))
    LA = math.dist(XY[A], (px, pz)); LB = math.dist(XY[B], (px, pz)); f = COST[cl]
    if (A, B) in ONE: adj[A].append((k, LA * f)); adj[k].append((B, LB * f))
    elif (B, A) in ONE: adj[B].append((k, LB * f)); adj[k].append((A, LA * f))
    else: adj[k] += [(A, LA * f), (B, LB * f)]; adj[A].append((k, LA * f)); adj[B].append((k, LB * f))
    return k
for sid, s in G['S'].items():
    x, z = P(float(s['stop_lon']), float(s['stop_lat']))
    if not (-3450 < x < 3950 and -6750 < z < 3150 or -7230 < x <= -3450 and -540 < z < 3150): continue  # oblast výškopisu (včetně Rackové a západu)
    b = snap(x, z)
    if not b: continue
    _, ei, t, px, pz, d = b
    stops[sid] = addStop(ei, px, pz); SN[sid] = (s['stop_name'], ei, t)
    # zastávka na jednosměrce: druhá poloha na nejbližší větvi v opačném směru (pro spoje jedoucí opačně)
    A, B, _, _ = EDGES[ei]
    if (A, B) in ONE or (B, A) in ONE:
        (ax, az), (bx, bz) = XY[A], XY[B]; ux, uz = bx - ax, bz - az
        if (B, A) in ONE: ux, uz = -ux, -uz
        alt = None
        for ej, (C, D, cl2, _) in enumerate(EDGES):
            if (C, D) not in ONE and (D, C) not in ONE: continue
            (cx, cz), (dx2, dz2) = XY[C], XY[D]; vx, vz = dx2 - cx, dz2 - cz
            if (D, C) in ONE: vx, vz = -vx, -vz
            if ux * vx + uz * vz >= 0: continue
            L2 = (dx2 - cx) ** 2 + (dz2 - cz) ** 2; tt = max(0, min(1, ((x - cx) * (dx2 - cx) + (z - cz) * (dz2 - cz)) / L2))
            qx, qz = cx + tt * (dx2 - cx), cz + tt * (dz2 - cz); dd = math.hypot(x - qx, z - qz)
            if dd < 150 and (not alt or dd < alt[0]): alt = (dd, ej, qx, qz)
        if alt: ALT[sid] = addStop(alt[1], alt[2], alt[3])
# zastávky na téže hraně spojí přímá hrana
byE = collections.defaultdict(list)
for sid, (_, ei, t) in SN.items(): byE[ei].append(sid)
for ei, l in byE.items():
    A, B, cl, _ = EDGES[ei]; L = math.dist(XY[A], XY[B])
    for i in range(len(l)):
        for j in range(i + 1, len(l)):
            a, b = stops[l[i]], stops[l[j]]; d = abs(SN[l[i]][2] - SN[l[j]][2]) * L * COST[cl]
            ta, tb = SN[l[i]][2], SN[l[j]][2]
            if (A, B) in ONE: (adj[a].append((b, d)) if ta < tb else adj[b].append((a, d)))
            elif (B, A) in ONE: (adj[a].append((b, d)) if ta > tb else adj[b].append((a, d)))
            else: adj[a].append((b, d)); adj[b].append((a, d))

def dijkstra(s, t, limit):
    dist = {s: 0}; prev = {}; pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t: break
        if d > dist.get(u, 1e18) or d > limit: continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if t not in dist: return None
    path = [t]
    while path[-1] != s: path.append(prev[path[-1]])
    return path[::-1]

legs = {}
def leg(A, B):
    if (A, B) in legs: return legs[(A, B)]
    a, b = A, B; straight = math.dist(XY[A], XY[B])
    p = dijkstra(A, B, straight * 4 + 800)
    if p:
        pts = [XY[i] for i in p]; L = sum(math.dist(u, v) for u, v in zip(pts, pts[1:]))
        if L > straight * 3.5 + 400: p = None  # nesmyslná objížďka (chybí silnice v datech)
    legs[(a, b)] = [XY[i] for i in p] if p else None
    return legs[(a, b)]

# dopravci (kód pro barvy vozidel v prohlížeči)
# zkratky dopravců podle jména (ID dopravců se mezi verzemi dat CIS JŘ mění)
AGN = [('Zlín-Otrokovice', 'DSZO'), ('ARRIVA', 'ARRIVA'), ('ČSAD BUS Uherské Hradiště', 'ČSAD BUS UH'), ('Z-Group', 'Z-Group'),
       ('Transdev', 'Transdev'), ('First Transport', 'FTL'), ('TQM', 'TQM')]
def AGS(r):
    n = r.get('agency_name', '')
    return next((v for k, v in AGN if k.lower() in n.lower()), n.split(',')[0].replace(' s.r.o.', '').replace(' a.s.', '').strip())
# --- vzory tras a spoje ----------------------------------------------------
R = G['R']; routes = sorted(R.values(), key=lambda r: (len(r['route_short_name']), r['route_short_name']))
RI = {r['route_id']: i for i, r in enumerate(routes)}
SV = sorted({t['service_id'] for t in G['T'].values()}); SVI = {s: i for i, s in enumerate(SV)}
SI = {}; stopList = []
def sidx(sid):
    if sid not in SI:
        nm, ei, t = SN[sid]; A, B, cl, w = EDGES[ei]; L = math.dist(XY[A], XY[B]) or 1
        SI[sid] = len(stopList); stopList.append([nm, XY[stops[sid]][0], XY[stops[sid]][1], round((XY[B][0] - XY[A][0]) / L, 3), round((XY[B][1] - XY[A][1]) / L, 3), w])
    return SI[sid]
def sec(h): a, b, c = map(int, h.split(':')); return a * 3600 + b * 60 + c

# --- nástupiště z OSM: přiřazení k zastávkám CIS JŘ podle názvu a vzdálenosti ---
import difflib, unicodedata, re as _re
def norm(n):
    n = unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode().lower()
    n = _re.sub(r'^(zlin|otrokovice),\s*', '', n); return _re.sub(r'[^a-z0-9 ]', ' ', n).split()
OP = [(P(lon, lat), nm, sh, bn) for nm, lon, lat, sh, bn, tb in OSM]
best = {}
for oi, ((ox, oz), onm, sh, bn) in enumerate(OP):
    on = ' '.join(norm(onm))
    for sid in stops:
        gx, gz = P(float(G['S'][sid]['stop_lon']), float(G['S'][sid]['stop_lat'])); d = math.hypot(ox - gx, oz - gz)
        if d > 260: continue
        gn = ' '.join(norm(G['S'][sid]['stop_name'])); sim = difflib.SequenceMatcher(None, on, gn).ratio() if on else 0
        if sim < .55 and d > 35: continue
        sc = d - 150 * sim
        if oi not in best or sc < best[oi][0]: best[oi] = (sc, sid)
PLAT = collections.defaultdict(list)
for oi, (sc, sid) in best.items(): PLAT[sid].append(oi)
platOut = {}
def platAdjust(seq, line, cum, stopAt):
    # pro každou zastávku vybere nástupiště po pravé straně trasy a posune místo zastavení na jeho průmět
    for k, s in enumerate(seq):
        if stopAt[k] < 0 or not PLAT.get(s): continue
        bestp = None
        for oi in PLAT[s]:
            (px, pz) = OP[oi][0]
            for j in range(len(line) - 1):
                if abs(cum[j] - stopAt[k]) > 160 and abs(cum[j + 1] - stopAt[k]) > 160: continue
                (ax, az), (bx, bz) = line[j], line[j + 1]; dx, dz = bx - ax, bz - az; L2 = dx * dx + dz * dz
                if L2 < .01: continue
                t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / L2)); qx, qz = ax + t * dx, az + t * dz
                L = math.sqrt(L2); side = ((px - qx) * (-dz) + (pz - qz) * dx) / L; dist = math.hypot(px - qx, pz - qz)
                if dist > 30 or side < -1.5: continue
                dd = cum[j] + t * L
                if not bestp or dist < bestp[0]: bestp = (dist, oi, dd, dx / L, dz / L)
        if bestp:
            lo = max([v for v in stopAt[:k] if v >= 0], default=-1e9) + 1; hi = min([v for v in stopAt[k + 1:] if v >= 0], default=1e9) - 1
            if lo <= bestp[2] <= hi: stopAt[k] = round(bestp[2], 1)
            oi = bestp[1]; platOut[oi] = (s, bestp[3], bestp[4])

patterns = {}; patList = []; trips = []; wire = set(); TIDS = []
import os
PORADI = os.environ.get('PORADI')  # soubor s pořadím ID spojů: spoje z něj zůstanou první (index.html má výjimky podle čísla spoje)
for tid, st in G['st'].items():
    st.sort(); trip = G['T'][tid]; ri = RI[trip['route_id']]; trolley = routes[ri]['route_type'] == '11'
    seq = [s[1] for s in st]
    if not any(s in stops for s in seq): continue
    key = tuple(seq)
    if key not in patterns:
        # polyline přes všechny zastávky v modelu; úseky mimo model / bez silnice = None
        # poloha každé zastávky (u jednosměrek dvě možné): ta, ke které i od které vede kratší cesta
        def plen(p): return sum(math.dist(u, v) for u, v in zip(p, p[1:])) if p else 1e9
        nodeOf = {}
        for k, s in enumerate(seq):
            if s not in stops: continue
            cand = [stops[s]] + ([ALT[s]] if s in ALT else [])
            if len(cand) == 1: nodeOf[k] = cand[0]; continue
            pv = nodeOf.get(k - 1); nx = stops.get(seq[k + 1]) if k + 1 < len(seq) else None
            nodeOf[k] = min(cand, key=lambda c: (plen(leg(pv, c)) if pv is not None else 0) + (plen(leg(c, nx)) if nx is not None else 0))
        segs = []
        for k in range(len(seq) - 1):
            segs.append(leg(nodeOf[k], nodeOf[k + 1]) if k in nodeOf and k + 1 in nodeOf else None)
        line = []; cum = []; stopAt = []; L = 0; hid = []
        for k, s in enumerate(seq):
            if s in stops:
                p = XY[nodeOf[k]]
                if line and segs[k - 1]:
                    for q in segs[k - 1][1:]:
                        L += math.dist(line[-1], q); line.append(q); cum.append(round(L, 1))
                elif not line or segs[k - 1] is None:
                    if line: hid.append(len(line))  # skok – vozidlo se tu neukazuje
                    if line: L += 0
                    line.append(p); cum.append(round(L, 1))
                stopAt.append(round(L, 1)); sidx(s)
            else:
                stopAt.append(-1)
        if OP: platAdjust(seq, line, cum, stopAt)
        patterns[key] = len(patList)
        patList.append({'s': [SI.get(s, -1) for s in seq], 'd': stopAt, 'l': [c for q in line for c in (round(q[0], 1), round(q[1], 1))], 'v': [1 if sg else 0 for sg in segs], 'e': G['S'][seq[-1]]['stop_name']})
        if trolley:
            for sg in segs:
                if sg:
                    for u, v in zip(sg, sg[1:]): wire.add((min(u, v), max(u, v)))
    t0 = sec(st[0][3])
    TIDS.append(tid)
    trips.append([patterns[key], ri, SVI[trip['service_id']], t0, [sec(s[2]) - t0 for s in st], [sec(s[3]) - sec(s[2]) for s in st]])

if PORADI and os.path.exists(PORADI):
    pos = {t: i for i, t in enumerate(json.load(open(PORADI)))}
    o = sorted(range(len(trips)), key=lambda i: (pos.get(TIDS[i], 1 << 30), i)); trips = [trips[i] for i in o]; TIDS = [TIDS[i] for i in o]
elif PORADI: json.dump(TIDS, open(PORADI, 'w'))
# kompaktní časy: příjezd (s od začátku) a pobyt; pobyt většinou 0
for t in trips:
    t[4] = [v // 30 for v in t[4]]  # po 30 s (data jsou v celých minutách)
    t[5] = [v // 30 for v in t[5]] if any(t[5]) else 0

cal = {c['service_id']: c for c in G['C']}
ex = collections.defaultdict(lambda: [[], []])
for c in G['CD']: ex[c['service_id']][0 if c['exception_type'] == '1' else 1].append(int(c['date']))
services = []
for s in SV:
    c = cal.get(s)
    days = ''.join(c[d] for d in ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')) if c else '0000000'
    services.append([days, int(c['start_date']) if c else 0, int(c['end_date']) if c else 0, sorted(ex[s][0]), sorted(ex[s][1])])

# trolejové vedení: sloučí hrany do souvislých čar
wl = [[round(u[0], 1), round(u[1], 1), round(v[0], 1), round(v[1], 1)] for u, v in wire]
out = {
    'src': 'CIS JŘ (GTFS tangero/jizdni-rady-czech-republic): MHD DSZO a regionální linky z autobusového nádraží',
    'routes': [[r['route_short_name'], 1 if r['route_type'] == '11' else 0, r['route_long_name'], AGS(r)] for r in routes],
    'stops': stopList,
    'plat': [[round(OP[oi][0][0], 1), round(OP[oi][0][1], 1), SI[s], OP[oi][2], OP[oi][3], round(dx, 3), round(dz, 3)] for oi, (s, dx, dz) in platOut.items() if s in SI],
    'pat': patList, 'trips': trips, 'svc': services, 'wire': [c for w in wl for c in w],
}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
nl = sum(1 for v in legs.values() if v is None)
print(f"nástupiště OSM přiřazená {len(best)}, použitá {len(platOut)}; zastávky s nástupištěm {sum(1 for s in SI if PLAT.get(s))}/{len(SI)}")
print(f"linky {len(routes)}, zastávky v modelu {len(stopList)}, vzory {len(patList)}, spoje {len(trips)}, úseky {len(legs)} (bez cesty {nl}), trolej {len(wl)} úseků")
