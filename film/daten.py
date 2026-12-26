"""Projiziert Laender/Staaten und Reisen fuer Film und Website (Kegelprojektion, Einheit: 1 = 1000 km).

w.json: world-atlas 50m (Natural Earth), us.json: us-atlas 10m (US Census). Schreibt {ART}.json fuer karte.py und site/karte.json."""
import json, math, os
HIER = os.path.dirname(os.path.abspath(__file__)); SITE = HIER + '/../site/'
from collections import Counter
def topo(d, name):
    sx, sy = d['transform']['scale']; tx, ty = d['transform']['translate']; arcs = []
    for a in d['arcs']:
        x = y = 0; o = []
        for dx, dy in a: x += dx; y += dy; o.append((x*sx + tx, y*sy + ty))
        arcs.append(o)
    def ring(r):
        p = []
        for i in r: q = arcs[i] if i >= 0 else arcs[~i][::-1]; p += q if not p else q[1:]
        return p
    out = {}
    for g in d['objects'][name]['geometries']:
        ps = g.get('arcs', []); ps = [ps] if g['type'] == 'Polygon' else ps
        out[str(g.get('id'))] = [[ring(r) for r in p] for p in ps]
    return out
R = 6.371; f1, f2, f0, l0 = map(math.radians, (25, 48, 39, -96))
n = (math.sin(f1) + math.sin(f2))/2; C = math.cos(f1)**2 + 2*n*math.sin(f1); r0 = R*math.sqrt(C - 2*n*math.sin(f0))/n
def P(lon, lat):
    r = R*math.sqrt(max(0, C - 2*n*math.sin(math.radians(lat))))/n; t = n*(math.radians(lon) - l0); return round(r*math.sin(t), 4), round(r0 - r*math.cos(t), 4)
def flaeche(p): return abs(sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(p, p[1:] + p[:1])))/2
def duenn(p, e):
    o = [p[0]]
    for q in p[1:]:
        if math.hypot(q[0] - o[-1][0], q[1] - o[-1][1]) > e: o.append(q)
    return o
def glatt(p, wmin=42):                                   # spitze Ecken entfernen, sonst reisst die Fase aus
    p = p[:-1] if p[0] == p[-1] else p[:]
    while True:
        weg = []
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; u = (a[0] - b[0], a[1] - b[1]); v = (c[0] - b[0], c[1] - b[1]); l = math.hypot(*u)*math.hypot(*v)
            if l < 1e-12 or math.degrees(math.acos(max(-1, min(1, (u[0]*v[0] + u[1]*v[1])/l)))) < wmin:
                if not weg or weg[-1] != i - 1: weg.append(i)
        if not weg: return p
        p = [q for i, q in enumerate(p) if i not in set(weg)]
def kappen(p, ymax):                                     # Norden gerade abschneiden (Sutherland-Hodgman)
    o = []
    for a, b in zip(p, p[1:] + p[:1]):
        ia, ib = a[1] <= ymax, b[1] <= ymax
        if ia: o.append(a)
        if ia != ib: t = (ymax - a[1])/(b[1] - a[1]); o.append((a[0] + t*(b[0] - a[0]), ymax))
    return o
def land(polys, e=.016, amin=.004, ymax=2.45, keep=lambda p: True):
    o = []
    for poly in polys:
        rings = []
        for k, r in enumerate(poly):
            if any(x > 0 for x, _ in r): r = [(min(x, -50), y) for x, y in r]
            q = kappen([P(*c) for c in r], ymax)
            if len(q) < 4: continue
            q = glatt(duenn(q, e))
            if len(q) > 5 and flaeche(q) > amin: rings.append(q)
            elif k == 0: break
        if rings and keep(rings[0]): o.append(rings)
    return o
W = topo(json.load(open(HIER + '/w.json')), 'countries'); U = topo(json.load(open(HIER + '/us.json')), 'states')
unten = lambda p: max(y for _, y in p) > -2.9 and min(x for x, _ in p) > -3.6 or min(y for _, y in p) > -2.9
usa = [p for p in land(W['840']) if -2.6 < p[0][0][0] + 0 < 3 and min(y for _, y in p[0]) > -2 and max(x for x, _ in p[0]) < 2.7]
usa = [p for p in usa if min(x for x, _ in p[0]) > -2.5 and max(y for _, y in p[0]) < 1.6]
def reisen(paare): c = Counter(paare); return [[*k, v] for k, v in c.items()]
wm = json.load(open(SITE + 'data.json'))
ort = {**{k: P(v['lon'], v['lat']) for k, v in wm['venues'].items()}, **{k: P(v['lon'], v['lat']) for k, v in wm['camps'].items()}}
seen = {}
for i, g in enumerate(wm['games']):
    for t in g['teams']: seen.setdefault((wm['teams'][t]['camp'][1], g['venue']), i)
json.dump({'laender': {'us': usa, 'ca': land(W['124'], ymax=2.1), 'mx': land(W['484'])}, 'orte': ort, 'stadien': list(wm['venues']),
           'wege': [[a, b, i/len(wm['games'])] for (a, b), i in seen.items() if math.dist(ort[a], ort[b]) > .05]}, open(HIER + '/wm.json', 'w'))
runde = lambda r: [[round(c, 3) for c in p] for p in r]; D = json.load(open(HIER + '/wm.json'))
json.dump({**{k: [runde(p[0]) for p in v] for k, v in D['laender'].items()}, **({'grenzen': [runde(g) for g in D['grenzen']]} if 'grenzen' in D else {})}, open(SITE + 'karte.json', 'w'), separators=(',', ':'))
print('wm.json:', len(D['wege']), 'Wege')
