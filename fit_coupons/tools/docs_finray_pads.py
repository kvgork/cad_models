"""Pictures for fit_coupons/v2_finray-pad-tests/README.md.

    python3 fit_coupons/tools/docs_finray_pads.py            # sections + build-plan steps + iso
    python3 fit_coupons/tools/docs_finray_pads.py sections   # only the section pictures (no SolidCraft)

docs/sections/<ID>.png    one section per insert (the generator's polygons; red = the exported STL cut 0.4 inside the
                          -X end, or through a pillar / dome row, drawn over them: the picture shows the printed file)
docs/finray-pad-tests_sections.png   all inserts on one sheet, same scale
docs/step<k>_*.png        build-plan pictures (tools/build_guide_named.py standard: named parts, arrows, axis inset)
docs/finray-pad-tests_iso.png        the assembly: FR1 / FR2 seated, the other 17 parked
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
import gen_finray_pads as g  # noqa: E402
import verify_finray_pads as vf  # noqa: E402

ROOT = g.ROOT
VD = os.path.join(ROOT, g.VDIR)
DOCS = os.path.join(VD, 'docs')
SC = vf.ASSY_SC


def stl_segments(path, x0):
    T = vf.read_stl(path)
    segs = []
    for tri in T:
        d = tri[:, 0] - x0
        if (d > 0).all() or (d < 0).all():
            continue
        pts = []
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]
            da, db = a[0] - x0, b[0] - x0
            if (da < 0) != (db < 0):
                t = da / (da - db)
                pts.append(a + t * (b - a))
        if len(pts) == 2:
            segs.append((pts[0][1:], pts[1][1:]))
    return segs


def tally(v):
    return ' '.join('|' if k == 'bar' else '.' for k, _ in g.marks(v))


def cut_x(v):
    """Section plane for the red STL cut: 0.4 inside the -X end; through a pillar / dome centre for P2d / P2e."""
    if v['kind'] == 'pad' and v['key'] in ('pillars', 'domes'):
        r = g.pad_design(v)
        ft = r['feats'][0]
        return ft['base'][1] if ft['k'] == 'cone' else ft['y']
    return g.xrange_(v)[0] + 0.4


def draw(ax, v):
    ol, cells, back = vf.section_of(v)
    D = v['depth']
    T = g.tongue(v)
    ax.fill(*zip(*ol), color='#9fc5e8', zorder=1)
    ax.fill(*zip(*T), color='#9fc5e8', zorder=1)
    for c in cells:
        ax.fill(*zip(*c), color='white', zorder=2)
    if v['kind'] == 'fr':
        for (p, q) in g.section(v)['ribs']:
            ax.plot([p[0], q[0]], [p[1], q[1]], color='#3d6fa5', lw=0.6, ls=':', zorder=3)
    b = g.C8['bump']
    if v['bump']:
        r0, r1 = b['d'] / 2, b['d'] / 2 - b['h']
        ax.fill([b['y'] - r0, b['y'] + r0, b['y'] + r1, b['y'] - r1], [D, D, D + b['h'], D + b['h']], color='#e8761a', zorder=3)
    slot = g.clip_above(g.slot_in_insert(v), D + g.SEAT)
    ys = [p[0] for p in slot]
    zs = [p[1] for p in slot]
    ax.plot(ys + ys[:1], zs + zs[:1], color='0.35', lw=0.8, ls='--', zorder=4)
    palm = D + g.SEAT
    ax.plot([g.C8['y0'] - 0.5, g.C8['y1'] + 0.5], [palm, palm], color='0.35', lw=0.8, ls='--', zorder=4)
    z0, z1 = g.face_z(v)
    zc, h, y0 = (z0 + z1) / 2, g.MARK['h'], g.C8['y0']
    half = g.MARK['d'] / 2
    ax.fill([y0, y0 - h, y0 - h, y0], [zc - half, zc - half + h, zc + half - h, zc + half], color='#2fb36b', zorder=3)
    xs = cut_x(v)
    stl = os.path.join(VD, 'exports', g.parts.export(v['pn'], g.REV, 'stl'))
    if os.path.exists(stl):
        for p, q in stl_segments(stl, xs):
            ax.plot([p[0], q[0]], [p[1], q[1]], color='#d62728', lw=0.7, zorder=5)
    ax.set_aspect('equal')
    ax.set_xlim(-11.2, 11.7)
    ax.set_ylim(-0.8, 11.2)
    ax.set_xticks(range(-10, 11, 5))
    ax.set_yticks(range(0, 11, 2))
    ax.tick_params(labelsize=7)
    ax.grid(True, lw=0.3, alpha=0.5)
    ax.set_title(f"{v['id']}  ID {v['num']} [{tally(v)}]  {v['pn']}\n{v['what']}\n(red: STL cut at X {xs:+.1f})", fontsize=8)


def sections():
    os.makedirs(os.path.join(DOCS, 'sections'), exist_ok=True)
    for v in g.DESIGNS:
        fig, ax = plt.subplots(figsize=(4.6, 3.1), dpi=130)
        draw(ax, v)
        ax.set_xlabel('Y (mm), +Y = finger tip side, bump end', fontsize=7)
        ax.set_ylabel('Z (mm), 0 = grip face', fontsize=7)
        fig.tight_layout()
        fig.savefig(os.path.join(DOCS, 'sections', f"{v['id']}.png"))
        plt.close(fig)
    rows = (len(g.DESIGNS) + 3) // 4
    fig, axs = plt.subplots(rows, 4, figsize=(17, 3.4 * rows), dpi=110)
    for ax, v in zip(axs.ravel(), g.DESIGNS):
        draw(ax, v)
    for ax in axs.ravel()[len(g.DESIGNS):]:
        ax.axis('off')
    fig.suptitle('Pad test inserts for the C8 slot: section square to the slot (X), grip face at Z 0 (down), tongue up. '
                 'Blue = TPU (CAD section), white = cells, orange = snap bump (at X +6.8),\n'
                 'green = ID mark on the -Y end face (| = 5, . = 1), dashed = GRIP-0234 slot + palm face (insert seated), '
                 'red = the exported STL cut at the X in each title (shows chevrons, pillars, domes)', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.0)
    fig.savefig(os.path.join(DOCS, 'finray-pad-tests_sections.png'))
    plt.close(fig)
    print('sections written')


def pictures():
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import build_guide_named as bg
    allb = bg.bodies(os.path.relpath(SC, ROOT))
    A, Bb = g.body(g.SLOT_PN, 'A'), g.body(g.SLOT_PN, 'B')
    F = {v['id']: g.body(v['pn'], v['id']) for v in g.VARIANTS}
    lab = lambda pn, extra: f"{pn} {g.parts.name(pn)}\n{extra}"   # noqa: E731
    c1 = bg._union([allb[A], allb[F['FR1']]])
    tgt = [(c1['min'][i] + c1['max'][i]) / 2 for i in range(3)]
    rel = lambda p: os.path.relpath(os.path.join(DOCS, p), ROOT)   # noqa: E731
    bg.render_step(os.path.relpath(SC, ROOT), rel('step1_slide-in.png'), allb,
                   'Step 1: at the IN end (+X) slide the insert in along -X until it clicks',
                   [], [A, F['FR1']],
                   {A: lab(g.SLOT_PN, 'slot block (C8), IN end = +X'), F['FR1']: lab('GRIP-0243', 'FR1 insert (ID 1, one dot): tongue up into the slot,\nbump end (+X) goes in last')},
                   [(F['FR1'], [-1, 0, 0])], bg.cam(tgt, -55, 22, 62))
    c2 = bg._union([allb[A], allb[Bb], allb[F['FR2']]])
    tgt2 = [(c2['min'][i] + c2['max'][i]) / 2 for i in range(3)]
    bg.render_step(os.path.relpath(SC, ROOT), rel('step2_compare.png'), allb,
                   'Step 2: second block + the insert to compare, side by side',
                   [A, F['FR1']], [Bb, F['FR2']],
                   {Bb: lab(g.SLOT_PN, 'second slot block'), F['FR2']: lab('GRIP-0244', 'FR2 insert (ID 2, two dots)')},
                   [(F['FR2'], [-1, 0, 0])], bg.cam(tgt2, -55, 22, 88))
    bg.render_step(os.path.relpath(SC, ROOT), rel('step3_push-out.png'), allb,
                   'Step 3: push the insert out toward +X (from the -X end)',
                   [A], [F['FR1']],
                   {F['FR1']: lab('GRIP-0243', 'FR1: push on its -X end face')},
                   [(F['FR1'], [1, 0, 0])], bg.cam(tgt, 125, 22, 62))
    out = os.path.join(DOCS, 'finray-pad-tests_iso.png')
    subprocess.run(['solidcraft-cli', 'snapshot', '--in', os.path.relpath(SC, ROOT), '--out', os.path.relpath(out, ROOT),
                    '--view', 'iso', '--width', '1400', '--height', '900', '--no-grid'], check=True,
                   stdout=subprocess.DEVNULL, cwd=ROOT)
    print('pictures written')


if __name__ == '__main__':
    sections()
    if 'sections' not in sys.argv[1:]:
        pictures()
