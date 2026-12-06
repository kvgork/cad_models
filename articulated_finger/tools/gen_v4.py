"""Generate the v4 wave fingers: v3's inner-link finger plus a side-to-side (wave) joint, three ways.

User 2026-11-29: "make a version which can wave the finger side to side. Focus on the mechanism for now";
"make a sub version for all three"; "+-20 deg, own hand lever"; then "I want to print all three and try them".
v4a and v4c are print kits (part numbers, exports); every curl part is v3's (same part numbers, built by gen_v3's
own functions). v4b is still the mechanism study (see build_b) until its redesign.

    python3 articulated_finger/tools/gen_v4.py [a|b|c ...]      -> v4<x>_*/cad/<ASSY>_assy-finger-wave-*.json
    python3 articulated_finger/tools/verify_v4.py [a|b|c ...]   (builds the .sc, exports, checks)

Frame as v3 (finger up +Z, curls toward the palm -X, joint axes along Y). The wave axis runs along X (palm to
back) through y = 0; +WAVE turns +Z toward +Y.

  v4a  yoke under the knuckle: the whole v3 base above the dovetail (cheeks, B0, servo cradle, horn) tilts on an
       X axis at z 46.5 (between the servo top and the MCP): a palm stub axle in a narrow frame post, and a rear
       axle behind the horn pad (the curl drive fills the centre layers behind the knuckle: horn pad r <= 25, rod,
       the proximal's lever r <= 15.8, so no axle on y = 0 fits there). The yoke reaches the rear bearing with a
       tail in the -Y cheek layer and beyond (outside every link), and a rear leg that stands on the print bed.
       The leg's foot swings in a window of the frame whose ends are the +-20 deg stops.
  v4c  turntable: the whole v3 base, its plinth grown down to z 3, tilts on a low X axle through the plinth
       (z 7). Its two bottom corners are the stops: they meet the frame (dovetail head top / a raised pad) at
       exactly -20 / +20 deg.
  v4b  2-axis knuckle (mechanism study, being redesigned): only a knuckle block tilts at z 46.5; horn and servo
       stay on the fixed base, so the rod crosses the wave joint with ball ends.
Hand lever (v4a, v4c): a handle up from the cradle top on the -Y side (push it sideways); 33 / 73 mm above the axle.

Printing (user rule: no supports): yoke and carrier print bottom down (their tail / handle rise from the bed or
on 45 deg undersides); frames print dovetail down, with every part past the dovetail head on 45 deg undersides
that start 0.2 above the tester rails; axles lie on a flat. Axle holes are horizontal teardrops (apex up, cut
off flat at the circle top so the walls above stay thick).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finger_common as f  # noqa: E402
import fingerlinks as fl  # noqa: E402
import fingerlinks3 as fl3  # noqa: E402
import gen_v3 as g  # noqa: E402
g.CHEEK_P_X2 = False      # v4 frames / knuckle keep v3 base X1's +Y cheek (their own X revisions fix their regions)
from finger_common import c, box, prism_yz, prism_xz, fx, parts  # noqa: E402

VARIANTS = {
    'a': dict(vdir='articulated_finger/v4a_wave-yoke', assy='GRIP-9023', z_w=46.5,
              pn={'yoke': 'GRIP-0173', 'frame': 'GRIP-0174', 'axle_palm': 'GRIP-0175', 'axle_rear': 'GRIP-0176'}),
    'b': dict(vdir='articulated_finger/v4b_wave-knuckle', assy='GRIP-9024', z_w=46.5,
              pn={'frame': 'GRIP-0180', 'knuckle': 'GRIP-0181', 'proximal': 'GRIP-0182', 'rod': 'GRIP-0183',
                  'horn': 'GRIP-0184', 'lever': 'GRIP-0185', 'pin_horn': 'GRIP-0186', 'axle_palm': 'GRIP-0175',
                  'axle_rear': 'GRIP-0176'}),
    'c': dict(vdir='articulated_finger/v4c_wave-turntable', assy='GRIP-9025', z_w=7.0,
              pn={'carrier': 'GRIP-0177', 'frame': 'GRIP-0178', 'axle_low': 'GRIP-0179'}),
}
SHARED = ('proximal', 'middle', 'distal', 'link1', 'link2', 'rod', 'horn', 'dummy',
          'pin_stub', 'pin_tongue', 'pin_cheek', 'pin_horn')          # v3's parts, unchanged
WAVE = 20.0                 # +- wave range (deg), user 2026-11-29
AXLE_D = 4.0                # wave axles: printed D4 pins with two flats (normals +-Y; print lying on one)
AXLE_TURN = 4.3             # turning hole (0.15 per side)
AXLE_PRESS = 4.1            # press hole in the frame (CLAUDE.md: draw pin + 0.1; holes print small; glue if loose)
CLR = 0.4                   # moving part to fixed part, everywhere else
W2 = f.W / 2
TX = f.TOWER_X              # yoke / carrier half length in X (10)
CK = g.CK
Z_CUT = 10.05               # the v3 base is cut here (above the dovetail head top, z 10): the dovetail goes to the frame
Y_LO = g.CASE_BOT - f.SERVO_CLR - 2.0                    # -31.56: the v3 base's back wall (behind the servo)
Z_CRADLE = f.ZS + f.CASE['tab_z1'] + 2.0                 # 47.05: cradle top
PAD_X = fl.SERVO[0] + g.PAD_R + g.PAD_D / 2              # 25: horn pad reach behind the base
HANDLE = dict(x=4.0, y=5.0, top=80.0, cap=7.0)           # cradle-top hand lever: half width x, thickness y, top, cap
DT_HW = f.DT['dt_top'] / 2

# v4a
REAR = (PAD_X + 1.5, PAD_X + 6.0)        # rear leg / boss on the yoke (x 26.5 .. 31), behind the horn pad
LEG_Y = 4.5                              # leg / boss half width
TOWER = (REAR[1] + 0.3, REAR[1] + 6.0)   # rear tower on the frame (x 31.3 .. 37: 5.7 of press length)
TAIL_Y = (-18.0, -CK[0])                 # tail: -Y cheek layer and beyond (the tongues end at -5.65)
PALM_POST = (-16.0, -TX - CLR)           # palm post on the frame (5.6 of press length)
POST_HW = 3.5                            # narrow, so the flexed proximal, tilted, passes beside it
AXLE_TOP = 4.0                           # posts / bosses reach this far above the axle (walls over the hole 1.85+)
RA_TOP = 9.0                             # frame rear arm top (under the tail and the horn pad)
SB_TOP = 17.0                            # stop block top (the leg's foot swings in its window)
SB_Y = 19.7                              # stop block half width
WIN_STEP = 1.0                           # window = union of hulls at 1 deg steps (one hull bulges past the stops)

# v4c
Z_BOT_C = 3.0                            # carrier plinth grown down to here
Y_CH_C = -18.3                           # -Y bottom edge chamfered 45 deg from here (the swinging corner stays high)


class V4Assy(f.Assy):
    """Assembly with part numbers per variant; `alias` maps gen_v3's keys (e.g. 'base') to this variant's part,
    `ground` names the grounded part."""

    def __init__(self, v):
        pn = {k: g.PN[k] for k in SHARED}
        pn.update(v['pn'])
        super().__init__(v['vdir'], v['assy'], pn)
        self.alias, self.ground = {}, None

    def key(self, k):
        return self.alias.get(k, k)

    def cname(self, k, i):
        return f"{parts.fname(self.pn[self.key(k)])}_{i}"

    def new(self, k, i, grounded=False):
        k = self.key(k)
        c("component.activate", component=0)
        c("component.create", name=self.cname(k, i), activate=True, grounded=(k == self.ground))
        self.comps.append((k, i))
        return self.cname(k, i)

    def finish(self):
        self.alias = {}
        super().finish()


# ---------------------------------------------------------------- geometry helpers
def rot_w(y, z, z_w, w):
    """(y, z) turned by wave angle w (deg) about the X axis through (0, z_w): +w turns +Z toward +Y."""
    a = math.radians(w)
    dz = z - z_w
    return (y * math.cos(a) + dz * math.sin(a), z_w - y * math.sin(a) + dz * math.cos(a))


def swept_zmin(corners, z_w, rng=WAVE + 1.0):
    return min(rot_w(y, z, z_w, w / 2)[1] for y, z in corners for w in range(int(-2 * rng), int(2 * rng) + 1))


def cyl_x(d, y, z, x0, x1, op, body, name):
    c("solid.cylinder", **f._op(dict(diameter=f"{fx(d)} mm", height=f"{fx(x1 - x0)} mm", base=[fx(x0), fx(y), fx(z)],
                                     axis=[1, 0, 0], operation=op, name=name), op, body))


def teardrop_x(d, y, z, x0, x1, body, name):
    """Horizontal hole along X, 45 deg teardrop up (+Z), cut off flat at the circle top (z + d/2)."""
    cyl_x(d, y, z, x0, x1, "cut", body, name)
    r = d / 2
    s = r / math.sqrt(2)
    w = r * (math.sqrt(2) - 1)
    prism_yz([(y - s, z + s), (y - w, z + r), (y + w, z + r), (y + s, z + s), (y, z)], x0, x1, "cut", body, f"{name}_tear")


def hull2(pts):
    return fl._hull([(round(a, 4), round(b, 4)) for a, b in pts])


def rev_x(name, a, b, z, limits=None):
    """Revolute about -X through (0, 0, z): +angle turns +Z toward +Y (wave)."""
    kw = {"limits": [[round(limits[0], 2), round(limits[1], 2)]]} if limits else {}
    c("joint.as_built", type="revolute", a=a, b=b, at={"point": [0, 0, fx(z)], "z": [-1, 0, 0], "x": [0, 0, 1]},
      name=name, **kw)


def ball(name, a, b, p):
    c("joint.as_built", type="ball", a=a, b=b, at={"point": [fx(p[0]), fx(p[1]), fx(p[2])]}, name=name)


def axle(A, key, z, x0, x1, y=0.0):
    """Printed D4 axle along X with two flats (normals +-Y, 0.25 deep): prints lying on one."""
    n = A.new(key, 'W')
    cyl_x(AXLE_D, y, z, x0, x1, "new", n, f"{n}_shank")
    e = AXLE_D / 2 - f.FLAT
    box((x0 - 0.5, x1 + 0.5), (y + e, y + 3), (z - 3, z + 3), "cut", n, f"{n}_flat_p")
    box((x0 - 0.5, x1 + 0.5), (y - 3, y - e), (z - 3, z + 3), "cut", n, f"{n}_flat_n")
    return n


def frame_dovetail(body, z_h, dt_y):
    """GRIP-0002 dovetail (same numbers, f.DT) with its head top at z_h, centred at dt_y; x -dt_len/2 .. dt_len/2."""
    d = f.DT
    z0 = z_h - f.Z_HEAD
    pts = [(dt_y - d['dt_bot'] / 2, z0), (dt_y + d['dt_bot'] / 2, z0), (dt_y + d['dt_top'] / 2, z0 + d['dt_h']),
           (dt_y + d['dt_top'] / 2, z_h), (dt_y - d['dt_top'] / 2, z_h), (dt_y - d['dt_top'] / 2, z0 + d['dt_h'])]
    prism_yz(pts, -d['dt_len'] / 2, d['dt_len'] / 2, "new", body, "FrameDovetail")   # own names: 0.55 refuses a second "Dovetail" (v3 base)


def frame_undersides(body, z_h, dt_y, x_end=True, sides=(-1, 1), tag="Frame", no_cut=()):
    """Past the dovetail head (beyond x = +dt_len/2, and beyond its side faces) nothing may hang flat: cut what lies
    under the 45 deg planes that start 0.2 above the tester rails at the head edges, and fill under the head-top
    level up those planes (the v3 base's HeadFillet45)."""
    zr = z_h - f.Z_HEAD + f.RAIL_TOP
    big = 80.0
    if x_end:
        x1 = f.DT['dt_len'] / 2
        prism_xz([(x1, zr), (x1 + big, zr + big), (x1 + big, zr)], -big, big, "cut", body, f"{tag}Underside45_x")
    for s in sides:
        yh = dt_y + s * DT_HW
        nm = 'p' if s > 0 else 'n'
        if s not in no_cut:   # no_cut: sides where nothing hangs past the head (0.55 warns on a cut that removes nothing)
            prism_yz([(yh, zr), (yh + s * big, zr + big), (yh + s * big, zr)], -big, big, "cut", body, f"{tag}Underside45_{nm}")
        prism_yz([(yh - s * 0.3, zr - 0.3), (yh + s * (z_h - zr), z_h), (yh - s * 0.3, z_h)],
                 -f.DT['dt_len'] / 2, f.DT['dt_len'] / 2, "join", body, f"{tag}HeadFillet45_{nm}")


def windows(rect, z_w, step=WIN_STEP):
    """Union of hulls of the (y, z) rectangle `rect` turned over -WAVE .. +WAVE in `step` deg steps."""
    n = int(round(2 * WAVE / step))
    ws = [-WAVE + 2 * WAVE * k / n for k in range(n + 1)]
    return [hull2([rot_w(yy, zz, z_w, w) for w in (a, b) for yy, zz in rect]) for a, b in zip(ws, ws[1:])]


def cradle_handle(body, x_c=0.0):
    """Hand lever up from the cradle top at the -Y back wall, with a T cap (45 deg undersides) to push sideways."""
    hx, hy, top, cap = HANDLE['x'], HANDLE['y'], HANDLE['top'], HANDLE['cap']
    ys = (Y_LO, Y_LO + hy)
    box((x_c - hx, x_c + hx), ys, (Z_CRADLE - 0.3, top - cap + 0.3), "join", body, "Handle")
    prism_xz([(x_c - hx, top - cap), (x_c + hx, top - cap), (x_c + hx + 3, top - cap + 3), (x_c + hx + 3, top),
              (x_c - hx - 3, top), (x_c - hx - 3, top - cap + 3)], *ys, "join", body, "HandleCap")


# ---------------------------------------------------------------- curl parts (v3)
ROD_TILT = 21.0            # v4b rod bores flare to this tilt (the model needs 17.5 at H, 16.2 at L) (hourglass bore on a straight pin = a printed ball joint)


def curl_parts(A):
    g.proximal()
    g.middle()
    g.distal()
    g.horn()
    g.bar('link1', 'L1', g.B0, g.M1, g.LA)
    g.bar('link2', 'L2', g.P1, g.D1, g.LB)
    g.bar('rod', 'R', g.H0, g.LW, g.LB)
    g.dummy()
    c("component.activate", component=0)
    c("occurrence.move", occurrence=A.occ('dummy', 'X'), move_grounded=True,
      matrix=[[1, 0, 0, -60.0], [0, 1, 0, 0], [0, 0, 1, 0]])          # into the cradle (v3 parks it +60 X)
    for j, inst in enumerate(('MCP', 'PIP', 'DIP')):
        z = f.ZJ[j]
        g.pin('pin_stub', f'{inst}p', 0.0, z, g.TG[0], W2 - g.PIN_END)
        g.pin('pin_stub', f'{inst}n', 0.0, z, -W2 + g.PIN_END, -g.TG[0])
    for inst, p in (('M1', g.M1), ('D1', g.D1), ('L', g.LW)):
        g.pin('pin_tongue', inst, p[0], p[1], -g.TG[1] + 0.05, g.TG[1] - 0.05)
    for inst, p in (('B0', g.B0), ('P1', g.P1)):
        g.pin('pin_cheek', inst, p[0], p[1], -W2 + g.PIN_END, W2 - g.PIN_END)
    g.pin('pin_horn', 'H', g.H0[0], g.H0[1], g.LA[0], g.LB[1] + f.HEAD_GAP, head=g.H_HEAD)


def base_corners(z_bot):
    """(y, z) bottom corners of the v3 base footprint (conservative: the real corners are chamfered)."""
    return [(Y_LO, z_bot), (W2, z_bot)]


def finger_joints(A, carrier, curl_base, rod_balls=False, lim=None, horn_stop=None):
    """v3's joints; MCP and B0 on `carrier` (moves with the wave), the horn on `curl_base`."""
    o = A.occ
    lim = lim or g.finger_limits()
    f.rev_y("MCP", carrier, o('proximal', 'P'), f.ZJ[0], limits=lim[0])
    f.rev_y("PIP", o('proximal', 'P'), o('middle', 'M'), f.ZJ[1], limits=lim[1])
    f.rev_y("DIP", o('middle', 'M'), o('distal', 'D'), f.ZJ[2], limits=lim[2])
    f.rev_y("HORN", curl_base, o('horn', 'S'), g.SV[1], x=g.SV[0], limits=horn_stop or g.HORN_STOP)
    yb = sum(ROD_C) / 2
    if rod_balls:
        ball("H", o('horn', 'S'), o('rod', 'R'), (g.H0[0], yb, g.H0[1]))
        ball("L", o('rod', 'R'), o('proximal', 'P'), (g.LW[0], yb, g.LW[1]))
    else:
        f.rev_y("H", o('horn', 'S'), o('rod', 'R'), g.H0[1], x=g.H0[0])
        f.rev_y("L", o('rod', 'R'), o('proximal', 'P'), g.LW[1], x=g.LW[0])
    f.rev_y("B0", carrier, o('link1', 'L1'), g.B0[1], x=g.B0[0])
    f.rev_y("M1", o('link1', 'L1'), o('middle', 'M'), g.M1[1], x=g.M1[0])
    f.rev_y("P1", o('proximal', 'P'), o('link2', 'L2'), g.P1[1], x=g.P1[0])
    f.rev_y("D1", o('link2', 'L2'), o('distal', 'D'), g.D1[1], x=g.D1[0])
    rig = [(o('proximal', 'P'), o('pin_stub', 'MCPp')), (o('proximal', 'P'), o('pin_stub', 'MCPn')),
           (o('middle', 'M'), o('pin_stub', 'PIPp')), (o('middle', 'M'), o('pin_stub', 'PIPn')),
           (o('distal', 'D'), o('pin_stub', 'DIPp')), (o('distal', 'D'), o('pin_stub', 'DIPn')),
           (o('middle', 'M'), o('pin_tongue', 'M1')), (o('distal', 'D'), o('pin_tongue', 'D1')),
           (o('proximal', 'P'), o('pin_tongue', 'L')), (carrier, o('pin_cheek', 'B0')),
           (o('proximal', 'P'), o('pin_cheek', 'P1')), (o('horn', 'S'), o('pin_horn', 'H')),
           (curl_base, o('dummy', 'X'))]
    for a, bb in rig:
        f.rigid(a, bb)


# ---------------------------------------------------------------- v4a: yoke
def tail_z0(z_w):
    """Lowest tail bottom (at the yoke's back face) whose swept corners clear the frame's rear arm by CLR."""
    z = RA_TOP
    while swept_zmin([(TAIL_Y[0], z), (TAIL_Y[1], z)], z_w) < RA_TOP + CLR:
        z += 0.05
    return round(z, 2)


def leg_rect(z_w):
    """The leg's (y, z) section that swings in the frame's stop window: sides exact (they meet the window ends at
    +-WAVE: the stop), foot CLR lower, top above the stop block."""
    return [(-LEG_Y, Z_CUT - CLR), (LEG_Y, Z_CUT - CLR), (LEG_Y, SB_TOP + 15.0), (-LEG_Y, SB_TOP + 15.0)]


def build_a(A, v):
    z_w = v['z_w']
    A.alias = {'base': 'yoke'}
    A.ground = 'frame'
    g.base()
    y = A.cname('base', 'F')
    box((-40, 60), (-60, 60), (-30, Z_CUT), "cut", y, "CutDovetail")
    zt = tail_z0(z_w)
    top = z_w + AXLE_TOP
    # tail: -Y cheek layer and beyond, from the back face (cradle / -Y back post) out to the rear leg; 45 deg underside
    prism_xz([(TX - 0.3, zt), (REAR[1], zt + REAR[1] - TX + 0.3), (REAR[1], top), (TX - 0.3, top)], *TAIL_Y, "join", y,
             "Tail")
    zb = zt + REAR[0] - TX + 0.3
    box(REAR, (TAIL_Y[1] - 0.3, -LEG_Y + 0.3), (zb, top), "join", y, "TailBridge")
    box(REAR, (-LEG_Y, LEG_Y), (Z_CUT, top), "join", y, "RearLeg")            # stands on the bed
    cradle_handle(y)
    teardrop_x(AXLE_TURN, 0, z_w, -TX - 0.5, -f.POST_X0 + 0.5, y, "PalmAxleTurn")
    teardrop_x(AXLE_TURN, 0, z_w, REAR[0] - 0.5, REAR[1] + 0.5, y, "RearAxleTurn")
    # frame
    z_h = round(swept_zmin(base_corners(Z_CUT), z_w) - CLR, 2)
    fr = A.new('frame', 'G')
    frame_dovetail(fr, z_h, 0.0)
    box(PALM_POST, (-POST_HW, POST_HW), (z_h - 0.3, top), "join", fr, "PalmPost")
    # rear deck as wide as the stop block, from over the head back: every part past the head then starts its 45 deg
    # underside at the head edge (a stop block whose wings began at x 26.1 hung in air: Bambu "floating cantilever")
    box((TX + CLR, TOWER[1]), (-SB_Y, SB_Y), (z_h - 0.3, RA_TOP), "join", fr, "RearDeck")
    box((REAR[0] - 0.4, TOWER[0] + 0.3), (-SB_Y, SB_Y), (z_h - 0.3, SB_TOP), "join", fr, "StopBlock")
    box(TOWER, (-6.0, 6.0), (z_h - 0.3, top), "join", fr, "RearTower")
    frame_undersides(fr, z_h, 0.0)
    for i, w_ in enumerate(windows(leg_rect(z_w), z_w)):
        prism_yz(w_, REAR[0] - 0.9, TOWER[0], "cut", fr, f"LegWindow{i}")
    teardrop_x(AXLE_PRESS, 0, z_w, PALM_POST[0] - 0.5, PALM_POST[1] + 0.01, fr, "PalmAxlePress")    # last
    teardrop_x(AXLE_PRESS, 0, z_w, TOWER[0] - 0.01, TOWER[1] + 0.5, fr, "RearAxlePress")
    curl_parts(A)
    axle(A, 'axle_palm', z_w, PALM_POST[0] + 0.1, -f.POST_X0 - 0.1)
    axle(A, 'axle_rear', z_w, REAR[0] + 0.1, TOWER[1] - 0.1)
    c("component.activate", component=0)
    o = A.occ
    rev_x("WAVE", o('frame', 'G'), o('base', 'F'), z_w, limits=(-WAVE, WAVE))
    finger_joints(A, o('base', 'F'), o('base', 'F'))
    f.rigid(o('frame', 'G'), o('axle_palm', 'W'))
    f.rigid(o('frame', 'G'), o('axle_rear', 'W'))
    lift = 10.0 - (z_h - f.Z_HEAD) - f.Z_HEAD
    return dict(z_head_top=z_h, tail_z0=zt, finger_raised=round(lift, 2))


# ---------------------------------------------------------------- v4c: turntable
def c_contacts(z_w):
    """The carrier's two bottom corners at the stops: -Y corner at -WAVE, +Y corner at +WAVE -> (y, z) world."""
    return rot_w(Y_CH_C, Z_BOT_C, z_w, -WAVE), rot_w(W2, Z_BOT_C, z_w, WAVE)


def build_c(A, v):
    z_w = v['z_w']
    A.alias = {'base': 'carrier'}
    A.ground = 'frame'
    g.base()
    ca = A.cname('base', 'F')
    box((-40, 60), (-60, 60), (-30, Z_CUT), "cut", ca, "CutDovetail")
    box((-TX, TX), (Y_LO, W2), (Z_BOT_C, Z_CUT + 0.3), "join", ca, "PlinthDown")
    # -Y bottom edge at 45 deg from y Y_CH_C (stays under the servo pocket, z >= 16.65 there)
    prism_yz([(Y_CH_C, Z_BOT_C - 1), (Y_CH_C, Z_BOT_C), (Y_LO - 1, Z_BOT_C + Y_CH_C - Y_LO + 1), (Y_LO - 1, Z_BOT_C - 1)],
             -TX - 1, TX + 1, "cut", ca, "BottomChamfer_n")
    cradle_handle(ca)
    teardrop_x(AXLE_TURN, 0, z_w, -TX - 0.5, TX + 0.5, ca, "AxleTurn")
    # frame: the -Y corner lands on the head top at -WAVE, the +Y corner on a raised pad at +WAVE
    (yn, zn), (yp, zp) = c_contacts(z_w)
    z_h = round(zn, 3)
    dt_y = round((yn + yp) / 2, 2)
    fr = A.new('frame', 'G')
    frame_dovetail(fr, z_h, dt_y)
    box((-TX + 0.5, TX - 0.5), (yp - 2.5, dt_y + DT_HW), (z_h - 0.3, round(zp, 3)), "join", fr, "StopPad_p")
    lug_x = (TX + CLR, TX + CLR + 5.0)
    for s, xr in (("palm", (-lug_x[1], -lug_x[0])), ("back", lug_x)):
        box(xr, (-5.0, 5.0), (z_h - 0.3, z_w + AXLE_TOP), "join", fr, f"Lug_{s}")
    teardrop_x(AXLE_PRESS, 0, z_w, -lug_x[1] - 0.5, lug_x[1] + 0.5, fr, "AxlePress")       # last
    curl_parts(A)
    axle(A, 'axle_low', z_w, -lug_x[1] + 0.1, lug_x[1] - 0.1)
    c("component.activate", component=0)
    o = A.occ
    rev_x("WAVE", o('frame', 'G'), o('base', 'F'), z_w, limits=(-WAVE, WAVE))
    finger_joints(A, o('base', 'F'), o('base', 'F'))
    f.rigid(o('frame', 'G'), o('axle_low', 'W'))
    lift = 10.0 - (z_h - f.Z_HEAD) - f.Z_HEAD
    return dict(z_head_top=z_h, dt_y=dt_y, stop_n=(round(yn, 2), round(zn, 2)), stop_p=(round(yp, 2), round(zp, 2)),
                finger_raised=round(lift, 2))


# ---------------------------------------------------------------- v4b: 2-axis knuckle
# Only a knuckle block (MCP cheeks, B0, extension stop) tilts on the wave axis (z 46.5); servo, dummy and horn stay
# on the fixed frame, so the rod crosses the wave joint. The redesign (user 2026-11-29: "redesign for full +-20"):
#   - the rod sits on the centre plane (y 0): the curl then hardly changes with the wave (the length H-L changes by
#     2 (z_w - z_H)(z_L - z_w)(1 - cos w), even in w, < 0.25 mm); its bores are hourglass (a printed ball joint on a
#     straight pin), flared to ROD_TILT; it is 3.0 thick so it tilts clear of the tongues and the horn;
#   - servo, dummy and horn move D_SV toward -Y, so the horn arm (layer HL) clears the tilting rod;
#   - the hand pad on the horn would sit under the tilting rod at full curl: the hand drives the horn instead
#     with a side lever on a horn shaft (+Y side, outside the finger), a separate part pressed on a hex;
#   - the knuckle's tail runs in the +Y cheek layer (the -Y one would swing into the horn), its -Y back post
#     moves behind the horn's reach; the knuckle prints bottom down (all its parts start on the bed plane kb);
#   - wave stops: the handle on the rear boss meets two ears on the frame's rear tower (an open slot, so the
#     knuckle drops in from above).
D_SV = 2.5                               # servo / dummy / horn shift toward -Y
HL = (g.LA[0] - D_SV - 0.5, g.LA[1] - D_SV)          # horn layer (-5.65 .. -2.75: hub and arm one slab, prints flat)
ROD_C = (-1.5, 1.5)                      # rod layer, centred
KB = 43.2                                # knuckle bottom = its print bed (the palm axle hole needs 1.2 under it)
TAIL_YP = (CK[0] + 0.35, W2 + 0.3)       # +Y tail of X1 (6.3 .. 9.3): clear of the H pin head when tilted; still sets the
                                         # frame cut (the frame stays as it is)
TAIL_Y_B = (CK[0], W2)                   # GRIP-0181 X2: the whole +Y side (tail, block under the cheek, beam, boss, web)
                                         # in the cheek's own layer, one even wall the cheek disc stands flush on
STUB_X = (13.0, 16.5)                    # knuckle -Y back post, behind the horn H boss (x >= 13: boss <= z 40.3, the
                                         # tilted post corner >= z 41.4)
POST_OUT_Y = -7.6                        # thin outer post under the -Y cheek at x 6.6 .. 10 (tilted 20 deg its inner
                                         # foot stays 0.36 outside the horn layer); halves the cheek's bridge
CHEEK_CH = 1.5                           # -Y cheek's inner bottom edge chamfer (tilted, it stays out of the horn layer)
SHAFT_D, SHAFT_Y = 7.0, 11.0             # horn shaft to the hand lever (+Y), and where its hex starts
HEX_AF, HEX_Y1 = 6.0, 14.5               # hex for the lever (lever hole AF 6.1)
LEVER = dict(y=(11.6, 14.5), r=13.0, w=6.0, knob_d=7.0, knob_y=22.0)
H_HEAD_FACE = 2.75                       # H pin head face (rod tilt extent at its boss 2.42)
HANDLE_B = dict(x=(REAR[0] + 0.5, REAR[1] - 0.5), hw=3.0, top=80.0, cap=7.0)
# GRIP-0181 X2 (user 2026-11-29: X1 failed in print twice): X1's handle was a 3.5 x 6 column 30 tall on a 4.5 wide
# boss, tied to the cheeks only by the 3 x 7.3 tail. X2 keeps every interface (axle holes, handle faces at the ears,
# tail layer) and adds material only where nothing moves: boss and handle grow toward -X (between the ears' -X end
# and the horn's reach), the tail grows up behind the cheeks into a deep beam, a web joins tail and handle.
BOSS_X0_B = 23.0                         # rear boss / handle -X face (X1: boss 26.5, handle 27); ears start at 26.3
TAIL_TOP_B = (TX, 57.0)                  # tail raised from the +Y cheek block on, to this z (X1: z 50.5 all along)
WEB_TOP_B = 57.0                         # web between tail and handle above the boss (x BOSS_X0_B .. REAR[0])
EARS_Z = (62.0, 65.0)                    # slot (ears) the handle swings in; its top edges are the stops
RA_TOP_B = 19.0                          # frame rear arm top (horn arm >= 21.8, lever >= 20.7)
# v4b horn range: straight end as v3 (with wave the finger's own stop is then 0 .. 2 deg away); curled end = the
# first contact over the wave range (measured by verify_v4.py: the coupling brings P1 to its slot end earlier)
HORN_STOP_B = (g.HORN_STOP[0], 104.5)


def finger_limits_b():
    """(MCP, PIP, DIP) limits covering the coupled curl: b_at at both horn ends over wave -20 / 0 / +20, + margin."""
    pts = [[math.degrees(t) for t in b_at(phi, w)] for phi in HORN_STOP_B for w in (-WAVE, 0.0, WAVE)]
    return [(min(p_[i] for p_ in pts) - g.LIMIT_MARGIN, max(p_[i] for p_ in pts) + g.LIMIT_MARGIN) for i in range(3)]


def horn_stop(key):
    return HORN_STOP_B if key == 'b' else g.HORN_STOP


def finger_limits(key):
    return finger_limits_b() if key == 'b' else g.finger_limits()


def handle_slot_y(z_w, z_top):
    """Slot half width at height z_top where the handle's side face (y = hw) meets it at +-WAVE."""
    a = math.radians(WAVE)
    return (HANDLE_B['hw'] + (z_top - z_w) * math.sin(a)) / math.cos(a)


class _servo_shift:
    """gen_v3's servo constants moved by -D_SV (frame cradle and dummy only)."""
    names = ('SERVO_TY', 'TAB_PLANE', 'COLLAR', 'CASE_BOT', 'SPLINE_TOP')

    def __enter__(self):
        self.old = {k: getattr(g, k) for k in self.names}
        for k in self.names:
            setattr(g, k, self.old[k] - D_SV)

    def __exit__(self, *a):
        for k, v in self.old.items():
            setattr(g, k, v)


def proximal_b():
    """v3's proximal; the rod's sweep slot runs through the whole centre zone (the rod is centred and tilts)."""
    A = g.A
    n = A.new('proximal', 'P')
    apex = (1, 0)
    g.phalanx_block(n, 0)
    g.knuckle_child3(n, f.ZJ[0], apex)
    poly = g.hull(g.circle(g.MCP_W, 4.0) + g.circle(g.LW, g.BOSS + 0.2))
    for s_, rng in (("p", g.TG), ("n", (-g.TG[1], -g.TG[0]))):
        prism_xz(poly, *rng, "join", n, f"{n}_lever_{s_}")
    g.knuckle_parent3_cuts(n, f.ZJ[1], apex)
    g.knuckle_child3_holes(n, f.ZJ[0], apex)
    a0, a1 = g.slot_range(g.Q['B0'][1], 0)
    g.arc_slot(n, g.MCP_W, g.Q['B0'][0], a0, a1, f"{n}_B0_slot")
    g.tongue_hole(n, g.PRESS, g.LW[0], g.LW[1], f"{n}_L_press", apex)
    g.teardrop_y(g.TURN, g.P1[0], g.P1[1], CK[0] - 0.5, W2 + 0.5, n, f"{n}_P1_turn", apex=apex)
    g.teardrop_y(g.PRESS, g.P1[0], g.P1[1], -W2 - 0.5, -CK[0] + 0.5, n, f"{n}_P1_press", apex=apex)
    for link, ends, lay in (('l1', ('B0', 'M1'), g.LA), ('l2', ('P1', 'D1'), g.LB), ('rod', ('H', 'L'), g.LB),
                            ('rodn', ('H', 'L'), g.LA)):
        g.sweep_slots(n, 'proximal', link, ends, lay)
    return n


def rod_c(A):
    """Centred rod, ROD_C thick; hourglass bores (waist D3.4 at y 0, flared to ROD_TILT at both faces)."""
    n = A.new('rod', 'R')
    a, b = g.H0, g.LW
    g.prism_xz(g.stadium(a, b, 2 * g.BAR), *ROD_C, "new", n, f"{n}_bar")
    for k, p_ in (("a", a), ("b", b)):
        g.cyl_y(2 * g.BOSS, p_[0], p_[1], *ROD_C, "join", n, f"{n}_boss_{k}")
    half = (ROD_C[1] - ROD_C[0]) / 2
    dface = g.TURN + 2 * half * math.tan(math.radians(ROD_TILT))
    for k, p_ in (("a", a), ("b", b)):
        g.cyl_y(g.TURN, p_[0], p_[1], ROD_C[0] - 0.5, ROD_C[1] + 0.5, "cut", n, f"{n}_hole_{k}")
        for sgn, yf in ((1, ROD_C[0]), (-1, ROD_C[1])):
            c("solid.cone", diameter=f"{fx(dface + 0.02)} mm", top_diameter=f"{fx(g.TURN)} mm", height=f"{fx(half + 0.01)} mm",
              base=[fx(p_[0]), fx(yf - sgn * 0.01), fx(p_[1])], axis=[0, sgn, 0], operation="cut", targets=[n],
              name=f"{n}_flare_{k}{'n' if sgn > 0 else 'p'}")
    return n


def horn_b(A):
    """Horn in layer HL on the (shifted) spline / dummy stub: hub and arm to H one slab; a shaft out to +Y with a
    hex for the hand lever; a D2.2 bore along the axis for the optional M2 screw into the stub / spline."""
    n = A.new('horn', 'S')
    sv, h = g.SV, g.H0
    prism_xz(g.hull(g.circle(sv, g.HORN_W / 2 + 0.5) + g.circle(h, g.BOSS)), *HL, "new", n, f"{n}_arm")   # H boss = the rod's
    g.cyl_y(SHAFT_D, sv[0], sv[1], HL[1] - 0.01, SHAFT_Y + 0.3, "join", n, f"{n}_shaft")
    r = HEX_AF / math.sqrt(3)
    hexpts = [(sv[0] + r * math.cos(math.radians(60 * k + 30)), sv[1] + r * math.sin(math.radians(60 * k + 30)))
              for k in range(6)]
    prism_xz(hexpts, SHAFT_Y, HEX_Y1, "join", n, f"{n}_hex")
    g.cyl_y(4.0 + 0.1, sv[0], sv[1], HL[0] - 0.5, g.SPLINE_TOP - D_SV + 0.5, "cut", n, f"{n}_spline_bore")
    g.cyl_y(2.2, sv[0], sv[1], HL[0], HEX_Y1 + 0.5, "cut", n, f"{n}_screw_bore")
    g.cyl_y(g.PRESS, h[0], h[1], HL[0] - 0.5, HL[1] + 0.5, "cut", n, f"{n}_H_press")
    c("solid.cone", diameter=f"{g.PRESS + 0.6} mm", top_diameter=f"{g.PRESS} mm", height="0.3 mm",
      base=[fx(h[0]), fx(HL[1] + 0.01), fx(h[1])], axis=[0, -1, 0], operation="cut", targets=[n], name=f"{n}_H_leadin")
    return n


def lever_b(A):
    """Hand lever on the horn's hex (+Y side, outside the finger): arm along the H direction, knob up +Y."""
    n = A.new('lever', 'K')
    sv = g.SV
    a = math.radians(fl3.P['phi0'])
    tip = (sv[0] + LEVER['r'] * math.cos(a), sv[1] + LEVER['r'] * math.sin(a))
    prism_xz(g.hull(g.circle(sv, 6.0) + g.circle(tip, LEVER['w'] / 2)), *LEVER['y'], "new", n, f"{n}_arm")
    g.cyl_y(LEVER['knob_d'], tip[0], tip[1], LEVER['y'][1] - 0.01, LEVER['knob_y'], "join", n, f"{n}_knob")
    r = (HEX_AF + 0.1) / math.sqrt(3)
    hexpts = [(sv[0] + r * math.cos(math.radians(60 * k + 30)), sv[1] + r * math.sin(math.radians(60 * k + 30)))
              for k in range(6)]
    prism_xz(hexpts, LEVER['y'][0] - 0.5, LEVER['y'][1] + 0.5, "cut", n, f"{n}_hex")
    return n


def curl_parts_b(A):
    proximal_b()
    g.middle()
    g.distal()
    horn_b(A)
    lever_b(A)
    g.bar('link1', 'L1', g.B0, g.M1, g.LA)
    g.bar('link2', 'L2', g.P1, g.D1, g.LB)
    rod_c(A)
    with _servo_shift():
        g.dummy()
    c("component.activate", component=0)
    c("occurrence.move", occurrence=A.occ('dummy', 'X'), move_grounded=True,
      matrix=[[1, 0, 0, -60.0], [0, 1, 0, 0], [0, 0, 1, 0]])
    for j, inst in enumerate(('MCP', 'PIP', 'DIP')):
        z = f.ZJ[j]
        g.pin('pin_stub', f'{inst}p', 0.0, z, g.TG[0], W2 - g.PIN_END)
        g.pin('pin_stub', f'{inst}n', 0.0, z, -W2 + g.PIN_END, -g.TG[0])
    for inst, p_ in (('M1', g.M1), ('D1', g.D1), ('L', g.LW)):
        g.pin('pin_tongue', inst, p_[0], p_[1], -g.TG[1] + 0.05, g.TG[1] - 0.05)
    for inst, p_ in (('B0', g.B0), ('P1', g.P1)):
        g.pin('pin_cheek', inst, p_[0], p_[1], -W2 + g.PIN_END, W2 - g.PIN_END)
    g.pin('pin_horn', 'H', g.H0[0], g.H0[1], HL[0], H_HEAD_FACE, head=g.H_HEAD)


def build_b(A, v):
    z_w = v['z_w']
    A.ground = 'frame'
    # fixed frame: v3's base (servo moved -D_SV) with the knuckle region cut away
    A.alias = {'base': 'frame'}
    with _servo_shift():
        bi = g.base()
    fr = A.cname('base', 'F')
    z_fcut = round(swept_zmin([(-W2, KB), (TAIL_YP[1], KB)], z_w) - CLR, 2)
    box((-TX - 0.6, TX + 0.6), (-W2 - 1.6, W2 + 1.6), (z_fcut, 120), "cut", fr, "CutKnuckle")
    top = z_w + AXLE_TOP
    box(PALM_POST, (-POST_HW, POST_HW), (f.Z_HEAD - 0.3, top), "join", fr, "PalmPost")
    sy = handle_slot_y(z_w, EARS_Z[1])
    ty = sy + 2.5
    box((TX - 0.3, TOWER[1]), (-ty, ty), (f.Z_HEAD - 0.3, RA_TOP_B), "join", fr, "RearArm")
    box(TOWER, (-ty, ty), (f.Z_HEAD - 0.3, EARS_Z[1]), "join", fr, "RearTower")
    for s_, yr in (("p", (sy, ty)), ("n", (-ty, -sy))):
        prism_xz([(TOWER[0] + 0.3, EARS_Z[0] - (TOWER[0] + 0.3 - REAR[0] + 0.2)), (REAR[0] - 0.2, EARS_Z[0]),
                  (REAR[0] - 0.2, EARS_Z[1]), (TOWER[0] + 0.3, EARS_Z[1])], *yr, "join", fr, f"Ear_{s_}")
    # -Y side: nothing hangs past the head there (0.55 warned: the cut removed no material); its fillet stays
    frame_undersides(fr, f.Z_HEAD, bi['dt_y'], tag='F_', no_cut=(-1,))
    teardrop_x(AXLE_PRESS, 0, z_w, PALM_POST[0] - 0.5, PALM_POST[1] + 0.01, fr, "PalmAxlePress")
    teardrop_x(AXLE_PRESS, 0, z_w, TOWER[0] - 0.01, TOWER[1] + 0.5, fr, "RearAxlePress")
    # knuckle: a second v3 base (feature names prefixed, parameters not added again), cut to the knuckle
    A.alias = {'base': 'knuckle'}
    n0 = len(f.cmds)
    g.base()
    new = []
    for cm in f.cmds[n0:]:
        if cm['command'] == 'parameters.add':
            continue
        p_ = cm['params']
        if 'name' in p_ and cm['command'] != 'component.create':
            p_['name'] = 'K_' + p_['name']
        new.append(cm)
    f.cmds[n0:] = new
    k = A.cname('base', 'F')
    box((-40, 60), (-60, 60), (-30, KB), "cut", k, "K_CutBelow")
    box((-40, 60), (-60, -W2 - 0.02), (KB - 1, 120), "cut", k, "K_CutCradle")
    # the -Y back post would swing into the horn arm: it moves behind the horn's reach (the cheek bridges to it)
    box((f.POST_X0 - 0.5, TX + 0.5), (-W2 - 1, -CK[0] + 0.01), (KB - 1, f.Z_CHEEK0 - 0.01), "cut", k, "K_CutBackPost")
    box((TX - 0.3, STUB_X[1]), (-W2, -CK[0]), (f.Z_CHEEK0, f.Z_CHEEK0 + 5.0), "join", k, "K_BackStubTop")
    box(STUB_X, (-W2, -CK[0]), (KB, f.Z_CHEEK0 + 5.0), "join", k, "K_BackStub")
    box((f.POST_X0, TX), (-W2, POST_OUT_Y), (KB, f.Z_CHEEK0 + 0.3), "join", k, "K_OuterPost_n")
    yc, zc = -CK[0], f.Z_CHEEK0
    # from the palm post on: a chamfer starting at x 0 left the strip under it carried at one end (Bambu: cantilever)
    prism_yz([(yc + 0.01, zc - 0.01), (yc + 0.01, zc + CHEEK_CH), (yc - CHEEK_CH, zc - 0.01)], -f.POST_X0, STUB_X[0],
             "cut", k, "K_CheekChamfer_n")
    box((-TX, REAR[0] + 0.3), TAIL_Y_B, (KB, top), "join", k, "K_Tail")
    box((TAIL_TOP_B[0], REAR[0] + 0.3), TAIL_Y_B, (top - 0.3, TAIL_TOP_B[1]), "join", k, "K_TailBeam")
    # X2: the +Y cheek disc stood on a sliver (x -1 .. 0 at z 52.5): the base wall grows up under it (x 0 .. TX, from
    # the bed), its top 1 mm under the MCP pin hole (joined after the hole: up to the axis it filled the hole)
    box((-2.5, TX), TAIL_Y_B, (KB, f.ZJ[0] - 2.6), "join", k, "K_CheekBlock_p")   # from x -2.5: closes the notch at the disc foot
    box((BOSS_X0_B, REAR[1]), (-LEG_Y, TAIL_Y_B[1]), (KB, top), "join", k, "K_RearBoss")
    box((BOSS_X0_B, REAR[0] + 0.3), (-HANDLE_B['hw'], TAIL_Y_B[1]), (top - 0.3, WEB_TOP_B), "join", k, "K_HandleWeb")
    hx, hw, ht, cap = (BOSS_X0_B, HANDLE_B['x'][1]), HANDLE_B['hw'], HANDLE_B['top'], HANDLE_B['cap']
    box(hx, (-hw, hw), (top - 0.3, ht - cap + 0.3), "join", k, "K_Handle")
    prism_yz([(-hw, ht - cap), (hw, ht - cap), (hw + 3, ht - cap + 3), (hw + 3, ht), (-hw - 3, ht), (-hw - 3, ht - cap + 3)],
             *hx, "join", k, "K_HandleCap")
    teardrop_x(AXLE_TURN, 0, z_w, -TX - 0.5, -f.POST_X0 + 0.5, k, "K_PalmAxleTurn")
    teardrop_x(AXLE_TURN, 0, z_w, REAR[0] - 0.5, REAR[1] + 0.5, k, "K_RearAxleTurn")
    curl_parts_b(A)
    axle(A, 'axle_palm', z_w, PALM_POST[0] + 0.1, -f.POST_X0 - 0.1)
    axle(A, 'axle_rear', z_w, REAR[0] + 0.1, TOWER[1] - 0.1)
    c("component.activate", component=0)
    o = A.occ
    A.alias = {}
    frame, knuckle = o('frame', 'F'), o('knuckle', 'F')
    rev_x("WAVE", frame, knuckle, z_w, limits=(-WAVE, WAVE))
    finger_joints(A, knuckle, frame, rod_balls=True, lim=finger_limits_b(), horn_stop=HORN_STOP_B)
    f.rigid(o('horn', 'S'), o('lever', 'K'))
    f.rigid(frame, o('axle_palm', 'W'))
    f.rigid(frame, o('axle_rear', 'W'))
    return dict(z_frame_cut=z_fcut, knuckle_bottom=KB, slot_half=round(sy, 2))


def build(key):
    v = VARIANTS[key]
    A = V4Assy(v)
    g.A = A                                  # gen_v3's part functions name their components through g.A
    A.comps.clear()
    A.header()
    fl3.check()
    info = {'a': build_a, 'b': build_b, 'c': build_c}[key](A, v)
    A.finish()
    return A, info


# ---------------------------------------------------------------- v4b: the curl with the rod across the wave joint
def b_solve(phi, w, guess, z_w=VARIANTS['b']['z_w']):
    """(t1, t2, t3) rad at horn phi (deg) and wave w (deg) for v4b: the rod (ball ends, centres in layer B) joins the
    fixed horn to the proximal, which tilts with the knuckle block; PIP / DIP follow MCP as in v3 (planar)."""
    q = fl3.P
    ln = fl3.lengths(q)
    yb = sum(ROD_C) / 2
    hx, hz = fl3.horn_pt(phi, q)
    H = (hx, yb, hz)
    p = fl3.pts_local(q)

    def Lw(t):
        x, z = fl.world(p['L'], (fl.MCP, t))
        yy, zz = rot_w(yb, z, z_w, w)
        return (x, yy, zz)

    t1 = fl3._root(lambda t: math.dist(Lw(t), H) - ln['rod'], guess[0])
    if t1 is None:
        return None
    t2 = fl3._root(lambda t: fl.dist(p['B0'], fl.world(p['M1'], fl.frames(t1, t, 0)[1])) - ln['l1'], guess[1])
    t3 = fl3._root(lambda t: fl.dist(fl.world(p['P1'], fl.frames(t1, t2, 0)[0]),
                                     fl.world(p['D1'], fl.frames(t1, t2, t)[2])) - ln['l2'], guess[2])
    return (t1, t2, t3)


def b_at(phi, w):
    """v4b joint angles at (phi, w), continued from straight / no wave."""
    gss = g.at_horn(phi)
    n = max(1, int(abs(w) / 0.5))
    for k in range(1, n + 1):
        gss = b_solve(phi, w * k / n, gss)
    return gss


if __name__ == '__main__':
    for key in (sys.argv[1:] or list(VARIANTS)):
        A, info = build(key)
        print(A.write(), len(f.cmds), 'steps', info)
