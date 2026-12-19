"""Pictures for fit_coupons/v3_flex-hinges/README.md (drawn from the exported STLs and flexhinge.py's outlines).

    python3 fit_coupons/tools/docs_flex_hinges.py

docs/flex-hinges_overview.png    XSC09 seen from the top (STL sections at z 2 and z 19), every feature named
docs/flex-hinges_leaves.png      the hinge zone of every coupon: STL section through each strip (one colour per leaf
                                 direction), the pivot cross, the drawn roots
docs/flex-hinges_stops.png       XSC09 / CW / LH arms at +25 deg with the FE pivot shift: legs on the pads
docs/step1_dowels.png            test step 1: press 4 D3 x 10 dowels into A1 A2 B1 B2 (arrows -Z, legend, axis key)
docs/step2_weights.png           test step 2: base in a vise, hinge axis horizontal, arm horizontal, weight in the slot
docs/step3_pivot.png             test step 3: caliper readings over the dowels (A1-B1, A1-B2, A2-B1, A2-B2, B1-B2)
docs/flex-hinges_iso.png         the assembly (SolidCraft snapshot)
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
import gen_flex_hinges as gen  # noqa: E402
import verify_flex_hinges as vf  # noqa: E402

ROOT = fh.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
DOCS = os.path.join(VD, 'docs')
COL = {1: '#d62728', 2: '#1f77b4'}


def stl(ty):
    return plates.read_stl(os.path.join(VD, 'exports', parts.export(ty['pn'], gen.REV, 'stl')))


def draw_segs(ax, segs, **kw):
    for a, b in segs:
        ax.plot([a[0], b[0]], [a[1], b[1]], **kw)


def poly(ax, p, **kw):
    q = list(p) + [p[0]]
    ax.plot([x for x, _ in q], [y for _, y in q], **kw)


def axis_key(ax, at, s=6):
    x, y = at
    ax.annotate('', (x + s, y), (x, y), arrowprops=dict(arrowstyle='->', lw=1.5))
    ax.annotate('', (x, y + s), (x, y), arrowprops=dict(arrowstyle='->', lw=1.5))
    ax.text(x + s + 0.5, y, '+X', va='center', fontsize=12)
    ax.text(x, y + s + 0.5, '+Y', ha='center', fontsize=12)
    ax.text(x - 1, y - 2.5, '+Z = toward you (top face)', fontsize=10)


def overview():
    ty = fh.BY_ID['XSC09']
    T = stl(ty)
    fig, ax = plt.subplots(figsize=(10, 12))
    draw_segs(ax, vf.section(T, 2.0), color='0.6', lw=0.8)
    draw_segs(ax, vf.section(T, fh.H - 1.0), color='k', lw=1.0)
    notes = [((0, fh.R_LOAD), (14, 40), 'load slot (r 40, from the top to mid-height)'),
             ((0, fh.R_TIP), (12, 50), 'pointer tip (r 47)'),
             ((-27, 49), (-30, 58), 'angle scale: ticks every 5 deg, long at 0 / 10 / 20, +-25'),
             (fh.REF_A[0], (-34, 24), 'A1'), (fh.REF_A[1], (24, 24), 'A2'),
             (fh.REF_B[0], (-34, -16), 'B1'), (fh.REF_B[1], (24, -14), 'B2'),
             ((0, 0), (8, 6), 'pivot (x 0, y 0): leaves cross here'),
             ((-13.5, -9.6), (-40, -6), 'stop pad (-x)'), ((13.5, -9.6), (24, -4), 'stop pad (+x)'),
             ((0, -21.2), (8, -30), "label 'XSC 0.9' (top face)"),
             (fh.SCREW_AT[0], (-40, -30), 'M3 hole (optional)'),
             ((-17, 5), (-40, 12), 'arm block + legs'), ((-20, -18), (-42, -20), 'base block (clamp here)')]
    for p, t, s in notes:
        ax.annotate(s, p, t, fontsize=11, arrowprops=dict(arrowstyle='->', color='C2'), color='C2')
    axis_key(ax, (-40, 40))
    ax.set_aspect('equal')
    ax.set_xlim(-45, 45)
    ax.set_ylim(-34, 62)
    ax.set_title('GRIP-0281 XSC t 0.9 from the top (black: section z 19.8, grey: z 2 incl. the low frame)', fontsize=12)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'flex-hinges_overview.png'), dpi=110)
    plt.close(fig)


def leaves_sheet():
    fig, axs = plt.subplots(2, 4, figsize=(18, 9.5))
    for ax, ty in zip(axs.ravel(), fh.TYPES):
        T = stl(ty)
        v = fh.variant(ty)
        seen = set()
        for k, z0, z1 in fh.strips(ty):
            segs = vf.section(T, (z0 + z1) / 2)
            draw_segs(ax, segs, color=COL[k] if k not in seen or True else COL[k], lw=0.9 if k not in seen else 0.5,
                      alpha=1.0 if k not in seen else 0.6)
            seen.add(k)
        ax.plot([0], [0], '+', color='k', ms=14, mew=2)
        sl = [f"{'R' if k == 1 else 'B'} {a:.2f}-{b:.2f}" for k, a, b in fh.strips(ty)]
        st = 'z: ' + '\n'.join(', '.join(sl[i:i + 3]) for i in range(0, len(sl), 3))
        ax.set_title(f"{ty['id']} {ty['pn']}  t {ty['t']}  L {v['L']:.0f}\n{st}", fontsize=8.5)
        ax.set_xlim(-20, 20)
        ax.set_ylim(-14, 20)
        ax.set_aspect('equal')
        ax.grid(alpha=0.2)
    axs.ravel()[-1].axis('off')
    axs.ravel()[-1].text(0.0, 0.5, 'STL sections through each strip at its mid height\n(red: leaf direction 1, blue: direction 2;'
                         '\nseparated strips lie in different layers and never touch)\n+ = nominal pivot (x 0, y 0)\n'
                         'base below, arm block (legs) above', fontsize=11, transform=axs.ravel()[-1].transAxes)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'flex-hinges_leaves.png'), dpi=100)
    plt.close(fig)


def stops():
    fig, axs = plt.subplots(1, 3, figsize=(16, 6))
    for ax, tid in zip(axs, ('XSC09', 'CW', 'LH')):
        ty = fh.BY_ID[tid]
        for p, _, _ in fh.fixed_parts(ty):
            poly(ax, p, color='0.3', lw=1)
        for p, _, _ in fh.arm_at(ty, 0.0, False):
            poly(ax, p, color='0.7', lw=0.8, ls='--')
        for p, _, _ in fh.arm_at(ty, fh.STOP):
            poly(ax, p, color='C3', lw=1.3)
        sh = fh.shift_at(ty, fh.STOP)
        ax.set_title(f"{tid}: arm at +{fh.STOP:.0f} deg (red) with the FE pivot shift ({sh[0]:+.3f}, {sh[1]:+.3f}):\n"
                     f"its -x leg lands flat on the -x pad; grey dashed = at rest", fontsize=10)
        ax.set_xlim(-34, 34)
        ax.set_ylim(-26, 30)
        ax.set_aspect('equal')
        ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'flex-hinges_stops.png'), dpi=100)
    plt.close(fig)


def coupon_outline(ax, ty, xf=lambda p: p, **kw):
    for p, _, _ in fh.fixed_parts(ty) + fh.arm_parts(ty):
        poly(ax, [xf(q) for q in p], **kw)


def step1():
    ty = fh.BY_ID['XSC09']
    fig, ax = plt.subplots(figsize=(10, 10))
    coupon_outline(ax, ty, color='0.45', lw=1)
    cols = ['#e377c2', '#ff7f0e', '#2ca02c', '#9467bd']
    names = ['A1 (arm, -X)', 'A2 (arm, +X)', 'B1 (base, -X)', 'B2 (base, +X)']
    for (x, y), c, n in zip(fh.REF_A + fh.REF_B, cols, names):
        ax.add_patch(plt.Circle((x, y), 1.5, color=c))
        ax.annotate('', (x + 0.1, y + 0.1), (x + 4, y + 4), arrowprops=dict(arrowstyle='->', lw=2.5, color=c))
    for k, (c, n) in enumerate(zip(cols, names)):
        ax.add_patch(plt.Rectangle((38, 50 - 6 * k), 4, 4, color=c))
        ax.text(43.5, 52 - 6 * k, f"LIB-0014 dowel D3 x 10, {n}", fontsize=13, va='center')
    axis_key(ax, (-44, 40))
    ax.text(-44, -33, 'Step 1: press one D3 x 10 dowel into each reference hole from the top face (the label side, +Z), '
            '\nabout 6 mm deep, 4 mm proud. Push out from the bed face with a 2.5 pin punch.', fontsize=12)
    ax.set_aspect('equal')
    ax.set_xlim(-46, 110)
    ax.set_ylim(-36, 60)
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'step1_dowels.png'), dpi=100)
    plt.close(fig)


def step2():
    ty = fh.BY_ID['XSC09']
    th = -10.0
    fig, ax = plt.subplots(figsize=(12, 8))

    def xf(p):          # coupon laid on its side: coupon +Y (arm) -> page +X, coupon +X -> page +Y
        return (p[1], -p[0])

    def armf(p):
        q = fh.rot(p, th)
        return (q[1], -q[0])
    for p, _, _ in fh.fixed_parts(ty):
        poly(ax, [xf(q) for q in p], color='0.35', lw=1)
    for p, _, _ in fh.arm_parts(ty):
        poly(ax, [armf(q) for q in p], color='C0', lw=1.4)
    ax.add_patch(plt.Rectangle((-24, -26), 10, 52, color='0.8', alpha=0.6))
    ax.text(-23, 28, 'vise jaws on the base block\n(bed face + top face)', fontsize=11)
    sl = armf((0, fh.R_LOAD))
    ax.plot([sl[0], sl[0]], [sl[1], sl[1] - 25], color='C3', lw=1.5)
    ax.add_patch(plt.Rectangle((sl[0] - 4, sl[1] - 33), 8, 8, color='C3'))
    ax.annotate('', (sl[0], sl[1] - 40), (sl[0], sl[1] - 34), arrowprops=dict(arrowstyle='->', lw=2, color='C3'))
    ax.text(sl[0] + 6, sl[1] - 30, 'weight m on a thread in the load slot\n(slot at r 40, thread at mid-height z 10.4:\nit passes over the 5 mm low rail)', fontsize=11, color='C3')
    ax.text(-24, -45, "Step 2: hinge axis horizontal, arm horizontal at rest. Read the angle on the scale with no weight "
            "(theta0), then\nadd weight and read theta. Torque = m x 9.81 x 40 x cos(theta) / 1000 N mm. "
            "Gravity = page -Y; coupon +Y (arm) = page +X.", fontsize=11)
    ax.set_aspect('equal')
    ax.set_xlim(-30, 70)
    ax.set_ylim(-50, 40)
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'step2_weights.png'), dpi=100)
    plt.close(fig)


def step3():
    ty = fh.BY_ID['XSC09']
    fig, ax = plt.subplots(figsize=(10, 9))
    coupon_outline(ax, ty, color='0.6', lw=0.8)
    P = {'A1': fh.REF_A[0], 'A2': fh.REF_A[1], 'B1': fh.REF_B[0], 'B2': fh.REF_B[1]}
    for n, (x, y) in P.items():
        ax.add_patch(plt.Circle((x, y), 1.5, color='k'))
        ax.text(x + (2 if x > 0 else -6), y + 1.5, n, fontsize=13)
    for (a, b), c in zip((('A1', 'B1'), ('A1', 'B2'), ('A2', 'B1'), ('A2', 'B2'), ('B1', 'B2')), ('C0', 'C1', 'C2', 'C4', 'C3')):
        ax.annotate('', P[b], P[a], arrowprops=dict(arrowstyle='<->', lw=1.6, color=c))
    axis_key(ax, (-44, 40))
    ax.text(-44, -36, 'Step 3: calipers over the dowels: A1-B1, A1-B2, A2-B1, A2-B2 at rest and at the held angle,\n'
            'B1-B2 once, and one dowel diameter. flexhinge.py shift <readings.json> gives the angle and the pivot shift.',
            fontsize=11)
    ax.set_aspect('equal')
    ax.set_xlim(-46, 46)
    ax.set_ylim(-40, 60)
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, 'step3_pivot.png'), dpi=100)
    plt.close(fig)


def iso():
    sc = os.path.join(VD, 'cad', parts.fname(gen.ASSY) + '.sc')
    out = os.path.join(DOCS, 'flex-hinges_iso.png')
    r = subprocess.run(vf.CAP + ['solidcraft-cli', 'snapshot', '--in', sc, '--out', out, '--view', 'iso', '--width', '1400',
                                 '--height', '900', '--no-axes'], capture_output=True, text=True, cwd=ROOT)
    print('iso', r.returncode, r.stderr.strip()[-200:])


def main():
    os.makedirs(DOCS, exist_ok=True)
    overview()
    leaves_sheet()
    stops()
    step1()
    step2()
    step3()
    if '--no-iso' not in sys.argv:
        iso()
    for f in sorted(os.listdir(DOCS)):
        print(os.path.join(gen.VDIR, 'docs', f))


if __name__ == '__main__':
    main()
