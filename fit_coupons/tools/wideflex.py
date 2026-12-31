"""Full-size R1a / R2 sway forks for fit_coupons/v3e_finger-sway-dropin (base-only): geometry and predictions.

User (2026-12-25), after the R2D drop-in: "Why are the other type of flex units not on the plate, also do R1A and R2".
They do not fit the unchanged v5e frame GRIP-0279 (its stop pads reach r 10.23 from the sway axis, inside the R 12 the
v3d flexures need). The user chose "New frame, test-base only (Rec.)":

    GRIP-0323  R1a fork: GRIP-0280 X1 imported, every v3d R1a leaf and body EXACTLY as GRIP-0307 (pivotflex.butterfly2
               with fingerflex.R1A: t 0.5 / 0.45, P1 / P4 at 15 deg, P2 / P3 at 45 deg, 7.9 long, bow-tie B2). As in v3d
               nothing rigid is left inside R 12.6 of the sway axis except the F / M wedges and caps: a disc R_CLR is cut
               from GRIP-0280 over the leaf zone (its arms, inner blocks, top block face, foot top and flange top inside
               it), the fork top block is raised to ZT_R1A (roof over the disc), the F parts join the foot, the M parts the
               fork. The cut starts at XCUT0, 0.5 in front of the leaf zone, so the fork's front columns end 0.5 from the
               moving bodies (they would print fused 0.05 away otherwise).
    GRIP-0324  R2 fork: GRIP-0280 X1 imported, v3d R2 leaves EXACTLY as GRIP-0309 (pivotflex.cartwheel with
               fingerflex.R2: 2 leaves t 0.6 at +-40 deg joined on the axis, 11.4 + 11.4). The fixed roots (r 11.4 at
               +-140 deg, |y| 7.33) lie beside GRIP-0280's foot (|y| 6.02): a foot head |y| <= HEAD_Y carries them.
               GRIP-0280's inner blocks (x 16.5 .. 18, |y| 4.5 .. 10) are cut away (the fixed half leaves sweep there,
               relative to the fork); slots at both root faces put the free length at exactly 11.4 (v3d's root arcs).
    both       the flange screws move out to SCREW_NEW (|y| 10.6): GRIP-0280's (|y| 7.97) sit where R2's head and R1a's
               bow-tie hooks need room (the base pilot would open into R2's head pocket); flange widened to |y| FLANGE_Y,
               the old holes filled.
    both       outer stop arms |y| ARM_O (12 .. 15.5, z -3.2 + dz up to the top block, widened to 15.5) over the leaf
               zone: the stops move out of R 12 (for R1a nothing rigid may stay inside R_CLR); each fork's arm underside is
               set by its own dz so that it lands on the same pads at +-20 with its own FE shift (R1a's and R2's shifts at
               20 point opposite ways: one pad drawing can't serve both without it).
    R1a only   the fork's front columns (x < 16.5) would hang over the bow-tie, wings and bands across a 0.5 gap in print
               (flange down, -X up): a 45 deg cone (apex on the axis toward -X) is cut from them inside R_CLR, so their
               underside rises 45 deg inward (printable) and the gap to the moving bodies grows from 0.5 at R_CLR.
    GRIP-0325  test base for both: GRIP-0322's block, foot plate and scales, but no frame section in the leaf zone: the
               disc R_CLR is cut there (base-only: NOT the v5e frame), plus R2's head pocket and the 2 stop pads under the
               outer arms (r >= 15, outside R 12), drawn with the mean FE shift of R1a and R2 at +-20.

Frame as dropinflex: sway axis = world X through (y 0, z ZM); (y, z rel ZM) = the v3d coupon (x, y).

    python3 fit_coupons/tools/wideflex.py          # -> fit_coupons/tools/wideflex_results.json
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dropinflex as dx  # noqa: E402
import fingerflex as ff  # noqa: E402  (v3d; read only)
import pivotflex as pf  # noqa: E402
import gen_v5_flex as gx  # noqa: E402

fs = dx.fs
fe = dx.fe
OUT = os.path.join(HERE, 'wideflex_results.json')
G = dx.G
ROOT = dx.ROOT

R1A = ff.R1A                               # GRIP-0307's numbers (v3d)
R2 = ff.R2                                 # GRIP-0309's numbers (v3d)
VARIANTS = {'R1a': R1A, 'R2': R2}
R_CLR = R1A['R_base']                      # 12.6: v3d R1a's base / arm root arcs (0.6 outside the bow-tie's R 12)
assert abs(R_CLR - R1A['R_arm']) < 1e-9
ZT = dx.ZT                                 # GRIP-0280 fork top 12.66
ZT_R1A = 14.6                              # R1a: top block raised here in the leaf zone (roof over the disc R_CLR: 2.0)
XCUT0 = dx.X0 - 0.5                        # fork cuts start 0.5 in front of the leaf zone (16.0)
INNER_BLK = dx.INNER_BLK                   # GRIP-0280 inner blocks |y| 4.5 .. 10, |z| <= 3.2, x .. 17.99 (STL sections)
INNER_X1 = dx.INNER_X1
HEAD_Y, HEAD_Z0 = 8.6, -10.3               # R2 foot head: carries the fixed roots (r 11.4 + EXT at 140 deg: |y| <= 7.94)
SCREW_NEW = (10.6, gx.screws(dx.V)[0][1][1])   # flange screws (|y|, z rel): pilot D1.9 + 0.9 wall outside the head pocket
FLANGE_Y = SCREW_NEW[0] + 2.0              # flange widened to here (GRIP-0280: screw |y| + 2.0 as well)
SLOT_R0 = dx.SLOT_R0                       # R2 root slots from r 8 to the root (11.4), half width t / 2 + GAP_SLOT
ARM_O = (dx.AO, 15.5)                      # outer stop arms |y| (R1a: inside R_CLR cut away again by the disc)
ARM_Z = -gx.CHK_R                          # their underside before the per-fork dz (GRIP-0280's arm underside)
CONE_X = XCUT0                             # R1a: cone base (radius R_CLR) at the disc's start, apex toward -X 45 deg
# ---- test base GRIP-0325 (z rel ZM)
BASE_Y = 16.5                              # block |y|: the pads reach |y| 15.7
BASE_X0 = 14.4                             # block front as GRIP-0322 (x 14.4 .. 16.0 lies 0.5+ in front of the moving bodies)
PAD_X = (dx.X0 + 0.1, gx.XB)               # pads along the leaf zone under the outer arms
PAD_Y = (13.0, ARM_O[1])                   # pad = the outer arm underside at these local |y| turned to the stop
BLOCK_TOP = -9.0
PAD_FOOT = BLOCK_TOP - 0.3                 # pads run 0.3 into the block
POCKET_Y, POCKET_Z0 = HEAD_Y + gx.CLR, HEAD_Z0 - gx.CLR   # R2 head pocket in the base (open above, 0.1 per side / below)
YFOOT, ZFB = dx.YFOOT, dx.ZFB
SWAY = dx.SWAY
SCAN_TO = dx.SCAN_TO
MIN_LEAF_BODY = dx.MIN_LEAF_BODY


# ----------------------------------------------------------------------------- outlines (y, z rel ZM)
def arc(r, a0, a1, step=3.0):
    """Points on circle r from angle a0 to a1 (deg, pivotflex convention: P(r, a) = (r sin a, r cos a))."""
    n = max(int(abs(a1 - a0) / step) + 1, 2)
    return [dx.P(r, a) for a in np.linspace(a0, a1, n)]


def layout(vid):
    return pf.layout(VARIANTS[vid], coupon=False)


def fork_rigid_r1a():
    """R1a fork rigid section in the leaf zone: GRIP-0280's inverted U raised to ZT_R1A, minus the disc R_CLR (the M wedge
    and caps of the layout are added to it)."""
    ai, ao = dx.AI, dx.AO
    zo = math.sqrt(R_CLR ** 2 - ao ** 2)          # disc meets the arm's outer face
    zi = math.sqrt(R_CLR ** 2 - ai ** 2)          # ... its inner face
    yf = math.sqrt(R_CLR ** 2 - dx.ZF ** 2)       # ... the block face z ZF
    ao_a, ai_a, yf_a = (math.degrees(math.atan2(ao, zo)), math.degrees(math.atan2(ai, zi)), math.degrees(math.atan2(yf, dx.ZF)))
    assert zi < dx.ZF and zo > -gx.CHK_R
    return [(-ao, ZT_R1A), (-ao, zo)] + arc(R_CLR, -ao_a, -ai_a)[1:-1] + [(-ai, zi), (-ai, dx.ZF), (-yf, dx.ZF)] + \
        arc(R_CLR, -yf_a, yf_a)[1:-1] + [(yf, dx.ZF), (ai, dx.ZF), (ai, zi)] + arc(R_CLR, ai_a, ao_a)[1:-1] + [(ao, zo), (ao, ZT_R1A)]


def fork_rigid_r2():
    """R2 fork rigid section in the leaf zone: GRIP-0280's inverted U (no slots: conservative), inner blocks cut."""
    return gx.fork_section(dx.V)


def outer_arms(vid, dz):
    """The outer stop arms + top widening (both sides), as in the generator: box |y| ARM_O, z ARM_Z + dz .. top; R1a minus
    the disc (its inner face is the arc R_CLR where it reaches inside)."""
    zt = ZT_R1A if vid == 'R1a' else ZT
    zb = ARM_Z + dz
    y0, y1 = ARM_O
    if vid == 'R1a':
        za = math.sqrt(R_CLR ** 2 - y0 ** 2)
        yb = math.sqrt(R_CLR ** 2 - zb ** 2)
        a1, a2 = math.degrees(math.atan2(y0, za)), math.degrees(math.atan2(yb, zb))
        right = [(y1, zb), (y1, zt), (y0, zt), (y0, za)] + arc(R_CLR, a1, a2)[1:-1] + [(yb, zb)]
    else:
        right = [(y1, zb), (y1, zt), (y0, zt), (y0, zb)]
    return [right, [(-y, z) for y, z in right[::-1]]]


def flange_env(disc):
    """Fixed envelope over the whole leaf zone (foot, R2 head, widened flange: all inside |y| <= FLANGE_Y, z <= ZG);
    disc=True: minus the disc R_CLR (R1a)."""
    if not disc:
        return [(-FLANGE_Y, ZFB), (FLANGE_Y, ZFB), (FLANGE_Y, dx.ZG), (-FLANGE_Y, dx.ZG)]
    yd = math.sqrt(R_CLR ** 2 - dx.ZG ** 2)
    a = 180.0 - math.degrees(math.atan2(yd, -dx.ZG))      # angle of (yd, ZG) in P(r, a)
    return [(-FLANGE_Y, ZFB), (FLANGE_Y, ZFB), (FLANGE_Y, dx.ZG), (yd, dx.ZG)] + arc(R_CLR, a, 360.0 - a) + [(-yd, dx.ZG), (-FLANGE_Y, dx.ZG)]


def head_poly():
    return [(-YFOOT, ZFB), (YFOOT, ZFB), (YFOOT, HEAD_Z0), (HEAD_Y, HEAD_Z0), (HEAD_Y, dx.ZG), (-HEAD_Y, dx.ZG),
            (-HEAD_Y, HEAD_Z0), (-YFOOT, HEAD_Z0)]


def base_zone():
    """GRIP-0325 in the leaf zone (outer outline; slot and head pocket filled: the foot sits there): block below z
    BLOCK_TOP minus the disc."""
    yd = math.sqrt(R_CLR ** 2 - BLOCK_TOP ** 2)
    a = 180.0 - math.degrees(math.atan2(yd, -BLOCK_TOP))
    return [(-BASE_Y, -17.0), (BASE_Y, -17.0), (BASE_Y, BLOCK_TOP), (yd, BLOCK_TOP)] + arc(R_CLR, a, 360.0 - a) + \
        [(-yd, BLOCK_TOP), (-BASE_Y, BLOCK_TOP)]


def root_slots(vid):
    """R2: slots along each leaf from r SLOT_R0 to the root (11.4), half width t / 2 + GAP_SLOT (fork and foot side)."""
    p = VARIANTS[vid]
    w = p['t'] / 2 + dx.GAP_SLOT
    out = {}
    for side, a, L in (('fork_p', p['beta'], p['La']), ('fork_n', -p['beta'], p['La']),
                       ('foot_p', 180.0 - p['beta'], p['Lb']), ('foot_n', 180.0 + p['beta'], p['Lb'])):
        u, n = dx.u_(a), dx.n_(a)
        out[side] = [tuple(r * u + s * n) for r, s in ((SLOT_R0, -w), (L, -w), (L, w), (SLOT_R0, w))]
    return out


def extended_layout(vid, dz=0.0):
    """The v3d layout plus the rigid v3e geometry in the leaf zone: 'M' += fork, 'F' += foot / flange / base / pads."""
    L = layout(vid)
    for q in outer_arms(vid, dz):
        L.add('M', q)
    for q in pads():
        L.add('F', q)
    if vid == 'R1a':
        L.add('M', fork_rigid_r1a())
        L.add('F', flange_env(True))
    else:
        L.add('M', fork_rigid_r2())
        L.add('F', flange_env(False))
    L.add('F', base_zone())
    return L


# ----------------------------------------------------------------------------- stops on the front pads
def curve(vid, mat='PLA', E=None, F=(0.0, 0.0), to=SCAN_TO):
    M = pf.GFE(layout(vid), mat, 16, E=E)
    rr = pf.path(M, F=F, to=to, step=1.0)
    assert rr is not None, (vid, mat, F)
    return M, rr


def pad_shift():
    """Mean FE pivot shift (uy, uz) of R1a and R2 (PLA unloaded; the shift does not depend on E) at -20 / +20."""
    out = {}
    for ph in (-SWAY, SWAY):
        v = [dx.shift_fn(curve(k)[1])(ph) for k in VARIANTS]
        out[ph] = (float(np.mean([a[0] for a in v])), float(np.mean([a[1] for a in v])))
    return out


def under_seg(sg, dz=0.0):
    """Outer arm underside used as stop face (local, side sg), z ARM_Z + dz over local |y| PAD_Y, as a thin polygon."""
    z = ARM_Z + dz
    y0, y1 = sg * PAD_Y[0], sg * PAD_Y[1]
    return [(y0, z), (y1, z), (y1, z + 0.5), (y0, z + 0.5)]


def pads(sh=None):
    """Pad sections (+y and -y): the underside segment turned to the stop on its side (+y goes down at -20) with the
    drawn shift, down to PAD_FOOT."""
    sh = pad_shift() if sh is None else sh
    out = []
    for sg in (1, -1):
        ph = -sg * SWAY
        uy, uz = sh[ph]
        z = ARM_Z
        pi = pf.rotT([(sg * PAD_Y[0], z)], ph, (uy, uz))[0]
        po = pf.rotT([(sg * PAD_Y[1], z)], ph, (uy, uz))[0]
        q = [(pi[0], PAD_FOOT), (po[0], PAD_FOOT), tuple(po), tuple(pi)]
        out.append(q if sg > 0 else q[::-1])
    return out


def arm_dz(sh, target=SWAY, it=28):
    """Underside offset dz (+ up) of a fork's outer arms so that its first pad contact is at exactly +-target with its own
    shift sh (the pads are drawn for the mean shift)."""
    lo, hi = -0.6, 0.6
    for _ in range(it):
        mid = (lo + hi) / 2
        a = min(abs(stop_angle(sh, sg, dz=mid)[0] or 99.0) for sg in (1, -1))
        lo, hi = (lo, mid) if a >= target else (mid, hi)
    return hi


def stop_angle(sh, sg, dz=0.0, lo=15.0, hi=25.0, it=30):
    """First contact (signed deg; side sg = +1: the +y side goes down, phi < 0) of the fork's underside with the pads,
    with the fork's own FE shift sh(phi); also the clearance at 18 deg."""
    P_ = pads()

    def g(a):
        ph = -sg * a
        return min(dx.overlap(pf.rotT(under_seg(s, dz), ph, sh(ph)), q) for s in (1, -1) for q in P_)
    if g(hi) > 0:
        return None, g(hi)
    for _ in range(it):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
    return -sg * hi, g(SWAY - 2.0)


# ----------------------------------------------------------------------------- gap scan (v3d's, with the v3e rigid parts)
def gap_scan(vid, F=(0.0, 0.0), to=SCAN_TO, every=5.0, dz=0.0):
    L = extended_layout(vid, dz)
    M = pf.GFE(L, 'PLA', 16)
    res = pf.gap_scan(L, M, F=F, to=to, every=every)
    keys = ('leaf_leaf', 'leaf_body', 'body_body', 'arm_base')
    rows = {k: {kk: (round(v[kk], 4) if v[kk] < 1e8 else None) for kk in keys} | {'where': v['where']} for k, v in res.items()}
    inr = {k: v for k, v in res.items() if abs(float(k)) <= SWAY + 1e-9}
    past = {k: v for k, v in res.items() if abs(float(k)) > SWAY + 1e-9}
    wmin = {kk: min(v[kk] for v in inr.values()) for kk in keys}
    wpast = {kk: min(v[kk] for v in past.values()) for kk in keys} if past else {}
    return rows, wmin, wpast


def v3d_gap_scan(vid):
    """v3d's own scan (coupon base / arm) to compare the internal gaps (leaf-leaf, body-body) with."""
    L = ff.planar_layout(vid)
    M = pf.GFE(L, 'PLA', 16)
    res = pf.gap_scan(L, M, to=SCAN_TO, every=5.0)
    return {kk: min(v[kk] for v in res.values()) for kk in ('leaf_leaf', 'leaf_body', 'body_body')}


# ----------------------------------------------------------------------------- 3D frame at the MCP (bodies linked)
def frame3d_mcp(vid, mat='PLA', n=10):
    return dx.frame3d_mcp(VARIANTS[vid], mat, n)


def predict(vid):
    p = VARIANTS[vid]
    r = dict(id=vid, params={k: v for k, v in p.items() if not isinstance(v, (list, tuple, dict))})
    for mat in ('PLA', 'PETG'):
        M, rr = curve(vid, mat)
        d = ff.metrics(rr)
        for a in (10, 15, 20):
            d[f'grams{a}_r{dx.R_TEST:g}'] = float(abs(np.interp(a, [x[0] for x in rr], [x[3] for x in rr]))) / \
                (dx.R_TEST * math.cos(math.radians(a))) / G * 1000.0
        r[mat] = d
        if mat == 'PLA':
            r['curve'] = [[round(x[0], 2), round(x[1], 5), round(x[2], 5), round(x[3], 3), round(x[4], 6)] for x in rr]
            r['loaded'] = ff.loaded(M.solve, M.nq, strain=M.strain)
            sh = dx.shift_fn(rr)
            r['stop_nominal'] = {str(sg): stop_angle(sh, sg) for sg in (1, -1)}
            r['arm_dz'] = round(arm_dz(sh), 3)
            r['stop'] = {str(sg): stop_angle(sh, sg, dz=r['arm_dz']) for sg in (1, -1)}
            r['body_rot20'] = {b: math.degrees(M.body_motion(M.solve(math.radians(SWAY), (0.0, 0.0), np.zeros(M.nq))[0],
                                                             math.radians(SWAY), b)[2]) for b in M.bodies}
    r['design'] = {}
    for mat in ('PLA', 'PETG'):
        Ed = dx.e_design(mat)
        M, rr = curve(vid, mat, E=Ed)
        d = ff.metrics(rr)
        for a in (10, 15, 20):
            d[f'grams{a}_r{dx.R_TEST:g}'] = float(abs(np.interp(a, [x[0] for x in rr], [x[3] for x in rr]))) / \
                (dx.R_TEST * math.cos(math.radians(a))) / G * 1000.0
        d['E'] = Ed
        d['loaded'] = ff.loaded(M.solve, M.nq, strain=M.strain)
        r['design'][mat] = d
    r['gaps'], r['gap_min'], r['gap_past_stop'] = gap_scan(vid, dz=r['arm_dz'])
    r['gaps_Fz14'], r['gap_min_Fz14'], r['gap_past_stop_Fz14'] = gap_scan(vid, F=(0.0, -fs.F_HOLD), dz=r['arm_dz'])
    r['v3d_gap_min_recomputed'] = v3d_gap_scan(vid)
    m = frame3d_mcp(vid)
    r['mcp'] = dx.mcp_cases(m)
    r['buckling'] = dx.buckling(m)
    r['buckling_design'] = {}
    for mat in ('PLA', 'PETG'):
        k = dx.e_design(mat) / fs.E['PLA']
        r['buckling_design'][mat] = {nm: dict(crit_N=v['crit_N'] * k, ratio=v['ratio'] / k) for nm, v in r['buckling'].items()}
    a = np.linalg.inv(pf.frame3d(layout(vid), 'PLA', 10)['Kr'])[-6:, -6:]
    b = np.linalg.inv(m['Kr'])[-6:, -6:]
    r['frame3d_check'] = dict(rot_per_Nmm_pivot=float(a[3, 3]), rot_per_Nmm_mcp=float(b[3, 3]))
    return r


def geometry_checks():
    """Static 2D facts the generator relies on (at rest)."""
    out = {}
    s1 = layout('R1a')
    rigid_in = [q for b in ('F', 'M') for q in s1.bodies[b]]
    out['r1a_FM_max_r'] = max(math.hypot(*pt) for q in rigid_in for pt in q)
    out['r1a_moving_max_r'] = max(math.hypot(*pt) for b in s1.bodies if b not in ('F', 'M') for q in s1.bodies[b] for pt in q)
    out['r1a_roof_min'] = min(ZT_R1A - y for y in [z for _, z in fork_rigid_r1a() if abs(_) < dx.AI])
    L2 = layout('R2')
    lp = dict(L2.leaf_polys())
    roots = [pt for nm, q in lp.items() for pt in q if pt[1] < dx.ZG]
    out['r2_fixed_root_max_y'] = max(abs(y) for y, z in roots)
    out['r2_fixed_root_min_z'] = min(z for y, z in roots)
    out['head'] = dict(y=HEAD_Y, z0=HEAD_Z0)
    out['screw_new'] = SCREW_NEW
    out['pilot_to_pocket'] = SCREW_NEW[0] - gx.SCREW['pilot'] / 2 - POCKET_Y
    sc_old = gx.screws(dx.V)[0][1]
    out['old_pilot_top_vs_pocket'] = dict(pilot_top=sc_old[1] + gx.SCREW['pilot'] / 2, pocket_z0=POCKET_Z0, y=sc_old[0])
    out['pads'] = [[list(map(float, q)) for q in pd] for pd in pads()]
    out['pad_shift'] = {str(k): v for k, v in pad_shift().items()}
    out['leaf_vs_inner_blocks_rest_R2'] = min(dx.overlap(q, b) for _, q in L2.leaf_polys() for b in INNER_BLK)
    return out


def main():
    res = dict(assumptions=dict(R_CLR=R_CLR, ZT_R1A=ZT_R1A, XCUT0=XCUT0, head=[HEAD_Y, HEAD_Z0], screw_new=SCREW_NEW,
                                flange_y=FLANGE_Y, pad_x=PAD_X, pad_y=PAD_Y, base_y=BASE_Y, E=fs.E,
                                E_design={m: dx.e_design(m) for m in ('PLA', 'PETG')}, loads=fs.LOADS, R_test=dx.R_TEST),
               geometry=geometry_checks())
    v3d = json.load(open(ff.OUT))['variants']
    for vid in VARIANTS:
        r = predict(vid)
        r['v3d'] = {m: {k: v3d[vid][m][k] for k in ('torque10', 'torque20', 'strain20', 'shift20')} for m in ('PLA', 'PETG')}
        r['v3d']['loaded'] = {k: v['shift_max'] for k, v in v3d[vid]['loaded'].items()}
        r['v3d']['gap_min'] = v3d[vid]['gap_min']
        r['v3d']['offaxis'] = v3d[vid]['offaxis']
        res[vid] = r
        p, q = r['PLA'], r['PETG']
        print(f"{vid}: PLA T10 {p['torque10']:.1f} T20 {p['torque20']:.1f} (v3d {r['v3d']['PLA']['torque20']:.1f}) strain20 "
              f"{p['strain20'] * 100:.2f} % shift20 {p['shift20']:.4f} (v3d {r['v3d']['PLA']['shift20']:.4f}); PETG T20 {q['torque20']:.1f}")
        for m_, d in r['design'].items():
            print(f"   design {m_} E {d['E']:.0f}: T20 {d['torque20']:.1f} g10 {d['grams10_r24']:.0f} g20 {d['grams20_r24']:.0f} loaded "
                  f"{ {k: round(v['shift_max'], 3) for k, v in d['loaded'].items()} }")
        print('   stop nominal', r['stop_nominal'], 'dz', r['arm_dz'], 'stop', r['stop'], 'body rot20', {k: round(v, 2) for k, v in r['body_rot20'].items()})
        print('   gaps in +-20', {k: round(v, 3) for k, v in r['gap_min'].items()}, 'past', {k: round(v, 3) for k, v in r['gap_past_stop'].items()})
        print('   gaps Fz14', {k: round(v, 3) for k, v in r['gap_min_Fz14'].items()}, 'v3d', r['v3d']['gap_min'], 'v3d recomputed', r['v3d_gap_min_recomputed'])
        for m_, bd in r['buckling_design'].items():
            print('   buckling design', m_, {k: (round(v['crit_N'], 1), round(v['ratio'], 2)) for k, v in bd.items()})
        print('   mcp', {k: round(v['d_mcp'], 3) for k, v in r['mcp'].items()}, 'frame3d', r['frame3d_check'])
    print('geometry', json.dumps(res['geometry'], default=float)[:900])
    json.dump(res, open(OUT, 'w'), indent=1, default=float)
    print('wrote', os.path.relpath(OUT, ROOT))


if __name__ == '__main__':
    main()
