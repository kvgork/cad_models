"""Generate fit_coupons/v4_strength-coupons: strength coupons (assembly GRIP-9039, parts GRIP-0314 ... GRIP-0319).

Geometry and predictions: strengthcoupons.py (read it first). Every part is built in its own print frame (bed z 0),
exported there, and only then moved apart in the assembly. Two specimens of each strip / stub coupon (two components,
so tools/printlist.py counts 2): replication per (material, layout).

    python3 fit_coupons/tools/strengthcoupons.py --readme   # predictions, fit table, README blocks
    python3 fit_coupons/tools/gen_strength_coupons.py       # cad/GRIP-9039_assy-strength-coupons.json, print_orient, fasteners
    tools/build.sh fit_coupons/v4_strength-coupons          # .sc + exports (capped)
    python3 fit_coupons/tools/verify_strength_coupons.py    # -> cad/strength-coupons.verify.log
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import strengthcoupons as sc  # noqa: E402

ROOT = sc.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import parts  # noqa: E402

VDIR, REV, ASSY, PN = sc.VDIR, sc.REV, sc.ASSY, sc.PN
PROJECT = 'fit_coupons'
FONT = 'Liberation Sans'
E = sc.EPS
PLACE = {'S-F': (0.0, 0.0), 'S-E': (0.0, 40.0), 'S-Z': (110.0, 0.0), 'P-L': (110.0, 40.0), 'cup': (190.0, 0.0),
         'hook': (180.0, 40.0)}
SPEC2 = (0.0, -30.0)   # second specimen offset (assembly only)


def fx(v):
    return round(float(v), 4)


class Part:
    """Commands of one printed part (one body, one component). feats = [{name, op, kind, geom}] for the verifier."""

    def __init__(self, pn, body, tag):
        self.pn, self.body, self.tag = pn, body, tag
        self.cmds, self.feats = [], []

    def c(self, command, **p):
        self.cmds.append({"command": command, "params": p})

    def _op(self, p, op):
        p.update({"body_name": self.body} if op == "new" else {"targets": [self.body]})
        return p

    def box(self, name, x, y, z, op):
        nm = f"{self.tag}_{name}"
        self.c("solid.box", **self._op(dict(length=f"{fx(x[1] - x[0])} mm", width=f"{fx(y[1] - y[0])} mm",
                                            height=f"{fx(z[1] - z[0])} mm",
                                            center=[fx((x[0] + x[1]) / 2), fx((y[0] + y[1]) / 2), fx((z[0] + z[1]) / 2)],
                                            operation=op, name=nm), op))
        self.feats.append(dict(name=nm, op=op, kind='box', geom=dict(x=list(x), y=list(y), z=list(z))))

    def cyl(self, name, d, base, axis, h, op):
        nm = f"{self.tag}_{name}"
        self.c("solid.cylinder", **self._op(dict(diameter=f"{fx(d)} mm", height=f"{fx(h)} mm", base=[fx(v) for v in base],
                                                 axis=axis, operation=op, name=nm), op))
        self.feats.append(dict(name=nm, op=op, kind='cyl', geom=dict(d=d, base=list(base), axis=axis, h=h)))

    def xz_prism(self, name, pts_xz, y0, y1, op):
        """Polygon in world (x, z), extruded along +Y from y0 to y1 (XZ sketch: (u, v) = (x, -z))."""
        nm = f"{self.tag}_{name}"
        self.c("sketch.create", plane="XZ", offset=f"{fx(y0)} mm", name=f"{nm}_sk")
        self.c("sketch.line", points=[[fx(x), fx(-z)] for x, z in pts_xz], closed=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self._op(dict(distance=f"{fx(y1 - y0)} mm", operation=op, name=nm), op))
        self.feats.append(dict(name=nm, op=op, kind='xzprism', geom=dict(pts=[list(p) for p in pts_xz], y=[y0, y1])))

    def label(self, text, at, z_top, h=sc.LABEL_H):
        nm = f"{self.tag}_label_{text}"
        self.c("sketch.create", plane="XY", offset=f"{fx(z_top - sc.DEB)} mm", name=f"{nm}_sk")
        self.c("sketch.text", text=text, at=[fx(at[0]), fx(at[1])], height=f"{h} mm",
               align="center", vertical_align="middle", font=FONT, bold=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self._op(dict(distance=f"{fx(sc.DEB + E)} mm", operation="cut", name=nm), "cut"))
        self.feats.append(dict(name=nm, op='cut', kind='label', geom=dict(text=text, at=list(at), z=z_top)))


def ticks_len(k):
    return sc.TICK_MAJOR if k % 5 == 0 else sc.TICK_MINOR


def part_sf(tag='SF'):
    c = sc.STRIPS['S-F']
    a, t, b = c['a'], c['t'], c['b']
    P = Part(PN['S-F'], parts.fname(PN['S-F']) + ('' if tag == 'SF' else '_F2'), tag)
    bl = c['block']
    P.box('block', bl['x'], bl['y'], bl['z'], 'new')
    P.box('strip', (-E, c['L']), (-b / 2, b / 2), (0.0, t), 'join')
    f = sc.SF_FIN
    P.box('rail', (-E, f['x'][0] + E), f['y'], (0.0, f['rail_z']), 'join')
    P.box('fin', f['x'], f['y'], f['z'], 'join')
    P.cyl('hook_hole', c['hole_d'], (a, 0.0, -E), 'Z', t + 2 * E, 'cut')
    yf = f['y'][1]
    for k in range(0, int(math.floor(f['z'][1] - 1.0 - t - sc.TICK_W_Z / 2)) + 1):     # >= 0.8 below the fin top
        ln = ticks_len(k)
        P.box(f'tick{k:02d}', (a - ln / 2, a + ln / 2), (yf - sc.TICK_D, yf + E),
              (t + k - sc.TICK_W_Z / 2, t + k + sc.TICK_W_Z / 2), 'cut')
    P.label('SF', ((bl['x'][0] + bl['x'][1]) / 2, (bl['y'][0] + bl['y'][1]) / 2), bl['z'][1])
    return P


def se_arch(c):
    a, fl, lift = c['a'], sc.SE_ARCH['flat'], sc.SE_ARCH['lift']
    return [(a - fl - lift - E, -E), (a - fl, lift), (a + fl, lift), (a + fl + lift + E, -E)]


def part_se(tag='SE'):
    c = sc.STRIPS['S-E']
    a, t, b = c['a'], c['t'], c['b']
    P = Part(PN['S-E'], parts.fname(PN['S-E']) + ('' if tag == 'SE' else '_F2'), tag)
    bl = c['block']
    P.box('block', bl['x'], bl['y'], bl['z'], 'new')
    P.box('strip', (-E, c['L']), (-t / 2, t / 2), (0.0, b), 'join')
    P.xz_prism('arch', se_arch(c), -t / 2 - E, t / 2 + E, 'cut')
    r, pl = sc.SE_RAIL, sc.SE_PLATE
    P.box('rail', (-E, pl['x'][1]), r['y'], r['z'], 'join')
    P.box('plate', pl['x'], (pl['y'][0], r['y'][0] + E), (0.0, pl['ft']), 'join')
    zc = (sc.SE_ARCH['lift'] + b) / 2
    P.cyl('hook_hole', c['hole_d'], (a, -t / 2 - E, zc), 'Y', t + 2 * E, 'cut')
    y0 = -t / 2
    for k in range(0, int(math.floor(-pl['y'][0] - 0.8 - t / 2 - sc.TICK_W_XY / 2)) + 1):   # >= 0.8 from the plate end
        ln = (pl['x'][1] - pl['x'][0] + 2 * E) if k % 5 == 0 else 2.0
        P.box(f'tick{k:02d}', (a - ln / 2, a + ln / 2), (y0 - k - sc.TICK_W_XY / 2, y0 - k + sc.TICK_W_XY / 2),
              (pl['ft'] - sc.TICK_D, pl['ft'] + E), 'cut')
    P.label('SE', ((bl['x'][0] + bl['x'][1]) / 2, (bl['y'][0] + bl['y'][1]) / 2), bl['z'][1])
    return P


def part_sz(tag='SZ'):
    c = sc.STRIPS['S-Z']
    a, t, b = c['a'], c['t'], c['b']
    P = Part(PN['S-Z'], parts.fname(PN['S-Z']) + ('' if tag == 'SZ' else '_F2'), tag)
    bl = c['block']
    z0 = bl['z'][1]
    P.box('block', bl['x'], bl['y'], bl['z'], 'new')
    P.box('stub', (-t / 2, t / 2), (-b / 2, b / 2), (z0 - E, z0 + c['L']), 'join')
    f = sc.SZ_FIN
    P.box('fin', f['x'], f['y'], (z0 - E, z0 + a + sc.SZ_TOP), 'join')
    P.cyl('hook_hole', c['hole_d'], (-t / 2 - E, 0.0, z0 + a), 'X', t + 2 * E, 'cut')
    yf = f['y'][1]
    for k in range(0, int(math.floor(-f['x'][0] - 0.6 - t / 2 - sc.TICK_W_XY / 2)) + 1):   # >= 0.6 from the fin end
        ln = ticks_len(k)
        x = -t / 2 - k
        P.box(f'tick{k:02d}', (x - sc.TICK_W_XY / 2, x + sc.TICK_W_XY / 2), (yf - sc.TICK_D, yf + E),
              (z0 + a - ln / 2, z0 + a + ln / 2), 'cut')
    P.label('SZ', (-7.0, 4.5), z0)
    return P


def ladder_x():
    """[(prong centre x, finger x range before it)], last finger, total width."""
    L = sc.LADDER
    pitch = L['t'] + 2 * L['y'] + L['finger']
    out = []
    for i in range(len(L['eps'])):
        x0 = L['finger'] + i * pitch
        out.append((x0 + L['y'] + L['t'] / 2, (x0 - L['finger'], x0)))
    w = L['finger'] + len(L['eps']) * pitch
    return out, (w - L['finger'], w), w


def part_ladder():
    L = sc.LADDER
    prongs = sc.ladder_prongs()
    P = Part(PN['P-L'], parts.fname(PN['P-L']), 'PL')
    xs, last, w = ladder_x()
    x_lab = 10.0
    P.box('base', (-x_lab, w), (-L['base_y'], 0.0), (0.0, L['finger_h']), 'new')
    ymax = max(p['L_mm'] for p in prongs) + L['over']
    for i, ((xc, fing), p) in enumerate(zip(xs, prongs), 1):
        P.box(f'finger{i}', fing, (-E, ymax), (0.0, L['finger_h']), 'join')
        P.box(f'prong{i}', (xc - L['t'] / 2, xc + L['t'] / 2), (-E, p['L_mm']), (0.0, L['h']), 'join')
    P.box(f'finger{len(xs) + 1}', last, (-E, ymax), (0.0, L['finger_h']), 'join')
    for (xc, _), p in zip(xs, prongs):
        P.label(str(round(p['eps_target'] * 100)), (xc, -L['base_y'] / 2), L['finger_h'], h=L['label_h'])
    P.label('PL', (-x_lab / 2, -L['base_y'] / 2), L['finger_h'])
    return P


def part_cup():
    """Twin-bore coin cup, printed upright: two tubes whose walls overlap into a 1.2 web, 2 bores, one bail hole along X."""
    c = sc.CUP
    ro, ri, xc = c['id'] / 2 + c['wall'], c['id'] / 2, c['c']
    P = Part(PN['cup'], parts.fname(PN['cup']), 'CUP')
    P.cyl('tube1', 2 * ro, (-xc, 0.0, 0.0), 'Z', c['h'], 'new')
    P.cyl('tube2', 2 * ro, (xc, 0.0, 0.0), 'Z', c['h'], 'join')
    for k, x in enumerate((-xc, xc), 1):
        P.cyl(f'bore{k}', 2 * ri, (x, 0.0, c['bottom']), 'Z', c['h'] - c['bottom'] + E, 'cut')
    P.cyl('bail', c['bail_d'], (-xc - ro - 1.0, 0.0, c['h'] - c['bail_below']), 'X', 2 * (xc + ro) + 2.0, 'cut')
    return P


def hook_boxes():
    h, s = sc.HOOK, sc.V3D_SLOT
    top = s['lever_w'] / 2 + h['play']             # bar underside: 0.3 over the lever face (v 3.0)
    u_in = s['floor'] + h['play']                  # leg inner face: 0.3 past the slot floor (u 10.4)
    return dict(bar=((-h['play'] - h['lip'], u_in + h['leg']), (top, top + h['bar'])),
                lip=((-h['play'] - h['lip'], -h['play']), (top - h['lip_down'], top + E)),
                leg=((u_in, u_in + h['leg']), (h['leg_end'], top + E)),
                eye=(u_in + h['leg'] / 2, -h['eye_below']))


def part_hook():
    h = sc.HOOK
    P = Part(PN['hook'], parts.fname(PN['hook']), 'HK')
    B = hook_boxes()
    P.box('bar', B['bar'][0], B['bar'][1], (0.0, h['t']), 'new')
    P.box('lip', B['lip'][0], B['lip'][1], (0.0, h['t']), 'join')
    P.box('leg', B['leg'][0], B['leg'][1], (0.0, h['t']), 'join')
    ex, ey = B['eye']
    P.cyl('eye', 2 * h['eye_r'], (ex, ey, 0.0), 'Z', h['t'], 'join')
    P.cyl('eye_hole', h['eye_hole'], (ex, ey, -E), 'Z', h['t'] + 2 * E, 'cut')
    return P


def build_parts():
    """[(coupon id, Part, first instance?)] in build order."""
    return [('S-F', part_sf(), True), ('S-F', part_sf('SF2'), False), ('S-E', part_se(), True), ('S-E', part_se('SE2'), False),
            ('S-Z', part_sz(), True), ('S-Z', part_sz('SZ2'), False), ('P-L', part_ladder(), True), ('cup', part_cup(), True),
            ('hook', part_hook(), True)]


def params():
    c = []

    def add(name, expr, comment):
        c.append({"command": "parameters.add", "params": dict(name=name, expression=expr, comment=comment)})
    s = sc.STRIPS
    add("strip_t", f"{s['S-F']['t']} mm", "S-F / S-E thickness in the bending direction: one full walls + skins section (no sparse infill)")
    add("strip_b", f"{s['S-F']['b']} mm", "S-F / S-E width: sized for >= 10 EUR 2 coin steps to 15 mm in PETG")
    add("strip_hook_a", f"{s['S-F']['a']} mm", "block face to the hook: load and reading point (fit_materials reads delta at a)")
    add("stub_t", f"{s['S-Z']['t']} mm", "S-Z thickness across the layers' bending direction")
    add("stub_b", f"{s['S-Z']['b']} mm", "S-Z width")
    add("stub_hook_a", f"{s['S-Z']['a']} mm", "block top to the stub hook")
    add("tick_pitch", f"{sc.TICK} mm", "scale pitch; read to half a tick")
    add("fin_gap", f"{sc.GAP} mm", "strip / stub to its fin, rail or tick plate")
    add("hook_hole_d", f"{s['S-F']['hole_d']} mm", "thread / wire hook hole")
    add("ladder_gauge", f"{sc.LADDER['y']} mm", "slot gap each side of a prong = the snap deflection a prong gets at the wall")
    add("ladder_prong_t", f"{sc.LADDER['t']} mm", "snap barb half: (3.1 - 0.8 slot) / 2")
    add("cup_id", f"{sc.CUP['id']} mm", "EUR 2 coin 25.75 + 0.85")
    add("hook_t", f"{sc.HOOK['t']} mm", "v3d load slot 2.0 - 2 x 0.3 play")
    return c


def assembly():
    reg = parts.register()
    cmds = [{"command": "document.metadata.set", "params": {"values": dict(
        part_number=ASSY, description=reg[ASSY]['Description'], revision=REV, project=PROJECT)}}]
    cmds += params()
    comps = []
    for cid, p, first in build_parts():
        cmds.append({"command": "component.activate", "params": {"component": 0}})
        cmds.append({"command": "component.create", "params": {"name": p.body, "activate": True, "grounded": not comps}})
        cmds += p.cmds
        if first:
            for ext in ('step', 'stl', '3mf'):
                q = dict(path=f"{VDIR}/exports/{parts.export(p.pn, REV, ext)}", bodies=[p.body])
                if ext != 'step':
                    q['quality'] = 'fine'
                cmds.append({"command": f"file.export_{ext}", "params": q})
        comps.append((p.body, p.pn, cid, first))
    cmds.append({"command": "component.activate", "params": {"component": 0}})
    for name, pn, cid, first in comps:
        x, y = PLACE[cid]
        if not first:
            x, y = x + SPEC2[0], y + SPEC2[1]
        if x or y:
            cmds.append({"command": "occurrence.move", "params": {"occurrence": f"{name}:1", "translate": [fx(x), fx(y), 0.0]}})
    for name, pn, cid, first in comps:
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


FASTENERS = {"note": ("No fasteners. Test gear (not in this BOM): euro coins, thread, a kitchen scale, calipers, a G-clamp or "
                      "quick clamp for the table edge; see 'What you need' in the README."), "lines": []}

ORIENT = {
    "_note": ("model direction that faces the bed (tools/plates.py, tools/sortsheet.py). Orientation IS the test variable "
              "for the strips: S-F (GRIP-0314) lies flat, its bending stress runs through the +-45 deg top / bottom skin "
              "(layout XY-skin45); S-E (GRIP-0315) stands on its long edge, the stress runs along its 4 perimeters "
              "(XY-perimeter); S-Z (GRIP-0316) is printed upright so its root bends ACROSS the layers (layout Z, the only "
              "test of the TDS Z values: cross-layer load on purpose). The snap ladder (GRIP-0317) lies on the bed with its "
              "prongs on edge, so they flex in the layer plane like the snap pins' barb halves. Cup (GRIP-0318) upright: "
              "its walls carry ~0.1 MPa across the layers. Hook (GRIP-0319) flat: its bending stays in the layer plane."),
}


def main():
    for cid, p, first in build_parts():
        print(f"{p.body}: {len(p.feats)} features")
    os.makedirs(os.path.join(ROOT, VDIR, 'exports'), exist_ok=True)
    write_if_changed(script_path(), json.dumps(assembly(), indent=1) + '\n')
    print(os.path.relpath(script_path(), ROOT))
    orient = dict(ORIENT)
    for pn in sorted(set(PN.values())):
        orient[pn] = [0, 0, -1]
    write_if_changed(os.path.join(ROOT, VDIR, 'print_orient.json'), json.dumps(orient, indent=1) + '\n')
    write_if_changed(os.path.join(ROOT, VDIR, 'fasteners.json'), json.dumps(FASTENERS, indent=1) + '\n')


if __name__ == '__main__':
    main()
