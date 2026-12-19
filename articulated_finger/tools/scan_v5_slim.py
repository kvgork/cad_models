"""Dense collision scan with axial play of concept v5_pads_slim: scan_v5.py's method on the slim finger (no PNs).

    python3 articulated_finger/tools/scan_v5_slim.py [design] [--stage all|export|validate|scan|report] [--workers 8]

Same grid (17 sway x 21 MCP x 24 crank = 8568 poses per case, sway inside the model envelope, MCP / crank 0.5 inside their
stops; the crank stops are the slim ones), same play cases (0 drawn, 1..4 the three hand shafts at the ends of their axial
play -0.5 / +0.1 in a covering array), kinematics kin_v5 with the slim model (gen_v5_slim patches gen_v5 / fingerlinks3 on
import: Q, R_E, the re-fitted DIP link P1 / D1). The concept's bodies have no part numbers, so pairs are keyed by body name
(sorted tuples). What is left out, as in scan_v5:
  - brake shoes of the frame on the three shafts (drawn squeeze, as v5b's frame);
  - the play-end face contacts levers / frame back: proved from x extents in report().
The TPU inserts are scanned like every other body (the pads must not hit anything that moves relative to their phalanx).
Report: concepts/v5_pads_slim/cad/<design>.scan.verify.log (ends in N/N PASS).
"""
import argparse
import itertools
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v5_slim as s  # noqa: E402

s.patch_v5()
s.use_pads()
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import kin_v5 as kin  # noqa: E402
import scan_mesh as meshes  # noqa: E402
import scan_v5 as S  # noqa: E402

KEY = 'b'                       # kin / model key: gen_v5.model('b') == M_B (patched to the slim lane)
DESIGN = 'S1_finray'
GROUP = {'frame_G': 'frame', 'fork_U': 'fork', 'cap_U': 'fork', 'link2_L2': 'link2', 'link_dorsal_L1': 'ldors',
         'pin_stub_PIPp': 'middle', 'pin_stub_PIPn': 'middle', 'pin_stub_DIPp': 'distal', 'pin_stub_DIPn': 'distal',
         'pin_tongue_M1': 'middle', 'pin_tongue_D1': 'distal', 'pin_cheek_P1': 'prox', 'crank_p_C': 'crank', 'crank_n_C': 'crank',
         'pin_q_Q': 'prox', 'pin_eb_E': 'crank', 'pin_eb_B': 'crank', 'pin_lug_L0': 'prox', 'pin_lug_L1': 'prox',
         'pin_flex_n': 'prox', 'pin_flex_p': 'prox', 'drive_k0_S': 'drive0', 'lever_V0': 'drive0', 'pin_k_K0': 'drive0',
         'rod_k0_R': 'rod0', 'drive_k1_S': 'drive1', 'lever_V1': 'drive1', 'pin_k_K1': 'drive1', 'rod_k1_R': 'rod1',
         'drive_curl_S': 'drive2', 'lever_curl_V2': 'drive2', 'pin_k_K2': 'drive2', 'rod_curl_R': 'rod2'}


def group_of(n):
    if n in GROUP:
        return GROUP[n]
    if n.startswith(('proximal', 'insert')) and n.endswith('_P'):
        return 'prox'
    if n.startswith(('middle', 'insert')) and n.endswith('_M'):
        return 'middle'
    if n.startswith(('distal', 'insert')) and n.endswith('_D'):
        return 'distal'
    raise KeyError(n)


kin.group_of = group_of
SKIP = {tuple(sorted(('frame_G', d))): 'brake shoe drawn 0.4 into the drum (as v5b; verify_v5 lens volume)'
        for d in ('drive_k0_S', 'drive_k1_S', 'drive_curl_S')}
STOPS = {tuple(sorted(('frame_G', lv))): 'lever on the frame back (shaft at -0.5)' for lv in ('lever_V0', 'lever_V1', 'lever_curl_V2')}
v5.SHAFT_PLAY.setdefault(KEY, v5.SHAFT_PLAY['b'])


def paths(key):
    js = os.path.join(f.ROOT, s.CDIR, 'cad', DESIGN + '.json')
    return None, js, js[:-5] + '.sc', js[:-5] + '.scan.verify.log'


def wdir(key):
    return os.path.join(f.ROOT, '.agent-state', f'scan_v5_slim_{DESIGN}')


def load(key, h=0.25):
    import glob
    S.BODIES.clear()
    S.PAIRS.clear()
    kin.init(key)
    for p in sorted(glob.glob(os.path.join(wdir(key), 'stl', '*.stl'))):
        n = os.path.basename(p)[:-4]
        S.BODIES[n] = (group_of(n), meshes.Body(n, p, h))
    for a, b in itertools.combinations(sorted(S.BODIES), 2):
        pk = tuple(sorted((a, b)))
        if S.BODIES[a][0] == S.BODIES[b][0] or pk in SKIP or pk in STOPS:
            continue
        if len(S.BODIES[a][1].pts) > len(S.BODIES[b][1].pts):
            a, b = b, a
        S.PAIRS.append((a, b))


def report_pairs():
    rp = {'K2 head / knuckle shaft k1': ('pin_k_K2', 'drive_k1_S'), 'K2 head / rod k1': ('pin_k_K2', 'rod_k1_R'),
          'K2 head / knuckle shaft k0': ('pin_k_K2', 'drive_k0_S'), 'rod k0 / knuckle shaft k1': ('rod_k0_R', 'drive_k1_S'),
          'curl lever / cap': ('lever_curl_V2', 'cap_U'), 'curl lever / lever V0': ('lever_curl_V2', 'lever_V0'),
          'curl lever / lever V1': ('lever_curl_V2', 'lever_V1'), 'crank / fork': ('crank_p_C', 'fork_U'),
          'crank n / fork': ('crank_n_C', 'fork_U'), 'pin B / fork': ('pin_eb_B', 'fork_U'), 'dorsal link / fork': ('link_dorsal_L1', 'fork_U'),
          'curl rod / fork': ('rod_curl_R', 'fork_U'), 'curl rod / proximal': ('rod_curl_R', 'proximal-slim_P'),
          'DIP link / proximal': ('link2_L2', 'proximal-slim_P'), 'DIP link / middle': ('link2_L2', 'middle-slim_M'),
          'DIP link / distal': ('link2_L2', 'distal-slim_D'), 'crank / proximal': ('crank_p_C', 'proximal-slim_P')}
    return rp, 'lever_curl_V2'


def report(key):
    _, js, sc, logp = paths(key)
    load(key, 0.25)
    rp, _ = report_pairs()
    info = json.load(open(os.path.join(wdir(key), 'export_info.json')))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))
    check('scan inputs are the current build (sha256 of the script and .sc as exported)',
          info['json_sha'] == S.sha(js) and info['sc_sha'] == S.sha(sc), f"script {info['json_sha']} .sc {info['sc_sha']}")
    val = json.load(open(os.path.join(wdir(key), 'validate.json')))
    check(f'kin_v5 (slim model) == SolidCraft: every body\'s bounding box at {len(val)} driven poses (<= {S.TOL} mm)',
          len(val) == len(S.VAL_POSES) and all(v['worst'][0] <= S.TOL and v['n'] == len(S.BODIES) for v in val),
          '; '.join(f"{tuple(v['pose'])}: {v['worst'][0]:.4f} {v['worst'][1]}" for v in val))
    cases = {c: json.load(open(os.path.join(wdir(key), f'case{c}.json'))) for c in range(5)}
    npos = len(S.grid(key))
    st = S.steps(key)
    check(f'grid: {S.NS[0]} sway x {S.NS[1]} MCP x {S.NS[2]} crank = {npos} poses per case, all reached by the model; steps <= sway {st[0]:.2f}, '
          f'MCP {st[1]:.2f}, crank {st[2]:.2f} deg; crank stops {v5.CRANK_STOP}',
          npos == math.prod(S.NS) and all(c['n_poses'] == npos and not c['fails'] for c in cases.values()),
          {c: (v['n_pairs'], len(v['fails']), round(v['seconds'])) for c, v in cases.items()})
    plays = {c: v['play'] for c, v in cases.items()}
    check('shafts at both ends of their axial play (covering array: every pair of shafts sees all four end combinations)',
          sorted(tuple(np.sign(plays[c][f'ax{i}']) for i in range(3)) for c in range(1, 5)) == sorted(S.COVER), plays)
    over, touch = [], []
    for c in range(1, 5):
        for k_, v in cases[c]['pairs'].items():
            a, b = k_.split('|')
            if v['depth'] <= 0:
                continue
            row = (c, a, b, round(v['depth'], 3), [round(x, 1) for x in v['dpose']])
            (touch if v['depth'] <= S.TOL else over).append(row)
    check(f'cases 1..4: no overlap deeper than {S.TOL} (mesh tolerance) between bodies that move relative to each other '
          '(TPU inserts included); brake shoes on their drums left out', not over,
          f"overlaps ({len(over)}) {over[:10]}; touches within tolerance {touch[:6]}" if over else f"none; touches within tolerance ({len(touch)}): {touch[:8]}")
    fx_max = float(S.BODIES['frame_G'][1].tri[:, :, 0].max())
    lev = {n_: float(S.BODIES[n_][1].tri[:, :, 0].min()) for n_ in ('lever_V0', 'lever_V1', 'lever_curl_V2')}
    pmin = min(pl[0] for pl in v5.SHAFT_PLAY[key])
    check(f'end stops of the play only touch: frame at x <= XB {v5.XB}, every lever at x >= XB + 0.5 drawn (play end {pmin})',
          fx_max <= v5.XB + 1e-3 and all(x + pmin >= v5.XB - 1e-3 for x in lev.values()),
          f"frame max x {fx_max:.4f}; levers min x {({k: round(x, 4) for k, x in lev.items()})}")
    gaps = {}
    for nm, (a, b) in rp.items():
        row = []
        for c in range(5):
            v = cases[c]['pairs'].get(f'{a}|{b}') or cases[c]['pairs'].get(f'{b}|{a}')
            row.append(None if v is None else (round(v['min'], 3), [round(x, 1) for x in v['pose']]))
        gaps[nm] = row
    g = lambda nm, cs: min((r[0] for r in (gaps[nm][c] for c in cs) if r), default=99.0)   # noqa: E731
    check('K2 horn pin head to the upper knuckle shaft: >= 0.7 with worst-case play (v5b user target)',
          g('K2 head / knuckle shaft k1', range(1, 5)) >= 0.7, f"play {g('K2 head / knuckle shaft k1', range(1, 5)):.3f}")
    check('curl lever clears the journal cap and the knuckle levers with play (>= 0.5)',
          all(g(n_, range(1, 5)) >= 0.5 for n_ in ('curl lever / cap', 'curl lever / lever V0', 'curl lever / lever V1')),
          {n_: round(g(n_, range(1, 5)), 3) for n_ in ('curl lever / cap', 'curl lever / lever V0', 'curl lever / lever V1')})
    with open(logp, 'w') as fh:
        fh.write(f"# scan_v5_slim.py {DESIGN}: script sha {S.sha(js)}, .sc sha {S.sha(sc)}\n")
        fh.write('# gaps per case (0 drawn, 1..4 play ' + ' '.join(str(S.COVER[i]) for i in range(4)) + '); "-" = not scanned in that case:\n')
        for nm, row in gaps.items():
            fh.write(f"#   {nm:28s} " + '  '.join('-' if r is None else f"{r[0]:.3f}@{tuple(r[1])}" for r in row) + '\n')
        fh.write('# closest 30 pairs over cases 1..4:\n')
        allp = {}
        for c in range(1, 5):
            for k_, v in cases[c]['pairs'].items():
                if k_ not in allp or v['min'] < allp[k_][0]:
                    allp[k_] = (v['min'], c, v['pose'], v['depth'])
        for k_, v in sorted(allp.items(), key=lambda kv: kv[1][0])[:30]:
            fh.write(f"#   {v[0]:.3f} depth {v[3]:.3f} case {v[1]} at {tuple(round(x, 1) for x in v[2])}  {k_}\n")
        for n, ok, v in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {v}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(open(logp).read())


S.wdir, S.paths, S.load, S.report_pairs, S.report = wdir, paths, load, report_pairs, report
S.SKIP, S.STOPS = SKIP, STOPS


def main():
    global DESIGN
    ap = argparse.ArgumentParser()
    ap.add_argument('design', nargs='?', default=DESIGN)
    ap.add_argument('--stage', default='all')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--cases', default='0,1,2,3,4')
    a = ap.parse_args()
    DESIGN = a.design
    os.makedirs(wdir(KEY), exist_ok=True)
    st = a.stage
    if st in ('all', 'export'):
        S.export(KEY)
    if st in ('all', 'validate'):
        load(KEY)
        S.validate(KEY)
    if st in ('all', 'scan'):
        load(KEY)
        for c in map(int, a.cases.split(',')):
            S.scan_case(KEY, c, a.workers, only_report=(c == 0))
    if st in ('all', 'report'):
        report(KEY)


if __name__ == '__main__':
    main()
