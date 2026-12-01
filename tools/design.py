import json, math, os
from track import *

P = 'jamesplotts/dillsborosanity/'
tt = m['graph']['turntables']['tt-dillsboro']['position']
ANG = math.radians(22.5)
CA, SA = math.cos(ANG), math.sin(ANG)

def uv_of(p):
    dx, dz = p[0] - tt[0], p[2] - tt[2]
    return dx * SA + dz * CA, -dx * CA + dz * SA

def world_of(u, v, y=601.5):
    return [tt[0] + u * SA - v * CA, y, tt[2] + u * CA + v * SA]

nodes = {}
segs = {}

# =====================================================================
# 1. DARK-BLUE TIE-IN: extend N5lw (S8wo) to new switch on Ssb4 (sy-db)
# =====================================================================
pts_main = bez(N['Nhnf'], N['Nlbz'], 800)

# Place main-sw at d=42 m from Nhnf (~67 m northwest of N5lw):
# gives a crisp ~20 m frog, >100 m radius, <1.2% grade, and <0.1 cm vertical frog error.
D_SW = 42.0
p_sw, h_sw_se, pitch_sw_se = sample_at_dist(pts_main, D_SW)
nodes[P + 'main-sw'] = node_obj(p_sw, h_sw_se, pitch_sw_se)

# Smooth reference curve main-sw -> N5lw; place tie-mid at 30 m from main-sw (past the ~21 m frog)
# at exact Ssb4 elevation & pitch so the two legs stay coplanar right through the frog!
ref_tie = bez(nodes[P + 'main-sw'], N['N5lw'], 400)
p_mid_2d, h_mid_se, _ = sample_at_dist(ref_tie, 30.0)
closest_i = min(range(len(pts_main)), key=lambda i: math.dist([pts_main[i][0], pts_main[i][2]], [p_mid_2d[0], p_mid_2d[2]]))
y_mid = pts_main[closest_i][1]
# Exact Ssb4 pitch at closest_i:
a_m, b_m = pts_main[max(0, closest_i - 1)], pts_main[min(len(pts_main) - 1, closest_i + 1)]
pitch_mid_se = -math.degrees(math.atan2(b_m[1] - a_m[1], math.hypot(b_m[0] - a_m[0], b_m[2] - a_m[2])))
p_mid = [p_mid_2d[0], y_mid, p_mid_2d[2]]
nodes[P + 'tie-mid'] = node_obj(p_mid, h_mid_se, pitch_mid_se)

segs[P + 'main-west'] = {'a': 'Nhnf', 'b': P + 'main-sw', 'groupId': 'sy-db'}
segs['Ssb4'] = {'a': P + 'main-sw', 'b': 'Nlbz', 'groupId': 'sy-db'}
segs[P + 'tie-1'] = {'a': P + 'main-sw', 'b': P + 'tie-mid', 'groupId': 'db-engsvc'}
segs[P + 'tie-2'] = {'a': P + 'tie-mid', 'b': 'N5lw', 'groupId': 'db-engsvc'}

# =====================================================================
# 2. ORANGE TRACK DELETION: remove S5eb and orphan nodes N1ch, Ng20
#    (Segment ID Sa4s is reused for Repair Track 2 so the vanilla scene
#     track marker starter-dbs2 at Sa4s+30.7m resolves cleanly with no warning.)
# =====================================================================
segs['S5eb'] = None
nodes['N1ch'] = None
nodes['Ng20'] = None

# =====================================================================
# 3. MOVE FUELING STRUCTURES TO Scfr + RED COAL/DIESEL SUPPLY SPUR
# =====================================================================
# Scfr runs a=Nu2q (north/west) -> b=N8k1 (south/east), total ~154.4 m, flat y=601.5.
# Going b->a (from N8k1 toward Nu2q) points UP the screenshot (~283 deg), matching Sp66 a->b!
pts_scfr_ba = bez(N['Nu2q'], N['N8k1'], 800)[::-1]
pts_sctj_ab = bez(N['Nu2q'], N['Nlgo'], 400)
pts_through = pts_scfr_ba + pts_sctj_ab[1:]  # continuous curve past Nu2q for extending red spur cleanly

D_CT = 120.0                  # coaling tower distance from N8k1 (Scfr|b|120.0), right at yellow arrowhead
D_WC = D_CT - 11.77           # water column 11.77 m south/east of coaling tower
D_DS = D_CT + 13.77           # diesel stand 13.77 m north/west of coaling tower

p_ct, h_ct, _ = sample_at_dist(pts_scfr_ba, D_CT)
p_wc, h_wc, _ = sample_at_dist(pts_scfr_ba, D_WC)
p_ds, h_ds, _ = sample_at_dist(pts_scfr_ba, D_DS)

objects = {}
objects['coaling-tower-dillsboro'] = {
    'anchor': {
        'location': f'Scfr|b|{D_CT:.5f}',
        'offset': [0.0, 0.0, 0.0],
        'angle': -90.0,
        'snapToTerrain': False,
    },
    'position': [round(p_ct[0], 4), round(p_ct[1], 4), round(p_ct[2], 4)],
    'rotation': [0.0, round((h_ct - 90.0) % 360.0, 4), 0.0],
}
objects['water-column-dillsboro-yd'] = {
    'anchor': {
        'location': f'Scfr|b|{D_WC:.5f}',
        'offset': [0.0, 0.0, 0.0],
        'angle': -90.0,
        'snapToTerrain': False,
    },
    'position': [round(p_wc[0], 4), round(p_wc[1], 4), round(p_wc[2], 4)],
    'rotation': [0.0, round((h_wc - 90.0) % 360.0, 4), 0.0],
}
objects['db-diesel-stand'] = {
    'anchor': {
        'location': f'Scfr|b|{D_DS:.5f}',
        'offset': [0.0, 0.0, 0.0],
        'angle': 0.0,
        'snapToTerrain': False,
    },
    'position': [round(p_ds[0], 4), round(p_ds[1], 4), round(p_ds[2], 4)],
    'rotation': [0.0, round(h_ds % 360.0, 4), 0.0],
}

# Red coal/diesel supply spur:
# Split Stky0fpwg (Ntky073nr -> Ntky0sjko, straight 40.4 m) at 26.5 m from Ntky073nr (clears Ntky073nr frog at 23.4 m),
# and connect coal-sw directly to Nuys (replacing Ntky0sjko + Stky0t4nv) so coal-sw has a long smooth frog leg.
pts_fpwg = bez(N['Ntky073nr'], N['Ntky0sjko'], 400)
D_COAL_SW = 26.5
p_csw, h_csw, _ = sample_at_dist(pts_fpwg, D_COAL_SW)
nodes[P + 'coal-sw'] = node_obj(p_csw, h_csw, 0.0)

SUPPLY_OFF = 9.55
def through_right_pt(d_from_b, off=SUPPLY_OFF):
    p, h, _ = sample_at_dist(pts_through, d_from_b)
    rx, rz = math.cos(math.radians(h)), -math.sin(math.radians(h))
    return [p[0] + rx * off, 601.5, p[2] + rz * off], h

# Parallel supply section: from D_CT - 8 m (5 m before coal span) to D_CT + 44 m
# (24 m past diesel span -> ~51 m parallel track, leaving ~21 m at the end for the delivery span!)
D_SPUR_START = D_CT - 8.0   # 112.0 m from N8k1
D_SPUR_END = D_CT + 44.0    # 164.0 m from N8k1 (9.6 m past Nu2q along Sctj)
p_cmid, h_cmid = through_right_pt(D_SPUR_START)
p_cend, h_cend = through_right_pt(D_SPUR_END)
nodes[P + 'coal-mid'] = node_obj(p_cmid, h_cmid, 0.0)
nodes[P + 'coal-end'] = node_obj(p_cend, h_cend, 0.0)

nodes['Ntky0sjko'] = None
segs['Stky0t4nv'] = None
segs['Stky0fpwg'] = {'a': 'Ntky073nr', 'b': P + 'coal-sw', 'groupId': 'db-engsvc'}
segs[P + 'tt-left-2'] = {'a': P + 'coal-sw', 'b': 'Nuys', 'groupId': 'db-engsvc'}
segs[P + 'coal-lead'] = {'a': P + 'coal-sw', 'b': P + 'coal-mid', 'groupId': 'db-engsvc'}
segs[P + 'coal-spur'] = {'a': P + 'coal-mid', 'b': P + 'coal-end', 'groupId': 'db-engsvc'}

# Exact arc-length distances along coal-spur for the coal and diesel unloading spans
pts_cspur = bez(nodes[P + 'coal-mid'], nodes[P + 'coal-end'], 800)
L_cspur = length(pts_cspur)

def spur_dist_for_scfr(d_scfr):
    target, _ = through_right_pt(d_scfr)
    cum = 0.0; best = (1e9, 0.0)
    for i, q in enumerate(pts_cspur):
        if i > 0: cum += math.dist(pts_cspur[i - 1], q)
        dd = math.dist([q[0], q[2]], [target[0], target[2]])
        if dd < best[0]: best = (dd, cum)
    return best[1]

coal_s0 = spur_dist_for_scfr(D_CT - 2.84)
coal_s1 = spur_dist_for_scfr(D_CT + 7.50)
diesel_s0 = spur_dist_for_scfr(D_CT + 8.73)
diesel_s1 = spur_dist_for_scfr(D_CT + 19.57)

# =====================================================================
# 4. LIGHT-BLUE REPAIR TRACKS (right side of turntable & roundhouse)
# =====================================================================
H_RIP = 292.5
U_RIP1 = 25.0
U_RIP2 = 30.0      # 5.0 m track centers
V_SW = -30.0       # slightly further north -> rip-lead has >100 m radius!
V_RIP2_MID = 22.0  # 52 m turnout curve for 5.0 m lateral shift -> >100 m radius!
V_RIP_END = 112.0  # ~90-100 m usable repair span on both tracks!

nodes[P + 'rip-sw'] = node_obj(world_of(U_RIP1, V_SW), H_RIP, 0.0)
nodes[P + 'rip1-end'] = node_obj(world_of(U_RIP1, V_RIP_END), H_RIP, 0.0)
nodes[P + 'rip2-mid'] = node_obj(world_of(U_RIP2, V_RIP2_MID), H_RIP, 0.0)
nodes[P + 'rip2-end'] = node_obj(world_of(U_RIP2, V_RIP_END), H_RIP, 0.0)

segs[P + 'rip-lead'] = {'a': 'Ntky01033', 'b': P + 'rip-sw', 'groupId': 'db-engsvc'}
segs[P + 'rip-1'] = {'a': P + 'rip-sw', 'b': P + 'rip1-end', 'groupId': 'db-engsvc'}
segs[P + 'rip-2-turnout'] = {'a': P + 'rip-sw', 'b': P + 'rip2-mid', 'groupId': 'db-engsvc'}
# Reuse Sa4s ID for Repair Track 2 so vanilla track marker starter-dbs2 (Sa4s + 30.7m) stays valid
segs['Sa4s'] = {'a': P + 'rip2-mid', 'b': P + 'rip2-end', 'groupId': 'db-engsvc'}

# Repair track spans:
# rip-1 length = 142.0 m (V=-30 to +112). Frog clears ~19 m past rip-sw (V=-11).
# dbes-repair1: a+42.0 (V=+12, generous clearance past switch!) to b+2.0 (V=+110) -> 98.0 m usable!
# rip-2 length = 90.0 m (V=+22 to +112).
# dbes-repair2: a+2.0 (V=+24) to b+2.0 (V=+110) -> 86.0 m usable!

# Terrain mask (CurveMask) along the new repair tracks to flatten ground & clear trees (biomeClass=0)
mask_center = world_of(27.5, 38.0, 601.0)
objects[P + 'repair-mask'] = {
    'kind': 'CurveMask',
    'positionA': [0.0, 0.0, -78.0],
    'rotationA': [0.0, 0.0, 0.0],
    'sizeA': 1.0,
    'positionB': [0.0, 0.0, 82.0],
    'rotationB': [0.0, 180.0, 0.0],
    'sizeB': 1.0,
    'radiusNoise': 2.0,
    'noiseScale': 1.0,
    'order': 0,
    'radius': 8.0,
    'falloff': 12.0,
    'flattenHeightmap': True,
    'biomeClass': 0,
    'position': [round(mask_center[0], 4), round(mask_center[1], 4), round(mask_center[2], 4)],
    'rotation': [0.0, H_RIP, 0.0],
    'scale': [1.0, 1.0, 1.0],
    'folder': 'Ftky0hxxj',
}

# Delivery span at the north/west end of coal-spur, clear of the diesel unloading span
delivery_s0 = diesel_s1 + 2.0
delivery_b_dist = 1.5

ops = {
    'areas': {
        'dillsboro': {
            'industries': {
                'dillsboro-roundhouse-ops': {
                    'trackSpans': {
                        'dbes-repair1': [
                            f'{P}rip-1|a|42.0',
                            f'{P}rip-1|b|2.0',
                        ],
                        'dbes-repair2': [
                            'Sa4s|a|2.0',
                            'Sa4s|b|2.0',
                        ],
                        'delivery': [
                            f'{P}coal-spur|b|{delivery_b_dist:.4f}',
                            f'{P}coal-spur|a|{delivery_s0:.4f}',
                        ],
                        'dillsboro-coaling-tower': [
                            f'{P}coal-spur|b|{L_cspur - coal_s1:.4f}',
                            f'{P}coal-spur|a|{coal_s0:.4f}',
                        ],
                        'dillsboro-diesel-stand': [
                            f'{P}coal-spur|b|{L_cspur - diesel_s1:.4f}',
                            f'{P}coal-spur|a|{diesel_s0:.4f}',
                        ],
                    },
                    'components': {
                        'rip-parts': {
                            'trackSpans': [
                                'dbes-roundhouse3',
                                'dbes-roundhouse2',
                                'dbes-roundhouse1',
                                'dbes-repair2',
                                'dbes-repair1',
                                'delivery',
                            ],
                        },
                    },
                }
            }
        }
    }
}

out_map = {
    'graph': {
        'nodes': nodes,
        'segments': segs,
    },
    'ops': ops,
    'objects': objects,
}

# =====================================================================
# VALIDATION & METRICS
# =====================================================================
allN = dict(N)
for k, v in nodes.items():
    if v is None: allN.pop(k, None)
    else: allN[k] = v

allS = dict(S)
for k, v in segs.items():
    if v is None: allS.pop(k, None)
    else: allS[k] = v

print('=== SEGMENT LENGTHS & MIN RADII ===')
for sk, sv in segs.items():
    if sv is None:
        print(f'  DELETE {sk}')
        continue
    pts = bez(allN[sv['a']], allN[sv['b']], 200)
    r = min_radius(pts)
    L = length(pts)
    dy = allN[sv['b']]['position'][1] - allN[sv['a']]['position'][1]
    gr = abs(dy) / L * 100 if L > 0 else 0
    print(f'  {sk:42s} len={L:6.1f}m  minR={r:7.1f}m  dy={dy:+.3f}m ({gr:.2f}%)  grp={sv.get("groupId")}')

# Check main-line split vs db-yard (S3y4)
pts_split = bez(allN['Nhnf'], allN[P + 'main-sw'], 300) + bez(allN[P + 'main-sw'], allN['Nlbz'], 500)
pts_yard = bez(allN[S['S3y4']['a']], allN[S['S3y4']['b']], 500)
min_yard_gap = min(min(math.dist([q[0], q[2]], [r[0], r[2]]) for r in pts_yard) for q in pts_split[::4])
print(f'\nSsb4 split min gap to db-yard S3y4: {min_yard_gap:.2f} m')

def seg_from(sw, sid, n=400):
    s = allS[sid]
    p = bez(allN[s['a']], allN[s['b']], n)
    return p if s['a'] == sw else p[::-1]

print('\n=== 3D FROG CHECKS (must be < 2.0 cm) ===')
switches = [
    (P + 'main-sw', 'Ssb4', P + 'tie-1'),
    ('Ntky073nr', 'Stky0fpwg', 'Stky09gis'),
    (P + 'coal-sw', P + 'tt-left-2', P + 'coal-lead'),
    ('Ntky01033', 'Stky0hk61', P + 'rip-lead'),
    (P + 'rip-sw', P + 'rip-1', P + 'rip-2-turnout'),
]
for sw, s1, s2 in switches:
    A = seg_from(sw, s1); B = seg_from(sw, s2)
    hits = check_frog(A, B)
    print(f'  {sw:38s}: {s1} vs {s2} -> {hits}')

print('\n=== CLEARANCE CHECKS ===')
pts_coal_spur = bez(allN[P + 'coal-mid'], allN[P + 'coal-end'], 200)
pts_tt_left = bez(allN[P + 'coal-sw'], allN['Nuys'], 300)
pts_tt_left_van = bez(N['Ntky0sjko'], N['Nuys'], 300)
pts_tt_mid = bez(allN['Ntky073nr'], allN['Nbhr'], 150) + bez(allN['Nbhr'], allN['Nc6m'], 200)

sp_scfr = [min(math.dist([q[0], q[2]], [r[0], r[2]]) for r in pts_through) for q in pts_coal_spur]
sp_tt = [min(math.dist([q[0], q[2]], [r[0], r[2]]) for r in pts_tt_left) for q in pts_coal_spur]
# Compare tt-left-2 deviation from vanilla Stky0t4nv
max_ttl_dev = max(min(math.dist([q[0], q[2]], [r[0], r[2]]) for r in pts_tt_left) for q in pts_tt_left_van)
print(f'  coal-spur to through track: min={min(sp_scfr):.2f}m, max={max(sp_scfr):.2f}m')
print(f'  coal-spur to tt-left:       min={min(sp_tt):.2f}m, max={max(sp_tt):.2f}m')
print(f'  tt-left-2 max dev from vanilla Stky0t4nv: {max_ttl_dev:.2f}m')
print(f'  coal span={coal_s1-coal_s0:.2f}m (a+{coal_s0:.2f}..{coal_s1:.2f}), diesel span={diesel_s1-diesel_s0:.2f}m (a+{diesel_s0:.2f}..{diesel_s1:.2f}), total spur={L_cspur:.2f}m')

pts_old_coal = (
    bez(allN['Ntky01033'], allN['No2b'], 100)
    + bez(allN['No2b'], allN['Nqwt'], 50)
    + bez(allN['Nqwt'], allN['Ndhh'], 100)
)
pts_rip_lead = bez(allN['Ntky01033'], allN[P + 'rip-sw'], 200)
sp_rip_old = [min(math.dist([q[0], q[2]], [r[0], r[2]]) for r in pts_old_coal) for q in pts_rip_lead[80:]]
print(f'  rip-lead (past frog) to old coal track: min={min(sp_rip_old):.2f}m')

pts_rip1 = bez(allN[P + 'rip-sw'], allN[P + 'rip1-end'], 200)
d_rip1_tt = min(math.dist([q[0], q[2]], [tt[0], tt[2]]) for q in pts_rip1)
d_rip1_rh = min(math.dist([q[0], q[2]], [allN['Ne7w']['position'][0], allN['Ne7w']['position'][2]]) for q in pts_rip1)
print(f'  rip-1 to TT center:         {d_rip1_tt:.2f}m (rim=15m -> {d_rip1_tt-15:.2f}m clearance)')
print(f'  rip-1 to RH stall 3:        {d_rip1_rh:.2f}m')

pts_tie2 = bez(allN[P + 'tie-mid'], allN['N5lw'], 200)
sp_tie2_main = [min(math.dist([q[0], q[2]], [r[0], r[2]]) for r in pts_split) for q in pts_tie2]
print(f'  tie-2 to Ssb4:              min={min(sp_tie2_main):.2f}m, max={max(sp_tie2_main):.2f}m')

os.makedirs('/home/jamesp/railroadermods/dillsborosanity/Data', exist_ok=True)
with open('/home/jamesp/railroadermods/dillsborosanity/Data/Map.json', 'w') as f:
    json.dump(out_map, f, indent=2)
print('\nWrote Data/Map.json')
