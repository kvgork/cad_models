"""Dense collision scan of the v5c thumb kit with axial play: scan_v5.py's method on GRIP-9029.

    python3 articulated_finger/tools/scan_v5c.py [--stage all|export|validate|scan|report] [--workers 10]

Same grid (17 sway x 21 MCP x 24 crank = 8568 poses per case), same play cases (0 drawn, 1..4 the three hand shafts at
the ends of their axial play -0.5 / +0.1 in a covering array), same kinematics (kin_v5, model gen_v5.M_B: the v5b X2
finger, shafts and rods are the same parts in the same places). What differs from v5b (scan_v5.py b):
  - frame GRIP-0239 (27 wide, no dovetail, screw holes) and base GRIP-0242 (rigid to it) in the frame group;
  - knobs GRIP-0240 (x2) / GRIP-0241 ride with their shafts (drive groups), 0.5 behind the frame back: their play-end
    contact with the frame is a face contact, proved from x extents (frame and base x <= XB, knobs x >= XB + 0.5);
  - the brake shoes (frame) on the three shafts are left out (drawn squeeze, verify_v5c checks the lens volume).
Report: <vdir>/cad/GRIP-9029_assy-thumb-manual.scan.verify.log (ends in N/N PASS; scan inputs = sha256 of script / .sc).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v5 as v5  # noqa: E402
import gen_v5c as gc  # noqa: E402
import kin_v5 as kin  # noqa: E402
import scan_v5 as S  # noqa: E402

KEY = 'c'
FR, BASE, KNOB, CKNOB = gc.PN_C['frame'], gc.PN_C['base'], gc.PN_C['lever'], gc.PN_C['lever_curl']
v5.SHAFT_PLAY[KEY] = v5.SHAFT_PLAY['b']
_model = v5.model
v5.model = lambda key: v5.M_B if key == KEY else _model(key)
kin.GROUP_OF.update({FR: 'frame', BASE: 'frame', CKNOB: 'drive2'})
_group_of = kin.group_of


def group_of(body):
    pn, inst = body.split('_')[0], body.rsplit('_', 1)[1]
    if pn == KNOB:
        return f'drive{inst[1]}'
    return _group_of(body)


kin.group_of = group_of
S.SKIP = {tuple(sorted((FR, d))): 'brake shoe drawn 0.4 into the drum (verify_v5c checks its lens volume)' for d in ('GRIP-0221', 'GRIP-0222', 'GRIP-0223')}
S.STOPS = {(FR, KNOB): 'knuckle knob on the frame back (shaft at -0.5)', (FR, CKNOB): 'curl knob sleeve on the frame back (shaft at -0.5)'}
S.kit = lambda key: gc.build()[0]


def report_pairs():
    names = sorted(S.BODIES)
    pick = lambda pn, inst=None: next(n for n in names if n.startswith(pn) and (inst is None or n.endswith('_' + inst)))   # noqa: E731
    rp = {'K2 head / 0222 arm': (pick('GRIP-0215', 'K2'), pick('GRIP-0222')),
          'K2 head / 0209 rod': (pick('GRIP-0215', 'K2'), pick('GRIP-0209')),
          'rod 0208 / 0222 arm': (pick('GRIP-0208'), pick('GRIP-0222')),
          'curl knob / cap 0204': (pick(CKNOB, 'V2'), pick('GRIP-0204')),
          'curl knob / knob V0': (pick(CKNOB, 'V2'), pick(KNOB, 'V0')),
          'curl knob / knob V1': (pick(CKNOB, 'V2'), pick(KNOB, 'V1')),
          'knob V0 / knob V1': (pick(KNOB, 'V0'), pick(KNOB, 'V1'))}
    return rp, CKNOB


def report(key):
    A, js, sc, logp = S.paths(key)
    S.load(key, 0.25)
    rp, _ = report_pairs()
    info = json.load(open(os.path.join(S.wdir(key), 'export_info.json')))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))
    check('scan inputs are the current build (sha256 of the assembly script and .sc as exported)',
          info['json_sha'] == S.sha(js) and info['sc_sha'] == S.sha(sc), f"script {info['json_sha']} .sc {info['sc_sha']}")
    val = json.load(open(os.path.join(S.wdir(key), 'validate.json')))
    check(f'kin_v5 == SolidCraft: every body\'s bounding box at {len(val)} driven poses (<= {S.TOL} mm)',
          len(val) == len(S.VAL_POSES) and all(v['worst'][0] <= S.TOL and v['n'] == len(S.BODIES) for v in val),
          '; '.join(f"{tuple(v['pose'])}: {v['worst'][0]:.4f} {v['worst'][1]}" for v in val))
    cases = {c: json.load(open(os.path.join(S.wdir(key), f'case{c}.json'))) for c in range(5)}
    npos = len(S.grid(key))
    st = S.steps(key)
    check(f'grid: {S.NS[0]} sway x {S.NS[1]} MCP x {S.NS[2]} crank = {npos} poses per case, all reached by the model; steps <= sway {st[0]:.2f}, '
          f'MCP {st[1]:.2f}, crank {st[2]:.2f} deg; sway within the design envelope (+-min(sway_max(MCP), {v5.SWAY_STOP[1] - S.IN_S}))',
          npos == math.prod(S.NS) and all(c['n_poses'] == npos and not c['fails'] for c in cases.values()),
          {c: (v['n_pairs'], len(v['fails']), round(v['seconds'])) for c, v in cases.items()})
    plays = {c: v['play'] for c, v in cases.items()}
    check('shafts at both ends of their axial play (covering array: every pair of shafts sees all four end combinations)',
          sorted(tuple(np.sign(plays[c][f'ax{i}']) for i in range(3)) for c in range(1, 5)) == sorted(S.COVER), plays)
    over, stops, touch = [], [], []
    for c in range(1, 5):
        for k_, v in cases[c]['pairs'].items():
            a, b = k_.split('|')
            pk = tuple(sorted((a.split('_')[0], b.split('_')[0])))
            if v['depth'] <= 0:
                continue
            row = (c, a, b, round(v['depth'], 3), [round(x, 1) for x in v['dpose']])
            if pk in S.STOPS:
                stops.append(row)
            elif v['depth'] <= S.TOL:
                touch.append(row)
            else:
                over.append(row)
    check(f'cases 1..4: no overlap deeper than {S.TOL} (mesh tolerance) between parts that move relative to each other; brake shoes on '
          'their drums left out (verify_v5c)', not over,
          f"overlaps {over[:8]}; touches within tolerance {touch[:8]}" if over else f"none; touches within tolerance ({len(touch)}): {touch[:8]}")
    fx_max = max(float(B.tri[:, :, 0].max()) for n_, (gp, B) in S.BODIES.items() if n_.split('_')[0] in (FR, BASE))
    lev = {n_: float(B.tri[:, :, 0].min()) for n_, (gp, B) in S.BODIES.items() if n_.split('_')[0] in (KNOB, CKNOB)}
    pmin = min(pl[0] for pl in v5.SHAFT_PLAY[key])
    check(f'end stops of the play only touch: frame and base lie at x <= XB {v5.XB} and every knob at x >= XB + 0.5 drawn, '
          f'so at the play end {pmin} they meet face to face and cannot overlap (these pairs are not meshed)',
          fx_max <= v5.XB + 1e-3 and all(x + pmin >= v5.XB - 1e-3 for x in lev.values()) and len(lev) == 3 and not stops,
          f"frame / base max x {fx_max:.4f}; knobs min x {{{', '.join(f'{k.split(chr(95))[0]}_{k[-2:]}: {x:.4f}' for k, x in lev.items())}}}; meshed stop rows {stops[:4]}")
    gaps = {}
    for nm, (a, b) in rp.items():
        row = []
        for c in range(5):
            v = cases[c]['pairs'].get(f'{a}|{b}') or cases[c]['pairs'].get(f'{b}|{a}')
            row.append(None if v is None else (round(v['min'], 3), [round(x, 1) for x in v['pose']]))
        gaps[nm] = row
    g = lambda nm, cs: min((r[0] for r in (gaps[nm][c] for c in cs) if r), default=99.0)   # noqa: E731
    check('K2 horn pin head to the upper knuckle shaft arm (GRIP-0222): >= 1.3 drawn, >= 0.7 with worst-case play (v5b X2 target, same parts)',
          g('K2 head / 0222 arm', [0]) >= 1.3 and g('K2 head / 0222 arm', range(1, 5)) >= 0.7,
          f"drawn {g('K2 head / 0222 arm', [0]):.3f}, play {g('K2 head / 0222 arm', range(1, 5)):.3f}")
    sub = ['curl knob / cap 0204', 'curl knob / knob V0', 'curl knob / knob V1', 'knob V0 / knob V1']
    check('knobs clear the journal cap and each other with play (>= 0.5: inputs >= 0.5 apart after play)',
          all(g(n_, range(5)) >= 0.5 for n_ in sub), {n_: round(g(n_, range(5)), 3) for n_ in sub})
    bm = {}
    for c in range(1, 5):
        for k_, v in cases[c]['pairs'].items():
            a, b = k_.split('|')
            if BASE in (a.split('_')[0], b.split('_')[0]) and (k_ not in bm or v['min'] < bm[k_][0]):
                bm[k_] = (round(v['min'], 3), c)
    bmin = min(bm.values()) if bm else (None, None)
    check('base GRIP-0242 against every moving part with play: >= 0.5 (it sits beside the frame, away from the rods, arms and finger)',
          bm and bmin[0] >= 0.5, f"closest {bmin} ({min(bm, key=lambda k: bm[k][0]) if bm else None}); {len(bm)} pairs")
    with open(logp, 'w') as fh:
        fh.write(f"# scan_v5c.py: {A.assy}, script sha {S.sha(js)}, .sc sha {S.sha(sc)}\n")
        fh.write('# gaps per case (0 drawn, 1..4 play ' + ' '.join(str(S.COVER[i]) for i in range(4)) + '):\n')
        for nm, row in gaps.items():
            fh.write(f"#   {nm:28s} " + '  '.join('-' if r is None else f"{r[0]:.3f}@{tuple(r[1])}" for r in row) + '\n')
        fh.write('# closest 25 pairs over cases 1..4:\n')
        allp = {}
        for c in range(1, 5):
            for k_, v in cases[c]['pairs'].items():
                if k_ not in allp or v['min'] < allp[k_][0]:
                    allp[k_] = (v['min'], c, v['pose'], v['depth'])
        for k_, v in sorted(allp.items(), key=lambda kv: kv[1][0])[:25]:
            fh.write(f"#   {v[0]:.3f} depth {v[3]:.3f} case {v[1]} at {tuple(round(x, 1) for x in v[2])}  {k_}\n")
        for n, ok, v in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {v}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(open(logp).read())


S.report_pairs = report_pairs
S.report = report

if __name__ == '__main__':
    sys.argv = [sys.argv[0], KEY] + sys.argv[1:]
    S.main()
