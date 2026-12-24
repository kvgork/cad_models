"""Render the step pictures of the v4 wave fingers' build plans (README "Build plan") from the built assemblies,
and print the part-size table.

    python3 articulated_finger/tools/build_guide_v4.py [a|b|c ...]       (needs the built .sc, verify_v4.py)
    python3 articulated_finger/tools/build_guide_v4.py a-named|b-named|c-named [step ...]
        the build-plan standard: named, coloured parts, push arrows, axis inset (tools/build_guide_named.py)

Each step hides what is not in place yet (browser.visibility) and colours the parts it adds. Order (CLAUDE.md:
nothing loose waits for a pin): the frame stands on the bench or the tester dovetail; the yoke / carrier / knuckle
goes in and its wave axles are pressed in at once; then the finger is built on it as in v3; the horn last.
"""
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.append(os.path.join(HERE, '..', '..', 'strandbeest_gripper', 'tools'))   # last: it has its own gen_v3.py
from build_guide_v4b import bodies, NEW  # noqa: E402
import finger_common as f  # noqa: E402
import gen_v4 as v4  # noqa: E402

SEE = 0.25


def steps(key, A):
    n = A.cname
    mover = {'a': 'yoke', 'b': 'knuckle', 'c': 'carrier'}[key]
    minst = 'F'
    axles = [n('axle_low', 'W')] if key == 'c' else [n('axle_palm', 'W'), n('axle_rear', 'W')]
    frame = [n('frame', 'G' if key != 'b' else 'F')]
    move = [n(mover, minst)] + axles
    dummy = [n('dummy', 'X')]
    prox = [n('proximal', 'P'), n('pin_stub', 'MCPp'), n('pin_stub', 'MCPn'), n('rod', 'R'), n('pin_tongue', 'L')]
    mid = [n('middle', 'M'), n('pin_stub', 'PIPp'), n('pin_stub', 'PIPn'), n('link1', 'L1'), n('pin_tongue', 'M1')]
    dist = [n('distal', 'D'), n('pin_stub', 'DIPp'), n('pin_stub', 'DIPn'), n('link2', 'L2'), n('pin_tongue', 'D1')]
    p1, b0 = [n('pin_cheek', 'P1')], [n('pin_cheek', 'B0')]
    horn = [n('horn', 'S'), n('pin_horn', 'H')] + ([n('lever', 'K')] if key == 'b' else [])
    if key == 'b':
        seq = [('step1_frame', frame), ('step2_dummy', dummy), ('step3_horn', [n('horn', 'S'), n('lever', 'K')]),
               ('step4_knuckle', move), ('step5_proximal', prox), ('step6_middle', mid), ('step7_distal', dist),
               ('step8_p1-pin', p1), ('step9_b0-pin', b0), ('step10_h-pin', [n('pin_horn', 'H')])]
    else:
        seq = [('step1_frame', frame), (f'step2_{mover}', move), ('step3_dummy', dummy), ('step4_proximal', prox),
               ('step5_middle', mid), ('step6_distal', dist), ('step7_p1-pin', p1), ('step8_b0-pin', b0),
               ('step9_horn', horn)]
    out, done = [], []
    for name, new in seq:
        out.append((name, list(done), new))
        done += new
    links = [n('link1', 'L1'), n('link2', 'L2'), n('rod', 'R')]
    phal = [n('proximal', 'P'), n('middle', 'M'), n('distal', 'D')]
    return out, done, links, phal, frame + [n(mover, minst)]


def drive_cmds(key, wave=0.0, horn=0.0):
    """Wave first with the horn locked, then the horn with the wave locked (v4b's loop has both as free inputs)."""
    lim = lambda j, lo, hi: {"command": "joint.limits", "params": {"joint": j, "min": lo, "max": hi}}  # noqa: E731
    dr = lambda j, v: {"command": "joint.drive", "params": {"joint": j, "value": v}}  # noqa: E731
    hs = v4.horn_stop(key)
    cm = [lim("HORN", 0, 0), dr("WAVE", wave), lim("WAVE", wave, wave), lim("HORN", hs[0], hs[1])]
    if horn:
        cm.append(dr("HORN", horn))
    return cm


def shot(key, sc, out, name, visible, colour, view, wave=0.0, horn=0.0, see_through=()):
    allb = bodies(sc)
    hide = [b for b in allb if b not in visible]
    with tempfile.TemporaryDirectory() as td:
        s = os.path.join(td, 's.json')
        cm = drive_cmds(key, wave, horn)
        if hide:
            cm.append({"command": "browser.visibility", "params": {"visible": False, "items": hide}})
        json.dump(cm, open(s, 'w'))
        args = ['solidcraft-cli', 'snapshot', s, '--in', sc, '--out', f'{out}/{name}.png', '--view', view,
                '--no-grid', '--no-axes', '--width', '1100', '--height', '750']
        for b in colour:
            args += ['--body', f'{b}:color={NEW}']
        for b in see_through:
            args += ['--body', f'{b}:opacity={SEE}']
        subprocess.run(args, check=True, stdout=subprocess.DEVNULL, cwd=f.ROOT)
    print(f'{out}/{name}.png')


def sizes(key, A):
    """Part-size rows: overall size from each exported STL (model frame)."""
    import numpy as np
    sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
    import plates
    rows = []
    for pn in sorted(set(A.pn[k] for k, _ in A.comps)):
        stl = os.path.join(f.ROOT, A.vdir, 'exports', f.parts.export(pn, f.REV(pn), 'stl'))
        t = plates.read_stl(stl).reshape(-1, 3)
        d = t.max(0) - t.min(0)
        rows.append((pn, f.parts.name(pn), f"{d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f}"))
    return rows


def main(key):
    A, _ = v4.build(key)
    sc = f"{A.vdir}/cad/{f.parts.fname(A.assy)}.sc"
    out = f"{A.vdir}/docs/build"
    os.makedirs(os.path.join(f.ROOT, out), exist_ok=True)
    seq, alln, links, phal, base = steps(key, A)
    for name, prev, new in seq:
        st = [b for b in phal + base if b in prev + new] if any(b in links for b in new) else []
        shot(key, sc, out, name, prev + new, new, 'iso', see_through=st)
    mover = base[1]
    shot(key, sc, out, 'done_front', alln, [], 'front')
    shot(key, sc, out, 'done_back', alln, [], 'back')
    shot(key, sc, out, 'wave-20', alln, [mover], 'right', wave=-v4.WAVE, horn=60.0)
    shot(key, sc, out, 'wave20', alln, [mover], 'right', wave=v4.WAVE, horn=60.0)
    shot(key, sc, out, 'curled_iso', alln, [], 'iso', wave=v4.WAVE, horn=60.0)
    for r in sizes(key, A):
        print('|', ' | '.join(r), '|')


# ---------------------------------------------------------------- v4b: named, zoomed step pictures
def steps_b_named(A):
    """(file, title, placed, new [(key, inst, label)], pushes [(key, inst, axis)], yaw, pitch, bench).
    bench: only this step's parts are drawn (a sub-assembly made in the hand)."""
    MX, PX, MY, PY, MZ = [-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1]
    return [
        ('step1_frame', '1. Frame on the tester dovetail', [('frame', 'F', 'frame')], [], -140, 30, False),
        ('step2_dummy', '2. Dummy servo into the cradle, from +Y', [('dummy', 'X', 'dummy servo')],
         [('dummy', 'X', MY)], -150, 25, False),
        ('step3_horn', '3. Horn onto the stub, then the hand lever, from +Y',
         [('horn', 'S', 'horn'), ('lever', 'K', 'hand lever')], [('horn', 'S', MY), ('lever', 'K', MY)], -150, 25, False),
        ('step4_knuckle', '4. Knuckle down between the ears, then the 2 axles',
         [('knuckle', 'F', 'knuckle'), ('axle_palm', 'W', 'palm axle (from -X)'), ('axle_rear', 'W', 'rear axle (from +X)')],
         [('knuckle', 'F', MZ), ('axle_palm', 'W', PX), ('axle_rear', 'W', MX)], 180, 25, False),
        ('step5a_proximal-bench', '5a. On the bench: rod on the proximal\'s lever (L pin)',
         [('proximal', 'P', 'proximal'), ('rod', 'R', 'push rod'), ('pin_tongue', 'L', 'L pin')],
         [('pin_tongue', 'L', MY)], 160, 15, True),
        ('step5b_proximal', '5b. Proximal into the knuckle cheeks, 2 MCP stub pins',
         [('proximal', 'P', 'proximal (with rod, from 5a)'), ('rod', 'R', 'push rod (hangs down)'), ('pin_tongue', 'L', 'L pin (from 5a)'),
          ('pin_stub', 'MCPp', 'MCP stub pin, +Y side'), ('pin_stub', 'MCPn', 'MCP stub pin, -Y side')],
         [('proximal', 'P', MZ), ('pin_stub', 'MCPp', MY), ('pin_stub', 'MCPn', PY)], 95, 20, False),
        ('step6a_middle-bench', '6a. On the bench: PIP link on the middle (M1 pin)',
         [('middle', 'M', 'middle'), ('link1', 'L1', 'PIP link'), ('pin_tongue', 'M1', 'M1 pin')],
         [('pin_tongue', 'M1', MY)], 160, 15, True),
        ('step6b_middle', '6b. Middle into the proximal fork, 2 PIP stub pins',
         [('middle', 'M', 'middle (with PIP link, from 6a)'), ('link1', 'L1', 'PIP link (runs down inside)'),
          ('pin_tongue', 'M1', 'M1 pin (from 6a)'), ('pin_stub', 'PIPp', 'PIP stub pin, +Y side'),
          ('pin_stub', 'PIPn', 'PIP stub pin, -Y side')],
         [('middle', 'M', MZ), ('pin_stub', 'PIPp', MY), ('pin_stub', 'PIPn', PY)], 95, 20, False),
        ('step7a_distal-bench', '7a. On the bench: DIP link on the distal (D1 pin)',
         [('distal', 'D', 'distal'), ('link2', 'L2', 'DIP link'), ('pin_tongue', 'D1', 'D1 pin')],
         [('pin_tongue', 'D1', MY)], 160, 15, True),
        ('step7b_distal', '7b. Distal into the middle fork, 2 DIP stub pins',
         [('distal', 'D', 'distal (with DIP link, from 7a)'), ('link2', 'L2', 'DIP link (runs down inside)'),
          ('pin_tongue', 'D1', 'D1 pin (from 7a)'), ('pin_stub', 'DIPp', 'DIP stub pin, +Y side'),
          ('pin_stub', 'DIPn', 'DIP stub pin, -Y side')],
         [('distal', 'D', MZ), ('pin_stub', 'DIPp', MY), ('pin_stub', 'DIPn', PY)], 95, 20, False),
        ('step8_p1-pin', '8. P1 pin from +Y (proximal cheeks, PIP link)', [('pin_cheek', 'P1', 'P1 pin (long)')],
         [('pin_cheek', 'P1', MY)], 145, 20, False),
        ('step9_b0-pin', '9. B0 pin from +Y (knuckle cheeks, PIP link)', [('pin_cheek', 'B0', 'B0 pin (long)')],
         [('pin_cheek', 'B0', MY)], 145, 20, False),
        ('step10_h-pin', '10. H pin from +Y through the rod into the horn', [('pin_horn', 'H', 'H pin (headed)')],
         [('pin_horn', 'H', MY)], -150, 20, False),
        ('step11_done', '11. Done: handle sideways = wave, lever knob up = curl', [], [], -140, 25, False),
    ]


def steps_named(key, A):
    """Same tuples as steps_b_named, for every version. v4a / v4c: frame; yoke / carrier and its wave axle(s) at
    once; dummy; then the finger as v3 (bench a / fit b); the horn and its H pin last."""
    if key == 'b':
        return steps_b_named(A)
    MX, PX, MY, PY, MZ = [-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1]
    if key == 'a':
        mover, mname = 'yoke', 'yoke'
        s2 = ('step2_yoke', '2. Yoke down onto the frame, then the 2 axles',
              [('yoke', 'F', 'yoke'), ('axle_palm', 'W', 'palm axle (from -X)'),
               ('axle_rear', 'W', 'rear axle (from +X)')],
              [('yoke', 'F', MZ), ('axle_palm', 'W', PX), ('axle_rear', 'W', MX)], *CAM['a2'], False)
    else:
        mover, mname = 'carrier', 'carrier'
        s2 = ('step2_carrier', '2. Carrier down between the lugs, then the axle',
              [('carrier', 'F', 'carrier'), ('axle_low', 'W', 'low axle (from -X)')],
              [('carrier', 'F', MZ), ('axle_low', 'W', PX)], *CAM['c2'], False)
    return [
        ('step1_frame', '1. Frame on the tester dovetail', [('frame', 'G', 'frame')], [], *CAM[key + '1'], False),
        s2,
        ('step3_dummy', '3. Dummy servo into the cradle, from +Y', [('dummy', 'X', 'dummy servo (stub first)')],
         [('dummy', 'X', MY)], -150, 25, False),
        ('step4a_proximal-bench', "4a. On the bench: rod on the proximal's lever (L pin)",
         [('proximal', 'P', 'proximal'), ('rod', 'R', 'push rod'), ('pin_tongue', 'L', 'L pin')],
         [('pin_tongue', 'L', MY)], 160, 15, True),
        ('step4b_proximal', f'4b. Proximal into the {mname} cheeks, 2 MCP stub pins',
         [('proximal', 'P', 'proximal (with rod, from 4a)'), ('rod', 'R', 'push rod (hangs down)'),
          ('pin_tongue', 'L', 'L pin (from 4a)'), ('pin_stub', 'MCPp', 'MCP stub pin, +Y side'),
          ('pin_stub', 'MCPn', 'MCP stub pin, -Y side')],
         [('proximal', 'P', MZ), ('pin_stub', 'MCPp', MY), ('pin_stub', 'MCPn', PY)], 95, 20, False),
        ('step5a_middle-bench', '5a. On the bench: PIP link on the middle (M1 pin)',
         [('middle', 'M', 'middle'), ('link1', 'L1', 'PIP link'), ('pin_tongue', 'M1', 'M1 pin')],
         [('pin_tongue', 'M1', MY)], 160, 15, True),
        ('step5b_middle', '5b. Middle into the proximal fork, 2 PIP stub pins',
         [('middle', 'M', 'middle (with PIP link, from 5a)'), ('link1', 'L1', 'PIP link (runs down inside)'),
          ('pin_tongue', 'M1', 'M1 pin (from 5a)'), ('pin_stub', 'PIPp', 'PIP stub pin, +Y side'),
          ('pin_stub', 'PIPn', 'PIP stub pin, -Y side')],
         [('middle', 'M', MZ), ('pin_stub', 'PIPp', MY), ('pin_stub', 'PIPn', PY)], 95, 20, False),
        ('step6a_distal-bench', '6a. On the bench: DIP link on the distal (D1 pin)',
         [('distal', 'D', 'distal'), ('link2', 'L2', 'DIP link'), ('pin_tongue', 'D1', 'D1 pin')],
         [('pin_tongue', 'D1', MY)], 160, 15, True),
        ('step6b_distal', '6b. Distal into the middle fork, 2 DIP stub pins',
         [('distal', 'D', 'distal (with DIP link, from 6a)'), ('link2', 'L2', 'DIP link (runs down inside)'),
          ('pin_tongue', 'D1', 'D1 pin (from 6a)'), ('pin_stub', 'DIPp', 'DIP stub pin, +Y side'),
          ('pin_stub', 'DIPn', 'DIP stub pin, -Y side')],
         [('distal', 'D', MZ), ('pin_stub', 'DIPp', MY), ('pin_stub', 'DIPn', PY)], 95, 20, False),
        ('step7_p1-pin', '7. P1 pin from +Y (proximal cheeks, DIP link)', [('pin_cheek', 'P1', 'P1 pin (long)')],
         [('pin_cheek', 'P1', MY)], 145, 20, False),
        ('step8_b0-pin', f'8. B0 pin from +Y ({mname} cheeks, PIP link)', [('pin_cheek', 'B0', 'B0 pin (long)')],
         [('pin_cheek', 'B0', MY)], 145, 20, False),
        ('step9_horn', f'9. Horn onto the dummy stub from +Y, pad behind the {mname}', [('horn', 'S', 'horn')],
         [('horn', 'S', MY)], *CAM[key + '9'], False),
        ('step10_h-pin', '10. H pin from +Y through the rod into the horn', [('pin_horn', 'H', 'H pin (headed)')],
         [('pin_horn', 'H', MY)], *CAM[key + '10'], False),
        ('step11_done', '11. Done: cradle lever sideways = wave, horn pad up = curl', [], [], -140, 25, False),
    ]


# (yaw, pitch) of the steps whose view depends on the version's frame (chosen by looking at the renders: step 2
# from +X +Y so both axle arrows and the rear leg show; step 9 nearly from +Y so the rod hides little of the horn)
CAM = {'a1': (-140, 30), 'a2': (-150, 30), 'a9': (-168, 18), 'a10': (-150, 20),
       'c1': (-140, 30), 'c2': (-150, 30), 'c9': (-168, 18), 'c10': (-150, 20)}


def main_named(key, only=()):
    sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
    import build_guide_named as bn
    A, _ = v4.build(key)
    sc = f"{A.vdir}/cad/{f.parts.fname(A.assy)}.sc"
    out = f"{A.vdir}/docs/build"
    allb = bn.bodies(sc)
    done, bench_nb = [], []
    for name, title, new, pushes, yaw, pitch, bench in steps_named(key, A):
        nb = [A.cname(k, i) for k, i, _ in new]
        miss = [b for b in nb if b not in allb]
        assert not miss, miss
        labels = {A.cname(k, i): f"{A.pn[k]} {f.parts.name(A.pn[k])}\n= {lab}" for k, i, lab in new}
        pu = [(A.cname(k, i), d) for k, i, d in pushes]
        pts = [allb[b] for b in (nb or done)]
        for b, d in pu:
            tail = bn.push_arrow(allb[b], d)
            pts.append({'min': tail, 'max': tail})
        bb = bn._union(pts)
        span = math.dist(bb['min'], bb['max'])
        target = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
        camera = bn.cam(target, yaw, pitch, max(140.0 if not bench else 90.0, 1.6 * span))
        placed = [] if bench else [b for b in done if b not in nb]
        if not only or name.split('_')[0][4:] in only:
            groups = {} if bench else bn.carried([b for b in nb if b in bench_nb], pu)   # bench sub-assembly goes in as one
            bn.render_step(sc, f"{out}/{name}.png", allb, title, placed, nb, labels, pu, camera, drive_cmds(key),
                           groups=groups)
        bench_nb = nb if bench else []
        if not bench:
            done += [b for b in nb if b not in done]


if __name__ == '__main__':
    args = sys.argv[1:] or ['a', 'b', 'c']
    if args[0] in ('a-named', 'b-named', 'c-named'):     # [step ...] e.g. `a-named 2 9`: only those pictures
        main_named(args[0][0], args[1:])
    else:
        for k in args:
            main(k)
