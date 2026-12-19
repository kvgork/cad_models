"""Dense collision scan of the v5d kit (GRIP-9031) with axial play: scan_v5.py's method, every body of the .sc
(printed AND bought: dowels, balls, sockets, threaded rods, nuts, stud screws, washers, lever screws).

    python3 articulated_finger/tools/scan_v5d.py [--stage all|export|validate|scan|report] [--workers 10]

Same grid as v5b (17 sway x 21 MCP x 24 crank = 8568 poses per case), same play cases (0 drawn, 1..4 the three hand
shafts at the ends of their axial play -0.5 / +0.1 in a covering array: the knuckle levers and the curl lever's hub
sleeve GRIP-0236 sit 0.5 behind the frame, the flanges 0.1 in front of it), same kinematics (kin_v5 on gen_v5m's lane
model, which v5d is built on). Groups of the bought parts come from the build (gen_v5m.HWLIST): a dowel / ball / stud
screw / washer moves with the part it is held by in the CAD, a threaded rod with its sockets and nuts as one rod.
Left out (with the reason): the brake shoes on the three drums (drawn squeeze, verify_v5d checks the lens volume); the
levers' play-end contact with the frame back (face contact, proved from x extents as in v5b).
Report: <vdir>/cad/GRIP-9031_assy-finger-metal-hardware.scan.verify.log (ends in N/N PASS; inputs = sha256 of script / .sc).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v5 as v5  # noqa: E402
import gen_v5m as vm  # noqa: E402
import gen_v5d as gd  # noqa: E402
import kin_v5 as kin  # noqa: E402
import scan_v5 as S  # noqa: E402
import scan_mesh as meshes  # noqa: E402
import scan_mesh  # noqa: E402

KEY = 'd'
PN = gd.PN_D
v5.SHAFT_PLAY[KEY] = v5.SHAFT_PLAY['b']
_model = v5.model
v5.model = lambda key: vm.M if key == KEY else _model(key)
kin.GROUP_OF.update({PN['proximal']: 'prox', PN['middle']: 'middle', PN['distal']: 'distal', PN['link2']: 'link2',
                     PN['link_dorsal']: 'ldors', PN['crank_p']: 'crank', PN['crank_n']: 'crank', PN['fork']: 'fork',
                     PN['drive_k0']: 'drive0', PN['drive_k1']: 'drive1', PN['drive_curl']: 'drive2'})
HOLDER_GROUP = {'proximal': 'prox', 'middle': 'middle', 'distal': 'distal', 'crank_n': 'crank', 'fork': 'fork', 'frame': 'frame',
                'cap': 'fork', **{d: f'drive{i}' for i, d in enumerate(v5.DRIVE)}}
HW_GROUP = {}


def hw_groups():
    """Body name -> scan group for every bought part, from the build."""
    if not HW_GROUP:
        gd.build()
        for h in vm.HWLIST:
            grp = h.get('group') or ''
            if h['role'] in ('rod', 'socket', 'nut'):
                HW_GROUP[h['comp']] = 'rod' + grp.split('_')[1]
            elif isinstance(h['holder'], tuple):
                HW_GROUP[h['comp']] = f"drive{h['holder'][1][1]}"           # lever washers ride with the shaft
            elif h['key'] == 'dowel_3x4' and h['comp'][-2:] in ('_n', '_p'):
                HW_GROUP[h['comp']] = 'fork'                                   # MCP dowels: glued in the fork cheek, turn in the arm
            else:
                HW_GROUP[h['comp']] = HOLDER_GROUP[h['holder']]
    return HW_GROUP


_group_of = kin.group_of


def group_of(body):
    if body.startswith('LIB-'):
        return hw_groups()[body]
    return _group_of(body)


kin.group_of = group_of
FR = 'GRIP-0220'
S.SKIP = {tuple(sorted((FR, PN[d]))): 'brake shoe drawn 0.4 into the drum (verify_v5d checks its lens volume)' for d in v5.DRIVE}
S.STOPS = {(FR, 'GRIP-0224'): 'lever hub on the frame back (shaft at -0.5)', (FR, 'GRIP-0236'): 'curl lever sleeve on the frame back (shaft at -0.5)'}
S.kit = lambda key: gd.build()[0]
BEARINGS = {}          # (a, b) -> (gap straight, gap at BEARING_CHECK): designed bearing contacts, left out of the scan
BEARING_CHECK = (12.0, 40.0, 35.0)
_load = S.load


def load(key, h=0.25):
    """scan_v5.load, then leave out the designed bearings: a dowel in the part that turns on it (drawn 0.01 per side
    on a Ø3.02 hole) and a ball in its socket. Their gap is the same at every pose (the relative motion is a rotation
    about the dowel axis / the ball centre), so scanning them only measures the drawn fit (verify_v5d checks every dowel
    seat; the ball-joint swing is checked analytically). Found, not listed: every dowel / ball pair of different groups
    closer than 0.05 at the straight pose; kept only if the gap is the same (+-0.01) at BEARING_CHECK too."""
    _load(key, h)
    if not BEARINGS:
        G = kin.groups(*BEARING_CHECK)
        I = np.eye(4)
        for a, b in S.PAIRS:
            na, nb = a.split('_')[0], b.split('_')[0]
            dow = lambda n: n in ('LIB-0011', 'LIB-0012', 'LIB-0013', 'LIB-0014', 'LIB-0016', 'LIB-0017', 'LIB-0033')   # noqa: E731
            ball = lambda n, x: n == 'LIB-0018' and '_ball_' in x                                             # noqa: E731
            sock = lambda n, x: n in ('LIB-0018', 'LIB-0019') and '_socket_' in x                             # noqa: E731
            if not ((dow(na) or dow(nb)) or (ball(na, a) and sock(nb, b)) or (ball(nb, b) and sock(na, a))):
                continue
            A_, B_ = S.BODIES[a][1], S.BODIES[b][1]
            d0 = scan_mesh.pair_distance(A_, B_, I, I)[0]
            if d0 is None or d0 >= 0.05:
                continue
            d1 = scan_mesh.pair_distance(A_, B_, G[S.BODIES[a][0]], G[S.BODIES[b][0]])[0]
            if d1 is not None and abs(d1 - d0) <= 0.01:
                BEARINGS[(a, b)] = (round(d0, 4), round(d1, 4))
    S.PAIRS[:] = [p for p in S.PAIRS if p not in BEARINGS]


S.load = load


def report_pairs():
    names = sorted(S.BODIES)
    pick = lambda pn, inst=None: next(n for n in names if n.startswith(pn) and (inst is None or n.endswith('_' + inst)))   # noqa: E731
    rp = {'K2 stud screw / upper knuckle shaft 0277': (pick('LIB-0024', 'K2'), pick(PN['drive_k1'])),
          'K2 stud screw / lower knuckle shaft 0276': (pick('LIB-0024', 'K2'), pick(PN['drive_k0'])),
          'curl lever / cap 0204': (pick('GRIP-0236', 'V2'), pick('GRIP-0204')),
          'curl lever / lever V0': (pick('GRIP-0236', 'V2'), pick('GRIP-0224', 'V0')),
          'curl lever / lever V1': (pick('GRIP-0236', 'V2'), pick('GRIP-0224', 'V1')),
          'curl hub / cap 0204': ('HUB', pick('GRIP-0204')),
          'curl hub / lever V0': ('HUB', pick('GRIP-0224', 'V0')),
          'curl hub / lever V1': ('HUB', pick('GRIP-0224', 'V1'))}
    return rp, 'GRIP-0236'


S.report_pairs = report_pairs


def report(key):
    """scan_v5.report's checks with v5d's named pairs (the K2 checks of v5b are about its printed pin head)."""
    A, js, sc, logp = S.paths(key)
    S.load(key, 0.25)
    rp, lv = report_pairs()
    info = json.load(open(os.path.join(S.wdir(key), 'export_info.json')))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))
    check('scan inputs are the current build (sha256 of the assembly script and .sc as exported)',
          info['json_sha'] == S.sha(js) and info['sc_sha'] == S.sha(sc), f"script {info['json_sha']} .sc {info['sc_sha']}")
    val = json.load(open(os.path.join(S.wdir(key), 'validate.json')))
    check(f'kin_v5 == SolidCraft: every body\'s bounding box at {len(val)} driven poses (<= {S.TOL} mm), bought parts included',
          len(val) == len(S.VAL_POSES) and all(v['worst'][0] <= S.TOL and v['n'] == len(S.BODIES) for v in val),
          '; '.join(f"{tuple(v['pose'])}: {v['worst'][0]:.4f} {v['worst'][1]}" for v in val))
    cases = {c: json.load(open(os.path.join(S.wdir(key), f'case{c}.json'))) for c in range(5)}
    npos = len(S.grid(key))
    st = S.steps(key)
    check(f'grid: {S.NS[0]} sway x {S.NS[1]} MCP x {S.NS[2]} crank = {npos} poses per case, all reached by the model; steps <= sway {st[0]:.2f}, '
          f'MCP {st[1]:.2f}, crank {st[2]:.2f} deg; sway within the design envelope (+-min(sway_max(MCP), {v5.SWAY_STOP[1] - S.IN_S}))',
          npos == math.prod(S.NS) and all(c['n_poses'] == npos and not c['fails'] for c in cases.values()),
          {c: (v['n_pairs'], len(v['fails']), round(v['seconds'])) for c, v in cases.items()})
    check(f'designed bearings left out ({len(BEARINGS)} pairs: dowel in its turning part, ball in its socket): each < 0.05 straight and '
          f'the same (+-0.01) at {BEARING_CHECK}, so a rotation about the shared axis / centre; scanned pairs {len(S.PAIRS)}',
          len(BEARINGS) == 18, {f"{a.split('_')[-1]}:{a.split('_')[0]}|{b.split('_')[0]}": v for (a, b), v in sorted(BEARINGS.items())})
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
    check(f'cases 1..4: no overlap deeper than {S.TOL} (mesh tolerance) between parts that move relative to each other, printed and '
          'bought; brake shoes on their drums left out (verify_v5d)', not over,
          f"overlaps {over[:8]}; touches within tolerance {touch[:8]}" if over else f"none; touches within tolerance ({len(touch)}): {touch[:8]}")
    fx_max = max(float(B.tri[:, :, 0].max()) for n_, (gp, B) in S.BODIES.items() if n_.startswith(FR))
    lev = {n_: float(B.tri[:, :, 0].min()) for n_, (gp, B) in S.BODIES.items() if n_.split('_')[0] in ('GRIP-0224', 'GRIP-0236') and n_ != 'HUB'}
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
    sub = ['curl lever / cap 0204', 'curl lever / lever V0', 'curl lever / lever V1', 'curl hub / cap 0204', 'curl hub / lever V0', 'curl hub / lever V1',
           'K2 stud screw / upper knuckle shaft 0277', 'K2 stud screw / lower knuckle shaft 0276']
    check('curl lever + hub, and the curl horn\'s stud screw (K2), clear the cap, the knuckle levers and the knuckle hand shafts '
          'with play (>= 0.5, lesson: inputs >= 0.5 apart after play)', all(g(n_, range(5)) >= 0.5 for n_ in sub),
          {n_: round(g(n_, range(5)), 3) for n_ in sub})
    with open(logp, 'w') as fh:
        fh.write(f"# scan_v5d.py: {A.assy}, script sha {S.sha(js)}, .sc sha {S.sha(sc)}\n")
        fh.write('# gaps per case (0 drawn, 1..4 play ' + ' '.join(str(S.COVER[i]) for i in range(4)) + '):\n')
        for nm, row in gaps.items():
            fh.write(f"#   {nm:42s} " + '  '.join('-' if r is None else f"{r[0]:.3f}@{tuple(r[1])}" for r in row) + '\n')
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


S.report = report


# bought parts of one input that must clear a printed part of another input by >= 0.5 after play (lesson: inputs >= 0.5
# apart); their play reliefs come from every grid pose where they come closer than CLEAR_FAR, boxes grown CLEAR_GROW
# (the boss side is cleared by a smaller K1 boss, gen_v5d.K1_BOSS_D: a relief hull round the screw's path past the
# 6.0 boss reached its tapped hole)
# value: the host faces it must clear (triangles with centroid x >= the value: the arm front and its pockets, not the
# K1 boss, which the scan report checks on its own)
# (empty: the K2 screw passes the K1 boss root; a relief hull round its path reached the boss's tapped hole, so v5d
# cuts a designed flat there instead, gen_v5d.K1_FLAT)
INPUT_CLEAR = {}
CLEAR_FAR, CLEAR_GROW = 0.6, 0.3


def _box(pts, grow=0.0):
    lo, hi = pts.min(0) - grow, pts.max(0) + grow
    return [[float(round(x, 4)) for x in (X, Y, Z)] for X in (lo[0], hi[0]) for Y in (lo[1], hi[1]) for Z in (lo[2], hi[2])]


def _local(host, part, pose, play):
    G = kin.groups(*pose, play=play)
    T_ = np.linalg.inv(G[S.BODIES[host][0]]) @ G[S.BODIES[part][0]]
    q = S.BODIES[part][1].pts @ T_[:3, :3].T + T_[:3, 3]
    H = S.BODIES[host][1]
    return q[np.all((q > H.lo - 0.7) & (q < H.hi + 0.7), axis=1)], H


def play_reliefs(key=KEY, cases=(1, 2, 3, 4)):
    """Reliefs for overlaps that only show with shaft play (the relief scans of gen_v5d run the drawn pose), written to
    gen_v5d.PLAY_RELIEF_FILE (gen_v5d.play_reliefs cuts them RELIEF_GAP clear, clustered per pair). One box per pose:
    - printed / bought pairs that overlap (depth > 0.005) at a pose of the case's 'close' list: the bought part's surface
      points inside the printed part (winding number; the nearest-face sign errs at edges);
    - INPUT_CLEAR pairs (inputs >= 0.5 apart): at every grid pose of cases 0..4, the bought part's points closer than
      CLEAR_FAR to the printed part, grown CLEAR_GROW (+ RELIEF_GAP = 0.55 clear).
    Returns {host: new boxes}."""
    S.load(key, 0.25)
    data = json.load(open(gd.PLAY_RELIEF_FILE)) if os.path.exists(gd.PLAY_RELIEF_FILE) else {}
    added = {}

    def put(host, part, box):
        lst = data.setdefault(host, {}).setdefault(part, [])
        if box not in lst:                              # the same contact at many poses: one box
            lst.append(box)
            added[host] = added.get(host, 0) + 1
    plays = {}
    for c in cases:
        js = json.load(open(os.path.join(S.wdir(key), f'case{c}.json')))
        plays[c] = js['play']
        for k_, v in js['pairs'].items():
            a, b = k_.split('|')
            host, part = (a, b) if a.startswith('GRIP-') and b.startswith('LIB-') else (b, a)
            if not (host.startswith('GRIP-') and part.startswith('LIB-')) or v['depth'] <= 0.005:
                continue
            for pose, d, dep in v['close']:
                if dep <= 0.005:
                    continue
                q, H = _local(host, part, pose, js['play'])
                if not len(q):
                    continue
                dd, _ = H.exact(q)
                cand = q[dd < 0.1]
                hit = cand[meshes.winding(cand, H.tri) > 0.5] if len(cand) else cand
                # and the printed part's points inside the bought part (a thin overlap may hold no bought-part sample)
                P = S.BODIES[part][1]
                Ti = np.linalg.inv(np.linalg.inv(kin.groups(*pose, play=js['play'])[S.BODIES[host][0]])
                                   @ kin.groups(*pose, play=js['play'])[S.BODIES[part][0]])
                hq = H.pts @ Ti[:3, :3].T + Ti[:3, 3]              # host points in the bought part's frame
                sel = np.all((hq > P.lo - 0.1) & (hq < P.hi + 0.1), axis=1)
                if sel.any():
                    d2, _ = P.exact(hq[sel])
                    c2 = np.flatnonzero(sel)[d2 < 0.1]
                    if len(c2):
                        inn = c2[meshes.winding(hq[c2], P.tri) > 0.5]
                        if len(inn):
                            hit = np.vstack([hit, H.pts[inn]]) if len(hit) else H.pts[inn]
                if len(hit):
                    put(host, part, _box(hit))
    plays[0] = {}
    for (hp, part), xmin in INPUT_CLEAR.items():
        host = next(n for n in S.BODIES if n.startswith(hp))
        Hf = S.BODIES[host][1]
        Hs = meshes.Body(host, None, 0.25, tri=Hf.tri[Hf.tri[:, :, 0].mean(1) >= xmin])
        for c, play in sorted(plays.items()):
            for pose in S.grid(key):
                q, H = _local(host, part, pose, play)
                if not len(q):
                    continue
                dd, _ = Hs.exact(q)
                hit = q[dd < CLEAR_FAR]
                if len(hit):
                    put(host, part, _box(hit, CLEAR_GROW))
    json.dump(data, open(gd.PLAY_RELIEF_FILE, 'w'), indent=0, sort_keys=True)
    return added


if __name__ == '__main__':
    if sys.argv[1:2] == ['--play-reliefs']:
        print(play_reliefs())
        sys.exit(0)
    sys.argv = [sys.argv[0], KEY] + sys.argv[1:]
    S.main()
