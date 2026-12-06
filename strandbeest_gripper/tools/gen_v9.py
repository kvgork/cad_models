"""Generate v9_so101-servo/cad/GRIP-9026_assy-strandbeest-so101.json: a small v8b four-bar gripper that bolts onto
the SO-101 follower gripper and is driven by its own STS3215 (the stock moving jaw comes off).

User request 2026-11-29: "make the new version that can be added on the SO-101 gripper while being powered by the
larger servo"; choices: the gripper's own STS3215, v8b made smaller; size: "grasp UTP cable connectors but be as small
as possible". So the jaws close to a 10 mm clamp gap (an RJ45 plug is 11.7 wide: it is gripped just before the flat)
and open to ~17.3 mm; the leg is a new fit with the real part sizes as constraints (fourbar9.py).

Same topology as v8b (gen_v8.py b): per finger two identical four-bar legs A, B (D apart) geared to one crank angle,
the jaw on both P pins (hole at A, 2 mm slot at B), finger 2 = finger 1 mirrored about the clamp line; idlers on solid
D8 frame posts under a D10 cap-head pin; one top plate on the 4 Q columns. Same z stack as v8, so v8's pins are reused
(GRIP-0120 Q snap pin, 0121 / 0122 press pins B / P, 0139 idler cap pin).

New for the servo: the STS3215 horn axis is the crank axis of leg A1. A hub (GRIP-0189) is screwed to the horn with
4 M3 (Ø14 circle), turns in a D23.3 bearing in the frame base, drives crank A1 by two pegs and carries A1's D4
double-D shaft with the snap barb above the top plate. The frame hangs on an L bracket (GRIP-0199) screwed through the
two M3 holes in the follower's -Y wall.

Frames: the generator works in the leg frame (v8's: O_A1 at the origin, the clamp flat along +x, z up the stack).
SO-101 follower frame (LIB-0005 as supplied): the gripper STS3215 sits with its output axis along +X through
(y 0.13, z 24.35), horn face at x 21.4 (placement found by interference: tools in the README). Leg -> follower:
X = z + XB, Y = YH - y, Z = x + ZH (jaws point +Z, along the fixed jaw; the module stands in front of the follower,
base at x 30.5 clear of its rim).

Z stack (leg frame): horn face -9.1 | hub -10.1 ... 4.45 | base 0-4 | gears 4.5-9.5 (idlers 4.5-9.0) |
flange 9.5-10, boss to 13.5 | coupler 10-13.5 | rocker 14-17.5, jaw 14-22 | top plate 22.5-26.5.

    python3 strandbeest_gripper/tools/gen_v9.py          (from the repo root)
    tools/build.sh strandbeest_gripper/v9_so101-servo
    python3 strandbeest_gripper/tools/verify_v9.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import parts  # noqa: E402
import fourbar9 as fb  # noqa: E402

REV = lambda pn: parts.register()[pn]['Rev']  # noqa: E731

VDIR = 'strandbeest_gripper/v9_so101-servo'
ASSY = 'GRIP-9026'
PN = {'frame': 'GRIP-0187', 'plate': 'GRIP-0188', 'hub': 'GRIP-0189',
      ('crank', 'A1'): 'GRIP-0190', ('crank', 'B1'): 'GRIP-0191', ('crank', 'A2'): 'GRIP-0192', ('crank', 'B2'): 'GRIP-0193',
      'idler': 'GRIP-0194', 'coupler': 'GRIP-0195', 'rocker': 'GRIP-0196', 'jaw': 'GRIP-0197',
      'shaft': 'GRIP-0198', 'bracket': 'GRIP-0199',
      'pin_q': 'GRIP-0120', 'pin_b': 'GRIP-0121', 'pin_p': 'GRIP-0122', 'pin_x': 'GRIP-0139'}
LEGS = ('A1', 'B1', 'A2', 'B2')

# ---------------------------------------------------------------------------- SO-101 interface (follower frame)
XH_FACE = 21.4                  # STS3215 horn top face (x), axis along +X
YH, ZH = 0.13, 24.35            # horn axis
XB = 30.5                       # frame base bottom: 0.5 in front of the follower's rim (x max 30.0)
SERVO_IN_FOLLOWER = [[0, 0, 1, 2.7], [-1, 0, 0, 12.63], [0, -1, 0, 24.35]]   # LIB-0009 model frame -> follower
WALL_Y = -24.2                  # follower -Y wall outer face; 2 x D3.2 holes along Y at x -5.0 / 3.1, z 24.35
WALL_HOLES_X = (-5.0, 3.1)
WALL_T = 6.8                    # wall thickness at the holes (faces y -24.2 / -17.4)

# ---------------------------------------------------------------------------- dimensions
CLEAR = 0.15
MOD, ZC, ZX = 0.8, 33, 19       # crank Z33: its tip circle (14.0) reaches past the eccentric boss (13.65 from O)
BACKLASH = 0.25
RC, RX = MOD * ZC / 2, MOD * ZX / 2
E = fb.LEG['r']
SHAFT_D, SHAFT_AF = 4.0, 3.2    # crank shafts D4, two flats 3.2 apart (key + print flats)
BOSS_R = E + (SHAFT_D / 2 + CLEAR) + 1.0          # eccentric boss: 1.0 wall outside the shaft bore
RING_BORE_R = BOSS_R + CLEAR
RING_R = RING_BORE_R + 1.8      # coupler ring wall 1.8 (fit: ring outer = e + 5.1)
FLANGE_R = BOSS_R + 1.0         # thrust flange the ring rests on (clipped to the gear root circle)
ROOT_R = RC - 1.25 * MOD
BAR_W = 6.0                     # link width
JAW_W, JAW_H = 7.0, 8.0
CLAMP_GAP = 10.0                # RJ45 width 11.7 grips 0.85 per jaw above the flat
L_FREE = 30.0
JAW_SLOT = 2.0
EYE_Q = 10.0                    # rocker eye at Q
JOURNAL_D = 5.4                 # Q journal (rocker bore 5.7)
POST_D = 6.0                    # Q column post (frame) and stub (top plate)
O_STUB_D = 7.0                  # top-plate stub over the eccentric boss
BASE_T = 4.0
XPOST_D, XCAP_D, XLIFT = 8.0, 10.0, 0.2
Z_GEAR, GEAR_T, IDLE_T = 4.5, 5.0, 4.5
Z_GTOP = Z_GEAR + GEAR_T
Z_L1, LINK_T, GAP = 10.0, 3.5, 0.5
Z_L1T = Z_L1 + LINK_T
Z_L2 = Z_L1T + GAP
Z_L2T = Z_L2 + LINK_T
Z_JAWT = Z_L2 + JAW_H
TP0, TP_T = Z_JAWT + GAP, 4.0
TP1 = TP0 + TP_T

# pins (v8 values: the reused v8 pins come out identical)
PIN_R = (3.4 - 2 * CLEAR) / 2
FLAT = 0.25
HEAD_H, BARB_H, BARB_UP, SLOT_W, SLOT_DOWN, SHANK_OVER = 3.0, 1.5, 0.2, 0.8, 4.0, 0.3
PRESS_CH = 0.3
PHEAD_H = 1.5
XPOST_TOP = Z_GEAR + IDLE_T - PHEAD_H
# D4 crank shaft (snap, head under the base)
SH_HEAD_D, SH_HEAD_H = 7.0, 2.0
SH_BARB_D, SH_BARB_TIP, SH_SLOT, SH_SLOT_DOWN = 4.8, 3.6, 0.9, 5.0
SH_SEAT = 2.5

# horn hub
Z_HORN = -XB + XH_FACE                             # -9.1: horn top face
HORN_REC_D, HORN_REC_H = 20.3, 1.0                 # recess over the D20 horn disc (as the stock gripper hub)
HUB_D = 23.0
HUB_BORE = HUB_D + 2 * CLEAR                       # frame bearing
HUB_Z0 = Z_HORN - HORN_REC_H + 0.05                # -10.05: recess ceiling drawn 0.05 off the horn top (designed contact)
HUB_TOP = Z_GEAR - 0.05                            # crank A1 rests on it (0.05 drawn gap)
HORN_SCREW_R, HORN_SCREW_LEN = 7.0, 10.0           # 4 x M3x10 socket head into the horn, on a D14 circle at 45 deg
SCREW_D, SCREW_CB_D = 3.4, 6.0
HORN_THREAD = 2.5                                  # horn disc thickness (thread length)
CB_FLOOR = Z_HORN - HORN_THREAD + HORN_SCREW_LEN   # head seat
HUB_CENTRE_D, HUB_CENTRE_H = 6.5, 1.8              # relief for the horn's centre screw head (1.5 proud)
PEG_R, PEG_D, PEG_H = 7.5, 3.8, 3.0                # drive pegs (hub top) into crank A1
PEG_HOLE_D, PEG_HOLE_H = 4.1, 3.2

# bracket to the follower -Y wall (leg frame: the wall face is at y = YH - WALL_Y)
BR_T = 4.0
BR_Y0 = YH - WALL_Y + 0.1                          # arm inner face, 0.1 off the wall
BR_X = (-7.0, 7.0)                                 # arm height (leg x), centred on the wall holes (leg x 0)
BR_Z0 = min(WALL_HOLES_X) - XB - 4.0               # arm back end
TAB_X = (-9.0, 9.0)
TAB_Y0 = BR_Y0 - 3.0                               # flange / tab inner edge
TAB_SCREWS = ((-5.0, BR_Y0 + BR_T / 2 - 0.5), (5.0, BR_Y0 + BR_T / 2 - 0.5))
NUT_AF, NUT_T = 5.5, 2.4

# ---------------------------------------------------------------------------- geometry
P0 = fb.pose(0.0)
_M = fb.metrics()
YMIN = _M['ymin']
YC = YMIN - JAW_W / 2 - CLAMP_GAP / 2
XHy = -(YC + RX)
D = 2 * math.sqrt((RC + RX) ** 2 - XHy ** 2)
assert D > 2 * (RC + MOD) + 0.5, D
assert BOSS_R + E <= RC + MOD + 0.01 - 0.3, (BOSS_R + E, RC)     # boss inside the tip circle (prints on the gear)


def mir(p):
    return (p[0], 2 * YC - p[1])


def leg_pts(leg, pose=P0):
    s = D if leg[0] == 'B' else 0.0
    q = {k: (v[0] + s, v[1]) for k, v in pose.items()}
    return q if leg[1] == '1' else {k: mir(v) for k, v in q.items()}


JP = {leg: leg_pts(leg) for leg in LEGS}
XC = {1: (D / 2, -XHy), 2: mir((D / 2, -XHy))}
NOTCH_Y = (CLAMP_GAP + 2 * _M['ymax'] - 2 * YMIN) / 2 + 0.5     # half the max gap + 0.5


def to_leg(p):
    """follower (world) point -> leg frame."""
    return (p[2] - ZH, YH - p[1], p[0] - XB)


LEG_FROM_FOLLOWER = [[0, 0, 1, -ZH], [0, -1, 0, YH], [1, 0, 0, -XB]]


def matmul34(a, b):
    """3x4 rigid transforms: a o b."""
    out = []
    for i in range(3):
        row = [sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
        row.append(sum(a[i][k] * b[k][3] for k in range(3)) + a[i][3])
        out.append(row)
    return out


def fx(v):
    return round(v, 4)


cmds = []


def c(command, **params):
    cmds.append({"command": command, "params": params})


def cname(key, i):
    return f"{parts.fname(PN[key])}_{i}"


def occ(key, i):
    return f"{cname(key, i)}:1"


def new_component(name, grounded=False):
    c("component.activate", component=0)
    c("component.create", name=name, activate=True, grounded=grounded)


def _ops(p, op, body):
    if op == "new":
        p["body_name"] = body
    else:
        p["targets"] = [body]
    return p


def cyl(d, z0, h, pt, op, body, name):
    c("solid.cylinder", **_ops(dict(diameter=d if isinstance(d, str) else f"{fx(d)} mm", height=f"{fx(h)} mm",
                                    base=[fx(pt[0]), fx(pt[1]), fx(z0)], operation=op, name=name), op, body))


def poly(name, pts, z0, h, op, body):
    c("sketch.create", plane="XY", offset=f"{fx(z0)} mm", name=f"{name}_sk")
    c("sketch.line", points=[[fx(x), fx(y)] for x, y in pts], closed=True)
    c("sketch.finish")
    c("solid.extrude", **_ops(dict(distance=f"{fx(h)} mm", operation=op, name=name), op, body))


def slot(name, p, q, w, z0, h, op, body):
    c("sketch.create", plane="XY", offset=f"{fx(z0)} mm", name=f"{name}_sk")
    c("sketch.slot.center_to_center", p0=[fx(p[0]), fx(p[1])], p1=[fx(q[0]), fx(q[1])], width=w)
    c("sketch.finish")
    c("solid.extrude", **_ops(dict(distance=f"{fx(h)} mm", operation=op, name=name), op, body))


def box(name, x0, x1, y0, y1, z0, z1, op, body):
    c("solid.box", **_ops(dict(length=f"{fx(x1 - x0)} mm", width=f"{fx(y1 - y0)} mm", height=f"{fx(z1 - z0)} mm",
                               center=[fx((x0 + x1) / 2), fx((y0 + y1) / 2), fx((z0 + z1) / 2)], operation=op, name=name), op, body))


def circle_pts(ctr, r, n=72, ymax=None):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        y = r * math.sin(a)
        if ymax is not None:
            y = max(-ymax, min(ymax, y))
        out.append((ctr[0] + r * math.cos(a), ctr[1] + y))
    return out


def hull(points):
    pts = sorted(set((round(x, 4), round(y, 4)) for x, y in points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def disc_hull(discs, extra=()):
    return hull([(p[0] + r * math.cos(a * math.pi / 18), p[1] + r * math.sin(a * math.pi / 18))
                 for p, r in discs for a in range(36)] + list(extra))


def lens_pts(c1, r1, c2, r2, n=96):
    """Outline of disc(c1, r1) clipped to disc(c2, r2) (flange on the gear root circle)."""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        p = (c1[0] + r1 * math.cos(a), c1[1] + r1 * math.sin(a))
        d = math.hypot(p[0] - c2[0], p[1] - c2[1])
        if d > r2:
            p = (c2[0] + (p[0] - c2[0]) * r2 / d, c2[1] + (p[1] - c2[1]) * r2 / d)
        pts.append(p)
    return pts


def deboss(body, text, center, h, z_top, name, angle=0.0):
    a = math.radians(angle)
    at = (center[0] + math.sin(a) * h / 2, center[1] - math.cos(a) * h / 2)
    c("sketch.create", plane="XY", offset=f"{fx(z_top - 0.6)} mm", name=f"{name}_sk")
    c("sketch.text", text=text, at=[fx(at[0]), fx(at[1])], height=h, angle=fx(angle), align="center")
    c("sketch.finish")
    c("solid.extrude", distance="0.7 mm", operation="cut", targets=[body], name=name)


# ---------------------------------------------------------------------------- gears (gen_v8)
def inv(a):
    return math.tan(a) - a


def gear_points(ctr, z, phase_deg, n_flank=7):
    r = MOD * z / 2
    rb = r * math.cos(math.radians(20))
    ra, rf = r + MOD, r - 1.25 * MOD
    psi_p = (math.pi * MOD / 2 - BACKLASH / 2) / (2 * r)
    a_p = math.radians(20)

    def half(R):
        return psi_p + inv(a_p) - inv(math.acos(rb / max(R, rb)))
    r0 = max(rb, rf)
    radii = [r0 + (ra - r0) * i / (n_flank - 1) for i in range(n_flank)]
    pts = []
    for k in range(z):
        phi = math.radians(phase_deg) + 2 * math.pi * k / z
        flank = ([(rf, half(rb))] if rf < rb else []) + [(R, half(R)) for R in radii]
        pts += [(R, phi - h) for R, h in flank] + [(R, phi + h) for R, h in reversed(flank)]
        nxt = phi + 2 * math.pi / z
        a0, a1 = phi + flank[0][1], nxt - flank[0][1]
        pts += [(rf, a0 + (a1 - a0) * i / 3) for i in range(1, 3)]
    return [(ctr[0] + R * math.cos(a), ctr[1] + R * math.sin(a)) for R, a in pts]


def mesh_phase(ph_a, z_a, c_a, c_b, z_b):
    ra, rb = MOD * z_a / 2, MOD * z_b / 2
    alpha = math.degrees(math.atan2(c_b[1] - c_a[1], c_b[0] - c_a[0]))
    pa = 360.0 / z_a
    d = ((alpha - ph_a + pa / 2) % pa) - pa / 2
    s = -ra * math.radians(d)
    return alpha + 180.0 - math.degrees((s - math.pi * MOD / 2) / rb)


PH = {'A1': 0.0}
PH['X1'] = mesh_phase(PH['A1'], ZC, JP['A1']['O'], XC[1], ZX)
PH['B1'] = mesh_phase(PH['X1'], ZX, XC[1], JP['B1']['O'], ZC)
PH['X2'] = mesh_phase(PH['X1'], ZX, XC[1], XC[2], ZX)
PH['A2'] = mesh_phase(PH['X2'], ZX, XC[2], JP['A2']['O'], ZC)
PH['B2'] = mesh_phase(PH['X2'], ZX, XC[2], JP['B2']['O'], ZC)


# ---------------------------------------------------------------------------- pins (gen_v8)
def two_flats(body, p, r, zl, zh, flat=FLAT):
    off = r - flat
    for s_, tag in ((-1, 'flat'), (1, 'flat2')):
        c("solid.box", length="20 mm", width="10 mm", height=f"{fx(zh - zl + 2)} mm",
          center=[fx(p[0]), fx(p[1] + s_ * (off + 5)), fx((zl + zh) / 2)],
          operation="cut", targets=[body], name=f"{body}_{tag}")


def snap_pin(body, p, z_seat, z_cap, down=False, head_h=HEAD_H, r=PIN_R, head_d="ppin_head_d",
             shank_d="ppin_d", barb=("barb_d", "barb_tip_d"), slot_w="snap_slot", slot_down=SLOT_DOWN, flat=FLAT,
             op_head="new"):
    """One-piece snap pin: head face at z_seat, barb shoulder BARB_UP past z_cap (the far face).
    op_head="join" grows the shank from an existing body (the horn hub) instead of a head."""
    s_ = -1 if down else 1
    z_sh = z_cap + s_ * BARB_UP
    z0 = z_seat - s_ * head_h
    top = z_sh + s_ * BARB_H
    if op_head == "new":
        cyl(head_d, min(z0, z_seat), head_h, p, "new", body, f"{body}_head")
    lo, hi = sorted((z_seat - s_ * (0.01 if op_head == "new" else 0.3), z_sh + s_ * SHANK_OVER))
    cyl(shank_d, lo, hi - lo, p, "join", body, f"{body}_shank")
    big, tip = barb
    if not down:
        c("solid.cone", diameter=big, top_diameter=tip, height=f"{BARB_H} mm", base=[fx(p[0]), fx(p[1]), fx(z_sh)],
          operation="join", targets=[body], name=f"{body}_barb")
    else:
        c("solid.cone", diameter=tip, top_diameter=big, height=f"{BARB_H} mm", base=[fx(p[0]), fx(p[1]), fx(top)],
          operation="join", targets=[body], name=f"{body}_barb")
    zl, zh = sorted((z0 if op_head == "new" else z_seat, top))
    two_flats(body, p, r, zl, zh, flat)
    sl = BARB_H + BARB_UP + slot_down
    c("solid.box", length=slot_w, width="20 mm", height=f"{fx(sl + 1)} mm",
      center=[fx(p[0]), fx(p[1]), fx(top - s_ * (sl / 2 - 0.5))], operation="cut", targets=[body], name=f"{body}_slot")
    return abs(z_sh - z_seat)


def press_pin(body, p, z_bot, z_head):
    cyl("ppin_d", z_bot, z_head - z_bot + 0.01, p, "new", body, f"{body}_shank")
    cyl("ppin_head_d", z_head, PHEAD_H, p, "join", body, f"{body}_head")
    two_flats(body, p, PIN_R, z_bot, z_head + PHEAD_H)
    return z_head - z_bot


# ---------------------------------------------------------------------------- parts
ATTACH = []
COMPS = []
HUB_SCREWS = [(HORN_SCREW_R * math.cos(math.radians(45 + 90 * k)), HORN_SCREW_R * math.sin(math.radians(45 + 90 * k)))
              for k in range(4)]
PEGS = [(0.0, PEG_R), (0.0, -PEG_R)]               # +-90 deg from J1 (J1 on +x at the build pose)


def frame():
    name = cname('frame', 'F')
    c("component.create", name=name, activate=True, grounded=True)
    COMPS.append(('frame', 'F'))
    discs = [(JP['A1']['O'], HUB_BORE / 2 + 2.5)]
    for leg in LEGS:
        if leg != 'A1':
            discs.append((JP[leg]['O'], SH_HEAD_D / 2 + 0.3 + 2.0))
        discs.append((JP[leg]['Q'], POST_D / 2 + 3.0))
    discs += [(XC[1], XPOST_D / 2 + 2.0), (XC[2], XPOST_D / 2 + 2.0)]
    tab = [(TAB_X[0], TAB_Y0), (TAB_X[1], TAB_Y0), (TAB_X[1], BR_Y0 + BR_T), (TAB_X[0], BR_Y0 + BR_T)]
    poly("base", disc_hull(discs, tab), 0.0, BASE_T, "new", name)
    x0 = XC[1][0] + XPOST_D / 2 + 3.0
    poly("slot_notch", [(x0, YC - NOTCH_Y), (300, YC - NOTCH_Y), (300, YC + NOTCH_Y), (x0, YC + NOTCH_Y)],
         -0.5, BASE_T + 1, "cut", name)
    for leg in LEGS:
        q = JP[leg]['Q']
        cyl("post_d", BASE_T - 0.01, Z_L2 - GAP - BASE_T + 0.01, q, "join", name, f"fr_post_Q{leg}")
        cyl("journal_d", Z_L2 - GAP - 0.3, Z_L2T + GAP - (Z_L2 - GAP) + 0.3, q, "join", name, f"fr_journal_Q{leg}")
    for f in (1, 2):
        cyl("xpost_d", BASE_T - 0.3, XPOST_TOP - BASE_T + 0.3, XC[f], "join", name, f"fr_post_X{f}")
    # holes after every join
    cyl("hub_bore", -0.5, BASE_T + 1, JP['A1']['O'], "cut", name, "fr_hub_bearing")
    for leg in LEGS:
        o, q = JP[leg]['O'], JP[leg]['Q']
        if leg != 'A1':
            cyl("shaft_bore", -0.5, Z_GEAR + 1, o, "cut", name, f"fr_bore_O{leg}")
            cyl(SH_HEAD_D + 0.6, -0.5, SH_SEAT + 0.5, o, "cut", name, f"fr_cbore_O{leg}")
        cyl("pin_d", -0.5, Z_L2T + GAP + 1, q, "cut", name, f"fr_bore_Q{leg}")
        cyl("head_d", -0.5, 3.5, q, "cut", name, f"fr_cbore_Q{leg}")
    for f in (1, 2):
        cyl("pin_d", -0.5, XPOST_TOP + 1, XC[f], "cut", name, f"fr_bore_X{f}")
        cyl("head_d", -0.5, 2.5, XC[f], "cut", name, f"fr_barb_recess_X{f}")
    for k, p in enumerate(TAB_SCREWS):
        cyl("screw_d", -0.5, BASE_T + 1, p, "cut", name, f"fr_tab_screw_{k}")
    deboss(name, "V9", (D / 2, 6.0), 4.0, BASE_T, "label_frame")


def bracket():
    """L bracket: flange under the frame tab (2 M3 + nuts), arm back along the follower's -Y wall (2 M3 + nuts)."""
    name = cname('bracket', 'F')
    new_component(name)
    COMPS.append(('bracket', 'F'))
    box("br_flange", TAB_X[0], TAB_X[1], TAB_Y0, BR_Y0 + BR_T, -BR_T, -0.05, "new", name)
    box("br_arm", BR_X[0], BR_X[1], BR_Y0, BR_Y0 + BR_T, BR_Z0, -0.05 - 0.3, "join", name)
    for k, p in enumerate(TAB_SCREWS):
        cyl("screw_d", -BR_T - 0.5, BR_T + 1, p, "cut", name, f"br_tab_screw_{k}")
    for k, xw in enumerate(WALL_HOLES_X):
        zl = xw - XB
        c("solid.cylinder", diameter="screw_d", height=f"{fx(BR_T + 1)} mm", base=[0.0, fx(BR_Y0 - 0.5), fx(zl)],
          axis=[0, 1, 0], operation="cut", targets=[name], name=f"br_wall_screw_{k}")
    ATTACH.append((occ('frame', 'F'), occ('bracket', 'F')))


def plate():
    name = cname('plate', 'F')
    new_component(name)
    COMPS.append(('plate', 'F'))
    discs = []
    for leg in LEGS:
        discs += [(JP[leg]['O'], O_STUB_D / 2 + 2.5), (JP[leg]['Q'], POST_D / 2 + 3.0)]
    poly(name, disc_hull(discs), TP0, TP_T, "new", name)
    for leg in LEGS:
        o, q = JP[leg]['O'], JP[leg]['Q']
        cyl("o_stub_d", Z_L1T + GAP, TP0 - (Z_L1T + GAP) + 0.3, o, "join", name, f"tp_stub_O{leg}")
        cyl("post_d", Z_L2T + GAP, TP0 - (Z_L2T + GAP) + 0.3, q, "join", name, f"tp_stub_Q{leg}")
    poly("tp_window", [(2.0, YC - NOTCH_Y), (300, YC - NOTCH_Y), (300, YC + NOTCH_Y), (2.0, YC + NOTCH_Y)],
         TP0 - 0.5, TP_T + 1, "cut", name)
    for leg in LEGS:
        o, q = JP[leg]['O'], JP[leg]['Q']
        cyl("shaft_bore", Z_L1T, TP1 - Z_L1T + 0.5, o, "cut", name, f"tp_bore_O{leg}")
        cyl("pin_d", Z_L2T, TP1 - Z_L2T + 0.5, q, "cut", name, f"tp_bore_Q{leg}")
    deboss(name, "V9", (D / 2, 6.0), 4.0, TP1, "label_plate")
    ATTACH.append((occ('frame', 'F'), occ('plate', 'F')))


def key_bore(name, body, p, z0, h):
    """Double-D hole for a D4 crank shaft: D4.3 clipped to 3.5 across the flats (0.15 per side)."""
    poly(name, circle_pts(p, SHAFT_D / 2 + CLEAR, 48, SHAFT_AF / 2 + CLEAR), z0, h, "cut", body)


def hub():
    """Horn hub: recess over the horn disc, 4 M3 to the horn, bearing in the frame, 2 drive pegs, A1 shaft + snap."""
    name = cname('hub', 'A1')
    new_component(name)
    COMPS.append(('hub', 'A1'))
    o = JP['A1']['O']
    cyl("hub_d", HUB_Z0, HUB_TOP - HUB_Z0, o, "new", name, "hub_tube")
    for k, p in enumerate(PEGS):
        cyl(f"{PEG_D} mm", HUB_TOP - 0.3, PEG_H + 0.3, p, "join", name, f"hub_peg_{k}")
    # A1 shaft: the D4 double-D snap shaft grows out of the hub top, barb above the top plate
    snap_pin(name, o, HUB_TOP, TP1, r=SHAFT_D / 2, shank_d="shaft_d", barb=(f"{SH_BARB_D} mm", f"{SH_BARB_TIP} mm"),
             slot_w=f"{SH_SLOT} mm", slot_down=SH_SLOT_DOWN, flat=SHAFT_D / 2 - SHAFT_AF / 2, op_head="join")
    cyl(f"{HORN_REC_D} mm", HUB_Z0 - 0.5, HORN_REC_H + 0.5, o, "cut", name, "hub_horn_recess")
    cyl(f"{HUB_CENTRE_D} mm", HUB_Z0 - 0.5, HORN_REC_H + HUB_CENTRE_H + 0.5, o, "cut", name, "hub_centre_screw")
    for k, p in enumerate(HUB_SCREWS):
        cyl("screw_d", HUB_Z0 - 0.5, HUB_TOP - HUB_Z0 + 1, p, "cut", name, f"hub_screw_{k}")
        cyl(f"{SCREW_CB_D} mm", CB_FLOOR, HUB_TOP - CB_FLOOR + 0.5, p, "cut", name, f"hub_screw_cb_{k}")


def crank(leg):
    name = cname(('crank', leg), leg)
    new_component(name)
    COMPS.append((('crank', leg), leg))
    o, j1 = JP[leg]['O'], JP[leg]['J1']
    poly(f"gear_{leg}", gear_points(o, ZC, PH[leg]), Z_GEAR, GEAR_T, "new", name)
    poly(f"flange_{leg}", lens_pts(j1, FLANGE_R, o, ROOT_R - 0.1), Z_GTOP - 0.3, Z_L1 - Z_GTOP + 0.3, "join", name)
    cyl(2 * BOSS_R, Z_L1 - 0.3, Z_L1T - Z_L1 + 0.3, j1, "join", name, f"boss_{leg}")
    key_bore(f"key_{leg}", name, o, Z_GEAR - 0.5, Z_L1T - Z_GEAR + 1)
    if leg == 'A1':
        for k, p in enumerate(PEGS):
            cyl(f"{PEG_HOLE_D} mm", Z_GEAR - 0.5, PEG_HOLE_H + 0.5, p, "cut", name, f"peg_hole_{k}")
    ang = math.atan2(j1[1] - o[1], j1[0] - o[0]) + math.pi
    deboss(name, leg, (o[0] + 8.0 * math.cos(ang), o[1] + 8.0 * math.sin(ang)), 3.5, Z_GTOP, f"label_{leg}",
           angle=math.degrees(ang) + 90)


def idler(f):
    name = cname('idler', f'X{f}')
    new_component(name)
    COMPS.append(('idler', f'X{f}'))
    x = XC[f]
    poly(f"gear_X{f}", gear_points(x, ZX, PH[f'X{f}']), Z_GEAR, IDLE_T, "new", name)
    cyl("xpost_bore", Z_GEAR - 0.5, IDLE_T + 1, x, "cut", name, f"idler_bore_X{f}")
    cyl("xcap_bore", XPOST_TOP - XLIFT, Z_GEAR + IDLE_T - (XPOST_TOP - XLIFT) + 0.5, x, "cut", name, f"idler_cbore_X{f}")


def coupler(leg):
    name = cname('coupler', leg)
    new_component(name)
    COMPS.append(('coupler', leg))
    j = JP[leg]
    cyl(2 * RING_R, Z_L1, LINK_T, j['J1'], "new", name, f"ring_{leg}")
    for a, b in (('J1', 'B'), ('B', 'P'), ('J1', 'P')):
        slot(f"arm_{a}{b}_{leg}", j[a], j[b], BAR_W, Z_L1, LINK_T, "join", name)
    cyl("ring_bore", Z_L1 - 0.5, LINK_T + 1, j['J1'], "cut", name, f"bore_{leg}")
    for n in ('B', 'P'):
        cyl("press_d", Z_L1 - 0.5, LINK_T + 1, j[n], "cut", name, f"press_{n}_{leg}")
        for z0, h, d0, d1, end in ((Z_L1 - 0.01, PRESS_CH + 0.01, f"press_d + {fx(2 * PRESS_CH + 0.02)} mm", "press_d", "bot"),
                                   (Z_L1 + LINK_T - PRESS_CH, PRESS_CH + 0.01, "press_d", f"press_d + {fx(2 * PRESS_CH + 0.02)} mm", "top")):
            c("solid.cone", diameter=d0, top_diameter=d1, height=f"{fx(h)} mm", base=[fx(j[n][0]), fx(j[n][1]), fx(z0)],
              operation="cut", targets=[name], name=f"press_{n}_{leg}_leadin_{end}")


def rocker(leg):
    name = cname('rocker', leg)
    new_component(name)
    COMPS.append(('rocker', leg))
    j = JP[leg]
    slot(f"bar_{leg}", j['Q'], j['B'], BAR_W, Z_L2, LINK_T, "new", name)
    cyl(EYE_Q, Z_L2, LINK_T, j['Q'], "join", name, f"eye_{leg}")
    cyl("journal_bore", Z_L2 - 0.5, LINK_T + 1, j['Q'], "cut", name, f"bore_Q_{leg}")
    cyl("pin_d", Z_L2 - 0.5, LINK_T + 1, j['B'], "cut", name, f"bore_B_{leg}")


def jaw(f):
    name = cname('jaw', f'F{f}')
    new_component(name)
    COMPS.append(('jaw', f'F{f}'))
    pa, pb = JP[f'A{f}']['P'], JP[f'B{f}']['P']
    assert abs(pa[1] - pb[1]) < 1e-9
    tip = (pb[0] + L_FREE, pb[1])
    slot(f"jaw_{f}", pa, tip, JAW_W, Z_L2, JAW_H, "new", name)
    cyl("pin_d", Z_L2 - 0.5, JAW_H + 1, pa, "cut", name, f"bore_A_{f}")
    cyl("head_d", Z_JAWT - 2.0, 2.5, pa, "cut", name, f"cbore_A_{f}")
    s0, s1 = (pb[0] - JAW_SLOT / 2, pb[1]), (pb[0] + JAW_SLOT / 2, pb[1])
    slot(f"slot_B_{f}", s0, s1, 3.4, Z_L2 - 0.5, JAW_H + 1, "cut", name)
    slot(f"cslot_B_{f}", s0, s1, 6.5, Z_JAWT - 2.0, 2.5, "cut", name)


def shaft(leg):
    name = cname('shaft', leg)
    new_component(name)
    COMPS.append(('shaft', leg))
    o = JP[leg]['O']
    snap_pin(name, o, SH_SEAT, TP1, head_h=SH_HEAD_H, r=SHAFT_D / 2, head_d=f"{SH_HEAD_D} mm",
             shank_d="shaft_d", barb=(f"{SH_BARB_D} mm", f"{SH_BARB_TIP} mm"), slot_w=f"{SH_SLOT} mm",
             slot_down=SH_SLOT_DOWN, flat=SHAFT_D / 2 - SHAFT_AF / 2)
    ATTACH.append((occ(('crank', leg), leg), occ('shaft', leg)))


def pins():
    for leg in LEGS:
        j = JP[leg]
        n = cname('pin_q', leg)
        new_component(n)
        COMPS.append(('pin_q', leg))
        snap_pin(n, j['Q'], 3.0, TP1)
        ATTACH.append((occ('frame', 'F'), occ('pin_q', leg)))
        n = cname('pin_b', leg)
        new_component(n)
        COMPS.append(('pin_b', leg))
        press_pin(n, j['B'], Z_L1, Z_L2T + 0.2)
        ATTACH.append((occ('coupler', leg), occ('pin_b', leg)))
        n = cname('pin_p', leg)
        new_component(n)
        COMPS.append(('pin_p', leg))
        press_pin(n, j['P'], Z_L1, Z_JAWT - 2.0 + 0.2)
        ATTACH.append((occ('coupler', leg), occ('pin_p', leg)))
    for f in (1, 2):
        n = cname('pin_x', f'X{f}')
        new_component(n)
        COMPS.append(('pin_x', f'X{f}'))
        snap_pin(n, XC[f], XPOST_TOP, 2.0, down=True, head_h=PHEAD_H, head_d="xcap_d")
        ATTACH.append((occ('frame', 'F'), occ('pin_x', f'X{f}')))


FOLLOWER = ("lib/so101/LIB-0005_so101-wrist-roll-follower.step", "LIB-0005_so101-wrist-roll-follower")
SERVO = ("lib/sts3215/LIB-0009_servo-sts3215.step", "LIB-0009_servo-sts3215")


def so101():
    """The SO-101 follower gripper and its STS3215, placed in the leg frame (purchased, not printed)."""
    c("component.activate", component=0)
    for (path, nm), m in ((FOLLOWER, LEG_FROM_FOLLOWER), (SERVO, matmul34(LEG_FROM_FOLLOWER, SERVO_IN_FOLLOWER))):
        c("file.insert_step", path=path, name=nm)
        c("occurrence.move", occurrence=f"{nm}:1", move_grounded=True, matrix=m)


def rev(name, a, b, pt, z):
    c("joint.as_built", type="revolute", a=a, b=b, at={"point": [fx(pt[0]), fx(pt[1]), fx(z)], "z": [0, 0, 1]}, name=name)


def joints():
    c("component.activate", component=0)
    fr = occ('frame', 'F')
    rev("O_A1", fr, occ('hub', 'A1'), JP['A1']['O'], Z_GEAR)
    ATTACH.append((occ('hub', 'A1'), occ(('crank', 'A1'), 'A1')))
    for leg in LEGS:
        j = JP[leg]
        cr, co, ro = occ(('crank', leg), leg), occ('coupler', leg), occ('rocker', leg)
        if leg != 'A1':
            rev(f"O_{leg}", fr, cr, j['O'], Z_GEAR)
        rev(f"J1_{leg}", cr, co, j['J1'], Z_L1)
        rev(f"B_{leg}", co, ro, j['B'], Z_L2)
        rev(f"Q_{leg}", fr, ro, j['Q'], Z_L2)
    for f in (1, 2):
        rev(f"X_{f}", fr, occ('idler', f'X{f}'), XC[f], Z_GEAR)
        ja = occ('jaw', f'F{f}')
        rev(f"PA_{f}", occ('coupler', f'A{f}'), ja, JP[f'A{f}']['P'], Z_L2)
        p = JP[f'B{f}']['P']
        c("joint.as_built", type="pin_slot", a=ja, b=occ('coupler', f'B{f}'),
          at={"point": [fx(p[0]), fx(p[1]), Z_L2], "z": [0, 0, 1], "x": [1, 0, 0]}, name=f"PB_{f}")
    for a, b, ra, rb in (("O_A1", "X_1", RC, RX), ("X_1", "O_B1", RX, RC), ("X_1", "X_2", RX, RX),
                         ("X_2", "O_A2", RX, RC), ("X_2", "O_B2", RX, RC)):
        c("joint.gear", a=a, b=b, ra=ra, rb=rb)
    for a, b in ATTACH:
        c("joint.as_built", type="rigid", a=a, b=b, name=f"fix_{b.split(':')[0]}")
    for nm in (FOLLOWER[1], SERVO[1]):
        c("joint.as_built", type="rigid", a=fr, b=f"{nm}:1", name=f"fix_{nm}")


def build():
    cmds.clear()
    ATTACH.clear()
    COMPS.clear()
    c("document.metadata.set", values={"part_number": ASSY, "description": parts.register()[ASSY]['Description'],
                                       "revision": REV(ASSY), "project": "strandbeest_gripper"})
    for name, expr, why in [
        ("pin_clear", f"{CLEAR} mm", "printed pin in printed hole, play per side (user rule 0.10-0.15)"),
        ("pin_d", "3.4 mm", "hole for the D3 printed pins"),
        ("ppin_d", "pin_d - 2 * pin_clear", "printed pin shank"),
        ("press_d", "ppin_d + 0.1 mm", "coupler bore for the B / P press pins (v8 X3: drawn 0.05 per side loose, prints tight)"),
        ("ppin_head_d", "5.5 mm", "printed pin head"),
        ("head_d", "6.5 mm", "counterbore for a pin head or barb"),
        ("barb_d", "4.0 mm", "snap barb: 0.3 mm catch per side over the D3.4 hole"),
        ("barb_tip_d", "2.8 mm", "barb lead-in"),
        ("snap_slot", f"{SLOT_W} mm", "slot that lets the two prongs close"),
        ("shaft_d", f"{SHAFT_D} mm", "D4 crank shaft, turns in the base and the top plate"),
        ("shaft_bore", "shaft_d + 2 * pin_clear", "round bearing hole for the crank shaft"),
        ("journal_d", f"{JOURNAL_D} mm", "Q column journal the rocker turns on"),
        ("journal_bore", "journal_d + 2 * pin_clear", "rocker eye bore"),
        ("post_d", f"{POST_D} mm", "Q column post (frame) and stub (top plate)"),
        ("o_stub_d", f"{O_STUB_D} mm", "top-plate stub over the eccentric boss: second bearing of the crank shaft"),
        ("ring_bore", f"{fx(2 * RING_BORE_R)} mm", "coupler ring on the eccentric boss, 0.15 mm per side"),
        ("xpost_d", f"{XPOST_D} mm", "solid frame post the idler turns on (v8b)"),
        ("xpost_bore", "xpost_d + 2 * pin_clear", "idler bore on the post, 0.15 mm per side"),
        ("xcap_d", f"{XCAP_D} mm", "cap-pin head, rests on the post top and covers the idler bore"),
        ("xcap_bore", "xcap_d + 0.6 mm", "counterbore in the idler top for the cap head"),
        ("hub_d", f"{HUB_D} mm", "horn hub: D20 horn + 4 M3 counterbores on a D14 circle need >= 22.4"),
        ("hub_bore", "hub_d + 2 * pin_clear", "frame bearing for the horn hub, 0.15 mm per side"),
        ("screw_d", f"{SCREW_D} mm", "M3 clearance"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why)
    frame()
    bracket()
    plate()
    hub()
    for leg in LEGS:
        crank(leg)
    for f in (1, 2):
        idler(f)
    for leg in LEGS:
        coupler(leg)
        rocker(leg)
    for f in (1, 2):
        jaw(f)
    for leg in LEGS:
        if leg != 'A1':
            shaft(leg)
    pins()
    so101()
    joints()
    for key, i in COMPS:
        p = PN[key]
        c("component.metadata.set", component=cname(key, i), part_number=p,
          description=parts.register()[p]['Description'], revision=REV(p), bom_type="normal")
    done = set()
    for key, i in COMPS:
        p = PN[key]
        if p in done:
            continue
        done.add(p)
        for ext, cmd in (('step', 'file.export_step'), ('stl', 'file.export_stl'), ('3mf', 'file.export_3mf')):
            pr = dict(path=f"{VDIR}/exports/{parts.export(p, REV(p), ext)}", bodies=[cname(key, i)])
            if ext != 'step':
                pr["quality"] = "fine"
            c(cmd, **pr)
    return cmds


def write():
    for sub in ('cad', 'exports', 'docs'):
        os.makedirs(os.path.join(VDIR, sub), exist_ok=True)
    out = f"{VDIR}/cad/{parts.fname(ASSY)}.json"
    with open(out, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cmds) + '\n]\n')
    return out


def summary():
    lo_x = min(min(p[0] for p in disc_hull([(JP['A1']['O'], HUB_BORE / 2 + 2.5)])), -RC - MOD)
    return dict(D=round(D, 3), YC=round(YC, 3), XC1=tuple(round(v, 3) for v in XC[1]), ring_R=round(RING_R, 2),
                boss_R=round(BOSS_R, 2), notch_y=round(NOTCH_Y, 2), lowest_follower_z=round(ZH + lo_x, 2),
                clamp_line_follower_y=round(YH - YC, 2), jaw_tip_follower_z=round(ZH + JP['B1']['P'][0] + L_FREE + JAW_W / 2, 1))


if __name__ == '__main__':
    fb.check()
    build()
    out = write()
    print(f"v9: {out} {len(cmds)} steps", summary())
    print("phases", {k: round(v, 3) for k, v in PH.items()})
