"""Build-plan pictures for desk display v2d (DESK-9005), standard of tools/build_guide_named.py.

    python3 desk_display/tools/build_guide_v2d.py      -> desk_display/v2d_jumper-exit/docs/step<N>_*.png

The v2 guide (build_guide_v2.build_steps) on the v2d assembly (bezel DESK-0014, base DESK-0015), re-ordered and with
the STOP button lead drawn as helper bodies LEAD (wire bundle, Ø4.4 envelope as verify_v2d checks it) and DUPONT (its
Dupont ends, one 1 x 4 block):
  1 board into the bezel + lead plugged, wires out through the left (-X) lane    (v2 step 1 + lead)
  2 back cover                                                                    (v2 step 2, lead shown)
  3 ballast + feet on the EMPTY base (v2 step 4; before the puck: the base is turned over)
  4 Dupont ends down the base pocket, then the puck into the socket               (v2 step 3 + lead)
  5 USB-C plug up from below beside the lead                                       (v2 step 5, lead shown)
  6 lead along the channel and out through the side slot (new)
  7 button into the module                                                         (v2 step 6)
  8 module onto the display                                                        (v2 step 7, lead shown)
No side effects besides the pictures (tools/manuals.py records it).
"""
import contextlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import build_guide_named as bn  # noqa: E402
import parts  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2d as D  # noqa: E402
import build_guide_v2 as G2  # noqa: E402
import verify_v2d as W  # noqa: E402

SC = os.path.join(ROOT, D.VDIR, 'cad', f"{parts.fname(D.ASSY)}.sc")
OUT = f"{D.VDIR}/docs"
BEZ, BAS, COV, MOD = (parts.fname(p) for p in (D.BEZEL, D.BASE, D.COVER, D.BTNMOD))
HELP = ('LEAD', 'DUPONT')
RENAME = {'step1_board-into-bezel.png': ('step1_board-into-bezel.png', '1'),
          'step2_back-cover.png': ('step2_back-cover.png', '2'),
          'step4_ballast-feet.png': ('step3_ballast-feet.png', '3'),
          'step3_puck-into-base.png': ('step4_puck-into-base.png', '4'),
          'step5_usb-cable.png': ('step5_usb-cable.png', '5'),
          'step6_button-into-module.png': ('step7_button-into-module.png', '7'),
          'step7_module-onto-display.png': ('step8_module-onto-display.png', '8')}
DUP = (4 * D.HOUSING[0], D.HOUSING[1], D.HOUSING[2])     # one 1 x 4 block of Dupont ends, as drawn
LAB_LEAD = "SH1.0 to Dupont lead (bought; its wires drawn\nas a flat strip): plug on the board's GPIO header,\nwires flat across the back, out the LEFT lane"
LAB_DUP = "its Dupont ends (drawn as one 1 x 4 block)"


@contextlib.contextmanager
def as_v2d():
    keep = {k: getattr(G2, k) for k in ('SC', 'OUT', 'BEZ', 'BAS')}
    with D.v2d():
        try:
            G2.SC, G2.OUT, G2.BEZ, G2.BAS = SC, OUT, BEZ, BAS
            yield
        finally:
            for k, v in keep.items():
                setattr(G2, k, v)


def chain(pts, d=D.BUNDLE_D, name='LEAD'):
    """cylinders through the W points, joined into one body"""
    out = [{"command": "component.activate", "params": {"component": 0}}]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.dist(a, b)
        u = [(b[k] - a[k]) / L for k in range(3)]
        e = 0.3 * d if i else 0.0        # overshoot back into the previous segment: joins overlap generously
        p = {"diameter": f"{d} mm", "height": f"{round(L + e, 4)} mm", "base": [round(a[k] - e * u[k], 4) for k in range(3)],
             "axis": [round(v, 9) for v in u], "name": f"{name}{i}"}
        p.update({"operation": "new", "body_name": name} if i == 0 else {"operation": "join", "targets": [name]})
        out.append({"command": "solid.cylinder", "params": p})
    return out


def dbox(x, y, z):
    return {"command": "solid.box", "params": {"length": f"{round(x[1] - x[0], 3)} mm", "width": f"{round(y[1] - y[0], 3)} mm",
            "height": f"{round(z[1] - z[0], 3)} mm", "center": [round((x[0] + x[1]) / 2, 3), round((y[0] + y[1]) / 2, 3),
                                                           round((z[0] + z[1]) / 2, 3)],
            "operation": "new", "body_name": "DUPONT", "name": "DUPONT"}}


def bb(pts, r):
    return {'min': [min(p[i] for p in pts) - r for i in range(3)], 'max': [max(p[i] for p in pts) + r for i in range(3)]}


def bbox_box(x, y, z):
    return {'min': [x[0], y[0], z[0]], 'max': [x[1], y[1], z[1]]}


WIRE_X = -10.2                 # lane centre for the drawn wires (verified lane T1: x -12.4 .. -8.4 under the cover)
WIRE_ZP = -7.2                 # P z of the wires: on the PCB back (-5.575), above the cover inner face (-9.78)


def ribbon(pts, w=3.6, t=1.0):
    """flat strip of 4 wires (w wide along X, t thick) through axis-aligned path points (each leg along Y or Z),
    built from overlapping boxes joined into one LEAD body (cylinder chains of parallel wires failed to join)"""
    out = [{"command": "component.activate", "params": {"component": 0}}]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        x0, x1 = a[0] - w / 2, a[0] + w / 2
        lo = [min(a[j], b[j]) - t / 2 for j in (1, 2)]
        hi = [max(a[j], b[j]) + t / 2 for j in (1, 2)]
        c = dbox((x0, x1), (lo[0], hi[0]), (lo[1], hi[1]))
        c['params'].update({"body_name": "LEAD", "name": f"LEAD_{i}"})
        if i:
            c['params'].update({"operation": "join", "targets": ["LEAD"]})
            c['params'].pop('body_name')
        out.append(c)
    return out


def lead_bench(dz):
    """puck face down on the bench (gen_v2 FLIP: P (x, y, z) -> (x, -y, -z), lifted dz with the board): the lead's
    wires (drawn as a flat strip of 4) lie on the board back, run through the LEFT lane of the jumper exit
    (P -Y = bench +Y), drop to the table outside the bezel and end in the Dupont ends lying flat on the table"""
    zw = -WIRE_ZP + dz
    y_hdr = 2.0                    # illustrative: the header position is not in the board STEP (USER CHECK)
    y_drop = 26.0 if dz > 0 else 25.0   # bezel outside at x -10.2: y 20.6
    pts = [(WIRE_X, y_hdr, zw), (WIRE_X, y_drop, zw), (WIRE_X, y_drop, 0.5), (WIRE_X, 38.5, 0.5)]
    hx = DUP[0] / 2
    box = ((WIRE_X - hx, WIRE_X + hx), (38.0, 38.0 + DUP[2]), (0.0, DUP[1]))
    return ribbon(pts) + [dbox(*box)], {'LEAD': bb(pts, 2.0), 'DUPONT': bbox_box(*box)}


def route_desk():
    """the verified route (verify_v2d.lead_route points) from the lower board area, in the desk frame"""
    _, _, pts = W.lead_route()
    return [G.p2w((W.LANE_X, -10.0, -7.5))] + pts


def lead_hanging():
    """step 4/5: wires down the pocket, Dupont ends hanging out under the base (base held up at the front)"""
    pts = route_desk()[:3]
    end = pts[-1]
    drop = (end[0], end[1], -6.0)
    hx, hy = DUP[0] / 2, DUP[1] / 2
    box = ((end[0] - hx, end[0] + hx), (end[1] - hy, end[1] + hy), (-6.0 - DUP[2], -6.0))
    p = pts + [drop]
    return chain(p) + [dbox(*box)], {'LEAD': bb(p, D.BUNDLE_D / 2), 'DUPONT': bbox_box(*box)}


def lead_final():
    pts = route_desk()
    end = pts[-1]
    hy, hz = DUP[0] / 2, DUP[1] / 2
    box = ((end[0] - DUP[2], end[0]), (end[1] - hy, end[1] + hy), (W.ZDESK, W.ZDESK + DUP[1]))
    return chain(pts) + [dbox(*box)], {'LEAD': bb(pts, D.BUNDLE_D / 2), 'DUPONT': bbox_box(*box)}


# steps 1-2: seen from the jumper exit side (bench +Y = P -Y), from above: exit, lanes and wires show
CAM_EXIT = bn.cam([-4, 14, 6], 165, 38, 175)


def build_steps(allb):
    with as_v2d():
        v2 = {os.path.basename(st[0]): st for st in G2.build_steps(allb)}
        keep = G2.board_bodies(allb)
    lab_l = {'LEAD': LAB_LEAD, 'DUPONT': LAB_DUP}
    steps = []

    def take(src, title=None, placed=None, new_extra=(), placed_extra=(), drive_extra=(), bbs=None, labels=None, camera=None):
        out, ab, t, pl, nw, lab, push, cam, drive = v2[src]
        name, num = RENAME[src]
        ab = dict(ab, **(bbs or {}))
        lab = {**lab, **lab_l, **(labels or {})}
        t = title or (num + t[1:])
        pl = list(placed if placed is not None else pl) + list(placed_extra)
        hide = [c for c in drive if c['command'] == 'browser.visibility']
        drive = [c for c in drive if c['command'] != 'browser.visibility'] + list(drive_extra) + hide
        for c in hide:                    # v2 hides the coupon by name in some steps: not a body here
            c['params']['items'] = [n for n in c['params']['items'] if n != G2.CPN]
        steps.append((f"{OUT}/{name}", ab, t, pl, list(nw) + list(new_extra), lab, push, camera or cam, drive))

    c1, b1 = lead_bench(14.0)
    take('step1_board-into-bezel.png',
         title="1  Board into the bezel; SH1.0 lead plugged in, its wires out through the LEFT lane",
         new_extra=HELP, drive_extra=c1, bbs=b1, camera=CAM_EXIT)
    c2, b2 = lead_bench(0.0)
    take('step2_back-cover.png', placed_extra=HELP, drive_extra=c2, bbs=b2, camera=CAM_EXIT)
    feet = [f'FOOT{i}' for i in (2, 3, 4)]
    take('step4_ballast-feet.png', title="3  Ballast into the back bore, bump-ons under the 4 pockets (empty base)",
         placed=[BAS] + feet)
    ch, bh = lead_hanging()
    take('step3_puck-into-base.png',
         title="4  Dupont ends down the pocket first, then the puck into the socket (USB notch down)",
         new_extra=HELP, drive_extra=ch, bbs=bh,
         labels={'LEAD': "lead: feed the Dupont ends down the pocket\nfrom the socket first (LEFT side), out under\n"
                         "the base; pull the slack as the puck goes in",
                 'DUPONT': "Dupont ends (hang out under the base;\nhold the base up at the front)"})
    take('step5_usb-cable.png', placed_extra=HELP, drive_extra=ch, bbs=bh)
    # 6: lead along the channel and out through the side slot (new)
    cf, bf = lead_final()
    hide6 = {"command": "browser.visibility", "params": {"visible": False, "items": [
        n for n in allb if n not in keep + [BEZ, COV, BAS]]}}
    ab6 = dict(allb, **bf)
    lab6 = {'LEAD': "lead: lay it in the channel beside the USB-C\ncable, then left (-X) through the side slot",
            'DUPONT': "Dupont ends: out at the left side (-X)"}
    steps.append((f"{OUT}/step6_lead-side-slot.png", ab6,
                  "6  Lead along the channel, out to the LEFT through the slot under the base",
                  [BEZ, COV, BAS] + keep, list(HELP), lab6, [('DUPONT', [-1, 0, 0])],
                  bn.cam([-18, -2, 0], 35, -40, 210), cf + [hide6]))
    take('step6_button-into-module.png')
    take('step7_module-onto-display.png', placed_extra=HELP, drive_extra=cf, bbs=bf)
    order = ['1', '2', '3', '4', '5', '6', '7', '8']
    return sorted(steps, key=lambda st: order.index(st[2].split()[0]))


def manual_groups(allb):
    with as_v2d():
        g = G2.manual_groups(allb)
    out = {}
    for k, v in g.items():
        b = os.path.basename(k)
        if b in RENAME:
            out[f"{OUT}/{RENAME[b][0]}"] = v
    out[f"{OUT}/step1_board-into-bezel.png"]['Board'] += list(HELP)     # the lead comes in with the board
    out[f"{OUT}/step4_puck-into-base.png"] = {BEZ: out[f"{OUT}/step4_puck-into-base.png"][BEZ]}
    return out


def main():
    allb = bn.bodies(SC)
    real = set(allb)
    _inset = bn.axis_inset
    bn.axis_inset = lambda sc, names, camera, out: _inset(sc, [n for n in names if n in real], camera, out)
    _pa = bn.push_arrow

    def push_any(bb_, d, gap=3.0, length=14.0, head=5.0):
        c = [(bb_['min'][i] + bb_['max'][i]) / 2 for i in range(3)]
        half = sum(abs(d[i]) * (bb_['max'][i] - bb_['min'][i]) for i in range(3)) / 2
        return [c[i] - d[i] * (half + gap + length + head) for i in range(3)]
    bn.push_arrow = push_any
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    try:
        groups = manual_groups(allb)
        for out, ab, title, placed, new, lab, pushes, camera, drive in build_steps(allb):
            bn.render_step(SC, out, ab, title, placed, new, lab, pushes, camera, drive, groups=groups.get(out),
                           helpers=[h for h in HELP if h in ab])
    finally:
        bn.push_arrow = _pa
        bn.axis_inset = _inset


if __name__ == '__main__':
    main()
