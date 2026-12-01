import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
from track import *

mod = json.load(open('/home/jamesp/railroadermods/dillsborosanity/Data/Map.json'))
P = 'jamesplotts/dillsborosanity/'
tt = m['graph']['turntables']['tt-dillsboro']['position']
ANG = math.radians(22.5)
CA, SA = math.cos(ANG), math.sin(ANG)

def proj(p):
    dx, dz = p[0] - tt[0], p[2] - tt[2]
    return dx * SA + dz * CA, -dx * CA + dz * SA

W, H = 1400, 1800
scale = 4.6
cx, cy = 660, 740
def tp(p):
    u, v = proj(p)
    return (cx + u * scale, cy - v * scale)

allN = dict(N)
for k, v in mod['graph']['nodes'].items():
    if v is None: allN.pop(k, None)
    else: allN[k] = v

allS = dict(S)
for k, v in mod['graph']['segments'].items():
    if v is None: allS.pop(k, None)
    else: allS[k] = v

im = Image.new('RGB', (W, H), (26, 26, 28))
d = ImageDraw.Draw(im)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)

# Draw turntable
tx, ty = tp(tt)
r = 15.0 * scale
d.ellipse([tx - r, ty - r, tx + r, ty + r], outline=(160, 160, 160), width=3)
d.text((tx, ty), 'Turntable', font=small, fill=(180, 180, 180), anchor='mm')

# Draw deleted segments in dashed orange
for sk in ('S5eb', 'Sa4s', 'Stky0t4nv'):
    sv = S[sk]
    pts = [tp(p) for p in bez(N[sv['a']], N[sv['b']], 60)]
    for i in range(0, len(pts) - 1, 3):
        d.line(pts[i : i + 2], fill=(220, 110, 40), width=2)

# Draw nearby existing & new segments
near = lambda p: math.dist([p[0], p[2]], [tt[0], tt[2]]) < 320
new_tie = {P + 'tie-1', P + 'tie-2'}
new_coal = {P + 'coal-lead', P + 'coal-spur'}
new_rip = {P + 'rip-lead', P + 'rip-1', P + 'rip-2-turnout', 'Sa4s'}
new_main = {P + 'main-west', 'Ssb4'}

for sk, sv in allS.items():
    a, b = allN[sv['a']], allN[sv['b']]
    if not (near(a['position']) or near(b['position'])):
        continue
    pts = [tp(p) for p in bez(a, b, 80)]
    grp = sv.get('groupId', '')
    if sk in new_tie:
        col, w = (80, 140, 255), 5
    elif sk in new_coal:
        col, w = (255, 70, 70), 5
    elif sk in new_rip:
        col, w = (70, 220, 255), 5
    elif grp == 'sy-db':
        col, w = (230, 230, 230), 4
    elif grp == 'db-yard':
        col, w = (90, 160, 100), 2
    elif grp == 'db-engsvc':
        col, w = (150, 165, 190), 3
    elif grp == 'db-engsvc-lead':
        col, w = (180, 120, 220), 3
    else:
        col, w = (90, 85, 80), 2
    d.line(pts, fill=col, width=w)

# Draw trackSpans (bright thick highlight)
def span_pts(loc_a, loc_b):
    sa, ea, da = loc_a.split('|'); sb, eb, db = loc_b.split('|')
    assert sa == sb
    pts = bez(allN[allS[sa]['a']], allN[allS[sa]['b']], 400)
    L = length(pts)
    fa = float(da) if ea == 'a' else L - float(da)
    fb = float(db) if eb == 'a' else L - float(db)
    lo, hi = min(fa, fb), max(fa, fb)
    out = []
    cum = 0.0
    for i, p in enumerate(pts):
        if i > 0: cum += math.dist(pts[i - 1], p)
        if lo <= cum <= hi:
            out.append(tp(p))
    return out

spans = mod['ops']['areas']['dillsboro']['industries']['dillsboro-roundhouse-ops']['trackSpans']
span_cols = {
    'dbes-repair1': (0, 255, 180),
    'dbes-repair2': (0, 255, 180),
    'dillsboro-coaling-tower': (255, 230, 50),
    'dillsboro-diesel-stand': (255, 150, 40),
    'delivery': (255, 90, 220),
}
for spk, (la, lb) in spans.items():
    pts = span_pts(la, lb)
    if len(pts) > 1:
        d.line(pts, fill=span_cols[spk], width=8)
        mid = pts[len(pts) // 2]
        d.text((mid[0] + 10, mid[1]), spk, font=small, fill=span_cols[spk])

# Draw moved fueling objects
for ok, col, lbl in [
    ('coaling-tower-dillsboro', (255, 255, 0), 'Coaling Tower'),
    ('water-column-dillsboro-yd', (0, 255, 255), 'Water Stand'),
    ('db-diesel-stand', (255, 150, 0), 'Diesel Stand'),
]:
    p = mod['objects'][ok]['position']
    x, y = tp(p)
    d.rectangle([x - 7, y - 7, x + 7, y + 7], fill=col, outline=(0, 0, 0), width=2)
    d.text((x - 12, y), lbl, font=font, fill=col, anchor='rm')

# Draw new switches
for nk in [P + 'main-sw', P + 'coal-sw', 'Ntky01033', P + 'rip-sw']:
    x, y = tp(allN[nk]['position'])
    d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=(255, 255, 255), width=2)
    d.text((x + 12, y), nk.replace(P, ''), font=small, fill=(255, 255, 255), anchor='lm')

# Draw Haywood Rd points for clearance visual
road = O['db-haywood-west']
base = road['position']
rpts = []
for pk in sorted(road['params']['points'].keys()):
    pv = road['params']['points'][pk]['position']
    wp = [base[i] + pv[i] for i in range(3)]
    if near(wp):
        x, y = tp(wp)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(160, 120, 80))
        d.text((x + 8, y), f'Haywood Rd ({pk})', font=small, fill=(180, 140, 100))

# Legend
legend = [
    ((80, 140, 255), 'Dark Blue: Mainline tie-in (db-engsvc)'),
    ((220, 110, 40), 'Dashed Orange: Deleted old repair spur (S5eb/Sa4s)'),
    ((255, 70, 70), 'Red: New coal/diesel supply spur (db-engsvc)'),
    ((70, 220, 255), 'Light Blue: New repair tracks (db-engsvc)'),
    ((0, 255, 180), 'Teal highlight: Repair spans (98m & 86m)'),
    ((255, 230, 50), 'Yellow highlight: Coal unloading span'),
    ((255, 150, 40), 'Orange highlight: Diesel unloading span'),
    ((230, 230, 230), 'White: Mainline (sy-db)'),
    ((90, 160, 100), 'Green: Dillsboro Yard (db-yard)'),
]
ly = 24
for col, txt in legend:
    d.line([(20, ly), (55, ly)], fill=col, width=5)
    d.text((65, ly), txt, font=font, fill=col, anchor='lm')
    ly += 24

out = '/home/jamesp/.gemini/antigravity/brain/f1361658-0f4e-4514-8d88-87ec4db6054b/scratch/dillsboro_modded.png'
os.makedirs(os.path.dirname(out), exist_ok=True)
im.save(out)
print('Saved', out)
