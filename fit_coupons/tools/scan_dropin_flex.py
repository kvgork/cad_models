"""v5e collision scan rerun with the drop-in R2D fork GRIP-0321 in place of GRIP-0280 (fit_coupons v3e).

    python3 -u fit_coupons/tools/scan_dropin_flex.py [--stage all|split|prep|scan|zone|report] [--workers 10]

Why: GRIP-0321 has GRIP-0280's outside, but its FE pivot shift differs from XSC's by up to 0.279 mm, more than some gaps
in the v5e scan (0.185 socket vs GRIP-0280, 0.151 at the stop). So the whole v5e scan (scan_v5e.py: every finger part on
the shifted fork group, 1700+ poses x 5 play cases) is repeated with the R2D shift curve (dropinflex.py) and GRIP-0321's
rigid / fixed split. v5e itself is not touched: scan_v5e's work folder is copied to .agent-state/scan_v3e, its
GRIP-0280 STL is replaced by GRIP-0321's rigid portion (same file name, so the same kinematic group) and FOOT by GRIP-0321's
foot + flange, and the log goes to the v3e folder.
  - split: GRIP-0321 (from the v3e .sc) as rigid = part minus the foot box, minus |y| < 9.95 between the foot top zg and
    zf, minus the two slots (the leaves' fork halves); fixed = the part behind x 16.4 below zg (split_v5e's rule).
  - scan / zone: scan_v5e.scan / zone with S.wdir -> scan_v3e and scan_v5e's shift curve -> R2D's (PLA, unloaded).
  - report: <v3e>/cad/GRIP-9040_assy-finger-sway-dropin-coupons.v5e-scan.verify.log.
"""
import argparse
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
AF = os.path.join(ROOT, 'articulated_finger', 'tools')
sys.path.insert(0, HERE)
sys.path.insert(0, AF)
import scan_v5e as E  # noqa: E402  (applies the v5e kin patches on import)
import scan_v5 as S  # noqa: E402
import kin_v5 as kin  # noqa: E402
import gen_v5e as ge  # noqa: E402
import finger_common as f  # noqa: E402
import gen_v5_flex as gx  # noqa: E402
import dropinflex as dx  # noqa: E402
import gen_dropin_flex as gen  # noqa: E402

WD = os.path.join(ROOT, '.agent-state', 'scan_v3e')
SRC = os.path.join(ROOT, '.agent-state', 'scan_v5e')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
NEW = gen.fname('fork')
SC = os.path.join(ROOT, gen.VDIR, 'cad', gen.parts.fname(gen.ASSY) + '.sc')
JS = SC[:-3] + '.json'
LOG = SC[:-3] + '.v5e-scan.verify.log'
V5E_LOG = os.path.join(ROOT, ge.VDIR, 'cad', f.parts.fname(ge.ASSY) + '.scan.verify.log')
NAMES = {'rigid': 'SPLIT-RIGID', 'fixed': 'SPLIT-FIXED'}
X0 = 16.4

_wdir = S.wdir
S.wdir = lambda key: WD if key == E.KEY else _wdir(key)


def r2d_curve():
    return np.array(json.load(open(dx.OUT))['r2d']['curve'], float)


E._CUR = r2d_curve()


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def split_cmds(rel):
    V = dx.V
    zg, zf = V['zg'], V['zf']
    f.cmds.clear()
    c = f.c
    c("component.activate", component=0)
    for nm in NAMES.values():
        c("solid.move", bodies=[NEW], translate=[0, 0, 0], copy=True, body_name=nm, name=f"{nm}_copy")
    big = (-30.0, 30.0)
    R = NAMES['rigid']
    f.box((X0, 40.0), big, (dx.ZM - 30.0, dx.ZM + zg + 0.3), "cut", R, "rigid_foot_box")
    f.box((X0, 40.0), (-9.95, 9.95), (dx.ZM + zg - 0.01, dx.ZM + zf), "cut", R, "rigid_leaf_box")
    for s_, poly in zip('pn', dx.slots()):
        gx.prism_yz(gx.wz(poly), X0, 40.0, "cut", R, f"rigid_slot_{s_}")
    F_ = NAMES['fixed']
    f.box((-10.0, X0), big, (0.0, 120.0), "cut", F_, "fixed_front_box")
    f.box((X0 - 0.01, 40.0), big, (dx.ZM + zg, dx.ZM + 40.0), "cut", F_, "fixed_top_box")
    return list(f.cmds)


def split_stage():
    sd = os.path.join(WD, 'split_v3e')
    os.makedirs(sd, exist_ok=True)
    rel = os.path.relpath(sd, ROOT)
    sp = os.path.join(sd, 'split.json')
    json.dump(split_cmds(rel), open(sp, 'w'), indent=0)
    so = os.path.join(sd, 'split.sc')
    subprocess.run(CAP + ['solidcraft-cli', 'run', os.path.relpath(sp, ROOT), '--in', os.path.relpath(SC, ROOT), '--save',
                          os.path.relpath(so, ROOT)], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    ev = json.loads(subprocess.run(['solidcraft-cli', 'eval', os.path.relpath(so, ROOT)], cwd=ROOT, capture_output=True, text=True,
                                   check=True).stdout)
    names = {k: [b['name'] for b in ev['bodies'] if b['name'].startswith(nm)] for k, nm in NAMES.items()}
    assert all(len(v) == 1 for v in names.values()), names
    ex = [{"command": "file.export_stl", "params": {"path": f"{rel}/{k}.stl", "bodies": names[k], "chord": 0.01}} for k in NAMES]
    ep = os.path.join(sd, 'export.json')
    json.dump(ex, open(ep, 'w'))
    subprocess.run(CAP + ['solidcraft-cli', 'run', os.path.relpath(ep, ROOT), '--in', os.path.relpath(so, ROOT)], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    vol = {k: next(b['volume_mm3'] for b in ev['bodies'] if b['name'] == names[k][0]) for k in NAMES}
    vol['full'] = next(b['volume_mm3'] for b in ev['bodies'] if b['name'] == NEW)
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not f.sweep_noop(t)]
    info = dict(volumes=vol, flagged=bad, sc_sha=sha(SC), json_sha=sha(JS))
    json.dump(info, open(os.path.join(sd, 'split_info.json'), 'w'), indent=0)
    print('split', info, flush=True)
    assert not bad, bad


def prep_stage():
    """Copy scan_v5e's work folder (once) and put GRIP-0321's split STLs in place of GRIP-0280's."""
    if not os.path.exists(os.path.join(WD, 'stl')):
        for p in glob.glob(os.path.join(SRC, '*')):
            n = os.path.basename(p)
            if n in ('full', 'split') or n.startswith('val_') or n.startswith('case'):
                continue
            (shutil.copytree if os.path.isdir(p) else shutil.copy)(p, os.path.join(WD, n))
    sd = os.path.join(WD, 'split_v3e')
    st = os.path.join(WD, 'stl')
    rig = glob.glob(os.path.join(st, f'{E.FK}_*.stl'))
    assert len(rig) == 1, rig
    shutil.copy(os.path.join(sd, 'rigid.stl'), rig[0])
    shutil.copy(os.path.join(sd, 'fixed.stl'), os.path.join(st, 'FOOT_foot-flange_U.stl'))
    src_sha = {os.path.basename(p): sha(p) for p in glob.glob(os.path.join(SRC, 'stl', '*.stl'))}
    now = {os.path.basename(p): sha(p) for p in glob.glob(os.path.join(st, '*.stl'))}
    diff = sorted(n for n in now if now[n] != src_sha.get(n))
    json.dump(dict(changed=diff, src=src_sha, now=now), open(os.path.join(WD, 'prep_v3e.json'), 'w'), indent=0)
    print('prep: STLs differing from scan_v5e', diff, flush=True)


def report():
    S.load(E.KEY, 0.25)
    scan_p, reuse, same, v5d = E.plan()
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))
    sd = os.path.join(WD, 'split_v3e')
    info = json.load(open(os.path.join(sd, 'split_info.json')))
    prep = json.load(open(os.path.join(WD, 'prep_v3e.json')))
    stl_sha = {os.path.basename(p)[:-4]: sha(p) for p in sorted(glob.glob(os.path.join(WD, 'stl', '*.stl')))}
    scanned = json.load(open(os.path.join(WD, 'scanned_stl_sha.json')))
    check('scan inputs: GRIP-0321 split from the current v3e .sc / script (sha256), the STLs scanned == the STLs now in '
          'scan_v3e, and only the two GRIP-0280 STLs (rigid, FOOT) differ from v5e\'s scan folder',
          info['sc_sha'] == sha(SC) and info['json_sha'] == sha(JS) and scanned == stl_sha
          and sorted(prep['changed']) == sorted([f'{os.path.basename(glob.glob(os.path.join(WD, "stl", E.FK + "_*.stl"))[0])}',
                                                 'FOOT_foot-flange_U.stl']),
          f"split volumes {info['volumes']}; changed {prep['changed']}")
    G0, G1 = E._groups(12.0, 40.0, 35.0), E.groups_shift(12.0, 40.0, 35.0)
    d_ = {g: float(np.abs(G1[g][:3, 3] - G0[g][:3, 3]).max()) for g in E.CHAIN}
    uy, uz = E.shift(12.0)
    cur = r2d_curve()
    check('shift wrapper uses the R2D curve (dropinflex PLA, unloaded; kin sway s = flexsway phi -s) and moves the fork chain by it',
          np.allclose(E._CUR, cur) and all(abs(v - max(abs(uy), abs(uz))) < 1e-9 for v in d_.values()),
          f'shift at sway 12: ({uy:.4f}, {uz:.4f}); max |shift| over +-20 '
          f'{float(np.abs(cur[np.abs(cur[:, 0]) <= 20.0][:, 1:3]).max()):.4f} (XSC 0.233)')
    cases = {c: json.load(open(os.path.join(WD, f'case{c}.json'))) for c in range(5)}
    npos = len(S.grid(E.KEY))
    check(f'scanned {len(scan_p)} pairs over {npos} poses x 5 cases (every pair with GRIP-0279, GRIP-0321 rigid, FOOT, '
          f'LIB-0028, and the fork chain vs frame side pairs closer than {E.REUSE_GAP} in v5d); {len(reuse)} other pairs reused '
          f'from v5d (byte-identical STLs; R2D shift <= 0.071 < {E.REUSE_GAP})',
          all(c['n_poses'] == npos and not c['fails'] for c in cases.values()) and all(same[n] for a, b in reuse for n in (a, b)),
          {c: (v['n_pairs'], len(v['fails']), round(v['seconds'])) for c, v in cases.items()})
    over, touch = [], []
    for c in range(5):
        for k_, v in cases[c]['pairs'].items():
            if v['depth'] <= 0:
                continue
            row = (c, k_, round(v['depth'], 3), [round(x, 1) for x in v['dpose']])
            (touch if v['depth'] <= S.TOL else over).append(row)
    v5d_over = [(c, k_) for c, pr in v5d.items() for k_, v in pr.items() if v['depth'] > S.TOL
                and tuple(k_.split('|')) in set(reuse) | {tuple(reversed(p)) for p in reuse}]
    check(f'cases 0..4 with the R2D shift: no overlap deeper than {S.TOL} in any scanned pair; none in the reused v5d pairs',
          not over and not v5d_over, f'overlaps {over[:8]}; v5d reused {v5d_over[:4]}; touches within tolerance ({len(touch)}) {touch[:6]}')
    allp = {}
    for c in range(5):
        for k_, v in cases[c]['pairs'].items():
            if k_ not in allp or v['min'] < allp[k_][0]:
                allp[k_] = (v['min'], c, v['pose'], v['depth'])
    newmin = {k_: v for k_, v in allp.items() if any(n.split('_')[0] in (E.FR, E.FK, 'FOOT', 'LIB-0028') for n in k_.split('|'))
              and kin.group_of(k_.split('|')[0]) != kin.group_of(k_.split('|')[1])}
    fl = {k_: round(v[0], 3) for k_, v in newmin.items() if 'FOOT' in k_ or 'LIB-0028' in k_}
    check('flange, foot and flange screw heads clear every moving part (levers with play included) by >= 0.3',
          all(v >= 0.3 for v in fl.values()), dict(sorted(fl.items(), key=lambda kv: kv[1])[:8]))
    z = json.load(open(os.path.join(WD, 'zone.json')))
    check(f"leaf zone (box {np.round(z['box'], 2).tolist()}), frame-fixed and moving with the shifted fork, over {z['poses']} poses: "
          f"no other body within {z['clear']}", not z['hits'], f"closest {z['closest']}; hits {z['hits']}")
    old = {}
    if os.path.exists(V5E_LOG):
        for ln in open(V5E_LOG):
            if ln.startswith('#   '):
                p = ln.split()
                old[p[-1]] = float(p[1])
    cmp_ = [(k_, round(v[0], 3), old.get(k_)) for k_, v in sorted(allp.items(), key=lambda kv: kv[1][0])[:12]]
    info_rows = [f"closest pairs now vs the v5e scan log (GRIP-0280 = GRIP-0321's rigid split here): {cmp_}"]
    with open(LOG, 'w') as fh:
        fh.write(f"# scan_dropin_flex.py: v5e kit (GRIP-9032) with GRIP-0321 (R2D drop-in) in place of GRIP-0280; v3e script sha "
                 f"{sha(JS)}, .sc sha {sha(SC)}; work folder .agent-state/scan_v3e (copy of scan_v5e)\n")
        fh.write(f"# STL sha256[:16]: {json.dumps(stl_sha)}\n")
        fh.write('# closest 30 scanned pairs over cases 0..4 (min gap, depth, case, pose):\n')
        for k_, v in sorted(allp.items(), key=lambda kv: kv[1][0])[:30]:
            fh.write(f"#   {v[0]:.3f} depth {v[3]:.3f} case {v[1]} at {tuple(round(x, 1) for x in v[2])}  {k_}\n")
        for r in info_rows:
            fh.write(f"INFO  {r}\n")
        for n, ok, v in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {v}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(open(LOG).read(), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', default='all')
    ap.add_argument('--workers', type=int, default=10)
    ap.add_argument('--cases', default='0,1,2,3,4')
    a = ap.parse_args()
    os.makedirs(WD, exist_ok=True)
    st = a.stage
    if st in ('all', 'split'):
        split_stage()
    if st in ('all', 'prep'):
        prep_stage()
    if st in ('all', 'scan'):
        E.scan(a.workers, list(map(int, a.cases.split(','))))
    if st in ('all', 'zone'):
        E.zone()
    if st in ('all', 'report'):
        report()
    print('EXIT 0', flush=True)


if __name__ == '__main__':
    main()
