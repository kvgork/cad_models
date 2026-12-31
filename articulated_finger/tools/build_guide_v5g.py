"""Step pictures of the v5g build plan (README "Build plan"), the build-plan standard (tools/build_guide_named.py: named,
coloured parts, push arrows, axis inset, camera aimed at the step's parts), and the part-size table of the kit.

    python3 articulated_finger/tools/build_guide_v5g.py [step ...]      (needs the built kit .sc)

The finger on the bench is v5d's order (build_guide_v5d steps 0 .. 4b, the slim parts by v5g's part numbers), then the
pads slide in (5), the base is the one already built (6: v5d manual base drawn; the v5f servo base takes the finger the
same way, v5f README), the finger goes on as in v5d (7 .. 10), and a pad swap (11).
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v5g as gg  # noqa: E402   (FIRST)
import finger_common as f  # noqa: E402
import build_guide_v5 as bg  # noqa: E402
import build_guide_v5d as bd  # noqa: E402

sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
MX, PX, MY, PY, MZ = bg.MX, bg.PX, bg.MY, bg.PY, bg.MZ
LIB = bd.LIB
MOUNTED = [(gg.pad_key(gg.MOUNTED, ph), gg.pad_inst(gg.MOUNTED, ph), lab) for ph, lab in
           (('proximal', 'lattice pad, proximal (2 tongues)'), ('middle', 'lattice pad, middle'), ('distal', 'lattice pad, distal tip'))]

NAMES = {'S5': 'S5 pillow fin-ray', 'S6': 'S6 hollow pillow', 'S7': 'S7 pillow crown 2'}
PARKED = [(gg.pad_key(t[0], ph), gg.pad_inst(t[0], ph), f"{NAMES[t[0]]}, {ph}") for t in gg.PAD_SETS if t[0] != gg.MOUNTED
          for ph in ('proximal', 'middle', 'distal')]


def steps():
    old = {s[0]: s for s in bd.steps()}
    fin = [old[k] for k in ('step0_rods', 'step1_crank-bench', 'step2_proximal-bench', 'step3_middle-bench',
                            'step4a_distal-bench', 'step4b_distal')]
    ren = lambda s, fn, title: (fn, title) + tuple(s[2:])       # noqa: E731
    return fin + [
        ('step5_pads', '5. Bench: slide each pad in from the +Y side along its dovetail until the snap bump clicks into its dimple', 'F',
         MOUNTED, [(k, i, MY) for k, i, _ in MOUNTED], 200, 15),
        ('step5b_other-sets', '5b. The other three pad sets: S5 pillow fin-ray, S6 hollow pillow, S7 pillow crown 2 (each set in its own bag)', 'R',
         PARKED, [], 150, 35),
        ('step6_base', '6. Your base, already built (v5d manual base shown; v5f servo base: the same)', 'G',
         [('frame', 'G', 'frame GRIP-0220 (v5d kit, not in this kit)')] +
         [(d, 'S', lab) for d, lab in zip(gg.v5.DRIVE, ('knuckle hand shaft, low (v5d kit)', 'knuckle hand shaft, high (v5d kit)',
                                                       'curl hand shaft (v5d kit)'))] +
         [('lever', 'V0', 'lever K0 (v5d kit)'), ('lever', 'V1', 'lever K1 (v5d kit)'), ('lever_curl', 'V2', 'curl lever (v5d kit)')],
         [], 125, 25),
        ren(old['step8_fork'], 'step7_fork', '7. Fork: journal into the sway bore from the front, cap pressed on from behind'),
        ren(old['step9_finger'], 'step8_finger', '8. Finger (with pads) between the fork cheeks, 2 MCP dowels D3 x 4 pressed into the cheeks (glue on the outer end)'),
        ren(old['step10_lug-rods'], 'step9_lug-rods', '9. Knuckle rods on the lugs: top socket on its ball, M2 x 8 + washer through the ball into the tapped lug'),
        ren(old['step11_horn-balls'], 'step10_horn-balls', '10. Lower sockets on their balls, M2 x 8 through each ball into the shaft arm / horn from the front: curl rod first'),
        ('step11_swap-pads', '11. Swap a pad: push it out to +Y, slide the other design in from +Y until it clicks', 'A',
         MOUNTED, [(k, i, PY) for k, i, _ in MOUNTED], 160, 15),
    ]


def sizes(A):
    import plates
    rows = []
    for pn in sorted({A.pn[k] for k, _ in A.comps if k not in gg.BASE_REF}):
        stl = os.path.join(f.ROOT, A.vdir, 'exports', f.parts.export(pn, f.REV(pn), 'stl'))
        t = plates.read_stl(stl).reshape(-1, 3)
        d = t.max(0) - t.min(0)
        rows.append((pn, f.parts.name(pn), f"{d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f}"))
    return rows


def main(only=()):
    import build_guide_named as bn
    A, _ = gg.build(False)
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
        camera = bn.cam(target, yaw, pitch, max(90.0 if grp in 'FDR' else 130.0, (2.4 if fn.startswith('step8') else 1.6) * span))
        placed = [b for b in prev if b not in nb]
        if fn.startswith('step11'):
            placed = prev                              # the pads are already in: drawn in colour with the out arrow
        if not only or re.sub(r'^step', '', fn.split('_')[0]) in only:
            fs = min(26, int(((bn.H - 90) / max(1, len(nb)) - 12) / 2.5))
            bn.render_step(sc, f"{out}/{fn}.png", allb, title, [b for b in placed if b not in nb], nb, labels, pu, camera, (),
                           legend_font=fs, **bg.manual_extras(fn, nb, pu, done, bd.substeps(fn, body)))
        if grp == 'R':
            continue
        tgt = 'G' if grp == 'A' else grp
        if grp == 'F' and fn.startswith('step4b'):
            done['F'] += done['D']
            done['D'] = []
        done[tgt] += [b for b in nb if b not in done[tgt] and b not in done['F']]
    for r in sizes(A):
        print('|', ' | '.join(r), '|')


if __name__ == '__main__':
    main(sys.argv[1:])
