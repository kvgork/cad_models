"""TPU grip pads for the strandbeest v9b jaws (concept v10_tpu-pads, test kit GRIP-9042): geometry and numbers.

User request (2026-12-27): "I want to update the next strandbeest version to have tpu pads for more grip, create a
concept for that". User decisions (relayed by the coordinator, fixed): attach by a **slide-in dovetail**; **keep the
gap: recess the pads** (clamp gap 10.0 / open 17.25 / four-bar, links, pins unchanged; pad about 2-2.5 thick, its grip
face where today's jaw face is); compare **ribs across the pull direction, lattice (as GRIP-0251), flat + fine dimple
texture**; output **concept + test coupons** (2 recessed PETG jaws that drop into the built v9b + one TPU pad pair per
surface).

Jaw-local frame (one per finger, from gen_v9's jaw at the build pose): s = leg x (along the jaw, + toward the tip),
n = depth from the grip face into the jaw (0 = the v9b grip face, 7 = its back face), z = leg z (jaw 14 ... 22).
Finger 1's grip face is its -y face (y = P_A1.y - 3.5), finger 2's its +y face (mirror about the clamp line).

THE INTERFACE (my design choices, not user decisions; why in the README):
  POCKET   a dovetail recess in the grip face, s X0 ... X1 at the face, flanks leaning DT_ANG outward into the jaw (the
           pocket is 2 x D tan(DT_ANG) longer at its floor), floor at n = D, open at the jaw's top face (z 22), closed
           at the bottom by a LEDGE (z 14 ... 14 + LEDGE_H).
           The pad slides in DOWN (-z) from the top. So a pull along the jaw (an RJ45 pulled out, the four-bar's pull
           stroke) presses the pad against one dovetail end flank: held by PETG in bearing both ways, no snap in that
           load path. Only z (sliding up out of the pocket) is held by the snap bump, and the bump cannot lift while
           an object presses the pad face.
  SETBACK  around the pad (s SB0 ... tip) the PETG face is cut back SETBACK, so only TPU touches the object; the TPU
           face stays at n = 0 (gap 10.0 / 17.25 unchanged, measured on the TPU).
  PAD      a slab D - SEAT thick (back face SEAT off the floor), the pocket shrunk by FIT on the end flanks, z from the
           ledge + SEAT to the jaw top - 0.1. A snap BUMP (45 deg cone) on its back face at the pad centre drops into
           a DIMPLE in the pocket floor. The pad is symmetric about its s and z mid-planes: it goes in either way up,
           and the finger-1 and finger-2 pads are the same part.
  SURFACES (only the grip face differs):
           ribs     grooves along z (ribs across the pull direction): rib / groove RIB_W / GROOVE_W, depth RIB_H
           lattice  solid slab in CAD; the slicer makes the lattice (gyroid, per-object settings LATTICE_SLICER, as
                    fit_coupons GRIP-0251): grip face printed down with no bottom shell = open gyroid face
           dimples  45 deg cone pits, d PIT_D at the face, PIT_H deep, hex pitch PIT_P: the thinnest texture

    python3 strandbeest_gripper/tools/padsv10.py      prints the numbers (sections, strength, force, TPU minima)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import fourbar9 as fb  # noqa: E402
import gen_v9 as g9  # noqa: E402
import materials as MAT  # noqa: E402

# ---------------------------------------------------------------------------- the v9b jaw (gen_v9, read live + asserted)
JAW_W, JAW_H, Z0, ZT = g9.JAW_W, g9.JAW_H, g9.Z_L2, g9.Z_JAWT
assert (JAW_W, JAW_H, Z0, ZT, g9.CLAMP_GAP, g9.L_FREE, g9.JAW_SLOT) == (7.0, 8.0, 14.0, 22.0, 10.0, 30.0, 2.0)
PA = {f: g9.JP[f'A{f}']['P'] for f in (1, 2)}
PB = {f: g9.JP[f'B{f}']['P'] for f in (1, 2)}
TIP_C = PB[1][0] + g9.L_FREE                       # 74.96: centre of the jaw's tip round (R 3.5)
JAW_S = (PA[1][0] - JAW_W / 2, TIP_C + JAW_W / 2)  # 11.37 ... 78.46
CB_B = (PB[1][0] - g9.JAW_SLOT / 2 - 6.5 / 2, PB[1][0] + g9.JAW_SLOT / 2 + 6.5 / 2)   # B slot counterbore s 40.71 ... 49.21
CB_A = (PA[1][0] - 6.5 / 2, PA[1][0] + 6.5 / 2)
CB_Z = ZT - 2.0                                    # counterbores z 20 ... 22 (gen_v9 jaw: Z_JAWT - 2.0)
HOLE_D, CB_D, SLOT_W = 3.4, 6.5, 3.4

# ---------------------------------------------------------------------------- interface (my choices; README "Why")
D = 2.4             # pocket floor depth n; pad 2.3 thick (user: "about 2-2.5")
SEAT = 0.1          # pad back face to the pocket floor (padsv5 SEAT): the clearance check reads it
FIT = 0.1           # pad end flank to pocket flank, per face, measured square to the flank (padsv5 FIT)
DT_ANG = 30.0       # end flank lean from the depth direction (padsv5 DT_ANG): 30 deg overhang in print, fine
X0, X1 = 52.5, 72.5  # pocket at the grip face (n 0): 20.0 long; floor 2 x D tan 30 longer
SETBACK = 0.6       # PETG face around the pad cut back (only TPU touches the object until it is squeezed 0.6)
SB0 = 49.9          # setback starts 0.7 past the B counterbore (s 49.21): that counterbore leaves 0.25 walls, keep off
LEDGE_H = 0.9       # bottom ledge (2 perimeters) holds the pad in -z
PAD_TOP_GAP = 0.1   # pad top 0.1 under the jaw top face (never proud of the v9b jaw envelope)
BUMP = dict(d=1.8, h=0.45)     # padsv5 BUMP: cone base on the pad back, 45 deg
BUMP_DS = 5.0       # 2 bumps at the pad centre +- 5.0 along s (about the quarter points: the slab is 2.4 x stiffer there
#                     than at mid-span, so the unclamped hold is higher; symmetric, so the pad fits either way up)
DIMPLE = dict(d=2.2, h=0.6)    # padsv5 DIMPLE: 45 deg cone recess in the floor
LABEL_S, LABEL_H = (PA[1][0] + PB[1][0]) / 2, 4.0   # "1" / "2" debossed on the jaw top face between the pins
EPS = 0.3           # cutters run this far past the faces they open

U_FLOOR = D * math.tan(math.radians(DT_ANG))      # 1.386 undercut per end at the floor
PAD_T = D - SEAT                                   # 2.3
PAD_Z = (Z0 + LEDGE_H + SEAT, ZT - PAD_TOP_GAP)    # 15.0 ... 21.9
PAD_ZC = sum(PAD_Z) / 2
PAD_SC = (X0 + X1) / 2
BUMP_S = (PAD_SC - BUMP_DS, PAD_SC + BUMP_DS)
POCKET_Z = (Z0 + LEDGE_H, ZT + EPS)

# ---------------------------------------------------------------------------- surfaces
RIB_W, GROOVE_W, RIB_H = 1.0, 1.0, 0.8             # ribs across the pull direction (grooves along z)
N_GROOVES = 8                                      # grooves at PAD_SC +- (1, 3, 5, 7) x pitch / 2
PIT_D, PIT_H, PIT_P, PIT_EDGE = 1.2, 0.4, 2.1, 1.0  # dimples: d at the face, depth, hex pitch, edge margin
LATTICE_SLICER = {                                 # Bambu Studio per-object settings (as fit_coupons GRIP-0251 P2a)
    'sparse_infill_pattern': 'gyroid',
    'sparse_infill_density': '15%',
    'wall_loops': '2',
    'bottom_shell_layers': '0',                    # grip face printed down stays open: the gyroid is the contact face
    'bottom_shell_thickness': '0',
    'top_shell_layers': '5',                       # back skin 1.0 (5 x 0.2) under the bump, as the coupon
    'top_shell_thickness': '1',
}
SOLID_SLICER = {'sparse_infill_density': '100%'}  # ribs / dimples print solid, as modelled
SURFACES = ('ribs', 'lattice', 'dimples')
SURF_TEXT = {'ribs': 'ribs across the pull direction', 'lattice': 'gyroid lattice (slicer), open face',
             'dimples': 'flat + fine dimple texture'}

# TPU 90A printable minimums used here (repo rules; cad-print-kit has no separate TPU table): a wall / rib at least two
# 0.42 extrusion lines (fit_coupons gen_finray_pads WALL_MIN 0.84), a raised / sunk feature at least 2 layers (0.4), a pit
# or gap wider than 2 lines (0.9) to stay open, solid backing under a texture >= 1.0 (padsv5 FR end wall), overhangs <= 45 deg.
TPU_MIN = dict(wall=0.84, feature_h=0.4, gap=0.9, backing=1.0)
STEP_TPU_LINE = 0.42


# ---------------------------------------------------------------------------- frames
def y_face(f):
    return PA[f][1] - JAW_W / 2 if f == 1 else PA[f][1] + JAW_W / 2


def to_leg(f, s, n):
    """jaw-local (s, n) -> leg (x, y)."""
    return (s, y_face(f) + n) if f == 1 else (s, y_face(f) - n)


def dn(f):
    """unit leg-y direction of +n for finger f."""
    return 1.0 if f == 1 else -1.0


# ---------------------------------------------------------------------------- 2D outlines (s, n)
def pocket_poly(e=EPS):
    """the dovetail pocket cutter in (s, n): the flanks continued e outside the face."""
    t = math.tan(math.radians(DT_ANG))
    return [(X0 + e * t, -e), (X1 - e * t, -e), (X1 + D * t, D), (X0 - D * t, D)]


def pad_poly():
    """the pad section in (s, n): the pocket shrunk by FIT on the end flanks (square to the flank), back face SEAT
    off the floor, front face on the old grip face n 0."""
    t = math.tan(math.radians(DT_ANG))
    k = FIT / math.cos(math.radians(DT_ANG))      # flank offset FIT square to the flank, measured along s
    b = PAD_T
    return [(X0 + k, 0.0), (X1 - k, 0.0), (X1 - k + b * t, b), (X0 + k - b * t, b)]


def grooves():
    """(s0, s1) of the rib grooves (along z, full pad height)."""
    p = RIB_W + GROOVE_W
    return [(PAD_SC + (2 * k + 1 - N_GROOVES) * p / 2 - GROOVE_W / 2, PAD_SC + (2 * k + 1 - N_GROOVES) * p / 2 + GROOVE_W / 2)
            for k in range(N_GROOVES)]


def pits():
    """(s, z) centres of the dimple pits: hex grid centred on the pad (an odd number of rows, the middle row through
    the centre), PIT_EDGE from the face edges; symmetric about the pad's s and z mid-planes."""
    k = FIT / math.cos(math.radians(DT_ANG))
    s_lo, s_hi = X0 + k + PIT_EDGE + PIT_D / 2, X1 - k - PIT_EDGE - PIT_D / 2
    z_lo, z_hi = PAD_Z[0] + PIT_EDGE + PIT_D / 2, PAD_Z[1] - PIT_EDGE - PIT_D / 2
    dz = PIT_P * math.sqrt(3) / 2
    half = int((min(PAD_ZC - z_lo, z_hi - PAD_ZC)) / dz + 1e-9)
    out = []
    for r in range(-half, half + 1):
        z = PAD_ZC + r * dz
        off = PIT_P / 2 if r % 2 else 0.0
        j = 0
        while True:
            s1 = PAD_SC + off + j * PIT_P
            if s1 > s_hi + 1e-9:
                break
            for s_ in {round(s1, 4), round(2 * PAD_SC - s1, 4)}:
                out.append((s_, round(z, 4)))
            j += 1
    return sorted(set(out))


def area(poly):
    return 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                         for i in range(len(poly))))


def frustum_v(d0, d1, h):
    return math.pi * h / 12 * (d0 * d0 + d0 * d1 + d1 * d1)


# ---------------------------------------------------------------------------- expected volumes (for the verifier)
def cone_cut_v(d, h):
    return frustum_v(d, max(d - 2 * h, 0.0), h)


def jaw_removed_volume():
    """volume the recessed jaw loses against GRIP-0197 (pocket + setback + dimple + label is measured, not computed):
    pocket (inside the jaw: n 0 .. D, z ledge .. 22) + setback box (n 0 .. SETBACK, s SB0 .. the tip, minus the part of
    it inside the pocket and minus the tip round's missing corner) + dimple cone. Returns (pocket, setback, dimple)."""
    t = math.tan(math.radians(DT_ANG))
    pocket = (X1 - X0 + D * t) * D * (ZT - POCKET_Z[0])            # trapezoid mean length (X1 - X0 + D t) x D
    # setback: s SB0 .. TIP_C straight face, n 0 .. SETBACK, z 14 .. 22, less the pocket part (s X0-.. X1+.. n 0 .. 0.6,
    # z ledge .. 22), plus the tip round segment n 0 .. SETBACK beyond TIP_C (circle R 3.5 about n 3.5)
    r = JAW_W / 2
    seg = 0.0
    m = 400
    for i in range(m):
        nn = SETBACK * (i + 0.5) / m
        seg += math.sqrt(max(r * r - (r - nn) ** 2, 0.0)) * SETBACK / m
    in_pocket = (X1 - X0 + SETBACK * t) * SETBACK * (ZT - POCKET_Z[0])
    setback = ((TIP_C - SB0) * SETBACK + seg) * JAW_H - in_pocket
    dimple = len(BUMP_S) * cone_cut_v(DIMPLE['d'], DIMPLE['h'])
    return pocket, setback, dimple


def pad_volume(surface):
    v = area(pad_poly()) * (PAD_Z[1] - PAD_Z[0]) + len(BUMP_S) * frustum_v(BUMP['d'], BUMP['d'] - 2 * BUMP['h'], BUMP['h'])
    if surface == 'ribs':
        v -= len(grooves()) * GROOVE_W * RIB_H * (PAD_Z[1] - PAD_Z[0])
    elif surface == 'dimples':
        v -= len(pits()) * cone_cut_v(PIT_D, PIT_H)
    return v


# ---------------------------------------------------------------------------- jaw sections and strength
def rects_section(s, recessed):
    """jaw cross-section at s as rectangles (n0, n1, z0, z1) in the jaw-local frame (bending about z: stress along s,
    varies with n). recessed: the v10 jaw, else GRIP-0197."""
    out = []
    full = [(0.0, JAW_W, Z0, ZT)]
    if abs(s - PB[1][0]) <= g9.JAW_SLOT / 2 + SLOT_W / 2 + 1e-9:          # B slot (through) + counterbore z 20 .. 22
        a = SLOT_W / 2
        out = [(0.0, JAW_W / 2 - a, Z0, CB_Z), (JAW_W / 2 + a, JAW_W, Z0, CB_Z),
               (0.0, JAW_W / 2 - CB_D / 2, CB_Z, ZT), (JAW_W / 2 + CB_D / 2, JAW_W, CB_Z, ZT)]
        return out
    if abs(s - PA[1][0]) <= HOLE_D / 2:
        a = HOLE_D / 2
        return [(0.0, JAW_W / 2 - a, Z0, CB_Z), (JAW_W / 2 + a, JAW_W, Z0, CB_Z),
                (0.0, JAW_W / 2 - CB_D / 2, CB_Z, ZT), (JAW_W / 2 + CB_D / 2, JAW_W, CB_Z, ZT)]
    if not recessed or s < SB0:
        return full
    t = math.tan(math.radians(DT_ANG))
    if X0 - D * t <= s <= X1 + D * t:
        # depth of the pocket at s (flanks): the pocket reaches n = D inside the floor span, less near the ends
        if X0 <= s <= X1:
            n_p = D
        elif s < X0:
            n_p = D - (X0 - s) / t
        else:
            n_p = D - (s - X1) / t
        n_p = max(n_p, SETBACK)
        out = [(n_p, JAW_W, Z0, ZT)]
        if n_p > SETBACK:
            out.append((SETBACK, n_p, Z0, POCKET_Z[0]))                 # the ledge
        return out
    return [(SETBACK, JAW_W, Z0, ZT)]


def section_props(rects):
    A = sum((n1 - n0) * (z1 - z0) for n0, n1, z0, z1 in rects)
    nc = sum((n1 - n0) * (z1 - z0) * (n0 + n1) / 2 for n0, n1, z0, z1 in rects) / A
    I = sum((z1 - z0) * (n1 - n0) ** 3 / 12 + (n1 - n0) * (z1 - z0) * ((n0 + n1) / 2 - nc) ** 2 for n0, n1, z0, z1 in rects)
    c = max(max(abs(n0 - nc), abs(n1 - nc)) for n0, n1, z0, z1 in rects)
    return dict(A=A, nc=nc, I=I, c=c, Z=I / c)


def moment_arm(s, s_load):
    """|M| per unit clamp force F at s_load (jaw on pin A (s PA) and pin B (s PB, slot: carries n loads), overhang)."""
    a, b = PA[1][0], PB[1][0]
    if s >= s_load:
        return 0.0
    if s >= b:
        return s_load - s
    if s >= a:
        return (s_load - b) * (s - a) / (b - a)
    return 0.0


def stress_scan(recessed, s_load, n=1200):
    """max bending stress per unit F along the jaw, and where; sections from rects_section."""
    worst = (0.0, None)
    for i in range(n + 1):
        s = JAW_S[0] + (JAW_S[1] - JAW_S[0]) * i / n
        m = moment_arm(s, s_load)
        if m <= 0:
            continue
        p = section_props(rects_section(s, recessed))
        sig = m / p['Z']
        if sig > worst[0]:
            worst = (sig, s)
    return worst


def tip_deflection(recessed, s_load, E, n=2000):
    """deflection at s_load per unit F (unit-load method, simply supported at A and B, overhang)."""
    a = PA[1][0]
    d = 0.0
    ds = (s_load - a) / n
    for i in range(n):
        s = a + ds * (i + 0.5)
        m = moment_arm(s, s_load)
        d += m * m / (E * section_props(rects_section(s, recessed))['I']) * ds
    return d


# ---------------------------------------------------------------------------- force (stall-limited) and the current limit
STALL_NMM = {'C001 7.4 V (SO-101 standard kit)': 1910.0, 'C018 / C047 12 V (Pro kit)': 2940.0}   # Feetech 19.5 / 30 kg cm (assumed)
F_DESIGN = 30.0     # my design clamp force (N) between the jaws: an RJ45 pulled with its latch pressed needs well under
#                     2 x mu x 30 N; set the gripper current limit for it (README)
OBJECT_W = 11.7     # RJ45 plug width
MU_PAD = (0.5, 0.9)  # TPU on a polycarbonate plug, estimate range (NEEDS PRINT TEST)


def gap_rate(gap, n=7200):
    """d(gap)/d(theta) (mm / rad) on the closing side at the given gap (crank turning +, open -> clamp)."""
    m = fb.metrics()
    th0, th1 = math.radians(m['theta_open']), math.radians(m['clamp_theta'][0])
    prev = None
    for k in range(n + 1):
        th = th0 + (th1 - th0) * k / n
        gp = g9.CLAMP_GAP + 2 * (fb.pose(th)['P'][1] - m['ymin'])
        if prev is not None and prev[1] >= gap >= gp:
            return (gp - prev[1]) / (th - prev[0])
        prev = (th, gp)
    return None


def report():
    out = {}
    pk, sb, dm = jaw_removed_volume()
    out['volumes'] = dict(pocket=pk, setback=sb, dimple=dm, pads={s: pad_volume(s) for s in SURFACES})
    E = MAT.E('PETG', 'XY', 'bending')
    s_allow = MAT.strength('PETG', 'XY', 'bending')
    loads = {'pad tip end (s X1)': X1, 'pad centre': PAD_SC, 'jaw tip (s 77)': 77.0}
    st = {}
    for lab, sl in loads.items():
        o9, s9 = stress_scan(False, sl)
        o10, s10 = stress_scan(True, sl)
        st[lab] = dict(s_load=sl, v9b=(o9, s9), v10=(o10, s10), Fmax_v9b=s_allow / 2 / o9, Fmax_v10=s_allow / 2 / o10,
                       defl_v9b=tip_deflection(False, sl, E), defl_v10=tip_deflection(True, sl, E))
    out['strength'] = dict(E=E, s_allow=s_allow, loads=st,
                           sec_pocket=section_props(rects_section(PAD_SC, True)), sec_full=section_props(rects_section(60.0, False)),
                           sec_slotB=section_props(rects_section(PB[1][0], False)))
    r = gap_rate(OBJECT_W)
    out['force'] = dict(rate=r, F_stall={k: v / abs(r) for k, v in STALL_NMM.items()},
                        tau_design=F_DESIGN * abs(r), tau_frac={k: F_DESIGN * abs(r) / v for k, v in STALL_NMM.items()})
    out['walls'] = walls()
    out['tpu'] = tpu_minima()
    out['retention'] = retention()
    return out


def walls():
    """PETG walls the pocket leaves (jaw-local), min against 1.35 (3 perimeters)."""
    t = math.tan(math.radians(DT_ANG))
    w = dict(floor_to_back=JAW_W - D, dimple_to_back=JAW_W - D - DIMPLE['h'],
             root_flank_to_B_cbore=(X0 - D * t) - CB_B[1],          # at the floor (the flank's deepest point)
             tip_flank_to_round=None, ledge=LEDGE_H,
             dimple_rim_to_ledge=(PAD_ZC - DIMPLE['d'] / 2) - POCKET_Z[0], dimple_rim_to_top=ZT - (PAD_ZC + DIMPLE['d'] / 2))
    # tip end: floor end s X1 + D t at n D to the round (R 3.5 about (TIP_C, n 3.5)) along s at n D
    r = JAW_W / 2
    w['tip_flank_to_round'] = TIP_C + math.sqrt(r * r - (r - D) ** 2) - (X1 + D * t)
    # at the face level n SETBACK: the round reaches TIP_C + sqrt(r^2 - (r - SETBACK)^2); pocket flank there X1 + SETBACK t
    w['tip_flank_to_round_at_setback'] = TIP_C + math.sqrt(r * r - (r - SETBACK) ** 2) - (X1 + SETBACK * t)
    return w


def tpu_minima():
    """printable feature sizes of each pad against TPU_MIN (pads print grip face down, ribs / pits on the bed)."""
    k = FIT / math.cos(math.radians(DT_ANG))
    gr = grooves()
    face_s = (X0 + k, X1 - k)
    end_rib = gr[0][0] - face_s[0]
    p = pits()
    pitch_min = min(math.dist(a, b) for i, a in enumerate(p) for b in p[i + 1:])
    edge = min(min(s - face_s[0], face_s[1] - s, z - PAD_Z[0], PAD_Z[1] - z) for s, z in p) - PIT_D / 2
    res = {
        'ribs': [('rib width', RIB_W, TPU_MIN['wall']), ('groove width (stays open)', GROOVE_W, TPU_MIN['gap']),
                 ('rib height', RIB_H, TPU_MIN['feature_h']), ('backing under grooves', PAD_T - RIB_H, TPU_MIN['backing']),
                 ('end rib (holds the dovetail end)', end_rib, TPU_MIN['wall'])],
        'lattice': [('2 wall loops (perimeter rim)', 2 * STEP_TPU_LINE * 2 - 0.0, TPU_MIN['wall']),
                    ('back skin 5 layers', 1.0, TPU_MIN['backing']),
                    ('lattice depth left (pad 2.3 - skin 1.0)', PAD_T - 1.0, TPU_MIN['feature_h'])],
        'dimples': [('pit diameter at the face (stays open)', PIT_D, TPU_MIN['gap']), ('pit depth', PIT_H, TPU_MIN['feature_h']),
                    ('land between pits', pitch_min - PIT_D, TPU_MIN['wall']), ('pit to pad edge', edge, TPU_MIN['wall']),
                    ('backing under pits', PAD_T - PIT_H, TPU_MIN['backing'])],
        'all': [('pad thickness', PAD_T, 2 * TPU_MIN['backing']), ('ledge-side / top-side pad edge (bump rim to edge)',
                                                                   min(PAD_ZC - BUMP['d'] / 2 - PAD_Z[0], PAD_Z[1] - PAD_ZC - BUMP['d'] / 2), TPU_MIN['wall']),
                ('bump height', BUMP['h'], TPU_MIN['feature_h'])],
    }
    return res


def retention():
    """pad loads along the jaw and in z (estimates, NEEDS PRINT TEST)."""
    flank_area = (D - SETBACK) / math.cos(math.radians(DT_ANG)) * (PAD_Z[1] - PAD_Z[0])
    Fx = MU_PAD[1] * F_DESIGN                         # friction an object can put on one pad along the jaw
    E_tpu = MAT.E('TPU 90A', 'XY', 'tensile')
    # bump lift when unclamped: the slab bows outward between its dovetail ends (fixed-fixed, span = pocket length at mid-depth)
    span = X1 - X0 + D * math.tan(math.radians(DT_ANG))
    I = (PAD_Z[1] - PAD_Z[0]) * PAD_T ** 3 / 12
    a = BUMP_S[0] - (X0 - D / 2 * math.tan(math.radians(DT_ANG)))     # bump to the near dovetail end (mid-depth)
    b = span - a
    k = 3 * E_tpu * I * span ** 3 / (a ** 3 * b ** 3)                  # fixed-fixed slab, point load at a (one bump)
    N = k * BUMP['h']
    mu = 0.4
    push = N * (1 + mu) / (1 - mu)                    # over a 45 deg flank with friction mu
    return dict(flank_area=flank_area, Fx=Fx, flank_pressure=Fx / flank_area, E_tpu=E_tpu, slab_k=k, bump_N=N, bump_push_out=push,
                bumps_push_out=len(BUMP_S) * push,
                bump_travel=ZT - PAD_ZC)


def check():
    """asserts the design rules (used by gen and verify)."""
    w = walls()
    for kk in ('floor_to_back', 'dimple_to_back', 'root_flank_to_B_cbore', 'tip_flank_to_round', 'tip_flank_to_round_at_setback'):
        assert w[kk] >= 1.35 - 1e-9, (kk, w[kk])
    assert w['dimple_rim_to_ledge'] >= 1.35 and w['dimple_rim_to_top'] >= 1.35, w
    for lst in tpu_minima().values():
        for name, val, lim in lst:
            assert val >= lim - 1e-9, (name, val, lim)
    assert SB0 - CB_B[1] >= 0.5
    gr = grooves()
    assert all(b[0] - a[1] >= RIB_W - 1e-9 for a, b in zip(gr, gr[1:]))
    p = pits()
    assert all(any(abs(q[0] - (2 * PAD_SC - s)) < 1e-6 and abs(q[1] - z) < 1e-6 for q in p) for s, z in p), 'pits not symmetric in s'
    assert all(any(abs(q[0] - s) < 1e-6 and abs(q[1] - (2 * PAD_ZC - z)) < 1e-6 for q in p) for s, z in p), 'pits not symmetric in z'
    return True


if __name__ == '__main__':
    check()
    r = report()
    import json
    print(json.dumps(r, indent=1, default=lambda o: round(o, 4) if isinstance(o, float) else str(o)))
