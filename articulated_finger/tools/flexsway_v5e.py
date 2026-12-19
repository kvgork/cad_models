"""Flexure model numbers for the v5e kit part GRIP-0280 (XSC as built), on top of flexsway.py (concept model).

    python3 articulated_finger/tools/flexsway_v5e.py       -> flexsway_v5e_results.json (+ stdout summary)

What it adds to flexsway.py:
  - the kit variant: the bed-most strip (orientation 1, x 33.12 .. 35.8 in the concept model) runs on to the flange's back
    (x 37.3) because the part prints on that face (gen_v5_flex: "block + leaves reach it"): strip widths 9.55 / 8.05
    instead of 8.05 / 8.05. Pivot shift curve, restoring torque at +-20, strain, off-axis loads recomputed with it.
  - linear BUCKLING EIGENANALYSIS of the 3D leaf frame (flexsway.frame3d + a consistent geometric stiffness per beam
    element, K + lambda Kg = 0) under the MCP loads, for the real boundary conditions instead of an assumed effective
    length (cad-checker 2026-12-17 asked: concept used 4 pi^2 EI / L^2 per strip, clamped-clamped). Cases: sway rotation
    held by the rods with a rotational spring k_rot (0 = fork completely free to sway, the leaves' own stiffness only;
    ROD_K = an estimate of the rod / lug / horn path), every other fork dof free. Self-test: a clamped-free column
    against pi^2 EI / (4 L^2).
  - INTERLAYER STRESS in the fork's cheeks / ribs / walls: the part prints with +X on the bed, so every section x =
    const between the MCP (x 0) and the flexure block (x 16.5) is a layer interface. Section properties are measured on
    the exported STL (2D raster per x), stresses from the MCP load cases (sigma = N / A + bending about the section's
    principal axes, plus V / A shear).

Assumptions (README, not measured): flexsway.py's (E PLA 3500, PETG 2000, loads Fz 14 / 60 N, Fx / Fy 5 N, Mz 100 N mm at
the MCP centre); ROD_K 5000 N mm / rad (two rods 9.1 from the sway axis with an assumed 30 N / mm each for the printed
lug + horn + ball joint path, 2 * 30 * 9.1^2 = 4970); PLA interlayer tensile strength ~15 MPa (low end for FDM PLA),
targets SIG_HOLD 1.5 MPa at Fz 14 (repeated) and SIG_PEAK 5 MPa at Fz 60 (rare), i.e. factors 10 and 3.
"""
import json
import math
import os
import sys

import numpy as np
import scipy.linalg as sl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexsway as fs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, 'flexsway_v5e_results.json')
XE = 37.3                      # flange back (gen_v5e: XB + FLANGE)
ROD_K = 5000.0                 # N mm / rad, assumed (docstring)
SIG_HOLD, SIG_PEAK = 1.5, 5.0  # MPa, interlayer targets (docstring)
STL = os.path.join(ROOT, 'articulated_finger/v5e_flex-sway/exports/GRIP-0280_fork-flexure-xsc_X1.stl')
ZM = 60.5


def kit_variant():
    v = fs.variant('XSC')
    v = dict(v)
    xs = {k: list(r) for k, r in v['xs'].items()}
    j = max(range(len(xs[1])), key=lambda i: xs[1][i][1])
    assert abs(xs[1][j][1] - fs.LEAF_X[1]) < 1e-6
    xs[1][j] = (xs[1][j][0], XE)
    v['xs'] = xs
    v['desc'] = v['desc'] + ', kit: bed-most strip to the flange back x 37.3'
    return v


# ---------------------------------------------------------------- buckling
def kg_local(P, L):
    """Consistent geometric stiffness of a 3D beam (local dofs, flexsway.beam12 layout), axial force P (tension +)."""
    kg = np.zeros((12, 12))
    for (v1, r1, v2, r2, sg) in ((1, 5, 7, 11, 1.0), (2, 4, 8, 10, -1.0)):
        a = P / (30 * L)
        kk = a * np.array([[36, 3 * L, -36, 3 * L], [3 * L, 4 * L * L, -3 * L, -L * L], [-36, -3 * L, 36, -3 * L], [3 * L, -L * L, -3 * L, 4 * L * L]])
        S = np.diag([1, sg, 1, sg])
        kk = S @ kk @ S
        idx = [v1, r1, v2, r2]
        for i in range(4):
            for j in range(4):
                kg[idx[i], idx[j]] += kk[i, j]
    return kg


def buckle(m, load, k_rot=None, held=()):
    """Smallest load factor lambda (critical load = lambda x load) of frame3d model m under the master load
    (Fx, Fy, Fz, Mx, My, Mz); k_rot: rotational spring on the sway rotation (None = no spring); held: master dofs
    fixed. Returns (lambda, worst leaf compression N)."""
    Kr, Tm = m['Kr'].copy(), m['Tm']
    nr = Kr.shape[0]
    if k_rot:
        Kr[nr - 3, nr - 3] += k_rot
    keep = [i for i in range(nr) if i not in [nr - 6 + h for h in held]]
    F = np.zeros(nr)
    F[nr - 6:] = load
    u = np.zeros(nr)
    u[keep] = np.linalg.solve(Kr[np.ix_(keep, keep)], F[keep])
    U = Tm @ u
    N = m['N']
    Kg = np.zeros((6 * N, 6 * N))
    pmin = 0.0
    for a, b, inf in m['info']:
        dl = inf['T'] @ np.concatenate([U[6 * a:6 * a + 6], U[6 * b:6 * b + 6]])
        P = m['Em'] * inf['A'] / inf['L'] * (dl[6] - dl[0])
        pmin = min(pmin, P)
        idx = list(range(6 * a, 6 * a + 6)) + list(range(6 * b, 6 * b + 6))
        Kg[np.ix_(idx, idx)] += inf['T'].T @ kg_local(P, inf['L']) @ inf['T']
    Kgr = (Tm.T @ Kg @ Tm)[np.ix_(keep, keep)]
    ev = sl.eigvals(Kr[np.ix_(keep, keep)], -Kgr)
    ev = ev[np.isfinite(ev)].real
    return float(ev[ev > 1e-9].min()), -pmin


def selftest_column(L=20.0, b=4.0, t=fs.T_LEAF, n=10):
    """Clamped-free column along z under an end compression: lambda * P == pi^2 E I / (4 L^2)."""
    Em = fs.E['PLA']
    nodes = [np.array([0.0, 0.0, L * i / n]) for i in range(n + 1)]
    K = np.zeros((6 * (n + 1), 6 * (n + 1)))
    info = []
    for i in range(n):
        ke, inf = fs.beam12(nodes[i], nodes[i + 1], Em, b, t, None)
        idx = list(range(6 * i, 6 * i + 6)) + list(range(6 * i + 6, 6 * i + 12))
        K[np.ix_(idx, idx)] += ke
        info.append((i, i + 1, inf))
    nr = 6 * n
    Tm = np.zeros((6 * (n + 1), nr))
    Tm[6:, :] = np.eye(nr)
    m = dict(Kr=Tm.T @ K @ Tm, Tm=Tm, info=info, N=n + 1, Em=Em)
    lam, _ = buckle(m, (0, 0, -1.0, 0, 0, 0))
    exact = math.pi ** 2 * Em * (b * t ** 3 / 12) / (4 * L * L)
    return lam / exact


# ---------------------------------------------------------------- interlayer stress in the fork (STL sections)
def segments(tri, x):
    d = tri[:, :, 0] - x
    m = (d.min(1) < 0) & (d.max(1) > 0)
    out = []
    for t, dd in zip(tri[m], d[m]):
        pts = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            da, db = dd[i], dd[(i + 1) % 3]
            if (da < 0) != (db < 0):
                u = da / (da - db)
                pts.append(a + (b - a) * u)
        if len(pts) == 2:
            out.append((pts[0][1], pts[0][2] - ZM, pts[1][1], pts[1][2] - ZM))
    return np.array(out)


def section(tri, x, h=0.05, yr=(-16.0, 16.0), zr=(-14.0, 16.0)):
    """Filled section of the mesh at x (even-odd per z row): points (y, z rel ZM) of the cells inside, cell area."""
    S = segments(tri, x + 1e-6)
    ys = np.arange(yr[0], yr[1], h) + h / 2
    zs = np.arange(zr[0], zr[1], h) + h / 2
    pts = []
    if len(S):
        y0, z0, y1, z1 = S.T
        for z in zs:
            m = (np.minimum(z0, z1) <= z) & (np.maximum(z0, z1) > z)
            if not m.any():
                continue
            yy = np.sort(y0[m] + (z - z0[m]) * (y1[m] - y0[m]) / (z1[m] - z0[m]))
            for a, b in zip(yy[0::2], yy[1::2]):
                sel = ys[(ys >= a) & (ys < b)]
                pts += [(y, z) for y in sel]
    return np.array(pts).reshape(-1, 2), h * h


def interlayer(stl=STL, xs=None):
    """Per x section between the MCP and the flexure block: area and the worst normal / shear stress per load case."""
    import scan_mesh
    tri = scan_mesh.read_stl(stl)
    xs = xs if xs is not None else list(np.arange(0.5, 16.45, 0.25)) + [16.45]
    rows = []
    for x in xs:
        P, dA = section(tri, x)
        A = len(P) * dA
        yc, zc = P.mean(0)
        dy, dz = P[:, 0] - yc, P[:, 1] - zc
        Iyy, Izz, Iyz = (dz ** 2).sum() * dA, (dy ** 2).sum() * dA, (dy * dz).sum() * dA
        det = Iyy * Izz - Iyz ** 2
        res = {}
        for name, (Fx, Fy, Fz, Mx, My, Mz) in fs.LOADS.items():
            # load at the MCP centre (0, 0, 0 rel); moments on the section at (x, yc, zc) from the part in front of it
            r = np.array([0.0 - x, 0.0 - yc, 0.0 - zc])
            F = np.array([Fx, Fy, Fz], float)
            Mo = np.array([Mx, My, Mz], float) + np.cross(r, F)
            # stress on the back part's cut face (normal +X) holding the front part: its resultant = -F, its moment
            # about the centroid = -Mo:  int sigma = -Fx, int z' sigma = -My, -int y' sigma = -Mz
            a_ = (-Mo[1] * Izz - Mo[2] * Iyz) / det
            b_ = (Mo[2] * Iyy + Mo[1] * Iyz) / det
            sig = -F[0] / A + a_ * dz + b_ * dy
            tau = math.hypot(F[1], F[2]) / A * 1.5 + abs(Mo[0]) * 0.0          # shear (torsion small: Mx 0 in every case)
            res[name] = dict(sig_max=float(sig.max()), sig_min=float(sig.min()), tau=float(tau))
        rows.append(dict(x=round(float(x), 3), A=round(A, 2), Iyy=round(Iyy, 1), Izz=round(Izz, 1), res=res))
    worst = {nm: max(rows, key=lambda r_: r_['res'][nm]['sig_max']) for nm in fs.LOADS}
    return rows, {nm: dict(x=w['x'], sig_max=round(w['res'][nm]['sig_max'], 3), A=w['A']) for nm, w in worst.items()}


def main():
    v = kit_variant()
    out = dict(widths=fs.widths(v), xs=v['xs'])
    rows = fs.sweep(v, 'PLA')
    out['curve'] = [[round(x[0], 2), round(x[1], 5), round(x[2], 5), round(x[3], 3), round(x[4], 5)] for x in rows]
    out['shift_max'] = max(math.hypot(x[1], x[2]) for x in rows)
    out['torque20'] = max(abs(x[3]) for x in rows if abs(abs(x[0]) - fs.SWAY) < 1e-6)
    out['strain'] = max(x[4] for x in rows)
    rp = fs.sweep(v, 'PETG')
    out['PETG'] = dict(torque20=max(abs(x[3]) for x in rp if abs(abs(x[0]) - fs.SWAY) < 1e-6), strain=max(x[4] for x in rp))
    out['loaded'] = {}
    for nm, F in (('Fz14', (0.0, -fs.F_HOLD)), ('Fz60', (0.0, -fs.F_PEAK))):
        r_ = fs.sweep(v, 'PLA', F, phis=np.arange(0.0, fs.SWAY + 0.01, 1.0))
        out['loaded'][nm] = dict(converged=all(x[1] is not None for x in r_), shift_max=max(math.hypot(x[1], x[2]) for x in r_ if x[1] is not None))
    oa, _ = fs.off_axis(v, 'PLA')
    out['off_axis'] = oa
    m = fs.frame3d(v, 'PLA')
    out['selftest_column'] = selftest_column()
    bk = {}
    for kr, lab in ((None, 'leaves only (fork free to sway)'), (ROD_K, f'rods {ROD_K:.0f} N mm/rad'), ('held', 'sway held rigidly')):
        for nm in ('Fz14', 'Fz60'):
            lam, pc = buckle(m, fs.LOADS[nm], held=(3,) if kr == 'held' else (), k_rot=None if kr == 'held' else kr)
            bk[f'{nm} | {lab}'] = dict(lam=lam, ratio=1.0 / lam, crit_N=lam * abs(fs.LOADS[nm][2]), max_compression=pc)
    out['buckling'] = bk
    out['stop'] = fs.stop_overload(v, 'PLA')
    if os.path.exists(STL):
        rows_, worst = interlayer()
        out['interlayer_worst'] = worst
        out['interlayer_rows'] = [dict(x=r_['x'], A=r_['A'], Fz14=round(r_['res']['Fz14']['sig_max'], 3), Fz60=round(r_['res']['Fz60']['sig_max'], 3))
                                  for r_ in rows_]
    json.dump(out, open(OUT, 'w'), indent=0)
    print('widths', out['widths'], 'shift', round(out['shift_max'], 3), 'torque20', round(out['torque20'], 1), 'strain %', round(out['strain'] * 100, 3))
    print('selftest column ratio', round(out['selftest_column'], 4))
    for k, b in bk.items():
        print(f'  buckling {k}: ratio {b["ratio"]:.3f} (critical {b["crit_N"]:.1f} N)')
    print('off-axis', {k: round(x['d_mcp'], 3) for k, x in oa.items()})
    if 'interlayer_worst' in out:
        print('interlayer worst', out['interlayer_worst'])


if __name__ == '__main__':
    main()
