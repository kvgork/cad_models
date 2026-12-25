"""Generate the desk display v2b bezel fit kit DESK-9003 (4 fit bezels DESK-0009 .. DESK-0012).

    python3 desk_display/tools/gen_v2b.py       # writes desk_display/v2b_bezel-fit/cad/DESK-9003_assy-bezel-fit-kit.json
    tools/build.sh desk_display/v2b_bezel-fit   # or: solidcraft-cli run <json> --save <sc>
    python3 desk_display/tools/verify_v2b.py    # checks -> cad/DESK-9003.verify.log

Why (user report 2026-12-25): the printed v2 bezel DESK-0004 X1 is too tight, the touch lens "can only go in for a
bit but not fully", although its seat is the one the DESK-0007 coupon ring picked (bore 39.0, 6 crush ribs 0.05 into
the nominal lens).  The coupon ring was 1.6 mm wall x 3 mm high; the bezel is a 3.5 mm wall with a snap groove and the
lens slides ~9.5 mm through the bore from the back.  This kit repeats the REAL bezel 4 times (same shell, chamfer, lip,
window, FPC / USB / tab notches, snap groove, release holes, full 11.78 depth) and changes only the crush-rib depth.

The bezel geometry is NOT copied: gen_v2.bezel() is called with only rib_crush (and the part number / feature-name
prefix) changed in this process, so gen_v2.py and v2_lens-fit stay untouched and the bezels match DESK-0004 exactly.
Each bezel gets a debossed rib label on its outer side wall (see LBL below for why not on the back rim).

Cause found while building (user 2026-12-25, Waveshare drawing saved as v2b_bezel-fit/docs/
RP2350-Touch-LCD-1.28_dimensions_waveshare.png): the "droplet" the user saw is the PCB's USB tab.  Per the drawing the
tab is wider than in the vendor STEP (LIB-0031): sides leave the R18.75 circle at |x| 12.64 (25.28 across, 7.48 above
the tab bottom), run down to R2 corners on a bottom 20.74 below the centre (39.49 - 18.75).  At y -17 the drawing tab is
|x| ~10.4, the STEP's 45 deg tab |x| 9.4, the bezel bore |x| 9.56 and the v2 USB notch |x| 9.0: the PCB corners hit the
bezel wall just behind the lens.  So every fit bezel here also gets a TAB POCKET: the union (convex hull) of the drawing
tab and the STEP tab, offset by TAB_CLR, from the lens back plane to the bezel back (merges with the USB notch).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402

VDIR = 'desk_display/v2b_bezel-fit'
REV = 'X1'
PROJECT = 'desk_display'
ASSY = 'DESK-9003'
REF_BEZEL = G.BEZEL                      # DESK-0004: the bezel these copy
# (PN, rib_crush mm into the NOMINAL lens radius, label, feature prefix).  Positive = rib tips inside the lens
# (interference), negative = tips clear of the nominal lens.  +0.05 = DESK-0004 as printed (control).
VARIANTS = [('DESK-0009', 0.05, '+05', 'F09'), ('DESK-0010', 0.00, '0', 'F10'),  # all with the tab pocket
            ('DESK-0011', -0.05, '-05', 'F11'), ('DESK-0012', -0.10, '-10', 'F12')]
PITCH = 52.0                             # bezel spacing in the assembly (46 shell + 6)

# label on the outer side wall.  The back rim is 3.5 wide, but behind the snap groove (r <= 20.105, 0.35 below the
# back face) and the release holes only r 20.55 .. 22.55 is solid enough for a 0.6 deboss: 2 mm, below the 4 mm
# text rule.  The side wall stands vertical in print (front face down), has 3.5 mm of wall to the bore at z -3 .. -8
# (in front of the groove, behind the ribs' band z -0.6 .. -2.95 that sits inside the bore anyway) and touches no fit
# in this kit.  Angle 315 deg: clear of the USB / tab notches (247 .. 293), the FPC notch (56 .. 124) and the release
# holes (0.8, 164.8, 200.8).  The label sits on a flat facet (r_flat, from z flat_z0 to the back face) and is debossed a
# uniform deb into it: debossed straight into the curved wall, the text ends ran out to ~0 depth and tools/islands.py
# found 1-cell islands there (first build, 2026-12-25).
LBL = dict(ang=315.0, z=-5.5, h=4.0, r_flat=22.2, deb=0.6, r_floor=21.6, flat_hw=6.5, flat_z0=-1.5)
LBL_P = dict(
    lbl_ang=(LBL['ang'], 'label centre angle on the side wall (deg, puck frame): clear of USB, tab, FPC notches and release holes'),
    lbl_z=(LBL['z'], 'label centre z (puck frame): between the front chamfer and the snap groove'),
    lbl_h=(LBL['h'], 'label capital height (bold, >= 4 mm rule)'),
    lbl_flat=(LBL['r_flat'], 'flat label facet radius (chord +-6.0 on the R23 shell), from z flat_z0 to the back face'),
    lbl_deb=(LBL['deb'], 'label deboss depth into the facet (uniform)'),
)
# ---- PCB USB tab, puck frame P (centre = display centre, tab toward -Y).  Uncertain values taken on the wide side.
TAB_DRAW = dict(
    r=18.76,            # PCB radius: drawing R18.75, STEP polygon circumradius 18.76 -> the larger
    y_bot=-(39.49 - 18.75),          # tab bottom: drawing 39.49 overall - R18.75 = 20.74 below the centre (STEP 20.605)
    x_leave=25.28 / 2,  # sides leave the circle at |x| 12.64 (drawing 25.28; STEP 45 deg sides leave at |x| 11.93)
    r_corner=2.0,       # drawing R2.00 bottom corners
    x_corner=6.5,       # bottom-corner centres |x|: read from the photo only (flat ~11.5 .. 13.5): 6.5 = flat 13, wide side
)
TAB_STEP = [(6.38, -20.01), (6.24, -20.15), (5.14, -20.605), (13.26, -13.13)]   # LIB-0031 body_topology (verify_v2b),
#                                                       right half: 45 deg side face end points, rounds, flat edge
TAB_CLR = 0.3           # pocket clearance round the tab envelope (coordinator brief 2026-12-25)
BEZEL_KEYS = ['lip_t', 'lens_tol', 'fit_clr', 'rib_d', 'rib_lead', 'win_clr', 'win_ch', 'puck_r', 'grv_up', 'grv_w',
              'grv_d', 'arm_t', 'arm_slot', 'arm_len', 'barb_len', 'barb_ax', 'cov_clr', 'fpc_clr', 'tab_clr', 'usb_w',
              'usb_clr']


def tab_outline_drawing(n_arc=24):
    """closed CCW outline of the PCB tab per the Waveshare drawing (right half mirrored): circle point where the side
    leaves, straight side tangent to the R2 bottom corner, bottom flat.  Only the part below y = -12 (the tab)."""
    d = TAB_DRAW
    ax, ay = d['x_leave'], -math.sqrt(d['r'] ** 2 - d['x_leave'] ** 2)
    cx, cy, rc = d['x_corner'], d['y_bot'] + d['r_corner'], d['r_corner']
    # tangent from A to the corner circle (outer side): angle of the tangent point on the corner circle
    dx, dy = ax - cx, ay - cy
    L = math.hypot(dx, dy)
    a = math.atan2(dy, dx) - math.acos(rc / L)          # tangent point on the side away from the tab centre
    right = [(ax, -12.0), (ax, ay)]
    a0, a1 = a, -math.pi / 2
    right += [(cx + rc * math.cos(a0 + (a1 - a0) * i / n_arc), cy + rc * math.sin(a0 + (a1 - a0) * i / n_arc))
              for i in range(n_arc + 1)]
    left = [(-x, y) for x, y in reversed(right)]
    return right + left


def hull(pts):
    pts = sorted(set((round(x, 6), round(y, 6)) for x, y in pts))

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def tab_envelope():
    """drawing tab U STEP tab (convex hull), no clearance.  The drawing's side leaves the circle at |x| 12.64 with a
    convex kink (it is steeper than the circle tangent there, so it runs up to ~0.45 outside the R18.76 circle lower
    down); a side tangent to the circle would leave at (14.68, -11.68) and be 25.9 wide at the 7.48 level, not 25.28."""
    step = TAB_STEP + [(-x, y) for x, y in TAB_STEP]
    return hull(tab_outline_drawing() + step)


def tab_pocket(n=48):
    """the envelope offset by TAB_CLR (Minkowski with a circle, n points: inner chord error 0.3 (1 - cos 3.75) = 0.0006)"""
    pts = [(x + TAB_CLR * math.cos(2 * math.pi * k / n), y + TAB_CLR * math.sin(2 * math.pi * k / n))
           for x, y in tab_envelope() for k in range(n)]
    return hull(pts)


def rib_radii(crush):
    """(rib tip radius, rib axis radius) for a crush value, exactly as gen_v2 derives R_RIB_TIP / R_RIB_AX"""
    tip = round(B.LENS_D / 2 - crush, 4)
    return tip, tip + G.V['rib_d'] / 2


def fx(v, n=4):
    return round(float(v), n)


def side_label(s, name, text):
    a = LBL['ang'] * G.DEG
    n = (math.cos(a), math.sin(a), 0.0)                      # outward normal = x_dir x y_dir
    plane = {"origin": [fx(LBL['r_floor'] * n[0]), fx(LBL['r_floor'] * n[1]), fx(LBL['z'])],
             "x_dir": [fx(n[1], 9), fx(-n[0], 9), 0], "y_dir": [0, 0, -1]}   # text upright with the front face down
    # flat facet: rectangle in a plane tangent at r_flat, cut outward past the shell (sketch v = lbl_z - z)
    fplane = dict(plane, origin=[fx(LBL['r_flat'] * n[0]), fx(LBL['r_flat'] * n[1]), fx(LBL['z'])])
    hw, v0, v1 = LBL['flat_hw'], LBL['z'] - LBL['flat_z0'], LBL['z'] - (G.Z_BACK - 0.1)
    s.c("sketch.create", plane=fplane, name=f"{name}Flat_sk")
    s.c("sketch.line", points=[[-hw, fx(v0)], [hw, fx(v0)], [hw, fx(v1)], [-hw, fx(v1)]], closed=True)
    s.c("sketch.finish")
    s.c("solid.extrude", **s.tgt(dict(distance=f"{fx(G.V['puck_r'] - LBL['r_flat'] + 0.5)} mm", operation="cut",
                                      name=f"{name}Flat"), "cut"))
    s.c("sketch.create", plane=plane, name=f"{name}_sk")
    s.c("sketch.text", text=text, at=[0, 0], height=f"{LBL['h']} mm", align="center", vertical_align="middle",
        font="Liberation Sans", bold=True)
    s.c("sketch.finish")
    s.c("solid.extrude", **s.tgt(dict(distance=f"{fx(G.V['puck_r'] - LBL['r_floor'] + 0.5)} mm", operation="cut",
                                      name=name), "cut"))


def fit_bezel(s, pn, crush, text, pre):
    """one DESK-0004 copy: gen_v2.bezel() with rib_crush / part number swapped in this process, names prefixed"""
    keep = (G.BEZEL, G.V['rib_crush'], G.R_RIB_TIP, G.R_RIB_AX)
    try:
        G.BEZEL = pn
        G.V['rib_crush'] = crush
        G.R_RIB_TIP, G.R_RIB_AX = rib_radii(crush)
        n0 = len(s.cmds)
        G.bezel(s)
        for c in s.cmds[n0:]:
            if 'name' in c['params'] and c['command'] != 'component.create':
                c['params']['name'] = f"{pre}{c['params']['name']}"
    finally:
        G.BEZEL, G.V['rib_crush'], G.R_RIB_TIP, G.R_RIB_AX = keep
    cut_tab_pocket(s, pre)
    side_label(s, f"{pre}BezelLabel", text)


def cut_tab_pocket(s, pre):
    """PCB tab pocket from the bezel back to the lens back plane (the lens itself is round and stays in the bore)"""
    s.prism(f"{pre}BezelTabPocket", "XY", G.Z_BACK - 0.1, tab_pocket(), G.Z_LENS_BACK - G.Z_BACK + 0.1, "cut")


def build():
    s = G.Script()
    reg = parts.register()
    s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                             revision=REV, project=PROJECT))
    for k in BEZEL_KEYS:
        v, com = G.P[k]
        s.c("parameters.add", name=k, expression=f"{v} mm", comment=f"{com} (as DESK-0004, gen_v2)")
    for pn, crush, text, pre in VARIANTS:
        s.c("parameters.add", name=f"rib_crush_{pre.lower()}", expression=f"{crush} mm",
            comment=f"{pn}: crush rib tips {crush:+.2f} inside the nominal lens radius (label {text}; NEEDS PRINT TEST)")
    s.c("parameters.add", name="tab_pocket_clr", expression=f"{TAB_CLR} mm",
        comment="pocket clearance round the PCB USB tab envelope (Waveshare drawing U LIB-0031 STEP; NEEDS PRINT TEST)")
    for k, (v, com) in LBL_P.items():
        s.c("parameters.add", name=k, expression=f"{v} {'deg' if k == 'lbl_ang' else 'mm'}", comment=com)
    for pn, crush, text, pre in VARIANTS:
        s.c("component.activate", component=0)
        fit_bezel(s, pn, crush, text, pre)
    s.c("component.activate", component=0)
    for pn, *_ in VARIANTS:
        s.c("component.metadata.set", component=parts.fname(pn), part_number=pn,
            description=reg[pn]['Description'], revision=REV, bom_type="normal")
    # exports in the puck frame (as DESK-0004's), before the layout moves
    for pn, *_ in VARIANTS:
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(pn, REV, ext)}", bodies=[parts.fname(pn)])
            if ext != 'step':
                p['quality'] = 'fine'
            s.c(f"file.export_{ext}", **p)
    for i, (pn, *_) in enumerate(VARIANTS):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world",
            matrix=[[1, 0, 0, layout_x(i)], [0, 1, 0, 0], [0, 0, 1, 0]], move_grounded=True)
    path = os.path.join(ROOT, VDIR, 'cad', f"{parts.fname(ASSY)}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(s.cmds, fh, indent=1)
        fh.write('\n')
    return path


def layout_x(i):
    return fx((i - (len(VARIANTS) - 1) / 2) * PITCH)


if __name__ == '__main__':
    print(build())
