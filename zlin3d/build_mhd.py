"""Jízdní řády MHD Zlín (DSZO) -> zlin_mhd.json pro 3D model.

Vstup: GTFS z repozitáře tangero/jizdni-rady-czech-republic (data CIS JŘ),
       vyfiltrovaný na dopravce DSZO (agency AG_52) do dszo.json
       (klíče R=routes, T=trips, st=stop_times, S=stops, C=calendar, CD=calendar_dates),
       a silniční síť ze zlin.json.
GTFS neobsahuje tvary tras (shapes.txt), proto se trasa mezi dvěma po sobě jdoucími
zastávkami dopočítá jako nejkratší cesta po silnicích modelu (hlavní silnice mají přednost).

Použití: python3 build_mhd.py dszo.json zlin.json zlin_mhd.json
"""
import sys, json, math, heapq, collections

SRC, ZL, OUT = sys.argv[1:4]
LAT0, LON0 = 49.2263, 17.6670
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def P(lon, lat): return ((lon - LON0) * KX, -(lat - LAT0) * KY)

G = json.load(open(SRC, encoding='utf-8'))
Z = json.load(open(ZL, encoding='utf-8'))

# --- silniční graf -------------------------------------------------------
COST = {'primary': 1.0, 'secondary': 1.0, 'tertiary': 1.05, 'unclassified': 1.25, 'residential': 1.35,
        'unknown': 1.6, 'service': 2.6, 'living_street': 2.0}
nid = {}; XY = []; adj = collections.defaultdict(list); EDGES = []
def node(p):
    k = (round(p[0], 1), round(p[1], 1))
    if k not in nid: nid[k] = len(XY); XY.append(k)
    return nid[k]
for cl, w, name, l in Z['r']:
    if cl not in COST: continue
    pts = [(l[j], l[j + 1]) for j in range(0, len(l), 2)]
    for a, b in zip(pts, pts[1:]):
        A, B = node(a), node(b); L = math.dist(a, b)
        if L < .01: continue
        adj[A].append((B, L * COST[cl])); adj[B].append((A, L * COST[cl])); EDGES.append((A, B, cl, w))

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
stops = {}; SN = {}
for sid, s in G['S'].items():
    x, z = P(float(s['stop_lon']), float(s['stop_lat']))
    if not (-3200 < x < 3200 and -2900 < z < 2900): continue
    b = snap(x, z)
    if not b: continue
    _, ei, t, px, pz, d = b
    A, B, cl, _ = EDGES[ei]
    k = len(XY); XY.append((round(px, 1), round(pz, 1)))
    LA = math.dist(XY[A], (px, pz)); LB = math.dist(XY[B], (px, pz)); f = COST[cl]
    adj[k] += [(A, LA * f), (B, LB * f)]; adj[A].append((k, LA * f)); adj[B].append((k, LB * f))
    stops[sid] = k; SN[sid] = (s['stop_name'], ei, t)
# zastávky na téže hraně spojí přímá hrana
byE = collections.defaultdict(list)
for sid, (_, ei, t) in SN.items(): byE[ei].append(sid)
for ei, l in byE.items():
    A, B, cl, _ = EDGES[ei]; L = math.dist(XY[A], XY[B])
    for i in range(len(l)):
        for j in range(i + 1, len(l)):
            a, b = stops[l[i]], stops[l[j]]; d = abs(SN[l[i]][2] - SN[l[j]][2]) * L * COST[cl]
            adj[a].append((b, d)); adj[b].append((a, d))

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
def leg(a, b):
    if (a, b) in legs: return legs[(a, b)]
    A, B = stops[a], stops[b]; straight = math.dist(XY[A], XY[B])
    p = dijkstra(A, B, straight * 4 + 800)
    if p:
        pts = [XY[i] for i in p]; L = sum(math.dist(u, v) for u, v in zip(pts, pts[1:]))
        if L > straight * 3.5 + 400: p = None  # nesmyslná objížďka (chybí silnice v datech)
    legs[(a, b)] = [XY[i] for i in p] if p else None
    return legs[(a, b)]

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

patterns = {}; patList = []; trips = []; wire = set()
for tid, st in G['st'].items():
    st.sort(); trip = G['T'][tid]; ri = RI[trip['route_id']]; trolley = routes[ri]['route_type'] == '11'
    seq = [s[1] for s in st]
    if not any(s in stops for s in seq): continue
    key = tuple(seq)
    if key not in patterns:
        # polyline přes všechny zastávky v modelu; úseky mimo model / bez silnice = None
        segs = []
        for a, b in zip(seq, seq[1:]):
            segs.append(leg(a, b) if a in stops and b in stops else None)
        line = []; cum = []; stopAt = []; L = 0; hid = []
        for k, s in enumerate(seq):
            if s in stops:
                p = XY[stops[s]]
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
        patterns[key] = len(patList)
        patList.append({'s': [SI.get(s, -1) for s in seq], 'd': stopAt, 'l': [c for q in line for c in (round(q[0], 1), round(q[1], 1))], 'v': [1 if sg else 0 for sg in segs], 'e': G['S'][seq[-1]]['stop_name']})
        if trolley:
            for sg in segs:
                if sg:
                    for u, v in zip(sg, sg[1:]): wire.add((min(u, v), max(u, v)))
    t0 = sec(st[0][3])
    trips.append([patterns[key], ri, SVI[trip['service_id']], t0, [sec(s[2]) - t0 for s in st], [sec(s[3]) - sec(s[2]) for s in st]])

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
    'src': 'CIS JŘ (GTFS tangero/jizdni-rady-czech-republic), dopravce DSZO',
    'routes': [[r['route_short_name'], 1 if r['route_type'] == '11' else 0, r['route_long_name']] for r in routes],
    'stops': stopList,
    'pat': patList, 'trips': trips, 'svc': services, 'wire': [c for w in wl for c in w],
}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
nl = sum(1 for v in legs.values() if v is None)
print(f"linky {len(routes)}, zastávky v modelu {len(stopList)}, vzory {len(patList)}, spoje {len(trips)}, úseky {len(legs)} (bez cesty {nl}), trolej {len(wl)} úseků")
