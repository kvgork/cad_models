"""Finger-size flexure test coupons (fit_coupons/v3d_finger-size-flex): compact coupon body, layouts, predictions.

User (2026-12-20): "Update the flex test plate to make it more representable to where I want it in the finger, now it
is very large." The v3c coupons (fit_coupons/v3c_rigid-pivot-flex) are 58 x 77 mm and their flexures reach R 18-29;
the finger's sway flexure space is the v5e envelope R 12 x 20.8 (drumflex.envelope()). User decisions (2026-12-20):
  size      fit the v5e envelope R 12 x 20.8
  types     R1 butterfly (thin / thick leaf pair R1a / R1b), R3 drum + D3 steel dowel pin, R2 cartwheel, and the
            v5e comb cross-spring XSC as the reference
  realism   "Same size, simple base": the flexure at finger size on a plain base with a test arm and angle scale like
            v3c (not the real fork / frame mounting)
  material  PLA and PETG both (one set each; the PLA set is expected to pass the 1 % PLA strain target: it does not,
            that is the point)

    python3 fit_coupons/tools/fingerflex.py        # predictions -> fit_coupons/tools/fingerflex_results.json

Coupon frame = v3's: hinge axis Z = build direction, pivot at x 0 y 0, arm +Y, base -Y, bed face z 0, height 20.8.
The flexures are v3c's layouts shrunk to R 12 (pivotflex.scale_to: same leaf thickness), the v3b D1 drum (already
R 12) and v3's XSC09 leaves (= GRIP-0280's). Only the body is new and compact (46.9 x 57 instead of 58 x 77):
  * the arm is a C round the flexure: legs inside |x| AI .. R_A and an outer circle R_A about the pivot, so turning
    it +-25 deg never reaches past R_A (v3's square arm corners swept out to x 21: the rails had to sit at 25);
  * lever, load slot (r 24), pointer (r 30) and scale arc (r 31 .. 35) are v3's pieces moved in;
  * base block |x| <= 18 with the stop pads, rails at |x| 20.5 .. 23.5, low side pieces with the M3 screw holes;
  * reference dowel holes B (x +-10, y -16) in the base, A (x +-6.5, y 15.5) in the arm.
Models: pivotflex.GFE (R1, R2), flexsway.Plane / frame3d (XSC), drumflex (R3 drum) + pivotflex.pin_model (R3 pin).
"""
import contextlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import flexhinge as fh  # noqa: E402  (v3: XSC leaves, H, label sizes; read only)
import drumflex as df  # noqa: E402  (v3b: the D1 drum; read only)
import pivotflex as pf  # noqa: E402  (v3c: layouts, GFE, gap scan, pin model; read only)

fs = fh.fs
OUT = os.path.join(HERE, 'fingerflex_results.json')
G = 9.81

# ----------------------------------------------------------------------------- compact body (mm)
H = fh.H                 # 20.8 = the v5e flexure zone length = coupon height (as v3 / v3c)
H_LO = fh.H_LO           # 5: rails, scale arc, low side pieces, pointer
STOP = pf.STOP           # +-25 deg hard stops (as v3c; the finger sways +-20)
R_ENV = pf.R_ENV         # 12: v5e flexure envelope radius round the sway axis
AI = 13.6                # arm legs inner face |x|: clears the drum's top plate (R 13.2) on the stop pads (r 13.97)
R_A = 19.5               # arm outer circle about the pivot (legs + top): its sweep stays inside R_A
LEG_Y = fh.LEG_Y         # -3.2: leg undersides (as v3)
XO = math.sqrt(R_A ** 2 - LEG_Y ** 2)   # leg underside outer end (on the circle)
ARM_JOIN_Y = pf.ARM_JOIN_Y   # 4: a root arc meets the leg inner faces here
LEV_W, LEV_END = 6.0, 27.0   # lever width, end radius (full height)
R_LOAD, SLOT_W = 24.0, fh.SLOT_W   # load slot centre radius (string at z H / 2), width
R_TIP = 30.0             # pointer tip (z 0 .. H_LO)
R_ARC = (31.0, 35.0)     # scale arc band (z 0 .. H_LO), ticks on its top face from the inner edge
ARC_A = 40.0             # arc spans +-ARC_A: its ends sit on the rails
TICKS = fh.TICKS         # every 5 deg to +-25, 3.5 long at 10 deg multiples, 2.0 between
TICK_W, TICK_D = fh.TICK_W, fh.TICK_D
RAIL_X, RAIL_TOP = (20.5, 23.5), 26.0   # rails |x| (1.0 outside R_A), up into the arc ends
BASE_X, BASE_Y0 = 18.0, -22.0           # full-height base block |x| and front face
LOW_X0, LOW_Y = BASE_X - 1.0, -12.0     # low side pieces (z 0 .. H_LO): |x| LOW_X0 .. RAIL_X[1], y BASE_Y0 .. LOW_Y
REF_D, LEAD = fh.REF_D, fh.LEAD         # D3 dowel press holes (3.1), 45 deg lead-ins 0.3 both ends
REF_A = ((-6.5, 15.5), (6.5, 15.5))     # arm: between the root faces (<= 12.6) and the circle R_A
REF_B = ((-10.0, -16.0), (10.0, -16.0)) # base: outside the drum root arc R 13.8 and the R3 yoke (|x| <= 5.6)
SCREW_D, SCREW_AT = fh.SCREW_D, ((-21.0, -17.0), (21.0, -17.0))  # M3 clearance in the low side pieces
LABEL_AT, LABEL_H, DEB = (0.0, -18.5), fh.LABEL_H, fh.DEB         # base top label (R3: on the arm, ARM_LABEL_AT)
ARM_LABEL_AT = (0.0, 16.2)
EPS = fh.EPS
GAP = pf.GAP
HOLD = pf.HOLD           # 121 N mm v5e brake hold
EXT = pf.EXT

# ----------------------------------------------------------------------------- variants
# R1 / R2 = v3c's layouts shrunk to R 12 (pivotflex.scale_to): butterfly caps / hooks / wings end at R 12, P1 - P4 run
# rho2 2.88 .. 10.8; the F / M wedges and caps reach on to RF 13.0 to join the base / arm root arcs at 12.6 (0.6 gap
# to the wings, as v3c). The cartwheel roots at 11.4 + EXT end in the root arcs (11.4): no slots needed.
# P2 / P3 lines at 45 deg off the arm axis, not v3c's 35: shrunk with 35 (pivotflex.scale_to; v3c's R 12 numbers were FE
# only, never gap-checked) the B2 hooks (round P2 / P3's outer ends) run into the F / M caps (round P1 / P4's outer
# ends) from +-10 deg: the bow-tie turns 12.5 deg against the base at the stop, 2.4 mm at r 11. A study over al1 12 / 15,
# al2 38 ... 45, cap wall 0.9 / 1.2 (scratch, 2026-12-20) gave body gaps >= 0.44 only from al2 42; torque and strain
# change < 0.5 %.
R1A = dict(pf.BF2, id='R1a', al2=45.0, r_o=10.8, r_o1=10.8, RZ=12.0, RF=13.0, R_base=12.6, R_arm=12.6)
R1B = dict(R1A, id='R1b', t1=pf.BF2B['t1'], t2=pf.BF2B['t2'])
R2 = dict(pf.CW, id='R2', Lb=R_ENV - EXT, La=R_ENV - EXT, R_base=R_ENV - EXT, R_arm=R_ENV - EXT)
for _p in (R1A, R1B, R2):
    _p.pop('ref_a', None)
    _p.pop('pad_shift', None)
PLANAR = {'R1a': R1A, 'R1b': R1B, 'R2': R2}
XSC_TY = fh.BY_ID['XSC09']      # GRIP-0280's leaves (v3 XSC09): t 0.9, +-30 deg, L 20, comb 1 2 1 2 1
DRUM = df.BY_ID['D1']           # v3b D1 drum (R 12): R3's return spring
DP = dict(pf.DP, yoke_w=11.6, yoke_y0=BASE_Y0, dowels=((-3.0, -17.5), (3.0, -17.5)))
# R3 yoke: 11.6 wide bar on the arm axis, 2 D3 x 10 dowels side by side (x +-3, y -17.5): the base is only 22 deep, two
# dowels along the axis (v3c) would leave < 0.3 walls; the yoke stays 2.9 from the B dowels (calipers reach them)
IDS = ('R1a', 'R1b', 'R2', 'R3', 'XSC')
# v3c's full-size numbers (pivotflex_results.json) and v3's XSC09 for the comparison table
V3C = ('R1a', 'R1b', 'R2', 'R3')


# ----------------------------------------------------------------------------- outlines
def P(r, a):
    return pf.P(r, a)


def rot(p, deg):
    return fh.rot(p, deg)


def pads(shift=pf.NOSHIFT):
    """(P_in, P_out) of the +x pad: the +x leg's underside at -STOP plus the FE pivot shift there (shift[1] = at
    -STOP; shift[0] at +STOP is used for the -x pad)."""
    sh = shift[1]
    pi = rot((AI, LEG_Y), -STOP)
    po = rot((XO, LEG_Y), -STOP)
    return (pi[0] + sh[0], pi[1] + sh[1]), (po[0] + sh[0], po[1] + sh[1])


def pad_angle(shift=pf.NOSHIFT):
    (pix, piy), _ = pads(shift)
    return math.degrees(math.atan2(pix, piy))


def base_poly(face, shift=pf.NOSHIFT):
    """Base block: front y BASE_Y0, sides |x| BASE_X up to the pads, pads, root face `face` (points from the +x pad
    round the bottom to the -x pad)."""
    (pix, piy), (pox, poy) = pads(shift)
    (mix_, miy), (mox, moy) = pads((shift[1], shift[0]))
    mix_, mox = -mix_, -mox
    return [(-BASE_X, BASE_Y0), (BASE_X, BASE_Y0), (BASE_X, poy), (pox, poy), (pix, piy)] + list(face) + \
        [(mix_, miy), (mox, moy), (-BASE_X, moy)]


def arc_face(R, shift=pf.NOSHIFT, slots=()):
    """Base root face: arc R from 4 deg past the +x pad's inner point round the bottom to 4 deg before the -x pad."""
    a_r = pad_angle(shift) + 4.0
    a_l = 360.0 - (pad_angle((shift[1], shift[0])) + 4.0)
    return pf.face_slots(R, a_r, a_l, slots)


def arm_poly(face):
    """C-shaped arm: legs |x| AI .. outer circle R_A down to LEG_Y; pocket bottom `face` from -x to +x (it starts at
    x -AI and ends at x AI)."""
    a_o = math.degrees(math.atan2(XO, LEG_Y))
    n = max(int(2 * a_o / 3.0) + 1, 3)                 # >= 3 deg steps (SolidCraft splits faces of finer arcs)
    circ = [tuple(P(R_A, a)) for a in np.linspace(a_o, -a_o, n)]
    return [(-XO, LEG_Y), (-AI, LEG_Y)] + list(face) + [(AI, LEG_Y), (XO, LEG_Y)] + circ[1:-1]


def arm_arc_face(R, slots=()):
    a_e = math.degrees(math.acos(ARM_JOIN_Y / R))
    return [(-AI, ARM_JOIN_Y)] + pf.face_slots(R, -a_e, a_e, slots) + [(AI, ARM_JOIN_Y)]


def lever_poly():
    y0 = math.sqrt(R_A ** 2 - (LEV_W / 2) ** 2) - 0.5
    return [(-LEV_W / 2, y0), (LEV_W / 2, y0), (LEV_W / 2, LEV_END), (-LEV_W / 2, LEV_END)]


def pointer_poly():
    return [(-LEV_W / 2, LEV_END - 0.5), (LEV_W / 2, LEV_END - 0.5), (0.0, R_TIP)]


def frame_polys():
    """Fixed low frame (z 0 .. H_LO): 2 rails, 2 low side pieces (screw holes), scale arc band."""
    r0, r1 = RAIL_X
    rail_p = [(r0, BASE_Y0), (r1, BASE_Y0), (r1, RAIL_TOP), (r0, RAIL_TOP)]
    low_p = [(LOW_X0, BASE_Y0), (r1, BASE_Y0), (r1, LOW_Y), (LOW_X0, LOW_Y)]
    return dict(rail_n=pf.mx(rail_p), rail_p=rail_p, low_n=pf.mx(low_p), low_p=low_p,
                scale_arc=fh.annulus(R_ARC[0], R_ARC[1], ARC_A, n=int(2 * ARC_A / 2.0) + 1))


def tick_polys():
    out = []
    for a, ln in TICKS:
        r0, r1 = R_ARC[0] - EPS, R_ARC[0] + ln
        u = (math.sin(math.radians(a)), math.cos(math.radians(a)))
        n = (u[1], -u[0])
        w = TICK_W / 2
        out.append((f"tick_{'m' if a < 0 else 'p'}{abs(a):02d}", ln,
                    [(r0 * u[0] + w * n[0], r0 * u[1] + w * n[1]), (r1 * u[0] + w * n[0], r1 * u[1] + w * n[1]),
                     (r1 * u[0] - w * n[0], r1 * u[1] - w * n[1]), (r0 * u[0] - w * n[0], r0 * u[1] - w * n[1])]))
    return out


# ----------------------------------------------------------------------------- per-variant layout
def planar_layout(vid, shift=pf.NOSHIFT):
    """pivotflex Layout of R1a / R1b / R2 at R 12 with the compact base / arm (pads moved by `shift`)."""
    p = PLANAR[vid]
    L = pf.layout(p, coupon=False)
    L.base = base_poly(arc_face(p['R_base'], shift), shift)
    L.arm = arm_poly(arm_arc_face(p['R_arm']))
    return L


def xsc_faces(shift=pf.NOSHIFT):
    v = fh.variant(XSC_TY)
    zg, zf, yf = v['leaves'][0][0][1], v['leaves'][0][1][1], v['yflat']
    return base_poly([(yf, zg), (-yf, zg)], shift), arm_poly([(-AI, zf), (AI, zf)])


def drum_base():
    a = pad_angle()
    arc = [tuple(P(df.R_BASE, x)) for x in np.linspace(a + 4.0, 360.0 - a - 4.0, 31)]
    return base_poly(arc)


def drum_arm():
    """Arm root = arc R ZF (12.6) about the pivot, 0.6 over the ring (v3b had a flat pocket bottom at y ZF: here that
    would leave the legs 1.3 wide where they meet the outer circle). The top plate (R 13.2) overlaps it all round."""
    return arm_poly(arm_arc_face(df.ZF))


def drum_support():
    """Ring to base block, only over the base root arc's own span (v3b's +-55 deg would reach the stop pads here)."""
    a = pad_angle() + 4.0
    return df.annulus_sector(df.R_OUT - 0.5, df.R_BASE + 0.6, a, 360.0 - a, 2 * int(180 - a) + 1)


def arm_extras():
    return [(lever_poly(), 0.0, H), (pointer_poly(), 0.0, H_LO)]


def fixed_low():
    return [(q, 0.0, H_LO) for q in frame_polys().values()]


# ----------------------------------------------------------------------------- models
def curve_planar(vid, mat='PLA', n=16, shift=pf.NOSHIFT):
    L = planar_layout(vid, shift)
    M = pf.GFE(L, mat, n)
    rr = pf.path(M, to=STOP, step=1.0)
    assert rr is not None, (vid, mat)
    return L, M, rr


def metrics(rr):
    d = pf._metrics(rr)
    for a in (10, 20):                       # pf's grams are at v3's r 40: here at R_LOAD
        d[f'grams{a}'] = d[f'torque{a}'] / (R_LOAD * math.cos(math.radians(a))) / G * 1000.0
    return d


def step4b(solve, moment, nq, load=None, r_load=LEV_END, r_clip=R_TIP, phis=(0.0, 20.0, -20.0), it=40):
    """pivotflex.step4b for any model with solve(phi, F, q) / moment(q, phi): weight `load` on the lever end (r_load,
    along -y), angle held by the binder clip at the pointer tip (r_clip): clip force F_t from the moment balance,
    fixed point on F_t."""
    load = fs.F_HOLD if load is None else load
    out = {}
    for ph in phis:
        a = math.radians(ph)
        t = np.array([-math.cos(a), -math.sin(a)])
        m_w = load * r_load * math.sin(a)
        ft, q, ok = 0.0, np.zeros(nq), True
        for _ in range(it):
            F = np.array([0.0, -load]) + ft * t
            q, ok = solve(a, (float(F[0]), float(F[1])), q)
            if not ok:
                break
            ft_new = (moment(q, a) - m_w) / r_clip
            if abs(ft_new - ft) < 1e-6:
                ft = ft_new
                break
            ft = ft_new
        else:
            ok = False
        out[f'{ph:g}'] = dict(converged=bool(ok)) if not ok else dict(
            converged=True, shift=float(math.hypot(q[0], q[1])), ux=float(q[0]), uy=float(q[1]), clip_N=float(ft),
            weight_moment_Nmm=float(m_w), flexure_moment_Nmm=float(moment(q, a)))
    return out


@contextlib.contextmanager
def clip_at_tip():
    """pivotflex._constraint reads the module constant CLIP_AT (v3's pointer tip r 47): our tip is at R_TIP."""
    old = pf.CLIP_AT
    pf.CLIP_AT = (H_LO / 2 - H / 2, 0.0, R_TIP)
    try:
        yield
    finally:
        pf.CLIP_AT = old


def offaxis_frame(m):
    """v3's off-axis cases on a frame3d model (master last, at the pivot on mid-height) with the load slot at R_LOAD,
    and buckling under a push along the arm: rotation free / held / clipped at R_TIP (pivotflex.buckle_c)."""
    sys.path.insert(0, fh.AF)
    import flexsway_v5e as fv
    C = np.linalg.inv(m['Kr'])[-6:, -6:]
    push = C @ np.array((1.0, 0, 0, 0, R_LOAD, 0))
    twist = C @ np.array((0, 0, 0, 0, 0, 10.0))
    pull = C @ np.array((0, 0, 10.0, 0, 0, 0))
    side = C @ np.array((0, 5.0, 0, 0, 0, 0))
    out = dict(push1N_at_slot_mm=float(push[0] + R_LOAD * push[4]), twist10Nmm_deg=float(math.degrees(twist[5])),
               pull10N_mm=float(pull[2]), side5N_mm=float(math.hypot(side[1], side[2])))
    with clip_at_tip():
        out['buckle_push_N'] = float(pf.buckle_c(m, fv, kind=None))
        out['buckle_push_held_N'] = float(pf.buckle_c(m, fv, kind='held'))
        out['buckle_push_clip_N'] = float(pf.buckle_c(m, fv, kind='clip'))
    return out


def loaded(solve, nq, to=20.0, step=2.0, strain=None):
    """Pivot shift (max over 0 .. +-to, angle prescribed) under Fz14 / Fz60 / Fy5 (pivotflex.loaded, any model)."""
    out = {}
    for nm, F in (('Fz14', (0.0, -fs.F_HOLD)), ('Fz60', (0.0, -fs.F_PEAK)), ('Fy5', (5.0, 0.0))):
        best, ok, smax = 0.0, True, 0.0
        q0, ok0 = solve(0.0, F, np.zeros(nq))
        if not ok0:
            out[nm] = dict(converged=False, shift_max=None, strain=None)
            continue
        best = math.hypot(q0[0], q0[1])
        for sg in (1, -1):
            q = q0.copy()
            for ph in np.arange(step, to + 1e-9, step):
                q, ok = solve(math.radians(sg * ph), F, q)
                if not ok:
                    break
                best = max(best, math.hypot(q[0], q[1]))
                if strain:
                    smax = max(smax, strain(q, math.radians(sg * ph)))
            if not ok:
                break
        out[nm] = dict(converged=bool(ok), shift_max=best if ok else None, strain=(smax if strain else None) if ok else None)
    return out


def hole_walls(base, arm, leaves=()):
    """Smallest wall from each reference hole (lead-in radius) to its block's outline and to any leaf."""
    out = {}
    for nm, pts, poly in (('A', REF_A, arm), ('B', REF_B, base)):
        for i, (x, y) in enumerate(pts):
            c = np.array([[x + (REF_D / 2 + LEAD) * math.cos(t), y + (REF_D / 2 + LEAD) * math.sin(t)]
                          for t in np.linspace(0, 2 * math.pi, 120)])
            pg = np.asarray(poly)
            d = float(pf._seg_d(c, pg, np.roll(pg, -1, 0)).min())
            if leaves:
                d = min(d, min(pf.poly_dist(c, np.asarray(q)) for q in leaves))
            out[f'{nm}{i + 1}'] = d
    return out


def r_flexure(L):
    """Largest radius of the flexure itself: leaves (+ EXT) and the free bodies (not F / M, which are the roots)."""
    r = [max(np.hypot(*np.asarray(lf['pts']).T)) + EXT for lf in L.leaves]
    r += [float(np.hypot(*np.asarray(pg).T).max()) for b, ps in L.bodies.items() if b not in ('F', 'M') for pg in ps]
    return max(r)


# ----------------------------------------------------------------------------- predictions per type
def predict_planar(vid):
    p = PLANAR[vid]
    r = dict(id=vid, kind=p['kind'], params={k: v for k, v in p.items()})
    for mat in ('PLA', 'PETG'):
        L, M, rr = curve_planar(vid, mat)
        r[mat] = metrics(rr)
        if mat == 'PLA':
            r['curve'] = [[round(x[0], 2), round(x[1], 5), round(x[2], 5), round(x[3], 3), round(x[4], 6)] for x in rr]
            r['shift_pad'] = [list(pf.shift_at(r['curve'], STOP)), list(pf.shift_at(r['curve'], -STOP))]
            q20 = [x for x in rr if abs(x[0] - 20.0) < 1e-9][0][5]
            r['body_rot20'] = {b: math.degrees(M.body_motion(q20, math.radians(20), b)[2]) for b in M.bodies}
            r['leaf_len'] = {lf['name']: float(np.hypot(*np.diff(np.asarray(lf['pts'])[[0, -1]], axis=0)[0])) for lf in L.leaves}
            r['loaded'] = loaded(M.solve, M.nq, strain=M.strain)
            r['step4b'] = step4b(M.solve, M.moment, M.nq)
            sh = (tuple(r['shift_pad'][0]), tuple(r['shift_pad'][1]))
            Lc = planar_layout(vid, sh)                    # as drawn: pads moved by the FE shift at the stops
            Mc = pf.GFE(Lc, 'PLA', 16)
            g = pf.gap_scan(Lc, Mc)
            r['gaps'] = {k: {kk: (vv if not isinstance(vv, dict) else {a: list(b) for a, b in vv.items()}) for kk, vv in v.items()}
                         for k, v in g.items()}
            r['gap_min'] = {n: min(v[n] for v in g.values()) for n in ('leaf_leaf', 'leaf_body', 'body_body')}
            r['arm_base_to_20'] = min(v['arm_base'] for k, v in g.items() if abs(int(k)) <= 20)
            r['hole_walls'] = hole_walls(Lc.base, Lc.arm, [q for _, q in pf.cad_leaves(Lc)])
            r['offaxis'] = offaxis_frame(pf.frame3d(Lc, 'PLA'))
            r['R_flexure'] = r_flexure(Lc)
    return r


def xsc_plane(mat='PLA'):
    v = fh.variant(XSC_TY)
    with fh.leaf_t(XSC_TY['t']):
        return v, fs.plane_model(v, mat, 20)


def predict_xsc():
    ty = XSC_TY
    v3 = json.load(open(fh.OUT))['coupons'][ty['id']]
    r = dict(id='XSC', kind='XSC', ref=ty['id'], t=ty['t'], strips=fh.strips(ty))
    for mat in ('PLA', 'PETG'):
        d = {k: v3[mat][k] for k in ('torque10', 'torque20', 'torque25', 'strain20', 'strain25', 'shift10', 'shift20', 'shift25')}
        for a in (10, 20):
            d[f'grams{a}'] = d[f'torque{a}'] / (R_LOAD * math.cos(math.radians(a))) / G * 1000.0
        r[mat] = d
    r['shift_pad'] = [list(fh.shift_at(ty, STOP)), list(fh.shift_at(ty, -STOP))]
    v, Pm = xsc_plane('PLA')
    nq = 2 + 3 * len(Pm.free)
    r['loaded'] = loaded(Pm.solve, nq, strain=lambda q, ph: Pm.strain(q, ph, ty['t'])[0])
    r['step4b'] = step4b(Pm.solve, Pm.moment, nq)
    # 3D frame: strips at their own heights, centred on mid-height (flexhinge.offaxis)
    v3d = dict(v)
    v3d['xs'] = {k: [(a - H / 2, b - H / 2) for a, b in rr] for k, rr in v['xs'].items()}
    with fh.leaf_t(ty['t']):
        m = fs.frame3d(v3d, 'PLA')
    r['offaxis'] = offaxis_frame(m)
    sh = (tuple(r['shift_pad'][0]), tuple(r['shift_pad'][1]))
    base, arm = xsc_faces(sh)
    r['leaf_gap'] = xsc_leaf_gap(base, arm)
    r['hole_walls'] = hole_walls(base, arm, [q for _, q, _, _ in fh.leaves(ty)])
    r['R_flexure'] = max(math.hypot(*p) for pg, pf_ in v['leaves'] for p in (pg, pf_)) + EXT
    return r


def xsc_leaf_gap(base, arm, step=0.5, every=2.5, skip=1.0):
    """flexhinge.deformed_leaf_gap with the compact base / arm: FE leaf centre lines over 0 .. +-STOP, smallest gap
    from a leaf face to the base and the moved arm (nodes within `skip` of a root left out)."""
    v, Pm = xsc_plane('PLA')
    t = XSC_TY['t']
    near = [i for i in range(Pm.N) if i not in Pm.fix and i not in Pm.fork and
            min(min(math.dist(Pm.X[i], Pm.X[j]) for j in Pm.fix), min(math.dist(Pm.X[i], Pm.X[j]) for j in Pm.fork)) >= skip]
    best = 9e9
    for sg in (1, -1):
        q = np.zeros(2 + 3 * len(Pm.free))
        for a in np.arange(step, STOP + 1e-6, step):
            ph = sg * a
            q, ok = Pm.solve(math.radians(ph), (0.0, 0.0), q)
            assert ok, ph
            if abs(a / every - round(a / every)) > 1e-9:
                continue
            pos = Pm.X + Pm.state(q, math.radians(ph))[:, :2]
            armp = pf.rotT(arm, ph, (q[0], q[1]))
            for poly in (np.asarray(base), armp):
                pts = pos[near]
                if pf._inside(pts, poly).any():
                    return -1.0
                best = min(best, float(pf._seg_d(pts, poly, np.roll(poly, -1, 0)).min()) - t / 2)
    return best


def predict_r3():
    d1 = json.load(open(df.OUT))['variants'][DRUM['id']]
    pm = pf.pin_model(DP)
    r = dict(id='R3', kind='drumpin', drum=DRUM['id'], t=d1['t'], pin=pm, dp=DP)
    for mat in ('PLA', 'PETG'):
        q = {k: d1[mat][k] for k in ('torque10', 'torque20', 'torque25', 'strain20', 'strain25')}
        for a in (10, 20):
            q[f'grams{a}'] = q[f'torque{a}'] / (R_LOAD * math.cos(math.radians(a))) / G * 1000.0
        q['shift10'] = q['shift20'] = q['shift25'] = 0.0
        q['torque20_with_friction_Fz14'] = q['torque20'] + pm['friction_Nmm']['Fz14']
        r[mat] = q
    r['loaded'] = {k: dict(converged=True, shift_max=pm[k], strain=d1['PLA']['strain20'], friction_Nmm=pm['friction_Nmm'][k])
                   for k in ('Fz14', 'Fz60', 'Fy5')}
    r['offaxis'] = dict(push1N_at_slot_mm=R_LOAD * pm['push1N_at_slot_mm'] / fh.R_LOAD ** 2 * R_LOAD,
                        twist10Nmm_deg=pm['twist10Nmm_deg'], pull10N_mm=pm['pull10N_mm'], side5N_mm=pm['side5N_mm'],
                        buckle_push_N=None, buckle_push_held_N=None, buckle_push_clip_N=None,
                        note='pin + yoke carry the in-plane and tilt loads (analytic); push at R_LOAD scaled from '
                             'pin_model (r^2)')
    r['shift_pad'] = [[0.0, 0.0], [0.0, 0.0]]
    c = pm['Fz14'] / fs.F_HOLD
    sb = {}
    for ph in (0.0, 20.0, -20.0):
        a = math.radians(ph)
        m_w = fs.F_HOLD * LEV_END * math.sin(a)
        m_f = math.copysign(d1['PLA']['torque20'], ph) if ph else 0.0
        ft = (m_f - m_w) / R_TIP
        F = np.array([0.0, -fs.F_HOLD]) + ft * np.array([-math.cos(a), -math.sin(a)])
        sb[f'{ph:g}'] = dict(converged=True, shift=float(c * np.hypot(*F)), clip_N=float(ft), weight_moment_Nmm=float(m_w),
                             flexure_moment_Nmm=float(m_f), note='analytic: pin compliance x |14 N + clip force| (+ play)')
    r['step4b'] = sb
    r['hole_walls'] = hole_walls(drum_base(), drum_arm())
    r['R_flexure'] = df.R_OUT
    return r


def predict(vid):
    if vid in PLANAR:
        return predict_planar(vid)
    return predict_r3() if vid == 'R3' else predict_xsc()


# ----------------------------------------------------------------------------- caliper readout (compact body holes)
def shift_from_calipers(m):
    """flexhinge.shift_from_calipers with this body's reference holes (A x +-6.5 y 15.5, B x +-10 y -16)."""
    old = (fh.REF_A, fh.REF_B)
    fh.REF_A, fh.REF_B = REF_A, REF_B
    try:
        return fh.shift_from_calipers(m)
    finally:
        fh.REF_A, fh.REF_B = old


def shift_selftest():
    old = (fh.REF_A, fh.REF_B)
    fh.REF_A, fh.REF_B = REF_A, REF_B
    try:
        return fh.shift_selftest()
    finally:
        fh.REF_A, fh.REF_B = old


def footprint():
    """Coupon bbox (x, y) from the outlines: rails / low pieces to the scale arc."""
    pts = [p for q in frame_polys().values() for p in q] + base_poly(arc_face(12.6)) + arm_poly(arm_arc_face(12.6))
    a = np.asarray(pts)
    return dict(x=[float(a[:, 0].min()), float(a[:, 0].max())], y=[float(a[:, 1].min()), float(a[:, 1].max())])


def main(argv):
    if argv[:1] == ['shift']:
        print(json.dumps(shift_from_calipers(json.load(open(argv[1]))), indent=1))
        return 0
    import multiprocessing as mp
    with mp.get_context('fork').Pool(len(IDS)) as pool:
        preds = pool.map(predict, IDS)
    v3c = json.load(open(pf.OUT))['variants']
    v3 = json.load(open(fh.OUT))['coupons'][XSC_TY['id']]
    res = dict(assumptions=dict(E=fs.E, nu=fs.NU, eps_allow=fs.EPS_ALLOW, loads=dict(Fz14=fs.F_HOLD, Fz60=fs.F_PEAK, Fy5=5.0),
                                brake_hold_nmm=HOLD, gap=GAP, ext=EXT, R_env=R_ENV, stop=STOP),
               body=dict(AI=AI, R_A=R_A, LEG_Y=LEG_Y, R_LOAD=R_LOAD, LEV_END=LEV_END, R_TIP=R_TIP, R_ARC=R_ARC, RAIL_X=RAIL_X,
                         BASE_X=BASE_X, BASE_Y0=BASE_Y0, REF_A=REF_A, REF_B=REF_B, footprint=footprint()),
               shift_selftest=shift_selftest(),
               v3c={k: dict(PLA={kk: v3c[k]['PLA'][kk] for kk in ('torque20', 'strain20', 'grams20')},
                            Fz14=v3c[k]['loaded']['Fz14']['shift_max'], R_flexure=v3c[k].get('R_flexure_coupon'),
                            R12=({kk: v3c[k]['R12'][kk] for kk in ('torque20', 'strain20')} if 'R12' in v3c[k] else None))
                    for k in V3C},
               xsc09_v3=dict(torque20=v3['PLA']['torque20'], strain20=v3['PLA']['strain20'], Fz14=pf.XSC09['Fz14']),
               variants={r['id']: r for r in preds})
    for r in preds:
        p = r['PLA']
        ld = r['loaded']
        print(f"{r['id']:4s} T20 {p['torque20']:.1f} (PETG {r['PETG']['torque20']:.1f}) strain20 {p['strain20'] * 100:.2f} % "
              f"25 {p['strain25'] * 100:.2f} % g20 {p['grams20']:.0f} | " +
              ', '.join(f"{k} {x['shift_max']:.3f}" if x['converged'] else f"{k} no conv" for k, x in ld.items()) +
              f" | buckle {r['offaxis'].get('buckle_push_N')} clip {r['offaxis'].get('buckle_push_clip_N')} | R {r['R_flexure']:.2f}",
              flush=True)
    json.dump(res, open(OUT, 'w'), indent=1, default=float)
    print('wrote', os.path.relpath(OUT, ROOT), 'footprint', res['body']['footprint'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
