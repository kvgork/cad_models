"""Check the v5 concept models in SolidCraft.   python3 articulated_finger/tools/verify_v5_concepts.py [C2 | A B C ...]

Default: the live concepts (gen_v5_concepts.LIVE). A, B, C are the first, wide concepts (kept in _superseded / _rejected).

Builds concepts/v5_3dof/cad/C5<x>_*.sc from gen_v5_concepts.py (no export steps: asserted), writes
cad/C5<x>_*.verify.json, runs it on the .sc and writes cad/C5<x>_*.verify.log:
  - no feature errors (vendor STEP tolerance note ignored; no-op cut warnings only on `_sweep_` cuts);
  - dovetail numbers == GRIP-0002's script;
  - joints solve: no conflicts, nothing floating;
  - each servo input driven over its range with the other two locked (joint.limits min = max): the motion
    happened, sway / MCP / PIP / DIP == fingerv5.py (<= 0.5 deg);
  - the corners MCP 0 / 90 x sway -20 / +20 x PIP 0 / 90 (+ the straight pose): reached through the inverse model
    (the compensation law), angles == wanted (<= 0.5 deg), printed parts: no overlap (clearance + exact
    interference), unchecked pairs counted, closest pair >= GAP;
  - the three servos against every printed part at the straight pose: no overlap, seats and splines read their
    drawn gaps;
  - lane concepts (C2): the corner poses follow the sway envelope (fingerv5.Lane.sway_max: full sway up to MCP 20,
    less when flexed); everything but the tester adapter lies inside the lane pitch at the straight pose; and a hand
    of three fingers at the pitch (cad/<name>_hand3.sc: the finger inserted three times, flexible) is driven to
    poses where neighbours come close: the centre finger (printed parts + servos) against both neighbours, no
    overlap, unchecked pairs counted, plus one pose that must overlap (the check sees the neighbour).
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
import gen_v5_concepts as v5  # noqa: E402

ROOT = f.ROOT
GAP = 0.04
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=12G', '-p', 'MemoryHigh=10G', '-p', 'MemorySwapMax=0', '--']
J4 = ("SWAY", "MCP", "PIP", "DIP")
MODEL = v5.MODELS


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def hand(key, info, M, sc_rel, res):
    """Lane concepts: three fingers side by side at the lane pitch (the built finger inserted three times, flexible:
    each has its own joints), driven to poses where neighbours come close; the centre finger against both others."""
    pitch = info['lane']['pitch']
    skip = info['lane']['exclude']                # the tester adapter is wider than the lane and no part of a hand
    name = v5.NAMES[key]
    hsc = f"{v5.cdir(key, 'cad')}/{name}_hand3.sc"
    fing = (("C", 0.0), ("P", pitch), ("N", -pitch))
    bld = [{"command": "component.insert_design", "params": dict(path=sc_rel, name=nm, flexible=True, **({"translate": [0, dy, 0]} if dy else {}))}
           for nm, dy in fing]
    bld += [{"command": "occurrence.ground", "params": {"occurrence": f"{nm}:1", "grounded": True}} for nm in ("P", "N")]
    bld += [{"command": "joint.list", "params": {}}]
    inputs = info['inputs']
    pre = {"C": "", "P": "P:1: ", "N": "N:1: "}
    jn = lambda fg, j: pre[fg] + j                # noqa: E731
    drive = lambda j, a: {"command": "joint.drive", "params": {"joint": j, "value": round(a, 4)}}  # noqa: E731
    out = +1.0 if m5._rs((0.0, 0.0, 1.0), math.radians(10.0))[1] > 0 else -1.0     # sway sign that moves the tip toward +Y
    s20, s45, s90 = M.sway_max(0.0), round(M.sway_max(45.0), 1), M.sway_max(m5.MCP_T)
    z = (0.0, 0.0, 0.0)
    glim = M.sway_gap_limit()                     # fingers' sides meet (18 wide boxes at the pitch)
    conv = max(2.0, math.floor(glim) - 1.0)
    over = float(round(glim + 5.5))
    poses = [("all straight", dict(C=z, P=z, N=z)),
             (f"all swayed +{s20:.0f} (parallel)", dict(C=(s20, 0, 0), P=(s20, 0, 0), N=(s20, 0, 0))),
             (f"all swayed -{s20:.0f} (parallel)", dict(C=(-s20, 0, 0), P=(-s20, 0, 0), N=(-s20, 0, 0))),
             (f"spread: neighbours {s20:.0f} away from the centre finger", dict(C=z, P=(out * s20, 0, 0), N=(-out * s20, 0, 0))),
             (f"neighbours {conv:.0f} toward the straight centre finger", dict(C=z, P=(-out * conv, 0, 0), N=(out * conv, 0, 0))),
             ("centre MCP 90, neighbours straight", dict(C=(0, 90, 0), P=z, N=z)),
             ("centre MCP 90 + PIP 90, neighbours straight", dict(C=(0, 90, 90), P=z, N=z)),
             ("centre PIP 90, neighbours straight", dict(C=(0, 0, 90), P=z, N=z)),
             (f"centre MCP 90 + PIP 90 twisted +{s90:.0f}, neighbours straight", dict(C=(s90, 90, 90), P=z, N=z)),
             (f"centre MCP 90 + PIP 90 twisted -{s90:.0f}, neighbours straight", dict(C=(-s90, 90, 90), P=z, N=z)),
             ("all MCP 90 + PIP 90 (fist)", dict(C=(0, 90, 90), P=(0, 90, 90), N=(0, 90, 90))),
             (f"all MCP 45 + PIP 45, swayed +{s45} (parallel)", dict(C=(s45, 45, 45), P=(s45, 45, 45), N=(s45, 45, 45))),
             ("centre straight, neighbours MCP 90 + PIP 90", dict(C=z, P=(0, 90, 90), N=(0, 90, 90)))]
    probe = (f"SENSITIVITY: +Y neighbour swayed {over:.0f} toward the straight centre finger (must overlap)", dict(C=z, P=(-out * over, 0, 0), N=z))
    with tempfile.TemporaryDirectory() as td:
        bf, rf = os.path.join(td, 'b.json'), os.path.join(td, 'r.json')
        json.dump(bld, open(bf, 'w'))
        cli('run', bf, '--save', os.path.join(ROOT, hsc), '--results', '--json-out', rf, check=True, stdout=subprocess.DEVNULL)
        rb = json.load(open(rf))
        assert len(rb) == len(bld), (len(rb), len(bld))
        bod = {nm: [b for b in rb[i]['bodies'] if not b.startswith(skip)] for i, (nm, _) in enumerate(fing)}
        prn = {nm: [b for b in bod[nm] if not b.startswith('SJ-')] for nm in bod}
        j0 = rb[-1]
        jnames = {j['name'] for j in j0['joints']}
        need = [jn(fg, j) for fg in pre for j in inputs + J4[2:]]
        res.append((f'hand of 3 fingers at pitch {pitch:.0f} ({hsc.split("/")[-1]}): joints solve, no conflicts, nothing floating, '
                    'each finger has its own joints', not j0.get('conflicts') and not j0.get('floating') and all(n in jnames for n in need)
                    and all(len(bod[nm]) == len(bod["C"]) for nm in bod),
                    f"{len(j0['joints'])} joints, {len(bod['C'])} bodies per finger (tester adapters left out), floating {len(j0.get('floating', []))}"))
        cm, at = [], []
        cur = {fg: [0.0, 0.0, 0.0] for fg in pre}
        jl = {"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}
        for label, ps in poses + [probe]:
            for fg in pre:
                tgt = M.inverse(*ps[fg])
                # a flexible occurrence's joints keep the finger design's limits (joint.limits is refused on them), so
                # the other inputs cannot be locked here: drive the three in the model's order, then each once more,
                # and let the read-back below prove the pose
                steps = [(i, v) for i, v in M.path(tuple(cur[fg]), tuple(tgt))]
                if all(abs(cur[fg][i] - v) < 1e-9 for i, v in steps[1:]) and abs(cur[fg][0] - tgt[0]) < 1e-9:
                    continue
                for i, v in steps:
                    cm.append(drive(jn(fg, inputs[i]), v))
                    cur[fg][i] = v
                cm += [drive(jn(fg, inputs[i]), cur[fg][i]) for i in (1, 2, 0)]
            cm += [jl, {"command": "inspect.interference", "params": {"bodies": bod["C"], "against": bod["P"] + bod["N"]}},
                   {"command": "inspect.clearance", "params": {"bodies": prn["C"], "against": prn["P"] + prn["N"], "nearest": 1}}]
            at.append(len(cm) - 3)
        pf = os.path.join(td, 'p.json')
        json.dump(cm, open(pf, 'w'))
        if os.environ.get('V5_KEEP'):
            json.dump(cm, open(os.path.join(os.environ['V5_KEEP'], f'ph_{name}.json'), 'w'))
        pr = cli('run', pf, '--in', os.path.join(ROOT, hsc), '--results', '--json-out', rf, capture_output=True, text=True)
        assert pr.returncode == 0, (pr.stdout[-1500:], pr.stderr[-1500:])
        r = json.load(open(rf))
        if os.environ.get('V5_KEEP'):
            open(os.path.join(os.environ['V5_KEEP'], f'rh_{name}.json'), 'w').write(json.dumps(r))
    assert len(r) == len(cm), (len(r), len(cm))
    err, worst, fails, gaps, nun = 0.0, None, [], [], 0
    for (label, ps), k in zip(poses, at):
        got = {j['name']: j['values'][0]['value'] for j in r[k]['joints'] if j.get('values')}
        for fg in pre:
            want = (ps[fg][0], ps[fg][1], ps[fg][2], m5.dip_of_pip(ps[fg][2]))
            for j, w in zip(J4, want):
                e = abs(got[jn(fg, j)] - w)
                if e > err:
                    err, worst = e, (label, fg, j, round(got[jn(fg, j)], 2), w)
        xi, x = r[k + 1], r[k + 2]
        nun += len(xi['unchecked']) + len(x['unchecked'])
        near = sorted((d['distance_mm'], a, d['body']) for a, lst in x['nearest'].items() for d in lst)
        gaps.append((label, round(near[0][0], 2), near[0][1], near[0][2]))
        if xi['interferences'] or x['overlaps'] or xi.get('budget_exceeded') or x.get('truncated'):
            fails.append((label, [(q['a'], q['b'], round(q['volume_mm3'], 2)) for q in xi['interferences']][:4],
                          [(q['a'], q['b']) for q in x['overlaps']][:4]))
    res.append((f'hand: {len(poses)} poses of the 3 fingers reached, every finger sway / MCP / PIP / DIP == wanted (<= 0.5 deg)',
                len(at) == len(poses) + 1 and err <= 0.5, f"max err {err:.3f} {worst}"))
    res.append((f'hand: centre finger (printed parts + servos) against both neighbours at those {len(poses)} poses: no overlap '
                f'(exact interference + clearance), {nun} unchecked', not fails and nun == 0,
                f"closest printed pair per pose: {gaps}; fails {fails}"))
    xi = r[at[-1] + 1]
    res.append(('hand: the check sees a neighbour: ' + probe[0], len(xi['interferences']) > 0,
                [(q['a'], q['b'], round(q['volume_mm3'], 1)) for q in xi['interferences']][:3]))


def main(key):
    A, info = v5.build(key)
    js = A.write()
    M = MODEL[key]
    inputs = info['inputs']                       # joint names of the three servo inputs, model order
    sc = os.path.join(ROOT, js[:-5] + '.sc')
    script = os.path.join(ROOT, js[:-5] + '.verify.json')
    src_cmds = json.load(open(os.path.join(ROOT, js)))
    assert not any('export' in s['command'] for s in src_cmds)
    cli('run', js, '--save', sc, check=True, stdout=subprocess.DEVNULL)
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    names = [b['name'] for b in ev['bodies']]
    servo = [n for n in names if n.startswith('SJ-')]
    printed = [n for n in names if not n.startswith('SJ-')]
    lims = info['input_limits']
    drive = lambda j, a: {"command": "joint.drive", "params": {"joint": j, "value": round(a, 4)}}  # noqa: E731
    lim_j = lambda j, lo, hi: {"command": "joint.limits", "params": {"joint": j, "min": round(lo, 4), "max": round(hi, 4)}}  # noqa: E731
    jl = {"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}
    cm, idx = [{"command": "joint.list", "params": {}}], {}
    cur = [0.0, 0.0, 0.0]

    def go(i, v):
        """Drive input i to v with the other two locked where they are."""
        out = [lim_j(inputs[k], cur[k], cur[k]) for k in range(3) if k != i]
        out += [lim_j(inputs[i], *lims[i]), drive(inputs[i], v)]
        cur[i] = v
        return out

    def goto(target):
        out = []
        for i, v in M.path(tuple(cur), tuple(target)):
            out += go(i, v)
        return out
    # 1) each input alone over its range
    sweeps = info['sweeps']                       # {input index: [values]}
    for i, vals in sweeps.items():
        cm += goto((0.0, 0.0, 0.0))
        for v in vals:
            cm += go(i, v) + [jl]
            idx[('sw', i, v)] = (len(cm) - 1, tuple(cur))
    # 2) corners
    smax = getattr(M, 'sway_max', lambda mcp: m5.SWAY_T)       # lane concepts: the sway envelope narrows with MCP
    r1 = lambda v: round(v, 1)                                 # noqa: E731
    corners = [(0.0, 0.0, 0.0)] + [(sg * r1(smax(m)), m, p) for m in (0.0, m5.MCP_T) for p in (0.0, m5.PIP_T) for sg in (-1, 1)]
    corners += [(0.0, 45.0, 45.0), (-r1(smax(45.0)), 45.0, 45.0), (r1(smax(45.0)), 45.0, 45.0)]   # mid range: bars that cross mid-stroke
    if hasattr(M, 'sway_max'):                                 # the envelope's knee, and mid flexion fully curled
        corners += [(sg * r1(smax(m)), m, m5.PIP_T) for m in (M.SWAY_FULL_TO, 45.0) for sg in (-1, 1)]
    env = (f"sway +-{smax(0.0):.0f} up to MCP {M.SWAY_FULL_TO:.0f}, +-{smax(45.0):.1f} at 45, +-{smax(m5.MCP_T):.0f} at 90"
           if hasattr(M, 'sway_max') else f"sway -{m5.SWAY_T:.0f}/+{m5.SWAY_T:.0f}")
    for cn in corners:
        tgt = M.inverse(*cn)
        cm += goto(tgt) + [jl, {"command": "inspect.clearance", "params": {"bodies": printed, "nearest": 2}},
                           {"command": "inspect.interference", "params": {"bodies": printed}},
                           {"command": "inspect.interference", "params": {"bodies": servo, "against": printed}}]
        idx[('cn', cn)] = (len(cm) - 4, tuple(cur))
    # 3) servos against the printed parts, straight pose
    cm += goto((0.0, 0.0, 0.0))
    cm += [{"command": "inspect.clearance", "params": {"bodies": servo, "against": printed, "nearest": 3}},
           {"command": "inspect.interference", "params": {"bodies": servo, "against": printed}}]
    idx['servo'] = len(cm) - 2
    cm += [lim_j(inputs[k], *lims[k]) for k in range(3)]
    # 4) (C) the pose joints above are not the servos: drive each horn alone, the other two horns locked
    horns, hsteps = info.get('horns'), []
    if horns:
        hs = info.get('horn_sign', 1.0)
        for st in info['horn_poses']:
            cm += goto(st)
            b0 = M.horns(*st)
            cm += [lim_j(inputs[k], *lims[k]) for k in range(3)]
            for i in range(3):
                for d in info['horn_steps']:
                    cm += [lim_j(horns[k], hs * b0[k], hs * b0[k]) for k in range(3) if k != i]
                    cm += [lim_j(horns[i], *info['horn_limits'][i]), drive(horns[i], hs * (b0[i] + d)), jl]
                    b = list(b0)
                    b[i] += d
                    hsteps.append((len(cm) - 1, st, tuple(b)))
                cm += [drive(horns[i], hs * b0[i])]
            cm += [lim_j(horns[k], *info['horn_limits'][k]) for k in range(3)]
    with open(script, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    with tempfile.TemporaryDirectory() as td:
        rf = os.path.join(td, 'r.json')
        cli('run', script, '--in', sc, '--results', '--json-out', rf, check=True, stdout=subprocess.DEVNULL)
        r = json.load(open(rf))
        if os.environ.get('V5_KEEP'):                # raw results for a closer look (not part of the check)
            open(os.path.join(os.environ['V5_KEEP'], f'r_{v5.NAMES[key]}.json'), 'w').write(json.dumps(r))
    assert len(r) == len(cm), (len(r), len(cm))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))

    vals = lambda x: {j['name']: j['values'][0]['value'] for j in x['joints'] if j.get('values')}  # noqa: E731
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline']
           if (t['error'] or t['warning']) and not t['name'].startswith('servo_') and not f.sweep_noop(t)]
    noop = [t['name'] for t in ev['timeline'] if f.sweep_noop(t)]
    check('no feature errors / warnings (vendor STEP tolerance note ignored)', not bad,
          bad or f'none; {len(noop)} sweep steps cut nothing (v3 slots, by design)')
    src = json.load(open(os.path.join(ROOT, 'gripper_tester', 'cad', 'GRIP-0002_gripper-adapter.json')))
    dt = {s['params']['name']: float(s['params']['expression'].split()[0]) for s in src
          if s['command'] == 'parameters.add' and s['params']['name'] in f.DT}
    mine = {s['params']['name']: float(s['params']['expression'].split()[0]) for s in src_cmds
            if s['command'] == 'parameters.add' and s['params']['name'] in f.DT}
    check('dovetail numbers == GRIP-0002', dt == f.DT == mine and len(mine) == 5, mine)
    j0 = r[0]
    types = [j['type'] for j in j0['joints']]
    check('joints solve: no conflicts, nothing floating; 3 SCS0009 STEPs placed',
          not j0.get('conflicts') and not j0.get('floating') and len(servo) == 12,
          {t: types.count(t) for t in sorted(set(types))} | {'links': len(j0.get('links', []))})
    # single-input sweeps
    for i, sv in sweeps.items():
        err, worst, n, moved = 0.0, None, 0, set()
        for v in sv:
            k, st = idx[('sw', i, v)]
            got = vals(r[k])
            moved.add(round(got[inputs[i]], 1))
            want = M.forward(*st)
            n += 1
            ok_in = abs(got[inputs[i]] - v) < 0.05
            for j, w in zip(J4, want):
                e = abs(got[j] - w) if ok_in else 99.0
                if e > err:
                    err, worst = e, (round(v, 1), j, round(got[j], 2), round(w, 2))
            last = got
        check(f'{inputs[i]} driven {sv[0]:.1f} .. {sv[-1]:.1f} ({n} steps), the other two locked: it moved, '
              'sway / MCP / PIP / DIP == model (<= 0.5 deg)', n == len(sv) and len(moved) == len(sv) and err <= 0.5,
              f"max err {err:.3f} {worst}; end: " + ' '.join(f"{j} {last[j]:.1f}" for j in J4))
    if horns:
        hs = info.get('horn_sign', 1.0)
        err, worst, n = 0.0, None, 0
        for key_, kst in idx.items():
            if key_ == 'servo':
                continue
            k, st = kst
            got, want = vals(r[k]), M.horns(*st)
            n += 1
            for j, w in zip(horns, want):
                e = abs(hs * got[j] - w)
                if e > err:
                    err, worst = e, (tuple(round(q, 1) for q in st), j, round(hs * got[j], 2), round(w, 2))
        check(f'horn angles at all {n} driven poses == inverse model (<= 0.5 deg)', n == len(idx) - 1 and err <= 0.5,
              f"max err {err:.3f} {worst}")
        err, worst, moved = 0.0, None, 0.0
        for k, st, b in hsteps:
            got, want = vals(r[k]), M.pose(b, guess=st)
            moved = max(moved, max(abs(got[j] - w0) for j, w0 in zip(inputs, st)))
            for j, w in zip(inputs, want):
                e = abs(got[j] - w)
                if e > err:
                    err, worst = e, (tuple(round(q, 1) for q in b), j, round(got[j], 2), round(w, 2))
        check(f'each horn driven alone ({len(hsteps)} steps, the other two horns locked): the finger moved, '
              'sway / MCP / crank == forward model (<= 0.5 deg)',
              len(hsteps) == 3 * len(info['horn_poses']) * len(info['horn_steps']) and moved > 2.0 and err <= 0.5,
              f"max err {err:.3f} {worst}; largest move {moved:.1f}")
    # corners
    err, worst, fails, closest, nun, sfail = 0.0, None, [], None, 0, []
    for cn in corners:
        k, st = idx[('cn', cn)]
        got = vals(r[k])
        want = (cn[0], cn[1], cn[2], m5.dip_of_pip(cn[2]))
        for j, w in zip(J4, want):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (cn, j, round(got[j], 2), round(w, 2))
        x, xi, xs = r[k + 1], r[k + 2], r[k + 3]
        if xs['interferences'] or xs['unchecked'] or xs.get('budget_exceeded'):
            sfail.append((cn, [(q['a'][-12:], q['b']) for q in xs['interferences']][:4], len(xs['unchecked'])))
        near = sorted((d['distance_mm'], a, d['body']) for a, lst in x['nearest'].items() for d in lst)
        ok_i = not xi['interferences'] and not xi['unchecked'] and not xi.get('budget_exceeded')
        nun += len(x['unchecked']) + len(xi['unchecked'])
        low = [q for q in near if q[0] < GAP]
        # a 0 reading at a hole mouth (a pin seated in its hole) is accepted only when exact interference is empty
        mouth = ok_i and all(any(t in a + b for t in ('pin_', 'axle_')) for _, a, b in low)
        rest = [q for q in near if q[0] >= GAP or not mouth]
        if rest and (closest is None or rest[0][0] < closest[0]):
            closest = (round(rest[0][0], 3), rest[0][1], rest[0][2], cn)
        if not (ok_i and not x['overlaps'] and not x['unchecked'] and not x.get('truncated') and (mouth or not low)):
            fails.append((cn, [(q['a'], q['b']) for q in x['overlaps']][:5], [(q['a'], q['b']) for q in xi['interferences']][:5],
                          [(u['a'], u['b']) for u in x['unchecked']][:3],
                          [(round(d, 3), a, b) for d, a, b in low if not any(t in a + b for t in ('pin_', 'axle_'))][:5]))
    check(f'{len(corners)} poses (straight, MCP 0/90 x PIP 0/90 and MCP 45 / PIP 45 at the sway envelope: {env}) reached by the inverse model: '
          'sway / MCP / PIP / DIP == wanted (<= 0.5 deg)', err <= 0.5, f"max err {err:.3f} {worst}")
    check(f'printed parts at those {len(corners)} poses: no overlap (clearance + exact interference), '
          f'{nun} unchecked, closest >= {GAP} (pin mouths by interference)', not fails and nun == 0,
          f"closest {closest}; fails {fails}")
    check(f'3 servos vs printed parts at those {len(corners)} poses: no overlap (exact interference), none unchecked',
          not sfail, sfail or 'none')
    x, xi = r[idx['servo']], r[idx['servo'] + 1]
    near = sorted((round(d['distance_mm'], 3), a.split('-')[3][:6] + a[-4:], d['body']) for a, lst in x['nearest'].items() for d in lst)
    check('3 servos vs printed parts (straight): no overlap, none unchecked, seats / splines read their drawn gaps '
          f'(>= {GAP})', not x['overlaps'] and not x['unchecked'] and not xi['interferences'] and not xi['unchecked']
          and near and near[0][0] >= GAP, f"closest {near[:6]}; overlaps {[(q['a'], q['b']) for q in x['overlaps']][:6]} "
          f"unchecked {[(q['a'], q['b']) for q in x['unchecked']][:6]}")
    if info.get('lane'):
        ln = info['lane']
        wide = max(max(abs(b['bbox']['min'][1]), abs(b['bbox']['max'][1])) for b in ev['bodies'] if not b['name'].startswith(ln['exclude']))
        check(f"lane: everything but the tester adapter inside the pitch at the straight pose (|y| <= {ln['pitch'] / 2:.1f})",
              wide <= ln['pitch'] / 2, f"widest |y| {wide:.2f} -> static width {2 * wide:.1f} of {ln['pitch']:.0f}")
        hand(key, info, M, js[:-5] + '.sc', res)
    print(f'== {v5.NAMES[key]}  {len(printed)} printed bodies')
    wd = max(len(n) for n, _, _ in res)
    for n, ok, val in res:
        print(f"{'PASS' if ok else 'FAIL'}  {n:<{wd}}  {val}")
    with open(os.path.join(ROOT, js[:-5] + '.verify.log'), 'w') as fh:
        for n, ok, val in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {val}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS")
    return all(ok for _, ok, _ in res)


def hand_only(key):
    """The hand check alone, on the finger .sc as it is (python3 ... hand C2)."""
    A, info = v5.build(key)
    res = []
    hand(key, info, MODEL[key], f"{v5.cdir(key, 'cad')}/{v5.NAMES[key]}.sc", res)
    for n, ok, val in res:
        print(f"{'PASS' if ok else 'FAIL'}  {n}  {val}")
    return all(ok for _, ok, _ in res)


if __name__ == '__main__':
    if sys.argv[1:2] == ['hand']:
        sys.exit(0 if all([hand_only(k) for k in sys.argv[2:] or list(v5.LIVE)]) else 1)
    keys = sys.argv[1:] or list(v5.LIVE)
    sys.exit(0 if all([main(k) for k in keys]) else 1)
