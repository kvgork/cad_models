"""Concept models of a thumb made from the v5 finger (user 2026-12-07: "Now based on v5b create a concept for a thumb to
use with a hand consisting of v5b fingers"; intake: drive "Manual now, servo-ready", one sub version with a fixed angled
base (3 DOF) and one with a rotating base (4 DOF)). NO part numbers, NO exports: massing stage.

    python3 articulated_finger/tools/gen_v5_thumb.py [T1|T2 ...] [--servo]
        T1  concepts/v5_hand/cad/T1_thumb-3dof.json        v5 finger + manual brick on a fixed, angled base
        T2  concepts/v5_hand/cad/T2_thumb-4dof-turn.json   the same on a turning base (pronation), own shaft + brake
        --servo  the same with v5a's servo brick (scratch file only, used by the verifier for the servo-ready check)
    python3 articulated_finger/tools/verify_v5_thumb.py        (builds the .sc, then checks)

How it is built (one SolidCraft design per concept, world = the palm frame of thumbv5 = the index lane's frame):
  1. gen_v5.build() makes the v5 finger + brick in the thumb's local frame (v5 coordinates), with three hooks set
     here (gen_v5.py itself is not changed; v5a / v5b do not use this file):
       Kit           -> ThumbKit: concept names <key>_<inst>, no part numbers, no export steps
       frame_common  -> no tester dovetail: the brick ends at its bottom face (it mounts on the thumb base)
       HWB           -> HW (13.5): the manual brick keeps v5a's lane width 27, not v5b's 30
       shaft_b       -> shaft_knob: v5b's hand shaft (same horn arm, drum, brake, square end) with a 14 mm knob at the
                        back instead of v5b's +-24 mm side lever (a thumb sits in a hand)
     Finger, fork, cap, cranks, links, rods and pins are gen_v5's own functions with gen_v5's numbers: the same
     geometry as GRIP-0200 .. 0215 (+ GRIP-0165/0169/0170/0171).
  2. the grounded brick is moved by thumbv5.pose_matrix(POSE): every joint follows it.
  3. the base is built in the palm frame (T1: a wedge between the palm's side face and the brick's palm-side face;
     T2: a bearing block under the module's bottom end with the turn journal's bore, brake and stop groove, and a
     strut / wedge to the palm side face). T2's hub (journal + stop lug) is built with the module, rigid to the brick.
  4. the reference palm: the v5a assembly (GRIP-9027 .sc) inserted twice (index y 0, middle y -28), flexible.
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_v5 as v5  # noqa: E402
import gen_v5_concepts as c5  # noqa: E402
import finger_common as f  # noqa: E402
import thumbv5 as tm  # noqa: E402
from finger_common import c, box, prism_yz, fx  # noqa: E402

cyl_x = c5.cyl_x
CDIR = 'articulated_finger/concepts/v5_hand'
NAMES = {'T1': 'T1_thumb-3dof', 'T2': 'T2_thumb-4dof-turn'}
SCRATCH = '.agent-state/20261207-163703-v5-thumb-hand/scratch/thumb'
V5A_SC = os.environ.get('THUMB_PALM', 'articulated_finger/v5a_differential-servo/cad/GRIP-9027_assy-finger-differential-servo.sc')   # env override: scratch palm while v5a is rebuilt
PALM = (('index', 0.0), ('middle', -tm.PITCH))
ZM = f.Z_MCP
# ---- knobs (replace v5b's levers)
KNOB_D, KNOB_T = 14.0, 8.0                 # |y| 6.2 + 7 = 13.2 <= HW: inside the lane; knob centres 20.6 apart
KNOB_X = (v5.XB + 0.5, v5.XB + 0.5 + KNOB_T)
# ---- T1 base: wedge between the palm side face and the brick's +Y face
PALM_FACE_Y = tm.HW + 0.1                  # drawn 0.1 off the palm side face: the clearance check reads the seat
BRICK_FACE_Y = tm.HW + 0.1                 # ... and 0.1 off the brick's palm-side face (local +Y)
BASE_RECT = ((v5.XF + 0.5, v5.XB - 0.5), (-15.0, 45.0))   # (x, z) on the palm side face (v5a spine 13.2 .. 35.8)
SLAB_X = (v5.XF + 0.5, v5.XB - 0.5)        # local x of the base under the brick: fits the manual AND the servo brick
SLAB_Z = (v5.ZBOT + 0.5, v5.ZTOP_B - 0.5)
MOUNT_HOLES = ((18.0, -8.0), (30.0, 2.0))   # (x, z) on the palm side face: 2 x M3 heat-set insert holes (D4.0 x 6) in the
#                                            base, screws from inside the palm wall (NEEDS CHECK: reach past the servos)
INSERT = (4.0, 6.0)
# ---- T2: hub on the module's bottom end, bearing block, journal, brake, stops, knob
TA = tm.TURN_AXIS
HUB_Z = (v5.ZBOT - 4.1, v5.ZBOT - 0.1)     # hub plate under the brick bottom, drawn 0.1 off it (screwed on: the check reads the seat)
HUB_X = (-7.0, 20.0)
JOURNAL_D, JBORE_D = v5.DRUM_D, v5.BORE_D  # 12 / 12.3 as v5b
BEAR_Z = (HUB_Z[0] - 0.3 - 16.0, HUB_Z[0] - 0.3)   # bearing block, 0.3 under the hub plate
BEAR_R = 11.0
STRUT_Y = 23.0                             # base parts beside the module stay at local y >= this (module sweep <= 17.5,
#                                            hub boss <= 21.5)
LUG = dict(r=(8.4, 10.6), half=6.0, a=-90.0, z=(HUB_Z[0] - 2.2, HUB_Z[0] + 0.3))   # stop lug under the hub (deg about the axis, from local +X)
GROOVE_CLR = 0.6                           # radial play of the lug in its groove
TBRAKE = dict(t=1.35, L=8.0, gap=0.6, slot=1.0, nose_r=1.6, squeeze=0.4)   # v5b's brake numbers, on the journal
TKNOB = dict(d=20.0, t=8.0)
DELTA = (tm.TURN_RANGE[0] - tm.POSE['turn'], tm.TURN_RANGE[1] - tm.POSE['turn'])   # T2 joint range (from T1's pose)


class ThumbKit:
    """gen_v5's Assy interface without part numbers or exports: components <key>_<inst> (the v5 part keeps its key)."""
    LABEL = {'lever': 'knob'}
    concept = 'T1'
    servo = False
    description = "MASSING, THUMB FROM V5 FINGER"

    def __init__(self, key):
        self.key, self.comps, self.pn = key, [], {}

    def cname(self, k, i):
        return f"{self.LABEL.get(k, k)}_{i}"

    def occ(self, k, i):
        return f"{self.cname(k, i)}:1"

    def new(self, k, i, grounded=False):
        c("component.activate", component=0)
        c("component.create", name=self.cname(k, i), activate=True, grounded=grounded)
        self.comps.append((k, i))
        return self.cname(k, i)

    def header(self):
        f.cmds.clear()
        c("document.metadata.set", values={"part_number": f"CONCEPT-{self.concept}",
                                           "description": self.description, "revision": "-",
                                           "project": "articulated_finger"})

    def finish(self):
        """gen_v5.build() calls this before the thumb is placed: metadata only (no exports)."""

    def metadata(self):
        c("component.activate", component=0)
        for k, i in self.comps:
            c("component.metadata.set", component=self.cname(k, i), part_number="-",
              description="CONCEPT PART (V5 GEOMETRY)" if k in v5.PN_COMMON else "CONCEPT PART", bom_type="normal")

    def write(self, path=None):
        out = path or f"{CDIR}/cad/{NAMES[self.concept]}.json"
        os.makedirs(os.path.join(f.ROOT, os.path.dirname(out)), exist_ok=True)
        assert not any('export' in x['command'] for x in f.cmds)        # concept scripts never export
        with open(os.path.join(f.ROOT, out), 'w') as fh:
            fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in f.cmds) + '\n]\n')
        return out


def frame_common_thumb(n, x0, hw):
    """gen_v5.frame_common without the tester dovetail and floor: the brick's bottom face mounts on the thumb base."""
    c("parameters.add", name="lane_pitch", expression=f"{fx(v5.M.pitch)} mm", comment="finger pitch of the hand (v5a lanes): the thumb brick keeps the lane width")
    box((x0, v5.XB), (-hw, hw), (v5.ZBOT, v5.ZTOP), "new", n, "Spine")
    box((c5.L_TOWER[0], v5.XB), (-6.5, 6.5), (v5.ZTOP - 0.3, ZM + 6.5), "join", n, "SwayTower")
    for s, sg in (("n", -1), ("p", 1)):
        prism_yz(v5.pad_profile(sg), c5.L_BRIDGE[0] + 0.1, v5.XB, "join", n, f"SwayStopPad_{s}")
    cyl_x(c5.L_JOURNAL_TURN, 0, ZM, c5.L_TOWER[0] - 4.5, v5.XB + 0.5, "cut", n, "SwayBore")
    rl = c5.L_RELIEF
    cyl_x(c5.L_JOURNAL_TURN + 1.2, 0, ZM, *rl, "cut", n, "SwayBoreRelief")
    c("solid.cone", diameter=f"{fx(c5.L_JOURNAL_TURN + 1.2)} mm", top_diameter=f"{fx(c5.L_JOURNAL_TURN)} mm", height="0.6 mm",
      base=[fx(rl[0] + 0.01), 0, fx(ZM)], axis=[-1, 0, 0], operation="cut", targets=[n], name="SwayBoreReliefCone")


def shaft_knob(A, i, K):
    """gen_v5.shaft_b's shaft (horn arm, hub / flange, D12 drum in the brake, square end) with the square ending in a
    knob behind the brick (all three knobs on one plane: their centres are 20.6 apart, the knobs 14)."""
    g = v5.g
    sv, xa = v5.M.S[i], v5.ARM[i]
    axis = (sv['y'], ZM + sv['z'])
    lx = KNOB_X
    n = A.new(v5.DRIVE[i], 'S')
    prism_yz(g.hull(g.circle(axis, 4.2) + g.circle((K[1], K[2]), 2.6)), xa[0], xa[1], "new", n, f"{n}_arm")
    FL = v5.FLANGE
    if xa[1] < FL[0] - 0.5:
        cyl_x(8.4, *axis, xa[0], FL[0], "join", n, f"{n}_hub")
        cyl_x(2 * v5.FOOT_R, *axis, xa[0], xa[1], "join", n, f"{n}_foot")
        c("solid.cone", diameter=f"{2 * FL[2]} mm", top_diameter="8.4 mm", height=f"{fx(FL[2] - 4.2)} mm",
          base=[fx(FL[0] + 0.01), fx(axis[0]), fx(axis[1])], axis=[-1, 0, 0], operation="join", targets=[n], name=f"{n}_flange_cone")
        cyl_x(2 * FL[2], *axis, FL[0], FL[1], "join", n, f"{n}_flange")
    else:
        cyl_x(8.4, *axis, xa[0], FL[1], "join", n, f"{n}_hub")
        c("solid.cone", diameter=f"{2 * FL[2]} mm", top_diameter=f"{fx(2 * (FL[2] - (xa[1] - xa[0])))} mm",
          height=f"{fx(xa[1] - xa[0])} mm", base=[fx(xa[1] + 0.01), fx(axis[0]), fx(axis[1])], axis=[-1, 0, 0], operation="join",
          targets=[n], name=f"{n}_flange_cone")
        cyl_x(2 * FL[2], *axis, xa[1], FL[1], "join", n, f"{n}_flange")
    xd = lx[0] - 0.2
    cyl_x(v5.DRUM_D, *axis, FL[1] - 0.3, xd - 1.0, "join", n, f"{n}_drum")
    c("solid.cone", diameter=f"{v5.DRUM_D} mm", top_diameter=f"{v5.DRUM_D - 2.0} mm", height="1 mm",
      base=[fx(xd - 1.01), fx(axis[0]), fx(axis[1])], axis=[1, 0, 0], operation="join", targets=[n], name=f"{n}_drum_leadin")
    prism_yz(v5.square(axis, v5.SQ, v5.lever_dir(i)), xd - 0.3, lx[1] - 1.6, "join", n, f"{n}_square")   # 0.1 short of the knob hole bottom
    cyl_x(v5.PRESS, K[1], K[2], xa[0] - 0.5, xa[1] + 0.5, "cut", n, f"{n}_K_press")
    c("solid.cone", diameter=f"{v5.PRESS + 0.6} mm", top_diameter=f"{v5.PRESS} mm", height="0.3 mm",
      base=[fx(xa[0] - 0.01), fx(K[1]), fx(K[2])], axis=[1, 0, 0], operation="cut", targets=[n], name=f"{n}_K_leadin")
    kn = A.new('lever', f'V{i}')
    cyl_x(KNOB_D, *axis, *lx, "new", kn, f"{kn}_disc")
    for j in range(6):                      # six grip flutes
        a = math.radians(30 + 60 * j)
        cyl_x(3.0, axis[0] + KNOB_D / 2 * math.cos(a), axis[1] + KNOB_D / 2 * math.sin(a), lx[0] - 0.5, lx[1] + 0.5, "cut", kn, f"{kn}_flute_{j}")
    prism_yz(v5.square(axis, v5.SQ_HOLE, v5.lever_dir(i)), lx[0] - 0.5, lx[1] - 1.5, "cut", kn, f"{kn}_square_hole")
    return n


def mat34(T):
    return [[round(float(T[r][k]), 12) for k in range(4)] for r in range(3)]


def local_box_tool(name, x, y, z, T):
    """A box given in the thumb's local frame, as its own body, moved into the palm frame by T."""
    box(x, y, z, "new", name, name)
    c("solid.move", bodies=[name], matrix=mat34(T), name=f"{name}_move")


def local_cyl_tool(name, d, p, z0, z1, T, axis=(0, 0, 1)):
    c("solid.cylinder", diameter=f"{fx(d)} mm", height=f"{fx(z1 - z0)} mm", base=[fx(p[0]), fx(p[1]), fx(z0)],
      axis=list(axis), operation="new", body_name=name, name=name)
    c("solid.move", bodies=[name], matrix=mat34(T), name=f"{name}_move")


def palm_wedge(n, T, slab):
    """Palm-side plate (BASE_RECT on the palm side face) extruded along +Y, cut down to a slab given in the thumb's
    local frame (x, y, z ranges): what is left fills the gap between the palm side face and the thumb module."""
    (x0, x1), (z0, z1) = BASE_RECT
    box((x0, x1), (PALM_FACE_Y, 90.0), (z0, z1), "new", n, f"{n}_plate")
    local_box_tool(f"{n}_slab", *slab, T)
    c("solid.combine", target=n, tools=[f"{n}_slab"], operation="intersect", name=f"{n}_wedge")


def base_t1(A, T):
    n = A.new('base', 'B', grounded=True)
    palm_wedge(n, T, (SLAB_X, (BRICK_FACE_Y, 80.0), SLAB_Z))
    mount_holes(n)
    return n


def mount_holes(n):
    for k, (x, z) in enumerate(MOUNT_HOLES):
        f.cyl_y(INSERT[0], x, z, PALM_FACE_Y - 0.5, PALM_FACE_Y + INSERT[1], "cut", n, f"{n}_insert_hole_{k}")


def arc(r0, r1, a0, a1, cx, cy, nseg=24):
    p = [(cx + r1 * math.cos(math.radians(a0 + (a1 - a0) * k / nseg)), cy + r1 * math.sin(math.radians(a0 + (a1 - a0) * k / nseg))) for k in range(nseg + 1)]
    return p + [(cx + r0 * math.cos(math.radians(a1 - (a1 - a0) * k / nseg)), cy + r0 * math.sin(math.radians(a1 - (a1 - a0) * k / nseg))) for k in range(nseg + 1)]


def prism_xy_tool(name, pts, z0, z1, T, op_body=None):
    """(x, y) profile extruded z0 .. z1 in the local frame, as a new body moved by T (or, with op_body, cut from it
    after the move)."""
    c("sketch.create", plane="XY", offset=f"{fx(z0)} mm", name=f"{name}_sk")
    c("sketch.line", points=[[fx(x), fx(y)] for x, y in pts], closed=True)
    c("sketch.finish")
    c("solid.extrude", distance=f"{fx(z1 - z0)} mm", operation="new", body_name=name, name=name)
    c("solid.move", bodies=[name], matrix=mat34(T), name=f"{name}_move")


def hub_t2(A):
    """T2 hub, built with the module in the local frame (rigid to the brick): plate under the brick's bottom end out to
    the turn axis, the D12 journal down the axis (the turn input: knob on its end), a stop lug under the plate."""
    n = A.new('hub', 'H')
    box(HUB_X, (-tm.HW, TA[1] + 1.0), HUB_Z, "new", n, f"{n}_plate")
    f.cyl_z(2 * 8.0, TA[0], TA[1], *HUB_Z, "join", n, f"{n}_boss")
    f.cyl_z(JOURNAL_D, TA[0], TA[1], BEAR_Z[0] - 1.5, HUB_Z[0] + 0.3, "join", n, f"{n}_journal")
    c("sketch.create", plane="XY", offset=f"{fx(LUG['z'][0])} mm", name=f"{n}_lug_sk")
    c("sketch.line", points=[[fx(x), fx(y)] for x, y in arc(*LUG['r'], LUG['a'] - LUG['half'], LUG['a'] + LUG['half'], *TA, 8)], closed=True)
    c("sketch.finish")
    c("solid.extrude", distance=f"{fx(LUG['z'][1] - LUG['z'][0])} mm", operation="join", targets=[n], name=f"{n}_lug")
    zk = BEAR_Z[0] - 1.5
    k = A.new('turnknob', 'K')
    f.cyl_z(TKNOB['d'], TA[0], TA[1], zk - 0.1 - TKNOB['t'], zk - 0.1, "new", k, f"{k}_disc")   # on the journal end
    #                                                                       (pressed on a square there: not modelled)
    for j in range(8):
        a = math.radians(22.5 + 45 * j)
        f.cyl_z(3.0, TA[0] + TKNOB['d'] / 2 * math.cos(a), TA[1] + TKNOB['d'] / 2 * math.sin(a), zk - TKNOB['t'] - 0.5, zk + 0.5, "cut", k, f"{k}_flute_{j}")
    return n


def base_t2(A, T):
    """T2 base in the palm frame: bearing block round the journal (bore, v5b-type brake leaf + shoe, stop groove), a
    strut beside the module (local y >= STRUT_Y, outside its sweep) and the palm wedge, joined."""
    n = A.new('base', 'B', grounded=True)
    palm_wedge(n, T, ((-10.0, v5.XB - 0.5), (STRUT_Y, 80.0), (BEAR_Z[0], SLAB_Z[1])))
    local_box_tool(f"{n}_strut", (TA[0] - BEAR_R, TA[0] + BEAR_R), (STRUT_Y, STRUT_Y + 8.0), (BEAR_Z[0], 2.0), T)
    c("solid.combine", target=n, tools=[f"{n}_strut"], operation="join", name=f"{n}_strut_join")
    local_cyl_tool(f"{n}_block", 2 * BEAR_R, TA, *BEAR_Z, T)
    c("solid.combine", target=n, tools=[f"{n}_block"], operation="join", name=f"{n}_block_join")
    # bore, brake (leaf on the -X side of the bore, rooted at its -Y end, shoe pressing on the journal)
    local_cyl_tool(f"{n}_bore", JBORE_D, TA, BEAR_Z[0] - 1.0, BEAR_Z[1] + 1.0, T)
    c("solid.combine", target=n, tools=[f"{n}_bore"], operation="cut", name=f"{n}_bore_cut")
    b = TBRAKE
    xb1 = TA[0] - (JBORE_D / 2 + b['gap'])
    xb0 = xb1 - b['t']
    yr = (TA[1] - b['L'], TA[1] + 2.5)
    win = ((xb0 - b['slot'], TA[0] - 4.0), (yr[0], yr[1] + b['slot']))
    local_box_tool(f"{n}_brake_window", win[0], win[1], (BEAR_Z[0] - 1.0, BEAR_Z[1] + 1.0), T)
    c("solid.combine", target=n, tools=[f"{n}_brake_window"], operation="cut", name=f"{n}_brake_window_cut")
    local_box_tool(f"{n}_brake_leaf", (xb0, xb1), (yr[0] - 0.5, yr[1]), BEAR_Z, T)
    c("solid.combine", target=n, tools=[f"{n}_brake_leaf"], operation="join", name=f"{n}_brake_leaf_join")
    nose = (TA[0] - (JOURNAL_D / 2 - b['squeeze'] + b['nose_r']), TA[1])
    local_cyl_tool(f"{n}_brake_shoe", 2 * b['nose_r'], nose, *BEAR_Z, T)
    c("solid.combine", target=n, tools=[f"{n}_brake_shoe"], operation="join", name=f"{n}_brake_shoe_join")
    local_box_tool(f"{n}_brake_slot", (xb0 - b['slot'], xb0), (yr[0], yr[1] + b['slot']), (BEAR_Z[0] - 1.0, BEAR_Z[1] + 1.0), T)
    c("solid.combine", target=n, tools=[f"{n}_brake_slot"], operation="cut", name=f"{n}_brake_slot_cut")
    # stop groove: the lug's annular sector swept over the turn range (exact: a sector swept is a wider sector)
    a0 = LUG['a'] - LUG['half'] + DELTA[0]
    a1 = LUG['a'] + LUG['half'] + DELTA[1]
    prism_xy_tool(f"{n}_groove", arc(LUG['r'][0] - GROOVE_CLR, LUG['r'][1] + GROOVE_CLR, a0, a1, *TA), LUG['z'][0] - 0.5, BEAR_Z[1] + 0.5, T)
    c("solid.combine", target=n, tools=[f"{n}_groove"], operation="cut", name=f"{n}_groove_cut")
    mount_holes(n)
    return n


def brake_t2():
    """Holding torque of the turn brake, as gen_v5.brake_numbers (leaf width = bearing block height)."""
    b = TBRAKE
    w = BEAR_Z[1] - BEAR_Z[0]
    k = 3 * 2100.0 * (w * b['t'] ** 3 / 12) / b['L'] ** 3
    defl = b['squeeze'] - (JBORE_D - JOURNAL_D) / 2
    return dict(k=k, deflection=defl, force=k * defl, torque_nmm=0.3 * k * defl * JOURNAL_D)


def turn_joint_frame(T):
    p, d = tm.turn_axis(tm.POSE)
    return [fx(float(v)) for v in p], [fx(float(v)) for v in d]


def any_perp(d):
    d = np.array(d, float)
    a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
    x = a - d * np.dot(a, d)
    return [fx(float(v)) for v in x / np.linalg.norm(x)]


def build(concept, servo=False, palm=True, lane=False):
    """concept T1 / T2: the thumb module on its base at thumbv5.POSE (+ the 2 v5a palm fingers if palm).
    lane=True (concept is then only a label): the bare module in the v5 lane frame, frame grounded, no pose, no base:
    a hand's finger lane (gen_v5_hand.py), manual (knobs) or servo brick."""
    ThumbKit.concept, ThumbKit.servo = concept, servo
    ThumbKit.description = ("MASSING, FINGER LANE V5 " + ("SERVO" if servo else "MANUAL")) if lane else "MASSING, THUMB FROM V5 FINGER"
    v5.Kit = ThumbKit
    v5.frame_common = frame_common_thumb
    v5.HWB = v5.HW
    v5.shaft_b = shaft_knob
    if concept == 'T2' and not lane:
        _orig_fork = v5.fork

        def fork_and_hub(A_):             # the hub is built with the module (local frame), before the move
            r = _orig_fork(A_)
            hub_t2(A_)
            return r
        v5.fork = fork_and_hub
    try:
        A, info = v5.build('a' if servo else 'b')
    finally:
        if concept == 'T2' and not lane:
            v5.fork = _orig_fork
    o = A.occ
    if lane:
        A.metadata()
        info.update(T=np.eye(4), base=None)
        return A, info
    T = tm.pose_matrix(tm.POSE)
    for name, expr, why in [
        ("thumb_x", f"{tm.POSE['x']} mm", "CMC (v5 MCP centre) in the index lane frame: x (palm side -X)"),
        ("thumb_y", f"{tm.POSE['y']} mm", "CMC: y (+Y toward the thumb; the palm side face is at y 13.5 for 2 and 3 fingers)"),
        ("thumb_z", f"{tm.POSE['z']} mm", "CMC: z (index MCP at z 60.5)"),
        ("thumb_opp", f"{tm.POSE['opp']} deg", "opposition direction turned from forward toward the fingers (about palm Z)"),
        ("thumb_tilt", f"{tm.POSE['tilt']} deg", "open thumb leaned out from the palm (about palm X)"),
        ("thumb_pitch", f"{tm.POSE['pitch']} deg", "opposition direction raised above horizontal (about palm Y)"),
        ("thumb_turn", f"{tm.POSE['turn']} deg", "module turned about its long axis (T1 fixed; T2 joint TURN = turn - this)"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why + " [the pose is applied by gen_v5_thumb.py from thumbv5.POSE]")
    c("component.activate", component=0)
    if concept == 'T2':
        f.rigid(o('frame', 'G'), o('hub', 'H'))
        f.rigid(o('hub', 'H'), o('turnknob', 'K'))
    c("occurrence.move", occurrence=o('frame', 'G'), move_grounded=True, to_matrix=[v for r in mat34(T) for v in r])
    if servo:                              # the servo STEPs are grounded, not jointed: move them with the brick
        for i, sv in enumerate(v5.M.S):
            Ms = np.array([[0, -1, 0, v5.XS + 27.0], [-1, 0, 0, sv['y']], [0, 0, -1, ZM + sv['z'] - 5.7], [0, 0, 0, 1]], float)
            c("occurrence.move", occurrence=f"{v5.SNAME[i]}:1", move_grounded=True, to_matrix=[v for r in mat34(T @ Ms) for v in r])
    bn = (base_t1 if concept == 'T1' else base_t2)(A, T)
    c("component.activate", component=0)
    if concept == 'T1':
        f.rigid(o('base', 'B'), o('frame', 'G'))
    else:
        p, d = turn_joint_frame(T)
        c("joint.as_built", type="revolute", a=o('base', 'B'), b=o('hub', 'H'), at={"point": p, "z": d, "x": any_perp(d)},
          name="TURN", limits=[[round(DELTA[0], 2), round(DELTA[1], 2)]])
    c("occurrence.ground", occurrence=o('frame', 'G'), grounded=False)
    A.metadata()
    if palm:
        for nm, dy in PALM:
            c("component.insert_design", path=V5A_SC, name=nm, flexible=True, **({"translate": [0, dy, 0]} if dy else {}))
            c("occurrence.ground", occurrence=f"{nm}:1", grounded=True)
    info.update(T=T, base=bn)
    return A, info


def write(concept, servo=False, palm=True):
    A, info = build(concept, servo, palm)
    path = f"{SCRATCH}/{NAMES[concept]}_servo.json" if servo else None
    return A, info, A.write(path)


def _main():
    if '--pictures' in sys.argv:
        pictures([a for a in sys.argv[1:] if not a.startswith('--')] or None)
        return
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for k in (args or ['T1', 'T2']):
        A, info, js = write(k, servo='--servo' in sys.argv)
        print(js, len(f.cmds), 'steps')
    print('T2 turn brake (estimate):', {k: round(v, 2) for k, v in brake_t2().items()})
    print('pinch poses:', tm.pinch_poses())


# ---------------------------------------------------------------- pictures (docs/), from the built .sc, nothing saved
COLORS = {'base_B': '#7a7a7a', 'frame_G': '#b0b0b0', 'hub_H': '#4a90d9', 'turnknob_K': '#4a90d9'}


def pose_cmds(thumb=(0.0, 0.0, 0.0), turn=0.0, fingers=None, concept='T1'):
    """joint.limits / joint.drive steps that bring the thumb to (sway, MCP, PIP) (the other inputs locked while one
    moves, as the verifier), T2 to TURN, and the palm fingers to {name: (MCP, PIP)}."""
    lims = v5.limits()
    il = (lims['SWAY'], lims['MCP'], lims['CRANK'])
    cur, out = [0.0, 0.0, 0.0], []
    tgt = v5.M.inverse(*thumb)
    for i, v in v5.M.path(tuple(cur), tuple(tgt)):
        out += [{"command": "joint.limits", "params": {"joint": tm_in, "min": round(cur[k], 4), "max": round(cur[k], 4)}}
                for k, tm_in in enumerate(("SWAY", "MCP", "CRANK")) if k != i]
        out += [{"command": "joint.limits", "params": {"joint": ("SWAY", "MCP", "CRANK")[i], "min": il[i][0], "max": il[i][1]}},
                {"command": "joint.drive", "params": {"joint": ("SWAY", "MCP", "CRANK")[i], "value": round(v, 4)}}]
        cur[i] = v
    if concept == 'T2':
        out.append({"command": "joint.drive", "params": {"joint": "TURN", "value": round(turn, 4)}})
    for nm, (m, p) in (fingers or {}).items():
        one = [{"command": "joint.drive", "params": {"joint": f"{nm}:1: MCP", "value": m}},
               {"command": "joint.drive", "params": {"joint": f"{nm}:1: CRANK", "value": round(v5.M.k_of_pip(p), 4) if p > 0 else 0.0}},
               {"command": "joint.drive", "params": {"joint": f"{nm}:1: SWAY", "value": 0.0}}]
        out += one + one
    return out


def shots():
    pp = tm.pinch_poses()
    o = tm.OPEN
    out = []
    for cpt in ('T1', 'T2'):
        d = lambda turn: 0.0 if turn is None else turn - tm.POSE['turn']   # noqa: E731
        t_i, th_i, fg_i, _ = pp[(cpt, 'index')]
        t_m, th_m, fg_m, _ = pp[(cpt, 'middle')]
        out += [(f"{cpt}_open", cpt, dict(thumb=o, turn=0.0, fingers={}), (-15, 5, 60), 2.25, 0.35, 330),
                (f"{cpt}_open_fingers-curled", cpt, dict(thumb=o, turn=0.0, fingers={'index': (60.0, 90.0), 'middle': (60.0, 90.0)}), (-25, 5, 60), 1.75, 0.25, 330),
                (f"{cpt}_pinch-index", cpt, dict(thumb=th_i, turn=d(t_i), fingers={'index': fg_i}), (-45, 5, 70), 2.3, 0.35, 290),
                (f"{cpt}_pinch-middle", cpt, dict(thumb=th_m, turn=d(t_m), fingers={'middle': fg_m}), (-45, -5, 60), 2.3, 0.35, 290)]
    out += [("T2_turn-ends", 'T2', dict(thumb=(0.0, 20.0, 60.0), turn=DELTA[0], fingers={}), (0, 20, 30), 2.6, 0.3, 380),
            ("T2_base-detail", 'T2', dict(thumb=(0.0, 0.0, 0.0), turn=0.0, fingers={}), (50, 40, 10), 0.6, 0.3, 230),
            ("T1_base-detail", 'T1', dict(thumb=(0.0, 0.0, 0.0), turn=0.0, fingers={}), (25, 30, 0), 0.4, 0.2, 230)]
    return out


def pictures(only=None):
    import subprocess
    cap = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
    os.makedirs(os.path.join(f.ROOT, CDIR, 'docs'), exist_ok=True)
    for name, cpt, pose, tgt, yaw, pitch, dist in shots():
        if only and name not in only:
            continue
        js = f"{SCRATCH}/shot_{name}.json"
        open(os.path.join(f.ROOT, js), 'w').write(json.dumps(pose_cmds(concept=cpt, **pose)))
        bodies = []
        for b, col in COLORS.items():
            if cpt == 'T2' or b not in ('hub_H', 'turnknob_K'):
                bodies += ['--body', f"{b}:color={col}"]
        for b in ('distal_D', 'middle_M', 'proximal_P'):
            bodies += ['--body', f"{b}:color=#e8862a"]
        for b in ('knob_V0', 'knob_V1', 'knob_V2'):
            bodies += ['--body', f"{b}:color=#4a90d9"]
        out = f"{CDIR}/docs/{name}.png"
        cam = json.dumps(dict(target=list(tgt), yaw=yaw, pitch=pitch, distance=dist))
        p = subprocess.run(cap + ['solidcraft-cli', 'snapshot', js, '--in', f"{CDIR}/cad/{NAMES[cpt]}.sc", '--out', out, '--width', '1200',
                                  '--height', '900', '--camera', cam, '--no-grid'] + bodies, cwd=f.ROOT, capture_output=True, text=True)
        print(out, p.returncode, p.stderr[-300:])


if __name__ == '__main__':
    _main()
