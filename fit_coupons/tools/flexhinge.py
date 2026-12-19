"""Flexure hinge test coupons (fit_coupons/v3_flex-hinges): coupon geometry, predicted values, pivot-shift solver.

User (2026-12-18): "Make a plate with the different kind of flexible hinges to test and compare them." The hinge types
come from the articulated finger's sway-flexure concept (articulated_finger/concepts/v5_flex_sway, model
articulated_finger/tools/flexsway.py) and the kit part GRIP-0280 (articulated_finger/v5e_flex-sway, flexsway_v5e.py).

    python3 fit_coupons/tools/flexhinge.py              # predictions for every coupon -> flexhinge_results.json
    python3 fit_coupons/tools/flexhinge.py shift d.json # pivot shift from caliper readings (README "Pivot shift")

Coupon frame (= the STL / build frame): hinge axis = Z (the build direction, as GRIP-0280's sway axis), nominal pivot
at x 0, y 0; the arm points +Y, the base lies at -Y; z 0 is the bed face. GRIP-0280 -> coupon: (y, z) of the v5e
sway section -> coupon (x, y), x of v5e (flange back x 37.3 on the bed) -> coupon z = 37.3 - x. So every leaf is a
stack of full layers in its own bending plane and the separated strips above the bed start on a bridge between the
blocks, exactly as in GRIP-0280.

Every coupon has the same base outline, arm, lever, pointer, scale, stops (pads drawn where the arm lands at +-STOP
with that hinge's own FE pivot shift) and reference holes; only the leaves and the two root faces (where the leaves
end) change.

All predicted numbers come from flexsway.py's models (2D co-rotational beams for the sway range, 3D linear frame for the
off-axis loads, flexsway_v5e.buckle for buckling), run on the coupon's leaf layout. E PLA 3500 / PETG 2000 MPa are
flexsway.py's assumptions, not measured: that is what the coupons are for.
"""
import contextlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
AF = os.path.join(ROOT, 'articulated_finger', 'tools')
sys.path.insert(0, AF)
import flexsway as fs  # noqa: E402

OUT = os.path.join(HERE, 'flexhinge_results.json')
G = 9.81

# ----------------------------------------------------------------------------- common geometry (mm)
H = 20.8            # hinge height along Z = GRIP-0280's leaf zone + flange (x 16.5 .. 37.3); blocks are this tall
H_LO = 5.0          # height of the low frame: rails, scale arc, low base plate, pointer
XE = 37.3           # GRIP-0280 flange back (its bed face): coupon z = XE - x(v5e)
STOP = 25.0         # deg, hard stops (pads): leaves never bent further
EXT = 0.6           # leaves run this far into both blocks (gen_v5_flex EXT)
AI, AO = 15.5, 18.5  # arm legs |x| (outside CW's leaf roots at 11.3 + 0.6)
LEG_Y = -3.2        # leg undersides (v5e: arms' undersides at z -3.2 about the MCP)
ARM_TOP, ARM_CH = 19.0, 3.0   # arm block top, 45 deg chamfer of its outer top corners
LEV_W, LEV_END = 6.0, 44.0    # lever width (x) and its end (y), full height
R_LOAD, SLOT_W = 40.0, 2.0    # load slot: radius of its centre line, width (y); cut from the top down to H / 2
R_TIP = 47.0        # pointer tip radius (pointer z 0 .. H_LO)
R_ARC = (48.0, 53.0)          # scale arc band (z 0 .. H_LO), ticks on its top face
ARC_A = 32.0        # arc spans +-ARC_A deg (its ends sit on the rails)
TICKS = [(a, 3.5 if a % 10 == 0 else 2.0) for a in range(-25, 26, 5)]   # (deg, length from the inner edge)
TICK_W, TICK_D = 0.6, 0.6     # tick groove width, depth
RAIL_X, RAIL_TOP = (25.0, 29.0), 43.5   # side rails (|x|), up into the arc band; coupon 58 wide: 8 fit one 256 bed
#                                         (tools/plates.py lays the long side along X: 2 per shelf, 4 shelves)
BASE_X, BASE_Y0 = 22.0, -24.0  # full-height base block |x| and its front face (y)
LOW_Y = -11.0       # low base plate (|x| <= RAIL_X[1], z 0 .. H_LO) from BASE_Y0 to this y: below every pad
REF_D = 3.1         # reference holes: D3 dowel press (v5 / fit_coupons v1 C1 "press 3.1"), vertical, through
REF_A = ((-8.0, 15.0), (8.0, 15.0))     # A1, A2 in the arm block
REF_B = ((-8.0, -16.5), (8.0, -16.5))   # B1, B2 in the base block
LEAD = 0.3          # 45 deg lead-in on both ends of the reference holes
SCREW_D, SCREW_AT = 3.4, ((-25.7, -19.5), (25.7, -19.5))   # M3 clearance, low base plate (optional screws to a board)
LABEL_AT, LABEL_H, DEB = (0.0, -21.2), 4.0, 0.6        # debossed type label on the base top face
EPS = 0.1
RHO = {'PLA': 1.24, 'PETG': 1.27}  # g / cm3 (solid; slicer infill makes the real arm lighter)

# ----------------------------------------------------------------------------- the coupons
TYPES = [
    dict(id='XSC09', pn='GRIP-0281', kind='XSC', t=0.9, layout='kit', qty=2, label='XSC 0.9',
         what='comb cross-spring exactly as GRIP-0280 (5 strips 1 2 1 2 1, +-30 deg, L 20, t 0.9, widths 9.55 / 8.05)'),
    dict(id='XSC08', pn='GRIP-0282', kind='XSC', t=0.8, layout='kit', qty=1, label='XSC 0.8',
         what='as XSC09 with t 0.8 (thin end of the printed leaf range)'),
    dict(id='XSC10', pn='GRIP-0283', kind='XSC', t=1.0, layout='kit', qty=1, label='XSC 1.0',
         what='as XSC09 with t 1.0 (thick end of the printed leaf range)'),
    dict(id='XSC45', pn='GRIP-0284', kind='XSC45', t=0.9, layout='even', qty=1, label='XS45 0.9',
         what='comb cross-spring, 7 strips 1 2 1 2 1 2 1 at +-45 deg, L 20, t 0.9 (concept XSC45)'),
    dict(id='XS3', pn='GRIP-0285', kind='XS3', t=0.9, layout='even', qty=1, label='XS3 0.9',
         what='separated cross-spring, 3 leaves 1 2 1 at +-45 deg, L 20, t 0.9 (concept XS3)'),
    dict(id='CW', pn='GRIP-0286', kind='CW', t=0.9, layout='full', qty=1, label='CW 0.9',
         what='cartwheel: two full-height leaves crossing at 90 deg, joined at the pivot, L 32, t 0.9 (concept CW)'),
    dict(id='LH', pn='GRIP-0287', kind='LH', t=0.9, layout='full', qty=1, label='LH 0.9',
         what='single leaf (living hinge) on the pivot, full height, L 20, t 0.9 (concept LH)'),
]
BY_ID = {t['id']: t for t in TYPES}
SKIPPED = {
    'TB': 'torsion bar: its bar runs along the hinge axis, so the arm block would sit on top of the bar and the 40 mm '
          'lever would print over air; the concept already ruled it out (twist shears the layers)',
    'TPU': 'TPU insert: needs a TPU part, a rigid carrier and its own TPU plate (brief: skip unless trivial)',
}


def rot(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (c * p[0] - s * p[1], s * p[0] + c * p[1])


def variant(ty):
    """flexsway variant of coupon ty with the coupon's strip layout (xs in coupon z) and the coupon t."""
    v = dict(fs.variant(ty['kind']))
    t = ty['t']
    if ty['layout'] == 'kit':                    # GRIP-0280: concept strips + bed-most strip to the flange back
        xs = {k: [list(r) for r in rr] for k, rr in v['xs'].items()}
        j = max(range(len(xs[1])), key=lambda i: xs[1][i][1])
        assert abs(xs[1][j][1] - fs.LEAF_X[1]) < 1e-9
        xs[1][j][1] = XE
        xs = {k: sorted((round(XE - b, 4), round(XE - a, 4)) for a, b in rr) for k, rr in xs.items()}
    elif ty['layout'] == 'even':                 # strips over the coupon height, the bed-most is orientation 1
        st = fs.strips(v['pattern'], zone=(0.0, H))
        xs = {k: sorted((round(H - b, 4), round(H - a, 4)) for a, b in rr) for k, rr in st.items()}
    else:
        xs = {k: [(0.0, H)] for k in range(1, len(v['leaves']) + 1)}
    v['xs'] = xs
    v['t'] = t
    L = v['L']
    if v['kind'] == 'cross':
        half = math.degrees(math.atan2(abs(v['leaves'][0][0][0]), abs(v['leaves'][0][0][1])))
        v['half'] = half
        v['yflat'] = (L / 2) * math.sin(math.radians(half)) + t / 2 / math.cos(math.radians(half)) + 0.2
    elif v['kind'] == 'cartwheel':
        v['yflat'] = L / 2 / math.sqrt(2) + t / 2 * math.sqrt(2) + 0.2
    else:
        v['yflat'] = 1.5
    return v


def strips(ty):
    """[(orientation k, z0, z1)] sorted by z."""
    v = variant(ty)
    return sorted(((k, a, b) for k, rr in v['xs'].items() for a, b in rr), key=lambda s: s[1])


@contextlib.contextmanager
def leaf_t(t):
    """flexsway binds T_LEAF into function defaults at import: patch them in this process only, restore after."""
    old = (fs.T_LEAF, fs.plane_model.__defaults__, fs.frame3d.__defaults__)
    fs.T_LEAF = t
    fs.plane_model.__defaults__ = ('PLA', 20, t)
    fs.frame3d.__defaults__ = ('PLA', 10, t)
    try:
        yield
    finally:
        fs.T_LEAF, fs.plane_model.__defaults__, fs.frame3d.__defaults__ = old


_SW = {}


def sweep(ty, mat='PLA', to=STOP + 2.0, step=0.5):
    """2D FE rows (phi, uy, uz, torque, strain) from 0 to +-to, unloaded (pure moment)."""
    key = (ty['id'], mat, to, step)
    if key not in _SW:
        v = variant(ty)
        with leaf_t(ty['t']):
            rows = fs.sweep(v, mat, phis=np.arange(0.0, to + 1e-6, step))
        assert all(r[1] is not None for r in rows), (ty['id'], mat)
        _SW[key] = [tuple(float(x) for x in r[:5]) for r in rows]
    return _SW[key]


def shift_at(ty, phi):
    """FE pivot shift (uy, uz) at sway phi (deg), linear between the 0.5 deg rows (PLA; the unloaded shift does not
    depend on E)."""
    rows = sweep(ty)
    ph = np.array([r[0] for r in rows])
    return (float(np.interp(phi, ph, [r[1] for r in rows])), float(np.interp(phi, ph, [r[2] for r in rows])))


# ----------------------------------------------------------------------------- 2D outlines (coupon frame, z ranges)
def annulus(r0, r1, a_deg, n=None):
    n = n or int(2 * a_deg) + 1
    angs = np.linspace(-a_deg, a_deg, n)
    out = [(r1 * math.sin(math.radians(a)), r1 * math.cos(math.radians(a))) for a in angs]
    out += [(r0 * math.sin(math.radians(a)), r0 * math.cos(math.radians(a))) for a in angs[::-1]]
    return out


def pads(ty):
    """(P_in, P_out) of the +x pad: the +x leg's underside at -STOP with the FE pivot shift there."""
    sh = shift_at(ty, -STOP)
    pi = rot((AI, LEG_Y), -STOP)
    po = rot((AO, LEG_Y), -STOP)
    return (pi[0] + sh[0], pi[1] + sh[1]), (po[0] + sh[0], po[1] + sh[1])


def base_poly(ty):
    """Full-height base block (z 0 .. H): front face y BASE_Y0, the leaf root face y = zg over |x| <= yflat, pads."""
    v = variant(ty)
    (pix, piy), (pox, poy) = pads(ty)
    zg, yf = v['leaves'][0][0][1], v['yflat']
    return [(-BASE_X, BASE_Y0), (BASE_X, BASE_Y0), (BASE_X, poy), (pox, poy), (pix, piy), (yf, zg), (-yf, zg),
            (-pix, piy), (-pox, poy), (-BASE_X, poy)]


def frame_polys():
    """Low frame (z 0 .. H_LO): base plate, rails, scale arc band. Same for every coupon."""
    r0, r1 = RAIL_X
    return [[(-r1, BASE_Y0), (r1, BASE_Y0), (r1, LOW_Y), (-r1, LOW_Y)],
            [(r0, BASE_Y0), (r1, BASE_Y0), (r1, RAIL_TOP), (r0, RAIL_TOP)],
            [(-r1, BASE_Y0), (-r0, BASE_Y0), (-r0, RAIL_TOP), (-r1, RAIL_TOP)],
            annulus(R_ARC[0], R_ARC[1], ARC_A)]


def arm_poly(ty):
    """Arm block (z 0 .. H): inverted U, its pocket bottom (leaf root face) at y = zf."""
    v = variant(ty)
    zf = v['leaves'][0][1][1]
    return [(-AO, LEG_Y), (-AI, LEG_Y), (-AI, zf), (AI, zf), (AI, LEG_Y), (AO, LEG_Y), (AO, ARM_TOP - ARM_CH),
            (AO - ARM_CH, ARM_TOP), (-(AO - ARM_CH), ARM_TOP), (-AO, ARM_TOP - ARM_CH)]


def lever_poly():
    return [(-LEV_W / 2, ARM_TOP - 0.5), (LEV_W / 2, ARM_TOP - 0.5), (LEV_W / 2, LEV_END), (-LEV_W / 2, LEV_END)]


def pointer_poly():
    """Low pointer (z 0 .. H_LO): from inside the lever end to the tip at R_TIP."""
    return [(-LEV_W / 2, LEV_END - 0.5), (LEV_W / 2, LEV_END - 0.5), (0.0, R_TIP)]


def leaf_rect(pg, pf, t, ext=EXT):
    dy, dz = pf[0] - pg[0], pf[1] - pg[1]
    L = math.hypot(dy, dz)
    uy, uz = dy / L, dz / L
    ny, nz = -uz, uy
    a = (pg[0] - uy * ext, pg[1] - uz * ext)
    b = (pf[0] + uy * ext, pf[1] + uz * ext)
    h = t / 2
    return [(a[0] + ny * h, a[1] + nz * h), (b[0] + ny * h, b[1] + nz * h), (b[0] - ny * h, b[1] - nz * h),
            (a[0] - ny * h, a[1] - nz * h)]


def leaves(ty):
    """[(name, polygon, z0, z1)]: one prism per strip (CW: both leaves full height)."""
    v = variant(ty)
    out = []
    for k, z0, z1 in strips(ty):
        pg, pf = v['leaves'][k - 1]
        out.append((f"leaf{k}_z{z0:.2f}".replace('.', 'p'), leaf_rect(pg, pf, ty['t']), z0, z1))
    return out


def arm_parts(ty):
    """Everything that moves with the arm: [(polygon, z0, z1)]."""
    return [(arm_poly(ty), 0.0, H), (lever_poly(), 0.0, H), (pointer_poly(), 0.0, H_LO)]


def fixed_parts(ty):
    return [(base_poly(ty), 0.0, H)] + [(p, 0.0, H_LO) for p in frame_polys()]


def leaf_volume(ty):
    """Leaf material between the two root faces: t x L x width per strip (a strip between two parallel faces is a
    parallelogram of area t * L); CW's two leaves overlap in a t x t square at the pivot."""
    v = variant(ty)
    w = sum(b - a for rr in v['xs'].values() for a, b in rr)
    vol = ty['t'] * v['L'] * w
    if v['joined']:
        vol -= ty['t'] ** 2 * H
    return vol


# ----------------------------------------------------------------------------- 2D polygon helpers
def _seg_dist(p, q, a, b):
    """Distance between segments pq and ab (0 if they cross)."""
    def cross(o, u, w):
        return (u[0] - o[0]) * (w[1] - o[1]) - (u[1] - o[1]) * (w[0] - o[0])
    d1, d2, d3, d4 = cross(a, b, p), cross(a, b, q), cross(p, q, a), cross(p, q, b)
    if (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0):
        return 0.0

    def pd(x, u, w):
        ux, uy = w[0] - u[0], w[1] - u[1]
        L2 = ux * ux + uy * uy
        s = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x[0] - u[0]) * ux + (x[1] - u[1]) * uy) / L2))
        return math.hypot(x[0] - u[0] - s * ux, x[1] - u[1] - s * uy)
    return min(pd(p, a, b), pd(q, a, b), pd(a, p, q), pd(b, p, q))


def inside(pt, poly):
    x, y = pt
    c = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def poly_dist(A, B):
    """Minimum distance between two polygons (0 if they overlap or touch)."""
    if inside(A[0], B) or inside(B[0], A):
        return 0.0
    best = 1e9
    for i in range(len(A)):
        p, q = A[i], A[(i + 1) % len(A)]
        for j in range(len(B)):
            best = min(best, _seg_dist(p, q, B[j], B[(j + 1) % len(B)]))
            if best == 0.0:
                return 0.0
    return best


def arm_at(ty, phi, with_shift=True):
    """Arm outlines rotated by phi about the nominal pivot, moved by the FE pivot shift."""
    sh = shift_at(ty, phi) if with_shift else (0.0, 0.0)
    return [([(q[0] + sh[0], q[1] + sh[1]) for q in (rot(p, phi) for p in poly)], z0, z1)
            for poly, z0, z1 in arm_parts(ty)]


def arm_gap(ty, phi, with_shift=True):
    """Smallest gap between the moving arm and the fixed parts that share a z range."""
    best = 1e9
    for pa, a0, a1 in arm_at(ty, phi, with_shift):
        for pb, b0, b1 in fixed_parts(ty):
            if min(a1, b1) - max(a0, b0) <= 0:
                continue
            best = min(best, poly_dist(pa, pb))
    return best


def stop_angle(ty, sign, with_shift=True, step=0.02):
    """First contact angle (deg, sign +1 / -1) of the rigid arm with the fixed parts, bisection after a 0.5 scan."""
    lo = 0.0
    a = 0.5
    while a <= STOP + 2.0 + 1e-9:
        if arm_gap(ty, sign * a, with_shift) <= 1e-4:
            break
        lo = a
        a += 0.5
    hi = a
    while hi - lo > step / 4:
        m = (lo + hi) / 2
        if arm_gap(ty, sign * m, with_shift) <= 1e-4:
            hi = m
        else:
            lo = m
    return hi


def deformed_leaf_gap(ty, step=0.5, every=2.5, skip=1.0):
    """2D FE (unloaded) leaf centrelines over 0 .. +-STOP: smallest gap from a leaf face to the base block and to the
    (rotated, shifted) arm; nodes within `skip` of a root (along the leaf) left out."""
    v = variant(ty)
    with leaf_t(ty['t']):
        P = fs.plane_model(v, 'PLA', 20)
        near = [i for i in range(P.N) if i not in P.fix and i not in P.fork
                and min(min(math.dist(P.X[i], P.X[j]) for j in P.fix), min(math.dist(P.X[i], P.X[j]) for j in P.fork)) >= skip]
        base = base_poly(ty)
        best = 1e9
        for sg in (1, -1):
            q = np.zeros(2 + 3 * len(P.free))
            for a in np.arange(step, STOP + 1e-6, step):
                ph = sg * a
                q, ok = P.solve(math.radians(ph), (0.0, 0.0), q)
                assert ok, (ty['id'], ph)
                if abs(a / every - round(a / every)) > 1e-9:
                    continue
                pos = P.X + P.state(q, math.radians(ph))[:, :2]
                arm = [(rot(p, ph)[0] + q[0], rot(p, ph)[1] + q[1]) for p in arm_poly(ty)]
                for i in near:
                    pt = tuple(pos[i])
                    for poly in (base, arm):
                        if inside(pt, poly):
                            best = min(best, -1.0)
                            continue
                        dd = min(_seg_dist(pt, pt, poly[k], poly[(k + 1) % len(poly)]) for k in range(len(poly)))
                        best = min(best, dd - ty['t'] / 2)
    return best


# ----------------------------------------------------------------------------- predictions
def offaxis(ty, mat='PLA'):
    """3D linear frame at phi 0, sway free (the coupon arm is not held), master at the pivot on mid-height
    (z H / 2 = the load slot bottom). World axes of flexsway: X = hinge axis (coupon z), Y = coupon x, Z = coupon y
    (along the arm)."""
    import flexsway_v5e as fv
    v = variant(ty)
    v3 = dict(v)
    v3['xs'] = {k: [(a - H / 2, b - H / 2) for a, b in rr] for k, rr in v['xs'].items()}
    with leaf_t(ty['t']):
        m = fs.frame3d(v3, mat)
        C = np.linalg.inv(m['Kr'])[-6:, -6:]

        def u(w):
            return C @ np.asarray(w, float)
        push = u((1.0, 0, 0, 0, R_LOAD, 0))                 # 1 N out of the plane at the load slot (r 40, z H/2)
        twist = u((0, 0, 0, 0, 0, 10.0))                    # 10 N mm about the arm's own axis
        pull = u((0, 0, 10.0, 0, 0, 0))                     # 10 N along the arm, at the pivot (pull)
        side = u((0, 5.0, 0, 0, 0, 0))                      # 5 N in the plane, square to the arm, at the pivot
        lam, _ = fv.buckle(m, (0, 0, -1.0, 0, 0, 0))        # push along the arm toward the base, sway free
    return dict(push1N_at_slot_mm=float(push[0] + R_LOAD * push[4]),
                twist10Nmm_deg=float(math.degrees(twist[5])),
                pull10N_mm=float(pull[2]),
                side5N_mm=float(math.hypot(side[1], side[2])),
                buckle_push_N=float(lam))


def arm_mass(ty, mat='PLA'):
    """Solid arm mass (g) and its centre radius (mm), from the outlines (holes / slot left in: upper bound)."""
    tot, my = 0.0, 0.0
    for poly, z0, z1 in arm_parts(ty):
        a, cy = area_centroid(poly)
        tot += a * (z1 - z0)
        my += a * (z1 - z0) * cy
    return tot * RHO[mat] / 1000.0, my / tot


def area_centroid(poly):
    a, cy = 0.0, 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        cr = x0 * y1 - x1 * y0
        a += cr
        cy += (y0 + y1) * cr
    a /= 2
    return abs(a), cy / (6 * a)


def predict(ty):
    v = variant(ty)
    r = dict(id=ty['id'], pn=ty['pn'], what=ty['what'], t=ty['t'], L=v['L'], widths={str(k): round(sum(b - a for a, b in rr), 4)
                                                                                 for k, rr in v['xs'].items()},
             strips=[[k, a, b] for k, a, b in strips(ty)], leaf_volume=leaf_volume(ty))
    for mat in ('PLA', 'PETG'):
        rows = sweep(ty, mat)
        ph = np.array([x[0] for x in rows])

        def at(a, col):
            return float(np.interp(a, ph, [abs(x[col]) for x in rows]))
        sh = [math.hypot(x[1], x[2]) for x in rows]
        d = dict(torque10=at(10, 3), torque20=at(20, 3), torque25=at(STOP, 3),
                 strain20=at(20, 4), strain25=at(STOP, 4),
                 shift10=max(s for s, x in zip(sh, rows) if abs(x[0]) <= 10 + 1e-9),
                 shift20=max(s for s, x in zip(sh, rows) if abs(x[0]) <= 20 + 1e-9),
                 shift25=max(s for s, x in zip(sh, rows) if abs(x[0]) <= STOP + 1e-9),
                 K0=float(rows[len(rows) // 2 + 1][3] / math.radians(rows[len(rows) // 2 + 1][0])))
        for a in (10, 20):
            d[f'grams{a}'] = d[f'torque{a}'] / (R_LOAD * math.cos(math.radians(a))) / G * 1000.0
        d['shift_vec20'] = list(shift_at(ty, -20.0))
        d['offaxis'] = offaxis(ty, mat)
        r[mat] = d
    m, rc = arm_mass(ty)
    r['arm_mass_solid_g'] = m
    r['arm_cg_r'] = rc
    r['arm_selfweight_torque_Nmm'] = m / 1000.0 * G * rc
    r['stop'] = {'+': stop_angle(ty, 1), '-': stop_angle(ty, -1)}
    r['stop_noshift'] = {'+': stop_angle(ty, 1, False), '-': stop_angle(ty, -1, False)}
    r['gap_to_23'] = min(arm_gap(ty, s * a) for a in np.arange(0.0, STOP - 2.0 + 1e-6, 0.5) for s in (1, -1))
    r['leaf_gap'] = deformed_leaf_gap(ty)
    return r


def selftest():
    """The coupon XSC09 is GRIP-0280's leaf layout: the in-plane numbers must equal flexsway_v5e's kit results."""
    k = json.load(open(os.path.join(AF, 'flexsway_v5e_results.json')))
    return k


# ----------------------------------------------------------------------------- pivot shift from calipers
def trilaterate(d1, d2, b):
    """Point at distance d1 from B1 (0, 0) and d2 from B2 (b, 0), on the +y side (the arm)."""
    x = (d1 * d1 - d2 * d2 + b * b) / (2 * b)
    y = math.sqrt(max(d1 * d1 - x * x, 0.0))
    return np.array([x, y])


def shift_from_calipers(m):
    """m: dict with dowel (measured dowel diameter), B (over B1 and B2), rest = [A1B1, A1B2, A2B1, A2B2] and
    angled = the same four at the held angle, all over-the-dowels caliper readings. Returns the arm rotation (deg) and
    the pivot shift (mm, in the base frame: x along B1 -> B2, y toward the arm)."""
    dd = m['dowel']
    b = m['B'] - dd
    P = np.array([(REF_B[1][0] - REF_B[0][0]) / 2, -REF_B[0][1]])  # nominal pivot in the B1 frame (design)
    P *= b / (REF_B[1][0] - REF_B[0][0])                               # scaled to the measured B1-B2 (print scale)

    def pts(r):
        r = [x - dd for x in r]
        return trilaterate(r[0], r[1], b), trilaterate(r[2], r[3], b)
    a1, a2 = pts(m['rest'])
    c1, c2 = pts(m['angled'])
    psi = math.atan2(*(c2 - c1)[::-1]) - math.atan2(*(a2 - a1)[::-1])
    R = np.array([[math.cos(psi), -math.sin(psi)], [math.sin(psi), math.cos(psi)]])
    s1 = c1 - (R @ (a1 - P) + P)
    s2 = c2 - (R @ (a2 - P) + P)
    s = (s1 + s2) / 2
    return dict(angle_deg=math.degrees(psi), shift_mm=float(np.hypot(*s)), shift_xy=[float(s[0]), float(s[1])],
                rigid_check_mm=float(abs(np.linalg.norm(c2 - c1) - np.linalg.norm(a2 - a1))))


def shift_selftest():
    """Synthetic readings: a known rotation + shift is recovered (exact) and caliper noise of +-0.02 gives the error."""
    dd = 3.0
    B1, B2 = np.array(REF_B[0]), np.array(REF_B[1])

    def read(phi, s):
        A = [np.array(rot(p, phi)) + s for p in REF_A]
        return [float(np.linalg.norm(a - b)) + dd for a in A for b in (B1, B2)]
    s_true = np.array([0.05, 0.2])
    m = dict(dowel=dd, B=float(np.linalg.norm(B2 - B1)) + dd, rest=read(0.0, np.zeros(2)), angled=read(-20.0, s_true))
    r = shift_from_calipers(m)
    err = math.dist(r['shift_xy'], s_true)
    rng = np.random.default_rng(1)
    worst = 0.0
    for _ in range(200):
        mm = dict(m)
        mm['rest'] = [x + rng.uniform(-0.02, 0.02) for x in m['rest']]
        mm['angled'] = [x + rng.uniform(-0.02, 0.02) for x in m['angled']]
        worst = max(worst, math.dist(shift_from_calipers(mm)['shift_xy'], s_true))
    return dict(exact_err=err, angle=r['angle_deg'], noise002_worst=worst)


def main(argv):
    if argv[:1] == ['shift']:
        m = json.load(open(argv[1]))
        print(json.dumps(shift_from_calipers(m), indent=1))
        return 0
    res = dict(geometry=dict(H=H, STOP=STOP, R_LOAD=R_LOAD, R_TIP=R_TIP, R_ARC=R_ARC, REF_A=REF_A, REF_B=REF_B, REF_D=REF_D,
                             AI=AI, AO=AO, LEG_Y=LEG_Y, EXT=EXT),
               assumptions=dict(E=fs.E, nu=fs.NU, eps_allow=fs.EPS_ALLOW, rho=RHO),
               skipped=SKIPPED, shift_selftest=shift_selftest(), coupons={})
    print('shift solver self-test', res['shift_selftest'])
    for ty in TYPES:
        r = predict(ty)
        res['coupons'][ty['id']] = r
        p = r['PLA']
        print(f"{ty['id']:6s} {ty['pn']} t {ty['t']}: T10 {p['torque10']:.1f} T20 {p['torque20']:.1f} T25 {p['torque25']:.1f} N mm "
              f"({p['grams10']:.0f} / {p['grams20']:.0f} g at r 40) strain20 {p['strain20'] * 100:.2f} % strain25 "
              f"{p['strain25'] * 100:.2f} % shift20 {p['shift20']:.3f} shift25 {p['shift25']:.3f} | stop {r['stop']['+']:.2f} / "
              f"{r['stop']['-']:.2f} (no shift {r['stop_noshift']['+']:.2f}) gap<=23 {r['gap_to_23']:.2f} leafgap {r['leaf_gap']:.2f} | "
              f"push {p['offaxis']['push1N_at_slot_mm']:.3f} mm/N twist {p['offaxis']['twist10Nmm_deg']:.3f} deg pull "
              f"{p['offaxis']['pull10N_mm']:.4f} side {p['offaxis']['side5N_mm']:.4f} buckle {p['offaxis']['buckle_push_N']:.1f} N")
    json.dump(res, open(OUT, 'w'), indent=1, default=float)
    print('wrote', os.path.relpath(OUT, ROOT))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
