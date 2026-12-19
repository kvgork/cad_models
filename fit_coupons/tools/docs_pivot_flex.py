"""Pictures for fit_coupons/v3c_rigid-pivot-flex/README.md (from the exported STLs, pivotflex.py's FE and the built .sc).

    python3 fit_coupons/tools/docs_pivot_flex.py [--no-3d] [--dims] [--steps [0 1a 1b 2]]

docs/pivot-flex_layouts.png    every coupon from the top: STL section at z 10 (black), FE-deformed leaves + moving bodies
                               at +25 (red) and -25 deg (blue); R3: section at z 5 and z 20.5
docs/pivot-flex_r3_side.png    R3 cut through the axis (plane x = 0): drum, hub bore, relief, yoke, pin, dowels
docs/r3_step0_ream.png, r3_step1a_dowels.png, r3_step1b_yoke.png, r3_step2_pin.png   R3 build steps (build_guide_named.render_step;
                               `--steps` renders only these, with no other side effects, for tools/manuals.py)
docs/pivot-flex_iso.png        the assembly (SolidCraft snapshot)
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
import pivotflex as pf  # noqa: E402
import gen_pivot_flex as gen  # noqa: E402
import verify_flex_hinges as vf  # noqa: E402

ROOT = pf.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402
import build_guide_named as bg  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
DOCS = os.path.join(VD, 'docs')
SC = os.path.join(VD, 'cad', parts.fname(gen.ASSY) + '.sc')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemorySwapMax=0', '--']
TITLE = {'R1a': 'R1a butterfly, t 0.5 / 0.45', 'R1b': 'R1b butterfly, t 0.55 / 0.5', 'R2': 'R2 cartwheel, t 0.6',
         'R4': 'R4 trapezoid four-bar, t 0.45'}


def stl(pn):
    return plates.read_stl(os.path.join(VD, 'exports', parts.export(pn, gen.REV, 'stl')))


def draw_segs(ax, segs, **kw):
    for a, b in segs:
        ax.plot([a[0], b[0]], [a[1], b[1]], **kw)


def fe_state(L, M, phi):
    q = np.zeros(M.nq)
    s = 1 if phi > 0 else -1
    for a in np.arange(1.0, abs(phi) + 1e-9, 1.0):
        q, ok = M.solve(math.radians(s * a), (0.0, 0.0), q)
        assert ok
    return q


def layouts():
    res = gen.results()['variants']
    fig, axs = plt.subplots(1, 5, figsize=(26, 7.5))
    for ax, vid in zip(axs, ('R1a', 'R1b', 'R2', 'R4')):
        draw_segs(ax, vf.section(stl(gen.PN[vid]), 10.0), color='k', lw=0.8)
        L = pf.layout(gen.cad_params(vid), True)
        M = pf.GFE(L, 'PLA', 16)
        for phi, c in ((pf.STOP, 'C3'), (-pf.STOP, 'C0')):
            q = fe_state(L, M, phi)
            X = M.nodes(q, math.radians(phi))
            for ids in M.leafids:
                ax.plot(X[ids, 0], X[ids, 1], color=c, lw=1.0)
            bp = pf.body_polys(L, M, q, math.radians(phi))
            for b, polys in bp.items():
                if b in ('F',):
                    continue
                for pg in polys:
                    if b == 'M' and len(pg) > 40:
                        continue
                    pg = np.vstack([pg, pg[:1]])
                    ax.plot(pg[:, 0], pg[:, 1], color=c, lw=0.6, alpha=0.7)
        ax.plot([0], [0], '+', color='C2', ms=14, mew=2)
        r = res[vid]
        ax.set_title(f"{gen.PN[vid]} {TITLE[vid]}\nT20 {r['PLA']['torque20']:.0f} N mm, strain20 {r['PLA']['strain20'] * 100:.2f} %, "
                     f"shift Fz14 {r['loaded']['Fz14']['shift_max']:.2f} mm\nblack: STL z 10; red +25, blue -25 deg (FE)", fontsize=9.5)
        ax.set_xlim(-24, 24)
        ax.set_ylim(-25, 21)
        ax.set_aspect('equal')
        ax.grid(alpha=0.2)
    ax = axs[4]
    draw_segs(ax, vf.section(stl(gen.PN['R3']), 5.0), color='k', lw=0.8)
    draw_segs(ax, vf.section(stl(gen.PN['R3_yoke']), fh.H + 5.0), color='C1', lw=1.0)
    ax.add_patch(plt.Circle((0, 0), gen.DP['pin_d'] / 2, color='C2', alpha=0.6))
    r = res['R3']
    ax.set_title(f"{gen.PN['R3']} + {gen.PN['R3_yoke']} R3 drum D1 + D3 pin\nT20 {r['PLA']['torque20']:.0f} N mm (+ friction), "
                 f"shift Fz14 {r['loaded']['Fz14']['shift_max']:.3f} mm (pin, analytic)\nblack: STL z 5; orange: yoke; green: pin",
                 fontsize=9.5)
    ax.set_xlim(-24, 24)
    ax.set_ylim(-25, 21)
    ax.set_aspect('equal')
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'pivot-flex_layouts.png'), dpi=85)
    plt.close(fig)


def r3_side():
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for pn, c in ((gen.PN['R3'], 'k'), (gen.PN['R3_yoke'], 'C1')):
        T = stl(pn)[:, :, [1, 2, 0]].copy()
        draw_segs(ax, vf.section(T, 0.0), color=c, lw=1.0)
    gm = pf.pin_geometry(gen.DP)
    r = gen.DP['pin_d'] / 2
    ax.add_patch(plt.Rectangle((-r, gm['pin_bot']), 2 * r, gen.DP['pin_len'], color='C2', alpha=0.5))
    for _, y in gen.DP['dowels']:
        ax.add_patch(plt.Rectangle((y - r, fh.H - gen.DOWEL_DEPTH), 2 * r, 2 * gen.DOWEL_DEPTH, color='C2', alpha=0.5))
    notes = [((gen.DP['dowels'][1][1], fh.H - gen.DOWEL_DEPTH), (-43, 8), 'yoke dowels D3 x 10 (LIB-0014)\n5 in the base, 5 in the yoke'),
             ((0, gm['pin_top']), (8, 36), f"pin D3 x {gen.DP['pin_len']:.0f} (LIB-0033), pressed in the yoke from the top"),
             ((0, gm['hub_top'] - 3), (14, 24), f"hub bore {gen.DP['bore_d']} printed, ream 3.0 H7: the pin turns here"),
             ((-6, fh.H + 0.2), (-40, 34), f"yoke {gen.PN['R3_yoke']} on the base top"),
             ((6, gm['hub_top']), (16, 30), f"relief: everything that turns {gen.DP['plate_drop']} under the yoke"),
             ((-8, 6), (-42, -4), 'drum leaves (v3b D1): the return spring')]
    for p, t, s in notes:
        ax.annotate(s, p, t, fontsize=10, arrowprops=dict(arrowstyle='->', color='C2'), color='C2')
    ax.axvline(0, color='C3', ls='--', lw=0.8)
    ax.set_aspect('equal')
    ax.set_xlim(-44, 50)
    ax.set_ylim(-6, 40)
    ax.set_xlabel('coupon Y (mm)')
    ax.set_ylabel('build Z (mm)')
    ax.set_title(f"R3 cut through the axis (plane x = 0): {gen.PN['R3']} (black), yoke {gen.PN['R3_yoke']} (orange), pin (green)",
                 fontsize=11.5)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'pivot-flex_r3_side.png'), dpi=100)
    plt.close(fig)


def label(pn):
    return f"{pn} {parts.register()[pn]['Name']}"


def _cyl(name, x, y, z0, length, d):
    """A helper body (steel pin / dowel / reamer) made by the step's drive commands, and its bbox."""
    cmd = {"command": "solid.cylinder", "params": {"diameter": f"{d} mm", "height": f"{length} mm",
                                                   "base": [round(x, 3), round(y, 3), round(z0, 3)], "axis": [0, 0, 1],
                                                   "operation": "new", "body_name": name, "name": name}}
    r = d / 2
    return cmd, {'min': [x - r, y - r, z0], 'max': [x + r, y + r, z0 + length]}


def build_steps(only=None):
    """R3 build steps 0, 1a, 1b, 2 (build_guide_named.render_step; no other side effects, so tools/manuals.py can
    record them). Helper bodies (reamer, dowels, pin) are created by each step's drive commands."""
    allb = bg.bodies(SC)
    real = set(allb)
    inset = bg.axis_inset
    # axis_inset hides every name it gets: give it only bodies of the .sc (the helpers exist only in the step's drive)
    bg.axis_inset = lambda sc, nm, camera, out: inset(sc, [n for n in nm if n in real], camera, out)
    names = {p.pn: p.body for _, p in gen.build_parts()}
    r3, yk = names[gen.PN['R3']], names[gen.PN['R3_yoke']]
    cx = gen.PLACE['R3'][0]
    gm = pf.pin_geometry(gen.DP)
    act = {"command": "component.activate", "params": {"component": 0}}
    dz_seat = fh.H - gen.DOWEL_DEPTH                     # dowel bottom when seated (5 in the base, 5 in the yoke)
    dl = 2 * gen.DOWEL_DEPTH                             # D3 x 10
    cam = bg.cam([cx, -8, 30], 200, 35, 170)

    def moved(lb, b, dz):
        bb = allb[b]
        lb[b] = {'min': [bb['min'][0], bb['min'][1], bb['min'][2] + dz], 'max': [bb['max'][0], bb['max'][1], bb['max'][2] + dz]}
        return {"command": "occurrence.move", "params": {"occurrence": f"{b}:1", "translate": [0.0, 0.0, dz]}}

    def dowels(lb, dz):
        cmds = []
        for i, (x, y) in enumerate(gen.DP['dowels']):
            c, bb = _cyl(f'DOWEL_{i + 1}', cx + x, y, dz_seat + dz, dl, gen.DP['pin_d'])
            cmds.append(c)
            lb[f'DOWEL_{i + 1}'] = bb
        return cmds
    dlab = {f'DOWEL_{i + 1}': f'LIB-0014 dowel D3 x 10 ({i + 1} of 2)' for i in range(2)}
    steps = {}
    # step 0: ream the hub bore (tool from the top, arm at 0)
    lb = dict(allb)
    c, lb['REAMER'] = _cyl('REAMER', cx, 0.0, gm['hub_top'] + 14.0, 40.0, 3.0)
    d0 = [act, c]
    steps['0'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/r3_step0_ream.png', lb, 'R3 step 0: ream the hub bore 3.0 H7 from the top (-Z), arm at 0 deg',
        [r3], ['REAMER'], {'REAMER': '3.0 H7 hand reamer (tool)\nthrough the hub bore, by hand, straight'},
        [('REAMER', [0, 0, -1])], cam, drive=d0)
    # step 1a: 2 dowels into the yoke's blind holes from below (+Z), on the bench (yoke drawn lifted, in its mounted turn)
    lb1 = dict(allb)
    up = 30.0
    d1a = [moved(lb1, yk, up), act] + dowels(lb1, up - 12.0)
    steps['1a'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/r3_step1a_dowels.png', lb1, 'R3 step 1a (bench): 2 dowels D3 x 10 into the yoke from below (+Z)',
        [], [yk, 'DOWEL_1', 'DOWEL_2'], {yk: label(gen.PN['R3_yoke']), **dlab},
        [('DOWEL_1', [0, 0, 1]), ('DOWEL_2', [0, 0, 1])], bg.cam([cx, -12, fh.H + up - 4], 200, 20, 130), drive=d1a)
    # step 1b: yoke + dowels down onto the base (-Z)
    lb2 = dict(allb)
    up = 16.0
    d1b = [moved(lb2, yk, up), act] + dowels(lb2, up)
    steps['1b'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/r3_step1b_yoke.png', lb2, 'R3 step 1b: yoke with its 2 dowels down onto the base (-Z)',
        [r3], [yk, 'DOWEL_1', 'DOWEL_2'], {yk: label(gen.PN['R3_yoke']), **dlab},
        [(yk, [0, 0, -1])], bg.cam([cx, -10, 30], -90, 12, 150), drive=d1b)   # from +X, low: the dowel ends show
    # step 2: the pin from the top through the yoke into the hub (-Z)
    lb3 = dict(allb)
    d2 = [act] + dowels(lb3, 0.0)
    c, lb3['PIN'] = _cyl('PIN', cx, 0.0, gm['pin_bot'] + 22.0, gen.DP['pin_len'], gen.DP['pin_d'])
    d2.append(c)
    steps['2'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/r3_step2_pin.png', lb3, f'R3 step 2: pin D3 x {gen.DP["pin_len"]:.0f} from the top through the yoke into the hub (-Z)',
        [r3, yk, 'DOWEL_1', 'DOWEL_2'], ['PIN'], {'PIN': f'LIB-0033 pin D3 x {gen.DP["pin_len"]:.0f}\npress in until {gen.DP["pin_sink"]} under the yoke top'},
        [('PIN', [0, 0, -1])], cam, drive=d2)
    try:
        for k, f in steps.items():
            if only is None or k in only:
                f()
    finally:
        bg.axis_inset = inset


def iso():
    out = os.path.join(DOCS, 'pivot-flex_iso.png')
    r = subprocess.run(CAP + ['solidcraft-cli', 'snapshot', '--in', SC, '--out', out, '--view', 'iso', '--width', '1600',
                              '--height', '800', '--no-axes'], capture_output=True, text=True, cwd=ROOT)
    print('iso', r.returncode, r.stderr.strip()[-200:])


def dims_table():
    P = gen.PN
    key = {P['R1a']: "label R1A; 8 leaves, butterfly body (bow tie) inside R 14.6",
           P['R1b']: "label R1B; as R1A, leaves thicker (0.55 / 0.5)",
           P['R2']: "label R2; 2 long leaves crossing at the axis",
           P['R3']: "label R3 on the arm; v3b D1 drum, 3 mm bore on the axis, 2 extra holes on the arm axis in the base (y -16.8 / -21.3)",
           P['R3_yoke']: "bar 9 wide, 10 thick, round end; pin hole + 2 blind dowel holes, label R3",
           P['R4']: "label R4; arm tongue to the axis + 2 leaves into the base"}
    rows = ['| PN | Name | Size x × y × z (mm, as printed) | How to tell it |', '|---|---|---|---|']
    reg = parts.register()
    for pn in sorted(key):
        p = stl(pn).reshape(-1, 3)
        d = p.max(0) - p.min(0)
        rows.append(f"| {pn} | {reg[pn]['Name']} | {d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f} | {key[pn]} |")
    rp = os.path.join(VD, 'README.md')
    t = open(rp, encoding='utf-8').read()
    a, b = t.index('<!-- dims:start -->'), t.index('<!-- dims:end -->')
    t = t[:a] + '<!-- dims:start -->\n<!-- generated by fit_coupons/tools/docs_pivot_flex.py -->\n' + '\n'.join(rows) + '\n' + t[b:]
    open(rp, 'w', encoding='utf-8').write(t)


def main():
    os.makedirs(DOCS, exist_ok=True)
    layouts()
    r3_side()
    dims_table()
    if '--no-3d' not in sys.argv:
        build_steps()
        iso()
    for f in sorted(os.listdir(DOCS)):
        print(os.path.join(gen.VDIR, 'docs', f))


if __name__ == '__main__':
    if '--dims' in sys.argv:
        dims_table()
    elif '--steps' in sys.argv:
        build_steps(sys.argv[sys.argv.index('--steps') + 1:] or None)
    else:
        main()
