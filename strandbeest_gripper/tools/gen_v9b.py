"""Generate v9b_so101-housing/cad/GRIP-9038_assy-strandbeest-so101-housing.json: the v9 four-bar gripper (GRIP-9026)
on a printed housing (GRIP-0313) that replaces the SO-101 gripper body (follower LIB-0005), so no part of the stock
gripper is needed except its STS3215 and the stock screws.

User request (2026-12-20): "Design an adapter for the latest strandbeest gripper so that it does not need a part of the
so-101 gripper." Decisions (AskUserQuestion, relayed by the coordinator): replace the gripper body; new v9b, same
mechanism (v9 parts by part number where they fit unchanged); housing in PETG. Later (same day): "Also make able to
attach to the gripper testing plate" and "Either directly or with a small adapter plate".

The mechanism and the gripper STS3215 are v9's, in v9's leg frame, unchanged (`gen_v9.py`: frame GRIP-0187 with its
tab, top plate, horn hub, gears, couplers, rockers, jaws, shafts, pins). Only the L bracket GRIP-0199 is gone: the
housing carries the frame tab directly. The servo sits exactly where v9 put it relative to the legs
(SERVO_IN_LEG == v9's LEG_FROM_FOLLOWER o SERVO_IN_FOLLOWER, asserted), so crank A1 stays on the horn axis.

Mount frame (M): the SO-101 wrist-roll horn, as `articulated_finger/tools/handv5.py`: origin on the roll axis at the
roll horn top (= the floor of the D20 x 1 recess), +Z along the roll axis into the gripper. Same axes as the stock
follower (LIB-0005 = M + (0, -0.22, 0.95)): the gripper servo axis along Y with its horn toward -Y, the jaws close along
X and point +Z. Leg -> M: X = -y + MA, Y = -z + MB, Z = x + MC (MA = YC: the clamp line on the roll axis in X).

Why this layout (my design choices, not user decisions):
- The housing prints support-free on its bulkhead front face (M -Y down = leg +z down): the bulkhead, the wing and the
  D-flat of the roll hub lie on one plane. The roll hub (r 12, the stock follower's size, the only material allowed
  below M z 5 by the wrist bracket's swept envelope) must not reach past that plane, so the roll axis sits 10.75
  behind the bulkhead front (MB). The gripping plane is then 28.8 mm beside the roll axis (in Y); the clamp line is
  centred on the roll axis in X (the closing direction, as the stock gripper).
- The gripper servo drops in from the rear (+Y, horn first through the bulkhead bore) between the two end walls and
  is held by 2 of the stock servo screws through the bulkhead into its far-end top-face holes (the stock body uses
  those 2 + 2 in the bottom face). Its near (horn) end is held through the horn -> hub -> A1 snap barb -> top plate
  -> frame chain once the module is on.
- The 4 roll-horn screws (stock, as LIB-0005: D3.2 x 4 floor, heads at M z 3.0) are reached from above: the 2 under
  the servo before the servo goes in, the 2 under the bulkhead through D6.5 access bores from its top face.
- The frame GRIP-0187 rests with its base on the bulkhead front (drawn 0.05) and is screwed through its v9 tab (2 x M3)
  to the housing wing; the hub's D4 shaft locates it on the horn axis (the tab holes have 0.2 play to self-align).
- The roll interface is the stock body's, so the housing also sits on the tester adapter GRIP-0002 (its boss in the
  recess, 4 x M3 x 8 into its inserts) with no extra part.

    python3 strandbeest_gripper/tools/gen_v9b.py          (from the repo root)
    tools/build.sh strandbeest_gripper/v9b_so101-housing
    python3 strandbeest_gripper/tools/verify_v9b.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v9 as g  # noqa: E402
import fourbar9 as fb  # noqa: E402

parts = g.parts
c, fx = g.c, g.fx
REV = g.REV

VDIR = 'strandbeest_gripper/v9b_so101-housing'
ASSY = 'GRIP-9038'
g.PN['housing'] = 'GRIP-0313'
PN = g.PN

# ---------------------------------------------------------------------------- frames
MA = g.YC                       # M x of leg y 0 is MA: the clamp line (leg y YC) on the roll axis in X
MB = -10.8                      # M y of leg z 0 (frame base back face); bulkhead front at leg z -0.05 = M y -10.75
MC = 23.45                      # M z of leg x 0 (the horn axis): servo underside (leg x -12.4) 0.05 over the floor top 11
LEG_FROM_MOUNT = [[0, 0, 1, -MC], [-1, 0, 0, MA], [0, -1, 0, MB]]
MOUNT_FROM_LEG = [[0, -1, 0, MA], [0, 0, -1, MB], [1, 0, 0, MC]]
SERVO_IN_LEG = [[0, -1, 0, 0.0], [1, 0, 0, -12.5], [0, 0, 1, -27.8]]   # LIB-0009 model -> leg (v9's placement)
_V9 = g.matmul34(g.LEG_FROM_FOLLOWER, g.SERVO_IN_FOLLOWER)
assert all(abs(_V9[i][k] - SERVO_IN_LEG[i][k]) < 1e-9 for i in range(3) for k in range(4)), _V9


def L(mx, my, mz):
    """mount point -> leg (world) point."""
    return (mz - MC, MA - mx, MB - my)


def M(p):
    """leg point -> mount point."""
    return (MA - p[1], MB - p[2], p[0] + MC)


# servo in M (LIB-0009 model: case x +-22.7, y +-12.4; top rails z 15.9, raised band z 17.0 (x < 1, sloping to 14.4 by x 2.75, |y| < 7),
# output end top 14.4, bottom rails -15.9, horn top 18.7, far-end top-face holes (-16.5, +-10.25))
SV_NEAR_X = M((0, 22.7 - 12.5, 0))[0]          # -32.16 (output end)
SV_FAR_X = M((0, -22.7 - 12.5, 0))[0]          # 13.24
SV_RAIL_Y = M((0, 0, 15.9 - 27.8))[1]          # 1.10 top-face rails (output face toward -Y)
SV_BAND_Y = M((0, 0, 17.0 - 27.8))[1]          # 0.00 raised band
SV_BOT_Z = MC - 12.4                           # 11.05
SV_TOP_Z = MC + 12.4                           # 35.85
SV_BAND_X0 = M((0, 3.0 - 12.5, 0))[0]          # -12.46: the band (and its slope down to servo x 2.75) runs from here to the far end
SV_BAND_Z = (MC - 7.0, MC + 7.0)
SV_SCREWS = [(M((0, -16.5 - 12.5, 0))[0], MC - sy) for sy in (10.25, -10.25)]   # (M x, M z): 7.04 / 13.20, 33.70
HORN_X, HORN_Z = M((0, 0, 0))[0], MC           # output axis in M: x -21.96, z 23.45

# ---------------------------------------------------------------------------- housing (M frame)
FRONT_Y = MB + 0.05             # -10.75 bulkhead front = print bed plane (frame base back face drawn 0.05 off)
BACK_Y = SV_RAIL_Y - 0.05       # 1.05 bulkhead back: servo top rails drawn 0.05 off (screws pull them on)
SV_CLEAR = 0.15                 # servo case ends in the end walls, per side (slides in from the rear)
NEAR_WALL = (-36.25, SV_NEAR_X - SV_CLEAR)      # 4 thick: keeps 2.3 outside the D24 hub bore
FAR_WALL = (SV_FAR_X + SV_CLEAR, 16.0)
FLOOR_Z = (5.0, SV_BOT_Z - 0.05)                # 5.0 .. 11.0: as LIB-0005's floor (5.95 .. 11.95 in its frame)
TOP_Z = 38.5                    # bulkhead / end walls top: 3 mm over the hub bore
REAR_Y = 34.7                   # floor ends under the servo's rear face (servo z -17.7); cable + rear boss stay open
HUB_R, HUB_Z = 12.0, (-1.0, 5.0)                # roll hub as LIB-0005: r 12, M z -1.0 .. 5.0 (follower -0.05 .. 5.95)
HUB_FLAT_Y = FRONT_Y            # D-flat on the bed plane (10.75 from the axis; recess wall 0.6 there)
RECESS_D, RECESS_H = 20.3, 1.0  # over the D20 roll horn (LIB-0005: 20.0) / the GRIP-0002 boss D19.6 x 0.9
ROLL_BC = 4.95                  # 4 x M3 at (+-4.95, +-4.95) = D14 at 45 deg (LIB-0005 model.faces, GRIP-0002 bc_half)
ROLL_SCREWS = [(sx * ROLL_BC, sy * ROLL_BC) for sx in (1, -1) for sy in (1, -1)]
ROLL_HOLE_D, ROLL_CB_D, ROLL_CB_Z = 3.4, 6.5, 3.0   # LIB-0005: D3.2 to z 3.95 (follower) = 3.0 (M), cbore D6
CENTRE_D, CENTRE_Z = 5.6, 9.0   # LIB-0005: D5.4 to follower z 9.95; the roll servo's centre screw head (LIB-0009: D~5.36, 0.5 over the horn) sits in it: 0.1 more per side
HORN_BORE_D = 24.0              # hub D23 turns in it (0.5 per side); the D20 servo horn passes it (servo in from the rear)
BAND_CLEAR = 0.15
SV_SCREW_D, SV_SCREW_CB, SV_SCREW_WALL = 2.2, 4.4, 2.2   # stock servo screws: LIB-0005 has D2 through 2.2 + D4 cbore
WING_X = (-50.89, NEAR_WALL[0] + 0.3)           # behind the frame tab (leg x +-9.5, y 20.93 .. 28.93)
WING_Y = (FRONT_Y, FRONT_Y + 6.0)               # 6 thick: tab 4 + wing 6 + nut 2.4 -> M3 x 14
WING_Z = (11.95, 34.95)
TAB_SCREWS_M = [(M((0, p[1], 0))[0], M((p[0], 0, 0))[2]) for p in g.TAB_SCREWS]   # (M x, M z)
GUSSET_T = 2.0


def mbox(name, x0, x1, y0, y1, z0, z1, op, body):
    g.box(name, z0 - MC, z1 - MC, MA - x1, MA - x0, MB - y1, MB - y0, op, body)


def mcyl_z(d, x, y, z0, z1, op, body, name):
    """cylinder along M z (= leg +x)."""
    p = L(x, y, z0)
    c("solid.cylinder", **g._ops(dict(diameter=d if isinstance(d, str) else f"{fx(d)} mm", height=f"{fx(z1 - z0)} mm",
                                      base=[fx(p[0]), fx(p[1]), fx(p[2])], axis=[1, 0, 0], operation=op, name=name), op, body))


def mcyl_y(d, x, z, y0, y1, op, body, name):
    """cylinder along M y (= leg -z): base at the M y1 end, axis leg +z."""
    p = L(x, y1, z)
    c("solid.cylinder", **g._ops(dict(diameter=d if isinstance(d, str) else f"{fx(d)} mm", height=f"{fx(y1 - y0)} mm",
                                      base=[fx(p[0]), fx(p[1]), fx(p[2])], axis=[0, 0, 1], operation=op, name=name), op, body))


def mpoly_z(name, pts_m, z0, z1, op, body):
    """polygon in the M x-y plane extruded along M z (YZ sketch: u = leg y, v = leg z, extrude leg +x)."""
    c("sketch.create", plane="YZ", offset=f"{fx(z0 - MC)} mm", name=f"{name}_sk")
    c("sketch.line", points=[[fx(MA - x), fx(MB - y)] for x, y in pts_m], closed=True)
    c("sketch.finish")
    c("solid.extrude", **g._ops(dict(distance=f"{fx(z1 - z0)} mm", operation=op, name=name), op, body))


def hub_outline(n=72):
    """roll hub r 12 about the roll axis, clipped at the bed plane (D-flat)."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        out.append((HUB_R * math.cos(a), max(HUB_FLAT_Y, HUB_R * math.sin(a))))
    pts = []
    for p in out:                    # drop repeated points on the flat
        if not pts or abs(p[0] - pts[-1][0]) > 1e-6 or abs(p[1] - pts[-1][1]) > 1e-6:
            pts.append(p)
    return pts


def housing():
    name = g.cname('housing', 'H')
    g.new_component(name)
    g.COMPS.append(('housing', 'H'))
    nx0 = NEAR_WALL[0]
    # bulkhead (servo top face <-> frame base), floor, end walls, tab wing, wing gussets, roll hub
    mbox("hs_bulkhead", nx0, FAR_WALL[1], FRONT_Y, BACK_Y, FLOOR_Z[0], TOP_Z, "new", name)
    mbox("hs_floor", nx0, FAR_WALL[1], BACK_Y - 0.3, REAR_Y, FLOOR_Z[0], FLOOR_Z[1], "join", name)
    mbox("hs_wall_near", nx0, NEAR_WALL[1], BACK_Y - 0.3, REAR_Y, FLOOR_Z[0] + 0.3, TOP_Z, "join", name)
    mbox("hs_wall_far", FAR_WALL[0], FAR_WALL[1], BACK_Y - 0.3, REAR_Y, FLOOR_Z[0] + 0.3, TOP_Z, "join", name)
    mbox("hs_wing", WING_X[0], WING_X[1], WING_Y[0], WING_Y[1], WING_Z[0], WING_Z[1], "join", name)
    for k, (z0, z1) in enumerate(((WING_Z[0], WING_Z[0] + GUSSET_T), (WING_Z[1] - GUSSET_T, WING_Z[1]))):
        tri = [(nx0 + 0.3, WING_Y[1] - 0.3), (WING_X[0] + 4.0, WING_Y[1] - 0.3), (nx0 + 0.3, REAR_Y - 6.0)]
        mpoly_z(f"hs_gusset_{k}", tri, z0, z1, "join", name)
    mpoly_z("hs_roll_hub", hub_outline(), HUB_Z[0], HUB_Z[1] + 0.3, "join", name)
    # cuts (after every join)
    mcyl_y("horn_bore", HORN_X, HORN_Z, FRONT_Y - 0.5, BACK_Y + 0.5, "cut", name, "hs_horn_bore")
    mbox("hs_band_relief", SV_BAND_X0 - BAND_CLEAR - 0.35, SV_FAR_X + 0.1, SV_BAND_Y - BAND_CLEAR, BACK_Y + 0.5,
         SV_BAND_Z[0] - BAND_CLEAR - 0.35, SV_BAND_Z[1] + BAND_CLEAR + 0.35, "cut", name)
    for k, (x, z) in enumerate(SV_SCREWS):
        mcyl_y("sv_screw_d", x, z, BACK_Y - SV_SCREW_WALL, BACK_Y + 0.5, "cut", name, f"hs_servo_screw_{k}")
        mcyl_y("sv_screw_cb", x, z, FRONT_Y - 0.5, BACK_Y - SV_SCREW_WALL, "cut", name, f"hs_servo_screw_cb_{k}")
    mcyl_z("recess_d", 0.0, 0.0, HUB_Z[0] - 0.5, HUB_Z[0] + RECESS_H, "cut", name, "hs_roll_recess")
    mcyl_z(f"{CENTRE_D} mm", 0.0, 0.0, HUB_Z[0] - 0.5, CENTRE_Z, "cut", name, "hs_roll_centre")
    for k, (x, y) in enumerate(ROLL_SCREWS):
        mcyl_z("roll_hole_d", x, y, HUB_Z[0] - 0.5, ROLL_CB_Z + 0.3, "cut", name, f"hs_roll_hole_{k}")
        top = TOP_Z + 0.5 if y < 0 else FLOOR_Z[1] + 0.5          # under the bulkhead: access bore to its top face
        mcyl_z("roll_cb_d", x, y, ROLL_CB_Z, top, "cut", name, f"hs_roll_cb_{k}")
    for k, (x, z) in enumerate(TAB_SCREWS_M):
        mcyl_y("screw_d", x, z, WING_Y[0] - 0.5, WING_Y[1] + 0.5, "cut", name, f"hs_tab_screw_{k}")
        p = L(x, WING_Y[0], z)       # bed-side lead-in (elephant foot)
        c("solid.cone", diameter=f"screw_d + 0.62 mm", top_diameter="screw_d", height="0.31 mm",
          base=[fx(p[0]), fx(p[1]), fx(p[2] + 0.01)], axis=[0, 0, -1], operation="cut", targets=[name],
          name=f"hs_tab_screw_leadin_{k}")
    # label on the top face (prints on a side)
    lx = HORN_X
    c("sketch.create", plane="YZ", offset=f"{fx(TOP_Z - MC - 0.6)} mm", name="hs_label_sk")
    c("sketch.text", text="V9B", at=[fx(MA - lx), fx(MB - (FRONT_Y + BACK_Y) / 2)], height=4.0, angle=0.0, align="center",
      font="Liberation Sans", bold=True)
    c("sketch.finish")
    c("solid.extrude", distance="0.7 mm", operation="cut", targets=[name], name="hs_label")
    g.ATTACH.append((g.occ('frame', 'F'), g.occ('housing', 'H')))


SERVO = ("lib/sts3215/LIB-0009_servo-sts3215.step", "LIB-0009_servo-sts3215")


def servo():
    c("component.activate", component=0)
    c("file.insert_step", path=SERVO[0], name=SERVO[1])
    c("occurrence.move", occurrence=f"{SERVO[1]}:1", move_grounded=True, matrix=SERVO_IN_LEG)


def joints():
    """gen_v9.joints() with the follower left out."""
    c("component.activate", component=0)
    fr = g.occ('frame', 'F')
    g.rev("O_A1", fr, g.occ('hub', 'A1'), g.JP['A1']['O'], g.Z_GEAR)
    g.ATTACH.append((g.occ('hub', 'A1'), g.occ(('crank', 'A1'), 'A1')))
    for leg in g.LEGS:
        j = g.JP[leg]
        cr, co, ro = g.occ(('crank', leg), leg), g.occ('coupler', leg), g.occ('rocker', leg)
        if leg != 'A1':
            g.rev(f"O_{leg}", fr, cr, j['O'], g.Z_GEAR)
        g.rev(f"J1_{leg}", cr, co, j['J1'], g.Z_L1)
        g.rev(f"B_{leg}", co, ro, j['B'], g.Z_L2)
        g.rev(f"Q_{leg}", fr, ro, j['Q'], g.Z_L2)
    for f in (1, 2):
        g.rev(f"X_{f}", fr, g.occ('idler', f'X{f}'), g.XC[f], g.Z_GEAR)
        ja = g.occ('jaw', f'F{f}')
        g.rev(f"PA_{f}", g.occ('coupler', f'A{f}'), ja, g.JP[f'A{f}']['P'], g.Z_L2)
        p = g.JP[f'B{f}']['P']
        c("joint.as_built", type="pin_slot", a=ja, b=g.occ('coupler', f'B{f}'),
          at={"point": [fx(p[0]), fx(p[1]), g.Z_L2], "z": [0, 0, 1], "x": [1, 0, 0]}, name=f"PB_{f}")
    for a, b, ra, rb in (("O_A1", "X_1", g.RC, g.RX), ("X_1", "O_B1", g.RX, g.RC), ("X_1", "X_2", g.RX, g.RX),
                         ("X_2", "O_A2", g.RX, g.RC), ("X_2", "O_B2", g.RX, g.RC)):
        c("joint.gear", a=a, b=b, ra=ra, rb=rb)
    for a, b in g.ATTACH:
        c("joint.as_built", type="rigid", a=a, b=b, name=f"fix_{b.split(':')[0]}")
    c("joint.as_built", type="rigid", a=fr, b=f"{SERVO[1]}:1", name=f"fix_{SERVO[1]}")


def build():
    g.cmds.clear()
    g.ATTACH.clear()
    g.COMPS.clear()
    c("document.metadata.set", values={"part_number": ASSY, "description": parts.register()[ASSY]['Description'],
                                       "revision": REV(ASSY), "project": "strandbeest_gripper"})
    for name, expr, why in [
        ("pin_clear", f"{g.CLEAR} mm", "printed pin in printed hole, play per side (user rule 0.10-0.15)"),
        ("pin_d", "3.4 mm", "hole for the D3 printed pins"),
        ("ppin_d", "pin_d - 2 * pin_clear", "printed pin shank"),
        ("press_d", "ppin_d + 0.1 mm", "coupler bore for the B / P press pins (v8 X3: drawn 0.05 per side loose, prints tight)"),
        ("ppin_head_d", "5.5 mm", "printed pin head"),
        ("head_d", "6.5 mm", "counterbore for a pin head or barb"),
        ("barb_d", "4.0 mm", "snap barb: 0.3 mm catch per side over the D3.4 hole"),
        ("barb_tip_d", "2.8 mm", "barb lead-in"),
        ("snap_slot", f"{g.SLOT_W} mm", "slot that lets the two prongs close"),
        ("shaft_d", f"{g.SHAFT_D} mm", "D4 crank shaft, turns in the base and the top plate"),
        ("shaft_bore", "shaft_d + 2 * pin_clear", "round bearing hole for the crank shaft"),
        ("journal_d", f"{g.JOURNAL_D} mm", "Q column journal the rocker turns on"),
        ("journal_bore", "journal_d + 2 * pin_clear", "rocker eye bore"),
        ("post_d", f"{g.POST_D} mm", "Q column post (frame) and stub (top plate)"),
        ("o_stub_d", f"{g.O_STUB_D} mm", "top-plate stub over the eccentric boss: second bearing of the crank shaft"),
        ("ring_bore", f"{fx(2 * g.RING_BORE_R)} mm", "coupler ring on the eccentric boss, 0.15 mm per side"),
        ("xpost_d", f"{g.XPOST_D} mm", "solid frame post the idler turns on (v8b)"),
        ("xpost_bore", "xpost_d + 2 * pin_clear", "idler bore on the post, 0.15 mm per side"),
        ("xcap_d", f"{g.XCAP_D} mm", "cap-pin head, rests on the post top and covers the idler bore"),
        ("xcap_bore", "xcap_d + 0.6 mm", "counterbore in the idler top for the cap head"),
        ("hub_d", f"{g.HUB_D} mm", "horn hub: D20 horn + 4 M3 counterbores on a D14 circle need >= 22.4"),
        ("hub_bore", "hub_d + 2 * pin_clear", "frame bearing for the horn hub, 0.15 mm per side"),
        ("screw_d", f"{g.SCREW_D} mm", "M3 clearance"),
        # v9b housing
        ("horn_bore", f"{HORN_BORE_D} mm", "housing bulkhead bore: the D23 horn hub turns in it with 0.5 per side; the D20 servo horn passes it"),
        ("recess_d", f"{RECESS_D} mm", "roll hub recess over the D20 wrist-roll horn / the GRIP-0002 D19.6 boss (LIB-0005: 20.0)"),
        ("roll_hole_d", f"{ROLL_HOLE_D} mm", "4 x M3 to the wrist-roll horn (stock screws) or into GRIP-0002's inserts (M3 x 8); LIB-0005: 3.2"),
        ("roll_cb_d", f"{ROLL_CB_D} mm", "counterbore / access bore for the M3 socket heads (D5.5); LIB-0005: 6.0"),
        ("sv_screw_d", f"{SV_SCREW_D} mm", "stock servo screw (M2 self-tapping) through 2.2 of bulkhead as LIB-0005 (D2.0 there)"),
        ("sv_screw_cb", f"{SV_SCREW_CB} mm", "counterbore for the stock servo screw head (LIB-0005: 4.0)"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why)
    g.frame()
    housing()
    g.plate()
    g.hub()
    for leg in g.LEGS:
        g.crank(leg)
    for f in (1, 2):
        g.idler(f)
    for leg in g.LEGS:
        g.coupler(leg)
        g.rocker(leg)
    for f in (1, 2):
        g.jaw(f)
    for leg in g.LEGS:
        if leg != 'A1':
            g.shaft(leg)
    g.pins()
    servo()
    joints()
    for key, i in g.COMPS:
        p = PN[key]
        c("component.metadata.set", component=g.cname(key, i), part_number=p,
          description=parts.register()[p]['Description'], revision=REV(p), bom_type="normal")
    done = set()
    for key, i in g.COMPS:
        p = PN[key]
        if p in done:
            continue
        done.add(p)
        for ext, cmd in (('step', 'file.export_step'), ('stl', 'file.export_stl'), ('3mf', 'file.export_3mf')):
            pr = dict(path=f"{VDIR}/exports/{parts.export(p, REV(p), ext)}", bodies=[g.cname(key, i)])
            if ext != 'step':
                pr["quality"] = "fine"
            c(cmd, **pr)
    return g.cmds


def write():
    for sub in ('cad', 'exports', 'docs'):
        os.makedirs(os.path.join(VDIR, sub), exist_ok=True)
    out = f"{VDIR}/cad/{parts.fname(ASSY)}.json"
    with open(out, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in g.cmds) + '\n]\n')
    return out


def summary():
    jt = g.JP['B1']['P'][0] + g.L_FREE + g.JAW_W / 2
    return dict(grip_plane_M_y=round(MB - (g.Z_L2 + g.JAW_H / 2), 2), clamp_line_M_x=round(MA - g.YC, 3),
                horn_axis_M=(round(HORN_X, 2), round(HORN_Z, 2)), jaw_tip_M_z=round(jt + MC, 1),
                servo_screws_M=[(round(x, 2), round(z, 2)) for x, z in SV_SCREWS],
                tab_screws_M=[(round(x, 2), round(z, 2)) for x, z in TAB_SCREWS_M],
                servo_M=dict(x=(round(SV_NEAR_X, 2), round(SV_FAR_X, 2)), rail_y=round(SV_RAIL_Y, 2), z=(SV_BOT_Z, SV_TOP_Z)))


if __name__ == '__main__':
    fb.check()
    build()
    out = write()
    print(f"v9b: {out} {len(g.cmds)} steps", summary())
