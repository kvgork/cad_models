"""Generate fit_coupons/v3d_finger-size-flex: finger-size flexure test coupons (assembly GRIP-9037, parts GRIP-0307 ...
GRIP-0312).

User (2026-12-20): "Update the flex test plate to make it more representable to where I want it in the finger, now it
is very large." Decisions: the v5e envelope R 12 x 20.8; R1 butterfly (R1a / R1b), R3 drum + D3 steel pin, R2
cartwheel and the XSC cross-spring as reference; "Same size, simple base"; PLA and PETG sets. Geometry and
predictions: fingerflex.py (compact body) on pivotflex.py / drumflex.py / flexhinge.py (read only).

Parts (one component per printed part; each body is built in the coupon frame and exported there before any move):
  R1a GRIP-0307  butterfly at R 12, leaves t 0.5 (P1 / P4) / 0.45 (P2 / P3), one piece
  R1b GRIP-0308  butterfly at R 12, leaves t 0.55 / 0.5, one piece
  R2  GRIP-0309  cartwheel at R 12, 2 leaves t 0.6 joined at the axis, one piece
  R3  GRIP-0310  v3b D1 drum with a D3 pin bore on the axis + GRIP-0311 yoke (2 D3 x 10 dowels, 1 D3 x 16 pin)
  XSC GRIP-0312  comb cross-spring = GRIP-0280's leaves (v3 XSC09), one piece

Run from the repo root:
    python3 fit_coupons/tools/fingerflex.py          # predictions -> fingerflex_results.json
    python3 fit_coupons/tools/gen_finger_flex.py     # cad/GRIP-9037_....json, print_orient, fasteners
    solidcraft-cli run <script> --save <.sc>         # (tools/build.sh fit_coupons/v3d_finger-size-flex) .sc + exports
    python3 tools/plates.py fit_coupons/v3d_finger-size-flex                                       # PETG plate
    python3 tools/plates.py fit_coupons/v3d_finger-size-flex --only <all PNs> --tag pla --material PLA   # PLA plate
    python3 fit_coupons/tools/verify_finger_flex.py  # checks -> cad/finger-size-flex-coupons.verify.log
    python3 fit_coupons/tools/docs_finger_flex.py    # pictures
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import parts  # noqa: E402
import flexhinge as fh  # noqa: E402
import drumflex as df  # noqa: E402
import pivotflex as pf  # noqa: E402
import fingerflex as ff  # noqa: E402
import gen_drum_flex as gd  # noqa: E402  (Part command builder; read only)

VDIR = 'fit_coupons/v3d_finger-size-flex'
REV = 'X1'
PROJECT = 'fit_coupons'
ASSY = 'GRIP-9037'
PN = {'R1a': 'GRIP-0307', 'R1b': 'GRIP-0308', 'R2': 'GRIP-0309', 'R3': 'GRIP-0310', 'R3_yoke': 'GRIP-0311',
      'XSC': 'GRIP-0312'}
LABEL = {'R1a': 'R1A', 'R1b': 'R1B', 'R2': 'R2', 'R3': 'R3', 'XSC': 'XSC'}
PITCH = 55.0
PLACE = {'R1a': (0.0, 0.0), 'R1b': (PITCH, 0.0), 'R2': (2 * PITCH, 0.0), 'R3': (3 * PITCH, 0.0), 'XSC': (4 * PITCH, 0.0)}
DP = ff.DP
RELIEF_R = df.R_BASE - 0.3          # R3 top relief: plate (R 13.2) + connector + arm inside it, base root arc at 13.8
YOKE_W2 = DP['yoke_w'] / 2
YOKE_LABEL_AT = (0.0, -8.5)         # yoke label between the pin and the dowels (over the relief)
DOWEL_DEPTH = 5.0                   # D3 x 10: 5 in the yoke (blind from below), 5 in the base (through hole)


def fx(v):
    return round(float(v), 4)


def results():
    return json.load(open(ff.OUT))


def pad_shift(vid):
    sp = results()['variants'][vid]['shift_pad']
    return (tuple(sp[0]), tuple(sp[1]))


def layout(vid):
    """R1a / R1b / R2 as drawn: compact body, pads moved by the FE pivot shift at +-STOP."""
    return ff.planar_layout(vid, pad_shift(vid))


class Part(gd.Part):
    """gd.Part with the compact body's holes, ticks, slot and frame (gd.Part's own use v3's flexhinge positions)."""

    def frame(self):
        for nm, poly in ff.frame_polys().items():
            self.prism(nm, poly, 0.0, ff.H_LO, "join", 'frame')

    def base_holes(self):
        for nm, (x, y) in zip(("refB1", "refB2"), ff.REF_B):
            self.ref_hole(nm, x, y)
        for nm, (x, y) in zip(("screw_n", "screw_p"), ff.SCREW_AT):
            self.cyl(nm, "screw_hole_d", x, y, -ff.EPS, ff.H_LO + ff.EPS, "cut", 'hole')
        for nm, _, pts in ff.tick_polys():
            self.prism(nm, pts, ff.H_LO - ff.TICK_D, ff.H_LO + ff.EPS, "cut", 'tick')

    def arm_holes(self):
        for nm, (x, y) in zip(("refA1", "refA2"), ff.REF_A):
            self.ref_hole(nm, x, y)
        self.box("load_slot", (-ff.LEV_W / 2 - 0.5, ff.LEV_W / 2 + 0.5),
                 (ff.R_LOAD - ff.SLOT_W / 2, ff.R_LOAD + ff.SLOT_W / 2), (ff.H / 2, ff.H + ff.EPS), 'slot')


def _touch(a, b):
    return pf.poly_dist(np.asarray(a), np.asarray(b)) < 1e-6 or pf._inside(np.asarray(a)[:1], np.asarray(b)).any() \
        or pf._inside(np.asarray(b)[:1], np.asarray(a)).any()


def connect(pcs, rest, vid):
    """Join order: each piece overlaps one before it (breadth first from the base), so every join keeps one body."""
    rest = list(rest)
    while rest:
        for i, pc in enumerate(rest):
            if any(_touch(pc[1], q[1]) and min(pc[3], q[3]) > max(pc[2], q[2]) for q in pcs):
                pcs.append(rest.pop(i))
                break
        else:
            raise SystemExit(f"{vid}: pieces not connected: {[r[0] for r in rest]}")
    return pcs


def frame_pieces():
    return [(nm, poly, 0.0, ff.H_LO, 'frame') for nm, poly in ff.frame_polys().items()]


def planar_pieces(vid):
    """[(name, polygon, z0, z1, kind)] of R1a / R1b / R2 in join order."""
    L = layout(vid)
    rest = frame_pieces()
    for b, polys in L.bodies.items():
        for i, poly in enumerate(polys):
            rest.append((f'body_{b}{i}', poly, 0.0, ff.H, 'body'))
    for nm, poly in pf.cad_leaves(L):
        rest.append((f'leaf_{nm}', [tuple(x) for x in np.asarray(poly)], 0.0, ff.H, 'leaf'))
    rest += [('arm', L.arm, 0.0, ff.H, 'arm'), ('lever', ff.lever_poly(), 0.0, ff.H, 'arm'),
             ('pointer', ff.pointer_poly(), 0.0, ff.H_LO, 'arm')]
    return connect([('base', L.base, 0.0, ff.H, 'base')], rest, vid)


def xsc_pieces():
    base, arm = ff.xsc_faces(pad_shift('XSC'))
    rest = frame_pieces() + [(nm, poly, z0, z1, 'leaf') for nm, poly, z0, z1 in fh.leaves(ff.XSC_TY)]
    rest += [('arm', arm, 0.0, ff.H, 'arm'), ('lever', ff.lever_poly(), 0.0, ff.H, 'arm'),
             ('pointer', ff.pointer_poly(), 0.0, ff.H_LO, 'arm')]
    return connect([('base', base, 0.0, ff.H, 'base')], rest, 'XSC')


def part_pieces(vid, pcs):
    pn = PN[vid]
    P = Part(pn, parts.fname(pn), vid.upper())
    for i, (nm, poly, z0, z1, kind) in enumerate(pcs):
        P.prism(nm, [tuple(map(float, x)) for x in pf.dedupe(poly)], z0, z1, "new" if i == 0 else "join", kind)
    P.base_holes()
    P.arm_holes()
    P.label(LABEL[vid], ff.LABEL_AT, ff.H)
    return P


def part_r3():
    """v3b D1 drum (drumflex geometry, gen_drum_flex's leaf / cone commands) on the compact body + pin bore + top
    relief + 2 yoke dowel holes; label on the arm (the yoke covers the base top)."""
    v = ff.DRUM
    pn = PN['R3']
    P = Part(pn, parts.fname(pn), 'R3')
    P.prism("base", ff.drum_base(), 0.0, ff.H, "new", 'base')
    P.frame()
    P.prism("support", ff.drum_support(), 0.0, df.RING_TOP, "join", 'ring')
    for i, poly in enumerate(df.ring_polys()):
        P.prism(f"ring{i}", poly, 0.0, df.RING_TOP, "join", 'ring')
    P.leaf_prisms(v, ('one',), v['t'])
    P.clearance_cone()
    P.hub_post(0.0, df.ZC + 0.5)
    P.cone("cone", 2 * df.RH, 2 * df.RP, 0.0, 0.0, df.ZC, df.ZTOP - df.ZC, "join", 'hub')
    P.cyl("plate", 2 * df.RP, 0.0, 0.0, df.ZTOP - 0.05, df.H, "join", 'hub')
    P.prism("connector", df.connector_poly(), df.ZTOP - 0.05, df.H, "join", 'hub')
    P.prism("arm", ff.drum_arm(), 0.0, ff.H, "join", 'arm')
    P.prism("lever", ff.lever_poly(), 0.0, ff.H, "join", 'arm')
    P.prism("pointer", ff.pointer_poly(), 0.0, ff.H_LO, "join", 'arm')
    P.base_holes()
    P.arm_holes()
    gm = pf.pin_geometry(DP)
    P.cyl("relief", 2 * RELIEF_R, 0.0, 0.0, gm['hub_top'], ff.H + ff.EPS, "cut", 'relief')
    P.cyl("pin_bore", "pin_bore_d", 0.0, 0.0, -ff.EPS, gm['hub_top'] + ff.EPS, "cut", 'bore')
    for i, (x, y) in enumerate(DP['dowels']):
        P.ref_hole(f"yoke_dowel{i + 1}", x, y)
    P.label(LABEL['R3'], ff.ARM_LABEL_AT, ff.H)
    return P


def yoke_poly():
    """Yoke outline: a bar on the arm axis from the base front (y yoke_y0) to the pin, round end R yoke_w / 2."""
    w = YOKE_W2
    arc = [(w * math.cos(t), w * math.sin(t)) for t in np.linspace(0.0, math.pi, 25)]
    return [(w, DP['yoke_y0']), (w, 0.0)] + arc[1:-1] + [(-w, 0.0), (-w, DP['yoke_y0'])]


def part_yoke():
    pn = PN['R3_yoke']
    P = Part(pn, parts.fname(pn), 'R3Y')
    gm = pf.pin_geometry(DP)
    z0, z1 = gm['z_y0'], gm['z_y1']
    P.prism("yoke", yoke_poly(), z0, z1, "new", 'yoke')
    P.cyl("pin_hole", "pin_press_d", 0.0, 0.0, z0 - ff.EPS, z1 + ff.EPS, "cut", 'hole')
    P.cone("pin_lead", ff.REF_D, ff.REF_D + 2 * (ff.LEAD + ff.EPS), 0.0, 0.0, z1 - ff.LEAD, ff.LEAD + ff.EPS, "cut", 'lead')
    for i, (x, y) in enumerate(DP['dowels']):
        P.cyl(f"dowel{i + 1}", "ref_hole_d", x, y, z0 - ff.EPS, z0 + DOWEL_DEPTH + 0.3, "cut", 'hole')
        P.cone(f"dowel{i + 1}_lead", ff.REF_D, ff.REF_D + 2 * (ff.LEAD + ff.EPS), x, y, z0 + ff.LEAD,
               -(ff.LEAD + ff.EPS), "cut", 'lead')
    P.label('R3', YOKE_LABEL_AT, z1)
    return P


def build_parts():
    """[(variant id, Part)] in build order."""
    out = [(vid, part_pieces(vid, planar_pieces(vid))) for vid in ('R1a', 'R1b', 'R2')]
    out += [('R3', part_r3()), ('R3', part_yoke())]
    out += [('XSC', part_pieces('XSC', xsc_pieces()))]
    return out


def params():
    c = []

    def add(name, expr, comment):
        c.append({"command": "parameters.add", "params": dict(name=name, expression=expr, comment=comment)})
    add("hinge_height", f"{ff.H} mm", "coupon height = the v5e sway flexure zone (GRIP-0280 leaf zone + flange)")
    add("flex_envelope_r", f"{ff.R_ENV} mm", "every flexure lies inside this radius round the axis: the v5e envelope")
    add("stop_angle", f"{ff.STOP} deg", "hard stops: the arm legs land on the base pads (pads moved by the FE pivot shift)")
    add("load_radius", f"{ff.R_LOAD} mm", "load slot centre line (compact body; v3 / v3c had 40)")
    add("arm_radius", f"{ff.R_A} mm", "arm outer circle about the pivot: turning +-25 deg stays inside it")
    add("ref_hole_d", f"{ff.REF_D} mm", "D3 dowel press hole, as v3 (reference dowels, R3 yoke dowels)")
    add("screw_hole_d", f"{ff.SCREW_D} mm", "M3 clearance, as v3")
    add("flex_gap", f"{pf.GAP} mm", "smallest drawn gap between parts of a planar flexure that move against each other")
    for vid in ('R1a', 'R1b'):
        v = ff.PLANAR[vid]
        add(f"{vid.lower()}_leaf_t_outer", f"{v['t1']} mm", f"{vid} leaves P1 / P4 (stages 1 and 4)")
        add(f"{vid.lower()}_leaf_t_inner", f"{v['t2']} mm", f"{vid} leaves P2 / P3 (stages 2 and 3, the bow-tie)")
    add("r2_leaf_t", f"{ff.R2['t']} mm", "R2 cartwheel leaves (as v3c)")
    add("r3_leaf_t", f"{ff.DRUM['t']} mm", "R3 drum leaves = v3b D1")
    add("xsc_leaf_t", f"{ff.XSC_TY['t']} mm", "XSC strips = GRIP-0280 (2 perimeters)")
    add("pin_bore_d", f"{DP['bore_d']} mm", "R3 hub bore for the D3 pin: prints ~0.1 small, ream 3.0 H7 -> turning fit")
    add("pin_press_d", f"{DP['press_d']} mm", "R3 yoke hole for the D3 pin: press (vertical hole prints ~0.1 small)")
    add("relief_drop", f"{DP['plate_drop']} mm", "R3: everything that turns lies this far under the yoke")
    add("yoke_t", f"{DP['yoke_t']} mm", "R3 yoke thickness (stiffness of the pin seat)")
    return c


def assembly():
    reg = parts.register()
    cmds = [{"command": "document.metadata.set", "params": {"values": dict(
        part_number=ASSY, description=reg[ASSY]['Description'], revision=REV, project=PROJECT)}}]
    cmds += params()
    comps = []
    for vid, p in build_parts():
        cmds.append({"command": "component.activate", "params": {"component": 0}})
        cmds.append({"command": "component.create", "params": {"name": p.body, "activate": True, "grounded": not comps}})
        cmds += p.cmds
        for ext in ('step', 'stl', '3mf'):
            q = dict(path=f"{VDIR}/exports/{parts.export(p.pn, REV, ext)}", bodies=[p.body])
            if ext != 'step':
                q['quality'] = 'fine'
            cmds.append({"command": f"file.export_{ext}", "params": q})
        comps.append((p.body, p.pn, vid))
    cmds.append({"command": "component.activate", "params": {"component": 0}})
    for name, pn, vid in comps:
        x, y = PLACE[vid]
        if x or y:
            cmds.append({"command": "occurrence.move", "params": {"occurrence": f"{name}:1", "translate": [fx(x), fx(y), 0.0]}})
    for name, pn, vid in comps:
        cmds.append({"command": "component.metadata.set", "params": {
            "component": name, "part_number": pn, "description": reg[pn]['Description'], "revision": REV, "bom_type": "normal"}})
    return cmds


def script_path():
    return os.path.join(ROOT, VDIR, 'cad', parts.fname(ASSY) + '.json')


def write_if_changed(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)


FASTENERS = {
    "note": ("Only R3 has bought hardware: the pin on the axis and the 2 yoke dowels (all in stock). R3 holes: yoke "
             "dowel holes 3.1 (press; blind 5.3 from below in the yoke, through in the base), yoke pin hole 3.1 (press, "
             "from the top), hub pin bore printed 3.02: ream 3.0 H7 so the pin turns. Fits from the model, not printed: "
             "NEEDS PRINT TEST. One set per material: a PLA and a PETG set need this twice. Test hardware for every "
             "coupon (4 D3 x 10 reference dowels, weights, binder clip) is in the README under Test hardware."),
    "lines": [
        {"qty": 1, "where": "R3 axis: pressed in the yoke GRIP-0311 from the top (2.5 under its top face, 7.5 in the yoke), turning "
                            "in the reamed hub bore of GRIP-0310 (8 mm engagement)",
         "items": ["Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033)"]},
        {"qty": 2, "where": "R3 yoke on the base, side by side at x -3 and +3: 5 mm in the yoke's blind holes, 5 mm in the base "
                            "(through holes)",
         "items": ["Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014)"]},
    ]}


def main():
    for vid, p in build_parts():
        print(f"{p.body}: {len(p.steps)} solid features")
    os.makedirs(os.path.join(ROOT, VDIR, 'exports'), exist_ok=True)
    write_if_changed(script_path(), json.dumps(assembly(), indent=1) + '\n')
    print(os.path.relpath(script_path(), ROOT))
    orient = {"_note": (
        "model direction that faces the bed (tools/plates.py, tools/sortsheet.py). Every coupon prints as built: bed "
        "face z 0 down, so the pivot axis is build Z and every leaf is an upright wall 20.8 tall from the bed (XSC: "
        "the strips above the bed start on a bridge between the blocks, as GRIP-0280): each leaf is a stack of full "
        "layers bending in its own plane. The planar coupons (R1a, R1b, R2) are prisms: no overhang. R3 = v3b D1 (cone "
        "at 55 deg from the vertical, no support). The R3 yoke prints on its underside (z 20.8 face down): its pin and "
        "dowel holes are vertical and the pin's side load bends it in the layer plane.")}
    for pn in sorted({p.pn for _, p in build_parts()}):
        orient[pn] = [0, 0, -1]
    write_if_changed(os.path.join(ROOT, VDIR, 'print_orient.json'), json.dumps(orient, indent=1) + '\n')
    write_if_changed(os.path.join(ROOT, VDIR, 'fasteners.json'), json.dumps(FASTENERS, indent=1) + '\n')


if __name__ == '__main__':
    main()
