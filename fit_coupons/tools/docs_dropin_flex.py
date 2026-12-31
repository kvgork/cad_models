"""Pictures for fit_coupons/v3e_finger-sway-dropin/README.md (from dropinflex.py's FE, the exported STLs and the built .sc).

    python3 fit_coupons/tools/docs_dropin_flex.py [--no-3d] [--dims] [--steps [1 2 3]]

docs/dropin_section.png    the v5e frame section (GRIP-0279, grey) with GRIP-0321's section at x 26.9 (black): R2D leaves
                           FE-deformed at +20 (red) and -20 (blue) with the turned + shifted fork, and GRIP-0280's XSC
                           strips (green, dashed) for comparison
docs/dropin_curves.png     torque and pivot shift over +-25 for R2D (PLA, PETG) and XSC (v5e)
docs/step1_fork.png, step2_screws.png, step3_rod.png   build / test steps (build_guide_named.render_step; `--steps`
                           renders only these, for tools/manuals.py)
docs/wide_section.png      GRIP-0323 (R1a) and GRIP-0324 (R2) on GRIP-0325 at x 26.9: at rest (STL sections) and at the
                           +-20 stops (v3d leaves FE-deformed, rigid parts turned + shifted, pads)
docs/step4_wide_fork.png, step5_wide_screws.png   build steps for the R1a / R2 set on GRIP-0325
docs/dropin_iso.png        the assembly (SolidCraft snapshot)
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
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'articulated_finger', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import dropinflex as dx  # noqa: E402
import wideflex as wf  # noqa: E402
import gen_dropin_flex as gen  # noqa: E402
import pivotflex as pf  # noqa: E402
import gen_v5_flex as gx  # noqa: E402
import flexsway_v5e as fe  # noqa: E402
import scan_mesh as sm  # noqa: E402
import parts  # noqa: E402
import build_guide_named as bg  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
DOCS = os.path.join(VD, 'docs')
SC = os.path.join(VD, 'cad', parts.fname(gen.ASSY) + '.sc')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemorySwapMax=0', '--']


def label(pn):
    return f"{pn} {parts.register()[pn]['Name']}"


def stl(pn):
    return os.path.join(VD, 'exports', parts.export(pn, gen.REV, 'stl'))


def poly(ax, p, **kw):
    q = np.array(list(p) + [p[0]])
    ax.plot(q[:, 0], q[:, 1], **kw)


def segs(ax, tri, x, **kw):
    S = fe.segments(tri, x + 1e-6)
    for y0, z0, y1, z1 in S:
        ax.plot([y0, y1], [z0, z1], **kw)


def section():
    fig, axs = plt.subplots(1, 3, figsize=(18, 7.2))
    frame = sm.read_stl(os.path.join(ROOT, 'articulated_finger', 'v5e_flex-sway', 'exports', 'GRIP-0279_frame-brick-flex-slot_X1.stl'))
    new = sm.read_stl(stl(gen.PN['fork']))
    M, rr = dx.curve()
    sh = dx.shift_fn(rr)
    for ax, phi in zip(axs, (0.0, 20.0, -20.0)):
        segs(ax, frame, dx.XC, color='0.55', lw=1.0)
        if phi == 0.0:
            segs(ax, new, dx.XC, color='k', lw=0.8)
            for k, (pg, pf_) in enumerate(dx.V['leaves']):
                ax.plot([pg[0], pf_[0]], [pg[1], pf_[1]], '--', color='tab:green', lw=1.2, label='GRIP-0280 XSC strips' if k == 0 else None)
        else:
            q = np.zeros(M.nq)
            s_ = 1 if phi > 0 else -1
            for a in np.arange(1.0, abs(phi) + 1e-9, 1.0):
                q, ok = M.solve(math.radians(s_ * a), (0.0, 0.0), q)
            col = 'tab:red' if phi > 0 else 'tab:blue'
            X = M.nodes(q, math.radians(phi))
            ux, uy, _ = M.body_motion(q, math.radians(phi), 'M')
            ax.plot(X[:, 0], X[:, 1], '.', color=col, ms=2.5, label='R2D leaf FE nodes')
            sh = (lambda ph, u=(ux, uy): u)
            for arm in dx.arm_polys():
                poly(ax, dx.fork_T(arm, phi, sh(phi)), color=col, lw=1.2)
            poly(ax, dx.fork_T(dx.fork_poly(), phi, sh(phi)), color=col, lw=0.8)
            poly(ax, dx.foot_poly(), color='k', lw=0.8)
        ax.set_aspect('equal')
        ax.set_xlim(-14, 14)
        ax.set_ylim(-15, 14)
        ax.grid(alpha=0.2)
        ax.set_xlabel('y (mm)')
        ax.set_ylabel('z from the sway axis (mm)')
        ax.set_title('at rest: GRIP-0321 section x 26.9 (black), GRIP-0279 (grey)' if phi == 0 else
                     f'{phi:+.0f} deg (stop): R2D FE-deformed, fork turned + shifted', fontsize=11)
        if phi == 0:
            ax.legend(loc='lower right', fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'dropin_section.png'), dpi=90)
    plt.close(fig)


def wide_section():
    import json
    W = json.load(open(wf.OUT))
    base = sm.read_stl(stl(gen.PN['base_w']))
    fig, axs = plt.subplots(2, 3, figsize=(18, 13))
    for row, (vid, k) in zip(axs, (('R1a', 'fork_r1a'), ('R2', 'fork_r2'))):
        new = sm.read_stl(stl(gen.PN[k]))
        dz = W[vid]['arm_dz']
        L = wf.extended_layout(vid, dz)
        M = pf.GFE(L, 'PLA', 16)
        for ax, phi in zip(row, (0.0, 20.0, -20.0)):
            segs(ax, base, dx.XC, color='0.55', lw=1.0)
            if phi == 0.0:
                segs(ax, new, dx.XC, color='k', lw=0.8)
                ttl = f"{gen.PN[k]} ({vid}) section x 26.9 (black), GRIP-0325 (grey)"
            else:
                q = np.zeros(M.nq)
                s_ = 1 if phi > 0 else -1
                for a in np.arange(1.0, abs(phi) + 1e-9, 1.0):
                    q, ok = M.solve(math.radians(s_ * a), (0.0, 0.0), q)
                col = 'tab:red' if phi > 0 else 'tab:blue'
                X = M.nodes(q, math.radians(phi))
                for ids in M.leafids:
                    ax.plot(X[ids, 0], X[ids, 1], color=col, lw=1.0)
                for b, polys in pf.body_polys(L, M, q, math.radians(phi)).items():
                    for pg in polys:
                        pg = np.vstack([pg, pg[:1]])
                        ax.plot(pg[:, 0], pg[:, 1], color='k' if b == 'F' else col, lw=0.6 if b == 'F' else 0.9)
                st = W[vid]['stop']
                ttl = f"{phi:+.0f} deg: {vid} FE-deformed, fork turned + shifted; first pad contact {abs(list(st.values())[0][0]):.2f} deg"
            ax.add_patch(plt.Circle((0, 0), wf.R_CLR, fill=False, color='C2', ls=':', lw=1.0))
            ax.set_aspect('equal')
            ax.set_xlim(-18, 18)
            ax.set_ylim(-15, 16)
            ax.grid(alpha=0.2)
            ax.set_xlabel('y (mm)')
            ax.set_ylabel('z from the sway axis (mm)')
            ax.set_title(ttl, fontsize=10)
    fig.suptitle(f"R1a / R2 with the v3d leaves on the base-only test base GRIP-0325 (green dotted: R {wf.R_CLR} kept free; "
                 "stop pads under the outer arms, outside R 12)")
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'wide_section.png'), dpi=80)
    plt.close(fig)


def curves():
    import json
    R = json.load(open(dx.OUT))
    c = np.array(R['r2d']['curve'], float)
    x = np.array(dx.xsc_curve(), float)
    petg = R['r2d']['PETG']['torque20'] / R['r2d']['PLA']['torque20']
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5))
    a1.plot(c[:, 0], np.abs(c[:, 3]), 'k-', label='R2D PLA')
    a1.plot(c[:, 0], np.abs(c[:, 3]) * petg, 'k--', label='R2D PETG')
    a1.plot(x[:, 0], np.abs(x[:, 3]), color='tab:green', label='XSC GRIP-0280 (v5e, PLA)')
    a1.axhline(dx.HOLD, color='tab:red', lw=0.8, label=f'v5e brake hold {dx.HOLD:.0f} N mm')
    a1.axvspan(20, 25, color='0.9')
    a1.axvspan(-25, -20, color='0.9')
    a1.set_xlabel('sway (deg)')
    a1.set_ylabel('|torque| (N mm)')
    a1.legend(fontsize=9)
    a1.grid(alpha=0.3)
    a2.plot(c[:, 0], np.hypot(c[:, 1], c[:, 2]), 'k-', label='R2D')
    a2.plot(x[:, 0], np.hypot(x[:, 1], x[:, 2]), color='tab:green', label='XSC')
    a2.axvspan(20, 25, color='0.9')
    a2.axvspan(-25, -20, color='0.9')
    a2.set_xlabel('sway (deg)')
    a2.set_ylabel('pivot shift (mm)')
    a2.legend(fontsize=9)
    a2.grid(alpha=0.3)
    fig.suptitle('R2D drop-in vs XSC: torque and pivot shift (FE, unloaded; grey = past the +-20 stops)')
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'dropin_curves.png'), dpi=90)
    plt.close(fig)


def _cyl_y(name, x, y0, z, length, d):
    cmd = {"command": "solid.cylinder", "params": {"diameter": f"{d} mm", "height": f"{length} mm", "base": [x, y0, z],
                                                   "axis": [0, 1, 0], "operation": "new", "body_name": name, "name": name}}
    r = d / 2
    return cmd, {'min': [x - r, y0, z - r], 'max': [x + r, y0 + length, z + r]}


def build_steps(only=None):
    allb = bg.bodies(SC)
    BS, FK = gen.fname('base'), gen.fname('fork')
    scr = sorted(b for b in allb if b.startswith('LIB-0028'))
    scw = [b for b in scr if '_W' in b]
    scf = [b for b in scr if '_W' not in b]
    act = {"command": "component.activate", "params": {"component": 0}}

    def moved(lb, b, d):
        bb = allb[b]
        lb[b] = {'min': [bb['min'][i] + d[i] for i in range(3)], 'max': [bb['max'][i] + d[i] for i in range(3)]}
        return {"command": "occurrence.move", "params": {"occurrence": f"{b}:1", "translate": list(d)}}
    steps = {}
    lb1 = dict(allb)
    d1 = [moved(lb1, FK, (0.0, 0.0, 22.0)), act]
    steps['1'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/step1_fork.png', lb1, 'Step 1: drop-in fork GRIP-0321 down into the test base (-Z), foot into the slot',
        [BS], [FK], {FK: label(gen.PN['fork']) + '\nfoot into the slot, flange against the back'},
        [(FK, [0, 0, -1])], bg.cam([18, 0, 62], 225, 25, 150), drive=d1)
    lb2 = dict(allb)
    d2 = [moved(lb2, s, (8.0, 0.0, 0.0)) for s in scf] + [act]
    steps['2'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/step2_screws.png', lb2, 'Step 2: 2 PT screws 2.5 x 8 through the flange into the base (-X)',
        [BS, FK], scf, {s: f'LIB-0028 PT 2.5 x 8 ({i + 1} of 2)' for i, s in enumerate(scf)},
        [(s, [-1, 0, 0]) for s in scf], bg.cam([30, 0, 52], -60, 20, 120), drive=d2)
    lb3 = dict(allb)
    c, lb3['ROD'] = _cyl_y('ROD', 0.0, gen.ROD['y0'] + 30.0, dx.ZM, gen.ROD['y1'] - gen.ROD['y0'], gen.ROD['d'])
    steps['3'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/step3_rod.png', lb3, 'Test 1: M3 rod (cut 44) through both MCP holes (-Y), 30 out on the side tested',
        [BS, FK] + scf, ['ROD'], {'ROD': 'M3 threaded rod, 44 long (LIB-0036 stock)\npointer end r 30, weight loop at r 24'},
        [('ROD', [0, -1, 0])], bg.cam([5, 5, 62], 160, 30, 170), drive=[act, c], helpers=('ROD',),
        hardware=[{'kind': 'rod', 'd': gen.ROD['d'], 'l': gen.ROD['y1'] - gen.ROD['y0'],
                   'at': [0.0, (gen.ROD['y0'] + gen.ROD['y1']) / 2, dx.ZM], 'axis': [0, -1, 0]}] if False else ())
    BW, F1, F2 = gen.fname('base_w'), gen.fname('fork_r1a'), gen.fname('fork_r2')
    lb4 = dict(allb)
    d4 = [moved(lb4, F1, (0.0, 0.0, 22.0)), act]
    steps['4'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/step4_wide_fork.png', lb4,
        'Step 4: R1a fork GRIP-0323 down into the second base GRIP-0325 (-Z); R2 GRIP-0324 waits beside it',
        [BW, F2], [F1], {F1: label(gen.PN['fork_r1a']) + '\nfoot into the slot, flange against the back'},
        [(F1, [0, 0, -1])], bg.cam([18, gen.SET_DY + 30, 62], 225, 25, 190), drive=d4)
    lb5 = dict(allb)
    d5 = [moved(lb5, s, (8.0, 0.0, 0.0)) for s in scw] + [act]
    steps['5'] = lambda: bg.render_step(
        SC, f'{gen.VDIR}/docs/step5_wide_screws.png', lb5, 'Step 5: 2 PT screws 2.5 x 8 through the wide flange into GRIP-0325 (-X)',
        [BW, F1, F2], scw, {s: f'LIB-0028 PT 2.5 x 8 ({i + 1} of 2, at y +-10.6)' for i, s in enumerate(scw)},
        [(s, [-1, 0, 0]) for s in scw], bg.cam([30, gen.SET_DY, 52], -60, 20, 130), drive=d5)
    for k, f in steps.items():
        if only is None or k in only:
            f()


def iso():
    out = os.path.join(DOCS, 'dropin_iso.png')
    r = subprocess.run(CAP + ['solidcraft-cli', 'snapshot', '--in', SC, '--out', out, '--view', 'iso', '--width', '1400',
                              '--height', '800', '--no-axes'], capture_output=True, text=True, cwd=ROOT)
    print('iso', r.returncode, r.stderr.strip()[-200:])


KEY = {'fork': "looks like GRIP-0280 from outside; label R2D on the top; 2 leaves crossing at the axis (an X) in the leaf zone",
       'base': "block with the frame's slot and pads, foot plate 71 wide, 2 wedge scales with ticks, label V3E",
       'fork_r1a': "wide arms (33 across) and a raised top with label R1A; a bow-tie with 4 short leaves round the axis",
       'fork_r2': "wide arms (33 across), label R2; 2 long leaves crossing at the axis (an X), a block under the foot",
       'base_w': "wider block (33) with a round clearing in the leaf zone, 2 pads outside it, foot plate 71 wide, label R12"}


def dims_table():
    rows = ['| PN | Name | Size x × y × z (mm, model axes) | How to tell it |', '|---|---|---|---|']
    reg = parts.register()
    for k, key in KEY.items():
        pn = gen.PN[k]
        p = sm.read_stl(stl(pn)).reshape(-1, 3)
        d = p.max(0) - p.min(0)
        rows.append(f"| {pn} | {reg[pn]['Name']} | {d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f} | {key} |")
    rp = os.path.join(VD, 'README.md')
    t = open(rp, encoding='utf-8').read()
    a, b = t.index('<!-- dims:start -->'), t.index('<!-- dims:end -->')
    t = t[:a] + '<!-- dims:start -->\n<!-- generated by fit_coupons/tools/docs_dropin_flex.py -->\n' + '\n'.join(rows) + '\n' + t[b:]
    open(rp, 'w', encoding='utf-8').write(t)


def main():
    os.makedirs(DOCS, exist_ok=True)
    section()
    wide_section()
    curves()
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
