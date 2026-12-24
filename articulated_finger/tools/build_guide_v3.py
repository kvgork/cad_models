"""Render the step pictures of the v3 build plan (README "Build plan") from the built assembly.

    python3 articulated_finger/tools/build_guide_v3.py [step names]     (needs the built .sc)

The dummy servo is built parked 60 mm +X of the base (it shares the servo's place); from step 2 on the pictures
show it in the cradle (its rigid joint is dropped for the picture and it is moved -60 in X). The links run inside
the finger: the 'xray' pictures hide the phalanges' near walls by showing the links alone in colour over a
see-through finger (opacity), so the step that adds a link shows where it goes.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.append(os.path.join(HERE, '..', '..', 'strandbeest_gripper', 'tools'))   # last: it has its own gen_v3.py
from build_guide_v4b import bodies, NEW  # noqa: E402
import finger_common as f  # noqa: E402
import gen_v3 as g  # noqa: E402

VDIR = g.VDIR
SC = f'{VDIR}/cad/{f.parts.fname(g.ASSY)}.sc'
OUT = f'{VDIR}/docs/build'
n = g.A.cname

BASE = [n('base', 'F')]
DUMMY = [n('dummy', 'X')]
PROX = [n('proximal', 'P'), n('pin_stub', 'MCPp'), n('pin_stub', 'MCPn'), n('rod', 'R'), n('pin_tongue', 'L')]
MID = [n('middle', 'M'), n('pin_stub', 'PIPp'), n('pin_stub', 'PIPn'), n('link1', 'L1'), n('pin_tongue', 'M1')]
DIST = [n('distal', 'D'), n('pin_stub', 'DIPp'), n('pin_stub', 'DIPn'), n('link2', 'L2'), n('pin_tongue', 'D1')]
P1 = [n('pin_cheek', 'P1')]
B0 = [n('pin_cheek', 'B0')]
HORN = [n('horn', 'S'), n('pin_horn', 'H')]
LINKS = [n('link1', 'L1'), n('link2', 'L2'), n('rod', 'R')]
PHAL = [n('proximal', 'P'), n('middle', 'M'), n('distal', 'D')]

STEPS = []
done = []
for name, new, view in (('step1_base', BASE, 'iso'), ('step2_dummy', DUMMY, 'iso'), ('step3_proximal', PROX, 'iso'),
                        ('step4_middle', MID, 'iso'), ('step5_distal', DIST, 'iso'), ('step6_p1-pin', P1, 'iso'),
                        ('step7_b0-pin', B0, 'iso'), ('step8_horn', HORN, 'iso')):
    STEPS.append((name, list(done), new, view, []))
    done += new
ALL = list(done)
STEPS += [('step9_done_back', ALL, [], 'back', []), ('step9_done_front', ALL, [], 'front', []),
          ('step10_curled', ALL, [], 'iso', [('HORN', 60)]), ('step10_curled_side', ALL, [], 'front', [('HORN', 98)])]


def shot(name, visible, colour, drive, view, dummy_in=True, see_through=()):
    allb = bodies(SC)
    hide = [b for b in allb if b not in visible]
    with tempfile.TemporaryDirectory() as td:
        s = os.path.join(td, 's.json')
        cm = []
        if dummy_in:
            cm += [{"command": "joint.delete", "params": {"joint": f"fix_{n('dummy', 'X')}"}},
                   {"command": "occurrence.move", "params": {"occurrence": g.A.occ('dummy', 'X'), "move_grounded": True,
                                                             "matrix": [[1, 0, 0, -60.0], [0, 1, 0, 0], [0, 0, 1, 0]]}}]
        cm += [{"command": "joint.drive", "params": {"joint": j, "value": v}} for j, v in drive]
        if hide:
            cm.append({"command": "browser.visibility", "params": {"visible": False, "items": hide}})
        json.dump(cm, open(s, 'w'))
        args = ['solidcraft-cli', 'snapshot', s, '--in', SC, '--out', f'{OUT}/{name}.png', '--view', view,
                '--no-grid', '--no-axes', '--width', '1100', '--height', '750']
        for b in colour:
            args += ['--body', f'{b}:color={NEW}']
        for b in see_through:
            args += ['--body', f'{b}:opacity=0.25']
        subprocess.run(args, check=True, stdout=subprocess.DEVNULL, cwd=f.ROOT)
    print(f'{OUT}/{name}.png')


# ---------------------------------------------------------------- named, zoomed step pictures (CLAUDE.md standard)
def steps_named():
    """(file, title, new [(key, inst, label)], pushes [(key, inst, axis)], yaw, pitch, bench).
    bench: only this step's parts are drawn (a sub-assembly made in the hand)."""
    MX, PX, MY, PY, MZ = [-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1]
    return [
        ('step1_base', '1. Base on the tester dovetail', [('base', 'F', 'base')], [], -140, 30, False),
        ('step2_dummy', '2. Dummy servo into the cradle, from +Y', [('dummy', 'X', 'dummy servo (stub first)')],
         [('dummy', 'X', MY)], -150, 25, False),
        ('step3a_proximal-bench', "3a. On the bench: rod on the proximal's lever (L pin)",
         [('proximal', 'P', 'proximal'), ('rod', 'R', 'push rod'), ('pin_tongue', 'L', 'L pin')],
         [('pin_tongue', 'L', MY)], 160, 15, True),
        ('step3b_proximal', '3b. Proximal into the base cheeks, 2 MCP stub pins',
         [('proximal', 'P', 'proximal (with rod, from 3a)'), ('rod', 'R', 'push rod (hangs down)'),
          ('pin_tongue', 'L', 'L pin (from 3a)'), ('pin_stub', 'MCPp', 'MCP stub pin, +Y side'),
          ('pin_stub', 'MCPn', 'MCP stub pin, -Y side')],
         [('proximal', 'P', MZ), ('pin_stub', 'MCPp', MY), ('pin_stub', 'MCPn', PY)], 95, 20, False),
        ('step4a_middle-bench', '4a. On the bench: PIP link on the middle (M1 pin)',
         [('middle', 'M', 'middle'), ('link1', 'L1', 'PIP link'), ('pin_tongue', 'M1', 'M1 pin')],
         [('pin_tongue', 'M1', MY)], 160, 15, True),
        ('step4b_middle', '4b. Middle into the proximal fork, 2 PIP stub pins',
         [('middle', 'M', 'middle (with PIP link, from 4a)'), ('link1', 'L1', 'PIP link (runs down inside)'),
          ('pin_tongue', 'M1', 'M1 pin (from 4a)'), ('pin_stub', 'PIPp', 'PIP stub pin, +Y side'),
          ('pin_stub', 'PIPn', 'PIP stub pin, -Y side')],
         [('middle', 'M', MZ), ('pin_stub', 'PIPp', MY), ('pin_stub', 'PIPn', PY)], 95, 20, False),
        ('step5a_distal-bench', '5a. On the bench: DIP link on the distal (D1 pin)',
         [('distal', 'D', 'distal'), ('link2', 'L2', 'DIP link'), ('pin_tongue', 'D1', 'D1 pin')],
         [('pin_tongue', 'D1', MY)], 160, 15, True),
        ('step5b_distal', '5b. Distal into the middle fork, 2 DIP stub pins',
         [('distal', 'D', 'distal (with DIP link, from 5a)'), ('link2', 'L2', 'DIP link (runs down inside)'),
          ('pin_tongue', 'D1', 'D1 pin (from 5a)'), ('pin_stub', 'DIPp', 'DIP stub pin, +Y side'),
          ('pin_stub', 'DIPn', 'DIP stub pin, -Y side')],
         [('distal', 'D', MZ), ('pin_stub', 'DIPp', MY), ('pin_stub', 'DIPn', PY)], 95, 20, False),
        ('step6_p1-pin', '6. P1 pin from +Y (proximal cheeks, DIP link)', [('pin_cheek', 'P1', 'P1 pin (long)')],
         [('pin_cheek', 'P1', MY)], 145, 20, False),
        ('step7_b0-pin', '7. B0 pin from +Y (base cheeks, PIP link)', [('pin_cheek', 'B0', 'B0 pin (long)')],
         [('pin_cheek', 'B0', MY)], 145, 20, False),
        ('step8_horn', '8. Horn onto the dummy stub from +Y, pad behind the base', [('horn', 'S', 'horn')],
         [('horn', 'S', MY)], -150, 25, False),
        ('step9_h-pin', '9. H pin from +Y through the rod into the horn', [('pin_horn', 'H', 'H pin (headed)')],
         [('pin_horn', 'H', MY)], -150, 20, False),
        ('step10_done', '10. Done: push the pad up and the finger curls', [], [], -140, 25, False),
    ]


def main_named():
    import math
    sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
    import build_guide_named as bn
    A = g.A
    allb = bn.bodies(SC)
    dummy_in = [{"command": "joint.delete", "params": {"joint": f"fix_{n('dummy', 'X')}"}},
                {"command": "occurrence.move", "params": {"occurrence": A.occ('dummy', 'X'), "move_grounded": True,
                                                          "matrix": [[1, 0, 0, -60.0], [0, 1, 0, 0], [0, 0, 1, 0]]}}]
    # bounding boxes with the dummy in its pocket (it is built parked 60 mm +X)
    dk = n('dummy', 'X')
    allb[dk] = {k: [v[0] - 60.0, v[1], v[2]] for k, v in allb[dk].items()}
    done, bench_nb = [], []
    for name, title, new, pushes, yaw, pitch, bench in steps_named():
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
        groups = {} if bench else bn.carried([b for b in nb if b in bench_nb], pu)   # bench sub-assembly goes in as one
        bn.render_step(SC, f"{OUT}/{name}.png", allb, title, placed, nb, labels, pu, camera, dummy_in, groups=groups)
        bench_nb = nb if bench else []
        if not bench:
            done += [b for b in nb if b not in done]


if __name__ == '__main__':
    only = sys.argv[1:]
    if only == ['named']:
        main_named()
        sys.exit(0)
    os.makedirs(os.path.join(f.ROOT, OUT), exist_ok=True)
    for name, prev, new, view, drv in STEPS:
        if not only or name in only:
            # a step that adds a link shows the phalanges see-through so the link inside can be seen
            st = [b for b in PHAL + BASE if b in prev + new] if any(b in LINKS for b in new) else []
            shot(name, prev + new, new, drv, view, dummy_in=(name != 'step1_base'), see_through=st)
    if not only or 'xray_links' in only:
        shot('xray_links', ALL, LINKS, [('HORN', 60)], 'front', see_through=PHAL + BASE)
    servo = [b for b in bodies(SC) if b.startswith('SJ-')]
    if not only or 'servo_stage' in only:
        shot('servo_stage', [b for b in ALL if b not in DUMMY] + servo, servo + HORN, [], 'iso', dummy_in=False)
