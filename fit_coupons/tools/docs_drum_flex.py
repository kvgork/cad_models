"""Pictures for fit_coupons/v3b_drum-flex/README.md (from the exported STLs, drumflex.py's outlines and the built .sc).

    python3 fit_coupons/tools/docs_drum_flex.py [--no-3d]

docs/drum-flex_overview.png     D1 from the top: STL sections at z 5 (leaves, ring, hub) and z 19.8 (plate, arm), features named
docs/drum-flex_leaves.png       every drum: STL section at z 5 (leaves), pivot cross; the FE-deformed leaves at +-25 deg
docs/drum-flex_side.png         D1 cut through the axis (x = 0 plane): leaves as upright walls, cone, plate, no bridge
docs/d2_step1_leaves.png        D2 build step 1: 2 leaves into the ring slots (-Z)           (build_guide_named.render_step)
docs/d2_step2_hub.png           D2 build step 2: arm part down over the leaves (-Z)
docs/d2_step3_jig.png           D2 build step 3: dowels in, jig over them (-Z) -> arm at 0 deg, pivot centred
docs/d3_step1_glue.png          D3 build step 1: glue in the 2 pockets, finger half down (-Z)
docs/d3_step2_jig.png           D3 build step 2: jig over the dowels while the glue sets
docs/drum-flex_iso.png          the assembly (SolidCraft snapshot)
"""
import math
import os
import subprocess
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexhinge as fh  # noqa: E402
import drumflex as df  # noqa: E402
import gen_drum_flex as gen  # noqa: E402
import verify_flex_hinges as vf  # noqa: E402

ROOT = df.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402
import build_guide_named as bg  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
DOCS = os.path.join(VD, 'docs')
SC = os.path.join(VD, 'cad', parts.fname(gen.ASSY) + '.sc')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemorySwapMax=0', '--']


def stl(pn):
    return plates.read_stl(os.path.join(VD, 'exports', parts.export(pn, gen.REV, 'stl')))


def draw_segs(ax, segs, **kw):
    for a, b in segs:
        ax.plot([a[0], b[0]], [a[1], b[1]], **kw)


def poly(ax, p, **kw):
    q = list(p) + [p[0]]
    ax.plot([x for x, _ in q], [y for _, y in q], **kw)


def overview():
    T = stl(df.PN['D1'])
    fig, ax = plt.subplots(figsize=(10, 12))
    draw_segs(ax, vf.section(T, 5.0), color='C0', lw=1.0)
    draw_segs(ax, vf.section(T, fh.H - 1.0), color='k', lw=0.8)
    notes = [((0, fh.R_LOAD), (14, 40), 'load slot (r 40), as v3'),
             ((-27, 49), (-30, 58), 'angle scale, as v3'),
             (fh.REF_A[0], (-34, 24), 'A1'), (fh.REF_A[1], (24, 24), 'A2'),
             (fh.REF_B[0], (-34, -16), 'B1'), (fh.REF_B[1], (24, -14), 'B2'),
             ((0, 0), (16, 4), 'pivot (x 0, y 0) = drum axis'),
             ((0, df.R_IN + 1), (16, 14), f'ring R {df.R_IN} .. {df.R_OUT} (base side)'),
             ((df.RH * 0.7, -df.RH * 0.7), (16, -6), f'hub post R {df.RH} (arm side)'),
             ((-6, 4), (-42, 4), '2 S-spiral leaves (blue: z 5 section)'),
             ((0, -21.2), (8, -30), "label 'D1 DRUM' (top face)"),
             ((0, -df.RP), (-42, -8), f'plate R {df.RP} over the drum (black: z 19.8)')]
    for p, t, s in notes:
        ax.annotate(s, p, t, fontsize=11, arrowprops=dict(arrowstyle='->', color='C2'), color='C2')
    ax.set_aspect('equal')
    ax.set_xlim(-45, 45)
    ax.set_ylim(-34, 62)
    ax.set_title(f"{df.PN['D1']} D1 from the top (blue: section z 5 through the leaves; black: z 19.8, plate + arm)", fontsize=12)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'drum-flex_overview.png'), dpi=110)
    plt.close(fig)


def deformed(v, t, phi):
    M = df.plane(v, 'PLA', t)
    q = np.zeros(M.nq)
    s = 1 if phi > 0 else -1
    for a in np.arange(1.0, abs(phi) + 1e-9, 1.0):
        q, ok = M.solve(math.radians(s * a), (0.0, 0.0), q)
    X = M.nodes(q, math.radians(phi))
    return [X[ids] for ids in M.leafids]


def leaves_sheet(with_fe=True):
    jobs = [('D1', df.PN['D1'], df.BY_ID['D1'], df.BY_ID['D1']['t']),
            ('D2 (t 0.8 leaves)', df.PN['D2_base'], df.BY_ID['D2'], 0.8),
            ('D3 base half', df.PN['D3_base'], df.BY_ID['D3'], df.BY_ID['D3']['t']),
            ('D4 clock', df.PN['D4'], df.BY_ID['D4'], df.BY_ID['D4']['t'])]
    fig, axs = plt.subplots(2, 4, figsize=(19, 10))
    for col, (nm, pn, v, t) in enumerate(jobs):
        ax = axs[0, col]
        draw_segs(ax, vf.section(stl(pn), 5.0), color='k', lw=0.9)
        if v['kind'] == 'slot':
            for pn2, c in ((df.PN['D2_hub'], 'C1'), (df.PN['D2_leaf08'], 'C0')):
                T2 = stl(pn2)
                draw_segs(ax, vf.section(T2, 5.0), color=c, lw=0.9)
                if pn2 == df.PN['D2_leaf08']:
                    T3 = T2.copy()
                    T3[:, :, :2] *= -1      # leaf k 1 = leaf k 0 turned 180 deg (point symmetric)
                    draw_segs(ax, vf.section(T3, 5.0), color=c, lw=0.9)
        if v['kind'] == 'glue':
            draw_segs(ax, vf.section(stl(df.PN['D3_hub']), 5.0), color='C1', lw=0.9)
        ax.plot([0], [0], '+', color='C3', ms=14, mew=2)
        ax.set_title(f"{nm} {pn}: STL section z 5\n(black base side, orange arm side, blue loose leaves)", fontsize=9.5)
        ax.set_xlim(-13.5, 13.5)
        ax.set_ylim(-13.5, 13.5)
        ax.set_aspect('equal')
        ax.grid(alpha=0.2)
        ax = axs[1, col]
        poly(ax, df.circle(df.R_IN, 180), color='0.4', lw=1)
        if with_fe:
            for phi, c in ((0.0, '0.6'), (df.STOP, 'C3'), (-df.STOP, 'C0')):
                if phi == 0.0:
                    for k in range(df.FAMILY[v['fam']]['N']):
                        p = df.leaf_path(v['fam'], k)
                        ax.plot(p[:, 0], p[:, 1], color=c, lw=1)
                    continue
                for xy in deformed(v, t, phi):
                    ax.plot(xy[:, 0], xy[:, 1], color=c, lw=1.2)
                poly(ax, df.circle(df.RH, 90) @ np.array([[math.cos(math.radians(phi)), -math.sin(math.radians(phi))],
                                                         [math.sin(math.radians(phi)), math.cos(math.radians(phi))]]).T, color=c, lw=0.8)
        ax.set_title(f"FE centre lines (PLA, t {t}): grey rest, red +{df.STOP:.0f} deg, blue -{df.STOP:.0f} deg", fontsize=9.5)
        ax.set_xlim(-13.5, 13.5)
        ax.set_ylim(-13.5, 13.5)
        ax.set_aspect('equal')
        ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'drum-flex_leaves.png'), dpi=95)
    plt.close(fig)


def side():
    """D1 cut along the plane x = 0 (STL section of the mesh turned so x -> z)."""
    T = stl(df.PN['D1'])[:, :, [1, 2, 0]].copy()      # (y, z, x): section at x = 0
    fig, ax = plt.subplots(figsize=(12, 6))
    draw_segs(ax, vf.section(T, 0.0), color='k', lw=1.0)
    ax.axvline(0, color='C3', ls='--', lw=1)
    ax.text(0.3, fh.H + 0.8, 'drum axis (build Z)', color='C3', fontsize=11)
    notes = [((-df.R_IN - 1, 8), (-30, 26), 'ring (base side)'),
             ((-(df.RH + df.R_IN) / 2, 6), (-26, -4), 'leaf walls: upright, every layer a full leaf section'),
             ((df.RH + 3, df.ZC + df.SL * 3 - 0.3), (14, 26), f'cone underside 55 deg ({df.SL} dz/dr): no support'),
             ((-df.RP + 1, fh.H - 1), (-40, 22), 'plate to the arm'),
             ((df.R_IN - 1, df.RING_TOP), (16, 16), f'leaf tops {df.GAP_Z} under the cone')]
    for p, t, s in notes:
        ax.annotate(s, p, t, fontsize=10.5, arrowprops=dict(arrowstyle='->', color='C2'), color='C2')
    ax.set_aspect('equal')
    ax.set_xlim(-42, 50)
    ax.set_ylim(-6, 28)
    ax.set_xlabel('coupon Y (mm)')
    ax.set_ylabel('build Z (mm)')
    ax.set_title(f"{df.PN['D1']} D1 cut through the axis (plane x = 0); bed at z 0", fontsize=12)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'drum-flex_side.png'), dpi=100)
    plt.close(fig)


def move(name, dz):
    return {"command": "occurrence.move", "params": {"occurrence": f"{name}:1", "translate": [0.0, 0.0, dz]}}


def label(pn, inst=''):
    return f"{pn} {parts.register()[pn]['Name']}{inst}"


def lifted(allb, moves):
    """allb with the bboxes of the bodies the drive commands move shifted the same way (render_step places the push
    arrows from these boxes)."""
    out = dict(allb)
    for c in moves:
        b = c['params']['occurrence'].rsplit(':', 1)[0]
        d = c['params']['translate']
        bb = allb[b]
        out[b] = {'min': [bb['min'][i] + d[i] for i in range(3)], 'max': [bb['max'][i] + d[i] for i in range(3)]}
    return out


def step(allb, png, title, placed, new, labels, pushes, camera, moves):
    bg.render_step(SC, png, lifted(allb, moves), title, placed, new, labels, pushes, camera, drive=moves)


def build_steps():
    allb = bg.bodies(SC)
    names = {p.pn + ('' if '_F' not in p.body else p.body[p.body.rfind('_F'):]): p.body for _, p, _, park in gen.build_parts()
             if not park}
    B = lambda key, inst='': names[df.PN[key] + inst]  # noqa: E731
    d2b, d2h, l1, l2, jig = B('D2_base'), B('D2_hub'), B('D2_leaf08'), B('D2_leaf08', '_F2'), B('JIG')
    d3b, d3h = B('D3_base'), B('D3_hub')
    cx = gen.PLACE['D2'][0]
    zdown = [0, 0, -1]
    lift = 22.0
    # cameras from +Y (yaw 180, above): the base block is then behind the drum, the low scale arc in front
    step(allb, f'{gen.VDIR}/docs/d2_step1_leaves.png', 'D2 step 1: slide the 2 leaves (t 0.8) into the ring slots (-Z)',
         [d2b], [l1, l2], {l1: label(df.PN['D2_leaf08'], ' (1)'), l2: label(df.PN['D2_leaf08'], ' (2), turned 180 deg')},
         [(l1, zdown), (l2, zdown)], bg.cam([cx, 0, 18], 165, 45, 130), [move(l1, lift), move(l2, lift)])
    step(allb, f'{gen.VDIR}/docs/d2_step2_hub.png', 'D2 step 2: lower the arm part (-Z), hub slots over the leaf tabs',
         [d2b, l1, l2], [d2h], {d2h: label(df.PN['D2_hub'])}, [(d2h, zdown)], bg.cam([cx, 5, 22], 200, 35, 190),
         [move(d2h, lift)])
    step(allb, f'{gen.VDIR}/docs/d2_step3_jig.png', 'D2 step 3: 4 dowels in A1 A2 B1 B2, jig on top (-Z): arm at 0 deg',
         [d2b, l1, l2, d2h], [jig], {jig: label(df.PN['JIG']) + '\n(over 4 LIB-0014 D3 x 10 dowels)'}, [(jig, zdown)],
         bg.cam([cx, 0, 22], 200, 40, 160), [move(jig, 12.0)])
    dx = gen.PLACE['D3'][0] - gen.PLACE['D2'][0]
    cx = gen.PLACE['D3'][0]
    step(allb, f'{gen.VDIR}/docs/d3_step1_glue.png', 'D3 step 1: lower the finger half (-Z): leaf B tab into the ring pocket',
         [d3b], [d3h], {d3h: label(df.PN['D3_hub'])}, [(d3h, zdown)], bg.cam([cx, 5, 22], 200, 35, 190), [move(d3h, lift)])
    step(allb, f'{gen.VDIR}/docs/d3_step2_jig.png', 'D3 step 2: jig over the 4 dowels, then CA into both pockets from below',
         [d3b, d3h], [jig], {jig: label(df.PN['JIG']) + '\n(moved over from D2)'}, [(jig, zdown)],
         bg.cam([cx, 0, 22], 200, 40, 160),
         [{"command": "occurrence.move", "params": {"occurrence": f"{jig}:1", "translate": [dx, 0.0, 12.0]}}])


def iso():
    out = os.path.join(DOCS, 'drum-flex_iso.png')
    r = subprocess.run(CAP + ['solidcraft-cli', 'snapshot', '--in', SC, '--out', out, '--view', 'iso', '--width', '1400',
                              '--height', '900', '--no-axes'], capture_output=True, text=True, cwd=ROOT)
    print('iso', r.returncode, r.stderr.strip()[-200:])


def dims_table():
    """Part-dimension table for the README (between <!-- dims:start/end -->): STL bbox in print orientation, key sizes
    from the generator."""
    P = df.PN
    key = {P['D1']: f"leaves t {df.BY_ID['D1']['t']}, ring R {df.R_OUT}, label D1 DRUM",
           P['D2_base']: f"ring with 2 slots {df.T_TAB + 2 * df.SLOT_C:.2f} wide, label D2 SLOT",
           P['D2_hub']: f"hub R {df.RH} with 2 slots open below, arm + cone, label D2 on the arm",
           P['D2_leaf06']: "leaf t 0.6, no notch", P['D2_leaf08']: "leaf t 0.8, 1 notch (ring tab)",
           P['D2_leaf10']: "leaf t 1.0, 2 notches (ring + hub tab)",
           P['D3_base']: f"ring + leaf A (tab at hub end), pocket {df.T_TAB + 2 * df.GLUE_C:.2f}, label D3 GLUE",
           P['D3_hub']: f"hub + leaf B (tab at ring end), arm + cone, label D3 on the arm",
           P['D4']: f"2 long spiral arms t {df.BY_ID['D4']['t']}, label D4 CLOCK",
           P["JIG"]: f"plate with 4 holes D{df.JIG_D} (over the D3 dowels) at x +-8, y 15 / -16.5, label JIG"}
    rows = ['| PN | Name | Size x × y × z (mm, as printed) | How to tell it |', '|---|---|---|---|']
    reg = parts.register()
    for pn in sorted(key):
        p = stl(pn).reshape(-1, 3)
        d = p.max(0) - p.min(0)
        rows.append(f"| {pn} | {reg[pn]['Name']} | {d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f} | {key[pn]} |")
    rp = os.path.join(VD, 'README.md')
    t = open(rp, encoding='utf-8').read()
    a, b = t.index('<!-- dims:start -->'), t.index('<!-- dims:end -->')
    t = t[:a] + '<!-- dims:start -->\n<!-- generated by fit_coupons/tools/docs_drum_flex.py -->\n' + '\n'.join(rows) + '\n' + t[b:]
    open(rp, 'w', encoding='utf-8').write(t)


def main():
    os.makedirs(DOCS, exist_ok=True)
    overview()
    side()
    leaves_sheet()
    dims_table()
    if '--no-3d' not in sys.argv:
        build_steps()
        iso()
    for f in sorted(os.listdir(DOCS)):
        print(os.path.join(gen.VDIR, 'docs', f))


if __name__ == '__main__':
    if '--dims' in sys.argv:
        dims_table()
    else:
        main()
