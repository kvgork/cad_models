"""Check the v10 TPU pad concept / test kit (GRIP-9042: v9b with recessed jaws GRIP-0341 / 0342 + pads 0343 ... 0345).

    python3 strandbeest_gripper/tools/verify_v10_pads.py          (from the repo root; after building the .sc)

Writes cad/GRIP-9042_assy-strandbeest-tpu-pad-test.verify.log (stdout too). Two SolidCraft scripts on the built .sc:
  A (mechanism, verify_v9's path): joints solve, a full crank turn moves, J1 / B / P traces vs fourbar9, jaw orientation,
    the PADDED clamp gap and opening (TPU face to TPU face) and the PETG setback gap over the full turn, the pull stroke,
    pads rigid on their jaws; collision sweeps over a full turn of each jaw + its pad (one group) against everything
    they can reach (v9b parts, housing, servo, the other jaw + pad, the parked pads); pins / shafts vs all at 12 angles;
  B (static, build pose): the v9b jaw GRIP-0197 (its STEP export, both fingers) against the new jaws: nothing added,
    nothing removed outside the pad zone and the label (pin A hole, pin B slot, counterbores untouched), the pad-zone
    cut = padsv10's pocket + setback + dimples; every pad inside the v9b jaw's envelope (so no new collision is possible);
    each of the 3 pad designs seated in both jaws (moved copies): no overlap, seat gap; finger-1 and finger-2 pads are
    the same solid; slide-in path: pad copies lifted along +z in steps touch nothing but their jaw, and the jaw only
    with the snap bumps, free above the jaw top;
  then without SolidCraft: islands in each part's print direction (audit.geometry), walls and TPU feature minimums from
  padsv10's polygons, jaw strength vs v9b, the stall-limited force and the current limit, export volumes.
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import fourbar9 as fb  # noqa: E402
import gen_v10_pads as G  # noqa: E402
import padsv10 as P  # noqa: E402

v, g = G.v, G.g
parts = g.parts
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
SCR = os.environ.get('V10_SCRATCH')
N = 121
DRIVE = list(range(30, 361, 30))
STEP = 3.0
MIN_GAP = 0.35
SERVO_B = 'STS3215_03a v1'
OLD_STEP = 'strandbeest_gripper/v9b_so101-housing/exports/GRIP-0197_jaw-four-bar-so101_X1.step'
OLD_STL = 'strandbeest_gripper/v9b_so101-housing/exports/GRIP-0197_jaw-four-bar-so101_X1.stl'
LIFT = [0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0, 8.0]
BUMP_V = P.frustum_v(P.BUMP['d'], P.BUMP['d'] - 2 * P.BUMP['h'], P.BUMP['h'])
BUMP_CLEAR = P.ZT - (P.PAD_ZC - P.BUMP['d'] / 2)          # lift at which the bumps are above the jaw top: 4.45
TOL_FX = 0.05      # mm3: gen_v9.fx rounds every script coordinate to 0.0001 mm, so finger 2 (its own rounded coordinates,
                   # mirrored about YC) can sit up to 5e-5 off the exact mirror / translate of finger 1: over a jaw's
                   # ~1500 mm2 or a pad's ~400 mm2 of surface that is <= 0.05 mm3 (finger 1 compares at 0.000)
CLAMP_THETA = 245.0                                       # mid-clamp (fourbar9 clamp 194 ... 299)


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def run_script(cm, tag, sc):
    global SCR
    SCR = SCR or tempfile.mkdtemp(prefix='v10_verify_')
    script = os.path.join(SCR, f'{tag}.json')
    with open(script, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    rf = os.path.join(SCR, f'r_{tag}.json')
    if not (os.environ.get('V10_REUSE') and os.path.exists(rf)):
        p = cli('run', script, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
        assert p.returncode == 0, (tag, p.stdout[-2000:], p.stderr[-2000:])
    r = json.load(open(rf))
    if isinstance(r, dict):
        assert not r.get('error'), (tag, r.get('error'))
        r = r['results']
    assert len(r) == len(cm), (tag, len(r), len(cm))
    return r


def theta(k):
    return 360.0 * k / (N - 1)


def drive(a):
    return {"command": "joint.drive", "params": {"joint": "O_A1", "value": round(float(a), 4)}}


def box_cmd(name, lo, hi):
    return {"command": "solid.box", "params": {"length": f"{round(hi[0] - lo[0], 3)} mm", "width": f"{round(hi[1] - lo[1], 3)} mm",
                                               "height": f"{round(hi[2] - lo[2], 3)} mm",
                                               "center": [round((lo[i] + hi[i]) / 2, 3) for i in range(3)],
                                               "operation": "new", "body_name": name, "name": name}}


def ov_vol(x, a=None, b=None):
    """total interference volume in result x (optionally only pairs {a, b})."""
    t = 0.0
    for o in x.get('interferences', x.get('overlaps', [])) or []:
        pa, pb = o.get('a', o.get('body_a')), o.get('b', o.get('body_b'))
        if a is not None and {pa, pb} != {a, b}:
            continue
        t += o.get('volume_mm3', o.get('volume', 0.0)) or 0.0
    return t


def pairs(x):
    return [(o.get('a', o.get('body_a')), o.get('b', o.get('body_b')), o.get('volume_mm3', o.get('volume', 0.0)), o.get('bbox', o.get('box')))
            for o in (x.get('interferences', x.get('overlaps', [])) or [])]


def stl_volume(path):
    import plates
    t = plates.read_stl(path).astype(float)
    return float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6)


def main():
    G.build()
    out = f"{G.VDIR}/cad/{parts.fname(G.ASSY)}"
    sc = os.path.join(ROOT, out + '.sc')
    occ = g.occ
    nm = lambda o: o[:-2]                                                # noqa: E731
    names = lambda L: sorted({nm(x) for x in L})                         # noqa: E731
    crank = {leg: occ(('crank', leg), leg) for leg in g.LEGS}
    idl = {f: occ('idler', f'X{f}') for f in (1, 2)}
    coup = {leg: occ('coupler', leg) for leg in g.LEGS}
    rock = {leg: occ('rocker', leg) for leg in g.LEGS}
    jaw = {f: occ(f'jawpad{f}', f'F{f}') for f in (1, 2)}
    pad = {f: occ(f'pad_{G.MOUNTED}', f'F{f}') for f in (1, 2)}
    parked = {(s, i): occ(f'pad_{s}', i) for s in ('lattice', 'dimples') for i in G.PARK_DX}
    small = [occ(k, i) for k, i in g.COMPS if k in ('pin_q', 'pin_b', 'pin_p', 'pin_x', 'shaft')]
    big = [occ(k, i) for k, i in g.COMPS if occ(k, i) not in small]
    servo_o = f"{v.SERVO[1]}:1"
    gears = list(crank.values()) + list(idl.values())
    res = []

    def check(name, ok, value):
        res.append((name, bool(ok), value))

    # ------------------------------------------------------------------ A: mechanism
    yf = {f: P.y_face(f) for f in (1, 2)}
    traces = []
    for leg in g.LEGS:
        j = g.JP[leg]
        for n_, o, z in (('J1', coup[leg], g.Z_L1 + 1), ('B', rock[leg], g.Z_L2 + 1), ('P', coup[leg], g.Z_L1 + 1)):
            traces.append((f'{n_} {leg}', o, list(j[n_]) + [z], leg, n_))
    pts = []
    for f in (1, 2):
        pa = g.JP[f'A{f}']['P']
        pts.append((f'jaw{f}_0', jaw[f], [pa[0], pa[1], g.Z_L2 + 4]))
        pts.append((f'jaw{f}_1', jaw[f], [g.JP[f'B{f}']['P'][0] + g.L_FREE - 3, pa[1], g.Z_L2 + 4]))
        # TPU grip face (n 0) on a rib top at the pad centre, traced through the pad and through the jaw
        pts.append((f'pad{f}_face', pad[f], [P.PAD_SC, yf[f], P.PAD_ZC]))
        pts.append((f'pad{f}_face_viajaw', jaw[f], [P.PAD_SC, yf[f], P.PAD_ZC]))
        x, y = P.to_leg(f, P.X1 + 2.0, P.SETBACK)
        pts.append((f'jaw{f}_setback', jaw[f], [x, y, P.PAD_ZC]))
    sweeps = []
    for f in (1, 2):
        sweeps.append(([jaw[f], pad[f]], [o for o in big if o not in (jaw[f], pad[f])] + [servo_o], f'jaw {f} + pad {f} vs all'))
    chunked = []
    for o, a, lab in sweeps:
        gs = [x for x in a if x in gears]
        rest = [x for x in a if x not in gears]
        for grp, n_ in ((gs, 2), (rest, 6)):
            for k in range(0, len(grp), n_):
                chunked.append((o, grp[k:k + n_], lab))
    small_angles = [float(a) for a in range(0, 360, 30)]
    cA = [{"command": "joint.list", "params": {}}]
    cA += [drive(a) for a in DRIVE] + [drive(0)]
    allpts = [(lab, o, p) for lab, o, p, _, _ in traces] + pts
    for lab, o, p in allpts:
        cA.append({"command": "motion.trace", "params": {"occurrence": o, "point": [round(x, 4) for x in p], "joint": "O_A1",
                                                         "from": 0, "to": 360, "samples": N}})
    for occs, against, lab in chunked:
        cA.append({"command": "joint.sweep", "params": {"joint": "O_A1", "from": 0, "to": 360, "step": STEP,
                                                        "occurrences": occs, "against": against, "report_gaps": True}})
    for a in small_angles:
        cA.append(drive(a))
        cA.append({"command": "inspect.clearance", "params": {"bodies": names(small), "against": names(big + small) + [SERVO_B], "nearest": 1}})
    cA.append(drive(CLAMP_THETA))
    cA.append({"command": "inspect.clearance", "params": {"bodies": [nm(pad[1])], "against": [nm(pad[2]), nm(jaw[2])], "nearest": 2}})
    rA = run_script(cA, 'A_mechanism', sc)
    i = 0
    jl = rA[i]
    i += 1
    check('joints solve: no conflicts, nothing floating (v9b joints + 6 pad rigids)', not jl.get('conflicts') and not jl.get('floating'),
          {t: [j['type'] for j in jl['joints']].count(t) for t in sorted({j['type'] for j in jl['joints']})})
    drives = rA[i:i + len(DRIVE)]
    i += len(DRIVE) + 1
    check('full crank turn driven by O_A1: every 30 deg step moved, nothing held',
          all(d.get('moved') and not d.get('held') and not d.get('stopped_by_loop') for d in drives), f'{len(drives)} steps')
    T = {}
    for (lab, o, p), x in zip(allpts, rA[i:i + len(allpts)]):
        assert len(x['points']) == N, (lab, len(x['points']))
        T[lab] = x['points']
    i += len(allpts)
    errs = {1: 0.0, -1: 0.0}
    for lab, o, p, leg, n_ in traces:
        for sgn in (1, -1):
            for k, pt in enumerate(T[lab]):
                q = g.leg_pts(leg, fb.pose(math.radians(sgn * theta(k))))[n_]
                errs[sgn] = max(errs[sgn], math.hypot(pt[0] - q[0], pt[1] - q[1]))
    sgn = min(errs, key=errs.get)
    check(f'{len(traces)} joint traces (J1, B, P of 4 legs) match fourbar9.py (<= 0.01 mm)', errs[sgn] <= 0.01,
          f"{errs[sgn]:.5f} mm (crank turns {'CCW' if sgn > 0 else 'CW'} for +O_A1)")
    for f in (1, 2):
        ang = [math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) for a, b in zip(T[f'jaw{f}_0'], T[f'jaw{f}_1'])]
        check(f'jaw {f} keeps its orientation over the full turn (<= 0.02 deg)', max(ang) - min(ang) <= 0.02, f'{max(ang) - min(ang):.4f} deg')
    rig = max(math.dist(a, b) for f in (1, 2) for a, b in zip(T[f'pad{f}_face'], T[f'pad{f}_face_viajaw']))
    check('pads ride rigidly on their jaws: a pad face point traced through the pad == through the jaw (<= 0.0001 mm)', rig <= 1e-4, f'{rig:.6f} mm')
    gap_v9 = [abs(a[1] - b[1]) - g.JAW_W for a, b in zip(T['jaw1_0'], T['jaw2_0'])]
    gap_pad = [abs(a[1] - b[1]) for a, b in zip(T['pad1_face'], T['pad2_face'])]
    gap_sb = [abs(a[1] - b[1]) for a, b in zip(T['jaw1_setback'], T['jaw2_setback'])]
    check('PADDED clamp gap (TPU face to TPU face) 10.00 +- 0.05 and open 17.25 +- 0.05 over the full turn (= v9b: user "keep the gap")',
          abs(min(gap_pad) - g.CLAMP_GAP) <= 0.05 and abs(max(gap_pad) - 17.25) <= 0.05,
          f'{min(gap_pad):.3f} .. {max(gap_pad):.3f} mm')
    dmax = max(abs(a - b) for a, b in zip(gap_pad, gap_v9))
    check('padded gap == the v9b jaw-face gap at every one of the 121 crank angles (<= 0.01 mm)', dmax <= 0.01, f'max diff {dmax:.5f} mm')
    check(f'PETG around the pads set back: setback-face gap = padded gap + 2 x {P.SETBACK} (TPU proud {P.SETBACK} per side) (<= 0.01)',
          max(abs(a - b - 2 * P.SETBACK) for a, b in zip(gap_sb, gap_pad)) <= 0.01, f'{min(gap_sb):.3f} .. {max(gap_sb):.3f} mm')
    clamp = [k for k, gp in enumerate(gap_pad) if gp <= min(gap_pad) + 0.4]
    xs = [T['pad1_face'][k][0] for k in clamp]
    check('pull stroke while clamped on the pads (gap within +0.4) >= 10.5 mm', max(xs) - min(xs) >= 10.5, f'{max(xs) - min(xs):.1f} mm (v9b 10.6)')
    agg = {}
    for (occs, against, lab), x in zip(chunked, rA[i:i + len(chunked)]):
        a = agg.setdefault(lab, {'stop': None, 'mg': [], 'n': 0})
        a['stop'] = a['stop'] or x.get('stopped_by')
        a['n'] += len(against)
        a['mg'] += [(vv['mm'], kk, vv.get('to')) for kk, vv in (x.get('min_gap') or {}).items()]
    i += len(chunked)
    for lab, a in agg.items():
        mg = sorted(a['mg'])
        check(f'{lab} ({a["n"]} occurrences incl. housing, servo, the other jaw + pad, parked pads): no contact over a full turn, '
              f'closest >= {MIN_GAP} mm', a['stop'] is None and bool(mg) and mg[0][0] >= MIN_GAP,
              f'{mg[0][0]:.3f} mm ({mg[0][1]} to {mg[0][2]})' if mg else a['stop'])
    pc = rA[i:i + 2 * len(small_angles)][1::2]
    i += 2 * len(small_angles)
    ov = [(o['a'], o['b'], o.get('volume_mm3', o.get('volume'))) for x in pc for o in x.get('overlaps', [])]
    bad = [o for o in ov if o[2] is None or o[2] > 0.001]
    unchecked = [(u['a'], u['b']) for x in pc for u in (x.get('unchecked') or [])]
    unchecked_bad = [u for u in unchecked if not ('pin-press-head' in u[0] + u[1] and 'coupler' in u[0] + u[1])]
    check(f'{len(small)} pins / shafts vs all parts (new jaws and pads included) at {len(small_angles)} crank angles: no overlap; '
          'only pin-in-coupler pairs may be unchecked',
          len(pc) == len(small_angles) and all(x.get('pairs_checked', 0) > 0 for x in pc) and not bad and not unchecked_bad,
          f"{min(x.get('pairs_checked', 0) for x in pc)}+ pairs per angle, {len(bad)} overlaps" + (f' e.g. {bad[0]}' if bad else '')
          + f"; unchecked pin-in-coupler {len(unchecked) - len(unchecked_bad)}, other {len(unchecked_bad)}")
    i += 1
    cl = rA[i]
    dd = sorted(nb['distance_mm'] for near in (cl.get('nearest') or {}).values() for nb in near)
    check(f'at mid-clamp (crank {CLAMP_THETA:g}) pad 1 to pad 2 / jaw 2: no overlap, closest = clamp gap 10.0 (+- 0.05)',
          not cl.get('overlaps') and bool(dd) and abs(dd[0] - g.CLAMP_GAP) <= 0.05, f'{dd[0]:.3f} mm' if dd else 'no result')

    # ------------------------------------------------------------------ B: static
    cB = []
    old = {1: 'GRIP-0197_jaw-four-bar-so101_F1', 2: 'GRIP-0197_jaw-four-bar-so101_F1 (2)'}   # body names of the 2 inserted STEP copies
    dy = P.PA[2][1] - P.PA[1][1]
    cB.append({"command": "file.insert_step", "params": {"path": OLD_STEP, "name": "v9b_jaw_1"}})
    cB.append({"command": "file.insert_step", "params": {"path": OLD_STEP, "name": "v9b_jaw_2"}})
    cB.append({"command": "occurrence.move", "params": {"occurrence": "v9b_jaw_2:1", "move_grounded": True,
                                                        "matrix": [[1, 0, 0, 0], [0, 1, 0, round(dy, 6)], [0, 0, 1, 0]]}})
    i_ins = 0
    boxes = {}
    for f in (1, 2):
        yc = P.PA[f][1]
        y0, y1 = yc - 5, yc + 5
        zb = (13.0, 23.0)
        cut = P.SB0 - 0.05
        boxes[f] = {
            'pad': ((cut, y0, zb[0]), (85.0, y1, zb[1])),
            'low': ((5.0, y0, zb[0]), (cut, y1, 21.3)),
            'topA': ((5.0, y0, 21.3), (P.LABEL_S - 4, y1, zb[1])),
            'topB': ((P.LABEL_S + 4, y0, 21.3), (cut, y1, zb[1])),
            'label': ((P.LABEL_S - 4, y0, 21.3), (P.LABEL_S + 4, y1, zb[1])),
        }
        for k, (lo, hi) in boxes[f].items():
            cB.append(box_cmd(f'bx_{k}_{f}', lo, hi))
    cB.append({"command": "inspect.measure", "params": {"names_only": True}})
    i_names = len(cB) - 1
    # copies: each design seated in both jaws (from the parked K1 instances; F2 seat = 180 deg about z through the
    # pad centre on the clamp line, the pad being symmetric about its s mid-plane)
    seat = {}
    for surf in ('ribs', 'lattice', 'dimples'):
        src = nm(pad[1]) if surf == G.MOUNTED else nm(parked[(surf, 'K1')])
        dx0, dy0 = (0.0, 0.0) if surf == G.MOUNTED else (G.PARK_DX['K1'], G.PARK_DY[surf])
        for f in (1, 2):
            if f == 1:
                m = [[1, 0, 0, -dx0], [0, 1, 0, -dy0], [0, 0, 1, 0]]
            else:
                cx, cy = P.PAD_SC, g.YC
                # p' = -(p - d) + 2c  (undo the park shift d, then turn 180 deg about c)
                m = [[-1, 0, 0, round(dx0 + 2 * cx, 6)], [0, -1, 0, round(dy0 + 2 * cy, 6)], [0, 0, 1, 0]]
            nmc = f'seat_{surf}_F{f}'
            cB.append({"command": "solid.move", "params": {"bodies": [src], "matrix": m, "copy": True, "body_name": nmc, "name": nmc}})
            seat[(surf, f)] = nmc
    lifts = {}
    for f in (1, 2):
        for dz in LIFT:
            nmc = f'lift_F{f}_{dz:g}'.replace('.', 'p')
            cB.append({"command": "solid.move", "params": {"bodies": [nm(pad[f])], "translate": [0, 0, dz], "copy": True,
                                                           "body_name": nmc, "name": nmc}})
            lifts[(f, dz)] = nmc
    allv = [nm(jaw[f]) for f in (1, 2)] + [nm(pad[f]) for f in (1, 2)] + [nm(x) for x in parked.values()] + list(old.values()) + list(seat.values())
    cB.append({"command": "inspect.center_of_mass", "params": {"bodies": allv}})
    i_com = len(cB) - 1
    q = {}

    def inter(key, bodies, against, budget=600):
        cB.append({"command": "inspect.interference", "params": {"bodies": bodies, "against": against, "budget_s": budget}})
        q[key] = len(cB) - 1
    for f in (1, 2):
        for k in boxes[f]:
            inter(('box', f, k), [nm(jaw[f]), old[f]], [f'bx_{k}_{f}'])
        inter(('new_in_old', f), [nm(jaw[f])], [old[f]])
        for surf in ('ribs', 'lattice', 'dimples'):
            inter(('seat_jaw', surf, f), [seat[(surf, f)]], [nm(jaw[f])])
            inter(('seat_env', surf, f), [seat[(surf, f)]], [old[f]])
            cB.append({"command": "inspect.clearance", "params": {"bodies": [seat[(surf, f)]], "against": [nm(jaw[f])], "nearest": 1}})
            q[('seat_cl', surf, f)] = len(cB) - 1
        inter(('same', f), [seat[('ribs', f)]], [nm(pad[f])])
    rest_bodies = None   # filled after the names call: every model body but the pad, its copies and the boxes / old jaws
    rB0 = run_script(cB[:i_names + 1], 'B_names', sc)
    allnames = [b for b in (rB0[i_names].get('bodies') or rB0[i_names].get('names') or [])]
    allnames = [b if isinstance(b, str) else b.get('name') for b in allnames]
    model = [b for b in allnames if not b.startswith(('bx_', 'v9b_jaw', 'GRIP-0197'))]
    assert len(model) >= 30, (len(model), allnames[:10])
    for f in (1, 2):
        others = [b for b in model if b != nm(pad[f])]
        for dz in LIFT:
            inter(('lift', f, dz), [lifts[(f, dz)]], others)
    rB = run_script(cB, 'B_static', sc)
    vol = {b['body']: b['volume'] for b in rB[i_com]['bodies']}
    for f in (1, 2):
        V = {k: (ov_vol(rB[q[('box', f, k)]], nm(jaw[f]), f'bx_{k}_{f}'), ov_vol(rB[q[('box', f, k)]], old[f], f'bx_{k}_{f}')) for k in boxes[f]}
        outside = max(abs(V[k][0] - V[k][1]) for k in ('low', 'topA', 'topB'))
        nin = ov_vol(rB[q[('new_in_old', f)]])
        pk, sb, dm = P.jaw_removed_volume()
        cutv = V['pad'][1] - V['pad'][0]
        lab = V['label'][1] - V['label'][0]
        check(f'jaw GRIP-034{f} vs v9b GRIP-0197 (STEP export, finger {f}): nothing added (new inside old: overlap = new volume), '
              'nothing removed outside the pad zone (s >= SB0) and the label (pin A hole, pin B slot, counterbores, outline unchanged) (<= 0.005 mm3; '
              f'nothing added: <= {TOL_FX} mm3, 0.0001 mm coordinate rounding)',
              abs(nin - vol[nm(jaw[f])]) <= TOL_FX and outside <= 0.005,
              f'new {vol[nm(jaw[f])]:.3f}, overlap {nin:.3f}; outside zones differ by {outside:.4f} mm3')
        check(f'jaw {f}: the pad-zone cut = padsv10 pocket {pk:.2f} + setback {sb:.2f} + 2 dimples {dm:.2f} (within 0.3 %); label 0.5 ... 6 mm3',
              abs(cutv - (pk + sb + dm)) <= 0.003 * (pk + sb + dm) and 0.5 <= lab <= 6.0,
              f'cut {cutv:.3f} vs {pk + sb + dm:.3f} mm3; label "{f}" {lab:.3f} mm3; jaw {vol[old[f]] - vol[nm(jaw[f])]:.2f} mm3 lighter')
        for surf in ('ribs', 'lattice', 'dimples'):
            s_ = seat[(surf, f)]
            vj = ov_vol(rB[q[('seat_jaw', surf, f)]])
            ve = ov_vol(rB[q[('seat_env', surf, f)]])
            un = (rB[q[('seat_jaw', surf, f)]].get('unchecked') or []) + (rB[q[('seat_env', surf, f)]].get('unchecked') or [])
            cl = rB[q[('seat_cl', surf, f)]]
            dd = sorted(nb['distance_mm'] for near in (cl.get('nearest') or {}).values() for nb in near)
            check(f'{surf} pad ({parts.register()[G.NEW["pad_" + surf]]["Name"]}) seated in jaw {f}: no overlap with the jaw, inside the v9b '
                  f'jaw envelope (overlap with GRIP-0197 = pad volume), seat gap 0.08 ... 0.12 (drawn SEAT / FIT 0.1); volume = padsv10',
                  vj <= 1e-4 and abs(ve - vol[s_]) <= 0.005 and not un and bool(dd) and 0.08 <= dd[0] <= 0.12
                  and abs(vol[s_] - P.pad_volume(surf)) <= 0.002 * P.pad_volume(surf),
                  f'overlap jaw {vj:.4f}, in envelope {ve:.3f} / {vol[s_]:.3f} mm3, gap {dd[0]:.3f} mm, volume {vol[s_]:.2f} vs {P.pad_volume(surf):.2f}' if dd else 'no clearance result')
        same = ov_vol(rB[q[('same', f)]])
        check(f'finger-1 and finger-2 pads are one part: the ribs pad copy moved to seat {f} coincides with the mounted pad (overlap = volume)',
              abs(same - vol[nm(pad[f])]) <= TOL_FX, f'{same:.3f} / {vol[nm(pad[f])]:.3f} mm3 (tolerance {TOL_FX}: 0.0001 mm coordinate rounding)')
        bad, worst, free_at = [], 0.0, None
        for dz in LIFT:
            x = rB[q[('lift', f, dz)]]
            pr = pairs(x)
            for a, b, vv, bb in pr:
                other = b if a == lifts[(f, dz)] else a
                if other != nm(jaw[f]) or vv > 2 * BUMP_V + 0.01 or dz >= BUMP_CLEAR + 0.05:
                    bad.append((dz, other, round(vv, 4)))
                worst = max(worst, vv)
            if x.get('unchecked'):
                bad.append((dz, 'unchecked', len(x['unchecked'])))
            if pr:
                free_at = None
            elif free_at is None:
                free_at = dz                       # first lift from which no later lift touches anything
        check(f'pad {f} slides out along +z (lifted {LIFT[0]:g} ... {LIFT[-1]:g} mm, {len(LIFT)} steps, against all {len(model) - 1} model bodies): '
              f'touches only its jaw, only with the 2 snap bumps (<= 2 x {BUMP_V:.3f} mm3), free once the bumps pass the jaw top ({BUMP_CLEAR:.2f})',
              not bad and worst > 0.05 and free_at is not None and free_at <= BUMP_CLEAR + 0.6,
              f'snap: bumps overlap the pocket floor by up to {worst:.3f} mm3 while sliding (the click), free from {free_at} mm'
              + (f'; bad {bad[:3]}' if bad else ''))

    # ------------------------------------------------------------------ without SolidCraft
    import audit
    orient = json.load(open(os.path.join(ROOT, G.VDIR, 'print_orient.json')))
    isl = {}
    for p in sorted(G.NEW.values()):
        stl = os.path.join(ROOT, G.VDIR, 'exports', parts.export(p, g.REV(p), 'stl'))
        islands, slender = audit.geometry(stl, orient[p])
        isl[p] = (islands, slender)
    check('islands in each part\'s print direction (print_orient.json: jaws on their back face, pads grip face down): none; '
          'no slender feature', all(not a and not b for a, b in isl.values()), {p: (len(a), len(b)) for p, (a, b) in isl.items()})
    w = P.walls()
    check('PETG walls left by the pocket (padsv10 polygons) >= 1.35 (3 perimeters): behind the floor, behind the dimples, flank to the '
          'pin-B counterbore, flank to the tip round, dimple rims to ledge / top', min(w[k] for k in w if k != 'ledge') >= 1.35,
          {k: round(x, 2) for k, x in w.items() if k != 'ledge'})
    check('PETG pocket ledge >= 0.9 (2 perimeters, own limit: the thin lip above the pad, not a load wall)',
          w['ledge'] >= 0.9 - 1e-9, round(w['ledge'], 2))
    tm = P.tpu_minima()
    fails = [(s, nme, round(val, 3), lim) for s, lst in tm.items() for nme, val, lim in lst if val < lim - 1e-9]
    check('TPU 90A feature minimums (wall/rib >= 0.84, gap/pit >= 0.9, feature >= 0.4, backing >= 1.0) for every surface',
          not fails, {s: {nme: round(val, 2) for nme, val, lim in lst} for s, lst in tm.items()} if not fails else fails)
    r = P.report()
    st = r['strength']['loads']['pad tip end (s X1)']
    fos = r['strength']['s_allow'] / (st['v10'][0] * P.F_DESIGN)
    check(f'jaw strength at the design clamp force {P.F_DESIGN:g} N on the pad tip end (s {P.X1:g}): bending FOS >= 2 '
          f'(PETG XY bending {r["strength"]["s_allow"]:g} MPa, beam on pin A + pin B slot)', fos >= 2.0,
          f'FOS {fos:.2f}; weakest section s {st["v10"][1]:.1f} (pocket root); force limit at FOS 2: v10 {st["Fmax_v10"]:.1f} N, '
          f'v9b {st["Fmax_v9b"]:.1f} N (its pin-B slot); stall-limited force on an RJ45: {r["force"]["F_stall"]}')
    for p in sorted(G.NEW.values()):
        stl = os.path.join(ROOT, G.VDIR, 'exports', parts.export(p, g.REV(p), 'stl'))
        for ext in ('step', '3mf'):
            assert os.path.exists(stl[:-3] + ext), stl[:-3] + ext
    body_of = {p: next(nm(occ(k, i)) for k, i in g.COMPS if g.PN[k] == p) for p in G.NEW.values()}
    ev = {p: (stl_volume(os.path.join(ROOT, G.VDIR, 'exports', parts.export(p, g.REV(p), 'stl'))), vol.get(body_of[p])) for p in G.NEW.values()}
    check('exports: STL + STEP + 3MF per new part; STL volume = model body volume (within 0.5 %)',
          all(b is not None and abs(a - b) <= 0.005 * b for a, b in ev.values()), {p: (round(a, 2), round(b, 2)) for p, (a, b) in ev.items()})

    w_ = max(len(n_) for n_, _, _ in res)
    lines = [f'== v10 TPU pads {G.ASSY}'] + [f"{'PASS' if ok else 'FAIL'}  {n_:<{w_}}  {val}" for n_, ok, val in res]
    lines.append(f'{sum(ok for _, ok, _ in res)}/{len(res)} PASS')
    txt = '\n'.join(lines) + '\n'
    print(txt)
    with open(os.path.join(ROOT, out + '.verify.log'), 'w') as fh:
        fh.write(txt)
    return all(ok for _, ok, _ in res)


if __name__ == '__main__':
    fb.check()
    P.check()
    sys.exit(0 if main() else 1)
