"""Generate fit_coupons/v2_finray-pad-tests: 19 TPU pad test inserts for the C8 pad slot block (GRIP-0234).

Every insert has the C8 interface of fit_coupons v1 exactly: the 17.8 x 20.5 footprint (P4 halves: 8.8 long), the
dovetail tongue (FIT 0.1 per face) and the snap bump at x +6.8, so each one slides into the same slot block. Only the
structure between the back face (tongue side) and the grip face changes. Three groups:

  FR1 ... FR8  fin-ray matrix: one variable at a time against the P1 baseline (padsv5 FR: flank 1.0, rib 0.9, lean 15,
               fillet 0.5, end wall 1.0; proximal depth 4.5, 3 ribs). Built here (section()).
  P2a ... P4   the v5 finger pad concepts (articulated_finger/concepts/v5_pads), built from padsv5's OWN section and
               feature functions (DESIGN_FNS) on the proximal at depth 4.5. The module's envelope is set, in this process
               only, to a rectangle (zb = zf = 71 .. 91.5, the C8 20.5) with one slot at z 81 and its bump at z 88.5
               (= C8 y 7.5): padsv5.py itself is not edited. The parts are built in the finger frame as gen_v5_pads does
               and moved rigidly into the coupon frame (finger y -> X, z - 81 -> Y, x + 12.6 -> Z).
  R1 ... R4    rounded structures: round tubes, leaning ovals, arched fin-ray ribs, wavy ribs (cells with filleted
               corners from rounded_cell()).

The C8 numbers are FROZEN from the v1 scripts (GRIP-0234 / GRIP-0235 JSON), not imported from padsv5: padsv5 moved to
the two-slot interface after v1 was built, and GRIP-0234 is reused unchanged. (padsv5's tongue_poly on the rectangle
set reproduces the frozen tongue; the verifier checks that.)

ID: a tally on the -Y end face: one raised bar = 5, one raised dot = 1 (ID 13 = 2 bars + 3 dots). FR1 ... FR8 = 1 ... 8,
then P2a 9, P4 10 (both halves), P2b 11, P2c 12, P2d 13, P2e 14, R1 15, R2 16, R3 17, R4 18.

Frames (as v1 C8):
  insert build / export frame: x along the slot (-8.9 .. 8.9), y across it (-10.0 .. 10.5, +Y = finger tip side, the
      bump end), z = 0 the grip (front) face, z = depth the back face, tongue and bump above it.
  slot block frame (GRIP-0234): palm face z = 0, slot floor z 1.8, IN end at +x. Seated insert = insert frame moved by
      z -(depth + SEAT).
Print (print_orient.json): every insert but P2a lies on its -X end face (each layer = the section, no bridges). P2d pillars and
P2e domes too: measured on the STLs, grip face down leaves ~290-320 mm2 of the base hanging (> 75 deg) over the pillars /
domes, on the end face only the pillar undersides (23 mm2 > 75 deg, short horizontal 2 mm cantilevers) and the dome rims
(30 mm2 > 45 deg, 0 > 75 deg) overhang. P2a (lattice A, a solid block in CAD) prints grip face DOWN with the slicer
settings of LATTICE_A_SLICER (plate_settings_finray.py writes them into the TPU plate as per-object settings): no bottom
shell, so the open gyroid face is the grip face, as padsv5 lattice A wants (there it is printed back face down with the
contact face open on top; flipped here so the tongue needs no support).

Run from the repo root:
    python3 fit_coupons/tools/gen_finray_pads.py         # writes cad/GRIP-9030_assy-finray-pad-tests.json
    tools/build.sh fit_coupons/v2_finray-pad-tests        # .sc + exports, print list, plates, sort sheet
    python3 fit_coupons/tools/plate_settings_finray.py    # P2a gyroid per-object setting into the TPU plate, re-slice
    python3 fit_coupons/tools/verify_finray_pads.py       # checks; writes cad/finray-pad-tests.verify.log
    python3 fit_coupons/tools/docs_finray_pads.py         # pictures
"""
import contextlib
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'articulated_finger', 'tools'))
import parts  # noqa: E402
import padsv5 as pd  # noqa: E402
import pillowpads as pp  # noqa: E402   (registers the slim-finger pillow designs in padsv5.DESIGN_FNS)

V1 = 'fit_coupons/v1_metal-hardware'
VDIR = 'fit_coupons/v2_finray-pad-tests'
REV = 'X1'
PROJECT = 'fit_coupons'
ASSY = 'GRIP-9030'
SLOT_PN, FLAT_PN = 'GRIP-0234', 'GRIP-0235'
EPS = 0.1           # cutters run this far past the faces they open
SEAT = 0.1          # insert back face to the palm surface (padsv5 SEAT, as v1 GRIP-0235)
FIT = 0.1           # tongue to slot per face (padsv5 FIT, as v1)
WALL_MIN = 0.84     # two 0.42 extrusion lines
END_WALL = 1.0      # padsv5 FR end_wall
FILLET = 0.5        # padsv5 FR fillet: cell corners rounded
ARC_SEG = 6         # polyline segments per fillet
MARK = dict(d=1.2, h=0.5, sink=0.2, pitch=2.0, bar=2.6)   # ID marks: dot cone d 1.2 at the face, 0.5 high, 45 deg; bar
#                                                           ridge, same profile, up to 2.6 long along Z
LATTICE_A_SLICER = {                 # Bambu Studio per-object settings for P2a (padsv5 LAT_A: gyroid 15-20 %, 2 walls,
    'sparse_infill_pattern': 'gyroid',   # open contact face, 1.0 back skin), printed grip face down
    'sparse_infill_density': '15%',
    'wall_loops': '2',
    'bottom_shell_layers': '0',          # grip face on the bed stays open (the lattice is the contact face)
    'bottom_shell_thickness': '0',
    'top_shell_layers': '5',             # back face skin 1.0 under the tongue (5 x 0.2)
    'top_shell_thickness': '1',
}
SOLID_SLICER = {'sparse_infill_density': '100%'}   # every other insert prints solid, as modelled: the plate default (15 %
#                                                    grid) would hollow the tongue, the chevron / pillar / dome bases and
#                                                    the solid parts of the rounded sections and change what is compared


def slicer_keys(v):
    """Bambu Studio per-object settings of insert v (plate_settings_finray.py)."""
    return LATTICE_A_SLICER if v['id'] == 'P2a' else SOLID_SLICER


D45 = 4.5           # depth of every insert but FR2 / FR3 (the v5 proximal pad depth)


def fx(v):
    return round(v, 4)


# ----------------------------------------------------------------------------- the inserts
BASE = dict(depth=4.5, ribs=3, lean=15.0, flank=1.0, rib=0.9)
DESIGNS = [
    dict(id='FR1', pn='GRIP-0243', change={}, what='baseline = P1 (padsv5 FR, proximal)'),
    dict(id='FR2', pn='GRIP-0244', change=dict(depth=6.5), what='deeper: 6.5 (v5 thin finger proximal F1)'),
    dict(id='FR3', pn='GRIP-0245', change=dict(depth=8.5), what='deepest: 8.5 (12 mm slim finger preview)'),
    dict(id='FR4', pn='GRIP-0246', change=dict(ribs=5), what='more ribs: 5'),
    dict(id='FR5', pn='GRIP-0247', change=dict(lean=0.0), what='ribs square to the faces (lean 0)'),
    dict(id='FR6', pn='GRIP-0248', change=dict(lean=30.0), what='more lean: 30'),
    dict(id='FR7', pn='GRIP-0249', change=dict(flank=0.85, rib=0.85), what='thin walls: flanks + ribs 0.85'),
    dict(id='FR8', pn='GRIP-0250', change=dict(flank=1.2, rib=1.2), what='thick walls: flanks + ribs 1.2'),
    dict(id='P2a', pn='GRIP-0251', kind='pad', key='lattice-slicer', num=9, orient='z',
         what='lattice A: solid block, slicer gyroid 15 % (plate setting)'),
    dict(id='P4a', pn='GRIP-0252', kind='pad', key='finray', piece=0, num=10,
         what='P4 fin-ray split, +X half with the snap bump'),
    dict(id='P4b', pn='GRIP-0253', kind='pad', key='finray', piece=1, num=10, bump=False,
         what='P4 fin-ray split, -X half, no bump (the C8 block has one dimple)'),
    dict(id='P2b', pn='GRIP-0254', kind='pad', key='lattice-sheet', num=11, what='lattice B: sinusoidal sheet core'),
    dict(id='P2c', pn='GRIP-0255', kind='pad', key='chevron', num=12, what='chevron tread on a 3.8 base'),
    dict(id='P2d', pn='GRIP-0256', kind='pad', key='pillars', num=13, what='soft pillars on a 2.5 base'),
    dict(id='P2e', pn='GRIP-0257', kind='pad', key='domes', num=14, what='hollow domes on a 2.5 base'),
    dict(id='R1', pn='GRIP-0258', kind='round', shape='tubes', num=15, what='5 round tube cells d 2.5'),
    dict(id='R2', pn='GRIP-0259', kind='round', shape='ovals', num=16, what='4 oval cells leaning 25 deg'),
    dict(id='R3', pn='GRIP-0260', kind='round', shape='arched', num=17, what='fin-ray FR1 with arched ribs (bow 0.6)'),
    dict(id='R4', pn='GRIP-0261', kind='round', shape='wavy', num=18, what='3 wavy ribs (one sine wave, amplitude 0.45)'),
    # 2026-12-14 (user: "Are these taller pads also on the test plate? If not place them as well" + pillow pads): the slim
    # finger's (articulated_finger/concepts/v5_pads_slim) depths and designs on the same C8 interface
    dict(id='FR9', pn='GRIP-0262', change=dict(depth=7.5), num=19, what='slim middle depth: 7.5 (concept v5_pads_slim S1)'),
    dict(id='S2b65', pn='GRIP-0263', kind='pad', key='lattice-sheet', depth=6.5, period=7.0, num=20,
         what='slim S2b lattice B, depth 6.5, period 7 (proximal / distal)'),
    dict(id='S2b75', pn='GRIP-0264', kind='pad', key='lattice-sheet', depth=7.5, period=7.0, num=21,
         what='slim S2b lattice B, depth 7.5, period 7 (middle)'),
    dict(id='PW1', pn='GRIP-0265', kind='pad', key='pillow-finray-c1', depth=6.5, num=22,
         what='slim S5 pillow fin-ray: crown 1, corners R2, depth 6.5'),
    dict(id='PW2', pn='GRIP-0266', kind='pad', key='pillow-hollow-c2', depth=6.5, num=23,
         what='slim S6 hollow pillow: crown 1 (S6 proximal), R2, depth 6.5'),
    dict(id='PW3', pn='GRIP-0267', kind='pad', key='pillow-finray-c2', depth=7.5, crown=2.0, num=24,
         what='slim S7 pillow fin-ray: crown 2 (S7 middle / distal), R2, depth 7.5'),
]
for _i, _v in enumerate(DESIGNS):
    _v.setdefault('kind', 'fr')
    _v.setdefault('orient', 'x')
    _v.setdefault('bump', True)
    _v.setdefault('num', _i + 1)
    _v.update(BASE, **_v.get('change', {})) if _v['kind'] == 'fr' else _v.setdefault('depth', D45)
VARIANTS = [v for v in DESIGNS if v['kind'] == 'fr']      # the FR matrix (one change at a time)
ROUND = dict(tubes=dict(n=5, d=2.5), ovals=dict(n=4, a=2.0, b=1.0, tilt=25.0),
             arched=dict(bow=0.6), wavy=dict(amp=0.45, waves=1.0, lean=0.0))


# ----------------------------------------------------------------------------- C8 interface, frozen from v1
def v1_script(pn):
    with open(os.path.join(ROOT, V1, 'cad', parts.fname(pn) + '.json'), encoding='utf-8') as fh:
        return json.load(fh)


def _sketch_pts(cmds, sk):
    i = next(k for k, c in enumerate(cmds) if c['command'] == 'sketch.create' and c['params'].get('name') == sk)
    return [tuple(p) for p in cmds[i + 1]['params']['points']]


def _feat(cmds, name):
    return next(c['params'] for c in cmds if c['params'].get('name') == name)


def _par(cmds, name):
    e = next(c['params']['expression'] for c in cmds if c['command'] == 'parameters.add' and c['params']['name'] == name)
    return float(e.split()[0])


def c8_frozen():
    """C8 slot (block frame y, z) and tongue (v1 insert frame, back face z 2.0), footprint, bump and dimple."""
    blk, ins = v1_script(SLOT_PN), v1_script(FLAT_PN)
    slab = _feat(ins, 'Slab')
    L, W, zb = _par(ins, 'ins_len'), _par(ins, 'ins_t'), _par(ins, 'back_t')
    yc = slab['center'][1]
    bump = _feat(ins, 'Bump')
    dim = _feat(blk, 'Dimple')
    blkbox = _feat(blk, 'Block')
    g = dict(slot=_sketch_pts(blk, 'PadSlot_sk'), tongue_v1=_sketch_pts(ins, 'Tongue_sk'), zb_v1=zb,
             L=L, y0=yc - W / 2, y1=yc + W / 2,
             bump=dict(d=_par(ins, 'bump_d'), h=_par(ins, 'bump_h'), x=bump['base'][0], y=bump['base'][1],
                       sink=fx(zb - bump['base'][2])),
             dimple=dict(d=_par(blk, 'dimple_d'), h=_par(blk, 'dimple_h'), x=dim['base'][0], y=dim['base'][1]),
             block=dict(L=_par(blk, 'pad_w'), T=_par(blk, 'pad_t'), H=_par(blk, 'pad_h'), yc=blkbox['center'][1]),
             blk_cmds=blk)
    assert (L, W, zb) == (17.8, 20.5, 2.0) and (g['y0'], g['y1']) == (-10.0, 10.5), (L, W, zb, g['y0'], g['y1'])
    assert g['bump'] == dict(d=1.8, h=0.45, x=6.8, y=7.5, sink=0.2), g['bump']
    assert (g['dimple']['d'], g['dimple']['h'], g['dimple']['x'], g['dimple']['y']) == (2.2, 0.6, 6.8, 7.5)
    return g


C8 = c8_frozen()
ZC = 81.0           # finger z of the C8 slot centre in the rectangle set (C8 y -10 .. 10.5 = finger z 71 .. 91.5)


# ----------------------------------------------------------------------------- padsv5 on the C8 rectangle
@contextlib.contextmanager
def padsv5_rect(depth=D45, period=None):
    """padsv5 module state (this process only) = the thin set with a rectangular proximal envelope (back and front
    faces both z 71 .. 91.5) and ONE slot at z 81 (C8: bottom 7.0, depth 1.8) with its bump at z 88.5 (C8 y 7.5); the
    proximal depth `depth` (thin: 4.5; the slim inserts 6.5 / 7.5) and the lattice B period `period` (thin: 6.0; slim 7.0)."""
    es = pd.CUR['es'] or 'thin'
    pd.use('thin')
    pd.ENV_Z['proximal'] = dict(zb=(C8['y0'] + ZC, C8['y1'] + ZC), zf=(C8['y0'] + ZC, C8['y1'] + ZC))
    pd.SLOT['proximal'] = [dict(z=ZC, depth=1.8, bottom=7.0, bump_at=ZC + C8['bump']['y'])]
    assert pd.DEPTH['proximal'] == D45 and pd.SEAT == SEAT and pd.FIT == FIT
    pd.DEPTH['proximal'] = depth
    p_old = pd.LAT_B['period']['thin']
    if period is not None:
        pd.LAT_B['period']['thin'] = period
    crowns = {k: v['crown'] for k, v in pp.PILLOWS.items()}   # restored in place (the design functions hold these dicts)
    try:
        yield pd
    finally:
        pd.LAT_B['period']['thin'] = p_old
        for k, c in crowns.items():
            pp.PILLOWS[k]['crown'] = c
        pd.use(es)


def pad_piece(v):
    """(y range in the finger = X range in the coupon) of a padsv5 design piece."""
    if 'piece' in v:
        return tuple(pd.PIECES['split'][v['piece']]['y'])
    return (-pd.YI, pd.YI)


def pad_design(v):
    with padsv5_rect(v['depth'], v.get('period')):
        if 'crown' in v:                               # PW3: one crown for the coupon (the slim set has one per phalanx)
            pp.PILLOWS[v['key']]['crown'] = v['crown']
        r = pd.DESIGN_FNS[v['key']]('proximal', pad_piece(v))
        r = dict(r)
        r['xfront'] = pd.xfront('proximal')
        r['tongue_f'] = pd.tongue_poly('proximal')
        r['h'] = {'chevron': pd.CHEV['h'], 'pillars': pd.PIL['h'], 'domes': pd.DOME['h']}.get(v['key'], 0.0)
    return r


def f2c(x, z, depth=D45):
    """Finger (x, z) -> coupon (y, z) for an insert of `depth` (the y offset is the slot centre, x = 0 at the grip face)."""
    return (z - ZC, x + 8.1 + depth)


def f2c_matrix(depth=D45):
    """finger -> coupon: X = y, Y = z - 81, Z = x + 8.1 + depth (depth 4.5: Z = x + 12.6)."""
    return [[0, 1, 0, 0], [0, 0, 1, -ZC], [1, 0, 0, 8.1 + depth]]


F2C_MATRIX = f2c_matrix()


# ----------------------------------------------------------------------------- 2D geometry (insert frame y, z)
def area(poly):
    return 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])))


def clip_above(poly, z0):
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ia, ib = a[1] >= z0, b[1] >= z0
        if ia:
            out.append(a)
        if ia != ib:
            t = (z0 - a[1]) / (b[1] - a[1])
            out.append((a[0] + t * (b[0] - a[0]), z0))
    return out


def clean(pts, tol=0.003):
    """Drop points that round onto their neighbour (SolidCraft refuses zero-length sketch lines)."""
    out = []
    for q in pts:
        q = (fx(q[0]), fx(q[1]))
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > tol:
            out.append(q)
    while len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


def round_poly(poly, r, k=ARC_SEG):
    """Convex polygon with every corner replaced by an arc of radius r (k segments, points on the arc)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, a, b = poly[i], poly[i - 1], poly[(i + 1) % n]
        u1 = ((a[0] - p[0]), (a[1] - p[1]))
        u2 = ((b[0] - p[0]), (b[1] - p[1]))
        l1, l2 = math.hypot(*u1), math.hypot(*u2)
        u1, u2 = (u1[0] / l1, u1[1] / l1), (u2[0] / l2, u2[1] / l2)
        th = math.acos(max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1])))
        t = r / math.tan(th / 2)
        assert t < min(l1, l2) / 2 - 1e-6, f'fillet {r} does not fit at corner {p}: tangent {t:.3f}, edges {l1:.3f} {l2:.3f}'
        bis = (u1[0] + u2[0], u1[1] + u2[1])
        bl = math.hypot(*bis)
        c = (p[0] + bis[0] / bl * r / math.sin(th / 2), p[1] + bis[1] / bl * r / math.sin(th / 2))
        t1 = (p[0] + t * u1[0], p[1] + t * u1[1])
        t2 = (p[0] + t * u2[0], p[1] + t * u2[1])
        out += _arc(c, r, t1, t2, k)
    return [(fx(a), fx(b)) for a, b in out]


def _arc(c, r, p0, p1, k=ARC_SEG):
    a1 = math.atan2(p0[1] - c[1], p0[0] - c[0])
    a2 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    return [(c[0] + r * math.cos(a1 + da * j / k), c[1] + r * math.sin(a1 + da * j / k)) for j in range(k + 1)]


def section(v):
    """FR fin-ray section of variant v: outer rectangle, cells (rounded quads), rib centre lines.
    Ribs: centre lines through (y_k, depth / 2), y_k evenly between the end walls' inner faces; direction from the grip
    face to the back face (tan(lean), 1): + = leans toward +Y (finger tip side) on the way to the back (padsv5 FR)."""
    y0, y1, D = C8['y0'], C8['y1'], v['depth']
    fl, rb, n, tl = v['flank'], v['rib'], v['ribs'], math.tan(math.radians(v['lean']))
    ylo, yhi, zm = y0 + END_WALL, y1 - END_WALL, D / 2
    span = yhi - ylo
    yk = [ylo + span * (k + 1) / (n + 1) for k in range(n)]
    off = rb / 2 / math.cos(math.radians(v['lean']))
    lines = [(ylo, 0.0)]
    for y in yk:
        lines += [(y - off, tl), (y + off, tl)]
    lines.append((yhi, 0.0))
    z0, z1 = fl, D - fl
    cells, quads = [], []
    for i in range(n + 1):
        (ya, sa), (yb, sb) = lines[2 * i], lines[2 * i + 1]
        yl = lambda z, y=ya, s=sa: y + (z - zm) * s   # noqa: E731
        yr = lambda z, y=yb, s=sb: y + (z - zm) * s   # noqa: E731
        q = [(yl(z0), z0), (yr(z0), z0), (yr(z1), z1), (yl(z1), z1)]
        quads.append(q)
        cells.append(round_poly(q, FILLET))
    rect = [(y0, 0.0), (y1, 0.0), (y1, D), (y0, D)]
    ribs = [((y + (0 - zm) * tl, 0.0), (y + (D - zm) * tl, D)) for y in yk]
    return dict(rect=rect, cells=cells, quads=quads, ribs=ribs, yk=yk, pitch=span / (n + 1),
                cell_w=[min(q[1][0] - q[0][0], q[2][0] - q[3][0]) for q in quads])


# ---- rounded cells: two side curves (graphs y = f(z) offset along their true normal), flank lines, filleted corners
def _edge(B, s):
    """Point of boundary B = (f, df, off) at parameter s: centre line (f(s), s) offset `off` along its +Y normal."""
    f, df, off = B
    d = df(s)
    n = math.hypot(1.0, d)
    return (f(s) + off / n, s - off * d / n)


def _corner(B, side, zline, up, r):
    """Fillet between boundary B (cell on its +Y side if side = +1, -Y if -1) and the line z = zline (cell above it if
    up). Returns (s, tangent point on the line, centre, tangent point on B)."""
    f, df, off = B
    Bc = (f, df, off + side * r)
    target = zline + r if up else zline - r
    lo, hi = zline - 3.0, zline + 3.0
    for _ in range(80):
        m = (lo + hi) / 2
        if _edge(Bc, m)[1] < target:
            lo = m
        else:
            hi = m
    s = (lo + hi) / 2
    c = _edge(Bc, s)
    return s, (c[0], zline), c, _edge(B, s)


def rounded_cell(L, R, z0, z1, r=FILLET, step=0.15):
    """Cell between left boundary L and right boundary R, flank lines z0 (bottom) and z1 (top), corners filleted r;
    counter-clockwise in (y, z)."""
    bl, br = _corner(L, 1, z0, True, r), _corner(R, -1, z0, True, r)
    tr, tl = _corner(R, -1, z1, False, r), _corner(L, 1, z1, False, r)

    def run(B, s0, s1):
        n = max(2, int(abs(s1 - s0) / step))
        return [_edge(B, s0 + (s1 - s0) * j / n) for j in range(1, n)]
    pts = [bl[1], br[1]] + _arc(br[2], r, br[1], br[3]) + run(R, br[0], tr[0]) + _arc(tr[2], r, tr[3], tr[1])
    pts += [tl[1]] + _arc(tl[2], r, tl[1], tl[3]) + run(L, tl[0], bl[0]) + _arc(bl[2], r, bl[3], bl[1])
    return clean(pts)


def ellipse(c, a, b, tilt, n=72):
    t = math.radians(tilt)
    return [(c[0] + a * math.cos(u) * math.cos(t) - b * math.sin(u) * math.sin(t),
             c[1] + a * math.cos(u) * math.sin(t) + b * math.sin(u) * math.cos(t))
            for u in (2 * math.pi * k / n for k in range(n))]


def round_section(v):
    """Cells of a rounded design (coupon y, z), depth 4.5, flanks 1.0, end walls 1.0."""
    y0, y1, D = C8['y0'], C8['y1'], v['depth']
    fl = BASE['flank']
    ylo, yhi = y0 + END_WALL, y1 - END_WALL
    span = yhi - ylo
    P = ROUND[v['shape']]
    if v['shape'] == 'tubes':
        q = span / P['n']
        cells = [clean([(ylo + q * (k + 0.5) + P['d'] / 2 * math.cos(2 * math.pi * j / 72), D / 2 + P['d'] / 2 * math.sin(2 * math.pi * j / 72))
                        for j in range(72)]) for k in range(P['n'])]
        return dict(cells=cells, pitch=q, note=f"{P['n']} circles d {P['d']}, pitch {q:.2f}")
    if v['shape'] == 'ovals':
        q = span / P['n']
        cells = [clean(ellipse((ylo + q * (k + 0.5), D / 2), P['a'], P['b'], P['tilt'])) for k in range(P['n'])]
        hz = math.sqrt((P['a'] * math.sin(math.radians(P['tilt']))) ** 2 + (P['b'] * math.cos(math.radians(P['tilt']))) ** 2)
        assert D / 2 - hz >= fl - 1e-3, ('oval flank', D / 2 - hz)
        return dict(cells=cells, pitch=q, note=f"{P['n']} ellipses {2 * P['a']} x {2 * P['b']}, tilt {P['tilt']}, pitch {q:.2f}")
    n, rb, zm = BASE['ribs'], BASE['rib'], D / 2
    yk = [ylo + span * (k + 1) / (n + 1) for k in range(n)]
    if v['shape'] == 'arched':
        t, s = math.tan(math.radians(BASE['lean'])), P['bow']
        mk = lambda y: (lambda z: y + (z - zm) * t + s * (1 - ((z - zm) / (D / 2)) ** 2),   # noqa: E731
                        lambda z: t - 2 * s * (z - zm) / (D / 2) ** 2)
    else:
        A, k_ = P['amp'], 2 * math.pi * P['waves'] / D
        mk = lambda y: (lambda z: y + A * math.sin(k_ * z), lambda z: A * k_ * math.cos(k_ * z))   # noqa: E731
    bounds = [(lambda z: ylo, lambda z: 0.0, 0.0)]
    for y in yk:
        f, df = mk(y)
        bounds += [(f, df, -rb / 2), (f, df, rb / 2)]
    bounds.append((lambda z: yhi, lambda z: 0.0, 0.0))
    cells = [rounded_cell(bounds[2 * i], bounds[2 * i + 1], fl, D - fl) for i in range(n + 1)]
    ribs = []
    for y in yk:
        f, _ = mk(y)
        ribs.append([(f(z), z) for z in [D * j / 30 for j in range(31)]])
    return dict(cells=cells, ribs=ribs, pitch=span / (n + 1), note='')


def tongue(v):
    """C8 tongue in this insert's frame: v1's polygon moved up by depth - 2.0 (neck 0.4 into the back flank)."""
    dz = v['depth'] - C8['zb_v1']
    return [(fx(a), fx(b + dz)) for a, b in C8['tongue_v1']]


def slot_in_insert(v):
    """The C8 slot cut (block frame) in this insert's frame, seated: z_ins = depth + SEAT + z_block."""
    return [(a, b + v['depth'] + SEAT) for a, b in C8['slot']]


def frustum(d0, d1, h):
    return math.pi * h / 12 * (d0 * d0 + d0 * d1 + d1 * d1)


def xrange_(v):
    return pad_piece(v) if v['kind'] == 'pad' else (-C8['L'] / 2, C8['L'] / 2)


def face_z(v):
    """Z range of the solid -Y end face (where the ID marks go). Pillows: the flat part of the end only (the rounded
    corner toward the grip face is left out)."""
    if v['kind'] == 'pad' and v['key'] in pp.PILLOWS:
        ol = [f2c(x, z, v['depth']) for x, z in pad_design(v)['outline']]
        zs = [q[1] for q in ol if abs(q[0] - C8['y0']) < 1e-6]
        return (fx(min(zs)), fx(max(zs)))
    if v['kind'] == 'pad':
        return ({'chevron': pd.CHEV['h'], 'pillars': pd.PIL['h'], 'domes': pd.DOME['h']}.get(v['key'], 0.0), v['depth'])
    return (0.0, v['depth'])


def marks(v):
    """ID tally on the -Y end face: [('bar' | 'dot', x)], bars first, pitch MARK['pitch'], centred on the piece."""
    nb, nd = divmod(v['num'], 5)
    kinds = ['bar'] * nb + ['dot'] * nd
    x0, x1 = xrange_(v)
    xc = (x0 + x1) / 2
    return [(k, fx(xc + (i - (len(kinds) - 1) / 2) * MARK['pitch'])) for i, k in enumerate(kinds)]


def bar_len(v):
    z0, z1 = face_z(v)
    return fx(min(MARK['bar'], z1 - z0 - 1.2))


# ----------------------------------------------------------------------------- script
class Builder:
    """Commands for one insert + the solid steps the verifier measures (name, kind, expected volume change)."""

    def __init__(self, B):
        self.B, self.c, self.steps = B, [], []

    def add(self, command, step=None, **params):
        self.c.append({"command": command, "params": params})
        if step:
            self.steps.append(step)

    def prism(self, plane, offset, pts, dist, op, name, dv):
        self.add("sketch.create", plane=plane, offset=offset, name=f"{name}_sk")
        self.add("sketch.line", points=[[a, b] for a, b in pts], closed=True)
        self.add("sketch.finish")
        kw = dict(body_name=self.B) if op == 'new' else dict(targets=[self.B])
        self.add("solid.extrude", step=(name, 'block' if op == 'new' else op, dv), distance=dist, operation=op, name=name, **kw)


def insert_build(v, B):
    """Commands and steps that build insert v as body B in its own (coupon) frame."""
    b = Builder(B)
    P, p = v['id'], v['id'].lower()
    D = v['depth']
    yc = (C8['y0'] + C8['y1']) / 2
    x0, x1 = xrange_(v)
    L = x1 - x0
    b.add("parameters.add", name=f"{p}_depth", expression=f"{D} mm", comment=f"{P}: insert depth, grip face to back face ({v['what']}). NEEDS PRINT TEST")
    if v['kind'] == 'fr':
        S = section(v)
        b.add("parameters.add", name=f"{p}_flank", expression=f"{v['flank']} mm", comment=f"{P}: grip and back flank thickness (section from gen_finray_pads.section)")
        b.add("parameters.add", name=f"{p}_rib", expression=f"{v['rib']} mm", comment=f"{P}: rib thickness square to the rib")
        b.add("parameters.add", name=f"{p}_lean", expression=f"{v['lean']} deg", comment=f"{P}: rib lean toward +Y from the grip face to the back face")
        b.add("parameters.add", name=f"{p}_ribs", expression=f"{v['ribs']}", comment=f"{P}: rib count, evenly between the end walls")
    if v['kind'] in ('fr', 'round'):
        cells = section(v)['cells'] if v['kind'] == 'fr' else round_section(v)['cells']
        b.add("solid.box", step=(f"{P}_Section", 'block', L * (C8['y1'] - C8['y0']) * D), length="ins_len", width="ins_t",
              height=f"{p}_depth", center=[0.0, fx(yc), fx(D / 2)], operation="new", name=f"{P}_Section", body_name=B)
        for k, cell in enumerate(cells):
            b.prism("YZ", f"-ins_len / 2 - {EPS} mm", cell, f"ins_len + {2 * EPS} mm", 'cut', f"{P}_Cell{k}", area(cell) * L)
    else:
        r = pad_design(v)
        xb = r['xfront'] + r['h']                     # base front face (finger x)
        ol = clean(r['outline'])
        b.prism("XZ", f"{fx(x0)} mm", [(a, -c) for a, c in ol], f"{fx(L)} mm", 'new', f"{P}_Section", area(ol) * L)
        for k, cell in enumerate(r['cells']):
            cl = clean(cell)
            b.prism("XZ", f"{fx(x0 - 0.5)} mm", [(a, -c) for a, c in cl], f"{fx(L + 1.0)} mm", 'cut', f"{P}_Cell{k}", area(cl) * L)
        nrev = sum(1 for ft in r['feats'] if ft['k'] == 'rev')
        for k, ft in enumerate(r['feats']):
            nm = f"{P}_{ft.get('tag', 'feat')}_{k}"
            if ft['k'] == 'yz':
                pts = clean(ft['pts'])
                b.prism("YZ", f"{fx(ft['x0'])} mm", pts, f"{fx(ft['x1'] - ft['x0'])} mm", 'join', nm, area(pts) * (xb - ft['x0']))
            elif ft['k'] == 'cone':
                ht = ft['h']
                d_at = ft['d0'] + (ft['d1'] - ft['d0']) * 0.05 / ht      # diameter at the base face (0.05 in)
                b.add("solid.cone", step=(nm, 'join', frustum(d_at, ft['d1'], ht - 0.05)), diameter=f"{fx(ft['d0'])} mm",
                      top_diameter=f"{fx(ft['d1'])} mm", height=f"{fx(ht)} mm", base=[fx(q) for q in ft['base']],
                      axis=[fx(q) for q in ft['axis']], operation="join", targets=[B], name=nm)
            elif ft['k'] == 'rev':
                b.add("sketch.create", plane="XZ", offset=f"{fx(ft['y'])} mm", name=f"{nm}_sk")
                b.add("sketch.line", points=[[a, -c] for a, c in clean(ft['pts'])], closed=True)
                b.add("sketch.finish")
                b.add("solid.revolve", step=(nm, 'join', r['feat_vol'] / nrev), sketch=f"{nm}_sk",
                      axis={"origin": [fx(q) for q in ft['axis_o']], "dir": [round(q, 9) for q in ft['axis_d']]},
                      angle="360 deg", operation="join", targets=[B], name=nm)
            else:
                raise ValueError(ft['k'])
        b.add("solid.move", step=(f"{P}_ToCoupon", 'move', 0.0), bodies=[B], matrix=f2c_matrix(D), name=f"{P}_ToCoupon")
    # C8 interface (coupon frame): tongue, bump, ID marks
    T = tongue(v)
    full = abs(L - C8['L']) < 1e-9                    # full-length inserts follow ins_len
    b.prism("YZ", "-ins_len / 2" if full else f"{fx(x0)} mm", T, "ins_len" if full else f"{fx(L)} mm", 'join', f"{P}_Tongue",
            area(clip_above(T, D)) * L)
    bm = C8['bump']
    if v['bump']:
        b.add("solid.cone", step=(f"{P}_Bump", 'join', frustum(bm['d'], bm['d'] - 2 * bm['h'], bm['h'])),
              diameter=f"bump_d + {fx(2 * bm['sink'])} mm", top_diameter="bump_d - 2 * bump_h", height=f"bump_h + {bm['sink']} mm",
              base=[bm['x'], bm['y'], fx(D - bm['sink'])], axis="Z", operation="join", name=f"{P}_Bump", targets=[B])
    z0, z1 = face_z(v)
    zc = fx((z0 + z1) / 2)
    y0 = C8['y0']
    for k, (kind, x) in enumerate(marks(v)):
        if kind == 'dot':
            b.add("solid.cone", step=(f"{P}_Dot{k}", 'join', frustum(MARK['d'], MARK['d'] - 2 * MARK['h'], MARK['h'])),
                  diameter=f"dot_d + {fx(2 * MARK['sink'])} mm", top_diameter="dot_d - 2 * dot_h", height=f"dot_h + {MARK['sink']} mm",
                  base=[x, fx(y0 + MARK['sink']), zc], axis=[0, -1, 0], operation="join", name=f"{P}_Dot{k}", targets=[B])
        else:
            lb = bar_len(v)
            w0, w1 = MARK['d'] + 2 * MARK['sink'], MARK['d'] - 2 * MARK['h']
            pts = [(x - w0 / 2, y0 + MARK['sink']), (x + w0 / 2, y0 + MARK['sink']), (x + w1 / 2, y0 - MARK['h']), (x - w1 / 2, y0 - MARK['h'])]
            b.prism("XY", f"{fx(zc - lb / 2)} mm", [(fx(a), fx(c)) for a, c in pts], f"{lb} mm", 'join', f"{P}_Bar{k}",
                    (MARK['d'] + w1) / 2 * MARK['h'] * lb)
    return b


def expected(v):
    b = insert_build(v, 'X')
    steps = b.steps
    vol = 0.0
    for name, kind, dv in steps:
        vol += -dv if kind == 'cut' else dv
    x0, x1 = xrange_(v)
    T = tongue(v)
    bbox = ((x0, C8['y0'] - MARK['h'], 0.0), (x1, C8['y1'], fx(max(p[1] for p in T))))
    return dict(steps=steps, volume=vol, bbox=bbox)


def body(pn, inst=''):
    return parts.fname(pn) + (f'_{inst}' if inst else '')


def shared_params():
    bm = C8['bump']
    c = []
    add = lambda command, **params: c.append({"command": command, "params": params})   # noqa: E731
    add("parameters.add", name="ins_len", expression=f"{C8['L']} mm", comment="insert length along the slot = C8 insert GRIP-0235 (finger width - 0.1 per side)")
    add("parameters.add", name="ins_t", expression=f"{fx(C8['y1'] - C8['y0'])} mm", comment="insert across the slot = C8 insert GRIP-0235 (v5 proximal envelope back face)")
    add("parameters.add", name="bump_d", expression=f"{bm['d']} mm", comment="snap bump cone base = C8 GRIP-0235 (padsv5 BUMP)")
    add("parameters.add", name="bump_h", expression=f"{bm['h']} mm", comment="snap bump height 45 deg = C8 GRIP-0235 (padsv5 BUMP)")
    add("parameters.add", name="dot_d", expression=f"{MARK['d']} mm", comment="ID dot diameter at the -Y end face (tally: dot = 1, bar = 5)")
    add("parameters.add", name="dot_h", expression=f"{MARK['h']} mm", comment="ID dot / bar height, 45 deg")
    return c


def block_cmds(inst):
    """GRIP-0234 exactly as v1 builds it (its own script), body and feature names suffixed with the instance."""
    B = body(SLOT_PN, inst)
    out = []
    for cmd in C8['blk_cmds']:
        k = cmd['command']
        if k.startswith('file.') or k == 'document.metadata.set' or k == 'parameters.add':
            continue
        p = json.loads(json.dumps(cmd['params']))
        if 'name' in p:
            p['name'] = f"{inst}_{p['name']}"
        if 'body_name' in p:
            p['body_name'] = B
        if 'targets' in p:
            p['targets'] = [B]
        out.append({"command": k, "params": p})
    return out


def block_params():
    return [c for c in C8['blk_cmds'] if c['command'] == 'parameters.add']


GAP_B = 8.5         # space between the two slot blocks (y)
PARK_Y = -30.0      # parked inserts: rows in front of the blocks
ROW_DY = -30.0
PARK_PITCH = 24.0
PER_ROW = 7


def layout():
    """Placement (translation) of every component in the assembly frame (= block A's frame)."""
    T = C8['block']['T']
    pos = {'A': (0.0, 0.0, 0.0), 'B': (0.0, fx(T + GAP_B), 0.0)}
    seat = {'FR1': 'A', 'FR2': 'B'}
    parked = [v for v in DESIGNS if v['id'] not in seat]
    for v in DESIGNS:
        z = -(v['depth'] + SEAT)
        if v['id'] in seat:
            bx = pos[seat[v['id']]]
            pos[v['id']] = (bx[0], bx[1], fx(z))
        else:
            i = parked.index(v)
            row, col = divmod(i, PER_ROW)
            pos[v['id']] = (fx((col - (PER_ROW - 1) / 2) * PARK_PITCH), PARK_Y + row * ROW_DY, fx(z))
    return pos, seat


def assembly():
    reg = parts.register()
    cmds = [{"command": "document.metadata.set", "params": {"values": dict(
        part_number=ASSY, description=reg[ASSY]['Description'], revision=REV, project=PROJECT)}}]
    cmds += block_params() + shared_params()
    comps = []
    for inst in ('A', 'B'):
        name = body(SLOT_PN, inst)
        cmds.append({"command": "component.activate", "params": {"component": 0}})
        cmds.append({"command": "component.create", "params": {"name": name, "activate": True, "grounded": inst == 'A'}})
        cmds += block_cmds(inst)
        comps.append((name, SLOT_PN, inst))
    for v in DESIGNS:
        B = body(v['pn'], v['id'])
        cmds.append({"command": "component.activate", "params": {"component": 0}})
        cmds.append({"command": "component.create", "params": {"name": B, "activate": True, "grounded": False}})
        cmds += insert_build(v, B).c
        # export in the build (coupon) frame, before any occurrence move (cad-print-kit: export_stl writes the world frame)
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(v['pn'], REV, ext)}", bodies=[B])
            if ext != 'step':
                p['quality'] = 'fine'
            cmds.append({"command": f"file.export_{ext}", "params": p})
        comps.append((B, v['pn'], v['id']))
    cmds.append({"command": "component.activate", "params": {"component": 0}})
    pos, _ = layout()
    for name, pn, inst in comps:
        t = pos[inst]
        if any(t):
            cmds.append({"command": "occurrence.move", "params": {"occurrence": f"{name}:1", "translate": list(t)}})
    for name, pn, inst in comps:
        cmds.append({"command": "component.metadata.set", "params": {
            "component": name, "part_number": pn, "description": reg[pn]['Description'], "revision": REV,
            "bom_type": "normal"}})
    return cmds


def write_assembly():
    path = os.path.join(ROOT, VDIR, 'cad', parts.fname(ASSY) + '.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    os.makedirs(os.path.join(ROOT, VDIR, 'exports'), exist_ok=True)
    text = json.dumps(assembly(), indent=1) + '\n'
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:   # unchanged script keeps its mtime
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(text)
    return path


def copy_slot_exports():
    """GRIP-0234 is reused unchanged: its v1 exports are copied byte for byte (LFS stores them once)."""
    out = []
    for ext in ('step', 'stl', '3mf'):
        f = parts.export(SLOT_PN, REV, ext)
        src, dst = os.path.join(ROOT, V1, 'exports', f), os.path.join(ROOT, VDIR, 'exports', f)
        if not os.path.exists(dst) or open(src, 'rb').read() != open(dst, 'rb').read():
            shutil.copy2(src, dst)
        out.append(dst)
    return out


def write_orient():
    d = {"_note": ("model direction that faces the bed (tools/plates.py, tools/sortsheet.py). All inserts "
                   "lie on their -X end face: every layer is the section, so ribs, cells, sheets and "
                   "flanks print as upright walls with no bridges, and the grip load (along Z) and the bending lie in the "
                   "layer plane (cad-print-kit: build Z perpendicular to load). P2d pillars and P2e domes also lie on the "
                   "end face: grip face down would hang ~300 mm2 of base over air; on the end face only the pillar "
                   "undersides (short 2 mm horizontal cantilevers, NEEDS PRINT TEST) and dome rims overhang. "
                   "P2a (lattice A) prints grip face down with per-object slicer settings (gyroid 15 %, 2 walls, no "
                   "bottom shell so the gyroid is the open grip face, 1.0 back skin; plate_settings_finray.py); its grip "
                   "load crosses the layers (compression). Exception for all: sliding the insert in pulls the tongue along X. GRIP-0234 palm face down, as in v1.")}
    for v in DESIGNS:
        d[v['pn']] = [-1, 0, 0] if v['orient'] == 'x' else [0, 0, -1]
    d[SLOT_PN] = [0, 0, -1]
    with open(os.path.join(ROOT, VDIR, 'print_orient.json'), 'w', encoding='utf-8') as fh:
        json.dump(d, fh, indent=1)
        fh.write('\n')


def main():
    for v in DESIGNS:
        e = expected(v)
        print(f"{v['id']:4s} {v['pn']} ID {v['num']:2d} {v['kind']:5s} marks {[k for k, _ in marks(v)]}: "
              f"{len(e['steps'])} solid steps, volume {e['volume']:.1f} mm3")
    print(os.path.relpath(write_assembly(), ROOT))
    write_orient()
    for p in copy_slot_exports():
        print('copied', os.path.relpath(p, ROOT))


if __name__ == '__main__':
    main()
