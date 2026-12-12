"""Generate the fit coupons for the v5m metal-hardware finger (fit_coupons/v1_metal-hardware).

Each coupon is a small block, printed on its bottom face (z = 0 is the bed), with one kind of hole at several drawn
sizes side by side. Every size is debossed next to its hole (sketch.text with a text_expression, so a label follows
its parameter) and every coupon carries its ID (C1 ... C8) on the left. The sizes come from
articulated_finger/concepts/v5_materials/README.md "Holes and fits" and articulated_finger/tools/gen_v5m.py; the
C8 pad slot comes from articulated_finger/tools/padsv5.py (proximal slot, FIT, DIMPLE, BUMP), imported, not copied.

Run from the repo root:
    python3 fit_coupons/tools/gen_fit_coupons.py            # writes cad/<PN>_<name>.json per coupon
    tools/build.sh fit_coupons/v1_metal-hardware            # builds .sc + exports, print list, plates, sort sheet
    python3 fit_coupons/tools/verify_fit_coupons.py         # checks; writes cad/fit-coupons.verify.log

Layout of a normal coupon (x along the block, y across, z up):
    x 0 .. ID_W        ID column: "C<n>" turned 90 deg
    then one column per size; each row of features = a label strip (size, centred in front of (-y of) its hole, 0.8 away) then the holes; 2.5 between rows.
    Walls: hole (or its lead-in / counterbore) edge to the block edge >= EDGE, between holes >= 2 x EDGE.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'articulated_finger', 'tools'))
import parts  # noqa: E402

VDIR = 'fit_coupons/v1_metal-hardware'
REV = 'X1'
PROJECT = 'fit_coupons'
PN = {'C1': 'GRIP-0227', 'C2': 'GRIP-0228', 'C3': 'GRIP-0229', 'C4': 'GRIP-0230', 'C5': 'GRIP-0231',
      'C6': 'GRIP-0232', 'C7': 'GRIP-0233', 'C8': 'GRIP-0234', 'C8i': 'GRIP-0235'}

# ----------------------------------------------------------------------------- common (all NEEDS PRINT TEST)
TH = 3.5            # size label cap height (Liberation Sans Bold: stem ~0.7 mm, wider than the 0.4 nozzle line)
TH_ID = 4.0         # coupon ID cap height (cad-print-kit: bold capitals >= 4 mm)
DEB = 0.6           # deboss depth (>= 0.4 asked; cad-print-kit 0.6)
FONT = 'Liberation Sans'   # installed system font (bold face); the built-in font has no bold
ID_W = 6.5          # ID column width (text turned 90 deg: 4 mm cap height + margins)
EDGE = 2.5          # hole edge to block edge (and half the wall between neighbours)
LAB_EDGE = 1.2      # block edge (or previous row's hole edge) to the label strip
LAB_GAP = 0.8       # label strip to its own hole (or lead-in / counterbore) edge: every label sits in front (-y) of its hole
ROW_GAP = 2.5       # previous row's hole edge to the next label strip (> LAB_GAP, so a label reads as its own hole's)
LAB_SEP = 2.0       # minimum space between neighbouring labels
LEAD = 0.3          # 0.3 x 45 deg lead-in / bed-edge chamfer (cad-print-kit: press fits, elephant foot)
EPS = 0.1           # cutters run this far past the faces they open

# Liberation Sans Bold advance widths (em); cap height ~0.70 em (measured: "3.02" at 3.5 mm = 9.75 mm wide)
ADV = dict({c: 0.556 for c in '0123456789'}, **{'.': 0.278, 'C': 0.722, 'L': 0.611, 'I': 0.278, 'N': 0.722, ' ': 0.278})


def text_w(s, h):
    return sum(ADV[ch] for ch in s) * h / 0.70


def fx(v):
    return round(v, 4)


# ----------------------------------------------------------------------------- one coupon script
class Coupon:
    def __init__(self, key, desc):
        self.key, self.pn = key, PN[key]
        self.body = parts.fname(self.pn)
        self.desc = desc
        self.cmds = []
        self.params = {}          # name -> value (mm)
        self.steps = []           # (feature name, kind 'block'|'cut'|'join'|'label', expected volume change or None)
        self.holes = []           # dict(name, d, axis, at (point on axis)) for the verifier (body_topology)
        self.labels = []          # dict(name, text, x, y, w)
        self.block_v = 0.0
        self.bbox = None
        self.c("document.metadata.set", values=dict(part_number=self.pn, description=desc, revision=REV,
                                                    project=PROJECT))

    def c(self, command, **params):
        self.cmds.append({"command": command, "params": params})

    def par(self, name, val, comment, unit='mm'):
        self.params[name] = val
        self.c("parameters.add", name=name, expression=f"{fx(val)} {unit}", comment=comment)
        return name

    def _tgt(self, p, op):
        p.update({"body_name": self.body} if op == "new" else {"targets": [self.body]})
        return p

    def box(self, x, y, z, name, op="join", L=None, W=None, H=None, dv=None):
        """Axis box x/y/z = (lo, hi). L/W/H: parameter expressions for the sizes (else numbers)."""
        p = dict(length=L or f"{fx(x[1] - x[0])} mm", width=W or f"{fx(y[1] - y[0])} mm",
                 height=H or f"{fx(z[1] - z[0])} mm",
                 center=[fx((x[0] + x[1]) / 2), fx((y[0] + y[1]) / 2), fx((z[0] + z[1]) / 2)], operation=op, name=name)
        self.c("solid.box", **self._tgt(p, op))
        self.steps.append((name, 'block' if op == "new" else op, dv))

    def vhole(self, name, d, x, y, z0, z1, dv):
        """Vertical cylinder cut, diameter = parameter d, from z0 to z1."""
        self.c("solid.cylinder", **self._tgt(dict(diameter=d, height=f"{fx(z1 - z0)} mm", base=[fx(x), fx(y), fx(z0)],
                                                  axis="Z", operation="cut", name=name), "cut"))
        self.steps.append((name, 'cut', dv))

    def cone(self, name, d_base, d_top, x, y, z_base, h, dv):
        """45 deg cone cut (lead-in / chamfer / dimple); h < 0 goes down."""
        self.c("solid.cone", **self._tgt(dict(diameter=d_base, top_diameter=d_top, height=f"{fx(h)} mm",
                                              base=[fx(x), fx(y), fx(z_base)], axis="Z", operation="cut", name=name),
                                         "cut"))
        self.steps.append((name, 'cut', dv))

    def prism_yz(self, name, pts, x0, length, op, dv):
        """Profile in (y, z) on the YZ plane at x0, extruded along +X."""
        self.c("sketch.create", plane="YZ", offset=f"{fx(x0)} mm", name=f"{name}_sk")
        self.c("sketch.line", points=[[fx(a), fx(b)] for a, b in pts], closed=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self._tgt(dict(distance=f"{fx(length)} mm", operation=op, name=name), op))
        self.steps.append((name, op, dv))

    def prism_xz(self, name, pts, y0, length, op, dv):
        """Profile in world (x, z) on the XZ plane at y0, extruded along +Y. SolidCraft 0.55's XZ sketch: (u, v) =
        world (x, -z), extrusion along +Y (probed with a box: v 2..3 gave z -3..-2)."""
        self.c("sketch.create", plane="XZ", offset=f"{fx(y0)} mm", name=f"{name}_sk")
        self.c("sketch.line", points=[[fx(a), fx(-b)] for a, b in pts], closed=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self._tgt(dict(distance=f"{fx(length)} mm", operation=op, name=name), op))
        self.steps.append((name, op, dv))

    def label(self, name, expr, text, x, y, z_top, h=TH, angle=0.0):
        """Debossed text (expression `expr`, shown as `text`) centred on (x, y) in the top face z_top."""
        self.c("sketch.create", plane="XY", offset=f"{fx(z_top - DEB)} mm", name=f"{name}_sk")
        p = dict(text_expression=expr, at=[fx(x), fx(y)], height=f"{h} mm", align="center", vertical_align="middle",
                 font=FONT, bold=True)
        if angle:
            p['angle'] = angle
        self.c("sketch.text", **p)
        self.c("sketch.finish")
        self.c("solid.extrude", **self._tgt(dict(distance=f"{DEB + EPS} mm", operation="cut", name=name), "cut"))
        self.steps.append((name, 'label', None))
        w = text_w(text, h)
        self.labels.append(dict(name=name, text=text, x=x, y=y, w=w, h=h, angle=angle))

    def exports(self):
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(self.pn, REV, ext)}", bodies=[self.body])
            if ext != 'step':
                p['quality'] = 'fine'
            self.c(f"file.export_{ext}", **p)

    def write(self):
        path = os.path.join(ROOT, VDIR, 'cad', f"{self.body}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        os.makedirs(os.path.join(ROOT, VDIR, "exports"), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(self.cmds, fh, indent=1)
            fh.write('\n')
        return path

    def verify_script(self):
        """The same script with an inspect.measure after every solid feature, model.faces at the end, no exports."""
        out = []
        for cmd in self.cmds:
            if cmd['command'].startswith('file.export'):
                continue
            out.append(cmd)
            if cmd['command'] in ('solid.box', 'solid.cylinder', 'solid.cone', 'solid.extrude'):
                out.append({"command": "inspect.measure", "params": {"bodies": [self.body]}})
        out.append({"command": "model.faces", "params": {"body": self.body}})
        return out


# ----------------------------------------------------------------------------- analytic volumes
def v_cyl(d, L):
    return math.pi * d * d / 4 * L


def v_lead(d, c=LEAD):
    """Material a 45 deg lead-in c deep removes round an existing hole of diameter d (frustum minus the hole)."""
    r = d / 2
    return math.pi * (((r + c) ** 3 - r ** 3) / 3 - r * r * c)


def v_teardrop(d, L):
    r = d / 2
    return (math.pi * r * r + r * r * (1 - math.pi / 4)) * L


def poly_area(pts):
    return 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])))


def frustum(d0, d1, h):
    return math.pi * h / 12 * (d0 * d0 + d0 * d1 + d1 * d1)


# ----------------------------------------------------------------------------- row / column layout
def columns(cells):
    """cells: list per column of (r_out, label text). Returns x centres and the block length (incl. ID column).
    Column width = hole (r_out) + EDGE (so EDGE of wall between neighbours) or the label + 1.2, whichever is wider;
    EDGE / 2 more after the last column (EDGE to the end face)."""
    xs, x = [], ID_W
    for col in cells:
        w = max(max(2 * r + EDGE for r, _ in col), max(text_w(t, TH) + LAB_SEP for _, t in col))
        xs.append(x + w / 2)
        x += w
    return xs, x + EDGE / 2


def rows(r_outs, y0=0.0):
    """r_outs: biggest r_out per row. Returns (label centre y, hole centre y) per row and the y where the last row
    ends (its hole edge)."""
    out, y = [], y0
    for i, r in enumerate(r_outs):
        gap = LAB_EDGE if i == 0 else ROW_GAP
        yl = y + gap + TH / 2
        yh = y + gap + TH + LAB_GAP + r
        out.append((yl, yh))
        y = yh + r
    return out, y


def block(cp, L, W, H, comment_h):
    """Main block on the bed; sizes rounded once here (the parameters and the expected volumes use the same)."""
    L, W, H = fx(L), fx(W), fx(H)
    cp.par('block_l', L, 'coupon length (x): ID column + one column per size')
    cp.par('block_w', W, 'coupon width (y): label strip + hole per row + edge wall')
    cp.par('block_h', H, comment_h)
    cp.box((0, L), (0, W), (0, H), 'Block', op="new", L='block_l', W='block_w', H='block_h', dv=L * W * H)
    cp.block_v = L * W * H
    return L, W, H


def id_label(cp, x0, y0, y1, z_top):
    cp.label('LabelID', f"'{cp.key[:2]}'", cp.key[:2], x0 + ID_W / 2, (y0 + y1) / 2, z_top,
             h=TH_ID, angle=90.0)


def through(cp, name, d_par, x, y, H, bot=False, top=False):
    d = cp.params[d_par]
    cp.vhole(name, d_par, x, y, -EPS, H + EPS, v_cyl(d, H))
    cp.holes.append(dict(name=name, d=d, axis='Z', at=(x, y), r_out=d / 2 + (LEAD if bot or top else 0.0)))
    if bot:      # bed-side 0.3 x 45 deg (elephant foot) / lead-in
        cp.cone(f"{name}_bed_chamfer", f"{d_par} + {fx(2 * (LEAD + EPS / 2))} mm", d_par, x, y, -EPS / 2,
                LEAD + EPS / 2, v_lead(d))
    if top:
        cp.cone(f"{name}_top_lead_in", f"{d_par} + {fx(2 * (LEAD + EPS / 2))} mm", d_par, x, y, H + EPS / 2,
                -(LEAD + EPS / 2), v_lead(d))


# ----------------------------------------------------------------------------- C1 dowel press
def c1():
    cp = Coupon('C1', 'COUPON, FIT, DOWEL PRESS, D3 2.9/3.0/3.1, D2 1.9/2.0/2.1')
    H = 6.0
    d2 = [('d2_a', 1.9), ('d2_b', 2.0), ('d2_c', 2.1)]
    d3 = [('d3_a', 2.9), ('d3_b', 3.0), ('d3_c', 3.1)]
    for n, v in d2:
        cp.par(n, v, 'Ø2 m6 dowel pressed in, drawn hole (v5m PRESS2 = 2.1). NEEDS PRINT TEST')
    for n, v in d3:
        cp.par(n, v, 'Ø3 m6 dowel pressed in, drawn hole (v5m PRESS3 = 3.1). NEEDS PRINT TEST')
    cp.par('lead_in', LEAD, 'lead-in 45 deg at both ends (cad-print-kit, small vertical press holes)')
    lab = lambda v: f"{v:.1f}"
    cells = [[(d2[i][1] / 2 + LEAD, lab(d2[i][1])), (d3[i][1] / 2 + LEAD, lab(d3[i][1]))] for i in range(3)]
    xs, L = columns(cells)
    (r1, r2), ytop = rows([max(v for _, v in d2) / 2 + LEAD, max(v for _, v in d3) / 2 + LEAD])
    W = ytop + EDGE
    L, W, _ = block(cp, L, W, H, 'coupon height = press depth (through, >= 6 asked)')
    for row, (yl, yh), tag in ((d2, r1, 'D2'), (d3, r2, 'D3')):
        for i, (n, v) in enumerate(row):
            through(cp, f"Hole{tag}_{'abc'[i]}", n, xs[i], yh, H, bot=True, top=True)
            cp.label(f"Label{tag}_{'abc'[i]}", f"number({n}, 1)", lab(v), xs[i], yl, H)
    id_label(cp, 0, 0, W, H)
    cp.bbox = ((0, 0, 0), (L, W, H))
    return cp


# ----------------------------------------------------------------------------- C2 dowel turning
def c2():
    cp = Coupon('C2', 'COUPON, FIT, DOWEL TURNING, D3 3.00/3.02/3.05 + HORIZONTAL 3.02')
    H = 4.0                                 # turning length 4 (as the v5m Q stubs, 3 x 4 dowels)
    ds = [('dt_a', 3.00), ('dt_b', 3.02), ('dt_c', 3.05)]
    for n, v in ds:
        cp.par(n, v, 'Ø3 turning hole, vertical in print, ream Ø3.0 H7 after (v5m TURN3 = 3.02). NEEDS PRINT TEST')
    cp.par('dt_h', 3.02, 'Ø3 turning hole, horizontal in print (teardrop point up, as the finger pivots). NEEDS PRINT TEST')
    cp.par('bed_chamfer', LEAD, 'bed-side 0.3 x 45 deg on the vertical holes (elephant foot, cad-print-kit)')
    lab = lambda v: f"{v:.2f}"
    rh = 3.02 / 2
    cells = [[(v / 2 + LEAD, lab(v))] for _, v in ds] + [[(rh, lab(3.02))]]
    xs, L = columns(cells)
    ((yl, yh),), ytop = rows([max(v for _, v in ds) / 2 + LEAD])
    W = ytop + EDGE
    zc = 2.0 + rh + 0.5                     # horizontal hole axis: 2.5 wall under it
    Ht = round(zc + rh * math.sqrt(2) + 2.0, 2)   # tower top: >= 2.0 over the teardrop point (2 decimals: box centre exact)
    L, W, _ = block(cp, L, W, H, 'base height = vertical turning hole length')
    # tower for the horizontal hole: the last column, full depth, so the hole opens on both faces
    x0t = fx(xs[3] - (L - EDGE / 2 - xs[3]))        # the last column (its width) + the end margin
    cp.par('tower_h', Ht, 'tower for the horizontal hole: 2.5 wall under, 2.0 over the teardrop point')
    cp.box((x0t, L), (0, W), (0, Ht), 'Tower', op="join", H='tower_h', dv=(L - x0t) * W * (Ht - H))
    cp.block_v += (L - x0t) * W * (Ht - H)
    for i, (n, v) in enumerate(ds):
        through(cp, f"HoleV_{'abc'[i]}", n, xs[i], yh, H, bot=True)
        cp.label(f"LabelV_{'abc'[i]}", f"number({n}, 2)", lab(v), xs[i], yl, H)
    # horizontal teardrop along Y through the tower, point up (+Z)
    r = rh
    cp.c("solid.cylinder", **cp._tgt(dict(diameter='dt_h', height=f"{fx(W + 2 * EPS)} mm", base=[fx(xs[3]), -EPS, fx(zc)],
                                          axis="Y", operation="cut", name="HoleH"), "cut"))
    cp.steps.append(('HoleH', 'cut', v_cyl(3.02, W)))
    k = r / math.sqrt(2)
    tip = [(xs[3] - k, zc + k), (xs[3], zc + r * math.sqrt(2)), (xs[3] + k, zc + k), (xs[3], zc)]
    cp.prism_xz('HoleH_teardrop', tip, -EPS, W + 2 * EPS, 'cut', r * r * (1 - math.pi / 4) * W)
    cp.holes.append(dict(name='HoleH', d=3.02, axis='Y', at=(xs[3], zc)))
    cp.label('LabelH', "number(dt_h, 2)", lab(3.02), xs[3], yl, Ht)
    id_label(cp, 0, 0, W, H)
    cp.bbox = ((0, 0, 0), (L, W, Ht))
    cp.extra = dict(zc=zc)
    return cp


# ----------------------------------------------------------------------------- C3 M2 thread + insert
INSERT_M2 = dict(d=3.2, depth=4.0, src='Ruthex / CNC Kitchen M2 x 3 (OD 3.6): hole Ø3.2, depth >= insert + 1 (cad-print-kit). NEEDS CHECK on the insert bag')


def c3():
    cp = Coupon('C3', 'COUPON, FIT, M2 THREAD, PILOT 1.6 L1.75 / L4, HEAT-SET INSERT M2X3')
    H = 6.0
    cp.par('pilot', 1.6, 'M2 tap / self-tap pilot (v5m TAP_M2 = 1.6). NEEDS PRINT TEST')
    cp.par('eng_a', 1.75, 'thread engagement as the finger lugs (1.74 / 1.76)')
    cp.par('eng_b', 4.0, 'longer thread engagement')
    cp.par('cb_d', 3.0, 'counterbore over the pilot: sets the engagement, an M2 thread passes freely')
    cp.par('ins_d', INSERT_M2['d'], INSERT_M2['src'])
    cp.par('ins_depth', INSERT_M2['depth'], 'insert hole depth: M2 x 3 insert + 1')
    cells = [[(1.5, 'L1.75')], [(1.5, 'L4.00')], [(1.6, 'I3.2')]]
    xs, L = columns(cells)
    ((yl, yh),), ytop = rows([1.6])
    W = ytop + EDGE
    L, W, _ = block(cp, L, W, H, 'coupon height (>= the 4 mm engagement + counterbore)')
    for i, (e, ev) in enumerate((('eng_a', 1.75), ('eng_b', 4.0))):
        through(cp, f"Pilot_{'ab'[i]}", 'pilot', xs[i], yh, H)
        cb = H - ev
        cp.vhole(f"Counterbore_{'ab'[i]}", 'cb_d', xs[i], yh, ev, H + EPS, v_cyl(3.0, cb) - v_cyl(1.6, cb))
        cp.holes.append(dict(name=f"Counterbore_{'ab'[i]}", d=3.0, axis='Z', at=(xs[i], yh)))
        cp.label(f"Label_{'ab'[i]}", f"'L' + number({e}, 2)", f"L{ev:.2f}", xs[i], yl, H)
    cp.vhole('InsertHole', 'ins_d', xs[2], yh, H - INSERT_M2['depth'], H + EPS, v_cyl(3.2, INSERT_M2['depth']))
    cp.holes.append(dict(name='InsertHole', d=3.2, axis='Z', at=(xs[2], yh)))
    cp.label('Label_ins', "'I' + number(ins_d, 1)", 'I3.2', xs[2], yl, H)
    id_label(cp, 0, 0, W, H)
    cp.bbox = ((0, 0, 0), (L, W, H))
    return cp


# ----------------------------------------------------------------------------- C4 PT screw pilots
def c4():
    cp = Coupon('C4', 'COUPON, FIT, PT SCREW 2.5, PILOT 1.8/1.9/2.0')
    H = 6.0
    ds = [('pt_a', 1.8), ('pt_b', 1.9), ('pt_c', 2.0)]
    for n, v in ds:
        cp.par(n, v, '2.5 PT / WN 1411 screw pilot (v5m PT_PILOT = 1.9). NEEDS PRINT TEST')
    lab = lambda v: f"{v:.1f}"
    xs, L = columns([[(v / 2, lab(v))] for _, v in ds])
    ((yl, yh),), ytop = rows([1.0])
    W = ytop + EDGE
    L, W, _ = block(cp, L, W, H, 'coupon height = pilot depth (6, through)')
    for i, (n, v) in enumerate(ds):
        through(cp, f"Pilot_{'abc'[i]}", n, xs[i], yh, H)
        cp.label(f"Label_{'abc'[i]}", f"number({n}, 1)", lab(v), xs[i], yl, H)
    id_label(cp, 0, 0, W, H)
    cp.bbox = ((0, 0, 0), (L, W, H))
    return cp


# ----------------------------------------------------------------------------- C5 bushing bore
def c5():
    cp = Coupon('C5', 'COUPON, FIT, BUSHING BORE, GFM-0608-04, 8.0/8.1/8.2')
    ds = [('bore_a', 8.0), ('bore_b', 8.1), ('bore_c', 8.2)]
    for n, v in ds:
        cp.par(n, v, 'igus GFM-0608-04 (OD 8) press bore, vertical in print (v5m BUSH_BORE = 8.1). NEEDS PRINT TEST')
    CB_D, CB_H, BORE_L = 12.4, 1.05, 4.0      # gen_v5m BUSH_CB; bore length 4 (bushing b1 4, flange b2 1)
    cp.par('cb_d', CB_D, 'flange seat (v5m BUSH_CB): flange d3 12 + 0.4')
    cp.par('cb_h', CB_H, 'flange seat depth (v5m BUSH_CB): flange b2 1.0 + 0.05')
    cp.par('bore_l', BORE_L, 'bore length under the seat')
    cp.par('bed_chamfer', LEAD, 'bed-side 0.3 x 45 deg (elephant foot, cad-print-kit)')
    H = CB_H + BORE_L
    lab = lambda v: f"{v:.1f}"
    xs, L = columns([[(CB_D / 2, lab(v))] for _, v in ds])
    ((yl, yh),), ytop = rows([CB_D / 2])
    W = ytop + EDGE
    L, W, _ = block(cp, L, W, H, 'coupon height = flange seat + bore length')
    for i, (n, v) in enumerate(ds):
        through(cp, f"Bore_{'abc'[i]}", n, xs[i], yh, H, bot=True)
        cp.vhole(f"Seat_{'abc'[i]}", 'cb_d', xs[i], yh, BORE_L, H + EPS, v_cyl(CB_D, CB_H) - v_cyl(v, CB_H))
        cp.holes.append(dict(name=f"Seat_{'abc'[i]}", d=CB_D, axis='Z', at=(xs[i], yh)))
        cp.label(f"Label_{'abc'[i]}", f"number({n}, 1)", lab(v), xs[i], yl, H)
    id_label(cp, 0, 0, W, H)
    cp.bbox = ((0, 0, 0), (L, W, H))
    return cp


# ----------------------------------------------------------------------------- C6 shaft press
def c6():
    cp = Coupon('C6', 'COUPON, FIT, SHAFT PRESS, D6 6.0/6.1/6.2, VERTICAL + HORIZONTAL')
    T = 3.4                                   # press depth (v5m fork bridge)
    ds = [('sh_a', 6.0), ('sh_b', 6.1), ('sh_c', 6.2)]
    for n, v in ds:
        cp.par(n, v, 'Ø6 shaft pressed in 3.4 deep (v5m SHAFT_PRESS = 6.1); one vertical, one horizontal each. NEEDS PRINT TEST')
    cp.par('press_l', T, 'press length (v5m fork bridge 3.4)')
    cp.par('bed_chamfer', LEAD, 'bed-side 0.3 x 45 deg on the vertical holes (elephant foot)')
    lab = lambda v: f"{v:.1f}"
    xs, L = columns([[(v / 2 + LEAD, lab(v))] for _, v in ds])
    rmax = 6.2 / 2
    ((yl1, yh1),), y1 = rows([rmax + LEAD])
    yl2 = y1 + ROW_GAP + TH / 2                  # label strip for the horizontal row, then the wall
    wy0 = y1 + ROW_GAP + TH + LAB_GAP
    W = wy0 + T
    zc = T + rmax + 1.0                          # shaft passes 1.0 over the base top on its way in
    Hw = zc + rmax + 2.0
    L, W, _ = block(cp, L, W, T, 'base thickness = vertical press length 3.4')
    cp.par('wall_h', Hw, 'wall with the horizontal holes: axis 1 mm + r over the base, 2 mm over the hole')
    cp.box((0, L), (wy0, W), (0, Hw), 'Wall', op="join", H='wall_h', dv=L * T * (Hw - T))
    cp.block_v += L * T * (Hw - T)
    for i, (n, v) in enumerate(ds):
        through(cp, f"HoleV_{'abc'[i]}", n, xs[i], yh1, T, bot=True)
        cp.label(f"LabelV_{'abc'[i]}", f"number({n}, 1)", lab(v), xs[i], yl1, T)
        cp.c("solid.cylinder", **cp._tgt(dict(diameter=n, height=f"{fx(T + 2 * EPS)} mm", base=[fx(xs[i]), fx(wy0 - EPS), fx(zc)],
                                              axis="Y", operation="cut", name=f"HoleH_{'abc'[i]}"), "cut"))
        cp.steps.append((f"HoleH_{'abc'[i]}", 'cut', v_cyl(v, T)))
        cp.holes.append(dict(name=f"HoleH_{'abc'[i]}", d=v, axis='Y', at=(xs[i], zc)))
        cp.label(f"LabelH_{'abc'[i]}", f"number({n}, 1)", lab(v), xs[i], yl2, T)
    id_label(cp, 0, 0, wy0, T)
    cp.bbox = ((0, 0, 0), (L, W, Hw))
    cp.extra = dict(zc=zc, wy0=wy0)
    return cp


# ----------------------------------------------------------------------------- C7 bed edge
def c7():
    cp = Coupon('C7', 'COUPON, FIT, BED EDGE, 3.1 AND 8.1 WITH / WITHOUT 0.3 CHAMFER')
    H = 4.0                                 # = the bushing length; the press hole 4 deep
    cp.par('d_press', 3.1, 'Ø3 dowel press hole (v5m PRESS3)')
    cp.par('d_bore', 8.1, 'bushing bore (v5m BUSH_BORE)')
    cp.par('bed_chamfer', LEAD, 'the tested bed-side 0.3 x 45 deg chamfer (elephant foot); C = with, no letter = without')
    sites = [('d_press', 3.1, False), ('d_press', 3.1, True), ('d_bore', 8.1, False), ('d_bore', 8.1, True)]
    lab = lambda v, ch: f"{v:.1f}" + ('C' if ch else '')
    xs, L = columns([[(v / 2 + LEAD, lab(v, ch))] for _, v, ch in sites])
    ((yl, yh),), ytop = rows([8.1 / 2 + LEAD])
    W = ytop + EDGE
    L, W, _ = block(cp, L, W, H, 'coupon height')
    for i, (n, v, ch) in enumerate(sites):
        tag = ('Press' if n == 'd_press' else 'Bore') + ('_chamfer' if ch else '_plain')
        through(cp, f"Hole{tag}", n, xs[i], yh, H, bot=ch)
        cp.label(f"Label{tag}", f"number({n}, 1)" + (" + 'C'" if ch else ""), lab(v, ch), xs[i], yl, H)
    id_label(cp, 0, 0, W, H)
    cp.bbox = ((0, 0, 0), (L, W, H))
    return cp


# ----------------------------------------------------------------------------- C8 pad slot + TPU insert
def pad_geometry():
    """v5 proximal pad interface (padsv5), mapped to the coupon frame: x = finger y (slot axis, the insert slides in
    from +x), y = t = finger z - slot centre z, z = depth into the phalanx (palm surface at z 0 = the bed)."""
    import padsv5 as p
    ph = 'proximal'
    c, n, t = p.slot_frame(ph)
    assert n == (-1.0, 0.0) and t == (0.0, 1.0), 'proximal slot expected on the flat palm face'

    def m(P):   # finger (x, z) -> coupon (t, depth into the phalanx: finger +x from the palm face x = -8)
        return (P[1] - c[1], P[0] - c[0])
    slot = [m(P) for P in p.slot_poly(ph)]
    tongue = [m(P) for P in p.tongue_poly(ph)]
    env = p.ENV_Z[ph]['zb']
    return dict(slot=slot, tongue=tongue, t_range=(env[0] - c[1], env[1] - c[1]), bump_t=p.BUMP_AT[ph] - c[1],
                bump_x=p.BUMP_Y, yi=p.YI, seat=p.SEAT, fit=p.FIT, dimple=dict(p.DIMPLE), bump=dict(p.BUMP),
                dims=p.slot_dims(ph), depth=p.DEPTH[ph])


PAD_W = 18.0        # finger width: slot block length (slot open at both ends, as in the finger)
PAD_H = 5.0         # block height (slot floor 1.8 + 3.2 above)
PAD_MARGIN = 0.5    # block beyond the insert's t range
PAD_BACK = 2.0      # TPU insert: flat slab thickness (my assumption: between the fin-ray back flank 1.0 and the 4.5 envelope)


def c8():
    g = pad_geometry()
    cp = Coupon('C8', 'COUPON, FIT, PAD SLOT, V5 PROXIMAL DOVETAIL + DIMPLE')
    t0, t1 = g['t_range'][0] - PAD_MARGIN, g['t_range'][1] + PAD_MARGIN
    cp.par('pad_w', PAD_W, 'finger width: the slot is open at both ends as in the v5 proximal')
    cp.par('pad_h', PAD_H, 'block height: slot floor (1.8) + 3.2')
    cp.par('pad_t', t1 - t0, 'block across the slot: the insert envelope (padsv5 ENV_Z proximal zb) + 0.5 each side')
    cp.par('dimple_d', g['dimple']['d'], 'snap dimple cone, base diameter (padsv5 DIMPLE)')
    cp.par('dimple_h', g['dimple']['h'], 'snap dimple depth, 45 deg (padsv5 DIMPLE)')
    L = PAD_W
    cp.box((-L / 2, L / 2), (t0, t1), (0, PAD_H), 'Block', op="new", L='pad_w', W='pad_t', H='pad_h',
           dv=L * (t1 - t0) * PAD_H)
    cp.block_v = L * (t1 - t0) * PAD_H
    # slot: dovetail (y, z) profile through the block along X (padsv5 slot_poly carries it 0.6 past the surface)
    slot_in = [(a, b) for a, b in g['slot']]
    a_in = poly_area([(a, max(b, 0.0)) for a, b in slot_in])
    cp.prism_yz('PadSlot', slot_in, -L / 2 - EPS, L + 2 * EPS, 'cut', a_in * L)
    # dimple: 45 deg cone recess in the palm surface (the bed face) at x = BUMP_Y, t = BUMP_AT - slot centre
    dd, dh = g['dimple']['d'], g['dimple']['h']
    cp.cone('Dimple', f"dimple_d + {fx(2 * EPS)} mm", f"dimple_d - 2 * dimple_h", g['bump_x'], g['bump_t'], -EPS, dh + EPS,
            frustum(dd, dd - 2 * dh, dh))
    yl = t1 - LAB_EDGE - TH_ID / 2
    cp.label('LabelID', "'C8'", 'C8', -4.0, yl, PAD_H, h=TH_ID)
    cp.label('LabelIn', "'IN'", 'IN', L / 2 - LAB_EDGE - text_w('IN', TH) / 2, yl, PAD_H, h=TH)
    cp.bbox = ((-L / 2, t0, 0), (L / 2, t1, PAD_H))
    cp.extra = dict(g=g)
    cp.holes = []
    return cp


def c8_insert():
    g = pad_geometry()
    cp = Coupon('C8i', 'COUPON, FIT, PAD INSERT, V5 PROXIMAL TONGUE + BUMP, FLAT')
    cp.key = 'C8'
    t0, t1 = g['t_range']
    yi = g['yi']
    zb = PAD_BACK
    cp.par('ins_len', 2 * yi, 'insert length along the slot: finger width - 0.1 per side (padsv5 YI)')
    cp.par('ins_t', t1 - t0, 'insert across the slot: the proximal envelope back face (padsv5 ENV_Z zb)')
    cp.par('back_t', zb, 'flat slab thickness (assumption, see README)')
    cp.par('bump_d', g['bump']['d'], 'snap bump cone base (padsv5 BUMP)')
    cp.par('bump_h', g['bump']['h'], 'snap bump height, 45 deg (padsv5 BUMP)')
    # print frame: grip (front) face on the bed z 0, back face z = zb up; the palm surface would be at zb + SEAT
    cp.box((-yi, yi), (t0, t1), (0, zb), 'Slab', op="new", L='ins_len', W='ins_t', H='back_t', dv=2 * yi * (t1 - t0) * zb)
    cp.block_v = 2 * yi * (t1 - t0) * zb
    z_s = zb + g['seat']                       # palm surface level in the insert frame
    tongue = [(a, z_s + b) for a, b in g['tongue']]
    a_out = poly_area([(a, max(b, zb)) for a, b in tongue])
    cp.prism_yz('Tongue', tongue, -yi, 2 * yi, 'join', a_out * 2 * yi)
    bd, bh = g['bump']['d'], g['bump']['h']
    sink = 0.2                                  # cone starts 0.2 inside the slab (joins generously)
    cp.c("solid.cone", **cp._tgt(dict(diameter=f"bump_d + {fx(2 * sink)} mm", top_diameter="bump_d - 2 * bump_h",
                                      height=f"{fx(bh + sink)} mm", base=[fx(g['bump_x']), fx(g['bump_t']), fx(zb - sink)],
                                      axis="Z", operation="join", name="Bump"), "join"))
    cp.steps.append(('Bump', 'join', frustum(bd, bd - 2 * bh, bh)))
    cp.label('LabelID', "'C8'", 'C8', 0.0, t0 + 1.2 + TH / 2, zb, h=TH)
    cp.bbox = ((-yi, t0, 0), (yi, t1, z_s + max(b for _, b in g['tongue'])))
    cp.extra = dict(g=g, z_s=z_s)
    return cp


BUILDERS = [c1, c2, c3, c4, c5, c6, c7, c8, c8_insert]


def all_coupons():
    return [b() for b in BUILDERS]


def main():
    for cp in all_coupons():
        cp.exports()
        print(os.path.relpath(cp.write(), ROOT), f"bbox {cp.bbox}")


if __name__ == '__main__':
    main()
