"""Pictures and the parts table for fit_coupons/v4_strength-coupons/README.md (GRIP-9039).

    python3 fit_coupons/tools/docs_strength_coupons.py [--no-3d] [--steps [1 2 3]]

docs/build/step1_sf_clamp.png    S-F test pose: clamp block in the vise, flipped (label down), strip level
docs/build/step2_cup.png         cup hung from the S-F hook hole on a thread (the reading pose)
docs/build/step3_sz_clamp.png    S-Z test pose: printed upright, tested with the stub horizontal, vise on the block sides
    (build_guide_named.render_step; `--steps` renders only these, with no other side effects, for tools/manuals.py)
docs/hook_in_v3d_slot.png        the v3d load slot (STL section of every v3d coupon at the slot's mid-plane y 24) with the
                                 GRIP-0319 hook drawn in it: 0.3 play on every side
docs/strength-coupons_iso.png    the assembly (SolidCraft snapshot)
README dims table                between <!-- dims:start --> / <!-- dims:end -->
"""
import os
import subprocess
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import strengthcoupons as sc  # noqa: E402
import gen_strength_coupons as gen  # noqa: E402
import verify_flex_hinges as vf  # noqa: E402

ROOT = sc.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402
import build_guide_named as bg  # noqa: E402

VD = os.path.join(ROOT, sc.VDIR)
DOCS = os.path.join(VD, 'docs')
BUILD = os.path.join(DOCS, 'build')
SC = os.path.join(VD, 'cad', parts.fname(sc.ASSY) + '.sc')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemorySwapMax=0', '--']
ACT = {"command": "component.activate", "params": {"component": 0}}


def stl(pn, vdir=None):
    return plates.read_stl(os.path.join(ROOT, vdir or sc.VDIR, 'exports', parts.export(pn, sc.REV, 'stl')))


def label(pn):
    return f"{pn} {parts.register()[pn]['Name']}"


def _box(name, x, y, z):
    cmd = {"command": "solid.box", "params": {"length": f"{x[1] - x[0]} mm", "width": f"{y[1] - y[0]} mm",
                                              "height": f"{z[1] - z[0]} mm",
                                              "center": [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2],
                                              "operation": "new", "body_name": name, "name": name}}
    return cmd, {'min': [x[0], y[0], z[0]], 'max': [x[1], y[1], z[1]]}


def _rot(body, axis, deg, origin):
    return {"command": "occurrence.move", "params": {"occurrence": f"{body}:1", "axis": axis, "angle": f"{deg} deg",
                                                     "origin": origin, "move_grounded": True}}


def build_steps(only=None):
    allb = bg.bodies(SC)
    names = {cid: p.body for cid, p, first in gen.build_parts() if first}
    sf, sz, cup = names['S-F'], names['S-Z'], names['cup']
    c = sc.STRIPS
    bl = c['S-F']['block']
    zt = bl['z'][1]
    # S-F flipped 180 deg about X through (0, 0, zt / 2): z -> zt - z, y -> -y
    lb = dict(allb)
    fin_z = sc.SF_FIN['z'][1]
    lb[sf] = {'min': [bl['x'][0], -bl['y'][1], zt - fin_z], 'max': [sc.SF_FIN['x'][1], -sc.SF_FIN['y'][0], zt]}
    jaw_x = (bl['x'][0] - 16.0, bl['x'][1])
    jt, bt = _box('JAW_TOP', jaw_x, (bl['y'][0] - 6, bl['y'][1] + 6), (zt, zt + 12))
    jb, bb = _box('JAW_BOTTOM', jaw_x, (bl['y'][0] - 6, bl['y'][1] + 6), (-12.0, 0.0))
    lb['JAW_TOP'], lb['JAW_BOTTOM'] = bt, bb
    flip = [_rot(sf, [1, 0, 0], 180, [0, 0, zt / 2]), ACT, jt, jb]
    jaws = {'JAW_TOP': 'vise jaw (or a clamp on a table edge)', 'JAW_BOTTOM': 'vise jaw: grips the whole block, up to the strip root'}
    steps = {}
    steps['1'] = lambda: bg.render_step(
        SC, f'{sc.VDIR}/docs/build/step1_sf_clamp.png', lb, 'Test pose S-F: block in the vise, label side DOWN, strip level',
        [], [sf, 'JAW_TOP', 'JAW_BOTTOM'], {sf: label(sc.PN['S-F']) + '\nflipped: the tick fin stands behind the strip,\nits ticks run down from the strip\'s lower face', **jaws},
        [('JAW_TOP', [0, 0, -1])], bg.cam([32, 0, 0], -30, 16, 190), drive=flip, helpers=('JAW_TOP', 'JAW_BOTTOM'))
    # cup under the hook (x a, y 0), 25 mm of thread
    a = c['S-F']['a']
    t = c['S-F']['t']
    top = zt - t - 25.0
    h = sc.CUP['h']
    dx, dz = a - gen.PLACE['cup'][0], top - h
    lb2 = dict(lb)
    cb = allb[cup]
    lb2[cup] = {'min': [cb['min'][0] + dx, cb['min'][1], cb['min'][2] + dz], 'max': [cb['max'][0] + dx, cb['max'][1], cb['max'][2] + dz]}
    thr = {"command": "solid.cylinder", "params": {"diameter": "0.8 mm", "height": f"{zt - (top - sc.CUP['bail_below'])} mm",
                                                   "base": [a, 0.0, top - sc.CUP['bail_below']], "axis": "Z", "operation": "new",
                                                   "body_name": "THREAD", "name": "THREAD"}}
    lb2['THREAD'] = {'min': [a - 0.4, -0.4, top - sc.CUP['bail_below']], 'max': [a + 0.4, 0.4, zt]}
    d2 = flip + [{"command": "occurrence.move", "params": {"occurrence": f"{cup}:1", "translate": [dx, 0.0, dz]}}, ACT, thr]
    steps['2'] = lambda: bg.render_step(
        SC, f'{sc.VDIR}/docs/build/step2_cup.png', lb2, 'Hang the cup: thread through the hook hole and both cup bail holes',
        [sf, 'JAW_TOP', 'JAW_BOTTOM'], [cup, 'THREAD'],
        {cup: label(sc.PN['cup']) + '\nweigh it empty (cup_g)', 'THREAD': 'thread loop, ~25 mm, knot on top of the strip'},
        [(cup, [0, 0, -1])], bg.cam([45, 0, -20], -30, 12, 240), drive=d2, helpers=('JAW_TOP', 'JAW_BOTTOM', 'THREAD'))
    # S-Z: rotate -90 deg about Y through its block origin: stub points -X, ticks below it
    ox = gen.PLACE['S-Z'][0]
    zb = c['S-Z']['block']
    lb3 = dict(allb)
    top_z = zb['z'][1] + c['S-Z']['a'] + sc.SZ_TOP
    lb3[sz] = {'min': [ox - top_z, zb['y'][0], zb['x'][0]], 'max': [ox, zb['y'][1], zb['x'][1]]}
    ja, ba = _box('JAW_A', (ox - zb['z'][1], ox), (zb['y'][1], zb['y'][1] + 12), (zb['x'][0] - 6, zb['x'][1] + 6))
    jb2, bb2 = _box('JAW_B', (ox - zb['z'][1], ox), (zb['y'][0] - 12, zb['y'][0]), (zb['x'][0] - 6, zb['x'][1] + 6))
    lb3['JAW_A'], lb3['JAW_B'] = ba, bb2
    d3 = [_rot(sz, [0, 1, 0], -90, [ox, 0, 0]), ACT, ja, jb2]
    steps['3'] = lambda: bg.render_step(
        SC, f'{sc.VDIR}/docs/build/step3_sz_clamp.png', lb3, 'Test pose S-Z: printed upright, tested with the stub HORIZONTAL',
        [], [sz, 'JAW_A', 'JAW_B'], {sz: label(sc.PN['S-Z']) + '\nthe tick fin stands behind the stub (seen from +Y),\nits ticks run down from the stub\'s lower face',
                                     'JAW_A': 'vise jaw on the block side', 'JAW_B': 'vise jaw on the block side (fin side)'},
        [('JAW_A', [0, -1, 0])], bg.cam([ox - 28, 0, -4], 155, 18, 170), drive=d3, helpers=('JAW_A', 'JAW_B'))
    os.makedirs(BUILD, exist_ok=True)
    for k, f in steps.items():
        if only is None or k in only:
            f()


def hook_in_slot():
    s = sc.V3D_SLOT
    B = gen.hook_boxes()
    fig, axs = plt.subplots(1, len(sc.V3D_IDS), figsize=(5 * len(sc.V3D_IDS), 5.6))
    for ax, vid in zip(axs, sc.V3D_IDS):
        T = plates.read_stl(os.path.join(ROOT, 'fit_coupons/v3d_finger-size-flex', 'exports',
                                         parts.export(sc.V3D_PN[vid], sc.REV, 'stl')))[:, :, [2, 0, 1]].copy()
        segs = vf.section(T, s['R'])        # plane y = R: (u, v) = (z, x)
        for p, q in segs:
            ax.plot([p[0], q[0]], [p[1], q[1]], color='k', lw=0.8)
        for k in ('bar', 'lip', 'leg'):
            (u0, u1), (v0, v1) = B[k]
            ax.add_patch(plt.Rectangle((u0, v0), u1 - u0, v1 - v0, color='C1', alpha=0.55, lw=0))
        (eu, ev), R = B['eye'], sc.HOOK['eye_r']
        ax.add_patch(plt.Circle((eu, ev), R, color='C1', alpha=0.55, lw=0))
        ax.add_patch(plt.Circle((eu, ev), sc.HOOK['eye_hole'] / 2, color='w'))
        ax.plot([eu, eu], [ev - 2, ev - 12], color='C2', lw=1.5)
        ax.annotate('to the cup', (eu, ev - 11), (eu + 3, ev - 14), fontsize=9, color='C2')
        ax.set_title(f"{vid} {sc.V3D_PN[vid]}: section y {s['R']:g} (slot mid-plane)", fontsize=10)
        ax.set_xlim(-6, 24)
        ax.set_ylim(-24, 12)
        ax.set_aspect('equal')
        ax.grid(alpha=0.2)
        ax.set_xlabel('coupon z (mm, bed face z 0)')
    axs[0].set_ylabel('coupon x (mm)')
    fig.suptitle(f"Hook {sc.PN['hook']} (orange, 1.4 thick, in the 2.0 slot: 0.3 play each side) on the v3d lever: "
                 f"leg in the slot over its floor z {s['floor']:g}, bar over the lever face, lip behind the bed face", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'hook_in_v3d_slot.png'), dpi=90)
    plt.close(fig)


KEY = {'S-F': 'label SF on the block; flat strip 1.6 thick, fin with ticks on one side',
       'S-E': 'label SE; strip standing on its edge, arch over the tick plate at the hook',
       'S-Z': 'label SZ; block with a 58 mm tall stub and fin',
       'P-L': 'label PL; 6 prongs in slots, strain digits 2 .. 7 on the base',
       'cup': 'two tubes side by side, 2 holes near the rim',
       'hook': 'small flat hook, 1.4 thick, with an eye'}


def dims_table():
    rows = ['| PN | Name | Qty per material set | Size x × y × z (mm, as printed) | How to tell it |', '|---|---|---|---|---|']
    reg = parts.register()
    for cid, key in KEY.items():
        pn = sc.PN[cid]
        p = stl(pn).reshape(-1, 3)
        d = p.max(0) - p.min(0)
        q = f"{sc.QTY[cid]}" + (' (PETG only)' if cid in ('cup', 'hook') else '')
        rows.append(f"| {pn} | {reg[pn]['Name']} | {q} | {d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f} | {key} |")
    rp = os.path.join(VD, 'README.md')
    t = open(rp, encoding='utf-8').read()
    a, b = t.index('<!-- dims:start -->'), t.index('<!-- dims:end -->')
    t = t[:a] + '<!-- dims:start -->\n<!-- generated by fit_coupons/tools/docs_strength_coupons.py -->\n' + '\n'.join(rows) + '\n' + t[b:]
    open(rp, 'w', encoding='utf-8').write(t)


def iso():
    out = os.path.join(DOCS, 'strength-coupons_iso.png')
    r = subprocess.run(CAP + ['solidcraft-cli', 'snapshot', '--in', SC, '--out', out, '--view', 'iso', '--width', '1600',
                              '--height', '800', '--no-axes'], capture_output=True, text=True, cwd=ROOT)
    print('iso', r.returncode, r.stderr.strip()[-200:])


def main():
    os.makedirs(DOCS, exist_ok=True)
    hook_in_slot()
    dims_table()
    if '--no-3d' not in sys.argv:
        build_steps()
        iso()
    for f in sorted(os.listdir(DOCS)):
        print(os.path.join(sc.VDIR, 'docs', f))


if __name__ == '__main__':
    if '--steps' in sys.argv:
        build_steps(sys.argv[sys.argv.index('--steps') + 1:] or None)
    else:
        main()
