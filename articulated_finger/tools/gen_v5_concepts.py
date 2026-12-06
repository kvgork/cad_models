"""Massing models with joints for the three v5 (3 motions) concepts: no part numbers, no exports.

    python3 articulated_finger/tools/gen_v5_concepts.py [A|B|C ...]   -> concepts/v5_3dof/cad/C5<x>_<name>.json
    python3 articulated_finger/tools/verify_v5_concepts.py [A|B|C ...] (builds the .sc and checks it)

Analytic models: fingerv5.py (asserted here). Frame as v1 .. v4: finger up +Z, palm -X, flexion about Y, sway about X.
The finger above the knuckle is v3's (gen_v3's own functions, not copied): middle, distal, DIP link P1 -> D1,
twin-tongue knuckles on stub pins. gen_v3's slots are drawn for a longer stroke here (PIP 0 .. 90, v3: 0 .. 80),
by setting its two range constants before its part functions run.

  A  C5A_coaxial-rocker    yoke on a sway axis at z 46.5 (palm stub + rear journal, sway servo coaxial behind);
                           MCP servo and curl servo both on the yoke's -Y side; v3's horn -> rod -> lever for the
                           MCP; the curl servo's pinion turns a gear coaxial with the MCP that carries B0.
  B  C5B_servo-in-proximal the same frame, yoke and MCP drive; the curl servo sits in a widened proximal and turns
                           the PIP through a parallelogram link outside the +Y face.
  C  C5C_differential      fork on a sway shaft through the MCP centre, three servos fixed in a tower behind.

All of A / B keep v3's heights (MCP at z 60.5); the frame's dovetail sits LIFT lower so the yoke can tilt +-20.
Gears are drawn as plain cylinders 0.05 under the pitch radius (teeth not modelled).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finger_common as f  # noqa: E402
import fingerlinks as fl  # noqa: E402
import fingerlinks3 as fl3  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v3 as g  # noqa: E402
from finger_common import c, box, cyl_y, prism_xz, fx  # noqa: E402

# v3's slots / sweeps drawn for PIP 0 .. 90 (v3 itself: horn -2 .. 100, PIP 80)
g.SLOT_HORN = (-2.0, 110.0)
g.HORN_STOP = (-2.29, 112.0)

VDIR = 'articulated_finger/concepts/v5_3dof'
NAMES = {'A': 'C5A_coaxial-rocker', 'B': 'C5B_servo-in-proximal', 'C': 'C5C_differential',
         'C2': 'C5C2_differential-single-file', 'C3': 'C5C3_differential-brick'}
# the first, wide concepts are kept for the record: B was rejected by the user, A and C do not fit a hand's lane
SUB = {'A': '_superseded/', 'B': '_rejected/', 'C': '_superseded/', 'C2': '', 'C3': ''}
LIVE = ('C3',)                  # C2 (22 mm lane, palm 118.5) stays as built; C3 is the lower palm


def cdir(key, kind):
    """Repo-relative folder of a concept's files: kind = 'cad' | 'docs'."""
    return f"{VDIR}/{SUB[key]}{kind}"
STEP = 'base/feetech_scs0009/LIB-0010_servo-scs0009.step'
W2, R, T = f.W / 2, f.R, f.T
CK, TG, LA, LB = g.CK, g.TG, g.LA, g.LB
TX = f.TOWER_X
ZM = f.Z_MCP
PRESS, TURN = g.PRESS, g.TURN
SWAY = m5.SWAY_T
SEAT = 0.05                    # servo seats (tab faces) are drawn this far off the tabs, so the check reads the seat
LIM_M = 0.5                    # joint limits sit this far past the design range (deg)
MCP_RANGE = (-2.0, 90.0)       # MCP design range (v3: -2 at the extension stop)
PIP_RANGE = (0.0, 90.0)

# ---------------------------------------------------------------- frame + yoke (A, B)
Z_W = m5.A.Z_W                 # sway axis (46.5)
LIFT = 11.0                    # the dovetail bottom sits this far under v3's z 0
ZF = -LIFT
ZFT = ZF + 12.0                # floor top (1.0)
AXLE_D, AXLE_TURN, AXLE_PRESS = 4.0, 4.3, 4.1
JOURNAL_D, JOURNAL_TURN = 8.0, 8.3
PALM_POST = (-16.0, -TX - 0.4)
POST_HW = 3.5
POST_TOP = Z_W + 4.0
LEG = (19.4, 23.9)             # yoke rear leg (x)
TOWER = (24.2, 29.9)           # frame rear tower (x)
TOWER_HW = 6.0
JOURNAL_END = 29.6
SW_SPLINE = JOURNAL_END - 2.5  # sway servo spline top (x): 2.5 into the journal
SW_COLLAR = SW_SPLINE + 2.9    # 0.4 behind the journal end
SW_TAB = SW_SPLINE + 11.65     # tab plane (the cradle face)
SW_BOT = SW_SPLINE + 28.45
FRAME_X = (PALM_POST[0], SW_BOT + 0.5 + 2.0)
Y_LO = g.CASE_BOT - f.SERVO_CLR - 2.0      # -31.56: back wall of the MCP servo cradle
Z_YOKE0 = 10.05                # yoke bottom (v3's base cut above its dovetail head, as v4a)
Z_CRADLE = f.ZS + f.CASE['tab_z1'] + 2.0   # 47.05
ZP_PALM = ZM - R - f.RG - 0.4  # 51.7: palm side stays under the flexed proximal
# A: curl servo on the yoke, pinion + rocker gear in the -Y cheek layer
GEAR_C = m5.A.MODULE * sum(m5.A.GEAR_Z) / 2      # centre distance 17
GEAR_MU = -30.0                # direction MCP -> pinion (deg from +X toward +Z)
CS = (GEAR_C * math.cos(math.radians(GEAR_MU)), ZM + GEAR_C * math.sin(math.radians(GEAR_MU)))   # curl servo axis (x, z)
RP = m5.A.MODULE * m5.A.GEAR_Z[0] / 2 - 0.05     # drawn gear radius (pitch - 0.05)
GEAR_TIP = m5.A.MODULE * (m5.A.GEAR_Z[1] / 2 + 1)
CS_SPLINE = -CK[0]             # spline top y (-5.95): the pinion sits on the spline in the cheek layer
CS_COLLAR = CS_SPLINE - 2.9
CS_TABTOP = CS_SPLINE - 11.65 + 1.6        # tab face toward the spline: seats on the plate from -Y
CS_BOT = CS_SPLINE - 28.45
YC = (W2 + f.SG, W2 + f.SG + 3.0)          # A: yoke cheeks outside the rocker plates (9.3 .. 12.3)
# B: curl servo in the proximal
BQ = (m5.B.Q[0], ZM + m5.B.Q[1])           # servo axis, world (straight pose)
B_SPL = 11.9                   # spline top y: collar top at the +Y face (9.0)
B_HORN = (W2 + 0.1, 11.7)      # horn layer (0.1 off the collar)
B_LINK = (12.0, 14.4)
B_EAR = (W2 + f.SG, 11.7)
B_HOUSE_Y = B_SPL - 28.45 - f.SERVO_CLR - 1.5      # -18.55: housing outer face


def cyl_x(d, y, z, x0, x1, op, body, name):
    c("solid.cylinder", **f._op(dict(diameter=f"{fx(d)} mm", height=f"{fx(x1 - x0)} mm", base=[fx(x0), fx(y), fx(z)],
                                     axis=[1, 0, 0], operation=op, name=name), op, body))


class Concept:
    """Component bookkeeping without part numbers: components are <key>_<inst>, bodies carry the same name."""

    def __init__(self, key):
        self.key, self.comps, self.servos, self.colors = key, [], [], {}

    def cname(self, k, i):
        return f"{k}_{i}"

    def occ(self, k, i):
        return f"{k}_{i}:1"

    def new(self, k, i, grounded=False):
        c("component.activate", component=0)
        c("component.create", name=self.cname(k, i), activate=True, grounded=grounded)
        self.comps.append((k, i))
        return self.cname(k, i)

    def header(self):
        f.cmds.clear()
        c("document.metadata.set", values={"part_number": f"CONCEPT-{NAMES[self.key].split('_')[0]}",
                                           "description": "MASSING, FINGER 3 MOTIONS", "revision": "-",
                                           "project": "articulated_finger"})

    def servo(self, name, matrix, on=None):
        """Place the SCS0009 STEP; `on` = the occurrence it rides on (None: fixed in the frame)."""
        c("component.activate", component=0)
        c("file.insert_step", path=STEP, name=name)
        c("occurrence.move", occurrence=f"{name}:1", move_grounded=True, matrix=[[fx(v) for v in r] for r in matrix])
        self.servos.append((name, on))

    def finish(self):
        c("component.activate", component=0)
        for k, i in self.comps:
            c("component.metadata.set", component=self.cname(k, i), part_number="-", description="CONCEPT PART",
              bom_type="normal")

    def write(self):
        os.makedirs(os.path.join(f.ROOT, cdir(self.key, 'cad')), exist_ok=True)
        out = f"{cdir(self.key, 'cad')}/{NAMES[self.key]}.json"
        assert not any('export' in x['command'] for x in f.cmds)        # concept scripts never export
        with open(os.path.join(f.ROOT, out), 'w') as fh:
            fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in f.cmds) + '\n]\n')
        return out


def rev_x(name, a, b, y, z, limits=None):
    """Revolute about -X through (0, y, z): +angle turns +Z toward +Y (sway)."""
    kw = {"limits": [[round(limits[0], 2), round(limits[1], 2)]]} if limits else {}
    c("joint.as_built", type="revolute", a=a, b=b, at={"point": [0, fx(y), fx(z)], "z": [-1, 0, 0], "x": [0, 0, 1]},
      name=name, **kw)


def ball(name, a, b, p):
    c("joint.as_built", type="ball", a=a, b=b, at={"point": [fx(p[0]), fx(p[1]), fx(p[2])]}, name=name)


def cyl_j(name, a, b, p):
    """Cylindrical about Y through p: turns and slides along the pin (a rod floating on a straight pin)."""
    c("joint.as_built", type="cylindrical", a=a, b=b, at={"point": [fx(p[0]), fx(p[1]), fx(p[2])], "z": [0, -1, 0], "x": [0, 0, 1]},
      name=name)


def flat_bar(A, key, inst, a, b, yr, w):
    n = A.new(key, inst)
    prism_xz(g.stadium(a, b, w), *yr, "new", n, f"{n}_bar")
    for k, p in (("a", a), ("b", b)):
        cyl_y(2 * g.BOSS, p[0], p[1], *yr, "join", n, f"{n}_boss_{k}")
    for k, p in (("a", a), ("b", b)):
        cyl_y(TURN, p[0], p[1], yr[0] - 0.5, yr[1] + 0.5, "cut", n, f"{n}_hole_{k}")
    return n


def dovetail(body, xc, z0, dt_y=0.0):
    for k, v in f.DT.items():
        c("parameters.add", name=k, expression=f"{v} mm", comment="copied from GRIP-0002 (tester dovetail)")
    c("parameters.add", name="dt_x", expression=f"{fx(xc)} mm", comment="dovetail centre in X: under the middle of the footprint")
    c("parameters.add", name="dt_y", expression=f"{fx(dt_y)} mm", comment="dovetail centre in Y")
    c("parameters.add", name="dt_z", expression=f"{fx(z0)} mm",
      comment="dovetail bottom: the finger keeps v3's heights, the tester top is this much lower")
    c("sketch.create", plane="YZ", offset="dt_x - dt_len/2", name="DovetailSketch")
    c("sketch.line", points=[["dt_y - dt_bot/2", "dt_z"], ["dt_y + dt_bot/2", "dt_z"], ["dt_y + dt_top/2", "dt_z + dt_h"],
                             ["dt_y + dt_top/2", "dt_z + dt_h + head_h"], ["dt_y - dt_top/2", "dt_z + dt_h + head_h"],
                             ["dt_y - dt_top/2", "dt_z + dt_h"]], closed=True)
    c("sketch.finish")
    c("solid.extrude", distance="dt_len", operation="new", body_name=body, name="Dovetail")


def pin_x(A, key, inst, y, z, x0, x1, d=AXLE_D):
    n = A.new(key, inst)
    cyl_x(d, y, z, x0, x1, "new", n, f"{n}_shank")
    e = d / 2 - f.FLAT
    for s in (1, -1):
        box((x0 - 0.5, x1 + 0.5), (y + s * e, y + s * (d / 2 + 1)) if s > 0 else (y - d / 2 - 1, y - e),
            (z - d / 2 - 1, z + d / 2 + 1), "cut", n, f"{n}_flat_{'p' if s > 0 else 'n'}")
    return n


def frame_ab(A):
    """Fixed frame of A and B: dovetail, floor, palm post (stub axle), rear tower (journal bearing) and the sway
    servo's cradle behind it, coaxial with the sway axis."""
    n = A.new('frame', 'G', grounded=True)
    xc = sum(FRAME_X) / 2
    dovetail(n, xc, ZF)
    hw = f.DT['dt_top'] / 2
    box(FRAME_X, (-hw, hw), (ZF + f.RAIL_TOP, ZFT), "join", n, "Floor")
    box(PALM_POST, (-POST_HW, POST_HW), (ZFT - 0.3, POST_TOP), "join", n, "PalmPost")
    cyl_x(AXLE_PRESS, 0, Z_W, PALM_POST[0] - 0.5, PALM_POST[1] + 0.5, "cut", n, "PalmAxlePress")
    box(TOWER, (-TOWER_HW, TOWER_HW), (ZFT - 0.3, Z_W + 6.0), "join", n, "RearTower")
    cyl_x(JOURNAL_TURN, 0, Z_W, TOWER[0] - 0.5, TOWER[1] + 0.5, "cut", n, "JournalBore")
    zc = (Z_W - 17.35, Z_W + 5.95)              # servo case (long side down)
    box((SW_TAB + SEAT, FRAME_X[1]), (-8.0, 8.0), (ZFT - 0.3, Z_W + 10.55 + 2.0), "join", n, "SwayCradle")
    box((SW_TAB - 0.1, SW_BOT + f.SERVO_CLR), (-f.CASE['x'] - f.SERVO_CLR, f.CASE['x'] + f.SERVO_CLR),
        (zc[0] - f.SERVO_CLR, zc[1] + f.SERVO_CLR), "cut", n, "SwayServoPocket")
    A.servo('servo_sway', [[0, -1, 0, SW_SPLINE + 27.0], [-1, 0, 0, 0], [0, 0, -1, Z_W - 5.7]])
    pin_x(A, 'axle_palm', 'W', 0, Z_W, PALM_POST[0] + 0.1, -TX + 3.3)
    return n


def yoke_ab(A, cheeks, curl_servo):
    """The tilting yoke: MCP servo cradle (-Y, as v3's base), MCP cheeks at |y| = cheeks, palm wall with the palm
    bearing, rear leg + journal on a +Y arm. curl_servo (A): a plate behind the -Y cheek carries the curl servo."""
    n = A.new('yoke', 'Y')
    xb = 8.0 if curl_servo else TX              # A: the curl servo stands behind the MCP servo
    z_pl = f.ZS + f.CASE['tab_z0'] - f.SERVO_CLR
    box((-TX, TX), (Y_LO, cheeks[1]), (Z_YOKE0, z_pl), "new", n, "Plinth")
    box((-TX, xb), (Y_LO, g.TAB_PLANE - SEAT), (Z_YOKE0, Z_CRADLE), "join", n, "CradleMCP")
    box((-TX, -f.POST_X0), (-cheeks[1], cheeks[1]), (Z_YOKE0, ZP_PALM), "join", n, "PalmWall")
    for s, sg in (("n", -1), ("p", 1)):
        yr = tuple(sorted((sg * cheeks[0], sg * cheeks[1])))
        box((-TX, 0.3), yr, (f.Z_CHEEK0, ZP_PALM), "join", n, f"Cheek_{s}_palm")
        box((0.0, 7.9), yr, (f.Z_CHEEK0, ZM), "join", n, f"Cheek_{s}_back")
        cyl_y(T, 0, ZM, *yr, "join", n, f"Cheek_{s}_round")
    # -Y cheek stands on the cradle top; the +Y one on the arm below
    box((-TX, 7.9), (g.TAB_PLANE - 2.3, -cheeks[0]), (f.Z_CHEEK0, Z_CRADLE + 2.0), "join", n, "Cheek_n_foot")
    # rear: arm in the +Y cheek layer (the centre is the horn's and the lever's), leg, journal on the sway axis
    box((f.POST_X0, LEG[1]), (CK[0], cheeks[1]), (43.0, POST_TOP), "join", n, "RearArm")
    box(LEG, (-4.5, CK[1]), (42.5, POST_TOP), "join", n, "RearLeg")
    cyl_x(JOURNAL_D, 0, Z_W, LEG[1] - 0.3, JOURNAL_END, "join", n, "Journal")
    cyl_x(4.1, 0, Z_W, SW_SPLINE - 0.5, JOURNAL_END + 0.5, "cut", n, "SplineBore")
    cyl_x(AXLE_TURN, 0, Z_W, -TX - 0.5, -f.POST_X0 + 0.5, "cut", n, "PalmAxleTurn")
    box((-f.CASE['x'] - f.SERVO_CLR, f.CASE['x'] + f.SERVO_CLR), (g.CASE_BOT - f.SERVO_CLR, g.TAB_PLANE + 0.1),
        (f.ZS + f.CASE['z0'] - f.SERVO_CLR, f.ZS + f.CASE['z1'] + f.SERVO_CLR), "cut", n, "ServoPocketMCP")
    for k, dz in (("lo", -19.95), ("hi", 8.55)):
        cyl_y(1.6, 0, f.ZS + dz, g.TAB_PLANE - 7.0, g.TAB_PLANE + 0.1, "cut", n, f"ServoTabPilot_{k}")
    cyl_y(TURN, 0, ZM, -cheeks[1] - 0.5, cheeks[1] + 0.5, "cut", n, "MCPStubTurn")
    if curl_servo:
        zc = (CS[1] - 17.35, CS[1] + 5.95)
        zt = (CS[1] - 21.95, CS[1] + 10.55)
        xcs = (CS[0] - 6.05, CS[0] + 6.05)
        box((f.POST_X0, xcs[1] + 2.0), (CS_TABTOP + SEAT, CS_TABTOP + 3.4), (zt[0] - 2.0, zt[1] + 2.0), "join", n, "CurlServoPlate")
        box((xcs[0] - f.SERVO_CLR, xcs[1] + f.SERVO_CLR), (CS_TABTOP - 0.5, CS_TABTOP + 3.9),
            (zc[0] - f.SERVO_CLR, zc[1] + f.SERVO_CLR), "cut", n, "CurlServoWindow")
    A.servo('servo_mcp', g.SERVO_MATRIX, on=n)
    if curl_servo:
        A.servo('servo_curl', [[-1, 0, 0, CS[0]], [0, 1, 0, CS_SPLINE - 27.0], [0, 0, -1, CS[1] - 5.7]], on=n)
    return n


def horn_short(A):
    """v3's horn without the hand pad: hub on the spline, arm to H, in layer A."""
    n = A.new('horn', 'S')
    prism_xz(g.hull(g.circle(g.SV, g.HORN_W / 2) + g.circle(g.H0, g.BOSS)), *LA, "new", n, f"{n}_arm")
    cyl_y(g.HUB_D, g.SV[0], g.SV[1], g.COLLAR + 0.1, LA[0] + 0.01, "join", n, f"{n}_hub")
    cyl_y(4.1, g.SV[0], g.SV[1], g.COLLAR, LA[1] + 0.5, "cut", n, f"{n}_spline_bore")
    cyl_y(PRESS, g.H0[0], g.H0[1], LA[0] - 0.5, LA[1] + 0.5, "cut", n, f"{n}_H_press")
    return n


def finger_pins(A, stub_out, m1=True, b0=True):
    for j, inst in enumerate(('MCP', 'PIP', 'DIP')):
        z = f.ZJ[j]
        out = stub_out if j == 0 else W2 - g.PIN_END
        g.pin('pin_stub', f'{inst}p', 0.0, z, TG[0], out)
        g.pin('pin_stub', f'{inst}n', 0.0, z, -out, -TG[0])
    for inst, p, on in (('M1', g.M1, m1), ('D1', g.D1, True), ('L', g.LW, True)):
        if on:
            g.pin('pin_tongue', inst, p[0], p[1], -TG[1] + 0.05, TG[1] - 0.05)
    for inst, p, on in (('B0', g.B0, b0), ('P1', g.P1, True)):
        if on:
            g.pin('pin_cheek', inst, p[0], p[1], -W2 + g.PIN_END, W2 - g.PIN_END)
    g.pin('pin_horn', 'H', g.H0[0], g.H0[1], LA[0], LB[1] + f.HEAD_GAP, head=g.H_HEAD)


def limits_of(rng):
    return (rng[0] - LIM_M, rng[1] + LIM_M)


def horn_limits():
    return (round(m5.horn_of_mcp(MCP_RANGE[0]), 2), round(m5.horn_of_mcp(MCP_RANGE[1]), 2))


def rigid_all(pairs):
    for a, b in pairs:
        f.rigid(a, b)


def common_joints(A, yoke):
    """Sway, MCP drive (v3's horn / rod / lever), PIP / DIP and the DIP link."""
    o = A.occ
    fr = o('frame', 'G')
    rev_x("SWAY", fr, yoke, 0.0, Z_W, limits=(-SWAY, SWAY))
    f.rev_y("MCP", yoke, o('proximal', 'P'), f.ZJ[0], limits=limits_of(MCP_RANGE))
    f.rev_y("PIP", o('proximal', 'P'), o('middle', 'M'), f.ZJ[1], limits=limits_of(PIP_RANGE))
    f.rev_y("DIP", o('middle', 'M'), o('distal', 'D'), f.ZJ[2],
            limits=(m5.dip_of_pip(PIP_RANGE[0]) - LIM_M, m5.dip_of_pip(PIP_RANGE[1]) + LIM_M))
    f.rev_y("HORN", yoke, o('horn', 'S'), g.SV[1], x=g.SV[0], limits=horn_limits())
    f.rev_y("H", o('horn', 'S'), o('rod', 'R'), g.H0[1], x=g.H0[0])
    f.rev_y("L", o('rod', 'R'), o('proximal', 'P'), g.LW[1], x=g.LW[0])
    f.rev_y("P1", o('proximal', 'P'), o('link2', 'L2'), g.P1[1], x=g.P1[0])
    f.rev_y("D1", o('link2', 'L2'), o('distal', 'D'), g.D1[1], x=g.D1[0])
    rigid_all([(fr, o('axle_palm', 'W')),
               (o('proximal', 'P'), o('pin_stub', 'MCPp')), (o('proximal', 'P'), o('pin_stub', 'MCPn')),
               (o('middle', 'M'), o('pin_stub', 'PIPp')), (o('middle', 'M'), o('pin_stub', 'PIPn')),
               (o('distal', 'D'), o('pin_stub', 'DIPp')), (o('distal', 'D'), o('pin_stub', 'DIPn')),
               (o('distal', 'D'), o('pin_tongue', 'D1')), (o('proximal', 'P'), o('pin_tongue', 'L')),
               (o('proximal', 'P'), o('pin_cheek', 'P1')), (o('horn', 'S'), o('pin_horn', 'H'))])


def servo_joints(A):
    for name, on in A.servos:
        if on:
            c("joint.as_built", type="rigid", a=f"{on}:1", b=f"{name}:1", name=f"fix_{name}")


# ---------------------------------------------------------------- A
def build_a(A):
    frame_ab(A)
    y = yoke_ab(A, YC, True)
    p = g.proximal()
    # the rocker gear (tip r 9.5) is larger than v3's cheek round (r 8): relieve the proximal's -Y wall for it
    cyl_y(2 * (GEAR_TIP + f.RG), 0, ZM, -W2 - 0.5, -TG[1] - 0.15, "cut", p, f"{p}_gear_relief")
    g.middle()
    g.distal()
    horn_short(A)
    g.bar('link1', 'L1', g.B0, g.M1, LA)
    g.bar('link2', 'L2', g.P1, g.D1, LB)
    g.bar('rod', 'R', g.H0, g.LW, LB)
    finger_pins(A, YC[1] - g.PIN_END)
    # rocker: a gear in the -Y cheek layer and a disc in the +Y one, both turning on the MCP stub pins, joined by
    # the B0 pin (pressed in both)
    rg = A.new('rocker_gear', 'K')
    cyl_y(2 * RP, 0, ZM, -CK[1], -CK[0], "new", rg, f"{rg}_pitch_cylinder")
    rd = A.new('rocker_disc', 'K')
    cyl_y(T, 0, ZM, CK[0], CK[1], "new", rd, f"{rd}_disc")
    for b_ in (rg, rd):
        cyl_y(TURN, 0, ZM, -W2 - 0.5, W2 + 0.5, "cut", b_, f"{b_}_stub_turn")
        cyl_y(PRESS, g.B0[0], g.B0[1], -W2 - 0.5, W2 + 0.5, "cut", b_, f"{b_}_B0_press")
    pn = A.new('pinion', 'C')
    cyl_y(2 * RP, CS[0], CS[1], CS_COLLAR + 0.1, CS_SPLINE, "new", pn, f"{pn}_pitch_cylinder")
    cyl_y(4.1, CS[0], CS[1], CS_COLLAR - 0.5, CS_SPLINE + 0.5, "cut", pn, f"{pn}_spline_bore")
    o = A.occ
    yo = f"{y}:1"
    common_joints(A, yo)
    rk = (m5.A.inverse(0, MCP_RANGE[0], 0)[2], m5.A.inverse(0, MCP_RANGE[1], 0)[2], m5.A.inverse(0, 0, PIP_RANGE[1])[2])
    curl_lim = (min(rk) - LIM_M, max(rk) + LIM_M)
    f.rev_y("CURL", yo, o('pinion', 'C'), CS[1], x=CS[0], limits=curl_lim)
    c("joint.as_built", type="revolute", a=yo, b=o('rocker_gear', 'K'),
      at={"point": [0, 0, fx(ZM)], "z": [0, 1, 0], "x": [0, 0, 1]}, name="ROCK", limits=[[round(curl_lim[0], 2), round(curl_lim[1], 2)]])
    f.rev_y("B0", o('rocker_gear', 'K'), o('link1', 'L1'), g.B0[1], x=g.B0[0])
    f.rev_y("M1", o('link1', 'L1'), o('middle', 'M'), g.M1[1], x=g.M1[0])
    rigid_all([(o('rocker_gear', 'K'), o('pin_cheek', 'B0')), (o('rocker_gear', 'K'), o('rocker_disc', 'K')),
               (o('middle', 'M'), o('pin_tongue', 'M1'))])
    c("joint.gear", a="CURL", b="ROCK", ra=m5.A.GEAR_Z[0], rb=m5.A.GEAR_Z[1], internal=True)
    servo_joints(A)
    hl = horn_limits()
    return dict(inputs=("SWAY", "HORN", "CURL"), input_limits=((-SWAY, SWAY), hl, curl_lim),
                sweeps={0: [-SWAY, -SWAY / 2, SWAY / 2, SWAY], 1: [hl[1] * k / 6 for k in range(1, 7)],
                        2: [m5.A.inverse(0, 0, PIP_RANGE[1])[2] * k / 6 for k in range(1, 7)]})


# ---------------------------------------------------------------- B
def b_crank(pip):
    a = math.radians(m5.B.A0 + pip)
    return (m5.B.R * math.cos(a), m5.B.R * math.sin(a))


def build_b(A):
    frame_ab(A)
    y = yoke_ab(A, CK, False)
    p = g.proximal()
    # housing on the -Y side and the servo's pocket, open to the back (the servo drops in from +X; its tabs sit
    # in a slot at the centre plane, which locates it along Y both ways)
    cz = (BQ[1] - 17.35, BQ[1] + 5.95)
    tz = (BQ[1] - 21.95, BQ[1] + 10.55)
    cxr = (BQ[0] - 6.05 - f.SERVO_CLR, R + 1.0)
    box((-R, R), (B_HOUSE_Y, -W2 + 0.3), (max(cz[0] - 2.5, ZM + R + f.RG + 0.3), cz[1] + 2.5), "join", p, f"{p}_servo_housing")
    box(cxr, (B_SPL - 28.45 - f.SERVO_CLR, W2 + 0.5), (cz[0] - f.SERVO_CLR, cz[1] + f.SERVO_CLR), "cut", p, f"{p}_servo_pocket")
    yt = B_SPL - 27.0 + 15.35
    box(cxr, (yt - 0.25, yt + 1.6 + 0.25), (tz[0] - f.SERVO_CLR, tz[1] + f.SERVO_CLR), "cut", p, f"{p}_tab_slot")
    md = g.middle()
    # ear on the +Y face of the middle: arm beside the proximal's cheek down to M1', anchored on the middle's wall
    m1 = (b_crank(0)[0], f.ZJ[1] + b_crank(0)[1])
    anchor = [(2.5, f.ZJ[1] + 9.5), (R, f.ZJ[1] + 9.5), (R, f.ZJ[1] + 16.0), (2.5, f.ZJ[1] + 16.0)]
    prism_xz(anchor, W2 - 0.3, B_EAR[1], "join", md, f"{md}_ear_anchor")
    prism_xz(g.hull(g.circle(m1, g.BOSS) + anchor), *B_EAR, "join", md, f"{md}_ear_arm")
    cyl_y(PRESS, m1[0], m1[1], B_EAR[0] - 0.5, B_EAR[1] + 0.5, "cut", md, f"{md}_M1_press_ear")
    g.distal()
    horn_short(A)
    g.bar('link2', 'L2', g.P1, g.D1, LB)
    g.bar('rod', 'R', g.H0, g.LW, LB)
    finger_pins(A, W2 - g.PIN_END, m1=False, b0=False)
    b0 = (BQ[0] + b_crank(0)[0], BQ[1] + b_crank(0)[1])
    hc = A.new('horn_curl', 'S')
    prism_xz(g.hull(g.circle(BQ, 4.5) + g.circle(b0, g.BOSS)), *B_HORN, "new", hc, f"{hc}_arm")
    cyl_y(4.1, BQ[0], BQ[1], B_HORN[0] - 0.5, B_HORN[1] + 0.5, "cut", hc, f"{hc}_spline_bore")
    cyl_y(PRESS, b0[0], b0[1], B_HORN[0] - 0.5, B_HORN[1] + 0.5, "cut", hc, f"{hc}_B0_press")
    g.bar('link_curl', 'L1', b0, m1, B_LINK)
    g.pin('pin_link', 'B0', b0[0], b0[1], B_HORN[0], B_LINK[1] + f.HEAD_GAP, head=g.H_HEAD)
    g.pin('pin_link', 'M1', m1[0], m1[1], B_EAR[0], B_LINK[1] + f.HEAD_GAP, head=g.H_HEAD)
    A.servo('servo_curl', [[-1, 0, 0, BQ[0]], [0, 1, 0, B_SPL - 27.0], [0, 0, -1, BQ[1] - 5.7]], on=p)
    o = A.occ
    yo = f"{y}:1"
    common_joints(A, yo)
    f.rev_y("CURL", o('proximal', 'P'), o('horn_curl', 'S'), BQ[1], x=BQ[0], limits=limits_of(PIP_RANGE))
    f.rev_y("B0", o('horn_curl', 'S'), o('link_curl', 'L1'), b0[1], x=b0[0])
    f.rev_y("M1", o('link_curl', 'L1'), o('middle', 'M'), m1[1], x=m1[0])
    rigid_all([(o('horn_curl', 'S'), o('pin_link', 'B0')), (o('middle', 'M'), o('pin_link', 'M1'))])
    servo_joints(A)
    hl = horn_limits()
    return dict(inputs=("SWAY", "HORN", "CURL"), input_limits=((-SWAY, SWAY), hl, limits_of(PIP_RANGE)),
                sweeps={0: [-SWAY, -SWAY / 2, SWAY / 2, SWAY], 1: [hl[1] * k / 6 for k in range(1, 7)],
                        2: [PIP_RANGE[1] * k / 6 for k in range(1, 7)]})


# ---------------------------------------------------------------- C
MC = m5.C
C_ROD3 = (-1.2, 1.2)           # curl rod, on the sway plane
C_PLATE = (4.0, 5.6)           # crank plates (|y|)
C_ARM = (5.9, 8.3)             # proximal root arms (|y|): Q pin, lug pins
C_ROD = (MC.Y_L - 1.4, MC.Y_L + 1.4)       # knuckle rods (|y| 8.6 .. 11.4)
C_HORN = (6.6, 9.1)            # knuckle horns (|y|), on the splines
C_HGAP = 0.8                   # pin head to rod: the rod tilts on its ball end (and floats this far)
C_COLLAR = 2.5                 # E pin collars on the crank plates reach this |y|: they centre the curl rod
C_ROD3_W = 3.6                 # curl rod width (slim: it passes between the sway pivots' bars)
C_BAR_Z = 2.8                  # proximal root bars: half height round the sway pins
C_HEAD = 1.0                   # pin heads outside the rods
C_RING = (15.6, 18.6)          # ring side bars (|y|)
C_CHEEK = (18.9, 22.9)         # base cheeks / side walls (|y|)
C_DLINK = LA                     # dorsal link
C_HORN3 = (-5.7, -3.3)         # curl horn (y)
C_TILT = 23.0                  # hourglass flare (sway 20 + 3)
C_RING_X = (-16.1, 25.2)       # ring length (from the MCP)
C_FBAR = (-16.1, -13.0)        # ring front bar
C_BBAR = (22.0, 25.2)          # ring back bar
C_PF = (-12.6, -9.7)           # proximal root front bar
C_PR = (17.0, 20.5)            # proximal root rear bar
C_SPL = 6.5                    # knuckle servos: spline top |y|
C_SPL3 = -17.0                 # curl servo spline top y: the case sits outside the -Y knuckle rod's plane
C_HUB3 = (-19.8, -15.5)        # curl horn hub on the spline
C_POST3 = (-12.5, -6.5)        # frame post carrying the curl jackshaft next to its arm
C_SHAFT = 5.0                  # jackshaft from the hub to the arm (printed with the horn)
C_HGAP_L = 1.2                 # lug pin head to rod: the pin tilts 20 deg in the rod's ball end
C_HGAP3 = 2.1                  # curl rod on its horn pin: E leaves the sway axis as it curls (rod floats +-1.9)
C_DLINK_W = 4.0                # dorsal link width
C_FLOOR = 12.0


def w2(p):
    """Model point (x, z from the MCP) -> world (x, z)."""
    return (p[0], ZM + p[1])


def hourglass(n, p, yr, tag, tilt=None, ext=None):
    """Turning bore D3.4 at the mid plane, flared to C_TILT at both faces (a printed ball end on a straight pin).
    ext: the cones start this far outside the faces (for a bar that leans past the eye's face, as hourglass_x)."""
    half = (yr[1] - yr[0]) / 2
    if ext:
        dbase = TURN + 2 * (half + ext) * math.tan(math.radians(tilt or C_TILT))
        cyl_y(TURN, p[0], p[1], yr[0] - ext, yr[1] + ext, "cut", n, f"{n}_bore_{tag}")
        for sgn, yf in ((1, yr[0]), (-1, yr[1])):
            c("solid.cone", diameter=f"{fx(dbase)} mm", top_diameter=f"{fx(TURN)} mm", height=f"{fx(half + ext)} mm",
              base=[fx(p[0]), fx(yf - sgn * ext), fx(p[1])], axis=[0, sgn, 0], operation="cut", targets=[n],
              name=f"{n}_flare_{tag}{'n' if sgn > 0 else 'p'}")
        return
    dface = TURN + 2 * half * math.tan(math.radians(tilt or C_TILT))
    cyl_y(TURN, p[0], p[1], yr[0] - 0.5, yr[1] + 0.5, "cut", n, f"{n}_bore_{tag}")
    for sgn, yf in ((1, yr[0]), (-1, yr[1])):
        c("solid.cone", diameter=f"{fx(dface + 0.02)} mm", top_diameter=f"{fx(TURN)} mm", height=f"{fx(half + 0.01)} mm",
          base=[fx(p[0]), fx(yf - sgn * 0.01), fx(p[1])], axis=[0, sgn, 0], operation="cut", targets=[n],
          name=f"{n}_flare_{tag}{'n' if sgn > 0 else 'p'}")


def ball_rod(A, key, inst, a, b, yr, w=2 * g.BAR):
    n = A.new(key, inst)
    prism_xz(g.stadium(a, b, w), *yr, "new", n, f"{n}_bar")
    for k, p in (("a", a), ("b", b)):
        cyl_y(2 * g.BOSS, p[0], p[1], *yr, "join", n, f"{n}_boss_{k}")
    for k, p in (("a", a), ("b", b)):
        hourglass(n, p, yr, k)
    return n


def pin_y(A, key, inst, x, z, y0, y1, head=None, hd_d=None, hd_t=None):
    """Plain D3.1 pin along Y with two flats; head = 'lo' / 'hi': a D5.5 x C_HEAD head beyond that end."""
    n = A.new(key, inst)
    hd_d, hd_t = hd_d or g.H_HEAD[0], hd_t or C_HEAD
    cyl_y(f.PIN_D, x, z, y0, y1, "new", n, f"{n}_shank")
    lo, hi = y0, y1
    if head == 'hi':
        cyl_y(hd_d, x, z, y1 - 0.01, y1 + hd_t, "join", n, f"{n}_head")
        hi = y1 + hd_t
    elif head == 'lo':
        cyl_y(hd_d, x, z, y0 - hd_t, y0 + 0.01, "join", n, f"{n}_head")
        lo = y0 - hd_t
    e = f.PIN_R - f.FLAT
    hd = hd_d / 2 + 1
    box((x + e, x + hd), (lo - 0.5, hi + 0.5), (z - hd, z + hd), "cut", n, f"{n}_flat_p")
    box((x - hd, x - e), (lo - 0.5, hi + 0.5), (z - hd, z + hd), "cut", n, f"{n}_flat_n")
    return n


def c_limits():
    """Design ranges of the pose joints and the horns' ranges over them (from the model)."""
    kmax = MC.k_of_pip(PIP_RANGE[1])
    hs = [MC.horns(s_, m_, k_) for s_ in (-SWAY, 0, SWAY) for m_ in (MCP_RANGE[0], 0, 45, MCP_RANGE[1]) for k_ in (0, kmax / 2, kmax)]
    return kmax, [(min(h[i] for h in hs) - 1.5, max(h[i] for h in hs) + 1.5) for i in range(3)]


def build_c(A):
    S = [w2(MC.horn_axis(i)) for i in range(3)]
    K = [MC.horn_pin(i, 0.0) for i in range(3)]
    K = [(p[0], ZM + p[2]) for p in K]
    LUG = (MC.R_L, ZM)
    Qw, E0, B0 = w2(MC.Q), w2(MC.e_pt(0)), w2(MC.b_pt(0))
    M1 = (MC.m_pt(0)[0], ZM + MC.m_pt(0)[1])
    kmax, hlim = c_limits()
    # ---- fixed frame: dovetail, floor, side walls with the flexion bearings, three servo cradles
    n = A.new('frame', 'G', grounded=True)
    x_fr = (-6.0, S[0][0] + 21.95 + 2.0)
    yw = C_SPL + 28.45 + f.SERVO_CLR + 1.5              # outer face of the knuckle servo cradles
    dovetail(n, sum(x_fr) / 2, 0.0)
    box(x_fr, (-yw, yw), (f.RAIL_TOP, C_FLOOR), "join", n, "Floor")
    tabp = C_SPL + 11.65                                 # knuckle servo tab plane |y| (17.15)
    cz = (S[0][1] - 6.05, S[0][1] + 6.05)
    cxr = (S[0][0] - 5.95, S[0][0] + 17.35)
    for s, sg in (("n", -1), ("p", 1)):
        yr = tuple(sorted((sg * C_CHEEK[0], sg * C_CHEEK[1])))
        box((x_fr[0], S[0][0] - 12.0), yr, (C_FLOOR - 0.3, ZM), "join", n, f"SideWall_{s}")
        cyl_y(12.0, 0, ZM, *yr, "join", n, f"Cheek_{s}_round")
        yc = tuple(sorted((sg * (tabp + SEAT), sg * yw)))
        box((S[0][0] - 12.3, x_fr[1]), yc, (C_FLOOR - 0.3, cz[1] + 2.0), "join", n, f"Cradle_{s}")
        yp = tuple(sorted((sg * (tabp - 0.1), sg * (C_SPL + 28.45 + f.SERVO_CLR))))
        box((cxr[0] - f.SERVO_CLR, cxr[1] + f.SERVO_CLR), yp, (cz[0] - f.SERVO_CLR, cz[1] + f.SERVO_CLR), "cut", n, f"ServoPocket_{s}")
    cyl_y(TURN, 0, ZM, -C_CHEEK[1] - 0.5, C_CHEEK[1] + 0.5, "cut", n, "FlexStubTurn")
    tab3 = C_SPL3 - 11.65                                # curl servo tab plane (y -13.05), case toward -Y
    c3z = (S[2][1] - 17.35, S[2][1] + 5.95)
    box((S[2][0] - 8.1, S[2][0] + 8.1), (C_SPL3 - 28.45 - f.SERVO_CLR - 1.5, tab3 - SEAT), (C_FLOOR - 0.3, S[2][1] + 10.55 + 2.0),
        "join", n, "Cradle_curl")
    box((S[2][0] - 6.05 - f.SERVO_CLR, S[2][0] + 6.05 + f.SERVO_CLR), (C_SPL3 - 28.45 - f.SERVO_CLR, tab3 + 0.1),
        (c3z[0] - f.SERVO_CLR, c3z[1] + f.SERVO_CLR), "cut", n, "ServoPocket_curl")
    box((S[2][0] - 6.05 - f.SERVO_CLR, S[2][0] + 6.05 + f.SERVO_CLR), (tab3, C_SPL3 - 1.45 + f.SERVO_CLR),
        (c3z[0] - f.SERVO_CLR, c3z[1] + f.SERVO_CLR), "cut", n, "ServoPocket_curl_top")
    box((S[2][0] - 3.65, S[2][0] + 3.65), C_POST3, (C_FLOOR - 0.3, S[2][1]), "join", n, "CurlShaftPost")
    cyl_y(7.3, S[2][0], S[2][1], *C_POST3, "join", n, "CurlShaftPost_round")
    cyl_y(C_SHAFT + 0.3, S[2][0], S[2][1], C_POST3[0] - 0.5, C_POST3[1] + 0.5, "cut", n, "CurlShaftBore")
    A.servo('servo_k1', [[0, 0, 1, S[0][0] + 5.7], [0, 1, 0, -C_SPL - 27.0], [-1, 0, 0, S[0][1]]])
    A.servo('servo_k2', [[0, 0, 1, S[1][0] + 5.7], [0, -1, 0, C_SPL + 27.0], [1, 0, 0, S[1][1]]])
    A.servo('servo_curl', [[-1, 0, 0, S[2][0]], [0, 1, 0, C_SPL3 - 27.0], [0, 0, -1, S[2][1] - 5.7]])
    # ---- ring (gimbal): turns on the frame about Y, carries the proximal on two pins along its X axis
    r = A.new('ring', 'U')
    box(C_RING_X, (C_RING[0], C_RING[1]), (ZM - 4.0, ZM + 4.0), "new", r, f"{r}_side_p")
    box(C_FBAR, (-C_RING[1], C_RING[1]), (ZM - 3.5, ZM + 3.5), "join", r, f"{r}_front_bar")
    box(C_BBAR, (-C_RING[1], C_RING[1]), (ZM - 3.5, ZM + 3.5), "join", r, f"{r}_back_bar")
    box(C_RING_X, (-C_RING[1], -C_RING[0]), (ZM - 4.0, ZM + 4.0), "join", r, f"{r}_side_n")
    for sg in (-1, 1):
        yr = tuple(sorted((sg * (C_RING[0] - 0.5), sg * (C_RING[1] + 0.5))))
        cyl_y(PRESS, 0, ZM, *yr, "cut", r, f"{r}_stub_press_{'p' if sg > 0 else 'n'}")
    cyl_x(TURN, 0, ZM, C_FBAR[0] - 0.5, C_FBAR[1] + 0.5, "cut", r, f"{r}_pivot_turn_front")
    cyl_x(TURN, 0, ZM, C_BBAR[0] - 0.5, C_BBAR[1] + 0.5, "cut", r, f"{r}_pivot_turn_back")
    # ---- proximal: v3's PIP end; a root frame round the knuckle centre (arms, front and rear bars)
    p = A.new('proximal', 'P')
    apex = (1, 0)
    g.phalanx_block(p, 0)
    for s, sg in (("n", -1), ("p", 1)):
        yr = tuple(sorted((sg * C_ARM[0], sg * C_ARM[1])))
        box((C_PF[0], C_PR[1]), yr, (ZM - 3.5, ZM + 3.5), "join", p, f"{p}_root_arm_{s}")
    box(C_PF, (-C_ARM[1], C_ARM[1]), (ZM - C_BAR_Z, ZM + C_BAR_Z), "join", p, f"{p}_root_front_bar")
    box(C_PR, (-C_ARM[1], C_ARM[1]), (ZM - C_BAR_Z, ZM + C_BAR_Z), "join", p, f"{p}_root_rear_bar")
    # room for the crank and the rod end in the centre, open to the back; sides relieved for the knuckle rods
    box((C_PF[1], R + 1.0), (-C_ARM[0] + 0.15, C_ARM[0] - 0.15), (ZM - 4.0, ZM + 4.0), "cut", p, f"{p}_crank_room")
    box((-5.3, R + 1.0), (-C_ARM[0] + 0.15, C_ARM[0] - 0.15), (ZM + 3.7, ZM + 20.0), "cut", p, f"{p}_crank_room_up")
    # the plates' E end and the rod's boss come forward as the crank turns: a window in the palm face at the root
    box((-R - 0.5, -5.0), (-C_ARM[0] + 0.15, C_ARM[0] - 0.15), (ZM + 3.7, ZM + 10.0), "cut", p, f"{p}_crank_window")
    for s, sg in (("n", -1), ("p", 1)):
        yr = tuple(sorted((sg * C_ARM[1], sg * (W2 + 0.5))))
        box((-R - 1.0, R + 1.0), yr, (ZM - 0.5, ZM + 8.0), "cut", p, f"{p}_rod_relief_{s}")
    g.knuckle_parent3_cuts(p, f.ZJ[1], apex)
    # the middle's dorsal ears swing behind the PIP: open the back of the tongue and centre layers there
    prism_xz(f.sector(0, f.ZJ[1], 0, MC.R_M + 3.2 + 0.5, -80.0, 3.0), -CK[0], CK[0], "cut", p, f"{p}_ear_pocket")
    f.teardrop_y(TURN, g.P1[0], g.P1[1], CK[0] - 0.5, W2 + 0.5, p, f"{p}_P1_turn", apex=apex)
    f.teardrop_y(PRESS, g.P1[0], g.P1[1], -W2 - 0.5, -CK[0] + 0.5, p, f"{p}_P1_press", apex=apex)
    g.sweep_slots(p, 'proximal', 'l2', ('P1', 'D1'), LB)
    # dorsal link channel: the union of the link's outline at 2.5 deg crank steps (never one hull)
    steps = [kmax * i / 20 for i in range(-1, 22)]
    for i in range(0, len(steps) - 1, 2):
        pts = []
        for k_ in steps[i:i + 3]:
            for q_ in (w2(MC.b_pt(k_)), (MC.m_pt(MC.pip_of_k(max(k_, 0.0)))[0], ZM + MC.m_pt(MC.pip_of_k(max(k_, 0.0)))[1])):
                pts += g.circle(q_, g.BOSS + g.SWEEP_CLR, 16)
        prism_xz(g.hull(pts), -CK[0] + 3.0, CK[0] - 3.0, "cut", p, f"{p}_dlink_sweep_{i // 2}")
    cyl_y(PRESS, Qw[0], Qw[1], -C_ARM[1] - 0.5, C_ARM[1] + 0.5, "cut", p, f"{p}_Q_press")
    cyl_y(PRESS, LUG[0], LUG[1], -C_ARM[1] - 0.5, C_ARM[1] + 0.5, "cut", p, f"{p}_lug_press")
    cyl_x(PRESS, 0, ZM, C_PF[0] - 0.5, C_PF[1] + 0.5, "cut", p, f"{p}_pivot_press_front")
    cyl_x(PRESS, 0, ZM, C_PR[0] - 0.5, C_PR[1] + 0.5, "cut", p, f"{p}_pivot_press_rear")
    # ---- middle with dorsal ears (tongue layers), distal, DIP link
    md = g.middle()
    rim = [(7.5 * math.cos(math.radians(a_)), f.ZJ[1] + 7.5 * math.sin(math.radians(a_))) for a_ in range(-85, -4, 10)]
    for s, yr in (("p", TG), ("n", (-TG[1], -TG[0]))):
        prism_xz(g.hull(g.circle(M1, 3.2) + rim), *yr, "join", md, f"{md}_ear_{s}")
        cyl_y(PRESS, M1[0], M1[1], yr[0] - 0.2, yr[1] + 0.2, "cut", md, f"{md}_M1_press_{s}")
    g.distal()
    g.bar('link2', 'L2', g.P1, g.D1, LB)
    for j, inst in ((1, 'PIP'), (2, 'DIP')):
        g.pin('pin_stub', f'{inst}p', 0.0, f.ZJ[j], TG[0], W2 - g.PIN_END)
        g.pin('pin_stub', f'{inst}n', 0.0, f.ZJ[j], -W2 + g.PIN_END, -TG[0])
    g.pin('pin_tongue', 'D1', g.D1[0], g.D1[1], -TG[1] + 0.05, TG[1] - 0.05)
    g.pin('pin_tongue', 'M1', M1[0], M1[1], -TG[1] + 0.05, TG[1] - 0.05)
    g.pin('pin_cheek', 'P1', g.P1[0], g.P1[1], -W2 + g.PIN_END, W2 - g.PIN_END)
    # ---- curl: crank plates on Q, rod on E (at the knuckle centre), dorsal link B' -> M1'
    for s, yr in (("p", C_PLATE), ("n", (-C_PLATE[1], -C_PLATE[0]))):
        ck = A.new('crank', s)
        prism_xz(g.hull(g.circle(Qw, 2.5) + g.circle(E0, 3.0) + g.circle(B0, 3.2)), *yr, "new", ck, f"{ck}_plate")
        cyl_y(TURN, Qw[0], Qw[1], yr[0] - 0.5, yr[1] + 0.5, "cut", ck, f"{ck}_Q_turn")
        yc = (C_COLLAR, yr[0] + 0.3) if s == "p" else (yr[1] - 0.3, -C_COLLAR)
        cyl_y(2 * 2.2, E0[0], E0[1], *yc, "join", ck, f"{ck}_E_collar")
        for t_, q_ in (("E", E0), ("B", B0)):
            cyl_y(PRESS, q_[0], q_[1], -C_PLATE[1] - 0.5, C_PLATE[1] + 0.5, "cut", ck, f"{ck}_{t_}_press")
    # Q: two stub pins (no pin across the centre: the curl rod sweeps through there)
    pin_y(A, 'pin_crank', 'Qp', Qw[0], Qw[1], C_PLATE[0] + 0.05, C_ARM[1] - 0.1)
    pin_y(A, 'pin_crank', 'Qn', Qw[0], Qw[1], -C_ARM[1] + 0.1, -C_PLATE[0] - 0.05)
    pin_y(A, 'pin_crank', 'E', E0[0], E0[1], -C_PLATE[1] + 0.05, C_PLATE[1] - 0.05)
    pin_y(A, 'pin_crank', 'B', B0[0], B0[1], -C_PLATE[1] + 0.05, C_PLATE[1] - 0.05)
    flat_bar(A, 'link_dorsal', 'L1', B0, M1, C_DLINK, C_DLINK_W)
    ball_rod(A, 'rod_curl', 'R3', K[2], E0, C_ROD3, w=C_ROD3_W)
    h3 = A.new('horn_curl', 'S3')
    prism_xz(g.hull(g.circle(S[2], 4.2) + g.circle(K[2], 3.0)), *C_HORN3, "new", h3, f"{h3}_arm")
    cyl_y(C_SHAFT, S[2][0], S[2][1], C_HUB3[1] - 0.3, C_HORN3[0] + 0.3, "join", h3, f"{h3}_jackshaft")
    cyl_y(9.0, S[2][0], S[2][1], *C_HUB3, "join", h3, f"{h3}_hub")
    cyl_y(4.1, S[2][0], S[2][1], C_HUB3[0] - 0.5, C_SPL3 + 0.1, "cut", h3, f"{h3}_spline_bore")
    cyl_y(PRESS, K[2][0], K[2][1], C_HORN3[0] - 0.5, C_HORN3[1] + 0.5, "cut", h3, f"{h3}_K_press")
    pin_y(A, 'pin_rod', 'K3', K[2][0], K[2][1], C_HORN3[0], C_ROD3[1] + C_HGAP3, head='hi')
    # ---- knuckle: two horns, two rods with ball ends, lug pins in the root arms
    for i, (s, sg) in enumerate((("n", -1), ("p", 1))):
        yh = tuple(sorted((sg * C_HORN[0], sg * C_HORN[1])))
        yr = tuple(sorted((sg * C_ROD[0], sg * C_ROD[1])))
        hn = A.new('horn_knuckle', f'S{i + 1}')
        prism_xz(g.hull(g.circle(S[i], 4.5) + g.circle(K[i], 3.2)), *yh, "new", hn, f"{hn}_arm")
        cyl_y(4.1, S[i][0], S[i][1], yh[0] - 0.5, yh[1] + 0.5, "cut", hn, f"{hn}_spline_bore")
        cyl_y(PRESS, K[i][0], K[i][1], yh[0] - 0.5, yh[1] + 0.5, "cut", hn, f"{hn}_K_press")
        ball_rod(A, 'rod_knuckle', f'R{i + 1}', K[i], LUG, yr)
        ya, yb = sg * C_HORN[0], sg * (C_ROD[1] + C_HGAP)
        pin_y(A, 'pin_rod', f'K{i + 1}', K[i][0], K[i][1], min(ya, yb), max(ya, yb), head='hi' if sg > 0 else 'lo')
        ya, yb = sg * (C_ARM[0] + 0.1), sg * (C_ROD[1] + C_HGAP_L)
        pin_y(A, 'pin_rod', f'L{i + 1}', LUG[0], LUG[1], min(ya, yb), max(ya, yb), head='hi' if sg > 0 else 'lo')
        ya, yb = sg * (C_RING[0] + 0.1), sg * (C_CHEEK[1] - 0.1)
        pin_y(A, 'pin_flex', s, 0.0, ZM, min(ya, yb), max(ya, yb))
    pin_x(A, 'pin_sway', 'front', 0, ZM, C_FBAR[0] + 0.1, C_PF[1] - 0.1, d=f.PIN_D)
    pin_x(A, 'pin_sway', 'rear', 0, ZM, C_PR[0] + 0.1, C_BBAR[1] - 0.1, d=f.PIN_D)
    # ---- joints
    o = A.occ
    fr, rg, pr = o('frame', 'G'), o('ring', 'U'), o('proximal', 'P')
    f.rev_y("MCP", fr, rg, ZM, limits=limits_of(MCP_RANGE))
    rev_x("SWAY", rg, pr, 0.0, ZM, limits=(-SWAY, SWAY))
    f.rev_y("PIP", pr, o('middle', 'M'), f.ZJ[1], limits=limits_of(PIP_RANGE))
    f.rev_y("DIP", o('middle', 'M'), o('distal', 'D'), f.ZJ[2],
            limits=(m5.dip_of_pip(PIP_RANGE[0]) - LIM_M, m5.dip_of_pip(PIP_RANGE[1]) + LIM_M))
    f.rev_y("P1", pr, o('link2', 'L2'), g.P1[1], x=g.P1[0])
    f.rev_y("D1", o('link2', 'L2'), o('distal', 'D'), g.D1[1], x=g.D1[0])
    f.rev_y("CRANK", pr, o('crank', 'n'), Qw[1], x=Qw[0], limits=(-LIM_M, kmax + LIM_M))
    f.rev_y("Bd", o('crank', 'n'), o('link_dorsal', 'L1'), B0[1], x=B0[0])
    f.rev_y("M1", o('link_dorsal', 'L1'), o('middle', 'M'), M1[1], x=M1[0])
    f.rev_y("HORN3", fr, o('horn_curl', 'S3'), S[2][1], x=S[2][0], limits=hlim[2])
    cyl_j("K3", o('horn_curl', 'S3'), o('rod_curl', 'R3'), (K[2][0], 0.0, K[2][1]))
    ball("E", o('rod_curl', 'R3'), o('crank', 'n'), (E0[0], 0.0, E0[1]))
    for i, sg in enumerate((-1, 1)):
        f.rev_y(f"HORN{i + 1}", fr, o('horn_knuckle', f'S{i + 1}'), S[i][1], x=S[i][0], limits=hlim[i])
        cyl_j(f"K{i + 1}", o('horn_knuckle', f'S{i + 1}'), o('rod_knuckle', f'R{i + 1}'), (K[i][0], sg * MC.Y_L, K[i][1]))
        ball(f"L{i + 1}", o('rod_knuckle', f'R{i + 1}'), pr, (LUG[0], sg * MC.Y_L, LUG[1]))
    rigid_all([(o('crank', 'n'), o('crank', 'p')), (pr, o('pin_crank', 'Qp')), (pr, o('pin_crank', 'Qn')), (o('crank', 'n'), o('pin_crank', 'E')),
               (o('crank', 'n'), o('pin_crank', 'B')), (o('horn_curl', 'S3'), o('pin_rod', 'K3')),
               (o('horn_knuckle', 'S1'), o('pin_rod', 'K1')), (o('horn_knuckle', 'S2'), o('pin_rod', 'K2')),
               (pr, o('pin_rod', 'L1')), (pr, o('pin_rod', 'L2')), (rg, o('pin_flex', 'n')), (rg, o('pin_flex', 'p')),
               (pr, o('pin_sway', 'front')), (pr, o('pin_sway', 'rear')),
               (o('middle', 'M'), o('pin_stub', 'PIPp')), (o('middle', 'M'), o('pin_stub', 'PIPn')),
               (o('distal', 'D'), o('pin_stub', 'DIPp')), (o('distal', 'D'), o('pin_stub', 'DIPn')),
               (o('distal', 'D'), o('pin_tongue', 'D1')), (o('middle', 'M'), o('pin_tongue', 'M1')),
               (pr, o('pin_cheek', 'P1'))])
    return dict(inputs=("SWAY", "MCP", "CRANK"), input_limits=((-SWAY, SWAY), limits_of(MCP_RANGE), (-LIM_M, kmax + LIM_M)),
                sweeps={0: [-SWAY, -SWAY / 2, SWAY / 2, SWAY], 1: [MCP_RANGE[1] * k / 6 for k in range(1, 7)],
                        2: [kmax * k / 6 for k in range(1, 7)]},
                horns=("HORN1", "HORN2", "HORN3"), horn_limits=hlim, horn_sign=1.0,
                horn_poses=[(0.0, 45.0, kmax / 2), (10.0, 20.0, kmax / 4)], horn_steps=(-6.0, 6.0))


# ---------------------------------------------------------------- lane concepts C2 / D (one finger of a hand)
# Layers across the knuckle (|y|): everything of one finger stays inside its lane (m5.Lane.pitch).
L_ROD3 = (-1.2, 1.2)           # curl rod, on the sway plane
L_COLLAR = 2.3                 # E pin collars on the crank plates reach this |y| (their r 2.2 rim tilts 21 deg against the rod's face: 2.3 cos 21 - 2.2 sin 21 = 1.36)
L_PLATE = (2.8, 4.0)           # crank plates
L_ARM = (4.4, 6.2)             # proximal root arms: MCP stubs, Q stubs, lug pins
L_CHK = (6.5, 8.5)             # fork cheeks
L_EYE = (7.5, 9.1)             # knuckle rod eyes, centre = Y_L; arm boss rim against the eye face at 22 deg:
                               # 2.1 cos 22 - 2.7 sin 22 = 0.93 from the ball centre, the face is at 0.8
L_HGAP = 1.15                  # lug pin head to the eye: 1.95 cos 22 - 2.5 sin 22 = 0.87 (face at 0.8)
L_HEAD = (5.0, 0.5)            # lug / horn pin heads (d, thickness)
L_DLINK = LA                   # dorsal link: v3's layer A (the DIP link runs in layer B)
L_ROD3_W = 2.4                 # curl rod width (x): its horn eye's layer
L_ROD_W = 2.2                  # knuckle rod bars (in x); 2.0 in y at the knuckle, wider below it
L_ROD_LOW = (6.4, 9.2)         # knuckle rod bars below the knuckle (|y|): stiffer against buckling
L_ROD_LOW_Z = -12.0            # ... from here down (from the MCP)
L_CHK_R = 3.2                  # fork cheek round at the MCP (the rod bar passes 0.4 in front of it)
L_ARM_R = 3.4                  # arm round at the MCP: the knuckle rods pass 0.5 in front of it
L_LUG_R = 2.7                  # arm boss round the lug pin
L_NOTCH = 1.9                  # the arm is cut away below / in front of the lug from this far past its centre
L_EYE_R = 2.9                  # rod eyes at the finger end
L_EYE_RL = 2.6                 # rod eyes at the horn end
L_TILT_UP = 24.0               # hourglass flare at the finger end (model: <= 22.1 deg, + 1.9); mouth r 2.1 < head r 2.5
L_TILT_LO = 16.0               # hourglass flare at the horn end (model: <= 10.2 deg)
L_ZTOP = -9.0                  # frame top (from the MCP): under the swayed fork (-7.4) and the crank's B' boss
L_BRIDGE = (18.0, 21.4)        # fork bridge (x): behind the crank's B' boss (reaches 16.5)
L_JOURNAL_D, L_JOURNAL_TURN = 8.0, 8.2     # sway journal, 0.1 per side
L_TOWER = (21.8, 35.8)         # frame bearing tower (x): two lands
L_RELIEF = (25.8, 31.8)        # relieved between the lands (4 mm each, 10 apart)
L_CAP = (36.0, 39.0)           # retaining cap on the journal end
L_WEB_GAP = 0.35               # proximal front web to the crank's Q round
ARM_T = 2.5                    # horn arm thickness (x)
EYE_T = 2.4                    # rod eye thickness at the horn end (x)
PIN_GAP = 0.6                  # rod eye to the horn arm and to the pin head (eye r 2.6 x sin 10.2 = 0.46)


def hourglass_x(n, p, xr, tag, tilt):
    """As hourglass, for a pin along X; p = (y, z)."""
    half = (xr[1] - xr[0]) / 2
    ext = 0.6                  # the cones start this far outside the faces: a bar that leans a little in x stands past
    #                            the eye's face next to the bore (0.02 was enough to touch the tilted pin)
    dbase = TURN + 2 * (half + ext) * math.tan(math.radians(tilt))
    cyl_x(TURN, p[0], p[1], xr[0] - ext, xr[1] + ext, "cut", n, f"{n}_bore_{tag}")
    for sgn, xf in ((1, xr[0]), (-1, xr[1])):
        c("solid.cone", diameter=f"{fx(dbase)} mm", top_diameter=f"{fx(TURN)} mm", height=f"{fx(half + ext)} mm",
          base=[fx(xf - sgn * ext), fx(p[0]), fx(p[1])], axis=[sgn, 0, 0], operation="cut", targets=[n],
          name=f"{n}_flare_{tag}{'n' if sgn > 0 else 'p'}")


def pin_xh(A, key, inst, y, z, x0, x1, head=None):
    """D3.1 pin along X from x0 to x1 with two flats (normals +-Z); head = (d, t) beyond the x0 (palm) end."""
    n = A.new(key, inst)
    cyl_x(f.PIN_D, y, z, x0, x1, "new", n, f"{n}_shank")
    lo = x0
    if head:
        cyl_x(head[0], y, z, x0 - head[1], x0 + 0.01, "join", n, f"{n}_head")
        lo = x0 - head[1]
    e = f.PIN_R - f.FLAT
    hd = (head[0] if head else f.PIN_D) / 2 + 1
    box((lo - 0.5, x1 + 0.5), (y - hd, y + hd), (z + e, z + hd), "cut", n, f"{n}_flat_p")
    box((lo - 0.5, x1 + 0.5), (y - hd, y + hd), (z - hd, z - e), "cut", n, f"{n}_flat_n")
    return n


def twist_rod(A, key, inst, p0, p1, xr, yr, w, r_lo, r_up, tilt_lo, tilt_up, low=None):
    """Rod with a ball end on an X pin at p0 (horn) and one on a Y pin at p1 (finger): p = (x, y, z) world.
    xr: the horn eye's layer (x); yr: the finger eye's layer (y), which is also the bar's; low = (y range, z): the bar
    is this wide in y below z."""
    n = A.new(key, inst)
    a, b = (p0[0], p0[2]), (p1[0], p1[2])
    if low:
        pt = lambda z: (a[0] + (z - a[1]) / (b[1] - a[1]) * (b[0] - a[0]), z)      # noqa: E731
        prism_xz(g.stadium(pt(low[1] - 3.0), b, w), *yr, "new", n, f"{n}_bar")
        prism_xz(g.stadium(a, pt(low[1]), w + 0.2), *low[0], "join", n, f"{n}_bar_low")     # 0.1 wider: no coplanar side faces
    else:
        prism_xz(g.stadium(a, b, w), *yr, "new", n, f"{n}_bar")
    cyl_y(2 * r_up, b[0], b[1], *yr, "join", n, f"{n}_eye_up")
    cyl_x(2 * r_lo, p0[1], p0[2], xr[0], xr[1], "join", n, f"{n}_eye_lo")
    hourglass(n, b, yr, "up", tilt_up)
    hourglass_x(n, (p0[1], p0[2]), xr, "lo", tilt_lo)
    return n


def twist_rod_yz(A, key, inst, p0, p1, xr, yr, w_up, w_lo, r_lo, r_up, tilt_lo, tilt_up, zt):
    """As twist_rod, for a rod that leans across the lane (its horn pin is not under its lug): the bar is drawn in
    the YZ plane. Above zt it is w_up wide (y) in the x layer round the lug, below it w_lo wide in the horn eye's
    layer xr. The finger eye is still bored along Y at the built pose, so the lean itself costs no tilt."""
    n = A.new(key, inst)
    yz = lambda z: (p0[1] + (z - p0[2]) / (p1[2] - p0[2]) * (p1[1] - p0[1]), z)      # noqa: E731
    # the upper bar lies against the eye's outer face: leaning inward as it goes down, it stays behind the eye's inner
    # face until it is past the lug boss
    off = math.copysign((yr[1] - yr[0]) / 2 - w_up / 2, p1[1])
    a_, b_ = yz(zt - 3.0), (p1[1], p1[2])
    f.prism_yz(g.stadium((a_[0] + off, a_[1]), (b_[0] + off, b_[1]), w_up), p1[0] - 1.1, p1[0] + 1.1, "new", n, f"{n}_bar")
    f.prism_yz(g.stadium((p0[1], p0[2]), yz(zt), w_lo), xr[0], xr[1], "join", n, f"{n}_bar_low")
    cyl_y(2 * r_up, p1[0], p1[2], *yr, "join", n, f"{n}_eye_up")
    cyl_x(2 * r_lo, p0[1], p0[2], xr[0], xr[1], "join", n, f"{n}_eye_lo")
    hourglass(n, (p1[0], p1[2]), yr, "up", tilt_up, ext=0.6)
    hourglass_x(n, (p0[1], p0[2]), xr, "lo", tilt_lo)
    return n


def horn_x(A, key, inst, axis, pin, xa, xh, hub_r=4.2, boss_r=2.6):
    """Horn on a spline along X: axis, pin = (y, z); xa: arm layer (x); xh: hub range (x), to the spline's collar."""
    n = A.new(key, inst)
    f.prism_yz(g.hull(g.circle(axis, hub_r) + g.circle(pin, boss_r)), xa[0], xa[1], "new", n, f"{n}_arm")
    if xh != xa:
        cyl_x(2 * hub_r, axis[0], axis[1], xh[0], xh[1], "join", n, f"{n}_hub")
    cyl_x(4.1, axis[0], axis[1], xh[0] - 0.5, xh[1] + 0.5, "cut", n, f"{n}_spline_bore")
    cyl_x(PRESS, pin[0], pin[1], xa[0] - 0.5, xa[1] + 0.5, "cut", n, f"{n}_K_press")
    return n


def nospin(name, horn, rod, p):
    """The rod's Y stays square to the horn pin (X): a ball end on a straight pin, without the free spin about the
    rod's own line that two ball joints leave (the solver would pick it at random)."""
    c("joint.create", type="perpendicular", a={"occurrence": horn, "point": [fx(v) for v in p], "z": [1, 0, 0]},
      b={"occurrence": rod, "point": [fx(v) for v in p], "z": [0, 1, 0]}, name=name, flip=True)


def lane_limits(M):
    hs = [M.horns(s_, m_, k_) for s_ in (-SWAY, 0, SWAY) for m_ in (MCP_RANGE[0], 0, 45, MCP_RANGE[1])
          for k_ in (0, M.kmax / 2, M.kmax)]
    return [(min(h[i] for h in hs) - 1.5, max(h[i] for h in hs) + 1.5) for i in range(3)]


def build_lane(A, M, lay):
    """lay: xs = spline top (x) per servo, arm = horn arm layer (x) per servo, hw = frame half width, zbot = frame
    bottom (from the MCP). Servo i drives rod i (m5.Lane: 0 lug -Y, 1 lug +Y, 2 curl)."""
    S = M.S
    wp = lambda q: (q[0], q[1], ZM + q[2])                      # noqa: E731  model (x, y, z) -> world
    K = [wp(M.horn_pin(i, 0.0)) for i in range(3)]
    LUG = [wp(M.lug(i)) for i in range(2)]
    Qw, E0, B0 = w2(M.Q), w2(M.e_pt(0)), w2(M.b_pt(0))
    M1 = (M.m_pt(0)[0], ZM + M.m_pt(0)[1])
    kmax, hlim = M.kmax, lane_limits(M)
    hw, xs, zbot = lay['hw'], lay['xs'], ZM + lay['zbot']
    EYE, HGAP, TILT = lay.get('eye', L_EYE), lay.get('hgap', L_HGAP), lay.get('tilt_up', L_TILT_UP)
    assert abs(sum(EYE) / 2 - M.Y_L) < 1e-9, (EYE, M.Y_L)
    ztop = ZM + L_ZTOP
    # ---- lane frame: a spine block behind the servo tabs with one pocket per servo, and the sway bearing tower
    n = A.new('frame', 'G', grounded=True)
    xp0 = max(xs) + 11.65 + SEAT
    xbk = max(xs) + 28.45 + f.SERVO_CLR + 2.0
    c("parameters.add", name="lane_pitch", expression=f"{fx(M.pitch)} mm", comment="finger pitch of the hand: everything of one finger stays inside this width")
    box((min(xs) + 11.65 + SEAT, xbk), (-hw, hw), (zbot, ztop), "new", n, "Spine")
    for i, sv in enumerate(S):
        zc = (ZM + sv['z'] - 17.35 - f.SERVO_CLR, ZM + sv['z'] + 5.95 + f.SERVO_CLR)
        box((xs[i] + 11.65 - 3.0, xs[i] + 28.45 + f.SERVO_CLR), (sv['y'] - 6.05 - f.SERVO_CLR, sv['y'] + 6.05 + f.SERVO_CLR), zc,
            "cut", n, f"ServoPocket_{i}")
        if xs[i] < max(xs):                                     # a servo further forward: its tabs seat on a step
            zt = (ZM + sv['z'] - 21.95 - f.SERVO_CLR, ZM + sv['z'] + 10.55 + f.SERVO_CLR)
            box((xs[i] + 11.65 - 3.0, xs[i] + 11.65 + SEAT), (-hw - 1, hw + 1), zt, "cut", n, f"TabStep_{i}")
    box(L_TOWER, (-6.5, 6.5), (ztop - 0.3, ZM + 6.5), "join", n, "SwayTower")
    cyl_x(L_JOURNAL_TURN, 0, ZM, L_TOWER[0] - 0.5, L_TOWER[1] + 0.5, "cut", n, "SwayBore")
    cyl_x(L_JOURNAL_TURN + 1.2, 0, ZM, *L_RELIEF, "cut", n, "SwayBoreRelief")
    for i, sv in enumerate(S):
        A.servo(('servo_k0', 'servo_k1', 'servo_curl')[i],
                [[0, -1, 0, xs[i] + 27.0], [-1, 0, 0, sv['y']], [0, 0, -1, ZM + sv['z'] - 5.7]])
    # ---- adapter to the tester (GRIP-0002 dovetail): wider than the lane, not part of a hand
    ad = A.new('adapter', 'T')
    xfr = (min(xs) - 9.0, xbk + 2.0)
    z0 = zbot - SEAT - 12.0
    dovetail(ad, sum(xfr) / 2, z0)
    hwd = f.DT['dt_top'] / 2
    box((sum(xfr) / 2 - f.DT['dt_len'] / 2, sum(xfr) / 2 + f.DT['dt_len'] / 2), (-hwd, hwd), (z0 + f.RAIL_TOP, zbot - SEAT), "join", ad, "Floor")
    # ---- fork (gimbal): turns in the tower about X (sway), carries the MCP stubs
    fk = A.new('fork', 'U')
    strip = [(0.0, ZM - L_CHK_R), (L_BRIDGE[0] + 0.3, ZM - L_CHK_R), (L_BRIDGE[0] + 0.3, ZM + L_CHK_R), (0.0, ZM + L_CHK_R)]
    box(L_BRIDGE, (-L_CHK[1], L_CHK[1]), (ZM - 4.5, ZM + 4.5), "new", fk, f"{fk}_bridge")
    for s, sg in (("n", -1), ("p", 1)):
        yr = tuple(sorted((sg * L_CHK[0], sg * L_CHK[1])))
        prism_xz(g.hull(g.circle((0.0, ZM), L_CHK_R) + strip), *yr, "join", fk, f"{fk}_cheek_{s}")
    cyl_x(L_JOURNAL_D, 0, ZM, L_BRIDGE[1] - 0.3, L_CAP[1], "join", fk, f"{fk}_journal")
    cyl_y(TURN, 0, ZM, -L_CHK[1] - 0.5, L_CHK[1] + 0.5, "cut", fk, f"{fk}_stub_turn")
    cp = A.new('cap_sway', 'U')
    cyl_x(12.0, 0, ZM, *L_CAP, "new", cp, f"{cp}_ring")
    cyl_x(L_JOURNAL_D + 0.1, 0, ZM, L_CAP[0] - 0.5, L_CAP[1] + 0.5, "cut", cp, f"{cp}_press")
    # ---- proximal: v3's PIP end; root = two arms (MCP stubs, Q, lugs) joined by a front web, centre open for the crank
    p = A.new('proximal', 'P')
    apex = (1, 0)
    g.phalanx_block(p, 0)
    lug2 = (LUG[0][0], LUG[0][2])
    for s, sg in (("n", -1), ("p", 1)):
        yr = tuple(sorted((sg * L_ARM[0], sg * L_ARM[1])))
        prism_xz(g.hull(g.circle((0.0, ZM), L_ARM_R) + g.circle(lug2, L_LUG_R) + [(-R + 0.5, ZM + 0.3), (R - 3.0, ZM + 0.3)]),
                 *yr, "join", p, f"{p}_root_arm_{s}")
        yo = tuple(sorted((sg * L_ARM[1], sg * (W2 + 0.5))))
        box((-R - 1.5, R + 1.0), yo, (ZM - 0.5, ZM + 9.0), "cut", p, f"{p}_knuckle_relief_{s}")
        # the knuckle rod swings from "down" (MCP 0) to "palm side" (MCP 90) round its lug and tilts +-22 deg with
        # sway: no arm there, only the boss round the lug pin (held from above and behind)
        ycut = tuple(sorted((sg * (L_ARM[0] - 0.2), sg * (W2 + 0.5))))
        box((-R - 1.5, lug2[0] + L_NOTCH), ycut, (ZM - L_ARM_R - 1.0, lug2[1] + L_NOTCH), "cut", p, f"{p}_rod_room_{s}")
        cyl_y(2 * L_LUG_R, lug2[0], lug2[1], *yr, "join", p, f"{p}_lug_boss_{s}")
    yc = (-L_ARM[0] + 0.15, L_ARM[0] - 0.15)
    z_web = 5.8                                                 # the curl rod passes under the web at MCP 90
    box((-R - 1.0, R + 1.0), yc, (ZM - 1.0, ZM + z_web), "cut", p, f"{p}_crank_room")
    box((M.Q[0] - 2.5 - L_WEB_GAP, R + 1.0), yc, (ZM + z_web - 0.3, ZM + 9.8), "cut", p, f"{p}_crank_room_up")
    g.knuckle_parent3_cuts(p, f.ZJ[1], apex)
    prism_xz(f.sector(0, f.ZJ[1], 0, M.R_M + 3.2 + 0.5, -80.0, 3.0), -CK[0], CK[0], "cut", p, f"{p}_ear_pocket")
    f.teardrop_y(TURN, g.P1[0], g.P1[1], CK[0] - 0.5, W2 + 0.5, p, f"{p}_P1_turn", apex=apex)
    f.teardrop_y(PRESS, g.P1[0], g.P1[1], -W2 - 0.5, -CK[0] + 0.5, p, f"{p}_P1_press", apex=apex)
    g.sweep_slots(p, 'proximal', 'l2', ('P1', 'D1'), LB)
    steps = [kmax * i / 20 for i in range(-1, 22)]              # dorsal link channel: union at small steps
    for i in range(0, len(steps) - 1, 2):
        pts = []
        for k_ in steps[i:i + 3]:
            mp = M.m_pt(M.pip_of_k(max(k_, 0.0)))
            for q_ in (w2(M.b_pt(k_)), (mp[0], ZM + mp[1])):
                pts += g.circle(q_, g.BOSS + g.SWEEP_CLR, 16)
        prism_xz(g.hull(pts), -CK[0] + 3.0, CK[0] - 3.0, "cut", p, f"{p}_dlink_sweep_{i // 2}")
    cyl_y(PRESS, Qw[0], Qw[1], -L_ARM[1] - 0.5, L_ARM[1] + 0.5, "cut", p, f"{p}_Q_press")
    cyl_y(PRESS, lug2[0], lug2[1], -L_ARM[1] - 0.5, L_ARM[1] + 0.5, "cut", p, f"{p}_lug_press")
    cyl_y(PRESS, 0, ZM, -L_ARM[1] - 0.5, L_ARM[1] + 0.5, "cut", p, f"{p}_stub_press")
    # ---- middle with dorsal ears (tongue layers), distal, DIP link
    md = g.middle()
    rim = [(7.5 * math.cos(math.radians(a_)), f.ZJ[1] + 7.5 * math.sin(math.radians(a_))) for a_ in range(-85, -4, 10)]
    for s, yr in (("p", TG), ("n", (-TG[1], -TG[0]))):
        prism_xz(g.hull(g.circle(M1, 3.2) + rim), *yr, "join", md, f"{md}_ear_{s}")
        cyl_y(PRESS, M1[0], M1[1], yr[0] - 0.2, yr[1] + 0.2, "cut", md, f"{md}_M1_press_{s}")
    g.distal()
    g.bar('link2', 'L2', g.P1, g.D1, LB)
    for j, inst in ((1, 'PIP'), (2, 'DIP')):
        g.pin('pin_stub', f'{inst}p', 0.0, f.ZJ[j], TG[0], W2 - g.PIN_END)
        g.pin('pin_stub', f'{inst}n', 0.0, f.ZJ[j], -W2 + g.PIN_END, -TG[0])
    g.pin('pin_tongue', 'D1', g.D1[0], g.D1[1], -TG[1] + 0.05, TG[1] - 0.05)
    g.pin('pin_tongue', 'M1', M1[0], M1[1], -TG[1] + 0.05, TG[1] - 0.05)
    g.pin('pin_cheek', 'P1', g.P1[0], g.P1[1], -W2 + g.PIN_END, W2 - g.PIN_END)
    # ---- curl: crank plates on Q, rod on E (at the knuckle centre), dorsal link B' -> M1'
    for s, yr in (("p", L_PLATE), ("n", (-L_PLATE[1], -L_PLATE[0]))):
        ck = A.new('crank', s)
        prism_xz(g.hull(g.circle(Qw, 2.5) + g.circle(E0, 3.0) + g.circle(B0, 3.2)), *yr, "new", ck, f"{ck}_plate")
        # sway tilts the curl rod 20 deg between the plates: under E (where the straight finger's rod runs) only the
        # E round is left
        box((E0[0] - 8.0, E0[0] + 1.5), (yr[0] - 0.5, yr[1] + 0.5), (E0[1] - 14.0, E0[1] - 3.7), "cut", ck, f"{ck}_rod_wedge")
        cyl_y(TURN, Qw[0], Qw[1], yr[0] - 0.5, yr[1] + 0.5, "cut", ck, f"{ck}_Q_turn")
        ycl = (L_COLLAR, yr[0] + 0.3) if s == "p" else (yr[1] - 0.3, -L_COLLAR)
        cyl_y(2 * 2.2, E0[0], E0[1], *ycl, "join", ck, f"{ck}_E_collar")
        for t_, q_ in (("E", E0), ("B", B0)):
            cyl_y(PRESS, q_[0], q_[1], -L_PLATE[1] - 0.5, L_PLATE[1] + 0.5, "cut", ck, f"{ck}_{t_}_press")
    pin_y(A, 'pin_crank', 'Qp', Qw[0], Qw[1], L_PLATE[0] + 0.05, L_ARM[1] - 0.1)
    pin_y(A, 'pin_crank', 'Qn', Qw[0], Qw[1], -L_ARM[1] + 0.1, -L_PLATE[0] - 0.05)
    pin_y(A, 'pin_crank', 'E', E0[0], E0[1], -L_PLATE[1] + 0.05, L_PLATE[1] - 0.05)
    pin_y(A, 'pin_crank', 'B', B0[0], B0[1], -L_PLATE[1] + 0.05, L_PLATE[1] - 0.05)
    flat_bar(A, 'link_dorsal', 'L1', B0, M1, L_DLINK, C_DLINK_W)
    # ---- horns, rods, pins: servo i -> rod i
    hk = (('horn_knuckle', 'S0'), ('horn_knuckle', 'S1'), ('horn_curl', 'S2'))
    rk = (('rod_knuckle', 'R0'), ('rod_knuckle', 'R1'), ('rod_curl', 'R2'))
    for i, sv in enumerate(S):
        xa = lay['arm'][i]
        xe = (K[i][0] - EYE_T / 2, K[i][0] + EYE_T / 2)
        assert xe[1] <= xa[0] - PIN_GAP + 1e-6, (i, xe, xa)
        horn_x(A, *hk[i], (sv['y'], ZM + sv['z']), (K[i][1], K[i][2]), xa, (xa[0], xs[i] + 2.5))
        if i < 2:
            sg = (-1, 1)[i]
            yr = tuple(sorted((sg * EYE[0], sg * EYE[1])))
            low = (tuple(sorted((sg * L_ROD_LOW[0], sg * L_ROD_LOW[1]))), ZM + L_ROD_LOW_Z)
            if lay.get('lean'):
                twist_rod_yz(A, *rk[i], K[i], LUG[i], xe, yr, lay['w_up'], lay['lean'], L_EYE_RL, L_EYE_R, L_TILT_LO, TILT,
                             ZM + L_ROD_LOW_Z)
            else:
                twist_rod(A, *rk[i], K[i], LUG[i], xe, yr, L_ROD_W, L_EYE_RL, L_EYE_R, L_TILT_LO, TILT, low=low)
            ya, yb = sg * (L_ARM[0] + 0.1), sg * (EYE[1] + HGAP)
            pin_y(A, 'pin_rod', f'L{i}', LUG[i][0], LUG[i][2], min(ya, yb), max(ya, yb), head='hi' if sg > 0 else 'lo',
                  hd_d=L_HEAD[0], hd_t=L_HEAD[1])
            ya, yb = sg * (L_ARM[0] + 0.1), sg * (L_CHK[1] - 0.1)
            pin_y(A, 'pin_flex', 'np'[i], 0.0, ZM, min(ya, yb), max(ya, yb))
        else:
            twist_rod(A, *rk[i], K[i], (E0[0], 0.0, E0[1]), xe, L_ROD3, L_ROD3_W, L_EYE_RL, 3.0, L_TILT_LO, L_TILT_UP)
        pin_xh(A, 'pin_rod', f'K{i}', K[i][1], K[i][2], xe[0] - PIN_GAP, xa[1], head=L_HEAD)
    # ---- joints
    o = A.occ
    fr, fo, pr = o('frame', 'G'), o('fork', 'U'), o('proximal', 'P')
    rev_x("SWAY", fr, fo, 0.0, ZM, limits=(-SWAY, SWAY))
    f.rev_y("MCP", fo, pr, ZM, limits=limits_of(MCP_RANGE))
    f.rev_y("PIP", pr, o('middle', 'M'), f.ZJ[1], limits=limits_of(PIP_RANGE))
    f.rev_y("DIP", o('middle', 'M'), o('distal', 'D'), f.ZJ[2],
            limits=(m5.dip_of_pip(PIP_RANGE[0]) - LIM_M, m5.dip_of_pip(PIP_RANGE[1]) + LIM_M))
    f.rev_y("P1", pr, o('link2', 'L2'), g.P1[1], x=g.P1[0])
    f.rev_y("D1", o('link2', 'L2'), o('distal', 'D'), g.D1[1], x=g.D1[0])
    f.rev_y("CRANK", pr, o('crank', 'n'), Qw[1], x=Qw[0], limits=(-LIM_M, kmax + LIM_M))
    f.rev_y("Bd", o('crank', 'n'), o('link_dorsal', 'L1'), B0[1], x=B0[0])
    f.rev_y("M1", o('link_dorsal', 'L1'), o('middle', 'M'), M1[1], x=M1[0])
    for i, sv in enumerate(S):
        hn, rd = o(*hk[i]), o(*rk[i])
        rev_x(f"HORN{i}", fr, hn, sv['y'], ZM + sv['z'], limits=hlim[i])
        ball(f"K{i}", hn, rd, K[i])
        nospin(f"K{i}_square", hn, rd, K[i])
        if i < 2:
            ball(f"L{i}", rd, pr, LUG[i])
        else:
            ball("E", rd, o('crank', 'n'), (E0[0], 0.0, E0[1]))
    rigid_all([(fr, o('adapter', 'T')), (fo, o('cap_sway', 'U')),
               (o('crank', 'n'), o('crank', 'p')), (pr, o('pin_crank', 'Qp')), (pr, o('pin_crank', 'Qn')), (o('crank', 'n'), o('pin_crank', 'E')),
               (o('crank', 'n'), o('pin_crank', 'B')), (o(*hk[0]), o('pin_rod', 'K0')), (o(*hk[1]), o('pin_rod', 'K1')),
               (o(*hk[2]), o('pin_rod', 'K2')), (pr, o('pin_rod', 'L0')), (pr, o('pin_rod', 'L1')),
               (pr, o('pin_flex', 'n')), (pr, o('pin_flex', 'p')),
               (o('middle', 'M'), o('pin_stub', 'PIPp')), (o('middle', 'M'), o('pin_stub', 'PIPn')),
               (o('distal', 'D'), o('pin_stub', 'DIPp')), (o('distal', 'D'), o('pin_stub', 'DIPn')),
               (o('distal', 'D'), o('pin_tongue', 'D1')), (o('middle', 'M'), o('pin_tongue', 'M1')),
               (pr, o('pin_cheek', 'P1'))])
    return dict(inputs=("SWAY", "MCP", "CRANK"), input_limits=((-SWAY, SWAY), limits_of(MCP_RANGE), (-LIM_M, kmax + LIM_M)),
                sweeps={0: [-SWAY, -SWAY / 2, SWAY / 2, SWAY], 1: [MCP_RANGE[1] * k / 6 for k in range(1, 7)],
                        2: [kmax * k / 6 for k in range(1, 7)]},
                horns=("HORN0", "HORN1", "HORN2"), horn_limits=hlim, horn_sign=1.0,
                horn_poses=[(0.0, 45.0, kmax / 2), (10.0, 20.0, kmax / 4)], horn_steps=(-6.0, 6.0),
                lane=dict(pitch=M.pitch, exclude=('adapter_T',)))


LAY_C2 = dict(xs=(1.5, 1.5, 1.5), arm=((-2.5, 0.0), (-2.5, 0.0), (1.5, 4.0)), hw=10.5, zbot=-112.0)


def build_c2(A):
    return build_lane(A, m5.C2, LAY_C2)


# C3: two columns (brick). Knuckle rods lean across the lane (lean = their lower bar's width in y); the wider lane
# pays for a little more room at the lugs: eye 1.5 from the arm, head 1.4 from the eye, flare 27 (sway 22 + the
# lean's change over the stroke 3 + 2).
LAY_C3 = dict(xs=(1.5, 1.5, 1.5), arm=((-2.5, 0.0), (-2.5, 0.0), (1.5, 4.0)), hw=13.5, zbot=-79.0,
              lean=2.4, w_up=1.3, eye=(7.7, 9.3), hgap=1.4, tilt_up=27.0)


def build_c3(A):
    return build_lane(A, m5.C3, LAY_C3)


BUILD = {'A': build_a, 'B': build_b, 'C': build_c, 'C2': build_c2, 'C3': build_c3}
MODELS = {'A': m5.A, 'B': m5.B, 'C': m5.C, 'C2': m5.C2, 'C3': m5.C3}


def build(key):
    A = Concept(key)
    g.A = A                                  # gen_v3's part functions name their components through g.A
    A.header()
    fl3.check()
    info = BUILD[key](A)
    A.finish()
    return A, info


COLORS = (("frame", "#9aa0a6"), ("adapter", "#c3c7cc"), ("yoke", "#5f6b7a"), ("ring", "#5f6b7a"), ("fork", "#5f6b7a"), ("cap_", "#5f6b7a"), ("proximal", "#f28c28"), ("middle", "#f5a04c"),
          ("distal", "#f7b777"), ("pin_", "#30343a"), ("axle", "#30343a"), ("SJ-", "#1b1b1b"), ("", "#2f7fd6"))
SHOTS = (("straight", (0.0, 0.0, 0.0)), ("mcp90", (0.0, 90.0, 0.0)), ("curled", (0.0, 0.0, 90.0)), ("swayed", (20.0, 0.0, 0.0)),
         ("mechanism", (10.0, 30.0, 45.0)))


def shots(key):
    """Pictures of the built concept .sc (docs/<name>_<pose>.png): the poses are driven on top of the file, nothing is saved."""
    import subprocess
    import tempfile
    A, info = build(key)
    M = MODELS[key]
    name = NAMES[key]
    sc = os.path.join(cdir(key, 'cad'), name + '.sc')
    cap = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=12G', '-p', 'MemoryHigh=10G', '-p', 'MemorySwapMax=0', '--']
    ev = json.loads(subprocess.run(cap + ['solidcraft-cli', 'eval', sc], cwd=f.ROOT, capture_output=True, text=True, check=True).stdout)
    body = []
    for b in ev['bodies']:
        col = next(cv for k, cv in COLORS if b['name'].startswith(k))
        body += ['--body', f"{b['name']}:color={col}"]
    inputs, lims = info['inputs'], info['input_limits']
    lim = lambda j, lo, hi: {"command": "joint.limits", "params": {"joint": j, "min": round(lo, 4), "max": round(hi, 4)}}  # noqa: E731
    for tag, pose in SHOTS:
        cur, cm = [0.0, 0.0, 0.0], []
        for i, v in M.path((0.0, 0.0, 0.0), tuple(M.inverse(*pose))):
            cm += [lim(inputs[k], cur[k], cur[k]) for k in range(3) if k != i]
            cm += [lim(inputs[i], *lims[i]), {"command": "joint.drive", "params": {"joint": inputs[i], "value": round(v, 4)}}]
            cur[i] = v
        mech = tag == "mechanism"
        cam = {"target": [8, 0, 62 if mech else 75], "yaw": math.radians(305 if mech else 300), "pitch": math.radians(22),
               "distance": 170 if mech else 250}
        if 'lane' in info:                             # servos in single file under the knuckle: seen from the palm side
            cam = {"target": [0, 0, 30 if mech else 45], "yaw": math.radians(55 if mech else 42), "pitch": math.radians(12),
                   "distance": 270 if mech else 380}
        out = os.path.join(cdir(key, 'docs'), f'{name}_{tag}.png')
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as fh:
            json.dump(cm, fh)
        subprocess.run(cap + ['solidcraft-cli', 'snapshot', fh.name, '--in', sc, '--out', out, '--width', '900', '--height', '900',
                              '--camera', json.dumps(cam), '--no-grid', '--no-axes'] + body, cwd=f.ROOT, check=True,
                       stdout=subprocess.DEVNULL)
        os.unlink(fh.name)
        print(out)


HAND_SHOTS = (("hand3_straight", dict(C=(0.0, 0.0, 0.0), P=(0.0, 0.0, 0.0), N=(0.0, 0.0, 0.0)), 42, 14),
              ("hand3_mixed", dict(C=(0.0, 60.0, 60.0), P=(20.0, 0.0, 0.0), N=(0.0, 20.0, 90.0)), 42, 14),
              ("hand3_front", dict(C=(0.0, 0.0, 0.0), P=(20.0, 0.0, 0.0), N=(-20.0, 0.0, 0.0)), 90, 4))


def hand_shots(key):
    """Pictures of three fingers at the lane pitch (docs/<name>_hand3_*.png) from <name>_hand3.sc, which the verifier
    builds (the finger inserted three times, flexible). Poses are driven on top, nothing is saved."""
    import subprocess
    import tempfile
    A, info = build(key)
    M = MODELS[key]
    name = NAMES[key]
    sc = os.path.join(cdir(key, 'cad'), name + '_hand3.sc')
    cap = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=12G', '-p', 'MemoryHigh=10G', '-p', 'MemorySwapMax=0', '--']
    ev = json.loads(subprocess.run(cap + ['solidcraft-cli', 'eval', sc], cwd=f.ROOT, capture_output=True, text=True, check=True).stdout)
    body = []
    for b in ev['bodies']:
        col = next(cv for k, cv in COLORS if b['name'].startswith(k))
        body += ['--body', f"{b['name']}:color={col}"]
    inputs = info['inputs']
    pre = {"C": "", "P": "P:1: ", "N": "N:1: "}
    for tag, ps, yaw, pitch in HAND_SHOTS:
        cm = []
        for fg, pose in ps.items():
            cur = [0.0, 0.0, 0.0]
            for i, v in M.path((0.0, 0.0, 0.0), tuple(M.inverse(*pose))):
                if abs(v - cur[i]) < 1e-9:
                    continue
                # a flexible copy's joints cannot be locked from here (joint.limits is refused): drive them in turn
                cm += [{"command": "joint.drive", "params": {"joint": pre[fg] + inputs[i], "value": round(v, 4)}}]
                cur[i] = v
        cam = {"target": [0, 0, 48], "yaw": math.radians(yaw), "pitch": math.radians(pitch), "distance": 340}
        out = os.path.join(cdir(key, 'docs'), f'{name}_{tag}.png')
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as fh:
            json.dump(cm, fh)
        pr = subprocess.run(cap + ['solidcraft-cli', 'snapshot', fh.name, '--in', sc, '--out', out, '--width', '1100', '--height', '900',
                                   '--camera', json.dumps(cam), '--no-grid', '--no-axes'] + body, cwd=f.ROOT, capture_output=True, text=True)
        os.unlink(fh.name)
        assert pr.returncode == 0, (tag, pr.stderr[-400:])
        print(out)


if __name__ == '__main__':
    if sys.argv[1:2] == ['shots']:
        for key in (sys.argv[2:] or LIVE):
            if os.environ.get('V5_HAND_ONLY') is None:
                shots(key)
            if key in ('C2', 'C3'):
                hand_shots(key)
        sys.exit(0)
    for key in (sys.argv[1:] or LIVE):
        A, info = build(key)
        print(A.write(), len(f.cmds), 'steps', info)
