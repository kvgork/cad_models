"""Check the v5c thumb kit (GRIP-9029) in SolidCraft.   python3 articulated_finger/tools/verify_v5c.py

Builds v5c from gen_v5c.py (the build writes the exports), runs a generated check script on the .sc (written to
.agent-state/v5c/, not the repo) and writes cad/GRIP-9029_assy-thumb-manual.verify.log. The finger checks are
verify_v5.py's for v5b (same parts, same joints, same analytic model gen_v5.M_B), plus the v5c parts:
  - the shared parts are v5b X2's own files: every shared STL byte-identical to v5b's export (STEP equal apart from
    its header);
  - no feature errors; joints solve; each pose joint alone == model; hand shafts == inverse / forward model;
  - stops by first contact (MCP, SWAY exact at the pads, CRANK, also flexed); drive past the limits;
  - 16 poses through the inverse model: printed parts (frame, base, knobs included) without overlap, none unchecked,
    closest >= GAP; the brake shoes overlap their drums by the drawn squeeze (lens volume);
  - base: seats 0.1 on the brick's +Y face; stays in the palm frame's y >= 13.6 / z >= -15 half spaces (the H2 / H3
    palm and riser are on the other side); palm-face insert holes at the concept's palm (x, z) and the three brick
    inserts: a D3.9 probe in each hole reads 0.05 all round and nothing else; M3 x 30 screws (shank D3, head D5.5
    drawn 0.05 off the counterbore floor) through the frame into the base inserts: free (head 0.05, shank >= 0.2);
  - knobs: 0.5 off the frame back (the axial-play stop), slide on from behind (tools/insertion.py, free path);
  - every export: STL volume == body volume; pins pushed in from outside at their build step (tools/insertion.py).
"""
import hashlib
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
import fingerv5 as m5  # noqa: E402
import gen_v5 as v5  # noqa: E402
import verify_v5 as V  # noqa: E402  (installs the pin recorders on gen_v5's pin helpers)
import gen_v5c as gc  # noqa: E402
import thumbv5 as tm  # noqa: E402
import insertion  # noqa: E402  (verify_v5 put tools/ on the path)

ROOT = f.ROOT
SCR = os.path.join(ROOT, '.agent-state', 'v5c')
V5B = 'articulated_finger/v5b_differential-manual'
GAP, IN, IN_S, SW_D, J4 = V.GAP, V.IN, V.IN_S, V.SW_D, V.J4
V.PART_STEP['base'] = 5          # build plan: the base is screwed to the frame at step 5 (before the shafts)
cli = V.cli


def knob_pieces():
    """Each knob slides onto its square from behind (toward -X) at build step 7: its section as rings (material
    outside the square's half diagonal / the drum bore) from its front to its back face."""
    out = []
    for i in range(3):
        sv = v5.M.S[i]
        ax = (sv['y'], v5.ZM + sv['z'])
        x0, x1, xb = gc.knob_x(i)
        nm = f"{'lever_curl' if i == 2 else 'lever'}:V{i}"
        if xb is None:
            out.append(insertion.Pin(f'{nm} knob', 'x', ax, x0, x1, gc.KNOB_D / 2, None, None, 1, r_in=v5.SQ_HOLE / math.sqrt(2)))
        else:
            out.append(insertion.Pin(f'{nm} sleeve', 'x', ax, x0, xb, gc.CKNOB_D / 2, None, None, 1, r_in=v5.CURL_HUB['bore'] / 2))
            out.append(insertion.Pin(f'{nm} knob', 'x', ax, xb, x1, gc.CKNOB_D / 2, None, None, 1, r_in=v5.SQ_HOLE / math.sqrt(2)))
    return out


def knob_check(A):
    keys = ['frame', 'base'] + list(v5.DRIVE)
    meshes = {k_: insertion.load(os.path.join(ROOT, A.vdir, 'exports', f.parts.export(A.pn[k_], A.rev(A.pn[k_]), 'stl'))) for k_ in keys}
    return [(pc, not insertion.blocked(pc, meshes, 1), insertion.blocked(pc, meshes, 1)) for pc in knob_pieces()]


def probes():
    """(name, diameter, p0, p1, against-key, expected gap) reference cylinders for the holes, local frame."""
    Ti = np.linalg.inv(gc.T_pose())
    out = []
    for k, (x, z) in enumerate(gc.SCREWS):
        y_cb = -v5.HW + gc.CBORE[1]                         # counterbore floor
        out.append((f'probe_screw_{k}', 3.0, (x, y_cb, z), (x, y_cb + gc.SCREW_L, z), 'both', 0.2))
        out.append((f'probe_head_{k}', 5.5, (x, y_cb - 0.05 - 3.0, z), (x, y_cb - 0.05, z), 'frame', 0.05))
        out.append((f'probe_brick_insert_{k}', 3.9, (x, gc.BRICK_FACE_Y, z), (x, gc.BRICK_FACE_Y + gc.B_INSERT[1] - 0.1, z), 'base', 0.05))
    for k, (x, z) in enumerate(gc.MOUNT_HOLES):
        p0 = (Ti @ np.array([x, gc.PALM_FACE_Y, z, 1.0]))[:3]
        p1 = (Ti @ np.array([x, gc.PALM_FACE_Y + gc.INSERT[1] - 0.1, z, 1.0]))[:3]
        out.append((f'probe_palm_insert_{k}', 3.9, tuple(p0), tuple(p1), 'base', 0.05))
    return out


def probe_cmds(fr, bs):
    cm = [{"command": "component.activate", "params": {"component": 0}}]
    names = []
    for n, d, p0, p1, _, _ in probes():
        a = np.subtract(p1, p0)
        h = float(np.linalg.norm(a))
        cm.append({"command": "solid.cylinder", "params": {"diameter": f"{d} mm", "height": f"{round(h, 4)} mm",
                                                           "base": [round(float(v), 6) for v in p0], "axis": [round(float(v), 9) for v in a / h],
                                                           "operation": "new", "body_name": n, "name": n}})
        names.append(n)
    cm += [{"command": "inspect.clearance", "params": {"bodies": names, "against": [fr, bs], "nearest": 3}},
           {"command": "inspect.interference", "params": {"bodies": names, "against": [fr, bs]}}]
    return cm, names


def palm_interface(A):
    """Base STL in the palm frame: stays at palm y >= PALM_FACE_Y and z >= PALM_Z[0]; its palm face (triangles on
    y = PALM_FACE_Y) and where it lies."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import plates
    t = plates.read_stl(os.path.join(ROOT, A.vdir, 'exports', f.parts.export('GRIP-0242', A.rev('GRIP-0242'), 'stl'))).astype(float)
    Tm = gc.T_pose()
    q = t @ Tm[:3, :3].T + Tm[:3, 3]
    on = np.all(np.abs(q[:, :, 1] - gc.PALM_FACE_Y) < 2e-3, axis=1)
    area = float(0.5 * np.linalg.norm(np.cross(q[on, 1] - q[on, 0], q[on, 2] - q[on, 0]), axis=1).sum())
    face = q[on].reshape(-1, 3)
    return dict(ymin=float(q[:, :, 1].min()), zmin=float(q[:, :, 2].min()), xmax=float(q[:, :, 0].max()),
                face_area=area, face_x=(float(face[:, 0].min()), float(face[:, 0].max())), face_z=(float(face[:, 2].min()), float(face[:, 2].max())))


def step_body(p):
    return [ln for ln in open(p, errors='replace') if not ln.startswith(('FILE_NAME', 'FILE_DESCRIPTION')) and "FILE_NAME" not in ln]


def main():
    V.PINS.clear()
    A, info = gc.build()
    M = gc.model()
    V.M = M
    js = A.write()
    sc = os.path.join(ROOT, js[:-5] + '.sc')
    os.makedirs(SCR, exist_ok=True)
    script = os.path.join(SCR, 'GRIP-9029_assy-thumb-manual.verify.json')
    cli('run', js, '--save', sc, check=True, stdout=subprocess.DEVNULL)
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    names = [b['name'] for b in ev['bodies']]
    printed = [n for n in names if not n.startswith('SJ-')]
    occ_all = [f"{n}:1" for n in printed]
    inputs, lims, horns, hlim, L = info['inputs'], info['input_limits'], info['horns'], info['horn_limits'], info['limits']
    kmin, kmax = v5.CRANK_STOP
    k90 = M.k_of_pip(90.0)
    drive = lambda j, a: {"command": "joint.drive", "params": {"joint": j, "value": round(a, 4)}}  # noqa: E731
    lim_j = lambda j, lo, hi: {"command": "joint.limits", "params": {"joint": j, "min": round(lo, 4), "max": round(hi, 4)}}  # noqa: E731
    clr_j = lambda j: {"command": "joint.limits", "params": {"joint": j}}  # noqa: E731
    jl = {"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}
    cm, idx = [{"command": "joint.list", "params": {}}], {}
    cur = [0.0, 0.0, 0.0]

    def go(i, v):
        out = [lim_j(inputs[k], cur[k], cur[k]) for k in range(3) if k != i]
        out += [lim_j(inputs[i], *lims[i]), drive(inputs[i], v)]
        cur[i] = v
        return out

    def goto(target):
        out = []
        for i, v in M.path(tuple(cur), tuple(target)):
            out += go(i, v)
        return out
    fr, bs = A.cname('frame', 'G'), A.cname('base', 'B')
    knobs = [A.cname('lever', 'V0'), A.cname('lever', 'V1'), A.cname('lever_curl', 'V2')]
    # find_limits leaves out the three brake pairs (frame / hand shaft): the shoes are drawn 0.4 into the drums, and with
    # them the MCP sweep ran out of work budget at 61 deg (first runs 2026-12-12). The brake is checked by its lens volume.
    occ = occ_all
    excl_brake = [[f"{fr}:1", f"{A.cname(d, 'S')}:1"] for d in v5.DRIVE]
    # 0) straight pose: base seat, knob gaps to the frame back, probes in the holes
    cm += [{"command": "inspect.clearance", "params": {"bodies": [bs], "against": [fr], "nearest": 2}}]
    idx['seat'] = len(cm) - 1
    cm += [{"command": "inspect.clearance", "params": {"bodies": knobs, "against": [fr], "nearest": 1}}]
    idx['knobgap'] = len(cm) - 1
    # 1) each pose joint alone
    sweeps = {0: [-20.0, -10.0, 10.0, 20.0], 1: [90.0 * k / 6 for k in range(1, 7)], 2: [k90 * k / 6 for k in range(1, 7)]}
    for i, vals_ in sweeps.items():
        cm += goto((0.0, 0.0, 0.0))
        for v in vals_:
            cm += go(i, v) + [jl]
            idx[('sw', i, v)] = (len(cm) - 1, tuple(cur))
    # 2) clearance poses, inside the stops (as verify_v5 b)
    r1 = lambda v: round(v, 1)                                 # noqa: E731
    sm = lambda m: r1(min(M.sway_max(m), v5.SWAY_STOP[1] - IN_S))  # noqa: E731
    mf = v5.MCP_STOP[1] - IN
    corners = [(0.0, 0.0, 0.0)] + [(sg * sm(m), m, p) for m in (0.0, mf) for p in (0.0, 90.0) for sg in (-1, 1)]
    corners += [(0.0, 45.0, 45.0), (-sm(45.0), 45.0, 45.0), (sm(45.0), 45.0, 45.0)]
    corners += [(sg * sm(m), m, 90.0) for m in (M.SWAY_FULL_TO, 45.0) for sg in (-1, 1)]
    brake = [(fr, A.cname(d, 'S')) for d in v5.DRIVE]
    shafts = [b for _, b in brake]
    rest = [n for n in printed if n not in shafts]
    for cn in corners:
        cm += goto(M.inverse(*cn)) + [jl]
        idx[('cn', cn)] = len(cm) - 1
        cm += [{"command": "inspect.clearance", "params": {"bodies": rest, "nearest": 2}},
               {"command": "inspect.clearance", "params": {"bodies": shafts, "against": [n for n in rest if n != fr], "nearest": 2}},
               {"command": "inspect.interference", "params": {"bodies": rest}},
               {"command": "inspect.interference", "params": {"bodies": shafts, "against": rest}}]
    cm += goto((0.0, 0.0, 0.0))
    # 3) each input alone
    hsteps = []
    for st in [(0.0, 45.0, k90 / 2), (10.0, 20.0, k90 / 4)]:
        cm += goto(st)
        b0 = M.horns(*st)
        cm += [lim_j(inputs[k], *lims[k]) for k in range(3)]
        for i in range(3):
            for d in (-6.0, 6.0):
                cm += [lim_j(horns[k], b0[k], b0[k]) for k in range(3) if k != i]
                cm += [lim_j(horns[i], *hlim[i]), drive(horns[i], b0[i] + d), jl]
                b = list(b0)
                b[i] += d
                hsteps.append((len(cm) - 1, st, tuple(b)))
            cm += [drive(horns[i], b0[i])]
        cm += [lim_j(horns[k], *hlim[k]) for k in range(3)]
    # 4) stops
    foll = ("PIP", "DIP") + tuple(horns)
    set_f = [lim_j("PIP", *L['PIP']), lim_j("DIP", *L['DIP'])] + [lim_j(horns[k], *hlim[k]) for k in range(3)]
    finds = [('MCP', (0.0, 0.0, 0.0), 1), ('SWAY', (0.0, 0.0, 0.0), 0), ('CRANK', (0.0, 0.0, 0.0), 2),
             ('CRANK', (0.0, 90.0 - IN, 0.0), 2), ('SWAY', (0.0, 45.0, k90 / 2), 0), ('SWAY', (0.0, 90.0 - IN, 0.0), 0),
             ('SWAY', (0.0, 90.0 - IN, k90), 0), ('MCP', (0.0, 0.0, k90), 1)]
    for j, st, i in finds:
        cm += goto(M.inverse(st[0], st[1], 0.0)[:2] + (st[2],))
        cm += [lim_j(inputs[k], cur[k], cur[k]) for k in range(3) if k != i] + [lim_j(inputs[i], *lims[i])] + [clr_j(q) for q in foll]
        cm.append({"command": "joint.find_limits", "params": {"joint": j, "refine": 0.05, "step": 1.0, "occurrences": occ,
                                                                         "exclude_pairs": excl_brake}})
        idx[('find', j, st)] = len(cm) - 1
        cm += set_f
    cm += goto((0.0, 0.0, 0.0)) + [lim_j(inputs[k], cur[k], cur[k]) for k in (1, 2)]
    cm += [lim_j("SWAY", v5.SWAY_STOP[0] - 2.0, v5.SWAY_STOP[1] + 2.0)]
    fk_fr = [A.cname('fork', 'U'), fr]
    sway_x = []
    for sg in (-1, 1):
        for d in (-SW_D, SW_D):
            cm += [drive("SWAY", sg * (v5.SWAY_STOP[1] + d)), jl, {"command": "inspect.interference", "params": {"bodies": fk_fr}}]
            sway_x.append((len(cm) - 1, sg, d))
    cm += [drive("SWAY", 0.0), lim_j("SWAY", *lims[0])]
    # 5) drive past the limits
    past = []
    for i, (lo, hi) in enumerate(lims):
        cm += goto((0.0, 0.0, 0.0))
        for v in (lo - 10.0, hi + 10.0):
            cm += go(i, v) + [jl]
            cur[i] = min(max(v, lo), hi)
            past.append((len(cm) - 1, i, v))
    cm += goto((0.0, 0.0, 0.0)) + [lim_j(inputs[k], *lims[k]) for k in range(3)]
    # 6) probes (last: they add bodies)
    pc, pnames = probe_cmds(fr, bs)
    cm += pc
    idx['probe'] = len(cm) - 2
    with open(script, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    with tempfile.TemporaryDirectory() as td:
        rf = os.path.join(td, 'r.json')
        pr = cli('run', os.path.relpath(script, ROOT), '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
        assert pr.returncode == 0, (pr.stdout[-1500:], pr.stderr[-1500:])
        r = json.load(open(rf))
        json.dump(r, open(os.path.join(SCR, 'verify_results.json'), 'w'))
    assert len(r) == len(cm), (len(r), len(cm))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))

    vals = lambda x: {j['name']: j['values'][0]['value'] for j in x['joints'] if j.get('values')}  # noqa: E731
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not f.sweep_noop(t)]
    noop = [t['name'] for t in ev['timeline'] if f.sweep_noop(t)]
    check('no feature errors / warnings', not bad, bad or f'none; {len(noop)} sweep steps cut nothing (v3 slots, by design)')
    # shared parts == v5b's files
    same, diff, stepd = [], [], []
    for pn in sorted(set(A.pn[k] for k, _ in A.comps)):
        if pn in gc.PN_C.values():
            continue
        a = os.path.join(ROOT, A.vdir, 'exports', f.parts.export(pn, A.rev(pn), 'stl'))
        b = os.path.join(ROOT, V5B, 'exports', f.parts.export(pn, A.rev(pn), 'stl'))
        (same if os.path.exists(b) and open(a, 'rb').read() == open(b, 'rb').read() else diff).append(pn)
        sa, sb = a[:-4] + '.step', b[:-4] + '.step'
        if not (os.path.exists(sb) and step_body(sa) == step_body(sb)):
            stepd.append(pn)
    check('shared parts are v5b X2\'s own files: every shared STL byte-identical to the v5b export, STEP equal apart from its header',
          len(same) == 23 and not diff and not stepd, f"{len(same)} same; differ {diff}; step differ {stepd}")
    j0 = r[0]
    types = [j['type'] for j in j0['joints']]
    check("joints solve: no conflicts, nothing floating; no servo", not j0.get('conflicts') and not j0.get('floating') and len(printed) == len(names),
          {t: types.count(t) for t in sorted(set(types))} | {'printed bodies': len(printed)})
    for i, sv in sweeps.items():
        err, worst, moved = 0.0, None, set()
        for v in sv:
            k, st = idx[('sw', i, v)]
            got = vals(r[k])
            moved.add(round(got[inputs[i]], 1))
            ok_in = abs(got[inputs[i]] - v) < 0.05
            for j, w in zip(J4, M.forward(*st)):
                e = abs(got[j] - w) if ok_in else 99.0
                if e > err:
                    err, worst = e, (round(v, 1), j, round(got[j], 2), round(w, 2))
            last = got
        check(f'{inputs[i]} driven {sv[0]:.1f} .. {sv[-1]:.1f} ({len(sv)} steps), the other two locked: it moved, '
              'sway / MCP / PIP / DIP == model (<= 0.5 deg)', len(moved) == len(sv) and err <= 0.5,
              f"max err {err:.3f} {worst}; end: " + ' '.join(f"{j} {last[j]:.1f}" for j in J4))
    err, worst, n = 0.0, None, 0
    for key_, kst in idx.items():
        if not (isinstance(key_, tuple) and key_[0] == 'sw'):
            continue
        k, st = kst
        got, want = vals(r[k]), M.horns(*st)
        n += 1
        for j, w in zip(horns, want):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (tuple(round(q, 1) for q in st), j, round(got[j], 2), round(w, 2))
    for cn in corners:
        got, want = vals(r[idx[('cn', cn)]]), M.horns(*M.inverse(*cn))
        n += 1
        for j, w in zip(horns, want):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (cn, j, round(got[j], 2), round(w, 2))
    check(f'hand shaft angles at {n} driven poses == inverse model (<= 0.5 deg)', n == 16 + len(corners) and err <= 0.5, f"max err {err:.3f} {worst}")
    err, worst, moved = 0.0, None, 0.0
    for k, st, b in hsteps:
        got, want = vals(r[k]), M.pose(b, guess=st)
        moved = max(moved, max(abs(got[j] - w0) for j, w0 in zip(inputs, st)))
        for j, w in zip(inputs, want):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (tuple(round(q, 1) for q in b), j, round(got[j], 2), round(w, 2))
    check(f'each hand shaft driven alone ({len(hsteps)} steps of 6 deg, the other two locked): the finger moved, '
          'sway / MCP / crank == forward model (<= 0.5 deg)', len(hsteps) == 12 and moved > 2.0 and err <= 0.5,
          f"max err {err:.3f} {worst}; largest move {moved:.1f}")
    short = lambda q: (tuple(sorted(n_.split('_')[1] for n_ in (q.get('a', '?_?'), q.get('b', '?_?')))) if isinstance(q, dict) else q)  # noqa: E731
    fd = {}
    for j, st, i in finds:
        x = r[idx[('find', j, st)]]['values'][0]
        fd[(j, st)] = (x['min'], x['max'], short(x.get('min_by')), short(x.get('max_by')))
    z3 = (0.0, 0.0, 0.0)
    fk, px, fr_, lg = (f.parts.name(A.pn[q]) for q in ('fork', 'proximal', 'frame', 'pin_lug'))
    lo, hi, a_, b_ = fd[('MCP', z3)]
    check(f'MCP range to first contact == {v5.MCP_STOP} (<= 0.3 deg; brake shoe / shaft pairs left out of find_limits), stopped by proximal heels on fork | lug pins on fork lips',
          lo is not None and hi is not None and abs(lo - v5.MCP_STOP[0]) <= 0.3 and abs(hi - v5.MCP_STOP[1]) <= 0.3
          and a_ == tuple(sorted((fk, px))) and b_ == tuple(sorted((fk, lg))),
          f"{lo} .. {hi}; stops {a_} | {b_}; curled (PIP 90): {fd[('MCP', (0.0, 0.0, k90))]}")
    lo, hi, a_, b_ = fd[('SWAY', z3)]
    sx = [(sg, d, round(vals(r[k - 1])['SWAY'], 2), round(sum(q['volume_mm3'] for q in r[k]['interferences']), 3), len(r[k]['unchecked'])) for k, sg, d in sway_x]
    ok_x = len(sx) == 4 and all(u == 0 and abs(a - sg * (v5.SWAY_STOP[1] + d)) < 0.02 and ((vol_ == 0) if d < 0 else (vol_ > 0)) for sg, d, a, vol_, u in sx)
    check(f'SWAY stop == {v5.SWAY_STOP}: nothing else touches first (find_limits: fork on frame, within its 0.11 mm mesh tolerance = '
          f'+1.5 deg), and the fork is free of the frame {SW_D} deg inside both stops and overlaps its pad {SW_D} deg past them (exact)',
          lo is not None and hi is not None and -1.5 <= lo - v5.SWAY_STOP[0] <= 0.3 and -0.3 <= hi - v5.SWAY_STOP[1] <= 1.5
          and a_ == b_ == tuple(sorted((fk, fr_))) and ok_x,
          f"find_limits {lo:.2f} .. {hi:.2f}; stops {a_} | {b_}; (side, offset, angle, overlap mm3, unchecked): {sx}")
    lo, hi, a_, b_ = fd[('CRANK', z3)]
    lo9, hi9, a9, b9 = fd[('CRANK', (0.0, 90.0 - IN, 0.0))]
    fing = {f.parts.name(A.pn[q]) for q in ('proximal', 'middle', 'distal', 'link2', 'pin_cheek', 'pin_tongue', 'link_dorsal')}
    okc = lo is not None and hi is not None and abs(lo - kmin) <= 0.3 and abs(hi - kmax) <= 0.3 and set(a_) <= fing and set(b_) <= fing
    check(f'CRANK range to first contact == CRANK_STOP {v5.CRANK_STOP} (<= 0.3 deg) by the finger\'s own stops, also at MCP {90 - IN}',
          okc and lo9 is not None and hi9 is not None and abs(lo9 - kmin) <= 0.3 and abs(hi9 - kmax) <= 0.3,
          f"{lo} .. {hi} = PIP {M.pip_of_k(max(lo or 0, M._pk[0][0])):.1f} .. {M.pip_of_k(min(hi or 0, M._pk[-1][0])):.1f}; stops {a_} | {b_}; "
          f"at MCP {90 - IN}: {lo9} .. {hi9} {a9} | {b9}")
    env = []
    for st in [(0.0, 45.0, k90 / 2), (0.0, 90.0 - IN, 0.0), (0.0, 90.0 - IN, k90)]:
        lo, hi, a_, b_ = fd[('SWAY', st)]
        env.append((st[1], round(M.pip_of_k(st[2])), lo, hi, a_, b_, round(M.sway_max(st[1]), 1)))
    check('sway free when flexed (first contact) >= the sway envelope of the model (MCP 45 / PIP 45, MCP 90, MCP 90 / PIP 90)',
          all(e[2] is not None and e[3] is not None and -e[2] >= e[6] - 0.05 and e[3] >= e[6] - 0.05 for e in env),
          '; '.join(f"MCP {e[0]:.1f} PIP {e[1]}: {e[2]} .. {e[3]} (envelope +-{e[6]}) {e[4]} | {e[5]}" for e in env))
    got = [(inputs[i], v, round(vals(r[k])[inputs[i]], 2)) for k, i, v in past]
    check('a drive 10 deg past each limit stops at the limit',
          all(abs(g_ - min(max(v, lims[inputs.index(j)][0]), lims[inputs.index(j)][1])) < 0.05 for j, v, g_ in got), got)
    err, worst, fails, closest, nun, bvol, near_new = 0.0, None, [], None, 0, [], {}
    newb = [fr, bs] + knobs
    for cn in corners:
        k = idx[('cn', cn)]
        got = vals(r[k])
        for j, w in zip(J4, (cn[0], cn[1], cn[2], m5.dip_of_pip(cn[2]))):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (cn, j, round(got[j], 2), round(w, 2))
        xs_, xis = [r[k + 1], r[k + 2]], [r[k + 3]]
        xb = r[k + 4]
        pairs = {tuple(sorted((q['a'], q['b']))): q['volume_mm3'] for q in xb['interferences']}
        want_p = {tuple(sorted(p)) for p in brake}
        bvol.append([round(pairs.get(p, 0.0), 2) for p in sorted(want_p)])
        if set(pairs) != want_p or xb['unchecked'] or xb.get('budget_exceeded'):
            fails.append((cn, 'shaft interference', sorted(set(pairs) ^ want_p)[:4], len(xb['unchecked'])))
        ok_i = all(not xi['interferences'] and not xi['unchecked'] and not xi.get('budget_exceeded') for xi in xis)
        near = sorted((d['distance_mm'], a, d['body']) for x in xs_ for a, lst in x['nearest'].items() for d in lst)
        for d_, a_, b_ in near:
            for nb in newb:
                if nb in (a_, b_):
                    other = b_ if a_ == nb else a_
                    if other in (fr, bs) and nb in (fr, bs):
                        continue
                    if nb not in near_new or d_ < near_new[nb][0]:
                        near_new[nb] = (round(d_, 3), other, cn)
        nun += sum(len(x['unchecked']) for x in xs_ + xis)
        low = [q for q in near if q[0] < GAP]
        mouth = ok_i and all(any(t in a + b for t in ('pin-',)) for _, a, b in low)
        rest_ = [q for q in near if q[0] >= GAP or not mouth]
        if rest_ and (closest is None or rest_[0][0] < closest[0]):
            closest = (round(rest_[0][0], 3), rest_[0][1], rest_[0][2], cn)
        if not (ok_i and all(not x['overlaps'] and not x['unchecked'] and not x.get('truncated') for x in xs_) and (mouth or not low)):
            fails.append((cn, [(q['a'], q['b']) for x in xs_ for q in x['overlaps']][:5], [(q['a'], q['b'], round(q['volume_mm3'], 2)) for xi in xis for q in xi['interferences']][:5],
                          [(u['a'], u['b']) for x in xs_ for u in x['unchecked']][:3],
                          [(round(d, 3), a, b) for d, a, b in low if 'pin-' not in a + b][:5]))
    check(f'{len(corners)} poses ({IN} deg inside the MCP stops, {IN_S} inside the sway stops; sway +-{sm(0.0)} up to MCP {M.SWAY_FULL_TO:.0f}, +-{sm(45.0)} at 45, '
          f'+-{sm(mf)} at {mf}) reached by the inverse model: sway / MCP / PIP / DIP == wanted (<= 0.5 deg)', err <= 0.5, f"max err {err:.3f} {worst}")
    check(f'printed parts (frame, base, knobs included) at those {len(corners)} poses: no overlap (clearance + exact interference), {nun} unchecked, closest >= {GAP} '
          '(pin mouths by interference); brake shoe / shaft pairs left out: checked below',
          not fails and nun == 0, f"closest {closest}; nearest to the v5c parts {near_new}; fails {fails}")
    q = v5.BRAKE
    want_v = V.lens_area(v5.DRUM_D / 2, q['nose_r'], v5.DRUM_D / 2 - q['squeeze'] + q['nose_r']) * (v5.XB - v5.XFB)
    flat = [v for row in bvol for v in row]
    check(f"brake: each shoe overlaps its shaft by the drawn {q['squeeze']} mm squeeze at all {len(corners)} poses "
          f"(lens x length = {want_v:.2f} mm3, +-15 %): the leaf bends by that much in the print",
          len(flat) == 3 * len(corners) and all(abs(v - want_v) <= 0.15 * want_v for v in flat), f"{min(flat):.2f} .. {max(flat):.2f} mm3")
    # base
    st = r[idx['seat']]
    sn = sorted((round(d['distance_mm'], 3), d['body']) for a, lst in st['nearest'].items() for d in lst)
    check('base seat: base to the brick\'s +Y face reads its drawn 0.1 (+-0.02), no overlap (the screws pull it on)',
          sn and abs(sn[0][0] - 0.1) <= 0.02 and not st['overlaps'] and not st['unchecked'], sn)
    pi = palm_interface(A)
    rx, rz = (gc.PALM_X0, gc.PALM_X1), gc.PALM_Z
    check(f'palm interface (hand frame thumbv5.POSE): the base stays at palm y >= {gc.PALM_FACE_Y} and z >= {rz[0]} (the H2 / H3 palm side face '
          f'and riser lie beyond), its palm face is the plane y {gc.PALM_FACE_Y} inside x {rx}, z {rz}',
          pi['ymin'] >= gc.PALM_FACE_Y - 2e-3 and pi['zmin'] >= rz[0] - 2e-3 and pi['face_area'] > 300
          and pi['face_x'][0] >= rx[0] - 2e-3 and pi['face_x'][1] <= rx[1] + 2e-3 and pi['face_z'][0] >= rz[0] - 2e-3 and pi['face_z'][1] <= rz[1] + 2e-3,
          {k: (round(v, 3) if isinstance(v, float) else tuple(round(u, 2) for u in v)) for k, v in pi.items()})
    x, xi = r[idx['probe']], r[idx['probe'] + 1]
    pr = {n: sorted((round(d['distance_mm'], 3), d['body']) for d in x['nearest'].get(n, [])) for n in pnames}
    bad_p = []
    for n, d, p0, p1, against, gap in probes():
        rows = pr[n]
        tgt = {'frame': [fr], 'base': [bs], 'both': [fr, bs]}[against]
        if not rows or not all(b in tgt for _, b in rows[:1]) or abs(rows[0][0] - gap) > 0.02 and not (against == 'both' and rows[0][0] >= gap - 0.02):
            bad_p.append((n, rows))
    ovl = [(q_['a'], q_['b'], round(q_['volume_mm3'], 3)) for q_ in xi['interferences']]
    check(f"holes: D3.9 probes in the 3 brick inserts and the 2 palm inserts (at the concept's palm (x, z) {list(gc.MOUNT_HOLES)}) read 0.05; "
          f"M3 x {gc.SCREW_L:.0f} screws through the frame: head 0.05 off the counterbore floor, shank >= 0.2 from frame and base; no overlap, none unchecked",
          not bad_p and not ovl and not x['unchecked'] and not xi['unchecked'] and len(pr) == 11,
          f"bad {bad_p}; overlaps {ovl}; " + '; '.join(f"{n[6:]} {rows[:2]}" for n, rows in pr.items()))
    kg = r[idx['knobgap']]
    kn = {a: round(min(d['distance_mm'] for d in lst), 3) for a, lst in kg['nearest'].items()}
    check('knobs: each 0.5 off the frame back (+-0.02; the stop that holds its shaft\'s axial play to -0.5 / +0.1)',
          len(kn) == 3 and all(abs(v - 0.5) <= 0.02 for v in kn.values()), kn)
    vol = {b['name']: b['volume_mm3'] for b in ev['bodies']}
    worst_e, n_e = (0.0, None), 0
    for pn in sorted(set(A.pn[k] for k, _ in A.comps)):
        comp = next(A.cname(k_, i_) for k_, i_ in A.comps if A.pn[k_] == pn)
        p = os.path.join(ROOT, A.vdir, 'exports', f.parts.export(pn, A.rev(pn), 'stl'))
        if os.path.exists(p):
            n_e += 1
            e = abs(V.stl_volume(p) / vol[comp] - 1)
            if e > worst_e[0]:
                worst_e = (e, pn)
    npn = len(set(A.pn[k] for k, _ in A.comps))
    check(f'{npn} exported STLs: volume == body volume (<= 0.5 %)', n_e == npn and worst_e[0] <= 0.005,
          f"{n_e} files, worst {worst_e[0] * 100:.3f} % {worst_e[1]}")
    ins = V.insertion_check(A)
    bad_i = [(p.name, sd, h[:2]) for p, ok, sd, h in ins if not ok]
    check(f'{len(ins)} pin pieces (shanks + heads) can be pushed in from outside along their axis: swept path free in the parts already there at its build '
          f'step (tools/insertion.py, straight pose; M1 at PIP 40; base present from step 5)', not bad_i, bad_i or f"{len(ins)} free")
    lv = knob_check(A)
    bad_l = [(p.name, h[:2]) for p, ok, h in lv if not ok]
    check(f'{len(lv)} knob pieces (rings outside the square, curl sleeve outside the drum) slide on from behind (-X) at step 7: '
          'path free in the frame, base and the three shafts (tools/insertion.py, straight pose)', not bad_l, bad_l or f"{len(lv)} free")
    print(f'== v5c {A.assy}  {len(printed)} printed bodies')
    for n, ok, val in res:
        print(f"{'PASS' if ok else 'FAIL'}  {n}\n        {val}")
    with open(os.path.join(ROOT, js[:-5] + '.verify.log'), 'w') as fh:
        fh.write(f"# verify_v5c.py: {A.assy}, script sha {hashlib.sha256(open(os.path.join(ROOT, js), 'rb').read()).hexdigest()[:16]}\n")
        for n, ok, val in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {val}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS")
    return all(ok for _, ok, _ in res)


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
