"""Dense collision scan of the v5f servo base (GRIP-9036) + the finger swap check.

    python3 articulated_finger/tools/scan_v5f.py [--stage all|export|validate|scan|swap|report] [--workers 8]

What is scanned: scan_v5.py's grid (17 sway x 21 MCP x 24 crank = 8568 poses, the same kin_v5 model on gen_v5m's lane
model) for every pair of bodies with at least one body on the BASE: the servo frame GRIP-0216, the three SCS0009 (vendor
STEP: the case bodies fixed with the frame, the output gear turning with its horn), the three horns GRIP-0304..0306 and
the hardware they hold (K ball studs). Pairs between two finger-side bodies (phalanges, cranks, links, fork, cap, rods,
dowels, lug studs) are left out with the reason: they are v5d's parts at v5d's kinematics, same STLs (verify_v5f checks
the solids), scanned by scan_v5d (GRIP-9031 .scan.verify.log, 2026-12-16 .. 19).
Play: none. A servo horn sits on its spline under its screw (no axial play like v5d's hand shafts in the frame); one
case, the drawn pose (servo backlash / spline play not modelled: Not checked in the README).

The swap check (stage swap): the finger comes off a base by pulling it straight out of the Ø8.2 sway bore toward -X
after the 3 horn stud screws (LIB-0024 K0/K1/K2) and the journal cap GRIP-0204 are off; the K balls stay in their rod
sockets and move with the rods. At the straight pose (sway 0, MCP 0, crank 0) the finger group (fork, finger, rods with
their K balls, all dowels and lug studs) moves -X in 0.1 mm steps up to SWAP_DX; every finger-side body against every
base body: no overlap deeper than TOL at any step. Run on v5f's STLs (servo base) and on scan_v5d's STLs (v5d manual base,
read only), so one finger is known to come off and go on both.

Report: <vdir>/cad/GRIP-9036_assy-finger-metal-servo.scan.verify.log (ends in N/N PASS; inputs = sha256 of script / .sc).
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5m as vm  # noqa: E402
import gen_v5f as gf  # noqa: E402
import kin_v5 as kin  # noqa: E402
import scan_v5 as S  # noqa: E402
import scan_mesh  # noqa: E402

KEY = 'f'
PN = gf.PN_F
ROOT = f.ROOT
v5.SHAFT_PLAY[KEY] = [(0.0, 0.0)] * 3
_model = v5.model
v5.model = lambda key: vm.M if key == KEY else _model(key)
kin.GROUP_OF.update({PN['proximal']: 'prox', PN['middle']: 'middle', PN['distal']: 'distal', PN['link2']: 'link2',
                     PN['link_dorsal']: 'ldors', PN['crank_p']: 'crank', PN['crank_n']: 'crank', PN['fork']: 'fork',
                     PN['drive_k0']: 'drive0', PN['drive_k1']: 'drive1', PN['drive_curl']: 'drive2'})
HOLDER_GROUP = {'proximal': 'prox', 'middle': 'middle', 'distal': 'distal', 'crank_n': 'crank', 'fork': 'fork', 'frame': 'frame',
                'cap': 'fork', **{d: f'drive{i}' for i, d in enumerate(v5.DRIVE)}}
BASE = {'frame', 'drive0', 'drive1', 'drive2'}
HW_GROUP = {}
SERVO_DIR = 'stl_servo'          # servo STLs apart from stl/ (scan_v5.validate reads stl/ against the .sc's bodies)
SWAP_DX, SWAP_STEP = 45.0, 0.1   # the journal is 21.5 .. 35.8 in the bore: 45 takes it out with 9 to spare
V5D_STL = os.path.join(ROOT, '.agent-state', 'scan_v5d', 'stl')


def hw_groups():
    if not HW_GROUP:
        gf.build()
        for h in vm.HWLIST:
            grp = h.get('group') or ''
            if h['role'] in ('rod', 'socket', 'nut'):
                HW_GROUP[h['comp']] = 'rod' + grp.split('_')[1]
            elif isinstance(h['holder'], tuple):
                HW_GROUP[h['comp']] = f"drive{h['holder'][1][1]}"
            elif h['key'] == 'dowel_3x4' and h['comp'][-2:] in ('_n', '_p'):
                HW_GROUP[h['comp']] = 'fork'
            else:
                HW_GROUP[h['comp']] = HOLDER_GROUP[h['holder']]
    return HW_GROUP


_group_of = kin.group_of


def group_of(body):
    if body.startswith('SERVO'):                    # SERVO<i>_<part>: the output gear turns with horn i
        i = int(body[5])
        return f'drive{i}' if 'OUTPUTGEAR' in body else 'frame'
    if body.startswith('LIB-'):
        return hw_groups()[body]
    return _group_of(body)


kin.group_of = group_of
S.kit = lambda key: gf.build()[0]
S.MOVING = set(BASE)             # scan_case (case != 1): only the pairs with a body in these groups
S.report_pairs = lambda: ({}, None)
BEARINGS = {}
BEARING_CHECK = (12.0, 40.0, 35.0)


def servo_index(name):
    return 2 if name.endswith(' (3)') else 1 if name.endswith(' (2)') else 0


def export(key=KEY):
    """scan_v5.export (every printed and bought body but the servos), then the servo bodies to stl_servo/ as
    SERVO<i>_<part>.stl (i = insertion order K0, K1, curl: checked against the drive axes by load())."""
    S.export(key)
    A, js, sc, _ = S.paths(key)
    ev = json.loads(S.cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    out = os.path.join(S.wdir(key), SERVO_DIR)
    os.makedirs(out, exist_ok=True)
    for p in glob.glob(os.path.join(out, '*.stl')):
        os.remove(p)
    rel = os.path.relpath(out, ROOT)
    cmds = []
    for b in ev['bodies']:
        if b['name'].startswith('SJ-'):
            part = re.sub(r'[^A-Z]', '', b['name'].split('-')[3])
            cmds.append({"command": "file.export_stl", "params": {"path": f"{rel}/SERVO{servo_index(b['name'])}_{part}.stl",
                                                                     "bodies": [b['name']], "chord": S.CHORD}})
    sp = os.path.join(S.wdir(key), 'export_servo.json')
    json.dump(cmds, open(sp, 'w'))
    S.cli('run', os.path.relpath(sp, ROOT), '--in', os.path.relpath(sc, ROOT), check=True, stdout=subprocess.DEVNULL)
    print(f'exported {len(cmds)} servo bodies')



def load(key=KEY, h=0.25):
    """scan_v5.load + the servo STLs; pairs with no BASE body left out (v5d's scan); designed bearings left out
    (dowel in its turning part, ball in its socket: same gap at every pose, as scan_v5d)."""
    S.BODIES.clear()
    S.PAIRS.clear()
    kin.init(key)
    files = sorted(glob.glob(os.path.join(S.wdir(key), 'stl', '*.stl'))) + sorted(glob.glob(os.path.join(S.wdir(key), SERVO_DIR, '*.stl')))
    for p in files:
        n = os.path.basename(p)[:-4]
        S.BODIES[n] = (group_of(n), scan_mesh.Body(n, p, h))
    names = sorted(S.BODIES)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ga, gb = S.BODIES[a][0], S.BODIES[b][0]
            if ga == gb or not ({ga, gb} & BASE):
                continue
            if a.startswith('SERVO') and b.startswith('SERVO') and a[5] == b[5]:
                continue                       # inside one servo: the output gear in its own case (vendor assembly)
            x, y = (a, b) if len(S.BODIES[a][1].pts) <= len(S.BODIES[b][1].pts) else (b, a)
            S.PAIRS.append((x, y))
    G = kin.groups(*BEARING_CHECK)
    I_ = np.eye(4)
    dow = lambda n: n in ('LIB-0011', 'LIB-0012', 'LIB-0013', 'LIB-0014', 'LIB-0016', 'LIB-0017', 'LIB-0033')   # noqa: E731
    ball = lambda n, x: n == 'LIB-0018' and '_ball_' in x                                             # noqa: E731
    sock = lambda n, x: n in ('LIB-0018', 'LIB-0019') and '_socket_' in x                             # noqa: E731
    BEARINGS.clear()
    for a, b in S.PAIRS:
        na, nb = a.split('_')[0], b.split('_')[0]
        if not ((dow(na) or dow(nb)) or (ball(na, a) and sock(nb, b)) or (ball(nb, b) and sock(na, a))):
            continue
        A_, B_ = S.BODIES[a][1], S.BODIES[b][1]
        d0 = scan_mesh.pair_distance(A_, B_, I_, I_)[0]
        if d0 is None or d0 >= 0.05:
            continue
        d1 = scan_mesh.pair_distance(A_, B_, G[S.BODIES[a][0]], G[S.BODIES[b][0]])[0]
        if d1 is not None and abs(d1 - d0) <= 0.01:
            BEARINGS[(a, b)] = (round(d0, 4), round(d1, 4))
    S.PAIRS[:] = [p for p in S.PAIRS if p not in BEARINGS]


S.load = load


def gear_axes():
    """Each servo's output gear: its bbox centre (y, z) against the drive axis it turns with (kin_v5.AX)."""
    kin.init(KEY)
    out = []
    for i in range(3):
        n = next(n for n in S.BODIES if n.startswith(f'SERVO{i}_') and 'OUTPUTGEAR' in n)
        B = S.BODIES[n][1]
        c = (B.lo + B.hi) / 2
        out.append((i, round(float(c[1] - kin.AX[i][1]), 3), round(float(c[2] - kin.AX[i][2]), 3)))
    return out


# ---------------------------------------------------------------- swap
SWAP_OFF = {'LIB-0024_screw-button-m2x8_K0', 'LIB-0024_screw-button-m2x8_K1', 'LIB-0024_screw-button-m2x8_K2',
            'GRIP-0204_cap-journal-d8_U'}          # taken off before the finger comes out


def swap_split(stl_dir, extra_dirs=()):
    """Bodies of a scan STL dir -> (finger side, base side) for the swap; screws and cap left out (taken off)."""
    fin, base = {}, {}
    files = sorted(glob.glob(os.path.join(stl_dir, '*.stl')))
    for d in extra_dirs:
        files += sorted(glob.glob(os.path.join(d, '*.stl')))
    for p in files:
        n = os.path.basename(p)[:-4]
        if n in SWAP_OFF:
            continue
        pn = n.split('_')[0]
        if n.startswith('SERVO') or pn in ('GRIP-0216', 'GRIP-0220', 'GRIP-0224', 'GRIP-0236', 'GRIP-0304', 'GRIP-0305', 'GRIP-0306',
                                           'GRIP-0276', 'GRIP-0277', 'GRIP-0278', 'LIB-0029', 'LIB-0030'):
            base[n] = p
        else:
            fin[n] = p                     # fork, finger, rods + sockets + nuts, K balls (stay in the sockets), dowels, lug studs
    return fin, base


def swap(stl_dir, extra_dirs=(), label=''):
    fin, base = swap_split(stl_dir, extra_dirs)
    FB = {n: scan_mesh.Body(n, p, 0.25) for n, p in fin.items()}
    BB = {n: scan_mesh.Body(n, p, 0.25) for n, p in base.items()}
    I_ = np.eye(4)
    worst, closest, t0 = [], {}, time.time()
    steps = np.arange(0.0, SWAP_DX + 1e-9, SWAP_STEP)
    for a, A_ in FB.items():
        for b, B_ in BB.items():
            for dx in steps:
                T_ = np.eye(4)
                T_[0, 3] = -dx
                d, dep, w = scan_mesh.pair_distance(A_, B_, T_, I_)
                if d is None:
                    continue
                if d < closest.get((a, b), (9e9,))[0]:
                    closest[(a, b)] = (round(float(d), 3), round(float(dx), 1))
                if dep > S.TOL:
                    worst.append((a, b, round(float(dx), 1), round(float(dep), 3)))
                    break
    print(f'swap {label}: {len(FB)} finger x {len(BB)} base bodies, {len(steps)} steps, {time.time() - t0:.0f} s, '
          f'{len(worst)} overlaps', flush=True)
    return {'label': label, 'n_fin': len(FB), 'n_base': len(BB), 'steps': len(steps), 'overlaps': worst,
            'closest': sorted(((v[0], v[1], a, b) for (a, b), v in closest.items()))[:12]}


def stage_swap():
    w = S.wdir(KEY)
    res = [swap(os.path.join(w, 'stl'), [os.path.join(w, SERVO_DIR)], 'v5f servo base'),
           swap(V5D_STL, (), 'v5d manual base (scan_v5d STLs, read only)')]
    json.dump(res, open(os.path.join(w, 'swap.json'), 'w'))


# ---------------------------------------------------------------- report
def report(key=KEY):
    A, js, sc, logp = S.paths(key)
    load(key, 0.25)
    info = json.load(open(os.path.join(S.wdir(key), 'export_info.json')))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))
    check('scan inputs are the current build (sha256 of the assembly script and .sc as exported)',
          info['json_sha'] == S.sha(js) and info['sc_sha'] == S.sha(sc), f"script {info['json_sha']} .sc {info['sc_sha']}")
    val = json.load(open(os.path.join(S.wdir(key), 'validate.json')))
    check(f'kin_v5 == SolidCraft: every printed and bought body\'s bounding box at {len(val)} driven poses (<= {S.TOL} mm)',
          len(val) == len(S.VAL_POSES) and all(v['worst'][0] <= S.TOL for v in val),
          '; '.join(f"{tuple(v['pose'])}: {v['worst'][0]:.4f} {v['worst'][1]}" for v in val))
    ga = gear_axes()
    nserv = sum(1 for n in S.BODIES if n.startswith('SERVO'))
    check(f'servo STLs: {nserv} bodies (4 per SCS0009); each output gear centred on the drive axis it turns with (<= 0.05 in y, z), '
          'so the insertion order K0, K1, curl is right', nserv == 12 and all(abs(dy) <= 0.05 and abs(dz) <= 0.05 for _, dy, dz in ga), ga)
    c0 = json.load(open(os.path.join(S.wdir(key), 'case0.json')))
    npos = len(S.grid(key))
    check(f'grid: {S.NS[0]} sway x {S.NS[1]} MCP x {S.NS[2]} crank = {npos} poses, all reached; {c0["n_pairs"]} pairs with a base body '
          f'(frame, servos, horns, horn hardware), {len(BEARINGS)} designed bearings left out (ball in socket, dowel in its part)',
          c0['n_poses'] == npos and not c0['fails'] and c0['n_pairs'] == len([p for p in S.PAIRS if {S.BODIES[p[0]][0], S.BODIES[p[1]][0]} & BASE]),
          {'pairs': c0['n_pairs'], 'seconds': round(c0['seconds']), 'bearings': sorted(f"{a}|{b}" for a, b in BEARINGS)})
    over, touch = [], []
    for k_, v in c0['pairs'].items():
        if v['depth'] <= 0:
            continue
        row = (k_, round(v['depth'], 3), [round(x, 1) for x in v['dpose']])
        (touch if v['depth'] <= S.TOL else over).append(row)
    check(f'no overlap deeper than {S.TOL} (mesh tolerance) between base bodies and anything that moves relative to them, '
          'servo cases included', not over, f"overlaps {over[:8]}; touches {touch[:6]}" if over else f"none; touches within tolerance ({len(touch)}): {touch[:6]}")
    inp = {}
    for k_, v in c0['pairs'].items():
        a, b = k_.split('|')
        ga_, gb_ = group_of(a), group_of(b)
        if {ga_, gb_} <= {'drive0', 'drive1', 'drive2'}:
            inp[k_] = (round(v['min'], 3), [round(x, 1) for x in v['pose']])
    mi = min(inp.values(), default=(99.0,))[0]
    check('the three inputs (horn + its gear + its stud hardware) stay >= 0.5 apart over the grid (lesson: inputs >= 0.5 apart)',
          mi >= 0.5, dict(sorted(inp.items(), key=lambda kv: kv[1][0])[:6]))
    sv = {k_: (round(v['min'], 3), [round(x, 1) for x in v['pose']]) for k_, v in c0['pairs'].items()
          if 'SERVO' in k_ and not all(group_of(n) in BASE for n in k_.split('|'))}
    ms = min(sv.values(), default=(99.0,))[0]
    check('servo cases against the finger side (rods, sockets, nuts, finger, fork): closest >= 0.5 over the grid', ms >= 0.5,
          dict(sorted(sv.items(), key=lambda kv: kv[1][0])[:6]))
    sw = json.load(open(os.path.join(S.wdir(key), 'swap.json')))
    check(f'swap: with the 3 horn stud screws and the cap off, the finger (fork + finger + rods with their K balls + dowels) slides '
          f'straight out -X {SWAP_DX} mm in {SWAP_STEP} steps off BOTH bases with no overlap deeper than {S.TOL} (v5f servo base; '
          'v5d manual base from scan_v5d\'s STLs)',
          len(sw) == 2 and all(not s['overlaps'] and s['n_fin'] > 40 and s['n_base'] >= 7 for s in sw),
          [(s['label'], s['n_fin'], s['n_base'], s['overlaps'][:4], s['closest'][:4]) for s in sw])
    with open(logp, 'w') as fh:
        fh.write(f"# scan_v5f.py: {A.assy}, script sha {S.sha(js)}, .sc sha {S.sha(sc)}\n")
        fh.write('# closest 30 pairs (drawn, no play):\n')
        for k_, v in sorted(c0['pairs'].items(), key=lambda kv: kv[1]['min'])[:30]:
            fh.write(f"#   {v['min']:.3f} depth {v['depth']:.3f} at {tuple(round(x, 1) for x in v['pose'])}  {k_}\n")
        for n, ok, v in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {v}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(open(logp).read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', default='all')
    ap.add_argument('--workers', type=int, default=8)
    a = ap.parse_args()
    os.makedirs(S.wdir(KEY), exist_ok=True)
    st = a.stage
    if st in ('all', 'export'):
        export(KEY)
    if st in ('all', 'validate'):
        load(KEY)
        S.validate(KEY)
    if st in ('all', 'scan'):
        load(KEY)
        print(f'{len(S.PAIRS)} pairs, {len(BEARINGS)} bearings left out', flush=True)
        S.scan_case(KEY, 0, a.workers)
    if st in ('all', 'swap'):
        stage_swap()
    if st in ('all', 'report'):
        report(KEY)


if __name__ == '__main__':
    main()
