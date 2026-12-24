"""Step pictures of the v5c thumb build plan (README "Build plan"), the build-plan standard of build_guide_v5.py
(tools/build_guide_named.py: named, coloured parts, push arrows, axis inset, camera aimed at the step's parts), and the
part-size table.

    python3 articulated_finger/tools/build_guide_v5c.py [step ...]      (needs the built .sc: verify_v5c.py)

Order: v5b's (finger on the bench 1 .. 4b, frame 5 .. 8, together 9 .. 12) with v5c's own frame steps:
  5 frame + base (inserts in the base, base on the frame's +Y face, 3 M3 x 30 from -Y)   7 knobs instead of levers.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import build_guide_v5 as bg  # noqa: E402
import gen_v5c as gc  # noqa: E402

sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
MX, PX, MY, PY = bg.MX, bg.PX, bg.MY, bg.PY


def steps():
    out = []
    for s in bg.steps('b'):
        fn = s[0]
        if fn == 'step5_frame':
            s = ('step5_frame-base', '5. Base on the frame\'s +Y face (5 inserts in the base first), 3 M3 x 30 screws from -Y', 'G',
                 [('frame', 'G', 'frame (27 wide, no dovetail)'), ('base', 'B', 'base (3 + 2 heat-set inserts)')],
                 [('base', 'B', MY)], 145, 25)
        elif fn == 'step7_levers':
            s = ('step7_knobs', '7. Knobs onto the square ends from behind (press fit; the curl knob\'s sleeve goes over the drum)', 'G',
                 [('lever', 'V0', 'knob, low shaft (K0)'), ('lever', 'V1', 'knob, middle shaft (K1)'),
                  ('lever_curl', 'V2', 'curl knob with sleeve (top shaft)')],
                 [('lever', 'V0', MX), ('lever', 'V1', MX), ('lever_curl', 'V2', MX)], -60, 20)
        elif fn == 'step12_done':
            s = ('step12_done', '12. Done: low + middle knob same way = swing, opposite = spread; top knob = curl', 'A', [], [], -55, 25)
        out.append(s)
    return out


def main(only=()):
    import build_guide_named as bn
    A, _ = gc.build()
    sc = f"{A.vdir}/cad/{f.parts.fname(A.assy)}.sc"
    out = f"{A.vdir}/docs/build"
    os.makedirs(os.path.join(f.ROOT, out), exist_ok=True)
    allb = bn.bodies(sc)
    done = {'F': [], 'D': [], 'G': []}
    for fn, title, grp, new, pushes, yaw, pitch in steps():
        nb = [A.cname(k, i) for k, i, _ in new]
        assert not [b for b in nb if b not in allb], nb
        labels = {A.cname(k, i): f"{A.pn[k]} {f.parts.name(A.pn[k])}\n= {lab}" for k, i, lab in new}
        pu = [(A.cname(k, i), d) for k, i, d in pushes]
        prev = done['F'] + done['D'] + done['G'] if grp == 'A' else (done['F'] + done['D'] if grp == 'F' and fn.startswith('step4b') else done[grp])
        pts = [allb[b] for b in (nb or prev)]
        for b, d in pu:
            tail = bn.push_arrow(allb[b], d)
            pts.append({'min': tail, 'max': tail})
        bb = bn._union(pts)
        span = math.dist(bb['min'], bb['max'])
        target = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
        camera = bn.cam(target, yaw, pitch, max(90.0 if grp in 'FD' else 130.0, (2.4 if fn.startswith('step9') else 1.6) * span))
        placed = [b for b in prev if b not in nb]
        if not only or re.sub(r'^step', '', fn.split('_')[0]) in only:
            bn.render_step(sc, f"{out}/{fn}.png", allb, title, placed, nb, labels, pu, camera, (),
                           **bg.manual_extras(fn, nb, pu, done))
        tgt = 'G' if grp == 'A' else grp
        if grp == 'F' and fn.startswith('step4b'):
            done['F'] += done['D']
            done['D'] = []
        done[tgt] += [b for b in nb if b not in done[tgt] and b not in done['F']]
    for r in bg.sizes(A):
        print('|', ' | '.join(r), '|')


if __name__ == '__main__':
    main(sys.argv[1:])
