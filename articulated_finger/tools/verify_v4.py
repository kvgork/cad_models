"""Check the v4 wave mechanism studies in SolidCraft.   python3 articulated_finger/tools/verify_v4.py [a|b|c ...]

Builds v4<x> (gen_v4.py; the build also writes v4a / v4c exports), writes cad/<ASSY>_*.verify.json, runs it on the .sc:
  - no feature errors; dovetail numbers == GRIP-0002; joints solve, nothing floating;
  - wave and curl are independent drives: at WAVE -20 / 0 / +20 the horn drives the finger over its stroke and
    MCP / PIP / DIP match the model (v4a / v4c: fingerlinks3.py, wave changes nothing; v4b: gen_v4.b_solve, the rod
    with ball ends across the wave joint) within 0.5 deg;
  - wave range to first contact (joint.find_limits, all parts, finger limits cleared) at horn 0 and at full curl
    == +-20 (the handle / lever stops), and a drive to +-30 stops at +-20;
  - horn range to first contact at WAVE +-20 == v3's HORN_STOP (the wave parts add no contact to the curl);
  - all parts at 9 poses (WAVE -20 / 0 / 20 x horn 0 / half / full): clearance + exact interference, nothing
    unchecked, >= 0.04 (press holes and the axle holes are drawn 0.05 per side over their pin).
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
import fingerlinks3 as fl3  # noqa: E402
import gen_v4 as v4  # noqa: E402

ROOT = f.ROOT
GAP = 0.05 - 0.01
J3 = ("MCP", "PIP", "DIP")


def model(key, phi, w):
    t = v4.b_at(phi, w) if key == 'b' else v4.g.at_horn(phi)
    return [math.degrees(x) for x in t]


def main(key):
    A, info = v4.build(key)
    js = A.write()
    sc = os.path.join(ROOT, js[:-5] + '.sc')
    script = os.path.join(ROOT, js[:-5] + '.verify.json')
    subprocess.run(['solidcraft-cli', 'run', js, '--save', sc], check=True, stdout=subprocess.DEVNULL, cwd=ROOT)
    ev = json.loads(subprocess.run(['solidcraft-cli', 'eval', sc], capture_output=True, text=True, check=True, cwd=ROOT).stdout)
    bodies = [b['name'] for b in ev['bodies']]
    occ_all = [f"{b}:1" for b in bodies]
    stroke = fl3.sweep(fl3.P)[-1][0]
    waves = (-v4.WAVE, 0.0, v4.WAVE)
    cwaves = (-v4.WAVE + 0.5, 0.0, v4.WAVE - 0.5)
    horns = (stroke / 2, stroke)
    lim = dict(zip(J3, v4.finger_limits(key)))
    clear_l = [{"command": "joint.limits", "params": {"joint": j}} for j in lim]
    set_l = [{"command": "joint.limits", "params": {"joint": j, "min": round(lo, 2), "max": round(hi, 2)}} for j, (lo, hi) in lim.items()]
    drive = lambda j, a: {"command": "joint.drive", "params": {"joint": j, "value": round(a, 4)}}  # noqa: E731
    jl = {"command": "joint.list", "params": {}}
    cm, idx = [jl], {}
    hs = v4.horn_stop(key)
    lim_j = lambda j, lo, hi: {"command": "joint.limits", "params": {"joint": j, "min": round(lo, 4), "max": round(hi, 4)}}  # noqa: E731
    st = {'w': 0.0}

    def go(w, h):
        """Drive one joint at a time with the other locked (v4b's loop has two free inputs: the solver would
        otherwise move the wave when the horn is driven); ends with WAVE locked at w, HORN free."""
        wc = st['w']
        out = [lim_j("WAVE", wc, wc), lim_j("HORN", *hs), drive("HORN", 0), lim_j("HORN", 0, 0),
               lim_j("WAVE", -v4.WAVE, v4.WAVE), drive("WAVE", w), lim_j("WAVE", w, w), lim_j("HORN", *hs)]
        if h:
            out.append(drive("HORN", h))
        st['w'] = w
        return out
    # 1) curl at three wave angles (horn driven in 10 steps each, model compared at half and full stroke)
    for w in waves:
        cm += go(w, 0) + [jl]
        idx[('w0', w)] = len(cm) - 1
        for k in range(1, 11):
            cm.append(drive("HORN", stroke * k / 10))
            if k in (5, 10):
                cm.append(jl)
                idx[('curl', w, k)] = len(cm) - 1
    # 2) wave range to first contact, at horn 0 and full curl (horn locked)
    for h in (0.0, stroke):
        cm += go(0.0, h) + [lim_j("HORN", h, h), lim_j("WAVE", -v4.WAVE, v4.WAVE)] + clear_l
        cm.append({"command": "joint.find_limits", "params": {"joint": "WAVE", "refine": 0.05, "step": 1.0, "occurrences": occ_all}})
        idx[('wlim', h)] = len(cm) - 1
        cm += set_l + [lim_j("HORN", *hs)]
    # 3) horn range to first contact at wave +-20 (wave locked)
    for w in (-v4.WAVE, v4.WAVE):
        cm += go(w, 0) + clear_l
        cm.append({"command": "joint.find_limits", "params": {"joint": "HORN", "refine": 0.05, "step": 1.0, "occurrences": occ_all}})
        idx[('hlim', w)] = len(cm) - 1
        cm += set_l
    # 4) clearance at 9 poses (wave 0.5 inside the stops: at +-20 the handle / lever touches its stop by design)
    for w in cwaves:
        for h in (0.0,) + horns:
            cm += go(w, h) + [{"command": "inspect.clearance", "params": {"bodies": bodies, "nearest": 2}},
                              {"command": "inspect.interference", "params": {"bodies": bodies}}]
            idx[('clr', w, h)] = len(cm) - 2
    # 5) drive past the wave ends (horn locked at 0)
    cm += go(0.0, 0) + [lim_j("HORN", 0, 0), lim_j("WAVE", -v4.WAVE, v4.WAVE)]
    for w in (-30.0, 30.0):
        cm += [drive("WAVE", w), jl]
        idx[('past', w)] = len(cm) - 1
    cm += [lim_j("HORN", *hs)]
    with open(script, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    with tempfile.TemporaryDirectory() as td:
        rf = os.path.join(td, 'r.json')
        subprocess.run(['solidcraft-cli', 'run', script, '--in', sc, '--results', '--json-out', rf],
                       check=True, stdout=subprocess.DEVNULL, cwd=ROOT)
        r = json.load(open(rf))
    assert len(r) == len(cm), (len(r), len(cm))
    res = []

    def check(n, ok, val):
        res.append((n, ok, val))

    vals = lambda x: {j['name']: j['values'][0]['value'] for j in x['joints'] if j.get('values')}  # noqa: E731
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline']
           if (t['error'] or t['warning']) and not f.sweep_noop(t)]
    check('no feature errors / warnings', not bad, bad or 'none')
    src = json.load(open(os.path.join(ROOT, 'gripper_tester', 'cad', 'GRIP-0002_gripper-adapter.json')))
    dt = {s['params']['name']: float(s['params']['expression'].split()[0]) for s in src
          if s['command'] == 'parameters.add' and s['params']['name'] in f.DT}
    check('dovetail numbers == GRIP-0002', dt == f.DT, dt)
    j0 = r[0]
    check('joints solve: no conflicts, nothing floating', not j0.get('conflicts') and not j0.get('floating'),
          {t: [j['type'] for j in j0['joints']].count(t) for t in {j['type'] for j in j0['joints']}})
    err, worst, tbl = 0.0, None, []
    for w in waves:
        got0 = vals(r[idx[('w0', w)]])
        okw = abs(got0['WAVE'] - w) < 0.05
        for k in (5, 10):
            phi = stroke * k / 10
            got = vals(r[idx[('curl', w, k)]])
            m = model(key, phi, w)
            for j, mv in zip(J3, m):
                e = abs(got[j] - mv)
                if e > err or not okw:
                    err, worst = max(e, err if okw else 99), (w, round(phi, 1), j, round(got[j], 2), round(mv, 2))
            if k == 10:
                tbl.append(f"wave {w:+.0f}: horn {got['HORN']:.1f} MCP {got['MCP']:.1f} PIP {got['PIP']:.1f} DIP {got['DIP']:.1f}")
    check(f'curl at wave -20 / 0 / +20 (horn 0 .. {stroke:.1f}): MCP / PIP / DIP == model (<= 0.5 deg)',
          err <= 0.5, f"max err {err:.3f} {worst}; at full horn: " + '; '.join(tbl))
    for h in (0.0, stroke):
        x = r[idx[('wlim', h)]]['values'][0]
        lo, hi = x['min'], x['max']
        mb = lambda q: f"{q.get('a')} / {q.get('b')} at {[round(t, 1) for t in q.get('at', [])]}" if isinstance(q, dict) else q  # noqa: E731
        check(f'wave range to first contact at horn {h:.0f} == +-{v4.WAVE:.0f} (<= 0.5 deg, the stops)',
              lo is not None and hi is not None and abs(lo + v4.WAVE) <= 0.5 and abs(hi - v4.WAVE) <= 0.5,
              f"{lo} .. {hi}; stops {mb(x.get('min_by'))} | {mb(x.get('max_by'))}")
    for w in (-v4.WAVE, v4.WAVE):
        x = r[idx[('hlim', w)]]['values'][0]
        lo, hi = x['min'], x['max']
        hs = v4.horn_stop(key)
        pair = lambda q: tuple(sorted(n.split('_')[1] for n in (q.get('a', ''), q.get('b', '')))) if isinstance(q, dict) else q  # noqa: E731
        if key == 'b':
            # coupled curl: the finger's own stops (proximal spur on the knuckle, P1 at its slot end in the middle)
            # must be what stops the horn, at or beyond the joint limits
            own = pair(x.get('min_by')) == ('knuckle-finger-wave', 'phalanx-proximal-wave') and \
                pair(x.get('max_by')) == ('phalanx-middle-inner', 'pin-2f-cheek-pivot')
            check(f'horn range to first contact at wave {w:+.0f}: the finger own stops, at or past the limits {hs}',
                  lo is not None and hi is not None and own and lo <= hs[0] + 0.05 and hi >= hs[1] - 0.05,
                  f"{lo:.2f} .. {hi:.2f}; stops {pair(x.get('min_by'))} | {pair(x.get('max_by'))}")
        else:
            check(f'horn range to first contact at wave {w:+.0f} == v3 HORN_STOP {hs} (<= 0.3 deg)',
                  lo is not None and hi is not None and abs(lo - hs[0]) <= 0.3 and abs(hi - hs[1]) <= 0.3,
                  f"{lo} .. {hi}; stops {pair(x.get('min_by'))} | {pair(x.get('max_by'))}")
    # v4a's leg in its stop window (a union of 40 cuts): the kernel can read 0 on the faceted edge
    # v4b's hand lever on the horn hex: a press seat (hole drawn 0.05 per side over the hex), read 0 at the hole mouth
    LEVER_PAIR = ({A.cname('yoke', 'F'), A.cname('frame', 'G')} if key == 'a' else
                  {A.cname('horn', 'S'), A.cname('lever', 'K')} if key == 'b' else set())
    worst_c, fails = None, []
    for w in cwaves:
        for h in (0.0,) + horns:
            i = idx[('clr', w, h)]
            x, xi = r[i], r[i + 1]
            near = sorted((d['distance_mm'], a, d['body']) for a, lst in x['nearest'].items() for d in lst)
            ok_i = not xi['interferences'] and not xi['unchecked'] and not xi.get('budget_exceeded')
            # a 0 reading at a hole mouth (pin seated in its hole) is accepted only when exact interference is empty
            low = [n for n in near if n[0] < GAP]
            mouth_ok = ok_i and all(any(k in a + b for k in ('pin', 'axle', 'dummy')) or {a, b} == LEVER_PAIR
                                    for _, a, b in low)
            rest = [n for n in near if n[0] >= GAP or not mouth_ok]
            ok = ok_i and not x['overlaps'] and not x['unchecked'] and not x.get('truncated') and (mouth_ok or not low)
            if rest and (worst_c is None or rest[0][0] < worst_c[0]):
                worst_c = (round(rest[0][0], 3), rest[0][1], rest[0][2], w, round(h))
            if not ok:
                fails.append((w, round(h), dict(ok_i=ok_i, trunc=x.get('truncated'), xu=xi['unchecked'][:2], bud=xi.get('budget_exceeded')),
                              [(q['a'], q['b']) for q in x['overlaps']][:4],
                              [(u['a'], u['b']) for u in x['unchecked']][:3], xi.get('count'),
                              [(round(d, 3), a, b) for d, a, b in low if not any(k in a + b for k in ('pin', 'axle', 'dummy'))][:6]))
    check('9 poses (wave -19.5/0/19.5 x horn 0/half/full): no overlap (clearance + exact interference), none unchecked, '
          f'>= {GAP:.2f} (pin mouths checked by interference)', not fails, f"closest {worst_c}; fails {fails}")
    got = [(w, round(vals(r[idx[('past', w)]])['WAVE'], 2)) for w in (-30.0, 30.0)]
    check('drive WAVE to -30 / +30 stops at the limits', abs(got[0][1] + v4.WAVE) < 0.05 and abs(got[1][1] - v4.WAVE) < 0.05, got)
    print(f'== v4{key} {getattr(A, "tag", A.assy)}  {info}')
    wd = max(len(n) for n, _, _ in res)
    for n, ok, val in res:
        print(f"{'PASS' if ok else 'FAIL'}  {n:<{wd}}  {val}")
    with open(os.path.join(ROOT, js[:-5] + '.verify.log'), 'w') as fh:
        for n, ok, val in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {val}\n")
    return all(ok for _, ok, _ in res)


if __name__ == '__main__':
    keys = sys.argv[1:] or list(v4.VARIANTS)
    sys.exit(0 if all([main(k) for k in keys]) else 1)
