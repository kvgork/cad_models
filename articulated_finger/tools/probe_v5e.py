"""Free-space probe for the v5e fork reinforcement (GRIP-0280): which voxels near the fork's cheeks / ribs does any
body that moves relative to the fork reach, over the v5d scan pose grid?

    python3 articulated_finger/tools/probe_v5e.py          -> .agent-state/v5e/probe.npz + summary (stdout, logged by caller)

Why: GRIP-0280 prints with its +X face on the bed (the leaves need it), so the cheeks and ribs that carry the MCP loads
back to the flexure block are loaded across the layers (cad-checker 2026-12-17). The section between them is grown into
space nothing else uses; this probe finds that space.

Bodies: every body of the v5d scan (.agent-state/scan_v5d/stl, same parts in the same places; frame GRIP-0220 replaced by
v5e's GRIP-0279 export, fork / cap / MCP dowels left out: they move with the fork). Each body's surface is sampled
(0.3), mapped into the fork's frame at each of the 8568 grid poses (kin_v5 on gen_v5m's lane model). Margins on top of
the sampling: hand shafts, levers and rods +-0.5 in x (axial play -0.5 / +0.1), frame-fixed bodies +0.3 in y / z (the
flexure's FE pivot shift <= 0.25), and the clearance CLEAR to every point.
"""
import glob
import hashlib
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import kin_v5 as kin  # noqa: E402
import scan_v5 as S  # noqa: E402
import scan_v5d  # noqa: E402,F401  (v5d groups / model)
import scan_mesh as meshes  # noqa: E402

ROOT = f.ROOT
ZM = f.Z_MCP
V5D_STL = os.path.join(ROOT, '.agent-state', 'scan_v5d', 'stl')
FRAME_E = os.path.join(ROOT, 'articulated_finger/v5e_flex-sway/exports/GRIP-0279_frame-brick-flex-slot_X1.stl')
OUT = os.path.join(ROOT, '.agent-state', 'v5e', 'probe.npz')
H = 0.25                       # voxel
BOX = ((1.0, 17.0), (-14.0, 14.0), (-10.0, 15.0))   # fork frame, z rel ZM
CLEAR = 0.5
SAMPLE = 0.3


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main():
    kin.init('d')
    hwg = scan_v5d.hw_groups()
    bodies, src = {}, {}
    files = sorted(glob.glob(os.path.join(V5D_STL, '*.stl')))
    for p in files:
        n = os.path.basename(p)[:-4]
        if n.startswith(('GRIP-0220', 'GRIP-0275', 'GRIP-0204')):
            continue
        g = hwg.get(n) or kin.group_of(n)
        if g == 'fork':
            continue
        bodies[n] = (g, p)
    bodies['GRIP-0279_frame-brick-flex-slot_G'] = ('frame', FRAME_E)
    lo = np.array([BOX[0][0], BOX[1][0], ZM + BOX[2][0]])
    hi = np.array([BOX[0][1], BOX[1][1], ZM + BOX[2][1]])
    shape = np.ceil((hi - lo) / H).astype(int)
    occ_g = {c_: np.zeros(shape, bool) for c_ in ('plain', 'axial', 'frame')}
    cls = lambda g: 'axial' if g.startswith(('drive', 'rod')) else ('frame' if g == 'frame' else 'plain')   # noqa: E731
    pre = {}
    for n, (g, p) in bodies.items():
        P, _ = meshes.sample(meshes.read_stl(p), SAMPLE)
        P = np.unique(np.round(P / SAMPLE), axis=0) * SAMPLE
        pre[n] = (g, P)
        src[n] = sha(p)
    grid = S.grid('d')
    t0 = time.time()
    mx = {'x': 0.0}
    for k, pose in enumerate(grid):
        G = kin.groups(*pose)
        Fi = np.linalg.inv(G['fork'])
        for n, (g, P) in pre.items():
            T = Fi @ G[g]
            q = P @ T[:3, :3].T + T[:3, 3]
            m = np.all((q > lo - 2.0) & (q < hi + 2.0), axis=1)
            if not m.any():
                continue
            q = q[m]
            idx = np.floor((q - lo) / H).astype(int)
            ok = np.all((idx >= 0) & (idx < shape), axis=1)
            o = occ_g[cls(g)]
            o[idx[ok, 0], idx[ok, 1], idx[ok, 2]] = True
        if k % 1000 == 0:
            print(f'  {k}/{len(grid)} {time.time() - t0:.0f} s', flush=True)
    from scipy import ndimage
    occ = np.zeros(shape, bool)
    for c_, ex in (('plain', (0, 0, 0)), ('axial', (0.5, 0, 0)), ('frame', (0, 0.3, 0.3))):
        r = [int(np.ceil((CLEAR + e + SAMPLE / 2) / H)) for e in ex]
        st = np.zeros([2 * x + 1 for x in r], bool)
        I, J, K = np.indices(st.shape)
        # ellipsoid-ish: within CLEAR + sampling of a point, stretched by the margin along its axis
        d = [np.maximum(np.abs(a - x) * H - e, 0) for a, x, e in zip((I, J, K), r, ex)]
        st[(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) <= (CLEAR + SAMPLE / 2 + H) ** 2] = True
        occ |= ndimage.binary_dilation(occ_g[c_], structure=st)
    np.savez_compressed(OUT, occ=occ, lo=lo, H=H, shape=shape)
    json.dump(dict(poses=len(grid), bodies=src, clear=CLEAR, sample=SAMPLE, voxel=H, box=BOX, seconds=round(time.time() - t0)),
              open(OUT[:-4] + '.json', 'w'), indent=0)
    print('done', round(time.time() - t0), 's', int(occ.sum()), 'occupied of', occ.size)


def report(y_bands=((4.5, 6.5), (6.5, 8.5), (8.5, 11.0), (11.0, 12.0), (12.0, 13.0))):
    d = np.load(OUT)
    occ, lo, H_ = d['occ'], d['lo'], float(d['H'])
    xs = lo[0] + (np.arange(occ.shape[0]) + 0.5) * H_
    ys = lo[1] + (np.arange(occ.shape[1]) + 0.5) * H_
    zs = lo[2] + (np.arange(occ.shape[2]) + 0.5) * H_ - ZM
    for sg in (1, -1):
        for a, b in y_bands:
            jy = np.where((sg * ys > a) & (sg * ys < b))[0]
            o = occ[:, jy, :].any(1)                    # (x, z): occupied anywhere in the band
            print(f'side {sg:+d} |y| {a}..{b}: free z ranges per x')
            for ix in range(0, len(xs), 4):
                free = ~o[ix]
                runs, st = [], None
                for iz, fr in enumerate(free):
                    if fr and st is None:
                        st = iz
                    if (not fr or iz == len(free) - 1) and st is not None:
                        e = iz if not fr else iz + 1
                        runs.append((round(zs[st] - H_ / 2, 2), round(zs[e - 1] + H_ / 2, 2)))
                        st = None
                print(f'   x {xs[ix]:5.2f}: {runs}')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--report']:
        report()
    else:
        main()
        report()
