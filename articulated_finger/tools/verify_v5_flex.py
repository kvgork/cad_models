"""Verify the flexure sway concept (articulated_finger/concepts/v5_flex_sway): builds the six massing scripts that
gen_v5_flex.py writes (XSC / CW / LH x placement A / B) and the three scan scripts (rigid fork + frame without leaves),
then checks them and the analytic model (flexsway.py -> flexsway_results.json).

    python3 articulated_finger/tools/gen_v5_flex.py
    python3 articulated_finger/tools/flexsway.py
    python3 articulated_finger/tools/verify_v5_flex.py       (~10 min; every CLI / numpy step memory capped by the caller)

Checks: build without timeline errors or warnings, body counts; leaves present (volume); fork's MCP side equal to v5d's
GRIP-0275 apart from the two listed changes; screw pilots in solid frame; rigid fork vs frame block over the sway range
with the FE pivot shift (stop contact only at the pads, within +-1 deg of 20); FE-deformed leaves vs the blocks (2D);
v5d's other moving bodies never enter the new geometry (all 8568 poses of the v5d scan grid, shaft play as margin);
no layer islands in the print direction (+X face on the bed); the README's model claims.
Log: concepts/v5_flex_sway/cad/flex_sway.verify.log (ends N/N PASS).
"""
import glob
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import flexsway as fs  # noqa: E402
import gen_v5_flex as gx  # noqa: E402
import scan_mesh as meshes  # noqa: E402

ROOT = f.ROOT
ZM = f.Z_MCP
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
WD = os.path.join(ROOT, '.agent-state', 'flex_sway')
STL = os.path.join(WD, 'stl')
V5D_STL = os.path.join(ROOT, '.agent-state', 'scan_v5d', 'stl')
V5D_FORK = 'GRIP-0275_fork-sway-knuckle-dowel_U'
LOG = os.path.join(ROOT, gx.CDIR, 'cad', 'flex_sway.verify.log')
RES = []


def check(n, ok, val):
    RES.append((n, bool(ok), val))
    print(f"{'PASS' if ok else 'FAIL'}  {n}\n        {val}", flush=True)


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def ev(sc):
    return json.loads(subprocess.run(['solidcraft-cli', 'eval', sc], cwd=ROOT, capture_output=True, text=True, check=True).stdout)


def build_all():
    """Build the 6 concept scripts into cad/<name>.sc and the 3 scan scripts into .agent-state; export STLs."""
    os.makedirs(STL, exist_ok=True)
    out = {}
    jobs = [(gx.name(vn, pl), os.path.join(gx.CDIR, 'cad', gx.name(vn, pl) + '.json')) for vn in fs.VARIANTS for pl in gx.PLACEMENTS]
    jobs += [(f'{vn}_scan', os.path.relpath(os.path.join(gx.SCAN_DIR, f'{vn}_scan.json'), ROOT)) for vn in fs.VARIANTS]
    for n, js in jobs:
        sc = js[:-5] + '.sc'
        cli('run', js, '--save', sc, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        e = ev(sc)
        out[n] = e
        cmds = [{"command": "file.export_stl", "params": {"path": os.path.relpath(os.path.join(STL, f"{n}__{b['name']}.stl"), ROOT),
                                                          "bodies": [b['name']], "chord": 0.01}} for b in e['bodies']]
        sp = os.path.join(WD, f'{n}_export.json')
        json.dump(cmds, open(sp, 'w'))
        cli('run', os.path.relpath(sp, ROOT), '--in', sc, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out


def tf(phi, uy=0.0, uz=0.0):
    """Fork pose: rotation phi (rad, CCW about +X in (y, z)) about the MCP axis, then the FE shift (uy, uz)."""
    c, s = math.cos(phi), math.sin(phi)
    T = np.eye(4)
    T[1:3, 1:3] = [[c, -s], [s, c]]
    T[1:3, 3] = np.array([0, ZM]) - T[1:3, 1:3] @ np.array([0, ZM]) + np.array([uy, uz])
    return T


def shift_curve(r):
    cur = np.array(r['curve'], float)                  # phi deg, uy, uz, torque, strain (PLA)
    return lambda d: (float(np.interp(d, cur[:, 0], cur[:, 1])), float(np.interp(d, cur[:, 0], cur[:, 2])))


def seg_dist(P, A, B):
    """Distance of points P (n, 2) to segments A -> B (m, 2): (n, m)."""
    AB = B - A
    t = np.clip(((P[:, None] - A[None]) * AB[None]).sum(2) / np.maximum((AB ** 2).sum(1), 1e-12)[None], 0, 1)
    Q = A[None] + t[..., None] * AB[None]
    return np.linalg.norm(P[:, None] - Q, axis=2)


def poly_inside(P, poly):
    poly = np.asarray(poly)
    x, y = P[:, 0], P[:, 1]
    ins = np.zeros(len(P), bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cr = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / np.where(yj - yi == 0, 1e-12, yj - yi) + xi)
        ins ^= cr
        j = i
    return ins


def main():
    res = json.load(open(os.path.join(HERE, 'flexsway_results.json')))
    # inputs fresh: results newer than the model, scripts as gen_v5_flex writes them now
    check('model results newer than flexsway.py', os.path.getmtime(os.path.join(HERE, 'flexsway_results.json')) > os.path.getmtime(os.path.join(HERE, 'flexsway.py')),
          'flexsway_results.json vs flexsway.py mtime')
    same = []
    for (vn, pl), (p, n, info) in gx.write_all().items():
        same.append(os.path.relpath(p, ROOT))
    check('scripts regenerated from gen_v5_flex (6 concept + 3 scan)', len(same) == 9, same)
    st = res['selftest']
    check('FE model self-test (cantilever arc, 2EI/L cross-spring, 8EI/L cartwheel, 3D frame)',
          st['cantilever_arc_err_mm'] < 0.002 and abs(st['cross_K_ratio'] - 1) < 0.01 and abs(st['cartwheel_K_ratio'] - 1) < 0.01 and abs(st['frame3d_Kx_ratio'] - 1) < 0.02, st)

    E = build_all()
    # ---- builds
    for vn in fs.VARIANTS:
        for pl in gx.PLACEMENTS:
            n = gx.name(vn, pl)
            e = E[n]
            bad = [(t['name'], t['warning'] or t['error']) for t in e['timeline'] if t['warning'] or t['error']]
            want = 2 if pl == 'A' else 1
            check(f'{n}: builds, no timeline error / warning, {want} bodies', not bad and len(e['bodies']) == want,
                  f"bodies {[(b['name'], round(b['volume_mm3'], 1)) for b in e['bodies']]}; flagged {bad}")
    for vn in fs.VARIANTS:
        e = E[f'{vn}_scan']
        bad = [(t['name'], t['warning'] or t['error']) for t in e['timeline'] if t['warning'] or t['error']]
        check(f'{vn}_scan: rigid fork + frame without leaves build as 2 bodies', not bad and len(e['bodies']) == 2,
              f"{[(b['name'], round(b['volume_mm3'], 1)) for b in e['bodies']]}; flagged {bad}")
    # ---- leaves present: B volume - (scan frame + scan fork) ~ free leaf volume (+ ends in the blocks, - crossing)
    for vn in fs.VARIANTS:
        v = fs.variant(vn)
        w = fs.widths(v)
        exp = sum(fs.T_LEAF * v['L'] * w[k] for k in w)
        dv = E[gx.name(vn, 'B')]['bodies'][0]['volume_mm3'] - sum(b['volume_mm3'] for b in E[f'{vn}_scan']['bodies'])
        check(f'{vn}: leaves in the model (B volume - rigid parts = t L w of the leaves, 0.85 .. 1.25)', 0.85 <= dv / exp <= 1.25,
              f'dV {dv:.1f} mm3, t L w {exp:.1f} mm3, ratio {dv / exp:.3f}; widths {w}')

    # ---- fork MCP side == v5d GRIP-0275 (x < 15.5) apart from the MCP teardrops (r <= 2.4 about the MCP axis) and the
    # lobe 45 deg cuts (material removed only)
    fk_old = meshes.Body('v5d', os.path.join(V5D_STL, V5D_FORK + '.stl'), h=0.3)
    for vn in fs.VARIANTS:
        fk = meshes.Body(vn, os.path.join(STL, f'{vn}_scan__{vn}-B_fork-flex_U.stl'), h=0.3)
        bad = {}
        for A, B, name in ((fk, fk_old, 'new not in v5d'), (fk_old, fk, 'v5d not in new')):
            P = A.pts[A.pts[:, 0] < 15.5]
            P = P[np.hypot(P[:, 0], P[:, 2] - ZM) > 2.4]
            if name == 'v5d not in new':
                lob = (np.abs(P[:, 1]) > gx.CHK[0] - 0.15) & (np.abs(P[:, 1]) < 7.75) & (P[:, 0] > -0.6) & (P[:, 2] < ZM - gx.CHK_R + 0.15)   # the 45 deg cut ends at x -0.5
                P = P[~lob]
            d, _ = B.exact(P)
            far = P[d > 0.02]
            wn = meshes.winding(far, B.tri) if len(far) else np.zeros(0)
            bad[name] = int((wn < 0.5).sum())
        check(f'{vn}: fork x < 15.5 = v5d GRIP-0275 (except MCP teardrops r <= 2.4, lobe 45 deg cuts)', not any(bad.values()), bad)

    # ---- screw pilots of placement A in solid frame (ring r + 0.8 inside the A frame)
    for vn in fs.VARIANTS:
        v = fs.variant(vn)
        fr = meshes.read_stl(os.path.join(STL, f'{gx.name(vn, "A")}__{vn}-A_frame-flex_G.stl'))
        sc, _ = gx.screws(v)
        ring = []
        r = gx.SCREW['pilot'] / 2 + 0.8
        for ys, zs in sc:
            for x in np.linspace(gx.XB - gx.SCREW['depth'] - 0.6, gx.XB - 0.3, 12):
                for a in np.linspace(0, 2 * math.pi, 16, endpoint=False):
                    ring.append((x, ys + r * math.cos(a), ZM + zs + r * math.sin(a)))
        wn = meshes.winding(np.array(ring), fr)
        check(f'{vn}-A: flange screw pilots (D{gx.SCREW["pilot"]} x {gx.SCREW["depth"]}) have 0.8 solid frame around them', (wn > 0.5).all(),
              f'screws (y, z rel) {[(round(a, 2), round(b, 2)) for a, b in sc]}; ring points outside {int((wn <= 0.5).sum())}/{len(wn)}')

    # ---- rigid fork vs frame block over the sway range, with the FE pivot shift (PLA, unloaded)
    for vn in fs.VARIANTS:
        sh = shift_curve(res['variants'][vn])
        fk = meshes.Body('fk', os.path.join(STL, f'{vn}_scan__{vn}-B_fork-flex_U.stl'), h=0.2)
        fr = meshes.Body('fr', os.path.join(STL, f'{vn}_scan__{vn}-B_frame-flex_G.stl'), h=0.2)
        I = np.eye(4)

        def gap(d):
            uy, uz = sh(d)
            dm, dep, _ = meshes.pair_distance(fk, fr, tf(math.radians(d), uy, uz), I, margin=2.0)
            return (dm if dm is not None else 9.0) - (dep if dep else 0.0)
        mins = [(d, gap(d)) for d in np.arange(-18.0, 18.01, 1.0)]
        dmin = min(g for _, g in mins)
        stops = {}
        for sg in (1, -1):
            lo, hi = 18.0, 23.0
            if gap(sg * hi) > 0:
                stops[sg] = None
                continue
            for _ in range(14):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if gap(sg * mid) > 0.0 else (lo, mid)
            stops[sg] = round(sg * hi, 2)
        ok = dmin >= 0.1 and all(s is not None and 19.0 <= abs(s) <= 21.0 for s in stops.values())
        check(f'{vn}: rigid fork clears the frame block |sway| <= 18 (>= 0.1), first contact (the pads) within 20 +- 1 deg', ok,
              f'min gap {dmin:.3f} mm at {min(mins, key=lambda x: x[1])[0]:.0f} deg; first contact at {stops} deg (FE shift included)')

    # ---- FE-deformed leaves vs the fork and frame blocks (2D, section), PLA, unloaded and Fz 14 hold
    for vn in fs.VARIANTS:
        v = fs.variant(vn)
        P = fs.plane_model(v, 'PLA')
        fsec, gsec = np.array(gx.fork_section(v)), np.array(gx.frame_section(v))
        worst = (9.0, None)
        for F in ((0.0, 0.0), (0.0, -fs.F_HOLD)):
            for sg in (1, -1):
                q = np.zeros(2 + 3 * len(P.free))
                for ph in np.arange(0.0, fs.SWAY + 0.01, 1.0):
                    phi = math.radians(sg * ph)
                    q, okk = P.solve(phi, F, q)
                    if not okk:
                        worst = (-1.0, ('no convergence', sg * ph, F))
                        break
                    U = P.state(q, phi)
                    X = P.X + U[:, :2]
                    c, s = math.cos(phi), math.sin(phi)
                    R = np.array([[c, -s], [s, c]])
                    fp = fsec @ R.T + q[:2]
                    # leaf nodes more than 1.0 from both of their roots (along the leaf)
                    for (pg, pf) in v['leaves']:
                        L = math.dist(pg, pf)
                        a0 = np.array(pg)
                        sel = [i for i in range(P.N) if (lambda t: 1.0 < t < L - 1.0)(float(np.dot(P.X[i] - a0, (np.array(pf) - a0) / L)))
                               and abs(float(np.cross(np.array(pf) - a0, P.X[i] - a0)) / L) < 1e-6]
                        Q = X[sel]
                        for poly, nm in ((fp, 'fork'), (gsec, 'frame')):
                            dd = seg_dist(Q, poly, np.roll(poly, -1, axis=0)).min(1) * np.where(poly_inside(Q, poly), -1, 1)
                            g = float(dd.min()) - fs.T_LEAF / 2
                            if g < worst[0]:
                                worst = (g, (nm, sg * ph, F))
        check(f'{vn}: deformed leaves (FE, PLA, unloaded + Fz 14) clear both blocks by >= 0.2 (2D)', worst[0] >= 0.2,
              f'min gap {worst[0]:.3f} mm at {worst[1]}')

    # ---- v5d's other moving bodies never reach the new geometry (all poses of the v5d scan grid)
    import kin_v5 as kin
    import scan_v5 as S
    import scan_v5d  # noqa: F401  (registers the v5d groups / model)
    kin.init('d')
    hwg = scan_v5d.hw_groups()
    # points: surface samples thinned to a 0.4 voxel grid, grouped in 4 mm clusters (centre + radius) so that each pose
    # only tests the points of clusters whose sphere reaches a zone box
    bodies = {}
    for p in sorted(glob.glob(os.path.join(V5D_STL, '*.stl'))):
        n = os.path.basename(p)[:-4]
        g = hwg.get(n) or kin.group_of(n)
        if g in ('frame', 'fork'):
            continue
        Pp, _ = meshes.sample(meshes.read_stl(p), 0.4)
        Pp = np.unique(np.round(Pp / 0.4), axis=0) * 0.4
        key = np.floor(Pp / 4.0).astype(int)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.ravel()
        cl = []
        for k in range(inv.max() + 1):
            Q = Pp[inv == k]
            cc = Q.mean(0)
            cl.append((cc, float(np.linalg.norm(Q - cc, axis=1).max()) + 0.3, Q))   # + 0.3: 0.4 voxel rounding
        bodies[n] = (g, np.array([c_[0] for c_ in cl]), np.array([c_[1] for c_ in cl]), [c_[2] for c_ in cl])
    zones = {}
    for vn in fs.VARIANTS:
        v = fs.variant(vn)
        zlo = min(v['zg'], -9.0) - 0.3
        zones[vn] = [('moving block + frame block', (16.1, gx.XB + gx.FLANGE + 0.3), (-(v['ao'] + 0.8), v['ao'] + 0.8), (zlo, v['ZT'] + 0.5))]
        for i, (y0, y1, z0, z1) in enumerate(gx.screws(v)[1]):
            zones[vn].append((f'A flange box {i} + screw heads', (gx.XB - 0.1, gx.XB + gx.FLANGE + 2.0), (y0 - 0.3, y1 + 0.3), (z0 - 0.3, z1 + 0.3)))
    allz = [(vn, z) for vn in fs.VARIANTS for z in zones[vn]]
    hit = {vn: {} for vn in fs.VARIANTS}
    grid = S.grid('d')
    tested = 0
    for pose in grid:
        G = kin.groups(*pose)
        for n, (g, C, Rr, Qs) in bodies.items():
            T = G[g]
            Cw = C @ T[:3, :3].T + T[:3, 3]
            pl = 0.5 if g.startswith(('drive', 'rod')) else 0.0     # shaft axial play -0.5 / +0.1: 0.5 margin in x
            for vn, (zn, (x0, x1), (ya, yb), (za, zb)) in allz:
                lo = np.array([x0 - pl, ya, ZM + za])
                hi = np.array([x1 + pl, yb, ZM + zb])
                dd = np.linalg.norm(np.maximum(np.maximum(lo - Cw, Cw - hi), 0.0), axis=1)
                for k in np.where(dd <= Rr)[0]:
                    q = Qs[k] @ T[:3, :3].T + T[:3, 3]
                    tested += len(q)
                    m = ((q > lo) & (q < hi)).all(1)
                    if m.any():
                        hit[vn].setdefault((zn, n), [round(x, 1) for x in pose])
                        break
    near = {vn: 'n/a' for vn in fs.VARIANTS}
    print('zone points tested', tested, flush=True)
    for vn in fs.VARIANTS:
        check(f'{vn}: no other v5d moving body enters the new geometry ({len(grid)} poses, shaft play 0.5 as x margin)', not hit[vn],
              f'zones (x, y, z rel) {[(z[0], z[1], tuple(round(a, 2) for a in z[2]), tuple(round(a, 2) for a in z[3])) for z in zones[vn]]}; '
              f'hits {list(hit[vn].items())[:6]}')

    # ---- layer islands, +X face on the bed (sway axis = build Z)
    for vn in fs.VARIANTS:
        for pl in gx.PLACEMENTS:
            for p in sorted(glob.glob(os.path.join(STL, f'{gx.name(vn, pl)}__*.stl'))):
                r = subprocess.run(CAP + ['python3', 'tools/islands.py', p, '1', '0', '0'], cwd=ROOT, capture_output=True, text=True)
                isl = [l for l in r.stdout.splitlines() if l.startswith('island')]
                check(f'{os.path.basename(p)[:-4]}: no layer islands printed +X face down', r.returncode == 0 and not isl, isl[:5] or 'none')

    # ---- model claims (README comparison table)
    V = res['variants']
    bh = res['brake_torque_nmm']
    hold = 2 * bh * 0.85
    j = res['journal']
    x = V['XSC']
    check('XSC: pivot shift over +-20 below the v5d journal float (0.41) and strain <= PLA 1.0 %',
          x['PLA']['shift_max'] < j['mcp_float_max'] and x['PLA']['strain_ok'],
          f"shift {x['PLA']['shift_max']:.3f} mm vs journal {j['mcp_float_max']:.3f}; strain {x['PLA']['strain'] * 100:.2f} %")
    check('XSC: restoring torque at 20 deg (PLA) below half the brake hold (2 shafts x brake x 0.85)',
          x['PLA']['torque20'] < 0.5 * hold, f"{x['PLA']['torque20']:.1f} N mm vs hold {hold:.0f} N mm (brake {bh:.1f} per shaft)")
    check('XSC: leaves do not buckle at the 14 N hold load; buckle at the 60 N peak (needs a catcher, README)',
          x['off_axis']['Fz14']['buckle'] < 1.0 and x['off_axis']['Fz60']['buckle'] > 1.0,
          f"buckle ratio Fz14 {x['off_axis']['Fz14']['buckle']:.2f}, Fz60 {x['off_axis']['Fz60']['buckle']:.2f}")
    c = V['CW']
    check('CW: smallest pivot shift but strain above PLA 1.0 % and PETG 2.0 % at +-20 (rejected for PLA)',
          c['PLA']['shift_max'] < x['PLA']['shift_max'] and not c['PLA']['strain_ok'] and not c['PETG']['strain_ok'],
          f"shift {c['PLA']['shift_max']:.3f}; strain {c['PLA']['strain'] * 100:.2f} %; torque20 {c['PLA']['torque20']:.0f} N mm")
    l_ = V['LH']
    check('LH: soft in lateral force and twist (Fy 5 N or Mz 100 N mm move the MCP > 5 mm): rejected',
          l_['off_axis']['Fy5']['d_mcp'] > 5 or l_['off_axis']['Mz100']['d_mcp'] > 5,
          f"Fy5 {l_['off_axis']['Fy5']['d_mcp']:.2f} mm, Mz100 {l_['off_axis']['Mz100']['d_mcp']:.2f} mm")
    check('stop overload (1000 N mm into the pads): leaf stress below PLA 40 MPa for XSC, CW, LH',
          all(V[k]['stop']['sigma'] < 40 for k in fs.VARIANTS), {k: round(V[k]['stop']['sigma'], 1) for k in fs.VARIANTS})

    with open(LOG, 'w') as fh:
        for n, ok, val in RES:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {val}\n")
        fh.write(f"{sum(ok for _, ok, _ in RES)}/{len(RES)} PASS\n")
    print(f"{sum(ok for _, ok, _ in RES)}/{len(RES)} PASS")


if __name__ == '__main__':
    main()
