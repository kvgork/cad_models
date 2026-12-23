#!/usr/bin/env python3
"""Worked example of SolidCraft 0.70 motion.load_case -> checks.py: the jaw pin of strandbeest v4b under a grip force.

    python3 tools/loadcase.py              live: copy the v4b assembly .sc to a temp dir, run one motion.load_case there
                                           (memory-capped with systemd-run; needs the sandbox off), check, print FOS
    python3 tools/loadcase.py --fixture    same checks on the committed real output tools/fixtures/load_case_example.json
    python3 tools/loadcase.py --grip 20    another grip force (N; live only, the hand check scales with it)

Why this case (statically determinate, plan critic R1): one part, the jaw GRIP-0025 (F1), on one revolute F_jaw_1 (its
snap pin GRIP-0050 is the axle) with a stated external force; the whole linkage is held still (W_wheel driven at a
constant value, gravity off), so the joint reaction must balance the load exactly and a hand moment balance checks it:
    F_radial = |F|,  M_axis = |r_xy x F| (about the joint axis),  M_bend = F * (load height above the joint frame).
In the real v4b the jaw is kept parallel by a 'parallel' joint; 0.70's load_case refuses Parallel joints ("simulation takes
revolute, slider, cylindrical, planar, ball and rigid joints"), so the run (on the temp copy only) deletes jaw_parallel_1/2
and drives F_jaw_1/2 at a constant 0 instead: the drive now carries the in-plane moment M_axis (it does not load the pin).
v4b's 9-revolute closed loops make every OTHER joint's reaction indeterminate (min-norm), so only the jaw is used.

Grip force 10 N at the pad (x 64, y 30, z 58.2: 27 mm from the pivot, 4 mm above the joint frame) is an ASSUMED design
target, not measured. Pin and barb sizes are read from the assembly script's parameters and gen_v3.SnapPins.
The repo script is never run: only `motion.load_case` (read-only, the design does not move) on a copy.
Live run cost ~1 s, 0.7 GB (2026-12-23, SolidCraft 0.70.0).
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
if HERE not in sys.path:   # appended, so a caller's own modules (fit_coupons/tools) are never shadowed
    sys.path.append(HERE)
import checks  # noqa: E402

ASSY = 'strandbeest_gripper/v4b_snap-pins/cad/GRIP-9009_assy-snap-pins'
FIXTURE = os.path.join(HERE, 'fixtures', 'load_case_example.json')
CASE = {
    'occurrence': 'GRIP-0025_jaw-pivot_F1:1',
    'joint': 'F_jaw_1',
    'load_point': [64.0, 30.0, 58.2],     # mm world (= part axes: as built), on the jaw pad side
    'force': [0.0, -10.0, 0.0],           # N, grip reaction from the object (ASSUMED design target)
    'delete': ['jaw_parallel_1', 'jaw_parallel_2'],
    'hold': ['W_wheel', 'F_jaw_1', 'F_jaw_2'],
    'pin_mat': 'PETG', 'jaw_mat': 'PLA',  # user prints bodies in PLA, pins in PETG (memory: test prints)
}


def assy_script():
    with open(os.path.join(ROOT, ASSY + '.json'), encoding='utf-8') as f:
        return json.load(f)


def pivot(script=None):
    for c in script or assy_script():
        if c['command'] == 'joint.as_built' and c['params'].get('name') == CASE['joint']:
            return c['params']['at']['point']
    raise KeyError(CASE['joint'])


def params(script=None):
    """Assembly parameters in mm (only plain 'N mm' and 'A mm - 2 * name' forms are used here)."""
    raw = {c['params']['name']: c['params']['expression'] for c in script or assy_script()
           if c['command'] == 'parameters.add'}
    import re
    out = {}
    for _ in range(3):
        for k, e in raw.items():
            s = re.sub(r'\bmm\b', '', e)
            s = re.sub(r'[A-Za-z_]\w*', lambda m: repr(out[m.group(0)]) if m.group(0) in out else m.group(0), s)
            if re.fullmatch(r'[\d.\s+\-*/()e]+', s):
                out[k] = float(eval(s, {'__builtins__': {}}))  # noqa: S307 (arithmetic only, checked above)
    return out


def fixture_case(fx=None):
    """The case stored in the fixture ('_case': joint, pivot, load point, force when it was recorded)."""
    with open(fx or FIXTURE, encoding='utf-8') as f:
        return json.load(f)['_case']


def hand_check(force=None, pivot_point=None, load_point=None):
    """Hand statics for CASE (the self-test of checks.py uses this with the fixture's stored pivot, so it does not
    depend on the live v4b assembly script)."""
    F = np.array(force or CASE['force'], float)
    r = np.array(load_point or CASE['load_point'], float) - np.array(pivot_point or pivot(), float)
    M = np.cross(r, -F)                    # what the joint must put on the part: balances r x F
    z = np.array([0, 0, 1.0])
    return {'F_radial': float(np.linalg.norm(F - (F @ z) * z)), 'M_axis': float(M @ z),
            'M_bend': float(np.linalg.norm(M - (M @ z) * z)), 'r': r.tolist()}


def run_live(force, workdir):
    sc = os.path.join(workdir, 'assy.sc')
    shutil.copyfile(os.path.join(ROOT, ASSY + '.sc'), sc)
    out = os.path.join(workdir, 'load_case.json')
    script = [{'command': 'joint.delete', 'params': {'joint': j}} for j in CASE['delete']]
    script.append({'command': 'motion.load_case', 'params': {
        'occurrence': CASE['occurrence'],
        'simulation': {'duration': 0.01, 'step': 0.001, 'gravity': [0, 0, 0],
                       'drives': [{'joint': j, 'profile': {'type': 'constant', 'value': 0}} for j in CASE['hold']],
                       'forces': [{'type': 'load', 'occurrence': CASE['occurrence'], 'point': CASE['load_point'],
                                   'force': list(force)}]},
        'output_path': out}})
    sp = os.path.join(workdir, 'probe.json')
    with open(sp, 'w') as f:
        json.dump(script, f)
    cmd = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemoryHigh=3.2G',
           '-p', 'MemorySwapMax=0', '--', 'solidcraft-cli', 'run', sp, '--in', sc, '--results',
           '--json-out', os.path.join(workdir, 'res.json')]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if p.returncode or not os.path.exists(out):
        raise RuntimeError(f'load_case run failed ({p.returncode}): {(p.stderr or p.stdout)[-400:]}')
    with open(out, encoding='utf-8') as f:
        return json.load(f)


def main(argv):
    grip = None
    if '--grip' in argv:
        grip = float(argv[argv.index('--grip') + 1])
    force = list(CASE['force']) if grip is None else [0.0, -grip, 0.0]
    if '--fixture' in argv:
        if grip is not None:
            print('--grip needs a live run')
            return 2
        res, src = json.load(open(FIXTURE, encoding='utf-8')), f'fixture {os.path.relpath(FIXTURE, ROOT)}'
        pv = res['_case']['pivot']
    else:
        tmp = tempfile.mkdtemp(prefix='loadcase_')
        try:
            res = run_live(force, tmp)
        except Exception as e:  # noqa: BLE001
            print(f'live run failed: {e}\n(try --fixture, or run outside the sandbox: systemd-run needs the user bus)')
            return 2
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        src = f'live run on a copy of {ASSY}.sc'
        pv = pivot()
        if [round(v, 4) for v in pv] != [round(v, 4) for v in fixture_case()['pivot']]:
            print(f'note: live pivot {pv} != fixture pivot {fixture_case()["pivot"]} (re-record the fixture)')
    print(f'source: {src}; balance complete {res["balance"]["complete"]}, residual F {res["balance"]["max_force_residual"]:.1e} N; '
          f'warnings: {len(res.get("warnings", []))}')
    rows = checks.from_load_case(res)
    for r in rows:
        print(f'interface {r["name"]:10} {r["kind"]:12} F_radial {r["F_radial"]:8.3f} N  F_axial {r["F_axial"]:7.3f} N  '
              f'M_axis {r["M_axis"]:8.2f} N mm  M_bend {r["M_bend"]:7.2f} N mm  {r["note"]}')
    row = {r['name']: r for r in rows}[CASE['joint']]
    hand = hand_check(force, pivot_point=pv)
    good = True
    for k in ('F_radial', 'M_axis', 'M_bend'):
        err = abs(row[k] - hand[k]) / abs(hand[k])
        good &= err <= 0.02
        print(f'hand check {k}: load_case {row[k]:.4f}, hand {hand[k]:.4f} (lever {hand["r"]}), err {err:.2e}: '
              f'{"PASS within 2 %" if err <= 0.02 else "FAIL"}')
    # ---- feed the checks: pin GRIP-0050 (D ppin_d, PETG, printed flat) in the jaw GRIP-0025 (PLA, bore vertical)
    sys.path.insert(0, os.path.join(ROOT, 'strandbeest_gripper', 'tools'))
    import gen_v3
    P = params()
    d, pin_d, slot, barb = P['ppin_d'], P['pin_d'], P['snap_slot'], P['barb_d']
    t_jaw = gen_v3.JAW_H
    S = gen_v3.SnapPins
    Fr = row['F_radial']
    # EXAMPLE ONLY, not a sign-off: shear on the FULL pin circle (the snap slot and flats are not subtracted) against
    # the XY allowable (pin printed flat, sheared in its layer plane); a real pin check needs the net section and the
    # print orientation of that pin.
    pc = checks.pin_check(Fr, d, t_jaw, CASE['pin_mat'], 'XY', n_planes=1)
    bj = checks.pin_check(Fr, d, t_jaw, CASE['jaw_mat'], 'XY')
    sb = 32 * row['M_bend'] / (math.pi * d ** 3)
    s_bend = checks.M.strength(CASE['pin_mat'], 'XY', 'bending')
    y, tp, Lf = (barb - pin_d) / 2, (d - slot) / 2, S.BARB_UP + S.SLOT_DOWN
    sn = checks.snap_check(y, tp, Lf, CASE['pin_mat'], 'XY')
    print(f'pin D{d:.2f} {CASE["pin_mat"]} XY: shear {pc["shear"]:.2f} MPa, FOS {pc["fos_shear"]:.1f} '
          f'(allowable tensile/sqrt3 = {pc["strength_tensile"] / math.sqrt(3):.1f} MPa; EXAMPLE ONLY: full circle, no '
          f'slot / flats, XY shear = pin printed flat)')
    print(f'jaw bore {CASE["jaw_mat"]} XY: bearing {bj["bearing"]:.2f} MPa over t {t_jaw} mm, FOS {bj["fos_bearing"]:.1f} '
          f'(allowable tensile {bj["strength_tensile"]:.0f} MPa)')
    print(f'pin bending from M_bend {row["M_bend"]:.1f} N mm: {sb:.2f} MPa, FOS {s_bend / sb:.1f} (bending strength {s_bend:.0f} MPa)')
    print(f'snap barb (not load-dependent): y {y:.2f}, prong t {tp:.3f}, L {Lf:.1f} -> eps {sn["eps"] * 100:.2f} % vs allow '
          f'{sn["eps_allow"] * 100:.1f} % ({CASE["pin_mat"]} XY): FOS {sn["fos"]:.2f} {"OK" if sn["ok"] else "OVER the design limit"}'
          f' (rect section approximates a half-round prong; the limit is the repo flexure limit, insertion is one-off)'
          + (f'; extra info: ladder crack strain (one 60 s hold) {sn["eps_crack_oneoff"] * 100:.2f} %, ratio '
             f'{sn["fos_crack_oneoff"]:.2f}' if sn.get('eps_crack_oneoff') is not None else '; ladder crack strain not measured yet'))
    print(f'loadcase: {"PASS" if good else "FAIL"}')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
