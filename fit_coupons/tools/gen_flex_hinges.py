"""Generate fit_coupons/v3_flex-hinges: flexure hinge test coupons (assembly GRIP-9033, coupons GRIP-0281 ... GRIP-0287).

User (2026-12-18): "Make a plate with the different kind of flexible hinges to test and compare them."

One coupon per hinge type (flexhinge.TYPES): the same base, arm, lever, pointer, angle scale, stops and reference holes,
only the leaves (and the two faces they root in) change. Geometry and the predicted numbers live in flexhinge.py;
this file only turns the outlines into SolidCraft commands.

Each coupon is one printed body, built in its own component in the coupon frame (hinge axis Z = build direction,
nominal pivot at x 0 y 0, arm along +Y, bed face z 0) and exported there (before any occurrence.move). GRIP-0281
(XSC t 0.9, the GRIP-0280 layout) is in the assembly twice: one to measure, one for the destructive tests.

Run from the repo root:
    python3 fit_coupons/tools/flexhinge.py           # predictions -> fit_coupons/tools/flexhinge_results.json
    python3 fit_coupons/tools/gen_flex_hinges.py     # cad/GRIP-9033_assy-flex-hinge-coupons.json, print_orient, fasteners
    tools/build.sh fit_coupons/v3_flex-hinges        # .sc + exports, print list, PETG plate, sort sheet
    python3 tools/plates.py fit_coupons/v3_flex-hinges --only <all PNs> --tag pla --material PLA   # PLA plate
    python3 fit_coupons/tools/verify_flex_hinges.py  # checks -> cad/flex-hinge-coupons.verify.log
    python3 fit_coupons/tools/docs_flex_hinges.py    # pictures
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import parts  # noqa: E402
import flexhinge as fh  # noqa: E402

VDIR = 'fit_coupons/v3_flex-hinges'
REV = 'X1'
PROJECT = 'fit_coupons'
ASSY = 'GRIP-9033'
FONT = 'Liberation Sans'
PITCH = (70.0, 85.0)      # assembly layout of the coupons (x, y)
PER_ROW = 4


def fx(v):
    return round(float(v), 4)


class Part:
    """Commands of one coupon instance; steps = (feature, kind, z-range info) for the verifier."""

    def __init__(self, ty, inst):
        self.ty, self.inst = ty, inst
        self.body = parts.fname(ty['pn']) + ('' if inst == 1 else f'_F{inst}')
        self.tag = ty['id'] + ('' if inst == 1 else f'F{inst}')
        self.cmds, self.steps = [], []

    def c(self, command, **p):
        self.cmds.append({"command": command, "params": p})

    def _op(self, p, op):
        p.update({"body_name": self.body} if op == "new" else {"targets": [self.body]})
        return p

    def prism(self, name, pts, z0, z1, op, kind):
        nm = f"{self.tag}_{name}"
        self.c("sketch.create", plane="XY", offset=f"{fx(z0)} mm", name=f"{nm}_sk")
        self.c("sketch.line", points=[[fx(x), fx(y)] for x, y in pts], closed=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self._op(dict(distance=f"{fx(z1 - z0)} mm", operation=op, name=nm), op))
        self.steps.append(dict(name=nm, kind=kind, op=op))

    def cyl(self, name, d, x, y, z0, z1, kind):
        nm = f"{self.tag}_{name}"
        self.c("solid.cylinder", **self._op(dict(diameter=d, height=f"{fx(z1 - z0)} mm", base=[fx(x), fx(y), fx(z0)],
                                                 axis="Z", operation="cut", name=nm), "cut"))
        self.steps.append(dict(name=nm, kind=kind, op='cut'))

    def cone(self, name, d0, d1, x, y, zb, h, kind):
        nm = f"{self.tag}_{name}"
        self.c("solid.cone", **self._op(dict(diameter=f"{fx(d0)} mm", top_diameter=f"{fx(d1)} mm", height=f"{fx(h)} mm",
                                             base=[fx(x), fx(y), fx(zb)], axis="Z", operation="cut", name=nm), "cut"))
        self.steps.append(dict(name=nm, kind=kind, op='cut'))

    def box(self, name, x, y, z, kind):
        nm = f"{self.tag}_{name}"
        self.c("solid.box", **self._op(dict(length=f"{fx(x[1] - x[0])} mm", width=f"{fx(y[1] - y[0])} mm",
                                            height=f"{fx(z[1] - z[0])} mm",
                                            center=[fx((x[0] + x[1]) / 2), fx((y[0] + y[1]) / 2), fx((z[0] + z[1]) / 2)],
                                            operation="cut", name=nm), "cut"))
        self.steps.append(dict(name=nm, kind=kind, op='cut'))

    def label(self, text):
        nm = f"{self.tag}_label"
        self.c("sketch.create", plane="XY", offset=f"{fx(fh.H - fh.DEB)} mm", name=f"{nm}_sk")
        self.c("sketch.text", text=text, at=[fx(fh.LABEL_AT[0]), fx(fh.LABEL_AT[1])], height=f"{fh.LABEL_H} mm",
               align="center", vertical_align="middle", font=FONT, bold=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self._op(dict(distance=f"{fx(fh.DEB + fh.EPS)} mm", operation="cut", name=nm), "cut"))
        self.steps.append(dict(name=nm, kind='label', op='cut'))

    def build(self):
        ty = self.ty
        # 1. base block (full height): front face, leaf root face, stop pads (FE shift at the stop included)
        self.prism("base", fh.base_poly(ty), 0.0, fh.H, "new", 'base')
        # 2. low frame: base plate, rails, scale arc
        for nm, poly in zip(("lowplate", "rail_n", "rail_p", "scale_arc"), fh.frame_polys()):
            self.prism(nm, poly, 0.0, fh.H_LO, "join", 'frame')
        # 3. leaves (each strip touches the base first), then the arm block over their other ends
        for nm, poly, z0, z1 in fh.leaves(ty):
            self.prism(nm, poly, z0, z1, "join", 'leaf')
        self.prism("arm", fh.arm_poly(ty), 0.0, fh.H, "join", 'arm')
        self.prism("lever", fh.lever_poly(), 0.0, fh.H, "join", 'arm')
        self.prism("pointer", fh.pointer_poly(), 0.0, fh.H_LO, "join", 'arm')
        # 4. holes: D3 dowel reference holes (through, lead-ins both ends), desk screw holes
        for nm, (x, y) in zip(("refA1", "refA2", "refB1", "refB2"), fh.REF_A + fh.REF_B):
            self.cyl(nm, "ref_hole_d", x, y, -fh.EPS, fh.H + fh.EPS, 'hole')
            self.cone(nm + "_lead_top", fh.REF_D, fh.REF_D + 2 * (fh.LEAD + fh.EPS), x, y, fh.H - fh.LEAD, fh.LEAD + fh.EPS, 'lead')
            self.cone(nm + "_lead_bed", fh.REF_D, fh.REF_D + 2 * (fh.LEAD + fh.EPS), x, y, fh.LEAD, -(fh.LEAD + fh.EPS), 'lead')
        for nm, (x, y) in zip(("screw_n", "screw_p"), fh.SCREW_AT):
            self.cyl(nm, "screw_hole_d", x, y, -fh.EPS, fh.H_LO + fh.EPS, 'hole')
        # 5. load slot across the lever, from the top down to mid-height (the string pulls at z H / 2)
        self.box("load_slot", (-fh.LEV_W / 2 - 0.5, fh.LEV_W / 2 + 0.5),
                 (fh.R_LOAD - fh.SLOT_W / 2, fh.R_LOAD + fh.SLOT_W / 2), (fh.H / 2, fh.H + fh.EPS), 'slot')
        # 6. scale ticks (5 deg) on the arc's top face, open at its inner edge
        for a, ln in fh.TICKS:
            r0, r1 = fh.R_ARC[0] - fh.EPS, fh.R_ARC[0] + ln
            u = (math.sin(math.radians(a)), math.cos(math.radians(a)))
            n = (u[1], -u[0])
            w = fh.TICK_W / 2
            pts = [(r0 * u[0] + w * n[0], r0 * u[1] + w * n[1]), (r1 * u[0] + w * n[0], r1 * u[1] + w * n[1]),
                   (r1 * u[0] - w * n[0], r1 * u[1] - w * n[1]), (r0 * u[0] - w * n[0], r0 * u[1] - w * n[1])]
            self.prism(f"tick_{'m' if a < 0 else 'p'}{abs(a):02d}", pts, fh.H_LO - fh.TICK_D, fh.H_LO + fh.EPS, "cut", 'tick')
        # 7. type label on the base top face
        self.label(ty['label'])
        return self

    def exports(self):
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(self.ty['pn'], REV, ext)}", bodies=[self.body])
            if ext != 'step':
                p['quality'] = 'fine'
            self.c(f"file.export_{ext}", **p)


def instances():
    out = []
    for ty in fh.TYPES:
        for i in range(1, ty['qty'] + 1):
            out.append((ty, i))
    return out


def params():
    c = []

    def add(name, expr, comment):
        c.append({"command": "parameters.add", "params": dict(name=name, expression=expr, comment=comment)})
    add("hinge_height", f"{fh.H} mm", "block / leaf zone height along the hinge axis (Z): GRIP-0280's leaf zone + flange, x 16.5 .. 37.3")
    add("stop_angle", f"{fh.STOP} deg", "hard stops: the arm legs land on the base pads here (pads include each hinge's FE pivot shift)")
    add("load_radius", f"{fh.R_LOAD} mm", "load slot centre line: torque = weight x load_radius x cos(angle)")
    add("ref_hole_d", f"{fh.REF_D} mm", "D3 dowel press hole, vertical, through (v5 / fit coupon C1 press size): pivot shift by calipers over the dowels")
    add("screw_hole_d", f"{fh.SCREW_D} mm", "M3 clearance (ISO 273 medium): optional screws to a board")
    for ty in fh.TYPES:
        v = fh.variant(ty)
        add(f"{ty['id'].lower()}_leaf_t", f"{ty['t']} mm", f"{ty['id']} leaf thickness (2 perimeters of 0.45 = 0.9; 0.8 / 1.0 bracket the printed range)")
        add(f"{ty['id'].lower()}_leaf_L", f"{fx(v['L'])} mm", f"{ty['id']} free leaf length root to root")
    return c


def assembly():
    reg = parts.register()
    cmds = [{"command": "document.metadata.set", "params": {"values": dict(
        part_number=ASSY, description=reg[ASSY]['Description'], revision=REV, project=PROJECT)}}]
    cmds += params()
    comps = []
    for ty, inst in instances():
        p = Part(ty, inst).build()
        cmds.append({"command": "component.activate", "params": {"component": 0}})
        cmds.append({"command": "component.create", "params": {"name": p.body, "activate": True, "grounded": not comps}})
        cmds += p.cmds
        if inst == 1:
            p.cmds = []
            p.exports()
            cmds += p.cmds
        comps.append((p.body, ty['pn']))
    cmds.append({"command": "component.activate", "params": {"component": 0}})
    for k, (name, pn) in enumerate(comps):
        r, col = divmod(k, PER_ROW)
        t = [fx(col * PITCH[0]), fx(-r * PITCH[1]), 0.0]
        if any(t):
            cmds.append({"command": "occurrence.move", "params": {"occurrence": f"{name}:1", "translate": t}})
    for name, pn in comps:
        cmds.append({"command": "component.metadata.set", "params": {
            "component": name, "part_number": pn, "description": reg[pn]['Description'], "revision": REV,
            "bom_type": "normal"}})
    return cmds


def script_path():
    return os.path.join(ROOT, VDIR, 'cad', parts.fname(ASSY) + '.json')


def write_assembly():
    path = script_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    os.makedirs(os.path.join(ROOT, VDIR, 'exports'), exist_ok=True)
    text = json.dumps(assembly(), indent=1) + '\n'
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:   # unchanged script keeps its mtime
        with open(path, 'w', encoding='utf-8') as fh_:
            fh_.write(text)
    return path


def write_json(name, d):
    path = os.path.join(ROOT, VDIR, name)
    text = json.dumps(d, indent=1) + '\n'
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)


def write_orient():
    d = {"_note": ("model direction that faces the bed (tools/plates.py, tools/sortsheet.py). Every coupon prints as "
                   "built: bed face z 0 down, hinge axis on build Z, exactly as GRIP-0280 prints its leaves (flange back "
                   "on the bed): each leaf is a stack of full layers in its own bending plane, so bending stays in the "
                   "layers; the strips that do not touch the bed start on a bridge between the blocks, as in GRIP-0280. "
                   "Torque, pull and the out-of-plane push all load the leaves in the layer plane except the push along "
                   "the hinge axis (Z), which tries to slide the layers: test it gently (README).")}
    for ty in fh.TYPES:
        d[ty['pn']] = [0, 0, -1]
    write_json('print_orient.json', d)


def write_fasteners():
    write_json('fasteners.json', {"note": ("No fasteners: the coupons are one-piece test parts. The test hardware (4 D3 x 10 "
                                           "dowels for the pivot-shift readings, test weights, a G-clamp or quick clamp "
                                           "for the table edge) is listed in the README under Test hardware."), "lines": []})


def main():
    for ty, inst in instances():
        p = Part(ty, inst).build()
        print(f"{p.body}: {len(p.steps)} solid features, {len(fh.leaves(ty))} leaf prisms, label '{ty['label']}'")
    print(os.path.relpath(write_assembly(), ROOT))
    write_orient()
    write_fasteners()


if __name__ == '__main__':
    main()
