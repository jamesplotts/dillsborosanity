# Standalone verification of Data/Map.json:
# - Checks 3D frog intersection (< 2.0 cm) on all new and affected switches
# - Checks graph integrity (no broken node refs, all node degrees 1..3)
# - Checks trackSpans in dillsboro-roundhouse-ops resolve cleanly within segment lengths
import json, math, sys
from track import *

mod = json.load(open('/home/jamesp/railroadermods/dillsborosanity/Data/Map.json'))
P = 'jamesplotts/dillsborosanity/'

allN = dict(N)
for k, v in mod['graph']['nodes'].items():
    if v is None: allN.pop(k, None)
    else: allN[k] = v

allS = dict(S)
for k, v in mod['graph']['segments'].items():
    if v is None: allS.pop(k, None)
    else: allS[k] = v

errors = []

# 1. Segment node references & degrees
deg = {}
for sk, sv in allS.items():
    if sv['a'] not in allN: errors.append(f'Segment {sk} missing node a={sv["a"]}')
    if sv['b'] not in allN: errors.append(f'Segment {sk} missing node b={sv["b"]}')
    deg[sv['a']] = deg.get(sv['a'], 0) + 1
    deg[sv['b']] = deg.get(sv['b'], 0) + 1

for nk in set(mod['graph']['nodes']) | {'Nu2q', 'N5lw', 'Nhnf', 'Nlbz', 'Ntky073nr', 'Ntky01033', 'Nuys'}:
    if nk not in allN: continue
    d = deg.get(nk, 0)
    if d < 1 or d > 3:
        errors.append(f'Node {nk} has invalid degree {d}')

# 2. 3D Frog checks
def seg_from(sw, sid, n=400):
    s = allS[sid]
    p = bez(allN[s['a']], allN[s['b']], n)
    return p if s['a'] == sw else p[::-1]

switches = [
    (P + 'main-sw', 'Ssb4', P + 'tie-1'),
    ('Ntky073nr', 'Stky0fpwg', 'Stky09gis'),
    (P + 'coal-sw', P + 'tt-left-2', P + 'coal-lead'),
    ('Ntky01033', 'Stky0hk61', P + 'rip-lead'),
    (P + 'rip-sw', P + 'rip-1', P + 'rip-2-turnout'),
]
for sw, s1, s2 in switches:
    hits = check_frog(seg_from(sw, s1), seg_from(sw, s2))
    if not hits:
        errors.append(f'Switch {sw} ({s1} vs {s2}): no frog crossing found')
    else:
        name, dist, ya, yb, diff_cm = hits[0]
        print(f'FROG OK  {sw:36s}: {name} at {dist:5.1f}m, dy={diff_cm:+.3f} cm')
        if abs(diff_cm) >= 2.0:
            errors.append(f'Switch {sw}: frog vertical diff {diff_cm:.2f} cm >= 2.0 cm')

# 3. Validate all trackSpans on dillsboro-roundhouse-ops
base_spans = dict(m['ops']['areas']['dillsboro']['industries']['dillsboro-roundhouse-ops']['trackSpans'])
base_spans.update(mod['ops']['areas']['dillsboro']['industries']['dillsboro-roundhouse-ops']['trackSpans'])
for spk, (la, lb) in sorted(base_spans.items()):
    for loc in (la, lb):
        sid, end, dist = loc.split('|')
        dist = float(dist)
        if sid not in allS:
            errors.append(f'TrackSpan {spk} references missing segment {sid}')
            continue
        L = length(bez(allN[allS[sid]['a']], allN[allS[sid]['b']], 200))
        if not (0.0 <= dist <= L):
            errors.append(f'TrackSpan {spk} loc {loc} out of range (seg len {L:.2f}m)')
    sa, ea, da = la.split('|'); sb, eb, db = lb.split('|')
    if sa == sb and sa in allS:
        L = length(bez(allN[allS[sa]['a']], allN[allS[sa]['b']], 200))
        fa = float(da) if ea == 'a' else L - float(da)
        fb = float(db) if eb == 'a' else L - float(db)
        print(f'SPAN OK  {spk:26s}: {abs(fb - fa):6.2f}m on {sa} (seg len {L:.1f}m)')
    else:
        print(f'SPAN OK  {spk:26s}: {la} .. {lb}')

# 4. Validate anchored objects
for ok in ('coaling-tower-dillsboro', 'water-column-dillsboro-yd', 'db-diesel-stand'):
    loc = mod['objects'][ok]['anchor']['location']
    sid, end, dist = loc.split('|')
    L = length(bez(allN[allS[sid]['a']], allN[allS[sid]['b']], 200))
    if not (0.0 <= float(dist) <= L):
        errors.append(f'Object {ok} anchor {loc} out of range (seg len {L:.2f}m)')
    else:
        print(f'OBJ  OK  {ok:26s}: {loc} (seg len {L:.1f}m)')

if errors:
    print('\nERRORS:')
    for e in errors:
        print('  -', e)
    sys.exit(1)
print('\nALL CHECKS PASSED.')
