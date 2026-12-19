"""Pillow pads: crowned, round-ended TPU inserts on the v5 pad interface (concept, no part numbers).

User (2026-12-14): "The pads are all very box like, what about more rounded pads, like pillows? That will also allow for
some more room to curl".

A pillow insert keeps the box insert's interface exactly (back face, slots, tongues, bumps, y range): only the front
(grip) side changes. Its section = the box envelope (padsv5.envelope) cut by a convex PILLOW REGION:
  straight pads (proximal, middle): front x(z) = xf + crown * s^2, s = (z - zc) / (half the front-face length): the grip
      face is the box's at the centre and `crown` lower at the box's front corners; ends = the envelope's end lines;
  distal tip wrap: r(phi) = r1 - crown * s^2 about the tip centre, s over the arc a_end .. 180 deg; ends = the radial line
      at a_end and the palm end edge;
  then every corner of that convex region is rounded with radius `r_end` (inset by r_end, Minkowski-outset by r_end:
      exact for a convex polygon; the crown stays where its own curvature radius is larger).
The peak depth stays the box's (6.5 / 7.5 / 6.5 on the slim finger), so a pillow lies inside the box envelope and every
envelope-based check (fist, seat, insertion) still holds; what it gains is room at the corners (study()).

Inner structures (my choice, not the user's):
  'finray'  padsv5's fin-ray cells (same ribs, lean, pitch, back flank), each clipped by the pillow region inset by the
            flank (the front flank follows the crown and the round ends), corners re-rounded 0.5;
  'hollow'  air cells: the cell under each snap bump stays (bump over a cell, D4), every other cell of a straight pad is
            merged into one chamber (convex hull of the cells, clipped again); the distal merges neighbouring cell pairs
            into chambers (a hull over more than ~60 deg of the wrap would cut the back flank; each chamber is also kept
            outside the inner flank by the tangent chord at its mid angle). Walls between chambers = the fin-ray ribs.
Register: DESIGN_FNS keys below are added to padsv5.DESIGN_FNS on import (padsv5.py itself is not edited).
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import padsv5 as pd  # noqa: E402

FL = 1.0            # front flank / end wall along the pillow (padsv5 FR flank and end_wall)
FILLET = 0.5        # cell corners (padsv5 FR fillet)
NSEG = 64           # crown samples per pad
CROWN1 = {'proximal': 1.0, 'middle': 1.0, 'distal': 1.0}
CROWN2 = {'proximal': 1.0, 'middle': 2.0, 'distal': 2.0}   # proximal held at 1.0: at 1.5 its lower snap bump (z 73.8, below
#   the palm step where the pad is 4.5 deep) loses the cell under it (bump-over-cell rule D4); study 2026-12-14
PILLOWS = {         # key -> crown per phalanx (drop of the grip face at the box's front corners), corner round, inner structure
    'pillow-finray-c1': dict(inner='finray', crown=CROWN1, r_end=2.0),
    'pillow-hollow-c2': dict(inner='hollow', crown=CROWN2, r_end=2.0),
    'pillow-finray-c2': dict(inner='finray', crown=CROWN2, r_end=2.0),
}
WEB = dict(t=pd.FR['rib'], margin=0.9, extra=0.1)   # hollow: webs 0.9 (fin-ray rib), square to the faces; the snap cell
#   reaches bump base radius + margin (D4) + extra past the bump axis


# ---------------------------------------------------------------- convex polygon helpers (counter-clockwise lists)
def ccw(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return list(poly) if a > 0 else list(poly)[::-1]


def edges_hp(poly):
    """Half planes (n, c) with n . p <= c of a convex CCW polygon (outward normals, unit)."""
    out = []
    P = ccw(poly)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        if ln < 1e-9:
            continue
        n = (dy / ln, -dx / ln)
        out.append((n, n[0] * a[0] + n[1] * a[1]))
    return out


def clip_cvx(poly, cvx):
    """poly (any simple polygon) cut by the convex polygon cvx (Sutherland-Hodgman over cvx's half planes)."""
    out = list(poly)
    for n, cv in edges_hp(cvx):
        out = pd.clip(out, n, cv)
        if len(out) < 3:
            return []
    return out


def inset(cvx, r):
    return pd.halfplanes([(n, cv - r) for n, cv in edges_hp(cvx)])


def outset(cvx, r, da=6.0):
    """Minkowski sum of a convex CCW polygon with a disk r, as a polygon inside it: every vertex becomes arc points between
    its edges' normals, all ON the arc (chords lie inside: the result never grows past the true round). A vertex that
    turns less than 2 da gets one point (the arc's middle): two points r x (turn) apart made 0.004 mm edges and a 76 MB
    STL (PW3, 2026-12-14)."""
    P = ccw(dedup(cvx))
    m = len(P)
    out = []
    for i in range(m):
        a, b, c_ = P[i - 1], P[i], P[(i + 1) % m]
        n0 = math.atan2(-(b[0] - a[0]), b[1] - a[1])          # outward normal angle of edge a-b
        n1 = math.atan2(-(c_[0] - b[0]), c_[1] - b[1])
        d = (n1 - n0) % (2 * math.pi)
        if math.degrees(d) < 2 * da:
            out.append((b[0] + r * math.cos(n0 + d / 2), b[1] + r * math.sin(n0 + d / 2)))
            continue
        k = max(2, int(math.ceil(math.degrees(d) / da)))
        out += [(b[0] + r * math.cos(n0 + d * j / k), b[1] + r * math.sin(n0 + d * j / k)) for j in range(k + 1)]
    return thin(out)


def round_cvx(cvx, r):
    """Convex polygon with every corner rounded r (inset, then outset: exact up to the arc chords, never larger)."""
    ins = inset(cvx, r)
    return outset(thin(ins), r) if len(ins) >= 3 else []


def thin(P, tol=0.03):
    """Drop vertices closer than tol to the last kept one (a convex polygon only shrinks: every wall check still holds)."""
    out = []
    for q in P:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > tol:
            out.append((float(q[0]), float(q[1])))
    while len(out) > 3 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


def dedup(P, tol=1e-6):
    out = []
    for q in P:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > tol:
            out.append((float(q[0]), float(q[1])))
    while len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


def hull(P):
    P = sorted(set((round(p[0], 9), round(p[1], 9)) for p in P))
    if len(P) < 3:
        return P

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


# ---------------------------------------------------------------- the pillow region
def crown_of(crown, ph):
    return crown[ph] if isinstance(crown, dict) else crown


def region(ph, crown, r_end):
    """Convex pillow region (x, z) of phalanx ph, corners rounded r_end. Contains the insert's back side (it reaches
    3 mm behind the back face), so envelope(ph) cut by it changes only the front and the ends. crown: number or
    {phalanx: number}."""
    c = crown_of(crown, ph)
    if ph != 'distal':
        e = pd.ENV_Z[ph]
        xf = pd.xfront(ph)
        z0, z1 = e['zf']
        zc, hl = (z0 + z1) / 2, (z1 - z0) / 2
        xb = pd.deep_back(ph) + 3.0
        zs = np.linspace(min(e['zb'][0], z0) - 4.0, max(e['zb'][1], z1) + 4.0, NSEG + 1)
        front = [(xf + c * ((z - zc) / hl) ** 2, z) for z in zs]
        P = hull(front + [(xb, zs[0]), (xb, zs[-1])])
        for n, cv in pd._ends(ph, 0.0):                # the envelope's end lines
            P = pd.clip(P, n, cv)
    else:
        r1 = pd.rfront()
        a0, a1 = pd.TIP['a_end'], 180.0
        am, ha = (a0 + a1) / 2, (a1 - a0) / 2
        pts = [pd.polar(max(r1 - c * ((a - am) / ha) ** 2, 0.5), a) for a in np.linspace(a0 - 30.0, a1 + 30.0, NSEG + 1)]
        P = hull(pts + [pd.TIP_C])
        hps, _ = pd._distal_ends('distal', 0.0, pd.deep_back('distal'))
        for n, cv in hps:
            P = pd.clip(P, n, cv)
    return round_cvx(P, r_end)


def outline(ph, crown, r_end):
    """The pillow insert's section: envelope(ph) cut by the pillow region (back face and interface unchanged)."""
    return dedup(clip_cvx(pd.envelope(ph), region(ph, crown, r_end)))


def crown_report(ph, crown, r_end):
    """Depth (grip face to the deepest back face) at the pad centre and at the box's front corners."""
    o = np.asarray(outline(ph, crown, r_end))
    if ph != 'distal':
        e = pd.ENV_Z[ph]
        out = {}
        for lab, z in (('centre', sum(e['zf']) / 2), ('corner lo', e['zf'][0]), ('corner hi', e['zf'][1])):
            # front x at z: smallest x of the outline's crossings
            xs = []
            for i in range(len(o)):
                a, b = o[i], o[(i + 1) % len(o)]
                if (a[1] - z) * (b[1] - z) <= 0 and a[1] != b[1]:
                    xs.append(a[0] + (z - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
            out[lab] = round(pd.deep_back(ph) - min(xs), 2) if xs else 0.0
        return out
    r = np.hypot(o[:, 0] - pd.TIP_C[0], o[:, 1] - pd.TIP_C[1])
    return {'max': round(float(r.max()) - pd.deep_back('distal'), 2)}


# ---------------------------------------------------------------- inner structures
def _round_cells(cells):
    out = []
    for q in cells:
        if len(q) >= 3 and pd.area(q) > 1.0:
            q = round_cvx(hull(q), FILLET)
            if len(q) >= 3 and pd.area(q) > 1.0:
                out.append(q)
    return out


def _clipped_cells(ph, crown, r_end):
    """padsv5 fin-ray cells cut by the pillow region inset by FL, corners re-rounded FILLET (cells stay convex)."""
    s = pd.finray(ph)
    inner = inset(region(ph, crown, r_end), FL)
    return _round_cells([clip_cvx(cl, inner) for cl in s['cells']]), s


def _hollow_cells(ph, crown, r_end):
    """Air cells: a snap cell at each bump (it reaches WEB margin past the bump base along the pad, D4) behind a web
    square to the faces, the rest one chamber (distal: two, split at the mid angle: a chord-bounded cell over more than
    ~60 deg of the wrap would thicken its back skin a lot at the ends). Back flank, end walls and the shallow-part rule
    as padsv5.finray."""
    inner = inset(region(ph, crown, r_end), FL)
    reach = pd.BUMP['d'] / 2 + WEB['margin'] + WEB['extra']      # bump axis to the snap cell's web face, along the pad
    rc = pd.RECESS.get(ph)
    cells = []
    if ph != 'distal':
        e = pd.ENV_Z[ph]
        zc = sum(e['zf']) / 2
        cuts = []                                                 # (z_lo, z_hi) of each web
        for k in pd.slots(ph):
            b = pd.SLOT[ph][k]['bump_at']
            if ph in pd.BUMP_ON_SOLID:                            # the middle: bump on solid TPU (user 2026-12-10), no snap cell
                continue
            if b < zc:
                lo = b + reach
                if rc and lo < rc['z'][0] + pd.SEAT + FL:          # a chamber above the step must start past it (deep back flank)
                    lo = max(lo, rc['z'][0] + pd.SEAT + FL - WEB['t'])
                cuts.append((lo, lo + WEB['t']))
            else:
                cuts.append((b - reach - WEB['t'], b - reach))
        cuts.sort()
        bounds = [-1e3] + [v for cz in cuts for v in cz] + [1e3]
        base = [((1.0, 0.0), pd.deep_back(ph) - FL)] + [(n, cv - pd.FR['end_wall']) for n, cv in pd._ends(ph, 0.0)]
        for i in range(0, len(bounds), 2):
            hp = base + [((0.0, -1.0), -bounds[i]), ((0.0, 1.0), bounds[i + 1])]
            cl = pd.halfplanes(hp)
            if rc and cl and min(q[1] for q in cl) < rc['z'][0] + pd.SEAT + FL:
                cl = pd.halfplanes(hp + [((1.0, 0.0), -pd.R - pd.SEAT - FL)])
            cells.append(clip_cvx(cl, inner) if cl else [])
        return _round_cells(cells), len(cuts)
    # distal: radial webs
    r0 = pd.deep_back(ph)
    rin = r0 + FL
    hps, a0 = pd._distal_ends(ph, pd.FR['end_wall'], rin)
    webs = []
    for k in pd.slots(ph):
        b = pd.SLOT[ph][k]['bump_at']
        rt = pd.surf_r(b) + pd.SEAT + FL + 0.3                    # D4 test radius
        edge = b - math.degrees(reach / rt) if b > (a0 + 180.0) / 2 else b + math.degrees(reach / rt)
        off = math.degrees(math.asin(WEB['t'] / 2 / rt))
        webs.append(edge - off if b > (a0 + 180.0) / 2 else edge + off)
    lo_w = min(webs) if webs else 180.0
    webs.append((a0 + lo_w) / 2)                                  # splits the chamber in two
    edges = sorted(webs)
    bnd = [a0] + edges + [180.0]
    for i in range(len(bnd) - 1):
        pa, pb = bnd[i], bnd[i + 1]
        mid = math.radians((pa + pb) / 2)
        u = (math.cos(mid), math.sin(mid))
        hp = list(hps) + [((-u[0], -u[1]), -(u[0] * pd.TIP_C[0] + u[1] * pd.TIP_C[1] + rin))]
        pm = pd.polar((rin + pd.rfront()) / 2, (pa + pb) / 2)
        for ang, is_web in ((pa, i > 0), (pb, i < len(bnd) - 2)):
            if not is_web:
                continue
            ua = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
            n_, cv = pd.hp_line(pd.TIP_C, ua, pm)
            cells_hp = (n_, cv - WEB['t'] / 2 * math.hypot(*n_))
            hp.append(cells_hp)
        cl = pd.halfplanes(hp)
        cells.append(clip_cvx(cl, inner) if cl else [])
    return _round_cells(cells), len(edges)


def pillow_finray(key):
    P = PILLOWS[key]

    def fn(ph, yr=(-pd.YI, pd.YI)):
        cells, s = _clipped_cells(ph, P['crown'], P['r_end'])
        c = crown_of(P['crown'], ph)
        return dict(outline=outline(ph, P['crown'], P['r_end']), cells=cells, feats=[], feat_vol=0.0, ribs=s['ribs'], pitch=s['pitch'],
                    walls=dict(rib=pd.FR['rib'], flank=pd.FR['flank']), push=dict(mode='cell', t=pd.FR['flank']), frac=1.0,
                    crown=c, r_end=P['r_end'],
                    notes=(f"pillow: grip face crowned {c} (box face at the centre, {c} lower at the box corners), corners R "
                           f"{P['r_end']}; fin-ray ribs as P1 (flank 1.0, rib 0.9, lean 15, pitch 4-5) ending on a front flank that "
                           "follows the crown"))
    fn.__name__ = key.replace('-', '_')
    return fn


def pillow_hollow(key):
    P = PILLOWS[key]

    def fn(ph, yr=(-pd.YI, pd.YI)):
        cells, nweb = _hollow_cells(ph, P['crown'], P['r_end'])
        c = crown_of(P['crown'], ph)
        return dict(outline=outline(ph, P['crown'], P['r_end']), cells=cells, feats=[], feat_vol=0.0, ribs=None, webs=nweb,
                    walls=dict(rib=WEB['t'], flank=pd.FR['flank']), push=dict(mode='cell', t=pd.FR['flank']), frac=1.0,
                    crown=c, r_end=P['r_end'],
                    notes=(f"hollow pillow: crown {c}, corners R {P['r_end']}; walls 1.0, {nweb} webs 0.9 square to the faces: a snap "
                           "cell under each bump (D4), the rest one air chamber (distal: two)"))
    fn.__name__ = key.replace('-', '_')
    return fn


DESIGN_FNS = {k: (pillow_finray(k) if v['inner'] == 'finray' else pillow_hollow(k)) for k, v in PILLOWS.items()}
pd.DESIGN_FNS.update(DESIGN_FNS)
pd.RANK.update({k: 'pillow' for k in DESIGN_FNS})


# ---------------------------------------------------------------- curl study (2D, padsv5's fist model)
import contextlib  # noqa: E402


@contextlib.contextmanager
def dip_closed_form():
    """padsv5.pose with the slim DIP link's closed-form four-bar (verify_v5_slim._dip_curve) instead of fingerv5's table
    (which ends at PIP 96): the closure scan runs past the PIP stop. Same values on the table (checked: 0.000 at 0 .. 96)."""
    import fingerv5 as m5
    import gen_v5_slim as s
    import verify_v5_slim as vs
    old = m5.dip_of_pip
    m5.dip_of_pip = lambda p: float(vs._dip_curve(s.P1_SLIM, s.D1_SLIM, [p])[0])
    try:
        for p in (0.0, 45.0, 92.8, 96.0):
            assert abs(m5.dip_of_pip(p) - old(p)) < 1e-3, p
        yield
    finally:
        m5.dip_of_pip = old


def min_gap(sections, pip, lo=0.0, hi=3.0, tol=0.01):
    """Largest gap g (bisection) with padsv5.fist_check clear at this one PIP (pads vs pads and vs the phalanges)."""
    if pd.fist_check(sections, gap=lo, pip_range=(pip, pip), n=1):
        return -1.0
    while hi - lo > tol:
        m = (lo + hi) / 2
        if pd.fist_check(sections, gap=m, pip_range=(pip, pip), n=1):
            hi = m
        else:
            lo = m
    return round(lo, 2)


def closure(sections, gap, p0=88.0, p1=115.0, step=0.25):
    """First PIP (DIP coupled) where fist_check is no longer clear at `gap`, scanning p0 .. p1; None = clear."""
    p = p0
    while p <= p1 + 1e-9:
        if pd.fist_check(sections, gap=gap, pip_range=(p, p), n=1):
            return round(p, 2)
        p += step
    return None


def first_contact_pair(sections, pip, gap):
    return sorted({x[1] for x in pd.fist_check(sections, gap=gap, pip_range=(pip, pip), n=1)})


def pad_gaps(sections, pip):
    """Min distance between the posed insert sections, per pair (-1 = overlap)."""
    S = {i: pd.samples(p, 0.05) for i, p in sections.items()}
    res = {}
    for i, j in ((0, 1), (0, 2), (1, 2)):
        A = pd.pose(i, S[i], pip)
        B = pd.pose(j, np.asarray(sections[j]), pip)
        res[f'{pd.PH[i]}/{pd.PH[j]}'] = -1.0 if pd.inpoly(A, B).any() else round(float(pd.dseg(A, B).min()), 2)
    return res


def sections_of(key):
    return {i: (pd.envelope(ph) if key == 'box' else pd.DESIGN_FNS[key](ph)['outline']) for i, ph in enumerate(pd.PH)}


def study(keys=('box',) + tuple(PILLOWS), stop=92.8):
    """Box (envelope) vs each pillow: pad-to-pad gaps at the PIP stop, the PIP where any pad first comes within GAP / 0
    of a pad or phalanx (closure scan past the stop, closed-form DIP) and the pair that touches first, section areas."""
    rows = {}
    with dip_closed_form():
        for key in keys:
            secs = sections_of(key)
            r = dict(pad_gaps_at_stop=pad_gaps(secs, stop), min_gap_at_stop=min_gap(secs, stop),
                     pip_at_gap=closure(secs, pd.GAP), pip_at_touch=closure(secs, 0.0))
            r['first_pair_gap'] = first_contact_pair(secs, r['pip_at_gap'], pd.GAP) if r['pip_at_gap'] else []
            r['first_pair_touch'] = first_contact_pair(secs, r['pip_at_touch'], 0.0) if r['pip_at_touch'] else []
            r['area'] = {ph: round(pd.area(secs[i]), 1) for i, ph in enumerate(pd.PH)}
            rows[key] = r
    return rows


def depth_room(key, ph, step=0.25, dmax=3.0):
    """How much deeper (peak) the pads of `key` on ph could go, the others fixed, and still clear padsv5's fist check
    (GAP, PIP to the stop + 0.5): 0.0 = none. An option for the README, not built."""
    base = pd.DEPTH[ph]
    best = 0.0
    try:
        d = step
        while d <= dmax + 1e-9:
            pd.DEPTH[ph] = base + d
            if pd.fist_check(sections_of(key)):
                break
            best = d
            d += step
    finally:
        pd.DEPTH[ph] = base
    return best
