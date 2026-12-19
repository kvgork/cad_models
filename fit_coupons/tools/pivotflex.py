"""Rigid-pivot flexure test coupons (fit_coupons/v3c_rigid-pivot-flex): geometry, FE model, predictions.

User (2026-12-18), after the drum coupons (fit_coupons/v3b_drum-flex, GRIP-9034): "these can also move in x and y those
need to be constrained, only rotation should be possible". Variants chosen by the user (all four):
  R1 butterfly pivot (Henein et al. 2003: 4 elementary pivots in series, 8 blades whose lines all pass through the axis,
     folded; parasitic shift of one pair of stages cancels the other's)
  R2 cartwheel with long leaves (two leaves crossing at the axis, JOINED there: one plane, prints as walls)
  R3 drum + steel centre pin (v3b D1 drum leaves as the return spring, a D3 dowel on the axis locates it)
  R4 trapezoid four-bar (two leaves whose lines meet at the pivot; one elementary pivot of R1)

    python3 fit_coupons/tools/pivotflex.py            # predictions -> fit_coupons/tools/pivotflex_results.json

Coupon frame = v3's (flexhinge.py): hinge axis Z = build direction, pivot at x 0 y 0, arm +Y, base -Y, bed face z 0.
Every flexure here is PLANAR: all leaves and bodies are prisms z 0 .. H, so every leaf is an upright wall from the bed
(no bridge, no crossing at different heights, bending in the layers). Polar angle a: from +Y toward +X (as drumflex).

Why these layouts and not "longer drums": a straight leaf on a line through the pivot bends with end moments
k * EI theta / (2 l) ... strain k theta t / (2 l): k = 1 when the pivot is at mid-leaf (the v3 cross-springs; they cross
at different heights), k = 4 + 6 r_in / l when the pivot lies outside the leaf (r_in = radius of its inner end: RCC,
butterfly, four-bar) and the cartwheel (crossing at the pivot, joined) has strain theta t / l. A leaf that does not
point at the pivot is stretched by the rotation. So in one plane the in-plane stiffness (leaves loaded along their
length for any x / y load) costs ~2-5 x the strain of a cross-spring of the same length; the butterfly pays it back by
sharing the rotation over 4 stages, the cartwheel and the four-bar by long leaves (they reach into the base / arm).

Models: 2D co-rotational beams (the flexsway.Plane element, as drumflex.FE) generalised to free intermediate rigid
bodies and shared free nodes; 3D linear frame (flexsway.beam12, rigid links to each body's master at the pivot) for the
off-axis loads and flexsway_v5e.buckle for buckling. E PLA 3500 / PETG 2000 MPa and the loads are flexsway's.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import flexhinge as fh  # noqa: E402  (v3 geometry; read only)
import drumflex as df  # noqa: E402  (v3b drum geometry + FE; read only)

fs = fh.fs
OUT = os.path.join(HERE, 'pivotflex_results.json')
G = 9.81
H = fh.H
STOP = fh.STOP
EXT = 0.6                # leaf ends run this far into their bodies
GAP = 0.6                # drawn gap leaf-body / body-body (slots 20.8 deep)
HOLD = 121.0             # N mm, v5e brake hold (2 x 71.1 x 0.85): flexure torque at 20 deg must stay below
XSC09 = dict(shift_unloaded20=0.233, Fz14=0.22, Fz60=0.17, Fy5=0.24, torque20=65.8, strain20=0.0086)
R_ENV = 12.0             # v5e flexure envelope round the sway axis (drumflex.envelope(), 20.8 long)


# ----------------------------------------------------------------------------- 2D helpers
def u_(a):
    a = math.radians(a)
    return np.array([math.sin(a), math.cos(a)])


def n_(a):
    a = math.radians(a)
    return np.array([math.cos(a), -math.sin(a)])


def P(r, a, s=0.0):
    """Point at radius r on the line through the pivot at polar angle a, offset s along n(a) (toward larger a)."""
    return r * u_(a) + s * n_(a)


def mx(poly):
    return [(-x, y) for x, y in poly][::-1]


def my(poly):
    return [(x, -y) for x, y in poly][::-1]


def sector(r0, r1, a0, a1, step=3.0):
    n = max(int(abs(a1 - a0) / step) + 1, 3)
    A = np.linspace(a0, a1, n)
    return [tuple(P(r1, a)) for a in A] + [tuple(P(r0, a)) for a in A[::-1]]


def clip(poly, a, sign, s0):
    """Sutherland-Hodgman: keep the part of poly where sign * (p . n(a) - s0) >= 0."""
    nn = n_(a)
    out = []
    m = len(poly)
    for i in range(m):
        p, q = np.array(poly[i]), np.array(poly[(i + 1) % m])
        fp, fq = sign * (p @ nn - s0), sign * (q @ nn - s0)
        if fp >= 0:
            out.append(tuple(p))
        if (fp >= 0) != (fq >= 0):
            w = fp / (fp - fq)
            out.append(tuple(p + w * (q - p)))
    return dedupe(out)


def dedupe(poly, tol=1e-3):
    out = []
    for p in poly:
        if not out or math.dist(p, out[-1]) > tol:
            out.append((float(p[0]), float(p[1])))
    if len(out) > 2 and math.dist(out[0], out[-1]) <= tol:
        out.pop()
    return out


def clip_line(poly, p0, p1, keep_left=True):
    """Keep the part of poly left (keep_left) or right of the directed line p0 -> p1."""
    d = np.subtract(p1, p0)
    nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    s0 = float(np.dot(nrm, p0))
    a = math.degrees(math.atan2(nrm[0], nrm[1]) - math.pi / 2) % 360.0     # n(a) = nrm
    return clip(poly, a, 1 if keep_left else -1, s0 if keep_left else s0)


def region(r0, r1, a0, a1, cons):
    """Annular sector r0..r1, a0..a1 clipped by half-planes cons = [(line angle, sign, s0)]."""
    p = sector(r0, r1, a0, a1)
    for a, sg, s0 in cons:
        p = clip(p, a, sg, s0)
    return p


def leaf_poly(p0, p1, t, e0=EXT, e1=EXT):
    return fh.leaf_rect(tuple(p0), tuple(p1), t, ext=0.0) if not (e0 or e1) else _rect_ext(p0, p1, t, e0, e1)


def _rect_ext(p0, p1, t, e0, e1):
    d = np.subtract(p1, p0)
    L = np.linalg.norm(d)
    u = d / L
    nn = np.array([-u[1], u[0]])
    a, b = np.asarray(p0) - u * e0, np.asarray(p1) + u * e1
    h = t / 2
    return [tuple(map(float, x)) for x in (a + nn * h, b + nn * h, b - nn * h, a - nn * h)]


def area(poly):
    a = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        a += x0 * y1 - x1 * y0
    return abs(a) / 2


def rotT(poly, phi, d=(0.0, 0.0)):
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    P_ = np.asarray(poly, float)
    return np.c_[c * P_[:, 0] - s * P_[:, 1] + d[0], s * P_[:, 0] + c * P_[:, 1] + d[1]]


# ----------------------------------------------------------------------------- coupon outlines (v3 + new root faces)
NOSHIFT = ((0.0, 0.0), (0.0, 0.0))


def pads(shift=NOSHIFT):
    """(P_in, P_out) of the +x pad: the +x leg's underside at -STOP plus the FE pivot shift there (shift[1] at -STOP;
    shift[0] at +STOP is used for the -x pad)."""
    sh = shift[1]
    pi = fh.rot((fh.AI, fh.LEG_Y), -STOP)
    po = fh.rot((fh.AO, fh.LEG_Y), -STOP)
    return (pi[0] + sh[0], pi[1] + sh[1]), (po[0] + sh[0], po[1] + sh[1])


def face_slots(R, a_from, a_to, slots, n_per_deg=1.0 / 3.0):
    """Points of an arc of radius R from a_from to a_to (deg, either direction) with radial slots cut into the material
    beyond R: slots = [(a_s, r_root, w_R, w_root)]: a slot along the line a_s from R out to r_root, half width w_R at R
    tapering to w_root at the root (the leaf end there is joined to the material beyond r_root)."""
    sgn = 1 if a_to > a_from else -1
    pts = []
    cuts = []
    for sl in sorted(slots, key=lambda s: sgn * s[0]):
        a_s, r_root, wR, w0 = sl[:4]
        mids = sorted(sl[4]) if len(sl) > 4 else []          # optional [(r, half width)] between R and the root
        da = math.degrees(math.asin(min(wR / R, 0.99)))
        cuts.append((a_s - sgn * da, a_s + sgn * da, a_s, r_root, wR, w0, mids))
    a = a_from
    end_open = False
    for i, (c0, c1, a_s, r_root, wR, w0, mids) in enumerate(cuts):
        sg1 = -1 if sgn > 0 else 1
        r_in = math.sqrt(max(R * R - wR * wR, 0.0))
        prof = [(r_in, wR)] + [(r, w) for r, w in mids if r_in < r < r_root] + [(r_root, w0)]
        side_in = [tuple(P(r, a_s, sg1 * w)) for r, w in prof]
        side_out = [tuple(P(r, a_s, -sg1 * w)) for r, w in prof[::-1]]
        if sgn * (c0 - a) > 0:
            n = max(int(abs(c0 - a) * n_per_deg) + 1, 2)
            pts += [tuple(P(R, x)) for x in np.linspace(a, c0, n)]
        else:
            side_in = side_in[1:]          # the slot opens before the arc starts: run straight in from the corner before
        if i == len(cuts) - 1 and sgn * (a_to - c1) <= 0:
            side_out = side_out[:-1]       # ... or past its end: run straight out to the corner after
            end_open = True
        pts += side_in + side_out
        a = c1
    if not end_open:
        n = max(int(abs(a_to - a) * n_per_deg) + 1, 2)
        pts += [tuple(P(R, x)) for x in np.linspace(a, a_to, n)]
    return dedupe(pts)


def simple(poly):
    """True if the closed polygon has no two non-adjacent edges that touch or cross."""
    Q = np.asarray(poly, float)
    n = len(Q)
    A, B = Q, np.roll(Q, -1, 0)

    def orient(p, q, r):
        return np.sign((q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0]))
    for i in range(n):
        j = np.arange(i + 2, n if i > 0 else n - 1)
        if not len(j):
            continue
        o1 = orient(A[i], B[i], A[j])
        o2 = orient(A[i], B[i], B[j])
        o3 = orient(A[j], B[j], A[i][None])
        o4 = orient(A[j], B[j], B[i][None])
        hit = (o1 * o2 <= 0) & (o3 * o4 <= 0)
        col = (o1 == 0) & (o2 == 0)
        if col.any():                       # collinear pairs: overlap only if their extents along the line overlap
            d = B[i] - A[i]
            t0 = (A[j] - A[i]) @ d
            t1 = (B[j] - A[i]) @ d
            hit &= ~col | ((np.maximum(t0, t1) >= 0) & (np.minimum(t0, t1) <= d @ d))
        if hit.any():
            return False
    return True


def base_poly(R_base, slots=(), shift=((0.0, 0.0), (0.0, 0.0))):
    """v3 base block (front y -24, sides, pads) with its root face = arc R_base between the pads (+ leaf slots)."""
    (pix, piy), (pox, poy) = pads(shift)
    (mix_, miy), (mox, moy) = pads((shift[1], shift[0]))
    mix_, mox = -mix_, -mox
    a_r = math.degrees(math.atan2(pix, piy)) + 4.0
    a_l = 360.0 - (math.degrees(math.atan2(-mix_, miy)) + 4.0)
    face = face_slots(R_base, a_r, a_l, slots)
    return [(-fh.BASE_X, fh.BASE_Y0), (fh.BASE_X, fh.BASE_Y0), (fh.BASE_X, poy), (pox, poy), (pix, piy)] + face + \
        [(mix_, miy), (mox, moy), (-fh.BASE_X, moy)]


ARM_JOIN_Y = 4.0         # the arm's root arc meets the leg inner faces at this y (short step out to the leg face)


def arm_poly(R_arm, slots=()):
    """v3 arm block (legs, top, chamfers) with its pocket bottom = arc R_arm about the pivot (+ leaf slots)."""
    AO, AI, LY, T, C = fh.AO, fh.AI, fh.LEG_Y, fh.ARM_TOP, fh.ARM_CH
    a_e = math.degrees(math.acos(ARM_JOIN_Y / R_arm))
    face = face_slots(R_arm, -a_e, a_e, slots)
    return [(-AO, LY), (-AI, LY), (-AI, ARM_JOIN_Y)] + face + [(AI, ARM_JOIN_Y), (AI, LY), (AO, LY), (AO, T - C),
                                                               (AO - C, T), (-(AO - C), T), (-AO, T - C)]


# ----------------------------------------------------------------------------- layouts
class Layout:
    """bodies: {name: [polygon, ...]} ('F' fixed = base side, 'M' = arm side, others free intermediate rigid bodies);
    leaves: [dict(name, pts (centre line, >= 2 points), t, a, b, e0, e1)] with a / b = body name or 'node:<key>' (a
    shared free node, e.g. the cartwheel centre); coupon: base / arm outline functions for this layout."""

    def __init__(self, vid):
        self.vid = vid
        self.bodies = {}
        self.leaves = []
        self.base = None
        self.arm = None
        self.notes = {}

    def add(self, body, poly):
        if len(poly) >= 3 and area(poly) > 1e-3:
            self.bodies.setdefault(body, []).append(poly)

    def leaf(self, name, p0, p1, t, a, b, e0=EXT, e1=EXT, mid=None):
        pts = [tuple(map(float, p0))] + ([tuple(map(float, m)) for m in mid] if mid else []) + [tuple(map(float, p1))]
        self.leaves.append(dict(name=name, pts=pts, t=t, a=a, b=b, e0=e0, e1=e1))

    def leaf_polys(self):
        """CAD outline per leaf: rectangle with its ends run EXT into the bodies (a shared free node: no extension)."""
        out = []
        for lf in self.leaves:
            e0 = 0.0 if lf['a'].startswith('node:') else lf['e0']
            e1 = 0.0 if lf['b'].startswith('node:') else lf['e1']
            out.append((lf['name'], _rect_ext(lf['pts'][0], lf['pts'][-1], lf['t'], e0, e1)))
        return out


def butterfly(p, coupon=True):
    """R1: Henein-style butterfly in one plane. 4 elementary pivots in series F -> I1 -> B2 -> I3 -> M; each is a pair of
    blades mirrored about the arm axis, on lines through the pivot. Lower half (F, I1, B2):
      P1 (blade line a 180 +- al1): inner end on I1's band (r rho2), outer end in F's cap (r r_o)
      P2 (line a 180 +- al2):        inner end on the core B2 (r rhoB), outer end in I1's hook (r r_o)
      F wedge between the two P1 slots, from r rho2 + gap; I1 = band (rhoB + gap .. rho2) + two arms between P1 and
      P2 slots + hooks over P2's outer ends; B2 = the core disc r <= rhoB (holds P2 and P3).
    Upper half = the lower one mirrored about y = 0 (I3, P3, P4, M). Folded: each intermediate body holds one blade at
    its inner end and the next at its outer end, so every blade runs nearly the whole radius."""
    L = Layout(p['id'])
    al1, al2, t1, t2 = p['al1'], p['al2'], p['t1'], p['t2']
    g, rB, wb, r_o, wc, RZ = p['gap'], p['rhoB'], p['wband'], p['r_o'], p['wcap'], p['RZ']
    h1, h2 = t1 / 2, t2 / 2
    rho1, rho2 = rB + g, rB + g + wb
    RF = p.get('RF', RZ + g + 0.4)          # F / M wedges and caps run this far (into the base / arm block)
    a1, a2 = 180.0 + al1, 180.0 + al2       # lower-left lines
    b1, b2 = 180.0 - al1, 180.0 - al2       # lower-right lines
    lower = {'F': [], 'I1': [], 'B2': []}
    # I1 band (through the bottom, between the two P2 slots)
    lower['I1'].append(region(rho1, rho2, 90.0, 270.0, [(a2, -1, -(h2 + g)), (b2, 1, h2 + g)]))
    # I1 arms (left; right = mirror) : main below the F cap, main above it (narrowed), hook over P2's outer end
    left = []
    left.append(region(rho2 - 0.3, r_o - g, 180.0, 270.0, [(a1, 1, h1 + g), (a2, -1, -(h2 + g))]))
    left.append(region(r_o - g - 0.3, RZ, 180.0, 270.0, [(a1, 1, h1 + wc + g), (a2, -1, -(h2 + g))]))
    left.append(region(r_o, RZ, 180.0, 270.0, [(a1, 1, h1 + wc + g), (a2, 1, -(h2 + g) - 0.3), (a2, -1, h2 + wc)]))
    lower['I1'] += left + [mx(q) for q in left]
    # F wedge (between the P1 slots) and caps over P1's outer ends
    lower['F'].append(region(rho2 + g, RF, 90.0, 270.0, [(a1, -1, -(h1 + g)), (b1, 1, h1 + g)]))
    capl = region(r_o, RF, 180.0, 270.0, [(a1, 1, -(h1 + g) - 0.3), (a1, -1, h1 + wc)])
    lower['F'] += [capl, mx(capl)]
    lower['B2'].append(sector(0.0, rB, 0.0, 360.0, 3.0)[:121])
    for nm, polys in lower.items():
        for q in polys:
            L.add(nm, q)
    for q in lower['F']:
        L.add('M', my(q))
    for q in lower['I1']:
        L.add('I3', my(q))
    # blades (centre lines from the inner to the outer end)
    for side, A1, A2 in (('l', a1, a2), ('r', b1, b2)):
        L.leaf(f'P1{side}', P(rho2, A1), P(r_o, A1), t1, 'I1', 'F')
        L.leaf(f'P2{side}', P(rB, A2), P(r_o, A2), t2, 'B2', 'I1')
        L.leaf(f'P3{side}', _my(P(rB, A2)), _my(P(r_o, A2)), t2, 'B2', 'I3')
        L.leaf(f'P4{side}', _my(P(rho2, A1)), _my(P(r_o, A1)), t1, 'I3', 'M')
    if coupon:
        L.base = base_poly(p['R_base'])
        L.arm = arm_poly(p['R_arm'])
    L.notes = dict(rho1=rho1, rho2=rho2, RF=RF)
    return L


def butterfly2(p, coupon=True):
    """R1 as Henein's butterfly (ESMATS 2003, fig. 3): block 2 is the 'butterfly', a bow-tie whose waist runs through the
    pivot along X and whose wings fill the sides; blocks 1 / 3 are small bands just below / above the waist. Lower half:
      I1 band (r <= rho2, below y = -(wB + gap_w)) holds the INNER ends of P1 and P2;
      P1 (line a 180 +- al1): outer end in the F cap (F wedge between the two P1 slots, from r rho2 + gap);
      P2 (line a 180 +- al2): outer end in a hook of the B2 wing.
    Stage 1 (F -> I1) moves its inner end, stage 2 (I1 -> B2) its outer end: their parasitic shifts are opposite, so
    they cancel (the paper's 'centre shift compensation between stages'). Upper half = mirror (I3, P3, P4, M)."""
    L = Layout(p['id'])
    al1, al2, t1, t2 = p['al1'], p['al2'], p['t1'], p['t2']
    g, wB, rho2, r_o, wc, RZ = p['gap'], p['wB'], p['rho2'], p['r_o'], p['wcap'], p['RZ']
    gw = p['gap_w']                        # waist to band (they turn theta / 4 against each other)
    h1, h2 = t1 / 2, t2 / 2
    RF = p.get('RF', RZ + g + 0.4)
    a1, a2, b1, b2 = 180.0 + al1, 180.0 + al2, 180.0 - al1, 180.0 - al2
    db = p.get('band_over', 1.2)           # band runs this far (mm, along s) past the P2 line
    lower = {'F': [], 'I1': [], 'B2': []}
    band = region(0.0, rho2, 90.0, 270.0, [(90.0, 1, wB + gw), (a2, -1, h2 + db), (b2, 1, -(h2 + db))])
    lower['I1'].append(band)
    r_o1 = p.get('r_o1', r_o)              # P1 / P4 outer end: past the base / arm root arc -> in a slot there
    long1 = coupon and r_o1 > p['R_base']
    # F wedge sides: gap g at r_o1, g + taper at the wedge tip (P1's inner end swings with I1 against F)
    tp = p.get('taper', 0.0)
    r_tip = rho2 + g
    wedge = sector(r_tip, RF if not long1 else p['R_base'] + 0.4, 90.0, 270.0)
    wedge = clip_line(wedge, P(r_tip, a1, -(h1 + g + tp)), P(r_o1, a1, -(h1 + g)), keep_left=True)
    wedge = clip_line(wedge, P(r_tip, b1, h1 + g + tp), P(r_o1, b1, h1 + g), keep_left=False)
    lower['F'].append(wedge)
    if not long1:
        capl = region(r_o1, RF, 180.0, 270.0, [(a1, 1, -(h1 + g) - 0.3), (a1, -1, h1 + wc)])
        lower['F'] += [capl, mx(capl)]
    # B2: waist + wings (left; right = mirror), wings start beyond the P2 / P3 slots, hooks over their outer ends
    xw = RZ
    waist = [(-xw * 0.7, -wB), (xw * 0.7, -wB), (xw * 0.7, wB), (-xw * 0.7, wB)]
    # wings: beyond the P2 / P3 slots, outside the band's reach (r >= rho2 + g); the two halves overlap 5 deg past
    # the horizontal so they join
    wing_lo = region(rho2 + g, RZ, 180.0, 272.5, [(a2, 1, h2 + g)])
    wing_hi = [(x, -y) for x, y in wing_lo][::-1]
    hook = region(r_o, RZ, 180.0, 270.0, [(a2, 1, -(h2 + wc)), (a2, -1, h2 + g + 0.3)])
    left = [wing_lo, wing_hi, hook, my(hook)]
    lower['B2'] += [waist] + left + [mx(q) for q in left]
    for nm, polys in lower.items():
        for q in polys:
            L.add(nm, q)
    for q in lower['F']:
        L.add('M', my(q))
    L.add('I3', my(band))
    for side, A1, A2 in (('l', a1, a2), ('r', b1, b2)):
        L.leaf(f'P1{side}', P(rho2, A1), P(r_o1, A1), t1, 'I1', 'F')
        L.leaf(f'P2{side}', P(rho2, A2), P(r_o, A2), t2, 'I1', 'B2')
        L.leaf(f'P3{side}', _my(P(rho2, A2)), _my(P(r_o, A2)), t2, 'I3', 'B2')
        L.leaf(f'P4{side}', _my(P(rho2, A1)), _my(P(r_o1, A1)), t1, 'I3', 'M')
    if coupon:
        sl = [(a1, r_o1, h1 + g + p['slot_dev'], h1 + g), (b1, r_o1, h1 + g + p['slot_dev'], h1 + g)] if long1 else []
        L.base = base_poly(p['R_base'], sl, p.get('pad_shift', NOSHIFT))
        L.arm = arm_poly(p['R_arm'], [(-al1, r_o1, h1 + g + p['slot_dev'], h1 + g),
                                      (al1, r_o1, h1 + g + p['slot_dev'], h1 + g)] if long1 else [])
    return L


def _my(pt):
    return np.array([pt[0], -pt[1]])


def cartwheel(p, coupon=True):
    """R2: two straight leaves crossing at the pivot at +-beta from the arm axis, JOINED there (one plane). Leaf A runs
    from the base root (a 180 + beta, r Lb) through the pivot to the arm root (a beta, r La); leaf B mirrored. The base
    and arm hold the roots at the bottom of slots cut from their root arcs (R_base / R_arm) out to Lb / La."""
    L = Layout(p['id'])
    be, t, Lb, La = p['beta'], p['t'], p['Lb'], p['La']
    for nm, ab, aa in (('A', 180.0 + be, be), ('B', 180.0 - be, -be)):
        L.leaf(f'{nm}b', P(Lb, ab), (0.0, 0.0), t, 'F', 'node:c')
        L.leaf(f'{nm}a', (0.0, 0.0), P(La, aa), t, 'node:c', 'M')
    if coupon:
        wb = [(180.0 + be, Lb, p['slot_R'], t / 2 + GAP), (180.0 - be, Lb, p['slot_R'], t / 2 + GAP)]
        wa = [(be, La, p['slot_R'], t / 2 + GAP), (-be, La, p['slot_R'], t / 2 + GAP)]
        L.base = base_poly(p['R_base'], wb, p.get('pad_shift', NOSHIFT))
        L.arm = arm_poly(p['R_arm'], wa)
    return L


def fourbar(p, coupon=True):
    """R4: trapezoid four-bar reduced to its V: a tongue of the arm reaches down to the pivot; two leaves run from its
    tip (r rT) down into the base at +-al from -Y, so their lines meet at the pivot (the virtual pivot of the four-bar
    sits at the tongue tip). The base holds the roots (r Lr) at the bottom of two slots from its root arc."""
    L = Layout(p['id'])
    al, t, rT, Lr, wT = p['al'], p['t'], p['rT'], p['Lr'], p['wT']
    L.add('M', sector(0.0, rT, 0.0, 360.0, 3.0)[:121])
    L.add('M', [(-wT, 0.0), (wT, 0.0), (p['wT_top'], p['R_arm'] + 0.4), (-p['wT_top'], p['R_arm'] + 0.4)])
    for nm, a in (('l', 180.0 + al), ('r', 180.0 - al)):
        L.leaf(f'V{nm}', P(rT, a), P(Lr, a), t, 'M', 'F')
    if coupon:
        mids = [(r, t / 2 + w) for r, w in p.get('slot_prof', ())]
        L.base = base_poly(p['R_base'], [(180.0 + al, Lr, p['slot_R'], t / 2 + GAP, mids),
                                         (180.0 - al, Lr, p['slot_R'], t / 2 + GAP, mids)], p.get('pad_shift', NOSHIFT))
        L.arm = arm_poly(p['R_arm'])
    return L


# ----------------------------------------------------------------------------- generalised 2D co-rotational FE
class GFE:
    """flexsway.Plane / drumflex.FE element with free intermediate rigid bodies and shared free nodes.
    q = [arm ux, uy] + [body ux, uy, phi] per intermediate body + [ux, uy, theta] per free node; the arm's rotation is
    prescribed (phi), 'F' is fixed. Body rotations are about the pivot (0, 0)."""

    def __init__(self, layout, mat='PLA', n=16, E=None):
        self.Em = E if E is not None else fs.E[mat]
        X, el, own = [], [], []
        shared = {}
        self.leafids = []
        self.leaf_t = []

        def node(p, owner):
            if owner.startswith('node:'):
                if owner not in shared:
                    X.append(tuple(map(float, p)))
                    own.append(owner)
                    shared[owner] = len(X) - 1
                return shared[owner]
            X.append(tuple(map(float, p)))
            own.append(owner)
            return len(X) - 1
        for lf in layout.leaves:
            pts = np.asarray(lf['pts'], float)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
            ss = np.linspace(0, s[-1], n + 1)
            q = np.c_[np.interp(ss, s, pts[:, 0]), np.interp(ss, s, pts[:, 1])]
            ids = [node(q[0], lf['a'])] + [node(q[i], 'free') for i in range(1, n)] + [node(q[-1], lf['b'])]
            for a, b in zip(ids[:-1], ids[1:]):
                d = np.subtract(X[b], X[a])
                el.append((a, b, self.Em * H * lf['t'], self.Em * H * lf['t'] ** 3 / 12, float(np.hypot(*d)),
                           float(math.atan2(d[1], d[0])), lf['t']))
            self.leafids.append(ids)
            self.leaf_t.append(lf['t'])
        self.X = np.array(X)
        self.N = len(X)
        self.own = own
        e = np.array(el, float)
        self.ei, self.ej = e[:, 0].astype(int), e[:, 1].astype(int)
        self.EA, self.EI, self.L0, self.b0, self.te = e[:, 2], e[:, 3], e[:, 4], e[:, 5], e[:, 6]
        self.bodies = sorted({o for o in own if o not in ('F', 'M', 'free') and not o.startswith('node:')})
        self.freen = [i for i in range(self.N) if own[i] == 'free' or own[i].startswith('node:')]
        self.nq = 2 + 3 * len(self.bodies) + 3 * len(self.freen)
        self.bidx = {b: 2 + 3 * k for k, b in enumerate(self.bodies)}
        self.fidx = {i: 2 + 3 * len(self.bodies) + 3 * k for k, i in enumerate(self.freen)}
        self.idx = np.stack([3 * self.ei, 3 * self.ei + 1, 3 * self.ei + 2, 3 * self.ej, 3 * self.ej + 1, 3 * self.ej + 2], 1)
        self.armn = np.array([i for i in range(self.N) if own[i] == 'M'], int)

    def body_motion(self, q, phi, b):
        """(ux, uy, rotation rad) of body b."""
        if b == 'F':
            return 0.0, 0.0, 0.0
        if b == 'M':
            return q[0], q[1], phi
        k = self.bidx[b]
        return q[k], q[k + 1], q[k + 2]

    def U(self, q, phi):
        U = np.zeros((self.N, 3))
        for i in range(self.N):
            o = self.own[i]
            if i in self.fidx:
                k = self.fidx[i]
                U[i] = q[k:k + 3]
            elif o != 'F':
                ux, uy, ph = self.body_motion(q, phi, o)
                c, s = math.cos(ph), math.sin(ph)
                x, y = self.X[i]
                U[i] = (ux + c * x - s * y - x, uy + s * x + c * y - y, ph)
        return U

    def J(self, q, phi):
        Jm = np.zeros((3 * self.N, self.nq))
        Hd = []                                    # (node, dof of phi) for the second-derivative term
        for i in range(self.N):
            o = self.own[i]
            if i in self.fidx:
                k = self.fidx[i]
                Jm[3 * i:3 * i + 3, k:k + 3] = np.eye(3)
            elif o == 'M':
                Jm[3 * i, 0] = Jm[3 * i + 1, 1] = 1.0
            elif o != 'F':
                k = self.bidx[o]
                ph = q[k + 2]
                c, s = math.cos(ph), math.sin(ph)
                x, y = self.X[i]
                Jm[3 * i, k] = Jm[3 * i + 1, k + 1] = 1.0
                Jm[3 * i, k + 2] = -s * x - c * y
                Jm[3 * i + 1, k + 2] = c * x - s * y
                Jm[3 * i + 2, k + 2] = 1.0
                Hd.append((i, k + 2, -(c * x - s * y), -(s * x + c * y)))
        return Jm, Hd

    def _elf(self, xi, yi, ti, xj, yj, tj):
        return df.FE._elf(self, xi, yi, ti, xj, yj, tj)

    def _state(self, U):
        Pn = self.X + U[:, :2]
        return [Pn[self.ei, 0], Pn[self.ei, 1], U[self.ei, 2], Pn[self.ej, 0], Pn[self.ej, 1], U[self.ej, 2]]

    def internal(self, U):
        f, _ = self._elf(*self._state(U))
        Fv = np.zeros(3 * self.N)
        np.add.at(Fv, self.idx.ravel(), f.ravel())
        return Fv

    def tangent(self, U):
        return df.FE.tangent(self, U)

    def solve(self, phi, F, q0, tol=1e-8, it=60):
        q = q0.copy()
        Fv = np.zeros(self.nq)
        Fv[:2] = F
        for _ in range(it):
            Uu = self.U(q, phi)
            Jm, Hd = self.J(q, phi)
            fi = self.internal(Uu)
            r = Jm.T @ fi - Fv
            if np.abs(r).max() < tol:
                return q, True
            K = Jm.T @ self.tangent(Uu) @ Jm
            for i, k, dx, dy in Hd:
                K[k, k] += fi[3 * i] * dx + fi[3 * i + 1] * dy
            dq = np.linalg.solve(K, r)
            # cap the step (rotations of free bodies / nodes)
            mxs = np.abs(dq).max()
            if mxs > 0.5:
                dq *= 0.5 / mxs
            q = q - dq
        Jm, _ = self.J(q, phi)
        r = Jm.T @ self.internal(self.U(q, phi)) - Fv
        return q, bool(np.abs(r).max() < 1e-5)

    def moment(self, q, phi):
        Uu = self.U(q, phi)
        f = self.internal(Uu).reshape(-1, 3)
        p = self.X[self.armn] + Uu[self.armn, :2]
        ff = f[self.armn]
        return float((p[:, 0] * ff[:, 1] - p[:, 1] * ff[:, 0] + ff[:, 2]).sum())

    def strains(self, q, phi):
        _, (Nf, M1, M2) = self._elf(*self._state(self.U(q, phi)))
        eb = np.maximum(np.abs(M1), np.abs(M2)) * (self.te / 2) / self.EI
        return eb + np.abs(Nf / self.EA)

    def strain(self, q, phi):
        return float(self.strains(q, phi).max())

    def axial(self, q, phi):
        _, (Nf, _, _) = self._elf(*self._state(self.U(q, phi)))
        return Nf

    def nodes(self, q, phi):
        return self.X + self.U(q, phi)[:, :2]


def path(M, F=(0.0, 0.0), to=STOP, step=1.0, every=None):
    """Rows (phi, ux, uy, torque, strain, q) from 0 to +-to; None if a step does not converge."""
    rows = []
    q0 = np.zeros(M.nq)
    if F != (0.0, 0.0):
        q0, ok = M.solve(0.0, F, q0)
        if not ok:
            return None
    rows.append((0.0, q0[0], q0[1], M.moment(q0, 0.0), M.strain(q0, 0.0), q0))
    for sg in (1, -1):
        q = q0.copy()
        for ph in np.arange(step, to + 1e-9, step):
            q, ok = M.solve(math.radians(sg * ph), F, q)
            if not ok:
                return None
            rows.append((sg * ph, q[0], q[1], M.moment(q, math.radians(sg * ph)), M.strain(q, math.radians(sg * ph)), q.copy()))
    return sorted(rows, key=lambda r: r[0])


# ----------------------------------------------------------------------------- clearance of the deformed layout
def _seg_d(Pts, A, B):
    """distance of points Pts (n,2) to segments A->B (m,2): (n,m)."""
    d = B - A
    L2 = (d ** 2).sum(1)
    L2[L2 == 0] = 1e-12
    w = Pts[:, None, :] - A[None]
    s = np.clip((w * d[None]).sum(2) / L2[None], 0, 1)
    c = A[None] + s[..., None] * d[None]
    return np.sqrt(((Pts[:, None, :] - c) ** 2).sum(2))


def _inside(Pts, poly):
    from matplotlib.path import Path
    return Path(np.asarray(poly)).contains_points(Pts)


def poly_dist(A, B):
    """Smallest distance between polygons A and B (0 if they overlap), from densified edges."""
    def dens(p, step=0.15):
        p = np.asarray(p, float)
        out = []
        for a, b in zip(p, np.roll(p, -1, 0)):
            n = max(int(np.hypot(*(b - a)) / step), 1)
            out.append(a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None])
        return np.vstack(out)
    A, B = np.asarray(A, float), np.asarray(B, float)
    if _inside(A[:1], B).any() or _inside(B[:1], A).any():
        return 0.0
    da, db = dens(A), dens(B)
    if _inside(da, B).any() or _inside(db, A).any():
        return 0.0
    return float(min(_seg_d(da, B, np.roll(B, -1, 0)).min(), _seg_d(db, A, np.roll(A, -1, 0)).min()))


def body_polys(L, M, q, phi):
    """{body: [moved polygons]} including the coupon base ('F') and arm ('M') outlines when present."""
    out = {}
    for b, polys in list(L.bodies.items()) + ([('F', [L.base])] if L.base else []) + ([('M', [L.arm])] if L.arm else []):
        ux, uy, ph = M.body_motion(q, phi, b)
        out.setdefault(b, []).extend(rotT(p, math.degrees(ph), (ux, uy)) for p in polys)
    return out


def clearances(L, M, q, phi, skip=1.0):
    """Smallest gaps at one state: leaf-leaf (different leaves; nodes within `skip` of a leaf's ends left out unless
    the two leaves share no end body), leaf to every body (nodes within skip + EXT of the leaf's own root bodies left
    out for that body), and body-body (different bodies)."""
    Pn = M.nodes(q, phi)
    bp = body_polys(L, M, q, phi)
    res = dict(leaf_leaf=9e9, leaf_body=9e9, body_body=9e9, arm_base=9e9, where={})
    segs = []
    for k, ids in enumerate(M.leafids):
        A = Pn[ids]
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(M.X[ids], axis=0).T))]
        segs.append((A, s))
    for i, (A, sA) in enumerate(segs):
        ti = M.leaf_t[i]
        lfi = L.leaves[i]
        keep = (sA > skip) & (sA < sA[-1] - skip)
        for j in range(i + 1, len(segs)):
            B, sB = segs[j]
            if lfi['a'].startswith('node:') and lfi['a'] in (L.leaves[j]['a'], L.leaves[j]['b']) or \
               lfi['b'].startswith('node:') and lfi['b'] in (L.leaves[j]['a'], L.leaves[j]['b']):
                kA = (sA > 3.0) & (sA < sA[-1] - 3.0)       # joined at a shared node: compare away from it
                kB = (sB > 3.0) & (sB < sB[-1] - 3.0)
            else:
                kA, kB = keep, (sB > skip) & (sB < sB[-1] - skip)
            d = _seg_d(A[kA], B[:-1][kB[:-1] | kB[1:]] if kB.any() else B[:-1], B[1:][kB[:-1] | kB[1:]] if kB.any() else B[1:])
            g = float(d.min()) - (ti + M.leaf_t[j]) / 2
            if g < res['leaf_leaf']:
                res['leaf_leaf'] = g
                res['where']['leaf_leaf'] = (lfi['name'], L.leaves[j]['name'])
        for b, polys in bp.items():
            own = b in (lfi['a'], lfi['b'])
            kk = (sA > skip + EXT) & (sA < sA[-1] - skip - EXT) if own else np.ones(len(sA), bool)
            if lfi['a'] == b and not own:
                pass
            pts = A[kk]
            if not len(pts):
                continue
            for pg in polys:
                pg = np.asarray(pg)
                ins = _inside(pts, pg)
                g = -1.0 if ins.any() else float(_seg_d(pts, pg, np.roll(pg, -1, 0)).min()) - ti / 2
                if g < res['leaf_body']:
                    res['leaf_body'] = g
                    res['where']['leaf_body'] = (lfi['name'], b)
    names = sorted(bp)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            key = 'arm_base' if (a, b) == ('F', 'M') else 'body_body'
            for pa in bp[a]:
                for pb in bp[b]:
                    if (pa.min(0) - 1 > pb.max(0)).any() or (pb.min(0) - 1 > pa.max(0)).any():
                        continue
                    g = poly_dist(pa, pb)
                    if g < res[key]:
                        res[key] = g
                        res['where'][key] = (a, b)
    return res


def gap_scan(L, M, F=(0.0, 0.0), to=STOP, step=1.0, every=5.0):
    """Clearances at rest and every `every` deg to +-to (FE states)."""
    out = {}
    q0 = np.zeros(M.nq)
    if F != (0.0, 0.0):
        q0, _ = M.solve(0.0, F, q0)
    out['0'] = clearances(L, M, q0, 0.0)
    for sg in (1, -1):
        q = q0.copy()
        for ph in np.arange(step, to + 1e-9, step):
            q, ok = M.solve(math.radians(sg * ph), F, q)
            assert ok, (L.vid, ph)
            if abs(ph / every - round(ph / every)) < 1e-9:
                out[f"{'+' if sg > 0 else '-'}{int(round(ph))}"] = clearances(L, M, q, math.radians(sg * ph))
    return out


# ----------------------------------------------------------------------------- 3D frame (off-axis loads, buckling)
def frame3d(L, mat='PLA', n=10):
    """3D linear frame, flexsway world axes (X = hinge axis = coupon z, centred at H / 2; Y = coupon x; Z = coupon y).
    Every leaf a beam of width H (full-height walls), each body node rigidly linked to its body's master at the pivot;
    F clamped; intermediate bodies and free nodes free; the arm master last (6 dofs)."""
    Em = fs.E[mat]
    M = GFE(L, mat, n)
    nodes = [np.array([0.0, x, y]) for x, y in M.X]
    N = M.N
    K = np.zeros((6 * N, 6 * N))
    info = []
    for e in range(len(M.ei)):
        a, b = M.ei[e], M.ej[e]
        ke, inf = fs.beam12(nodes[a], nodes[b], Em, H, M.te[e], None)
        idx = list(range(6 * a, 6 * a + 6)) + list(range(6 * b, 6 * b + 6))
        K[np.ix_(idx, idx)] += ke
        info.append((a, b, inf))
    free = M.freen
    nb = len(M.bodies)
    nr = 6 * len(free) + 6 * nb + 6
    Tm = np.zeros((6 * N, nr))
    for j, i in enumerate(free):
        Tm[6 * i:6 * i + 6, 6 * j:6 * j + 6] = np.eye(6)
    for i in range(N):
        o = M.own[i]
        if o == 'M':
            Tm[6 * i:6 * i + 6, nr - 6:] = fs.rigid_link(nodes[i])
        elif o in M.bodies:
            k = 6 * len(free) + 6 * M.bodies.index(o)
            Tm[6 * i:6 * i + 6, k:k + 6] = fs.rigid_link(nodes[i])
    return dict(Kr=Tm.T @ K @ Tm, Tm=Tm, info=info, N=N, Em=Em)


def offaxis(L, mat='PLA'):
    """v3's off-axis cases (flexhinge.offaxis: push 1 N at the load slot out of plane, twist 10 N mm about the arm,
    pull 10 N along the arm, side 5 N) and buckling under a push along the arm (sway free / held)."""
    sys.path.insert(0, fh.AF)
    import flexsway_v5e as fv
    m = frame3d(L, mat)
    C = np.linalg.inv(m['Kr'])[-6:, -6:]

    def u(w):
        return C @ np.asarray(w, float)
    push = u((1.0, 0, 0, 0, fh.R_LOAD, 0))
    twist = u((0, 0, 0, 0, 0, 10.0))
    pull = u((0, 0, 10.0, 0, 0, 0))
    side = u((0, 5.0, 0, 0, 0, 0))
    out = dict(push1N_at_slot_mm=float(push[0] + fh.R_LOAD * push[4]), twist10Nmm_deg=float(math.degrees(twist[5])),
               pull10N_mm=float(pull[2]), side5N_mm=float(math.hypot(side[1], side[2])))
    # buckling under a push along the arm toward the pivot (frame Z = coupon y). The 3D frame's X is the hinge axis
    # (coupon z), so master dof 3 (rx) IS the working rotation: "free" = the arm may turn about the hinge axis (only
    # the flexure holds it), "held" = that rotation locked. Step 4b (README) clips the pointer to the scale: "clip".
    out['buckle_push_N'] = float(fv.buckle(m, (0, 0, -1.0, 0, 0, 0))[0])
    out['buckle_push_held_N'] = float(fv.buckle(m, (0, 0, -1.0, 0, 0, 0), held=(3,))[0])
    out['buckle_push_clip_N'] = buckle_clip(m, fv)
    return out


# README test step 4b (pivot shift under the 14 N load along the arm): the arm angle is held by a binder clip on the
# pointer tip + scale arc ('clip' buckling case); the 2D shift predictions (path) prescribe the angle as well
STEP4B = dict(load_N=fs.F_HOLD, case='buckle_push_clip_N', min_factor=2.0, readme_marker='binder clip')

# pointer tip (r R_TIP on the arm axis, z 0 .. H_LO) relative to the master at the pivot, frame axes (X = coupon z
# from mid-height, Y = coupon x, Z = coupon y)
CLIP_AT = (fh.H_LO / 2 - fh.H / 2, 0.0, fh.R_TIP)


def _constraint(nr, kind):
    """Matrix C (nr x nr_reduced), u = C @ u_reduced. kind None: free; 'held': master rx = 0; 'clip': the pointer
    tip cannot move along frame Y (tangential at 0 deg): uY + rz * X_c - rx * Z_c = 0, uY eliminated."""
    if kind is None:
        return np.eye(nr)
    m0 = nr - 6
    drop = m0 + 3 if kind == 'held' else m0 + 1
    keep = [i for i in range(nr) if i != drop]
    C = np.zeros((nr, nr - 1))
    for j, i in enumerate(keep):
        C[i, j] = 1.0
    if kind == 'clip':
        xc, _, zc = CLIP_AT
        C[m0 + 1, keep.index(m0 + 3)] = zc        # uY = rx * Z_c - rz * X_c
        C[m0 + 1, keep.index(m0 + 5)] = -xc
    return C


def buckle_c(m, fv, load=(0, 0, -1.0, 0, 0, 0), kind=None):
    """flexsway_v5e.buckle with a linear master constraint (see _constraint); same Kg assembly."""
    import scipy.linalg as sl
    Kr, Tm = m['Kr'], m['Tm']
    nr = Kr.shape[0]
    C = _constraint(nr, kind)
    F = np.zeros(nr)
    F[nr - 6:] = load
    Kc = C.T @ Kr @ C
    u = C @ np.linalg.solve(Kc, C.T @ F)
    U = Tm @ u
    N = m['N']
    Kg = np.zeros((6 * N, 6 * N))
    for a, b, inf in m['info']:
        dl = inf['T'] @ np.concatenate([U[6 * a:6 * a + 6], U[6 * b:6 * b + 6]])
        P = m['Em'] * inf['A'] / inf['L'] * (dl[6] - dl[0])
        idx = list(range(6 * a, 6 * a + 6)) + list(range(6 * b, 6 * b + 6))
        Kg[np.ix_(idx, idx)] += inf['T'].T @ fv.kg_local(P, inf['L']) @ inf['T']
    ev = sl.eigvals(Kc, -(C.T @ (Tm.T @ Kg @ Tm) @ C))
    ev = ev[np.isfinite(ev)].real
    return float(ev[ev > 1e-9].min())


def buckle_clip(m, fv):
    return buckle_c(m, fv, kind='clip')


# ----------------------------------------------------------------------------- variants
BF2 = dict(id='R1a', kind='butterfly2', al1=15.0, al2=35.0, t1=0.5, t2=0.45, gap=GAP, wB=0.8, gap_w=0.7, rho2=2.88,
           r_o=13.4, r_o1=17.5, slot_dev=0.3, taper=0.6, wcap=1.2, RZ=14.6, R_base=15.2, R_arm=15.2)
BF2B = dict(BF2, id='R1b', t1=0.55, t2=0.5)
# reference dowel holes A (arm): v3's (+-8, 15) lie across R1's root arc R 15.2 and beside R2's arm slots, so R1 / R2
# move them (the caliper readout uses only the B holes' drawn positions: flexhinge.shift_from_calipers)
BF2['ref_a'] = BF2B['ref_a'] = ((-10.0, 15.5), (10.0, 15.5))
BF = dict(id='R1f', kind='butterfly', al1=25.0, al2=62.0, t1=0.5, t2=0.5, gap=GAP, rhoB=1.6, wband=1.6, r_o=13.4,
          wcap=1.2, RZ=14.6, R_base=15.2, R_arm=15.2)
CW = dict(id='R2', kind='cartwheel', beta=40.0, t=0.6, Lb=22.5, La=22.0, slot_R=1.6, R_base=13.8, R_arm=13.8,
          ref_a=((-6.5, 16.0), (6.5, 16.0)))
FB = dict(id='R4', kind='fourbar', al=40.0, t=0.45, rT=1.6, Lr=28.0, wT=1.6, wT_top=3.0, slot_R=2.8, R_base=13.8,
          R_arm=13.8,
          # slot half width beyond t / 2 at radius r: the leaf's sideways deflection envelope over 0 .. +-STOP
          # (slot_envelope(FB, 'Vr', 140), unloaded) + 0.3, so the slot keeps a wall beside the B reference holes
          slot_prof=((16.0, 2.15), (17.0, 1.94), (18.0, 1.71), (19.0, 1.48), (20.0, 1.26), (21.0, 1.04), (22.0, 0.94),
                     (24.0, 0.66), (26.0, 0.4)))
LAYOUT = {'butterfly': butterfly, 'butterfly2': butterfly2, 'cartwheel': cartwheel, 'fourbar': fourbar}


def layout(p, coupon=True):
    return LAYOUT[p['kind']](p, coupon)


def scale_to(p, R):
    """The same layout shrunk so that everything of the flexure lies inside radius R (the v5e envelope, roots joined
    axially in the finger): butterfly caps / hooks end at R; cartwheel / four-bar roots (+ EXT) at R."""
    q = dict(p)
    if p['kind'] == 'butterfly':
        f = R / p['RZ']
        for k in ('rhoB', 'wband', 'r_o', 'wcap', 'RZ'):
            q[k] = p[k] * f
        q['rhoB'], q['wband'] = max(q['rhoB'], 1.3), max(q['wband'], 1.3)
        q['RF'] = R
    elif p['kind'] == 'butterfly2':
        q['r_o'] = q['r_o1'] = R - (p['RZ'] - p['r_o'])
        q['RZ'] = q['RF'] = R
    elif p['kind'] == 'cartwheel':
        q['Lb'] = q['La'] = R - EXT
    else:
        q['Lr'] = R - EXT
    q['id'] = p['id'] + '@R12'
    return q


def quick(p, mat='PLA', to=20.0, step=2.0, coupon=False):
    """Torque, strain and unloaded shift at +-to (fast; for the parameter studies)."""
    L = layout(p, coupon=coupon)
    M = GFE(L, mat, 12)
    rr = path(M, to=to, step=step)
    if rr is None:
        return None
    end = [r for r in rr if abs(abs(r[0]) - to) < 1e-9]
    return dict(torque=max(abs(r[3]) for r in end), strain=max(r[4] for r in rr),
                shift=max(math.hypot(r[1], r[2]) for r in rr))




def slot_envelope(p, leaf, a_line, to=STOP, n=24):
    """{r (rounded mm): largest sideways offset of the leaf's centre line from its drawn line a_line} over 0 .. +-to."""
    L = layout(p, True)
    M = GFE(L, 'PLA', n)
    k = [i for i, lf in enumerate(L.leaves) if lf['name'] == leaf][0]
    u, nn = u_(a_line), n_(a_line)
    env = {}
    for sg in (1, -1):
        q = np.zeros(M.nq)
        for ph in range(1, int(to) + 1):
            q, ok = M.solve(math.radians(sg * ph), (0.0, 0.0), q)
            A = M.nodes(q, math.radians(sg * ph))[M.leafids[k]]
            for r, s_ in zip(A @ u, A @ nn):
                env[round(r)] = max(env.get(round(r), 0.0), abs(s_))
    return env


def slot_dev(p, to=STOP, step=1.0):
    """Largest sideways deflection (mm) of each slotted leaf, relative to the body that holds its root, over the part of
    the leaf that lies past that body's root arc (in its slot), 0 .. +-to unloaded: sizes the slot widths."""
    L = layout(p, True)
    M = GFE(L, 'PLA', 24)
    R = {'F': p['R_base'], 'M': p['R_arm']}
    out = {}
    for sg in (1, -1):
        q = np.zeros(M.nq)
        for ph in np.arange(step, to + 1e-9, step):
            q, ok = M.solve(math.radians(sg * ph), (0.0, 0.0), q)
            Pn = M.nodes(q, math.radians(sg * ph))
            for k, ids in enumerate(M.leafids):
                lf = L.leaves[k]
                for end, body in (('a', lf['a']), ('b', lf['b'])):
                    if body not in R or np.hypot(*lf['pts'][0 if end == 'a' else -1]) < R.get(body, 0.0):
                        continue
                    ux, uy, phb = M.body_motion(q, math.radians(sg * ph), body)
                    X0 = M.X[ids]
                    inv = rotT(Pn[ids] - [ux, uy], -math.degrees(phb))     # node positions in the body's frame
                    rr = np.hypot(*X0.T)
                    sel = rr >= R[body] - 0.5
                    d = np.asarray(lf['pts'][-1]) - np.asarray(lf['pts'][0])
                    nn = np.array([-d[1], d[0]]) / np.linalg.norm(d)
                    dev = np.abs((inv[sel] - X0[sel]) @ nn)
                    if len(dev):
                        out[lf['name']] = max(out.get(lf['name'], 0.0), float(dev.max()))
    return out


# ----------------------------------------------------------------------------- R3: drum + steel centre pin
DP = dict(id='R3', kind='drumpin', drum='D1', pin_d=3.0, bore_d=3.02, press_d=3.1, mu=0.3,
          yoke_t=10.0, yoke_w=9.0, yoke_y0=-24.0, dowels=((0.0, -16.8), (0.0, -21.3)),
          # a straight bar on the arm axis: it stays 2 mm from the B reference dowels (x +-8) so calipers reach them
          plate_drop=0.5, pin_len=16.0, pin_sink=2.5)   # D3 x 16 (LIB-0033, in stock 2026-12-18; no x 18): same 8 in the hub, 7.5 in the yoke
VARIANTS = [BF2, BF2B, CW, DP, FB]
BY_ID = {v['id']: v for v in VARIANTS}
E_STEEL = 200000.0


def pin_geometry(p=DP):
    """z levels of R3 (coupon frame): yoke on the base top (H .. H + yoke_t), the arm plate top lowered by plate_drop
    under it, the pin pressed in the yoke from the top (pin_sink below its top face), turning in the hub bore."""
    z_y0, z_y1 = H, H + p['yoke_t']
    z_top = z_y1 - p['pin_sink']
    z_bot = z_top - p['pin_len']
    z_hub_top = H - p['plate_drop']
    return dict(z_y0=z_y0, z_y1=z_y1, pin_top=z_top, pin_bot=z_bot, hub_top=z_hub_top,
                engage_hub=z_hub_top - max(z_bot, 0.0), engage_yoke=z_top - z_y0, air=z_y0 - z_hub_top)


def pin_model(p=DP):
    """Lateral compliance of the pin location (analytic, linear): the yoke a square beam (w x t) cantilevered from the
    base block's edge (y -R_BASE of v3b, where it stops bearing on the base top) to the pin; the steel pin clamped in
    the yoke, loaded by the hub at the middle of its engagement. The base / yoke joint (2 pressed dowels + contact) is
    taken as rigid: NOT modelled. Returns shift per load case (mm), friction torque (mu * F * r_pin) and the play."""
    gm = pin_geometry(p)
    Lc = df.R_BASE                                   # free yoke length: base edge (y -13.8) to the pin (y 0)
    b = p["yoke_w"]
    t = p['yoke_t']
    A, Iy, Ix = b * t, b * t ** 3 / 12, t * b ** 3 / 12
    J = 0.141 * min(b, t) ** 3 * max(b, t)
    Em, Gm = fs.E['PLA'], fs.E['PLA'] / (2 * (1 + fs.NU))
    z_load = gm['hub_top'] - gm['engage_hub'] / 2
    zn = (gm['z_y0'] + gm['z_y1']) / 2
    arm = zn - z_load                                # lever from the yoke's neutral axis down to the hub load
    a = gm['z_y0'] - z_load                          # pin cantilever length to the load
    Ip = math.pi * p['pin_d'] ** 4 / 64

    def along(F):    # along the arm (y): yoke axial + yoke bending from F * arm + pin bending
        return F * Lc / (Em * A) + F * arm * Lc / (Em * Iy) * arm + F * a ** 3 / (3 * E_STEEL * Ip)

    def side(F):     # across (x): yoke lateral bending + torsion from F * arm + pin bending
        return F * Lc ** 3 / (3 * Em * Ix) + F * arm * Lc / (Gm * J) * arm + F * a ** 3 / (3 * E_STEEL * Ip)
    tilt = lambda Mt: Mt * a / (E_STEEL * Ip) + Mt * Lc / (Em * Iy)          # noqa: E731  rad, arm tilt about x
    play = dict(after_ream_H7_m6=[0.0, 0.004], note='bore printed 3.02, reamed 3.0 H7 (3.000-3.010), pin m6 (3.002-3.008): '
                'radial play 0 .. 0.004; unreamed the printed bore is ~0.1 small (no turn)')
    r = p['pin_d'] / 2
    return dict(geometry=gm, Fz14=along(fs.F_HOLD), Fz60=along(fs.F_PEAK), Fy5=side(5.0),
                friction_Nmm=dict(Fz14=p['mu'] * fs.F_HOLD * r, Fz60=p['mu'] * fs.F_PEAK * r, Fy5=p['mu'] * 5.0 * r),
                push1N_at_slot_mm=fh.R_LOAD * tilt(fh.R_LOAD * 1.0), twist10Nmm_deg=math.degrees(tilt(10.0)),
                pull10N_mm=along(10.0), side5N_mm=side(5.0), play=play,
                assumptions='linear beams; yoke-base joint rigid; PLA E 3500; mu 0.3 (steel on PLA, assumed)')


# ----------------------------------------------------------------------------- predictions
def unloaded_curve(p, mat='PLA', n=16):
    L = layout(p, True)
    M = GFE(L, mat, n)
    rr = path(M, to=STOP, step=1.0)
    assert rr is not None, (p['id'], mat)
    return L, M, rr


def shift_at(curve, phi):
    ph = np.array([r[0] for r in curve])
    return (float(np.interp(phi, ph, [r[1] for r in curve])), float(np.interp(phi, ph, [r[2] for r in curve])))


def _metrics(rr):
    ph = np.array([x[0] for x in rr])

    def at(a, col):
        return max(float(np.interp(a, ph, [abs(x[col]) for x in rr])), float(np.interp(-a, ph, [abs(x[col]) for x in rr])))
    sh = [math.hypot(x[1], x[2]) for x in rr]
    d = dict(torque10=at(10, 3), torque20=at(20, 3), torque25=at(STOP, 3), strain20=at(20, 4), strain25=at(STOP, 4),
             shift10=max(s for s, x in zip(sh, rr) if abs(x[0]) <= 10 + 1e-9),
             shift20=max(s for s, x in zip(sh, rr) if abs(x[0]) <= 20 + 1e-9), shift25=max(sh))
    for a in (10, 20):
        d[f'grams{a}'] = d[f'torque{a}'] / (fh.R_LOAD * math.cos(math.radians(a))) / G * 1000.0
    return d


def loaded(M, to=20.0, step=2.0):
    out = {}
    for nm, F in (('Fz14', (0.0, -fs.F_HOLD)), ('Fz60', (0.0, -fs.F_PEAK)), ('Fy5', (5.0, 0.0))):
        rr = path(M, F, to=to, step=step)
        out[nm] = dict(converged=rr is not None, shift_max=None if rr is None else max(math.hypot(x[1], x[2]) for x in rr),
                       strain=None if rr is None else max(x[4] for x in rr))
    return out


def step4b(M, load=None, r_load=fh.LEV_END, r_clip=fh.R_TIP, phis=(0.0, 20.0, -20.0), it=30):
    """README test step 4b as done: base clamped with the arm up, the 14 N weight standing on the lever end (r_load,
    gravity along coupon -y), the angle held by a clip at the pointer tip (r_clip). The clip carries the moment the
    flexure and the weight leave over as a tangential force F_t at r_clip; with the angle set, that is the same as
    F_t at the pivot plus a moment the angle constraint takes. Fixed point on F_t. GFE angle phi is CCW about +z:
    arm direction (-sin, cos), CCW tangent (-cos, -sin)."""
    load = fs.F_HOLD if load is None else load
    out = {}
    for ph in phis:
        a = math.radians(ph)
        t = np.array([-math.cos(a), -math.sin(a)])
        m_w = load * r_load * math.sin(a)            # weight's moment about the pivot, CCW (tips the arm further over)
        ft, q = 0.0, np.zeros(M.nq)
        for _ in range(it):
            F = np.array([0.0, -load]) + ft * t
            q, ok = M.solve(a, (float(F[0]), float(F[1])), q)
            if not ok:
                out[f'{ph:g}'] = dict(converged=False)
                break
            ft_new = (M.moment(q, a) - m_w) / r_clip
            if abs(ft_new - ft) < 1e-6:
                ft = ft_new
                break
            ft = ft_new
        else:
            ok = False
        if ok:
            out[f'{ph:g}'] = dict(converged=True, shift=float(math.hypot(q[0], q[1])), ux=float(q[0]), uy=float(q[1]),
                                  clip_N=float(ft), weight_moment_Nmm=float(m_w), flexure_moment_Nmm=float(M.moment(q, a)))
    return out


def predict(p):
    if p['kind'] == 'drumpin':
        d1 = json.load(open(df.OUT))['variants'][p['drum']]
        pm = pin_model(p)
        r = dict(id=p['id'], kind=p['kind'], drum=p['drum'], t=d1['t'], pin=pm)
        for mat in ('PLA', 'PETG'):
            q = dict(d1[mat])
            q['torque20_with_friction_Fz14'] = q['torque20'] + pm['friction_Nmm']['Fz14']
            q['offaxis_drum_only'] = q.pop('offaxis')
            r[mat] = q
        r['loaded'] = {k: dict(converged=True, shift_max=pm[k], strain=d1['PLA']['strain20'], friction_Nmm=pm['friction_Nmm'][k])
                       for k in ('Fz14', 'Fz60', 'Fy5')}
        r['offaxis'] = dict(push1N_at_slot_mm=pm['push1N_at_slot_mm'], twist10Nmm_deg=pm['twist10Nmm_deg'],
                            pull10N_mm=pm['pull10N_mm'], side5N_mm=pm['side5N_mm'], buckle_push_N=None, buckle_push_held_N=None, buckle_push_clip_N=None,
                            note='pin + yoke carry the in-plane and tilt loads (analytic); the drum leaves see no radial load')
        r['fits_R12'] = dict(fits=True, R_flexure=df.R_OUT, note='drum ring R 12.0 = the envelope (zero margin, as v3b D1); '
                             'a finger version needs a fixed seat for the pin on the sway axis beyond the drum (a frame boss '
                             'or bearing, as v5d\'s journal), since the frame top under the drum is at z -6.2 (new frame PN)')
        r['shift_pad'] = [[0.0, 0.0], [0.0, 0.0]]
        # step 4b on R3: the pin carries the radial load; shift = pin compliance (Fz14 shift / 14 N) x |load + clip|
        c = pm['Fz14'] / fs.F_HOLD
        sb = {}
        for ph in (0.0, 20.0, -20.0):
            a = math.radians(ph)
            m_w = fs.F_HOLD * fh.LEV_END * math.sin(a)
            m_f = math.copysign(d1['PLA']['torque20'], ph) if ph else 0.0
            ft = (m_f - m_w) / fh.R_TIP
            F = np.array([0.0, -fs.F_HOLD]) + ft * np.array([-math.cos(a), -math.sin(a)])
            sb[f'{ph:g}'] = dict(converged=True, shift=float(c * np.hypot(*F)), clip_N=float(ft), weight_moment_Nmm=float(m_w),
                                 flexure_moment_Nmm=float(m_f), note='analytic: pin compliance x |14 N + clip force| (+ play)')
        r['step4b'] = sb
        return r
    r = dict(id=p['id'], kind=p['kind'], params={k: v for k, v in p.items()})
    for mat in ('PLA', 'PETG'):
        L, M, rr = unloaded_curve(p, mat)
        r[mat] = _metrics(rr)
        if mat == 'PLA':
            r['curve'] = [[round(x[0], 2), round(x[1], 5), round(x[2], 5), round(x[3], 3), round(x[4], 6)] for x in rr]
            r['shift_pad'] = [list(shift_at(r['curve'], STOP)), list(shift_at(r['curve'], -STOP))]
            q20 = [x for x in rr if abs(x[0] - 20.0) < 1e-9][0][5]
            r['body_rot20'] = {b: math.degrees(M.body_motion(q20, math.radians(20), b)[2]) for b in M.bodies}
            s = M.strains(q20, math.radians(20))
            ne = len(M.ei) // len(M.leafids)
            r['leaf_strain20'] = {L.leaves[k]['name']: float(s[k * ne:(k + 1) * ne].max()) for k in range(len(M.leafids))}
            r['leaf_len'] = {lf['name']: float(np.hypot(*np.diff(np.asarray(lf['pts'])[[0, -1]], axis=0)[0])) for lf in L.leaves}
            r['loaded'] = loaded(M)
            r['step4b'] = step4b(M)
            g = gap_scan(L, M)
            r['gaps'] = {k: {kk: (vv if not isinstance(vv, dict) else {a: list(b) for a, b in vv.items()}) for kk, vv in v.items()}
                         for k, v in g.items()}
            r['gap_min'] = {n: min(v[n] for v in g.values()) for n in ('leaf_leaf', 'leaf_body', 'body_body')}
            r['arm_base_to_20'] = min(v['arm_base'] for k, v in g.items() if abs(int(k)) <= 20)
            r['slot_dev'] = slot_dev(p)
            r['hole_walls'] = hole_walls(p)
            r['offaxis'] = offaxis(L, 'PLA')
        # PETG off-axis is PLA x E ratio (linear): not repeated
    q = scale_to(p, R_ENV)
    Ls = layout(q, coupon=False)
    Ms = GFE(Ls, 'PLA', 12)
    rr = path(Ms, to=STOP, step=1.0)
    r['R12'] = dict(params=q, ok=rr is not None)
    if rr is not None:
        r['R12'].update(_metrics(rr))
        r['R12']['loaded'] = loaded(Ms)
        r['R12']['offaxis'] = offaxis(Ls, 'PLA')
    rmax = max(np.hypot(*np.asarray(pg).T).max() for b, ps in layout(p, False).bodies.items() for pg in ps) if layout(p, False).bodies else 0.0
    rmax = max([rmax] + [max(np.hypot(*np.asarray(lf['pts']).T)) + EXT for lf in layout(p, False).leaves])
    r['R_flexure_coupon'] = float(rmax)
    return r


def _pred(p):
    return predict(p)


def main(argv):
    import multiprocessing as mp
    st = df.selftest()
    assert st['ok'], st
    # GFE vs flexhinge's FE on v3's CW (cartwheel L 32, t 0.9): the generalised element reproduces it
    p = dict(CW, beta=45.0, t=0.9, Lb=16.0, La=16.0)
    rr = path(GFE(layout(p, False), 'PLA', 20), to=20.0, step=0.5)
    cw_ref = json.load(open(fh.OUT))['coupons']['CW']['PLA']
    gself = dict(torque20=max(abs(x[3]) for x in rr if abs(abs(x[0]) - 20) < 1e-9), ref_torque20=cw_ref['torque20'],
                 strain20=max(x[4] for x in rr), ref_strain20=cw_ref['strain20'])
    gself['ok'] = abs(gself['torque20'] / gself['ref_torque20'] - 1) < 2e-3 and abs(gself['strain20'] / gself['ref_strain20'] - 1) < 5e-3
    print('selftest GFE vs flexhinge CW', gself, flush=True)
    assert gself['ok']
    with mp.get_context('fork').Pool(len(VARIANTS)) as pool:
        preds = pool.map(_pred, VARIANTS)
    res = dict(assumptions=dict(E=fs.E, nu=fs.NU, eps_allow=fs.EPS_ALLOW, loads=dict(Fz14=fs.F_HOLD, Fz60=fs.F_PEAK, Fy5=5.0),
                                brake_hold_nmm=HOLD, gap=GAP, ext=EXT, R_env=R_ENV),
               xsc09=XSC09, selftest_drumflex=dict(ok=st['ok']), selftest_gfe=gself,
               variants={r['id']: r for r in preds})
    for r in preds:
        p = r['PLA']
        ld = r['loaded']
        print(f"{r['id']:4s} T10 {p['torque10']:.1f} T20 {p['torque20']:.1f} T25 {p['torque25']:.1f} | strain20 {p['strain20'] * 100:.2f} % "
              f"strain25 {p['strain25'] * 100:.2f} % | shift20 {p['shift20']:.4f} | " +
              ', '.join(f"{k} {x['shift_max']:.3f}" if x['converged'] else f"{k} no conv" for k, x in ld.items()) +
              (f" | R12: T20 {r['R12']['torque20']:.0f} strain20 {r['R12']['strain20'] * 100:.2f} % Fz14 "
               f"{r['R12']['loaded']['Fz14']['shift_max']}" if 'R12' in r and r['R12'].get('ok') else ''), flush=True)
    json.dump(res, open(OUT, 'w'), indent=1, default=float)
    print('wrote', os.path.relpath(OUT, ROOT))
    return 0



def ref_a(p):
    return p.get('ref_a', fh.REF_A)


def lowplate_polys():
    """v3's low plate (z 0 .. H_LO, x +-29, y -24 .. LOW_Y) would close the leaf slots and the gap under the flexure at
    the bed: v3c keeps only its two side pieces outside the base block (x 21 .. 29; the base, 22 wide, overlaps 1)."""
    r1 = fh.RAIL_X[1]
    x0 = fh.BASE_X - 1.0
    right = [(x0, fh.BASE_Y0), (r1, fh.BASE_Y0), (r1, fh.LOW_Y), (x0, fh.LOW_Y)]
    return [right, mx(right)[::-1]]


def hole_walls(p):
    """Smallest wall (mm) from each reference hole (radius REF_D / 2 + LEAD: its lead-in at the faces) to its block's
    outline (slots, root arc) and to any leaf."""
    L = layout(p, True)
    out = {}
    for nm, pts, poly in (('A', ref_a(p), L.arm), ('B', fh.REF_B, L.base)):
        for i, (x, y) in enumerate(pts):
            c = np.array([[x + (fh.REF_D / 2 + fh.LEAD) * math.cos(t), y + (fh.REF_D / 2 + fh.LEAD) * math.sin(t)]
                          for t in np.linspace(0, 2 * math.pi, 120)])
            pg = np.asarray(poly)
            d = float(_seg_d(c, pg, np.roll(pg, -1, 0)).min())
            dl = min(poly_dist(c, np.asarray(q)) for _, q in L.leaf_polys())
            out[f'{nm}{i + 1}'] = min(d, dl)
    return out


def cad_leaves(L):
    """[(name, polygon)] as drawn in CAD: a cartwheel's two halves of one straight leaf through the shared centre node
    are drawn as ONE rectangle (no coincident end faces at the axis)."""
    out = []
    done = set()
    for i, lf in enumerate(L.leaves):
        if lf['name'] in done:
            continue
        if lf['b'].startswith('node:'):
            j = [k for k, o in enumerate(L.leaves) if o['a'] == lf['b'] and o['name'][0] == lf['name'][0]]
            if j:
                o = L.leaves[j[0]]
                d0 = np.subtract(lf['pts'][-1], lf['pts'][0])
                d1 = np.subtract(o['pts'][-1], o['pts'][0])
                assert abs(d0[0] * d1[1] - d0[1] * d1[0]) < 1e-6 * np.linalg.norm(d0) * np.linalg.norm(d1), 'not colinear'
                out.append((lf['name'][0], _rect_ext(lf['pts'][0], o['pts'][-1], lf['t'], lf['e0'], o['e1'])))
                done |= {lf['name'], o['name']}
                continue
        out.append((lf['name'], _rect_ext(lf['pts'][0], lf['pts'][-1], lf['t'], lf['e0'], lf['e1'])))
        done.add(lf['name'])
    return out


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
