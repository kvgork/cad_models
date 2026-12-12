"""Slide-in TPU grip inserts for the v5b finger: geometry and numbers (concept stage, no part numbers).

User (2026-12-08): "I want an concept based on v5b that has finray inserts for each finger section, this should slide in
from the side so they can be easily swapped for different designs. These finray sections are used to increase surface
area and grip on the item that is too be grabbed." Intake answers (user): lock "TPU snap bump", coverage "Palm side +
fingertip wrap".

Everything here is in the v5 frame at the straight pose (finger up +Z, palm -X, flexion about Y; each phalanx's own
frame is the world frame at the straight pose). gen_v5_pads.py builds it, verify_v5_pads.py checks it.

THE INTERFACE (one per phalanx, shared by every insert design; the next unit adds lattice / tread / pillar / dome
designs on the same slots: each design only has to return its own section inside ENVELOPE[ph] and join TONGUE + BUMP):
  SLOT[ph]      a dovetail along Y cut into the phalanx's palm surface, open at both sides (y -9 and +9):
                c (point on the surface), n (outward normal), mouth / bottom widths, depth. Polygon: slot_poly(ph).
  DIMPLE[ph]    a 45 deg cone recess in the palm surface at y = BUMP_Y: the snap bump's seat.
  ENVELOPE[ph]  the largest insert section (x, z) allowed: back face SEAT off the palm surface, the ends cut so the
                insert clears its neighbours at the curl / flexion stops (fist_check), depth DEPTH[ph].
  TONGUE        tongue_poly(ph): the slot shrunk by FIT on its flanks and floor, joined to the insert's back face.
  BUMP          bump(ph): a 45 deg cone on the insert's back face at y = BUMP_Y that drops into the dimple.
  Inserts span y +-YI (inside the 18 mm finger width). They slide in along -Y from the +Y side (the bump rides
  9 - BUMP_Y over the palm surface, then drops into the dimple); push out by thumb from the -Y end.

Why open at both sides (my choice, not the user's): "push out by thumb" needs the far end free; a closed end would
also cost one wall (1.35) of the 18 mm and leave the slot floor unprinted-from-one-side; the bump in its dimple holds
both ways. Why from +Y: the bump sits near the +Y end, so it rides only 2.2 mm before it seats.

Why these depths (not research's 6 everywhere): at the full curl (PIP 92.8, DIP 83.4) the distal's palm face lies
9.5 mm in front of the proximal's (fist), so proximal + distal inserts may be at most ~8.6 thick together, and the
middle's short palm face (crease at z 113.9 .. DIP) leaves ~8 mm at the back face. fist_check() proves the chosen
ENVELOPE clears in the plane with GAP; the CAD verifier proves it in 3D.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402

ZJ, R = f.ZJ, f.R                      # joints z (MCP, PIP, DIP, tip), knuckle radius 8 (palm face x -8)
CRE = R + f.RG                         # child crease: palm side cut to R + 0.4 above each joint (v3 knuckle)
TIP_C = (0.0, ZJ[3] - R)               # distal tip round centre (0, 144.5)
PH = ('proximal', 'middle', 'distal')

# ---------------------------------------------------------------- fits (TPU in PETG: NEEDS PRINT TEST)
SEAT = 0.1          # insert back face to the palm surface (drawn gap: the clearance check reads the seat)
FIT = 0.1           # tongue to slot, per face (flanks and floor)
YI = 8.9            # insert half width (finger y +-9: 0.1 inside each side face)
GAP = 0.4           # design gap between inserts / insert and other phalanges at the stops (2D fist model)
BUMP_ON_SOLID = ('middle',)   # user 2026-12-10 (option A): the middle bump may sit on solid TPU (D4 waived there only)
WALL_USER = 1.2     # user floor (2026-12-10) for the walls the second slot creates (ridge, slot to dimple, second floor)

# ---------------------------------------------------------------- slot sets (the interface cut into each phalanx)
# Per phalanx a LIST of slots (two-slot interface, user 2026-12-10: two dovetails on the proximal and distal, one on the
# middle, each slot with its own snap dimple). A slot: z (straight: centre on the palm surface) or phi (distal: radial in
# the tip round, deg from +X toward +Z), depth, bottom (floor width), bump_at (its dimple / bump: z on the palm surface or
# phi on the tip round). The x / r of the surface comes from surf_x / surf_r (a recessed set moves it).
# Layout (layout_report() prints every wall): proximal slots z 78.65 / 84.8 (floors 4.9: two 7.0 floors do not fit),
# dimples z 74.75 (below slot 0: the crank room top is at z 74.84 but only for |y| < 4.3, the dimple at y 6.8 is in the
# solid cheek layer) and 88.75 (above slot 1): bump spacing 14.0 = 3 fin-ray cells apart / 2 lattice periods of 7.
# Slot 0's floor starts at z 76.25: 1.41 above the crank room top (x > -6.22).
# Distal: ONE slot (user decision 2026-12-10, printability). The distal prints on its back (+X down, build -X): a
# dovetail with flank angle a cut radially into the tip round at phi leaves the tip of its +phi mouth lip as the lowest
# point of its own material (an island: round tangent and flank both run toward -X) unless phi >= 90 + a (>= 120 for
# 30 deg flanks; R 6 recessed: >= 115 by the 2D layer scan). The printable arc (120 .. 180 on R 8) takes one 5.0 floor
# (47.5 deg at r 6.2), not two; a second slot at 58 deg made the island (islands.py, Bambu "floating regions").
# Slot at 135 deg, dimple 169 (deep6: 170, its own cells); thin finger: 118 deg on R 6, dimple 170.
SLOTSETS = {
    'v5b': {'proximal': [dict(z=78.65, depth=1.8, bottom=4.9, bump_at=74.7),
                         dict(z=84.8, depth=1.8, bottom=4.9, bump_at=88.7)],
            'middle': [dict(z=117.65, depth=1.35, bottom=4.7, bump_at=121.75)],  # floor 1.4 above the crease, 1.5 to the DIP-link sweep;
            # dimple ABOVE the slot (user 2026-12-10, option A): 1.27 to the slot mouth (was 120.4: 0.10); the bump sits on solid TPU
            'distal': [dict(phi=135.0, depth=1.8, bottom=5.0, bump_at=169.0)]},   # one slot: printability (see above)
    # thin finger (palm faces recessed, RECESS below): the proximal slots on the recessed face x -6 at the same z; the
    # dimple of slot 0 stays on the x -8 face below the recess step (z 73.75); the distal keeps ONE slot at 118 deg on
    # the recessed R 6 face (island-free from 115; walls 1.52 incl. the recess step at 90), dimple 170
    'thinfinger': {'proximal': [dict(z=78.65, depth=1.8, bottom=4.9, bump_at=73.8),
                                dict(z=84.8, depth=1.8, bottom=4.9, bump_at=88.7)],
                   'middle': [dict(z=117.65, depth=1.35, bottom=4.7, bump_at=121.75)],
                   'distal': [dict(phi=118.0, depth=1.8, bottom=5.0, bump_at=170.0)]},
}
# Palm-side recess of the thin-finger set (DEPTH.md (b)): proximal palm face x -8 -> -6 for z 76.2 .. 92 (the step at
# 76.2, not 75: the crank room top (z 74.84, x > -6.22) must keep 1.35 below the recessed face), distal tip round
# R 8 -> 6 over 90 .. 180 deg plus the straight palm part z 143 .. 144.5 (x -8 -> -6). Middle unchanged.
RECESSES = {'thinfinger': {'proximal': dict(x=-6.0, z=(76.2, 92.0)),
                           'distal': dict(r=6.0, a=(90.0, 180.0), z=(143.0, 144.5))}}

# ---------------------------------------------------------------- envelope per phalanx (sets)
# depth of the insert section; the fist sets it (see the module doc); research (RESEARCH.md 3.1) starts from 6.
# straight inserts: back face (x -8.1) from zb[0] to zb[1], front face (x -8.1 - depth) from zf[0] to zf[1];
# distal: palm face from z tip.zb (back) / tip.zf (front), round the tip to a_end (deg from +X toward +Z).
# cap: None = the full v5 curl (PIP 92.8); a number = a reduced-curl sub-version (PIP stop at `cap`, concept: the stop
# itself is not modelled, the CRANK joint limit is set there).
# recessed set: depth is measured from the recessed back face (the front face stays where the thin set has it).
ENVSETS = {
    'thin': dict(depth={'proximal': 4.5, 'middle': 5.0, 'distal': 4.0},
                 env_z={'proximal': dict(zb=(71.0, 91.5), zf=(73.0, 89.5)),     # bottom 10.5 above the MCP (crease ends 68.9)
                        'middle': dict(zb=(114.5, 123.0), zf=(115.5, 121.0))},  # crease ends 113.9; top: distal at the DIP stop
                 tip=dict(zb=143.0, zf=144.5, a_end=45.0), cap=None, slots='v5b'),
    'deep6': dict(depth={'proximal': 6.0, 'middle': 6.0, 'distal': 6.0},          # fist model: clear up to PIP 86 + 0.5
                  env_z={'proximal': dict(zb=(71.0, 92.0), zf=(73.0, 90.0)),
                         'middle': dict(zb=(114.5, 123.5), zf=(115.5, 121.5))},
                  tip=dict(zb=142.0, zf=143.5, a_end=45.0), cap=85.0, slots='v5b',
                  bump_at={'distal': [170.0]}),               # deeper ribs (6 cells): the distal bump moves to the cell at 168..172
    'thinfinger': dict(depth={'proximal': 6.5, 'middle': 5.0, 'distal': 6.0},    # = thin + the 2 mm recess (proximal 4.5 below the step)
                       env_z={'proximal': dict(zb=(71.0, 91.5), zf=(73.0, 89.5)),
                              'middle': dict(zb=(114.5, 123.0), zf=(115.5, 121.0))},
                       tip=dict(zb=143.0, zf=144.5, a_end=45.0), cap=None, slots='thinfinger', recess='thinfinger'),
}
DEPTH, ENV_Z, TIP, SLOT, RECESS = {}, {}, {}, {}, {}   # the set in use (use()); every function below reads these
CUR = {'es': None, 'cap': None}


def use(es):
    """Switch the envelope set (module state: DEPTH, ENV_Z, TIP, SLOT, RECESS, CUR)."""
    e = ENVSETS[es]
    DEPTH.clear()
    DEPTH.update(e['depth'])
    ENV_Z.clear()
    ENV_Z.update({k: dict(v) for k, v in e['env_z'].items()})
    TIP.clear()
    TIP.update(e['tip'])
    SLOT.clear()
    for ph, lst in SLOTSETS[e['slots']].items():
        SLOT[ph] = [dict(s) for s in lst]
        for k, b in enumerate(e.get('bump_at', {}).get(ph, [])):
            if b is not None:
                SLOT[ph][k]['bump_at'] = b
    RECESS.clear()
    RECESS.update({k: dict(v) for k, v in RECESSES.get(e.get('recess'), {}).items()})
    CUR.update(es=es, cap=e['cap'])


# ---------------------------------------------------------------- slot + snap
DT_ANG = 30.0       # dovetail flank angle from the slot axis (undercut = depth x tan 30)
BUMP_Y = 6.8        # bump / dimple at y +6.8 (solid phalanx there: outer cheek layer |y| 5.95 .. 9)
BUMP = dict(d=1.8, h=0.45)                    # cone base on the back face, 45 deg flanks (tip d - 2h)
DIMPLE = dict(d=2.2, h=0.6)                   # cone recess in the palm surface, 45 deg (bottom d - 2h)
SPLIT_GAP = 0.2     # two-part inserts (P4): the halves end 0.1 either side of y 0
PIECES = {'one': [dict(y=(-YI, YI), bump=BUMP_Y, out=1)],
          'split': [dict(y=(SPLIT_GAP / 2, YI), bump=BUMP_Y, out=1, sfx='a'), dict(y=(-YI, -SPLIT_GAP / 2), bump=-BUMP_Y, out=-1, sfx='b')]}

use('thin')


def slots(ph):
    return range(len(SLOT[ph]))


def surf_x(z, ph='proximal'):
    """x of the palm surface of a straight phalanx at height z (-R, or the recessed face)."""
    rc = RECESS.get(ph)
    if rc and 'x' in rc and rc['z'][0] <= z <= rc['z'][1]:
        return rc['x']
    return -R


def surf_r(phi):
    """Radius of the distal tip round at angle phi (deg): R, or the recessed R."""
    rc = RECESS.get('distal')
    if rc and rc['a'][0] <= phi <= rc['a'][1]:
        return rc['r']
    return R


def deep_back(ph):
    """Back face of the insert where it is deepest: x (straight) or r (distal) = the (recessed) surface + SEAT."""
    rc = RECESS.get(ph)
    if ph == 'distal':
        return (rc['r'] if rc else R) + SEAT
    return (rc['x'] if rc else -R) - SEAT


def xfront(ph):
    """x of a straight insert's front face (fixed: the recess only moves the back face)."""
    return deep_back(ph) - DEPTH[ph]


def rfront():
    return deep_back('distal') + DEPTH['distal']


# ---------------------------------------------------------------- 2D helpers
def rot(P, c, t):
    """Flex points P (n x 2, (x, z)) about c by t deg (+ turns +Z toward -X)."""
    t = math.radians(t)
    P = np.asarray(P, float) - c
    return np.c_[P[:, 0] * math.cos(t) - P[:, 1] * math.sin(t), P[:, 0] * math.sin(t) + P[:, 1] * math.cos(t)] + c


def polar(r, phi, c=TIP_C):
    a = math.radians(phi)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def clip(poly, n, cval):
    """Sutherland-Hodgman: keep the part of poly with n . p <= cval."""
    out = []
    m = len(poly)
    for i in range(m):
        a, b = poly[i], poly[(i + 1) % m]
        da, db = n[0] * a[0] + n[1] * a[1] - cval, n[0] * b[0] + n[1] * b[1] - cval
        if da <= 0:
            out.append(a)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def halfplanes(hp, box=200.0):
    poly = [(-box, -box), (box, -box), (box, box), (-box, box)]
    for n, cval in hp:
        poly = clip(poly, n, cval)
        if not poly:
            return []
    return poly


def hp_line(p, d, side):
    """Half plane bounded by the line through p along d; side = a point that must be inside."""
    n = (-d[1], d[0])
    cval = n[0] * p[0] + n[1] * p[1]
    if n[0] * side[0] + n[1] * side[1] > cval:
        n, cval = (-n[0], -n[1]), -cval
    return (n, cval)


def round_convex(poly, r, k=5):
    """Round every corner of a convex polygon with radius r (corner arcs from the inset polygon)."""
    m = len(poly)
    area = 0.5 * sum(poly[i][0] * poly[(i + 1) % m][1] - poly[(i + 1) % m][0] * poly[i][1] for i in range(m))
    s = 1 if area > 0 else -1
    out = []
    for i in range(m):
        p0, p1, p2 = np.array(poly[i - 1]), np.array(poly[i]), np.array(poly[(i + 1) % m])
        u, v = p1 - p0, p2 - p1
        u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
        nu, nv = s * np.array([-u[1], u[0]]), s * np.array([-v[1], v[0]])       # inward normals
        # centre = intersection of the two edges offset inward by r
        A = np.array([u, -v]).T
        rhs = (p1 + nv * r) - (p1 + nu * r)
        try:
            tt = np.linalg.solve(A, rhs)
        except np.linalg.LinAlgError:
            out.append(tuple(p1))
            continue
        ctr = p1 + nu * r + u * tt[0]
        a0, a1 = math.atan2(-nu[1], -nu[0]), math.atan2(-nv[1], -nv[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [tuple(ctr + r * np.array([math.cos(a0 + da * j / k), math.sin(a0 + da * j / k)])) for j in range(k + 1)]
    return out


def area(poly):
    m = len(poly)
    return abs(0.5 * sum(poly[i][0] * poly[(i + 1) % m][1] - poly[(i + 1) % m][0] * poly[i][1] for i in range(m)))


def inpoly(P, poly):
    poly = np.asarray(poly)
    x, y = P[:, 0], P[:, 1]
    ins = np.zeros(len(P), bool)
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        ins ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1)
    return ins


def dseg(P, poly):
    poly = np.asarray(poly)
    d = np.full(len(P), 1e9)
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab + 1e-12), 0, 1)
        d = np.minimum(d, np.linalg.norm(P - (a + t[:, None] * ab), axis=1))
    return d


def samples(poly, h=0.15):
    poly = np.asarray(poly, float)
    lo, hi = poly.min(0), poly.max(0)
    g = np.mgrid[lo[0]:hi[0]:h, lo[1]:hi[1]:h].reshape(2, -1).T
    g = g[inpoly(g, poly)]
    b = []
    for i in range(len(poly)):
        a, c_ = poly[i], poly[(i + 1) % len(poly)]
        n = max(2, int(np.linalg.norm(c_ - a) / h))
        b += [a + (c_ - a) * k / n for k in range(n)]
    return np.r_[g, np.array(b)]


# ---------------------------------------------------------------- envelope, recess, slot, tongue, bump
def _arc(r, a0, a1, n):
    return [polar(r, a0 + (a1 - a0) * k / n) for k in range(n + 1)]


def envelope(ph, depth=None):
    """Largest insert section (x, z) for phalanx ph, counter-clockwise. A recessed set steps the back face into the
    recess (SEAT off every recess face); the front face does not move. depth (front features' base) is measured from
    the deepest back face."""
    d = DEPTH[ph] if depth is None else depth
    rc = RECESS.get(ph)
    if ph != 'distal':
        e = ENV_Z[ph]
        xf = deep_back(ph) - d
        bx = [surf_x(z, ph) - SEAT for z in e['zb']]
        pts = [(bx[0], e['zb'][0]), (xf, e['zf'][0]), (xf, e['zf'][1]), (bx[1], e['zb'][1])]
        if rc:                                          # back face from the top down: steps into / out of the recess
            z0, z1 = rc['z']
            if e['zb'][0] < z1 - SEAT < e['zb'][1]:
                pts += [(rc['x'] - SEAT, z1 - SEAT), (-R - SEAT, z1 - SEAT)]
            if e['zb'][0] < z0 + SEAT < e['zb'][1]:
                pts += [(rc['x'] - SEAT, z0 + SEAT), (-R - SEAT, z0 + SEAT)]
        return pts[::-1]
    r1 = deep_back(ph) + d
    r0 = R + SEAT
    n = 28
    if not rc:
        pts = [(-r0, TIP['zb'])]
        pts += _arc(r0, 180.0, TIP['a_end'], n)
    else:                                               # palm end on the recessed straight part, R 6.1 arc, step at a0
        rr, (a0, a1), (zr0, zr1) = rc['r'] + SEAT, rc['a'], rc['z']
        assert a1 == 180.0 and abs(zr1 - TIP_C[1]) < 1e-9
        pts = [(-r0, zr0 + SEAT), (-rr, zr0 + SEAT)]
        sa = a0 + math.degrees(math.asin(SEAT / rr))    # step face = the radial line at a0, offset SEAT square to it
        sb = a0 + math.degrees(math.asin(SEAT / r0))
        pts += _arc(rr, 180.0, sa, n)
        pts += _arc(r0, sb, TIP['a_end'], max(4, int(n * (sb - TIP['a_end']) / 135)))
    pts += _arc(r1, TIP['a_end'], 180.0, n)
    pts += [(-r1, TIP['zf'])]
    return pts[::-1]


def recess_poly(ph, out=0.5):
    """The recess cut (x, z) (None for an unrecessed phalanx): square step faces, carried `out` past the R 8 surface."""
    rc = RECESS.get(ph)
    if not rc:
        return None
    if ph != 'distal':
        z0, z1 = rc['z']
        return [(-R - out, z0), (rc['x'], z0), (rc['x'], z1), (-R - out, z1)]
    rr, (a0, a1), (zr0, zr1) = rc['r'], rc['a'], rc['z']
    ro = R + out
    pts = _arc(rr, a0, a1, 40) + [(-rr, zr0), (-ro, zr0)] + _arc(ro, a1, a0, 40)
    return pts


def slot_frame(ph, k=0):
    """(c, n, t): slot k's centre on the palm surface, outward normal, tangent (x, z)."""
    s = SLOT[ph][k]
    if ph != 'distal':
        return (surf_x(s['z'], ph), s['z']), (-1.0, 0.0), (0.0, 1.0)
    a = math.radians(s['phi'])
    return polar(surf_r(s['phi']), s['phi']), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))


def slot_dims(ph, k=0):
    s = SLOT[ph][k]
    u = s['depth'] * math.tan(math.radians(DT_ANG))
    return dict(depth=s['depth'], bottom=s['bottom'], mouth=s['bottom'] - 2 * u, undercut=u)


def _frame_poly(ph, k, pts):
    c, n, t = slot_frame(ph, k)
    return [(c[0] + a * t[0] + b * n[0], c[1] + a * t[1] + b * n[1]) for a, b in pts]   # a along t, b along n (out)


def slot_poly(ph, k=0, out=0.6):
    """Dovetail cut k (x, z): mouth on the surface, floor `depth` in; carried `out` past the surface along n (a curved
    surface leaves no sliver at the mouth corners)."""
    d = slot_dims(ph, k)
    m, bt = d['mouth'] / 2, d['bottom'] / 2
    return _frame_poly(ph, k, [(-bt, -d['depth']), (bt, -d['depth']), (m, 0.0), (m, out), (-m, out), (-m, 0.0)])


def tongue_poly(ph, k=0):
    """The insert's key k: the slot shrunk by FIT on the flanks and floor, from inside the insert's back wall (0.4 past
    its back face, so the join overlaps) down into the slot."""
    d = slot_dims(ph, k)
    kk = FIT / math.cos(math.radians(DT_ANG))         # flank offset FIT measured square to the flank
    # flank half width at depth z (from the mouth) = mouth / 2 + z tan(DT_ANG); the tongue's flank is kk inside it
    m, bt = d['mouth'] / 2 - kk, d['mouth'] / 2 + (d['depth'] - FIT) * math.tan(math.radians(DT_ANG)) - kk
    top = SEAT + 0.4                                  # straight neck from the mouth out into the insert's back wall
    return _frame_poly(ph, k, [(-bt, -d['depth'] + FIT), (bt, -d['depth'] + FIT), (m, 0.0), (m, top), (-m, top), (-m, 0.0)])


def bump_axis(ph, k=0):
    """(p, n): point of slot k's bump / dimple axis on the palm surface and the outward normal (x, z)."""
    b = SLOT[ph][k]['bump_at']
    if ph == 'distal':
        a = math.radians(b)
        return polar(surf_r(b), b), (math.cos(a), math.sin(a))
    return (surf_x(b, ph), b), (-1.0, 0.0)


def dimple_poly(ph, k=0, out=0.3):
    """Axial section (x, z) of slot k's dimple cone (also the section at y = the dimple's y), carried `out` past the
    surface."""
    p, n = bump_axis(ph, k)
    t = (-n[1], n[0])
    r0, r1, h = DIMPLE['d'] / 2, DIMPLE['d'] / 2 - DIMPLE['h'], DIMPLE['h']
    loc = [(-r0, out), (-r0, 0.0), (-r1, -h), (r1, -h), (r0, 0.0), (r0, out)]
    return [(p[0] + a * t[0] + b * n[0], p[1] + a * t[1] + b * n[1]) for a, b in loc]


# ---------------------------------------------------------------- fin-ray P1 (RESEARCH.md 3.1, C7)
FR = dict(flank=1.0, rib=0.9, pitch=4.5, lean=15.0, fillet=0.5, end_wall=1.0)
# lean: + = the rib leans toward the tip on its way from the grip face to the back face (finray_tests convention)

# TPU numbers (estimates, NEEDS PRINT TEST): tensile modulus and friction on PETG
E_TPU = {'90A': 12.0, '95A': 26.0}           # MPa (generic datasheet range 90A ~ 10-15, 95A ~ 25-30: estimate)
MU_TPU_PETG = 0.4                            # estimate


# ---------------------------------------------------------------- fin-ray section in the envelope
def finray(ph):
    """Fin-ray section: back and front flanks, end walls along the envelope's ends, ribs leaning FR['lean'] toward the
    tip at FR['pitch']; cells = convex pieces between them with FR['fillet'] corners. Returns dict(outline, cells,
    ribs) with ribs = rib count. A recessed set: the ribs are laid out on the deep section; a cell that reaches the
    shallow part (below the proximal step / on the distal's dorsal R 8 part) keeps the flank off the shallow back face
    and off the step face (conservative: the whole cell)."""
    fl, rb, pitch, lean, wall = FR['flank'], FR['rib'], FR['pitch'], FR['lean'], FR['end_wall']
    env = envelope(ph)
    rc = RECESS.get(ph)
    if ph != 'distal':
        e, d = ENV_Z[ph], DEPTH[ph]
        x0 = deep_back(ph)
        xb, xf = x0 - fl, xfront(ph) + fl              # inner faces of the back / front flanks
        ins = ((xb + xf) / 2, (e['zb'][0] + e['zb'][1]) / 2)
        lo_end = hp_line((surf_x(e['zb'][0], ph) - SEAT, e['zb'][0]), (xfront(ph) - surf_x(e['zb'][0], ph) + SEAT, e['zf'][0] - e['zb'][0]), ins)
        hi_end = hp_line((surf_x(e['zb'][1], ph) - SEAT, e['zb'][1]), (xfront(ph) - surf_x(e['zb'][1], ph) + SEAT, e['zf'][1] - e['zb'][1]), ins)
        base = [((1.0, 0.0), xb), ((-1.0, 0.0), -xf)]
        for (n, cv) in (lo_end, hi_end):
            base.append((n, cv - wall * math.hypot(*n)))   # end wall thickness
        # ribs: centre lines through (xm, z_k), direction from front to back (+1, tan lean)
        xm = (xb + xf) / 2
        dirv = (1.0, math.tan(math.radians(lean)))
        zlo, zhi = max(e['zb'][0], e['zf'][0]) + wall, min(e['zb'][1], e['zf'][1]) - wall
        span = zhi - zlo
        nr = max(0, int(round(span / pitch)) - 1)
        zs = [zlo + span * (k + 1) / (nr + 1) for k in range(nr)]
        bounds = [None] + zs + [None]
        cells = []
        for k in range(nr + 1):
            hp = list(base)
            if bounds[k] is not None:
                p = (xm, bounds[k] + rb / 2 / math.cos(math.radians(lean)))
                hp.append(hp_line(p, dirv, (xm, bounds[k] + 10)))
            if bounds[k + 1] is not None:
                p = (xm, bounds[k + 1] - rb / 2 / math.cos(math.radians(lean)))
                hp.append(hp_line(p, dirv, (xm, bounds[k + 1] - 10)))
            cell = halfplanes(hp)
            if rc and cell and min(q[1] for q in cell) < rc['z'][0] + SEAT + fl:
                hp.append(((1.0, 0.0), -R - SEAT - fl))  # reaches below the step: the shallow back flank
                cell = halfplanes(hp)
            if len(cell) >= 3 and area(cell) > 1.0:
                cells.append(round_convex(cell, FR['fillet']))
        return dict(outline=env, cells=cells, ribs=nr, pitch=round(span / (nr + 1), 2))
    # distal tip wrap: polar about the tip centre; chords keep the cells convex (flanks >= FR['flank'] everywhere)
    r0, r1 = deep_back(ph), rfront()
    ri, ro = r0 + fl, r1 - fl
    ri_sh = R + SEAT + fl                              # shallow inner flank (dorsal R 8 part of a recessed tip)
    rm = (ri + ro) / 2
    a0 = TIP['a_end'] + math.degrees(wall / (ri_sh if rc else ri))   # end wall at the back end (>= wall at the inner flank)
    a1 = 180.0                                         # palm end: the straight part below z 144.5 is the end wall
    arc = math.radians(a1 - a0) * rm
    nr = max(0, int(round(arc / pitch)) - 1)
    phis = [a0 + (a1 - a0) * (k + 1) / (nr + 1) for k in range(nr)]
    bnd = [a0] + phis + [a1]
    pe = envelope(ph)
    end_a, end_b = pe[-1], pe[-2]                      # the palm end edge: (-r0 or recessed, zb) .. (-r1, zf) (reversed list)
    end_a, end_b = (-(R + SEAT), (rc['z'][0] + SEAT) if rc else TIP['zb']), (-r1, TIP['zf'])
    cells = []
    for k in range(nr + 1):
        p0, p1 = bnd[k], bnd[k + 1]
        mid = (p0 + p1) / 2
        pm = polar(rm, mid)
        u = (math.cos(math.radians(mid)), math.sin(math.radians(mid)))
        cell = None
        for rin in ((ri, ri_sh) if rc else (ri,)):
            hp = []
            # inner chord square to the mid radius at rin (cell side), outer chord at ro
            hp.append(((-u[0], -u[1]), -(u[0] * TIP_C[0] + u[1] * TIP_C[1] + rin)))
            hp.append(((u[0], u[1]), u[0] * TIP_C[0] + u[1] * TIP_C[1] + ro * math.cos(math.radians((p1 - p0) / 2))))
            for pa, end in ((p0, k == 0), (p1, k == nr)):
                if end and pa == a1:                  # palm end: a wall along the envelope's end edge
                    n_, cv = hp_line(end_a, (end_b[0] - end_a[0], end_b[1] - end_a[1]), pm)
                    hp.append((n_, cv - wall * math.hypot(*n_)))
                    if rc:                            # recessed straight part: keep the flank off its step face
                        hp.append(((0.0, -1.0), -(rc['z'][0] + SEAT + fl)))
                    continue
                if end:                               # back end: the wall is already in a0 (radial line)
                    ua = (math.cos(math.radians(pa)), math.sin(math.radians(pa)))
                    hp.append(hp_line(TIP_C, ua, pm))
                    continue
                # rib: centre line through (rm, pa), radial turned by `lean` so its inner end lies tip-ward (smaller phi);
                # the cell keeps rib / 2 off it
                ang = math.radians(pa + lean)
                n_, cv = hp_line(polar(rm, pa), (math.cos(ang), math.sin(ang)), pm)
                hp.append((n_, cv - rb / 2 * math.hypot(*n_)))
            cell = halfplanes(hp)
            if not rc or not cell:
                break
            # deep cell: every vertex >= the flank off the step face (radial line at the recess start angle)
            aa = [math.degrees(math.atan2(q[1] - TIP_C[1], q[0] - TIP_C[0])) % 360 for q in cell]
            rr_ = [math.hypot(q[0] - TIP_C[0], q[1] - TIP_C[1]) for q in cell]
            if all(r_ * math.sin(math.radians(a_ - rc['a'][0])) >= fl - 1e-9 for a_, r_ in zip(aa, rr_)):
                break
        if cell and len(cell) >= 3 and area(cell) > 1.0:
            cells.append(round_convex(cell, FR['fillet']))
    return dict(outline=env, cells=cells, ribs=nr, pitch=round(arc / (nr + 1), 2))


# ---------------------------------------------------------------- the fist model (2D, plane of flexion)
def core(i, P, gap, recess=True):
    """Inside phalanx i's palm-side outline (straight frame) grown by gap: block |x| <= 8, rounds R 8 at both ends,
    the child's crease (x < 0 below z_j + 8.4) open. The dorsal spurs / ears are on +X: not near the inserts. A recessed
    set (recess=True) also leaves the recess open (shrunk by gap; square corners: conservative)."""
    x, z = P[:, 0], P[:, 1]
    z0, z1 = ZJ[i], ZJ[i + 1]
    top = z1 - R if i == 2 else z1
    rect = (np.abs(x) <= R + gap) & (z >= z0 - gap) & (z <= top + gap)
    if i > 0:
        rect &= ~((x < -gap) & (z < z0 + CRE - gap))
    out = rect | (np.hypot(x, z - z0) <= R + gap) | (np.hypot(x, z - top) <= R + gap)
    rc = RECESS.get(PH[i]) if recess else None
    if rc and i != 2:
        out &= ~((x < rc['x'] - gap) & (z > rc['z'][0] + gap) & (z < rc['z'][1] - gap))
    elif rc:
        rr = np.hypot(x - TIP_C[0], z - TIP_C[1])
        assert rc['a'] == (90.0, 180.0)
        out &= ~((x < TIP_C[0] - gap) & (z > TIP_C[1]) & (rr > rc['r'] + gap))
        out &= ~((x < -rc['r'] - gap) & (z > rc['z'][0] + gap) & (z <= TIP_C[1]))
    return out


def pose(i, P, pip):
    """Straight-frame points of phalanx i -> proximal frame at PIP pip (DIP from v3's link)."""
    P = np.asarray(P, float)
    if i == 2:
        P = rot(P, np.array([0.0, ZJ[2]]), m5.dip_of_pip(pip))
    if i >= 1:
        P = rot(P, np.array([0.0, ZJ[1]]), pip)
    return P


def fist_check(sections=None, gap=GAP, pip_range=None, n=48):
    """Insert sections vs the other phalanges' outlines and vs each other over PIP (DIP coupled) from the
    extension to the flexion limit: [] = clear by gap. pip_range defaults to gen_v5's joint limits (curl stop +
    0.5 deg margin)."""
    if pip_range is None:
        import gen_v5 as v5
        pip_range = v5.limits()['PIP']
        if CUR['cap'] is not None:                    # a capped envelope set: up to the cap + 0.5 deg
            pip_range = (pip_range[0], CUR['cap'] + 0.5)
    secs = sections or {i: envelope(ph) for i, ph in enumerate(PH)}
    S = {i: samples(p) for i, p in secs.items()}
    bad = []
    for pip in np.linspace(pip_range[0], pip_range[1], n):
        W = {i: pose(i, S[i], pip) for i in S}
        for i in S:
            for j in range(3):
                if j == i:
                    continue
                Q = W[i]
                if j >= 1:
                    Q = rot(Q, np.array([0.0, ZJ[1]]), -pip)
                if j == 2:
                    Q = rot(Q, np.array([0.0, ZJ[2]]), -m5.dip_of_pip(pip))
                k = int(core(j, Q, gap).sum())
                if k:
                    bad.append((round(float(pip), 2), f'{PH[i]} insert / {PH[j]}', k))
            for j in S:
                if j <= i:
                    continue
                pj = pose(j, np.asarray(secs[j], float), pip)
                k = int((inpoly(W[i], pj) | (dseg(W[i], pj) < gap)).sum())
                if k:
                    bad.append((round(float(pip), 2), f'{PH[i]} insert / {PH[j]} insert', k))
    return bad




# ================================================================ insert designs (P1 fin-ray + P2 / P3 / P4 sets)
# Every design is a function (ph, yr) -> dict:
#   outline   2D (x, z) section extruded over yr (the piece's y range)
#   cells     2D polygons cut straight through along Y (open at both y ends)
#   feats     3D features joined on the front face (dict k = 'yz' | 'xz' | 'cone' | 'rev'), all inside envelope(ph)
#   feat_vol  their volume outside the base (mm3, from the geometry: polygon areas, frustums, Pappus)
#   walls     dict(rib, flank) the 2D wall minimums the verifier checks (None = solid section)
#   push      dict(mode = 'cell' | 'plate' | 'assumed', t = plate / skin thickness, span) for bump_numbers
#   frac      share of the front face that touches a flat / cylinder at 1 mm indentation (contact estimate)
#   ribs, notes
# The interface (slot, tongue, bump, dimple) is the same for every design; designs change only the section.

def face_window(ph, h):
    """Where front-face features of height h go: straight dict(x = base front face, z = (z0, z1)); distal dict(r = base
    front radius, a = (a0, a1)) (deg, about TIP_C)."""
    if ph != 'distal':
        return dict(x=xfront(ph) + h, z=ENV_Z[ph]['zf'])
    return dict(r=rfront() - h, a=(TIP['a_end'], 180.0))


def _poly_cv(poly):
    """(area, centroid) of a simple polygon (signed area made positive)."""
    P = np.asarray(poly, float)
    x, y = P[:, 0], P[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    a = cr.sum() / 2
    if abs(a) < 1e-12:
        return 0.0, (0.0, 0.0)
    return abs(a), ((x + x1) @ cr / (6 * a), (y + y1) @ cr / (6 * a))


def pappus(poly_uv):
    """Volume of the (u, v) profile (v >= 0 = distance from the axis) revolved 360 deg."""
    a, (u, v) = _poly_cv(poly_uv)
    return 2 * math.pi * a * v


def frustum_v(d0, d1, h):
    r0, r1 = d0 / 2, d1 / 2
    return math.pi * h / 3 * (r0 * r0 + r0 * r1 + r1 * r1)


def _ends(ph, wall):
    """Half planes of the straight envelope's two end edges moved `wall` inward (fin-ray end walls)."""
    e = ENV_Z[ph]
    xf = xfront(ph)
    ins = ((deep_back(ph) + xf) / 2, (e['zb'][0] + e['zb'][1]) / 2)
    out = []
    for k in (0, 1):
        xb = surf_x(e['zb'][k], ph) - SEAT
        n, cv = hp_line((xb, e['zb'][k]), (xf - xb, e['zf'][k] - e['zb'][k]), ins)
        out.append((n, cv - wall * math.hypot(*n)))
    return out


def _distal_ends(ph, wall, ri):
    """Distal end walls: back end a radial line at a_end + wall / ri, palm end the envelope's end edge moved wall in."""
    rc = RECESS.get(ph)
    r0, r1 = deep_back(ph), rfront()
    a0 = TIP['a_end'] + math.degrees(wall / ri)
    pm = polar((r0 + r1) / 2, (a0 + 180.0) / 2)
    ua = (math.cos(math.radians(a0)), math.sin(math.radians(a0)))
    a_, b_ = (-(R + SEAT), (rc['z'][0] + SEAT) if rc else TIP['zb']), (-r1, TIP['zf'])
    n_, cv = hp_line(a_, (b_[0] - a_[0], b_[1] - a_[1]), pm)
    return [hp_line(TIP_C, ua, pm), (n_, cv - wall * math.hypot(*n_))], a0


def shallow_clip(ph, cells, skin):
    """Recessed set: cells that reach the shallow part of the back face keep `skin` off it (and off the step face).
    Proximal: x <= -R - SEAT - skin for a cell reaching below step + SEAT + skin. Distal: a cell reaching within skin of
    the step face (radial line at the recess start) or past it gets the chord square to its mean angle at R + SEAT + skin
    (points beyond a chord at radius r lie at >= r: conservative); every cell keeps skin above the straight part's
    step face."""
    rc = RECESS.get(ph)
    if not rc:
        return cells
    out = []
    for cl in cells:
        if ph != 'distal':
            if min(q[1] for q in cl) < rc['z'][0] + SEAT + skin:
                cl = clip(cl, (1.0, 0.0), -R - SEAT - skin)
        else:
            aa = [math.degrees(math.atan2(q[1] - TIP_C[1], q[0] - TIP_C[0])) % 360 for q in cl]
            rr_ = [math.hypot(q[0] - TIP_C[0], q[1] - TIP_C[1]) for q in cl]
            if any(r_ * math.sin(math.radians(a_ - rc['a'][0])) < skin for a_, r_ in zip(aa, rr_)):
                am = math.radians(sum(aa) / len(aa))
                u = (math.cos(am), math.sin(am))
                cl = clip(cl, (-u[0], -u[1]), -(u[0] * TIP_C[0] + u[1] * TIP_C[1] + R + SEAT + skin))
            if len(cl) >= 3:
                cl = clip(cl, (0.0, -1.0), -(rc['z'][0] + SEAT + skin))
        if len(cl) >= 3:
            out.append(cl)
    return out


def finray_d(ph, yr=(-YI, YI)):
    s = finray(ph)
    return dict(outline=s['outline'], cells=s['cells'], feats=[], feat_vol=0.0, ribs=s['ribs'], pitch=s['pitch'],
                walls=dict(rib=FR['rib'], flank=FR['flank']), push=dict(mode='cell', t=FR['flank']), frac=1.0,
                notes='RESEARCH.md 3.1: flanks 1.0, ribs 0.9, pitch 4-5, lean 15 deg toward the tip, fillets 0.5')


# ---- lattice A: slicer gyroid (RESEARCH.md 3.2 A): the CAD is the solid envelope; the lattice is a slicer setting
LAT_A = dict(infill='gyroid 15-20 %', walls=2, top_layers=0, bottom_plate=1.0, frac=0.2, span=5.0)


def lattice_a(ph, yr=(-YI, YI)):
    return dict(outline=envelope(ph), cells=[], feats=[], feat_vol=0.0, ribs=None, walls=None,
                push=dict(mode='assumed', t=LAT_A['bottom_plate'], span=LAT_A['span']), frac=LAT_A['frac'],
                notes=("solid envelope in CAD; slicer: sparse infill gyroid 15-20 %, 2 walls, top shell layers 0 (open contact face), "
                       "bottom shell 1.0 on the back face (print back face down) (RESEARCH.md 3.2 A); TPU volume / contact are "
                       "of the solid envelope x infill: ESTIMATE"))


# ---- lattice B: modelled sheet core, 2.5D (RESEARCH.md 3.2 B): a sinusoidal sheet between a back and a front skin
LAT_B = dict(back=1.0, front=0.9, wall=0.9, period={'thin': 6.0, 'deep6': 7.0, 'thinfinger': 7.0}, over=0.15, prange=(6.0, 8.0))


def lat_period(ph, P0, rm=None):
    """Sheet period for phalanx ph: the set's nominal P0, or with two bumps spacing / n (n = round(spacing / P0)) so
    that a back cell lies centred under every bump (D4, two-slot interface); asserted inside research's 6 .. 8 (3.2 B).
    Distal spacing = arc length at the sheet's mid radius rm."""
    b = [SLOT[ph][k]['bump_at'] for k in slots(ph)]
    if len(b) < 2:
        return P0
    sp = abs(b[1] - b[0]) if ph != 'distal' else abs(math.radians(b[1] - b[0])) * rm
    P = sp / max(1, round(sp / P0))
    assert LAT_B['prange'][0] - 1e-9 <= P <= LAT_B['prange'][1] + 1e-9, (ph, sp, P)
    return P


def _sheet_cells(zs, xc, slope, side_x, side, wall):
    """Cells between a sheet (centre line x = xc(z), sampled at zs) and a skin face x = side_x: side +1 = the skin is
    at larger x (back), -1 = smaller x (front). The sheet edge is the centre line offset by wall / 2 square to it."""
    nrm = 1.0 / np.sqrt(1 + slope ** 2)
    ex = xc + side * wall / 2 * nrm                    # edge facing the skin
    ez = zs - side * wall / 2 * slope * nrm
    gap = side * (side_x - ex)                         # > 0: air between edge and skin
    cells, cur = [], []
    for i in range(len(zs)):
        if gap[i] > 1e-3:
            cur.append((float(ex[i]), float(ez[i])))
        elif cur:
            cells.append(cur)
            cur = []
    if cur:
        cells.append(cur)
    out = []
    for cl in cells:
        if len(cl) < 3:
            continue
        poly = cl + [(side_x, cl[-1][1]), (side_x, cl[0][1])]
        out.append(poly)
    return out


def lattice_b(ph, yr=(-YI, YI)):
    lb = LAT_B
    P0 = lb['period'][CUR['es']]
    d = DEPTH[ph]
    env = envelope(ph)
    b0 = SLOT[ph][0]['bump_at']                        # phase: a back cell centred under slot 0's bump (and so under all)
    if ph != 'distal':
        xb, xf = deep_back(ph) - lb['back'], xfront(ph) + lb['front']
        P = lat_period(ph, P0)
        C = xb - xf
        A = (C - lb['wall']) / 2 + lb['over']
        xm = (xb + xf) / 2
        e = ENV_Z[ph]
        z_a, z_b = min(e['zb'][0], e['zf'][0]) - P, max(e['zb'][1], e['zf'][1]) + P
        zs = np.linspace(z_a, z_b, int((z_b - z_a) / 0.05))
        k = 2 * math.pi / P
        xc = xm - A * np.cos(k * (zs - b0))                # back cell centred under the bump
        sl = A * k * np.sin(k * (zs - b0))
        raw = _sheet_cells(zs, xc, sl, xb, 1, lb['wall']) + _sheet_cells(zs, xc, sl, xf, -1, lb['wall'])
        hps = _ends(ph, FR['end_wall'])
        to_xz = None
    else:
        # tip wrap: the sheet's centre line in (x, z) (radius rm + A cos about TIP_C along the arc), offset square to
        # itself in (x, z) (true normals: an offset in arc-length coordinates thins the wall at the inner radius)
        r0, r1 = deep_back(ph), rfront()
        r1 *= math.cos(math.radians((180.0 - TIP['a_end']) / 28 / 2))   # the envelope's outer arc is 28 chords: their sag
        rb, rf = r0 + lb['back'], r1 - lb['front']
        C = rf - rb
        A = (C - lb['wall']) / 2 + lb['over']
        rm = (rb + rf) / 2
        P = lat_period(ph, P0, rm)
        sb = math.radians(b0 - TIP['a_end']) * rm
        s_end = math.radians(180.0 - TIP['a_end']) * rm
        k = 2 * math.pi / P
        ss = np.linspace(-P, s_end + P, int((s_end + 2 * P) / 0.05))
        rr = rm + A * np.cos(k * (ss - sb))                # sheet at the outer radius under the bump (back cell there)
        ph_ = np.radians(TIP['a_end']) + ss / rm
        cx, cz = TIP_C[0] + rr * np.cos(ph_), TIP_C[1] + rr * np.sin(ph_)
        tx, tz = np.gradient(cx), np.gradient(cz)
        tn = np.hypot(tx, tz)
        nx, nz = tz / tn, -tx / tn                         # a normal; make it point outward (away from TIP_C)
        sg = np.sign(nx * np.cos(ph_) + nz * np.sin(ph_))
        nx, nz = nx * sg, nz * sg
        raw = []
        for side, skin in ((-1, rb), (1, rf)):             # -1: back cells (inner skin), +1: front cells (outer skin)
            ex, ez = cx + side * lb['wall'] / 2 * nx, cz + side * lb['wall'] / 2 * nz
            er = np.hypot(ex - TIP_C[0], ez - TIP_C[1])
            gap = (er - skin) if side < 0 else (skin - er)
            run = []
            for i in range(len(ss) + 1):
                if i < len(ss) and gap[i] > 1e-3:
                    run.append(i)
                    continue
                if len(run) >= 3:
                    pts = [(float(ex[j]), float(ez[j])) for j in run]
                    a0_ = math.atan2(pts[-1][1] - TIP_C[1], pts[-1][0] - TIP_C[0])
                    a1_ = math.atan2(pts[0][1] - TIP_C[1], pts[0][0] - TIP_C[0])
                    if a1_ > a0_:
                        a1_ -= 2 * math.pi
                    n_ = max(2, int(abs(a0_ - a1_) * skin / 0.1))
                    pts += [(TIP_C[0] + skin * math.cos(a0_ + (a1_ - a0_) * q / n_), TIP_C[1] + skin * math.sin(a0_ + (a1_ - a0_) * q / n_))
                            for q in range(n_ + 1)]
                    raw.append(pts)
                run = []
        hps, _ = _distal_ends(ph, FR['end_wall'], R + SEAT + lb['back'] if RECESS.get(ph) else rb)
        to_xz = None
    cells = []
    for cl in raw:
        if to_xz:
            cl = to_xz(cl)
        for n, cv in hps:
            cl = clip(cl, n, cv)
            if len(cl) < 3:
                break
        if len(cl) >= 3 and area(cl) > 0.6:
            cells.append(cl)
    cells = [cl for cl in shallow_clip(ph, cells, lb['back']) if area(cl) > 0.6]
    rho = round(3.1 * lb['wall'] / P, 2)
    return dict(outline=env, cells=cells, feats=[], feat_vol=0.0, ribs=None, walls=dict(rib=lb['wall'], flank=lb['front']),
                push=dict(mode='cell', t=lb['back']), frac=1.0, period=P, amplitude=round(A, 2),
                notes=(f"2.5D sheet core: a sinusoidal sheet (period {P}, wall {lb['wall']}, amplitude {A:.2f}) between a back skin "
                       f"{lb['back']} and a front skin {lb['front']}, straight along Y (SolidCraft has no TPMS: a true gyroid also "
                       f"varies along Y); front-skin perforations left out; research's gyroid density 3.1 t/a = {rho} (UNVERIFIED)"))


# ---- chevron tread (RESEARCH.md 3.3)
CHEV = dict(w=0.9, h=0.7, pitch=2.7, v=100.0, margin=0.3)


def chevron(ph, yr=(-YI, YI)):
    cv_ = CHEV
    h = cv_['h']
    win = face_window(ph, h)
    base = envelope(ph, DEPTH[ph] - h)
    feats, vol = [], 0.0
    ylo, yhi = yr[0] + cv_['margin'], yr[1] - cv_['margin']
    if ph != 'distal':
        z0, z1 = win['z'][0] + cv_['margin'], win['z'][1] - cv_['margin']
        half = math.radians(cv_['v'] / 2)
        dz = cv_['pitch'] / math.sin(half)                 # ridge spacing along z (pitch square to the ridges)
        wz = cv_['w'] / math.sin(half)                     # ridge width along z
        cot = 1 / math.tan(half)
        ymax = max(abs(ylo), abs(yhi)) + 1
        za = z0 + 0.5 * wz
        rect = [((0, -1), -z0), ((0, 1), z1), ((-1, 0), -ylo), ((1, 0), yhi)]   # in (y, z)
        k = 0
        while za - ymax * cot < z1 + wz:
            for sg in (1, -1):
                arm = [(0.0, za + wz / 2), (sg * ymax, za + wz / 2 - ymax * cot), (sg * ymax, za - wz / 2 - ymax * cot), (0.0, za - wz / 2)]
                for n, cval in rect:
                    arm = clip(arm, n, cval)
                    if len(arm) < 3:
                        break
                if len(arm) >= 3 and area(arm) > 0.4:
                    feats.append(dict(k='yz', pts=arm, x0=win['x'] - h, x1=win['x'] + 0.05, tag=f'ridge_{k}_{"p" if sg > 0 else "n"}'))
                    vol += area(arm) * h
            za += dz
            k += 1
    else:
        r = win['r']
        a0, a1 = win['a'][0] + math.degrees(cv_['margin'] / r), win['a'][1] - math.degrees(cv_['margin'] / r)
        dphi, wphi = math.degrees(cv_['pitch'] / r), math.degrees(cv_['w'] / r)
        phi, k = a0 + wphi / 2, 0
        while phi + wphi / 2 <= a1:
            sec = f.sector(TIP_C[0], TIP_C[1], r - 0.05, r + h, phi - wphi / 2, phi + wphi / 2, n=4)
            feats.append(dict(k='xz', pts=sec, y0=ylo, y1=yhi, tag=f'ridge_{k}'))
            vol += math.radians(wphi) / 2 * ((r + h) ** 2 - r ** 2) * (yhi - ylo)
            phi += dphi
            k += 1
    return dict(outline=base, cells=[], feats=feats, feat_vol=vol, ribs=None, walls=None,
                push=dict(mode='plate', t=DEPTH[ph] - h), frac=cv_['w'] / cv_['pitch'],
                notes=(f"ridges {cv_['w']} wide, {h} high, pitch {cv_['pitch']}, V {cv_['v']} deg apex toward the tip (RESEARCH.md 3.3); "
                       f"base = depth - {h} (research 1.5: thicker here so every set fills the same envelope and the bump plate is "
                       "stiffer); distal: ridges straight along Y around the tip round; ridge-top rounds r 0.3 left out"))


# ---- soft pillars (RESEARCH.md 3.4)
PIL = dict(d0=1.2, d1=0.9, h=2.0, pitch=3.0, margin=0.3)


def pillars(ph, yr=(-YI, YI)):
    p_ = PIL
    h = p_['h']
    win = face_window(ph, h)
    base = envelope(ph, DEPTH[ph] - h)
    feats, vol = [], 0.0
    m = p_['d0'] / 2 + p_['margin']
    ylo, yhi = yr[0] + m, yr[1] - m
    v1 = frustum_v(p_['d0'], p_['d1'], h)
    dz = p_['pitch'] * math.sqrt(3) / 2
    d_in = p_['d0'] + (p_['d0'] - p_['d1']) / h * 0.05        # the cone starts 0.05 inside the base (join overlap)

    def rowsy(j):
        off = 0.0 if j % 2 == 0 else p_['pitch'] / 2
        ys = np.arange(-30, 30, p_['pitch']) + off
        return [y for y in ys if ylo - 1e-9 <= y <= yhi + 1e-9]
    if ph != 'distal':
        z0, z1 = win['z'][0] + m, win['z'][1] - m
        nz = int((z1 - z0) / dz) + 1
        zc0 = (z0 + z1) / 2 - (nz - 1) * dz / 2
        for j in range(nz):
            for y in rowsy(j):
                feats.append(dict(k='cone', base=(win['x'] + 0.05, y, zc0 + j * dz), axis=(-1.0, 0.0, 0.0), d0=d_in, d1=p_['d1'], h=h + 0.05))
                vol += v1
    else:
        r = win['r']
        a0, a1 = win['a'][0] + math.degrees(m / r), win['a'][1] - math.degrees(m / r)
        da = math.degrees(dz / r)
        nz = int((a1 - a0) / da) + 1
        ac0 = (a0 + a1) / 2 - (nz - 1) * da / 2
        for j in range(nz):
            phi = ac0 + j * da
            u = (math.cos(math.radians(phi)), math.sin(math.radians(phi)))
            p = polar(r - 0.05, phi)
            for y in rowsy(j):
                feats.append(dict(k='cone', base=(p[0], y, p[1]), axis=(u[0], 0.0, u[1]), d0=d_in, d1=p_['d1'], h=h + 0.05))
                vol += v1
    tip_a = math.pi * (p_['d1'] / 2 + (p_['d0'] - p_['d1']) / 2 / h * 0.5) ** 2   # section 1 mm below the tip (estimate: the tip
    cell = p_['pitch'] ** 2 * math.sqrt(3) / 2                                      # bends rather than compresses)
    return dict(outline=base, cells=[], feats=feats, feat_vol=vol, ribs=None, walls=None,
                push=dict(mode='plate', t=DEPTH[ph] - h), frac=round(tip_a / cell, 3), count=len(feats),
                notes=(f"cones d {p_['d0']} -> {p_['d1']}, h {h}, hex pitch {p_['pitch']} (RESEARCH.md 3.4); tip rounds r 0.4 left out; "
                       f"base = depth - {h} (research 1.5); research prints pillars UP (back face down): the tongue then needs support, "
                       "printed on the side the pillars are horizontal 2 mm cantilevers: PRINTABILITY RISK"))


# ---- shallow domes (RESEARCH.md 3.5)
DOME = dict(d=5.5, h=2.0, wall=0.9, pitch=7.0, margin=0.3)


def _dome_profile(D, h, wall, under):
    """Half profile (u = out along the axis from the base face, v = from the axis) of a hollow spherical-cap dome; the
    rim ring runs `under` into the base (join overlap / curved base). Returns (poly, Rs)."""
    Rs = ((D / 2) ** 2 + h * h) / (2 * h)
    uc = h - Rs                                        # sphere centre (u)
    n = 14
    out = []
    a_rim = math.asin(min(1.0, (D / 2) / Rs))
    for j in range(n + 1):                             # outer arc rim -> apex
        a = a_rim * (1 - j / n)
        out.append((uc + Rs * math.cos(a), Rs * math.sin(a)))
    ri_s = Rs - wall
    hi = uc + ri_s
    if hi <= 0.05:                                     # too shallow for a cavity: solid cap
        return [(-under, D / 2)] + out + [(-under, 0.0)], Rs
    v_in = math.sqrt(max(ri_s ** 2 - uc ** 2, 0.0))
    a_in = math.asin(min(1.0, v_in / ri_s))
    inner = [(uc + ri_s * math.cos(a_in * j / n), ri_s * math.sin(a_in * j / n)) for j in range(n + 1)]   # apex -> inner rim
    return [(-under, D / 2)] + out + inner + [(-under, v_in)], Rs


def domes(ph, yr=(-YI, YI)):
    dm = DOME
    h0 = dm['h']
    win = face_window(ph, h0)
    base = envelope(ph, DEPTH[ph] - h0)
    feats, vol = [], 0.0
    if ph != 'distal':
        L = win['z'][1] - win['z'][0]
        D = min(dm['d'], L - 2 * dm['margin'])
        h = min(h0, 0.35 * D) if D < dm['d'] else h0
        z0, z1 = win['z'][0] + D / 2 + dm['margin'], win['z'][1] - D / 2 - dm['margin']
    else:
        r = win['r']
        D, h = dm['d'], h0
        L = math.radians(win['a'][1] - win['a'][0]) * r
        z0, z1 = win['a'][0] + math.degrees((D / 2 + dm['margin']) / r), win['a'][1] - math.degrees((D / 2 + dm['margin']) / r)
    m = D / 2 + dm['margin']
    ylo, yhi = yr[0] + m, yr[1] - m
    ny = int((yhi - ylo) / dm['pitch'] + 1e-9) + 1
    ys = [(ylo + yhi) / 2 + (j - (ny - 1) / 2) * dm['pitch'] for j in range(ny)] if yhi >= ylo else []
    if ph != 'distal':
        nz = int((z1 - z0) / dm['pitch'] + 1e-9) + 1
        zs = [(z0 + z1) / 2 + (j - (nz - 1) / 2) * dm['pitch'] for j in range(nz)]
        under = 0.05
        prof, Rs = _dome_profile(D, h, dm['wall'], under)
        cut = clip(prof, (-1.0, 0.0), 0.0)            # the part outside the base (u >= 0)
        v1 = pappus(cut)
        for z in zs:
            for y in ys:
                feats.append(dict(k='rev', y=y, axis_o=(win['x'], y, z), axis_d=(-1.0, 0.0, 0.0),
                                  pts=[(win['x'] - u, z + v) for u, v in prof], tag=f'dome_{len(feats)}'))
                vol += v1
    else:
        da = math.degrees(dm['pitch'] / r)
        nz = int((z1 - z0) / da + 1e-9) + 1
        phis = [(z0 + z1) / 2 + (j - (nz - 1) / 2) * da for j in range(nz)]
        under = 0.05 + (D / 2) ** 2 / (2 * r) + 0.3        # the base round falls away under the rim (sagitta) + margin
        prof, Rs = _dome_profile(D, h, dm['wall'], under)
        v1 = _dome_vol_curved(prof, r)
        for phi in phis:
            u_ = (math.cos(math.radians(phi)), math.sin(math.radians(phi)))
            t_ = (-u_[1], u_[0])
            o = polar(r, phi)
            # the sketch points are rounded to 1e-4 (finger_common.fx): the axis must run exactly through the two rounded
            # profile points on it (outer and inner apex), or the revolve leaves a 1e-5 gap at the apex (SMLib refuses it)
            pts = [(round(o[0] + uu * u_[0] + vv * t_[0], 4), round(o[1] + uu * u_[1] + vv * t_[1], 4)) for uu, vv in prof]
            ia = 2 + 14
            if len(prof) > ia + 1 and abs(prof[ia][1]) < 1e-9 and abs(prof[ia - 1][1]) < 1e-9:
                a_, b_ = np.array(pts[ia - 1]), np.array(pts[ia])
                dv = (a_ - b_) / np.linalg.norm(a_ - b_)
            else:
                a_, dv = np.array(pts[ia - 1]), np.array(u_)
            for y in ys:
                feats.append(dict(k='rev', y=y, axis_o=(float(a_[0]), y, float(a_[1])), axis_d=(float(dv[0]), 0.0, float(dv[1])), pts=pts,
                                  tag=f'dome_{len(feats)}'))
                vol += v1
    a1 = math.pi * (2 * Rs * 1.0 - 1.0) if h >= 1.0 else math.pi * (D / 2) ** 2   # cap section 1 mm below the apex
    return dict(outline=base, cells=[], feats=feats, feat_vol=vol, ribs=None, walls=None,
                push=dict(mode='plate', t=DEPTH[ph] - h0), frac=round(min(1.0, a1 / dm['pitch'] ** 2), 3), count=len(feats), dome=(round(D, 2), round(h, 2)),
                notes=(f"hollow spherical caps outer d {D:.2f}, h {h:.2f}, wall {dm['wall']}, pitch {dm['pitch']} (RESEARCH.md 3.5); "
                       f"base = depth - {h0} (research 1.0); vent holes left out (closed air pocket: stiffer, UNVERIFIED); "
                       "research prints domes UP (back face down, the tongue then needs support)"))


def _dome_vol_curved(prof, r, h=0.02):
    """Volume of the revolved profile (axis = radial line of the tip round, base round radius r about TIP_C) outside
    the round: grid over (u, v) with the ring at radius v, the base surface at u where (r + u)^2 + v^2 sin^2 = r^2 ...
    numerically: sample the ring's points in 3D and count those outside the cylinder |p - TIP_C| > r (Y axis)."""
    P = np.asarray(prof)
    lo, hi = P.min(0), P.max(0)
    g = np.mgrid[lo[0]:hi[0]:h, 0:hi[1]:h].reshape(2, -1).T + h / 2
    g = g[inpoly(g, prof)]
    th = np.linspace(0, 2 * math.pi, 73)[:-1]
    vol = 0.0
    for u, v in g:
        # ring of points: axis = +u from the base point at radius r; perpendicular directions: t (in the XZ plane) and Y
        xr = r + u                                       # radial position along the axis
        xt = v * np.cos(th)                              # in-plane offset (tangent)
        outside = np.hypot(xr, xt) > r                    # Y offsets do not change the distance to the Y axis
        vol += outside.mean() * 2 * math.pi * v * h * h
    return vol


DESIGN_FNS = {'finray': finray_d, 'lattice-slicer': lattice_a, 'lattice-sheet': lattice_b, 'chevron': chevron,
              'pillars': pillars, 'domes': domes}
RANK = {'lattice-slicer': '1 (lattice A)', 'lattice-sheet': '1 (lattice B)', 'finray': '2 (reference)', 'chevron': '3',
        'pillars': '4', 'domes': '5'}


# ---------------------------------------------------------------- numbers
def section_area(res):
    """(outline - cells) area (mm2)."""
    return area(res['outline']) - sum(area(q) for q in res['cells'])


def bump_cone_v():
    return frustum_v(BUMP['d'], BUMP['d'] - 2 * BUMP['h'], BUMP['h'])


def tongue_out_area(ph, res, h=0.005):
    """Area of the tongues (all slots of ph) outside the insert's outline (each neck runs 0.4 into the back wall): grid
    over each tongue (the tongues do not overlap: the slots keep >= 1.2 apart)."""
    tot = 0.0
    for k in slots(ph):
        T = tongue_poly(ph, k)
        P = np.asarray(T)
        lo, hi = P.min(0), P.max(0)
        g = np.mgrid[lo[0]:hi[0]:h, lo[1]:hi[1]:h].reshape(2, -1).T + h / 2
        g = g[inpoly(g, T)]
        tot += float((~inpoly(g, res['outline'])).sum()) * h * h
    return tot


def insert_volume(ph, res, yr):
    """Insert volume (mm3) from the design: (section - cells + tongues outside it) x width + one bump per slot (outside
    the back face) + front features (outside the base)."""
    w = yr[1] - yr[0]
    return (section_area(res) + tongue_out_area(ph, res)) * w + len(SLOT[ph]) * bump_cone_v() + res['feat_vol']


def tpu_grams(vol, rho=1.21):
    return vol * rho / 1000


def bump_cell(ph, k, res, margin=0.9):
    """(cell, ok): the cell under slot k's bump (point 0.3 past the back skin on the bump axis) and whether the bump
    base (+- margin along the surface tangent) lies over that same cell (D4: >= 0.9 from the cell edge)."""
    p, n = bump_axis(ph, k)
    t = res['push']['t']
    ta = (-n[1], n[0])
    dd = SEAT + t + 0.3
    q0 = np.array([[p[0] + dd * n[0], p[1] + dd * n[1]]])
    cell = next((cl for cl in res['cells'] if inpoly(q0, cl)[0]), None)
    if cell is None:
        return None, False
    if ph == 'distal':                                 # along the arc at the same radius
        r_ = math.hypot(p[0] - TIP_C[0], p[1] - TIP_C[1]) + dd
        b = SLOT[ph][k]['bump_at']
        qs = np.array([polar(r_, b + s_ * math.degrees(margin / r_)) for s_ in (-1, 1)])
    else:
        qs = np.array([[q0[0, 0] + s_ * margin * ta[0], q0[0, 1] + s_ * margin * ta[1]] for s_ in (-1, 1)])
    return cell, bool(inpoly(qs, cell).all())


def bump_numbers(ph, res, grade='90A', k=0):
    """Snap bump estimate for slot k's bump (NEEDS PRINT TEST). mode cell: the back skin over the cell under the bump
    as a fixed-fixed beam (k = 192 E I / span^3); plate: the solid plate as a cantilever from the nearest tongue's mouth
    edge to the bump (k = 3 E I / a^3); assumed: lattice A, a 1.0 plate over an assumed 5.0 cell. Width 2 x the bump
    base. Push-out force over a 45 deg bump flank with friction mu. Asserts (cell modes) that the bump lies over a cell
    with the bump base >= 0.9 from its edges (D4)."""
    E, mu = E_TPU[grade], MU_TPU_PETG
    p, n = bump_axis(ph, k)
    b = 2 * BUMP['d']
    pm = res['push']
    t = pm['t']
    if pm['mode'] == 'cell' and ph in BUMP_ON_SOLID:
        cell, ok = bump_cell(ph, k, res)
        if not ok:                                     # D4 waived (user 2026-12-10): the bump on solid TPU -> plate model
            pm = dict(mode='plate', t=DEPTH[ph])
            t = pm['t']
    if pm['mode'] == 'cell':
        cell, ok = bump_cell(ph, k, res)
        assert cell is not None, f'{ph}: bump {k} is not over a cell'
        assert ok, f'{ph}: bump {k} base is not 0.9 inside its cell'
        C = np.asarray(cell)
        ta = (-n[1], n[0]) if ph == 'distal' else (0.0, 1.0)   # extent along the local tangent at the bump
        s = C @ np.array(ta)
        span = float(s.max() - s.min())
        kk = 192 * E * b * t ** 3 / 12 / span ** 3
        model = f'fixed-fixed skin t {t} over span {span:.2f}'
    elif pm['mode'] == 'assumed':
        span = pm['span']
        kk = 192 * E * b * t ** 3 / 12 / span ** 3
        model = f'ASSUMED fixed-fixed plate t {t} over span {span}'
    else:
        # distance along the surface from the nearest tongue's mouth edge to the bump axis
        sp = []
        for j in slots(ph):
            d = slot_dims(ph, j)
            if ph == 'distal':
                sp.append(abs(math.radians(SLOT[ph][k]['bump_at'] - SLOT[ph][j]['phi'])) * surf_r(SLOT[ph][j]['phi']) - d['mouth'] / 2)
            else:
                sp.append(abs(p[1] - slot_frame(ph, j)[0][1]) - d['mouth'] / 2)
        span = min(sp)
        kk = 3 * E * b * t ** 3 / 12 / span ** 3
        model = f'cantilever plate t {t:.2f} from the tongue mouth edge, a {span:.2f}'
    # in series: the TPU column under the bump compresses (k = E A / (t + h), A = the bump's mean section); it caps a
    # short stiff plate (the middle's bump sits 1.2 from the tongue)
    ab = math.pi * ((BUMP['d'] - BUMP['h']) / 2) ** 2
    kc = E * ab / (t + BUMP['h'])
    kb = kk
    kk = 1 / (1 / kb + 1 / kc)
    defl = BUMP['h'] - SEAT
    N = kk * defl
    th = math.radians(45.0)
    push = N * (math.tan(th) + mu) / (1 - mu * math.tan(th))
    return dict(span=round(span, 2), t=round(t, 2), k=round(kk, 2), k_bend=round(kb, 2), k_comp=round(kc, 2), deflection=round(defl, 2), N=round(N, 2),
                push_out_N=round(push, 1), ride_mm=round(9.0 - BUMP_Y, 2), model=model)


def push_out(ph, res, grade='90A'):
    """(per bump [N], total [N]): all bumps of one insert piece leave their dimples together when it is pushed along Y."""
    per = [bump_numbers(ph, res, grade, k)['push_out_N'] for k in slots(ph)]
    return per, round(sum(per), 1)


def contact(ph, frac=1.0):
    """Contact estimate (mm2), rigid indentation 1 mm into the front face, width 2 YI: flat = the whole front face
    (distal: chord of the outer round 2 sqrt(2 r1 1)), cylinder D30 = chord 2 sqrt(2 R_eff 1) capped at the face; x the
    design's touching share frac. ESTIMATE (no TPU softness model)."""
    w = 2 * YI
    Rc = 15.0
    if ph != 'distal':
        L = ENV_Z[ph]['zf'][1] - ENV_Z[ph]['zf'][0]
        flat, cyl = L * w, min(2 * math.sqrt(2 * Rc * 1.0), L) * w
    else:
        r1 = rfront()
        reff = 1 / (1 / r1 + 1 / Rc)
        flat, cyl = 2 * math.sqrt(2 * r1 * 1.0) * w, 2 * math.sqrt(2 * reff * 1.0) * w
    return dict(flat=round(flat * frac), cyl=round(cyl * frac))


# ---------------------------------------------------------------- walls between the cuts (2D, the D5 thresholds)
def material_pts(i, poly, h=0.02, recess=True):
    """Grid points (x, z) of poly inside phalanx i's palm-side material (core, the recess open)."""
    P = np.asarray(poly)
    lo, hi = P.min(0), P.max(0)
    g = np.mgrid[lo[0]:hi[0]:h, lo[1]:hi[1]:h].reshape(2, -1).T + h / 2
    g = g[inpoly(g, poly)]
    return g[core(i, g, 0.0, recess)]


def _mind(A, B, chunk=4000):
    if not len(A) or not len(B):
        return 99.0
    best = 1e9
    for i in range(0, len(A), chunk):
        d = np.sqrt(((A[i:i + chunk, None, :] - B[None, :, :]) ** 2).sum(-1)).min()
        best = min(best, float(d))
    return best


def cut_walls(ph, h=0.03):
    """Thinnest material between the cuts of phalanx ph in the plane of flexion: slot / slot (the ridge), slot / dimple,
    dimple / dimple, and each cut / the recess step faces (the material outside the recess is the wall: distance to
    the region removed by the recess). Distances between the cut regions inside the material (grid h, so the
    true wall is >= value - h). Returns [(label, value, threshold, tag)]."""
    i = PH.index(ph)
    cuts = [(f'slot {k}', material_pts(i, slot_poly(ph, k), h)) for k in slots(ph)]
    cuts += [(f'dimple {k}', material_pts(i, dimple_poly(ph, k), h)) for k in slots(ph)]
    out = []
    for a in range(len(cuts)):
        for b in range(a + 1, len(cuts)):
            la, lb_ = cuts[a][0], cuts[b][0]
            w = _mind(cuts[a][1], cuts[b][1])
            out.append((f'{la} / {lb_}', round(w, 3), WALL_USER, 'user floor 1.2 (2026-12-10)'))
    surf = {f'slot {k}': slot_frame(ph, k)[0] for k in slots(ph)} | {f'dimple {k}': bump_axis(ph, k)[0] for k in slots(ph)}
    for la, A in cuts:
        if in_recess(ph, surf[la]):
            continue                                   # a cut on the recessed face opens into the recess: no wall to its steps
        for lr, seg in step_faces(ph):
            out.append((f'{la} / {lr}', round(float(dseg(A, np.asarray(seg)).min()) if len(A) else 99.0, 3), WALL_USER,
                        'user floor 1.2 (2026-12-10)'))
    return out


def in_recess(ph, p):
    """Is the surface point p (x, z) on the recessed face of phalanx ph?"""
    rc = RECESS.get(ph)
    if not rc:
        return False
    if ph != 'distal':
        return abs(p[0] - rc['x']) < 1e-6
    return abs(math.hypot(p[0] - TIP_C[0], p[1] - TIP_C[1]) - rc['r']) < 1e-6


def step_faces(ph):
    """[(label, (a, b))]: the recess's step faces as segments (x, z) (outside faces next to the cuts)."""
    rc = RECESS.get(ph)
    if not rc:
        return []
    if ph != 'distal':
        return [(f'recess step z {z_}', ((-R, z_), (rc['x'], z_))) for z_ in rc['z']]
    a0 = rc['a'][0]
    return [(f'recess step {a0:g} deg', (polar(rc['r'], a0), polar(R, a0))),
            (f'recess step z {rc["z"][0]:g}', ((-R, rc['z'][0]), (-rc['r'], rc['z'][0])))]


def layout_report(es=None):
    """Print the interface layout of the set in use (or es): slots, dimples, walls between the cuts, bumps over cells."""
    if es:
        use(es)
    print(f'== layout {CUR["es"]} (slots {ENVSETS[CUR["es"]]["slots"]})')
    ok = True
    for ph in PH:
        for k in slots(ph):
            d = slot_dims(ph, k)
            print(f'  {ph} slot {k}: {SLOT[ph][k]}, mouth {d["mouth"]:.2f}, undercut {d["undercut"]:.2f}')
        for lab, w, th, tag in cut_walls(ph):
            flag = 'ok' if w >= th - 0.03 else 'LOW'
            ok &= flag == 'ok'
            print(f'    wall {lab}: {w:.2f} (>= {th}, {tag}) {flag}')
        for key in ('finray', 'lattice-sheet'):
            res = DESIGN_FNS[key](ph)
            for k in slots(ph):
                cell, ok_ = bump_cell(ph, k, res)
                ok &= ok_ or ph in BUMP_ON_SOLID
                print(f'    {key} bump {k} at {SLOT[ph][k]["bump_at"]}: over a cell {cell is not None}, base 0.9 inside {ok_}')
    return ok


def report(key, pieces='one'):
    rows = {}
    for ph in PH:
        tot = 0.0
        for pc in PIECES[pieces]:
            res = DESIGN_FNS[key](ph, pc['y'])
            tot += insert_volume(ph, res, pc['y'])
        res = DESIGN_FNS[key](ph)
        rows[ph] = dict(depth=DEPTH[ph], vol=round(tot, 1), g=round(tpu_grams(tot), 2), cells=len(res['cells']), feats=len(res['feats']),
                        ribs=res['ribs'], contact=contact(ph, res['frac']),
                        push90=push_out(ph, res, '90A'), push95=push_out(ph, res, '95A'))
    return rows


if __name__ == '__main__':
    ok = True
    for es in ENVSETS:
        use(es)
        fc = fist_check()
        ok &= not fc
        print('==', es, 'fist:', fc[:3] or 'clear')
        ok &= layout_report()
        keys = DESIGN_FNS if es != 'thinfinger' else ('finray', 'lattice-sheet')
        for key in keys:
            for ph, v in report(key).items():
                print(f'  {key:15s} {ph:8s}', v)
    use('thin')
    assert ok, 'a fist / wall / bump-over-cell check failed (see above)'
