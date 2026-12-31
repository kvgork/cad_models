"""Build-plan pictures for desk display v2e (DESK-9006), standard of tools/build_guide_named.py.

    python3 desk_display/tools/build_guide_v2e.py      -> desk_display/v2e_ballast-lead/docs/step<N>_*.png

The v2 guide (build_guide_v2.build_steps) on the v2e assembly (bezel DESK-0014, base DESK-0016), re-ordered for the lead
through the ballast bore, with helper bodies LEAD (the STOP button lead: Ø4.4 wire-bundle envelope along the route
verify_v2e checks, flat strip of wires on the bench), SHPLUG (its 12-pin SH1.0 plug), BALLAST (the coin stack) and the
4 feet.  The base is drawn see-through where the lead runs inside it.
  1 feet on the empty base, the lead threaded in from the back: SH1.0 plug through the bore, window and pocket (new)
  2 board into the bezel + lead plugged, wires out through the left (-X) lane   (v2d step 1)
  3 back cover                                                                   (v2d step 2)
  4 puck into the socket, lead slack pulled out at the back                       (v2 step 3 + lead)
  5 USB-C plug up from below beside the lead                                      (v2 step 5, lead shown)
  6 ballast: coins in from the back UNDER the lead, tape (new)
  7 button into the module                                                        (v2 step 6)
  8 module onto the display                                                       (v2 step 7, lead shown)
No side effects besides the pictures (tools/manuals.py records it).
"""
import contextlib
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import build_guide_named as bn  # noqa: E402
import parts  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2d as D  # noqa: E402
import gen_v2e as E  # noqa: E402
import build_guide_v2 as G2  # noqa: E402
import build_guide_v2d as GD  # noqa: E402
import verify_v2e as VE  # noqa: E402

V = G.V
SC = os.path.join(ROOT, E.VDIR, 'cad', f"{parts.fname(E.ASSY)}.sc")
OUT = f"{E.VDIR}/docs"
BEZ, BAS, COV, MOD = (parts.fname(p) for p in (E.BEZEL, E.BASE, E.COVER, E.BTNMOD))
SEE = {}            # step png -> bodies drawn see-through (opacity) in that picture
RENAME = {'step1_board-into-bezel.png': ('step2_board-into-bezel.png', '2'),
          'step2_back-cover.png': ('step3_back-cover.png', '3'),
          'step3_puck-into-base.png': ('step4_puck-into-base.png', '4'),
          'step5_usb-cable.png': ('step5_usb-cable.png', '5'),
          'step6_button-into-module.png': ('step7_button-into-module.png', '7'),
          'step7_module-onto-display.png': ('step8_module-onto-display.png', '8')}
LAB_LEAD_BENCH = ("SH1.0 to Dupont lead (its wires drawn as a\nflat strip): plug on the board's GPIO header,\n"
                  "wires flat across the back, out the LEFT lane;\nthe rest of it already runs through the base (step 1)")
LAB_LEAD_BASE = "lead: down the pocket (LEFT side), through the\nwindow into the ballast bore, out at the back"


@contextlib.contextmanager
def as_v2e():
    keep = {k: getattr(G2, k) for k in ('SC', 'OUT', 'BEZ', 'BAS')}
    keep_d = D.BASE
    try:
        D.BASE = E.BASE
        with D.v2d():
            G2.SC, G2.OUT, G2.BEZ, G2.BAS = SC, OUT, BEZ, BAS
            yield
    finally:
        D.BASE = keep_d
        for k, v in keep.items():
            setattr(G2, k, v)


def chain(pts, d=D.BUNDLE_D, name='LEAD'):
    """one body through the W points: cylinders vertex to vertex + a sphere Ø1.08 d at each inner vertex (the v2d
    overshoot chain fails the boolean at sharp turns: "intersection loop is left open")"""
    out = [{"command": "component.activate", "params": {"component": 0}}]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.dist(a, b)
        u = [(b[k] - a[k]) / L for k in range(3)]
        p = {"diameter": f"{d} mm", "height": f"{round(L, 4)} mm", "base": [round(v, 4) for v in a],
             "axis": [round(v, 9) for v in u], "name": f"{name}{i}"}
        p.update({"operation": "new", "body_name": name} if i == 0 else {"operation": "join", "targets": [name]})
        out.append({"command": "solid.cylinder", "params": p})
        if i:
            out.append({"command": "solid.sphere", "params": {"diameter": f"{round(1.08 * d, 3)} mm",
                        "center": [round(v, 4) for v in a], "operation": "join", "targets": [name],
                        "name": f"{name}_j{i}"}})
    return out


def bb(pts, r):
    return {'min': [min(p[i] for p in pts) - r for i in range(3)], 'max': [max(p[i] for p in pts) + r for i in range(3)]}


def threading_pts():
    """step 1: the lead straight through the empty base at the window height, from behind the back face, through the
    bore and window, then up the pocket's left lane and out of the socket (P y -10)"""
    pts = VE.route_pts()
    yb = V['base_back']
    return [(E.LEAD_X, yb + 40.0, E.LEAD_Z), pts[1], G.p2w((E.LEAD_X, -10.0, G.USB_ZC))]   # no collinear points:
    #                                                         coaxial cylinder joins fail the boolean


def shplug_cmds(at_p):
    """SH1.0 plug block (gen_v2e.SH_PLUG) on the P axis, its wire end at P point at_p, leading along +P y"""
    w, h, dep = E.SH_PLUG
    x, y, z = at_p
    return VE.VV.prism_p('SHPLUG', [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + dep), (x - w / 2, y + dep)],
                         z - h / 2, h), [G.p2w((x + sx * w / 2, y + sy * dep, z + sz * h / 2))
                                         for sx in (-1, 1) for sy in (0, 1) for sz in (-1, 1)]


def feet_cmds():
    fxy = [(-20, -14.0), (20, -14.0), (-20, V['tail_end'] - 7.0), (20, V['tail_end'] - 7.0)]
    cmds, ab = [], {}
    for i, (x, y) in enumerate(fxy):
        cmds.append({"command": "solid.cylinder", "params": {"diameter": "8 mm", "height": "2.5 mm",
                     "base": [x, y, -12.0], "axis": "Z", "operation": "new", "body_name": f"FOOT{i + 1}",
                     "name": f"FOOT{i + 1}"}})
        ab[f"FOOT{i + 1}"] = {'min': [x - 4, y - 4, -12], 'max': [x + 4, y + 4, -9.5]}
    return cmds, ab


def coins_cmds(dy=0.0):
    zb, rb = E.ballast_zc(), V['bal_d'] / 2
    L = E.N_COINS * E.COIN_T
    zc = zb - rb + E.COIN_D / 2
    c = [{"command": "solid.cylinder", "params": {"diameter": f"{E.COIN_D} mm", "height": f"{round(L, 3)} mm",
          "base": [0, round(E.COIN_Y0 + dy, 3), round(zc, 3)], "axis": [0, 1, 0], "operation": "new",
          "body_name": "BALLAST", "name": "BALLAST"}}]
    return c, {'min': [-E.COIN_D / 2, E.COIN_Y0 + dy, zc - E.COIN_D / 2],
               'max': [E.COIN_D / 2, E.COIN_Y0 + dy + L, zc + E.COIN_D / 2]}


def snap_see(png):
    """bn._snap with the step's SEE bodies drawn see-through (opacity 0.35)"""
    see = SEE.get(png, ())

    def _snap(sc, cmds, out, camera, colours, w, h, extra=()):
        if os.environ.get('BUILD_GUIDE_RECORD'):
            raise RuntimeError('snapshot called in record-only mode')
        with tempfile.TemporaryDirectory() as td:
            s = os.path.join(td, 's.json')
            json.dump(cmds, open(s, 'w'))
            args = ['solidcraft-cli', 'snapshot', s, '--in', sc, '--out', out, '--camera', json.dumps(camera),
                    '--no-grid', '--no-axes', '--width', str(w), '--height', str(h), *extra]
            for b, col in colours.items():
                args += ['--body', f'{b}:color={col}' + (',opacity=0.35' if b in see else '')]
            for b in see:
                if b not in colours:
                    args += ['--body', f'{b}:opacity=0.35']
            subprocess.run(args, check=True, stdout=subprocess.DEVNULL, cwd=ROOT)
    return _snap


def build_steps(allb):
    with as_v2e():
        v2 = {os.path.basename(st[0]): st for st in G2.build_steps(allb)}
        keep = G2.board_bodies(allb)
    steps = []
    hide_all = [n for n in allb if n not in keep + [BEZ, COV, BAS]]

    def take(src, title=None, placed=None, new_extra=(), placed_extra=(), drive_extra=(), bbs=None, labels=None,
             camera=None, see=(), already=()):
        out, ab, t, pl, nw, lab, push, cam, drive = v2[src]
        nw = [x for x in nw if x not in already]               # placed in an earlier v2e step: grey, not new
        placed_extra = list(placed_extra) + list(already)
        name, num = RENAME[src]
        ab = dict(ab, **(bbs or {}))
        lab = {**lab, **(labels or {})}
        t = title or (num + t[1:])
        pl = list(placed if placed is not None else pl) + list(placed_extra)
        hide = [c for c in drive if c['command'] == 'browser.visibility']
        drive = [c for c in drive if c['command'] != 'browser.visibility'] + list(drive_extra) + hide
        for c in hide:                    # v2 hides the coupon by name in some steps: not a body here
            c['params']['items'] = [n for n in c['params']['items'] if n != G2.CPN]
        png = f"{OUT}/{name}"
        SEE[png] = list(see)
        steps.append((png, ab, t, pl, list(nw) + list(new_extra), lab, push, camera or cam, drive))

    # 1: feet on the empty base, lead threaded in from the back (new)
    tp = threading_pts()
    fc, fab = feet_cmds()
    sh, shp = shplug_cmds((E.LEAD_X, -10.0, G.USB_ZC))
    c1 = [{"command": "component.activate", "params": {"component": 0}}] + chain(tp) + sh + fc
    ab1 = dict(allb, LEAD=bb(tp, D.BUNDLE_D / 2), SHPLUG=bb(shp, 0.0), **fab)
    lab1 = {BAS: f"{E.BASE} {parts.name(E.BASE)}\n= base (drawn see-through)",
            'LEAD': "SH1.0 to Dupont lead: push its SH1.0 plug in\nat the back face, through the ballast bore and\n"
                    "the window, up the LEFT side of the pocket",
            'SHPLUG': "SH1.0 plug: comes out of the socket;\nleave ~12 cm hanging out at the front",
            'FOOT1': "4 x bump-on foot 8 mm (self-adhesive)\nfirst, base upside down"}
    hide1 = {"command": "browser.visibility", "params": {"visible": False, "items": [n for n in allb if n != BAS]}}
    png1 = f"{OUT}/step1_lead-through-base.png"
    SEE[png1] = [BAS]
    yp = [round(v, 9) for v in G.p2w_dir((0, 1, 0))]
    steps.append((png1, ab1, "1  Feet on the empty base; lead in at the back: through the bore, window and pocket",
                  ['FOOT2', 'FOOT3', 'FOOT4'], [BAS, 'LEAD', 'SHPLUG', 'FOOT1'], lab1,
                  [('SHPLUG', yp), ('FOOT1', [0, 0, 1])], bn.cam([-4, 10, 18], 125, 22, 190), c1 + [hide1]))
    # 2-3: bench, the v2d lead strip without its Dupont block (the far end is in the base already)
    for src, dz, extra_new in (('step1_board-into-bezel.png', 14.0, True), ('step2_back-cover.png', 0.0, False)):
        cmds, bbs = GD.lead_bench(dz)
        cmds = [c for c in cmds if c['params'].get('body_name') != 'DUPONT']
        bbs = {'LEAD': bbs['LEAD']}
        kw = dict(new_extra=['LEAD']) if extra_new else dict(placed_extra=['LEAD'])
        take(src, title=("2  Board into the bezel; SH1.0 lead plugged in, its wires out through the LEFT lane"
                         if extra_new else None), drive_extra=cmds, bbs=bbs, labels={'LEAD': LAB_LEAD_BENCH},
             camera=GD.CAM_EXIT, **kw)
    # 4-5: puck into the base / USB-C plug with the lead through the base (the bundle as verify_v2e checks it)
    pts = VE.route_pts()
    lp = [G.p2w((E.LEAD_X, -10.0, G.USB_ZC))] + pts[1:5]          # on the lane axis (pts[0] is collinear: left out)
    lc = [{"command": "component.activate", "params": {"component": 0}}] + chain(lp)
    lb = {'LEAD': bb(lp, D.BUNDLE_D / 2)}
    take('step3_puck-into-base.png', title="4  Puck into the socket (USB notch down); pull the lead's slack out at the back",
         new_extra=['LEAD'], drive_extra=lc, bbs=lb, see=[BAS], already=[BAS],
         labels={'LEAD': LAB_LEAD_BASE + "\n(pull the slack out behind as the puck goes in)",
                 BEZ: f"{E.BEZEL} + {E.COVER} + board\n= puck (from steps 2-3)"})
    take('step5_usb-cable.png', placed_extra=['LEAD'], drive_extra=lc, bbs=lb, see=[BAS])
    # 6: ballast under the lead (new)
    cc, cb = coins_cmds(dy=22.0)                                   # half way in: pushed toward -Y
    ab6 = dict(allb, BALLAST=cb, **lb)
    hide6 = {"command": "browser.visibility", "params": {"visible": False, "items": hide_all}}
    png6 = f"{OUT}/step6_ballast-under-lead.png"
    SEE[png6] = [BAS]
    lab6 = {'BALLAST': f"ballast: {E.N_COINS} x EUR 2 coins (REQUIRED, all {E.N_COINS})\npushed in from the back UNDER "
                       "the lead,\nwhich lies in the top groove of the bore;\ntape the bore shut over them",
            'LEAD': "lead (from step 1): keep it up in the\ntop groove while the coins go in"}
    steps.append((png6, ab6, f"6  Ballast: {E.N_COINS} coins in from the back under the lead, then tape",
                  [BEZ, COV, BAS, 'LEAD'] + keep, ['BALLAST'], lab6, [('BALLAST', [0, -1, 0])],
                  bn.cam([0, 40, 22], 125, 20, 200), lc + cc + [hide6]))
    take('step6_button-into-module.png')
    lf = [{"command": "component.activate", "params": {"component": 0}}] + chain(lp + [pts[5]])
    c8, cb8 = coins_cmds(dy=0.0)
    take('step7_module-onto-display.png', placed_extra=['LEAD', 'BALLAST'], drive_extra=lf + c8,
         bbs={'LEAD': bb(lp + [pts[5]], D.BUNDLE_D / 2), 'BALLAST': cb8})
    order = [str(i) for i in range(1, 9)]
    return sorted(steps, key=lambda st: order.index(st[2].split()[0]))


def manual_groups(allb):
    with as_v2e():
        g = G2.manual_groups(allb)
    out = {}
    for k, v in g.items():
        b = os.path.basename(k)
        if b in RENAME:
            out[f"{OUT}/{RENAME[b][0]}"] = v
    out[f"{OUT}/step2_board-into-bezel.png"]['Board'] += ['LEAD']      # the lead comes in with the board
    out[f"{OUT}/step4_puck-into-base.png"] = {BEZ: out[f"{OUT}/step4_puck-into-base.png"][BEZ]}
    out[f"{OUT}/step1_lead-through-base.png"] = {'FOOT1': ['FOOT2', 'FOOT3', 'FOOT4'], 'SHPLUG': ['LEAD']}
    return out


HELP = ('LEAD', 'SHPLUG', 'BALLAST', 'FOOT1', 'FOOT2', 'FOOT3', 'FOOT4')


def main():
    allb = bn.bodies(SC)
    real = set(allb)
    _inset, _snap0 = bn.axis_inset, bn._snap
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
            if not os.environ.get('BUILD_GUIDE_RECORD'):
                bn._snap = snap_see(out)
            bn.render_step(SC, out, ab, title, placed, new, lab, pushes, camera, drive, groups=groups.get(out),
                           helpers=[h for h in HELP if h in ab])
            bn._snap = _snap0
    finally:
        bn.push_arrow = _pa
        bn.axis_inset = _inset
        bn._snap = _snap0


if __name__ == '__main__':
    main()
