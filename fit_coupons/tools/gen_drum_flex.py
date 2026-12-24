"""Generate fit_coupons/v3b_drum-flex: drum flexure test coupons (assembly GRIP-9034, parts GRIP-0288 ... GRIP-0297).

User (2026-12-18): "what about a drum flex that is made of multiple parts? So like leafsprings in the direction of
rotation"; variants D1 one-piece drum, D2 multi-part drum with loose printed leaves, D3 the user's split drum (glued),
D4 spiral / clock spring; own plate. Geometry and predictions: drumflex.py. The base, arm, lever, pointer, scale, stops,
load slot, reference holes and label are v3's (flexhinge.py, read only), so the results compare with v3 directly.

Parts (one component per printed part; each body is built in the coupon frame and exported there before any move):
  D1  GRIP-0288                one piece
  D2  GRIP-0289 base + ring with 2 slots, GRIP-0290 arm + cone + hub with 2 slots,
      2 x GRIP-0292 leaves t 0.8 mounted, 2 x GRIP-0291 (t 0.6) and 2 x GRIP-0293 (t 1.0) parked beside
  D3  GRIP-0294 base half (ring, leaf A = k 0, pocket for leaf B), GRIP-0295 finger half (hub, leaf B = k 1, pocket
      for leaf A)
  D4  GRIP-0296                one piece
  JIG GRIP-0297                plate over the 4 reference dowels (D2 / D3 assembly), drawn on the D2 coupon

Run from the repo root:
    python3 fit_coupons/tools/drumflex.py          # predictions -> drumflex_results.json
    python3 fit_coupons/tools/gen_drum_flex.py     # cad/GRIP-9034_assy-drum-flex-coupons.json, print_orient, fasteners
    tools/build.sh fit_coupons/v3b_drum-flex       # .sc + exports, print list, plates, sort sheet
    python3 fit_coupons/tools/verify_drum_flex.py  # checks -> cad/drum-flex-coupons.verify.log
    python3 fit_coupons/tools/docs_drum_flex.py    # pictures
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
import drumflex as df  # noqa: E402

VDIR = 'fit_coupons/v3b_drum-flex'
REV = 'X1'
PROJECT = 'fit_coupons'
ASSY = 'GRIP-9034'
FONT = 'Liberation Sans'
# assembly layout (coupon origins): D1, D2, D3, D4 in a row; parked leaf sets below D2; the jig on top of D2
PLACE = {'D1': (0.0, 0.0), 'D2': (70.0, 0.0), 'D3': (140.0, 0.0), 'D4': (210.0, 0.0)}
PARK = {0.6: (70.0, -95.0), 1.0: (110.0, -95.0)}
ARM_LABEL_AT = (0.0, 16.0)


def fx(v):
    return round(float(v), 4)


class Part:
    """Commands of one printed part (one body, one component); steps = (name, kind, op) for the verifier."""

    def __init__(self, pn, body, tag):
        self.pn, self.body, self.tag = pn, body, tag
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
        self.steps.append(dict(name=nm, kind=kind, op=op, z=(z0, z1)))

    def cyl(self, name, d, x, y, z0, z1, op, kind):
        nm = f"{self.tag}_{name}"
        self.c("solid.cylinder", **self._op(dict(diameter=d if isinstance(d, str) else f"{fx(d)} mm", height=f"{fx(z1 - z0)} mm",
                                                 base=[fx(x), fx(y), fx(z0)], axis="Z", operation=op, name=nm), op))
        self.steps.append(dict(name=nm, kind=kind, op=op))

    def cone(self, name, d0, d1, x, y, zb, h, op, kind):
        nm = f"{self.tag}_{name}"
        self.c("solid.cone", **self._op(dict(diameter=f"{fx(d0)} mm", top_diameter=f"{fx(d1)} mm", height=f"{fx(h)} mm",
                                             base=[fx(x), fx(y), fx(zb)], axis="Z", operation=op, name=nm), op))
        self.steps.append(dict(name=nm, kind=kind, op=op))

    def box(self, name, x, y, z, kind):
        nm = f"{self.tag}_{name}"
        self.c("solid.box", **self._op(dict(length=f"{fx(x[1] - x[0])} mm", width=f"{fx(y[1] - y[0])} mm",
                                            height=f"{fx(z[1] - z[0])} mm",
                                            center=[fx((x[0] + x[1]) / 2), fx((y[0] + y[1]) / 2), fx((z[0] + z[1]) / 2)],
                                            operation="cut", name=nm), "cut"))
        self.steps.append(dict(name=nm, kind=kind, op='cut'))

    def label(self, text, at, z_top):
        nm = f"{self.tag}_label"
        self.c("sketch.create", plane="XY", offset=f"{fx(z_top - fh.DEB)} mm", name=f"{nm}_sk")
        self.c("sketch.text", text=text, at=[fx(at[0]), fx(at[1])], height=f"{fh.LABEL_H} mm",
               align="center", vertical_align="middle", font=FONT, bold=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self._op(dict(distance=f"{fx(fh.DEB + fh.EPS)} mm", operation="cut", name=nm), "cut"))
        self.steps.append(dict(name=nm, kind='label', op='cut'))

    # ---------------------------------------------------------------- shared pieces
    def base_side(self, first=True):
        """v3 base block (root face = arc r R_BASE), low frame, ring, ring support."""
        self.prism("base", df.base_poly(), 0.0, df.H, "new" if first else "join", 'base')
        for nm, poly in zip(("lowplate", "rail_n", "rail_p", "scale_arc"), fh.frame_polys()):
            self.prism(nm, poly, 0.0, fh.H_LO, "join", 'frame')
        self.prism("support", df.support_poly(), 0.0, df.RING_TOP, "join", 'ring')
        for i, poly in enumerate(df.ring_polys()):
            self.prism(f"ring{i}", poly, 0.0, df.RING_TOP, "join", 'ring')

    def base_holes(self):
        for nm, (x, y) in zip(("refB1", "refB2"), fh.REF_B):
            self.ref_hole(nm, x, y)
        for nm, (x, y) in zip(("screw_n", "screw_p"), fh.SCREW_AT):
            self.cyl(nm, "screw_hole_d", x, y, -fh.EPS, fh.H_LO + fh.EPS, "cut", 'hole')
        for a, ln in fh.TICKS:
            r0, r1 = fh.R_ARC[0] - fh.EPS, fh.R_ARC[0] + ln
            u = (math.sin(math.radians(a)), math.cos(math.radians(a)))
            n = (u[1], -u[0])
            w = fh.TICK_W / 2
            pts = [(r0 * u[0] + w * n[0], r0 * u[1] + w * n[1]), (r1 * u[0] + w * n[0], r1 * u[1] + w * n[1]),
                   (r1 * u[0] - w * n[0], r1 * u[1] - w * n[1]), (r0 * u[0] - w * n[0], r0 * u[1] - w * n[1])]
            self.prism(f"tick_{'m' if a < 0 else 'p'}{abs(a):02d}", pts, fh.H_LO - fh.TICK_D, fh.H_LO + fh.EPS, "cut", 'tick')

    def ref_hole(self, nm, x, y):
        self.cyl(nm, "ref_hole_d", x, y, -fh.EPS, fh.H + fh.EPS, "cut", 'hole')
        self.cone(nm + "_lead_top", fh.REF_D, fh.REF_D + 2 * (fh.LEAD + fh.EPS), x, y, fh.H - fh.LEAD, fh.LEAD + fh.EPS, "cut", 'lead')
        self.cone(nm + "_lead_bed", fh.REF_D, fh.REF_D + 2 * (fh.LEAD + fh.EPS), x, y, fh.LEAD, -(fh.LEAD + fh.EPS), "cut", 'lead')

    def hub_post(self, z0, z1, first=False):
        self.cyl(f"hubpost_z{int(round(z0 * 10))}", 2 * df.RH, 0.0, 0.0, z0, z1, "new" if first else "join", 'hub')

    def hub_side(self):
        """Cone + plate + connector + v3 arm, lever, pointer (the hub post is already there)."""
        self.cone("cone", 2 * df.RH, 2 * df.RP, 0.0, 0.0, df.ZC, df.ZTOP - df.ZC, "join", 'hub')
        self.cyl("plate", 2 * df.RP, 0.0, 0.0, df.ZTOP - 0.05, df.H, "join", 'hub')
        self.prism("connector", df.connector_poly(), df.ZTOP - 0.05, df.H, "join", 'hub')
        self.prism("arm", df.arm_poly(), 0.0, df.H, "join", 'arm')
        self.prism("lever", fh.lever_poly(), 0.0, df.H, "join", 'arm')
        self.prism("pointer", fh.pointer_poly(), 0.0, fh.H_LO, "join", 'arm')

    def arm_holes(self):
        for nm, (x, y) in zip(("refA1", "refA2"), fh.REF_A):
            self.ref_hole(nm, x, y)
        self.box("load_slot", (-fh.LEV_W / 2 - 0.5, fh.LEV_W / 2 + 0.5),
                 (fh.R_LOAD - fh.SLOT_W / 2, fh.R_LOAD + fh.SLOT_W / 2), (fh.H / 2, fh.H + fh.EPS), 'slot')

    def leaf_prisms(self, v, owner_keep, t, z0=0.0):
        for k, owner, poly, zb in df.leaves(v, t):
            if owner not in owner_keep:
                continue
            self.prism(f"leaf{k}", poly, zb if z0 is None else max(zb, z0), df.RING_TOP, "join", 'leaf')
            for e, tp in df.tabs(v, k, owner):
                self.prism(f"leaf{k}_tab_{e}", tp, zb, df.RING_TOP, "join", 'tab')

    def clearance_cone(self):
        """Cut the leaf tops under the cone: everything above z = ZC - GAP_Z + SL (r - RH) inside R_IN (a frustum,
        1 mm past both ends so no face is coincident)."""
        zb = df.ZC - df.GAP_Z - 1.0
        rb = df.RH - 1.0 / df.SL
        zt = df.RING_TOP + 1.0
        rt = df.R_IN + 1.0 / df.SL
        self.cone("leaf_top_cut", 2 * rb, 2 * rt, 0.0, 0.0, zb, zt - zb, "cut", 'topcut')


def part_d1d4(v):
    """D1 / D4: one piece."""
    pn = df.PN[v['id']]
    p = Part(pn, parts.fname(pn), v['id'])
    p.base_side(first=True)
    p.leaf_prisms(v, ('one',), v['t'])
    p.clearance_cone()
    p.hub_post(0.0, df.ZC + 0.5)
    p.hub_side()
    p.base_holes()
    p.arm_holes()
    p.label(v['label'], fh.LABEL_AT, df.H)
    return p


def part_base(v, pn, tag, owners, pockets, clear, z_slot0, label):
    """D2 / D3 base part: base side + its own leaves (D3) + slots / pockets in the ring."""
    p = Part(pn, parts.fname(pn), tag)
    p.base_side(first=True)
    if owners:
        p.leaf_prisms(v, owners, v['t'])
        p.clearance_cone()
    for k in pockets:
        _, poly = [x for x in df.tabs(v, k, 'hub' if v['kind'] == 'glue' else 'loose', clear) if x[0] == 'ring'][0]
        p.prism(f"ring_slot{k}", poly, z_slot0, df.RING_TOP + fh.EPS, "cut", 'slot_ring')
    p.base_holes()
    p.label(label, fh.LABEL_AT, df.H)
    return p


def part_hub(v, pn, tag, owners, pockets, clear, label):
    """D2 / D3 arm part: hub post (lower), its own leaves (D3), cone, arm, slots / pockets in the hub (open below)."""
    p = Part(pn, parts.fname(pn), tag)
    zc0 = df.ZC - df.GAP_Z - 1.3
    p.hub_post(0.0, zc0, first=True)
    if owners:
        p.leaf_prisms(v, owners, v['t'])
        p.clearance_cone()
    p.hub_post(zc0 - 0.3, df.ZC + 0.5)
    p.hub_side()
    for k in pockets:
        _, poly = [x for x in df.tabs(v, k, 'base' if v['kind'] == 'glue' else 'loose', clear) if x[0] == 'hub'][0]
        p.prism(f"hub_slot{k}", poly, -fh.EPS, df.ZC - df.GAP_Z + 0.2, "cut", 'slot_hub')
    p.arm_holes()
    p.label(label, ARM_LABEL_AT, df.H)
    return p


def part_leaf(v, t, k):
    """D2 loose leaf k (its position in the drum), thickness t; ring-tab top notches = thickness index (1, 2, 3)."""
    key = {0.6: 'D2_leaf06', 0.8: 'D2_leaf08', 1.0: 'D2_leaf10'}[t]
    pn = df.PN[key]
    body = parts.fname(pn) + ('' if k == 0 else f'_F{k + 1}')
    p = Part(pn, body, f"L{int(round(t * 10)):02d}k{k}")
    _, owner, poly, zb = df.leaves(v, t)[k]
    p.prism("leaf", poly, zb, df.RING_TOP, "new", 'leaf')
    for e, tp in df.tabs(v, k, owner):
        p.prism(f"tab_{e}", tp, zb, df.RING_TOP, "join", 'tab')
    p.clearance_cone()
    # thickness mark (bag-label size is too small for text): 0.6 none, 0.8 a notch in the ring tab's outer end,
    # 1.0 notches in both tabs' ends; 0.6 wide (radial), 1.0 deep from the tab top, through the tab
    if D2_T_INDEX[t] >= 2:
        a = df.ring_angle(v['fam'], k)
        p.prism("mark_ring", df.rect_radial(a, df.R_IN + df.TAB_RING - 0.6, df.R_IN + df.TAB_RING + 0.1, df.T_TAB + 0.4),
                df.RING_TOP - 1.0, df.RING_TOP + fh.EPS, "cut", 'notch')
    if D2_T_INDEX[t] >= 3:
        a = df.hub_angle(v['fam'], k)
        ztop = df.ZC - df.GAP_Z - df.SL * df.TAB_HUB       # the hub tab's lowest top (cone clearance)
        p.prism("mark_hub", df.rect_radial(a, df.RH - df.TAB_HUB - 0.1, df.RH - df.TAB_HUB + 0.6, df.T_TAB + 0.4),
                ztop - 1.0, df.ZC, "cut", 'notch')
    return p


D2_T_INDEX = {0.6: 1, 0.8: 2, 1.0: 3}


def part_jig():
    pn = df.PN['JIG']
    p = Part(pn, parts.fname(pn), 'JIG')
    x0, x1, y0, y1 = -11.0, 11.0, -19.5, 18.0
    c = 2.0
    p.prism("plate", [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)],
            df.H, df.H + df.JIG_T, "new", 'jig')
    for nm, (x, y) in zip(("A1", "A2", "B1", "B2"), fh.REF_A + fh.REF_B):
        p.cyl(f"hole{nm}", "jig_hole_d", x, y, df.H - fh.EPS, df.H + df.JIG_T + fh.EPS, "cut", 'jighole')
    p.label('JIG', (0.0, 0.0), df.H + df.JIG_T)
    return p


def build_parts():
    """[(variant id, Part, export?, move-to (x, y) or None)] in build order."""
    out = []
    for vid in ('D1', 'D2', 'D3', 'D4'):
        v = df.BY_ID[vid]
        NL = df.FAMILY[v['fam']]['N']
        even, odd = tuple(range(0, NL, 2)), tuple(range(1, NL, 2))
        if v['kind'] == 'one':
            out.append((vid, part_d1d4(v), True, None))
        elif v['kind'] == 'slot':
            out.append((vid, part_base(v, df.PN['D2_base'], 'D2B', (), range(NL), df.SLOT_C, df.FLOOR, v['label']), True, None))
            out.append((vid, part_hub(v, df.PN['D2_hub'], 'D2H', (), range(NL), df.SLOT_C, 'D2'), True, None))
            for t in df.D2_T:
                for k in range(NL):
                    out.append((vid, part_leaf(v, t, k), k == 0, None if t == v['t'] else PARK[t]))
            out.append((vid, part_jig(), True, None))
        else:
            out.append((vid, part_base(v, df.PN['D3_base'], 'D3B', ('base',), odd, df.GLUE_C, -fh.EPS, v['label']), True, None))
            out.append((vid, part_hub(v, df.PN['D3_hub'], 'D3H', ('hub',), even, df.GLUE_C, 'D3'), True, None))
    return out


def params():
    c = []

    def add(name, expr, comment):
        c.append({"command": "parameters.add", "params": dict(name=name, expression=expr, comment=comment)})
    add("hinge_height", f"{df.H} mm", "coupon height = v3 (GRIP-0280 leaf zone + flange)")
    add("stop_angle", f"{df.STOP} deg", "hard stops: the arm legs land on the base pads (zero pivot shift: N-fold symmetric drums)")
    add("load_radius", f"{fh.R_LOAD} mm", "load slot centre line, as v3")
    add("ref_hole_d", f"{fh.REF_D} mm", "D3 dowel press hole, as v3: pivot shift by calipers over the dowels")
    add("screw_hole_d", f"{fh.SCREW_D} mm", "M3 clearance, as v3")
    add("jig_hole_d", f"{df.JIG_D} mm", "jig plate hole over a D3 dowel (vertical hole prints ~0.1 small: slip)")
    add("hub_r", f"{df.RH} mm", "hub post radius: room for 4 radial slots to r 2.0")
    add("ring_r_in", f"{df.R_IN} mm", "ring inner radius: leaves end here")
    add("ring_r_out", f"{df.R_OUT} mm", "ring outer radius = the v5e lane limit (drumflex.envelope)")
    add("cone_slope", f"{df.SL}", "cone underside dz/dr: 55 deg overhang from the vertical (printable without support)")
    add("tab_t", f"{df.T_TAB} mm", "D2 / D3 tab thickness (one slot width for every leaf thickness)")
    add("slot_clear", f"{df.SLOT_C} mm", "D2 slot clearance per side (vertical slots print small: snug)")
    add("glue_gap", f"{df.GLUE_C} mm", "D3 glue gap per side")
    for v in df.VARIANTS:
        add(f"{v['id'].lower()}_leaf_t", f"{v['t']} mm", f"{v['id']} leaf thickness ({df.FAMILY[v['fam']]['desc']})")
    return c


def assembly():
    reg = parts.register()
    cmds = [{"command": "document.metadata.set", "params": {"values": dict(
        part_number=ASSY, description=reg[ASSY]['Description'], revision=REV, project=PROJECT)}}]
    cmds += params()
    comps = []
    for vid, p, exp, park in build_parts():
        cmds.append({"command": "component.activate", "params": {"component": 0}})
        cmds.append({"command": "component.create", "params": {"name": p.body, "activate": True, "grounded": not comps}})
        cmds += p.cmds
        if exp:
            for ext in ('step', 'stl', '3mf'):
                q = dict(path=f"{VDIR}/exports/{parts.export(p.pn, REV, ext)}", bodies=[p.body])
                if ext != 'step':
                    q['quality'] = 'fine'
                cmds.append({"command": f"file.export_{ext}", "params": q})
        comps.append((p.body, p.pn, vid, park))
    cmds.append({"command": "component.activate", "params": {"component": 0}})
    for name, pn, vid, park in comps:
        x, y = PLACE[vid]
        if park:
            x, y = park
        if x or y:
            cmds.append({"command": "occurrence.move", "params": {"occurrence": f"{name}:1", "translate": [fx(x), fx(y), 0.0]}})
    for name, pn, vid, park in comps:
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


def main():
    for vid, p, exp, park in build_parts():
        print(f"{p.body}: {len(p.steps)} solid features{' (exported)' if exp else ''}{' parked' if park else ''}")
    os.makedirs(os.path.join(ROOT, VDIR, 'exports'), exist_ok=True)
    write_if_changed(script_path(), json.dumps(assembly(), indent=1) + '\n')
    print(os.path.relpath(script_path(), ROOT))
    orient = {"_note": ("model direction that faces the bed (tools/plates.py, tools/sortsheet.py). Every part prints as built: "
                        "bed face z 0 down (the jig: its underside z 20.8 down), so the drum axis is build Z and every leaf is "
                        "an upright wall from the bed: each leaf is a stack of full layers in its own bending plane, no bridge, "
                        "no crossing. The loose D2 leaves print standing on their bottom edge for the same reason (bending in "
                        "the layers); they are free-standing curved walls 14.9 tall, so they get a per-object brim "
                        "(inner + outer, 3 mm) and 4 mm extra room on the plates from fit_coupons/tools/plate_settings_drum.py, "
                        "run after tools/plates.py (plates.py alone gives them neither: its slender rule needs height > 2 x "
                        "the smaller footprint side). The cone over the leaves "
                        "rises at 55 deg from the vertical from the hub post: no support.")}
    for pn in sorted({p.pn for _, p, _, _ in build_parts()}):
        orient[pn] = [0, 0, -1]
    write_if_changed(os.path.join(ROOT, VDIR, 'print_orient.json'), json.dumps(orient, indent=1) + '\n')
    write_if_changed(os.path.join(ROOT, VDIR, 'fasteners.json'), json.dumps({"note": (
        "No fasteners: the coupons are printed parts (D3 glued with CA or 5-min epoxy). The test hardware (4 D3 x 10 dowels "
        "for the pivot-shift readings and the jig, test weights, a G-clamp or quick clamp for the table edge) is listed in the README "
        "under Test hardware."), "lines": []}, indent=1) + '\n')


if __name__ == '__main__':
    main()
