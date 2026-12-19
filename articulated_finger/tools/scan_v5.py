"""Dense collision scan of a v5 kit with axial play: a standing check (v5b, 2026-12-11).

    python3 articulated_finger/tools/scan_v5.py b [--stage all|export|validate|scan|report] [--workers 10]

Why: the 16-pose verify (verify_v5.py) checks the drawn parts at a few poses. Building v5b the user hit two collisions
it could not see: the curl hand shaft GRIP-0223 slid 5 mm toward the palm (its lever sat 5 mm behind the frame), so its
horn pin hit the upper knuckle shaft's arm, and its lever hit the journal cap. This scan drives the analytic model
(kin_v5, gen_v5.model) over a dense grid of every input combination with every hand shaft at both ends of its axial play
and measures the exact surface distance / overlap depth of every pair of parts that move relative to each other
(scan_mesh: STLs in the assembly frame, sampled at 0.25 mm, exact point-triangle distances, winding-number overlap).

Stages (all by default; work files in .agent-state/scan_v5<key>/, not in the repo):
  export    every printed body of the built .sc as an STL in the assembly frame (chord 0.01)
  validate  SolidCraft drives the .sc to two poses; each body's bounding box == kin_v5's transform of its STL (<= 0.02)
  scan      grid: 17 sway x 21 MCP x 24 crank = 8568 poses per case, sway scaled to the design envelope at each MCP
            (+-min(model sway_max, sway stop - 1), as verify_v5), MCP 0.5 inside its stops, crank 0.5 inside its stops.
            Cases: 0 = drawn (the reported pairs only); 1..4 = the shafts at the ends of their play, a covering array
            (each pair of shafts sees all four end combinations): (-,-,-) (-,+,+) (+,-,+) (+,+,-). Case 1 scans every
            pair; cases 2..4 every pair with a shaft, lever, K pin or rod in it (nothing else moves with the play).
  report    merge, apply the criteria, write <vdir>/cad/<ASSY>.scan.verify.log (ends in N/N PASS; tools/audit.py)

Criteria: 0 overlaps deeper than the mesh tolerance (TOL, 2 x chord) between parts that move relative to each other,
except the brake shoes on their drums (drawn squeeze, checked by verify_v5) and the designed end stops of the play
(lever hubs on the frame back at -0.5, flanges on the frame front at +0.1); the named pairs' gaps (user targets).
"""
import argparse
import glob
import hashlib
import itertools
import json
import math
import multiprocessing as mp
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import kin_v5 as kin  # noqa: E402
import scan_mesh as meshes  # noqa: E402

ROOT = f.ROOT
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
CHORD = 0.01
TOL = 2 * CHORD                 # overlap depth below this is tessellation (two surfaces, 0.01 chord each)
THR = 0.30                      # poses closer than this are listed per pair
NS = (17, 21, 24)               # sway, MCP, crank grid points
IN, IN_S = 0.5, 1.0             # as verify_v5: inside the MCP / crank stops, inside the sway stop
SKIP = {  # body pairs never scanned, with the reason
    ('GRIP-0220', 'GRIP-0221'): 'brake shoe drawn 0.4 into the drum (verify_v5 checks its lens volume)',
    ('GRIP-0220', 'GRIP-0222'): 'brake shoe drawn 0.4 into the drum (verify_v5 checks its lens volume)',
    ('GRIP-0220', 'GRIP-0223'): 'brake shoe drawn 0.4 into the drum (verify_v5 checks its lens volume)',
}
STOPS = {  # designed contacts at the ends of the play: (frame, part) -> the play end where they touch. Not meshed: a planar
    #       face contact at every pose makes the winding test run on the whole frame (2/3 of the scan time); report()
    #       proves them from x extents instead (frame entirely at x <= XB, each lever at x >= XB + 0.5 drawn)
    ('GRIP-0220', 'GRIP-0224'): 'lever hub on the frame back (shaft at -0.5)',
    ('GRIP-0220', 'GRIP-0236'): 'curl lever sleeve on the frame back (shaft at -0.5)',
}
COVER = [(-1, -1, -1), (-1, 1, 1), (1, -1, 1), (1, 1, -1)]   # strength-2 covering array of the three shafts' play ends
MOVING = {'drive0', 'drive1', 'drive2', 'rod0', 'rod1', 'rod2'}
BODIES, PAIRS = {}, []


def wdir(key):
    return os.path.join(ROOT, '.agent-state', f'scan_v5{key}')


def kit(key):
    A, _ = v5.build(key)
    return A


def paths(key):
    A = kit(key)
    js = os.path.join(ROOT, A.vdir, 'cad', f.parts.fname(A.assy) + '.json')
    return A, js, js[:-5] + '.sc', js[:-5] + '.scan.verify.log'


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


# ---------------------------------------------------------------- stage: export
def export(key):
    A, js, sc, _ = paths(key)
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    names = [b['name'] for b in ev['bodies'] if not b['name'].startswith('SJ-')]
    out = os.path.join(wdir(key), 'stl')
    os.makedirs(out, exist_ok=True)
    for p in glob.glob(os.path.join(out, '*.stl')):
        os.remove(p)
    rel = os.path.relpath(out, ROOT)
    cmds = [{"command": "file.export_stl", "params": {"path": f"{rel}/{n}.stl", "bodies": [n], "chord": CHORD}} for n in names]
    sp = os.path.join(wdir(key), 'export.json')
    json.dump(cmds, open(sp, 'w'))
    cli('run', os.path.relpath(sp, ROOT), '--in', os.path.relpath(sc, ROOT), check=True, stdout=subprocess.DEVNULL)
    vol = {b['name']: b['volume_mm3'] for b in ev['bodies']}
    json.dump({'sc_sha': sha(sc), 'json_sha': sha(js), 'volumes': vol, 'bboxes': {b['name']: b['bbox'] for b in ev['bodies']}},
              open(os.path.join(wdir(key), 'export_info.json'), 'w'))
    print(f'exported {len(names)} bodies')


def load(key, h=0.25):
    BODIES.clear()
    PAIRS.clear()
    kin.init(key)
    for p in sorted(glob.glob(os.path.join(wdir(key), 'stl', '*.stl'))):
        n = os.path.basename(p)[:-4]
        BODIES[n] = (kin.group_of(n), meshes.Body(n, p, h))
    for a, b in itertools.combinations(sorted(BODIES), 2):
        pk = tuple(sorted((a.split('_')[0], b.split('_')[0])))
        if BODIES[a][0] == BODIES[b][0] or pk in SKIP or pk in STOPS:      # STOPS: proved by x extents in report()
            continue
        if len(BODIES[a][1].pts) > len(BODIES[b][1].pts):        # query with the body that has fewer points
            a, b = b, a
        PAIRS.append((a, b))


# ---------------------------------------------------------------- stage: validate (kin_v5 == SolidCraft)
VAL_POSES = [(12.0, 40.0, 35.0), (-8.0, 75.0, 50.0)]


def validate(key):
    A, js, sc, _ = paths(key)
    kin.init(key)
    lim = v5.limits()
    res = []
    for j, (s_, m_, k_) in enumerate(VAL_POSES):
        L = lambda n, lo, hi: {"command": "joint.limits", "params": {"joint": n, "min": lo, "max": hi}}  # noqa: E731
        D = lambda n, v: {"command": "joint.drive", "params": {"joint": n, "value": v}}  # noqa: E731
        cm = [L("SWAY", 0, 0), L("CRANK", 0, 0), L("MCP", *lim['MCP']), D("MCP", m_), L("MCP", m_, m_), L("CRANK", *lim['CRANK']),
              D("CRANK", k_), L("CRANK", k_, k_), L("SWAY", *lim['SWAY']), D("SWAY", s_),
              {"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}]
        sp = os.path.join(wdir(key), f'val_{j}.json')
        json.dump(cm, open(sp, 'w'))
        out = os.path.join(wdir(key), f'val_{j}.sc')
        cli('run', os.path.relpath(sp, ROOT), '--in', os.path.relpath(sc, ROOT), '--save', os.path.relpath(out, ROOT), check=True,
            stdout=subprocess.DEVNULL)
        ev = json.loads(cli('eval', os.path.relpath(out, ROOT), capture_output=True, text=True, check=True).stdout)
        bb = {b['name']: b['bbox'] for b in ev['bodies'] if not b['name'].startswith('SJ-')}
        G = kin.groups(s_, m_, k_)
        worst = (0.0, None)
        for p in sorted(glob.glob(os.path.join(wdir(key), 'stl', '*.stl'))):
            n = os.path.basename(p)[:-4]
            t = meshes.read_stl(p).reshape(-1, 3)
            T_ = G[kin.group_of(n)]
            q = t @ T_[:3, :3].T + T_[:3, 3]
            e = max(np.abs(q.min(0) - bb[n]['min']).max(), np.abs(q.max(0) - bb[n]['max']).max())
            if e > worst[0]:
                worst = (float(e), n)
        res.append({'pose': (s_, m_, k_), 'worst': worst, 'n': len(bb)})
        print('validate', (s_, m_, k_), worst)
    json.dump(res, open(os.path.join(wdir(key), 'validate.json'), 'w'))


# ---------------------------------------------------------------- stage: scan
def grid(key):
    M = v5.model(key)
    lim = v5.limits()
    mc = np.linspace(lim['MCP'][0] + IN, lim['MCP'][1] - IN, NS[1])
    kk = np.linspace(lim['CRANK'][0] + IN, lim['CRANK'][1] - IN, NS[2])
    out = []
    for m in mc:
        sm = min(M.sway_max(float(m)), v5.SWAY_STOP[1] - IN_S)
        for s in np.linspace(-sm, sm, NS[0]):
            for k in kk:
                out.append((float(s), float(m), float(k)))
    return out


def steps(key):
    M = v5.model(key)
    lim = v5.limits()
    sm0 = min(M.sway_max(lim['MCP'][0] + IN), v5.SWAY_STOP[1] - IN_S)
    return (2 * sm0 / (NS[0] - 1), (lim['MCP'][1] - lim['MCP'][0] - 2 * IN) / (NS[1] - 1),
            (lim['CRANK'][1] - lim['CRANK'][0] - 2 * IN) / (NS[2] - 1))


CACHE = {}


def cached(a, b, TA, TB):
    Rl = np.linalg.inv(TB) @ TA
    key = (a, b, tuple(np.round(Rl[:3, :4].ravel(), 6)))
    if key not in CACHE:
        if len(CACHE) > 20000:
            CACHE.clear()
        A, B = BODIES[a][1], BODIES[b][1]
        d1, dep1, w1 = meshes.pair_distance(A, B, np.eye(4), np.linalg.inv(Rl))
        d, dep, w = d1, dep1, w1
        if d1 is not None and d1 < 1.0:
            d2, dep2, w2 = meshes.pair_distance(B, A, np.linalg.inv(Rl), np.eye(4))
            if d2 is not None:
                if d2 < d:
                    d, w = d2, w2
                dep = max(dep, dep2)
        CACHE[key] = (d, dep, w)
    d, dep, w = CACHE[key]
    if w is not None:
        w = (TA @ np.append(w, 1.0))[:3]
    return d, dep, w


_PAIRS = None


def _init_worker(pairs):
    global _PAIRS
    _PAIRS = pairs


def one(args):
    pose, play = args
    try:
        G = kin.groups(*pose, play=play)
    except Exception as e:  # rod cannot reach
        return pose, None, str(e)
    out = {}
    for a, b in _PAIRS:
        d, dep, w = cached(a, b, G[BODIES[a][0]], G[BODIES[b][0]])
        if d is None:
            continue
        out[(a, b)] = (d, dep, None if w is None else [round(float(x), 2) for x in w])
    return pose, out, [round(h, 2) for h in G['_horns']]


def report_pairs():
    """The pairs the user's collisions and decisions name (body names from the STLs)."""
    names = sorted(BODIES)
    pick = lambda pn, inst=None: next(n for n in names if n.startswith(pn) and (inst is None or n.endswith('_' + inst)))   # noqa: E731
    lv = 'GRIP-0236' if any(n.startswith('GRIP-0236') for n in names) else 'GRIP-0224'
    rp = {'K2 head / 0222 arm': (pick('GRIP-0215', 'K2'), pick('GRIP-0222')),
          'K2 head / 0209 rod': (pick('GRIP-0215', 'K2'), pick('GRIP-0209')),
          'K2 head / 0221 arm': (pick('GRIP-0215', 'K2'), pick('GRIP-0221')),
          'curl lever / cap 0204': (pick(lv, 'V2'), pick('GRIP-0204')),
          'curl lever / lever V0': (pick(lv, 'V2'), pick('GRIP-0224', 'V0')),
          'curl lever / lever V1': (pick(lv, 'V2'), pick('GRIP-0224', 'V1'))}
    if lv == 'GRIP-0236':
        rp['curl hub / cap 0204'] = ('HUB', pick('GRIP-0204'))
        rp['curl hub / lever V0'] = ('HUB', pick('GRIP-0224', 'V0'))
        rp['curl hub / lever V1'] = ('HUB', pick('GRIP-0224', 'V1'))
    return rp, lv


def add_hub(lv):
    """The curl lever's sleeve alone (x < the lever plane), distance only: a pseudo body in the curl group."""
    n = next(n for n in BODIES if n.startswith(lv) and n.endswith('_V2'))
    B = BODIES[n][1]
    x0 = v5.LEVER_X[2][0]
    keep = (B.tri[:, :, 0].max(1) < x0 + 0.01) & (B.tri[:, :, 0].min(1) < x0 - 0.01)   # not the lever plane's own face
    BODIES['HUB'] = ('drive2', meshes.Body('HUB', None, 0.25, tri=B.tri[keep]))


def scan_case(key, case, workers, only_report=False, pairs_with=None):
    """pairs_with (a PN): rescan only the pairs with that part and merge them into the case's existing results (after a
    change to that one part; export() must show every other STL unchanged, see --pairs-with)."""
    rp, lv = report_pairs()
    if case == 0:
        play = {}
    else:
        play = {f'ax{i}': v5.SHAFT_PLAY[key][i][0 if sgn < 0 else 1] for i, sgn in enumerate(COVER[case - 1])}
    if only_report:
        if lv == 'GRIP-0236':
            add_hub(lv)
        pairs = [tuple(p) for p in rp.values()]
    elif case == 1:
        pairs = list(PAIRS)
    else:
        pairs = [p for p in PAIRS if BODIES[p[0]][0] in MOVING or BODIES[p[1]][0] in MOVING]
    if pairs_with:
        pairs = [p for p in pairs if p[0].startswith(pairs_with) or p[1].startswith(pairs_with)]
    poses = grid(key)
    t0 = time.time()
    res, fails = {}, []
    with mp.Pool(workers, initializer=_init_worker, initargs=(pairs,)) as pool:
        for i, (pose, out, extra) in enumerate(pool.imap_unordered(one, [(p, play) for p in poses], chunksize=4)):
            if out is None:
                fails.append((pose, extra))
                continue
            for pr, (d, dep, w) in out.items():
                r = res.setdefault(pr, {'min': 9e9, 'pose': None, 'pt': None, 'depth': 0.0, 'dpose': None, 'close': []})
                if d < r['min']:
                    r['min'], r['pose'], r['pt'] = d, pose, w
                if dep > r['depth']:
                    r['depth'], r['dpose'] = dep, pose
                if d < THR:
                    r['close'].append((pose, round(d, 3), round(dep, 3)))
            if i % 500 == 0:
                print(f'  case {case}: {i}/{len(poses)} {time.time() - t0:.0f} s', flush=True)
    js = {'case': case, 'play': play, 'n_poses': len(poses), 'n_pairs': len(pairs), 'fails': fails, 'seconds': time.time() - t0,
          'pairs': {f'{p[0]}|{p[1]}': v for p, v in sorted(res.items(), key=lambda kv: kv[1]['min'])}}
    if pairs_with:
        old = json.load(open(os.path.join(wdir(key), f'case{case}.json')))
        assert old['n_poses'] == len(poses) and old['play'] == play, 'merge needs the same grid and play'
        kept = {k: v for k, v in old['pairs'].items() if not any(n.startswith(pairs_with) for n in k.split('|'))}
        js['pairs'] = dict(sorted({**kept, **js['pairs']}.items(), key=lambda kv: kv[1]['min']))
        js['n_pairs'], js['fails'] = old['n_pairs'], old['fails'] + fails
        js['seconds'] = old['seconds'] + js['seconds']
        js['merged'] = old.get('merged', []) + [{'pn': pairs_with, 'pairs': len(pairs), 'seconds': round(time.time() - t0)}]
    json.dump(js, open(os.path.join(wdir(key), f'case{case}.json'), 'w'))
    print(f'case {case} done {time.time() - t0:.0f} s, {len(pairs)} pairs, {len(fails)} unreachable', flush=True)


# ---------------------------------------------------------------- stage: report
def report(key):
    A, js, sc, logp = paths(key)
    load(key, 0.25)
    rp, lv = report_pairs()
    info = json.load(open(os.path.join(wdir(key), 'export_info.json')))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))
    check('scan inputs are the current build (sha256 of the assembly script and .sc as exported)',
          info['json_sha'] == sha(js) and info['sc_sha'] == sha(sc), f"script {info['json_sha']} .sc {info['sc_sha']}")
    val = json.load(open(os.path.join(wdir(key), 'validate.json')))
    check(f'kin_v5 == SolidCraft: every body\'s bounding box at {len(val)} driven poses (<= {TOL} mm)',
          len(val) == len(VAL_POSES) and all(v['worst'][0] <= TOL and v['n'] == len(BODIES) for v in val),
          '; '.join(f"{tuple(v['pose'])}: {v['worst'][0]:.4f} {v['worst'][1]}" for v in val))
    cases = {c: json.load(open(os.path.join(wdir(key), f'case{c}.json'))) for c in range(5)}
    npos = len(grid(key))
    st = steps(key)
    check(f'grid: {NS[0]} sway x {NS[1]} MCP x {NS[2]} crank = {npos} poses per case, all reached by the model; steps <= sway {st[0]:.2f}, '
          f'MCP {st[1]:.2f}, crank {st[2]:.2f} deg; sway within the design envelope (+-min(sway_max(MCP), {v5.SWAY_STOP[1] - IN_S}))',
          npos == math.prod(NS) and all(c['n_poses'] == npos and not c['fails'] for c in cases.values()),
          {c: (v['n_pairs'], len(v['fails']), round(v['seconds'])) for c, v in cases.items()})
    plays = {c: v['play'] for c, v in cases.items()}
    check('shafts at both ends of their axial play (covering array: every pair of shafts sees all four end combinations)',
          sorted(tuple(np.sign(plays[c][f'ax{i}']) for i in range(3)) for c in range(1, 5)) == sorted(COVER), plays)
    over, stops, touch = [], [], []
    for c in range(1, 5):
        for k_, v in cases[c]['pairs'].items():
            a, b = k_.split('|')
            pk = tuple(sorted((a.split('_')[0], b.split('_')[0])))
            if v['depth'] <= 0:
                continue
            row = (c, a, b, round(v['depth'], 3), [round(x, 1) for x in v['dpose']])
            if pk in STOPS:
                stops.append(row)
            elif v['depth'] <= TOL:
                touch.append(row)
            else:
                over.append(row)
    check(f'cases 1..4: no overlap deeper than {TOL} (mesh tolerance) between parts that move relative to each other; brake shoes on '
          'their drums left out (verify_v5)', not over,
          f"overlaps {over[:8]}; touches within tolerance {touch[:8]}" if over else f"none; touches within tolerance ({len(touch)}): {touch[:8]}")
    fx_max = max(float(B.tri[:, :, 0].max()) for n_, (gp, B) in BODIES.items() if n_.startswith('GRIP-0220'))
    lev = {n_: float(B.tri[:, :, 0].min()) for n_, (gp, B) in BODIES.items() if n_.split('_')[0] in ('GRIP-0224', 'GRIP-0236') and n_ != 'HUB'}
    pmin = min(pl[0] for pl in v5.SHAFT_PLAY[key])
    check(f'end stops of the play only touch: the frame lies at x <= XB {v5.XB} and every lever (hub, sleeve) at x >= XB + 0.5 drawn, '
          f'so at the play end {pmin} they meet face to face and cannot overlap (these pairs are not meshed)',
          fx_max <= v5.XB + 1e-3 and all(x + pmin >= v5.XB - 1e-3 for x in lev.values()) and not stops,
          f"frame max x {fx_max:.4f}; levers min x {{{', '.join(f'{k.split(chr(95))[0]}_{k[-2:]}: {x:.4f}' for k, x in lev.items())}}}; meshed stop rows {stops[:4]}")
    gaps = {}
    for nm, (a, b) in rp.items():
        row = []
        for c in range(5):
            v = cases[c]['pairs'].get(f'{a}|{b}') or cases[c]['pairs'].get(f'{b}|{a}')
            row.append(None if v is None else (round(v['min'], 3), [round(x, 1) for x in v['pose']]))
        gaps[nm] = row
    g = lambda nm, cs: min((r[0] for r in (gaps[nm][c] for c in cs) if r), default=99.0)   # noqa: E731
    check('K2 horn pin head to the upper knuckle shaft arm (GRIP-0222): >= 1.3 drawn, >= 0.7 with worst-case play (user target)',
          g('K2 head / 0222 arm', [0]) >= 1.3 and g('K2 head / 0222 arm', range(1, 5)) >= 0.7,
          f"drawn {g('K2 head / 0222 arm', [0]):.3f}, play {g('K2 head / 0222 arm', range(1, 5)):.3f}")
    if lv == 'GRIP-0236':
        sub = ['curl lever / cap 0204', 'curl lever / lever V0', 'curl lever / lever V1',          # cases 0..4 (the lever body includes its hub)
               'curl hub / cap 0204', 'curl hub / lever V0', 'curl hub / lever V1']               # hub alone: case 0 (drawn)
        check('curl lever and its hub clear the journal cap and the knuckle levers\' sweep with play (>= 0.5, lesson: inputs >= 0.5 apart after play)',
              all(g(n_, range(5)) >= 0.5 for n_ in sub), {n_: round(g(n_, range(5)), 3) for n_ in sub})
    with open(logp, 'w') as fh:
        fh.write(f"# scan_v5.py {key}: {A.assy}, script sha {sha(js)}, .sc sha {sha(sc)}\n")
        fh.write('# gaps per case (0 drawn, 1..4 play ' + ' '.join(str(COVER[i]) for i in range(4)) + '):\n')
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('key')
    ap.add_argument('--stage', default='all')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--cases', default='0,1,2,3,4')
    ap.add_argument('--pairs-with', default=None, help='PN: rescan only its pairs and merge (one changed part; export first and '
                    'check that every other STL in <wdir>/stl is byte-identical to the last scan)')
    a = ap.parse_args()
    os.makedirs(wdir(a.key), exist_ok=True)
    st = a.stage
    if st in ('all', 'export'):
        export(a.key)
    if st in ('all', 'validate'):
        load(a.key)
        validate(a.key)
    if st in ('all', 'scan'):
        load(a.key)
        for c in map(int, a.cases.split(',')):
            scan_case(a.key, c, a.workers, only_report=(c == 0), pairs_with=a.pairs_with)
    if st in ('all', 'report'):
        report(a.key)


if __name__ == '__main__':
    main()
