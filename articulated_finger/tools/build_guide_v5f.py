"""Step pictures of the v5f build plan (README "Build plan"): build_guide_v5d's steps for the finger (0 .. 4b, the same
parts), then the servo base (5 frame + servos, 6 horns, 7 fork + cap) and the finger onto it (8 .. 11). Standard of
tools/build_guide_named.py (named, coloured parts, push arrows, axis inset, camera aimed at the step's parts).

    python3 articulated_finger/tools/build_guide_v5f.py [step ...]      (needs the built .sc: verify_v5f.py)
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import build_guide_v5 as bg  # noqa: E402
import build_guide_v5d as bd  # noqa: E402
import gen_v5f as gf  # noqa: E402

sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
MX, PX, MY, PY, MZ = bg.MX, bg.PX, bg.MY, bg.PY, bg.MZ
LIB = bd.LIB
SERVO_LAB = ('servo K0 (lower knuckle, ID 1)', 'servo K1 (upper knuckle, ID 2)', 'servo curl (top, ID 3)')
SUFFIX = ('', ' (2)', ' (3)')


def steps():
    old = {s[0]: s for s in bd.steps()}
    fin = [old[k] for k in ('step0_rods', 'step1_crank-bench', 'step2_proximal-bench', 'step3_middle-bench',
                            'step4a_distal-bench', 'step4b_distal')]
    ren = lambda s, fn, title: (fn, title) + tuple(s[2:])       # noqa: E731
    return fin + [
        ('step5_frame-servos', '5. Servo frame on the tester dovetail; three SCS0009 into their pockets from the front, 2 tab screws each', 'G',
         [('frame', 'G', 'servo frame (v5a GRIP-0216)')] + [('servo', str(i), SERVO_LAB[i]) for i in range(3)],
         [('servo', str(i), PX) for i in range(3)], 125, 25),
        ('step6_horns', '6. Servos centred: horns onto the splines, arms as shown, one M2 x 4 horn screw each (from the front)', 'G',
         [(d, 'S', lab) for d, lab in zip(gf.v5.DRIVE, ('knuckle horn, low (K0)', 'knuckle horn, high (K1, stud boss)', 'curl horn (top)'))],
         [(d, 'S', PX) for d in gf.v5.DRIVE], 125, 20),
        ('step7_fork', '7. Fork: journal into the sway bore from the front, cap pressed on from behind', 'G',
         [('fork', 'U', 'sway fork (journal, stop lobes down)'), ('cap', 'U', 'journal cap (press fit)')],
         [('fork', 'U', PX), ('cap', 'U', MX)], -150, 30),
        ren(old['step9_finger'], 'step8_finger', '8. Finger between the fork cheeks, 2 MCP dowels D3 x 4 pressed into the cheeks (glue on the outer end)'),
        ren(old['step10_lug-rods'], 'step9_lug-rods', '9. Knuckle rods on the lugs: top socket on its ball, M2 x 8 + washer through the ball into the tapped lug'),
        ren(old['step11_horn-balls'], 'step10_horn-balls', '10. Lower sockets on their balls, M2 x 8 through each ball into the horn arm from the front: curl rod first'),
        ('step11_done', '11. Done: servos K0 + K1 same way = flex, opposite = sway, curl servo = curl (inside the horn limits, README)', 'A', [], [], -55, 25),
    ]


def main(only=()):
    import build_guide_named as bn
    A, _ = gf.build()
    sc = f"{A.vdir}/cad/{f.parts.fname(A.assy)}.sc"
    out = f"{A.vdir}/docs/build"
    os.makedirs(os.path.join(f.ROOT, out), exist_ok=True)
    allb = bn.bodies(sc)

    def body(k, i):
        if k == 'servo':
            hits = [n for n in allb if n.startswith('SJ-WK00-0038-TOPCASE') and n.endswith(SUFFIX[int(i)]) and
                    (int(i) > 0 or not n.endswith(')'))]
            assert len(hits) == 1, (k, i, hits)
            return hits[0]
        if k in LIB:
            hits = [n for n in allb if n.startswith(LIB[k] + '_') and n.endswith('_' + i)]
            assert len(hits) == 1, (k, i, hits)
            return hits[0]
        return A.cname(k, i)

    def servo_all(i):
        return [n for n in allb if n.startswith('SJ-') and (n.endswith(SUFFIX[i]) if i else not n.endswith(')'))]

    def label(k, i, lab):
        if k == 'servo':
            return f"LIB-0010 servo-scs0009\n= {lab}"
        if k in LIB:
            n = body(k, i)
            return f"{LIB[k]} {n.split('_')[1]}\n= {lab}"
        return f"{A.pn[k]} {f.parts.name(A.pn[k])}\n= {lab}"
    done = {'F': [], 'D': [], 'G': [], 'R': []}
    for fn, title, grp, new, pushes, yaw, pitch in steps():
        nb = [body(k, i) for k, i, _ in new]
        assert not [b for b in nb if b not in allb], nb
        labels = {body(k, i): label(k, i, lab) for k, i, lab in new}
        extra = [b for k, i, _ in new if k == 'servo' for b in servo_all(int(i)) if b != body(k, i)]   # the servo's other bodies
        pu = [(body(k, i), d) for k, i, d in pushes]
        if grp == 'A':
            prev = done['F'] + done['D'] + done['G']
        elif grp == 'F' and fn.startswith('step4b'):
            prev = done['F'] + done['D']
        else:
            prev = done[grp]
        pts = [allb[b] for b in (nb or prev)]
        for b, d in pu:
            tail = bn.push_arrow(allb[b], d)
            pts.append({'min': tail, 'max': tail})
        bb = bn._union(pts)
        span = math.dist(bb['min'], bb['max'])
        target = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
        camera = bn.cam(target, yaw, pitch, max(90.0 if grp in 'FDR' else 130.0, (2.4 if fn.startswith('step8') else 1.6) * span))
        placed = [b for b in prev if b not in nb] + extra      # a servo's gear and case halves drawn grey with its labelled top case
        if not only or re.sub(r'^step', '', fn.split('_')[0]) in only:
            fs = min(26, int(((bn.H - 90) / max(1, len(nb)) - 12) / 2.5))
            bn.render_step(sc, f"{out}/{fn}.png", allb, title, placed, nb, labels, pu, camera, (), legend_font=fs)
        if grp == 'R':
            continue
        tgt = 'G' if grp == 'A' else grp
        if grp == 'F' and fn.startswith('step4b'):
            done['F'] += done['D']
            done['D'] = []
        done[tgt] += [b for b in nb + extra if b not in done[tgt] and b not in done['F']]
    for r in bg.sizes(A):
        print('|', ' | '.join(r), '|')


if __name__ == '__main__':
    main(sys.argv[1:])
