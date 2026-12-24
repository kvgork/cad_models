"""Step pictures of the v5a / v5b build plans (README "Build plan"), the build-plan standard (tools/build_guide_named.py:
named, coloured parts, push arrows, axis inset, camera aimed at the step's parts), and the part-size table.

    python3 articulated_finger/tools/build_guide_v5.py a|b [step ...]      (needs the built .sc: verify_v5.py)

Order (CLAUDE.md: nothing loose waits for a pin; a/b = on the bench, then fit):
  finger on the bench   1 curl crank (plates, curl rod, dorsal link, E / B pins)   2 crank into the proximal (Q pins)
                        3 middle (PIP stubs, M1 pin)   4a DIP link on the distal   4b distal (DIP stubs, P1 pin)
  frame                 5 frame on the tester   6 servos (a) / hand shafts (b)   7 horns (a) / levers (b)
                        8 fork into the sway bore, cap from behind
  together              9 finger into the fork (MCP snap pins)   10 knuckle rods on the lugs   11 the three rods on the
                        horn pins   12 done
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402

sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
MX, PX, MY, PY, MZ = [-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1]


def steps(key):
    """(file, title, group, new [(part key, instance, label)], pushes [(part key, instance, axis)], yaw, pitch).
    group: 'F' finger on the bench, 'D' distal on the bench, 'G' frame, 'A' everything."""
    a = key == 'a'
    x2 = not a and v5.B_X2                   # v5b X2: curl lever GRIP-0236, glued MCP pins GRIP-0237
    cl = 'lever_curl' if x2 else 'lever'
    drive = 'horn' if a else 'hand shaft'
    dn = [('knuckle ' + drive + ', low (K0)'), ('knuckle ' + drive + ', high (K1)'), ('curl ' + drive + ' (top)')]
    s = [
        ('step1_crank-bench', '1. Bench: curl rod + dorsal link between the crank plates', 'F',
         [('crank_n', 'C', 'crank plate UP2 (-Y side)'), ('crank_p', 'C', 'crank plate UP1 (+Y side, B collar: X2)'),
          ('rod_curl', 'R', 'curl rod (eye bored across, on E)'), ('link_dorsal', 'L1', 'dorsal link (on B)'),
          ('pin_eb', 'E', 'E pin (rod)'), ('pin_eb', 'B', 'B pin (link)')],
         [('pin_eb', 'E', MY), ('pin_eb', 'B', MY)], 150, 20),
        ('step2_proximal-bench', '2. Bench: crank into the proximal, the long Q axle from +Y through the wall hole, arms and plates', 'F',
         [('proximal', 'P', 'proximal'), ('pin_q', 'Q', 'Q axle (GRIP-0225, through both arms + plates)')],
         [('pin_q', 'Q', MY)], 200, 20),
        ('step3_middle-bench', '3. Bench: middle into the proximal, 2 PIP stubs; curl it ~40 deg, then the M1 pin', 'F',
         [('middle', 'M', 'middle (ears to the back, +X)'), ('pin_stub', 'PIPp', 'PIP stub pin, +Y side'),
          ('pin_stub', 'PIPn', 'PIP stub pin, -Y side'), ('pin_tongue', 'M1', 'M1 pin (ears + dorsal link)')],
         [('middle', 'M', MZ), ('pin_stub', 'PIPp', MY), ('pin_stub', 'PIPn', PY), ('pin_tongue', 'M1', MY)], 200, 20),
        ('step4a_distal-bench', '4a. Bench: DIP link on the distal (D1 pin)', 'D',
         [('distal', 'D', 'distal'), ('link2', 'L2', 'DIP link'), ('pin_tongue', 'D1', 'D1 pin')],
         [('pin_tongue', 'D1', MY)], 160, 15),
        ('step4b_distal', '4b. Bench: distal into the middle, 2 DIP stubs, then the P1 pin', 'F',
         [('distal', 'D', 'distal (with DIP link, from 4a)'), ('link2', 'L2', 'DIP link (runs down inside)'),
          ('pin_tongue', 'D1', 'D1 pin (from 4a)'), ('pin_stub', 'DIPp', 'DIP stub pin, +Y side'),
          ('pin_stub', 'DIPn', 'DIP stub pin, -Y side'), ('pin_cheek', 'P1', 'P1 pin (long: cheeks + DIP link)')],
         [('distal', 'D', MZ), ('pin_stub', 'DIPp', MY), ('pin_stub', 'DIPn', PY), ('pin_cheek', 'P1', MY)], 160, 20),
        ('step5_frame', '5. Frame onto the tester dovetail (slides along X)', 'G', [('frame', 'G', 'frame')], [], 125, 25),
    ]
    if a:
        s += [('step6_servos', '6. Three SCS0009 into the pockets from the front, 2 tab screws each', 'G',
               [('SERVO', 0, 'SCS0009, low (knuckle K0)'), ('SERVO', 1, 'SCS0009, middle (knuckle K1)'),
                ('SERVO', 2, 'SCS0009, top (curl)')],
               [('SERVO', 0, PX), ('SERVO', 1, PX), ('SERVO', 2, PX)], 125, 20),
              ('step7_horns', '7. Horns onto the splines (arms as shown = finger straight), M2 screw each', 'G',
               [(d, 'S', dn[i]) for i, d in enumerate(v5.DRIVE)], [(d, 'S', PX) for d in v5.DRIVE], 110, 15)]
    else:
        s += [('step6_shafts', '6. Three hand shafts into the bores from the front (past the brake shoes)', 'G',
               [(d, 'S', dn[i]) for i, d in enumerate(v5.DRIVE)], [(d, 'S', PX) for d in v5.DRIVE], 125, 20),
              ('step7_levers', '7. Levers onto the square ends from behind (press fit; the curl lever\'s sleeve goes over the drum)', 'G',
               [('lever', 'V0', 'lever of K0 (points +Y)'), ('lever', 'V1', 'lever of K1 (points -Y)'),
                (cl, 'V2', 'curl lever with hub sleeve (points up)' if x2 else 'curl lever (points up)')],
               [('lever', 'V0', MX), ('lever', 'V1', MX), (cl, 'V2', MX)], -60, 20)]
    s += [
        ('step8_fork', '8. Fork: journal into the sway bore from the front, cap on from behind', 'G',
         [('fork', 'U', 'sway fork (stop lobes down)'), ('cap', 'U', 'journal cap (press fit)')],
         [('fork', 'U', PX), ('cap', 'U', MX)], -150, 30),
        ('step9_finger', '9. Gel CA in the two arm bores, finger between the fork cheeks, 2 MCP pins (GRIP-0237) pushed in at once' if x2 else
         '9. Finger between the fork cheeks, 2 MCP snap pins (GRIP-0226, click in)', 'A',
         [('proximal', 'P', 'finger (from 4b); curl rod hangs down'),
          ('pin_flex', 'p', 'MCP pin GRIP-0237, +Y side (head on the cheek; glued in the arm)' if x2 else 'MCP snap pin GRIP-0226, +Y side (head outside the cheek)'),
          ('pin_flex', 'n', 'MCP pin GRIP-0237, -Y side (glued in the arm)' if x2 else 'MCP snap pin GRIP-0226, -Y side')],
         [('pin_flex', 'p', MY), ('pin_flex', 'n', PY)], 160, 25),
        ('step10_lug-rods', '10. Knuckle rods on the lugs: headed lug pins from outside', 'A',
         [('rod_k0', 'R', 'knuckle rod, long (to K0, -Y lug)'), ('rod_k1', 'R', 'knuckle rod, short (to K1, +Y lug)'),
          ('pin_lug', 'L0', 'lug pin (headed), -Y side'), ('pin_lug', 'L1', 'lug pin (headed), +Y side')],
         [('pin_lug', 'L0', PY), ('pin_lug', 'L1', MY)], 100, 15),
        ('step11_horn-pins', f"11. Rod eyes onto the {drive}s: 3 headed K pins from the front, curl rod first", 'A',
         [('pin_k', 'K0', 'K pin (headed), low'), ('pin_k', 'K1', 'K pin (headed), middle'), ('pin_k', 'K2', 'K pin (headed), curl')],
         [('pin_k', 'K0', PX), ('pin_k', 'K1', PX), ('pin_k', 'K2', PX)], 110, 10),
        ('step12_done', '12. Done' + ('' if a else ': both side levers same way = flex, opposite = sway, top lever = curl'),
         'A', [], [], 125 if a else -55, 25),
    ]
    return s


def manual_extras(fn, nb, pu, done, subs=()):
    """Record-only render_step arguments for the animated manual (tools/manuals.py); the pictures do not use them.
    4b: the distal goes in with its DIP link and D1 pin from the 4a bench (move-with group). '<n>_finger': the whole
    finger from the bench is lowered (-Z) between the fork cheeks, so the proximal leads it (3D-only move, the picture
    has no arrow on it). subs: authored sub-steps [[body, ...], ...] (build order inside the step)."""
    import build_guide_named as bn
    ex = {}
    if fn.startswith('step4b'):
        ex['groups'] = bn.carried([b for b in nb if b in done['D']], pu)
    if re.fullmatch(r'step\d+_finger', fn):
        prox = nb[0]
        assert 'proximal' in prox, prox
        ex['moves'] = [(prox, MZ)]
        ex['groups'] = {prox: [b for b in done['F'] if b != prox]}
    if subs:
        ex['substeps'] = [list(g) for g in subs]
    return ex


def servo_groups(allb):
    """The vendor STEP's bodies per servo (insert 1 has no suffix, 2 and 3 end in ' (2)' / ' (3)' or a counter)."""
    sv = sorted(n for n in allb if n.startswith('SJ-'))
    zc = lambda n: (allb[n]['min'][2] + allb[n]['max'][2]) / 2            # noqa: E731
    out = []
    for i, s in enumerate(v5.M.S):                                       # by height: each servo's bodies sit at its z
        zs = v5.ZM + s['z']
        out.append([n for n in sv if abs(zc(n) - zs) < 8.0 and min(range(3), key=lambda k: abs(zc(n) - v5.ZM - v5.M.S[k]['z'])) == i])
    assert sum(len(o) for o in out) == len(sv) == 12, [len(o) for o in out]
    return out


def sizes(A):
    import numpy as np  # noqa: F401
    import plates
    rows = []
    for pn in sorted(set(A.pn[k] for k, _ in A.comps)):
        stl = os.path.join(f.ROOT, A.vdir, 'exports', f.parts.export(pn, A.rev(pn), 'stl'))
        t = plates.read_stl(stl).reshape(-1, 3)
        d = t.max(0) - t.min(0)
        rows.append((pn, f.parts.name(pn), f"{d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f}"))
    return rows


def main(key, only=()):
    import build_guide_named as bn
    A, _ = v5.build(key)
    sc = f"{A.vdir}/cad/{f.parts.fname(A.assy)}.sc"
    out = f"{A.vdir}/docs/build"
    os.makedirs(os.path.join(f.ROOT, out), exist_ok=True)
    allb = bn.bodies(sc)
    sg = servo_groups(allb) if key == 'a' else []
    vol = lambda n: math.prod(allb[n]['max'][i] - allb[n]['min'][i] for i in range(3))   # noqa: E731
    done = {'F': [], 'D': [], 'G': []}

    def name(k, i):
        return max(sg[i], key=vol) if k == 'SERVO' else A.cname(k, i)
    for fn, title, grp, new, pushes, yaw, pitch in steps(key):
        nb = [name(k, i) for k, i, _ in new]
        assert not [b for b in nb if b not in allb], nb
        labels = {name(k, i): (f"LIB-0010 Feetech SCS0009\n= {lab}" if k == 'SERVO' else f"{A.pn[k]} {f.parts.name(A.pn[k])}\n= {lab}")
                  for k, i, lab in new}
        extra = [b for k, i, _ in new if k == 'SERVO' for b in sg[i] if b != name(k, i)]
        pu = [(name(k, i), d) for k, i, d in pushes]
        prev = done['F'] + done['D'] + done['G'] if grp == 'A' else (done['F'] + done['D'] if grp == 'F' and fn.startswith('step4b') else done[grp])
        pts = [allb[b] for b in (nb or prev)]
        for b, d in pu:
            tail = bn.push_arrow(allb[b], d)
            pts.append({'min': tail, 'max': tail})
        bb = bn._union(pts)
        span = math.dist(bb['min'], bb['max'])
        target = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
        camera = bn.cam(target, yaw, pitch, max(90.0 if grp in 'FD' else 130.0, (2.4 if fn.startswith('step9') else 1.6) * span))
        placed = [b for b in prev if b not in nb] + extra
        ex = manual_extras(fn, nb, pu, done)
        for k, i, _ in new:
            if k == 'SERVO':                          # the servo's other bodies go in with its case
                ex.setdefault('groups', {})[name(k, i)] = [b for b in sg[i] if b != name(k, i)]
        if not only or re.sub(r'^step', '', fn.split('_')[0]) in only:
            bn.render_step(sc, f"{out}/{fn}.png", allb, title, placed, nb, labels, pu, camera, (), **ex)
        tgt = 'G' if grp == 'A' else grp
        if grp == 'F' and fn.startswith('step4b'):
            done['F'] += done['D']
            done['D'] = []
        done[tgt] += [b for b in nb + extra if b not in done[tgt] and b not in done['F']]
    for r in sizes(A):
        print('|', ' | '.join(r), '|')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
