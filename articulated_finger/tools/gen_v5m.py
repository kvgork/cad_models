"""Concept v5m: the v5b finger with metal hardware (concept stage: NO part numbers for the printed parts, NO exports).

User (2026-12-08): "Research a new concept to make the fingers from better materials, check the BOM from the amazinghand
for ideas" (concepts/v5_materials/RESEARCH.md), then "ok go for m3, then make the design in cad. Make sure to add the
materials also as separate parts so they can be reused, like the pins and the ball-joint rods".

    python3 articulated_finger/tools/gen_v5m.py               concepts/v5_materials/cad/v5m_metal-hardware.json
    python3 articulated_finger/tools/verify_v5m.py            (builds the .sc, then checks)
    python3 articulated_finger/tools/gen_v5m.py --pictures    docs/*.png from the built .sc

How it is built (gen_v5.py is not changed; v5a / v5b regenerate byte-identical):
  gen_v5.build('b') makes the whole v5b finger + manual brick with these hooks:
    Kit              -> HwKit: concept names, no part numbers, no exports; the pins become purchased components
    v5.M             -> M (below): v5b's Lane with the ball centres moved for bought ball joints (finger joints, stops,
                        lane pitch unchanged; only the rod-end points, so the rod lengths and hand-shaft angles change)
    hole sizes       -> PRESS 3.1 / TURN 3.02 for Ø3 steel dowels (every v5 pin hole keeps its place and its role)
    g.pin, c5.pin_y  -> the 12 plain printed pins become ISO 8734 dowels (base/, LIB parts) at the same axes;
                        the 5 headed pins become ball studs (bought ball + M2 screw) of the ball joints
    rods             -> M2 threaded rod + 2 bought M2 ball joints (L19 sockets) + lock nuts; the curl rod (26.6 between
                        centres) is too short for two full joints: both sockets cut to 12 (see README)
    proximal         -> lug ball seats tilted (LUG_TILT) + tapped M2; Q access holes 3.4 (a 3.0 dowel goes through)
    fork             -> printed journal gone: Ø6 shaft pressed into the bridge; lobes narrowed for the sockets;
                        flex-stop lip re-aimed at the ball collar; cap -> clamp collar with a 2.5 x 8 PT screw
    frame            -> tower widened behind the fork; 2 iglidur GFM-0608-04 bushings in counterbores
    hand shafts      -> K ball studs tapped M2; levers held by a 2.5 x 6 PT screw + DIN 9021 washer
  The base parts (STEP + STL) are made by tools/gen_base_hardware.py; their part numbers come from PARTS.md.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v5 as v5  # noqa: E402
from finger_common import c, fx  # noqa: E402
sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import gen_base_hardware as hw  # noqa: E402

CDIR = 'articulated_finger/concepts/v5_materials'
NAME = 'v5m_metal-hardware'
SCRATCH = os.environ.get('V5M_SCRATCH', os.path.join(__import__('tempfile').gettempdir(), 'v5m_scratch'))   # generated scripts, STLs
g, c5 = v5.g, v5.c5
ZM = v5.ZM

# ---------------------------------------------------------------- model: v5b's lane, rod ends moved for the joints
BJ = hw.BJ
SEAT = 0.05                    # every seated purchased part is drawn this far off its seat (the checks read the seat)
COLLAR = BJ['collar']          # ball centre to the collar's end face (2.9)
XE_K = -5.2 - COLLAR - SEAT    # knuckle shafts' arm front stays at -5.2: ball centre 2.95 in front (v5b: -7.0)
XE_C = 1.5 - COLLAR - SEAT     # curl shaft's arm front stays at 1.5 (v5b: -0.3)
K1_OUT = 2.2                   # K1 (rod 1) ball 2.2 further out on a printed boss: its horn-end socket and rod 0's
#                                sit in one plane otherwise and touch at sway > +17 (and the K2 screw head at < -17)
K1_BOSS_D = 6.0                # boss under the K1 ball (M2 tapped through it)
Y_L = 6.2 + COLLAR             # lug ball centres: the inner collar on the proximal arm's outer face (y 6.2) (v5b 8.5)
M = m5.Lane('V5M', [dict(y=6.2, z=-55.0, r=10.5, mid=180.0, xe=XE_K), dict(y=-6.2, z=-38.5, r=10.5, mid=0.0, xe=XE_K - K1_OUT),
                    dict(y=6.2, z=-22.0, r=6.5, mid=180.0, xe=XE_C)], Y_L=Y_L, pitch=28.0, R_E=v5.R_E)
# lug stud axes tilted about X (proximal frame, deg, outward end toward -Z): a stud square to the fork plane swings
# 27 / 30 deg against the rod at sway +-20 (the rod leans in y); tilted, both ends of the sway range share it (21 deg)
LUG_TILT = (-6.5, -9.5)
SWING_MAX = 25.9               # ball joint swing (socket face edge on a ball collar, from Pollen's model; UNVERIFIED)

# ---------------------------------------------------------------- holes for steel dowels
PRESS3 = 3.1                   # Ø3 m6 dowel pressed into a printed hole: drawn pin + 0.1 (cad-print-kit; prints 0.1-0.2
#                                small, so ~0.0-0.1 interference); CA glue if loose. NEEDS PRINT TEST (coupon 2.9 / 3.0 / 3.1)
TURN3 = 3.02                   # turning hole, drawn at its finished size: print, then ream Ø3.0 H7 and run the pin in
#                                (an m6 pin in a plain H7 hole is a transition fit, too tight to turn). NEEDS PRINT TEST
PRESS2 = 2.1                   # Ø2 dowel (E ball axle) pressed into the crank plates
TAP_M2 = 1.6                   # M2 tapped in the print (AmazingHand: drill Ø1.5 / 1.6, tap M2). NEEDS PRINT TEST
PT_PILOT = 1.9                 # 2.5 PT screw pilot (0.75 d, Boellhoff for PA / PET; PETG not listed)
PT_CLEAR = 2.8                 # 2.5 PT screw clearance
ACCESS = 3.4                   # Q access holes in the proximal's outer wall (a 3.0 dowel goes in through them)
MCP_STUB_OUT = 0.25            # MCP stubs (3 x 4, v5b printed 3.9) stand 0.25 proud of the fork cheeks: their inner
#                                ends stay 0.35 inside the proximal arm, clear of the E socket at sway 20 / MCP 20 /
#                                PIP 90 (0.2 deep with the inner end where v5b's was); so they press into the cheek
#                                (2.0 long) and turn in the arm (1.45), the reverse of v5b
MCP_RING = (5.0, 0.15)         # thrust ring on each proximal arm's outer face round the MCP stub (v5b MCP X2 idea)
Q_STUB = 4.0                   # Q: two 3 x 4 dowels (press in each arm, turn in its crank plate, 0.05 inside the arm's
#                                outer face), not v5b X2's one axle: the curl rod's E socket swings through the middle
#                                of a through axle at MCP 89.5 / PIP 90 (0.15 mm3 overlap with a 3 x 12)
M1_ACCESS_PIP = 35.0           # M1 dowel goes in with the middle at PIP 35 (its pin furthest dorsal); a round dowel
#                                still grazes the proximal's dorsal wall edges there (v5b's pin has flats), so both walls
#                                get a Ø3.4 notch on that line (0.4 deep at the edge)

# ---------------------------------------------------------------- MCP stops with bought rod ends
# v5b's flexion stop (lug pin shank on a thin lip of the fork lobe) cannot stay: at MCP 90 the lug's collar (and ball)
# sit in the same (x, z) and the same y layer as the knuckle rod's Ø4 socket shank at the straight pose (the printed
# v5b bar was 2.4 wide and just cleared). No lobe shape can hold both (tools: scratch lobe scan, README). v5m has no
# printed flexion stop at 90: the lip is removed, the lobe keeps v5b's front face and is narrowed so the socket heads
# pass; the first contact past 90 is reported by verify_v5m.py. DECISION FOR THE USER (README).
LOBE_Y = (6.5, 7.6)            # lobe in the cheek layer, narrowed: the socket head (y >= 7.85) passes outside it
CHEEK_FLAT = -2.8              # cheek palm side cut flat here (v5b round r 3.2): the socket shank passes it at MCP -2
LINK_GAP = 0.15                # dorsal link cut clear of the E socket's envelope (see link_relief)
WALL_RELIEF = 8.6              # proximal outer wall cut round each lug ball (socket head r 3.75 + 0.55)

# ---------------------------------------------------------------- the dowels (key, inst) -> base part, from v5's pin axes
DOWEL = {'pin_stub': 'dowel_3x6', 'pin_tongue': 'dowel_3x10', 'pin_cheek': 'dowel_3x18', 'pin_q': 'dowel_3x4',
         'pin_flex': 'dowel_3x4', ('pin_eb', 'B'): 'dowel_3x8', ('pin_eb', 'E'): 'dowel_2x8'}
STUD = ('pin_lug', 'pin_k')    # headed printed pins -> ball studs (ball + M2 screw)
RODKEY = {'rod_k0': 'rod_k0', 'rod_k1': 'rod_k1', 'rod_curl': 'rod_curl'}

# ---------------------------------------------------------------- sway journal
SHAFT_X = (18.0, 40.0)         # Ø6 x 22 shaft: front flush with the fork bridge, back 0.4 inside the collar
BRIDGE_RING_D = 8.2            # ring under the fork bridge round the shaft press bore (see fork_hook): its bottom
#                                (z 56.4) stays 0.28 over the frame's centre below it at every sway
FORK_BED_Z = v5.ZM + 3.2       # the fork's bed face (+Z, v5b print_orient)
SHAFT_PRESS = 6.1              # Ø6 shaft pressed into the fork bridge (3.4 deep; Loctite 648 if loose). NEEDS PRINT TEST
BUSH_BORE = 8.1                # GFM-0608-04 OD 8 pressed into the printed bore (vertical in print: prints ~7.9-8.0)
BUSH_CB = (12.4, 1.05)         # flange counterbores (diameter, depth): flange flush, 0.05 at the bottom
TOWER_W = 8.0                  # frame tower behind the fork widened to y +-8 / z +-8 (walls round the Ø12.4 counterbores)
COLLAR_X = (36.0, 41.2)        # clamp collar behind the frame (curl lever moved back to clear it, LEVER_C)
COLLAR_D, COLLAR_BORE = 12.0, 6.1
CLAMP = dict(y=(-3.5, 4.8), z=(2.5, 8.6), slit=1.0, axis_z=5.7, axis_x=38.6)   # lug on top; screw along +Y
LEVER_C = (v5.XB + 5.8, v5.XB + 5.8 + v5.LEVER_T)   # curl lever 0.8 further back (v5b XB + 5.0)
LEVER_SCREW_DEPTH = 6.0        # 2.5 x 6 PT screw pilot in the hand shaft's square end

HWLIST = []                    # every purchased component: dict(comp, key, role, holder, group, sub, origin, z)
PINS = []                      # dowels for the insertion / seat checks: (comp, axis, (c1, c2), lo, hi, d, holder key)
EXTRA_RIGID = []               # (holder occurrence, comp occurrence) for parts v5.build does not joint


# ---------------------------------------------------------------- small vector helpers
def unit(v):
    n = math.sqrt(sum(a * a for a in v))
    return tuple(a / n for a in v)


def add(p, v, s=1.0):
    return tuple(a + s * b for a, b in zip(p, v))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def frame(z, x_hint):
    z = unit(z)
    x = unit(add(x_hint, z, -dot(x_hint, z)))
    return x, cross(z, x), z


def matrix(origin, z, x_hint=None):
    """3x4 row-major placement: the part's local X, Y, Z -> world (12 decimals, as occurrence.move wants)."""
    if x_hint is None:
        x_hint = (1.0, 0.0, 0.0) if abs(z[0]) < 0.9 else (0.0, 0.0, 1.0)
    X, Y, Z = frame(z, x_hint)
    return [[round(X[r], 12), round(Y[r], 12), round(Z[r], 12), round(origin[r], 6)] for r in range(3)]


def lug_axis(i):
    """Outward stud axis at lug i (world, straight pose = proximal frame)."""
    a = math.radians(LUG_TILT[i])
    return (0.0, (-1.0, 1.0)[i] * math.cos(a), math.sin(a))


# ---------------------------------------------------------------- kit: concept names + purchased components
LABEL = {'frame': 'frame', 'fork': 'fork', 'cap': 'clamp-collar', 'proximal': 'proximal', 'middle': 'middle', 'distal': 'distal',
         'crank_p': 'crank-plate-p', 'crank_n': 'crank-plate-n', 'link_dorsal': 'link-dorsal', 'link2': 'link-dip',
         'drive_k0': 'hand-shaft-k0', 'drive_k1': 'hand-shaft-k1', 'drive_curl': 'hand-shaft-curl', 'lever': 'lever'}


class HwKit:
    """gen_v5's Assy interface: printed parts get concept names <label>_<inst>; pins, rods and studs are purchased
    components named <PN>_<name>_<inst> (component and body)."""

    def __init__(self, key):
        self.key, self.comps, self.pn = key, [], {}

    def cname(self, k, i):
        if k in DOWEL or (k, i) in DOWEL:
            return f"{hw.fname(DOWEL.get((k, i), DOWEL.get(k)))}_{i}"
        if k in STUD:
            return f"{hw.fname('screw_m2x8')}_{i}"
        if k in RODKEY:
            return f"{hw.fname(RODKEY[k])}_{i}"
        return f"{LABEL.get(k, k)}_{i}"

    def occ(self, k, i):
        return f"{self.cname(k, i)}:1"

    def new(self, k, i, grounded=False):
        c("component.activate", component=0)
        c("component.create", name=self.cname(k, i), activate=True, grounded=grounded)
        self.comps.append((k, i))
        return self.cname(k, i)

    def header(self):
        f.cmds.clear()
        c("document.metadata.set", values={"part_number": "CONCEPT-V5M", "description": "CONCEPT, V5B FINGER WITH METAL HARDWARE",
                                           "revision": "-", "project": "articulated_finger"})

    def finish(self):
        """gen_v5.build() calls this at its end: nothing (no exports); metadata() runs after the extras."""

    def metadata(self):
        c("component.activate", component=0)
        for k, i in self.comps:
            c("component.metadata.set", component=self.cname(k, i), part_number="-",
              description="CONCEPT PART (V5B GEOMETRY + STEEL HARDWARE SEATS)", bom_type="normal")
        for h in HWLIST:
            pn = hw.pn_of(h['key']) or 'LIB-XXXX'
            d = hw.SPECS[h['key']]['desc']
            if h['role'] == 'ball':
                d += ' (BALL; COUNTED WITH ITS SOCKET)'
            c("component.metadata.set", component=h['comp'], part_number=pn, description=d, bom_type="purchased")

    def write(self, path=None):
        out = path or f"{CDIR}/cad/{NAME}.json"
        os.makedirs(os.path.join(f.ROOT, os.path.dirname(out)), exist_ok=True)
        assert not any('export' in x['command'] for x in f.cmds)        # concept scripts never export
        with open(os.path.join(f.ROOT, out), 'w') as fh:
            fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in f.cmds) + '\n]\n')
        return out


def place(key, comp, origin, z, x_hint=None, sub='', role='part', holder=None, group=None):
    """Insert a base part's STEP as component `comp` (body renamed to comp) and place it: local Z along z."""
    c("component.activate", component=0)
    c("file.insert_step", path=hw.path(key, 'step', sub), name=comp)
    c("body.rename", body=hw.fname(key) + sub, name=comp)
    c("occurrence.move", occurrence=f"{comp}:1", move_grounded=True, matrix=matrix(origin, z, x_hint))
    HWLIST.append(dict(comp=comp, key=key, role=role, holder=holder, group=group, sub=sub, origin=origin, z=unit(z)))
    return comp


# ---------------------------------------------------------------- pin hooks: dowels and ball studs
def dowel(A, key, inst, axis, cc, lo, hi, holder):
    k = DOWEL.get((key, inst), DOWEL.get(key))
    s = hw.SPECS[k]
    mid = (lo + hi) / 2
    comp = A.cname(key, inst)
    o = (cc[0], mid, cc[1]) if axis == 'y' else (mid, cc[0], cc[1])
    place(k, comp, o, (0.0, 1.0, 0.0) if axis == 'y' else (1.0, 0.0, 0.0), role='dowel', holder=holder)
    PINS.append((comp, axis, cc, mid - s['l'] / 2, mid + s['l'] / 2, s['d'], key, inst))
    return comp


def stud(A, key, inst, p, s, washer, holder):
    """Ball joint stud at the ball centre p with outward axis s: ball, (washer), M2 x 8 button screw into a tapped hole."""
    comp = A.cname(key, inst)
    grp = f"stud_{inst}"
    place('ball_joint', f"{hw.fname('ball_joint')}_ball_{inst}", p, s, sub='_ball', role='ball', holder=holder, group=grp)
    top = COLLAR
    if washer:
        place('washer_m2', f"{hw.fname('washer_m2')}_{inst}", add(p, s, top), s, role='washer', holder=holder, group=grp)
        top += hw.SPECS['washer_m2']['h']
    place('screw_m2x8', comp, add(p, s, top), s, role='screw', holder=holder, group=grp)
    return comp


def pin_y_hook(A, key, inst, x, z, y0, y1, head=None, hd_d=None, hd_t=None):
    if key == 'pin_lug':
        i = int(inst[1])
        return stud(A, key, inst, v5.wp(M.lug(i)), lug_axis(i), True, 'proximal')
    if key == 'pin_q':                         # two stubs (Q_STUB), not v5b X2's through axle
        hi = c5.L_ARM[1] - 0.05
        comp = dowel(A, key, 'Q', 'y', (x, z), hi - Q_STUB, hi, 'proximal')
        dowel(A, key, 'Qn', 'y', (x, z), -hi, Q_STUB - hi, 'proximal')
        return comp
    if key == 'pin_flex':                      # 3 x 4 MCP_STUB_OUT proud of the fork cheek's outer face
        out = y1 + 0.1 + MCP_STUB_OUT if y1 > 0 else y0 - 0.1 - MCP_STUB_OUT
        y0, y1 = sorted((out, out - math.copysign(hw.SPECS['dowel_3x4']['l'], out)))
    holder = {'pin_eb': 'crank_n', 'pin_flex': 'proximal'}[key]
    return dowel(A, key, inst, 'y', (x, z), y0, y1, holder)


def pin_xh_hook(A, key, inst, y, z, x0, x1, head=None):
    i = int(inst[1])
    return stud(A, key, inst, v5.wp(M.horn_pin(i, 0.0)), (-1.0, 0.0, 0.0), False, v5.DRIVE[i])


def g_pin_hook(key, inst, x, z, y0, y1, head=None):
    holder = {'pin_stub': 'middle' if inst.startswith('PIP') else 'distal', 'pin_tongue': 'middle' if inst == 'M1' else 'distal',
              'pin_cheek': 'proximal'}[key]
    return dowel(g.A, key, inst, 'y', (x, z), y0, y1, holder)


# ---------------------------------------------------------------- rods: threaded rod + 2 sockets + nuts
def rod_stack(A, i, pa, sa, pb, sb, cut, nuts):
    """Rod i from ball centre pa (stud axis sa) to pb (sb). cut: both sockets shortened (ball_joint_cut)."""
    rkey = v5.RODS[i]
    comp = A.cname(rkey, 'R')
    jk = 'ball_joint_cut' if cut else 'ball_joint'
    se = hw.SPECS[jk]['shank_end']
    L = math.dist(pa, pb)
    d = unit(tuple(b - a for a, b in zip(pa, pb)))
    gap = L - 2 * se
    lr = hw.SPECS[RODKEY[rkey]]['l']
    e = (lr - gap) / 2                         # thread engagement per socket
    assert gap > 1.6 * nuts / 2 + 0.3 and 3.0 <= e <= se - BJ['thread_bottom'] - 0.3, (i, gap, e)
    grp = f"rod_{i}"
    place(RODKEY[rkey], comp, add(pa, d, L / 2), d, role='rod', holder=None, group=grp)
    for tag, p, s, dd in (('a', pa, sa, d), ('b', pb, sb, tuple(-v for v in d))):
        n = unit(add(s, dd, -dot(s, dd)))       # socket plate normal: the stud axis made square to the rod
        place(jk, f"{hw.fname(jk)}_socket_{i}{tag}", p, n, x_hint=dd, sub='_socket', role='socket', holder=comp, group=grp)
    for k_, (p, dd) in enumerate(((pa, d), (pb, tuple(-v for v in d)))[:nuts]):
        X, Y, _ = frame(dd, (1.0, 0.0, 0.0) if abs(dd[0]) < 0.9 else (0.0, 0.0, 1.0))
        a30 = math.radians(30.0)               # flats square to X: the corners clear the hand shaft beside rod 0
        place('nut_m2', f"{hw.fname('nut_m2')}_{i}{'ab'[k_]}", add(p, dd, se + hw.SPECS['nut_m2']['m'] / 2), dd,
              x_hint=add(tuple(math.cos(a30) * v for v in X), Y, math.sin(a30)), role='nut', holder=comp, group=grp)
    return comp, dict(L=L, gap=gap, e=e, rod=lr)


ROD_INFO = {}


def rod_knuckle_hook(A, i, p0, p1, xr, yr):
    comp, info = rod_stack(A, i, p0, (-1.0, 0.0, 0.0), p1, lug_axis(i), False, 2)
    ROD_INFO[i] = info
    return comp


def twist_rod_hook(A, key, inst, p0, p1, xr, yr, w, r_lo, r_up, tilt_lo, tilt_up, low=None):
    comp, info = rod_stack(A, 2, p0, (-1.0, 0.0, 0.0), p1, (0.0, 1.0, 0.0), True, 1)
    ROD_INFO[2] = info
    # the ball on the E axle (a Ø2 dowel through both crank plates, already placed by the pin hook)
    place('ball_joint', f"{hw.fname('ball_joint')}_ball_E", p1, (0.0, 1.0, 0.0), sub='_ball', role='ball', holder='crank_n',
          group='stud_E')
    return comp


# ---------------------------------------------------------------- part wrappers: extra features per printed part
def cyl_axis(d, p0, axis, h, op, body, name):
    c("solid.cylinder", diameter=f"{fx(d)} mm", height=f"{fx(h)} mm", base=[fx(v) for v in p0],
      axis=[round(v, 9) for v in axis], operation=op, targets=[body], name=name)


def teardrop_x(d, y, z, x0, x1, body, name, apex=(0, -1)):
    """Horizontal hole along X with a 45 deg teardrop point toward apex (unit (dy, dz))."""
    v5.cyl_x(d, y, z, x0, x1, "cut", body, name)
    r = d / 2
    ay, az = apex
    py, pz = -az, ay
    s = r / math.sqrt(2)
    pts = [(y + s * (ay + py), z + s * (az + pz)), (y + r * math.sqrt(2) * ay, z + r * math.sqrt(2) * az),
           (y + s * (ay - py), z + s * (az - pz)), (y, z)]
    f.prism_yz(pts, x0, x1, "cut", body, f"{name}_tear")


def m1_at_pip(m1, pip):
    """World (x, z) of the M1 dowel axis (m1 at the straight pose) with the middle turned to `pip` about the PIP axis."""
    x, z = m1
    t = math.radians(-pip)
    dz = z - f.ZJ[1]
    return math.cos(t) * x + math.sin(t) * dz, f.ZJ[1] - math.sin(t) * x + math.cos(t) * dz


def proximal_hook(fn):
    def w(A, LUG, Qw, M1):
        n = fn(A, LUG, Qw, M1)
        for i in range(2):
            p, s = v5.wp(M.lug(i)), lug_axis(i)
            # spot face square to the tilted stud, 0.05 under the ball's inner collar (the collar bears on the part of it
            # that lies in the arm), then M2 tapped through the arm
            cyl_axis(3.2, add(p, s, -(COLLAR + SEAT)), s, 2.4, "cut", n, f"{n}_lug_seat_{i}")
            cyl_axis(TAP_M2, add(p, s, -6.0), s, 6.0 - COLLAR - SEAT + 0.01, "cut", n, f"{n}_lug_tap_{i}")
        for i, sg in ((0, -1), (1, 1)):
            p = v5.wp(M.lug(i))
            f.cyl_y(WALL_RELIEF, p[0], p[2], *sorted((sg * (c5.L_ARM[1] + 0.25), sg * (f.W / 2 + 0.5))), "cut", n, f"{n}_socket_relief_{i}")
        for sg, s_ in ((-1, 'n'), (1, 'p')):
            ys = sorted((sg * (c5.L_ARM[1] - 0.05), sg * (f.W / 2 + 0.5)))
            f.teardrop_y(ACCESS, Qw[0], Qw[1], *ys, n, f"{n}_Q_access_d3_{s_}", apex=(1, 0))
        for s_, sg in (('n', -1), ('p', 1)):    # MCP thrust rings (as v5b MCP X2): axial play arm <-> cheek 0.3 -> 0.15
            ys = sorted((sg * (c5.L_ARM[1] - 0.01), sg * (c5.L_ARM[1] + MCP_RING[1])))
            f.cyl_y(MCP_RING[0], 0.0, ZM, *ys, "join", n, f"{n}_mcp_ring_{s_}")
            ys = sorted((sg * (c5.L_ARM[1] - 0.3), sg * (c5.L_ARM[1] + MCP_RING[1] + 0.3)))
            f.teardrop_y(TURN3, 0.0, ZM, *ys, n, f"{n}_mcp_ring_bore_{s_}", apex=(1, 0))
        mx, mz = m1_at_pip(M1, M1_ACCESS_PIP)
        f.cyl_y(ACCESS, mx, mz, -f.W / 2 - 1.0, f.W / 2 + 1.0, "cut", n, f"{n}_M1_access_d3")
        return n
    return w


def fork_hook(fn):
    def w(A):
        n = fn(A)
        br = c5.L_BRIDGE
        c("component.activate", component=A.cname('fork', 'U'))
        for s_, sg in (("n", -1), ("p", 1)):
            v5.box((-v5.CHK_R - 1.0, CHEEK_FLAT), tuple(sorted((sg * (c5.L_CHK[0] - 0.01), sg * (c5.L_CHK[1] + 0.5)))),
                   (ZM + v5.LOBE_Z + 4.6, ZM + v5.CHK_R + 0.5), "cut", n, f"{n}_cheek_flat_{s_}")
        # v5b's bridge (z +-3.2) round a Ø6.1 bore leaves 0.15 over its crown (the bed face) and the teardrop opens its
        # bottom: the two cheeks would hang on the shaft. A ring Ø8.2 under the bridge (cut flat at the bed face) holds
        # them; it turns about the sway axis, so it sweeps only itself
        v5.cyl_x(BRIDGE_RING_D, 0.0, ZM, br[0], br[1], "join", n, f"{n}_bridge_ring")
        v5.box((br[0] - 0.5, br[1] + 0.5), (-BRIDGE_RING_D, BRIDGE_RING_D), (FORK_BED_Z, ZM + BRIDGE_RING_D),
               "cut", n, f"{n}_bridge_ring_bed")
        # round (a teardrop would open the ring's bottom again): its top in print is a 6.1 bridge, 3.4 long
        v5.cyl_x(SHAFT_PRESS, 0.0, ZM, br[0] - 0.5, br[1] + 0.5, "cut", n, f"{n}_shaft_press")
        cp = A.cname('cap', 'U')
        c("component.activate", component=cp)
        v5.cyl_x(COLLAR_D, 0.0, ZM, *COLLAR_X, "new", cp, f"{cp}_ring")
        cl = CLAMP
        v5.box(COLLAR_X, cl['y'], (ZM + cl['z'][0], ZM + cl['z'][1]), "join", cp, f"{cp}_clamp_lug")
        v5.cyl_x(COLLAR_BORE, 0.0, ZM, COLLAR_X[0] - 0.5, COLLAR_X[1] + 0.5, "cut", cp, f"{cp}_bore")
        v5.box((COLLAR_X[0] - 0.5, COLLAR_X[1] + 0.5), (-cl['slit'] / 2, cl['slit'] / 2), (ZM, ZM + cl['z'][1] + 0.5), "cut", cp, f"{cp}_slit")
        f.cyl_y(PT_CLEAR, cl['axis_x'], ZM + cl['axis_z'], cl['y'][0] - 0.5, -cl['slit'] / 2, "cut", cp, f"{cp}_screw_clear")
        f.cyl_y(hw.SPECS['pt_k25x8']['dk'] + 0.8, cl['axis_x'], ZM + cl['axis_z'], cl['y'][0] - 4.0, cl['y'][0], "cut", cp, f"{cp}_screw_spotface")
        f.cyl_y(PT_PILOT, cl['axis_x'], ZM + cl['axis_z'], cl['slit'] / 2, cl['y'][1] - 0.3, "cut", cp, f"{cp}_screw_pilot")
        # shaft (rigid to the fork) and the clamp screw (rigid to the collar)
        place('shaft_6x22', f"{hw.fname('shaft_6x22')}_J", (sum(SHAFT_X) / 2, 0.0, ZM), (1.0, 0.0, 0.0), role='shaft', holder='fork')
        place('pt_k25x8', f"{hw.fname('pt_k25x8')}_C", (cl['axis_x'], cl['y'][0] - SEAT, ZM + cl['axis_z']), (0.0, -1.0, 0.0),
              role='ptscrew', holder='cap', group='clamp')
        return n
    return w


def frame_hook(fn):
    def w(A):
        n = fn(A)
        t0, xb = c5.L_TOWER[0], v5.XB
        v5.box((t0, xb), (-TOWER_W, TOWER_W), (ZM - TOWER_W, ZM + TOWER_W), "join", n, "SwayTowerWide")
        # the join filled the bore and relief again where it added material: cut them again (a join after a hole fills it)
        v5.cyl_x(BUSH_BORE, 0, ZM, t0 - 0.5, xb + 0.5, "cut", n, "BushingBore")
        v5.cyl_x(BUSH_BORE + 1.2, 0, ZM, *c5.L_RELIEF, "cut", n, "BushingRelief")
        v5.cyl_x(BUSH_CB[0], 0, ZM, t0 - 0.5, t0 + BUSH_CB[1], "cut", n, "BushingCounterboreFront")
        v5.cyl_x(BUSH_CB[0], 0, ZM, xb - BUSH_CB[1], xb + 0.5, "cut", n, "BushingCounterboreRear")
        place('bushing', f"{hw.fname('bushing')}_F", (t0, 0.0, ZM), (1.0, 0.0, 0.0), role='bushing', holder='frame')
        place('bushing', f"{hw.fname('bushing')}_R", (xb, 0.0, ZM), (-1.0, 0.0, 0.0), role='bushing', holder='frame')
        return n
    return w


def shaft_hook(fn):
    def w(A, i, K):
        n = fn(A, i, K)
        sv = v5.M.S[i]
        axis = (sv['y'], ZM + sv['z'])
        lx = v5.LEVER_X[i]
        c("component.activate", component=A.cname(v5.DRIVE[i], 'S'))
        v5.cyl_x(PT_PILOT, *axis, lx[1] - LEVER_SCREW_DEPTH, lx[1] + 0.5, "cut", n, f"{n}_lever_screw_pilot")
        if i == 1 and K1_OUT > 0:              # boss from the arm front out to the K1 ball's seat, tapped through
            x0 = K[0] + COLLAR + SEAT
            v5.cyl_x(K1_BOSS_D, K[1], K[2], x0, x0 + K1_OUT + 0.5, "join", n, f"{n}_K1_boss")
            v5.cyl_x(TAP_M2, K[1], K[2], x0 - 0.01, x0 + K1_OUT + 1.0, "cut", n, f"{n}_K1_boss_tap")
        wh = hw.SPECS['washer_m25_l']['h']
        place('washer_m25_l', f"{hw.fname('washer_m25_l')}_V{i}", (lx[1] + SEAT, axis[0], axis[1]), (1.0, 0.0, 0.0),
              role='washer', holder=('lever', f'V{i}'), group=f'lever_{i}')
        place('pt_k25x6', f"{hw.fname('pt_k25x6')}_V{i}", (lx[1] + SEAT + wh, axis[0], axis[1]), (1.0, 0.0, 0.0),
              role='ptscrew', holder=v5.DRIVE[i], group=f'lever_{i}')
        return n
    return w


# ---------------------------------------------------------------- post-pass: features of v5 that the metal parts replace
def edit_cmds(A):
    """Drop / change v5 features by name (the rod-eye, hourglass, journal, cap and pin-head features of the printed
    parts that the hardware replaces). Returns {name: what} for the README / verify."""
    rc = A.cname('rod_curl', 'R')
    drop = {f"{rc}_eye_lo_foot", f"{rc}_neck_back", f"{rc}_neck_front", f"{rc}_bore_lo2", f"{rc}_flare_lo2n", f"{rc}_flare_lo2p",
            f"{rc}_waist_up2", f"{rc}_flare_up2n", f"{rc}_flare_up2p"}
    fk, cp, pr = A.cname('fork', 'U'), A.cname('cap', 'U'), A.cname('proximal', 'P')
    drop |= {f"{fk}_journal", f"{fk}_journal_flat_top", f"{fk}_journal_flat_bot", f"{cp}_ring_v5", f"{cp}_press"}
    drop |= {f"{A.cname(d, 'S')}_K_leadin" for d in v5.DRIVE}
    drop |= {f"{A.cname(k, 'C')}_E_collar" for k in ('crank_p', 'crank_n')}   # the ball's collars sit in plate seats
    drop_prism = {f"{pr}_lug_press_n", f"{pr}_lug_press_p"}
    tap = {f"{A.cname(d, 'S')}_K_press" for d in v5.DRIVE}
    epress = {f"{A.cname(k, 'C')}_E_press" for k in ('crank_p', 'crank_n')}
    # MCP stubs swapped (MCP_STUB_OUT): pressed in the fork cheek (2.0 long), turning in the proximal arm
    swap = {**{f"{pr}_stub_press_{s_}": TURN3 for s_ in 'np'}, **{f"{fk}_stub_turn_{s_}": PRESS3 for s_ in 'np'}}
    lobes = {f"{fk}_lobe_n": (-LOBE_Y[1], -LOBE_Y[0]), f"{fk}_lobe_p": LOBE_Y}
    drop_prism |= {f"{fk}_stop_lip_n", f"{fk}_stop_lip_p"}
    out, done = [], set()
    cm = f.cmds
    why = {'press_hole': "Ø3 steel dowel (ISO 8734 m6) pressed into a printed hole: pin + 0.1 (prints 0.1-0.2 small). NEEDS PRINT TEST",
           'turn_hole': "Ø3 steel dowel turning: drawn at the finished size, print then ream Ø3.0 H7 and run the pin in. NEEDS PRINT TEST",
           'lug_y': "lug ball centres, +- from the centre plane (v5b 8.5): the ball's inner collar on the proximal arm's face",
           'mcp_stop_flex': "flexion range end (model): v5m has no printed flexion stop (v5b lip removed, see README)",
           'crank_arm_e': "bell crank arm to the curl rod's ball centre E (v5b value)"}
    for x in cm:
        if x['command'] == 'parameters.add' and x['params']['name'] in why:
            x['params']['comment'] = why[x['params']['name']]
    drop_param = {'ball_waist'}
    # the v5 cap ring is created by fork() before our collar: rename the v5 one so it can be dropped
    seen_ring = False
    for x in cm:
        if x['params'].get('name') == f"{cp}_ring" and not seen_ring:
            x['params']['name'] = f"{cp}_ring_v5"
            seen_ring = True
    i = 0
    while i < len(cm):
        x = cm[i]
        nm = x['params'].get('name')
        if x['command'] == 'sketch.create' and nm and nm.endswith('_sk') and (nm[:-3] in drop_prism or nm[:-len('_tear_sk')] in drop_prism):
            assert cm[i + 3]['params']['name'] == nm[:-3], cm[i + 3]
            done.add(nm[:-3])
            i += 4
            continue
        if x['command'] == 'parameters.add' and nm in drop_param:
            done.add(nm)
            i += 1
            continue
        if nm in drop or nm in drop_prism:
            done.add(nm)
            i += 1
            continue
        if nm in tap:
            x['params']['diameter'] = f"{TAP_M2} mm"
            done.add(nm)
        if nm in swap:
            x['params']['diameter'] = f"{swap[nm]} mm"
            done.add(nm)
        if nm in epress:
            x['params']['diameter'] = f"{PRESS2} mm"
            done.add(nm)
        if nm in lobes:
            y0, y1 = lobes[nm]
            x['params']['width'] = f"{fx(y1 - y0)} mm"
            x['params']['center'][1] = fx((y0 + y1) / 2)
            done.add(nm)
        out.append(x)
        i += 1
    want = drop | {p + '_tear' for p in drop_prism if 'lug_press' in p} | drop_prism | tap | epress | set(lobes) | drop_param
    missing = want - done
    assert not missing, f'edit_cmds: not found {sorted(missing)}'
    f.cmds[:] = out
    return sorted(done)


def extras(A):
    """Crank plate seats for the E ball's collars, the dorsal link's relief round the E socket head, then the rigid
    joints for the purchased parts that v5's own rig list does not hold."""
    E0 = v5.w2(M.e_pt(0))
    dep = COLLAR + SEAT - c5.L_PLATE[0]             # 0.15: the ball (collars +-2.9) between plates 5.6 apart
    for k, yr in (('crank_p', (c5.L_PLATE[0] - 0.01, c5.L_PLATE[0] + dep)), ('crank_n', (-c5.L_PLATE[0] - dep, -c5.L_PLATE[0] + 0.01))):
        n = A.cname(k, 'C')
        c("component.activate", component=n)
        f.cyl_y(BJ['collar_d'] + 0.4, E0[0], E0[1], *yr, "cut", n, f"{n}_E_ball_seat")
    link_relief(A)
    c("component.activate", component=0)
    for h in HWLIST:
        if h['role'] == 'screw' and h['comp'] in {A.cname(k, f'L{i}') for k in ('pin_lug',) for i in range(2)} | \
                {A.cname('pin_k', f'K{i}') for i in range(3)}:
            continue                                   # in v5's own rig list (pin_lug / pin_k)
        hd = h['holder']
        if hd is None:
            continue                                   # the rods: v5's ball joints hold them
        if isinstance(hd, tuple):
            ho = A.occ(*hd)
        elif hd in v5.DRIVE:
            ho = A.occ(hd, 'S')
        elif hd.endswith(':1') or hd.startswith('LIB-'):
            ho = hd if hd.endswith(':1') else f"{hd}:1"
        else:
            ho = A.occ(hd, {'proximal': 'P', 'middle': 'M', 'distal': 'D', 'crank_n': 'C', 'fork': 'U', 'frame': 'G', 'cap': 'U'}[hd])
        if h['role'] == 'dowel' and h['comp'] != A.cname('pin_q', 'Qn'):
            continue                                   # v5's rig list holds every pin (but the second Q stub)
        f.rigid(ho, f"{h['comp']}:1")


def socket_envelope_link(poses=None):
    """Points of the E socket (base STL, cut12) that come within LINK_GAP of the dorsal link's outline, mapped into the
    link's straight-pose frame (x, z rel. O), over a pose grid (MCP x sway envelope x crank range). The socket's Ø4
    shank is thicker than its head (y +-2.0): it passes the link's E-side edge at every pose (v5b's printed bar was
    2.4 wide)."""
    import numpy as np
    sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
    import plates
    t = plates.read_stl(os.path.join(f.ROOT, hw.path('ball_joint_cut', 'stl', '_socket')))
    rng = np.random.default_rng(0)
    a, b, cc = t[:, 0], t[:, 1], t[:, 2]
    area = np.linalg.norm(np.cross(b - a, cc - a), axis=1) / 2
    pts = []
    for k in range(len(t)):
        u = rng.random((max(1, int(area[k] / 0.01)), 2))
        m = u.sum(1) > 1
        u[m] = 1 - u[m]
        pts.append(a[k] + u[:, :1] * (b[k] - a[k]) + u[:, 1:] * (cc[k] - a[k]))
    sock = np.vstack(pts)
    B0, m0 = np.array(M.b_pt(0)), np.array(M.m_pt(0))
    ab = m0 - B0

    def outline_dist(Q):
        tt = np.clip(((Q - B0) @ ab) / ab.dot(ab), 0, 1)
        dd = np.linalg.norm(Q - (B0 + tt[:, None] * ab), axis=1) - c5.C_DLINK_W / 2
        return np.minimum(dd, np.minimum(np.linalg.norm(Q - B0, axis=1), np.linalg.norm(Q - m0, axis=1)) - g.BOSS)

    kmin, kmax = v5.CRANK_STOP
    out = []
    for mcp in (v5.MCP_STOP[0], 0.0, 15.0, 30.0, 45.0, 60.0, 75.0, 90.0):
        sm = M.sway_max(max(mcp, 0.0))
        for j in range(5):
            sway = -sm + 2 * sm * j / 4
            for i in range(9):
                k = kmin - 0.5 + (kmax - kmin + 1.0) * i / 8
                beta = M.horns(sway, mcp, k)[2]
                Kp = np.array(m5._rf(m5._rs(M.horn_pin(2, beta), -math.radians(sway)), -math.radians(mcp)))
                e = M.e_pt(k)
                E = np.array((e[0], 0.0, e[1]))
                d = (Kp - E) / np.linalg.norm(Kp - E)
                n = np.array((0.0, 1.0, 0.0)) - d[1] * d
                n /= np.linalg.norm(n)
                X = d - d.dot(n) * n
                X /= np.linalg.norm(X)
                P = E + sock[:, :1] * X + sock[:, 1:2] * np.cross(n, X) + sock[:, 2:] * n
                P = P[(P[:, 1] > v5.LA[0] - 0.3) & (P[:, 1] < v5.LA[1] + 0.3)]
                B, mm = M.b_pt(k), M.m_pt(M.pip_of_k(min(max(k, M._pk[0][0]), M._pk[-1][0])))
                tt = math.atan2(ab[1], ab[0]) - math.atan2(mm[1] - B[1], mm[0] - B[0])
                dx, dz = P[:, 0] - B[0], P[:, 2] - B[1]
                Q = np.stack([B0[0] + dx * math.cos(tt) - dz * math.sin(tt), B0[1] + dx * math.sin(tt) + dz * math.cos(tt)], 1)
                out.append(Q[outline_dist(Q) < LINK_GAP + 0.05])
    return np.vstack(out)


def link_relief(A):
    """Cut the dorsal link where the E socket passes (socket_envelope_link), LINK_GAP clear: one hull of the points
    (they lie along the link's E-side edge and the B boss), offset by LINK_GAP."""
    Q = socket_envelope_link()
    n = A.cname('link_dorsal', 'L1')
    c("component.activate", component=n)
    hull = g.hull([(float(x), float(z) + ZM) for x, z in Q[::7]])
    hull = g.hull(sum((g.circle(q, LINK_GAP, 8) for q in hull), []))
    f.prism_xz(hull, v5.LA[0] - 0.5, v5.LA[1] + 0.5, "cut", n, f"{n}_socket_relief")
    return Q


# ---------------------------------------------------------------- printed-part reliefs round the bought rod ends
# The bought sockets, balls, nuts and screws are fatter than v5b's printed rod eyes; where they pass a printed part over
# the joint range, that part is cut clear. The cut regions come from a scan of the built assembly (scan_reliefs: exact
# interference over a pose grid, each overlap's box taken into the printed part's own frame), stored in RELIEF_FILE and
# cut here as small prisms, RELIEF_GAP clear. Overlaps between two bought parts cannot be cut away (README).
RELIEF_FILE = os.path.join(HERE, 'v5m_reliefs.json')
RELIEF_GAP = 0.25              # clearance round each scanned overlap box (covers the motion between scan poses)
RELIEF_NEAR = 0.05             # a printed part closer than this to a bought one (not as built) is cut clear too
NEAR_BOX = 0.4                 # half size of the box taken round a scanned touch point
RELIEF_LINK = 3.0              # overlap boxes closer than this (mm) are cut as one prism


def relief_clusters(boxes):
    """Single-linkage clusters of boxes (each a list of 8 local corners) by centre distance <= RELIEF_LINK."""
    cen = [[sum(p[k] for p in b) / len(b) for k in range(3)] for b in boxes]
    lab = list(range(len(boxes)))

    def root(i):
        while lab[i] != i:
            i = lab[i]
        return i
    for i in range(len(boxes)):
        for j in range(i):
            if math.dist(cen[i], cen[j]) <= RELIEF_LINK:
                lab[root(i)] = root(j)
    out = {}
    for i, b in enumerate(boxes):
        out.setdefault(root(i), []).extend(b)
    return list(out.values())


def relief_prism(pts):
    """The prism along x, y or z (smallest volume) round pts, RELIEF_GAP clear: (axis, 2D hull, lo, hi)."""
    g_ = RELIEF_GAP
    pp = [tuple(p[k] + d * (k == a) for k in range(3)) for p in pts for a in range(3) for d in (-g_, g_)]
    best = None
    for ax, (u, v) in ((1, (0, 2)), (0, (1, 2)), (2, (0, 1))):
        h = g.hull([(p[u], p[v]) for p in pp])
        h = g.hull(sum((g.circle(q, g_, 8) for q in h), []))
        area = 0.5 * abs(sum(h[k][0] * h[k - 1][1] - h[k - 1][0] * h[k][1] for k in range(len(h))))
        lo, hi = min(p[ax] for p in pp), max(p[ax] for p in pp)
        if best is None or area * (hi - lo) < best[0]:
            best = (area * (hi - lo), ax, h, lo, hi)
    return best[1:]


def apply_reliefs(A):
    """Cut every stored relief (RELIEF_FILE: {host body: {bought part: [boxes]}}) from its printed part."""
    if not os.path.exists(RELIEF_FILE):
        return {}
    data = json.load(open(RELIEF_FILE))
    made = {}
    for host in sorted(data):
        c("component.activate", component=host)
        boxes = [b for part in sorted(data[host]) for b in data[host][part]]
        for j, cl in enumerate(relief_clusters(boxes)):
            ax, h, lo, hi = relief_prism(cl)
            nm = f"{host}_hw_relief_{j}"
            if ax == 1:
                f.prism_xz(h, lo, hi, "cut", host, nm)
            elif ax == 0:
                f.prism_yz(h, lo, hi, "cut", host, nm)
            else:
                v5.prism_xy(h, lo, hi, "cut", host, nm)
            made[nm] = ('xyz'[ax], round(hi - lo, 2), len(cl) // 8)
    c("component.activate", component=0)
    return made


def scan_poses(grid=1):
    """Pose grid for scan_reliefs: MCP x sway (to the envelope) x PIP, snake order; grid 2 lies between grid 1's."""
    mcps, ns, pips = (((v5.MCP_STOP[0], 0.0, 20.0, 45.0, 70.0, v5.MCP_STOP[1] - 0.5), 5, (0.0, 45.0, 90.0)) if grid == 1 else
                      ((-1.0, 10.0, 32.0, 58.0, 80.0, v5.MCP_STOP[1]), 6, (20.0, 70.0, 90.0)))
    if grid == 3:                                  # verify_v5m's 16 clearance poses
        r1 = lambda v: round(v, 1)                 # noqa: E731
        sm = lambda m: r1(min(M.sway_max(m), v5.SWAY_STOP[1] - 1.0))   # noqa: E731
        mf = v5.MCP_STOP[1] - 0.5
        out = [(0.0, 0.0, 0.0)] + [(sg * sm(m), m, p) for m in (0.0, mf) for p in (0.0, 90.0) for sg in (-1, 1)]
        out += [(0.0, 45.0, 45.0), (-sm(45.0), 45.0, 45.0), (sm(45.0), 45.0, 45.0)]
        return out + [(sg * sm(m), m, 90.0) for m in (M.SWAY_FULL_TO, 45.0) for sg in (-1, 1)]
    out = []
    for a, mcp in enumerate(mcps):
        sm = min(M.sway_max(max(mcp, 0.0)), v5.SWAY_STOP[1])
        sws = [round(-sm + 2 * sm * j / (ns - 1), 2) for j in range(ns)]
        for b, sw in enumerate(sws if a % 2 == 0 else sws[::-1]):
            for pip in (pips if (a * ns + b) % 2 == 0 else pips[::-1]):
                out.append((sw, mcp, pip))
    return out


def scan_reliefs(sc, poses=None, merge=True):
    """Drive the built design over the pose grid; every exact overlap between a printed part and a bought part (not a
    designed seat: the pair's overlap differs from the straight pose) is taken into the printed part's frame
    (occurrence.properties placement) and added to RELIEF_FILE. Returns (new boxes, bought-bought overlaps)."""
    import subprocess
    import verify_v5m as vv
    poses = poses or scan_poses()
    info = dict(inputs=("SWAY", "MCP", "CRANK"), input_limits=((-20.0, 20.0), v5.MCP_STOP, v5.CRANK_STOP))
    _, goto, _, _, _ = vv.poser(info)
    ev = json.loads(subprocess.run(['solidcraft-cli', 'eval', sc], capture_output=True, text=True).stdout)
    printed = [b['name'] for b in ev['bodies'] if not b['name'].startswith('LIB-')]
    bought = [b['name'] for b in ev['bodies'] if b['name'].startswith('LIB-')]
    near_c = {"command": "inspect.clearance", "params": {"bodies": bought, "against": printed, "clearance": RELIEF_NEAR}}
    cm = [{"command": "inspect.interference", "params": {"min_volume": 1e-7}}, near_c]
    idx = []
    for p in poses:
        cm += goto(M.inverse(*p)) + [near_c, {"command": "inspect.interference", "params": {"min_volume": 1e-7}}]
        i0 = len(cm) - 1
        cm += [{"command": "occurrence.properties", "params": {"occurrence": f"{n}:1", "descendants": False}} for n in printed]
        idx.append((p, i0))
    os.makedirs(SCRATCH, exist_ok=True)
    js, rj = os.path.join(SCRATCH, 'scan.json'), os.path.join(SCRATCH, 'scan_r.json')
    json.dump(cm, open(js, 'w'))
    subprocess.run(vv.CAP + ['solidcraft-cli', 'run', js, '--in', sc, '--results', '--json-out', rj],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    r = json.load(open(rj))
    base = {(q['a'], q['b']): q['volume_mm3'] for q in r[0]['interferences']}
    near0 = {tuple(sorted((q['a'], q['b']))): q['distance_mm'] for q in r[1]['near']}
    data = json.load(open(RELIEF_FILE)) if merge and os.path.exists(RELIEF_FILE) else {}
    new, hh = 0, []
    for p, i0 in idx:
        mats = {n: r[i0 + 1 + k]['placement']['world']['matrix'] for k, n in enumerate(printed)}
        hits = list(r[i0]['interferences'])
        for q in r[i0 - 1]['near']:                    # touches the interference misses (overlap below its floor)
            key = tuple(sorted((q['a'], q['b'])))
            if q['distance_mm'] < RELIEF_NEAR - 1e-6 and abs(near0.get(key, 9.0) - q['distance_mm']) > 0.005:
                pt = q['from']                         # a box NEAR_BOX round the touch point (a touch is a line)
                hits.append(dict(a=q['a'], b=q['b'], volume_mm3=-1.0, center=pt,
                                 bbox=dict(min=[v - NEAR_BOX for v in pt], max=[v + NEAR_BOX for v in pt])))
        for q in hits:
            a, b = q['a'], q['b']
            if abs(base.get((a, b), base.get((b, a), -9.0)) - q['volume_mm3']) < 0.005:
                continue                               # a designed seat / stack (same overlap as built)
            pa, pb = a in printed, b in printed
            if pa and pb:
                continue                               # printed-printed (brake shoes; the verifier checks the rest)
            if not pa and not pb:
                hh.append((p, a, b, round(q['volume_mm3'], 3), [round(v, 2) for v in q['center']]))
                continue
            host, part = (a, b) if pa else (b, a)
            m = mats[host]
            lo, hi = q['bbox']['min'], q['bbox']['max']
            box = []
            for cx in (lo[0], hi[0]):
                for cy in (lo[1], hi[1]):
                    for cz in (lo[2], hi[2]):
                        d = [cx - m[0][3], cy - m[1][3], cz - m[2][3]]
                        box.append([round(sum(m[k][j] * d[k] for k in range(3)), 4) for j in range(3)])   # R^T (p - t)
            data.setdefault(host, {}).setdefault(part, []).append(box)
            new += 1
    if new:
        json.dump(data, open(RELIEF_FILE, 'w'), indent=0, sort_keys=True)
    return new, hh


# ---------------------------------------------------------------- bed-face edges of fit surfaces (elephant foot)
# tools/printer.json sets no elephant-foot compensation: the first layer flares ~0.2 into a hole whose mouth lies on
# the bed (v5b GRIP-0203's journal did not go into its bore, 2026-12-09; cad-print-kit). Every press / turn / tap hole
# that opens on a part's bed face (v5b print_orient.json directions) gets a LEAD_IN x 45 deg cone at that mouth. The
# fork's shaft press bore is horizontal, its crown 0.15 under the bed face (the first layer closes ~0.05 of it).
LEAD_IN = 0.3


def lead_in(body, d, centre, out, name):
    """45 deg cone cut LEAD_IN deep round a hole of diameter d whose mouth is at `centre`, `out` = unit normal of the
    bed face (pointing out of the part). Cone from d + 0.8 at 0.1 outside to d - 0.1 at 0.35 inside (d + 0.6 at the face)."""
    base = add(centre, out, 0.1)
    c("solid.cone", diameter=f"{fx(d + 0.8)} mm", top_diameter=f"{fx(d - 0.1)} mm", height="0.45 mm",
      base=[fx(v) for v in base], axis=[-v for v in out], operation="cut", targets=[body], name=name)


def bed_lead_ins(A):
    made = []

    def go(k, inst, d, centre, out, tag):
        n = A.cname(k, inst)
        c("component.activate", component=n)
        lead_in(n, d, centre, out, f"{n}_bed_lead_in_{tag}")
        made.append(f"{n}_bed_lead_in_{tag}")
    pc = {p[7]: p[2] for p in PINS}
    # frame on its back (+X): the 3 drum bores and the rear bushing counterbore open on it
    for i, sv in enumerate(M.S):
        go('frame', 'G', v5.BORE_D, (v5.XB, sv['y'], ZM + sv['z']), (1.0, 0.0, 0.0), f"ShaftBore_{i}")
    go('frame', 'G', BUSH_CB[0], (v5.XB, 0.0, ZM), (1.0, 0.0, 0.0), "BushingCounterboreRear")
    # clamp collar flat on its +X face
    go('cap', 'U', COLLAR_BORE, (COLLAR_X[1], 0.0, ZM), (1.0, 0.0, 0.0), "bore")
    # crank plates on their outer faces (+Y plate on +Y, -Y plate on -Y): E, B press, Q turn
    for k, sg in (('crank_p', 1.0), ('crank_n', -1.0)):
        for t, d in (('E', PRESS2), ('B', PRESS3), ('Q', TURN3)):
            x, z = pc[t]
            go(k, 'C', d, (x, sg * c5.L_PLATE[1], z), (0.0, sg, 0.0), t)
    # links flat on their +Y faces: turning holes
    for k, inst, pins in (('link_dorsal', 'L1', ('B', 'M1')), ('link2', 'L2', ('P1', 'D1'))):
        y_bed = {'L1': g.LA[1], 'L2': g.LB[1]}[inst]
        for t in pins:
            x, z = pc[t]
            go(k, inst, TURN3, (x, y_bed, z), (0.0, 1.0, 0.0), t)
    # hand shafts standing on their arm front (-X; K1 on its boss): the tapped stud holes
    for i in range(3):
        _, y, z = v5.wp(M.horn_pin(i, 0.0))
        xf = M.S[i]['xe'] + COLLAR + SEAT
        go(v5.DRIVE[i], 'S', TAP_M2, (xf, y, z), (-1.0, 0.0, 0.0), f"K{i}")
    c("component.activate", component=0)
    return made


def build():
    HWLIST.clear()
    PINS.clear()
    ROD_INFO.clear()
    saved = dict(Kit=v5.Kit, M=v5.M, PRESS=v5.PRESS, TURN=v5.TURN, gP=g.PRESS, gT=g.TURN, cP=c5.PRESS, cT=c5.TURN,
                 pin_y=c5.pin_y, pin_xh=c5.pin_xh, gpin=g.pin, rod_knuckle=v5.rod_knuckle, twist_rod=c5.twist_rod,
                 proximal=v5.proximal, fork=v5.fork, frame_b=v5.frame_b, shaft_b=v5.shaft_b,
                 JT=c5.L_JOURNAL_TURN, LEVER_X=v5.LEVER_X, MCP_X2=getattr(v5, 'MCP_X2', False))
    # v5b's MCP X2 snap pins (GRIP-0226) are gated by `type(A) is Kit`, but this build sets v5.Kit = HwKit: switch the
    # flag off here (v5m has steel dowels there)
    v5.MCP_X2 = False
    v5.Kit, v5.M = HwKit, M
    v5.PRESS = g.PRESS = c5.PRESS = PRESS3
    v5.TURN = g.TURN = c5.TURN = TURN3
    c5.pin_y, c5.pin_xh, g.pin = pin_y_hook, pin_xh_hook, g_pin_hook
    v5.rod_knuckle, c5.twist_rod = rod_knuckle_hook, twist_rod_hook
    v5.proximal, v5.fork, v5.frame_b, v5.shaft_b = (proximal_hook(saved['proximal']), fork_hook(saved['fork']),
                                                     frame_hook(saved['frame_b']), shaft_hook(saved['shaft_b']))
    c5.L_JOURNAL_TURN = BUSH_BORE      # frame_common's sway bore: now the bushing bore
    v5.LEVER_X = (v5.LEVER_X[0], v5.LEVER_X[1], LEVER_C)
    try:
        A, info = v5.build('b')
        edits = edit_cmds(A)
        extras(A)
        reliefs = apply_reliefs(A)
        lead_ins = bed_lead_ins(A)
    finally:
        v5.Kit, v5.M, v5.PRESS, v5.TURN = saved['Kit'], saved['M'], saved['PRESS'], saved['TURN']
        g.PRESS, g.TURN, c5.PRESS, c5.TURN = saved['gP'], saved['gT'], saved['cP'], saved['cT']
        c5.pin_y, c5.pin_xh, g.pin = saved['pin_y'], saved['pin_xh'], saved['gpin']
        v5.rod_knuckle, c5.twist_rod = saved['rod_knuckle'], saved['twist_rod']
        v5.proximal, v5.fork, v5.frame_b, v5.shaft_b = saved['proximal'], saved['fork'], saved['frame_b'], saved['shaft_b']
        c5.L_JOURNAL_TURN, v5.LEVER_X = saved['JT'], saved['LEVER_X']
        v5.MCP_X2 = saved['MCP_X2']
    for name, expr, why in [
        ("ball_stud_tap", f"{TAP_M2} mm", "M2 tapped in the print for the ball studs (AmazingHand method). NEEDS PRINT TEST"),
        ("lug_tilt_n", f"{LUG_TILT[0]} deg", "lug -Y stud axis tilt about X (swing at sway +-20 shared by both ends)"),
        ("lug_tilt_p", f"{LUG_TILT[1]} deg", "lug +Y stud axis tilt about X"),
        ("bushing_bore", f"{BUSH_BORE} mm", "igus GFM-0608-04 (OD 8) press bore, vertical in print. NEEDS PRINT TEST"),
        ("shaft_press", f"{SHAFT_PRESS} mm", "Ø6 shaft pressed into the fork bridge. NEEDS PRINT TEST"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why)
    A.metadata()
    info.update(edits=edits, reliefs=reliefs, lead_ins=lead_ins, rods=dict(ROD_INFO), M=M)
    return A, info


def hardware_bom(js=None):
    """Purchased parts counted from the assembly script (component.metadata.set, bom_type purchased): {PN: qty};
    balls are counted with their sockets (one bought ball joint = socket + ball)."""
    cm = json.load(open(os.path.join(f.ROOT, js or f"{CDIR}/cad/{NAME}.json")))
    out = {}
    for x in cm:
        p = x['params']
        if x['command'] == 'component.metadata.set' and p.get('bom_type') == 'purchased':
            if '(BALL; COUNTED WITH ITS SOCKET)' in p['description']:
                continue
            out[p['part_number']] = out.get(p['part_number'], 0) + 1
    return out


if __name__ == '__main__':
    if '--scan-reliefs' in sys.argv:
        gr_ = int(sys.argv[sys.argv.index('--grid') + 1]) if '--grid' in sys.argv else 1
        n_, hh_ = scan_reliefs(os.path.join(f.ROOT, CDIR, 'cad', f'{NAME}.sc'), scan_poses(gr_))
        print('new relief boxes', n_)
        for x_ in hh_:
            print('bought-bought', x_)
    elif '--pictures' in sys.argv:
        import verify_v5m as vm
        vm.pictures()
    else:
        A, info = build()
        print(A.write(), len(f.cmds), 'steps')
        print('rods', {i: {k: round(v, 3) for k, v in r.items()} for i, r in info['rods'].items()})
        print('hardware', hardware_bom())
