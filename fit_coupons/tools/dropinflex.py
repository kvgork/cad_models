"""Drop-in sway flexure for the v5e finger (fit_coupons/v3e_finger-sway-dropin): geometry and predictions.

User (2026-12-25), after printing v3d (GRIP-9037): "I have printed and tested the flex joints. Can you make a small
version of R1A and R2 for use in the fingers?"; on the predicted PLA cracking: "PLA also fine"; where: "Sway joint in
v5e"; how: "Coupons first (Rec.)". At v3d size neither R1a nor R2 fits the unchanged v5e frame GRIP-0279: its stop
pads reach r 10.23 from the sway axis, inside the R 12 the v3d flexures use (R1a's bow-tie wings sit on the pads; R2's
fixed roots lie 2.1 mm2 inside the frame; R1a shrunk to clear the pads strains 3.05 %). Offered three drop-in R2
shapes and a new-frame route; the user chose "A1: smaller R2 drop-in (Rec.)":

    R2D  cartwheel, 2 leaves t 0.5 joined on the axis at +-30 deg from the fork axis (v3d R2: +-40 deg, t 0.6);
         fixed half 10.0 long, rooted on the foot top (z -8.66 = -10 cos 30); fork half 11.4 long, rooted in the fork
         top block at the end of a slot (the block face is at z 8.66 = r 10.0 along the leaf).

Frame here = v5e's: sway axis = world X through (y 0, z ZM 60.5); everything in (y, z rel ZM) = the v3d coupon (x, y)
(fork = coupon arm +y, foot = coupon base). The v5e fork / frame / foot numbers come from gen_v5_flex (XSC variant,
what GRIP-0279 / GRIP-0280 were built from). Models: pivotflex.GFE (large rotation, 2D), pivotflex.frame3d moved to
the leaf zone centre with the master at the MCP (v5e load cases, flexsway_v5e.buckle for buckling).

    python3 fit_coupons/tools/dropinflex.py          # -> fit_coupons/tools/dropinflex_results.json
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
AF = os.path.join(ROOT, 'articulated_finger', 'tools')
sys.path.insert(0, HERE)
sys.path.insert(0, AF)
import fingerflex as ff  # noqa: E402  (v3d; read only)
import pivotflex as pf  # noqa: E402  (v3c; read only)
import flexsway as fs  # noqa: E402  (v5 flex concept; read only)
import flexsway_v5e as fe  # noqa: E402  (v5e; read only)
import gen_v5_flex as gx  # noqa: E402  (v5e frame / fork sections; read only)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import materials  # noqa: E402

OUT = os.path.join(HERE, 'dropinflex_results.json')
G = 9.81
ZM = 60.5
V = fs.variant('XSC')                       # GRIP-0279 / GRIP-0280 were built from these numbers
X0, XE = fs.LEAF_X[0], gx.XB + gx.FLANGE     # leaf zone 16.5 .. 37.3 (20.8 = pf.H, the GFE beam width)
XC = (X0 + XE) / 2                          # leaf zone centre: 26.9 behind the MCP centre (x 0)
ZG, ZF, ZT = V['zg'], V['zf'], V['ZT']      # foot top -8.66, fork face 8.66, fork top 12.66
AI, AO = V['ai'], V['ao']                   # fork arms |y| 10 .. 12
RIB_IN = 8.51                               # GRIP-0280's outer ribs reach the arms' undersides at x 16.45 .. 17.5 from |y| 8.51
                                            # (STL sections; z -3.19 as the arms): in the stop model the arm reaches in to here
TRIM_X = (16.1, XE + 0.1)                   # arm trim box in x: from 0.3 in front of the pads (x 16.4) through the back
                                            # plate (x 35.8 .. 37.3: its arms would cross the pad tops at x 35.8 first)
TRIM_Y0 = 8.4                               # trim box inner |y|: takes the ribs' undersides too
YFOOT, ZFB = gx.foot_numbers(V)             # foot |y| <= 6.02, z -13 .. -8.66
CLR = gx.CLR                                # foot in the frame slot, per side
SWAY = fs.SWAY                              # finger range +-20 (rigid stops on the frame pads)
SCAN_TO = 25.0                              # gap scan like v3d: every 5 deg to +-25 (past the stops: margin)
GAP_SLOT = pf.GAP                           # 0.6 drawn gap from the leaf face to the slot walls (v3c / v3d)
EXT = pf.EXT                                # 0.6 leaf ends run into their blocks
R2D = dict(id='R2D', kind='cartwheel', beta=30.0, t=0.5, Lb=10.0, La=11.4, slot_R=1.6, R_base=10.0, R_arm=11.4)
SLOT_R0 = 8.0                               # slot rectangle starts below the fork face (cuts only air there)
R_TEST = ff.R_LOAD                          # 24: thread loop on the test rod (as v3d's load slot)
R_TIP = 30.0                                # rod end = the pointer (v3d R_TIP)
HOLD = ff.HOLD                              # 121 N mm brake hold of v5e (2 shafts x 71.1 x 0.85)
MIN_LEAF_BODY = 0.2                         # v3d gap rules
ZONE_Y = 6.9                                # scan_v5e's leaf zone box |y| (no other v5e body within 0.3 of it)
INNER_BLK = [[(4.5, -3.2), (10.0, -3.2), (10.0, 3.2), (4.5, 3.2)],
             [(-10.0, -3.2), (-4.5, -3.2), (-4.5, 3.2), (-10.0, 3.2)]]
INNER_X1 = 17.99                            # GRIP-0280's inner blocks (|y| 4.5 .. 10, |z| <= 3.2, the front columns' lower
                                            # part) run into the leaf zone to x 17.99 (STL sections; v5d's bridge cut x 17.99 ..
                                            # 21.5): rigid with the fork, beside the leaves' first 1.5 mm
ARM_DZ = 0.28                               # arm undersides raised (z -3.2 -> -2.92): first pad contact back at +-20
                                            # with R2D's shift (arm_trim() gives the minimum; rounded up, checked)

assert abs(R2D['Lb'] * math.cos(math.radians(R2D['beta'])) + ZG) < 1e-9, 'fixed roots must lie on the foot top'
assert abs(pf.H - (XE - X0)) < 1e-9


def P(r, a):
    return tuple(float(v) for v in pf.P(r, a))


def u_(a):
    return np.array(P(1.0, a))


def n_(a):
    """Unit normal of a leaf at angle a: toward +y for the +y fork root (a = +beta)."""
    u = u_(a)
    return np.array([u[1], -u[0]])


# ----------------------------------------------------------------------------- outlines (y, z rel ZM)
def leaves_cad(p=R2D):
    """Two full leaf rectangles (fixed root - axis - fork root), each end EXT into its block."""
    be = p['beta']
    out = []
    for nm, af, aa in (('A', 180.0 + be, be), ('B', 180.0 - be, -be)):
        out.append((nm, gx.leaf_rect(P(p['Lb'], af), P(p['La'], aa), t=p['t'], ext=EXT)))
    return out


def slot_rect(a, p=R2D):
    """Slot in the fork top block round the fork-side leaf at angle a: r SLOT_R0 .. La, half width t / 2 + GAP_SLOT."""
    w = p['t'] / 2 + GAP_SLOT
    u, n = u_(a), n_(a)
    return [tuple(r * u + s * n) for r, s in ((SLOT_R0, -w), (p['La'], -w), (p['La'], w), (SLOT_R0, w))]


def slots(p=R2D):
    return [slot_rect(p['beta'], p), slot_rect(-p['beta'], p)]


def _cross_z(a, s, z):
    """Point on the line r u(a) + s n(a) at height z."""
    u, n = u_(a), n_(a)
    r = (z - s * n[1]) / u[1]
    return tuple(r * u + s * n)


def fork_poly(p=R2D, dz=None):
    """GRIP-0280's fork section (inverted U, gen_v5_flex.fork_section) with the two slots notched into the face z ZF
    and the arm undersides raised by dz (ARM_DZ: the stop trim)."""
    dz = ARM_DZ if dz is None else dz
    w = p['t'] / 2 + GAP_SLOT
    be = p['beta']
    zu = -gx.CHK_R + dz
    out = [(-AO, zu), (-AO, ZT), (AO, ZT), (AO, zu), (AI, zu), (AI, ZF)]
    u, n = u_(be), n_(be)
    right = [_cross_z(be, w, ZF), tuple(p['La'] * u + w * n), tuple(p['La'] * u - w * n), _cross_z(be, -w, ZF)]
    out += right + [(-y, z) for y, z in right[::-1]] + [(-AI, ZF), (-AI, zu)]
    return out


def arm_polys(dz=None):
    """The two fork arms with the outer ribs' undersides (|y| RIB_IN .. AO, z -3.2 + dz .. ZF; 3D: the ribs reach the
    underside only at x 16.45 .. 17.5, the prism over the whole zone is on the safe side): the parts that land on the pads."""
    dz = ARM_DZ if dz is None else dz
    r = [(RIB_IN, -gx.CHK_R + dz), (AO, -gx.CHK_R + dz), (AO, ZF), (RIB_IN, ZF)]
    return [r, [(-y, z) for y, z in r[::-1]]]


def foot_poly():
    return [(-YFOOT, ZFB), (YFOOT, ZFB), (YFOOT, ZG), (-YFOOT, ZG)]


def frame_polys():
    """GRIP-0279's frame block in the leaf zone: gen_v5_flex.frame_section minus the foot slot (|y| <= YFOOT + CLR,
    z <= ZG + 1): a piece each side (slot wall, slope to the pad, pad top)."""
    sec = gx.frame_section(V)
    right = [q for q in sec if q[0] > 0]                 # (yflat, zg), pi, po, (po_y, zb)
    ys = YFOOT + CLR
    (y0, z0), (y1, z1) = right[0], right[1]
    zc = z0 + (ys - y0) * (z1 - z0) / (y1 - y0)          # the slope at the slot wall
    zb = right[3][1]
    pr = [(ys, zb), (right[3][0], zb), right[2], right[1], (ys, zc)]
    return [pr, [(-y, z) for y, z in pr[::-1]]]


def zone_box():
    return (-ZONE_Y, ZG), (ZONE_Y, ZF)


# ----------------------------------------------------------------------------- geometry helpers
def seg_d(Pts, poly):
    pg = np.asarray(poly, float)
    return pf._seg_d(np.asarray(Pts, float), pg, np.roll(pg, -1, 0)).min(1)


def signed(Pts, poly):
    """Distance to the outline, negative inside."""
    d = seg_d(Pts, poly)
    return np.where(pf._inside(np.asarray(Pts, float), poly), -d, d)


def dens(poly, step=0.1):
    pg = np.asarray(poly, float)
    out = []
    for a, b in zip(pg, np.roll(pg, -1, 0)):
        k = max(int(math.ceil(np.linalg.norm(b - a) / step)), 1)
        out += [a + (b - a) * i / k for i in range(k)]
    return np.array(out)


def overlap(A, B):
    """Smallest signed gap between polygons A and B (negative = overlap depth, approx.)."""
    a, b = dens(A), dens(B)
    da, db = signed(a, B), signed(b, A)
    return float(min(da.min(), db.min()))


# ----------------------------------------------------------------------------- models
def layout(p=R2D):
    return pf.layout(p, coupon=False)


def e_design(mat):
    """Bending E of an upright printed wall bending in its plane (tools/materials.py, direction XY, source design)."""
    return materials.E(mat, dir='XY', kind='bending')


def model(p=R2D, mat='PLA', n=16, E=None):
    return pf.GFE(layout(p), mat, n, E=E)


def curve(p=R2D, mat='PLA', to=SCAN_TO, step=1.0, F=(0.0, 0.0), E=None):
    M = model(p, mat, E=E)
    rr = pf.path(M, F=F, to=to, step=step)
    assert rr is not None, (p['id'], mat, F)
    return M, rr


def shift_fn(rows):
    a = np.array([[r[0], r[1], r[2]] for r in rows], float)
    return lambda d: (float(np.interp(d, a[:, 0], a[:, 1])), float(np.interp(d, a[:, 0], a[:, 2])))


def xsc_curve():
    """v5e's XSC (GRIP-0280) FE curve (flexsway_v5e_results.json: phi, uy, uz, torque, strain)."""
    return [tuple(r) for r in json.load(open(fe.OUT))['curve']]


def fork_T(poly, phi_deg, sh):
    return pf.rotT(poly, phi_deg, sh)


def stop_angle(sh, sg, lo=15.0, hi=25.0, it=30, dz=None):
    """First contact (deg, signed) of the rigid fork arms with GRIP-0279's pads on side sg (+1: phi > 0), the FE pivot
    shift sh(phi) included; 2D (both sections are prisms over the whole leaf zone)."""
    def g(a):
        d = sg * a
        return min(overlap(fork_T(arm, d, sh(d)), fr) for arm in arm_polys(dz) for fr in frame_polys())
    if g(hi) > 0:
        return None, g(hi)
    for _ in range(it):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
    return sg * hi, g(SWAY - 2.0)


def arm_trim(sh, target=SWAY, it=24):
    """Smallest raise dz of the arm undersides so that the first pad contact (both sides) is at >= target with this
    flexure's FE shift: GRIP-0279's pads were drawn for XSC's shift (0.233 at 20), R2D shifts less and lands early."""
    lo, hi = 0.0, 1.0
    for _ in range(it):
        mid = (lo + hi) / 2
        a = min(abs(stop_angle(sh, sg, dz=mid)[0] or 99.0) for sg in (1, -1))
        lo, hi = (lo, mid) if a >= target else (mid, hi)
    return hi


def gap_scan(p=R2D, mat='PLA', F=(0.0, 0.0), to=SCAN_TO, every=5.0, skip=1.0):
    """FE leaf centre lines every `every` deg to +-to: smallest gap from a leaf face to the moving fork (slotted U),
    to the foot and to GRIP-0279 (nodes within `skip` of a root left out, as v3d / v5e); and whether every leaf point
    stays inside the v5e leaf zone box (frame-fixed or moving with the fork) or inside the fork's own slots."""
    M = model(p, mat)
    t = p['t']
    fk = fork_poly(p)
    fixed = [('foot', foot_poly())] + [(f'frame_{i}', q) for i, q in enumerate(frame_polys())]
    rootpts = [P(p['Lb'], 180 + p['beta']), P(p['Lb'], 180 - p['beta']), P(p['La'], p['beta']), P(p['La'], -p['beta'])]
    near = [i for i in range(M.N) if min(math.dist(M.X[i], r) for r in rootpts) >= skip]
    zb = zone_box()
    zpoly = [(zb[0][0], zb[0][1]), (zb[1][0], zb[0][1]), (zb[1][0], zb[1][1]), (zb[0][0], zb[1][1])]
    rows = {}
    worst = dict(fork=9.0, fixed=9.0, zone_out=0.0)
    past = dict(fork=9.0, fixed=9.0, zone_out=0.0)           # past the rigid stops (|phi| > SWAY): reported only
    q0 = np.zeros(M.nq)
    if F != (0.0, 0.0):
        q0, ok = M.solve(0.0, F, q0)
        assert ok
    steps = [0.0] + [s * a for s in (1, -1) for a in np.arange(1.0, to + 1e-9, 1.0)]
    q = q0.copy()
    for ph in steps:
        if ph in (1.0, -1.0):
            q = q0.copy()
        q, ok = M.solve(math.radians(ph), F, q)
        assert ok, ph
        if abs(ph / every - round(ph / every)) > 1e-9:
            continue
        X = M.nodes(q, math.radians(ph))
        ux, uy, _ = M.body_motion(q, math.radians(ph), 'M')
        Q = X[near]
        g_fk = min(float(signed(Q, fork_T(pg, ph, (ux, uy))).min()) for pg in [fk] + INNER_BLK) - t / 2
        g_fx = {nm: float(signed(Q, poly).min()) - t / 2 for nm, poly in fixed}
        # zone: every node (all, roots included) inside the fixed box, the moved box or the moved slots (with t / 2)
        A = X[[i for i in range(M.N) if M.own[i] not in ('F', 'M')]]     # roots lie on the block faces
        inz = pf._inside(A, zpoly) & (seg_d(A, zpoly) >= t / 2 - 1e-9)
        inm = pf._inside(A, fork_T(zpoly, ph, (ux, uy))) & (seg_d(A, fork_T(zpoly, ph, (ux, uy))) >= t / 2 - 1e-9)
        ins = np.zeros(len(A), bool)
        for s_ in slots(p):
            Sm = fork_T(s_, ph, (ux, uy))
            ins |= pf._inside(A, Sm)
        inside_blocks = pf._inside(A, fork_T(fk, ph, (ux, uy))) | pf._inside(A, foot_poly())   # root stubs
        out_n = int((~(inz | inm | ins | inside_blocks)).sum())
        rows[f'{ph:+.0f}'] = dict(fork=round(g_fk, 4), **{k: round(v, 4) for k, v in g_fx.items()}, zone_out=out_n)
        w = worst if abs(ph) <= SWAY + 1e-9 else past
        w['fork'] = min(w['fork'], g_fk)
        w['fixed'] = min(w['fixed'], min(g_fx.values()))
        w['zone_out'] = max(w['zone_out'], out_n)
    return rows, worst, past


def frame3d_mcp(p=R2D, mat='PLA', n=10):
    """pivotflex.frame3d with the leaf walls centred at x XC (the zone centre) and the fork master at the MCP centre
    (x 0, y 0, z 0 rel): v5e's load cases (flexsway.LOADS) apply there unchanged."""
    m = pf.frame3d(layout(p), mat, n)
    M = pf.GFE(layout(p), mat, n)
    nodes = [np.array([XC, x, y]) for x, y in M.X]
    N = M.N
    K = np.zeros((6 * N, 6 * N))
    info = []
    for e in range(len(M.ei)):
        a, b = M.ei[e], M.ej[e]
        ke, inf = fs.beam12(nodes[a], nodes[b], fs.E[mat], pf.H, M.te[e], None)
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
        elif o in M.bodies:                     # intermediate rigid bodies (R1a's I1 / B2 / I3; none in R2D): free, as
            k = 6 * len(free) + 6 * M.bodies.index(o)   # pivotflex.frame3d
            Tm[6 * i:6 * i + 6, k:k + 6] = fs.rigid_link(nodes[i])
    assert m['Kr'].shape == (nr, nr)
    return dict(Kr=Tm.T @ K @ Tm, Tm=Tm, info=info, N=N, Em=fs.E[mat])


def mcp_cases(m):
    C = np.linalg.inv(m['Kr'])[-6:, -6:]
    out = {}
    for nm, w in fs.LOADS.items():
        u = C @ np.asarray(w, float)
        out[nm] = dict(d_mcp=float(np.linalg.norm(u[:3])), rot_deg=[round(math.degrees(x), 4) for x in u[3:]])
    return out


def buckling(m):
    bk = {}
    for kr, lab in ((None, 'leaves only (fork free to sway)'), (fe.ROD_K, f'rods {fe.ROD_K:.0f} N mm/rad'), ('held', 'sway held rigidly')):
        for nm in ('Fz14', 'Fz60'):
            lam, pc = fe.buckle(m, fs.LOADS[nm], held=(3,) if kr == 'held' else (), k_rot=None if kr == 'held' else kr)
            bk[f'{nm} | {lab}'] = dict(lam=lam, ratio=1.0 / lam, crit_N=lam * abs(fs.LOADS[nm][2]), max_compression=pc)
    return bk


def predict(p=R2D):
    r = dict(id=p['id'], params=dict(p), slot_gap=GAP_SLOT, ext=EXT)
    for mat in ('PLA', 'PETG'):
        M, rr = curve(p, mat)
        d = ff.metrics(rr)
        d['torque15'] = max(abs(float(np.interp(a, [x[0] for x in rr], [x[3] for x in rr]))) for a in (15.0, -15.0))
        for a in (10, 15, 20):
            d[f'grams{a}_r{R_TEST:g}'] = d[f'torque{a}'] / (R_TEST * math.cos(math.radians(a))) / G * 1000.0
        r[mat] = d
        if mat == 'PLA':
            r['curve'] = [[round(x[0], 2), round(x[1], 5), round(x[2], 5), round(x[3], 3), round(x[4], 6)] for x in rr]
            r['loaded'] = ff.loaded(M.solve, M.nq, strain=M.strain)
            sh = shift_fn(rr)
            r['stop_untrimmed'] = {str(sg): stop_angle(sh, sg, dz=0.0) for sg in (1, -1)}
            r['arm_trim_min'] = arm_trim(sh)
            r['stop'] = {str(sg): stop_angle(sh, sg) for sg in (1, -1)}
            r['arm_dz'] = ARM_DZ
            xs = xsc_curve()
            shx = shift_fn([(a, b, c_) for a, b, c_, _, _ in xs])
            r['stop_xsc_check'] = {str(sg): stop_angle(shx, sg, dz=0.0) for sg in (1, -1)}
            dd = [math.hypot(sh(a)[0] - shx(a)[0], sh(a)[1] - shx(a)[1]) for a in np.arange(-SWAY, SWAY + 0.01, 0.5)]
            r['shift_delta_vs_xsc_max'] = max(dd)
    # design E (tools/materials.py): the numbers to test against. The legacy E (3500 / 2000) above is what v3d's printed
    # coupons were predicted with: kept for the comparison. Strain and unloaded shift do not depend on E (angle prescribed).
    r['design'] = {}
    for mat in ('PLA', 'PETG'):
        Ed = e_design(mat)
        M, rr = curve(p, mat, E=Ed)
        d = ff.metrics(rr)
        d['torque15'] = max(abs(float(np.interp(a, [x[0] for x in rr], [x[3] for x in rr]))) for a in (15.0, -15.0))
        for a in (10, 15, 20):
            d[f'grams{a}_r{R_TEST:g}'] = d[f'torque{a}'] / (R_TEST * math.cos(math.radians(a))) / G * 1000.0
        d['E'] = Ed
        d['loaded'] = ff.loaded(M.solve, M.nq, strain=M.strain)
        r['design'][mat] = d
    r['gaps'], r['gap_min'], r['gap_past_stop'] = gap_scan(p)
    r['gaps_Fz14'], r['gap_min_Fz14'], r['gap_past_stop_Fz14'] = gap_scan(p, F=(0.0, -fs.F_HOLD))
    m = frame3d_mcp(p)
    r['mcp'] = mcp_cases(m)
    r['buckling'] = buckling(m)
    r['buckling_design'] = {}
    for mat in ('PLA', 'PETG'):                 # linear eigenvalue (frame3d in PLA legacy E): the critical load scales with E
        k = e_design(mat) / fs.E['PLA']
        r['buckling_design'][mat] = {nm: dict(crit_N=v['crit_N'] * k, ratio=v['ratio'] / k) for nm, v in r['buckling'].items()}
    r['selftest_column'] = fe.selftest_column()
    r['frame3d_check'] = frame3d_check(p)
    r['rest'] = dict(leaf_vs_frame=min(overlap(lf, fr) for _, lf in leaves_cad(p) for fr in frame_polys()),
                     leaf_vs_arms=min(overlap(lf, a) for _, lf in leaves_cad(p) for a in arm_polys()),
                     slot_vs_frame=min(overlap(s_, fr) for s_ in slots(p) for fr in frame_polys()),
                     slot_top_z=max(z for s_ in slots(p) for _, z in s_), fork_top=ZT,
                     leaf_root_in_foot=[list(map(lambda v: round(v, 3), q)) for _, lf in leaves_cad(p) for q in lf if q[1] < ZG])
    return r


def frame3d_check(p=R2D):
    """The MCP-mastered frame3d against pivotflex.frame3d (master at the pivot): in-plane stiffness the same, a pure
    sway moment gives the same rotation."""
    a = np.linalg.inv(pf.frame3d(layout(p), 'PLA', 10)['Kr'])[-6:, -6:]
    b = np.linalg.inv(frame3d_mcp(p)['Kr'])[-6:, -6:]
    return dict(rot_per_Nmm_pivot=float(a[3, 3]), rot_per_Nmm_mcp=float(b[3, 3]))


def main():
    r = predict()
    xres = json.load(open(fe.OUT))
    v3d = json.load(open(ff.OUT))['variants']['R2']
    res = dict(assumptions=dict(E=fs.E, E_design={m_: e_design(m_) for m_ in ('PLA', 'PETG')}, nu=fs.NU, eps_allow=fs.EPS_ALLOW, loads=fs.LOADS, brake_hold_nmm=HOLD, R_test=R_TEST,
                                zone=dict(x=[X0, XE], xc=XC, zone_y=ZONE_Y), gap_slot=GAP_SLOT),
               v5e_xsc=dict(torque20=xres['torque20'], strain=xres['strain'], shift_max=xres['shift_max'], PETG=xres['PETG'],
                            loaded=xres['loaded'], buckling={k: v['crit_N'] for k, v in xres['buckling'].items()},
                            off_axis={k: v['d_mcp'] for k, v in xres['off_axis'].items()}),
               v3d_r2=dict(torque20=v3d['PLA']['torque20'], strain20=v3d['PLA']['strain20'], Fz14=v3d['loaded']['Fz14']['shift_max']),
               r2d=r)
    json.dump(res, open(OUT, 'w'), indent=1, default=float)
    p, q = r['PLA'], r['PETG']
    print(f"R2D PLA T10 {p['torque10']:.1f} T15 {p['torque15']:.1f} T20 {p['torque20']:.1f} strain20 {p['strain20'] * 100:.2f} % 25 {p['strain25'] * 100:.2f} %"
          f" shift20 {p['shift20']:.3f}; PETG T20 {q['torque20']:.1f}")
    for m_, d in r['design'].items():
        print(f"design E {m_} {d['E']:.0f}: T10 {d['torque10']:.1f} T20 {d['torque20']:.1f} g10 {d['grams10_r24']:.0f} g20 {d['grams20_r24']:.0f} "
              f"strain20 {d['strain20'] * 100:.2f} shift20 {d['shift20']:.3f} loaded {({k: round(v['shift_max'], 3) for k, v in d['loaded'].items()})}")
    for m_, bd in r['buckling_design'].items():
        print('buckling design', m_, {k: (round(v['crit_N'], 1), round(v['ratio'], 2)) for k, v in bd.items()})
    print('loaded', {k: (round(v['shift_max'], 3) if v['converged'] else None) for k, v in r['loaded'].items()})
    print('stop untrimmed', r['stop_untrimmed'], 'trim min', round(r['arm_trim_min'], 4), 'stop with ARM_DZ', r['arm_dz'], r['stop'], 'xsc check', r['stop_xsc_check'], 'delta shift vs xsc', round(r['shift_delta_vs_xsc_max'], 3))
    print('gap min', r['gap_min'], 'Fz14', r['gap_min_Fz14'], 'past the stops', r['gap_past_stop'], r['gap_past_stop_Fz14'])
    print('rest', r['rest'])
    print('mcp', {k: round(v['d_mcp'], 3) for k, v in r['mcp'].items()}, 'xsc', res['v5e_xsc']['off_axis'])
    for k, b in r['buckling'].items():
        print(f'  buckling {k}: ratio {b["ratio"]:.3f} crit {b["crit_N"]:.1f} N')
    print('frame3d check', r['frame3d_check'], 'selftest column', round(r['selftest_column'], 4))
    print('wrote', os.path.relpath(OUT, ROOT))


if __name__ == '__main__':
    main()
