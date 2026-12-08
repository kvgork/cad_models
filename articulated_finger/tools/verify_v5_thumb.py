"""Check the v5 thumb concepts T1 / T2 in SolidCraft.   python3 articulated_finger/tools/verify_v5_thumb.py [T1|T2 ...]

Builds each concept from gen_v5_thumb.py (the script has no export steps), writes cad/<name>.verify.json, runs it on
the .sc and writes concepts/v5_hand/cad/thumb.verify.log (both concepts, `N/N PASS` at the end):
  - no feature errors / warnings (no-op cuts accepted only on `_sweep_` slots, finger_common.sweep_noop);
  - joints solve, nothing floating; the thumb's v5 parts have the same volumes as the same parts in the inserted v5a
    palm fingers (the finger is unchanged);
  - each pose joint (SWAY, MCP, CRANK) driven alone, the other two locked: it moved; sway / MCP / PIP / DIP == model
    (<= 0.5 deg), the hand shafts == the inverse model (<= 0.5 deg) and the PIP / DIP axes in the palm frame ==
    thumbv5.pose_matrix (<= 0.2 mm: the placement is the model's); each hand shaft driven alone +-6 deg == forward model;
    T2: TURN driven over its range: the DIP axis == model;
  - ranges to first contact on the thumb's printed parts + base: MCP, SWAY, CRANK == gen_v5's stops (the base takes
    nothing away); T2: the turn stop lug is free 0.25 deg inside both stops and hits its groove 0.25 deg past them
    (exact interference, the brake shoe's drawn squeeze subtracted);
  - pinch (thumbv5.pinch_poses): thumb pad on the index and on the middle fingertip pad: thumb distal to finger distal
    <= DIST_MAX with no overlap, nothing else of thumb / base nearer the palm than that pair's own clearance allows
    (no overlap anywhere, closest pairs listed), pad-normal angle from the model at the read-back angles <= NORMAL_MAX;
  - a pose grid (thumb corners, T2 turn ends) and the open pose with the fingers curling past: thumb + base vs the
    palm's printed parts: no overlap, none unchecked, closest stated; base / knobs / hub vs the thumb's parts: no
    overlap except the drawn brake squeezes (checked by volume);
  - the base's palm interface: insert holes cut material (volume drop == 2 x D4 x 6); seat gaps 0.1 read back;
  - servo-ready: the same T1 with v5a's servo brick builds (scratch), its horn axes == the hand shaft axes, the base
    fits it (no overlap).
"""
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5_thumb as gt  # noqa: E402
import thumbv5 as tm  # noqa: E402
import numpy as np  # noqa: E402

ROOT = f.ROOT
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
M = v5.M
IN = 0.5
J4 = ("SWAY", "MCP", "PIP", "DIP")
INPUTS = ("SWAY", "MCP", "CRANK")
HORNS = ("HORN0", "HORN1", "HORN2")
LOG = f"{gt.CDIR}/cad/thumb.verify.log"
GAP = 0.04
SCR = gt.SCRATCH


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def lens_area(r1, r2, d):
    a = r1 * r1 * math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1)) + r2 * r2 * math.acos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2))
    return a - 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))


def build_sc(js, sc):
    p = cli('run', js, '--save', sc, capture_output=True, text=True)
    assert p.returncode == 0, (js, p.stdout[-800:], p.stderr[-800:])
    return json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)


def model_axis(T, s, m, p, which):
    fr = tm.finger_frames(s, m, p)
    if which == 'DIP':
        q = fr['middle'] @ np.array([0, 0, f.ZJ[2], 1.0])
    else:
        q = fr['proximal'] @ np.array([0, 0, f.ZJ[1], 1.0])
    return (T @ q)[:3]


def main(concept):
    A, info, js = gt.write(concept)
    name = gt.NAMES[concept]
    sc = js[:-5] + '.sc'
    script = js[:-5] + '.verify.json'
    reuse = os.environ.get('THUMB_REUSE')            # re-check saved results (scratch) without rebuilding / rerunning
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout) if reuse else build_sc(js, sc)
    names = [b['name'] for b in ev['bodies']]
    vol = {b['name']: b['volume_mm3'] for b in ev['bodies']}
    thumb = [n for n in names if not n.startswith('GRIP-') and not n.startswith('SJ-') and ' ' not in n]
    palm = [n for n in names if n.startswith('GRIP-')]
    servo = [n for n in names if n not in thumb and n not in palm]
    base, hub, tknob = 'base_B', 'hub_H', 'turnknob_K'
    shafts = [A.cname(d, 'S') for d in v5.DRIVE]
    knobs = [A.cname('lever', f'V{i}') for i in range(3)]
    new = [base] + knobs + ([hub, tknob] if concept == 'T2' else [])
    printed_thumb = [n for n in thumb if n not in (base, hub, tknob)]
    finger_bodies = {nm: [n for n in palm if (n.endswith(' (2)') if nm == 'middle' else not n.endswith(')'))] for nm, _ in gt.PALM}
    dist = {nm: next(n for n in finger_bodies[nm] if '_phalanx-distal' in n) for nm, _ in gt.PALM}
    T = info['T']
    lims = info['input_limits']
    hlim = info['horn_limits']
    L = info['limits']
    k90 = M.k_of_pip(90.0)
    drive = lambda j, a: {"command": "joint.drive", "params": {"joint": j, "value": round(a, 4)}}  # noqa: E731
    lim_j = lambda j, lo, hi: {"command": "joint.limits", "params": {"joint": j, "min": round(lo, 4), "max": round(hi, 4)}}  # noqa: E731
    clr_j = lambda j: {"command": "joint.limits", "params": {"joint": j}}  # noqa: E731
    jl = {"command": "joint.list", "params": {"exclude_rigid": True}}
    cm, idx = [jl], {}
    cur = [0.0, 0.0, 0.0]
    st = dict(turn=0.0, fing={nm: (0.0, 0.0) for nm, _ in gt.PALM})

    def go(i, v):
        out = [lim_j(INPUTS[k], cur[k], cur[k]) for k in range(3) if k != i]
        out += [lim_j(INPUTS[i], *lims[i]), drive(INPUTS[i], v)]
        cur[i] = v
        return out

    def goto(target):
        out = []
        for i, v in M.path(tuple(cur), tuple(target)):
            out += go(i, v)
        return out

    def turn(d):
        st['turn'] = d
        return [drive("TURN", d)] if concept == 'T2' else []

    def finger(nm, m, p):
        st['fing'][nm] = (m, p)
        # a flexible copy's joints cannot be locked (joint.limits is refused): drive in turn, twice, sway last (it drifts)
        one = [drive(f"{nm}:1: MCP", m), drive(f"{nm}:1: CRANK", M.k_of_pip(p) if p > 0 else 0.0), drive(f"{nm}:1: SWAY", 0.0)]
        return one + one

    def turn_abs():
        return tm.POSE['turn'] + st['turn']

    def Tnow():
        return tm.pose_matrix(tm.POSE, turn_abs()) if concept == 'T2' else T

    # 1) each pose joint alone
    sweeps = {0: [-20.0, -10.0, 10.0, 20.0], 1: [90.0 * k / 6 for k in range(1, 7)], 2: [k90 * k / 6 for k in range(1, 7)]}
    for i, vals_ in sweeps.items():
        cm += goto((0.0, 0.0, 0.0))
        for v in vals_:
            cm += go(i, v) + [jl]
            idx[('sw', i, v)] = (len(cm) - 1, tuple(cur))
    # 1b) T2: turn alone at a curled pose
    tsteps = []
    if concept == 'T2':
        cm += goto(M.inverse(0.0, 30.0, 45.0))
        for d in (gt.DELTA[0], gt.DELTA[0] / 2, gt.DELTA[1]):
            cm += turn(d) + [jl]
            tsteps.append((len(cm) - 1, d, tuple(cur)))
        cm += turn(0.0)
    # 2) each hand shaft alone
    hsteps = []
    for s0 in [(0.0, 45.0, k90 / 2), (10.0, 20.0, k90 / 4)]:
        cm += goto(s0)
        b0 = M.horns(*s0)
        cm += [lim_j(INPUTS[k], *lims[k]) for k in range(3)]
        for i in range(3):
            for d in (-6.0, 6.0):
                cm += [lim_j(HORNS[k], b0[k], b0[k]) for k in range(3) if k != i]
                cm += [lim_j(HORNS[i], *hlim[i]), drive(HORNS[i], b0[i] + d), jl]
                b = list(b0)
                b[i] += d
                hsteps.append((len(cm) - 1, s0, tuple(b)))
            cm += [drive(HORNS[i], b0[i])]
        cm += [lim_j(HORNS[k], *hlim[k]) for k in range(3)]
    # 3) stops (thumb's printed parts + base / hub)
    occ = [f"{n}:1" for n in thumb]
    foll = ("PIP", "DIP") + HORNS
    set_f = [lim_j("PIP", *L['PIP']), lim_j("DIP", *L['DIP'])] + [lim_j(HORNS[k], *hlim[k]) for k in range(3)]
    finds = [('MCP', (0.0, 0.0, 0.0), 1), ('SWAY', (0.0, 0.0, 0.0), 0), ('CRANK', (0.0, 0.0, 0.0), 2), ('MCP', (0.0, 0.0, k90), 1)]
    for j, s0, i in finds:
        cm += goto(s0)
        cm += [lim_j(INPUTS[k], cur[k], cur[k]) for k in range(3) if k != i] + [lim_j(INPUTS[i], *lims[i])] + [clr_j(q) for q in foll]
        cm.append({"command": "joint.find_limits", "params": {"joint": j, "refine": 0.05, "step": 1.0, "occurrences": occ}})
        idx[('find', j, s0)] = len(cm) - 1
        cm += set_f
    cm += goto((0.0, 0.0, 0.0))
    tstop = []
    if concept == 'T2':
        cm += [lim_j("TURN", gt.DELTA[0] - 2.0, gt.DELTA[1] + 2.0)]
        for e, d in ((gt.DELTA[0], -0.25), (gt.DELTA[0], 0.25), (gt.DELTA[1], -0.25), (gt.DELTA[1], 0.25)):
            a = e + (d if e == gt.DELTA[1] else -d)          # d < 0: inside the range, d > 0: past the stop
            cm += turn(a) + [{"command": "inspect.interference", "params": {"bodies": [hub], "against": [base]}}]
            tstop.append((len(cm) - 1, e, d, a))
        cm += turn(0.0) + [lim_j("TURN", *gt.DELTA)]
    # 4) poses with the palm: pinch, grid, open
    rest_palm = palm

    def checks(tag):
        """clearance thumb + base vs the palm's printed parts, and the new parts vs the thumb's parts."""
        cm.append(jl)
        k0 = len(cm) - 1
        cm.append({"command": "inspect.clearance", "params": {"bodies": thumb, "against": rest_palm, "nearest": 2}})
        oth = [n for n in printed_thumb if n not in knobs]
        cm.append({"command": "inspect.clearance", "params": {"bodies": new, "against": oth, "nearest": 2}})
        cm.append({"command": "inspect.clearance", "params": {"bodies": knobs, "against": [n for n in thumb if n not in knobs], "nearest": 1}})
        if concept == 'T2':
            cm.append({"command": "inspect.interference", "params": {"bodies": [hub], "against": [base]}})
        idx[tag] = (k0, tuple(cur), st['turn'], dict(st['fing']))

    pinches = tm.pinch_poses()
    for (key, nm), (tu, th, fg, n) in pinches.items():
        if key != concept:
            continue
        cm += goto(M.inverse(*th)) + turn((tu - tm.POSE['turn']) if tu is not None else 0.0) + finger(nm, *fg)
        cm.append({"command": "inspect.clearance", "params": {"pairs": [["distal_D", dist[nm]]], "nearest": 1}})
        checks(('pinch', nm))
        cm += finger(nm, 0.0, 0.0)
    cm += turn(0.0)
    sm = lambda m: round(min(M.sway_max(m), v5.SWAY_STOP[1] - 1.0), 1)   # noqa: E731
    mf = v5.MCP_STOP[1] - IN
    grid = [(0.0, 0.0, 0.0)] + [(sg * sm(m), m, p) for m in (0.0, 45.0, mf) for p in (0.0, 90.0) for sg in (-1, 1)]
    for g in grid:
        cm += goto(M.inverse(*g))
        checks(('grid', g, 0.0))
    if concept == 'T2':
        for d in (gt.DELTA[0] + 0.5, gt.DELTA[1] - 0.5):
            for g in [(0.0, 0.0, 0.0), (0.0, mf, 0.0), (-sm(45.0), 45.0, 90.0), (sm(45.0), 45.0, 90.0), (0.0, 20.0, 90.0)]:
                cm += goto(M.inverse(*g)) + turn(d)
                checks(('grid', g, d))
        cm += turn(0.0)
    cm += goto(M.inverse(*tm.OPEN))
    for fm in (0.0, 45.0, 89.5):
        for fp in (0.0, 90.0):
            cm += finger('index', fm, fp) + finger('middle', fm, fp)
            checks(('open', fm, fp))
    cm += finger('index', 0.0, 0.0) + finger('middle', 0.0, 0.0) + goto((0.0, 0.0, 0.0)) + turn(0.0)
    # 5) insertion paths of the parts this concept adds or changes (orchestrator 2026-12-07: a pin pushed along its axis
    # from outside must not hit material): copies of the part, moved back along its path in steps (world frame), at the
    # as-built pose; the drawn brake squeezes are allowed (volume <= the lens)
    R = T[:3, :3]
    paths = []
    # hand shafts: slide into their bores from the front (-X local) first; rods, rod pins and knobs come after them
    own = set(knobs) | {A.cname('pin_k', f'K{i}') for i in range(3)} | {A.cname(v5.RODS[i], 'R') for i in range(3)}
    for i in range(3):
        paths.append((shafts[i], R @ np.array([-1.0, 0, 0]), v5.XB - v5.FLANGE[1] + 1.0, [n for n in printed_thumb if n not in own and n != shafts[i]], 'frame_G'))
    for i in range(3):            # knob: pressed on the square end from behind (+X local)
        paths.append((knobs[i], R @ np.array([1.0, 0, 0]), gt.KNOB_T + 2.0, [n for n in thumb if n != knobs[i]], None))
    if concept == 'T2':           # turn knob pressed on from below; the base slid onto the journal (= module lowered in)
        paths.append((tknob, R @ np.array([0, 0, -1.0]), gt.TKNOB['t'] + 2.0, [n for n in thumb if n != tknob], None))
        paths.append((base, R @ np.array([0, 0, -1.0]), gt.BEAR_Z[1] - gt.BEAR_Z[0] + 2.0, [n for n in thumb if n not in (base, tknob)], hub))
    pidx = []
    for body, u, length, against, lens_pair in paths:
        nst = max(2, int(math.ceil(length / 2.0)))
        for j in range(1, nst + 1):
            d = length * j / nst
            nm_ = f"path_{body}_{j}"
            cm.append({"command": "solid.move", "params": {"bodies": [body], "translate": [round(float(v), 5) for v in u * d], "copy": True, "body_name": nm_, "name": nm_}})
            cm.append({"command": "inspect.interference", "params": {"bodies": [nm_], "against": against}})
            pidx.append((len(cm) - 1, body, round(d, 2), lens_pair))
    with open(os.path.join(ROOT, script), 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    if reuse:
        r = json.load(open(os.path.join(ROOT, SCR, f'r_{concept}.json')))
    else:
        with tempfile.TemporaryDirectory() as td:
            rf = os.path.join(td, 'r.json')
            pr = cli('run', script, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
            assert pr.returncode == 0, (pr.stdout[-1500:], pr.stderr[-1500:])
            r = json.load(open(rf))
            open(os.path.join(ROOT, SCR, f'r_{concept}.json'), 'w').write(json.dumps(r))
    assert len(r) == len(cm), (len(r), len(cm))
    res = []

    def check(n, ok, val):
        res.append((f"{concept}: {n}", bool(ok), val))

    vals = lambda x: {j['name']: j['values'][0]['value'] for j in x['joints'] if j.get('values')}  # noqa: E731
    origin = lambda x, jn: np.array(next(j['frame_a']['origin'] for j in x['joints'] if j['name'] == jn))  # noqa: E731
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not t['name'].startswith('servo_') and not f.sweep_noop(t)]
    noop = [t['name'] for t in ev['timeline'] if f.sweep_noop(t)]
    check('no feature errors / warnings', not bad, bad or f'none; {len(noop)} sweep steps cut nothing (v3 slots, by design)')
    j0 = r[0]
    types = [j['type'] for j in j0['joints']]
    check('joints solve: no conflicts, nothing floating; 2 v5a palm fingers inserted (flexible)',
          not j0.get('conflicts') and not j0.get('floating') and len(finger_bodies['index']) == len(finger_bodies['middle']) > 30,
          {t: types.count(t) for t in sorted(set(types))} | {'thumb bodies': len(thumb), 'palm bodies (printed)': len(palm), 'servo bodies': len(servo)})
    same, diff = 0, []
    for k_, pn in v5.PN_COMMON.items():
        for (kk, ii) in A.comps:
            if kk != k_:
                continue
            mine = A.cname(kk, ii)
            ref = next((n for n in finger_bodies['index'] if n.startswith(f.parts.fname(pn)) and n.endswith(f"_{ii}")), None)
            if ref is None:
                diff.append((mine, 'no ref'))
            elif abs(vol[mine] / vol[ref] - 1) > 1e-4:
                diff.append((mine, round(vol[mine], 2), round(vol[ref], 2)))
            else:
                same += 1
    check('the thumb\'s v5 parts == the same parts of the v5a fingers (volume <= 0.01 %): the finger is unchanged',
          not diff and same >= 30, f"{same} parts equal; differ {diff}")
    # 1)
    for i, sv in sweeps.items():
        err, worst, moved, perr = 0.0, None, set(), 0.0
        for v in sv:
            k, s0 = idx[('sw', i, v)]
            got = vals(r[k])
            moved.add(round(got[INPUTS[i]], 1))
            ok_in = abs(got[INPUTS[i]] - v) < 0.05
            fw = M.forward(*s0)
            for j, w in zip(J4, fw):
                e = abs(got[j] - w) if ok_in else 99.0
                if e > err:
                    err, worst = e, (round(v, 1), j, round(got[j], 2), round(w, 2))
            for j, w in zip(HORNS, M.horns(*s0)):
                e = abs(got[j] - w)
                if e > err:
                    err, worst = e, (round(v, 1), j, round(got[j], 2), round(w, 2))
            for ax in ('PIP', 'DIP'):
                perr = max(perr, float(np.linalg.norm(origin(r[k], ax) - model_axis(T, *fw[:3], ax))))
            last = got
        check(f'{INPUTS[i]} driven {sv[0]:.1f} .. {sv[-1]:.1f} ({len(sv)} steps), the other two locked: moved; sway / MCP / PIP / DIP / '
              'hand shafts == model (<= 0.5 deg); PIP / DIP axes in the palm == thumbv5.pose_matrix (<= 0.2 mm)',
              len(moved) == len(sv) and err <= 0.5 and perr <= 0.2,
              f"max err {err:.3f} deg {worst}; axis err {perr:.4f} mm; end: " + ' '.join(f"{j} {last[j]:.1f}" for j in J4))
    if concept == 'T2':
        perr, got_t = 0.0, []
        for k, d, s0 in tsteps:
            g_ = vals(r[k])
            got_t.append(round(g_['TURN'], 2))
            Tt = tm.pose_matrix(tm.POSE, tm.POSE['turn'] + d)
            fw = M.forward(*s0)
            for ax in ('PIP', 'DIP'):
                perr = max(perr, float(np.linalg.norm(origin(r[k], ax) - model_axis(Tt, *fw[:3], ax))))
        check(f'TURN driven {gt.DELTA[0]} .. {gt.DELTA[1]} (turn {tm.TURN_RANGE[0]} .. {tm.TURN_RANGE[1]}): reached, PIP / DIP axes == model (<= 0.2 mm)',
              len(tsteps) == 3 and all(abs(a - b) < 0.05 for a, (_, b, _) in zip(got_t, tsteps)) and perr <= 0.2, f"TURN {got_t}; axis err {perr:.4f} mm")
    err, worst, moved = 0.0, None, 0.0
    for k, s0, b in hsteps:
        got, want = vals(r[k]), M.pose(b, guess=s0)
        moved = max(moved, max(abs(got[j] - w0) for j, w0 in zip(INPUTS, s0)))
        for j, w in zip(INPUTS, want):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (tuple(round(q, 1) for q in b), j, round(got[j], 2), round(w, 2))
    check(f'each hand shaft driven alone ({len(hsteps)} steps of 6 deg, the other two locked): the thumb moved, sway / MCP / crank == forward model (<= 0.5 deg)',
          len(hsteps) == 12 and moved > 2.0 and err <= 0.5, f"max err {err:.3f} {worst}; largest move {moved:.1f}")
    # 3)
    short = lambda q: (tuple(sorted(n_.split('_')[0] for n_ in (q.get('a', '?_?'), q.get('b', '?_?')))) if isinstance(q, dict) else q)  # noqa: E731
    fd = {}
    for j, s0, i in finds:
        x = r[idx[('find', j, s0)]]['values'][0]
        fd[(j, s0)] = (x['min'], x['max'], short(x.get('min_by')), short(x.get('max_by')))
    z3 = (0.0, 0.0, 0.0)
    lo, hi, a_, b_ = fd[('MCP', z3)]
    check(f'MCP (CMC swing) range to first contact == {v5.MCP_STOP} (<= 0.3 deg) by the v5 stops (proximal on fork | lug pin on fork), base takes nothing',
          lo is not None and hi is not None and abs(lo - v5.MCP_STOP[0]) <= 0.3 and abs(hi - v5.MCP_STOP[1]) <= 0.3
          and a_ == ('fork', 'proximal') and b_ == ('fork', 'pin'), f"{lo} .. {hi}; stops {a_} | {b_}; curled: {fd[('MCP', (0.0, 0.0, k90))]}")
    lo, hi, a_, b_ = fd[('SWAY', z3)]
    check(f'SWAY (CMC abduction) range to first contact == {v5.SWAY_STOP} (find_limits mesh tolerance: -0.3 .. +1.5 deg as verify_v5) by fork on frame',
          lo is not None and hi is not None and -1.5 <= lo - v5.SWAY_STOP[0] <= 0.3 and -0.3 <= hi - v5.SWAY_STOP[1] <= 1.5
          and a_ == b_ == ('fork', 'frame'), f"{lo} .. {hi}; stops {a_} | {b_}")
    lo, hi, a_, b_ = fd[('CRANK', z3)]
    fing = {'proximal', 'middle', 'distal', 'link2', 'pin', 'link'}
    check(f'CRANK (thumb MCP + IP curl) range to first contact == {v5.CRANK_STOP} (<= 0.3 deg) by the finger\'s own stops',
          lo is not None and hi is not None and abs(lo - v5.CRANK_STOP[0]) <= 0.3 and abs(hi - v5.CRANK_STOP[1]) <= 0.3 and set(a_) <= fing and set(b_) <= fing,
          f"{lo} .. {hi} = PIP {M.pip_of_k(max(lo or 0, M._pk[0][0])):.1f} .. {M.pip_of_k(min(hi or 0, M._pk[-1][0])):.1f}; stops {a_} | {b_}")
    b = gt.TBRAKE
    lens = lens_area(gt.JOURNAL_D / 2, b['nose_r'], gt.JOURNAL_D / 2 - b['squeeze'] + b['nose_r']) * (gt.BEAR_Z[1] - gt.BEAR_Z[0])
    if concept == 'T2':
        rows = []
        for k, e, d, a in tstop:
            x = r[k]
            v = sum(q['volume_mm3'] for q in x['interferences'])
            rows.append((round(a, 2), d, round(v, 2), round(v - lens, 3), len(x['unchecked'])))
        ok = len(rows) == 4 and all(u == 0 and ((abs(w) <= 0.15 * lens) if d < 0 else (w > 0.01)) for _, d, _, w, u in rows)
        check(f'TURN stops == {gt.DELTA} (turn {tm.TURN_RANGE}): hub / base overlap == the brake lens ({lens:.2f} mm3, +-15 %) 0.25 deg inside both stops, '
              'more (the lug in the groove end) 0.25 deg past them (exact interference)', ok, f"(TURN, offset, overlap, minus lens, unchecked): {rows}")
    # 4) pinch + grid + open
    def near_list(x):
        return sorted((d['distance_mm'], a, d['body']) for a, lst in x['nearest'].items() for d in lst)

    def pose_ok(k):
        xs = [r[k + 1], r[k + 2], r[k + 3]]
        ov = [(q['a'], q['b'], round(q['volume_mm3'], 2)) for x in xs for q in x['overlaps']]
        un = sum(len(x['unchecked']) for x in xs)
        bt = None
        if concept == 'T2':
            xi = r[k + 4]
            v = sum(q['volume_mm3'] for q in xi['interferences'])
            bt = round(v, 2)
            if abs(v - lens) > 0.15 * lens or xi['unchecked']:
                ov.append(('hub/base', 'not the brake lens', bt))
        return ov, un, near_list(r[k + 1]), near_list(r[k + 2]) + near_list(r[k + 3]), bt

    prow = []
    for (key, nm), (tu, th, fg, n) in pinches.items():
        if key != concept:
            continue
        k0, s_, d_, fs = idx[('pinch', nm)]
        got = vals(r[k0])
        pair = r[k0 - 1]
        pd = (pair['nearest'].get('distal_D') or [{}])[0].get('distance_mm')
        ov, un, near_p, near_t, bt = pose_ok(k0)
        if pair['overlaps']:
            ov.append(('distal_D', dist[nm], 'overlap'))
        ft = (got[f'{nm}:1: SWAY'], got[f'{nm}:1: MCP'], got[f'{nm}:1: PIP'], got[f'{nm}:1: DIP'])
        Tt = tm.pose_matrix(tm.POSE, tm.POSE['turn'] + got.get('TURN', 0.0)) if concept == 'T2' else T
        pt, nt = tm.pad(Tt @ tm.finger_frames(got['SWAY'], got['MCP'], got['PIP'], got['DIP'])['distal'])
        dy = 0.0 if nm == 'index' else -tm.PITCH
        pf, nf = tm.pad(tm.lane(dy) @ tm.finger_frames(*ft)['distal'])
        na = tm.angle(nt, -nf)
        clos = near_p[0] if near_p else None
        others = [q for q in near_p if not (q[1] == 'distal_D' and q[2] == dist[nm])]
        ok = (pd is not None and 0 < pd <= tm.DIST_MAX and not ov and un == 0 and na <= tm.NORMAL_MAX
              and abs(got['MCP'] - th[1]) < 0.3 and abs(ft[1] - fg[0]) < 0.3 and abs(ft[2] - fg[1]) < 0.6 and abs(ft[0]) < 0.3)
        prow.append(ok)
        check(f"pinch thumb pad on the {nm} pad (thumb sway / MCP / PIP {th}, {nm} MCP / PIP {fg}" + (f", turn {tu}" if tu is not None else f", turn {tm.POSE['turn']} fixed")
              + f"): distal to distal <= {tm.DIST_MAX} mm, no overlap anywhere, none unchecked, pad normals <= {tm.NORMAL_MAX} deg from opposed",
              ok, f"distal-distal {pd if pd is None else round(pd, 3)} mm; normal {na:.1f} deg (model {n}); pads {np.round(pt, 1).tolist()} / {np.round(pf, 1).tolist()}; "
              f"read back thumb {[round(got[j], 2) for j in J4]}, {nm} {[round(v, 2) for v in ft]}; closest other thumb/palm pair "
              f"{(round(others[0][0], 3), others[0][1], others[0][2]) if others else None}; overlaps {ov[:4]}; unchecked {un}")
    for tag, label in (('grid', 'pose grid'), ('open', 'open pose')):
        fails, closest, closest_t, nun, npos, bts = [], None, None, 0, 0, []
        for kk, vv in idx.items():
            if not isinstance(kk, tuple) or kk[0] != tag:
                continue
            k0 = vv[0]
            npos += 1
            ov, un, near_p, near_t, bt = pose_ok(k0)
            nun += un
            if bt is not None:
                bts.append(bt)
            if ov or un:
                fails.append((kk[1:], ov[:3], un))
            if near_p and (closest is None or near_p[0][0] < closest[0]):
                closest = (round(near_p[0][0], 3), near_p[0][1], near_p[0][2], kk[1:])
            nt_ = [q for q in near_t if q[0] > 0.0]
            if nt_ and (closest_t is None or nt_[0][0] < closest_t[0]):
                closest_t = (round(nt_[0][0], 3), nt_[0][1], nt_[0][2], kk[1:])
        what = (f'{npos} thumb poses (sway at the envelope -1 deg, MCP 0 / 45 / {mf}, PIP 0 / 90' + (f'; turn ends {gt.DELTA[0] + 0.5} / {gt.DELTA[1] - 0.5} at 5 poses' if concept == 'T2' else '') + ')') \
            if tag == 'grid' else f'open thumb (MCP {tm.OPEN[1]}) with index + middle at MCP 0 / 45 / 89.5 x PIP 0 / 90 ({npos} poses)'
        check(f'{label}: {what}: thumb + base vs the palm\'s printed parts and base / knobs' + (' / hub' if concept == 'T2' else '') +
              ' vs the thumb\'s parts: no overlap, none unchecked' + (' (hub / base: only the brake lens)' if concept == 'T2' else ''),
              not fails and nun == 0 and npos >= (6 if tag == 'open' else 13),
              f"closest thumb/palm {closest}; closest new part / thumb {closest_t}; fails {fails[:4]}" + (f"; hub/base overlap {min(bts):.2f} .. {max(bts):.2f}" if bts else ''))
    # insertion paths
    lens_s = lens_area(v5.DRUM_D / 2, v5.BRAKE['nose_r'], v5.DRUM_D / 2 - v5.BRAKE['squeeze'] + v5.BRAKE['nose_r']) * (v5.XB - v5.XFB)
    allow = {'frame_G': lens_s, hub: lens}
    hit, nchk, nun = [], 0, 0
    for k, body, d, lp in pidx:
        x = r[k]
        nchk += 1
        nun += len(x['unchecked'])
        for q in x['interferences']:
            other = q['b'] if q['a'].startswith('path_') else q['a']
            if other == lp and q['volume_mm3'] <= 1.05 * allow[lp]:
                continue
            hit.append((body, d, other, round(q['volume_mm3'], 2)))
    bodies_p = sorted({b for _, b, _, _ in pidx})
    check(f'insertion paths ({len(bodies_p)} added / changed parts: hand shafts from the front, knobs from behind' + (', turn knob from below, base onto the journal' if concept == 'T2' else '')
          + f'; {nchk} positions in 2 mm steps): nothing in the way (drawn brake squeeze only: <= its lens volume)',
          not hit and nun == 0 and nchk >= 30, f"hits {hit[:6]}; unchecked {nun}; parts {bodies_p}")
    # seats
    k0 = idx[('grid', (0.0, 0.0, 0.0), 0.0)][0]
    seat = [q for q in near_list(r[k0 + 1]) if q[1] == base]
    seat_f = [q for q in near_list(r[k0 + 2]) if q[1] == base and q[2] == 'frame_G']
    check('base seats: base to palm side face and base to brick face read their drawn 0.1 (+-0.02)',
          seat and abs(seat[0][0] - 0.1) <= 0.02 and (concept == 'T2' or (seat_f and abs(seat_f[0][0] - 0.1) <= 0.02)),
          f"palm {[(round(q[0], 3), q[2]) for q in seat[:2]]}; brick {[(round(q[0], 3)) for q in seat_f[:1]] if concept == 'T1' else 'T2: base not on the brick (hub turns)'}")
    return res, A, info


def holes_and_servo(concept, A):
    """Insert holes cut material (a scratch build without them) and, for T1, the servo brick variant."""
    res = []
    saved = gt.MOUNT_HOLES
    gt.MOUNT_HOLES = ()
    try:
        _, _, js = gt.write(concept)
    finally:
        gt.MOUNT_HOLES = saved
    js2 = f"{SCR}/{gt.NAMES[concept]}_noholes.json"
    os.replace(os.path.join(ROOT, js), os.path.join(ROOT, js2))
    gt.write(concept)                                    # put the real script back
    ev0 = build_sc(js2, js2[:-5] + '.sc')
    ev1 = json.loads(cli('eval', f"{gt.CDIR}/cad/{gt.NAMES[concept]}.sc", capture_output=True, text=True, check=True).stdout)
    v0 = next(b['volume_mm3'] for b in ev0['bodies'] if b['name'] == 'base_B')
    v1 = next(b['volume_mm3'] for b in ev1['bodies'] if b['name'] == 'base_B')
    want = len(gt.MOUNT_HOLES) * math.pi * (gt.INSERT[0] / 2) ** 2 * gt.INSERT[1]
    res.append((f"{concept}: palm interface: {len(gt.MOUNT_HOLES)} insert holes D{gt.INSERT[0]} x {gt.INSERT[1]} cut material (volume drop == {want:.1f} mm3 +-3 %)",
                abs((v0 - v1) - want) <= 0.03 * want, f"base {v0:.1f} -> {v1:.1f} mm3 (drop {v0 - v1:.1f})"))
    if concept != 'T1' or os.environ.get('THUMB_NOSERVO'):
        return res
    _, info_s, jss = gt.write('T1', servo=True)
    sc = jss[:-5] + '.sc'
    evs = build_sc(jss, sc)
    bad = [(t['name'], t['error'] or t['warning']) for t in evs['timeline'] if (t['error'] or t['warning']) and not t['name'].startswith('servo_') and not f.sweep_noop(t)]
    sv = [b['name'] for b in evs['bodies'] if b['name'].startswith('SJ-')]
    n_palm_sj = sum(b['name'].startswith('SJ-') for b in ev1['bodies'])        # the manual T1 has only the palm's servos
    cmd = [{"command": "joint.list", "params": {"exclude_rigid": True}},
           {"command": "inspect.clearance", "params": {"bodies": ['base_B'], "against": [b['name'] for b in evs['bodies'] if ' ' not in b['name'] and b['name'] != 'base_B' and not b['name'].startswith('GRIP-')], "nearest": 2}}]
    sj = f"{SCR}/servo_check.json"
    open(os.path.join(ROOT, sj), 'w').write(json.dumps(cmd))
    with tempfile.TemporaryDirectory() as td:
        rf = os.path.join(td, 'r.json')
        pr = cli('run', sj, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
        assert pr.returncode == 0, pr.stderr[-800:]
        rs = json.load(open(rf))
    rm = json.load(open(os.path.join(ROOT, SCR, 'r_T1.json')))[0]
    org = lambda x, jn: np.array(next(j['frame_a']['origin'] for j in x['joints'] if j['name'] == jn))  # noqa: E731
    ax_err = max(float(np.linalg.norm(org(rs[0], h) - org(rm, h))) for h in HORNS)
    x = rs[1]
    near = sorted((round(d['distance_mm'], 3), d['body']) for a, lst in x['nearest'].items() for d in lst)
    res.append(("T1: servo-ready: the same thumb with v5a's servo brick (3 SCS0009 on the same input axes) builds without errors; its horn "
                "axes == the manual hand-shaft axes (<= 0.01 mm); the base fits it (no overlap, none unchecked)",
                not bad and len(sv) - n_palm_sj == 12 and ax_err <= 0.01 and not x['overlaps'] and not x['unchecked'],
                f"errors {bad[:3]}; servo STEP bodies {len(sv)} - {n_palm_sj} in the palm = {len(sv) - n_palm_sj} (3 x 4); axis err {ax_err:.5f} mm; base nearest {near[:3]}"))
    return res


if __name__ == '__main__':
    keys = sys.argv[1:] or ['T1', 'T2']
    out = []
    for k in keys:
        res, A, info = main(k)
        out += res
        out += holes_and_servo(k, A)
    logp = os.path.join(ROOT, LOG)
    old = []
    if set(keys) != {'T1', 'T2'} and os.path.exists(logp):        # keep the other concept's lines
        old = [ln for ln in open(logp).read().splitlines() if ln[6:8] not in keys and not ln.endswith('PASS') or ln.startswith(('PASS', 'FAIL')) and ln[6:8] not in keys]
        old = [ln for ln in old if ln.startswith(('PASS', 'FAIL'))]
    lines = old + [f"{'PASS' if ok else 'FAIL'}  {n}  {v}" for n, ok, v in out]
    npass = sum(ln.startswith('PASS') for ln in lines)
    for ln in lines:
        print(ln)
    with open(logp, 'w') as fh:
        fh.write('\n'.join(lines) + f"\n{npass}/{len(lines)} PASS\n")
    print(f"{npass}/{len(lines)} PASS")
    sys.exit(0 if npass == len(lines) else 1)
