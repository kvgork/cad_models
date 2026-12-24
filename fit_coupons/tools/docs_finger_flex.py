"""Pictures for fit_coupons/v3d_finger-size-flex/README.md (from the exported STLs, fingerflex.py's FE and the built .sc).

    python3 fit_coupons/tools/docs_finger_flex.py [--no-3d] [--dims] [--steps [1 2]]

docs/finger-flex_layouts.png   every coupon from the top: STL section at z 10 (black), FE-deformed leaves + moving bodies
                               at +25 (red) and -25 deg (blue), the v5e envelope R 12 (green); R3: section at z 5 + yoke
docs/finger-flex_vs_v3c.png    size: v3c R1a (58 x 77) and v3d R1a on one scale, with the R 12 envelope
docs/finger-flex_r3_side.png   R3 cut through the axis (plane x = 0): drum, hub bore, relief, yoke, pin, dowels
docs/r3_step1_yoke.png, r3_step2_pin.png   R3 build steps (build_guide_named.render_step; `--steps` renders only
                               these, with no other side effects, for tools/manuals.py)
docs/finger-flex_iso.png       the assembly (SolidCraft snapshot)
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
import fingerflex as ff  # noqa: E402
import gen_finger_flex as gen  # noqa: E402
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
         'XSC': 'XSC comb cross-spring (GRIP-0280), t 0.9'}


def stl(pn, vdir=None):
    return plates.read_stl(os.path.join(ROOT, vdir or gen.VDIR, 'exports', parts.export(pn, gen.REV, 'stl')))


def draw_segs(ax, segs, **kw):
    for a, b in segs:
        ax.plot([a[0], b[0]], [a[1], b[1]], **kw)


def fe_q(M, phi, nq):
    q = np.zeros(nq)
    s = 1 if phi > 0 else -1
    for a in np.arange(1.0, abs(phi) + 1e-9, 1.0):
        q, ok = M.solve(math.radians(s * a), (0.0, 0.0), q)
        assert ok
    return q


def frame(ax, title):
    ax.add_patch(plt.Circle((0, 0), ff.R_ENV, fill=False, color='C2', ls=':', lw=1.2))
    ax.plot([0], [0], '+', color='C2', ms=14, mew=2)
    ax.set_title(title, fontsize=9.5)
    ax.set_xlim(-25, 25)
    ax.set_ylim(-23, 36)
    ax.set_aspect('equal')
    ax.grid(alpha=0.2)


def layouts():
    res = gen.results()['variants']
    fig, axs = plt.subplots(1, 5, figsize=(26, 7.2))
    for ax, vid in zip(axs, ('R1a', 'R1b', 'R2', 'XSC')):
        draw_segs(ax, vf.section(stl(gen.PN[vid]), 10.0 if vid != 'XSC' else 2.0), color='k', lw=0.8)
        if vid == 'XSC':
            draw_segs(ax, vf.section(stl(gen.PN[vid]), 7.0), color='0.5', lw=0.8)
            _, Pm = ff.xsc_plane('PLA')
            base, arm = ff.xsc_faces(gen.pad_shift('XSC'))
            for phi, c in ((ff.STOP, 'C3'), (-ff.STOP, 'C0')):
                q = fe_q(Pm, phi, 2 + 3 * len(Pm.free))
                X = Pm.X + Pm.state(q, math.radians(phi))[:, :2]
                for i in range(len(Pm.ei)):
                    a, b = Pm.ei[i], Pm.ej[i]
                    ax.plot(X[[a, b], 0], X[[a, b], 1], color=c, lw=1.0)
                pg = pf.rotT(arm, phi, (q[0], q[1]))
                pg = np.vstack([pg, pg[:1]])
                ax.plot(pg[:, 0], pg[:, 1], color=c, lw=0.6, alpha=0.7)
            t = 'black: STL z 2 (strips 1), grey z 7 (strips 2)'
        else:
            L = gen.layout(vid)
            M = pf.GFE(L, 'PLA', 16)
            for phi, c in ((ff.STOP, 'C3'), (-ff.STOP, 'C0')):
                q = fe_q(M, phi, M.nq)
                X = M.nodes(q, math.radians(phi))
                for ids in M.leafids:
                    ax.plot(X[ids, 0], X[ids, 1], color=c, lw=1.0)
                for b, polys in pf.body_polys(L, M, q, math.radians(phi)).items():
                    if b == 'F':
                        continue
                    for pg in polys:
                        pg = np.vstack([pg, pg[:1]])
                        ax.plot(pg[:, 0], pg[:, 1], color=c, lw=0.6, alpha=0.7)
            t = 'black: STL z 10'
        r = res[vid]
        frame(ax, f"{gen.PN[vid]} {TITLE[vid]}\nT20 {r['PLA']['torque20']:.0f} N mm PLA / {r['PETG']['torque20']:.0f} PETG, strain20 "
                  f"{r['PLA']['strain20'] * 100:.2f} %, shift Fz14 {r['loaded']['Fz14']['shift_max']:.3f} mm\n{t}; red +25, blue -25 deg "
                  f"(FE); green R 12")
    ax = axs[4]
    draw_segs(ax, vf.section(stl(gen.PN['R3']), 5.0), color='k', lw=0.8)
    draw_segs(ax, vf.section(stl(gen.PN['R3_yoke']), ff.H + 5.0), color='C1', lw=1.0)
    ax.add_patch(plt.Circle((0, 0), gen.DP['pin_d'] / 2, color='C2', alpha=0.6))
    r = res['R3']
    frame(ax, f"{gen.PN['R3']} + {gen.PN['R3_yoke']} R3 drum D1 + D3 pin\nT20 {r['PLA']['torque20']:.0f} N mm PLA (+ friction), "
              f"shift Fz14 {r['loaded']['Fz14']['shift_max']:.3f} mm (pin, analytic)\nblack: STL z 5; orange: yoke; green: pin, R 12")
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'finger-flex_layouts.png'), dpi=85)
    plt.close(fig)


def vs_v3c():
    fig, ax = plt.subplots(figsize=(10, 9))
    T3 = stl('GRIP-0298', 'fit_coupons/v3c_rigid-pivot-flex')
    draw_segs(ax, vf.section(T3, 10.0), color='0.6', lw=0.8)
    draw_segs(ax, vf.section(T3, 2.0), color='0.6', lw=0.5)
    T = stl(gen.PN['R1a'])
    draw_segs(ax, vf.section(T, 10.0), color='k', lw=1.0)
    draw_segs(ax, vf.section(T, 2.0), color='k', lw=0.6)
    ax.add_patch(plt.Circle((0, 0), ff.R_ENV, fill=False, color='C2', lw=1.5))
    for (x0, x1), (y0, y1), c, s in (((-29, 29), (-24, 53), '0.5', 'v3c GRIP-0298 R1a: 58 x 77'),
                                     ((-23.5, 23.5), (-22, 35), 'C3', 'v3d GRIP-0307 R1a: 47 x 57')):
        ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color=c, ls='--', lw=1.0)
        ax.text(x0 + 0.5, y1 + 0.6, s, color=c, fontsize=11)
    ax.text(8.6, -9.5, 'v5e envelope R 12', color='C2', fontsize=11)
    ax.set_aspect('equal')
    ax.set_xlim(-31, 31)
    ax.set_ylim(-26, 57)
    ax.grid(alpha=0.2)
    ax.set_title('Same scale: v3c R1a (grey, flexure to R 18.1) and v3d R1a (black, flexure inside R 12)', fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'finger-flex_vs_v3c.png'), dpi=85)
    plt.close(fig)


def r3_side():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    for pn, c in ((gen.PN['R3'], 'k'), (gen.PN['R3_yoke'], 'C1')):
        T = stl(pn)[:, :, [1, 2, 0]].copy()
        draw_segs(ax, vf.section(T, 0.0), color=c, lw=1.0)
    gm = pf.pin_geometry(gen.DP)
    r = gen.DP['pin_d'] / 2
    ax.add_patch(plt.Rectangle((-r, gm['pin_bot']), 2 * r, gen.DP['pin_len'], color='C2', alpha=0.5))
    notes = [((0, gm['pin_top']), (8, 36), f"pin D3 x {gen.DP['pin_len']:.0f} (LIB-0033), pressed in the yoke from the top"),
             ((0, gm['hub_top'] - 3), (12, 26), f"hub bore {gen.DP['bore_d']} printed, ream 3.0 H7: the pin turns here"),
             ((-6, ff.H + 0.2), (-38, 34), f"yoke {gen.PN['R3_yoke']} on the base top (dowels at x +-3, y -17.5: not in this cut)"),
             ((6, gm['hub_top']), (14, 31.5), f"relief: everything that turns {gen.DP['plate_drop']} under the yoke"),
             ((-8, 6), (-38, -4), 'drum leaves (v3b D1, R 12): the return spring')]
    for p, t, s in notes:
        ax.annotate(s, p, t, fontsize=10, arrowprops=dict(arrowstyle='->', color='C2'), color='C2')
    ax.axvline(0, color='C3', ls='--', lw=0.8)
    ax.set_aspect('equal')
    ax.set_xlim(-40, 52)
    ax.set_ylim(-6, 40)
    ax.set_xlabel('coupon Y (mm)')
    ax.set_ylabel('build Z (mm)')
    ax.set_title(f"R3 cut through the axis (plane x = 0): {gen.PN['R3']} (black), yoke {gen.PN['R3_yoke']} (orange), pin (green)",
                 fontsize=11.5)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'finger-flex_r3_side.png'), dpi=100)
    plt.close(fig)


def label(pn):
    return f"{pn} {parts.register()[pn]['Name']}"


def _cyl(name, x, y, z0, length, d):
    cmd = {"command": "solid.cylinder", "params": {"diameter": f"{d} mm", "height": f"{length} mm",
                                                   "base": [round(x, 3), round(y, 3), round(z0, 3)], "axis": [0, 0, 1],
                                                   "operation": "new", "body_name": name, "name": name}}
    r = d / 2
    return cmd, {'min': [x - r, y - r, z0], 'max': [x + r, y + r, z0 + length]}


def build_steps(only=None):
    """R3 build steps 1 (yoke with its dowels onto the base) and 2 (pin); render_step only, no other side effects."""
    allb = bg.bodies(SC)
    names = {p.pn: p.body for _, p in gen.build_parts()}
    r3, yk = names[gen.PN['R3']], names[gen.PN['R3_yoke']]
    cx = gen.PLACE['R3'][0]
    gm = pf.pin_geometry(gen.DP)
    act = {"command": "component.activate", "params": {"component": 0}}
    dz_seat = ff.H - gen.DOWEL_DEPTH
    dl = 2 * gen.DOWEL_DEPTH
    dlab = {f'DOWEL_{i + 1}': f'LIB-0014 dowel D3 x 10 ({i + 1} of 2, pressed in step 0)' for i in range(2)}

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
    steps = {}
    lb1 = dict(allb)
    up = 16.0
    d1 = [moved(lb1, yk, up), act] + dowels(lb1, up)
    steps['1'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/r3_step1_yoke.png', lb1, 'R3 step 1: yoke with its 2 dowels down onto the base (-Z)',
        [r3], [yk, 'DOWEL_1', 'DOWEL_2'], {yk: label(gen.PN['R3_yoke']), **dlab},
        [(yk, [0, 0, -1])], bg.cam([cx, -10, 28], -40, 14, 135), drive=d1, helpers=('DOWEL_1', 'DOWEL_2'),
        groups={yk: ['DOWEL_1', 'DOWEL_2']})   # record-only: the dowels pressed in step 0 go down with the yoke
    lb2 = dict(allb)
    d2 = [act] + dowels(lb2, 0.0)
    c, lb2['PIN'] = _cyl('PIN', cx, 0.0, gm['pin_bot'] + 22.0, gen.DP['pin_len'], gen.DP['pin_d'])
    d2.append(c)
    steps['2'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/r3_step2_pin.png', lb2, f'R3 step 2: pin D3 x {gen.DP["pin_len"]:.0f} from the top through the yoke into the hub (-Z)',
        [r3, yk, 'DOWEL_1', 'DOWEL_2'], ['PIN'], {'PIN': f'LIB-0033 pin D3 x {gen.DP["pin_len"]:.0f}\npress in until {gen.DP["pin_sink"]} under the yoke top'},
        [('PIN', [0, 0, -1])], bg.cam([cx, -6, 28], 200, 35, 140), drive=d2, helpers=('DOWEL_1', 'DOWEL_2', 'PIN'))
    for k, f in steps.items():
        if only is None or k in only:
            f()


def iso():
    out = os.path.join(DOCS, 'finger-flex_iso.png')
    r = subprocess.run(CAP + ['solidcraft-cli', 'snapshot', '--in', SC, '--out', out, '--view', 'iso', '--width', '1600',
                              '--height', '700', '--no-axes'], capture_output=True, text=True, cwd=ROOT)
    print('iso', r.returncode, r.stderr.strip()[-200:])


KEY = {'R1a': "label R1A; 8 leaves, bow-tie body inside R 12",
       'R1b': "label R1B; as R1A, leaves thicker (0.55 / 0.5)",
       'R2': "label R2; 2 leaves crossing at the axis",
       'R3': "label R3 on the arm; drum (2 spiral leaves, ring R 12), 3 mm bore on the axis, 2 holes side by side in the base front (x +-3)",
       'R3_yoke': "bar 11.6 wide, 10 thick, round end; pin hole + 2 blind dowel holes, label R3",
       'XSC': "label XSC; 5 strips crossing in 2 directions at different heights"}


def dims_table():
    rows = ['| PN | Name | Size x × y × z (mm, as printed) | How to tell it |', '|---|---|---|---|']
    reg = parts.register()
    for vid, key in KEY.items():
        pn = gen.PN[vid]
        p = stl(pn).reshape(-1, 3)
        d = p.max(0) - p.min(0)
        rows.append(f"| {pn} | {reg[pn]['Name']} | {d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f} | {key} |")
    rp = os.path.join(VD, 'README.md')
    t = open(rp, encoding='utf-8').read()
    a, b = t.index('<!-- dims:start -->'), t.index('<!-- dims:end -->')
    t = t[:a] + '<!-- dims:start -->\n<!-- generated by fit_coupons/tools/docs_finger_flex.py -->\n' + '\n'.join(rows) + '\n' + t[b:]
    open(rp, 'w', encoding='utf-8').write(t)


def main():
    os.makedirs(DOCS, exist_ok=True)
    layouts()
    vs_v3c()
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
