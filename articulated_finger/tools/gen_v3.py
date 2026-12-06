"""Generate v3_inner-links/cad/GRIP-9022_assy-finger-inner-links.json: v2's coupled drive with every link inside.

User 2026-11-28 (v2 built: "some of the linkage are in the way of grasping"; then "keep the links inside the
gripper, it can stick out a bit on the back"): the PIP link, the DIP link, the rod and the horn now run in two
centre layers of the finger; nothing passes the palm face or the sides. Link geometry: fingerlinks3.py (asserted
here); the layer stack and why the pivots sit ~5 mm from the joints are explained there.

Layers in Y (mm, the finger is |y| <= 9 everywhere, base included above the servo):
    cheeks |y| 5.95 .. 9.0   (parent end of a knuckle; base MCP cheeks)
    tongues |y| 2.95 .. 5.65 (child end; two per joint; the proximal's MCP lever is part of its tongues)
    layer A -2.65 .. -0.25   PIP link (B0 -> M1), horn
    layer B  0.25 ..  2.65   DIP link (P1 -> D1), rod (H -> L)
Knuckles: two stub pins per joint (press in the child's tongue, turning in the parent's cheek), so no joint pin
crosses the link layers. Pivots: M1 / D1 / L pins press into the child's twin tongues (the parent's cheeks cover
their ends); B0 / P1 pins run cheek to cheek through an arc slot in the child's tongues (press in the -Y cheek).
Every pin is a plain D3.1 pin with two flats (no heads: the pivot holes sit too close to the axes for
counterbores), except the horn-rod pin, whose head keeps the rod on it.

Hand first: the dummy servo (GRIP-0168) slides into the -Y cradle, the horn turns on its stub; push the pad on
the horn's end (behind the base) and the finger curls. Servo stage: the SCS0009 replaces the dummy.

Print: proximal on its palm (-X down: the lever grows up from the back), middle and distal on their back (+X down),
base dovetail down, links / rod / horn flat (Y down), dummy on its back face, pins on a flat.

    python3 articulated_finger/tools/gen_v3.py
    tools/build.sh articulated_finger/v3_inner-links
    python3 articulated_finger/tools/verify_v3.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finger_common as f  # noqa: E402
import fingerlinks as fl  # noqa: E402
import fingerlinks3 as fl3  # noqa: E402
from finger_common import c, box, cyl_y, prism_xz, prism_yz, sector, teardrop_y, fx  # noqa: E402

VDIR = 'articulated_finger/v3_inner-links'
ASSY = 'GRIP-9022'
PN = {'base': 'GRIP-0160', 'proximal': 'GRIP-0161', 'middle': 'GRIP-0162', 'distal': 'GRIP-0163',
      'link1': 'GRIP-0164', 'link2': 'GRIP-0165', 'rod': 'GRIP-0166', 'horn': 'GRIP-0167', 'dummy': 'GRIP-0168',
      'pin_stub': 'GRIP-0169', 'pin_tongue': 'GRIP-0170', 'pin_cheek': 'GRIP-0171', 'pin_horn': 'GRIP-0172'}
A = f.Assy(VDIR, ASSY, PN)
Q = fl3.P

# ---------------------------------------------------------------- layers (y)
CK = (5.95, 9.0)            # cheeks
TG = (2.95, 5.65)           # tongues
LA = (-2.65, -0.25)         # link layer A
LB = (0.25, 2.65)           # link layer B
CZ = 2.95                   # centre zone half width (links + 0.3)
W2 = f.W / 2
R, RG, T = f.R, f.RG, f.T
PRESS = 3.2                 # press hole for a D3.1 printed pin (CLAUDE.md: draw +0.1; glue if loose)
TURN = f.PIN_HOLE           # 3.4 turning hole
PIN_END = 0.1               # pin ends stop this far inside an outer face
SLOT_D = 2 * fl3.SLOT_HALF  # arc slot width (3.6)
SWEEP_CLR = 0.4             # link outline to the slot it runs in (in plane)
BOSS = fl3.BOSS
BAR = fl3.BAR
H_HEAD = (5.5, 1.5)         # horn-rod pin head
HORN_W, PAD_R, PAD_D, HUB_D = 8.0, 20.0, 10.0, 9.0
CHEEK_P_X2 = True           # GRIP-0160 X2 (user 2026-11-30: the +Y round hung on a thin neck): +Y cheek back block;
                            # gen_v4 sets False so v4's frames / knuckle (built from base()) stay as they are
CHEEK_P_X3 = True           # GRIP-0160 X3 (user 2026-12-04: X2's round still sat on a ~1.1 x 3 mm neck): the +Y
                            # underside rises at 45 deg only past the servo's tab (x -3.5), then at RISE_X3 (the servo
                            # top is 44.4 there, 5 mm lower), and a brace in the +Y tongue layer doubles the neck's depth
RISE_X3 = 35.0              # deg from horizontal (55 deg overhang, inside the 45-60 deg FDM limit; short span)
XK_X3 = -3.5                # 45 deg up to here: the servo's top tab (z 45.05) ends at x -4.0
XL_FILL_X3 = -7.7           # palm-side fill under both MCP rounds (user 2026-12-04: "make them symmetrical in -x"):
                            # the proximal's palm face only exists past its crease, so at full curl it lies at z ~52.3
                            # for x < -8.4 and never enters x > -8.1 below the axis; x -7.7 keeps 0.39 at MCP 92.3
                            # (1 deg past the curl stop), from the swept proximal sections
BRACE_A_X3 = -84.0          # brace edge (deg from +X): 2 deg past the proximal's spur at the extension stop (-82)
DUMMY_CLR, STUB_D = 0.1, 3.7

# servo turned so its spline points +Y and ends in layer A (the horn sits there); case on the -Y side
SPLINE_TOP = -0.55          # native y 27.0
SERVO_TY = SPLINE_TOP - 27.0
TAB_PLANE = 15.35 + SERVO_TY            # -12.2: the tab underside, on the cradle face (facing +Y)
COLLAR = 24.1 + SERVO_TY                # -3.45: gear collar top (SOURCE.md, 0.3 over the drawing)
CASE_BOT = -1.51 + SERVO_TY             # -29.06: feet
ZS = f.ZS
SV = fl.SERVO                           # (0, 34.5) in (x, z)

# horn range to first contact, measured by verify_v3.py (joint.find_limits, all printed parts); the joint limits
# make a drive or drag in the GUI stop where the print does (lesson from v2, 2026-11-25)
HORN_STOP = (-2.29, 106.47)  # straight: the proximal's spurs on the base stop; curled: P1 at the end of its slot
SLOT_HORN = (-2.0, 100.0)    # the arc slots are sized for this horn range (+ SLOT_MARGIN); fixed, so that sizing the
                             # slots does not move the contact that HORN_STOP is measured at
LIMIT_MARGIN = 0.5
SLOT_MARGIN = 3.0           # arc slots run this far (deg) past where the pin goes at the joint limits

MCP_W, PIP_W, DIP_W = (0.0, f.ZJ[0]), (0.0, f.ZJ[1]), (0.0, f.ZJ[2])
JW = (MCP_W, PIP_W, DIP_W)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


_pl = fl3.pts_local(Q)
B0 = _pl['B0']                                   # world (base)
M1 = add(PIP_W, _pl['M1'])                       # straight-pose world
P1 = add(MCP_W, _pl['P1'])                       # proximal frame (origin MCP) -> straight-pose world
D1 = add(DIP_W, _pl['D1'])
LW = _pl['L']
LW = add(MCP_W, LW)
H0 = fl3.horn_pt(0.0, Q)


def circle(p, r, n=24):
    return [(p[0] + r * math.cos(2 * math.pi * k / n), p[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def hull(pts):
    return fl._hull([(round(x, 4), round(z, 4)) for x, z in pts])


def stadium(a, b, w, n=12):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    out = []
    for p, a0 in ((b, ang - math.pi / 2), (a, ang + math.pi / 2)):
        out += [(p[0] + w / 2 * math.cos(a0 + math.pi * k / n), p[1] + w / 2 * math.sin(a0 + math.pi * k / n))
                for k in range(n + 1)]
    return out


def ysym(rng):
    return [rng, (-rng[1], -rng[0])]


# ---------------------------------------------------------------- the model over the joint range
def at_horn(phi):
    """(t1, t2, t3) rad at horn angle phi (deg), continued from straight."""
    g = (0.0, 0.0, 0.0)
    n = max(1, int(abs(phi) / 0.5))
    for k in range(1, n + 1):
        g = fl3.solve(phi * k / n, g, Q)
        if g is None:
            raise SystemExit(f'fingerlinks3: the loop does not close at horn {phi * k / n:.1f}')
    return g


def finger_limits(stops=None):
    """(MCP, PIP, DIP) joint limits (deg): the model at both horn stops, plus LIMIT_MARGIN."""
    ends = [[math.degrees(t) for t in at_horn(phi)] for phi in (stops or HORN_STOP)]
    return [(lo - LIMIT_MARGIN, hi + LIMIT_MARGIN) for lo, hi in zip(*ends)]


def poses(step=1.0):
    """[(phi, (t1, t2, t3))] from HORN_STOP[0] to HORN_STOP[1]."""
    out, g = [], (0.0, 0.0, 0.0)
    lo, hi = HORN_STOP
    for direction, end in ((-1, lo), (1, hi)):
        g, phi, seq = (0.0, 0.0, 0.0), 0.0, []
        while (phi - end) * direction < 0:
            phi = min(phi + step, end) if direction > 0 else max(phi - step, end)
            g = fl3.solve(phi, g, Q)
            if g is None:
                raise SystemExit(f'fingerlinks3: the loop does not close at horn {phi:.1f}')
            seq.append((phi, g))
        out = (seq[::-1] + out) if direction < 0 else (out + seq)
        if direction < 0:
            out.append((0.0, (0.0, 0.0, 0.0)))
    return out


def world_pts(phi, t):
    fr = fl.frames(*t)
    return fr, dict(B0=B0, M1=fl.world(_pl['M1'], fr[1]), P1=fl.world(_pl['P1'], fr[0]),
                    D1=fl.world(_pl['D1'], fr[2]), L=fl.world(_pl['L'], fr[0]), H=fl3.horn_pt(phi, Q))


def to_part(p, part, fr):
    """World point p at pose fr -> the straight-pose world coordinates of the part that carries it."""
    if part == 'base':
        return p
    i = {'proximal': 0, 'middle': 1, 'distal': 2}[part]
    return add(JW[i], fl.to_local(p, fr[i]))


# ---------------------------------------------------------------- swept link slots
def _inside_material(pt, part):
    """Rough test: is (x, z) in the part's centre-zone material (block minus the cleared knuckle discs)?"""
    x, z = pt
    if part == 'base':
        return False
    i = {'proximal': 0, 'middle': 1, 'distal': 2}[part]
    z0, z1 = f.ZJ[i], f.ZJ[i + 1]
    if not (-R <= x <= R and z0 <= z <= z1):
        return False
    if math.hypot(x, z - z0) <= R + RG + 0.2:
        return False
    if i < 2 and math.hypot(x, z - z1) <= R + RG + 0.2:
        return False
    if i == 2 and z > z1 - R and math.hypot(x, z - (z1 - R)) > R:
        return False
    return True


def _hits(poly, part):
    xs, zs = [p[0] for p in poly], [p[1] for p in poly]
    k = 0.5
    x = min(xs)
    while x <= max(xs):
        z = min(zs)
        while z <= max(zs):
            if fl3.fl.poly_dist(poly, (x, z)) == 0.0 and _inside_material((x, z), part):
                return True
            z += k
        x += k
    return False


def sweep_slots(body, part, link, ends, ylayer, window=3, step=2.0):
    """Cut the region link `ends` sweeps in `part` over the joint range: hulls of the link outline (bosses
    BOSS + SWEEP_CLR) over `window` consecutive poses, each cut through the link's layer (+0.3 each side,
    never past the centre zone)."""
    ps = poses(step)
    rr = BOSS + SWEEP_CLR
    y0, y1 = max(ylayer[0] - 0.3, -CZ), min(ylayer[1] + 0.3, CZ)
    if ylayer[0] < 0 < ylayer[1]:
        raise ValueError(ylayer)
    y0, y1 = (y0, min(y1, 0.0)) if ylayer[1] < 0 else (max(y0, 0.0), y1)
    k, n = 0, 0
    while k < len(ps) - 1:
        pts = []
        for phi, t in ps[k:k + window + 1]:
            fr, w = world_pts(phi, t)
            for e in ends:
                pts += circle(to_part(w[e], part, fr), rr, 16)
        poly = hull(pts)
        if _hits(poly, part):
            prism_xz(poly, y0, y1, "cut", body, f"{body}_{link}_sweep_{n}")
            n += 1
        k += window
    return n


# ---------------------------------------------------------------- knuckles
def knuckle_child3(body, zj, apex):
    """Bottom of a phalanx: crease, cheek bands and centre cleared round the axis, twin round tongues + spurs."""
    box((-R - 1, 0.0), (-W2 - 1, W2 + 1), (zj - 0.5, zj + R + RG), "cut", body, f"{body}_crease")
    for s, (a, b) in (("p", (TG[1], W2 + 1)), ("n", (-W2 - 1, -TG[1]))):
        cyl_y(T + 2 * RG, 0, zj, a, b, "cut", body, f"{body}_cheek_clear_{s}")
    cyl_y(T + 2 * RG, 0, zj, -CZ, CZ, "cut", body, f"{body}_centre_clear_root")
    sp = [(min(x, R), z) for x, z in sector(0, zj, R - 0.5, f.RS, f.SPUR[0], f.SPUR_PRINT_END)]
    for s, (a, b) in (("p", TG), ("n", (-TG[1], -TG[0]))):
        cyl_y(T, 0, zj, a, b, "join", body, f"{body}_tongue_round_{s}")
        prism_xz(sp, a, b, "join", body, f"{body}_spur_{s}")


def tongue_hole(body, d, x, z, name, apex):
    """A hole through both tongues, cut one tongue at a time (one cut across the empty centre zone left the
    kernel with an open solid, 2026-11-28)."""
    for s, (a, b) in (("p", (TG[0] - 0.2, TG[1] + 0.2)), ("n", (-TG[1] - 0.2, -TG[0] + 0.2))):
        teardrop_y(d, x, z, a, b, body, f"{name}_{s}", apex=apex)


def knuckle_child3_holes(body, zj, apex):
    tongue_hole(body, PRESS, 0, zj, f"{body}_stub_press", apex)


def knuckle_parent3(body, zj, apex):
    """Top of a phalanx: rounded cheeks; tongue + centre zone cleared round the axis; spur pocket; turning holes."""
    cyl_y(T, 0, zj, -W2, W2, "join", body, f"{body}_cheeks_round")


def knuckle_parent3_cuts(body, zj, apex):
    box((-R - 1, R + 1), (-CK[0], CK[0]), (zj, zj + R + 1), "cut", body, f"{body}_tongue_slot")
    cyl_y(T + 2 * RG, 0, zj, -CK[0], CK[0], "cut", body, f"{body}_tongue_clear")
    prism_xz(sector(0, zj, 0, f.RS + RG, f.POCKET0, 0.0), -CK[0], CK[0], "cut", body, f"{body}_spur_pocket")
    teardrop_y(TURN, 0, zj, -W2 - 1, W2 + 1, body, f"{body}_stub_turn", apex=apex)


def arc_slot(body, centre, r, a0, a1, name, y=(-TG[1] - 0.3, TG[1] + 0.3)):
    """Annular slot (width SLOT_D) about centre from a0 to a1 deg with round ends, as one outline cut through the
    tongues (separate end cylinders tangent to the arc's ends left the kernel with an open solid, 2026-11-28)."""
    w = SLOT_D / 2
    cx, cz = centre
    pts = []
    n = max(8, int(abs(a1 - a0) / 4))
    for k in range(n + 1):                                   # outer arc a0 -> a1
        a = math.radians(a0 + (a1 - a0) * k / n)
        pts.append((cx + (r + w) * math.cos(a), cz + (r + w) * math.sin(a)))
    for k in range(1, 12):                                   # round end at a1 (outside the arc)
        a = math.radians(a1)
        e = (cx + r * math.cos(a), cz + r * math.sin(a))
        b_ = a + math.pi * k / 12
        pts.append((e[0] + w * math.cos(b_), e[1] + w * math.sin(b_)))
    for k in range(n + 1):                                   # inner arc a1 -> a0
        a = math.radians(a1 - (a1 - a0) * k / n)
        pts.append((cx + (r - w) * math.cos(a), cz + (r - w) * math.sin(a)))
    for k in range(1, 12):                                   # round end at a0
        a = math.radians(a0)
        e = (cx + r * math.cos(a), cz + r * math.sin(a))
        b_ = a + math.pi + math.pi * k / 12
        pts.append((e[0] + w * math.cos(b_), e[1] + w * math.sin(b_)))
    prism_xz(pts, *y, "cut", body, f"{name}_arc")


def slot_range(a_straight, joint):
    """Angles (deg, in the child's frame) a parent-held pivot sweeps over the joint limits, plus SLOT_MARGIN."""
    lo, hi = finger_limits(SLOT_HORN)[joint]
    return a_straight - hi - SLOT_MARGIN, a_straight - lo + SLOT_MARGIN


# ---------------------------------------------------------------- parts
def phalanx_block(n, i):
    z0, z1 = f.ZJ[i], f.ZJ[i + 1]
    if i == 2:
        box((-R, R), (-W2, W2), (z0, z1 - R), "new", n, f"{n}_block")
        cyl_y(T, 0, z1 - R, -W2, W2, "join", n, f"{n}_tip_round")
    else:
        box((-R, R), (-W2, W2), (z0, z1), "new", n, f"{n}_block")
        knuckle_parent3(n, z1, None)


def proximal():
    n = A.new('proximal', 'P')
    apex = (1, 0)                                   # prints on its palm: teardrops point +X (up)
    phalanx_block(n, 0)
    knuckle_child3(n, f.ZJ[0], apex)
    # MCP lever (part of the twin tongues): from the knuckle out to L, behind and below the MCP
    poly = hull(circle(MCP_W, 4.0) + circle(LW, BOSS + 0.2))     # r 6 at the MCP touched the base's stop
    for s, rng in (("p", TG), ("n", (-TG[1], -TG[0]))):
        prism_xz(poly, *rng, "join", n, f"{n}_lever_{s}")
    knuckle_parent3_cuts(n, f.ZJ[1], apex)
    knuckle_child3_holes(n, f.ZJ[0], apex)
    a0, a1 = slot_range(Q['B0'][1], 0)
    arc_slot(n, MCP_W, Q['B0'][0], a0, a1, f"{n}_B0_slot")
    tongue_hole(n, PRESS, LW[0], LW[1], f"{n}_L_press", apex)
    # P1: cheek to cheek near the PIP, turning in +Y, press in -Y
    teardrop_y(TURN, P1[0], P1[1], CK[0] - 0.5, W2 + 0.5, n, f"{n}_P1_turn", apex=apex)
    teardrop_y(PRESS, P1[0], P1[1], -W2 - 0.5, -CK[0] + 0.5, n, f"{n}_P1_press", apex=apex)
    for link, ends, lay in (('l1', ('B0', 'M1'), LA), ('l2', ('P1', 'D1'), LB), ('rod', ('H', 'L'), LB)):
        sweep_slots(n, 'proximal', link, ends, lay)
    return n


def middle():
    n = A.new('middle', 'M')
    apex = (-1, 0)                                  # prints on its back
    phalanx_block(n, 1)
    knuckle_child3(n, f.ZJ[1], apex)
    knuckle_parent3_cuts(n, f.ZJ[2], apex)
    knuckle_child3_holes(n, f.ZJ[1], apex)
    a0, a1 = slot_range(Q['P1'][1], 1)
    arc_slot(n, PIP_W, Q['P1'][0], a0, a1, f"{n}_P1_slot")
    tongue_hole(n, PRESS, M1[0], M1[1], f"{n}_M1_press", apex)
    for link, ends, lay in (('l1', ('B0', 'M1'), LA), ('l2', ('P1', 'D1'), LB)):
        sweep_slots(n, 'middle', link, ends, lay)
    return n


def distal():
    n = A.new('distal', 'D')
    apex = (-1, 0)
    phalanx_block(n, 2)
    knuckle_child3(n, f.ZJ[2], apex)
    knuckle_child3_holes(n, f.ZJ[2], apex)
    tongue_hole(n, PRESS, D1[0], D1[1], f"{n}_D1_press", apex)
    sweep_slots(n, 'distal', 'l2', ('P1', 'D1'), LB)
    return n


def bar(key, inst, a, b, yrng):
    n = A.new(key, inst)
    prism_xz(stadium(a, b, 2 * BAR), *yrng, "new", n, f"{n}_bar")
    for k, p in (("a", a), ("b", b)):
        cyl_y(2 * BOSS, p[0], p[1], *yrng, "join", n, f"{n}_boss_{k}")
    for k, p in (("a", a), ("b", b)):
        cyl_y(TURN, p[0], p[1], yrng[0] - 0.5, yrng[1] + 0.5, "cut", n, f"{n}_hole_{k}")
    return n


def horn():
    """Horn in layer A on the spline / dummy stub: one bar from the hub out past H to the hand pad behind the base."""
    n = A.new('horn', 'S')
    a = math.radians(Q['phi0'])
    pad = (SV[0] + PAD_R * math.cos(a), SV[1] + PAD_R * math.sin(a))
    prism_xz(hull(circle(SV, HORN_W / 2) + circle(pad, HORN_W / 2)), *LA, "new", n, f"{n}_arm")
    cyl_y(PAD_D, pad[0], pad[1], *LA, "join", n, f"{n}_pad")
    cyl_y(HUB_D, SV[0], SV[1], COLLAR + 0.3, LA[0] + 0.01, "join", n, f"{n}_hub")
    cyl_y(4.0 + 0.1, SV[0], SV[1], COLLAR, LA[1] + 0.5, "cut", n, f"{n}_spline_bore")
    # H: press hole (vertical in print: +0.1 and a 0.3 x 45 deg lead-in on the rod side)
    cyl_y(PRESS, H0[0], H0[1], LA[0] - 0.5, LA[1] + 0.5, "cut", n, f"{n}_H_press")
    c("solid.cone", diameter=f"{PRESS + 0.6} mm", top_diameter=f"{PRESS} mm", height="0.3 mm",
      base=[fx(H0[0]), fx(LA[1] + 0.01), fx(H0[1])], axis=[0, -1, 0], operation="cut", targets=[n], name=f"{n}_H_leadin")
    return n


def dummy():
    """Stand-in for the servo (hand stage): fills the cradle pocket (0.1 per side) and the top-case room, carries
    a D3.7 stub where the spline is. Parked +X of the base in the assembly (it shares the servo's place)."""
    n = A.new('dummy', 'X')
    dx = 60.0
    cx = f.CASE['x'] + f.SERVO_CLR - DUMMY_CLR
    z0, z1 = ZS + f.CASE['z0'] - f.SERVO_CLR + DUMMY_CLR, ZS + f.CASE['z1'] + f.SERVO_CLR - DUMMY_CLR
    box((dx - cx, dx + cx), (CASE_BOT - f.SERVO_CLR + 0.15, TAB_PLANE), (z0, z1), "new", n, f"{n}_case")
    box((dx - 5.9, dx + 5.9), (TAB_PLANE - 0.3, COLLAR), (ZS - 5.5, ZS + 5.5), "join", n, f"{n}_front")
    cyl_y(STUB_D, dx, ZS, COLLAR - 0.3, SPLINE_TOP, "join", n, f"{n}_stub")
    cyl_y(1.6, dx, ZS, SPLINE_TOP - 5.0, SPLINE_TOP + 0.5, "cut", n, f"{n}_screw_pilot")
    return n


def pin(key, inst, x, z, y0, y1, head=None):
    """Plain D3.1 printed pin along Y from y0 to y1 with two flats (normals +-X); head = (d, h) on the +Y end."""
    n = A.new(key, inst)
    cyl_y(f.PIN_D, x, z, y0, y1, "new", n, f"{n}_shank")
    top = y1
    if head:
        cyl_y(head[0], x, z, y1 - 0.01, y1 + head[1], "join", n, f"{n}_head")
        top = y1 + head[1]
    e = f.PIN_R - f.FLAT
    hd = (head[0] if head else f.PIN_D) / 2 + 1
    box((x + e, x + hd), (y0 - 0.5, top + 0.5), (z - hd, z + hd), "cut", n, f"{n}_flat_p")
    box((x - hd, x - e), (y0 - 0.5, top + 0.5), (z - hd, z + hd), "cut", n, f"{n}_flat_n")
    return n


# ---------------------------------------------------------------- base
def base():
    b = A.new('base', 'F', grounded=True)
    y_lo = CASE_BOT - f.SERVO_CLR - 2.0                  # back wall behind the servo
    y_hi = W2
    dt_y = fx((y_lo + y_hi) / 2)
    for k, v in f.DT.items():
        c("parameters.add", name=k, expression=f"{v} mm", comment="copied from GRIP-0002 (tester dovetail)")
    c("parameters.add", name="dt_y", expression=f"{dt_y} mm",
      comment="dovetail centre in Y: under the middle of the footprint, so both overhangs can be 45 deg")
    c("sketch.create", plane="YZ", offset="-dt_len/2", name="DovetailSketch")
    c("sketch.line", points=[["dt_y - dt_bot/2", 0], ["dt_y + dt_bot/2", 0], ["dt_y + dt_top/2", "dt_h"],
                             ["dt_y + dt_top/2", "dt_h + head_h"], ["dt_y - dt_top/2", "dt_h + head_h"],
                             ["dt_y - dt_top/2", "dt_h"]], closed=True)
    c("sketch.finish")
    c("solid.extrude", distance="dt_len", operation="new", body_name=b, name="Dovetail")
    TX = f.TOWER_X
    z_plinth = ZS + f.CASE['tab_z0'] - f.SERVO_CLR      # under the tab tips
    z_top = ZS + f.CASE['tab_z1'] + 2.0
    box((-TX, TX), (y_lo, y_hi), (f.Z_HEAD - 0.3, z_plinth), "join", b, "Plinth")
    box((-TX, TX), (y_lo, TAB_PLANE), (f.Z_HEAD - 0.3, z_top), "join", b, "Cradle")
    # posts carry the cheeks: both on -Y; on +Y only the palm one (the horn and its pin go on from +Y at the back)
    for s, yr, sides in (("n", (-CK[1], -CK[0]), (("palm", (-TX, -f.POST_X0)), ("back", (f.POST_X0, TX)))),
                         ("p", CK, (("palm", (-TX, -f.POST_X0)),))):
        for sx, xr in sides:
            box(xr, yr, (z_plinth - 0.3, f.Z_CHEEK0 + 0.5), "join", b, f"Post_{s}_{sx}")
        # palm half only up to below the knuckle: the cheeks are inside the finger's width now, and the proximal's
        # palm face sweeps down to z MCP - R (52.5 at MCP 91 deg) beyond r 8.4 as it flexes (a square corner at
        # x -10 stopped it at MCP 60 deg)
        zp = f.Z_MCP - R - RG - 0.4                                   # 51.7
        if s == "n":                                                  # both posts: plain blocks, bridged
            box((-TX, 0.3), yr, (f.Z_CHEEK0, zp), "join", b, f"Cheek_{s}_palm")
            box((0.0, TX), yr, (f.Z_CHEEK0, f.Z_MCP), "join", b, f"Cheek_{s}_back")
        else:
            # +Y has only the palm post (the horn goes on from +Y at the back): every underside rises at 45 deg
            # from that post to the knuckle round, else the slicer sees a floating cantilever
            x0 = -f.POST_X0
            # X2: the round stood on a ~1 mm neck (only its bottom point on X1's 45 deg strip). Now one block under the
            # whole back half of the round, as on -Y, its underside at 45 deg from the palm post up to (TX, MCP); the
            # slope stays above z 43.9, clear of the horn's path (hub top z 39) when it goes on from +Y
            z0 = (f.Z_MCP - (TX - x0)) if CHEEK_P_X2 else (f.Z_CHEEK0 - 0.5)     # X2 43.9, X1 45.7
            xs = x0 + (zp - z0)                                       # the slope reaches z 51.7 here
            if not CHEEK_P_X2:
                prism_xz([(-TX, f.Z_CHEEK0), (x0, f.Z_CHEEK0), (x0, z0), (xs, zp), (-TX, zp)], *yr, "join", b,
                         f"Cheek_{s}_palm")
            if CHEEK_P_X2 and CHEEK_P_X3:
                # X3: X2's single 45 deg line had to clear only the servo's top tab (x -5.55 .. -4.0, z 45.05) on
                # its way out along +Y; past it the servo is 44.4 at most, so the underside rises at RISE_X3 from
                # XK_X3. The neck (palm block corner (-0.3, zp) to the underside) grows from 1.06 to ~2.0 mm
                xb = -0.3
                tk = math.tan(math.radians(RISE_X3))
                zk = z0 + (XK_X3 - x0)
                u = lambda x: zk + (x - XK_X3) * tk                      # noqa: E731  underside past XK_X3
                xs3 = XK_X3 + (zp - zk) / tk                              # where it reaches the palm block top
                prism_xz([(-TX, f.Z_CHEEK0), (x0, f.Z_CHEEK0), (x0, z0), (XK_X3, zk), (xs3, zp), (-TX, zp)], *yr,
                         "join", b, f"Cheek_{s}_palm_x3")
                prism_xz([(xb, u(xb)), (TX, u(TX)), (TX, f.Z_MCP), (xb, f.Z_MCP)], *yr, "join", b, f"Cheek_{s}_back")
                # brace in the +Y tongue layer (mirror of the -Y MCPStop's place): from the palm wall to the ray at
                # BRACE_A_X3, between the underside and zp; the spur / MCP lever only sweep CCW of -82 deg, the
                # tongue round stays inside r 8.4, the horn-rod pin head stays at x > 3.5
                ca, sa = math.cos(math.radians(BRACE_A_X3)), math.sin(math.radians(BRACE_A_X3))
                r_top = (f.Z_MCP - zp) / -sa
                r_bot = r_top
                while f.Z_MCP + (r_bot + 0.05) * sa > u(r_bot * ca):      # walk down the ray to the underside
                    r_bot += 0.05
                r_bot += 0.3                                              # overlap into the underside line
                pb = (r_bot * ca, f.Z_MCP + r_bot * sa)
                prism_xz([(-TX + 0.3, zp), (x0 - 0.3, zp), (x0 - 0.3, z0 - 0.3), (x0, z0), (XK_X3, zk),
                          (pb[0], u(pb[0])), (r_top * ca, zp)][::-1], TG[0], CK[0] + 0.3, "join", b, "Brace_p_x3")
            elif CHEEK_P_X2:
                prism_xz([(-TX, f.Z_CHEEK0), (x0, f.Z_CHEEK0), (x0, z0), (xs, zp), (-TX, zp)], *yr, "join", b,
                         f"Cheek_{s}_palm")
                xb = -0.3                                                 # overlaps the palm block by 1.5 in z
                prism_xz([(xb, z0 + (xb - x0)), (TX, f.Z_MCP), (xb, f.Z_MCP)], *yr, "join", b, f"Cheek_{s}_back")
            else:
                xa = xs - 0.4
                za = z0 + (xa - x0)
                prism_xz([(xa, za), (xa + (f.Z_MCP - za), f.Z_MCP), (0.0, f.Z_MCP), (xa, f.Z_MCP - 5.5)], *yr, "join",
                         b, f"Cheek_{s}_back")
        cyl_y(T, 0, f.Z_MCP, *yr, "join", b, f"Cheek_{s}_round")
        if CHEEK_P_X2 and CHEEK_P_X3:                                  # X3: fill the palm-side pocket under the round
            box((XL_FILL_X3, 0.3), yr, (zp - 0.3, f.Z_MCP), "join", b, f"Cheek_{s}_palm_fill")
    # -Y: the back post joins the cradle wall
    box((f.POST_X0, TX), (TAB_PLANE - 0.3, -CK[1] + 0.3), (z_plinth - 0.3, z_top), "join", b, "Post_n_back_web")
    box((-TX, -f.POST_X0), (TAB_PLANE - 0.3, -CK[1] + 0.3), (z_plinth - 0.3, z_top), "join", b, "Post_n_palm_web")
    # palm wall across the full width (joins both cheeks; below the proximal's palm sweep, clear of the servo channel)
    box((-TX, -f.POST_X0), (-CK[1], CK[1]), (z_plinth - 0.3, f.Z_MCP - R - RG - 0.4), "join", b, "PalmWall")
    # extension stop under the proximal: the -Y tongue's spur meets the -82 deg face. -Y only: carried by the -Y
    # cheek (bridged to +Y it had nothing under its +Y end: the slicer flagged a floating cantilever, 2026-11-28)
    prism_xz(sector(0, f.Z_MCP, R + RG, 12.0, -112.0, f.POCKET0), -CK[0] - 0.3, -TG[0], "join", b, "MCPStop")
    # 45 deg undersides past the dovetail head (prints dovetail down without supports)
    hw = f.DT['dt_top'] / 2
    for s_, nm in ((-1, "n"), (1, "p")):
        yh = dt_y + s_ * hw
        far = (y_lo - 1.0) if s_ < 0 else (y_hi + 1.0)
        prism_yz([(yh, f.RAIL_TOP), (far, f.RAIL_TOP + abs(far - yh)), (far, f.DT['dt_h']), (yh, f.DT['dt_h'])],
                 -TX - 1, TX + 1, "cut", b, f"Underside45_{nm}")
        prism_yz([(yh - s_ * 0.3, f.RAIL_TOP - 0.3), (yh + s_ * (f.Z_HEAD - f.RAIL_TOP), f.Z_HEAD), (yh - s_ * 0.3, f.Z_HEAD)],
                 -TX, TX, "join", b, f"HeadFillet45_{nm}")
    # cuts: servo pocket (the case hangs -Y of the tab plane), tab pilots, MCP stub holes, B0
    box((-f.CASE['x'] - f.SERVO_CLR, f.CASE['x'] + f.SERVO_CLR), (CASE_BOT - f.SERVO_CLR, TAB_PLANE + 0.1),
        (ZS + f.CASE['z0'] - f.SERVO_CLR, ZS + f.CASE['z1'] + f.SERVO_CLR), "cut", b, "ServoPocket")
    for k, dz in (("lo", -19.95), ("hi", 8.55)):
        cyl_y(1.6, 0, ZS + dz, TAB_PLANE - 7.0, TAB_PLANE + 0.1, "cut", b, f"ServoTabPilot_{k}")
    teardrop_y(TURN, 0, f.Z_MCP, -W2 - 1, W2 + 1, b, "MCPStubTurn", apex=(0, 1))
    teardrop_y(TURN, B0[0], B0[1], CK[0] - 0.5, W2 + 0.5, b, "B0Turn", apex=(0, 1))
    teardrop_y(PRESS, B0[0], B0[1], -W2 - 0.5, -CK[0] + 0.5, b, "B0Press", apex=(0, 1))
    return dict(y_lo=y_lo, y_hi=y_hi, dt_y=dt_y, z_plinth=z_plinth)


def servo():
    c("component.activate", component=0)
    c("file.insert_step", path="base/feetech_scs0009/LIB-0010_servo-scs0009.step", name="LIB-0010_servo-scs0009")
    c("occurrence.move", occurrence="LIB-0010_servo-scs0009:1", move_grounded=True, matrix=SERVO_MATRIX)


SERVO_MATRIX = [[-1, 0, 0, 0], [0, 1, 0, fx(SERVO_TY)], [0, 0, -1, fx(ZS - 5.7)]]


def build():
    A.comps.clear()
    A.header()
    fl3.check()
    for name, expr, why in [
        ("press_hole", f"{PRESS} mm", "printed D3.1 pin pressed into a printed hole (CLAUDE.md: pin + 0.1, glue if loose)"),
        ("turn_hole", f"{TURN} mm", "printed D3.1 pin turning in a printed hole (0.15 per side)"),
        ("layer_gap", f"{f.SG} mm", "cheek / tongue / link layer to layer"),
        ("knuckle_gap", f"{RG} mm", "radial gap around the rounded knuckle ends"),
        ("link_t", f"{LA[1] - LA[0]} mm", "link, rod and horn thickness (centre layers A / B)"),
        ("link_w", f"{2 * BAR} mm", "link and rod width (bosses D6.8 at the pins)"),
        ("sweep_clr", f"{SWEEP_CLR} mm", "a link's outline to the slot it runs in"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why)
    base()
    proximal()
    middle()
    distal()
    horn()
    bar('link1', 'L1', B0, M1, LA)
    bar('link2', 'L2', P1, D1, LB)
    bar('rod', 'R', H0, LW, LB)
    dummy()
    # pins: knuckle stubs (press in the child's tongue from its inner face out to 0.1 under the cheek face)
    for j, inst in enumerate(('MCP', 'PIP', 'DIP')):
        z = f.ZJ[j]
        pin('pin_stub', f'{inst}p', 0.0, z, TG[0], W2 - PIN_END)
        pin('pin_stub', f'{inst}n', 0.0, z, -W2 + PIN_END, -TG[0])
    for inst, p in (('M1', M1), ('D1', D1), ('L', LW)):
        pin('pin_tongue', inst, p[0], p[1], -TG[1] + 0.05, TG[1] - 0.05)
    for inst, p in (('B0', B0), ('P1', P1)):
        pin('pin_cheek', inst, p[0], p[1], -W2 + PIN_END, W2 - PIN_END)
    pin('pin_horn', 'H', H0[0], H0[1], LA[0], LB[1] + f.HEAD_GAP, head=H_HEAD)
    servo()
    # joints
    c("component.activate", component=0)
    o = A.occ
    fr = o('base', 'F')
    lim = finger_limits()
    f.rev_y("MCP", fr, o('proximal', 'P'), f.ZJ[0], limits=lim[0])
    f.rev_y("PIP", o('proximal', 'P'), o('middle', 'M'), f.ZJ[1], limits=lim[1])
    f.rev_y("DIP", o('middle', 'M'), o('distal', 'D'), f.ZJ[2], limits=lim[2])
    f.rev_y("HORN", fr, o('horn', 'S'), SV[1], x=SV[0], limits=HORN_STOP)
    f.rev_y("H", o('horn', 'S'), o('rod', 'R'), H0[1], x=H0[0])
    f.rev_y("L", o('rod', 'R'), o('proximal', 'P'), LW[1], x=LW[0])
    f.rev_y("B0", fr, o('link1', 'L1'), B0[1], x=B0[0])
    f.rev_y("M1", o('link1', 'L1'), o('middle', 'M'), M1[1], x=M1[0])
    f.rev_y("P1", o('proximal', 'P'), o('link2', 'L2'), P1[1], x=P1[0])
    f.rev_y("D1", o('link2', 'L2'), o('distal', 'D'), D1[1], x=D1[0])
    rig = [(o('proximal', 'P'), o('pin_stub', 'MCPp')), (o('proximal', 'P'), o('pin_stub', 'MCPn')),
           (o('middle', 'M'), o('pin_stub', 'PIPp')), (o('middle', 'M'), o('pin_stub', 'PIPn')),
           (o('distal', 'D'), o('pin_stub', 'DIPp')), (o('distal', 'D'), o('pin_stub', 'DIPn')),
           (o('middle', 'M'), o('pin_tongue', 'M1')), (o('distal', 'D'), o('pin_tongue', 'D1')),
           (o('proximal', 'P'), o('pin_tongue', 'L')), (fr, o('pin_cheek', 'B0')), (o('proximal', 'P'), o('pin_cheek', 'P1')),
           (o('horn', 'S'), o('pin_horn', 'H')), (fr, o('dummy', 'X'))]
    for a, bb in rig:
        f.rigid(a, bb)
    A.finish()
    return f.cmds


if __name__ == '__main__':
    build()
    print(A.write(), len(f.cmds), 'steps; lengths', {k: round(v, 3) for k, v in fl3.lengths(Q).items()},
          'limits', [tuple(round(x, 1) for x in l) for l in finger_limits()])
