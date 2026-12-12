"""Verify the v5m concept (v5b finger with metal hardware): builds concepts/v5_materials/cad/v5m_metal-hardware.sc and
checks it. Concept stage: no exports; the verify script and the insertion-check STLs go to SCRATCH, the log to cad/.

    python3 articulated_finger/tools/verify_v5m.py            build + all checks (~10 min, memory capped 12 G)
    python3 articulated_finger/tools/gen_v5m.py --pictures    docs/*.png (after a build)

Checks (each line of the log):
  - no feature errors / warnings (the v3 sweep-slot no-op cuts excepted, finger_common.sweep_noop);
  - joints solve, nothing floating; every purchased part counted from the script == the hardware list (README);
  - every inserted base part: body volume == its analytic volume (tools/gen_base_hardware.py, <= 0.5 %);
  - each input (sway / MCP / crank) driven alone, the others locked: the finger == fingerv5.Lane (<= 0.5 deg);
    hand shaft angles == inverse model; each hand shaft driven alone +-6 deg == forward model;
  - stops (joint.find_limits): MCP extension == MCP_STOP[0] by the proximal heels on the fork; flexion: v5m has NO
    printed stop at 90 (v5b's lip cannot stay, see gen_v5m.py): the finger is free to 90 over the sway envelope and the
    first contact past it is reported; SWAY == SWAY_STOP by fork on frame (exact pads +-SW_D); CRANK == CRANK_STOP
    by the finger's own stops, also at MCP 89.5; sway free when flexed >= the model's envelope; drives past limits stop;
  - 16 poses: angles as wanted; ALL bodies (printed + purchased): no overlap (exact interference) except the
    threaded stacks (screw in its tapped hole, rod in its sockets, PT screw in its pilot) and v5b's brake shoes,
    none unchecked; clearance: nothing closer than GAP but the designed seats (dowel fits, bushing on the shaft,
    parts of one hardware stack, a part on its holder);
  - threaded stacks by overlap volume: M2 screw in a Ø1.6 tapped hole = annulus(2.0, 1.6) x engagement, rod in its
    sockets = annulus(2.0, 1.8) x engagement (== the rod length check), PT screws = annulus(2.5, 1.9) x engagement;
    brake shoes as v5b;
  - dowel seats (straight): each dowel reads its drawn fit on each host (press 0.05, turn 0.01): the holes are cut;
  - ball-joint swing at every pose (analytic, fingerv5 positions): the rod's spin is free (ball ends), the two sockets of
    one rod keep the clocking they were screwed on with; the best spin keeps both ends <= SWING_MAX (UNVERIFIED);
  - every dowel can be pushed in along its axis at its build step (tools/insertion.py, straight pose, STLs from the .sc).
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
import gen_v5m as vm  # noqa: E402
sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import gen_base_hardware as hw  # noqa: E402
import insertion  # noqa: E402

ROOT = f.ROOT
M = vm.M
GAP = 0.04
IN, IN_S, SW_D = 0.5, 1.0, 0.25
K_SPLITS = (26.0, 46.0)        # later crank search starts (find_limits budget ~28 deg per side), each inside the previous clear part
J4 = ("SWAY", "MCP", "PIP", "DIP")
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=12G', '-p', 'MemoryHigh=10G', '-p', 'MemorySwapMax=0', '--']
SCRATCH = vm.SCRATCH
EXPECT = {'dowel_3x6': 4, 'dowel_3x10': 2, 'dowel_3x18': 1, 'dowel_3x4': 4, 'dowel_3x8': 1, 'dowel_2x8': 1,
          'ball_joint': 4, 'ball_joint_cut': 2, 'rod_k0': 1, 'rod_k1': 1, 'rod_curl': 1, 'nut_m2': 5, 'screw_m2x8': 5,
          'washer_m2': 2, 'bushing': 2, 'shaft_6x22': 1, 'pt_k25x8': 1, 'pt_k25x6': 3, 'washer_m25_l': 3}
INST = {'proximal': 'P', 'middle': 'M', 'distal': 'D', 'crank_n': 'C', 'crank_p': 'C', 'fork': 'U', 'frame': 'G', 'cap': 'U',
        'link_dorsal': 'L1', 'link2': 'L2', **{d: 'S' for d in v5.DRIVE}}
# dowel hosts: (press, turn) printed parts per dowel instance (v5's pin layout)
HOSTS = {'PIPp': ('middle', 'proximal'), 'PIPn': ('middle', 'proximal'), 'DIPp': ('distal', 'middle'), 'DIPn': ('distal', 'middle'),
         'M1': ('middle', 'link_dorsal'), 'D1': ('distal', 'link2'), 'P1': ('proximal', 'link2'), 'Q': ('proximal', 'crank_p'), 'Qn': ('proximal', 'crank_n'),
         'B': ('crank_n', 'link_dorsal'), 'E': ('crank_n', None), 'n': ('fork', 'proximal'), 'p': ('fork', 'proximal')}
# build plan order (v5b's README; the dowels go in where v5b's printed pins went)
PART_STEP = {'crank_p': 1, 'crank_n': 1, 'link_dorsal': 1, 'proximal': 2, 'middle': 3, 'distal': 4.5, 'link2': 4.5, 'fork': 8,
             'drive_k0': 6, 'drive_k1': 6, 'drive_curl': 6}
PIN_STEP = {'pin_eb': 1, 'pin_q': 2, 'pin_stub:PIP': 3, 'pin_tongue:M1': 3, 'pin_tongue:D1': 4, 'pin_stub:DIP': 4.5,
            'pin_cheek': 4.5, 'pin_flex': 9}
INS_ORDER = {'pin_tongue:D1': {'only': ('distal', 'link2')}, 'pin_tongue:M1': {'only': ('proximal',), 'pip': vm.M1_ACCESS_PIP}}


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def ann(d0, d1):
    return math.pi / 4 * (d0 * d0 - d1 * d1)


def lens_area(r1, r2, d):
    a = r1 * r1 * math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1)) + r2 * r2 * math.acos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2))
    return a - 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))


def hname(A, key):
    return A.cname(key, INST[key])


# ---------------------------------------------------------------- ball joint swing (analytic)
def _u(v):
    n = math.sqrt(sum(a * a for a in v))
    return tuple(a / n for a in v)


def _perp(s, d):
    k = sum(a * b for a, b in zip(s, d))
    return _u(tuple(a - k * b for a, b in zip(s, d)))


def _rot(v, axis, t):
    """v rotated by t about the unit axis (Rodrigues)."""
    c, s = math.cos(t), math.sin(t)
    k = sum(a * b for a, b in zip(axis, v))
    cr = (axis[1] * v[2] - axis[2] * v[1], axis[2] * v[0] - axis[0] * v[2], axis[0] * v[1] - axis[1] * v[0])
    return tuple(v[i] * c + cr[i] * s + axis[i] * k * (1 - c) for i in range(3))


def joint_ends(pose):
    """Per rod: (ball centre a, stud axis a, ball centre b, stud axis b), world model coords, at (sway, MCP, crank k)."""
    sway, mcp, k = pose
    b = M.horns(sway, mcp, k)
    W = lambda p: m5._rs(m5._rf(p, math.radians(mcp)), math.radians(sway))     # noqa: E731  proximal frame -> world
    out = []
    for i in range(3):
        K = M.horn_pin(i, b[i])
        if i < 2:
            out.append((K, (-1.0, 0.0, 0.0), M.target(i, sway, mcp, k), W(vm.lug_axis(i))))
        else:
            out.append((K, (-1.0, 0.0, 0.0), M.target(2, sway, mcp, k), W((0.0, 1.0, 0.0))))
    return out


def swings(pose, clock):
    """Best rod spin per rod: (max swing of its two ends, swing a, swing b) in deg. clock[i] = angle about the rod from
    socket a's normal to socket b's (fixed when screwed on)."""
    res = []
    for i, (pa, sa, pb, sb) in enumerate(joint_ends(pose)):
        d = _u(tuple(q - p for p, q in zip(pa, pb)))
        n0 = _perp(sa, d)
        best = None
        for j in range(720):
            t = math.radians(j * 0.5)
            na = _rot(n0, d, t)
            nb = _rot(na, d, clock[i])
            wa = math.degrees(math.acos(min(1.0, abs(sum(x * y for x, y in zip(na, sa))))))
            wb = math.degrees(math.acos(min(1.0, abs(sum(x * y for x, y in zip(nb, sb))))))
            if best is None or max(wa, wb) < best[0]:
                best = (max(wa, wb), wa, wb)
        res.append(best)
    return res


def clocking():
    """As built (straight pose): each socket's normal = its stud axis made square to the rod (gen_v5m.rod_stack)."""
    out = []
    for pa, sa, pb, sb in joint_ends((0.0, 0.0, 0.0)):
        d = _u(tuple(q - p for p, q in zip(pa, pb)))
        na, nb = _perp(sa, d), _perp(sb, d)
        cr = (na[1] * nb[2] - na[2] * nb[1], na[2] * nb[0] - na[0] * nb[2], na[0] * nb[1] - na[1] * nb[0])
        out.append(math.atan2(sum(a * b for a, b in zip(cr, d)), sum(a * b for a, b in zip(na, nb))))
    return out


# ---------------------------------------------------------------- pose driving (as verify_v5)
def poser(info):
    inputs, lims = info['inputs'], info['input_limits']
    drive = lambda j, a: {"command": "joint.drive", "params": {"joint": j, "value": round(a, 4)}}  # noqa: E731
    lim_j = lambda j, lo, hi: {"command": "joint.limits", "params": {"joint": j, "min": round(lo, 4), "max": round(hi, 4)}}  # noqa: E731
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
    return go, goto, cur, drive, lim_j


def pose_cmds(pose, info=None):
    """Commands that drive the built design to (sway, MCP, PIP) through the inverse model (pictures)."""
    if info is None:
        info = dict(inputs=("SWAY", "MCP", "CRANK"), input_limits=((-20.0, 20.0), v5.MCP_STOP, v5.CRANK_STOP))
    _, goto, _, _, _ = poser(info)
    return goto(M.inverse(*pose))


def main():
    os.makedirs(SCRATCH, exist_ok=True)
    A, info = vm.build()
    js = A.write()
    sc = os.path.join(ROOT, js[:-5] + '.sc')
    script = os.path.join(SCRATCH, 'v5m.verify.json')
    src = json.load(open(os.path.join(ROOT, js)))
    pr = cli('run', js, '--save', sc, capture_output=True, text=True)
    assert pr.returncode == 0, pr.stderr[-2000:]
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    names = [b['name'] for b in ev['bodies']]
    vol = {b['name']: b['volume_mm3'] for b in ev['bodies']}
    H = {h['comp']: h for h in vm.HWLIST}
    bought = [n for n in names if n in H]
    printed = [n for n in names if n not in H]
    inputs, lims, horns, hlim, L = info['inputs'], info['input_limits'], info['horns'], info['horn_limits'], info['limits']
    kmin, kmax = v5.CRANK_STOP
    k90 = M.k_of_pip(90.0)
    go, goto, cur, drive, lim_j = poser(info)
    clr_j = lambda j: {"command": "joint.limits", "params": {"joint": j}}  # noqa: E731
    jl = {"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}

    # threaded stacks (pose independent) and their expected overlap per mm of engagement
    def holder_body(h):
        hd = h['holder']
        if isinstance(hd, tuple):
            return A.cname(*hd)
        return hname(A, hd) if hd in INST else hd
    stack = []                                  # (a, b, mm2 per mm engagement, what)
    for h in vm.HWLIST:
        if h['role'] == 'screw':
            stack.append((h['comp'], holder_body(h), ann(2.0, vm.TAP_M2), 'M2 screw in tapped hole'))
        elif h['role'] == 'ptscrew':
            stack.append((h['comp'], holder_body(h), ann(2.5, vm.PT_PILOT), 'PT 2.5 screw in pilot'))
        elif h['role'] == 'socket':
            stack.append((h['holder'], h['comp'], ann(2.0, hw.BJ['thread_d']), 'M2 rod in socket'))
    brake = [(A.cname('frame', 'G'), A.cname(d, 'S')) for d in v5.DRIVE]
    excl = [[a, b] for a, b, _, _ in stack] + [list(p) for p in brake]
    group = {h['comp']: h.get('group') for h in vm.HWLIST}
    # find_limits (mesh, coarse gap tolerance) on 66 bodies runs out of budget, and the horn cluster (hand shafts + the
    # horn-end sockets, nuts and K studs, ~0.05 apart at the sway ends) gives false first contacts there: the stop
    # searches leave out the parts that only turn about their own axis (levers, lever screws, bushings, shaft, clamp)
    # and the pairs inside the horn cluster; those pairs are checked by exact interference at the 16 poses below and by
    # the relief scan grids (gen_v5m.scan_reliefs, README)
    shafts_s = [A.cname(d, 'S') for d in v5.DRIVE]
    horn_set = set(shafts_s) | {h['comp'] for h in vm.HWLIST if (h.get('group') or '').startswith('stud_K')
                                 or (h['role'] in ('socket', 'nut') and h['comp'].endswith('a'))}
    spin = {n for n in names if (group.get(n) or '').startswith('lever_') or (n in H and H[n]['role'] in ('bushing', 'shaft', 'ptscrew'))}
    spin |= {A.cname('lever', f'V{i}') for i in range(3)} | {A.cname('cap', 'U')}
    occ_f = [f"{n}:1" for n in names if n not in spin]
    # the crank searches: the finger side only (the frame, hand shafts, horn cluster and knuckle rods do not move with
    # the crank), else find_limits runs out of budget at ~30 deg
    occ_c = [f"{n}:1" for n in names if n not in spin and n not in horn_set and n != A.cname('frame', 'G')
             and group.get(n) not in ('rod_0', 'rod_1') and not (group.get(n) or '').startswith('stud_K')]
    hs = sorted(horn_set)
    excl_f = excl + [[a, b] for k_, a in enumerate(hs) for b in hs[k_ + 1:]]

    def seat_ok(a, b):
        """A pair allowed closer than GAP: a designed seat or a touching hardware stack."""
        ha, hb = H.get(a), H.get(b)
        if not ha and not hb:
            return False
        if ha and hb and group.get(a) and group.get(a) == group.get(b):
            return True
        for x, y in ((a, b), (b, a)):
            h = H.get(x)
            if not h:
                continue
            if h['role'] == 'dowel':
                inst = x.rsplit('_', 1)[1]
                hs = [hname(A, k) for k in HOSTS[inst] if k] + ([A.cname('crank_p', 'C')] if inst in ('Q', 'B', 'E') else [])
                if y in hs or (inst == 'E' and y.endswith('_ball_E')):
                    return True
            if h['role'] == 'bushing' and y.startswith(hw.fname('shaft_6x22')):
                return True
            if h['holder'] is not None and y == holder_body(h):
                return True
            if h['role'] in ('socket', 'nut') and y == h['holder']:
                return True
        return False

    cm = [{"command": "joint.list", "params": {}},
          {"command": "inspect.interference", "params": {}},
          {"command": "inspect.clearance", "params": {"bodies": [n for n in bought if H[n]['role'] in ('dowel', 'ball')],
                                                       "against": printed, "nearest": 4}}]
    idx = {}
    # 1) each pose joint alone
    sweeps = {0: [-20.0, -10.0, 10.0, 20.0], 1: [90.0 * k / 6 for k in range(1, 7)], 2: [k90 * k / 6 for k in range(1, 7)]}
    for i, vals_ in sweeps.items():
        cm += goto((0.0, 0.0, 0.0))
        for v in vals_:
            cm += go(i, v) + [jl]
            idx[('sw', i, v)] = (len(cm) - 1, tuple(cur))
    # 2) clearance poses
    r1 = lambda v: round(v, 1)                                 # noqa: E731
    sm = lambda m: r1(min(M.sway_max(m), v5.SWAY_STOP[1] - IN_S))  # noqa: E731
    mf = v5.MCP_STOP[1] - IN
    corners = [(0.0, 0.0, 0.0)] + [(sg * sm(m), m, p) for m in (0.0, mf) for p in (0.0, 90.0) for sg in (-1, 1)]
    corners += [(0.0, 45.0, 45.0), (-sm(45.0), 45.0, 45.0), (sm(45.0), 45.0, 45.0)]
    corners += [(sg * sm(m), m, 90.0) for m in (M.SWAY_FULL_TO, 45.0) for sg in (-1, 1)]
    shafts = [b for _, b in brake]
    for cn in corners:
        cm += goto(M.inverse(*cn)) + [jl]
        idx[('cn', cn)] = len(cm) - 1
        cm += [{"command": "inspect.clearance", "params": {"nearest": 2}},
               {"command": "inspect.interference", "params": {"exclude_pairs": excl}},
               {"command": "inspect.interference", "params": {"bodies": shafts, "against": [brake[0][0]]}}]
    cm += goto((0.0, 0.0, 0.0))
    # 3) each hand shaft alone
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
    # 4) stops: range to first contact
    foll = ("PIP", "DIP") + tuple(horns)
    set_f = [lim_j("PIP", *L['PIP']), lim_j("DIP", *L['DIP'])] + [lim_j(horns[k], *hlim[k]) for k in range(3)]
    sm90 = sm(mf)
    finds = [('MCP', (0.0, 0.0, 0.0), 1), ('SWAY', (0.0, 0.0, 0.0), 0), ('CRANK', (0.0, 0.0, 0.0), 2),
             ('CRANK', (0.0, mf, 0.0), 2), ('SWAY', (0.0, 45.0, k90 / 2), 0), ('SWAY', (0.0, mf, 0.0), 0),
             ('SWAY', (0.0, mf, k90), 0), ('MCP', (0.0, 0.0, k90), 1),
             ('MCP', (-sm90, mf, 0.0), 1), ('MCP', (0.0, mf, 0.0), 1), ('MCP', (sm90, mf, 0.0), 1),
             *[('CRANK', (0.0, m_, k_), 2) for k_ in K_SPLITS for m_ in (0.0, mf)]]
    for j, st, i in finds:
        cm += goto(M.inverse(st[0], st[1], 0.0)[:2] + (st[2],))
        cm += [lim_j(inputs[k], cur[k], cur[k]) for k in range(3) if k != i] + [lim_j(inputs[i], *lims[i])] + [clr_j(q) for q in foll]
        cm.append({"command": "joint.find_limits", "params": {"joint": j, "refine": 0.05, "step": 1.0, "occurrences": occ_c if j == 'CRANK' else occ_f,
                                                               "exclude_pairs": excl_f}})
        idx[('find', j, st)] = len(cm) - 1
        cm += set_f
    cm += goto((0.0, 0.0, 0.0)) + [lim_j(inputs[k], cur[k], cur[k]) for k in (1, 2)]
    cm += [lim_j("SWAY", v5.SWAY_STOP[0] - 2.0, v5.SWAY_STOP[1] + 2.0)]
    fk_fr = [A.cname('fork', 'U'), A.cname('frame', 'G')]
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
    # straight-pose STLs of the printed parts for the insertion check (scratch)
    stl = {}
    for k_ in PART_STEP:
        b = hname(A, k_)
        stl[k_] = os.path.join(SCRATCH, f'{b}.stl')
        cm.append({"command": "file.export_stl", "params": {"path": stl[k_], "bodies": [b]}})
    with open(script, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    with tempfile.TemporaryDirectory() as td:
        rf = os.path.join(td, 'r.json')
        pr = cli('run', script, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
        assert pr.returncode == 0, (pr.stdout[-1500:], pr.stderr[-1500:])
        r = json.load(open(rf))
        open(os.path.join(SCRATCH, 'v5m.verify.results.json'), 'w').write(json.dumps(r))
    assert len(r) == len(cm), (len(r), len(cm))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))

    vals = lambda x: {j['name']: j['values'][0]['value'] for j in x['joints'] if j.get('values')}  # noqa: E731
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not f.sweep_noop(t)]
    noop = [t['name'] for t in ev['timeline'] if f.sweep_noop(t)]
    check('no feature errors / warnings', not bad, bad or f'none; {len(noop)} sweep steps cut nothing (v3 slots, by design)')
    assert not any('export' in x['command'] for x in src)
    j0 = r[0]
    types = [j['type'] for j in j0['joints']]
    cnt = {}
    for x in src:
        if x['command'] == 'file.insert_step':
            p = x['params']['path']
            key = next(k for k in hw.SPECS for s_ in hw.subs(k) if p == hw.path(k, 'step', s_))
            if not p.endswith('_ball.step'):
                cnt[key] = cnt.get(key, 0) + 1
    nball = sum(1 for x in src if x['command'] == 'file.insert_step' and x['params']['path'].endswith('_ball.step'))
    pur = sum(1 for x in src if x['command'] == 'component.metadata.set' and x['params'].get('bom_type') == 'purchased')
    check('joints solve, nothing floating; purchased parts counted from the script == hardware list (README), one ball per socket, '
          'all bom_type purchased', not j0.get('conflicts') and not j0.get('floating') and cnt == EXPECT
          and nball == EXPECT['ball_joint'] + EXPECT['ball_joint_cut'] and pur == len(vm.HWLIST) == len(bought),
          {t: types.count(t) for t in sorted(set(types))} | {'printed bodies': len(printed), 'purchased components': pur,
                                                             'counted': cnt, 'balls': nball})
    worst = (0.0, None)
    for n in bought:
        h = H[n]
        _, av, _ = hw.script(h['key'])
        e = abs(vol[n] / av[hw.fname(h['key']) + h['sub']] - 1)
        if e > worst[0]:
            worst = (e, n)
    check(f'{len(bought)} inserted base parts: body volume == analytic volume of its base part (<= 0.5 %)', worst[0] <= 0.005,
          f'worst {worst[0] * 100:.3f} % {worst[1]}')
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
        if key_[0] == 'sw':
            k, st = kst
            got, want = vals(r[k]), M.horns(*st)
        elif key_[0] == 'cn':
            got, want = vals(r[kst]), M.horns(*M.inverse(*key_[1]))
        else:
            continue
        n += 1
        for j, w in zip(horns, want):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (key_, j, round(got[j], 2), round(w, 2))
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
    # ---- stops
    short = lambda q: tuple(sorted((q['a'][:-2], q['b'][:-2]))) if isinstance(q, dict) else q   # noqa: E731
    fd = {}
    for j, st, i in finds:
        x = r[idx[('find', j, st)]]['values'][0]
        fd[(j, st)] = (x['min'], x['max'], short(x.get('min_by')), short(x.get('max_by')))
    z3 = (0.0, 0.0, 0.0)
    fk, px, fr_ = hname(A, 'fork'), hname(A, 'proximal'), hname(A, 'frame')
    lo, hi, a_, b_ = fd[('MCP', z3)]
    check(f'MCP extension to first contact == {v5.MCP_STOP[0]} (<= 0.3 deg), stopped by the proximal heels on the fork',
          lo is not None and abs(lo - v5.MCP_STOP[0]) <= 0.3 and a_ == tuple(sorted((fk, px))),
          f"{lo} ({a_}); flexion from straight free to {hi} ({b_}); curled (PIP 90): {fd[('MCP', (0.0, 0.0, k90))]}")
    fl = [(st[0], fd[('MCP', st)][1], fd[('MCP', st)][3]) for st in ((-sm90, mf, 0.0), (0.0, mf, 0.0), (sm90, mf, 0.0))]
    check(f'MCP flexion: NO printed stop at {v5.MCP_STOP[1]} in v5m (v5b lip removed, README decision): free to {v5.MCP_STOP[1]} + 0.5 '
          f'at sway 0 / +-{sm90}; first contact past it (reported, not a designed stop)',
          all(h_ is not None and h_ >= v5.MCP_STOP[1] + 0.5 for _, h_, _ in fl),
          '; '.join(f"sway {s:+.1f}: {h_:.2f} {b}" for s, h_, b in fl))
    lo, hi, a_, b_ = fd[('SWAY', z3)]
    sx = [(sg, d, round(vals(r[k - 1])['SWAY'], 2), round(sum(q['volume_mm3'] for q in r[k]['interferences']), 3), len(r[k]['unchecked']))
          for k, sg, d in sway_x]
    ok_x = len(sx) == 4 and all(u == 0 and abs(a - sg * (v5.SWAY_STOP[1] + d)) < 0.02 and ((vol_ == 0) if d < 0 else (vol_ > 0)) for sg, d, a, vol_, u in sx)
    check(f'SWAY stop == {v5.SWAY_STOP}: nothing else touches first (find_limits: fork on frame, within its mesh tolerance = +1.5 deg), '
          f'and the fork is free of the frame {SW_D} deg inside both stops and overlaps its pad {SW_D} deg past them (exact)',
          lo is not None and hi is not None and -1.5 <= lo - v5.SWAY_STOP[0] <= 0.3 and -0.3 <= hi - v5.SWAY_STOP[1] <= 1.5
          and a_ == b_ == tuple(sorted((fk, fr_))) and ok_x,
          f"find_limits {lo:.2f} .. {hi:.2f}; stops {a_} | {b_}; (side, offset, angle, overlap mm3, unchecked): {sx}")
    # find_limits' work budget ends each side ~32 deg from its start: the crank range is searched in two overlapping
    # parts, from crank 0 (min side, and clear up to its budget end) and from each K_SPLITS start (max side)
    def crank_range(m_):
        l0, h, a0, b = fd[('CRANK', (0.0, m_, 0.0))]
        for k_ in K_SPLITS:                      # chain the parts while each reached the next start clear
            if h is None or h < k_ or b != 'budget':
                break
            _, h, _, b = fd[('CRANK', (0.0, m_, k_))]
        return (l0, h, a0, b)
    lo, hi, a_, b_ = crank_range(0.0)
    lo9, hi9, a9, b9 = crank_range(mf)
    fing = {hname(A, q) for q in ('proximal', 'middle', 'distal', 'link2', 'link_dorsal')} | \
        {n_ for n_ in bought if H[n_]['role'] == 'dowel' and n_.rsplit('_', 1)[1] in ('P1', 'M1', 'D1')}
    okc = lo is not None and hi is not None and abs(lo - kmin) <= 0.3 and abs(hi - kmax) <= 0.3 and set(a_) <= fing and set(b_) <= fing
    check(f'CRANK range to first contact == CRANK_STOP {v5.CRANK_STOP} (<= 0.3 deg) by the finger\'s own stops, also at MCP {mf}',
          okc and lo9 is not None and hi9 is not None and abs(lo9 - kmin) <= 0.3 and abs(hi9 - kmax) <= 0.3,
          f"{lo} .. {hi}; stops {a_} | {b_}; at MCP {mf}: {lo9} .. {hi9} {a9} | {b9}")
    env = []
    for st in [(0.0, 45.0, k90 / 2), (0.0, mf, 0.0), (0.0, mf, k90)]:
        lo, hi, a_, b_ = fd[('SWAY', st)]
        env.append((st[1], round(M.pip_of_k(st[2])), lo, hi, a_, b_, round(M.sway_max(st[1]), 1)))
    check('sway free when flexed (first contact) >= the sway envelope of the model (MCP 45 / PIP 45, MCP 89.5, MCP 89.5 / PIP 90)',
          all(e[2] is not None and e[3] is not None and -e[2] >= e[6] - 0.05 and e[3] >= e[6] - 0.05 for e in env),
          '; '.join(f"MCP {e[0]:.1f} PIP {e[1]}: {e[2]} .. {e[3]} (envelope +-{e[6]}) {e[4]} | {e[5]}" for e in env))
    got = [(inputs[i], v, round(vals(r[k])[inputs[i]], 2)) for k, i, v in past]
    check('a drive 10 deg past each limit stops at the limit',
          all(abs(g_ - min(max(v, lims[inputs.index(j)][0]), lims[inputs.index(j)][1])) < 0.05 for j, v, g_ in got), got)
    # ---- clearance poses
    err, worst, fails, closest, nun, bvol = 0.0, None, [], None, 0, []
    for cn in corners:
        k = idx[('cn', cn)]
        got = vals(r[k])
        for j, w in zip(J4, (cn[0], cn[1], cn[2], m5.dip_of_pip(cn[2]))):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (cn, j, round(got[j], 2), round(w, 2))
        xc, xi, xb = r[k + 1], r[k + 2], r[k + 3]
        pairs = {tuple(sorted((q['a'], q['b']))): q['volume_mm3'] for q in xb['interferences']}
        want_p = {tuple(sorted(p)) for p in brake}
        bvol.append([round(pairs.get(p, 0.0), 2) for p in sorted(want_p)])
        if set(pairs) != want_p or xb['unchecked']:
            fails.append((cn, 'brake pairs', sorted(set(pairs) ^ want_p)[:4]))
        nun += len(xc['unchecked']) + len(xi['unchecked'])
        ovl = [q for q in xc['overlaps'] if [q['a'], q['b']] not in excl and [q['b'], q['a']] not in excl]
        near = sorted((d['distance_mm'], a, d['body']) for a, lst in xc['nearest'].items() for d in lst)
        bset = {tuple(sorted(p)) for p in brake}      # brake shoes in their drums: checked by lens volume below
        low = [q for q in near if q[0] < GAP and not seat_ok(q[1], q[2]) and tuple(sorted(q[1:])) not in bset]
        rest_ = [q for q in near if not seat_ok(q[1], q[2]) and tuple(sorted(q[1:])) not in bset]
        if rest_ and (closest is None or rest_[0][0] < closest[0]):
            closest = (round(rest_[0][0], 3), rest_[0][1], rest_[0][2], cn)
        if xi['interferences'] or xi['unchecked'] or xc['unchecked'] or ovl or low or xi.get('budget_exceeded'):
            fails.append((cn, [(q['a'], q['b'], round(q['volume_mm3'], 3)) for q in xi['interferences']][:5],
                          [(q['a'], q['b']) for q in ovl][:4], [(round(d, 3), a, b) for d, a, b in low][:5],
                          len(xi['unchecked']) + len(xc['unchecked'])))
    check(f'{len(corners)} poses ({IN} deg inside the MCP range, {IN_S} inside the sway stops; sway +-{sm(0.0)} up to MCP {M.SWAY_FULL_TO:.0f}, '
          f'+-{sm(45.0)} at 45, +-{sm90} at {mf}) reached: sway / MCP / PIP / DIP == wanted (<= 0.5 deg)', err <= 0.5, f"max err {err:.3f} {worst}")
    check(f'all {len(names)} bodies (printed + purchased) at those {len(corners)} poses: no overlap (exact interference; threaded stacks and '
          f'brake shoes left out: checked below), {nun} unchecked, closest >= {GAP} but designed seats / stacks',
          not fails and nun == 0, f"closest {closest}; fails {fails}")
    q = v5.BRAKE
    want_v = lens_area(v5.DRUM_D / 2, q['nose_r'], v5.DRUM_D / 2 - q['squeeze'] + q['nose_r']) * (v5.XB - v5.XFB)
    flat = [v_ for row in bvol for v_ in row]
    check(f"brake (v5b): each shoe overlaps its shaft by the drawn {q['squeeze']} mm squeeze at all {len(corners)} poses "
          f"(lens x length = {want_v:.2f} mm3, +-15 %)", len(flat) == 3 * len(corners) and all(abs(v_ - want_v) <= 0.15 * want_v for v_ in flat),
          f"{min(flat):.2f} .. {max(flat):.2f} mm3")
    # threaded stacks by overlap volume (straight, full interference)
    full = {tuple(sorted((x['a'], x['b']))): x['volume_mm3'] for x in r[1]['interferences']}
    rows, ok_s = [], True
    for a, b, area, what in stack:
        v_ = full.get(tuple(sorted((a, b))), 0.0)
        e = v_ / area
        if what == 'M2 rod in socket':
            i_ = int(H[b]['group'].split('_')[1])
            want_e = info['rods'][i_]['e']
            ok = abs(e - want_e) <= 0.05 * want_e
        else:
            ok = 1.5 <= e <= (8.0 if 'M2' in what else 6.0)
        ok_s &= ok
        rows.append((a.replace(hw.pn_of('screw_m2x8') or 'LIB-XXXX', '')[:34], b[:24], round(e, 2), ok))
    extra = [p for p in full if not any(tuple(sorted((a, b))) == p for a, b, _, _ in stack) and p not in {tuple(sorted(x)) for x in brake}]
    check(f'{len(stack)} threaded stacks: overlap / thread annulus = engagement (M2 tapped Ø{vm.TAP_M2}: >= 1.5 mm; rods in sockets == '
          f'the drawn engagement +-5 %; PT 2.5 in Ø{vm.PT_PILOT} pilot: >= 1.5 mm); nothing else overlaps (straight)', ok_s and not extra,
          f"(part, host, engagement mm, ok): {rows}; other overlaps {extra[:5]}")
    # dowel seats: each dowel reads its fit on its hosts
    near = {}
    for a, lst in r[2]['nearest'].items():
        for d in lst:
            near[(a, d['body'])] = round(d['distance_mm'], 3)
    rows, ok_d = [], True
    for n_ in bought:
        h = H[n_]
        if h['role'] != 'dowel':
            continue
        inst = n_.rsplit('_', 1)[1]
        press, turn = HOSTS[inst]
        wp_ = 0.05 if inst != 'E' else (vm.PRESS2 - 2.0) / 2
        got_p = near.get((n_, hname(A, press)))
        ok = got_p is not None and abs(got_p - wp_) <= 0.006 if inst != 'P1' else got_p is not None and abs(got_p - 0.01) <= 0.006
        got_t = None
        if turn:
            got_t = near.get((n_, hname(A, turn)))
            ok = ok and got_t is not None and abs(got_t - (vm.TURN3 - 3.0) / 2) <= 0.006
        ok_d &= ok
        rows.append((inst, press, got_p, turn, got_t, ok))
    check(f'{len(vm.PINS)} dowel seats (straight): each dowel reads its drawn fit on its hosts: press {vm.PRESS3} -> 0.05, turn {vm.TURN3} -> 0.01, '
          f'E Ø2 press {vm.PRESS2} -> 0.05 (P1: press + turn in the proximal -> 0.01): the holes are cut', ok_d and len(rows) == len(vm.PINS), rows)
    # ball joint swing
    clock = clocking()
    poses = corners + [(0.0, m, p) for m in (0.0, 45.0, mf) for p in (0.0, 45.0, 90.0)]
    worst = (0.0, None)
    for cn in poses:
        st = M.inverse(*cn)[:2] + (M.k_of_pip(cn[2]),)
        for i, (w, wa, wb) in enumerate(swings(st, clock)):
            if w > worst[0]:
                worst = (w, (cn, ('rod K0-L0', 'rod K1-L1', 'rod K2-E')[i], round(wa, 1), round(wb, 1)))
    check(f'ball joint swing at {len(poses)} poses (analytic; rod spin free, sockets clocked as built): <= {vm.SWING_MAX} deg (UNVERIFIED '
          'joint spec, see README)', worst[0] <= vm.SWING_MAX, f"worst {worst[0]:.1f} deg {worst[1]}")
    # insertion
    meshes = {k_: insertion.load(p) for k_, p in stl.items()}
    ins = []
    for n_ in bought:
        h = H[n_]
        if h['role'] != 'dowel':
            continue
        comp, ax, cc, lo_, hi_, d_, key, inst = next(p for p in vm.PINS if p[0] == n_)
        pname = f'{key}:{inst}'
        st_ = next(PIN_STEP[k] for k in sorted(PIN_STEP, key=len, reverse=True) if pname.startswith(k))
        o = INS_ORDER.get(next((k for k in INS_ORDER if pname.startswith(k)), ''), {})
        use = {k_: m for k_, m in meshes.items() if PART_STEP[k_] <= st_ and k_ in o.get('only', meshes)}
        pin = insertion.Pin(pname, ax, cc, lo_, hi_, d_ / 2, None, None, 0)
        if 'pip' in o:
            t = math.radians(-o['pip'])
            x, z = cc
            dx, dz = x, z - f.ZJ[1]
            pin = insertion.Pin(pname, ax, (math.cos(t) * dx + math.sin(t) * dz, f.ZJ[1] - math.sin(t) * dx + math.cos(t) * dz),
                                lo_, hi_, d_ / 2, None, None, 0)
        best = None
        for sd in (1, -1):
            hh = insertion.blocked(pin, use, sd)
            if not hh:
                best = (True, sd, [])
                break
            best = best or (False, sd, hh)
        ins.append((pname, *best))
    bad_i = [(p, sd, h[:2]) for p, ok, sd, h in ins if not ok]
    check(f'{len(ins)} dowels can be pushed in from outside along their axis at their build step (tools/insertion.py, straight pose; '
          f'M1 at PIP {vm.M1_ACCESS_PIP:.0f})', not bad_i and len(ins) == len(vm.PINS), bad_i or ' '.join(f"{p}:{'+' if sd > 0 else '-'}" for p, _, sd, _ in ins))
    print(f'== v5m concept  {len(printed)} printed bodies, {len(bought)} purchased')
    for n, ok, val in res:
        print(f"{'PASS' if ok else 'FAIL'}  {n}\n        {val}")
    with open(os.path.join(ROOT, js[:-5] + '.verify.log'), 'w') as fh:
        for n, ok, val in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {val}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS")
    return all(ok for _, ok, _ in res)


def pictures():
    """docs/*.png from the built .sc: straight, curled, flexed, swayed, hardware close-ups (purchased parts coloured)."""
    cap = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
    vm.build()
    sc = f"{vm.CDIR}/cad/{vm.NAME}.sc"
    os.makedirs(os.path.join(ROOT, vm.CDIR, 'docs'), exist_ok=True)
    os.makedirs(SCRATCH, exist_ok=True)
    col = {'dowel': '#c0c0c8', 'ball': '#d4af37', 'socket': '#e8862a', 'rod': '#7a7a7a', 'nut': '#5a5a5a', 'screw': '#3a3a3a',
           'washer': '#9a9a9a', 'bushing': '#2a9d8f', 'shaft': '#b0b0b8', 'ptscrew': '#3a3a3a'}
    bodies = []
    for h in vm.HWLIST:
        bodies += ['--body', f"{h['comp']}:color={col[h['role']]}"]
    k90 = 90.0
    shots = [  # name, pose (sway, MCP, PIP), target, yaw, pitch, distance, hide printed
        ('v5m_straight', (0.0, 0.0, 0.0), (5, 0, 60), 0.9, 0.3, 230, False),
        ('v5m_side', (0.0, 0.0, 0.0), (5, 0, 60), 0.0, 0.0, 220, False),
        ('v5m_curled', (0.0, 0.0, k90), (0, 0, 70), 0.0, 0.0, 200, False),
        ('v5m_flexed', (0.0, 89.5, k90), (-15, 0, 50), 0.0, 0.0, 200, False),
        ('v5m_swayed', (19.0, 0.0, 0.0), (5, 0, 60), 1.57, 0.15, 220, False),
        ('v5m_knuckle-hardware', (0.0, 0.0, 0.0), (0, 0, 58), 0.7, 0.35, 75, False),
        ('v5m_hardware-only', (0.0, 0.0, 0.0), (5, 0, 45), 0.9, 0.3, 170, True),
        ('v5m_sway-journal', (0.0, 0.0, 0.0), (30, 0, 60), 2.3, 0.4, 70, False),
    ]
    printed = [n for n in json.loads(subprocess.run(['solidcraft-cli', 'eval', sc], cwd=ROOT, capture_output=True, text=True).stdout)['bodies']]
    printed = [b['name'] for b in printed if b['name'] not in {h['comp'] for h in vm.HWLIST}]
    for name, pz, tgt, yaw, pitch, dist, hide in shots:
        js = os.path.join(SCRATCH, f'shot_{name}.json')
        cm = pose_cmds(pz)
        if hide:
            cm.append({"command": "browser.visibility", "params": {"items": printed, "visible": False}})
        open(js, 'w').write(json.dumps(cm))
        out = f"{vm.CDIR}/docs/{name}.png"
        cam = json.dumps(dict(target=list(tgt), yaw=yaw, pitch=pitch, distance=dist))
        p = subprocess.run(cap + ['solidcraft-cli', 'snapshot', js, '--in', sc, '--out', out, '--width', '1400', '--height', '1050',
                                  '--camera', cam, '--no-grid'] + bodies, cwd=ROOT, capture_output=True, text=True)
        print(out, p.returncode, p.stderr[-300:])


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
