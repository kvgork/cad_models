"""Check v9b (GRIP-9038: the v9 four-bar on the printed SO-101 housing GRIP-0313) in SolidCraft.

    python3 strandbeest_gripper/tools/verify_v9b.py          (from the repo root; after building the .sc)

Writes the log to cad/GRIP-9038_assy-strandbeest-so101-housing.verify.log (stdout too). Checks:
  - the whole v9 mechanism check set (verify_v9.py: joints, traces vs fourbar9, jaw orientation / gap / stroke, gear
    meshes, chunked collision sweeps over a full crank turn, pins at 12 angles), with the housing in place of the
    SO-101 follower + L bracket: every moving part is swept against the housing too;
  - the gripper STS3215 in the housing pocket: exact interference 0, closest 0.05 (drawn), and it slides out to the
    rear (+M y) in 2 mm steps without touching the housing (assembly path, horn on);
  - the housing's interfaces from model.faces: roll recess and the 4 roll screw holes (vs LIB-0005 / GRIP-0002 numbers),
    the bulkhead bore on the gripper servo's horn axis, the 2 servo screw holes on the servo's own top-face holes
    (model.faces of LIB-0009), the 2 frame tab screws on the frame's tab holes;
  - roll screw access: a D5.5 x 36 socket-head + key column over each roll screw is free of the housing and the servo
    (screws under the servo go in before it);
  - on the SO-101 wrist: LIB-0006 + the roll STS3215 at roll -180 .. 165 deg in 15 deg steps (crank 0) and 8 rolls at
    3 more crank angles vs every v9b body: no overlap, none unchecked (roll horn vs the hub recess: touch only);
  - on the tester: GRIP-0069 X2 + GRIP-0002 (STEP exports, GRIP-9013 placement) + the FE-URT-2 envelope box under the
    housing, lifted 0.05 off the seat, at 12 crank angles: no overlap, none unchecked, adapter reads 0.05.
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fourbar9 as fb  # noqa: E402
import gen_v9b as v  # noqa: E402

g = v.g
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
SCR = os.environ.get('V9B_SCRATCH')       # overlay scripts + results; a fresh temp dir when not set
N = 121
DRIVE = list(range(30, 361, 30))
STEP = 3.0
MIN_GAP = 0.35
SERVO_B = 'STS3215_03a v1'
L6 = ("lib/so101/LIB-0006_so101-wrist-roll-pitch.step", "Wrist_Roll_Pitch_SO101 v2")
ROLL_SERVO = ("lib/sts3215/LIB-0009_servo-sts3215.step", "wrist_servo")
TESTER = (("gripper_tester/v2_fe-urt2/exports/GRIP-0069_baseplate-fe-urt2_X2.step", "tester_plate"),
          ("gripper_tester/v2_fe-urt2/exports/GRIP-0002_gripper-adapter_X1.step", "tester_adapter"))
RB = 'STS3215_03a v1 (2)'                 # the second LIB-0009 insert (the roll servo): SolidCraft numbers the body name
TESTER_B = ['baseplate', 'adapter']         # body names in the GRIP-0069 / GRIP-0002 STEP exports
ROLLS = [float(a) for a in range(-180, 180, 15)]
SERVO_IN_L6 = np.array([[-1, 0, 0, 12.5], [0, 1, 0, 0.0], [0, 0, -1, -16.2], [0, 0, 0, 1.0]])
HORN_TOP_L6 = -34.9
L6_TO_MOUNT = np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, HORN_TOP_L6], [0, 0, 0, 1.0]])
LEG_FROM_MOUNT = np.vstack([np.array(v.LEG_FROM_MOUNT, float), [0, 0, 0, 1]])
ADAPTER_IN_PLATE = (-40.0, 0.0, 5.0)      # GRIP-9013 overlay
LIFT = 0.05


def rz(a):
    c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c_, -s_, 0, 0], [s_, c_, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def m34(T):
    return [round(float(T[i][k]), 12) for i in range(3) for k in range(4)]


def tparams(path):
    P = {}
    for x in json.load(open(os.path.join(ROOT, path))):
        if x['command'] == 'parameters.add':
            m = re.match(r'\s*([-\d.]+)\s*(mm)?\s*$', x['params']['expression'])
            if m:
                P[x['params']['name']] = float(m.group(1))
    return P


G2 = tparams('gripper_tester/cad/GRIP-0002_gripper-adapter.json')
G69 = tparams('gripper_tester/v2_fe-urt2/cad/GRIP-0069_baseplate-fe-urt2.json')
HEAD_TOP = ADAPTER_IN_PLATE[2] + G2['dt_h'] + G2['head_h']        # 15
MOUNT_IN_PLATE = (ADAPTER_IN_PLATE[0], ADAPTER_IN_PLATE[1], HEAD_TOP + v.RECESS_H)   # hub bottom (M z -1) on the head top


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def run_script(cm, tag, sc):
    global SCR
    SCR = SCR or tempfile.mkdtemp(prefix='v9b_verify_')
    script = os.path.join(SCR, f'{tag}.json')
    with open(script, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    rf = os.path.join(SCR, f'r_{tag}.json')
    if not (os.environ.get('V9B_REUSE') and os.path.exists(rf)):
        p = cli('run', script, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
        assert p.returncode == 0, (tag, p.stdout[-1500:], p.stderr[-1500:])
    r = json.load(open(rf))
    if isinstance(r, dict):
        assert not r.get('error'), (tag, r.get('error'))
        r = r['results']
    assert len(r) == len(cm), (tag, len(r), len(cm))
    return r


def near(x):
    return sorted((nb['distance_mm'], b, nb['body']) for b, nl in (x.get('nearest') or {}).items() for nb in nl)


def theta(k):
    return 360.0 * k / (N - 1)


def drive(a):
    return {"command": "joint.drive", "params": {"joint": "O_A1", "value": round(float(a), 4)}}


def main():
    v.build()
    out = f"{v.VDIR}/cad/{g.parts.fname(v.ASSY)}"
    sc = os.path.join(ROOT, out + '.sc')
    occ = g.occ
    crank = {leg: occ(('crank', leg), leg) for leg in g.LEGS}
    idl = {f: occ('idler', f'X{f}') for f in (1, 2)}
    coup = {leg: occ('coupler', leg) for leg in g.LEGS}
    rock = {leg: occ('rocker', leg) for leg in g.LEGS}
    jaw = {f: occ('jaw', f'F{f}') for f in (1, 2)}
    frame, plate, hub, housing = occ('frame', 'F'), occ('plate', 'F'), occ('hub', 'A1'), occ('housing', 'H')
    small = [occ(k, i) for k, i in g.COMPS if k in ('pin_q', 'pin_b', 'pin_p', 'pin_x', 'shaft')]
    big = [occ(k, i) for k, i in g.COMPS if occ(k, i) not in small]
    gears = list(crank.values()) + list(idl.values())
    meshes = [(crank['A1'], idl[1]), (idl[1], crank['B1']), (idl[1], idl[2]), (idl[2], crank['A2']), (idl[2], crank['B2'])]
    nm = lambda o: o[:-2]                                                # noqa: E731
    names = lambda L: sorted({nm(x) for x in L})                         # noqa: E731
    HB = nm(housing)
    allb = names(big + small)
    res = []

    def check(name, ok, value):
        res.append((name, bool(ok), value))

    # ------------------------------------------------------------------ 1. the v9 mechanism set (+ housing)
    traces = []
    for leg in g.LEGS:
        j = g.JP[leg]
        for n, o, z in (('J1', coup[leg], g.Z_L1 + 1), ('B', rock[leg], g.Z_L2 + 1), ('P', coup[leg], g.Z_L1 + 1)):
            traces.append((f'{n} {leg}', o, list(j[n]) + [z], leg, n))
    jaw_pts = {f: [(jaw[f], list(g.JP[f'A{f}']['P']) + [g.Z_L2 + 4]),
                   (jaw[f], [g.JP[f'B{f}']['P'][0] + g.L_FREE - 3, g.JP[f'B{f}']['P'][1], g.Z_L2 + 4])] for f in (1, 2)}
    sweeps = [([x], ([plate] if x in idl.values() else [frame, plate]) + [housing], 'gears vs frame + top plate + housing') for x in gears]
    sweeps.append(([hub], [o for o in big if o not in (hub, frame, plate, crank['A1'])], 'horn hub vs all incl. the housing bore (not its frame / top-plate bearings, not crank A1)'))
    for leg in g.LEGS:
        sweeps.append(([coup[leg]], [o for o in big if o not in (coup[leg], crank[leg])], f'coupler {leg} vs all incl. the housing (not its crank)'))
        sweeps.append(([rock[leg]], [o for o in big if o not in (rock[leg], frame)], f'rocker {leg} vs all incl. the housing (not the frame)'))
    for f in (1, 2):
        sweeps.append(([jaw[f]], [o for o in big if o != jaw[f]], f'jaw {f} vs all incl. the housing'))
    chunked = []
    for o, a, lab in sweeps:
        gs = [x for x in a if x in gears]
        rest = [x for x in a if x not in gears]
        for grp, n in ((gs, 2), (rest, 6)):
            for k in range(0, len(grp), n):
                chunked.append((o, grp[k:k + n], lab))
    pitch = 360.0 / g.ZC
    mesh_angles = [float(a) for a in range(0, int(math.ceil(pitch)) + 1)] + [float(a) for a in range(15, 360, 15)]
    small_angles = [float(a) for a in range(0, 360, 30)]
    c = [{"command": "joint.list", "params": {}}]
    c += [drive(a) for a in DRIVE] + [drive(0)]
    allpts = [(lab, o, p) for lab, o, p, _, _ in traces] + [(f"jaw{f}_{i}", o, p) for f in jaw_pts for i, (o, p) in enumerate(jaw_pts[f])]
    for lab, o, p in allpts:
        c.append({"command": "motion.trace", "params": {"occurrence": o, "point": [round(x, 4) for x in p],
                                                        "joint": "O_A1", "from": 0, "to": 360, "samples": N}})
    for a in mesh_angles:
        c.append(drive(a))
        c.append({"command": "inspect.clearance", "params": {"bodies": names([m[0] for m in meshes]),
                                                            "against": names([m[1] for m in meshes]), "nearest": 4}})
    c.append(drive(0))
    for occs, against, lab in chunked:
        c.append({"command": "joint.sweep", "params": {"joint": "O_A1", "from": 0, "to": 360, "step": STEP,
                                                       "occurrences": occs, "against": against, "report_gaps": True}})
    for a in small_angles:
        c.append(drive(a))
        c.append({"command": "inspect.clearance", "params": {"bodies": names(small), "against": allb, "nearest": 1}})
        c.append({"command": "inspect.clearance", "params": {"bodies": names(list(coup.values()) + list(rock.values()) + list(idl.values()) + [hub]),
                                                            "against": names(list(crank.values()) + [frame, plate]), "nearest": 1}})
        c.append({"command": "inspect.clearance", "params": {"bodies": allb, "against": [SERVO_B], "nearest": 1}})
    c.append(drive(0))
    r = run_script(c, 'main', sc)
    nsmall = 4 * len(small_angles)
    rs, r = r[len(r) - nsmall - 1:len(r) - 1], r[:len(r) - nsmall - 1]

    jl = r[0]
    check('joints solve: no conflicts, nothing floating', not jl.get('conflicts') and not jl.get('floating'),
          {t: [j['type'] for j in jl['joints']].count(t) for t in sorted({j['type'] for j in jl['joints']})})
    drives = r[1:1 + len(DRIVE)]
    check('full crank turn driven by O_A1: every 30 deg step moved, nothing held',
          len(drives) == len(DRIVE) and all(d.get('moved') and not d.get('held') and not d.get('stopped_by_loop') for d in drives),
          f'{len(drives)} steps')
    i = 2 + len(DRIVE)
    tr, errs = {}, {1: 0.0, -1: 0.0}
    for (lab, o, p, leg, n), x in zip(traces, r[i:i + len(traces)]):
        P = x['points']
        assert len(P) == N, (lab, len(P))
        tr[lab] = P
        for sgn in (1, -1):
            for k, pt in enumerate(P):
                q = g.leg_pts(leg, fb.pose(math.radians(sgn * theta(k))))[n]
                errs[sgn] = max(errs[sgn], math.hypot(pt[0] - q[0], pt[1] - q[1]))
    sgn = min(errs, key=errs.get)
    check(f'{len(traces)} joint traces (J1, B, P of 4 legs) match fourbar9.py (<= 0.01 mm)', errs[sgn] <= 0.01,
          f"{errs[sgn]:.5f} mm (crank turns {'CCW' if sgn > 0 else 'CW'} for +O_A1)")
    i += len(traces)
    jt = {}
    for (lab, o, p), x in zip(allpts[len(traces):], r[i:i + len(allpts) - len(traces)]):
        jt[lab] = x['points']
    i += len(allpts) - len(traces)
    for f in (1, 2):
        ang = [math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) for a, b in zip(jt[f'jaw{f}_0'], jt[f'jaw{f}_1'])]
        check(f'jaw {f} keeps its orientation over the full turn (<= 0.02 deg)', max(ang) - min(ang) <= 0.02, f'{max(ang) - min(ang):.4f} deg')
    gap_root = [abs(a[1] - b[1]) - g.JAW_W for a, b in zip(jt['jaw1_0'], jt['jaw2_0'])]
    gap_tip = [abs(a[1] - b[1]) - g.JAW_W for a, b in zip(jt['jaw1_1'], jt['jaw2_1'])]
    dmax = max(abs(a - b) for a, b in zip(gap_root, gap_tip))
    check('jaw faces parallel: gap at the pin == gap near the tip (<= 0.02 mm)', dmax <= 0.02, f'max diff {dmax:.4f} mm')
    check(f'clamp gap {g.CLAMP_GAP:.2f} +- 0.05 mm, open >= 17 mm', abs(min(gap_root) - g.CLAMP_GAP) <= 0.05 and max(gap_root) >= 17,
          f'{min(gap_root):.2f} .. {max(gap_root):.2f} mm')
    clamp = [k for k, gp in enumerate(gap_root) if gp <= min(gap_root) + 0.4]
    xs = [jt['jaw1_0'][k][0] for k in clamp]
    check('pull stroke while clamped (gap within +0.4) >= 10.5 mm', max(xs) - min(xs) >= 10.5, f'{max(xs) - min(xs):.1f} mm (fourbar9: 10.8)')
    sl = [b[0] - a[0] - g.D for a, b in zip(tr['P A1'], tr['P B1'])] + [b[0] - a[0] - g.D for a, b in zip(tr['P A2'], tr['P B2'])]
    check(f'leg-B pin stays centred in its {g.JAW_SLOT:.0f} mm jaw slot (<= 0.05 mm)', max(map(abs, sl)) <= 0.05, f'{max(map(abs, sl)):.4f} mm')
    clear = r[i + 1:i + 2 * len(mesh_angles):2]
    worst, overl = {m: 1e9 for m in meshes}, []
    for x in clear:
        overl += [(o['a'], o['b']) for o in x.get('overlaps', [])]
        for b, nl in (x.get('nearest') or {}).items():
            for nb in nl:
                for m in meshes:
                    if {b, nb['body']} == {nm(m[0]), nm(m[1])}:
                        worst[m] = min(worst[m], nb['distance_mm'])
    for m, d in worst.items():
        check(f'mesh {nm(m[0])} / {nm(m[1])}: no overlap, >= 0.1 mm over one pitch + full turn',
              not any({a, b} == {nm(m[0]), nm(m[1])} for a, b in overl) and 0.1 <= d < 1e9, f'{d:.3f} mm')
    agg = {}
    for (occs, against, lab), x in zip(chunked, r[-len(chunked):]):
        a = agg.setdefault(lab, {'stop': None, 'mg': []})
        a['stop'] = a['stop'] or x.get('stopped_by')
        a['mg'] += [(vv['mm'], kk, vv.get('to')) for kk, vv in (x.get('min_gap') or {}).items()]
    for lab, a in agg.items():
        mg = sorted(a['mg'])
        check(f'{lab}: no contact over a full turn, closest >= {MIN_GAP} mm', a['stop'] is None and bool(mg) and mg[0][0] >= MIN_GAP,
              f'{mg[0][0]:.3f} mm to {mg[0][2]}' if mg else a['stop'])
    pc, cp, so = rs[1::4], rs[2::4], rs[3::4]
    ov = [(o['a'], o['b'], o.get('volume_mm3')) for x in pc for o in x.get('overlaps', [])]
    bad = [o for o in ov if o[2] is None or o[2] > 0.001]
    unchecked = [(u['a'], u['b']) for x in pc for u in (x.get('unchecked') or [])]
    unchecked_bad = [u for u in unchecked if not ('pin-press-head' in u[0] + u[1] and 'coupler' in u[0] + u[1])]
    check(f'{len(small)} pins / shafts vs all parts (housing included) at {len(small_angles)} crank angles: no overlap; only pin-in-coupler pairs may be unchecked',
          len(pc) == len(small_angles) and all(x.get('pairs_checked', 0) > 0 for x in pc) and not bad and not unchecked_bad,
          f"{min(x.get('pairs_checked', 0) for x in pc)}+ pairs per angle, {len(bad)} overlaps; unchecked pin-in-coupler {len(unchecked) - len(unchecked_bad)}, other {len(unchecked_bad)}")
    ovc = [o for x in cp for o in x.get('overlaps', []) if (o.get('volume_mm3') or 1) > 0.001]
    unc = [u for x in cp for u in (x.get('unchecked') or [])]
    gaps = [nb['distance_mm'] for x in cp for nl in (x.get('nearest') or {}).values() for nb in nl]
    check(f'close pairs left out of the sweeps (ring on boss, eye on journal, idler on post, hub in its bearings) at {len(small_angles)} crank angles: no overlap, none unchecked',
          len(cp) == len(small_angles) and not ovc and not unc, f"{len(ovc)} overlaps, {len(unc)} unchecked, closest {min(gaps):.3f} mm")
    ovs = [(o['a'], o['b'], o.get('volume_mm3')) for x in so for o in x.get('overlaps', [])]
    uns = [u for x in so for u in (x.get('unchecked') or [])]
    dso = sorted(q for x in so for q in near(x))
    dh = [q for q in dso if q[1] == HB or q[2] == HB]
    check(f'every v9b part vs the gripper STS3215 at {len(small_angles)} crank angles: no overlap, none unchecked, closest >= 0.045 '
          '(hub recess on the horn and servo top rails on the housing bulkhead: drawn 0.05)',
          len(so) == len(small_angles) and not ovs and not uns and dso and dso[0][0] >= 0.045,
          f'{len(ovs)} overlaps, {len(uns)} unchecked, closest {dso[0][0]:.3f} mm ({dso[0][1]} / {dso[0][2]}); housing {dh[0][0]:.3f} mm' if dso and dh else str(ovs[:2]))

    # ------------------------------------------------------------------ 2. housing: servo fit, insertion, interfaces, access
    c = [{"command": "inspect.interference", "params": {"bodies": [HB, SERVO_B], "budget_s": 600}},
         {"command": "inspect.interference", "params": {"bodies": [HB, nm(frame)], "budget_s": 600}},
         {"command": "model.faces", "params": {"body": HB}},
         {"command": "model.faces", "params": {"body": SERVO_B}},
         {"command": "model.faces", "params": {"body": nm(frame)}}]
    k_slide = len(c)
    SL = [2.0 * k for k in range(1, 21)]                    # servo slides out to the rear (+M y = leg -z) 2 .. 40 mm
    S0 = np.vstack([np.array(v.SERVO_IN_LEG, float), [0, 0, 0, 1]])
    for d in SL:
        T = S0.copy()
        T[2, 3] -= d
        c.append({"command": "occurrence.move", "params": {"occurrence": f"{v.SERVO[1]}:1", "move_grounded": True, "to_matrix": m34(T)}})
        c.append({"command": "inspect.clearance", "params": {"bodies": [SERVO_B], "against": [HB], "nearest": 1}})
    c.append({"command": "occurrence.move", "params": {"occurrence": f"{v.SERVO[1]}:1", "move_grounded": True, "to_matrix": m34(S0)}})
    k_acc = len(c)
    for kk, (x, y) in enumerate(v.ROLL_SCREWS):        # key / head column: D5.5 from the head (M z 3.0) to 36 above it
        p = v.L(x, y, v.ROLL_CB_Z + 0.05)
        c.append({"command": "solid.cylinder", "params": {"diameter": "5.5 mm", "height": "36 mm", "base": [round(q, 4) for q in p],
                                                          "axis": [1, 0, 0], "operation": "new", "body_name": f"acc_{kk}", "name": f"Acc{kk}"}})
    accb = [f"acc_{kk}" for kk in range(4)]
    c.append({"command": "inspect.clearance", "params": {"bodies": accb, "against": [HB], "nearest": 1}})
    c.append({"command": "inspect.clearance", "params": {"bodies": [b for b, (x, y) in zip(accb, v.ROLL_SCREWS) if y < 0],
                                                         "against": [SERVO_B, nm(frame)], "nearest": 1}})
    r = run_script(c, 'housing', sc)
    ii = r[0]
    iv = sum(x.get('volume_mm3', 0) for x in ii.get('interferences', ii.get('overlaps', [])))
    check('gripper STS3215 in the housing pocket: exact interference 0 (budget 600 s, nothing unchecked)',
          iv <= 0.001 and not ii.get('unchecked') and not ii.get('budget_exceeded'), f'{iv:.3f} mm3')
    ii = r[1]
    iv2 = sum(x.get('volume_mm3', 0) for x in ii.get('interferences', ii.get('overlaps', [])))
    check('frame GRIP-0187 on the housing: exact interference 0', iv2 <= 0.001 and not ii.get('unchecked') and not ii.get('budget_exceeded'), f'{iv2:.3f} mm3')
    hf = [f_ for f_ in r[2]['faces'] if f_['surface_type'] == 'cylinder']
    sf = [f_ for f_ in r[3]['faces'] if f_['surface_type'] == 'cylinder']
    ff = [f_ for f_ in r[4]['faces'] if f_['surface_type'] == 'cylinder']

    def cyls(faces, rad, axis, tol=0.02):
        out = []
        for f_ in faces:
            cy = f_['cylinder']
            if abs(cy['radius'] - rad) <= tol and abs(abs(np.dot(cy['axis'], axis)) - 1) < 1e-6:
                out.append(np.array(cy['origin'], float))
        return out

    def on_line(pts, p_m, axis_idx):
        """does a cylinder of these lie on the line through mount point p_m along leg axis axis_idx? -> offset"""
        q = np.array(v.L(*p_m))
        best = 1e9
        for o in pts:
            d = np.delete(o - q, axis_idx)
            best = min(best, float(np.hypot(*d)))
        return best

    rec = cyls(hf, v.RECESS_D / 2, [1, 0, 0])
    e_rec = on_line(rec, (0, 0, 0), 0)
    bc = G2['bc_half']
    holes = cyls(hf, v.ROLL_HOLE_D / 2, [1, 0, 0])
    e_h = max(on_line(holes, (sx * bc, sy * bc, 0), 0) for sx in (1, -1) for sy in (1, -1))
    cbs = cyls(hf, v.ROLL_CB_D / 2, [1, 0, 0])
    e_cb = max(on_line(cbs, (sx * bc, sy * bc, 0), 0) for sx in (1, -1) for sy in (1, -1))
    boss = G2.get('horn_d', 19.6)
    check(f"roll interface (model.faces) == LIB-0005 / GRIP-0002: recess D{v.RECESS_D} on the roll axis (GRIP-0002 boss D{boss:g} x {G2.get('horn_h', 0.9):g}: "
          f"{(v.RECESS_D - boss) / 2:.2f} per side), 4 x D{v.ROLL_HOLE_D} + D{v.ROLL_CB_D} cbores at +-{bc:.3f} (D14 at 45 deg) (<= 0.01 mm)",
          rec and len(holes) >= 4 and len(cbs) >= 4 and max(e_rec, e_h, e_cb) <= 0.01 and abs(bc - 4.95) < 0.01,
          f'recess {e_rec:.4f}, holes {e_h:.4f}, cbores {e_cb:.4f} mm off; {len(holes)} holes, {len(cbs)} cbores; GRIP-0002 bc_half {bc}')
    bore = cyls(hf, v.HORN_BORE_D / 2, [0, 0, 1])
    horn = cyls(sf, 10.0, [0, 0, 1], tol=0.05)
    e_bore = min((float(np.hypot(*(o - h)[:2])) for o in bore for h in horn), default=1e9)
    e_ax = min((float(np.hypot(o[1], o[0])) for o in bore), default=1e9)
    check('bulkhead bore D24 coaxial with the gripper STS3215 horn (servo model.faces, R10) and with crank A1 (leg origin) (<= 0.01 mm)',
          bore and horn and e_bore <= 0.01 and e_ax <= 0.01, f'bore vs horn {e_bore:.4f}, bore vs O_A1 {e_ax:.4f} mm')
    sh = cyls(sf, 0.75, [0, 0, 1], tol=0.03)          # servo top / bottom face holes R0.75, along the servo z = leg z
    hs = cyls(hf, v.SV_SCREW_D / 2, [0, 0, 1])
    e_s = [min((float(np.hypot(*(o - s)[:2])) for s in sh), default=1e9) for o in hs]
    check(f'2 servo screw holes D{v.SV_SCREW_D} in the bulkhead on the servo\'s own far-end top-face holes (LIB-0009 model.faces R0.75) (<= 0.01 mm)',
          len(hs) == 2 and max(e_s) <= 0.01, f'{len(hs)} holes, off {[round(e, 4) for e in e_s]} mm; at M {[(round(x, 2), round(z, 2)) for x, z in v.SV_SCREWS]}')
    th = cyls(hf, g.SCREW_D / 2, [0, 0, 1])
    tf = cyls(ff, g.SCREW_D / 2, [0, 0, 1])
    e_t = [min((float(np.hypot(*(o - s)[:2])) for s in tf), default=1e9) for o in th]
    check(f'2 frame tab screw holes D{g.SCREW_D} in the housing wing on the frame GRIP-0187 tab holes (<= 0.01 mm)',
          len(th) == 2 and max(e_t) <= 0.01, f'{len(th)} holes, off {[round(e, 4) for e in e_t]} mm')
    sl_ = r[k_slide + 1:k_slide + 2 * len(SL):2]
    ovl = [(d, q['volume_mm3']) for d, x in zip(SL, sl_) for q in x.get('overlaps', [])]
    uncs = sum(len(x.get('unchecked') or []) for x in sl_)
    dm = min((near(x)[0][0], d) for d, x in zip(SL, sl_) if near(x))
    check(f'gripper STS3215 (horn on) slides out of the housing to the rear in 2 mm steps to {SL[-1]:g} mm: no overlap, none unchecked',
          not ovl and uncs == 0, f'closest {dm[0]:.3f} mm at {dm[1]:g} mm out; overlaps {ovl[:3]}')
    a1, a2 = r[k_acc + 4], r[k_acc + 5]
    check('roll screw access: D5.5 socket-head / hex-key column over each of the 4 roll screws, 36 mm up from the head, is free of the housing; '
          'the 2 under the bulkhead also of the servo and frame (the 2 under the servo go in before it)',
          not a1['overlaps'] and not a1['unchecked'] and not a2['overlaps'] and not a2['unchecked'],
          f"closest housing {near(a1)[0][0]:.3f} mm, servo/frame {near(a2)[0][0]:.3f} mm")

    # ------------------------------------------------------------------ 3. on the SO-101 wrist
    c = [{"command": "file.insert_step", "params": {"path": L6[0], "name": "wrist_L6"}},
         {"command": "file.insert_step", "params": {"path": ROLL_SERVO[0], "name": ROLL_SERVO[1]}}]
    others = [b for b in allb + [SERVO_B]]
    kk = []
    plan = [(0.0, a) for a in ROLLS] + [(cr, a) for cr in (90.0, 180.0, 270.0) for a in ROLLS[::3]]
    last = None
    for cr, a in plan:
        if cr != last:
            c.append(drive(cr))
            last = cr
        Tw = LEG_FROM_MOUNT @ rz(-a) @ L6_TO_MOUNT
        c.append({"command": "occurrence.move", "params": {"occurrence": "wrist_L6:1", "move_grounded": True, "to_matrix": m34(Tw)}})
        c.append({"command": "occurrence.move", "params": {"occurrence": f"{ROLL_SERVO[1]}:1", "move_grounded": True, "to_matrix": m34(Tw @ SERVO_IN_L6)}})
        c.append({"command": "inspect.clearance", "params": {"bodies": [L6[1]], "against": others, "nearest": 2}})
        c.append({"command": "inspect.clearance", "params": {"bodies": [RB], "against": [b for b in others if b != HB], "nearest": 1}})
        kk.append((len(c) - 2, cr, a))
    c.append(drive(0))
    r = None
    try:
        r = run_script(c, 'wrist', sc)
        assert r[1]['created_bodies'] == [RB], r[1]['created_bodies']
    except AssertionError as e:
        check('on the SO-101 wrist: overlay ran', False, str(e)[:300])
    if r is not None:
        fails, nun, closest = [], 0, None
        for k, cr, a in kk:
            for x in (r[k], r[k + 1]):
                nun += len(x.get('unchecked') or [])
                fails += [(cr, a, q['a'], q['b'], round(q['volume_mm3'], 3)) for q in x.get('overlaps', [])]
                nl = near(x)
                if nl and (closest is None or nl[0][0] < closest[0]):
                    closest = (round(nl[0][0], 3), nl[0][1], nl[0][2], cr, a)
        check(f'on the SO-101 wrist: bracket LIB-0006 + roll STS3215 at roll {ROLLS[0]:g} .. {ROLLS[-1]:g} deg / 15 (crank 0) and 8 rolls at crank 90 / 180 / 270 '
              'vs every v9b body: no overlap, none unchecked (roll servo vs the housing left out: its horn sits in the recess by design, checked next)',
              not fails and nun == 0 and len(kk) == len(plan), f'closest {closest}; fails {fails[:3]}; unchecked {nun}')
    c = [{"command": "file.insert_step", "params": {"path": ROLL_SERVO[0], "name": ROLL_SERVO[1]}}]
    Tw = LEG_FROM_MOUNT @ rz(0) @ L6_TO_MOUNT
    c.append({"command": "occurrence.move", "params": {"occurrence": f"{ROLL_SERVO[1]}:1", "move_grounded": True, "to_matrix": m34(Tw @ SERVO_IN_L6)}})
    c.append({"command": "inspect.interference", "params": {"bodies": [HB, RB], "budget_s": 600}})
    T2 = Tw.copy() @ np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, LIFT], [0, 0, 0, 1.0]])   # servo 0.05 down (L6 z flipped)
    c.append({"command": "occurrence.move", "params": {"occurrence": f"{ROLL_SERVO[1]}:1", "move_grounded": True, "to_matrix": m34(T2 @ SERVO_IN_L6)}})
    c.append({"command": "inspect.clearance", "params": {"bodies": [RB], "against": [HB], "nearest": 1}})
    try:
        r = run_script(c, 'rollhorn', sc)
        ii = r[2]
        iv = sum(x.get('volume_mm3', 0) for x in ii.get('interferences', ii.get('overlaps', [])))
        nl = near(r[4])
        check(f'roll horn in the housing recess (roll servo LIB-0009 at roll 0): exact interference 0 at the seat; {LIFT} off the seat no overlap and '
              f'closest {LIFT} (horn top to the recess floor; its centre screw head 0.5 up in the D{v.CENTRE_D} centre hole has >= {LIFT} side play)',
              iv <= 0.001 and not ii.get('unchecked') and not r[4]['overlaps'] and nl and abs(nl[0][0] - LIFT) <= 0.005,
              f'interference {iv:.3f} mm3; lifted: {nl[:1]}')
    except AssertionError as e:
        check('roll horn in the housing recess: overlay ran', False, str(e)[:300])

    # ------------------------------------------------------------------ 4. on the tester (GRIP-0069 X2 + GRIP-0002, FE-URT-2 envelope)
    P2M = np.eye(4)
    P2M[:3, 3] = (-MOUNT_IN_PLATE[0], -MOUNT_IN_PLATE[1], -MOUNT_IN_PLATE[2] - LIFT)
    T_plate = LEG_FROM_MOUNT @ P2M
    T_ad = T_plate @ np.array([[1, 0, 0, ADAPTER_IN_PLATE[0]], [0, 1, 0, ADAPTER_IN_PLATE[1]], [0, 0, 1, ADAPTER_IN_PLATE[2]], [0, 0, 0, 1.0]])
    c = []
    for (path, nm_), T in zip(TESTER, (T_plate, T_ad)):
        c.append({"command": "file.insert_step", "params": {"path": path, "name": nm_}})
        c.append({"command": "occurrence.move", "params": {"occurrence": f"{nm_}:1", "move_grounded": True, "to_matrix": m34(T)}})
    bx, bz = G69['bx'], G69['T'] + G69['boss_h'] + 11.5 / 2
    ctr = T_plate @ np.array([bx, 0, bz, 1.0])
    ext = np.abs(T_plate[:3, :3]) @ np.array([55.8, 39.0, 11.5])
    c.append({"command": "solid.box", "params": {"length": f"{ext[0]:.3f} mm", "width": f"{ext[1]:.3f} mm", "height": f"{ext[2]:.3f} mm",
                                                 "center": [round(float(q), 4) for q in ctr[:3]], "operation": "new", "body_name": "fe_urt2_envelope", "name": "FeUrt2Env"}})
    k0 = len(c)
    for a in small_angles:
        c.append(drive(a))
        c.append({"command": "inspect.clearance", "params": {"bodies": ["fe_urt2_envelope"] + TESTER_B, "against": allb + [SERVO_B], "nearest": 3}})
    c.append(drive(0))
    r = run_script(c, 'tester', sc)
    newb = TESTER_B
    assert r[0]['created_bodies'] == [TESTER_B[0]] and r[2]['created_bodies'] == [TESTER_B[1]], (r[0]['created_bodies'], r[2]['created_bodies'])
    xs = r[k0 + 1:k0 + 2 * len(small_angles):2]
    ovt = [(q['a'], q['b'], round(q['volume_mm3'], 3)) for x in xs for q in x.get('overlaps', [])]
    unt = sum(len(x.get('unchecked') or []) for x in xs)
    nl0 = near(xs[0])
    seat = [q for q in nl0 if q[2] == HB and q[1] != 'fe_urt2_envelope']
    env = min(q[0] for x in xs for q in near(x) if q[1] == 'fe_urt2_envelope')
    check(f'on the tester: GRIP-0069 X2 + GRIP-0002 (STEP exports, adapter at plate {ADAPTER_IN_PLATE}) + FE-URT-2 envelope 55.8 x 39 x 11.5 under the module, '
          f'lifted {LIFT} off the seat, at {len(small_angles)} crank angles: no overlap, none unchecked, adapter boss / head reads {LIFT} to the housing',
          len(xs) == len(small_angles) and not ovt and unt == 0 and seat and abs(min(q[0] for q in seat) - LIFT) <= 0.01,
          f'tester bodies {newb}; seat {min(q[0] for q in seat):.3f} mm; board envelope closest {env:.1f} mm; overlaps {ovt[:3]}')

    hdr = f'== v9b {v.ASSY}'
    lines = [hdr]
    w = max(len(n) for n, _, _ in res)
    for n, ok, val in res:
        lines.append(f"{'PASS' if ok else 'FAIL'}  {n:<{w}}  {val}")
    npass = sum(ok for _, ok, _ in res)
    lines.append(f'{npass}/{len(res)} PASS')
    txt = '\n'.join(lines) + '\n'
    print(txt, end='')
    with open(os.path.join(ROOT, out + '.verify.log'), 'w') as fh:
        fh.write(txt)
    return npass == len(res)


if __name__ == '__main__':
    fb.check()
    sys.exit(0 if main() else 1)
