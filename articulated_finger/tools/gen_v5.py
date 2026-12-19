"""Generate the two v5 print kits (user 2026-12-06: "turn the concept in v5a and then make a v5b that is manually
controlled (so without servos) and fully 3d printable").

    python3 articulated_finger/tools/gen_v5.py [a|b ...]
        a  v5a_differential-servo/cad/GRIP-9027_assy-finger-differential-servo.json   3 x SCS0009
        b  v5b_differential-manual/cad/GRIP-9028_assy-finger-differential-manual.json  3 hand shafts + levers
    python3 articulated_finger/tools/verify_v5.py [a|b]     (builds the .sc + exports, then checks)

Concept C3 (concepts/v5_3dof, gen_v5_concepts.build_lane) made printable. Analytic model: fingerv5.Lane with a
longer curl crank (R_E 9, C3: 6). Frame as v1 .. v4: finger up +Z, palm -X, flexion about Y, sway about X; the MCP
centre is at (0, 0, 60.5). Finger, knuckle, rods and pins are the same part numbers in both versions.

What changed from C3:
  curl crank    E arm 9 (6): tip force of the curl x 1.5, curl stroke of the horn 84 deg (54)
  lug pin heads 1.9 from the rod eye (1.4): the 0.044 gap opens
  stops         MCP: heels of the proximal on the fork cheeks (-2 deg), lug pin shanks on the lips of two fork lobes (90);
                sway: the fork's underside on two 20 deg pads of the frame; PIP / DIP: v3's spurs and creases
  fork          cheeks 4.5 .. 11 wide behind the knuckle (C3: 2 mm strips), flat top face = bed face, journal with flats
  frame         spine + sway tower + tester dovetail in one part, printed on its back (pockets / bores vertical)
  v5a           horns with an M2 screw seat on the spline; servo tab pilots
  v5b           a D12 shaft with the same horn where each servo output was, a brake shoe (leaf printed in the frame)
                on each shaft, a square end behind the frame with a hand lever
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_v5_concepts as c5  # noqa: E402  (sets gen_v3's slot range to PIP 0 .. 90, as the concept)
import fingerv5 as m5  # noqa: E402
import fingerlinks3 as fl3  # noqa: E402
import finger_common as f  # noqa: E402
from finger_common import c, box, cyl_y, prism_xz, prism_yz, fx  # noqa: E402

g = c5.g
cyl_x = c5.cyl_x
W2, R, T, ZM = f.W / 2, f.R, f.T, f.Z_MCP
CK, TG, LA, LB = g.CK, g.TG, g.LA, g.LB
PRESS, TURN = g.PRESS, g.TURN
STEP = c5.STEP
SEAT = c5.SEAT

VDIRS = {'a': 'articulated_finger/v5a_differential-servo', 'b': 'articulated_finger/v5b_differential-manual'}
ASSYS = {'a': 'GRIP-9027', 'b': 'GRIP-9028'}
PN_COMMON = {'proximal': 'GRIP-0200', 'middle': 'GRIP-0201', 'distal': 'GRIP-0202', 'fork': 'GRIP-0203', 'cap': 'GRIP-0204',
             'crank_p': 'GRIP-0205', 'crank_n': 'GRIP-0206', 'link_dorsal': 'GRIP-0207', 'rod_k0': 'GRIP-0208',
             'rod_k1': 'GRIP-0209', 'rod_curl': 'GRIP-0210', 'pin_q': 'GRIP-0211', 'pin_eb': 'GRIP-0212',
             'pin_lug': 'GRIP-0213', 'pin_flex': 'GRIP-0214', 'pin_k': 'GRIP-0215',
             'link2': 'GRIP-0165', 'pin_stub': 'GRIP-0169', 'pin_tongue': 'GRIP-0170', 'pin_cheek': 'GRIP-0171'}
PN_V = {'a': {'frame': 'GRIP-0216', 'drive_k0': 'GRIP-0217', 'drive_k1': 'GRIP-0218', 'drive_curl': 'GRIP-0219'},
        'b': {'frame': 'GRIP-0220', 'drive_k0': 'GRIP-0221', 'drive_k1': 'GRIP-0222', 'drive_curl': 'GRIP-0223',
              'lever': 'GRIP-0224'}}
PN_B_X2 = {'lever_curl': 'GRIP-0236', 'pin_flex': 'GRIP-0237', 'proximal': 'GRIP-0238'}   # v5b X2 (see B_X2 below)
REV_KEEP = {'a': {'GRIP-0203': 'X1'}}
EXPORT_INST = {'pin_k': 'K2'}           # v5b X2: export the K pin from the curl shaft (it did not move: same file as before)    # v5a keeps these revisions (the fork's X2 is v5b's; v5a unchanged)
DRIVE = ('drive_k0', 'drive_k1', 'drive_curl')          # the part on input i: horn (a) or hand shaft (b)
RODS = ('rod_k0', 'rod_k1', 'rod_curl')
SNAME = ('servo_k0', 'servo_k1', 'servo_curl')

# ---------------------------------------------------------------- the model: C3's packing, longer curl crank
R_E = 9.0
XE_K = -7.0                    # knuckle rods' lower ball centres (x): the rods' front faces lie on one plane (x -8.2, their bed face)
M = m5.Lane('V5', [dict(y=6.2, z=-55.0, r=10.5, mid=180.0, xe=XE_K), dict(y=-6.2, z=-38.5, r=10.5, mid=0.0, xe=XE_K),
                   dict(y=6.2, z=-22.0, r=6.5, mid=180.0, xe=-0.3)], Y_L=8.5, pitch=28.0, R_E=R_E)
XS = 1.5                       # spline top (x) of all three servos
ARM = ((-5.2, -2.9), (-5.2, -2.9), (1.5, 3.8))      # horn arm layers (x)
# curl rod's horn eye: E travels +-7 in x, the rod tilts 15 deg on the horn pin; eye rim 2.6 x sin 15 = 0.67
EYE_T_C, GAP_C, TILT_LO_C = 2.0, 0.8, 18.0
FOOT = 2.4                     # flat under a rod eye that stands on its rim in print
HW = 13.5                      # frame half width (lane 27 in a pitch of 28)
ZBOT = ZM - 79.0               # frame bottom
EYE = (7.7, 9.3)               # knuckle rod eyes at the lugs
HGAP = 1.9                     # lug pin head to the eye (C3 1.4: 0.044 left at 24 deg of tilt)
TILT_UP, TILT_CURL = 27.0, 26.0
WAIST = 3.5                    # hourglass waist at the finger ends (pins tilt to 21.5 deg there): 0.08 left, C3 D3.4: 0.04
LEAN, W_UP = 2.4, 1.3
ZTOP = ZM + c5.L_ZTOP          # frame top (51.5)
XF = XS + 11.65 + SEAT         # v5a spine front = the servo tab plane (13.2)
XB = c5.L_TOWER[1]             # frame back = tower back = bed face (35.8)
DT_Z0 = ZBOT - 12.0            # dovetail bottom
DT_LEN_X = (XB - f.DT['dt_len'], XB)
# ---- stops (design values; verify_v5 measures the contact range and compares)
Q_ACCESS_X2 = True             # GRIP-0200 X2: Q pin access hole through the proximal's outer wall (see proximal())
# Crank X2 (user 2026-12-08, building v5b with GRIP-0200 X2: "way too much play inside GRIP-0200 so it continuously falls
# out"; measured 8 mm inside, crank 6 mm). The crank collapsed sideways on its tie pins: the curl rod's eye on E is only
# y +-1.2 between collars ending at +-2.3 (they cannot come closer: the rod tilts 21 deg on E), and the dorsal link sits
# in one layer (LA, y -2.65 .. -0.25), leaving the +Y plate 3.05 free at B. Fix (both kits):
#   - GRIP-0205 X2: a collar on B from the +Y plate to 0.15 off the dorsal link: the stack -plate | link | collar is
#     solid at B, so the crank keeps its 8.0 width (plates' outer faces unchanged: a wider crank would not fit the
#     printed 8 mm space).
#   - GRIP-0225: one Q axle through both arms and both plates (D3.1 x 12.2, press in both arms) instead of 2 x GRIP-0211
#     (3.25 long, 1.15 into the plate, free to walk out through the X2 access hole).
CRANK_X2 = True
B_COLLAR_D = 5.0               # B collar diameter: 0.9 wall around the D3.2 press hole, inside the plate's r 3.2 B round
if CRANK_X2:
    PN_COMMON['pin_q'] = 'GRIP-0225'
# MCP X2 (user 2026-12-09, building v5b: "the connection between 0200 and 0203 is way too weak, make more robust"; it
# fails by "Pins work out, Joint wobbles"; user picked the mini snap pin). The MCP stubs GRIP-0214 sat 1.7 mm in the
# arm's D3.2 hole with the cheek's turn hole open outside, so they walked out; the arms had 0.3 per side of axial play
# in the cheeks. A through-axle is impossible: the curl rod's pin E sits on the MCP axis when straight, and the crank
# plates pass 0.4 inside the arms, so each side is held within its own arm + cheek:
#   - GRIP-0226 snap pin (replaces GRIP-0214): head D5 x 0.8 drawn 0.1 off the cheek's outer face (stops it going in),
#     shank D3.1 turning in the cheek, a small barb (0.25 catch per side, slot 0.8 to |y| 8.0) that snaps into a D3.9 counterbore in
#     the arm's inner face (stops it walking out). Its tip stays 0.1 inside the arm's inner face (crank plates 0.4 away).
#   - GRIP-0200 X3: that counterbore + a D5 x 0.15 thrust ring on each arm's outer face (axial play 0.3 -> 0.15 per side).
#   - GRIP-0203 fork: unchanged (the head bears on the cheek's outer face inside its r 3.2 round).
# Off in builds with another Kit (gen_v5m's HwKit replaces these pins with steel dowels).
MCP_X2 = True
MCP_HEAD = (5.0, 0.8)          # snap pin head: diameter, thickness
MCP_CB = (3.9, 1.2)            # arm counterbore (inner face): diameter, depth -> 0.6 of the D3.2 bore stays in the arm
MCP_BARB = (3.6, 3.0)          # barb shoulder / tip diameter: 0.25 catch per side over the D3.1 shank, 0.2 over the D3.2 bore
MCP_SLOT_END = 8.0             # slot root |y| (0.6 below the head face): flexing length 2.6 behind the shoulder, insertion
#                                strain ~ 3 d c / L^2 = 3 x 0.2 x 0.55 / 2.6^2 ~ 5 % (cad-checker 2026-12-09: a 1.8 slot gave ~13 %)
MCP_RING = (5.0, 0.15)         # thrust ring on the arm's outer face: diameter, height
if MCP_X2:
    PN_COMMON['pin_flex'] = 'GRIP-0226'


def mcp_x2(A):
    """MCP X2 applies to v5a / v5b's own Kit only (not to subclasses such as gen_v5m's HwKit)."""
    return MCP_X2 and type(A) is _KIT_V5
MCP_STOP = (-2.0, 90.0)
SWAY_STOP = (-20.0, 20.0)
CRANK_STOP = (-1.72, 59.47)    # crank range to first contact (verify_v5.py, joint.find_limits; PIP -2.0 .. 92.8:
#                                v3's spur / crease between middle and proximal), the same at MCP 0 and 89.5
LIMIT_MARGIN = 0.5
# ---- fork
CHK = c5.L_CHK                 # cheeks at the knuckle (6.5 .. 8.5)
CHK_R = c5.L_CHK_R             # 3.2: cheek round at the MCP = half height of the whole fork (its +Z face is the bed face)
FK_Y = 11.0                    # ribs / bridge out to here behind the knuckle
RIB_X0, RIB_IN_X0, RIB_IN_Y = 3.6, R + 0.5, 4.5    # inner ribs start behind the proximal's back face (x 8)
LOBE_X, LOBE_Z = (-1.5, 3.6), -7.2
BOSS_R = c5.L_LUG_R            # 2.7
STOP_A = M.PHI0 + MCP_STOP[1] + math.degrees(math.asin(f.PIN_R / M.R_L))   # lip face (deg from +X): lug pin shank lands on it
LIP_Y = 7.2
HEEL_X, HEEL_Y = (4.2, R), (5.9, W2)
# ---- v5b
XFB = 4.5                      # v5b frame front
HWB = 15.0                     # v5b frame half width
DRUM_D, BORE_D = 12.0, 12.3
FOOT_R = 6.5                   # disc in the knuckle shafts' arm layer (their print base)
FLANGE = (3.4, 4.4, 7.2)       # x0, x1, r
SQ, SQ_HOLE = 7.0, 7.1
LEVER_T, LEVER_L, LEVER_W, PAD_R, HUB_R = 4.0, 24.0, 8.0, 6.0, 7.0
LEVER_X = ((XB + 0.5, XB + 0.5 + LEVER_T), (XB + 0.5, XB + 0.5 + LEVER_T), (XB + 5.0, XB + 5.0 + LEVER_T))
LEVER_MID = (0.0, 180.0, 90.0)  # lever direction at the horn's mid stroke (deg from +Y toward +Z): K0 +Y, K1 -Y, curl up
BRAKE = dict(t=1.35, L=8.0, gap=0.6, slot=1.0, nose_r=1.6, squeeze=0.4)   # L 10 left 0.8 mm between a window and the bore below
ZTOP_B = ZM - 11.5             # v5b: the block in front of the tower is lower (the crank's B boss swings over it)

# ---- v5b X2 (2026-12-11). Building v5b the user hit two collisions: the curl horn pin head (GRIP-0215 K2) on the
# upper knuckle shaft's arm (GRIP-0222) / short rod (GRIP-0209), and the curl lever on the journal cap (GRIP-0204).
# A dense scan with play (tools/scan_v5.py) found the cause: the curl shaft GRIP-0223 could slide 5.0 mm toward the palm
# (its lever sat 5.0 behind the frame back, the flange stops only +0.1); the knuckle shafts' levers sit 0.5 behind it.
# User decisions (2026-12-11), v5b only (v5a unchanged):
#   1 curl lever GRIP-0236: a D14 hub sleeve over the drum reaching to 0.5 from the frame back -> curl shaft play
#     -0.5 / +0.1 like the knuckle shafts. GRIP-0224 stays for the two knuckle levers.
#   2 the knuckle shafts' arm layer 1.0 toward the palm (GRIP-0221 X2, GRIP-0222 X2); K0 / K1 pins and the rods' lower
#     eyes move with it. The rods GRIP-0208 / 0209 stay X1: their length is kept (M_B below) and the horns take up the
#     change (~0.3 deg); in the CAD the X1 rods are drawn at the old pose, exported, then moved onto the new one.
#   3 MCP pin GRIP-0237: solid D3.1, head D5 x 0.8, 2 flats, no slot / barb, glued (CA) in the proximal arm over its
#     whole grip; proximal GRIP-0238 = GRIP-0200 X3 without the snap counterbores; fork GRIP-0203 X2: cheek holes D3.3
#     (0.10 per side) + elephant-foot chamfers on its bed-face fit edges (journal, cheek inner faces).
#   4 no sway stop (README).
B_X2 = True
ARM_SHIFT_B = 1.0               # knuckle shafts' arm layer toward the palm (-X)
ARM_A = ARM
ARM_B = tuple(((a - ARM_SHIFT_B, b - ARM_SHIFT_B) if i < 2 else (a, b)) for i, (a, b) in enumerate(ARM_A)) if B_X2 else ARM_A
M_A = M


def _keep_lengths(Mx, lens):
    """Rod lengths fixed to `lens` (the printed rods), the straight-pose horn angles solved again as Lane.__init__ does."""
    Mx._len = list(lens)
    a = [0.0, 0.0, 0.0]
    for j in range(1, 16):
        u = 1 - j / 15
        for i in range(3):
            r = Mx._solve(i, Mx.target(i, 0.0, Mx.MID[1] * u, Mx.MID[2] * u), a[i])
            assert r is not None, (Mx.name, i, j)
            a[i] = r
    Mx._a0 = a
    return Mx


M_B = _keep_lengths(m5.Lane('V5B', [dict(y=6.2, z=-55.0, r=10.5, mid=180.0, xe=XE_K - ARM_SHIFT_B),
                                    dict(y=-6.2, z=-38.5, r=10.5, mid=0.0, xe=XE_K - ARM_SHIFT_B),
                                    dict(y=6.2, z=-22.0, r=6.5, mid=180.0, xe=-0.3)], Y_L=8.5, pitch=28.0, R_E=R_E),
                    M_A._len) if B_X2 else M_A
LEVER_A0 = list(M_A._a0)        # levers and the shafts' squares keep v5a's clocking: GRIP-0224 stays X1
CURL_HUB = dict(d=14.2, bore=12.4, gap=0.5)   # curl lever hub sleeve: OD (0.9 wall), bore over the D12 drum, gap to the frame back
MCP_GLUE_HOLE = 3.3             # v5b X2 fork cheek hole for the glued MCP pin (0.10 per side)
EF = 0.3                        # elephant-foot chamfer legs on bed-face fit edges (cad-print-kit; printer.json has no compensation)
# Fork X3 (user 2026-12-14: GRIP-0203 X2, printed 12-11 with the EF chamfers, "still needed filing" at the bed-side edge
# to fit the frame GRIP-0220). The journal sits 0.1 per side in the D8.2 bore; near the flat (the bed face) the round
# runs nearly upright, so a 0.3 chamfer only cleared the first layer: layers 2-3 kept 0.13-0.16 of horizontal gap to the
# bore, less than the first layers' squish. X3 narrows the first three layers instead: the chamfer runs from 0.6 in on
# the flat to the round 0.6 below the bed face (horizontal gap to the bore 0.76 / 0.58 / 0.37 at layers 1 / 2 / 3); the
# cheek inner faces (0.3 off the proximal arms) get 0.5 x 45 deg. Fit faces and every other number unchanged (fit kept).
FORK_X3 = True
EF_J = (0.6, 0.6) if FORK_X3 else (EF, None)   # journal bed-edge chamfer: in on the flat, down from the bed face
EF_CHK = 0.5 if FORK_X3 else EF                 # cheek inner faces' bed edge (45 deg)
SHAFT_PLAY = {'a': None, 'b': ((-0.5, 0.1), (-0.5, 0.1), (-0.5, 0.1))}   # axial play of each input (x): lever hub / flange


def model(key):
    """The analytic model a kit is built from (v5b X2: knuckle horn pins 1.0 toward the palm, rod lengths kept)."""
    return M_B if key == 'b' else M_A


def b_x2(A):
    return B_X2 and type(A) is _KIT_V5 and A.key == 'b'


def brake_numbers():
    """Leaf stiffness, shoe force and holding torque of one brake (PETG E 2100 MPa, mu 0.3: estimates).

    The shoe is drawn `squeeze` into the drum, but the drum has (BORE_D - DRUM_D) / 2 of play: the shoe first pushes
    it onto the far wall of the bore, so the leaf bends only squeeze - play (cad-checker 2026-12-06: 0.25, not 0.4).
    Friction acts at the shoe and at the far wall (reaction N there too): torque = mu N r x 2 = mu N D.
    Holding forces at the tip: the model's stall forces scaled by brake torque / stall torque (both linear in torque;
    flexion and sway are held by both knuckle brakes, curl by its own)."""
    w = XB - XFB
    k = 3 * 2100.0 * (w * BRAKE['t'] ** 3 / 12) / BRAKE['L'] ** 3
    defl = BRAKE['squeeze'] - (BORE_D - DRUM_D) / 2
    n = k * defl
    torque = 0.3 * n * DRUM_D
    rep = M.report()
    scale = torque / (m5.STALL * 1000.0)
    pick = lambda key: [round(v * scale, 1) for v in next(v for kk, v in rep.items() if kk.startswith(key))]
    return dict(k=k, deflection=defl, force=n, torque_nmm=torque, strain=1.5 * BRAKE['t'] * defl / BRAKE['L'] ** 2,
                pad_force=torque / LEVER_L,
                hold_flex=pick('tip force MCP'), hold_sway=pick('tip force sway'), hold_curl=pick('tip force curl'))


def wp(q):
    return (q[0], q[1], ZM + q[2])


def w2(p):
    return (p[0], ZM + p[1])


def rot2(p, a):
    cs, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (p[0] * cs - p[1] * sn, p[0] * sn + p[1] * cs)


def prism_xy(pts, z0, z1, op, body, name):
    """Profile in (x, y) extruded from z0 to z1."""
    c("sketch.create", plane="XY", offset=f"{fx(z0)} mm", name=f"{name}_sk")
    c("sketch.line", points=[[fx(x), fx(y)] for x, y in pts], closed=True)
    c("sketch.finish")
    c("solid.extrude", **f._op(dict(distance=f"{fx(z1 - z0)} mm", operation=op, name=name), op, body))


def polar(r, a):
    return (r * math.cos(math.radians(a)), ZM + r * math.sin(math.radians(a)))


def limits():
    """Joint limits: the drivers' contact ranges, the followers from the model at those ends + margin."""
    kmin, kmax = CRANK_STOP
    pip = (M.pip_of_k(kmin), M.pip_of_k(kmax))
    dip = (m5.dip_of_pip(pip[0]), m5.dip_of_pip(pip[1]))
    hs = [M.horns(s_, m_, k_) for s_ in (SWAY_STOP[0], 0, SWAY_STOP[1]) for m_ in (MCP_STOP[0], 0, 45, MCP_STOP[1])
          for k_ in (kmin, kmax / 2, kmax)]
    return dict(SWAY=SWAY_STOP, MCP=MCP_STOP, CRANK=CRANK_STOP,
                PIP=(pip[0] - LIMIT_MARGIN, pip[1] + LIMIT_MARGIN), DIP=(dip[0] - LIMIT_MARGIN, dip[1] + LIMIT_MARGIN),
                HORN=[(min(h[i] for h in hs) - 1.5, max(h[i] for h in hs) + 1.5) for i in range(3)])


# ---------------------------------------------------------------- finger
def middle(A, M1):
    """v3's middle for PIP 0 .. 90 with two dorsal ears for the curl link (M1). Prints on its palm (the ears stand
    2.8 past the back face), so the teardrops point +X."""
    n = A.new('middle', 'M')
    apex = (1, 0)
    g.phalanx_block(n, 1)
    g.knuckle_child3(n, f.ZJ[1], apex)
    g.knuckle_parent3_cuts(n, f.ZJ[2], apex)
    g.knuckle_child3_holes(n, f.ZJ[1], apex)
    a0, a1 = g.slot_range(g.Q['P1'][1], 1)
    g.arc_slot(n, g.PIP_W, g.Q['P1'][0], a0, a1, f"{n}_P1_slot")
    g.sweep_slots(n, 'middle', 'l2', ('P1', 'D1'), LB)
    rim = [(7.5 * math.cos(math.radians(a_)), f.ZJ[1] + 7.5 * math.sin(math.radians(a_))) for a_ in range(-85, -4, 10)]
    for s, yr in (("p", TG), ("n", (-TG[1], -TG[0]))):
        prism_xz(g.hull(g.circle(M1, 3.2) + rim), *yr, "join", n, f"{n}_ear_{s}")
        f.teardrop_y(PRESS, M1[0], M1[1], yr[0] - 0.2, yr[1] + 0.2, n, f"{n}_M1_press_{s}", apex=apex)
    return n


def proximal(A, LUG, Qw, M1):
    """Root = two arms (MCP pins, crank pivot Q, lugs) with the centre open for the crank; v3's PIP end.
    Prints on its palm."""
    n = A.new('proximal', 'P')
    apex = (1, 0)
    L_ARM, kmax = c5.L_ARM, CRANK_STOP[1]
    g.phalanx_block(n, 0)
    lug2 = (LUG[0][0], LUG[0][2])
    for s, sg in (("n", -1), ("p", 1)):
        yr = tuple(sorted((sg * L_ARM[0], sg * L_ARM[1])))
        prism_xz(g.hull(g.circle((0.0, ZM), c5.L_ARM_R) + g.circle(lug2, BOSS_R) + [(-R + 0.5, ZM + 0.3), (R - 3.0, ZM + 0.3)]),
                 *yr, "join", n, f"{n}_root_arm_{s}")
        yo = tuple(sorted((sg * L_ARM[1], sg * (W2 + 0.5))))
        box((-R - 1.5, R + 1.0), yo, (ZM - 0.5, ZM + 9.0), "cut", n, f"{n}_knuckle_relief_{s}")
        # through the arm layer too: a knuckle rod tilts 26 deg on its lug pin and its bar dips into that layer below
        # and in front of the lug. The boss stays joined to the arm along two 3.8 mm chords (behind and above it)
        ycut = tuple(sorted((sg * (L_ARM[0] - 0.2), sg * (W2 + 0.5))))
        box((-R - 1.5, lug2[0] + c5.L_NOTCH), ycut, (ZM - c5.L_ARM_R - 1.0, lug2[1] + c5.L_NOTCH), "cut", n, f"{n}_rod_room_{s}")
        cyl_y(2 * BOSS_R, lug2[0], lug2[1], *yr, "join", n, f"{n}_lug_boss_{s}")
        # extension stop: a heel behind the axis that lands flat on the fork cheek's top face at MCP_STOP[0]
        # The proximal prints on its palm: seen from the bed the heel hangs off the arm layer's side, so its underside
        # (toward -X) rises at 45 deg from the arm (x 1.1 at y 5.9) to the outer face (x 4.2 at y 9)
        h = lambda x: ZM + CHK_R + x * math.tan(math.radians(-MCP_STOP[0]))      # noqa: E731
        x0g = HEEL_X[0] - (HEEL_Y[1] - HEEL_Y[0])
        hp = [(x0g, sg * HEEL_Y[0]), (HEEL_X[1], sg * HEEL_Y[0]), (HEEL_X[1], sg * HEEL_Y[1]), (HEEL_X[0], sg * HEEL_Y[1])]
        prism_xy(hp if sg > 0 else hp[::-1], ZM + CHK_R - 0.3, ZM + 9.3, "join", n, f"{n}_heel_{s}")
        yw = tuple(sorted((sg * (L_ARM[1] + 0.02), sg * (W2 + 0.5))))
        prism_xz([(x0g - 0.5, ZM + CHK_R - 0.8), (R + 0.5, ZM + CHK_R - 0.8), (R + 0.5, h(R + 0.5)), (x0g - 0.5, h(x0g - 0.5))],
                 *yw, "cut", n, f"{n}_heel_face_{s}")
    yc = (-L_ARM[0] + 0.15, L_ARM[0] - 0.15)
    z_web = 6.4                                                 # the curl rod passes under the web at MCP 90
    box((-R - 1.0, R + 1.0), yc, (ZM - 1.0, ZM + z_web), "cut", n, f"{n}_crank_room")
    zb_top = max(M.b_pt(CRANK_STOP[0] + (kmax + 6.0 - CRANK_STOP[0]) * j / 20)[1] for j in range(21)) + 3.2 + 0.5       # B boss r 3.2
    box((M.Q[0] - 2.5 - c5.L_WEB_GAP, R + 1.0), yc, (ZM + z_web - 0.3, ZM + max(M.Q[1] + 3.0, zb_top)), "cut", n, f"{n}_crank_room_up")
    g.knuckle_parent3_cuts(n, f.ZJ[1], apex)
    prism_xz(f.sector(0, f.ZJ[1], 0, M.R_M + 3.2 + 0.5, -80.0, 3.0), -CK[0], CK[0], "cut", n, f"{n}_ear_pocket")
    f.teardrop_y(TURN, g.P1[0], g.P1[1], CK[0] - 0.5, W2 + 0.5, n, f"{n}_P1_turn", apex=apex)
    f.teardrop_y(PRESS, g.P1[0], g.P1[1], -W2 - 0.5, -CK[0] + 0.5, n, f"{n}_P1_press", apex=apex)
    g.sweep_slots(n, 'proximal', 'l2', ('P1', 'D1'), LB)
    ks = [CRANK_STOP[0] - 3.0 + (kmax + 6.0 - CRANK_STOP[0]) * i / 22 for i in range(23)]   # dorsal link channel: union
    for i in range(0, len(ks) - 1, 2):
        pts = []
        for k_ in ks[i:i + 3]:
            mp = M.m_pt(M.pip_of_k(min(max(k_, M._pk[0][0]), M._pk[-1][0])))
            for q_ in (w2(M.b_pt(k_)), (mp[0], ZM + mp[1])):
                pts += g.circle(q_, g.BOSS + g.SWEEP_CLR, 16)
        prism_xz(g.hull(pts), -CK[0] + 3.0, CK[0] - 3.0, "cut", n, f"{n}_dlink_sweep_{i // 2}")
    for s, sg in (("n", -1), ("p", 1)):                          # press holes, one arm at a time
        yr = tuple(sorted((sg * (L_ARM[0] - 0.3), sg * (L_ARM[1] + 0.3))))
        f.teardrop_y(PRESS, Qw[0], Qw[1], *yr, n, f"{n}_Q_press_{s}", apex=apex)
        if Q_ACCESS_X2:
            # X2 (user 2026-12-07, building v5b: "at step 2 there is no way to put the pins from the outside"): the
            # outer wall (|y| 6.5 .. 9) came down to z ZM + 9.0, 0.66 above the Q axis, so it covered the top 0.9 mm
            # of the pin's path. A clearance hole on the Q axis through the wall lets the pin go straight in.
            yo = tuple(sorted((sg * (L_ARM[1] - 0.05), sg * (W2 + 0.5))))
            f.teardrop_y(TURN, Qw[0], Qw[1], *yo, n, f"{n}_Q_access_{s}", apex=apex)
        f.teardrop_y(PRESS, lug2[0], lug2[1], *yr, n, f"{n}_lug_press_{s}", apex=apex)
        f.teardrop_y(PRESS, 0, ZM, *yr, n, f"{n}_stub_press_{s}", apex=apex)
    if mcp_x2(A):
        for s, sg in (("n", -1), ("p", 1)):
            ys = lambda a, b: tuple(sorted((sg * a, sg * b)))          # noqa: E731
            cyl_y(MCP_RING[0], 0, ZM, *ys(L_ARM[1] - 0.01, L_ARM[1] + MCP_RING[1]), "join", n, f"{n}_mcp_ring_{s}")
            f.teardrop_y(PRESS, 0, ZM, *ys(L_ARM[1] - 0.3, L_ARM[1] + MCP_RING[1] + 0.3), n, f"{n}_mcp_ring_bore_{s}", apex=apex)
            if not b_x2(A):             # v5b X2 (GRIP-0238): glued pins, the D3.2 bore runs through the whole arm
                f.teardrop_y(MCP_CB[0], 0, ZM, *ys(L_ARM[0] - 0.3, L_ARM[0] + MCP_CB[1]), n, f"{n}_mcp_snap_cb_{s}", apex=apex)
    return n


def mcp_snap_pin(A, inst, sg):
    """GRIP-0226: MCP snap pin on side sg (head outside the fork cheek, barb in the arm's counterbore)."""
    L_ARM = c5.L_ARM
    seat = CHK[1] + f.HEAD_GAP                       # head face, drawn 0.1 off the cheek's outer face
    step = L_ARM[0] + MCP_CB[1]                      # counterbore floor = the barb's catch face
    sh = step - f.BARB_UP                            # barb shoulder 0.2 past it (axial play of the snap)
    tip = L_ARM[0] + 0.1                             # tip 0.1 inside the arm's inner face
    lo, hi = sorted((sg * sh, sg * seat))
    n = c5.pin_y(A, 'pin_flex', inst, 0.0, ZM, lo, hi, head='hi' if sg > 0 else 'lo', hd_d=MCP_HEAD[0], hd_t=MCP_HEAD[1])
    c("solid.cone", diameter=f"{MCP_BARB[0]} mm", top_diameter=f"{MCP_BARB[1]} mm", height=f"{fx(sh - tip)} mm",
      base=[0.0, fx(sg * sh), fx(ZM)], axis=[0, -sg, 0], operation="join", targets=[n], name=f"{n}_barb")
    e = f.PIN_R - f.FLAT
    yb = sorted((sg * (tip - 0.5), sg * (sh + 0.01)))
    box((e, 3.0), yb, (ZM - 3.0, ZM + 3.0), "cut", n, f"{n}_barb_flat_p")
    box((-3.0, -e), yb, (ZM - 3.0, ZM + 3.0), "cut", n, f"{n}_barb_flat_n")
    box((-3.0, 3.0), sorted((sg * (tip - 0.5), sg * MCP_SLOT_END)), (ZM - f.SLOT_W / 2, ZM + f.SLOT_W / 2), "cut", n, f"{n}_slot")
    return n


def flat_edge_chamfers(n, x, z, y0, y1, tag):
    """Elephant-foot chamfers on a D3.1 two-flat pin along Y at (x, z): each flat may face the bed, so its two edges
    are cut back EF on the flat and EF along the round (the first layer's squish then stays inside the D3.1)."""
    e = f.PIN_R - f.FLAT
    a0 = math.atan2(math.sqrt(f.PIN_R ** 2 - e ** 2), e)               # flat edge, from +X
    a1 = a0 + EF / f.PIN_R
    zf = math.sqrt(f.PIN_R ** 2 - e ** 2) - EF
    pc = (f.PIN_R * math.cos(a1), f.PIN_R * math.sin(a1))
    for sx in (1, -1):
        for sz in (1, -1):
            pts = [(e, zf), pc, (pc[0], f.PIN_R + 0.5), (e + 0.5, f.PIN_R + 0.5), (e + 0.5, zf)]
            pts = [(x + sx * u, z + sz * v) for u, v in pts]
            prism_xz(pts if sx * sz > 0 else pts[::-1], y0, y1, "cut", n, f"{n}_ef_{tag}{'p' if sx > 0 else 'n'}{'u' if sz > 0 else 'd'}")


def mcp_glue_pin(A, inst, sg):
    """GRIP-0237 (v5b X2): MCP pin on side sg. Solid D3.1 with two flats, head D5 x 0.8 drawn 0.1 off the cheek's
    outer face, turning in the fork cheek's D3.3 hole, glued with CA in the proximal arm's D3.2 bore (arm 1.8 + thrust
    ring 0.15); its tip 0.05 inside the arm's inner face (the crank plates are 0.4 further in)."""
    L_ARM = c5.L_ARM
    seat = CHK[1] + f.HEAD_GAP
    tip = L_ARM[0] + 0.05
    lo, hi = sorted((sg * tip, sg * seat))
    n = c5.pin_y(A, 'pin_flex', inst, 0.0, ZM, lo, hi, head='hi' if sg > 0 else 'lo', hd_d=MCP_HEAD[0], hd_t=MCP_HEAD[1])
    flat_edge_chamfers(n, 0.0, ZM, lo if sg < 0 else lo - 0.5, hi + 0.5 if sg < 0 else hi, 'sh')    # shank only
    return n


def fork(A):
    """Sway fork. Bed face = its +Z face (z MCP + 3.2): cheeks, ribs, bridge and the journal's flat all lie on it."""
    n = A.new('fork', 'U')
    zr = (ZM - CHK_R, ZM + CHK_R)
    br = c5.L_BRIDGE
    box(br, (-FK_Y, FK_Y), zr, "new", n, f"{n}_bridge")
    strip = [(0.0, zr[0]), (br[0] + 0.3, zr[0]), (br[0] + 0.3, zr[1]), (0.0, zr[1])]
    for s, sg in (("n", -1), ("p", 1)):
        ys = lambda a, b: tuple(sorted((sg * a, sg * b)))          # noqa: E731
        prism_xz(g.hull(g.circle((0.0, ZM), CHK_R) + strip), *ys(*CHK), "join", n, f"{n}_cheek_{s}")
        box((RIB_X0, br[0] + 0.3), ys(CHK[1] - 0.3, FK_Y), zr, "join", n, f"{n}_rib_out_{s}")
        box((RIB_IN_X0, br[0] + 0.3), ys(RIB_IN_Y, CHK[0] + 0.3), zr, "join", n, f"{n}_rib_in_{s}")
        # flexion stop: a lobe under the axis in the cheek layer with a thin lip (y 6.5 .. 7.2, clear of the rod eye
        # that tilts above it) whose radial face meets the lug pin's shank, between arm and eye, at MCP_STOP[1].
        # Nothing of the fork is in the arm layer under the axis: the curl rod sweeps it when the finger sways
        box(LOBE_X, ys(*CHK), (ZM + LOBE_Z, ZM - CHK_R + 0.7), "join", n, f"{n}_lobe_{s}")
        zb = ZM + LOBE_Z
        lip = [polar(3.0, STOP_A), polar(-LOBE_Z / math.sin(math.radians(STOP_A - 180.0)), STOP_A), (LOBE_X[0] + 0.5, zb),
               (LOBE_X[0] + 0.5, polar(3.0, STOP_A)[1])]
        prism_xz(lip, *ys(CHK[0], LIP_Y), "join", n, f"{n}_stop_lip_{s}")
    cyl_x(c5.L_JOURNAL_D, 0, ZM, br[1] - 0.3, c5.L_CAP[1], "join", n, f"{n}_journal")
    for s, zz in (("top", (zr[1], ZM + 5.0)), ("bot", (ZM - 5.0, zr[0]))):
        box((br[1] + 0.01, c5.L_CAP[1] + 0.5), (-5.0, 5.0), zz, "cut", n, f"{n}_journal_flat_{s}")
    hole = MCP_GLUE_HOLE if b_x2(A) else TURN
    for s, sg in (("n", -1), ("p", 1)):
        f.teardrop_y(hole, 0, ZM, *sorted((sg * (CHK[0] - 0.3), sg * (CHK[1] + 0.3))), n, f"{n}_stub_turn_{s}", apex=(0, -1))
    if b_x2(A):
        # X2 elephant-foot chamfers on the bed face (z MCP + 3.2), user build 2026-12-09: the journal's first layer did
        # not go into the D8.2 sway bore. Journal: the flat's two edges, EF on the flat and EF along the round.
        rj = c5.L_JOURNAL_D / 2
        ye = math.sqrt(rj ** 2 - CHK_R ** 2)
        if FORK_X3:                 # X3: from EF_J[0] in on the flat to the round EF_J[1] below the bed face
            pc = (math.sqrt(rj ** 2 - (CHK_R - EF_J[1]) ** 2), CHK_R - EF_J[1])
        else:
            a1 = math.atan2(CHK_R, ye) - EF / rj
            pc = (rj * math.cos(a1), rj * math.sin(a1))
        for s, sg in (("n", -1), ("p", 1)):
            pts = [(ye - EF_J[0], CHK_R + 0.5), (ye - EF_J[0], CHK_R), pc, (rj + 0.5, pc[1]), (rj + 0.5, CHK_R + 0.5)]
            pts = [(sg * y, ZM + z) for y, z in pts]
            prism_yz(pts if sg > 0 else pts[::-1], br[1] + 0.01, c5.L_CAP[1] + 0.5, "cut", n, f"{n}_journal_ef_{s}")
            # cheek inner faces (0.3 from the proximal's arms): 45 deg, EF_CHK x EF_CHK, from the round to the inner rib
            e_ = EF_CHK
            pc2 = [(CHK[0] - 0.5, CHK_R - e_), (CHK[0], CHK_R - e_), (CHK[0] + e_, CHK_R), (CHK[0] + e_, CHK_R + 0.5), (CHK[0] - 0.5, CHK_R + 0.5)]
            pc2 = [(sg * y, ZM + z) for y, z in pc2]
            prism_yz(pc2 if sg > 0 else pc2[::-1], -0.5, RIB_IN_X0 - 0.1, "cut", n, f"{n}_cheek_ef_{s}")
    cp = A.new('cap', 'U')
    cyl_x(12.0, 0, ZM, *c5.L_CAP, "new", cp, f"{cp}_ring")
    cyl_x(c5.L_JOURNAL_D + 0.1, 0, ZM, c5.L_CAP[0] - 0.5, c5.L_CAP[1] + 0.5, "cut", cp, f"{cp}_press")
    return n


def pad_profile(sg):
    """Sway stop pad (y, z): its top face is the fork's underside at 20 deg."""
    s = math.radians(SWAY_STOP[1])
    pt = lambda y: (sg * (y * math.cos(s) - CHK_R * math.sin(s)), ZM - y * math.sin(s) - CHK_R * math.cos(s))   # noqa: E731
    a, b = pt(4.0), pt(FK_Y - 0.5)
    pts = [a, b, (b[0], ZTOP - 0.3), (a[0], ZTOP - 0.3)]
    return pts if sg > 0 else pts[::-1]


# ---------------------------------------------------------------- frames
def frame_common(n, x0, hw):
    c5.dovetail(n, sum(DT_LEN_X) / 2, DT_Z0)
    hwd = f.DT['dt_top'] / 2
    box(DT_LEN_X, (-hwd, hwd), (DT_Z0 + f.Z_HEAD - 0.3, ZBOT + 0.3), "join", n, "Floor")
    c("parameters.add", name="lane_pitch", expression=f"{fx(M.pitch)} mm", comment="finger pitch of a hand built from this lane (the tester dovetail is wider)")
    box((x0, XB), (-hw, hw), (ZBOT, ZTOP), "join", n, "Spine")
    box((c5.L_TOWER[0], XB), (-6.5, 6.5), (ZTOP - 0.3, ZM + 6.5), "join", n, "SwayTower")
    for s, sg in (("n", -1), ("p", 1)):
        prism_yz(pad_profile(sg), c5.L_BRIDGE[0] + 0.1, XB, "join", n, f"SwayStopPad_{s}")
    cyl_x(c5.L_JOURNAL_TURN, 0, ZM, c5.L_TOWER[0] - 4.5, XB + 0.5, "cut", n, "SwayBore")
    rl = c5.L_RELIEF
    cyl_x(c5.L_JOURNAL_TURN + 1.2, 0, ZM, *rl, "cut", n, "SwayBoreRelief")
    # the frame prints on its back: the relief's ceiling (its -X end) closes as a 45 deg cone
    c("solid.cone", diameter=f"{fx(c5.L_JOURNAL_TURN + 1.2)} mm", top_diameter=f"{fx(c5.L_JOURNAL_TURN)} mm", height="0.6 mm",
      base=[fx(rl[0] + 0.01), 0, fx(ZM)], axis=[-1, 0, 0], operation="cut", targets=[n], name="SwayBoreReliefCone")


def frame_a(A):
    n = A.new('frame', 'G', grounded=True)
    frame_common(n, XF, HW)
    for i, sv in enumerate(M.S):
        zc = (ZM + sv['z'] - 17.35 - f.SERVO_CLR, ZM + sv['z'] + 5.95 + f.SERVO_CLR)
        box((XS + 11.65 - 3.0, XS + 28.45 + f.SERVO_CLR), (sv['y'] - 6.05 - f.SERVO_CLR, sv['y'] + 6.05 + f.SERVO_CLR), zc,
            "cut", n, f"ServoPocket_{i}")
        for k, dz in (("lo", -19.95), ("hi", 8.55)):
            cyl_x(1.6, sv['y'], ZM + sv['z'] + dz, XF - 0.1, XF + 7.0, "cut", n, f"ServoTabPilot_{i}_{k}")
        # cable window through the 1.1 mm side wall at the pocket's deep end, full pocket length (the lead leaves an
        # SCS0009 at one end of the case bottom: which end, NEEDS CHECK); 45 deg roof (the frame prints on its back)
        sg = 1 if sv['y'] > 0 else -1
        z0, z1, xw = zc[0] + 2.0, zc[1] - 2.0, XS + 24.5
        ys_ = sorted((sv['y'] + sg * 5.5, sg * (HW + 1.0)))
        prism_xz([(XS + 28.45 + f.SERVO_CLR, z0), (XS + 28.45 + f.SERVO_CLR, z1), (xw, z1), (xw - (z1 - z0) / 2, (z0 + z1) / 2), (xw, z0)],
                 *ys_, "cut", n, f"ServoCableWindow_{i}")
    c("component.activate", component=0)
    for i, sv in enumerate(M.S):
        c("file.insert_step", path=STEP, name=SNAME[i])
        c("occurrence.move", occurrence=f"{SNAME[i]}:1", move_grounded=True,
          matrix=[[0, -1, 0, fx(XS + 27.0)], [-1, 0, 0, fx(sv['y'])], [0, 0, -1, fx(ZM + sv['z'] - 5.7)]])
    return n


def brake_geom(i):
    sv = M.S[i]
    cy, cz, s = sv['y'], ZM + sv['z'], (-1 if sv['y'] > 0 else 1)
    b = BRAKE
    yb1 = cy + s * (BORE_D / 2 + b['gap'])
    yb0 = yb1 + s * b['t']
    return dict(cy=cy, cz=cz, s=s, yb=tuple(sorted((yb0, yb1))), win=tuple(sorted((cy + s * 4.0, yb0 + s * b['slot']))),
                z=(cz - b['L'], cz + 2.5), nose=(cy + s * (DRUM_D / 2 - b['squeeze'] + b['nose_r']), cz))


def frame_b(A):
    n = A.new('frame', 'G', grounded=True)
    frame_common(n, XFB, HWB)
    box((XFB - 0.5, XF), (-HWB - 1, HWB + 1), (ZTOP_B, ZTOP + 1.0), "cut", n, "FrontTopStep")
    for i in range(3):
        q = brake_geom(i)
        box((XFB - 0.5, XB + 0.5), q['win'], (q['z'][0], q['z'][1] + BRAKE['slot']), "cut", n, f"BrakeWindow_{i}")
        cyl_x(BORE_D, q['cy'], q['cz'], XFB - 0.5, XB + 0.5, "cut", n, f"ShaftBore_{i}")
        box((XFB, XB), q['yb'], (q['z'][0] - 0.5, q['z'][1]), "join", n, f"BrakeLeaf_{i}")
        cyl_x(2 * BRAKE['nose_r'], *q['nose'], XFB, XB, "join", n, f"BrakeShoe_{i}")
        # the shoe's round stands out behind the leaf too: cut the slot again (the leaf needs it to give way)
        sl = (q['win'][0], q['yb'][0]) if q['s'] < 0 else (q['yb'][1], q['win'][1])
        box((XFB - 0.5, XB + 0.5), sl, (q['z'][0], q['z'][1] + BRAKE['slot']), "cut", n, f"BrakeSlot_{i}")
    return n


# ---------------------------------------------------------------- drives
def horn_a(A, i, K):
    """v5a: horn on the SCS0009 spline; in front of the spline top the bore narrows to an M2 clearance hole (the horn
    screw's head seats on the front face)."""
    sv, xa = M.S[i], ARM[i]
    axis = (sv['y'], ZM + sv['z'])
    x_front = XS - 1.2                         # 1.2 web under the screw head: M2 x 4 leaves 2.8 in the spline
    n = c5.horn_x(A, DRIVE[i], 'S', axis, (K[1], K[2]), xa, (xa[0], XS + 2.5))
    # horn_x bores D4.1 right through: close the front again and drill the screw hole
    cyl_x(5.0, *axis, x_front, XS + 0.3, "join", n, f"{n}_screw_web")
    cyl_x(4.1, *axis, XS - 0.05, XS + 0.6, "cut", n, f"{n}_spline_top")       # 0.05 over the spline's top face
    cyl_x(2.3, *axis, x_front - 0.5, XS + 0.5, "cut", n, f"{n}_screw_hole")
    c("solid.cone", diameter=f"{PRESS + 0.6} mm", top_diameter=f"{PRESS} mm", height="0.3 mm",
      base=[fx(xa[0] - 0.01), fx(K[1]), fx(K[2])], axis=[1, 0, 0], operation="cut", targets=[n], name=f"{n}_K_leadin")
    return n


_A0_LEVER = None                # v5b X2: the levers' clocking from LEVER_A0 (set by build)


def lever_dir(i):
    return LEVER_MID[i] - (_A0_LEVER or M._a0)[i]   # at the built (straight) pose; the CAD horn joint turns the same way


def square(axis, side, a):
    h = side / 2
    return [(axis[0] + p[0], axis[1] + p[1]) for p in (rot2(q, a) for q in ((-h, -h), (h, -h), (h, h), (-h, h)))]


def shaft_b(A, i, K):
    """v5b: the same horn arm on a D12 shaft that turns in the frame; flange against the frame front, square end
    behind the frame for the lever. Prints standing on the arm's front face."""
    sv, xa = M.S[i], ARM[i]
    axis = (sv['y'], ZM + sv['z'])
    lx = LEVER_X[i]
    n = A.new(DRIVE[i], 'S')
    prism_yz(g.hull(g.circle(axis, 4.2) + g.circle((K[1], K[2]), 2.6)), xa[0], xa[1], "new", n, f"{n}_arm")
    if xa[1] < FLANGE[0] - 0.5:                # knuckle shafts: hub, then a 45 deg cone under the flange
        cyl_x(8.4, *axis, xa[0], FLANGE[0], "join", n, f"{n}_hub")
        cyl_x(2 * FOOT_R, *axis, xa[0], xa[1], "join", n, f"{n}_foot")      # print base: the shaft stands 47 tall on this face
        c("solid.cone", diameter=f"{2 * FLANGE[2]} mm", top_diameter="8.4 mm", height=f"{fx(FLANGE[2] - 4.2)} mm",
          base=[fx(FLANGE[0] + 0.01), fx(axis[0]), fx(axis[1])], axis=[-1, 0, 0], operation="join", targets=[n], name=f"{n}_flange_cone")
        cyl_x(2 * FLANGE[2], *axis, FLANGE[0], FLANGE[1], "join", n, f"{n}_flange")
    else:                                      # curl shaft: the arm lies against the flange; a 45 deg cone carries the
        #                                        flange in print (a full disc in the arm layer met the leaning curl rod)
        cyl_x(8.4, *axis, xa[0], FLANGE[1], "join", n, f"{n}_hub")
        c("solid.cone", diameter=f"{2 * FLANGE[2]} mm", top_diameter=f"{fx(2 * (FLANGE[2] - (xa[1] - xa[0])))} mm",
          height=f"{fx(xa[1] - xa[0])} mm", base=[fx(xa[1] + 0.01), fx(axis[0]), fx(axis[1])], axis=[-1, 0, 0], operation="join",
          targets=[n], name=f"{n}_flange_cone")
        cyl_x(2 * FLANGE[2], *axis, xa[1], FLANGE[1], "join", n, f"{n}_flange")
    xd = lx[0] - 0.2                           # drum end = the lever's shoulder
    cyl_x(DRUM_D, *axis, FLANGE[1] - 0.3, xd - 1.0, "join", n, f"{n}_drum")
    c("solid.cone", diameter=f"{DRUM_D} mm", top_diameter=f"{DRUM_D - 2.0} mm", height="1 mm",
      base=[fx(xd - 1.01), fx(axis[0]), fx(axis[1])], axis=[1, 0, 0], operation="join", targets=[n], name=f"{n}_drum_leadin")
    prism_yz(square(axis, SQ, lever_dir(i)), xd - 0.3, lx[1], "join", n, f"{n}_square")
    cyl_x(PRESS, K[1], K[2], xa[0] - 0.5, xa[1] + 0.5, "cut", n, f"{n}_K_press")
    c("solid.cone", diameter=f"{PRESS + 0.6} mm", top_diameter=f"{PRESS} mm", height="0.3 mm",
      base=[fx(xa[0] - 0.01), fx(K[1]), fx(K[2])], axis=[1, 0, 0], operation="cut", targets=[n], name=f"{n}_K_leadin")
    # lever
    hub = i == 2 and b_x2(A)                   # v5b X2 curl lever GRIP-0236: hub sleeve forward to 0.5 off the frame
    lv = A.new('lever_curl' if hub else 'lever', f'V{i}')
    d = lever_dir(i)
    u = (math.cos(math.radians(d)), math.sin(math.radians(d)))
    tip = (axis[0] + LEVER_L * u[0], axis[1] + LEVER_L * u[1])
    prism_yz(g.stadium(axis, tip, LEVER_W), *lx, "new", lv, f"{lv}_arm")
    cyl_x(2 * HUB_R, *axis, *lx, "join", lv, f"{lv}_hub")
    cyl_x(2 * PAD_R, *tip, *lx, "join", lv, f"{lv}_pad")
    if hub:
        # the sleeve runs over the drum (same shaft: no relative motion) to CURL_HUB gap behind the frame back, so the
        # shaft can slide only that far toward the palm (the lever sits on the drum end, drawn 0.2 off it as before)
        cyl_x(CURL_HUB['d'], *axis, XB + CURL_HUB['gap'], lx[0] + 0.3, "join", lv, f"{lv}_sleeve")
        cyl_x(CURL_HUB['bore'], *axis, XB + CURL_HUB['gap'] - 0.5, lx[0], "cut", lv, f"{lv}_drum_bore")
    prism_yz(square(axis, SQ_HOLE, d), lx[0] - 0.5, lx[1] + 0.5, "cut", lv, f"{lv}_square_hole")
    return n


def rod_move(ka, kb, lug):
    """3x4 rigid move of an X1 knuckle rod drawn from ka to the lug onto kb (same length): turn its line onto the new
    one, then spin it about that line so its Y stays square to X (the horn pin's axis), the smallest such spin (as the
    CAD's perpendicular joint and kin_v5)."""
    import numpy as np
    a0, a1 = np.subtract(lug, ka), np.subtract(lug, kb)
    assert abs(np.linalg.norm(a0) - np.linalg.norm(a1)) < 1e-6, (np.linalg.norm(a0), np.linalg.norm(a1))

    def raxis(ax, th):
        ax = ax / np.linalg.norm(ax)
        K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        return np.eye(3) + math.sin(th) * K_ + (1 - math.cos(th)) * K_ @ K_
    v = np.cross(a0, a1)
    R0 = raxis(v, math.atan2(np.linalg.norm(v), float(np.dot(a0, a1)))) if np.linalg.norm(v) > 1e-12 else np.eye(3)
    y = R0 @ np.array([0.0, 1.0, 0.0])
    th = 0.0
    for _ in range(50):                         # Newton on (Raxis(a1, th) y)_x = 0 from 0
        fv = (raxis(a1, th) @ y)[0]
        df = ((raxis(a1, th + 1e-7) @ y)[0] - fv) / 1e-7
        th -= fv / df
    R = raxis(a1, th) @ R0
    assert abs((R @ np.array([0.0, 1.0, 0.0]))[0]) < 1e-9
    t = np.asarray(kb) - R @ np.asarray(ka)
    return [[round(float(R[r][k]), 12) for k in range(3)] + [round(float(t[r]), 12)] for r in range(3)]


def hourglass_y(n, p, yr, tag, tilt, d, ext=0.6):
    """As gen_v5_concepts.hourglass (ball end on a straight Y pin), with its own waist diameter d: a D3.1 pin tilted t
    fills 3.1 / cos t of the waist, so the D3.4 turning fit (0.15 per side) is down to 0.04 at 21.5 deg (C3: 0.044)."""
    half = (yr[1] - yr[0]) / 2
    dbase = d + 2 * (half + ext) * math.tan(math.radians(tilt))
    cyl_y(d, p[0], p[1], yr[0] - ext, yr[1] + ext, "cut", n, f"{n}_waist_{tag}")
    for sgn, yf in ((1, yr[0]), (-1, yr[1])):
        c("solid.cone", diameter=f"{fx(dbase)} mm", top_diameter=f"{fx(d)} mm", height=f"{fx(half + ext)} mm",
          base=[fx(p[0]), fx(yf - sgn * ext), fx(p[1])], axis=[0, sgn, 0], operation="cut", targets=[n],
          name=f"{n}_flare_{tag}{'n' if sgn > 0 else 'p'}")


def rod_knuckle(A, i, p0, p1, xr, yr):
    """Knuckle rod, ball end on the horn's X pin at p0 and on the lug's Y pin at p1 (as gen_v5_concepts.twist_rod_yz:
    it leans across the lane, upper bar on the eye's outer face). Made to print on its front face (x = xr[0]): lower
    eye, both bars and the squared front of the upper eye (a disc across the bar) all lie on that plane."""
    n = A.new(RODS[i], 'R')
    zt = ZM + c5.L_ROD_LOW_Z
    yz = lambda z: (p0[1] + (z - p0[2]) / (p1[2] - p0[2]) * (p1[1] - p0[1]), z)      # noqa: E731
    off = math.copysign((yr[1] - yr[0]) / 2 - W_UP / 2, p1[1])
    a_, b_ = yz(zt - 3.0), (p1[1], p1[2])
    prism_yz(g.stadium((a_[0] + off, a_[1]), (b_[0] + off, b_[1]), W_UP), xr[0], xr[0] + 2.2, "new", n, f"{n}_bar")
    prism_yz(g.stadium((p0[1], p0[2]), yz(zt), LEAN), xr[0], xr[1], "join", n, f"{n}_bar_low")
    cyl_y(2 * c5.L_EYE_R, p1[0], p1[2], *yr, "join", n, f"{n}_eye_up")
    # foot: only 2.4 wide (a full square's corners, 4.1 from the pin, hit the proximal 3.7 above the lug)
    box((xr[0], p1[0]), yr, (p1[2] - FOOT / 2, p1[2] + FOOT / 2), "join", n, f"{n}_eye_up_foot")
    cyl_x(2 * c5.L_EYE_RL, p0[1], p0[2], xr[0], xr[1], "join", n, f"{n}_eye_lo")
    hourglass_y(n, (p1[0], p1[2]), yr, "up", TILT_UP, WAIST)
    c5.hourglass_x(n, (p0[1], p0[2]), xr, "lo", c5.L_TILT_LO)
    return n


# ---------------------------------------------------------------- build
class Kit(f.Assy):
    def __init__(self, key):
        super().__init__(VDIRS[key], ASSYS[key], dict(PN_COMMON, **PN_V[key], **(PN_B_X2 if B_X2 and key == 'b' else {})))
        self.key = key
        self.early = set()      # part numbers exported before a move (finish() skips them)

    def rev(self, pn):
        return REV_KEEP.get(self.key, {}).get(pn) or f.REV(pn)

    def export_now(self, key, i):
        """Export a part where it was drawn, before it is moved onto its pose (the v5b X2 rods keep their X1 shape)."""
        p = self.pn[key]
        c("component.activate", component=0)
        c("component.metadata.set", component=self.cname(key, i), part_number=p,
          description=f.parts.register()[p]['Description'], revision=self.rev(p), bom_type="normal")
        for ext, cmd in (('step', 'file.export_step'), ('stl', 'file.export_stl'), ('3mf', 'file.export_3mf')):
            pr = dict(path=f"{self.vdir}/exports/{f.parts.export(p, self.rev(p), ext)}", bodies=[self.cname(key, i)])
            if ext != 'step':
                pr["quality"] = "fine"
            c(cmd, **pr)
        self.early.add(p)

    def finish(self):
        """f.Assy.finish with per-kit revisions and the early exports left out (same commands otherwise)."""
        for key, i in self.comps:
            p = self.pn[key]
            c("component.metadata.set", component=self.cname(key, i), part_number=p,
              description=f.parts.register()[p]['Description'], revision=self.rev(p), bom_type="normal")
        done = set(self.early)
        pref = EXPORT_INST if b_x2(self) else {}
        for key, i in sorted(self.comps, key=lambda ki: ki[1] != pref.get(ki[0])):     # stable: preferred instance first
            p = self.pn[key]
            if p in done:
                continue
            done.add(p)
            for ext, cmd in (('step', 'file.export_step'), ('stl', 'file.export_stl'), ('3mf', 'file.export_3mf')):
                pr = dict(path=f"{self.vdir}/exports/{f.parts.export(p, self.rev(p), ext)}", bodies=[self.cname(key, i)])
                if ext != 'step':
                    pr["quality"] = "fine"
                c(cmd, **pr)


_KIT_V5 = Kit      # v5a / v5b's own Kit, captured at import: gen_v5m patches the module's Kit, so `type(A) is Kit`
#                   would be true for its HwKit too (it leaked once, 2026-12-09)


def build(key):
    global M, ARM, _A0_LEVER
    A = Kit(key)
    if type(A) is _KIT_V5:          # gen_v5m patches M with its own model: leave it then
        M = model(key)
    ARM = ARM_B if b_x2(A) else ARM_A
    _A0_LEVER = LEVER_A0 if b_x2(A) else None
    g.A = A
    A.comps.clear()
    A.header()
    fl3.check()
    for name, expr, why in [
        ("press_hole", f"{PRESS} mm", "printed D3.1 pin pressed into a printed hole (CLAUDE.md: pin + 0.1, glue if loose)"),
        ("turn_hole", f"{TURN} mm", "printed D3.1 pin turning in a printed hole (0.15 per side)"),
        ("crank_arm_e", f"{R_E} mm", "bell crank arm to the curl rod pin E (C3: 6): sets the curl force"),
        ("lug_r", f"{M.R_L} mm", "lug pin radius from the flexion axis"),
        ("lug_y", f"{M.Y_L} mm", "lug pins / knuckle rod ball centres, +- from the centre plane"),
        ("ball_waist", f"{WAIST} mm", "hourglass waist of the rod eyes on the lug pins and on E: D3.1 pin tilted 21.5 deg + 0.08 per side"),
        ("mcp_stop_ext", f"{MCP_STOP[0]} deg", "extension stop: proximal heels on the fork cheeks"),
        ("mcp_stop_flex", f"{MCP_STOP[1]} deg", "flexion stop: lug pin shanks on the lips of the fork lobes"),
        ("sway_stop", f"{SWAY_STOP[1]} deg", "sway stop: the fork's underside on the frame pads"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why)
    if key == 'b':
        bn = brake_numbers()
        c("parameters.add", name="brake_squeeze", expression=f"{BRAKE['squeeze']} mm",
          comment=f"brake shoe drawn this far into the D12 drum (minus 0.15 bore play = {bn['deflection']:.2f} leaf bend): leaf {bn['k']:.0f} N/mm -> {bn['force']:.0f} N, ~{bn['torque_nmm']:.0f} N mm of hold (estimate)")
    K = [wp(M.horn_pin(i, 0.0)) for i in range(3)]
    LUG = [wp(M.lug(i)) for i in range(2)]
    Qw, E0, B0 = w2(M.Q), w2(M.e_pt(0)), w2(M.b_pt(0))
    M1 = (M.m_pt(0)[0], ZM + M.m_pt(0)[1])
    L_ARM, L_PLATE = c5.L_ARM, c5.L_PLATE
    (frame_a if key == 'a' else frame_b)(A)
    fork(A)
    proximal(A, LUG, Qw, M1)
    middle(A, M1)
    g.distal()
    g.bar('link2', 'L2', g.P1, g.D1, LB)
    for j, inst in ((1, 'PIP'), (2, 'DIP')):
        g.pin('pin_stub', f'{inst}p', 0.0, f.ZJ[j], TG[0], W2 - g.PIN_END)
        g.pin('pin_stub', f'{inst}n', 0.0, f.ZJ[j], -W2 + g.PIN_END, -TG[0])
    g.pin('pin_tongue', 'D1', g.D1[0], g.D1[1], -TG[1] + 0.05, TG[1] - 0.05)
    g.pin('pin_tongue', 'M1', M1[0], M1[1], -TG[1] + 0.05, TG[1] - 0.05)
    g.pin('pin_cheek', 'P1', g.P1[0], g.P1[1], -W2 + g.PIN_END, W2 - g.PIN_END)
    # ---- curl: crank plates on Q, rod on E (at the knuckle centre), dorsal link B -> M1
    for s, yr in (("p", L_PLATE), ("n", (-L_PLATE[1], -L_PLATE[0]))):
        ck = A.new(f'crank_{s}', 'C')
        prism_xz(g.hull(g.circle(Qw, 2.5) + g.circle(E0, 3.0) + g.circle(B0, 3.2)), *yr, "new", ck, f"{ck}_plate")
        box((E0[0] - 8.0, E0[0] + 1.5), (yr[0] - 0.5, yr[1] + 0.5), (E0[1] - 14.0, E0[1] - 3.7), "cut", ck, f"{ck}_rod_wedge")
        cyl_y(TURN, Qw[0], Qw[1], yr[0] - 0.5, yr[1] + 0.5, "cut", ck, f"{ck}_Q_turn")
        ycl = (c5.L_COLLAR, yr[0] + 0.3) if s == "p" else (yr[1] - 0.3, -c5.L_COLLAR)
        cyl_y(2 * 2.2, E0[0], E0[1], *ycl, "join", ck, f"{ck}_E_collar")
        if CRANK_X2 and s == "p":
            cyl_y(B_COLLAR_D, B0[0], B0[1], LA[1] + 0.15, yr[0] + 0.3, "join", ck, f"{ck}_B_collar")
        for t_, q_ in (("E", E0), ("B", B0)):
            cyl_y(PRESS, q_[0], q_[1], -L_PLATE[1] - 0.5, L_PLATE[1] + 0.5, "cut", ck, f"{ck}_{t_}_press")
    if CRANK_X2:
        c5.pin_y(A, 'pin_q', 'Q', Qw[0], Qw[1], -L_ARM[1] + 0.1, L_ARM[1] - 0.1)
    else:
        c5.pin_y(A, 'pin_q', 'Qp', Qw[0], Qw[1], L_PLATE[0] + 0.05, L_ARM[1] - 0.1)
        c5.pin_y(A, 'pin_q', 'Qn', Qw[0], Qw[1], -L_ARM[1] + 0.1, -L_PLATE[0] - 0.05)
    c5.pin_y(A, 'pin_eb', 'E', E0[0], E0[1], -L_PLATE[1] + 0.05, L_PLATE[1] - 0.05)
    c5.pin_y(A, 'pin_eb', 'B', B0[0], B0[1], -L_PLATE[1] + 0.05, L_PLATE[1] - 0.05)
    c5.flat_bar(A, 'link_dorsal', 'L1', B0, M1, LA, c5.C_DLINK_W)
    # ---- drives, rods, pins
    for i in range(3):
        xa = ARM[i]
        et, gap = (c5.EYE_T, c5.PIN_GAP) if i < 2 else (EYE_T_C, GAP_C)
        xe = (K[i][0] - et / 2, K[i][0] + et / 2)
        assert xe[1] <= xa[0] - gap + 1e-6, (i, xe, xa)
        (horn_a if key == 'a' else shaft_b)(A, i, K[i])
        if i < 2:
            sg = (-1, 1)[i]
            yr = tuple(sorted((sg * EYE[0], sg * EYE[1])))
            if b_x2(A):
                # X1 rod drawn where v5a's horn pin is, exported there, then moved onto v5b X2's pin (same length)
                ka = wp(M_A.horn_pin(i, 0.0))
                rd = rod_knuckle(A, i, ka, LUG[i], (ka[0] - et / 2, ka[0] + et / 2), yr)
                A.export_now(RODS[i], 'R')
                c("component.activate", component=0)
                c("occurrence.move", occurrence=f"{rd}:1", matrix=rod_move(ka, K[i], LUG[i]), tolerance=1e-6)
            else:
                rod_knuckle(A, i, K[i], LUG[i], xe, yr)
            ya, yb = sg * (L_ARM[0] + 0.1), sg * (EYE[1] + HGAP)
            c5.pin_y(A, 'pin_lug', f'L{i}', LUG[i][0], LUG[i][2], min(ya, yb), max(ya, yb), head='hi' if sg > 0 else 'lo',
                     hd_d=c5.L_HEAD[0], hd_t=c5.L_HEAD[1])
            if b_x2(A):
                mcp_glue_pin(A, 'np'[i], sg)
            elif mcp_x2(A):
                mcp_snap_pin(A, 'np'[i], sg)
            else:
                ya, yb = sg * (L_ARM[0] + 0.1), sg * (CHK[1] - 0.1)
                c5.pin_y(A, 'pin_flex', 'np'[i], 0.0, ZM, min(ya, yb), max(ya, yb))
        else:
            n = c5.twist_rod(A, RODS[i], 'R', K[i], (E0[0], 0.0, E0[1]), xe, c5.L_ROD3, c5.L_ROD3_W, c5.L_EYE_RL, 3.0,
                             TILT_LO_C, TILT_CURL)
            # bed face = the bar's -Y face: the lower eye (a disc across it) is squared down to that plane
            box(xe, (c5.L_ROD3[0], K[i][1]), (K[i][2] - FOOT / 2, K[i][2] + FOOT / 2), "join", n, f"{n}_eye_lo_foot")
            # the bar (2.4 in x) is as thin as the eye for 7 mm above it: at 15 deg of tilt it stays off the horn's
            # boss behind and the pin head in front
            for s_, xc in (("back", (xe[1], xe[1] + 1.5)), ("front", (xe[0] - 1.5, xe[0]))):
                box(xc, (c5.L_ROD3[0] - 4.0, K[i][1] + 4.0), (K[i][2] - 4.0, K[i][2] + 7.0), "cut", n, f"{n}_neck_{s_}")
            c5.hourglass_x(n, (K[i][1], K[i][2]), xe, "lo2", TILT_LO_C)
            hourglass_y(n, E0, c5.L_ROD3, "up2", TILT_CURL, WAIST)
        c5.pin_xh(A, 'pin_k', f'K{i}', K[i][1], K[i][2], xe[0] - gap, xa[1], head=c5.L_HEAD)
    # ---- joints
    c("component.activate", component=0)
    o = A.occ
    lim = limits()
    fr, fo, pr, ckn = o('frame', 'G'), o('fork', 'U'), o('proximal', 'P'), o('crank_n', 'C')
    c5.rev_x("SWAY", fr, fo, 0.0, ZM, limits=lim['SWAY'])
    f.rev_y("MCP", fo, pr, ZM, limits=lim['MCP'])
    f.rev_y("PIP", pr, o('middle', 'M'), f.ZJ[1], limits=lim['PIP'])
    f.rev_y("DIP", o('middle', 'M'), o('distal', 'D'), f.ZJ[2], limits=lim['DIP'])
    f.rev_y("P1", pr, o('link2', 'L2'), g.P1[1], x=g.P1[0])
    f.rev_y("D1", o('link2', 'L2'), o('distal', 'D'), g.D1[1], x=g.D1[0])
    f.rev_y("CRANK", pr, ckn, Qw[1], x=Qw[0], limits=lim['CRANK'])
    f.rev_y("Bd", ckn, o('link_dorsal', 'L1'), B0[1], x=B0[0])
    f.rev_y("M1", o('link_dorsal', 'L1'), o('middle', 'M'), M1[1], x=M1[0])
    for i, sv in enumerate(M.S):
        hn, rd = o(DRIVE[i], 'S'), o(RODS[i], 'R')
        c5.rev_x(f"HORN{i}", fr, hn, sv['y'], ZM + sv['z'], limits=lim['HORN'][i])
        c5.ball(f"K{i}", hn, rd, K[i])
        c5.nospin(f"K{i}_square", hn, rd, K[i])
        if i < 2:
            c5.ball(f"L{i}", rd, pr, LUG[i])
        else:
            c5.ball("E", rd, ckn, (E0[0], 0.0, E0[1]))
    rig = [(fo, o('cap', 'U')), (ckn, o('crank_p', 'C')), *([(pr, o('pin_q', 'Q'))] if CRANK_X2 else [(pr, o('pin_q', 'Qp')), (pr, o('pin_q', 'Qn'))]),
           (ckn, o('pin_eb', 'E')), (ckn, o('pin_eb', 'B')), (pr, o('pin_lug', 'L0')), (pr, o('pin_lug', 'L1')),
           (pr, o('pin_flex', 'n')), (pr, o('pin_flex', 'p')),
           (o('middle', 'M'), o('pin_stub', 'PIPp')), (o('middle', 'M'), o('pin_stub', 'PIPn')),
           (o('distal', 'D'), o('pin_stub', 'DIPp')), (o('distal', 'D'), o('pin_stub', 'DIPn')),
           (o('distal', 'D'), o('pin_tongue', 'D1')), (o('middle', 'M'), o('pin_tongue', 'M1')), (pr, o('pin_cheek', 'P1'))]
    rig += [(o(DRIVE[i], 'S'), o('pin_k', f'K{i}')) for i in range(3)]
    if key == 'b':
        rig += [(o(DRIVE[i], 'S'), o('lever_curl' if (i == 2 and b_x2(A)) else 'lever', f'V{i}')) for i in range(3)]
    for a_, b_ in rig:
        f.rigid(a_, b_)
    A.finish()
    kmax = CRANK_STOP[1]
    info = dict(inputs=("SWAY", "MCP", "CRANK"), input_limits=(lim['SWAY'], lim['MCP'], lim['CRANK']),
                horns=("HORN0", "HORN1", "HORN2"), horn_limits=lim['HORN'], limits=lim, kmax=kmax)
    return A, info


if __name__ == '__main__':
    for key in (sys.argv[1:] or ['a', 'b']):
        A, info = build(key)
        print(A.write(), len(f.cmds), 'steps', {k: v for k, v in info.items() if k != 'limits'})
    if not sys.argv[1:]:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in brake_numbers().items()})
        for k_, v_ in M.report().items():
            print('  ', k_, v_)
