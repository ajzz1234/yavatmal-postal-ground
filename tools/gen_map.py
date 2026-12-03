"""Builds src/mapdata.js from the OpenStreetMap extract in tools/data/.

    python -I tools/gen_map.py

Game coordinates (metres): x = west (the renderer mirrors the final image, so the player sees a true map and
drives on the left), z = north. Origin: the middle of the Postal Ground. Headings are atan2(x, z).
Map data (c) OpenStreetMap contributors, ODbL 1.0. Landmark positions the extract does not carry were measured
by eye from public map views and photos.
"""
import json, math, random, pathlib

HERE = pathlib.Path(__file__).resolve().parent
OSM = json.loads((HERE / 'data' / 'osm_yavatmal.json').read_text(encoding='utf-8'))
LAT0, LON0 = 20.3944, 78.1291


def P(east, north):
    return (-east, north)


def ll(lat, lon):
    return P((lon - LON0) * 111320 * math.cos(math.radians(LAT0)), (lat - LAT0) * 110574)


def polyE(*pts):
    return [P(e, n) for e, n in pts]


# ---------------------------------------------------------------- the driving loop
# Centre lines (east, north) of the real roads, half way between the two carriageways; third value: corner radius.
ROUTE = [
    (-174, -466, 0), (-176, -420, 0), (-177, -340, 0), (-175, -240, 0), (-166, -160, 0),
    (-146, -54, 24),                                   # B. N. Rau square
    (-115, -58, 0), (-88, -66, 0), (-42, -93, 0),
    (21, -131, 17),                                    # Tiranga chowk
    (62, -43, 0),                                      # B. C. Mor Marg
    (112, 60, 18),                                     # north-east corner of the ground
    (42, 76, 0), (-2, 84, 0), (-18, 87, 0),
    (-57, 95, 22),                                     # Head Post Office corner
    (-41, 163, 0), (-13, 234, 0), (24, 306, 0),
    (74, 372, 24),                                     # State Bank chowk
    (110, 358, 0), (150, 342, 0), (220, 315, 0), (300, 288, 0), (365, 264, 0), (415, 234, 40),
    (455, 211, 22), (472, 184, 22), (462, 146, 0), (440, 92, 0), (424, 45, 0), (418, -9, 0),
    (409, -100, 0), (401, -182, 0), (394, -260, 0), (390, -340, 0), (389, -375, 0),
    (396, -398, 0), (398, -413, 0), (394, -428, 0), (386, -448, 0),
    (383, -482, 26),                                   # onto the Nagpur - Tuljapur highway
    (326, -481, 0), (276, -477, 0), (200, -483, 0), (100, -492, 0), (0, -503, 0), (-60, -510, 0),
    (-125, -517, 0), (-170, -521, 24),                 # Sanvidhan square
]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def fillet(pts):
    out = []
    n = len(pts)
    for i in range(n):
        p, r = pts[i]
        a = pts[i - 1][0]
        b = pts[(i + 1) % n][0]
        if r <= 0:
            out.append(p)
            continue
        u = ((a[0] - p[0]) / dist(a, p), (a[1] - p[1]) / dist(a, p))
        v = ((b[0] - p[0]) / dist(b, p), (b[1] - p[1]) / dist(b, p))
        ang = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1])))
        if ang > math.pi - 0.05:
            out.append(p)
            continue
        t = r / math.tan(ang / 2)
        t = min(t, 0.48 * dist(a, p), 0.48 * dist(b, p))
        r2 = t * math.tan(ang / 2)
        s = (p[0] + u[0] * t, p[1] + u[1] * t)
        e = (p[0] + v[0] * t, p[1] + v[1] * t)
        bis = (u[0] + v[0], u[1] + v[1])
        bl = math.hypot(*bis)
        c = (p[0] + bis[0] / bl * r2 / math.sin(ang / 2), p[1] + bis[1] / bl * r2 / math.sin(ang / 2))
        a0 = math.atan2(s[1] - c[1], s[0] - c[0])
        a1 = math.atan2(e[1] - c[1], e[0] - c[0])
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        k = max(3, int(abs(d) * r2 / 1.0))
        for j in range(k + 1):
            q = a0 + d * j / k
            out.append((c[0] + r2 * math.cos(q), c[1] + r2 * math.sin(q)))
    return out


def resample_closed(pts, step):
    seg = [dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    L = sum(seg)
    n = int(round(L / step))
    ds = L / n
    out, i, acc = [], 0, 0.0
    for k in range(n):
        s = k * ds
        while acc + seg[i] < s - 1e-9:
            acc += seg[i]
            i += 1
        t = (s - acc) / seg[i] if seg[i] > 0 else 0
        a, b = pts[i], pts[(i + 1) % len(pts)]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out, L


poly = fillet([(P(e, n), r) for e, n, r in ROUTE])
fine, _ = resample_closed(poly, 0.5)
# a light smoothing (4 m either side) removes the kinks at the digitised points
W = 8
fine = [(sum(fine[(i + j) % len(fine)][0] * (W + 1 - abs(j)) for j in range(-W, W + 1)) / (W + 1) ** 2,
         sum(fine[(i + j) % len(fine)][1] * (W + 1 - abs(j)) for j in range(-W, W + 1)) / (W + 1) ** 2) for i in range(len(fine))]
route, L = resample_closed(fine, 2.0)
N = len(route)
DS = L / N
heading = []
for i in range(N):
    a, b = route[i - 1], route[(i + 1) % N]
    th = math.atan2(b[0] - a[0], b[1] - a[1])
    if heading:
        th = heading[-1] + (th - heading[-1] + math.pi) % (2 * math.pi) - math.pi
    heading.append(th)
TURN = heading[-1] + (heading[0] - heading[-1] + math.pi) % (2 * math.pi) - math.pi - heading[0]


def nearest_s(p):
    i = min(range(N), key=lambda k: (route[k][0] - p[0]) ** 2 + (route[k][1] - p[1]) ** 2)
    th = heading[i]
    dx, dz = p[0] - route[i][0], p[1] - route[i][1]
    return i * DS + dx * math.sin(th) + dz * math.cos(th), dx * math.cos(th) - dz * math.sin(th), math.hypot(dx, dz)


class Grid:
    def __init__(self, c=24.0):
        self.c, self.g = c, {}

    def add(self, x0, z0, x1, z1, item):
        for i in range(int(math.floor(x0 / self.c)), int(math.floor(x1 / self.c)) + 1):
            for j in range(int(math.floor(z0 / self.c)), int(math.floor(z1 / self.c)) + 1):
                self.g.setdefault((i, j), []).append(item)

    def query(self, x0, z0, x1, z1):
        seen = {}
        for i in range(int(math.floor(x0 / self.c)), int(math.floor(x1 / self.c)) + 1):
            for j in range(int(math.floor(z0 / self.c)), int(math.floor(z1 / self.c)) + 1):
                for it in self.g.get((i, j), ()):
                    seen[id(it)] = it
        return seen.values()


rgrid = Grid()
for i in range(N):
    x, z = route[i]
    rgrid.add(x, z, x, z, (x, z, i))


def route_dist(p, reach=40.0):
    best = reach
    for x, z, _ in rgrid.query(p[0] - reach, p[1] - reach, p[0] + reach, p[1] + reach):
        d = math.hypot(x - p[0], z - p[1])
        if d < best:
            best = d
    return best


def seg_dist(p, a, b):
    vx, vz = b[0] - a[0], b[1] - a[1]
    l2 = vx * vx + vz * vz
    t = 0 if l2 == 0 else max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vz) / l2))
    return math.hypot(p[0] - a[0] - vx * t, p[1] - a[1] - vz * t)


# ---------------------------------------------------------------- roads
XMIN, XMAX, ZMIN, ZMAX = -980, 720, -1020, 860      # game metres: the part of town that gets built
HALF = {'primary': 6.4, 'primary_link': 4.0, 'secondary': 5.4, 'tertiary': 4.4, 'tertiary_link': 3.4,
        'unclassified': 3.8, 'residential': 2.5, 'service': 1.7, 'track': 1.6}
KIND = {'primary': 0, 'primary_link': 0, 'secondary': 0, 'tertiary': 1, 'tertiary_link': 1, 'unclassified': 1,
        'residential': 2, 'service': 3, 'track': 3}
roads, segs = [], []
sgrid = Grid()

# Pieces of the OpenStreetMap road net that Google Maps does not draw. The game has to follow the Google Maps layout, so they are left
# out. Found by laying the extract over Google Maps tiles (zoom 18, the whole built-up area) and looking for road colour within 3.4 m
# along every 10 m of every way; each entry is one 10 m piece [x0, z0, x1, z1] in game metres (tools/data/not_on_google.json).
GONE = json.loads((HERE / 'data' / 'not_on_google.json').read_text(encoding='utf-8'))
ggrid = Grid(16.0)
for g in GONE:
    ggrid.add(min(g[0], g[2]) - 4, min(g[1], g[3]) - 4, max(g[0], g[2]) + 4, max(g[1], g[3]) + 4, tuple(g))


def not_on_google(q0, q1):
    m = ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2)
    ux, uz = q1[0] - q0[0], q1[1] - q0[1]
    ul = math.hypot(ux, uz) or 1.0
    for g in ggrid.query(m[0] - 4, m[1] - 4, m[0] + 4, m[1] + 4):
        vx, vz = g[2] - g[0], g[3] - g[1]
        vl = math.hypot(vx, vz) or 1.0
        if seg_dist(m, (g[0], g[1]), (g[2], g[3])) < 3.0 and abs(ux * vx + uz * vz) / (ul * vl) > 0.7:
            return True
    return False


for e in OSM['elements']:
    t = e.get('tags', {})
    hw = t.get('highway')
    if e['type'] != 'way' or hw not in HALF:
        continue
    pts = [ll(g['lat'], g['lon']) for g in e['geometry']]
    half = HALF[hw] * (0.76 if t.get('oneway') == 'yes' else 1.0)
    run = []

    def flush():
        global run
        if len(run) > 1:
            roads.append((half, KIND[hw], run))
        run = []

    for a, b in zip(pts, pts[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if not (XMIN - 60 < m[0] < XMAX + 60 and ZMIN - 60 < m[1] < ZMAX + 60):
            flush()
            continue
        # cut into short pieces and drop the ones the driving loop already covers
        l = dist(a, b)
        k = max(1, int(math.ceil(l / 8)))
        for j in range(k):
            q0 = (a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k)
            q1 = (a[0] + (b[0] - a[0]) * (j + 1) / k, a[1] + (b[1] - a[1]) * (j + 1) / k)
            covered = False
            if route_dist(q0) < 10.5 and route_dist(q1) < 10.5:
                s, _, _ = nearest_s(((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2))
                th = heading[int(s / DS) % N]
                dth = math.atan2(q1[0] - q0[0], q1[1] - q0[1]) - th
                covered = abs(math.cos(dth)) > 0.86
            if covered or not_on_google(q0, q1):
                flush()
                continue
            if not run:
                run = [q0]
            run.append(q1)
            sg = (q0, q1, half)
            segs.append(sg)
            sgrid.add(min(q0[0], q1[0]) - half, min(q0[1], q1[1]) - half, max(q0[0], q1[0]) + half, max(q0[1], q1[1]) + half, sg)
    flush()


def road_clear(p, margin):
    for a, b, h in sgrid.query(p[0] - margin - 8, p[1] - margin - 8, p[0] + margin + 8, p[1] + margin + 8):
        if seg_dist(p, a, b) < h + margin:
            return False
    return True


# ---------------------------------------------------------------- areas
# ground: 0 bare soil, 1 black playing field, 2 paver walk, 3 lawn, 4 fields, 5 water, 6 paved yard, 7 running track,
#         8 swimming pool, 9 scrub / trees
areas = []
GROUND_OUT = polyE((-42, 68), (-8, 69), (46, 63), (70, 52), (80, 38), (74, 20), (62, -10), (46, -46), (32, -74),
                   (18, -87), (0, -90), (-24, -82), (-42, -72), (-56, -58), (-61, -40), (-55, -4), (-48, 40))


def shrink(poly_, m):
    cx = sum(p[0] for p in poly_) / len(poly_)
    cz = sum(p[1] for p in poly_) / len(poly_)
    out = []
    for x, z in poly_:
        d = math.hypot(x - cx, z - cz)
        out.append((x + (cx - x) * m / d, z + (cz - z) * m / d))
    return out


areas.append((2, GROUND_OUT))
FIELD = shrink(GROUND_OUT, 8.0)
areas.append((1, FIELD))


def rect_pts(e, n, w, h, a=0.0):
    c, s = math.cos(a), math.sin(a)
    return [P(e + c * x - s * y, n + s * x + c * y) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


COLLECTOR = polyE((-398, 3), (-380, 128), (-136, 90), (-158, -26), (-175, -36))
COURT = polyE((-190, 108), (-128, 106), (-78, 104), (-52, 168), (-70, 205), (-196, 188))
HOSPITAL = polyE((78, -44), (112, 28), (128, 44), (236, 18), (222, -58), (150, -92), (66, -82))
SHIVTIRTH = polyE((-292, -304), (-188, -304), (-188, -420), (-292, -420))
BUSYARD = polyE((-150, -533), (-28, -524), (-22, -606), (-142, -618))
FARM = polyE((-78, -300), (130, -318), (112, -400), (60, -462), (-80, -474))
POLICE = polyE((-548, -292), (-398, -296), (-406, -486), (-552, -492))
AZAD = polyE((315, -232), (378, -238), (370, -318), (306, -300))
CITYPARK = polyE((300, -70), (374, -66), (368, -196), (288, -180))
GARDEN = polyE((-120, -30), (-90, -38), (-80, -50), (-124, -48))
POSTYARD = polyE((-96, 88), (-50, 84), (-52, 62), (-60, 14), (-76, -44), (-130, -38), (-112, 40), (-104, 86))
SEMIYARD = polyE((-186, 76), (-136, 74), (-150, 8), (-192, 14))
PARKING_W = polyE((-66, 22), (-57, 24), (-64, -34), (-80, -44))
areas += [(6, COLLECTOR), (6, COURT), (6, HOSPITAL), (3, SHIVTIRTH), (6, BUSYARD), (4, FARM), (7, POLICE), (0, AZAD),
          (3, CITYPARK), (3, GARDEN), (6, POSTYARD), (6, SEMIYARD), (6, PARKING_W)]
areas.append((8, rect_pts(352, -112, 17, 34, 0.05)))
areas.append((3, rect_pts(-475, -392, 70, 130, -0.04)))
for e in OSM['elements']:
    t = e.get('tags', {})
    if e['type'] != 'way' or 'geometry' not in e or e.get('id') == 462662167:
        continue
    typ = None
    if t.get('natural') == 'water':
        typ = 5
    elif t.get('leisure') in ('park', 'garden', 'pitch'):
        typ = 3
    elif t.get('landuse') in ('farmland', 'recreation_ground'):
        typ = 4
    elif t.get('amenity') in ('school', 'college', 'hospital') and 'building' not in t:
        typ = 6
    if typ is None:
        continue
    pts = [ll(g['lat'], g['lon']) for g in e['geometry']][:-1]
    if len(pts) < 3:
        continue
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    if not (XMIN < cx < XMAX and ZMIN < cz < ZMAX):
        continue
    if any(math.hypot(cx - sum(p[0] for p in q) / len(q), cz - sum(p[1] for p in q) / len(q)) < 90 for _, q in areas):
        continue
    areas.append((typ, pts))


def inside(p, poly_):
    x, z = p
    c = False
    for i in range(len(poly_)):
        a, b = poly_[i], poly_[i - 1]
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


KEEPOUT = [q for _, q in areas]
# no houses between the Postal Ground and the streets around it (stalls and trees stand there)
_a, _b = int(nearest_s(P(-146, -62))[0] / DS), int(nearest_s(P(-52, 97))[0] / DS)
APRON = [route[i] for i in range(_a, _b + 1, 3)] + polyE((-62, 60), (-62, -30), (-80, -52), (-125, -52))


def in_keepout(p):
    return inside(p, APRON) or any(inside(p, q) for q in KEEPOUT)


# ---------------------------------------------------------------- landmarks (position, direction the front faces)
def facing(e, n, te, tn):
    p, t = P(e, n), P(te, tn)
    return [p[0], p[1], math.atan2(t[0] - p[0], t[1] - p[1])]


LM = {
    'gate':       facing(19, 73.5, 22, 96),       # "Samata Maidan" entrance, north side
    'arch':       facing(66, 14, 90, 4),          # cream ceremonial arch on B. C. Mor Marg
    'stands':     facing(-20, -73, 0, 0),         # stepped gallery, south end
    'postoffice': facing(-72, 72, -70, 96),
    'postsup':    facing(-73, 36, -40, 34),
    'bsnl':       facing(-101, 62, -130, 66),
    'collgate':   facing(-146, 24, -118, 18),
    'collector':  facing(-232, 44, -150, 26),
    'collector2': facing(-300, 4, -296, -40),
    'collector3': facing(-345, 80, -340, 140),
    'semi':       facing(-164, 42, -130, 38),
    'court':      facing(-118, 128, -112, 96),
    'court2':     facing(-150, 165, -150, 100),
    'hospital':   facing(116, -8, 80, 8),
    'hospital2':  facing(160, 8, 160, 80),
    'hospital3':  facing(180, -46, 120, -40),
    'hospital4':  facing(104, -62, 74, -48),
    'shivaji':    facing(-218, -352, -170, -348),
    'shivhall':   facing(-262, -388, -218, -360),
    'sanvidhan':  facing(-196, -490, -168, -515),
    'busstand':   facing(-88, -590, -88, -520),
    'police':     facing(358, -452, 390, -452),
    'rotary':     facing(380, -411, 380, -380),
    'dccbank':    facing(346, -392, 390, -392),
    'temple':     facing(214, -176, 190, -220),
    'masjid':     facing(505, -392, 505, -420),
    'balaji':     facing(712, -222, 712, -250),
    'sbi':        facing(104, 392, 90, 360),
    'garden':     facing(-103, -41, -140, -55),
}
# footprints the procedural houses must stay out of
for k, w, d in (('postoffice', 34, 16), ('postsup', 30, 14), ('bsnl', 24, 18), ('semi', 40, 40), ('court', 52, 20), ('court2', 56, 22),
                ('police', 30, 18), ('dccbank', 24, 16), ('temple', 20, 20), ('masjid', 26, 24), ('balaji', 18, 18), ('sbi', 26, 18),
                ('rotary', 14, 14), ('sanvidhan', 16, 16)):
    x, z, a = LM[k]
    f, r = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    KEEPOUT.append([(x + r[0] * i * w / 2 + f[0] * j * d / 2, z + r[1] * i * w / 2 + f[1] * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


# ---------------------------------------------------------------- buildings
rng = random.Random(445001)
bgrid = Grid()
buildings = []      # [x, z, front angle, width, depth, floors, kind, colour, seed]


def corners(x, z, a, w, d):
    f, r = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    return [(x + r[0] * i * w / 2 + f[0] * j * d / 2, z + r[1] * i * w / 2 + f[1] * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def overlap(A, B):
    for poly_ in (A, B):
        for i in range(4):
            ex, ez = poly_[(i + 1) % 4][0] - poly_[i][0], poly_[(i + 1) % 4][1] - poly_[i][1]
            nx, nz = -ez, ex
            a = [p[0] * nx + p[1] * nz for p in A]
            b = [p[0] * nx + p[1] * nz for p in B]
            if max(a) <= min(b) or max(b) <= min(a):
                return False
    return True


def samples(c, step=3.0):
    A, B, C, D = c
    w, d = dist(A, B), dist(B, C)
    nu, nv = max(1, int(math.ceil(w / step))), max(1, int(math.ceil(d / step)))
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = i / nu, j / nv
            yield (A[0] + (B[0] - A[0]) * u + (D[0] - A[0]) * v, A[1] + (B[1] - A[1]) * u + (D[1] - A[1]) * v)


def free(c, roadm=0.5, route_min=11.3):
    xs, zs = [p[0] for p in c], [p[1] for p in c]
    for o in bgrid.query(min(xs) - 1, min(zs) - 1, max(xs) + 1, max(zs) + 1):
        if overlap(c, o[0]):
            return False
    for p in samples(c):
        if route_dist(p, route_min + 1) < route_min or not road_clear(p, roadm) or in_keepout(p):
            return False
    return True


FAR = 330.0      # nothing is built further than this from the loop (haze hides it)


def put(x, z, a, w, d, floors, kind, col, force=False, **kw):
    if not force and route_dist((x, z), FAR) >= FAR:
        return False
    c = corners(x, z, a, w, d)
    if not force and not free(c, **kw):
        return False
    item = (c, len(buildings))
    xs, zs = [p[0] for p in c], [p[1] for p in c]
    bgrid.add(min(xs), min(zs), max(xs), max(zs), item)
    buildings.append([x, z, a, w, d, floors, kind, col, rng.random()])
    return True


# ---------------------------------------------------------------- real shops and hotels
# (key, east, north: the position shown on public maps; width, depth, floors). Each is turned to face its nearest street and
# set back from it; the houses then grow around them.
SHOPS = [
    ('westend', 43, 288, 26, 15, 4), ('digital', 27, 247, 15, 10, 3), ('jockey', 36, 268, 6, 7, 2), ('mistore', 11, 383, 8, 8, 2),
    ('stepin', 4, 466, 12, 10, 2), ('smart', 82, -211, 24, 14, 3), ('tanishq', 149, -227, 13, 10, 2), ('titan', 49, -166, 9, 8, 2),
    ('citygirl', 26, -136, 8, 7, 2), ('hotgrill', 19, -86, 8, 5, 1), ('frullato', 63, -79, 8, 7, 2), ('gulmohar', 112, 90, 12, 10, 3),
    ('foodezzz', 116, 105, 8, 7, 1), ('chaisutta', -26, -108, 7, 6, 1), ('bob', -66, -90, 12, 9, 3), ('simply', -170, -135, 8, 7, 1),
    ('boho', -153, -166, 9, 8, 2), ('palash', -186, -126, 16, 12, 3), ('maadurga', 185, -291, 10, 8, 2), ('sonali', 235, -419, 13, 10, 3),
    ('shamandas', 113, -468, 14, 10, 3), ('hardev', 247, -462, 10, 9, 2), ('akash', 430, -63, 14, 10, 3), ('rkmens', 417, -47, 8, 8, 2),
    ('unique', 424, -14, 9, 8, 2), ('footwear', 405, -102, 9, 8, 2), ('selection', 393, -231, 8, 8, 2), ('looks', 411, -216, 8, 8, 2),
    ('sanskruti', 433, -181, 9, 9, 2), ('sagar', 446, -184, 9, 8, 2), ('bora', 463, -128, 10, 9, 2), ('suraj', 477, -258, 12, 10, 3),
    ('karan', 519, -206, 11, 9, 2), ('cafemor', 509, -222, 8, 8, 2), ('gyansons', -336, -552, 16, 12, 3),
]
street_lines = [(route + [route[0]], 11.4)] + [(p, h + 1.4) for h, k, p in roads if k <= 2]
shops = []


def reserve(c):
    item = (c, -1)
    xs, zs = [p[0] for p in c], [p[1] for p in c]
    bgrid.add(min(xs), min(zs), max(xs), max(zs), item)


def shop_fits(c):
    xs, zs = [p[0] for p in c], [p[1] for p in c]
    for o in bgrid.query(min(xs) - 1, min(zs) - 1, max(xs) + 1, max(zs) + 1):
        if overlap(c, o[0]):
            return False
    return all(route_dist(p, 13) >= 11.0 and road_clear(p, 0.2) for p in samples(c, 2.0))


# Premacha Chaha at Tiranga Chowk: the old building, its footpath, the sunken yard and the neem (src/ville.js buildPremacha); reserved before the
# shops are placed so no generated shop lands on it
reserve(corners(-51.0, -127.5, 1.17, 20, 18))

for key, e, n, w, d, floors in SHOPS:
    pin = P(e, n)
    near = []
    for line, back in street_lines:
        for a, b in zip(line, line[1:]):
            vx, vz = b[0] - a[0], b[1] - a[1]
            l2 = vx * vx + vz * vz
            if l2 == 0:
                continue
            t = max(0, min(1, ((pin[0] - a[0]) * vx + (pin[1] - a[1]) * vz) / l2))
            q = (a[0] + vx * t, a[1] + vz * t)
            dd = dist(q, pin)
            if dd < 70:
                near.append((dd, back, q, (vx / math.sqrt(l2), vz / math.sqrt(l2))))
    # shops front the main road when it is close; Westend Mall (Trends) opens straight onto Dhamangaon Road, never onto a side turning
    if key == 'westend':
        near = [it for it in near if it[1] == 11.4] or near
    near.sort(key=lambda it: (0 if it[1] == 11.4 and it[0] < 48 else 1, it[0]))
    done = False
    for dd, back, q, tan in near[:60]:
        nx, nz = (pin[0] - q[0]), (pin[1] - q[1])
        along = nx * tan[0] + nz * tan[1]
        nx, nz = nx - tan[0] * along, nz - tan[1] * along
        nl = math.hypot(nx, nz)
        if nl < 0.5:
            nx, nz, nl = tan[1], -tan[0], 1.0
        nx, nz = nx / nl, nz / nl
        for slide in (0, 3, -3, 6, -6, 10, -10, 15, -15, 21, -21):
            for extra in (0.0, 1.5, 3.5):
                off = max(min(dd, back + d / 2 + 3.0), back + d / 2) + extra
                x = q[0] + tan[0] * slide + nx * off
                z = q[1] + tan[1] * slide + nz * off
                a = math.atan2(-nx, -nz)
                c = corners(x, z, a, w, d)
                if shop_fits(c):
                    reserve(c)
                    shops.append([key, x, z, a, w, d, floors])
                    done = True
                    break
            if done:
                break
        if done:
            break
    if not done:
        print('no room for', key)
    else:
        moved = math.hypot(shops[-1][1] - pin[0], shops[-1][2] - pin[1])
        if moved > 14:
            print('moved', key, round(moved), 'm')

# the Natraj Music Academy easter egg street (src/oeuf.js, built by hand from Street View): nothing generated there
EGG = (-454.0, -411.4)          # the middle of the hand-built stretch of Tanga Chowk Road (the road itself is generated from OSM)
reserve(corners(EGG[0], -395.5, 0.0, 102, 21))      # north row of shops, deep
reserve(corners(EGG[0], -427.5, 0.0, 102, 21))      # south row

# the Khau Galli food lane behind the Postal Ground steps (built by hand in src/ville.js)
reserve(corners(-12.0, -89.5, 0.0, 80, 34))


# institution blocks first (kind 2: government / hospital)
for k, w, d, fl, col in (('collector', 74, 18, 3, 0), ('collector2', 46, 14, 2, 1), ('collector3', 40, 14, 2, 1),
                         ('hospital', 40, 15, 3, 2), ('hospital2', 52, 15, 3, 2), ('hospital3', 38, 16, 2, 2), ('hospital4', 26, 13, 2, 0)):
    x, z, a = LM[k]
    put(x, z, a, w, d, fl, 2, col, force=True)

# footprints that are in the map data
for e in OSM['elements']:
    t = e.get('tags', {})
    if e['type'] != 'way' or 'building' not in t or 'geometry' not in e:
        continue
    pts = [ll(g['lat'], g['lon']) for g in e['geometry']][:-1]
    if len(pts) < 3:
        continue
    best = None
    for i in range(len(pts)):
        a = math.atan2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        f, r = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        us = [p[0] * r[0] + p[1] * r[1] for p in pts]
        vs = [p[0] * f[0] + p[1] * f[1] for p in pts]
        w, d = max(us) - min(us), max(vs) - min(vs)
        if best is None or w * d < best[0]:
            u, v = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (w * d, r[0] * u + f[0] * v, r[1] * u + f[1] * v, a, w, d)
    _, x, z, a, w, d = best
    if XMIN < x < XMAX and ZMIN < z < ZMAX and w > 3 and d > 3 and free(corners(x, z, a, w, d), 0.0):
        put(x, z, a, w, d, rng.choice((1, 2, 2, 3)), 1, rng.randrange(12), force=True)


def line_up(pts, half, kind, closed=False, step_s=0.6):
    """Plots along both sides of a street."""
    total = sum(dist(a, b) for a, b in zip(pts, pts[1:]))
    if total < 6:
        return

    def at(s):
        for a, b in zip(pts, pts[1:]):
            l = dist(a, b)
            if s <= l:
                t = s / l if l else 0
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), math.atan2(b[0] - a[0], b[1] - a[1])
            s -= l
        a, b = pts[-2], pts[-1]
        return b, math.atan2(b[0] - a[0], b[1] - a[1])

    for side in (-1, 1):
        s = rng.uniform(0, 4)
        while s < total - 3:
            main = kind <= 1
            w = rng.uniform(7, 15) if main else rng.uniform(6, 12)
            d = rng.uniform(8, 13) if main else rng.uniform(6.5, 11)
            q, th = at(min(total, s + w / 2))
            n = (math.cos(th) * side, -math.sin(th) * side)
            set_ = half + (rng.uniform(1.6, 3.0) if main else rng.uniform(0.8, 2.4))
            x, z = q[0] + n[0] * (set_ + d / 2), q[1] + n[1] * (set_ + d / 2)
            if not (XMIN < x < XMAX and ZMIN < z < ZMAX) or rng.random() < 0.07:
                s += w * 0.7
                continue
            a = math.atan2(-n[0], -n[1])
            floors = rng.choice((2, 2, 3, 3, 4)) if main else rng.choice((1, 1, 2, 2, 2, 3))
            shop = main or rng.random() < 0.12
            ok = False
            for ww, dd in ((w, d), (w * 0.72, d * 0.8)):
                x, z = q[0] + n[0] * (set_ + dd / 2), q[1] + n[1] * (set_ + dd / 2)
                if put(x, z, a, ww, dd, floors, 0 if shop else 1, rng.randrange(12)):
                    ok = True
                    break
            s += (w + rng.uniform(step_s * 0.3, step_s * 3)) if ok else 3.0


# the frontage of the driving loop itself
loop_pts = route + [route[0]]
line_up(loop_pts, 9.8, 0)
for half, kind, pts in sorted(roads, key=lambda r: r[1]):
    if kind <= 2:
        line_up(pts, half, kind)
# back plots: fill the inside of the blocks near the loop
tries = 0
for _ in range(26000):
    i = rng.randrange(N)
    x = route[i][0] + rng.uniform(-170, 170)
    z = route[i][1] + rng.uniform(-170, 170)
    near_ = None
    for a, b, h in sgrid.query(x - 30, z - 30, x + 30, z + 30):
        dd_ = seg_dist((x, z), a, b)
        if near_ is None or dd_ < near_[0]:
            near_ = (dd_, a, b)
    ang = math.atan2(near_[2][0] - near_[1][0], near_[2][1] - near_[1][1]) + math.pi / 2 if near_ else rng.uniform(0, 6.28)
    if put(x, z, ang, rng.uniform(5.5, 11), rng.uniform(5.5, 10), rng.choice((1, 1, 2, 2, 3)), 1, rng.randrange(12), roadm=1.0, route_min=24):
        tries += 1


# ---------------------------------------------------------------- trees
trees = []      # [x, z, type (0 neem, 1 peepal / banyan, 2 gulmohar, 3 coconut, 4 bush), scale]
tgrid = Grid(8)


def tree(x, z, typ, sc, gap=3.2, check=True):
    if check:
        if route_dist((x, z), 14) < 10.2 or not road_clear((x, z), 0.6):
            return False
        for o in bgrid.query(x - 1, z - 1, x + 1, z + 1):
            if inside((x, z), o[0]):
                return False
    for tx, tz in tgrid.query(x - gap, z - gap, x + gap, z + gap):
        if math.hypot(tx - x, tz - z) < gap:
            return False
    tgrid.add(x, z, x, z, (x, z))
    trees.append([x, z, typ, sc])
    return True


# roadside trees along the loop
for i in range(0, N, 3):
    for side in (-1, 1):
        if rng.random() < 0.42:
            th = heading[i]
            d = side * rng.uniform(10.3, 11.6)
            tree(route[i][0] + math.cos(th) * d, route[i][1] - math.sin(th) * d, rng.choice((0, 0, 0, 1, 2)), rng.uniform(0.75, 1.2), 6.5)


def scatter(poly_, n, types, sc, gap=5.0, edge=False):
    xs, zs = [p[0] for p in poly_], [p[1] for p in poly_]
    got = 0
    for _ in range(n * 12):
        if got >= n:
            break
        if edge:
            i = rng.randrange(len(poly_))
            a, b = poly_[i - 1], poly_[i]
            t = rng.random()
            x, z = a[0] + (b[0] - a[0]) * t + rng.uniform(-2.5, 2.5), a[1] + (b[1] - a[1]) * t + rng.uniform(-2.5, 2.5)
        else:
            x, z = rng.uniform(min(xs), max(xs)), rng.uniform(min(zs), max(zs))
            if not inside((x, z), poly_):
                continue
        if tree(x, z, rng.choice(types), rng.uniform(*sc), gap):
            got += 1


for xz in ((-44, 66), (-30, 66.5), (-4, 66), (40, 61), (52, 58), (74, 44), (76, 30), (66, 4), (56, -20), (50, -34), (22, -79),
           (-50, -48), (-57, -22), (-51, 16), (-47, 34)):
    x, z = P(*xz)
    tree(x, z, rng.choice((0, 0, 1)), rng.uniform(0.9, 1.35), 5, check=False)
scatter(COLLECTOR, 150, (0, 0, 1, 2), (0.8, 1.3), 6)
scatter(COURT, 40, (0, 1, 2), (0.7, 1.2), 5)
scatter(HOSPITAL, 40, (0, 0, 1), (0.8, 1.2), 5)
scatter(POSTYARD, 16, (0, 1), (0.8, 1.2), 6)
scatter(SEMIYARD, 14, (0, 2), (0.6, 1.0), 5, True)
scatter(GARDEN, 16, (2, 4, 4), (0.5, 0.9), 3)
scatter(SHIVTIRTH, 60, (0, 0, 2, 4), (0.6, 1.1), 5, True)
scatter(BUSYARD, 14, (0, 1), (0.8, 1.2), 7, True)
scatter(FARM, 80, (0, 0, 3), (0.7, 1.2), 5, True)
scatter(FARM, 90, (4,), (0.35, 0.7), 4)
scatter(POLICE, 60, (0, 1), (0.8, 1.2), 6, True)
scatter(AZAD, 22, (0, 1), (0.8, 1.2), 6, True)
scatter(CITYPARK, 90, (0, 1, 2, 3, 4), (0.7, 1.2), 4)
scatter(polyE((-300, -80), (-185, -90), (-190, -290), (-318, -300)), 190, (0, 0, 1, 4), (0.8, 1.35), 4.5)       # the wooded plot west of SH 237
scatter(polyE((140, -150), (300, -190), (300, -250), (150, -250)), 40, (0, 1, 3), (0.8, 1.2), 5)
for typ, q in areas[18:]:
    if typ in (3, 4, 6):
        scatter(q, 18, (0, 1, 2), (0.7, 1.2), 7, True)
# gaps between houses all over town
placed = 0
for _ in range(60000):
    if placed > 1500:
        break
    i = rng.randrange(N)
    x = route[i][0] + rng.uniform(-260, 260)
    z = route[i][1] + rng.uniform(-260, 260)
    if not in_keepout((x, z)) and tree(x, z, rng.choice((0, 0, 0, 1, 2, 3, 4)), rng.uniform(0.6, 1.15), 5.5):
        placed += 1
for _ in range(2200):
    x, z = rng.uniform(XMIN, XMAX), rng.uniform(ZMIN, ZMAX)
    if not in_keepout((x, z)) and route_dist((x, z), 380) < 380:
        tree(x, z, rng.choice((0, 0, 1, 2)), rng.uniform(0.8, 1.3), 7)

# ---------------------------------------------------------------- junctions, street names, free width, kerb openings
J = [  # point (east, north), signal, zebra, name
    ((-166, -519), 1, 1, 'Sanvidhan Chowk'),
    ((-146, -57), 1, 1, 'B. N. Rau Chowk'),
    ((20, -128), 0, 1, 'Tiranga Chowk'),
    ((-56, 93), 0, 1, 'Head Post Office'),
    ((75, 370), 1, 1, 'State Bank Chowk'),
    ((418, -10), 0, 1, 'Mahadev Mandir Road'),
    ((390, -411), 1, 0, 'City Police Chowk'),
    ((184, -485), 0, 1, 'Bus Stand Road'),
]
junctions = sorted([[nearest_s(P(*p))[0] % L, sig, zeb, name] for p, sig, zeb, name in J])
STREETS = [  # where each stretch starts (east, north), Marathi, English
    ((-172, -505), 'शिवतीर्थ · धामणगाव रोड', 'Shivtirth · State Highway 237'),
    ((-150, -68), 'बी. एन. राव चौक', 'B. N. Rau Chowk'),
    ((-112, -60), 'समता मैदान (पोस्टल ग्राउंड)', 'Samata Maidan · Postal Ground'),
    ((24, -120), 'बी. सी. मोर मार्ग', 'B. C. Mor Marg · Tiranga Chowk'),
    ((100, 62), 'पोस्ट ऑफिस रोड', 'Post Office Road · Samata Maidan'),
    ((-52, 100), 'धामणगाव रोड', 'Head Post Office · Dhamangaon Road'),
    ((85, 366), 'स्टेट बँक चौक रोड', 'State Bank Chowk Road'),
    ((455, 195), 'इंदिरा गांधी मार्केट रोड', 'Indira Gandhi Market Road'),
    ((390, -360), 'शहर पोलीस स्टेशन', 'City Police Station'),
    ((360, -483), 'नागपूर – तुळजापूर महामार्ग', 'Nagpur – Tuljapur Highway'),
    ((-70, -512), 'संविधान चौक · बस स्थानक', 'Sanvidhan Chowk · ST Bus Stand'),
]
streets = sorted([[nearest_s(P(*p))[0] % L, mr, en] for p, mr, en in STREETS])

walls = []      # closed or open lines the car cannot drive through: (points, closed, height)


def gaps(poly_, step=2.0):
    for i in range(len(poly_)):
        a, b = poly_[i - 1], poly_[i]
        k = max(1, int(dist(a, b) / step))
        for j in range(k):
            yield (a[0] + (b[0] - a[0]) * (j + 0.5) / k, a[1] + (b[1] - a[1]) * (j + 0.5) / k), (
                (a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k), (a[0] + (b[0] - a[0]) * (j + 1) / k, a[1] + (b[1] - a[1]) * (j + 1) / k))


# compound walls: (outline, height, style: 0 cream plaster, 1 maidan wall, 2 railing, 3 stone)
GATES = [LM['gate'], LM['arch'], LM['collgate']]
for q, h, st in ((GROUND_OUT, 1.15, 1), (COLLECTOR, 1.7, 0), (COURT, 1.8, 0), (HOSPITAL, 1.6, 0), (SHIVTIRTH, 1.0, 2), (BUSYARD, 1.5, 0),
                 (CITYPARK, 1.4, 2), (POLICE, 1.6, 3), (GARDEN, 0.6, 2), (SEMIYARD, 1.4, 0)):
    for mid, (a, b) in gaps(q, 3.0):
        if route_dist(mid, 14) < 10.9 or not road_clear(mid, 0.3):
            continue
        if any(math.hypot(mid[0] - g[0], mid[1] - g[1]) < (10.5 if g is LM['gate'] else 7.0) for g in GATES):
            continue
        if q is GROUND_OUT and math.hypot(mid[0] - P(-57, -48)[0], mid[1] - P(-57, -48)[1]) < 9:
            continue      # the open south-west corner, by the tea stall
        if q is BUSYARD and mid[1] > -545:
            continue      # open towards the highway
        walls.append((a, b, h, st))
wgrid = Grid(8)
for w_ in walls:
    a, b = w_[0], w_[1]
    wgrid.add(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), w_)


def solid(p):
    for o in bgrid.query(p[0] - 0.5, p[1] - 0.5, p[0] + 0.5, p[1] + 0.5):
        if inside(p, o[0]):
            return True
    for w_ in wgrid.query(p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1):
        if seg_dist(p, w_[0], w_[1]) < 0.6:
            return True
    for q in KEEPOUT[len(areas):]:
        if inside(p, q):
            return True
    for k, r in (('shivaji', 9), ('stands', 0)):
        if r and math.hypot(p[0] - LM[k][0], p[1] - LM[k][1]) < r:
            return True
    return False


freew, opening = [], []
for i in range(N):
    th = heading[i]
    r = (math.cos(th), -math.sin(th))
    o = 0
    row = []
    for bit, side in ((1, -1), (2, 1)):
        d = 7.8
        while d < 34 and not solid((route[i][0] + r[0] * side * d, route[i][1] + r[1] * side * d)):
            d += 0.5
        row.append(round(d, 1))
        q = (route[i][0] + r[0] * side * 9.2, route[i][1] + r[1] * side * 9.2)
        for a, b, h in sgrid.query(q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8):
            if seg_dist(q, a, b) < h + 0.3 and abs(math.cos(math.atan2(b[0] - a[0], b[1] - a[1]) - th)) < 0.9:
                o |= bit
                break
    freew += row
    opening.append(o)


def rnd(v, k=1):
    return round(v, k)


def flat(pts):
    return [rnd(c) for p in pts for c in p]


# every named place in the OpenStreetMap extract (banks, hospitals, temples, pharmacies, schools, fuel...) for the full-screen map
places = []
for e in OSM['elements']:
    t = e.get('tags', {})
    nm = (t.get('name') or t.get('name:en') or '').strip()
    if not nm or t.get('highway') or nm in ('Yavatmal', 'Yavatmal 1'):
        continue
    if e['type'] == 'node':
        lat, lon = e['lat'], e['lon']
    elif e['type'] == 'way' and e.get('geometry'):
        g = e['geometry']
        lat, lon = sum(q['lat'] for q in g) / len(g), sum(q['lon'] for q in g) / len(g)
    else:
        continue
    x, z = ll(lat, lon)
    if not (XMIN < x < XMAX and ZMIN < z < ZMAX):
        continue
    kind = t.get('amenity') or t.get('shop') or t.get('leisure') or t.get('tourism') or t.get('place') or 'poi'
    places.append([rnd(x, 1), rnd(z, 1), nm, kind])

data = {
    'L': rnd(L, 4), 'n': N, 'turn': rnd(TURN, 6),
    'route': [v for i in range(N) for v in (rnd(route[i][0], 2), rnd(route[i][1], 2), rnd(heading[i], 4))],
    'free': freew, 'open': ''.join(str(o) for o in opening),
    'junctions': [[rnd(s), a, b, n_] for s, a, b, n_ in junctions],
    'streets': [[rnd(s), a, b] for s, a, b in streets],
    'roads': [[rnd(h, 2), k, flat(p)] for h, k, p in roads],
    'areas': [[t, flat(p)] for t, p in areas],
    'field': flat(FIELD), 'ground': flat(GROUND_OUT),
    'walls': [[rnd(a[0]), rnd(a[1]), rnd(b[0]), rnd(b[1]), h, st] for a, b, h, st in walls],
    'buildings': [[rnd(x), rnd(z), rnd(a, 3), rnd(w), rnd(d), f, k, c, rnd(s, 3)] for x, z, a, w, d, f, k, c, s in buildings],
    'trees': [[rnd(x), rnd(z), t, rnd(s, 2)] for x, z, t, s in trees if not (abs(x - EGG[0]) < 52 and abs(z - EGG[1]) < 30) and not (abs(x + 12.0) < 42 and abs(z + 89.5) < 18) and not (math.hypot(x + 51.0, z + 127.5) < 15)],
    'shops': [[k, rnd(x), rnd(z), rnd(a, 3), w, d, f] for k, x, z, a, w, d, f in shops],
    'lm': {k: [rnd(v[0]), rnd(v[1]), rnd(v[2], 3)] for k, v in LM.items()},
    'bounds': [XMIN, XMAX, ZMIN, ZMAX],
    'places': places,
}
out = HERE.parent / 'src' / 'mapdata.js'
out.write_text('// Generated by tools/gen_map.py. Do not edit by hand.\n'
               '// Map data (c) OpenStreetMap contributors, available under the Open Database Licence (ODbL) 1.0.\n'
               'export const MAP = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8', newline='\n')
print(f'loop {L:.0f} m, {N} samples, turn {math.degrees(TURN):.0f} deg')
print('shops', len(shops), 'of', len(SHOPS), ' named places', len(places))
print(f'roads {len(roads)}  areas {len(areas)}  buildings {len(buildings)} (back plots {tries})  trees {len(trees)}  walls {len(walls)}')
print('junctions', [(round(s), n_) for s, _, _, n_ in junctions])
print('streets', [(round(s), en) for s, _, en in streets])
mk = max(abs(heading[(i + 1) % N] + (TURN if i == N - 1 else 0) - heading[i]) for i in range(N)) / DS
print(f'max curvature {mk:.3f} (radius {1 / mk:.1f} m)')
print('size', out.stat().st_size)
