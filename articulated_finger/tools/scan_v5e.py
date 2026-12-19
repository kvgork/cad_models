"""Collision scan of the v5e kit (GRIP-9032) with axial play and the flexure's FE pivot shift: scan_v5d.py's method and
grid, on the v5e build, for every pair that v5e changes.

    python3 articulated_finger/tools/scan_v5e.py [--stage all|export|validate|split|scan|zone|report] [--workers 10]

What changes against v5d (whose scan log is current and 8/8 PASS): the frame (GRIP-0279), the fork (GRIP-0280 = fork +
flexure + foot + flange), the two flange screws (LIB-0028), and the fork's motion: the flexure has no fixed axis, its
fork turns about the virtual pivot and drifts by the FE pivot shift (flexsway_v5e curve, <= 0.233 mm at +-20).
  - stage export / validate: every body of the v5e .sc as STL; kin_v5 == SolidCraft bounding boxes at 2 driven poses
    (rigid revolute, no shift: that is what the CAD models).
  - stage split: GRIP-0280 replaced by its rigid fork portion (split_v5e: moves with the fork) and FOOT (foot + flange,
    clamped in the frame: frame group). The leaves between them are checked by stage zone and verify_v5e (2D FE).
  - stage scan: kin_v5's fork group gets the FE shift at each pose (every finger part rides on it; the rods follow the
    shifted lugs). Scanned pairs: every pair with GRIP-0279, the rigid GRIP-0280, FOOT or a LIB-0028; every pair between
    the fork chain (fork, finger, crank, links) and the frame / hand-shaft / rod groups that v5d's scan found closer than
    REUSE_GAP (the shift moves them by <= 0.233); and every pair of a v5d body whose STL is not byte-identical to v5d's
    scan STL. All other pairs: v5d's case results (same STLs, same poses, the shift cannot close a gap >= REUSE_GAP).
  - stage zone: the leaf zone (between the fork block and the foot) swept with the fork: no other body's surface within
    ZONE_CLEAR of it at any pose (point clusters, as verify_v5_flex, but the zone box is taken both frame-fixed and
    moving with the fork at each pose: the leaves bend between the two).
Report: <vdir>/cad/GRIP-9032_assy-finger-flex-sway.scan.verify.log (sha256 of the script, .sc and every scanned STL).
"""
import argparse
import glob
import hashlib
import json
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5m as vm  # noqa: E402
import gen_v5e as ge  # noqa: E402
import kin_v5 as kin  # noqa: E402
import scan_v5 as S  # noqa: E402
import scan_v5d as SD  # noqa: E402
import scan_mesh as meshes  # noqa: E402
import split_v5e as spl  # noqa: E402
import flexsway_v5e as fe  # noqa: E402

KEY = 'e'
PN = ge.PN_E
v5.SHAFT_PLAY[KEY] = v5.SHAFT_PLAY['b']
_model = v5.model
v5.model = lambda key: vm.M if key in ('d', KEY) else _model(key)
kin.GROUP_OF.update({PN['frame']: 'frame', PN['fork']: 'fork', 'FOOT': 'frame'})
FR, FK = PN['frame'], PN['fork']
REUSE_GAP = 0.40               # v5d pairs (fork chain vs frame side) closer than this are rescanned with the shift
ZONE_CLEAR = 0.3
CHAIN = {'fork', 'prox', 'middle', 'distal', 'link2', 'ldors', 'crank'}
V5D_WD = os.path.join(f.ROOT, '.agent-state', 'scan_v5d')
HW = {}


def hw_groups():
    if not HW:
        ge.build()
        for h in vm.HWLIST:
            grp = h.get('group') or ''
            if h['role'] in ('rod', 'socket', 'nut'):
                HW[h['comp']] = 'rod' + grp.split('_')[1]
            elif isinstance(h['holder'], tuple):
                HW[h['comp']] = f"drive{h['holder'][1][1]}"
            elif h['key'] == 'dowel_3x4' and h['comp'][-2:] in ('_n', '_p'):
                HW[h['comp']] = 'fork'
            else:
                HW[h['comp']] = SD.HOLDER_GROUP[h['holder']]
    return HW


def group_of(body):
    if body.startswith('LIB-'):
        return hw_groups()[body]
    if body.startswith('FOOT'):
        return 'frame'
    return SD._group_of(body)


kin.group_of = group_of
S.SKIP = {tuple(sorted((FR, PN[d]))): 'brake shoe drawn 0.4 into the drum (verify_v5e checks its lens volume)' for d in v5.DRIVE}
S.STOPS = {tuple(sorted((FR, 'GRIP-0224'))): 'lever hub on the frame back (shaft at -0.5)',
           tuple(sorted((FR, 'GRIP-0236'))): 'curl lever sleeve on the frame back (shaft at -0.5)'}   # keys sorted (scan_v5.load)
S.kit = lambda key: ge.build()[0]


def report_pairs():
    """scan_v5d's named pairs without the cap (gone in v5e)."""
    names = sorted(S.BODIES)
    pick = lambda pn, inst=None: next(n for n in names if n.startswith(pn) and (inst is None or n.endswith('_' + inst)))   # noqa: E731
    rp = {'K2 stud screw / upper knuckle shaft 0277': (pick('LIB-0024', 'K2'), pick(PN['drive_k1'])),
          'K2 stud screw / lower knuckle shaft 0276': (pick('LIB-0024', 'K2'), pick(PN['drive_k0'])),
          'curl lever / lever V0': (pick('GRIP-0236', 'V2'), pick('GRIP-0224', 'V0')),
          'curl lever / lever V1': (pick('GRIP-0236', 'V2'), pick('GRIP-0224', 'V1'))}
    return rp, 'GRIP-0236'


S.report_pairs = report_pairs

# FE pivot shift on the fork group: kin sway s turns +Z toward +Y = flexsway phi -s
_CUR = None
_groups = kin.groups


def shift(s):
    global _CUR
    if _CUR is None:
        _CUR = np.array(json.load(open(fe.OUT))['curve'], float)
    return float(np.interp(-s, _CUR[:, 0], _CUR[:, 1])), float(np.interp(-s, _CUR[:, 0], _CUR[:, 2]))


def groups_shift(sway, mcp, k, play=None, horns=None):
    """kin_v5.groups with the fork translated by the FE shift before anything is hung on it."""
    uy, uz = shift(sway)
    _about = kin.about
    done = []

    def about1(R, p):
        m = _about(R, p)
        if not done:                    # the first call in groups() is the fork's
            done.append(1)
            return kin.T(t=[0.0, uy, uz]) @ m
        return m
    kin.about = about1
    try:
        return _groups(sway, mcp, k, play=play, horns=horns)
    finally:
        kin.about = _about


def wd():
    return S.wdir(KEY)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def split_stage():
    """Replace the full GRIP-0280 STL by the rigid portion, add FOOT (foot + flange)."""
    sd = os.path.join(wd(), 'split')
    vol, bad = spl.main(sd)
    assert not bad, bad
    st = os.path.join(wd(), 'stl')
    full = glob.glob(os.path.join(st, f'{FK}_*.stl'))
    assert len(full) == 1, full
    n = os.path.basename(full[0])
    os.makedirs(os.path.join(wd(), 'full'), exist_ok=True)
    shutil.move(full[0], os.path.join(wd(), 'full', n))
    shutil.copy(os.path.join(sd, 'rigid.stl'), os.path.join(st, n))
    shutil.copy(os.path.join(sd, 'fixed.stl'), os.path.join(st, 'FOOT_foot-flange_U.stl'))
    json.dump(dict(volumes=vol, rigid=n), open(os.path.join(wd(), 'split_info.json'), 'w'))
    print('split', vol)


def plan():
    """Pairs to scan and pairs reused from v5d (per case)."""
    S.load(KEY, 0.25)
    v5d_stl = {os.path.basename(p)[:-4]: sha(p) for p in glob.glob(os.path.join(V5D_WD, 'stl', '*.stl'))}
    same = {n: v5d_stl.get(n) == sha(os.path.join(wd(), 'stl', n + '.stl')) for n in S.BODIES}
    new = lambda n: n.split('_')[0] in (FR, FK, 'FOOT', 'LIB-0028') or not same[n]   # noqa: E731
    v5d = {c: json.load(open(os.path.join(V5D_WD, f'case{c}.json')))['pairs'] for c in range(1, 5)}
    near = {}
    for c, pr in v5d.items():
        for k_, v in pr.items():
            near[k_] = min(near.get(k_, 9e9), v['min'] - v['depth'])
    scan, reuse = [], []
    for a, b in S.PAIRS:
        ga, gb = S.BODIES[a][0], S.BODIES[b][0]
        k_ = f'{a}|{b}' if f'{a}|{b}' in near else f'{b}|{a}'
        cross = (ga in CHAIN) != (gb in CHAIN)
        if new(a) or new(b) or (cross and near.get(k_, 9e9) < REUSE_GAP):
            scan.append((a, b))
        else:
            reuse.append((a, b))
    return scan, reuse, same, v5d


def scan(workers, cases):
    scan_p, reuse, same, _ = plan()
    kin.groups = groups_shift
    S.PAIRS[:] = scan_p
    stl_sha = {os.path.basename(p)[:-4]: sha(p) for p in sorted(glob.glob(os.path.join(wd(), 'stl', '*.stl')))}
    json.dump(dict(scan=scan_p, reuse=len(reuse), changed=[n for n, ok in same.items() if not ok]),
              open(os.path.join(wd(), 'plan.json'), 'w'))
    json.dump(stl_sha, open(os.path.join(wd(), 'scanned_stl_sha.json'), 'w'), indent=0)
    print(f'{len(scan_p)} pairs to scan, {len(reuse)} reused from v5d', flush=True)
    moving = S.MOVING
    for c in cases:
        # case 0 (drawn) and 1: every planned pair; 2..4 (other play ends): the pairs with a hand shaft or rod, as v5d
        S.MOVING = set(kin.groups(0.0, 40.0, 35.0)) if c == 0 else moving
        try:
            S.scan_case(KEY, c, workers, only_report=False)
        finally:
            S.MOVING = moving


def zone():
    """Leaf zone (x 16.4 .. 37.4, |y| <= ZONE_Y, z between foot top and fork face) at every pose, frame-fixed and moving
    with the (shifted) fork: no point of any body outside the fork / frame groups within ZONE_CLEAR."""
    kin.init(KEY)
    hwg = hw_groups()
    V = ge.V
    zy = max(abs(p[0]) for lf in V['leaves'] for p in lf) + fs_t() + 1.0
    box = (np.array([fe.fs.LEAF_X[0] - 0.1, -zy, v5.ZM + V['zg']]), np.array([ge.XB + ge.FLANGE + 0.1, zy, v5.ZM + V['zf']]))
    bodies = {}
    for p in sorted(glob.glob(os.path.join(wd(), 'stl', '*.stl'))):
        n = os.path.basename(p)[:-4]
        g = hwg.get(n) or group_of(n)
        if g in ('frame', 'fork'):
            continue
        P, _ = meshes.sample(meshes.read_stl(p), 0.4)
        P = np.unique(np.round(P / 0.4), axis=0) * 0.4
        key = np.floor(P / 4.0).astype(int)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.ravel()
        cl = []
        for k in range(inv.max() + 1):
            Q = P[inv == k]
            cc = Q.mean(0)
            cl.append((cc, float(np.linalg.norm(Q - cc, axis=1).max()) + 0.3, Q))
        bodies[n] = (g, np.array([c[0] for c in cl]), np.array([c[1] for c in cl]), [c[2] for c in cl])
    hits, tested, closest = {}, 0, (9.0, None)
    grid = S.grid(KEY)
    plays = [{}] + [{f'ax{i}': v5.SHAFT_PLAY[KEY][i][0 if sg < 0 else 1] for i, sg in enumerate(S.COVER[c])} for c in range(4)]
    for play in plays:
        for pose in grid:
            G = groups_shift(*pose, play=play)
            Fi = np.linalg.inv(G['fork'])
            for n, (g, C, R, Qs) in bodies.items():
                T = G[g]
                for frame_T in (np.eye(4), Fi):            # zone fixed in the frame / moving with the fork
                    Tm = frame_T @ T
                    Cw = C @ Tm[:3, :3].T + Tm[:3, 3]
                    lo, hi = box[0] - ZONE_CLEAR, box[1] + ZONE_CLEAR
                    dd = np.linalg.norm(np.maximum(np.maximum(lo - Cw, Cw - hi), 0.0), axis=1)
                    for k in np.where(dd <= R)[0]:
                        q = Qs[k] @ Tm[:3, :3].T + Tm[:3, 3]
                        tested += len(q)
                        dq = np.linalg.norm(np.maximum(np.maximum(box[0] - q, q - box[1]), 0.0), axis=1)
                        if dq.min() < closest[0]:
                            closest = (float(dq.min()), (n, [round(x, 1) for x in pose], play))
                        if (dq < ZONE_CLEAR).any():
                            hits.setdefault(n, (round(float(dq.min()), 3), [round(x, 1) for x in pose], play))
    out = dict(box=[box[0].tolist(), box[1].tolist()], clear=ZONE_CLEAR, poses=len(grid) * len(plays), tested=tested, hits=hits,
               closest=[round(closest[0], 3), closest[1]], bodies=sorted(bodies))
    json.dump(out, open(os.path.join(wd(), 'zone.json'), 'w'))
    print('zone', out['closest'], len(hits), 'hits')


def fs_t():
    return fe.fs.T_LEAF


def report():
    A, js, sc, logp = S.paths(KEY)
    S.load(KEY, 0.25)
    scan_p, reuse, same, v5d = plan()
    info = json.load(open(os.path.join(wd(), 'export_info.json')))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))
    stl_sha = {os.path.basename(p)[:-4]: sha(p) for p in sorted(glob.glob(os.path.join(wd(), 'stl', '*.stl')))}
    full = json.load(open(os.path.join(wd(), 'split_info.json')))['rigid']
    exp_sha = {p: sha(os.path.join(f.ROOT, ge.VDIR, 'exports', f.parts.export(p, 'X1', 'stl'))) for p in (FR, FK)}
    scanned = json.load(open(os.path.join(wd(), 'scanned_stl_sha.json')))
    check('scan inputs are the current build: sha256 of the assembly script and .sc as exported (split from this .sc), and every '
          'STL now in the scan folder == the STL the cases were scanned with',
          info['json_sha'] == sha(js) and info['sc_sha'] == sha(sc) and scanned == stl_sha,
          f"script {info['json_sha']} .sc {info['sc_sha']}; exports {exp_sha}; STLs changed since the scan "
          f"{[n for n in stl_sha if scanned.get(n) != stl_sha[n]]}")
    val = json.load(open(os.path.join(wd(), 'validate.json')))
    check(f"kin_v5 == SolidCraft (rigid revolute, no shift: as the CAD): every body's bounding box at {len(val)} driven poses "
          f"(<= {S.TOL} mm), before the split", len(val) == len(S.VAL_POSES) and all(v['worst'][0] <= S.TOL for v in val),
          '; '.join(f"{tuple(v['pose'])}: {v['worst'][0]:.4f} {v['worst'][1]}" for v in val))
    G0, G1 = _groups(12.0, 40.0, 35.0), groups_shift(12.0, 40.0, 35.0)
    d_ = {g: float(np.abs(G1[g][:3, 3] - G0[g][:3, 3]).max()) for g in CHAIN}
    rot = max(float(np.abs(G1[g][:3, :3] - G0[g][:3, :3]).max()) for g in CHAIN)
    uy, uz = shift(12.0)
    check('FE shift wrapper moves the whole fork chain by the shift and nothing else (pose (12, 40, 35))',
          rot < 1e-12 and all(abs(v - max(abs(uy), abs(uz))) < 1e-9 for v in d_.values()) and np.allclose(G1['frame'], G0['frame']),
          f'shift ({uy:.4f}, {uz:.4f}); per group {({k: round(v, 4) for k, v in d_.items()})}')
    cases = {c: json.load(open(os.path.join(wd(), f'case{c}.json'))) for c in range(5)}
    npos = len(S.grid(KEY))
    check(f'scanned {len(scan_p)} pairs (new bodies, changed STLs, fork chain vs frame side closer than {REUSE_GAP} in v5d) over '
          f'{npos} poses x 5 cases; {len(reuse)} other pairs reused from v5d (STLs byte-identical: '
          f'{sum(same.values())}/{len(same)} bodies)',
          all(c['n_poses'] == npos and not c['fails'] for c in cases.values()) and all(same[n] for a, b in reuse for n in (a, b)),
          {c: (v['n_pairs'], len(v['fails']), round(v['seconds'])) for c, v in cases.items()} | {'changed': [n for n, ok in same.items() if not ok]})
    over, touch = [], []
    for c in range(5):
        for k_, v in cases[c]['pairs'].items():
            if v['depth'] <= 0:
                continue
            row = (c, k_, round(v['depth'], 3), [round(x, 1) for x in v['dpose']])
            (touch if v['depth'] <= S.TOL else over).append(row)
    # reused v5d rows: v5d's own log says none of its overlaps exceed TOL
    v5d_over = [(c, k_) for c, pr in v5d.items() for k_, v in pr.items() if v['depth'] > S.TOL
                and tuple(k_.split('|')) in set(reuse) | {tuple(reversed(p)) for p in reuse}]
    check(f'cases 0..4 with the FE shift: no overlap deeper than {S.TOL} in any scanned pair; none in the reused v5d pairs',
          not over and not v5d_over, f'overlaps {over[:8]}; v5d reused {v5d_over[:4]}; touches within tolerance ({len(touch)}) {touch[:6]}')
    allp = {}
    for c in range(5):
        for k_, v in cases[c]['pairs'].items():
            if k_ not in allp or v['min'] < allp[k_][0]:
                allp[k_] = (v['min'], c, v['pose'], v['depth'])
    newmin = {k_: v for k_, v in allp.items() if any(n.split('_')[0] in (FR, FK, 'FOOT', 'LIB-0028') for n in k_.split('|'))
              and kin.group_of(k_.split('|')[0]) != kin.group_of(k_.split('|')[1])}
    fl = {k_: round(v[0], 3) for k_, v in newmin.items() if 'FOOT' in k_ or 'LIB-0028' in k_}
    check('flange, foot and flange screw heads clear every moving part (levers with play included) by >= 0.3',
          all(v >= 0.3 for v in fl.values()), dict(sorted(fl.items(), key=lambda kv: kv[1])[:8]))
    z = json.load(open(os.path.join(wd(), 'zone.json')))
    check(f"leaf zone (box {np.round(z['box'], 2).tolist()}), frame-fixed and moving with the shifted fork, over {z['poses']} poses "
          f"(drawn + 4 play cases): no other body within {z['clear']}", not z['hits'], f"closest {z['closest']}; hits {z['hits']}")
    fx_max = max(float(B.tri[:, :, 0].max()) for n_, (gp, B) in S.BODIES.items() if n_.startswith(FR))
    lev = {n_: float(B.tri[:, :, 0].min()) for n_, (gp, B) in S.BODIES.items() if n_.split('_')[0] in ('GRIP-0224', 'GRIP-0236')}
    pmin = min(pl[0] for pl in v5.SHAFT_PLAY[KEY])
    check(f'end stops of the play only touch: frame at x <= XB {v5.XB}, every lever at x >= XB + 0.5 drawn (play {pmin})',
          fx_max <= v5.XB + 1e-3 and all(x + pmin >= v5.XB - 1e-3 for x in lev.values()), f'frame max x {fx_max:.4f}; levers {lev}')
    with open(logp, 'w') as fh:
        fh.write(f"# scan_v5e.py: {A.assy}, script sha {sha(js)}, .sc sha {sha(sc)}, GRIP-0280 rigid split STL in place of {full}\n")
        fh.write(f"# STL sha256[:16]: {json.dumps(stl_sha)}\n")
        fh.write('# closest 30 scanned pairs over cases 0..4 (min gap, depth, case, pose):\n')
        for k_, v in sorted(allp.items(), key=lambda kv: kv[1][0])[:30]:
            fh.write(f"#   {v[0]:.3f} depth {v[3]:.3f} case {v[1]} at {tuple(round(x, 1) for x in v[2])}  {k_}\n")
        for n, ok, v in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {v}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(open(logp).read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', default='all')
    ap.add_argument('--workers', type=int, default=10)
    ap.add_argument('--cases', default='0,1,2,3,4')
    a = ap.parse_args()
    os.makedirs(wd(), exist_ok=True)
    st = a.stage
    if st in ('all', 'export'):
        S.export(KEY)
    if st in ('all', 'validate'):
        S.load(KEY)
        S.validate(KEY)
    if st in ('all', 'split'):
        split_stage()
    if st in ('all', 'scan'):
        scan(a.workers, list(map(int, a.cases.split(','))))
    if st in ('all', 'zone'):
        zone()
    if st in ('all', 'report'):
        report()


if __name__ == '__main__':
    main()
