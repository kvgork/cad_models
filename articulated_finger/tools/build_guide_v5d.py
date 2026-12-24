"""Step pictures of the v5d build plan (README "Build plan"), the build-plan standard of build_guide_v5.py
(tools/build_guide_named.py: named, coloured parts, push arrows, axis inset, camera aimed at the step's parts), and the
part-size table.

    python3 articulated_finger/tools/build_guide_v5d.py [step ...]      (needs the built .sc: verify_v5d.py)

Order as v5b (finger on the bench 1 .. 4b, frame 5 .. 8, together 9 .. 12) with the bought hardware: rods made up first
(0), ball studs screwed in on the bench (2b lugs, 6 horns), dowels instead of printed pins, lever screws (7).
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import build_guide_v5 as bg  # noqa: E402
import gen_v5d as gd  # noqa: E402

sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
MX, PX, MY, PY, MZ = bg.MX, bg.PX, bg.MY, bg.PY, bg.MZ
LIB = {'dowel_3x4': 'LIB-0011', 'dowel_3x6': 'LIB-0012', 'dowel_3x8': 'LIB-0013', 'dowel_3x10': 'LIB-0014', 'dowel_3x16': 'LIB-0033',
       'dowel_2x8': 'LIB-0017', 'ball': 'LIB-0018', 'ball_cut': 'LIB-0019', 'rod0': 'LIB-0020', 'rod1': 'LIB-0021', 'rod2': 'LIB-0022',
       'nut': 'LIB-0023', 'screw': 'LIB-0024', 'washer': 'LIB-0025', 'pt': 'LIB-0029', 'washer_l': 'LIB-0030'}


def steps():
    """(file, title, group, new [(part key | LIB key, instance, label)], pushes [(key, instance, axis)], yaw, pitch).
    LIB keys name bought bodies '<LIB PN>_<name>_<instance>'."""
    txt = {0: 'M2 x 36.7 (long)', 1: 'M2 x 20.3 (short)', 2: 'M2 x 11.5 (curl)'}
    rod = lambda i, r, so, nuts: ([(r, 'R', f'threaded rod {txt[i]}')] + [(so, f'socket_{i}{c}', 'ball joint socket') for c in 'ab'] +   # noqa: E731
                                  [('nut', f'{i}{c}', 'lock nut') for c in nuts])
    return [
        ('step0_rods', '0. Bench: make up the three rods (sockets screwed on, length set on the gauge, nuts locked)', 'R',
         rod(0, 'rod0', 'ball', 'ab') + rod(1, 'rod1', 'ball', 'ab') + rod(2, 'rod2', 'ball_cut', 'a'), [], 150, 15),
        ('step1_crank-bench', '1. Bench: curl rod (lower socket on the E ball) + dorsal link between the crank plates', 'F',
         [('crank_n', 'C', 'crank plate UP2 (-Y side)'), ('crank_p', 'C', 'crank plate UP1 (+Y side)')] + rod(2, 'rod2', 'ball_cut', 'a') +
         [('ball', 'ball_E', 'ball on the E dowel'), ('link_dorsal', 'L1', 'dorsal link (on B)'),
          ('dowel_2x8', 'E', 'E dowel D2 x 8, cut from D2 x 12 (press both plates)'), ('dowel_3x8', 'B', 'B dowel D3 x 8 (press both plates)')],
         [('dowel_2x8', 'E', MY), ('dowel_3x8', 'B', MY)], 150, 20),
        ('step2_proximal-bench', '2. Bench: crank into the proximal, 2 Q dowels D3 x 4 pressed into the arms', 'F',
         [('proximal', 'P', 'proximal'), ('dowel_3x4', 'Q', 'Q dowel, +Y arm'), ('dowel_3x4', 'Qn', 'Q dowel, -Y arm')],
         [('dowel_3x4', 'Q', MY), ('dowel_3x4', 'Qn', PY)], 200, 20),
        ('step3_middle-bench', '3. Bench: middle into the proximal, 2 PIP dowels D3 x 6; curl ~40 deg, then the M1 dowel D3 x 10', 'F',
         [('middle', 'M', 'middle (ears to the back, +X)'), ('dowel_3x6', 'PIPp', 'PIP dowel, +Y side'),
          ('dowel_3x6', 'PIPn', 'PIP dowel, -Y side'), ('dowel_3x10', 'M1', 'M1 dowel (ears + dorsal link)')],
         [('middle', 'M', MZ), ('dowel_3x6', 'PIPp', MY), ('dowel_3x6', 'PIPn', PY), ('dowel_3x10', 'M1', MY)], 200, 20),
        ('step4a_distal-bench', '4a. Bench: DIP link on the distal (D1 dowel D3 x 10)', 'D',
         [('distal', 'D', 'distal'), ('link2', 'L2', 'DIP link'), ('dowel_3x10', 'D1', 'D1 dowel')],
         [('dowel_3x10', 'D1', MY)], 160, 15),
        ('step4b_distal', '4b. Bench: distal into the middle, 2 DIP dowels D3 x 6, then the P1 dowel D3 x 16', 'F',
         [('distal', 'D', 'distal (with DIP link, from 4a)'), ('link2', 'L2', 'DIP link (runs down inside)'),
          ('dowel_3x10', 'D1', 'D1 dowel (from 4a)'), ('dowel_3x6', 'DIPp', 'DIP dowel, +Y side'),
          ('dowel_3x6', 'DIPn', 'DIP dowel, -Y side'), ('dowel_3x16', 'P1', 'P1 dowel (long: cheeks + DIP link)')],
         [('distal', 'D', MZ), ('dowel_3x6', 'DIPp', MY), ('dowel_3x6', 'DIPn', PY), ('dowel_3x16', 'P1', MY)], 160, 20),
        ('step5_frame', '5. Frame onto the tester dovetail (slides along X)', 'G', [('frame', 'G', 'frame (v5b GRIP-0220)')], [], 125, 25),
        ('step6_shafts', '6. Three hand shafts into the bores from the front (past the brake shoes)', 'G',
         [(d, 'S', lab) for d, lab in zip(gd.v5.DRIVE, ('knuckle hand shaft, low (K0)', 'knuckle hand shaft, high (K1)', 'curl hand shaft (top)'))],
         [(d, 'S', PX) for d in gd.v5.DRIVE], 125, 20),
        ('step7_levers', '7. Levers onto the square ends from behind, PT 2.5 x 6 screw + large washer in each', 'G',
         [('lever', 'V0', 'lever of K0 (points +Y)'), ('lever', 'V1', 'lever of K1 (points -Y)'),
          ('lever_curl', 'V2', 'curl lever with hub sleeve (points up)')] +
         [x for v in ('V0', 'V1', 'V2') for x in (('washer_l', v, 'washer M2.5 large'), ('pt', v, 'PT screw 2.5 x 6'))],
         [('pt', 'V0', MX), ('pt', 'V1', MX), ('pt', 'V2', MX)], -60, 20),
        ('step8_fork', '8. Fork: journal into the sway bore from the front, cap pressed on from behind', 'G',
         [('fork', 'U', 'sway fork (X3 journal, stop lobes down)'), ('cap', 'U', 'journal cap (press fit)')],
         [('fork', 'U', PX), ('cap', 'U', MX)], -150, 30),
        ('step9_finger', '9. Finger between the fork cheeks, 2 MCP dowels D3 x 4 pressed into the cheeks (glue on the outer end)', 'A',
         [('proximal', 'P', 'finger (from 4b); curl rod hangs down'),
          ('dowel_3x4', 'p', 'MCP dowel, +Y cheek (0.25 proud)'), ('dowel_3x4', 'n', 'MCP dowel, -Y cheek (0.25 proud)')],
         [('dowel_3x4', 'p', MY), ('dowel_3x4', 'n', PY)], 160, 25),
        ('step10_lug-rods', '10. Knuckle rods on the lugs: top socket on its ball, M2 x 8 + washer through the ball into the tapped lug', 'A',
         rod(0, 'rod0', 'ball', 'ab') + rod(1, 'rod1', 'ball', 'ab') +
         [x for L in ('L0', 'L1') for x in (('ball', f'ball_{L}', f'ball, {"-Y" if L == "L0" else "+Y"} lug'), ('washer', L, 'M2 washer'),
                                             ('screw', L, 'M2 x 8 button screw (ball stud)'))],
         [('screw', 'L0', PY), ('screw', 'L1', MY)], 100, 15),
        ('step11_horn-balls', '11. Lower sockets on their balls, M2 x 8 through each ball into the shaft arm from the front: curl rod first', 'A',
         [x for k in ('K2', 'K0', 'K1') for x in (('ball', f'ball_{k}', f'ball, horn {k}'), ('screw', k, 'M2 x 8 button screw (ball stud)'))],
         [('screw', 'K0', PX), ('screw', 'K1', PX), ('screw', 'K2', PX)], 110, 10),
        ('step12_done', '12. Done: both side levers same way = flex, opposite = sway, top lever = curl', 'A', [], [], -55, 25),
    ]


# Authored sub-steps for the animated manual (record-only, tools/manuals.py): the build order inside a step, by the
# step name after 'step<n>_' (v5e / v5f reuse these steps under other numbers). From the README step texts.
def _rod(i, so, nuts):
    return [(f'rod{i}', 'R'), (so, f'socket_{i}a'), (so, f'socket_{i}b')] + [('nut', f'{i}{c}') for c in nuts]


SUBSTEPS = {
    'rods': [_rod(0, 'ball', 'ab'), _rod(1, 'ball', 'ab'), _rod(2, 'ball_cut', 'a')],
    'crank-bench': [[('crank_n', 'C')], _rod(2, 'ball_cut', 'a') + [('ball', 'ball_E')], [('link_dorsal', 'L1')],
                    [('crank_p', 'C')], [('dowel_2x8', 'E')], [('dowel_3x8', 'B')]],
    'levers': [[('lever', 'V0'), ('lever', 'V1')], [('lever_curl', 'V2')]] +
              [[('washer_l', v), ('pt', v)] for v in ('V0', 'V1', 'V2')],
    'lug-rods': [x for L, i in (('L0', 0), ('L1', 1)) for x in (_rod(i, 'ball', 'ab') + [('ball', f'ball_{L}')],
                                                               [('washer', L), ('screw', L)])],
    'horn-balls': [[('ball', f'ball_{k}'), ('screw', k)] for k in ('K2', 'K0', 'K1')],
}


def substeps(fn, body):
    """Authored sub-steps of step fn as body names ([] if none)."""
    return [[body(k, i) for k, i in g] for g in SUBSTEPS.get(fn.split('_', 1)[1], [])]


def main(only=()):
    import build_guide_named as bn
    A, _ = gd.build()
    sc = f"{A.vdir}/cad/{f.parts.fname(A.assy)}.sc"
    out = f"{A.vdir}/docs/build"
    os.makedirs(os.path.join(f.ROOT, out), exist_ok=True)
    allb = bn.bodies(sc)

    def body(k, i):
        if k in LIB:
            hits = [n for n in allb if n.startswith(LIB[k] + '_') and n.endswith('_' + i)]
            assert len(hits) == 1, (k, i, hits)
            return hits[0]
        return A.cname(k, i)

    def label(k, i, lab):
        if k in LIB:
            n = body(k, i)
            return f"{LIB[k]} {n.split('_')[1]}\n= {lab}"
        return f"{A.pn[k]} {f.parts.name(A.pn[k])}\n= {lab}"
    done = {'F': [], 'D': [], 'G': [], 'R': []}
    for fn, title, grp, new, pushes, yaw, pitch in steps():
        nb = [body(k, i) for k, i, _ in new]
        assert not [b for b in nb if b not in allb], nb
        labels = {body(k, i): label(k, i, lab) for k, i, lab in new}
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
        camera = bn.cam(target, yaw, pitch, max(90.0 if grp in 'FDR' else 130.0, (2.4 if fn.startswith('step9') else 1.6) * span))
        placed = [b for b in prev if b not in nb]
        if not only or re.sub(r'^step', '', fn.split('_')[0]) in only:
            fs = min(26, int(((bn.H - 90) / max(1, len(nb)) - 12) / 2.5))      # many bought parts: smaller legend so it fits
            bn.render_step(sc, f"{out}/{fn}.png", allb, title, placed, nb, labels, pu, camera, (), legend_font=fs,
                           **bg.manual_extras(fn, nb, pu, done, substeps(fn, body)))
        if grp == 'R':
            continue                                  # the rods join the finger in steps 1 / 10 / 11
        tgt = 'G' if grp == 'A' else grp
        if grp == 'F' and fn.startswith('step4b'):
            done['F'] += done['D']
            done['D'] = []
        done[tgt] += [b for b in nb if b not in done[tgt] and b not in done['F']]
    for r in bg.sizes(A):
        print('|', ' | '.join(r), '|')


if __name__ == '__main__':
    main(sys.argv[1:])
