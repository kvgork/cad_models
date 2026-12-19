"""Generate fit_coupons/v3c_rigid-pivot-flex: rigid-pivot flexure test coupons (assembly GRIP-9035, parts GRIP-0298 ...
GRIP-0303).

User (2026-12-18), after the drum coupons: "these can also move in x and y those need to be constrained, only rotation
should be possible". Variants chosen by the user: butterfly pivot, cartwheel with long leaves, drum + steel centre pin,
trapezoid four-bar. Geometry and predictions: pivotflex.py. Base, arm, lever, pointer, scale, stops, load slot, B
reference holes and label are v3's (flexhinge.py, read only), so the results compare with v3 / v3b directly.

Parts (one component per printed part; each body is built in the coupon frame and exported there before any move):
  R1a GRIP-0298  butterfly, leaves t 0.5 (P1 / P4) / 0.45 (P2 / P3), one piece
  R1b GRIP-0299  butterfly, leaves t 0.55 / 0.5, one piece
  R2  GRIP-0300  cartwheel, 2 leaves t 0.6 joined at the axis, roots in base / arm slots, one piece
  R3  GRIP-0301  v3b D1 drum with a D3 pin bore on the axis + GRIP-0302 yoke (2 D3 x 10 dowels, 1 D3 x 16 pin)
  R4  GRIP-0303  trapezoid four-bar: arm tongue + 2 leaves t 0.45 into base slots, one piece

Run from the repo root:
    python3 fit_coupons/tools/pivotflex.py          # predictions -> pivotflex_results.json
    python3 fit_coupons/tools/gen_pivot_flex.py     # cad/GRIP-9035_....json, print_orient, fasteners
    tools/build.sh fit_coupons/v3c_rigid-pivot-flex # .sc + exports, print list, plates
    python3 fit_coupons/tools/verify_pivot_flex.py  # checks -> cad/rigid-pivot-flex-coupons.verify.log
    python3 fit_coupons/tools/docs_pivot_flex.py    # pictures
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
import gen_drum_flex as gd  # noqa: E402  (Part command builder; read only)

VDIR = 'fit_coupons/v3c_rigid-pivot-flex'
REV = 'X1'
PROJECT = 'fit_coupons'
ASSY = 'GRIP-9035'
PN = {'R1a': 'GRIP-0298', 'R1b': 'GRIP-0299', 'R2': 'GRIP-0300', 'R3': 'GRIP-0301', 'R3_yoke': 'GRIP-0302',
      'R4': 'GRIP-0303'}
LABEL = {'R1a': 'R1A', 'R1b': 'R1B', 'R2': 'R2', 'R3': 'R3', 'R4': 'R4'}
PLACE = {'R1a': (0.0, 0.0), 'R1b': (70.0, 0.0), 'R2': (140.0, 0.0), 'R3': (210.0, 0.0), 'R4': (280.0, 0.0)}
ARM_LABEL_AT = (0.0, 16.0)
# R3: pin, yoke and the top relief (pivotflex.DP holds the numbers the model uses)
DP = pf.DP
RELIEF_R = df.R_BASE - 0.3          # top relief radius: plate (R 13.2) + connector + arm inside it, base root at 13.8
YOKE_Y0 = -18.6                     # narrow / wide yoke step
YOKE_W2 = DP['yoke_w'] / 2
YOKE_LABEL_AT = (0.0, -7.0)         # yoke label between the pin and the first dowel (over the relief)
DOWEL_DEPTH = 5.0                   # D3 x 10 dowel: 5 in the yoke (blind from below), 5 in the base (through hole)


def fx(v):
    return round(float(v), 4)


def results():
    return json.load(open(pf.OUT))


def cad_params(vid):
    """Variant dict as drawn: the stop pads moved by the FE pivot shift at +-STOP (so the legs land at +-25 deg)."""
    p = dict(pf.BY_ID[vid])
    sp = results()['variants'][vid]['shift_pad']
    p['pad_shift'] = (tuple(sp[0]), tuple(sp[1]))
    return p


class Part(gd.Part):
    def ref_holes_a(self, pts):
        for nm, (x, y) in zip(("refA1", "refA2"), pts):
            self.ref_hole(nm, x, y)

    def load_slot(self):
        self.box("load_slot", (-fh.LEV_W / 2 - 0.5, fh.LEV_W / 2 + 0.5),
                 (fh.R_LOAD - fh.SLOT_W / 2, fh.R_LOAD + fh.SLOT_W / 2), (fh.H / 2, fh.H + fh.EPS), 'slot')


def _touch(a, b):
    return pf.poly_dist(np.asarray(a), np.asarray(b)) < 1e-6 or pf._inside(np.asarray(a)[:1], np.asarray(b)).any() \
        or pf._inside(np.asarray(b)[:1], np.asarray(a)).any()


def planar_pieces(p):
    """[(name, polygon, z0, z1, kind)] of a one-piece planar coupon in join order: every piece overlaps one before it
    (breadth first from the base block), so each join keeps one body."""
    L = pf.layout(p, True)
    H = fh.H
    pcs = [('base', L.base, 0.0, H, 'base')]
    rest = []
    fr = fh.frame_polys()
    for nm, poly in zip(('rail_n', 'rail_p', 'scale_arc'), fr[1:]):
        rest.append((nm, poly, 0.0, fh.H_LO, 'frame'))
    for nm, poly in zip(('low_p', 'low_n'), pf.lowplate_polys()):
        rest.append((nm, poly, 0.0, fh.H_LO, 'frame'))
    for b, polys in L.bodies.items():
        for i, poly in enumerate(polys):
            rest.append((f'body_{b}{i}', poly, 0.0, H, 'body'))
    for nm, poly in pf.cad_leaves(L):
        rest.append((f'leaf_{nm}', [tuple(x) for x in np.asarray(poly)], 0.0, H, 'leaf'))
    rest.append(('arm', L.arm, 0.0, H, 'arm'))
    rest.append(('lever', fh.lever_poly(), 0.0, H, 'arm'))
    rest.append(('pointer', fh.pointer_poly(), 0.0, fh.H_LO, 'arm'))
    while rest:
        for i, pc in enumerate(rest):
            if any(_touch(pc[1], q[1]) for q in pcs):
                pcs.append(rest.pop(i))
                break
        else:
            raise SystemExit(f"{p['id']}: pieces not connected: {[r[0] for r in rest]}")
    return pcs


def part_planar(vid):
    p = cad_params(vid)
    pn = PN[vid]
    P = Part(pn, parts.fname(pn), vid.upper())
    for i, (nm, poly, z0, z1, kind) in enumerate(planar_pieces(p)):
        P.prism(nm, [tuple(map(float, x)) for x in pf.dedupe(poly)], z0, z1, "new" if i == 0 else "join", kind)
    P.base_holes()
    P.ref_holes_a(pf.ref_a(p))
    P.load_slot()
    P.label(LABEL[vid], fh.LABEL_AT, fh.H)
    return P


def part_r3():
    """v3b D1 drum (drumflex geometry, gen_drum_flex's commands) + pin bore + top relief + 2 yoke dowel holes."""
    v = df.BY_ID[DP['drum']]
    pn = PN['R3']
    P = Part(pn, parts.fname(pn), 'R3')
    P.base_side(first=True)
    P.leaf_prisms(v, ('one',), v['t'])
    P.clearance_cone()
    P.hub_post(0.0, df.ZC + 0.5)
    P.hub_side()
    P.base_holes()
    P.arm_holes()
    gm = pf.pin_geometry(DP)
    P.cyl("relief", 2 * RELIEF_R, 0.0, 0.0, gm['hub_top'], fh.H + fh.EPS, "cut", 'relief')
    P.cyl("pin_bore", "pin_bore_d", 0.0, 0.0, -fh.EPS, gm['hub_top'] + fh.EPS, "cut", 'bore')
    for i, (x, y) in enumerate(DP['dowels']):
        P.ref_hole(f"yoke_dowel{i + 1}", x, y)
    P.label(LABEL['R3'], ARM_LABEL_AT, fh.H)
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
    # pin: pressed from the top (lead-in on top), through
    P.cyl("pin_hole", "pin_press_d", 0.0, 0.0, z0 - fh.EPS, z1 + fh.EPS, "cut", 'hole')
    P.cone("pin_lead", fh.REF_D, fh.REF_D + 2 * (fh.LEAD + fh.EPS), 0.0, 0.0, z1 - fh.LEAD, fh.LEAD + fh.EPS, "cut", 'lead')
    for i, (x, y) in enumerate(DP['dowels']):
        P.cyl(f"dowel{i + 1}", "ref_hole_d", x, y, z0 - fh.EPS, z0 + DOWEL_DEPTH + 0.3, "cut", 'hole')
        P.cone(f"dowel{i + 1}_lead", fh.REF_D, fh.REF_D + 2 * (fh.LEAD + fh.EPS), x, y, z0 + fh.LEAD,
               -(fh.LEAD + fh.EPS), "cut", 'lead')
    P.label('R3', YOKE_LABEL_AT, z1)
    return P


def build_parts():
    """[(variant id, Part)] in build order."""
    out = [(vid, part_planar(vid)) for vid in ('R1a', 'R1b', 'R2')]
    out += [('R3', part_r3()), ('R3', part_yoke())]
    out += [('R4', part_planar('R4'))]
    return out


def params():
    c = []

    def add(name, expr, comment):
        c.append({"command": "parameters.add", "params": dict(name=name, expression=expr, comment=comment)})
    add("hinge_height", f"{fh.H} mm", "coupon height = v3 (GRIP-0280 leaf zone + flange)")
    add("stop_angle", f"{pf.STOP} deg", "hard stops: the arm legs land on the base pads (pads moved by the FE pivot shift)")
    add("load_radius", f"{fh.R_LOAD} mm", "load slot centre line, as v3")
    add("ref_hole_d", f"{fh.REF_D} mm", "D3 dowel press hole, as v3 (reference dowels, R3 yoke dowels)")
    add("screw_hole_d", f"{fh.SCREW_D} mm", "M3 clearance, as v3")
    add("flex_gap", f"{pf.GAP} mm", "smallest drawn gap between parts of a planar flexure that move against each other")
    for vid in ('R1a', 'R1b'):
        v = pf.BY_ID[vid]
        add(f"{vid.lower()}_leaf_t_outer", f"{v['t1']} mm", f"{vid} leaves P1 / P4 (stages 1 and 4, fixed and arm side)")
        add(f"{vid.lower()}_leaf_t_inner", f"{v['t2']} mm", f"{vid} leaves P2 / P3 (stages 2 and 3, the butterfly body)")
    add("r2_leaf_t", f"{pf.CW['t']} mm", "R2 cartwheel leaves (2 x 0.6: 0.97 % strain at 20 deg)")
    add("r4_leaf_t", f"{pf.FB['t']} mm", "R4 four-bar leaves (one extrusion line)")
    add("r3_leaf_t", f"{df.BY_ID[DP['drum']]['t']} mm", "R3 drum leaves = v3b D1")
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
    "note": ("Only R3 has bought hardware: the pin on the axis and the 2 yoke dowels. R3 holes: yoke dowel holes 3.1 "
             "(press; blind 5.3 from below in the yoke, through in the base), yoke pin hole 3.1 (press, from the top), "
             "hub pin bore printed 3.02: ream 3.0 H7 so the pin turns. Fits from the model, not printed: NEEDS PRINT "
             "TEST. Test hardware for every coupon (4 D3 x 10 reference dowels, weights) is in the README under Test "
             "hardware."),
    "lines": [
        {"qty": 1, "where": "R3 axis: pressed in the yoke GRIP-0302 from the top (2.5 under its top face, 7.5 in the yoke), turning "
                            "in the reamed hub bore of GRIP-0301 (8 mm engagement)",
         "items": ["Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033)"]},
        {"qty": 2, "where": "R3 yoke on the base: 5 mm in the yoke's blind holes, 5 mm in the base (through holes)",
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
        "face z 0 down, so the pivot axis is build Z and every leaf is an upright wall 20.8 tall from the bed: each leaf "
        "is a stack of full layers bending in its own plane (no bridge, no crossing at different heights). The planar "
        "coupons (R1a, R1b, R2, R4) are prisms: no overhang at all. R3 = v3b D1 (cone at 55 deg from the vertical, no "
        "support). The R3 yoke prints on its underside (z 20.8 face down): its pin and dowel holes are vertical and the "
        "pin's side load bends it in the layer plane.")}
    for pn in sorted({p.pn for _, p in build_parts()}):
        orient[pn] = [0, 0, -1]
    write_if_changed(os.path.join(ROOT, VDIR, 'print_orient.json'), json.dumps(orient, indent=1) + '\n')
    write_if_changed(os.path.join(ROOT, VDIR, 'fasteners.json'), json.dumps(FASTENERS, indent=1) + '\n')


if __name__ == '__main__':
    main()
