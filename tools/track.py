import json, math

BASE_MAP = '/home/jamesp/.local/share/Steam/steamapps/common/Railroader/Railroader_Data/StreamingAssets/AssetPacksCore/nc-bryson-terrain/Data/Map.json'
m = json.load(open(BASE_MAP))
g = m['graph']
N = g['nodes']
S = g['segments']
O = m['objects']

def fwd(rot):
    p, y = math.radians(rot[0]), math.radians(rot[1])
    return (math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p))

def norm(v):
    l = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / l for x in v]

def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(a[i] * b[i] for i in range(3))))))

def tdir(pos, rot, t):
    v = fwd(rot)
    return v if math.dist([pos[i] + v[i] for i in range(3)], t) < math.dist([pos[i] - v[i] for i in range(3)], t) else [-x for x in v]

def bez(A, B, n=80):
    pa, pb = A['position'], B['position']
    vec = [pb[i] - pa[i] for i in range(3)]
    mag = math.sqrt(sum(x * x for x in vec))
    v4 = norm(vec)
    v2 = tdir(pa, A['rotation'], pb)
    v3 = tdir(pb, B['rotation'], pa)
    n1 = ang(v2, v4)
    n2 = ang(v3, [-x for x in v4])
    n3 = n1 + n2
    n4 = 0.35 + 0.06 * min(1.0, max(0.0, (n3 - 45.0) / 45.0))
    c = math.cos(math.radians(n3 * 0.25))
    n7 = max(n4, 1.0 / (3.0 * c * c))
    n8 = 0.1 * (n1 - n2) / n3 if n3 > 3.0 else 0.0
    p1 = [pa[i] + v2[i] * mag * (n7 + n8) for i in range(3)]
    p2 = [pb[i] + v3[i] * mag * (n7 - n8) for i in range(3)]
    pts = []
    for k in range(n + 1):
        u = k / n
        w = [(1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3]
        pts.append([sum(w[j] * q[i] for j, q in enumerate([pa, p1, p2, pb])) for i in range(3)])
    return pts

def length(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))

def min_radius(pts):
    r = 1e9
    for i in range(1, len(pts) - 1):
        a, b, c = [(p[0], p[2]) for p in pts[i - 1 : i + 2]]
        A = math.dist(a, b); B = math.dist(b, c); C = math.dist(a, c)
        area = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2.0
        if area > 1e-9:
            r = min(r, A * B * C / (4.0 * area))
    return r

def sample_at_dist(pts, dist):
    cum = 0.0
    for i in range(1, len(pts)):
        d = math.dist(pts[i - 1], pts[i])
        if cum + d >= dist:
            t = (dist - cum) / d if d > 0 else 0.0
            p = [pts[i - 1][k] + t * (pts[i][k] - pts[i - 1][k]) for k in range(3)]
            dx, dy, dz = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]
            h = math.degrees(math.atan2(dx, dz)) % 360.0
            pitch = -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
            return p, h, pitch
        cum += d
    a, b = pts[-2], pts[-1]
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    return pts[-1], math.degrees(math.atan2(dx, dz)) % 360.0, -math.degrees(math.atan2(dy, math.hypot(dx, dz)))

def node_obj(p, h, pitch=0.0, **extra):
    d = {
        'position': [round(p[0], 4), round(p[1], 4), round(p[2], 4)],
        'rotation': [round(pitch, 4), round(h % 360.0, 4), 0.0],
    }
    d.update(extra)
    return d

def rails(P, half_gauge=1.435 / 2.0):
    L, R = [], []
    for i in range(len(P)):
        j = min(i + 1, len(P) - 1); k = max(j - 1, 0)
        dx, dz = P[j][0] - P[k][0], P[j][2] - P[k][2]
        l = math.hypot(dx, dz) or 1.0
        rx, rz = dz / l, -dx / l
        L.append((P[i][0] - rx * half_gauge, P[i][1], P[i][2] - rz * half_gauge))
        R.append((P[i][0] + rx * half_gauge, P[i][1], P[i][2] + rz * half_gauge))
    return L, R

def check_frog(A, B):
    AL, AR = rails(A); BL, BR = rails(B)
    hits = []
    for name, (P, Q) in [('ALxBR', (AL, BR)), ('ARxBL', (AR, BL))]:
        for i in range(3, len(P)):
            for j in range(3, len(Q)):
                p0, p1, q0, q1 = P[i - 1], P[i], Q[j - 1], Q[j]
                d = (p1[0] - p0[0]) * (q1[2] - q0[2]) - (p1[2] - p0[2]) * (q1[0] - q0[0])
                if abs(d) < 1e-12:
                    continue
                t = ((q0[0] - p0[0]) * (q1[2] - q0[2]) - (q0[2] - p0[2]) * (q1[0] - q0[0])) / d
                u = ((q0[0] - p0[0]) * (p1[2] - p0[2]) - (q0[2] - p0[2]) * (p1[0] - p0[0])) / d
                if 0 < t <= 1 and 0 < u <= 1:
                    ya = p0[1] + t * (p1[1] - p0[1])
                    yb = q0[1] + u * (q1[1] - q0[1])
                    hits.append((name, length(A[: i + 1]), ya, yb, 100.0 * (yb - ya)))
                    break
            else:
                continue
            break
    return hits
