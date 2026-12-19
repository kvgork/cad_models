"""Generate the v5c thumb print kit (GRIP-9029): the T1 thumb concept (concepts/v5_hand/THUMB.md, gen_v5_thumb.py)
built on the CURRENT v5b X2 parts (user 2026-12-12: "Work on the thumb version of v5b"; chosen: "Printable thumb kit",
thumb "T1 fixed base", inputs "Knobs (concept)").

    python3 articulated_finger/tools/gen_v5c.py            writes v5c_thumb-manual/cad/GRIP-9029_assy-thumb-manual.json
    python3 articulated_finger/tools/verify_v5c.py         builds the .sc + exports, then checks

What it is (assembly frame = the thumb's own v5 frame, as v5b: finger up +Z, palm side -X, MCP centre (0, 0, 60.5);
the hand pose thumbv5.POSE maps it into the palm frame, only the base uses it):
  - finger, fork, cap, crank, links, rods, pins and the three hand shafts: v5b X2's own parts, unchanged (same
    gen_v5 functions with gen_v5's v5b X2 numbers: same STL files as v5b, checked byte for byte by the verifier);
  - frame GRIP-0239: v5b's frame (bores, brake leaves, sway tower, stop pads) at the lane width 27 (v5b: 30), without
    the tester dovetail and floor (the brick mounts on its base), plus 3 M3 through holes (counterbored on the -Y face)
    for the base screws in the solid block under the lowest bore;
  - knobs GRIP-0240 (x2, knuckle shafts) / GRIP-0241 (curl shaft): replace v5b's levers on the same square ends, all
    three 0.5 behind the frame back (they hold each shaft's axial play to -0.5 / +0.1, as v5b X2's levers);
    GRIP-0241 has v5b X2's curl-lever sleeve (D14.2 over the drum end);
  - base GRIP-0242: the concept's T1 wedge between the brick's +Y face and the palm side face (thumbv5.POSE, the palm
    face and its two M3 insert holes unchanged), carried on behind the palm back (palm x 35.3 -> 46: the brick's own
    reach there, nothing of the H2 / H3 palm) so that it holds three M3 heat-set inserts for the brick screws.
gen_v5.py is not changed: gen_v5.build('b') runs with these hooks set for the duration of the build (restored after):
  Kit / _KIT_V5 -> KitC   (v5b X2 gates on `type(A) is _KIT_V5`: the v5c kit gets every v5b X2 part)
  frame_common  -> gen_v5_thumb.frame_common_thumb (no dovetail / floor), HWB -> HW (27 wide)
  frame_b       -> frame_c (v5b frame + the base screw holes)
  shaft_b       -> shaft_c (v5b's shaft, knobs instead of levers)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_v5 as v5  # noqa: E402
import gen_v5_thumb as th  # noqa: E402
import thumbv5 as tm  # noqa: E402
import finger_common as f  # noqa: E402
from finger_common import c, box, cyl_y, prism_yz, fx  # noqa: E402

cyl_x = v5.cyl_x
g = v5.g
VDIR = 'articulated_finger/v5c_thumb-manual'
ASSY = 'GRIP-9029'
PN_C = {'frame': 'GRIP-0239', 'lever': 'GRIP-0240', 'lever_curl': 'GRIP-0241', 'base': 'GRIP-0242'}

# ---- knobs (the concept's D14 knobs on v5b's shafts; same plane as v5b X2's levers: XB + 0.5)
KNOB_D, KNOB_T = 14.0, 8.0          # knuckle knob: |y| 6.2 + 7 = 13.2 inside the brick's 13.5; centres 20.6 apart
FLUTE_D, FLUTES = 3.0, 6            # grip flutes on the rim, clocked to the square (both knuckle knobs are one part)
CKNOB_D, CKNOB_T = v5.CURL_HUB['d'], 10.0   # curl knob: D14.2 = v5b X2's sleeve (0.9 wall over the D12.4 bore)
FLUTE_FLOOR = 0.5                   # curl knob: flutes start this far behind the bore floor (they would cut the 0.9 wall)
SQ_END = 0.1                        # square hole runs this far past the shaft's square end (blind; v5b levers: through)

# ---- base: the concept's T1 wedge (gen_v5_thumb.BASE_RECT, SLAB_*) + the part behind the palm back
PALM_FACE_Y = th.PALM_FACE_Y        # 13.6: drawn 0.1 off the palm side face (palm frame)
BRICK_FACE_Y = th.BRICK_FACE_Y      # 13.6: drawn 0.1 off the brick's +Y face (local frame)
PALM_X0 = th.BASE_RECT[0][0]        # 13.7: palm-face rectangle front (the v5 lane frame's solid spine)
PALM_X1 = 46.0                      # concept 35.3 (the palm back): carried on behind the palm, inside the brick's own reach
#                                     (its lowest corner is at palm x 46.5); the H2 / H3 palm has nothing there
PALM_Z = th.BASE_RECT[1]            # (-15, 45): palm z of the face (the H2 / H3 riser sits under z -15)
SLAB_X, SLAB_Z = th.SLAB_X, th.SLAB_Z
MOUNT_HOLES = th.MOUNT_HOLES        # palm (x, z) of the 2 palm-face insert holes: unchanged (hand interface)
INSERT = th.INSERT                  # D4.0 x 6: M3 heat-set insert, 4 long (NEEDS CHECK against the insert bought)
INSERT_LEAD = 0.5                   # 45 deg lead-in at each insert hole mouth (the palm face is the base's bed face)
# ---- brick-to-base screws: M3 through the frame from its -Y face into inserts in the base. Only the block under the
# lowest bore is solid across the whole width (the bores and brake windows run through every x); z <= -4.3 keeps
# 1.3 mm under the lowest brake leaf's root (z -3.0).
SCREWS = ((19.5, -6.0), (28.5, -6.0), (24.0, -12.5))   # local (x, z): a triangle, 9 x 6.5
CLEAR_D = 3.4                       # M3 clearance (ISO 273 medium)
CBORE = (6.2, 3.5)                  # counterbore for an ISO 4762 M3 head (D5.5 x 3) on the brick's -Y face
SCREW_L = 30.0                      # M3 x 30: from the counterbore floor (y -10) through the brick, 6.4 into the base
B_INSERT = (4.0, 8.0)               # insert hole in the base: D4.0, 8 deep (insert 4 + the screw tip 2.4 past it + 1.6)
WALL_MIN = 1.6                      # base wall round each brick-insert hole (checked in the generator)

_orig = {}


class KitC(v5.Kit):
    """gen_v5.Kit for the v5c folder: v5b X2's part numbers, v5c's new parts (PN_C)."""

    def __init__(self, key='b'):
        assert key == 'b'
        f.Assy.__init__(self, VDIR, ASSY, {**v5.PN_COMMON, **v5.PN_V['b'], **v5.PN_B_X2, **PN_C})
        self.key = 'b'
        self.early = set()

    def finish(self):
        """Called by gen_v5.build after the joints: the base (rigid to the frame), then v5's metadata + exports."""
        base_c(self)
        c("component.activate", component=0)
        f.rigid(self.occ('base', 'B'), self.occ('frame', 'G'))
        super().finish()


def T_pose():
    return tm.pose_matrix(tm.POSE)


def mat34(Tm):
    return [[round(float(Tm[r][k]), 12) for k in range(4)] for r in range(3)]


def frame_c(A):
    """v5b's frame (with the hooks: 27 wide, no dovetail) + the three base-screw holes along Y, counterbored on -Y.
    The frame prints on its back (+X down): the holes are teardrops pointing -X (up in print)."""
    n = _orig['frame_b'](A)
    hw = v5.HW
    for k, (x, z) in enumerate(SCREWS):
        f.teardrop_y(CLEAR_D, x, z, -hw - 0.5, hw + 0.5, n, f"BaseScrew_{k}", apex=(-1, 0))
        f.teardrop_y(CBORE[0], x, z, -hw - 0.5, -hw + CBORE[1], n, f"BaseScrewCbore_{k}", apex=(-1, 0))
    return n


def shaft_c(A, i, K):
    """gen_v5.shaft_b's shaft, step for step (same body: the v5b X2 file), then a knob instead of the lever."""
    M, ARM, FLANGE = v5.M, v5.ARM, v5.FLANGE
    sv, xa = M.S[i], ARM[i]
    axis = (sv['y'], v5.ZM + sv['z'])
    lx = v5.LEVER_X[i]
    n = A.new(v5.DRIVE[i], 'S')
    prism_yz(g.hull(g.circle(axis, 4.2) + g.circle((K[1], K[2]), 2.6)), xa[0], xa[1], "new", n, f"{n}_arm")
    if xa[1] < FLANGE[0] - 0.5:
        cyl_x(8.4, *axis, xa[0], FLANGE[0], "join", n, f"{n}_hub")
        cyl_x(2 * v5.FOOT_R, *axis, xa[0], xa[1], "join", n, f"{n}_foot")
        c("solid.cone", diameter=f"{2 * FLANGE[2]} mm", top_diameter="8.4 mm", height=f"{fx(FLANGE[2] - 4.2)} mm",
          base=[fx(FLANGE[0] + 0.01), fx(axis[0]), fx(axis[1])], axis=[-1, 0, 0], operation="join", targets=[n], name=f"{n}_flange_cone")
        cyl_x(2 * FLANGE[2], *axis, FLANGE[0], FLANGE[1], "join", n, f"{n}_flange")
    else:
        cyl_x(8.4, *axis, xa[0], FLANGE[1], "join", n, f"{n}_hub")
        c("solid.cone", diameter=f"{2 * FLANGE[2]} mm", top_diameter=f"{fx(2 * (FLANGE[2] - (xa[1] - xa[0])))} mm",
          height=f"{fx(xa[1] - xa[0])} mm", base=[fx(xa[1] + 0.01), fx(axis[0]), fx(axis[1])], axis=[-1, 0, 0], operation="join",
          targets=[n], name=f"{n}_flange_cone")
        cyl_x(2 * FLANGE[2], *axis, xa[1], FLANGE[1], "join", n, f"{n}_flange")
    xd = lx[0] - 0.2
    cyl_x(v5.DRUM_D, *axis, FLANGE[1] - 0.3, xd - 1.0, "join", n, f"{n}_drum")
    c("solid.cone", diameter=f"{v5.DRUM_D} mm", top_diameter=f"{v5.DRUM_D - 2.0} mm", height="1 mm",
      base=[fx(xd - 1.01), fx(axis[0]), fx(axis[1])], axis=[1, 0, 0], operation="join", targets=[n], name=f"{n}_drum_leadin")
    prism_yz(v5.square(axis, v5.SQ, v5.lever_dir(i)), xd - 0.3, lx[1], "join", n, f"{n}_square")
    cyl_x(v5.PRESS, K[1], K[2], xa[0] - 0.5, xa[1] + 0.5, "cut", n, f"{n}_K_press")
    c("solid.cone", diameter=f"{v5.PRESS + 0.6} mm", top_diameter=f"{v5.PRESS} mm", height="0.3 mm",
      base=[fx(xa[0] - 0.01), fx(K[1]), fx(K[2])], axis=[1, 0, 0], operation="cut", targets=[n], name=f"{n}_K_leadin")
    knob(A, i, axis)
    return n


def knob_x(i):
    """(front, back, bore end or None) of knob i along X."""
    x0 = v5.XB + v5.CURL_HUB['gap']                      # 0.5 off the frame back, as v5b X2's lever hubs / sleeve
    if i < 2:
        assert abs(x0 - v5.LEVER_X[i][0]) < 1e-9          # the knuckle levers' plane: same shaft play -0.5 / +0.1
        return x0, x0 + KNOB_T, None
    return x0, x0 + CKNOB_T, v5.LEVER_X[2][0]           # curl: sleeve over the drum to the drum end + 0.2 (as GRIP-0236)


def knob(A, i, axis):
    """Knuckle knob (GRIP-0240, i 0 / 1): disc, flutes, blind square hole. Curl knob (GRIP-0241): D14.2 body with
    GRIP-0236's drum bore in front, flutes only behind the bore floor, blind square hole. Both print on their back face."""
    d = v5.lever_dir(i)
    x0, x1, xbore = knob_x(i)
    curl = i == 2
    kn = A.new('lever_curl' if curl else 'lever', f'V{i}')
    dia = CKNOB_D if curl else KNOB_D
    cyl_x(dia, *axis, x0, x1, "new", kn, f"{kn}_disc")
    xf = (xbore + FLUTE_FLOOR) if curl else x0 - 0.5
    for j in range(FLUTES):
        a = math.radians(d + 30.0 + 60.0 * j)
        cyl_x(FLUTE_D, axis[0] + dia / 2 * math.cos(a), axis[1] + dia / 2 * math.sin(a), xf, x1 + 0.5, "cut", kn, f"{kn}_flute_{j}")
    if curl:
        cyl_x(v5.CURL_HUB['bore'], *axis, x0 - 0.5, xbore, "cut", kn, f"{kn}_drum_bore")
    prism_yz(v5.square(axis, v5.SQ_HOLE, d), (xbore - 0.5) if curl else x0 - 0.5, v5.LEVER_X[i][1] + SQ_END, "cut", kn, f"{kn}_square_hole")
    return kn


# ---------------------------------------------------------------- base (built in the local frame)
def _base_contains(L):
    """The base solid (analytic): the local slab and the palm-face prism (palm frame) at once."""
    Tm = T_pose()
    q = (Tm @ np.append(L, 1.0))[:3]
    return (SLAB_X[0] < L[0] < SLAB_X[1] and L[1] > BRICK_FACE_Y and SLAB_Z[0] < L[2] < SLAB_Z[1]
            and PALM_X0 < q[0] < PALM_X1 and q[1] > PALM_FACE_Y and PALM_Z[0] < q[2] < PALM_Z[1])


def screw_checks():
    """Generator asserts: each brick-insert hole has WALL_MIN of base round it over its depth, the screw reaches past
    the insert, and the brick-insert holes keep clear of the palm-face insert holes."""
    r = B_INSERT[0] / 2 + WALL_MIN
    for x, z in SCREWS:
        for y in np.linspace(BRICK_FACE_Y + 0.05, BRICK_FACE_Y + B_INSERT[1] + 0.5, 9):
            for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
                assert _base_contains(np.array([x + r * math.cos(a), y, z + r * math.sin(a)])), ('base wall', x, z, y)
    tip = -v5.HW + CBORE[1] + SCREW_L                       # screw tip (local y)
    assert BRICK_FACE_Y + INSERT[1] - 2.0 + 0.5 < tip < BRICK_FACE_Y + B_INSERT[1] - 1.0, tip
    Ti = np.linalg.inv(T_pose())
    for px, pz in MOUNT_HOLES:
        for t in np.linspace(0, INSERT[1], 7):
            p = (Ti @ np.array([px, PALM_FACE_Y + t, pz, 1.0]))[:3]
            for x, z in SCREWS:
                if BRICK_FACE_Y <= p[1] <= BRICK_FACE_Y + B_INSERT[1]:
                    assert math.hypot(p[0] - x, p[2] - z) > INSERT[0] / 2 + B_INSERT[0] / 2 + 1.5, ('holes meet', px, pz, x, z)
    return tip


def base_c(A):
    """GRIP-0242: slab (local) intersected with the palm-face prism (palm frame, moved into the local frame by the
    inverse pose); palm-face insert holes (palm frame), brick-insert holes along local Y."""
    Ti = np.linalg.inv(T_pose())
    n = A.new('base', 'B')
    box(SLAB_X, (BRICK_FACE_Y, 80.0), SLAB_Z, "new", n, f"{n}_slab")
    pp = f"{n}_palm_prism"
    box((PALM_X0, PALM_X1), (PALM_FACE_Y, 90.0), PALM_Z, "new", pp, pp)
    c("solid.move", bodies=[pp], matrix=mat34(Ti), name=f"{pp}_move")
    c("solid.combine", target=n, tools=[pp], operation="intersect", name=f"{n}_wedge")
    for k, (x, z) in enumerate(MOUNT_HOLES):        # palm face: the hand interface (concept positions, D4 x 6)
        h = f"{n}_palm_insert_{k}"
        c("solid.cylinder", diameter=f"{fx(INSERT[0])} mm", height=f"{fx(INSERT[1] + 0.5)} mm", base=[fx(x), fx(PALM_FACE_Y - 0.5), fx(z)],
          axis=[0, 1, 0], operation="new", body_name=h, name=h)
        c("solid.cone", diameter=f"{fx(INSERT[0] + 2 * INSERT_LEAD + 1.0)} mm", top_diameter=f"{fx(INSERT[0])} mm",
          height=f"{fx(INSERT_LEAD + 0.5)} mm", base=[fx(x), fx(PALM_FACE_Y - 0.5), fx(z)], axis=[0, 1, 0], operation="join",
          targets=[h], name=f"{h}_lead")
        c("solid.move", bodies=[h], matrix=mat34(Ti), name=f"{h}_move")
        c("solid.combine", target=n, tools=[h], operation="cut", name=f"{h}_cut")
    for k, (x, z) in enumerate(SCREWS):             # brick face: inserts for the screws through the frame
        cyl_y(B_INSERT[0], x, z, BRICK_FACE_Y - 0.5, BRICK_FACE_Y + B_INSERT[1], "cut", n, f"{n}_brick_insert_{k}")
        c("solid.cone", diameter=f"{fx(B_INSERT[0] + 2 * INSERT_LEAD + 1.0)} mm", top_diameter=f"{fx(B_INSERT[0])} mm",
          height=f"{fx(INSERT_LEAD + 0.5)} mm", base=[fx(x), fx(BRICK_FACE_Y - 0.5), fx(z)], axis=[0, 1, 0], operation="cut",
          targets=[n], name=f"{n}_brick_insert_lead_{k}")
    return n


def base_volume_mc(n=400000, seed=1):
    """Analytic base volume before holes (Monte Carlo over its local bounding box): the verifier's expected value."""
    rng = np.random.default_rng(seed)
    lo = np.array([SLAB_X[0], BRICK_FACE_Y, SLAB_Z[0]])
    hi = np.array([SLAB_X[1], 60.0, SLAB_Z[1]])
    P = lo + rng.random((n, 3)) * (hi - lo)
    Tm = T_pose()
    q = P @ Tm[:3, :3].T + Tm[:3, 3]
    m = ((q[:, 0] > PALM_X0) & (q[:, 0] < PALM_X1) & (q[:, 1] > PALM_FACE_Y) & (q[:, 2] > PALM_Z[0]) & (q[:, 2] < PALM_Z[1]))
    return float(m.mean() * np.prod(hi - lo))


def build():
    """gen_v5.build('b') with the v5c hooks (restored afterwards). Returns (A, info) like gen_v5.build."""
    screw_checks()
    keep = dict(Kit=v5.Kit, _KIT_V5=v5._KIT_V5, frame_common=v5.frame_common, HWB=v5.HWB, frame_b=v5.frame_b, shaft_b=v5.shaft_b)
    _orig['frame_b'] = v5.frame_b
    v5.Kit = v5._KIT_V5 = KitC
    v5.frame_common = th.frame_common_thumb
    v5.HWB = v5.HW
    v5.frame_b = frame_c
    v5.shaft_b = shaft_c
    try:
        A, info = v5.build('b')
    finally:
        for k, v in keep.items():
            setattr(v5, k, v)
    info['T'] = T_pose()
    return A, info


def model():
    return v5.M_B


def write():
    A, info = build()
    return A, info, A.write()


if __name__ == '__main__':
    A, info, js = write()
    print(js, len(f.cmds), 'steps')
    print('screw tip y', round(screw_checks(), 2), 'base volume (MC, no holes)', round(base_volume_mc(), 1))
