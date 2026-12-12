"""Check the v5 print kits in SolidCraft.   python3 articulated_finger/tools/verify_v5.py [a|b ...]

Builds v5<x> from gen_v5.py (the build writes that version's exports), writes cad/<ASSY>_*.verify.json, runs it on
the .sc and writes cad/<ASSY>_*.verify.log:
  - no feature errors / warnings (vendor STEP tolerance note ignored; no-op cuts only on `_sweep_` slots);
  - dovetail numbers == GRIP-0002; joints solve, nothing floating; v5a: 3 SCS0009 STEPs, v5b: none;
  - each pose joint (SWAY, MCP, CRANK) driven alone over its range with the other two locked: it moved,
    sway / MCP / PIP / DIP == fingerv5.Lane (<= 0.5 deg);
  - the three inputs (v5a horns, v5b hand shafts) == the inverse model at every driven pose, and each input driven
    alone by +-6 deg with the other two locked == the forward model: the finger moved;
  - physical stops (joint.find_limits, printed parts, followers' limits cleared): MCP == MCP_STOP by proximal on fork,
    SWAY == SWAY_STOP by fork on frame, CRANK == CRANK_STOP by the finger's own knuckle stops; the same at MCP 90;
  - the sway that is free when flexed (first contact, reported) >= the model's sway envelope;
  - a drive past each limit stops at the limit;
  - 16 poses through the inverse model (0.5 deg inside the stops, at the sway envelope): angles as wanted, printed
    parts without overlap (clearance + exact interference), none unchecked, closest pair >= GAP;
    v5b: each brake shoe overlaps its shaft by the drawn squeeze (the leaf bends in the print; a rigid model cannot),
    so those three pairs are left out there and checked by their overlap volume instead;
  - v5a: the servos against all printed parts at those poses and (clearance) at the straight pose;
  - every export: STL volume == the body's volume (<= 0.5 %);
  - every printed pin can be pushed in from outside along its axis (tools/insertion.py; user 2026-12-07: the Q pins
    of GRIP-0200 X1 could not): its swept path from the seat outward is free in the finger's parts (frame, lever and
    cap left out: fitted after the finger), straight pose.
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
sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import insertion  # noqa: E402

PINS = []                       # (key, inst, axis, c, lo, hi, side, head (r, lo, hi) or None), recorded by the build
_c5, _g = v5.c5, v5.g


def _rec(fn, kind):
    def w(*a, **kw):
        n = fn(*a, **kw)
        if kind == 'c5y':                                            # pin_y(A, key, inst, x, z, y0, y1, head=, hd_d=, hd_t=)
            _, key, inst, x, z, y0, y1 = a[:7]
            head = kw.get('head')
            hd_d, hd_t = kw.get('hd_d') or _g.H_HEAD[0], kw.get('hd_t') or _c5.C_HEAD
            hd = (hd_d / 2, y1, y1 + hd_t) if head == 'hi' else (hd_d / 2, y0 - hd_t, y0) if head == 'lo' else None
            PINS.append((key, inst, 'y', (x, z), y0, y1, {'hi': 1, 'lo': -1}.get(head, 0), hd))
        elif kind == 'c5xh':                                         # pin_xh(A, key, inst, y, z, x0, x1, head=(d, t))
            _, key, inst, y, z, x0, x1 = a[:7]
            head = kw.get('head')
            PINS.append((key, inst, 'x', (y, z), x0, x1, -1 if head else 0, (head[0] / 2, x0 - head[1], x0) if head else None))
        else:                                                        # gen_v3 pin(key, inst, x, z, y0, y1, head=(d, h))
            key, inst, x, z, y0, y1 = a[:6]
            head = kw.get('head')
            PINS.append((key, inst, 'y', (x, z), y0, y1, 1 if head else 0, (head[0] / 2, y1, y1 + head[1]) if head else None))
        return n
    return w


_c5.pin_y, _c5.pin_xh, _g.pin = _rec(_c5.pin_y, 'c5y'), _rec(_c5.pin_xh, 'c5xh'), _rec(_g.pin, 'g')


def insertion_pins():
    """insertion.Pin list from PINS: shank (flats bound the coordinate across the axis that is not z for Y pins,
    z for X pins) plus the head as its own round piece; off-centre pins go in from their own side."""
    out = []
    e = f.PIN_R - f.FLAT
    for key, inst, ax, c, lo, hi, side, hd in PINS:
        if not side and abs((lo + hi) / 2) > 1.0 and ax == 'y':
            side = 1 if (lo + hi) > 0 else -1
        out.append(insertion.Pin(f'{key}:{inst}', ax, c, lo, hi, f.PIN_R, e, 'x' if ax == 'y' else 'z', side))
        if hd:
            out.append(insertion.Pin(f'{key}:{inst} head', ax, c, hd[1], hd[2], hd[0], None, None, side))
    return out


def insertion_check(A):
    """Hosts = the finger parts present when the pin goes in (build plan order, README steps), straight pose unless
    ORDER gives a PIP angle for the pin (then the pin is turned with the middle about the PIP axis)."""
    hosts = {}
    for k_, pn in A.pn.items():
        if k_.startswith('pin') or k_ in ('frame', 'lever', 'lever_curl', 'cap'):
            continue
        hosts[k_] = os.path.join(ROOT, A.vdir, 'exports', f.parts.export(pn, A.rev(pn), 'stl'))
    meshes = {k_: insertion.load(p) for k_, p in hosts.items()}
    res = []
    for pin in insertion_pins():
        key = pin.name.split(' ')[0]
        o = INS_ORDER.get(key, {})
        st = pin_step(pin.name)
        use = {k_: m for k_, m in meshes.items() if PART_STEP[k_] <= st and k_ in o.get('only', meshes) and k_ not in o.get('without', ())}
        pp = pin
        if 'pip' in o:                                                 # turn the pin with the middle (flexion +)
            t = math.radians(-o['pip'])
            x, z = pin.c
            dx, dz = x, z - f.ZJ[1]
            pp = insertion.Pin(pin.name, pin.axis, (math.cos(t) * dx + math.sin(t) * dz, f.ZJ[1] - math.sin(t) * dx + math.cos(t) * dz),
                               pin.lo, pin.hi, pin.r, pin.flat_e, pin.flat_dir, pin.side)
        sides = (pin.side,) if pin.side else (1, -1)
        best = None
        for sd in sides:
            h = insertion.blocked(pp, use, sd)
            if not h:
                best = (True, sd, [])
                break
            best = best or (False, sd, h)
        res.append((pin, *best))
    return res


def lever_pieces(A):
    """v5b: each lever slides onto its square from behind (toward -X) at build step 7. Its section as insertion pieces:
    the hub ring outside the square (and the curl lever's sleeve ring outside the drum), discs along the arm, the pad.
    The shaft's square / drum sit inside the rings (r_in), so only material outside them can block."""
    out = []
    for i in range(3):
        sv = M.S[i]
        ax = (sv['y'], v5.ZM + sv['z'])
        lx = v5.LEVER_X[i]
        d = math.radians(v5.lever_dir(i))
        u = (math.cos(d), math.sin(d))
        nm = f"{'lever_curl' if (i == 2 and v5.b_x2(A)) else 'lever'}:V{i}"
        out.append(insertion.Pin(f'{nm} hub ring', 'x', ax, lx[0], lx[1], v5.HUB_R, None, None, 1, r_in=v5.SQ_HOLE / math.sqrt(2)))
        if i == 2 and v5.b_x2(A):
            out.append(insertion.Pin(f'{nm} sleeve', 'x', ax, v5.XB + v5.CURL_HUB['gap'], lx[0], v5.CURL_HUB['d'] / 2, None, None, 1,
                                     r_in=v5.CURL_HUB['bore'] / 2))
        for t in (9.0, 13.0, 17.0, 21.0):
            out.append(insertion.Pin(f'{nm} arm {t:.0f}', 'x', (ax[0] + t * u[0], ax[1] + t * u[1]), lx[0], lx[1], v5.LEVER_W / 2, None, None, 1))
        out.append(insertion.Pin(f'{nm} pad', 'x', (ax[0] + v5.LEVER_L * u[0], ax[1] + v5.LEVER_L * u[1]), lx[0], lx[1], v5.PAD_R, None, None, 1))
    return out


def lever_check(A):
    """Levers against the parts present at step 7 (frame, the three shafts), straight pose."""
    keys = ['frame'] + list(v5.DRIVE)
    meshes = {k_: insertion.load(os.path.join(ROOT, A.vdir, 'exports', f.parts.export(A.pn[k_], A.rev(A.pn[k_]), 'stl'))) for k_ in keys}
    return [(pc, not insertion.blocked(pc, meshes, 1), insertion.blocked(pc, meshes, 1)) for pc in lever_pieces(A)]


# build plan order for the insertion check (README build plan; user 2026-12-07 found the step 2 pins blocked): the
# step each part arrives at and the step each pin goes in at; a pin is checked against the parts already there.
#   D1 (4a) is fitted on the bench to the distal and the DIP link only (bench step 4 < 4b).
#   M1 (3): with the middle curled ~40 deg (PIP): straight, the proximal's walls beside the ear pocket close the path
#       from both sides; PIP 30 .. 50 is free (insertion.py sweep, 2026-12-07). The middle and the dorsal link turn
#       with the pin, so only the proximal is checked there.
#   K2 (curl horn pin) goes in first in step 11, while the knuckle rods' lower ends are still free (the short rod
#       hangs in front of it once it is pinned to its shaft).
PART_STEP = {'crank_p': 1, 'crank_n': 1, 'rod_curl': 1, 'link_dorsal': 1, 'proximal': 2, 'middle': 3, 'distal': 4.5,
             'link2': 4.5, 'fork': 8, 'rod_k0': 10, 'rod_k1': 10, 'drive_k0': 6, 'drive_k1': 6, 'drive_curl': 6}
PIN_STEP = {'pin_eb': 1, 'pin_q': 2, 'pin_stub:PIP': 3, 'pin_tongue:M1': 3, 'pin_tongue:D1': 4, 'pin_stub:DIP': 4.5,
            'pin_cheek': 4.5, 'pin_flex': 9, 'pin_lug': 10, 'pin_k': 11}
INS_ORDER = {
    'pin_tongue:D1': {'only': ('distal', 'link2')},
    'pin_tongue:M1': {'only': ('proximal',), 'pip': 40.0},
    'pin_k:K2': {'without': ('rod_k0', 'rod_k1')},
}


def pin_step(name):
    for k_ in sorted(PIN_STEP, key=len, reverse=True):
        if name.startswith(k_):
            return PIN_STEP[k_]
    raise KeyError(f'insertion check: no build step for pin {name}')


ROOT = f.ROOT
GAP = 0.04
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=12G', '-p', 'MemoryHigh=10G', '-p', 'MemorySwapMax=0', '--']
J4 = ("SWAY", "MCP", "PIP", "DIP")
M = v5.M
IN = 0.5                        # clearance poses sit this far inside a stop (at the stop the parts touch by design)
IN_S = 1.0                      # ... and this far inside the sway stop (0.5 deg leaves 0.035 mm over the pads)
SW_D = 0.25                     # the sway pads: free this far inside the stop angle, overlapping this far past it


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def lens_area(r1, r2, d):
    a = r1 * r1 * math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1)) + r2 * r2 * math.acos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2))
    return a - 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))


def stl_volume(path):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import numpy as np
    import plates
    t = plates.read_stl(path)
    return abs(float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()) / 6)


def main(key, measure=False):
    global M
    PINS.clear()
    A, info = v5.build(key)
    M = v5.model(key)
    js = A.write()
    sc = os.path.join(ROOT, js[:-5] + '.sc')
    script = os.path.join(ROOT, js[:-5] + '.verify.json')
    src_cmds = json.load(open(os.path.join(ROOT, js)))
    cli('run', js, '--save', sc, check=True, stdout=subprocess.DEVNULL)
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    names = [b['name'] for b in ev['bodies']]
    servo = [n for n in names if n.startswith('SJ-')]
    printed = [n for n in names if not n.startswith('SJ-')]
    occ = [f"{n}:1" for n in printed]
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
    # 1) each pose joint alone
    sweeps = {0: [-20.0, -10.0, 10.0, 20.0], 1: [90.0 * k / 6 for k in range(1, 7)], 2: [k90 * k / 6 for k in range(1, 7)]}
    for i, vals_ in sweeps.items():
        cm += goto((0.0, 0.0, 0.0))
        for v in vals_:
            cm += go(i, v) + [jl]
            idx[('sw', i, v)] = (len(cm) - 1, tuple(cur))
    # 2) clearance poses, inside the stops
    r1 = lambda v: round(v, 1)                                 # noqa: E731
    sm = lambda m: r1(min(M.sway_max(m), v5.SWAY_STOP[1] - IN_S))  # noqa: E731
    mf = v5.MCP_STOP[1] - IN
    corners = [(0.0, 0.0, 0.0)] + [(sg * sm(m), m, p) for m in (0.0, mf) for p in (0.0, 90.0) for sg in (-1, 1)]
    corners += [(0.0, 45.0, 45.0), (-sm(45.0), 45.0, 45.0), (sm(45.0), 45.0, 45.0)]
    corners += [(sg * sm(m), m, 90.0) for m in (M.SWAY_FULL_TO, 45.0) for sg in (-1, 1)]
    brake = [(A.cname('frame', 'G'), A.cname(d, 'S')) for d in v5.DRIVE] if key == 'b' else []
    shafts = [b for _, b in brake]
    rest = [n for n in printed if n not in shafts]
    for cn in corners:
        cm += goto(M.inverse(*cn)) + [jl]
        idx[('cn', cn)] = len(cm) - 1
        if key == 'b':       # the shafts against everything but the frame, and everything else among itself
            cm += [{"command": "inspect.clearance", "params": {"bodies": rest, "nearest": 2}},
                   {"command": "inspect.clearance", "params": {"bodies": shafts, "against": [n for n in rest if n != brake[0][0]], "nearest": 2}},
                   {"command": "inspect.interference", "params": {"bodies": rest}},
                   {"command": "inspect.interference", "params": {"bodies": shafts, "against": rest}}]
        else:
            cm += [{"command": "inspect.clearance", "params": {"bodies": printed, "nearest": 2}},
                   {"command": "inspect.interference", "params": {"bodies": printed}},
                   {"command": "inspect.interference", "params": {"bodies": servo, "against": printed}}]
    cm += goto((0.0, 0.0, 0.0))
    if key == 'a':
        cm += [{"command": "inspect.clearance", "params": {"bodies": servo, "against": printed, "nearest": 3}},
               {"command": "inspect.interference", "params": {"bodies": servo, "against": printed}}]
        idx['servo'] = len(cm) - 2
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
    # 4) stops: range to first contact
    foll = ("PIP", "DIP") + tuple(horns)
    set_f = [lim_j("PIP", *L['PIP']), lim_j("DIP", *L['DIP'])] + [lim_j(horns[k], *hlim[k]) for k in range(3)]
    finds = [('MCP', (0.0, 0.0, 0.0), 1), ('SWAY', (0.0, 0.0, 0.0), 0), ('CRANK', (0.0, 0.0, 0.0), 2),
             ('CRANK', (0.0, 90.0 - IN, 0.0), 2), ('SWAY', (0.0, 45.0, k90 / 2), 0), ('SWAY', (0.0, 90.0 - IN, 0.0), 0),
             ('SWAY', (0.0, 90.0 - IN, k90), 0), ('MCP', (0.0, 0.0, k90), 1)]
    for j, st, i in finds:
        cm += goto(M.inverse(st[0], st[1], 0.0)[:2] + (st[2],))
        cm += [lim_j(inputs[k], cur[k], cur[k]) for k in range(3) if k != i] + [lim_j(inputs[i], *lims[i])] + [clr_j(q) for q in foll]
        cm.append({"command": "joint.find_limits", "params": {"joint": j, "refine": 0.05, "step": 1.0, "occurrences": occ}})
        idx[('find', j, st)] = len(cm) - 1
        cm += set_f
    # 4b) the sway stop exactly: find_limits reads a pair that already touches at the start (journal in its bore, 0.1)
    # with its mesh tolerance (0.11 mm = 1.2 deg late), so the pads are checked by exact interference just inside
    # and just past the stop angle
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
    with open(script, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    with tempfile.TemporaryDirectory() as td:
        rf = os.path.join(td, 'r.json')
        pr = cli('run', script, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
        assert pr.returncode == 0, (pr.stdout[-1500:], pr.stderr[-1500:])
        r = json.load(open(rf))
        if os.environ.get('V5_KEEP'):
            open(os.path.join(os.environ['V5_KEEP'], f'r_{key}.json'), 'w').write(json.dumps(r))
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
    check(f"joints solve: no conflicts, nothing floating; {'3 SCS0009 STEPs placed' if key == 'a' else 'no servo'}",
          not j0.get('conflicts') and not j0.get('floating') and len(servo) == (12 if key == 'a' else 0),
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
    what = 'horn' if key == 'a' else 'hand shaft'
    err, worst, n = 0.0, None, 0
    for key_, kst in idx.items():
        if key_[0] != 'sw':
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
    check(f'{what} angles at {n} driven poses == inverse model (<= 0.5 deg)', n == 16 + len(corners) and err <= 0.5, f"max err {err:.3f} {worst}")
    err, worst, moved = 0.0, None, 0.0
    for k, st, b in hsteps:
        got, want = vals(r[k]), M.pose(b, guess=st)
        moved = max(moved, max(abs(got[j] - w0) for j, w0 in zip(inputs, st)))
        for j, w in zip(inputs, want):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (tuple(round(q, 1) for q in b), j, round(got[j], 2), round(w, 2))
    check(f'each {what} driven alone ({len(hsteps)} steps of 6 deg, the other two locked): the finger moved, '
          'sway / MCP / crank == forward model (<= 0.5 deg)', len(hsteps) == 12 and moved > 2.0 and err <= 0.5,
          f"max err {err:.3f} {worst}; largest move {moved:.1f}")
    # stops
    short = lambda q: (tuple(sorted(n_.split('_')[1] for n_ in (q.get('a', '?_?'), q.get('b', '?_?')))) if isinstance(q, dict) else q)  # noqa: E731
    fd = {}
    for j, st, i in finds:
        x = r[idx[('find', j, st)]]['values'][0]
        fd[(j, st)] = (x['min'], x['max'], short(x.get('min_by')), short(x.get('max_by')))
    z3 = (0.0, 0.0, 0.0)
    fk, px, fr_, lg = (f.parts.name(A.pn[q]) for q in ('fork', 'proximal', 'frame', 'pin_lug'))
    lo, hi, a_, b_ = fd[('MCP', z3)]
    check(f'MCP range to first contact == {v5.MCP_STOP} (<= 0.3 deg), stopped by proximal heels on fork | lug pins on fork lips',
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
    # clearance poses
    err, worst, fails, closest, nun, sfail, bvol = 0.0, None, [], None, 0, [], []
    for cn in corners:
        k = idx[('cn', cn)]
        got = vals(r[k])
        for j, w in zip(J4, (cn[0], cn[1], cn[2], m5.dip_of_pip(cn[2]))):
            e = abs(got[j] - w)
            if e > err:
                err, worst = e, (cn, j, round(got[j], 2), round(w, 2))
        if key == 'b':
            xs_, xis = [r[k + 1], r[k + 2]], [r[k + 3]]
            xb = r[k + 4]
            pairs = {tuple(sorted((q['a'], q['b']))): q['volume_mm3'] for q in xb['interferences']}
            want_p = {tuple(sorted(p)) for p in brake}
            bvol.append([round(pairs.get(p, 0.0), 2) for p in sorted(want_p)])
            if set(pairs) != want_p or xb['unchecked'] or xb.get('budget_exceeded'):
                fails.append((cn, 'shaft interference', sorted(set(pairs) ^ want_p)[:4], len(xb['unchecked'])))
        else:
            xs_, xis = [r[k + 1]], [r[k + 2]]
            xsv = r[k + 3]
            if xsv['interferences'] or xsv['unchecked'] or xsv.get('budget_exceeded'):
                sfail.append((cn, [(q['a'][-12:], q['b']) for q in xsv['interferences']][:4], len(xsv['unchecked'])))
        ok_i = all(not xi['interferences'] and not xi['unchecked'] and not xi.get('budget_exceeded') for xi in xis)
        near = sorted((d['distance_mm'], a, d['body']) for x in xs_ for a, lst in x['nearest'].items() for d in lst)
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
    check(f'printed parts at those {len(corners)} poses ({IN_S} deg inside the sway stop): no overlap (clearance + exact interference), {nun} unchecked, closest >= {GAP} '
          '(pin mouths by interference)' + ('; brake shoe / shaft pairs left out: checked below' if key == 'b' else ''),
          not fails and nun == 0, f"closest {closest}; fails {fails}")
    if key == 'b':
        q = v5.BRAKE
        want_v = lens_area(v5.DRUM_D / 2, q['nose_r'], v5.DRUM_D / 2 - q['squeeze'] + q['nose_r']) * (v5.XB - v5.XFB)
        flat = [v for row in bvol for v in row]
        check(f"brake: each shoe overlaps its shaft by the drawn {q['squeeze']} mm squeeze at all {len(corners)} poses "
              f"(lens x length = {want_v:.2f} mm3, +-15 %): the leaf bends by that much in the print",
              len(flat) == 3 * len(corners) and all(abs(v - want_v) <= 0.15 * want_v for v in flat),
              f"{min(flat):.2f} .. {max(flat):.2f} mm3")
    else:
        check(f'3 servos vs printed parts at those {len(corners)} poses: no overlap (exact interference), none unchecked', not sfail, sfail or 'none')
        x, xi = r[idx['servo']], r[idx['servo'] + 1]
        near = sorted((round(d['distance_mm'], 3), a.split('-')[3][:6] + a[-4:], d['body']) for a, lst in x['nearest'].items() for d in lst)
        check(f'3 servos vs printed parts (straight): no overlap, none unchecked, seats / splines read their drawn gaps (>= {GAP})',
              not x['overlaps'] and not x['unchecked'] and not xi['interferences'] and not xi['unchecked'] and near and near[0][0] >= GAP,
              f"closest {near[:5]}; overlaps {[(q['a'], q['b']) for q in x['overlaps']][:6]} unchecked {[(q['a'], q['b']) for q in x['unchecked']][:6]}")
    # exports
    vol = {b['name']: b['volume_mm3'] for b in ev['bodies']}
    worst_e, n_e = (0.0, None), 0
    for pn in sorted(set(A.pn.values())):
        comp = next(A.cname(k_, i_) for k_, i_ in A.comps if A.pn[k_] == pn)
        p = os.path.join(ROOT, A.vdir, 'exports', f.parts.export(pn, A.rev(pn), 'stl'))
        if os.path.exists(p):
            n_e += 1
            e = abs(stl_volume(p) / vol[comp] - 1)
            if e > worst_e[0]:
                worst_e = (e, pn)
    check(f'{len(set(A.pn.values()))} exported STLs: volume == body volume (<= 0.5 %)', n_e == len(set(A.pn.values())) and worst_e[0] <= 0.005,
          f"{n_e} files, worst {worst_e[0] * 100:.3f} % {worst_e[1]}")
    ins = insertion_check(A)
    bad_i = [(p.name, sd, h[:2]) for p, ok, sd, h in ins if not ok]
    check(f'{len(ins)} pin pieces (shanks + heads) can be pushed in from outside along their axis: swept path free in the parts already there at its build '
          f'step (tools/insertion.py, straight pose; M1 at PIP 40)', not bad_i, bad_i or f"{len(ins)} free")
    if key == 'b':
        lv = lever_check(A)
        bad_l = [(p.name, h[:2]) for p, ok, h in lv if not ok]
        check(f'{len(lv)} lever pieces (hub rings outside the square, curl sleeve outside the drum, arm discs, pads) slide on from behind (-X) at step 7: '
              'path free in the frame and the three shafts (tools/insertion.py, straight pose)', not bad_l, bad_l or f"{len(lv)} free")
    print(f'== v5{key} {A.assy}  {len(printed)} printed bodies')
    for n, ok, val in res:
        print(f"{'PASS' if ok else 'FAIL'}  {n}\n        {val}")
    with open(os.path.join(ROOT, js[:-5] + '.verify.log'), 'w') as fh:
        for n, ok, val in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}  {val}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    print(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS")
    return all(ok for _, ok, _ in res)


if __name__ == '__main__':
    keys = sys.argv[1:] or ['a', 'b']
    sys.exit(0 if all([main(k) for k in keys]) else 1)
