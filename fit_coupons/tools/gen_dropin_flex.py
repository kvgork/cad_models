"""Generate fit_coupons/v3e_finger-sway-dropin (assembly GRIP-9040): the R2D drop-in sway flexure for the v5e finger and
a small test base with the GRIP-0279 mount.

User (2026-12-25): "I have printed and tested the flex joints. Can you make a small version of R1A and R2 for use in the
fingers?" ... "PLA also fine" ... "Sway joint in v5e" ... "Coupons first (Rec.)" ... "A1: smaller R2 drop-in (Rec.)".
Geometry and predictions: dropinflex.py.

Parts (built in the v5e assembly frame, so they overlay the v5e exports directly):
  GRIP-0321  drop-in fork = GRIP-0280 X1 (v5e export, frozen: imported as STEP) with its 5 XSC leaf strips cut away
             between their roots, 2 slots cut in the fork top block, the arm undersides raised ARM_DZ (stop at +-20 with
             R2D's smaller pivot shift), the R2D leaves joined, label R2D on the top block. Fork, MCP side, side walls,
             foot, flange and screw holes are GRIP-0280's.
  GRIP-0322  test base = GRIP-0279's mount portion in the leaf zone (frame block section with the stop pads, foot slot
             0.1 per side, 2 pilots D1.9 x 7.5) on a block whose front wall is inside GRIP-0279's own solid (x 14.4 ..
             16.4), a foot plate and two angle scales for an M3 rod pointer through the MCP holes (r 30).

    python3 fit_coupons/tools/dropinflex.py && python3 fit_coupons/tools/gen_dropin_flex.py
    python3 fit_coupons/tools/verify_dropin_flex.py     (builds .sc + exports, checks, log)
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
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import parts  # noqa: E402
import dropinflex as dx  # noqa: E402
import wideflex as wf  # noqa: E402
import pivotflex as pf  # noqa: E402
import finger_common as f  # noqa: E402
import gen_v5_flex as gx  # noqa: E402
import gen_v5m as vm  # noqa: E402
from finger_common import c, box, prism_yz, prism_xz  # noqa: E402

VDIR = 'fit_coupons/v3e_finger-sway-dropin'
REV = 'X1'
PROJECT = 'fit_coupons'
ASSY = 'GRIP-9040'
PN = {'fork': 'GRIP-0321', 'base': 'GRIP-0322', 'fork_r1a': 'GRIP-0323', 'fork_r2': 'GRIP-0324', 'base_w': 'GRIP-0325'}
SRC_STEP = 'articulated_finger/v5e_flex-sway/exports/GRIP-0280_fork-flexure-xsc_X1.step'
SRC_BODY = 'GRIP-0280_fork-flexure-xsc_U'
SRC_VOL = 6414.364                  # GRIP-0280 X1 volume (mm3) the leaf cuts are measured against (verify)
ZM = dx.ZM
V = dx.V
XB, FLANGE = gx.XB, gx.FLANGE
P2 = dx.R2D
BAND = 3.0                          # XSC crossing band (split_v5e): leaves at |y| <= 2.4 there
FONT = "Liberation Sans"
DEB, LABEL_H = 0.6, 4.0
# ---- test base (z rel ZM, world x / y)
BASE_Z0 = -17.0                     # bed face (prints z down)
BLOCK_Y = 11.5                      # mount block |y| (frame section reaches 10.22)
BLOCK_X0 = 14.4                     # front wall from here to the leaf zone (16.4): inside GRIP-0279's solid (verify)
BLOCK_TOP = -9.0                    # block top under the frame section (its bottom is -9.3)
PLATE_X = (3.0, XB)                 # foot plate (front edge = the table edge in the test)
PLATE_Y = 35.5
PLATE_TOP = -14.5
SCALE_X = 3.0                       # scale face (x), the rod (r 1.5 at x 0) passes 1.5 in front of it
SCALE_Y = (23.5, PLATE_Y)
SCALE_TOP = 16.5
SCALE_PROF = [(SCALE_X, PLATE_TOP - 0.3), (14.0, PLATE_TOP - 0.3), (7.0, SCALE_TOP), (SCALE_X, SCALE_TOP)]   # wedge (x, z)
TICK_R0 = dx.R_TIP + 1.0            # ticks start 1.0 past the rod end (r 30), as v3d's arc
TICK_LEN = {0: 4.0, 10: 3.5, 20: 3.5}
TICK_SHORT = 2.0
TICK_W = 0.6
TICKS = list(range(-25, 26, 5))
PILOT_TEAR = True                   # pilots horizontal in this print direction: teardrop point +Z
ROD = dict(d=3.0, y0=-14.0, y1=dx.R_TIP)   # M3 threaded rod (LIB-0036 stock, cut 44) through the MCP holes: pointer
LABEL_BASE_AT = (26.0, 26.0)
# ---- R1a / R2 set (wideflex): built in the same frame, exported, then moved aside for the assembly view
SET_DY = 90.0                       # GRIP-0325 + GRIP-0323 (mounted) at +Y
PARK_DY = 160.0                     # GRIP-0324 parked beside it (rigid on GRIP-0325; the test swaps it in)
LABEL = {'fork_r1a': 'R1A', 'fork_r2': 'R2'}
ARM_X0 = 12.0                       # outer stop arms start at the front of the fork's columns (GRIP-0280 cheeks x 11 ..)
WIDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wideflex_results.json')


def wide():
    """wideflex results: per-fork arm underside offset (stop at exactly +-20 with its own shift) and the pad sections."""
    with open(WIDE) as fh:
        return json.load(fh)


def outer_arms(FK, vid, body):
    """Outer stop arms |y| ARM_O, underside ARM_Z + this fork's dz, up to the fork top (both sides), x ARM_X0 .. XE."""
    dz = wide()[vid]['arm_dz']
    zt = wf.ZT_R1A if vid == 'R1a' else dx.ZT
    for s_, sg in (('n', -1), ('p', 1)):
        ys = tuple(sorted((sg * wf.ARM_O[0], sg * wf.ARM_O[1])))
        box((ARM_X0, dx.XE), ys, (ZM + wf.ARM_Z + dz, ZM + zt), "join", body, f"{FK}_stop_arm_{s_}")


def fx(v):
    return round(float(v), 4)


def fname(k):
    return parts.fname(PN[k])


# ----------------------------------------------------------------------------- the drop-in fork
def leaf_between(pg, pf_, z0, z1, t):
    """split_v5e.leaf_between: the leaf's section (thickness t) clipped to z0 <= z <= z1 (a parallelogram)."""
    dy, dz = pf_[0] - pg[0], pf_[1] - pg[1]
    L = math.hypot(dy, dz)
    ny, nz = -dz / L, dy / L
    out = []
    for zz, sides in ((z0, (1, -1)), (z1, (-1, 1))):
        for sg in sides:
            oy, oz = pg[0] + sg * ny * t / 2, pg[1] + sg * nz * t / 2
            u = (zz - oz) / dz
            out.append((oy + u * dy, zz))
    return out


def fork_cmds():
    FK = fname('fork')
    c("component.activate", component=0)
    c("component.create", name=FK, activate=True, grounded=False)   # the part (printlist counts component.create)
    c("file.insert_step", path=SRC_STEP, name=f"{FK}_src")         # GRIP-0280 X1 inside it (import component)
    c("body.rename", body=SRC_BODY, name=FK)
    c("component.activate", component=f"{FK}_src")
    x0, x1 = dx.X0 - 0.1, dx.XE + 0.1
    LV = f"{FK}_r2d_leaves"
    # 1. R2D leaves as their own body first (full zone length: the part prints on the flange back x XE, the leaves start
    #    on the bed). They lie on the XSC strips' lines (both +-30 deg), so every cut below would cut them too.
    for i, (nm, poly) in enumerate(dx.leaves_cad()):
        prism_yz(gx.wz(poly), dx.X0, dx.XE, "new" if i == 0 else "join", LV, f"{FK}_leaf_{nm}")
    # 2. GRIP-0280's XSC strips go between their roots (split_v5e's cut order: low ends, crossing band, high ends). This
    #    separates the foot + flange from the fork: SolidCraft names that piece "<FK> (1)"; joined again in step 5.
    tc = gx.fs.T_LEAF + 0.1
    for k, (pg, pf_) in enumerate(V['leaves']):
        prism_yz(gx.wz(leaf_between(pg, pf_, V['zg'], -BAND, tc)), x0, x1, "cut", FK, f"{FK}_xsc_leaf_low_{k}")
    box((x0, x1), (-3.0, 3.0), (ZM - BAND - 0.01, ZM + BAND + 0.01), "cut", FK, f"{FK}_xsc_leaf_band")
    for k, (pg, pf_) in enumerate(V['leaves']):
        prism_yz(gx.wz(leaf_between(pg, pf_, BAND, V['zf'], tc)), x0, x1, "cut", FK, f"{FK}_xsc_leaf_high_{k}")
    # 3. slots in the fork top block for the fork-side leaf halves (free to r La)
    for s_, poly in zip('pn', dx.slots()):
        prism_yz(gx.wz(poly), x0, x1, "cut", FK, f"{FK}_slot_{s_}")
    # 4. arm (and outer-rib) undersides raised ARM_DZ over the pads: first pad contact at +-20 with R2D's pivot shift
    #    (GRIP-0279 unchanged)
    for s_, sg in (('n', -1), ('p', 1)):
        ys = tuple(sorted((sg * dx.TRIM_Y0, sg * (dx.AO + 0.01))))
        box(dx.TRIM_X, ys, (ZM - gx.CHK_R - 0.3, ZM - gx.CHK_R + dx.ARM_DZ), "cut", FK, f"{FK}_arm_trim_{s_}")
    # 5. fork + leaves + foot / flange: one body again
    c("solid.combine", target=FK, tools=[LV, f"{FK} (1)"], operation="join", name=f"{FK}_join_leaves")
    # 5. label on the fork top block (tells it from GRIP-0280, which looks the same from outside)
    ztop = ZM + dx.ZT
    c("sketch.create", plane="XY", offset=f"{fx(ztop - DEB)} mm", name=f"{FK}_label_sk")
    c("sketch.text", text="R2D", at=[fx(dx.XC), 0.0], height=f"{LABEL_H} mm", align="center", vertical_align="middle", font=FONT, bold=True)
    c("sketch.finish")
    c("solid.extrude", targets=[FK], distance=f"{fx(DEB + 0.01)} mm", operation="cut", name=f"{FK}_label")
    return FK


# ----------------------------------------------------------------------------- the test base
def teardrop_yz(d, y, z, n=27):
    """Circle (y, z) with a 45 deg point toward +Z (prints round lying horizontal)."""
    r = d / 2
    pts = [(y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in np.linspace(135.0, 405.0, n)]
    return pts + [(y, z + r * math.sqrt(2))]


def tick_poly(a_deg, r0, r1, side):
    """Tick on the scale face (y, z rel) at angle a from the rod's rest line (+y side; side -1 mirrors to -y)."""
    a = math.radians(a_deg)
    u = np.array([side * math.cos(a), math.sin(a)])
    n = np.array([-u[1], u[0]])
    w = TICK_W / 2
    return [tuple(r0 * u + w * n), tuple(r1 * u + w * n), tuple(r1 * u - w * n), tuple(r0 * u - w * n)]


def base_cmds():
    BS = fname('base')
    c("component.activate", component=0)
    c("component.create", name=BS, activate=True, grounded=True)
    box((BLOCK_X0, XB), (-BLOCK_Y, BLOCK_Y), (ZM + BASE_Z0, ZM + BLOCK_TOP), "new", BS, f"{BS}_block")
    prism_yz(gx.wz(gx.frame_section(V)), gx.X_ZONE[0], XB, "join", BS, f"{BS}_frame_section")
    box(PLATE_X, (-PLATE_Y, PLATE_Y), (ZM + BASE_Z0, ZM + PLATE_TOP), "join", BS, f"{BS}_foot_plate")
    for s_, sg in (('n', -1), ('p', 1)):
        ys = tuple(sorted((sg * SCALE_Y[0], sg * SCALE_Y[1])))
        prism_xz([(x, ZM + z) for x, z in SCALE_PROF], *ys, "join", BS, f"{BS}_scale_{s_}")
    yfoot, zfb = gx.foot_numbers(V)
    box((gx.X_ZONE[0], XB + 0.5), (-(yfoot + gx.CLR), yfoot + gx.CLR), (ZM + zfb - gx.CLR, ZM + V['zg'] + 1.0), "cut", BS, f"{BS}_foot_slot")
    sc, _ = gx.screws(V)
    for s_, (ys, zs) in zip('np', sc):
        prism_yz(teardrop_yz(gx.SCREW['pilot'], ys, ZM + zs), XB - gx.SCREW['depth'], XB + 0.5, "cut", BS, f"{BS}_flange_screw_pilot_{s_}")
    for s_, side in (('n', -1), ('p', 1)):
        for a in TICKS:
            ln = TICK_LEN.get(abs(a), TICK_SHORT)
            poly = tick_poly(a, TICK_R0, TICK_R0 + ln, side)
            prism_yz([(y, ZM + z) for y, z in poly], SCALE_X - 0.01, SCALE_X + DEB, "cut", BS, f"{BS}_tick_{s_}_{'m' if a < 0 else 'p'}{abs(a):02d}")
    c("sketch.create", plane="XY", offset=f"{fx(ZM + PLATE_TOP - DEB)} mm", name=f"{BS}_label_sk")
    c("sketch.text", text="V3E", at=[fx(LABEL_BASE_AT[0]), fx(LABEL_BASE_AT[1])], height="5 mm", align="center", vertical_align="middle",
      font=FONT, bold=True)
    c("sketch.finish")
    c("solid.extrude", targets=[BS], distance=f"{fx(DEB + 0.01)} mm", operation="cut", name=f"{BS}_label")
    c("component.activate", component=0)
    return BS


# ----------------------------------------------------------------------------- R1a / R2 forks and their test base
def _touch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return pf.poly_dist(a, b) < 1e-6 or pf._inside(a[:1], b).any() or pf._inside(b[:1], a).any()


def connect(pieces):
    """Join order (gen_finger_flex.connect): every piece overlaps one before it, so each join keeps one body."""
    done, rest = [pieces[0]], list(pieces[1:])
    while rest:
        for i, pc in enumerate(rest):
            if any(_touch(pc[1], q[1]) for q in done):
                done.append(rest.pop(i))
                break
        else:
            raise SystemExit(f"pieces not connected: {[r[0] for r in rest]}")
    return done


def clean(poly):
    """Polygon for a sketch: 4-decimal points, no repeats (SolidCraft refuses zero-length lines)."""
    out = []
    for y, z in poly:
        q = (fx(y), fx(z))
        if not out or q != out[-1]:
            out.append(q)
    if out[0] == out[-1]:
        out.pop()
    return out


def flange_new(FK, body):
    """Both wide forks: GRIP-0280's flange screw holes (|y| 7.97) filled, flange widened to |y| FLANGE_Y, new holes at
    |y| SCREW_NEW (GRIP-0280's sit where R2's head and R1a's hooks need room)."""
    sc_old, _ = gx.screws(V)
    for s_, (ys, zs) in zip('np', sc_old):
        gx.cyl_x(gx.SCREW['clear'] + 0.2, ys, ZM + zs, XB, XB + FLANGE, "join", body, f"{FK}_old_screw_fill_{s_}")
    box((XB, XB + FLANGE), (-wf.FLANGE_Y, wf.FLANGE_Y), (ZM + dx.ZFB, ZM + dx.ZG), "join", body, f"{FK}_flange_wide")
    for s_, sg in (('n', -1), ('p', 1)):
        gx.cyl_x(gx.SCREW['clear'], sg * wf.SCREW_NEW[0], ZM + wf.SCREW_NEW[1], XB - 0.1, XB + FLANGE + 0.1, "cut", body,
                 f"{FK}_flange_screw_{s_}")


def import_src(FK):
    c("component.activate", component=0)
    c("component.create", name=FK, activate=True, grounded=False)
    c("file.insert_step", path=SRC_STEP, name=f"{FK}_src")
    c("body.rename", body=SRC_BODY, name=FK)
    c("component.activate", component=f"{FK}_src")


def label_top(FK, text, ztop):
    c("sketch.create", plane="XY", offset=f"{fx(ztop - DEB)} mm", name=f"{FK}_label_sk")
    c("sketch.text", text=text, at=[fx(dx.XC), 0.0], height=f"{LABEL_H} mm", align="center", vertical_align="middle", font=FONT, bold=True)
    c("sketch.finish")
    c("solid.extrude", targets=[FK], distance=f"{fx(DEB + 0.01)} mm", operation="cut", name=f"{FK}_label")


def fork_r1a_cmds():
    """GRIP-0323: GRIP-0280 X1 with nothing rigid inside R_CLR over the leaf zone (disc cut from x XCUT0) except v3d
    R1a's F / M wedges and caps, the top block raised to ZT_R1A, v3d R1a's leaves and bodies."""
    FK = fname('fork_r1a')
    import_src(FK)
    L = wf.layout('R1a')
    LV = f"{FK}_r1a_moving"
    # 1. leaves + intermediate bodies (I1, B2, I3) as their own body, joined in a connected order
    pcs = [(f"{b}{i}", q) for b in ('B2', 'I1', 'I3') for i, q in enumerate(L.bodies[b])]
    pcs += [(f"leaf_{nm}", [tuple(x) for x in np.asarray(q)]) for nm, q in pf.cad_leaves(L)]
    for i, (nm, q) in enumerate(connect(pcs)):
        prism_yz(gx.wz(clean(q)), dx.X0, dx.XE, "new" if i == 0 else "join", LV, f"{FK}_{nm}")
    # 2. flange (before the disc: the old holes reach into it), outer stop arms, top block raised
    flange_new(FK, FK)
    outer_arms(FK, 'R1a', FK)
    box((dx.X0, dx.XE), (-dx.AO, dx.AO), (ZM + dx.ZT - 0.3, ZM + wf.ZT_R1A), "join", FK, f"{FK}_top_raise")
    # 3. the disc R_CLR over the leaf zone, from XCUT0 (0.5 in front of it): XSC leaves, inner blocks, arms, block face,
    #    foot top and flange top inside it go; fork and foot become two bodies ("<FK> (1)" = foot + flange)
    gx.cyl_x(2 * wf.R_CLR, 0.0, ZM, wf.XCUT0, dx.XE + 0.1, "cut", FK, f"{FK}_clear_disc")
    # 4. 45 deg cone in front of the disc (apex toward -X on the axis): the columns' faces over the moving bodies become
    #    printable slopes (flange down) instead of flat overhangs 0.5 above them
    c("solid.cone", radius=f"{fx(wf.R_CLR)} mm", height=f"{fx(-wf.R_CLR)} mm", base=[fx(wf.CONE_X), 0.0, fx(ZM)], axis="X",
      operation="cut", targets=[FK], name=f"{FK}_front_cone")
    # 5. M wedge + caps into the fork, F wedge + caps into the foot
    for i, q in enumerate(L.bodies['M']):
        prism_yz(gx.wz(clean(q)), dx.X0, dx.XE, "join", FK, f"{FK}_M{i}")
    for i, q in enumerate(L.bodies['F']):
        prism_yz(gx.wz(clean(q)), dx.X0, dx.XE, "join", f"{FK} (1)", f"{FK}_F{i}")
    c("solid.combine", target=FK, tools=[LV, f"{FK} (1)"], operation="join", name=f"{FK}_join_leaves")
    label_top(FK, LABEL['fork_r1a'], ZM + wf.ZT_R1A)
    return FK


def fork_r2_cmds():
    """GRIP-0324: GRIP-0280 X1 with its XSC strips cut (as GRIP-0321), the inner blocks cut from XCUT0, a foot head for
    the fixed roots, root slots on both sides (free length 11.4 as v3d's root arcs), v3d R2's leaves."""
    FK = fname('fork_r2')
    import_src(FK)
    p = wf.R2
    x0, x1 = dx.X0 - 0.1, dx.XE + 0.1
    LV = f"{FK}_r2_leaves"
    for i, (nm, q) in enumerate(pf.cad_leaves(wf.layout('R2'))):
        prism_yz(gx.wz(clean([tuple(v) for v in np.asarray(q)])), dx.X0, dx.XE, "new" if i == 0 else "join", LV, f"{FK}_leaf_{nm}")
    tc = gx.fs.T_LEAF + 0.1
    for k, (pg, pf_) in enumerate(V['leaves']):
        prism_yz(gx.wz(leaf_between(pg, pf_, V['zg'], -BAND, tc)), x0, x1, "cut", FK, f"{FK}_xsc_leaf_low_{k}")
    box((x0, x1), (-3.0, 3.0), (ZM - BAND - 0.01, ZM + BAND + 0.01), "cut", FK, f"{FK}_xsc_leaf_band")
    for k, (pg, pf_) in enumerate(V['leaves']):
        prism_yz(gx.wz(leaf_between(pg, pf_, BAND, V['zf'], tc)), x0, x1, "cut", FK, f"{FK}_xsc_leaf_high_{k}")
    for s_, sg in (('n', -1), ('p', 1)):        # inner blocks (the fixed half leaves sweep there, relative to the fork):
        ys = tuple(sorted((sg * 4.4, sg * dx.AI)))  # cut from XCUT0 with a 45 deg gable in front (printable, flange down)
        zc = gx.CHK_R + 0.1
        prism_xz([(wf.INNER_X1 + 0.01, ZM - zc), (wf.INNER_X1 + 0.01, ZM + zc), (wf.XCUT0, ZM + zc), (wf.XCUT0 - zc, ZM),
                  (wf.XCUT0, ZM - zc)], *ys, "cut", FK, f"{FK}_inner_block_{s_}")
    outer_arms(FK, 'R2', FK)
    sl = wf.root_slots('R2')
    for s_ in ('p', 'n'):
        prism_yz(gx.wz(clean(sl[f'fork_{s_}'])), x0, x1, "cut", FK, f"{FK}_root_slot_fork_{s_}")
    FT = f"{FK} (1)"
    box((dx.X0, XB), (-wf.HEAD_Y, wf.HEAD_Y), (ZM + wf.HEAD_Z0, ZM + dx.ZG), "join", FT, f"{FK}_foot_head")
    flange_new(FK, FT)
    for s_ in ('p', 'n'):
        prism_yz(gx.wz(clean(sl[f'foot_{s_}'])), x0, x1, "cut", FT, f"{FK}_root_slot_foot_{s_}")
    c("solid.combine", target=FK, tools=[LV, FT], operation="join", name=f"{FK}_join_leaves")
    label_top(FK, LABEL['fork_r2'], ZM + dx.ZT)
    return FK


def base_w_cmds():
    """GRIP-0325: GRIP-0322's block, foot plate and scales; in the leaf zone the disc R_CLR and R2's head pocket instead of
    GRIP-0279's frame section; stop pads along the axis in front of the leaf zone (x PAD_X) under the fork's columns."""
    BS = fname('base_w')
    c("component.activate", component=0)
    c("component.create", name=BS, activate=True, grounded=True)
    box((wf.BASE_X0, XB), (-wf.BASE_Y, wf.BASE_Y), (ZM + BASE_Z0, ZM + wf.BLOCK_TOP), "new", BS, f"{BS}_block")
    for s_, q in zip('pn', wide()['geometry']['pads']):
        prism_yz(gx.wz(clean(q)), wf.PAD_X[0], wf.PAD_X[1], "join", BS, f"{BS}_stop_pad_{s_}")
    box(PLATE_X, (-PLATE_Y, PLATE_Y), (ZM + BASE_Z0, ZM + PLATE_TOP), "join", BS, f"{BS}_foot_plate")
    for s_, sg in (('n', -1), ('p', 1)):
        ys = tuple(sorted((sg * SCALE_Y[0], sg * SCALE_Y[1])))
        prism_xz([(x, ZM + z) for x, z in SCALE_PROF], *ys, "join", BS, f"{BS}_scale_{s_}")
    yfoot, zfb = gx.foot_numbers(V)
    box((gx.X_ZONE[0], XB + 0.5), (-(yfoot + gx.CLR), yfoot + gx.CLR), (ZM + zfb - gx.CLR, ZM + V['zg'] + 1.0), "cut", BS, f"{BS}_foot_slot")
    box((gx.X_ZONE[0], XB + 0.5), (-wf.POCKET_Y, wf.POCKET_Y), (ZM + wf.POCKET_Z0, ZM + V['zg'] + 1.0), "cut", BS, f"{BS}_head_pocket")
    gx.cyl_x(2 * wf.R_CLR, 0.0, ZM, wf.XCUT0, XB + 0.1, "cut", BS, f"{BS}_clear_disc")
    for s_, sg in (('n', -1), ('p', 1)):
        prism_yz(teardrop_yz(gx.SCREW['pilot'], sg * wf.SCREW_NEW[0], ZM + wf.SCREW_NEW[1]), XB - gx.SCREW['depth'], XB + 0.5, "cut", BS,
                 f"{BS}_flange_screw_pilot_{s_}")
    for s_, side in (('n', -1), ('p', 1)):
        for a in TICKS:
            ln = TICK_LEN.get(abs(a), TICK_SHORT)
            poly = tick_poly(a, TICK_R0, TICK_R0 + ln, side)
            prism_yz([(y, ZM + z) for y, z in poly], SCALE_X - 0.01, SCALE_X + DEB, "cut", BS, f"{BS}_tick_{s_}_{'m' if a < 0 else 'p'}{abs(a):02d}")
    c("sketch.create", plane="XY", offset=f"{fx(ZM + PLATE_TOP - DEB)} mm", name=f"{BS}_label_sk")
    c("sketch.text", text="R12", at=[fx(LABEL_BASE_AT[0]), fx(LABEL_BASE_AT[1])], height="5 mm", align="center", vertical_align="middle",
      font=FONT, bold=True)
    c("sketch.finish")
    c("solid.extrude", targets=[BS], distance=f"{fx(DEB + 0.01)} mm", operation="cut", name=f"{BS}_label")
    c("component.activate", component=0)
    return BS


# ----------------------------------------------------------------------------- assembly
def params():
    for name, expr, why in [
        ("leaf_t", f"{P2['t']} mm", "R2D leaf thickness (v3d R2: 0.6; 0.5 keeps the strain at 20 deg under the 1.9 % the user printed in PLA)"),
        ("leaf_beta", f"{P2['beta']} deg", "R2D leaf angle from the fork axis (v3d R2: 40; 30 lets the fixed roots land on the foot inside the frame slot)"),
        ("leaf_fixed_L", f"{P2['Lb']} mm", "fixed half: axis to the foot top (z -8.66 = -10 cos 30)"),
        ("leaf_fork_L", f"{P2['La']} mm", "fork half: axis to the slot end in the fork top block (as v3d R2)"),
        ("slot_gap", f"{dx.GAP_SLOT} mm", "leaf face to slot wall (v3c / v3d drawn gap)"),
        ("arm_trim", f"{dx.ARM_DZ} mm", "arm undersides raised: the unchanged GRIP-0279 pads were drawn for XSC's pivot shift; R2D lands at 18.5 deg without it"),
        ("foot_clearance", f"{gx.CLR} mm", "foot in the slot per side, as GRIP-0279 (NEEDS PRINT TEST)"),
        ("rod_tip_r", f"{dx.R_TIP} mm", "M3 rod end (pointer) radius from the sway axis; ticks start 1 mm further out"),
        ("load_r", f"{dx.R_TEST} mm", "thread loop on the rod: weights hang here (as v3d's load slot)"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why)


def assembly():
    f.cmds.clear()
    vm.HWLIST.clear()
    reg = parts.register()
    c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'], revision=REV, project=PROJECT))
    params()
    comps = []
    for k, fn in (('base', base_cmds), ('fork', fork_cmds)):
        body = fn()
        c("component.activate", component=0)
        for ext in ('step', 'stl', '3mf'):
            q = dict(path=f"{VDIR}/exports/{parts.export(PN[k], REV, ext)}", bodies=[body])
            if ext != 'step':
                q['quality'] = 'fine'
            c(f"file.export_{ext}", **q)
        comps.append((body, PN[k]))
    # R1a / R2 forks and their test base (wideflex): built after the R2D set (its exports stay as they were), exported
    # before any move, then moved aside: GRIP-0325 with GRIP-0323 mounted at +SET_DY, GRIP-0324 parked at +PARK_DY
    for k, fn in (('base_w', base_w_cmds), ('fork_r1a', fork_r1a_cmds), ('fork_r2', fork_r2_cmds)):
        body = fn()
        c("component.activate", component=0)
        for ext in ('step', 'stl', '3mf'):
            q = dict(path=f"{VDIR}/exports/{parts.export(PN[k], REV, ext)}", bodies=[body])
            if ext != 'step':
                q['quality'] = 'fine'
            c(f"file.export_{ext}", **q)
        comps.append((body, PN[k]))
    for k, dy in (('base_w', SET_DY), ('fork_r1a', SET_DY), ('fork_r2', PARK_DY)):
        c("occurrence.move", occurrence=f"{fname(k)}:1", translate=[0.0, fx(dy), 0.0], move_grounded=True)
    # sway: revolute about +X through the virtual pivot (y 0, z ZM), +angle turns +Y toward +Z (flexsway phi);
    # the stops (+-20) are the arms on the pads (the flexure modelled as a rigid revolute, as v5e)
    c("joint.as_built", type="revolute", a=f"{fname('base')}:1", b=f"{fname('fork')}:1",
      at={"point": [fx(dx.XC), 0.0, fx(ZM)], "z": [1, 0, 0], "x": [0, 1, 0]}, name="sway", limits=[[-dx.SWAY, dx.SWAY]])
    c("joint.as_built", type="revolute", a=f"{fname('base_w')}:1", b=f"{fname('fork_r1a')}:1",
      at={"point": [fx(dx.XC), fx(SET_DY), fx(ZM)], "z": [1, 0, 0], "x": [0, 1, 0]}, name="sway_r1a", limits=[[-dx.SWAY, dx.SWAY]])
    f.rigid(f"{fname('base_w')}:1", f"{fname('fork_r2')}:1")      # parked: the test swaps it in for GRIP-0323
    for s_, sg in (('n', -1), ('p', 1)):
        comp = f"{vm.hw.fname('pt_k25x8')}_W{s_}"
        vm.place('pt_k25x8', comp, (XB + FLANGE, SET_DY + sg * wf.SCREW_NEW[0], ZM + wf.SCREW_NEW[1]), (1.0, 0.0, 0.0), role='ptscrew',
                 holder='base_w', group='flange_w')
        f.rigid(f"{fname('base_w')}:1", f"{comp}:1")
        c("component.metadata.set", component=comp, part_number='LIB-0028', description=reg['LIB-0028']['Description'],
          revision='-', bom_type='purchased')
    sc, _ = gx.screws(V)
    for s_, (ys, zs) in zip('np', sc):
        comp = f"{vm.hw.fname('pt_k25x8')}_F{s_}"
        vm.place('pt_k25x8', comp, (XB + FLANGE, ys, ZM + zs), (1.0, 0.0, 0.0), role='ptscrew', holder='base', group='flange')
        f.rigid(f"{fname('base')}:1", f"{comp}:1")
        c("component.metadata.set", component=comp, part_number='LIB-0028', description=reg['LIB-0028']['Description'],
          revision='-', bom_type='purchased')
    c("component.activate", component=0)
    for name, pn in comps:
        c("component.metadata.set", component=name, part_number=pn, description=reg[pn]['Description'], revision=REV, bom_type="normal")
    return list(f.cmds)


def script_path():
    return os.path.join(ROOT, VDIR, 'cad', parts.fname(ASSY) + '.json')


def write_if_changed(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(text)


FASTENERS = {
    "note": ("GRIP-0321 is held in the test base GRIP-0322 (and later in the v5e frame GRIP-0279) like GRIP-0280: 2 PT screws "
             "through the flange into the D1.9 x 7.5 pilots (6.5 mm engagement). GRIP-0323 (R1a) and GRIP-0324 (R2) go one at a "
             "time into the second base GRIP-0325 with 2 more PT screws (base only, no finger frame for them). Test hardware: one M3 threaded rod cut to 44 mm "
             "from the 300 mm stock, pushed through the fork's two MCP press holes (D3.1) as the pointer and load bar. No nuts "
             "(none in stock): the rod is held by the snug holes. Fits not printed yet: NEEDS PRINT TEST. One set per material: "
             "a PLA and a PETG set need this twice (the rod can move from set to set)."),
    "lines": [
        {"qty": 4, "where": "2 per test base: flange of GRIP-0321 to GRIP-0322 (D2.7 through the flange into the D1.9 x 7.5 pilots at "
                            "y +-7.97; the same 2 screws hold it in GRIP-0279 when it replaces GRIP-0280 in a v5e finger), and flange of "
                            "GRIP-0323 or GRIP-0324 to GRIP-0325 (new holes at y +-10.6, same pilot size); the parked fork needs none",
         "items": ["PT screw 2.5 x 8, pan washer head, WN 1411 (LIB-0028)"]},
        {"qty": 1, "where": "test rod: through both MCP press holes of GRIP-0321 (x 0, along Y), sticking out 30 mm (from the axis) on "
                            "the side under test, about 14 mm on the other; weights hang from a thread loop at r 24",
         "items": ["Threaded rod M3, cut 44 mm from the 300 mm stock (LIB-0036)"]},
    ]}

ORIENT = {"_note": (
    "model direction that faces the bed (tools/plates.py, tools/sortsheet.py). GRIP-0321 prints like GRIP-0280: flange back "
    "(+X face, x 37.3) on the bed, so the sway axis is build Z and both R2D leaves are upright walls 20.8 tall standing on the "
    "bed (each a stack of full layers bending in its own plane: the v3d rule, rotation axis = build Z). The MCP side then "
    "loads across the layers as in GRIP-0280 (its side walls are kept unchanged; interlayer stress not computed for GRIP-0321, see README Not checked). "
    "GRIP-0322 prints on its foot plate (-Z down): slot open upward, pads on top, scale faces vertical with debossed ticks, "
    "the 2 pilots horizontal with a teardrop point +Z. (GRIP-0279 itself prints on its back: its foot slot fit in this base "
    "is printed in another direction, see Not checked.) GRIP-0323 (R1a) and GRIP-0324 (R2) print like GRIP-0321: flange back "
    "down, sway axis = build Z, every leaf an upright wall (R1a's columns over the leaves are cut back by a 45 deg cone, R2's inner "
    "blocks by a 45 deg gable, so nothing hangs flat over the moving parts). GRIP-0325 prints like GRIP-0322 on its foot plate."),
    "GRIP-0321": [1, 0, 0], "GRIP-0322": [0, 0, -1], "GRIP-0323": [1, 0, 0], "GRIP-0324": [1, 0, 0], "GRIP-0325": [0, 0, -1]}


def main():
    cm = assembly()
    os.makedirs(os.path.join(ROOT, VDIR, 'exports'), exist_ok=True)
    write_if_changed(script_path(), json.dumps(cm, indent=1) + '\n')
    write_if_changed(os.path.join(ROOT, VDIR, 'print_orient.json'), json.dumps(ORIENT, indent=1) + '\n')
    write_if_changed(os.path.join(ROOT, VDIR, 'fasteners.json'), json.dumps(FASTENERS, indent=1, ensure_ascii=False) + '\n')
    print(os.path.relpath(script_path(), ROOT), len(cm), 'steps')


if __name__ == '__main__':
    main()
