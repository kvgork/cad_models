"""Check the v5 hand concepts (H2 / H3 x thumb T1 / T2) in SolidCraft.
    python3 articulated_finger/tools/verify_v5_hand.py [H2_T1 H3_T2 ...]

Builds the modules and each hand from gen_v5_hand.py (no export steps anywhere), runs a check script on each .sc and
writes concepts/v5_hand/cad/hand.verify.log (`N/N PASS` at the end). Per hand x thumb:
  - no feature errors / warnings in the hand (and in each module: no-op cuts only on `_sweep_` slots);
  - joints solve, nothing floating; every lane's v5 parts == the same parts of the v5a finger (volume <= 0.01 %);
  - fingers swaying toward each other over a pose grid (thumb open) and the thumb over its pose grid crossing the
    fingers (straight and curled): lanes vs lanes, thumb vs lanes + palm: no overlap, none unchecked, closest stated;
  - pinch thumb-index and thumb-middle (thumbv5.pinch_poses): distal-distal <= DIST_MAX, no overlap, normals
    <= NORMAL_MAX at the read-back angles; tripod (thumb on index + middle at once, handv5.tripod): the model's best
    pose driven in the CAD and reported (reached or not, against the same thresholds);
  - horn interface: the palm's recess / holes (model.faces) == GRIP-0002's script numbers; on the tester (GRIP-0001 +
    GRIP-0002 placed as in GRIP-9001) and on the SO-101 wrist (LIB-0006 at roll -180 .. 165 in 15 deg steps, + the roll
    servo): no overlap, none unchecked, closest stated;
  - mass (PETG 1.27 g/cm3 x FILL) and the moment about the wrist pitch axis vs the STS3215 torque;
  - insertion paths of the added parts: mount screws from above (before the lanes), each lane lowered onto the floor
    (2 mm steps), the thumb unit lowered onto its riser (2 mm steps);
  - servo swap (H2 T1): the index lane as v5a's servo brick builds, same input axes (<= 0.01 mm), fits the palm.
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5_hand as gh  # noqa: E402
import gen_v5_thumb as gt  # noqa: E402
import handv5 as hv  # noqa: E402
import thumbv5 as tm  # noqa: E402

ROOT = f.ROOT
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemoryHigh=3200M', '-p', 'MemorySwapMax=0', '--']
M = v5.M
LOG = f"{gh.CDIR}/cad/hand.verify.log"
SCR = gh.SCRATCH
L6 = ("lib/so101/LIB-0006_so101-wrist-roll-pitch.step", "Wrist_Roll_Pitch_SO101 v2")
SERVO = ("base/feetech_sts3215/LIB-0009_servo-sts3215.step", "STS3215_03a v1")
TESTER = (("gripper_tester/cad/GRIP-0001_baseplate.sc", "baseplate"), ("gripper_tester/cad/GRIP-0002_gripper-adapter.sc", "adapter"))
ROLLS = [float(a) for a in range(-180, 180, 15)]
TOWARD = (2.0, 4.0, 6.0, 8.0, 10.0, 14.0, 19.0)   # neighbours swayed toward each other (deg each)
FIST = (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.1)   # full fist, all fingers swayed away from the thumb (deg)
IN = 0.5


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def build_sc(js, sc):
    p = cli('run', js, '--save', sc, capture_output=True, text=True)
    assert p.returncode == 0, (js, p.stdout[-800:], p.stderr[-800:])
    return json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)


def run_script(cm, script, sc, tag):
    with open(os.path.join(ROOT, script), 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    if os.environ.get('HAND_REUSE') and os.path.exists(os.path.join(ROOT, SCR, f'r_{tag}.json')):
        r = json.load(open(os.path.join(ROOT, SCR, f'r_{tag}.json')))
    else:
        with tempfile.TemporaryDirectory() as td:
            rf = os.path.join(td, 'r.json')
            pr = cli('run', script, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
            assert pr.returncode == 0, (tag, pr.stdout[-1500:], pr.stderr[-1500:])
            r = json.load(open(rf))
            open(os.path.join(ROOT, SCR, f'r_{tag}.json'), 'w').write(json.dumps(r))
    assert len(r) == len(cm), (tag, len(r), len(cm))
    return r


def m34(T):
    return [round(float(T[i][k]), 12) for i in range(3) for k in range(4)]


def drive(j, a):
    return {"command": "joint.drive", "params": {"joint": j, "value": round(float(a), 4)}}


def jn(nm, j):
    """Joint names of the inserted copies: the first insert (the thumb) keeps the plain names, the lanes get `<name>:1: `."""
    return j if nm == 'thumb' else f"{nm}:1: {j}"


def setf(nm, s, m, p):
    """A flexible copy's inputs: joint.limits is refused on them; drive MCP, CRANK, SWAY, twice (SWAY drifts)."""
    one = [drive(jn(nm, "MCP"), m), drive(jn(nm, "CRANK"), M.k_of_pip(p) if p > 0 else 0.0), drive(jn(nm, "SWAY"), s)]
    return one + one + one


def sm(m):
    return round(min(M.sway_max(m), v5.SWAY_STOP[1]) - 1.0, 1)


def groups(ev, key):
    names = [b['name'] for b in ev['bodies']]
    g = {'palm': [gh.PALM], 'servo': [n for n in names if n.startswith('SJ-') or ' v1' in n]}
    for nm, sfx in gh.SUFFIX.items():
        if nm != 'thumb' and nm not in dict(hv.LANES[key]):
            continue
        if sfx:
            g[nm] = [n for n in names if n.endswith(sfx) and n not in g['servo']]
        else:
            g[nm] = [n for n in names if not n.endswith(')') and n != gh.PALM and n not in g['servo']]
    return g


def near_list(x):
    return sorted((d['distance_mm'], a, d['body']) for a, lst in x['nearest'].items() for d in lst)


def main(key, th):
    tag = f"{key}_{th}"
    js = gh.hand(key, th)
    sc = js[:-5] + '.sc'
    reuse = os.environ.get('HAND_REUSE')
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout) if reuse else build_sc(js, sc)
    G = groups(ev, key)
    lanes = [nm for nm, _ in hv.LANES[key]]
    allb = [b['name'] for b in ev['bodies']]
    vol = {b['name']: b['volume_mm3'] for b in ev['bodies']}
    res = []

    def check(n, ok, val):
        res.append((f"{tag}: {n}", bool(ok), val))

    jl = {"command": "joint.list", "params": {"exclude_rigid": True}}
    cm, idx = [jl], {}
    cur = dict(thumb=(0.0, 0.0, 0.0), turn=0.0, **{nm: (0.0, 0.0, 0.0) for nm in lanes})

    def thumb(s, m, p, turn=0.0):
        cur['thumb'], cur['turn'] = (s, m, p), turn
        out = setf('thumb', s, m, p)
        if th == 'T2':
            out.insert(0, drive("TURN", turn))
        return out

    def fing(nm, s, m, p):
        cur[nm] = (s, m, p)
        return setf(nm, s, m, p)

    def fingers(poses):
        out = []
        for nm in lanes:
            out += fing(nm, *poses.get(nm, (0.0, 0.0, 0.0)))
        return out

    def checks(kind):
        """lane i vs (later lanes + thumb + palm); thumb vs palm: inter-part only (inside a lane: verify_v5)."""
        cm.append(jl)
        k0 = len(cm) - 1
        n = 0
        for i, nm in enumerate(lanes):
            against = sum((G[o] for o in lanes[i + 1:]), []) + G['thumb'] + G['palm']
            cm.append({"command": "inspect.clearance", "params": {"bodies": G[nm], "against": against, "nearest": 1}})
            n += 1
        cm.append({"command": "inspect.clearance", "params": {"bodies": G['thumb'], "against": G['palm'], "nearest": 1}})
        n += 1
        idx.setdefault(kind, []).append((k0, n, json.loads(json.dumps(cur))))

    # 1) fingers at their sway envelope, all the same way (both ways), thumb open: must be clear. Then scans whose first
    #    contact is reported: neighbours toward each other, and the index toward the open thumb (the others spread away)
    cm += thumb(*tm.OPEN)
    # full fist (89.5 / 90) is scanned separately: swayed away from the thumb the index distal reaches the open
    # thumb's CMC (run 2026-12-07: 13.5 mm3 at -7.1 deg), so its first contact is reported and sway 0 must be clear
    fgrid = [(0.0, 0.0), (45.0, 0.0), (45.0, 90.0), (89.5, 0.0), (0.0, 90.0)]
    for sg in (-1,):                          # all away from the thumb (toward it: the index meets the open thumb, scanned below)
        for m, p in fgrid:
            cm += fingers({nm: (sg * sm(m), m, p) for nm in lanes})
            checks('fgrid')
    towards = [{'index': -1, 'middle': 1, 'ring': 0}] + ([{'index': 0, 'middle': -1, 'ring': 1}] if key == 'H3' else [])
    spos = ((0.0, 0.0), (45.0, 0.0), (89.5, 0.0), (45.0, 90.0))
    for t_i, pat in enumerate(towards):
        for m, p in spos:
            for sv in TOWARD:
                if sv > sm(m):
                    continue
                cm += fingers({nm: (pat[nm] * sv, m, p) for nm in lanes})
                checks(('toward', t_i, m, p, sv))
    for m, p in spos:
        for sv in TOWARD:
            if sv > sm(m):
                continue
            cm += fingers({nm: ((sv if nm == 'index' else -sm(m)), m, p) for nm in lanes})
            checks(('tothumb', 0, m, p, sv))
    for sv in FIST:
        cm += fingers({nm: (-sv, 89.5, 90.0) for nm in lanes})
        checks(('fist', 0, 89.5, 90.0, sv))
    cm += fingers({})
    # 2) thumb grid with the fingers straight (must be clear), then with the fingers curled (MCP 45 / PIP 90): the thumb
    #    poses that touch them are reported (the thumb is meant to meet the fingers)
    mf = v5.MCP_STOP[1] - IN
    tgrid = [(0.0, 0.0, 0.0)] + [(sg * sm(m), m, p) for m in (0.0, 45.0, mf) for p in (0.0, 90.0) for sg in (-1, 1)]
    turns = [0.0] + ([gt.DELTA[0] + 0.5, gt.DELTA[1] - 0.5] if th == 'T2' else [])
    for kind, fpose in (('tgrid', (0.0, 0.0, 0.0)), ('tcurl', (0.0, 45.0, 90.0))):
        cm += fingers({nm: fpose for nm in lanes})
        for d in turns:
            for g in (tgrid if d == 0.0 else tgrid[::3]):
                cm += thumb(*g, turn=d)
                checks(kind)
    cm += fingers({}) + thumb(0.0, 0.0, 0.0)
    # 3) pinches and tripod
    pinches = {nm: v for (k, nm), v in tm.pinch_poses().items() if k == th}
    pk = {}
    for nm, (tu, ths, fg, n_) in pinches.items():
        d = (tu - tm.POSE['turn']) if tu is not None else 0.0
        cm += thumb(*ths, turn=d) + fing(nm, 0.0, *fg)
        cm.append({"command": "inspect.clearance", "params": {"pairs": [["distal_D", f"distal_D{gh.SUFFIX[nm]}"]], "nearest": 1}})
        checks(('pinch', nm))
        pk[nm] = len(cm) - 1 - (len(lanes) + 1) - 1
        cm += fing(nm, 0.0, 0.0, 0.0)
    tturn = tm.T2_PINCH['index'] if th == 'T2' else None
    trip = hv.tripod(tm.POSE, tturn)
    cm += thumb(*trip['thumb'], turn=(tturn - tm.POSE['turn']) if tturn is not None else 0.0) + fing('index', *trip['index']) + fing('middle', *trip['middle'])
    for pr_ in (["distal_D", "distal_D (2)"], ["distal_D", "distal_D (3)"], ["distal_D (2)", "distal_D (3)"]):
        cm.append({"command": "inspect.clearance", "params": {"pairs": [pr_], "nearest": 1}})
    checks('tripod')
    cm += fingers({}) + thumb(0.0, 0.0, 0.0)
    # 4) horn interface faces
    cm.append({"command": "model.faces", "params": {"body": gh.PALM}})
    kfaces = len(cm) - 1
    # 5) insertion paths: mount screws (columns above the counterbores, before the lanes), lanes and thumb lowered in
    Tm = hv.mount_T(key)
    mx, my, mz = Tm[:3, 3]
    b = hv.G2['bc_half']
    ins = []
    for k_, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        nmh = f"path_screw_head_{k_}"
        cm.append({"command": "solid.cylinder", "params": {"diameter": "6.0 mm", "height": f"{fx(hv.FLOOR_Z1 + 60.0 - (mz + hv.CBORE_Z + 0.05))} mm",
                                                             "base": [fx(mx + sx * b), fx(my + sy * b), fx(mz + hv.CBORE_Z + 0.05)], "operation": "new",
                                                             "body_name": nmh, "name": nmh}})
        cm.append({"command": "inspect.interference", "params": {"bodies": [nmh], "against": G['palm']}})
        ins.append((len(cm) - 1, 'screw head column', k_))
        nms = f"path_screw_shank_{k_}"
        cm.append({"command": "solid.cylinder", "params": {"diameter": "3.0 mm", "height": f"{fx(hv.CBORE_Z + 1.0)} mm",
                                                             "base": [fx(mx + sx * b), fx(my + sy * b), fx(mz - 1.0)], "operation": "new",
                                                             "body_name": nms, "name": nms}})
        cm.append({"command": "inspect.interference", "params": {"bodies": [nms], "against": G['palm']}})
        ins.append((len(cm) - 1, 'screw shank', k_))
    order = lanes + ['thumb']                   # lanes first (the as-built thumb crosses the lanes), thumb last, open
    cm += thumb(*tm.OPEN)
    for i, nm in enumerate(order):
        before = G['palm'] + sum((G[o] for o in order[:i]), [])
        dy = 0.0 if nm == 'thumb' else dict(hv.LANES[key])[nm]
        base_t = np.eye(4)
        base_t[1, 3] = dy
        for j in range(1, 16):
            T_ = base_t.copy()
            T_[2, 3] += 2.0 * j
            cm.append({"command": "occurrence.move", "params": {"occurrence": f"{nm}:1", "move_grounded": True, "to_matrix": m34(T_)}})
            cm.append({"command": "inspect.interference", "params": {"bodies": G[nm], "against": before}})
            ins.append((len(cm) - 1, nm, 2.0 * j))
        cm.append({"command": "occurrence.move", "params": {"occurrence": f"{nm}:1", "move_grounded": True, "to_matrix": m34(base_t)}})
    cm += thumb(0.0, 0.0, 0.0)
    r = run_script(cm, f"{SCR}/{os.path.basename(js)[:-5]}.verify.json", sc, tag)   # generated check script: scratch, not cad/
    vals = lambda x: {j['name']: j['values'][0]['value'] for j in x['joints'] if j.get('values')}  # noqa: E731

    # ---- results
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not f.sweep_noop(t)]
    check('no feature errors / warnings in the hand script', not bad, bad or 'none')
    j0 = r[0]
    types = [j['type'] for j in j0['joints']]
    nj = {nm: sum(j['name'].startswith(f"{nm}:1:") for j in j0['joints']) for nm in lanes}
    nj['thumb'] = sum(':' not in j['name'] for j in j0['joints'])
    check(f'joints solve: no conflicts, nothing floating; thumb + {len(lanes)} lanes inserted (flexible) with their joints',
          not j0.get('conflicts') and not j0.get('floating') and all(v >= 10 for v in nj.values()) and len(set(nj[nm] for nm in lanes)) == 1,
          {t: types.count(t) for t in sorted(set(types))} | {'joints per copy': nj, 'bodies': {k: len(v) for k, v in G.items()}})
    ref = json.load(open(os.path.join(ROOT, SCR, 'v5a_ref.json')))
    same, diff = 0, []
    for nm in lanes:
        for bn in G[nm]:
            base_n = bn[: -len(gh.SUFFIX[nm])]
            key_ = base_n.rsplit('_', 1)[0]
            pn = v5.PN_COMMON.get(key_)
            if pn is None:
                continue
            rk = f"{f.parts.fname(pn)}_{base_n.rsplit('_', 1)[1]}"
            if rk not in ref:
                diff.append((bn, 'no ref'))
            elif abs(vol[bn] / ref[rk] - 1) > 1e-4:
                diff.append((bn, round(vol[bn], 2), round(ref[rk], 2)))
            else:
                same += 1
    check('every lane\'s v5 parts == the same parts of the v5a finger (volume <= 0.01 %): fingertips unchanged',
          not diff and same >= 30 * len(lanes), f"{same} parts equal ({len(lanes)} lanes); differ {diff[:4]}")

    def pose_eval(k0, n):
        xs = r[k0 + 1:k0 + 1 + n]
        ov = [(q['a'], q['b'], round(q['volume_mm3'], 2)) for x in xs for q in x['overlaps']]
        un = sum(len(x['unchecked']) for x in xs)
        nl = sorted(q for x in xs for q in near_list(x))
        return ov, un, nl

    def readback(k0, want):
        got = vals(r[k0])
        err = 0.0
        for nm, v in want.items():
            if nm in ('turn',):
                continue
            s, m, p = v
            err = max(err, abs(got[jn(nm, "SWAY")] - s), abs(got[jn(nm, "MCP")] - m), abs(got[jn(nm, "PIP")] - p) / 2)
        if th == 'T2':
            err = max(err, abs(got["TURN"] - want['turn']))
        return err, got

    def scan(kind, is_contact):
        rows_, bad_ = {}, []
        for kk, lst in idx.items():
            if isinstance(kk, tuple) and kk[0] == kind:
                k0, n, st = lst[0]
                ov, un, nl = pose_eval(k0, n)
                con = [o for o in ov if is_contact(o)]
                rows_.setdefault(kk[1:4], []).append((kk[4], round(sum(o[2] for o in con), 1), un, [o for o in ov if o not in con]))
        out_ = []
        for (t_i, m, p), lst in sorted(rows_.items()):
            lst.sort()
            first = next((sv for sv, v, u, oth in lst if v > 0.0 or u), None)     # an unchecked pair counts as contact
            clear = [sv for sv, v, u, oth in lst if v == 0.0 and u == 0 and (first is None or sv < first)]
            out_.append((t_i, m, p, max(clear) if clear else 0.0, first))
            bad_ += [(t_i, m, p, sv, oth[:2], u) for sv, v, u, oth in lst if (first is None or sv < first) and (oth or u)]
        return out_, bad_

    lanes_only = lambda o: gh.PALM not in o[:2] and o[0] not in G['thumb'] and o[1] not in G['thumb']  # noqa: E731
    rows, bad_t = scan('toward', lanes_only)
    rows = [(('index/middle', 'middle/ring')[t_i], m, p, cl, fc) for t_i, m, p, cl, fc in rows]
    check('neighbours swayed toward each other (steps ' + '/'.join(f"{v:g}" for v in TOWARD) + ' deg each, thumb open): first side contact reported per pose; '
          'below it nothing overlaps, none unchecked',
          not bad_t and rows and all(rw[3] >= 2.0 for rw in rows),
          f"(pair, MCP, PIP, clear up to, first contact at): {rows}; other overlaps / unchecked below contact {bad_t[:3]}")
    thumb_idx = lambda o: (o[0] in G['thumb'] and o[1] in G['index']) or (o[1] in G['thumb'] and o[0] in G['index'])  # noqa: E731
    rows, bad_t = scan('tothumb', thumb_idx)
    rows = [(m, p, cl, fc) for _, m, p, cl, fc in rows]
    check('index swayed toward the open thumb (same steps; the other fingers spread away at their envelope): first index / thumb contact reported per pose; '
          'below it nothing overlaps, none unchecked',
          not bad_t and rows, f"(MCP, PIP, clear up to, first contact at): {rows}; other overlaps / unchecked below contact {bad_t[:3]}")
    thumb_any = lambda o: (o[0] in G['thumb']) != (o[1] in G['thumb']) and gh.PALM not in o[:2]  # noqa: E731
    rows, bad_t = scan('fist', thumb_any)
    rows = [(m, p, cl, fc) for _, m, p, cl, fc in rows]
    check('full fist (MCP 89.5 / PIP 90), all fingers swayed away from the thumb (' + '/'.join(f"{v:g}" for v in FIST) + ' deg), thumb open: '
          'first finger / thumb contact reported; sway 0 clear, below contact nothing overlaps, none unchecked',
          not bad_t and rows and all(rw[3] is None or rw[3] > 0.0 for rw in rows),
          f"(MCP, PIP, clear up to, first contact at): {rows}; other overlaps / unchecked below contact {bad_t[:3]}")
    for kind, label in (('fgrid', 'fingers at the sway envelope (-1 deg), all the same way (away from the thumb), MCP / PIP ' + ', '.join(f"{m:g}/{p:g}" for m, p in fgrid) + ', thumb open'),
                        ('tgrid', f'thumb pose grid ({len(tgrid)} poses' + (', turn ends at every 3rd' if th == 'T2' else '') + ') with the fingers straight')):
        n_exp = {'fgrid': len(fgrid), 'tgrid': len(tgrid) + (len(turns) - 1) * len(tgrid[::3])}
        fails, closest, npos, rb = [], None, 0, 0.0
        for k0, n, st in idx[kind]:
            npos += 1
            ov, un, nl = pose_eval(k0, n)
            e, _ = readback(k0, st)
            rb = max(rb, e)
            if ov or un:
                fails.append((st, ov[:2], un))
            if nl and (closest is None or nl[0][0] < closest[0]):
                closest = (round(nl[0][0], 3), nl[0][1], nl[0][2])
        check(f'{label}: lanes vs lanes, thumb vs lanes + palm: no overlap, none unchecked; angles read back (<= 0.3 deg)',
              not fails and npos == n_exp[kind] and rb <= 0.3, f"{npos} poses (expected {n_exp[kind]}); closest {closest}; read-back err {rb:.3f}; fails {fails[:3]}")
    touch, clear_t, rb = [], 0, 0.0
    for k0, n, st in idx['tcurl']:
        ov, un, nl = pose_eval(k0, n)
        e, _ = readback(k0, st)
        rb = max(rb, e)
        th_ov = [o for o in ov if o[0] in G['thumb'] or o[1] in G['thumb']]
        if th_ov or un:
            touch.append((tuple(round(v, 1) for v in st['thumb']), st['turn'], round(sum(o[2] for o in th_ov), 1), un))
        else:
            clear_t += 1
        if [o for o in ov if o not in th_ov]:
            touch.append(('NOT THUMB', [o for o in ov if o not in th_ov][:2]))
    check(f"thumb pose grid with the fingers curled (MCP 45 / PIP 90): thumb poses that touch the fingers reported (the thumb meets the fingers by design); "
          "nothing but thumb / finger contacts; angles read back (<= 0.3 deg)",
          not any(t[0] == 'NOT THUMB' for t in touch) and rb <= 0.3 and len(idx['tcurl']) >= 13,
          f"{clear_t} of {len(idx['tcurl'])} clear; touching (thumb s/m/p, turn, overlap mm3, unchecked): {touch[:8]}")
    # pinch
    for nm, (tu, ths, fg, n_) in pinches.items():
        k0, n, st = idx[('pinch', nm)][0]
        pair = r[k0 - 1]
        pd = (pair['nearest'].get('distal_D') or [{}])[0].get('distance_mm')
        ov, un, nl = pose_eval(k0, n)
        e, got = readback(k0, st)
        Tt = tm.pose_matrix(tm.POSE, tm.POSE['turn'] + got.get('TURN', 0.0)) if th == 'T2' else tm.pose_matrix(tm.POSE)
        _, nt = tm.pad(Tt @ tm.finger_frames(got['SWAY'], got['MCP'], got['PIP'], got['DIP'])['distal'])
        dy = dict(hv.LANES[key])[nm]
        _, nf = tm.pad(tm.lane(dy) @ tm.finger_frames(got[f'{nm}:1: SWAY'], got[f'{nm}:1: MCP'], got[f'{nm}:1: PIP'], got[f'{nm}:1: DIP'])['distal'])
        na = tm.angle(nt, -nf)
        check(f"pinch thumb pad on the {nm} pad (thumb {tuple(round(v, 2) for v in ths)}, {nm} MCP / PIP {tuple(round(v, 2) for v in fg)}"
              + (f", turn {tu}" if tu is not None else "") + f"): distal-distal <= {tm.DIST_MAX} mm, no overlap, none unchecked, normals <= {tm.NORMAL_MAX} deg",
              pd is not None and 0 < pd <= tm.DIST_MAX and not ov and not pair['overlaps'] and un == 0 and na <= tm.NORMAL_MAX and e <= 0.3,
              f"distal-distal {pd if pd is None else round(pd, 3)} mm; normal {na:.1f} deg (model {n_}); read-back err {e:.3f}; overlaps {ov[:3]}; unchecked {un}")
    # tripod
    k0, n, st = idx['tripod'][0]
    prs = [r[k0 - 3], r[k0 - 2], r[k0 - 1]]
    ov, un, nl = pose_eval(k0, n)
    e, got = readback(k0, st)
    dd = [min((q['distance_mm'] for lst in x['nearest'].values() for q in lst), default=None) for x in prs]
    di, dm, dim = dd
    pair = dict(overlaps=sum((x['overlaps'] for x in prs), []))
    reached = hv.tripod_ok(trip) and di is not None and dm is not None and 0 < di <= tm.DIST_MAX and 0 < dm <= tm.DIST_MAX
    check(f"tripod (thumb pad on the index and middle pads at once; model's best pose: thumb {np.round(trip['thumb'], 1).tolist()}, index {np.round(trip['index'], 1).tolist()}, "
          f"middle {np.round(trip['middle'], 1).tolist()}" + (f", turn {tturn}" if tturn is not None else "") + "): driven in the CAD, no overlap, none unchecked; "
          f"result reported against <= {tm.DIST_MAX} mm and <= {tm.NORMAL_MAX} deg",
          not ov and not pair['overlaps'] and un == 0 and e <= 0.3 and di is not None and dm is not None,
          f"{'REACHED' if reached else 'NOT REACHED'}: thumb-index {di if di is None else round(di, 3)} mm, normal {trip['normal_i']:.1f} deg; thumb-middle "
          f"{dm if dm is None else round(dm, 3)} mm, normal {trip['normal_m']:.1f} deg; index-middle {dim if dim is None else round(dim, 2)} mm; read-back err {e:.3f}")
    # horn interface
    faces = r[kfaces]['faces']
    cyl = [(q['cylinder'], q) for q in faces if q.get('cylinder')]
    rec = [cq for cq, q in cyl if abs(cq['radius'] - hv.RECESS_D / 2) < 0.01 and abs(abs(cq['axis'][2]) - 1) < 1e-6]
    holes = [cq for cq, q in cyl if abs(cq['radius'] - hv.SCREW_D / 2) < 0.01 and abs(abs(cq['axis'][2]) - 1) < 1e-6]
    zpl = sorted(round(q['centroid'][2], 3) for q in faces if q.get('plane_normal') and abs(abs(q['plane_normal'][2]) - 1) < 1e-9
                 and math.hypot(q['centroid'][0] - mx, q['centroid'][1] - my) < hv.RECESS_D / 2 + 0.5)
    rc = rec[0]['origin'] if rec else None
    hp = sorted((round(c_['origin'][0] - mx, 4), round(c_['origin'][1] - my, 4)) for c_ in holes)
    depth = (mz - (mz - hv.RECESS_H))
    ok = (rec and abs(rc[0] - mx) < 0.01 and abs(rc[1] - my) < 0.01 and len(holes) == 4
          and all(abs(abs(a) - hv.G2['bc_half']) < 0.01 and abs(abs(b_) - hv.G2['bc_half']) < 0.01 for a, b_ in hp)
          and abs(hv.RECESS_D - hv.G2['boss_d'] - 0.4) < 1e-9 and abs(hv.RECESS_H - hv.G2['boss_h'] - 0.1) < 1e-9
          and any(abs(z - (mz - hv.RECESS_H)) < 0.01 for z in zpl) and any(abs(z - mz) < 0.01 for z in zpl))
    check(f"horn interface == GRIP-0002 script (boss D{hv.G2['boss_d']} x {hv.G2['boss_h']}, holes +-{hv.G2['bc_half']} at 45 deg = a D{2 * hv.BC_R:.2f} circle, R {hv.BC_R:.2f}): "
          f"palm recess D{hv.RECESS_D} x {hv.RECESS_H} (0.2 per side, 0.1 deep play), 4 x D{hv.SCREW_D} at the same points (model.faces)",
          ok, f"recess r {rec[0]['radius'] if rec else None} at {np.round(rc, 3).tolist() if rc else None} (mount {round(mx, 3)}, {round(my, 3)}); "
          f"recess faces z {[z for z in zpl if abs(z - mz) < 1.5]} (mount z {mz}); holes (dx, dy) {hp}")
    # insertion paths
    hit, nchk, nun = [], 0, 0
    for k, what, d in ins:
        x = r[k]
        nchk += 1
        nun += len(x['unchecked'])
        for q in x['interferences']:
            hit.append((what, d, q['a'], q['b'], round(q['volume_mm3'], 2)))
    check(f'insertion paths: 4 mount screws (head column D6 from the counterbore up, shank D3) in the palm before the lanes; each lane, '
          f'then the thumb unit (open) lowered along -Z onto the palm (15 steps of 2 mm, against the palm and the parts already in)',
          not hit and nun == 0 and nchk == 8 + 15 * len(order), f"{nchk} positions; hits {hit[:5]}; unchecked {nun}")
    return res, ev, G, r


def fx(v):
    return f.fx(v)


def overlays(key, th, ev, G):
    """SO-101 wrist (roll sweep) and the tester, as --in overlays on the hand .sc (scratch)."""
    res = []
    tag = f"{key}_{th}"
    sc = f"{gh.CDIR}/cad/{gh.HANDS[(key, th)]}.sc"
    hand_b = [b['name'] for b in ev['bodies']]
    cm = [{"command": "file.insert_step", "params": {"path": L6[0], "name": "wrist_L6"}},
          {"command": "file.insert_step", "params": {"path": SERVO[0], "name": "wrist_servo"}}]
    S = np.vstack([np.array(hv.SERVO_IN_L6, float), [0, 0, 0, 1]])
    kk = []
    for a in ROLLS:
        Tw = hv.wrist_T(key, a)
        cm.append({"command": "occurrence.move", "params": {"occurrence": "wrist_L6:1", "move_grounded": True, "to_matrix": m34(Tw)}})
        cm.append({"command": "occurrence.move", "params": {"occurrence": "wrist_servo:1", "move_grounded": True, "to_matrix": m34(Tw @ S)}})
        cm.append({"command": "inspect.clearance", "params": {"bodies": [L6[1]], "against": hand_b, "nearest": 2}})
        cm.append({"command": "inspect.clearance", "params": {"bodies": [SERVO[1]], "against": [n for n in hand_b if n != gh.PALM], "nearest": 1}})
        kk.append((len(cm) - 2, a))
    Tw0 = hv.wrist_T(key, 0.0)
    cm.append({"command": "occurrence.move", "params": {"occurrence": "wrist_L6:1", "move_grounded": True, "to_matrix": m34(Tw0)}})
    cm.append({"command": "occurrence.move", "params": {"occurrence": "wrist_servo:1", "move_grounded": True, "to_matrix": m34(Tw0 @ S)}})
    cm.append({"command": "inspect.clearance", "params": {"bodies": [SERVO[1]], "against": [gh.PALM], "nearest": 1}})
    kpalm = len(cm) - 1
    js = f"{SCR}/{tag}_so101.json"
    r = run_script(cm, js, sc, f"{tag}_so101")
    fails, closest, nun = [], None, 0
    for k, a in kk:
        for x in (r[k], r[k + 1]):
            nun += len(x['unchecked'])
            for q in x['overlaps']:
                fails.append((a, q['a'], q['b'], round(q['volume_mm3'], 2)))
            nl = near_list(x)
            if nl and (closest is None or nl[0][0] < closest[0]):
                closest = (round(nl[0][0], 3), nl[0][1], nl[0][2], a)
    xp = r[kpalm]
    check_ = (f"{tag}: on the SO-101: wrist bracket LIB-0006 (+ the roll STS3215, LIB-0009) at roll {ROLLS[0]:g} .. {ROLLS[-1]:g} deg in 15 deg steps "
              f"(the full turn) vs every hand body: no overlap, none unchecked (the servo vs the palm only at roll 0: its horn sits in the recess by design)")
    res.append((check_, not fails and nun == 0 and len(kk) == 24, f"closest {closest}; fails {fails[:4]}; unchecked {nun}; servo vs palm at roll 0: overlaps "
                f"{[(q['a'], q['b'], round(q['volume_mm3'], 2)) for q in xp['overlaps']]}, nearest {near_list(xp)[:1]}"))
    # tester
    Tp = hv.plate_to_hand(key)
    lift = np.eye(4)
    lift[2, 3] = -0.05                          # designed contact (hand bottom on the adapter head): 0.05 so it reads
    cm = []
    for path, nm in TESTER:
        T_ = Tp @ lift if nm == 'baseplate' else Tp @ lift @ np.array([[1, 0, 0, hv.ADAPTER_IN_PLATE[0]], [0, 1, 0, hv.ADAPTER_IN_PLATE[1]],
                                                                         [0, 0, 1, hv.ADAPTER_IN_PLATE[2]], [0, 0, 0, 1.0]])
        cm.append({"command": "component.insert_design", "params": {"path": path, "name": f"tester_{nm}"}})
        cm.append({"command": "occurrence.move", "params": {"occurrence": f"tester_{nm}:1", "move_grounded": True, "to_matrix": m34(T_)}})
    cm.append({"command": "inspect.clearance", "params": {"bodies": ['baseplate', 'adapter'], "against": hand_b, "nearest": 3}})
    js = f"{SCR}/{tag}_tester.json"
    r = run_script(cm, js, sc, f"{tag}_tester")
    x = r[-1]
    nl = near_list(x)
    seat = [q for q in nl if q[1] == 'adapter' and q[2] == gh.PALM]
    res.append((f"{tag}: on the tester: GRIP-0002 (on GRIP-0001 as in GRIP-9001) under the hand, lifted 0.05 off the designed seat: no overlap, none "
                "unchecked, the adapter reads 0.05 to the palm (head top on the hand's bottom face)",
                not x['overlaps'] and not x['unchecked'] and seat and abs(seat[0][0] - 0.05) <= 0.01,
                f"nearest {[(round(a, 3), b, c) for a, b, c in nl[:4]]}; overlaps {[(q['a'], q['b']) for q in x['overlaps']][:3]}"))
    return res


def mass(key, th, ev, G):
    pr = [b for b in ev['bodies'] if b['name'] not in G['servo']]
    v = sum(b['volume_mm3'] for b in pr) / 1000.0
    m = v * hv.PETG * hv.FILL
    com = sum(np.array(b['center_of_mass']) * b['volume_mm3'] for b in pr) / sum(b['volume_mm3'] for b in pr)
    Tm = hv.mount_T(key)
    com_m = com - Tm[:3, 3]
    nm, d = hv.moment(m, com_m)
    tq = hv.STS3215_TORQUE
    return [(f"{key}_{th}: mass and moment about the SO-101 wrist pitch axis (PETG {hv.PETG} g/cm3 x fill {hv.FILL}, my assumption; servo torque "
             f"{tq['stall']} kg.cm stall / {tq['rated']} rated at 7.4 V, C001, UNVERIFIED distributor figure): moment < rated torque",
             kgcm(nm) < tq['rated'],
             f"printed volume {v:.1f} cm3 -> {m:.0f} g (+ screws, not counted); COM (hand) {np.round(com, 1).tolist()}, from the roll axis "
             f"{math.hypot(*com_m[:2]):.1f} mm, {com_m[2]:.1f} above the horn; lever to the pitch axis {d:.1f} mm; worst moment {nm:.3f} N.m = {kgcm(nm):.2f} kg.cm "
             f"= {100 * kgcm(nm) / tq['rated']:.0f} % of rated, {100 * kgcm(nm) / tq['stall']:.0f} % of stall")]


def kgcm(nm):
    return hv.kgcm(nm)


def modules_check():
    """Build the 4 modules (scratch-free: cad/), check their timelines; record the v5a reference volumes."""
    res = []
    out = gh.write_modules()
    for k, (A, info, js) in out.items():
        sc = js[:-5] + '.sc'
        if os.environ.get('HAND_REUSE') and os.path.exists(os.path.join(ROOT, sc)):
            ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
        else:
            ev = build_sc(js, sc)
        bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not t['name'].startswith('servo_') and not f.sweep_noop(t)]
        noop = sum(1 for t in ev['timeline'] if f.sweep_noop(t))
        res.append((f"module {gh.MODULES[k]}: builds, no feature errors / warnings", not bad, bad or f"none; {noop} sweep steps cut nothing (v3 slots, by design); {len(ev['bodies'])} bodies"))
    ev5 = json.loads(cli('eval', 'articulated_finger/v5a_differential-servo/cad/GRIP-9027_assy-finger-differential-servo.sc', capture_output=True, text=True, check=True).stdout)
    json.dump({b['name']: b['volume_mm3'] for b in ev5['bodies']}, open(os.path.join(ROOT, SCR, 'v5a_ref.json'), 'w'))
    return res


def servo_swap():
    """H2 T1 with the index lane on v5a's servo brick (scratch): builds, same input axes, fits the palm."""
    js = gh.hand('H2', 'T1', servo=True)
    sc = js[:-5] + '.sc'
    ev = build_sc(js, sc) if not os.environ.get('HAND_REUSE') else json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    G = groups(ev, 'H2')
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not f.sweep_noop(t)]
    sj = [n for n in G['servo'] if n.startswith('SJ-')]
    cm = [{"command": "joint.list", "params": {"exclude_rigid": True}},
          {"command": "inspect.clearance", "params": {"bodies": G['index'] + sj, "against": G['palm'] + G['middle'] + G['thumb'], "nearest": 2}}]
    r = run_script(cm, f"{SCR}/H2_T1_servo.verify.json", sc, 'H2_T1_servo')
    rm = json.load(open(os.path.join(ROOT, SCR, 'r_H2_T1.json')))[0]
    org = lambda x, jn: np.array(next(j['frame_a']['origin'] for j in x['joints'] if j['name'] == jn))  # noqa: E731
    ax = max(float(np.linalg.norm(org(r[0], f"index:1: {h}") - org(rm, f"index:1: {h}"))) for h in ("HORN0", "HORN1", "HORN2"))
    x = r[1]
    return [("H2_T1 servo swap: the index lane as v5a's servo brick (3 SCS0009) builds without errors; its horn axes == the manual lane's hand-shaft "
             "axes (<= 0.01 mm); it fits the palm beside the middle lane and the thumb (no overlap, none unchecked)",
             not bad and len(sj) == 12 and ax <= 0.01 and not x['overlaps'] and not x['unchecked'],
             f"errors {bad[:3]}; servo STEP bodies {len(sj)}; axis err {ax:.5f} mm; nearest {[(round(a, 3), b, c) for a, b, c in near_list(x)[:3]]}; "
             f"overlaps {[(q['a'], q['b']) for q in x['overlaps']][:3]}")]


# ---------------------------------------------------------------- pictures (used by gen_v5_hand.py --pictures)
COLORS = [('palm_P', '#6f6f6f'), ('base_B', '#7a7a7a'), ('hub_H', '#4a90d9'), ('turnknob_K', '#4a90d9')] + \
         [(f"{b}", '#e8862a') for b in ('distal_D', 'middle_M', 'proximal_P')] + [(f"knob_V{i}", '#4a90d9') for i in range(3)]


def picture_jobs():
    jobs = []

    def pose_script(name, key, th, thumb, turn, fing, extra=()):
        cm = setf('thumb', *thumb)
        if th == 'T2':
            cm.insert(0, drive("TURN", turn))
        for nm, v in fing.items():
            cm += setf(nm, *v)
        cm += list(extra)
        p = f"{SCR}/shot_{name}.json"
        open(os.path.join(ROOT, p), 'w').write(json.dumps(cm))
        return p

    pp = tm.pinch_poses()
    for key in ('H2', 'H3'):
        for th in ('T1', 'T2'):
            sc = f"{gh.CDIR}/cad/{gh.HANDS[(key, th)]}.sc"
            cols = [c_ for c_ in COLORS if th == 'T2' or c_[0] not in ('hub_H', 'turnknob_K')]
            nm = f"{key}_{th}_open"
            jobs.append((nm, sc, pose_script(nm, key, th, tm.OPEN, 0.0, {}), dict(target=[-10, -20 if key == 'H2' else -30, 40], yaw=2.4, pitch=0.35, distance=400 if key == 'H2' else 440), cols))
            if th == 'T1':
                tu, ths, fg, _ = pp[('T1', 'index')]
                nm = f"{key}_T1_pinch-index"
                jobs.append((nm, sc, pose_script(nm, key, th, ths, 0.0, {'index': (0.0, *fg)}), dict(target=[-40, 0, 60], yaw=2.3, pitch=0.35, distance=330), cols))
                tu, ths, fg, _ = pp[('T1', 'middle')]
                nm = f"{key}_T1_pinch-middle"
                jobs.append((nm, sc, pose_script(nm, key, th, ths, 0.0, {'middle': (0.0, *fg)}), dict(target=[-40, -10, 60], yaw=2.3, pitch=0.35, distance=330), cols))
                trip = hv.tripod(tm.POSE)
                nm = f"{key}_T1_tripod"
                jobs.append((nm, sc, pose_script(nm, key, th, trip['thumb'], 0.0, {'index': trip['index'], 'middle': trip['middle']}),
                             dict(target=[-40, -10, 70], yaw=2.3, pitch=0.35, distance=330), cols))
            nm = f"{key}_{th}_fingers-swayed"
            # the checked-clear fgrid pattern: every finger swayed away from the thumb (-sway)
            fs = {nm: (-sm(45.0), 45.0, 90.0) for nm in (('index', 'middle', 'ring') if key == 'H3' else ('index', 'middle'))}
            if th == 'T1':
                jobs.append((nm, sc, pose_script(nm, key, th, tm.OPEN, 0.0, fs), dict(target=[-25, -20 if key == 'H2' else -30, 55], yaw=1.9, pitch=0.5, distance=280 if key == 'H2' else 310), cols))
    # mounted: SO-101 wrist (roll 0) and the tester
    for key, th in (('H2', 'T1'), ('H3', 'T2')):
        sc = f"{gh.CDIR}/cad/{gh.HANDS[(key, th)]}.sc"
        S = np.vstack([np.array(hv.SERVO_IN_L6, float), [0, 0, 0, 1]])
        Tw = hv.wrist_T(key, 0.0)
        ex = [{"command": "file.insert_step", "params": {"path": L6[0], "name": "wrist_L6"}},
              {"command": "occurrence.move", "params": {"occurrence": "wrist_L6:1", "move_grounded": True, "to_matrix": m34(Tw)}},
              {"command": "file.insert_step", "params": {"path": SERVO[0], "name": "wrist_servo"}},
              {"command": "occurrence.move", "params": {"occurrence": "wrist_servo:1", "move_grounded": True, "to_matrix": m34(Tw @ S)}}]
        cols = [c_ for c_ in COLORS if th == 'T2' or c_[0] not in ('hub_H', 'turnknob_K')] + [(L6[1], '#d9d9d9'), (SERVO[1], '#303030')]
        nm = f"{key}_{th}_on-so101"
        jobs.append((nm, sc, pose_script(nm, key, th, tm.OPEN, 0.0, {}, ex), dict(target=[10, -15, 0], yaw=2.3, pitch=0.25, distance=480), cols))
        Tp = hv.plate_to_hand(key)
        ex = []
        for path, bn in TESTER:
            T_ = Tp if bn == 'baseplate' else Tp @ np.array([[1, 0, 0, hv.ADAPTER_IN_PLATE[0]], [0, 1, 0, 0], [0, 0, 1, hv.ADAPTER_IN_PLATE[2]], [0, 0, 0, 1.0]])
            ex += [{"command": "component.insert_design", "params": {"path": path, "name": f"tester_{bn}"}},
                   {"command": "occurrence.move", "params": {"occurrence": f"tester_{bn}:1", "move_grounded": True, "to_matrix": m34(T_)}}]
        cols2 = [c_ for c_ in cols if c_[0] not in (L6[1], SERVO[1])] + [('baseplate', '#c9c9c9'), ('adapter', '#3c78b4')]
        nm = f"{key}_{th}_on-tester"
        jobs.append((nm, sc, pose_script(nm, key, th, tm.OPEN, 0.0, {}, ex), dict(target=[20, -15, 10], yaw=2.3, pitch=0.35, distance=520), cols2))
    return jobs


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    todo = [tuple(a.split('_')) for a in args] or list(gh.HANDS)
    out = modules_check() if not os.environ.get('HAND_SKIP_MODULES') else []
    for key, th in todo:
        res, ev, G, r = main(key, th)
        out += res
        out += overlays(key, th, ev, G)
        out += mass(key, th, ev, G)
    if ('H2', 'T1') in todo and not os.environ.get('HAND_NOSERVO'):
        out += servo_swap()
    logp = os.path.join(ROOT, LOG)
    lines = [f"{'PASS' if ok else 'FAIL'}  {n}  {v}" for n, ok, v in out]
    npass = sum(ln.startswith('PASS') for ln in lines)
    for ln in lines:
        print(ln, flush=True)
    if not args:
        with open(logp, 'w') as fh:
            fh.write('\n'.join(lines) + f"\n{npass}/{len(lines)} PASS\n")
    else:
        open(os.path.join(ROOT, SCR, 'partial_' + '_'.join(args) + '.log'), 'w').write('\n'.join(lines) + f"\n{npass}/{len(lines)} PASS\n")
    print(f"{npass}/{len(lines)} PASS")
    sys.exit(0 if npass == len(lines) else 1)
