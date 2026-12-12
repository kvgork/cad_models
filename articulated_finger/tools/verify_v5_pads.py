"""Check the v5b + slide-in TPU insert concept in SolidCraft.   python3 articulated_finger/tools/verify_v5_pads.py [design ...]
(designs: gen_v5_pads.DESIGNS; each writes <scratch>/<design>.verify.log; `--merge` collects them per concept folder into
concepts/v5_pads/cad/pads.verify.log and concepts/v5_pads_thin/cad/pads_thin.verify.log)

Two-slot interface (user 2026-12-10): every slot, dimple, tongue and bump of padsv5.SLOT is checked (volume drop = all
slots + one dimple per (slot, piece); walls behind every floor / both undercut corners / every dimple by ray fans on the
STL; the walls between the own cuts in 2D (padsv5.cut_walls, >= 1.2, user rule); seat gap per slot; insertion path of the
envelope + all tongues; bump retention <= n_bumps x bump volume). Recessed (thin-finger) sets get one more check: the
recess removes only its band (volume drop, bbox) and keeps >= 1.35 to the first void (ray fans over the recess floor).

Every design is checked the same way. Two-part inserts (pieces 'split') are checked per half (own dimple, own path out:
half a along +Y, half b along -Y). Reduced-curl sets (padsv5 envelope set with a `cap`) are checked up to the cap: the
crank stop is moved to the cap for the poses, the stop search runs over v5's range and must find no contact before it.

Builds concepts/v5_pads/cad/<design>.json from gen_v5_pads.py (no exports in it), runs it to <design>.sc, writes a
check script and STLs to the session scratch folder (not cad/), and writes cad/pads.verify.log:
  - no feature errors / warnings (no-op cuts only on gen_v3's `_sweep_` slots); joints solve, nothing floating;
  - the slotted phalanges keep every v5 interface: bbox == the v5b body's, volume drop == slot (section inside the
    material x 18) + dimple cone, so the cuts touch no hole, slot, stop or sweep of v5 (a cut into one drops less);
  - inserts: volume == the generator's section (cells cut, tongue + bump joined); finger + inserts inside y +-9;
  - the slot walls: the thinnest material behind each slot floor and dimple (ray-cast on the STL) >= WALL_MIN;
  - the v5 envelope: SWAY, MCP, CRANK driven to a grid of poses incl. the exact stops (MCP -2 / 90, crank stops =
    PIP -2.0 / 92.8, sway at the model's envelope +-20 .. at MCP 90): every insert against every other body and the
    inserts among themselves: no overlap (clearance + exact interference), none unchecked; the seat on the own
    phalanx reads the drawn gap (>= SEAT_MIN), every other pair >= GAP_MIN;
  - stops unchanged with the inserts in: joint.find_limits (all bodies) gives v5's MCP and CRANK ranges (also MCP
    curled / crank at MCP 89.5) and sway fork-on-frame, none of the stopping pairs an insert;
  - seated = bump in dimple: seated no interference with the phalanx, the insert copied 1 mm along +Y and -Y
    overlaps it (the bump hits the dimple wall; only bump-sized volume, the tongue slides free);
  - insertion path: each insert's section (minus the bump, 0.05 inside) swept from its seat out along +Y is free in
    every other body (all parts fitted, straight pose: inserts go on last);
  - contact estimate per insert (padsv5.contact: rigid indentation, method in the log).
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
import gen_v5_pads as gp  # noqa: E402
import padsv5 as pd  # noqa: E402
sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import plates  # noqa: E402

ROOT = f.ROOT
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
V5B_SC = 'articulated_finger/v5b_differential-manual/cad/GRIP-9028_assy-finger-differential-manual.sc'
V5B_ORIENT = 'articulated_finger/v5b_differential-manual/print_orient.json'   # bed-facing direction per v5b PN
# Print direction overrides per envelope set (assumption, 2026-12-10): the thin-finger proximal cannot print palm down
# like GRIP-0200: its recessed face sits 2 mm above the bed and the ridge between the two slot mouths (z 80.1 .. 83.4)
# starts as an island (islands.py: z 2.0, 3 x 18 mm); on its back (+X) it has 0 islands.
ORIENT_OVERRIDE = {'thinfinger': {'proximal': [1, 0, 0]}}
V5B_NAMES = {'proximal': 'GRIP-0200_phalanx-proximal-diff_P', 'middle': 'GRIP-0201_phalanx-middle-ears_M',
             'distal': 'GRIP-0202_phalanx-distal-curl90_D'}
M = v5.M
INPUTS = ("SWAY", "MCP", "CRANK")
WALL_MIN = 1.35          # cad-print-kit: walls on the perimeter grid, 3 lines (0.45) = 1.35
SEAT_MIN = 0.08          # drawn SEAT / FIT 0.1 (mesh tolerance)
GAP_MIN = 0.1            # any other insert pair
SHIFT = 1.0              # bump retention test: insert moved this far along Y


def cli(*a, **kw):
    return subprocess.run(CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def drive(j, a):
    return {"command": "joint.drive", "params": {"joint": j, "value": round(a, 4)}}


def lim_j(j, lo, hi):
    return {"command": "joint.limits", "params": {"joint": j, "min": round(lo, 4), "max": round(hi, 4)}}


class Poser:
    """joint.limits / joint.drive steps to input poses (sway, MCP, crank), one input at a time with the other two
    locked (as verify_v5: a two-input solve otherwise moves the wrong one)."""

    def __init__(self):
        L = v5.limits()
        self.lims = (L['SWAY'], L['MCP'], L['CRANK'])
        self.cur = [0.0, 0.0, 0.0]

    def go(self, i, v):
        out = [lim_j(INPUTS[k], self.cur[k], self.cur[k]) for k in range(3) if k != i]
        out += [lim_j(INPUTS[i], *self.lims[i]), drive(INPUTS[i], v)]
        self.cur[i] = v
        return out

    def goto(self, tgt):
        out = []
        for i, v in M.path(tuple(self.cur), tuple(tgt)):
            out += self.go(i, v)
        return out

    def free(self):
        return [lim_j(INPUTS[k], *self.lims[k]) for k in range(3)]


def pose_cmds(swp):
    """Steps from the straight pose to (sway, MCP, PIP) (for pictures)."""
    p = Poser()
    return p.goto(M.inverse(*swp)) + [{"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}]


def PIP_HI():
    """The upper middle PIP pose: 90, or 5 deg under a capped curl stop."""
    top = M.pip_of_k(v5.CRANK_STOP[1])
    return 90.0 if top > 90.0 else top - 5.0


def env_poses():
    """Input poses (sway, MCP, crank): MCP {-2, 0, 45, 90} x crank {stop lo, PIP 45, PIP 90, stop hi} x sway
    {-s, 0, +s} with s = the model's sway envelope at that MCP (<= 20)."""
    kmin, kmax = v5.CRANK_STOP
    out = []
    for m in (v5.MCP_STOP[0], 0.0, 45.0, v5.MCP_STOP[1]):
        s = min(M.sway_max(max(m, 0.0)), v5.SWAY_STOP[1])
        for k in (kmin, M.k_of_pip(45.0), M.k_of_pip(PIP_HI()), kmax):
            for sw in (-s, 0.0, s):
                out.append((round(sw, 3), m, k))
    return out


def ray_hits(T, o, d):
    """Sorted ray parameters t of the hits of o + t d with triangles T (n x 3 x 3) (Moller-Trumbore)."""
    o, d = np.asarray(o, float), np.asarray(d, float)
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - T[:, 0]
    u = (s * p).sum(1) * inv
    q = np.cross(s, e1)
    v = (q * d).sum(1) * inv
    t = (e2 * q).sum(1) * inv
    h = ok & (u >= 0) & (v >= 0) & (u + v <= 1)
    return np.unique(np.round(t[h], 4))


def wall_behind(T, o, d):
    """Thickness of material that starts at o along d (o on the slot floor): first entry/exit pair at t >= -0.05."""
    t = ray_hits(T, o, d)
    for a, b in zip(t[0::2], t[1::2]):
        if b > 0.05:
            return float(b - max(a, 0.0))
    return 0.0


def stl_volume(T):
    return abs(float(np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum()) / 6)


def material_area(ph, poly, h=0.01, recess=True):
    """Area of poly (x, z) inside the phalanx's palm-side material (rect |x| <= 8 / tip round, the recess open unless
    recess=False): grid integration."""
    P = np.asarray(poly)
    lo, hi = P.min(0), P.max(0)
    g = np.mgrid[lo[0]:hi[0]:h, lo[1]:hi[1]:h].reshape(2, -1).T + h / 2
    g = g[pd.inpoly(g, poly)]
    i = pd.PH.index(ph)
    inside = pd.core(i, g, 0.0, recess)
    return float(inside.sum()) * h * h


def wall_behind_end(T, o, d):
    """(thickness, exit point) as wall_behind."""
    t = ray_hits(T, o, d)
    for a, b in zip(t[0::2], t[1::2]):
        if b > 0.05:
            return float(b - max(a, 0.0)), np.asarray(o) + b * np.asarray(d)
    return 0.0, np.asarray(o)


def own_cut_test(ph, pieces):
    """f(point3) -> True if the point lies on / in one of the phalanx's own cuts (slots, dimples, recess): a ray that exits
    there measures a wall between two own cuts, which padsv5.cut_walls checks (>= 1.2, user floor), not a void wall."""
    polys = [pd.slot_poly(ph, k) for k in pd.slots(ph)]
    rp = pd.recess_poly(ph)
    if rp is not None:
        polys.append(rp)
    dims = [(pd.dimple_poly(ph, k), pc['bump']) for k in pd.slots(ph) for pc in pieces]

    def f_(q):
        P = np.array([[q[0], q[2]]])
        for pl in polys:
            if pd.inpoly(P, pl)[0] or pd.dseg(P, pl)[0] < 0.05:
                return True
        for pl, yb in dims:
            if abs(q[1] - yb) < pd.DIMPLE['d'] / 2 + 0.05 and (pd.inpoly(P, pl)[0] or pd.dseg(P, pl)[0] < 0.05):
                return True
        return False
    return f_


def wall_fan(T, o, dirs, skip=None):
    """Thinnest wall from o over a fan of directions (diagonal walls, e.g. to a void's top face, are missed by one
    ray along the normal); rays whose exit point skip() accepts (an own cut) are left out."""
    best = 99.0
    for d in dirs:
        w, q = wall_behind_end(T, o, d)
        if skip is not None and skip(q):
            continue
        best = min(best, w)
    return best


def fan(n_in, t, half=75.0, k=11):
    """Unit directions (x, 0, z) within +-half deg of n_in (2D (x, z)), turning toward +-t."""
    nl, tl = math.hypot(*n_in), math.hypot(*t)
    n_in, t = (n_in[0] / nl, n_in[1] / nl), (t[0] / tl, t[1] / tl)
    out = []
    for a in np.linspace(-half, half, k):
        c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        v = (n_in[0] * c_ + t[0] * s_, n_in[1] * c_ + t[1] * s_)
        vl = math.hypot(*v)                            # unit length: the ray parameter is the distance
        out.append((v[0] / vl, 0.0, v[1] / vl))
    return out


def insert_volume(ph, res, yr, h=0.01):
    """Grid-integrated check of padsv5.insert_volume (section + tongue - cells) x width + bump + features."""
    polys = [res['outline']] + [pd.tongue_poly(ph, k) for k in pd.slots(ph)]
    P = np.vstack([np.asarray(q) for q in polys])
    lo, hi = P.min(0), P.max(0)
    g = np.mgrid[lo[0]:hi[0]:h, lo[1]:hi[1]:h].reshape(2, -1).T + h / 2
    keep = np.zeros(len(g), bool)
    for q in polys:
        keep |= pd.inpoly(g, q)
    for cl in res['cells']:
        keep &= ~pd.inpoly(g, cl)
    return float(keep.sum()) * h * h * (yr[1] - yr[0]) + len(pd.SLOT[ph]) * pd.bump_cone_v() + res['feat_vol']


def feat_points(ft):
    """(x, z) points of a front feature's outline (for the inside-the-envelope check)."""
    if ft['k'] == 'xz':
        return np.asarray(ft['pts'])
    if ft['k'] == 'rev':
        pts = np.asarray(ft['pts'])
        o, dv = np.array(ft['axis_o'])[[0, 2]], np.array(ft['axis_d'])[[0, 2]]
        q = pts - o
        return np.r_[pts, o + 2 * np.outer(q @ dv, dv) - q]
    if ft['k'] == 'cone':
        b0, ax = np.array(ft['base'])[[0, 2]], np.array(ft['axis'])[[0, 2]]
        nrm = np.array([-ax[1], ax[0]])
        e = b0 + ax * ft['h']
        return np.array([b0 + nrm * ft['d0'] / 2, b0 - nrm * ft['d0'] / 2, e + nrm * ft['d1'] / 2, e - nrm * ft['d1'] / 2])
    zz = np.asarray(ft['pts'])[:, 1]
    return np.array([(ft['x0'], zz.min()), (ft['x0'], zz.max()), (ft['x1'], zz.min()), (ft['x1'], zz.max())])


def seat_gap_2d(ph, k=0):
    """(tongue to slot walls, back face to surface) for slot k: min distance from the tongue's boundary points inside the
    slot to the slot's flank / floor edges; back face: the envelope's distance to the phalanx outline (core) is SEAT
    (no point within SEAT - 0.005, some within SEAT + 0.005; recessed faces and steps included)."""
    sl = np.asarray(pd.slot_poly(ph, k))
    tg = np.asarray(pd.tongue_poly(ph, k))
    pts = []
    for i in range(len(tg)):
        a, b = tg[i], tg[(i + 1) % len(tg)]
        pts += [a + (b - a) * k / 40 for k in range(40)]
    pts = np.array(pts)
    c0, nn, tt = pd.slot_frame(ph, k)
    depth_in = -((pts[:, 0] - c0[0]) * nn[0] + (pts[:, 1] - c0[1]) * nn[1])
    pts = pts[depth_in > 0.01]                        # the part inside the slot (below the mouth)
    segs = [(sl[0], sl[1]), (sl[1], sl[2]), (sl[5], sl[0])]
    d = np.full(len(pts), 1e9)
    for a, b in segs:
        ab = b - a
        t = np.clip(((pts - a) @ ab) / (ab @ ab), 0, 1)
        d = np.minimum(d, np.linalg.norm(pts - (a + t[:, None] * ab), axis=1))
    i = pd.PH.index(ph)
    eb = pd.samples(pd.envelope(ph), 0.02)
    # tolerance 0.01: the envelope's tip arc is 28 chords (sag 8.1 (1 - cos 2.4 deg) = 0.007, as drawn in CAD too)
    near = bool(pd.core(i, eb, pd.SEAT + 0.01).any()) and not bool(pd.core(i, eb, pd.SEAT - 0.01).any())
    return float(d.min()), (pd.SEAT if near else -1.0)


def frustum(d0, d1, hh):
    r0, r1 = d0 / 2, d1 / 2
    return math.pi * hh / 3 * (r0 * r0 + r0 * r1 + r1 * r1)


def main(design='P1_finray'):
    A, info = gp.build(design)
    js = A.write()
    key, pieces = gp.setup(design)
    cap = pd.CUR['cap']
    saved_stop = v5.CRANK_STOP
    L0 = v5.limits()                                   # the v5 (uncapped) limits
    if cap is not None:                                # reduced curl: the checks run to the cap (CRANK limit set in the script)
        v5.CRANK_STOP = (saved_stop[0], M.k_of_pip(cap))
    try:
        return _main(design, A, info, js, key, pieces, cap, L0)
    finally:
        v5.CRANK_STOP = saved_stop


def _main(design, A, info, js, key, pieces, cap, L0):
    scratch = os.path.join(ROOT, gp.SCRATCH)
    os.makedirs(scratch, exist_ok=True)
    sc = os.path.join(ROOT, js[:-5] + '.sc')
    cli('run', js, '--save', sc, check=True, stdout=subprocess.DEVNULL)
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    ev5 = json.loads(cli('eval', os.path.join(ROOT, V5B_SC), capture_output=True, text=True, check=True).stdout)
    body = {b['name']: b for b in ev['bodies']}
    body5 = {b['name']: b for b in ev5['bodies']}
    names = list(body)
    pieces_of = {ph: info['inserts'][ph] for ph in pd.PH}                     # {ph: [insert body names]}
    PCS = pd.PIECES[pieces]
    ins = [n for ph in pd.PH for n in pieces_of[ph]]
    phl = [info['phalanges'][ph] for ph in pd.PH]
    own = {n: info['phalanges'][ph] for ph in pd.PH for n in pieces_of[ph]}
    pc_of = {n: pc for ph in pd.PH for n, pc in zip(pieces_of[ph], PCS)}
    ph_of = {n: ph for ph in pd.PH for n in pieces_of[ph]}
    others = [n for n in names if n not in ins]
    occ = [f"{n}:1" for n in names]
    P = Poser()
    cm, idx = [{"command": "joint.list", "params": {}}], {}
    jl = {"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}
    # 1) envelope poses
    poses = env_poses()
    for ps in poses:
        cm += P.goto(ps) + [jl]
        idx[('pose', ps)] = len(cm) - 1
        cm += [{"command": "inspect.clearance", "params": {"bodies": ins, "against": others, "nearest": 4}},
               {"command": "inspect.clearance", "params": {"bodies": ins, "nearest": 2}},
               {"command": "inspect.interference", "params": {"bodies": ins, "against": others}},
               {"command": "inspect.interference", "params": {"bodies": ins}}]
    # 2) stops with the inserts in (as verify_v5 4): followers' limits cleared; the searched range is v5's (uncapped)
    L = v5.limits()
    foll = ("PIP", "DIP") + tuple(info['horns'])
    set_f = [lim_j("PIP", *L['PIP']), lim_j("DIP", *L['DIP'])] + [lim_j(info['horns'][k], *L['HORN'][k]) for k in range(3)]
    kmax = v5.CRANK_STOP[1]
    lims0 = (L0['SWAY'], L0['MCP'], L0['CRANK'])
    finds = [('CRANK', (0.0, 0.0, 0.0), 2, 'all'), ('CRANK', (0.0, 89.5, 0.0), 2, 'all'), ('SWAY', (0.0, 0.0, 0.0), 0, 'all'),
             ('MCP', (0.0, 0.0, 0.0), 1, 'ins'), ('MCP', (0.0, 0.0, kmax), 1, 'ins'), ('CRANK', (0.0, 0.0, 0.0), 2, 'ins'),
             ('CRANK', (0.0, 89.5, 0.0), 2, 'ins'), ('SWAY', (0.0, 0.0, 0.0), 0, 'ins'), ('SWAY', (0.0, 45.0, M.k_of_pip(45.0)), 0, 'ins')]
    ins_occ = [f"{n}:1" for n in ins]
    excl = [[f"{n}:1", f"{own[n]}:1"] for n in ins]
    for j, st, i, mode in finds:
        cm += P.goto(st)
        cm += [lim_j(INPUTS[k], P.cur[k], P.cur[k]) for k in range(3) if k != i] + [lim_j(INPUTS[i], *lims0[i])]
        cm += [{"command": "joint.limits", "params": {"joint": q}} for q in foll]
        prm = {"joint": j, "refine": 0.05, "step": 1.0}
        prm.update({"occurrences": occ} if mode == 'all' else
                   {"occurrences": ins_occ, "against": [f"{n}:1" for n in others], "exclude_pairs": excl})
        cm.append({"command": "joint.find_limits", "params": prm})
        idx[('find', j, st, mode)] = len(cm) - 1
        cm += set_f + [lim_j(INPUTS[i], *P.lims[i])]
    # 3) straight pose: STLs for the wall / insertion checks, then the bump retention copies
    cm += P.goto((0.0, 0.0, 0.0)) + [jl]
    idx['straight'] = len(cm) - 1
    stl = {}
    for n in names:
        stl[n] = os.path.join(scratch, f"stl_{design}_{n}.stl")
        cm.append({"command": "file.export_stl", "params": {"path": os.path.relpath(stl[n], ROOT), "bodies": [n], "quality": "fine"}})
    for n in ins:
        for sg in (1, -1):
            cn = f"{n}_shift_{'p' if sg > 0 else 'n'}"
            cm += [{"command": "solid.move", "params": {"bodies": [n], "translate": [0, sg * SHIFT, 0], "copy": True, "body_name": cn,
                                                        "name": f"move_{cn}"}},
                   {"command": "inspect.interference", "params": {"bodies": [cn], "against": [own[n]]}}]
            idx[('shift', n, sg)] = len(cm) - 1
    script = os.path.join(scratch, f"{design}.verify.json")
    with open(script, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    with tempfile.TemporaryDirectory() as td:
        rf = os.path.join(td, 'r.json')
        pr = cli('run', script, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
        assert pr.returncode == 0, (pr.stdout[-1500:], pr.stderr[-1500:])
        r = json.load(open(rf))
    if os.environ.get('PADS_KEEP'):
        open(os.path.join(scratch, f'r_{design}.json'), 'w').write(json.dumps(r))
    assert len(r) == len(cm), (len(r), len(cm))
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))

    sect = {n: pd.DESIGN_FNS[key](ph_of[n], pc_of[n]['y']) for n in ins}
    vals = lambda x: {j['name']: j['values'][0]['value'] for j in x['joints'] if j.get('values')}  # noqa: E731
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not f.sweep_noop(t)]
    noop = [t['name'] for t in ev['timeline'] if f.sweep_noop(t)]
    check('no feature errors / warnings', not bad, bad or f'none; {len(noop)} gen_v3 sweep steps cut nothing (by design)')
    j0 = r[0]
    types = [j['type'] for j in j0['joints']]
    lim_txt = ''
    if cap is not None:
        jcr = {j['name']: j for j in j0['joints']}.get('CRANK', {})
        lim_txt = f"; CRANK limits in the script {jcr.get('limits') or jcr.get('min'), jcr.get('max')} (cap PIP {cap} = crank {v5.CRANK_STOP[1]:.2f})"
    check(f'joints solve: no conflicts, nothing floating; {len(ins)} insert pieces rigid to their phalanges',
          not j0.get('conflicts') and not j0.get('floating') and all(n in body for n in ins),
          ({t: types.count(t) for t in sorted(set(types))} | {'bodies': len(names)}, lim_txt))
    # interfaces kept
    rows, ok_i, drops = [], True, {}
    for ph in pd.PH:
        n, n5 = info['phalanges'][ph], V5B_NAMES[ph]
        b, b5 = body[n], body5[n5]
        rp = pd.recess_poly(ph)
        rec = material_area(ph, rp, recess=False) * f.W if rp is not None else 0.0
        slot = [material_area(ph, pd.slot_poly(ph, k)) * f.W for k in pd.slots(ph)]
        dm = pd.DIMPLE
        nd = len(PCS) * len(pd.SLOT[ph])
        dimple = frustum(dm['d'], dm['d'] - 2 * dm['h'], dm['h']) * nd
        want = rec + sum(slot) + dimple
        got = b5['volume_mm3'] - b['volume_mm3']
        bb = max(abs(a - c_) for k_ in ('min', 'max') for a, c_ in zip(b['bbox'][k_], b5['bbox'][k_]))
        ok = abs(got - want) <= max(0.01 * want, 0.5) and bb < 1e-3
        ok_i &= ok
        drops[ph] = (got, want, rec, bb)
        rows.append(f"{ph}: drop {got:.2f} = {'recess %.2f + ' % rec if rp is not None else ''}{len(slot)} slot(s) "
                    f"{' + '.join('%.2f' % v for v in slot)} + {nd} dimple(s) {dimple:.2f} ({want:.2f}); bbox diff {bb:.4f}")
    check('slotted phalanges keep every v5 interface: bbox == v5b body, volume drop == ' + ('recess (band in the material x 18) + ' if pd.RECESS else '')
          + 'every slot (section in the material x 18) + one dimple cone per (slot, piece) (+-1 % / 0.5 mm3): the cuts meet no v5 '
          'hole, slot, stop or sweep', ok_i, '; '.join(rows))
    rows, ok_v = [], True
    tot = {ph: 0.0 for ph in pd.PH}
    for n in ins:
        ph, yr = ph_of[n], pc_of[n]['y']
        want, want2, got = pd.insert_volume(ph, sect[n], yr), insert_volume(ph, sect[n], yr), body[n]['volume_mm3']
        tot[ph] += got
        ok_v &= abs(got / want - 1) <= 0.01 and abs(want2 / want - 1) <= 0.01
        rows.append(f"{n} {got:.1f} / {want:.1f} mm3 (grid {want2:.1f}; {pd.tpu_grams(got):.2f} g TPU)")
    check('inserts: volume == the generator\'s (section - cells + tongue outside it) x width + bump + front features (<= 1 %; a grid '
          'integration agrees): every cell cut, every feature and the tongue and bump joined', ok_v,
          '; '.join(rows) + f"; per phalanx {({ph: round(v, 1) for ph, v in tot.items()})} mm3")
    rows, ok_x = [], True
    for n in ins:
        ph, sct = ph_of[n], sect[n]
        cl = sct['cells']
        env = pd.envelope(ph)
        if sct['walls'] is not None:
            wl = sct['walls']
            ribs = [float(pd.dseg(pd.samples(cl[i], 0.02), cl[j]).min()) for i in range(len(cl)) for j in range(i + 1, len(cl))]
            flank = min(float(pd.dseg(pd.samples(q, 0.05), sct['outline']).min()) for q in cl) if cl else 99.0
            inside = all(pd.inpoly(pd.samples(q, 0.1), sct['outline']).all() for q in cl)
            tg = np.vstack([pd.samples(pd.tongue_poly(ph, k), 0.05) for k in pd.slots(ph)])
            tongue_free = not any(pd.inpoly(tg, q).any() for q in cl)
            ok = (not ribs or min(ribs) >= wl['rib'] - 0.01) and flank >= wl['flank'] - 0.01 and inside and tongue_free
            flag = ' (0 fin-ray ribs: one cell, a bag not a fin-ray)' if sct.get('ribs') == 0 else ''
            rows.append(f"{n}: {len(cl)} cells, walls between cells >= {min(ribs) if ribs else '-':.3} (want {wl['rib']}), to the outline "
                        f">= {flank:.2f} (want {wl['flank']}), cells inside {inside}, tongue clear {tongue_free}{flag}"
                        if ribs else f"{n}: {len(cl)} cell(s), outline walls >= {flank:.2f} (want {wl['flank']}), inside {inside}, tongue clear {tongue_free}{flag}")
        else:
            fp = [feat_points(ft) for ft in sct['feats']]
            out = [k for k, q in enumerate(fp) if not (pd.inpoly(q, env) | (pd.dseg(q, env) < 0.02)).all()]
            bs = pd.samples(sct['outline'], 0.2)
            ok = not out and bool((pd.inpoly(bs, env) | (pd.dseg(bs, env) < 0.02)).all())
            rows.append(f"{n}: solid base, {len(sct['feats'])} front features, all inside the envelope {not out} {out[:3]}")
        ok_x &= bool(ok)
    check('sections (2D): cell walls >= the design minimum (fin-ray ribs 0.9 / flanks 1.0 RESEARCH.md 3.1; sheet wall 0.9 / front skin 0.9 '
          'RESEARCH.md 3.2 B), cells inside, the tongue clear of the cells; solid designs: every front feature inside the envelope (fist)',
          ok_x, '; '.join(rows))
    yb = {n: (body[n]['bbox']['min'][1], body[n]['bbox']['max'][1]) for n in ins + phl}
    check('finger (3 phalanges) + inserts inside the 18 mm width (|y| <= 9.0)', all(-9.0 - 1e-6 <= a and b <= 9.0 + 1e-6 for a, b in yb.values()),
          {k: tuple(round(v, 3) for v in x) for k, x in yb.items()})
    # walls behind slot floors and dimples (STL): ray fans (+-75 deg) so diagonal walls (a void's top face) count too
    T = {n: plates.read_stl(stl[n]).astype(float) for n in names}
    rows, ok_w = [], True
    for ph in pd.PH:
        Tm = T[info['phalanges'][ph]]
        sk = own_cut_test(ph, PCS)
        parts = []
        for k in pd.slots(ph):
            c0, nn, tt = pd.slot_frame(ph, k)
            dd = pd.slot_dims(ph, k)
            nin = (-nn[0], -nn[1])
            wmin = (99.0, None)
            for a in np.linspace(-dd['bottom'] / 2 + 0.1, dd['bottom'] / 2 - 0.1, 7):
                for y in np.linspace(-8.8, 8.8, 7) + 0.137:     # off the y 0 mirror plane (mesh edges there break ray parity)
                    o = (c0[0] + a * tt[0] - (dd['depth'] + 0.01) * nn[0], y, c0[1] + a * tt[1] - (dd['depth'] + 0.01) * nn[1])
                    w = wall_fan(Tm, o, fan(nin, tt, 60.0, 5), sk)
                    if w < wmin[0]:
                        wmin = (w, (round(o[0], 2), round(y, 2), round(o[2], 2)))
            lips = []
            for sg in (1, -1):
                tdir = (sg * tt[0], sg * tt[1])
                w_ = 99.0
                for y in (-6.8 + 0.137, 0.137, 6.8 + 0.137, -3.4 + 0.137, 3.4 + 0.137):
                    o = (c0[0] + sg * (dd['bottom'] / 2 + 0.01) * tt[0] - (dd['depth'] - 0.05) * nn[0], y,
                         c0[1] + sg * (dd['bottom'] / 2 + 0.01) * tt[1] - (dd['depth'] - 0.05) * nn[1])
                    w_ = min(w_, wall_fan(Tm, o, fan(((tdir[0] + nin[0]) / math.sqrt(2), (tdir[1] + nin[1]) / math.sqrt(2)),
                                                      (nin[0] - tdir[0], nin[1] - tdir[1]), 45.0, 7), sk))
                lips.append(w_)
            p_, n_ = pd.bump_axis(ph, k)
            wds = []
            for pc in PCS:
                o = (p_[0] - (pd.DIMPLE['h'] + 0.01) * n_[0], pc['bump'], p_[1] - (pd.DIMPLE['h'] + 0.01) * n_[1])
                wds.append(wall_fan(Tm, o, fan((-n_[0], -n_[1]), (-n_[1], n_[0]), 75.0, 7), sk))
            ok = min(wmin[0], *wds, *lips) >= WALL_MIN
            ok_w &= ok
            parts.append(f"slot {k} behind floor min {wmin[0]:.2f} at {wmin[1]}, beside the undercut corners {lips[0]:.2f} / {lips[1]:.2f}, "
                         f"behind its dimple(s) {[round(w, 2) for w in wds]}")
        rows.append(f"{ph}: " + '; '.join(parts))
    check(f'phalanx walls at every slot >= {WALL_MIN} (3 perimeters, cad-print-kit) to any void of the phalanx (rays that end in an own cut / the recess are left out: next check): ray fans behind each floor '
          f'(49 points x 5 rays, +-60 deg), from both undercut corners (5 y x 7 rays) and behind each dimple (7 rays, +-75 deg)',
          ok_w, ' | '.join(rows))
    rows, ok_c = [], True
    for ph in pd.PH:
        cw = pd.cut_walls(ph, 0.02)
        ok_c &= all(w >= th - 0.02 for _, w, th, _ in cw)
        rows.append(f"{ph}: " + ', '.join(f"{lab} {w:.2f}" for lab, w, th, _ in cw))
    check(f'walls between the own cuts (2D, generator polygons inside the material, grid 0.02): slot / slot ridge, slot / dimple, '
          f'dimple / dimple and cuts on an unrecessed face / recess step faces >= {pd.WALL_USER} - 0.02 (user floor 1.2, 2026-12-10)',
          ok_c, ' | '.join(rows))
    # printability (user decision 2026-12-10): every slotted phalanx STL has no floating region (tools/islands.py) in its
    # v5b print direction (print_orient.json; the concept phalanges are drawn in the v5b part frame)
    orient = json.load(open(os.path.join(ROOT, V5B_ORIENT)))
    rows, ok_p = [], True
    for ph in pd.PH:
        n, pn = info['phalanges'][ph], V5B_NAMES[ph].split('_')[0]
        od = ORIENT_OVERRIDE.get(pd.CUR['es'], {}).get(ph, orient[pn])
        dv = [str(int(v)) for v in od]
        r_ = subprocess.run([sys.executable, 'tools/islands.py', stl[n], *dv], cwd=ROOT, capture_output=True, text=True)
        isl = [ln for ln in r_.stdout.splitlines() if ln.startswith('island')]
        ok = r_.returncode == 0 and not isl
        ok_p &= ok
        rows.append(f"{ph} ({pn} bed-facing {od}{' (override, see ORIENT_OVERRIDE)' if od != orient[pn] else ''}): {len(isl)} island(s){': ' + '; '.join(isl) if isl else ''}"
                    f"{'' if r_.returncode == 0 else ' islands.py exit %d %s' % (r_.returncode, r_.stderr[-200:])}")
    check('printability: each slotted phalanx STL has 0 floating regions (tools/islands.py, 0.25 grid, 0.2 layers) in its v5b print '
          'direction (print_orient.json: proximal / middle palm down, distal back down; the distal keeps one slot for this, '
          'phi >= 90 + flank angle; thin finger: proximal on its back, ORIENT_OVERRIDE)', ok_p, '; '.join(rows))
    # envelope poses
    err, fails, nun, seat, other = 0.0, [], 0, {}, (99.0, None)
    for ps in poses:
        k = idx[('pose', ps)]
        got = vals(r[k])
        e = max(abs(got[j] - w) for j, w in zip(INPUTS, ps))
        err = max(err, e)
        xa, xb, ia, ib = r[k + 1], r[k + 2], r[k + 3], r[k + 4]
        nun += sum(len(x['unchecked']) for x in (xa, xb, ia, ib))
        if any(x['overlaps'] or x.get('truncated') for x in (xa, xb)) or ia['interferences'] or ib['interferences'] \
                or any(x.get('budget_exceeded') for x in (ia, ib)):
            fails.append((ps, [(q['a'], q['b']) for x in (xa, xb) for q in x['overlaps']][:4],
                          [(q['a'], q['b'], round(q['volume_mm3'], 3)) for x in (ia, ib) for q in x['interferences']][:4]))
        for x in (xa, xb):
            for a, lst in x['nearest'].items():
                for d in lst:
                    if own.get(a) == d['body'] or own.get(d['body']) == a:
                        seat[a] = min(seat.get(a, 99.0), d['distance_mm'])
                    elif d['distance_mm'] < other[0]:
                        other = (round(d['distance_mm'], 3), a, d['body'], ps)
    kmin, kmx = v5.CRANK_STOP
    check(f'{len(poses)} poses driven (SWAY, MCP, CRANK) == wanted (<= 0.05 deg)', err <= 0.05, f'max err {err:.4f}')
    check(f'{len(poses)} poses over the {"capped " if cap else ""}v5 envelope (MCP {v5.MCP_STOP[0]} / 0 / 45 / {v5.MCP_STOP[1]} x crank stop {kmin} '
          f'(PIP {M.pip_of_k(kmin):.1f}) / PIP 45 / {PIP_HI():g} / crank stop {kmx:.2f} (PIP {M.pip_of_k(kmx):.1f}) x sway -s / 0 / +s, '
          f's = model envelope <= 20): inserts vs every other body and vs each other: no overlap (clearance + exact interference), '
          f'{nun} unchecked; seat on the own phalanx >= {SEAT_MIN}, every other pair (incl. insert / insert) >= {GAP_MIN}',
          not fails and nun == 0 and len(seat) == len(ins) and min(seat.values()) >= SEAT_MIN and other[0] >= GAP_MIN,
          f"seat (insert / own phalanx, drawn {pd.SEAT} / {pd.FIT}) {({k: round(v, 3) for k, v in seat.items()})}; closest other {other}; fails {fails[:3]}")
    sg2 = {f"{ph} {k}": seat_gap_2d(ph, k) for ph in pd.PH for k in pd.slots(ph)}
    check(f'drawn seat gaps (2D, section polygons), every slot: tongue to slot >= {pd.FIT} - 0.005 square to every flank / floor, back face '
          f'to the palm surface (and recess faces) == {pd.SEAT} (+-0.01: tip chords)', all(v[0] >= pd.FIT - 0.005 and abs(v[1] - pd.SEAT) < 1e-6 for v in sg2.values()),
          {ph: (round(a, 4), round(b, 4)) for ph, (a, b) in sg2.items()})
    # stops
    short = lambda q: (tuple(sorted(n_.rsplit('_', 1)[0] for n_ in (q.get('a', '?'), q.get('b', '?')))) if isinstance(q, dict) else q)  # noqa: E731
    fd = {}
    for j, st, i, mode in finds:
        x = r[idx[('find', j, st, mode)]]['values'][0]
        fd[(j, st, mode)] = (x['min'], x['max'], short(x.get('min_by')), short(x.get('max_by')))
    near = lambda v, w, t=0.3: v is not None and abs(v - w) <= t  # noqa: E731
    cz, c9, sw = fd[('CRANK', (0.0, 0.0, 0.0), 'all')], fd[('CRANK', (0.0, 89.5, 0.0), 'all')], fd[('SWAY', (0.0, 0.0, 0.0), 'all')]
    K0 = L0['CRANK']
    is_ins = lambda pr_: isinstance(pr_, tuple) and any('insert' in s_ for s_ in pr_)  # noqa: E731
    if cap is None:
        by_ins = [kk for kk, v in fd.items() if kk[2] == 'all' and any(is_ins(pr_) for pr_ in v[2:])]
        hi_ok = near(cz[1], K0[1]) and near(c9[1], K0[1])
        txt = f'CRANK == {K0} (+-0.3) at MCP 0 and 89.5 by the finger\'s own knuckle stops'
    else:                     # capped: an insert may stop the crank past the cap (the cap stop is reached first)
        by_ins = [kk for kk, v in fd.items() if kk[2] == 'all' and (is_ins(v[2]) or (is_ins(v[3]) and kk[0] != 'CRANK'))]
        hi_ok = cz[1] is not None and c9[1] is not None and min(cz[1], c9[1]) >= kmx - 0.05
        txt = (f'CRANK low == {K0[0]} (+-0.3), first contact above >= the cap crank {kmx:.2f} - 0.05 (PIP {cap}) at MCP 0 and 89.5 (the '
               f'cap stop comes first)')
    ok_s = (near(cz[0], K0[0]) and near(c9[0], K0[0]) and hi_ok
            and sw[0] is not None and sw[1] is not None and -1.5 <= sw[0] - v5.SWAY_STOP[0] <= 0.3 and -0.3 <= sw[1] - v5.SWAY_STOP[1] <= 1.5
            and not by_ins)
    check(f'stops with the inserts in (joint.find_limits over v5\'s range, all bodies, as verify_v5): {txt}, sway by fork on frame '
          '(within its 0.11 mm mesh tolerance); no other stop by an insert: the tip wrap does not block DIP / PIP', ok_s,
          '; '.join(f"{j} at {st}: {v[0]} .. {v[1]} by {v[2]} | {v[3]}" for (j, st, m_), v in fd.items() if m_ == 'all'))
    stop = {'MCP': v5.MCP_STOP, 'CRANK': v5.CRANK_STOP, 'SWAY': v5.SWAY_STOP}
    rows, ok_f = [], True
    for (j, st, m_), v in fd.items():
        if m_ != 'ins':
            continue
        lo_ok = v[0] is None or v[0] <= stop[j][0] + 1e-6 or v[2] in ('turn', 'range')
        hi_ok = v[1] is None or v[1] >= stop[j][1] - 1e-6 or v[3] in ('turn', 'range')
        ok_f &= lo_ok and hi_ok
        rows.append(f"{j} at {st}: {v[0]} .. {v[1]} ({v[2]} | {v[3]})")
    check('first contact of any insert along each joint (find_limits, occurrences = the inserts, against = all other bodies, the seat pair '
          f'insert / own phalanx excluded): at or past the {"capped " if cap else ""}v5 stops on both sides (MCP at PIP 0 and curled, CRANK at MCP 0 and 89.5, sway at '
          'MCP 0 and 45 / PIP 45)', ok_f, '; '.join(rows))
    # bump retention
    rows, ok_b = [], True
    bump_v = pd.bump_cone_v()
    for n in ins:
        v_ = [sum(q['volume_mm3'] for q in r[idx[('shift', n, sg)]]['interferences']) for sg in (1, -1)]
        un = [len(r[idx[('shift', n, sg)]]['unchecked']) for sg in (1, -1)]
        nb = len(pd.SLOT[ph_of[n]])
        ok = all(0 < q <= nb * bump_v for q in v_) and not any(un)
        ok_b &= ok
        rows.append(f"{n}: +Y {v_[0]:.3f}, -Y {v_[1]:.3f} mm3 ({nb} bump(s) x {bump_v:.3f}), unchecked {un}")
    check(f'seated = bumps in dimples: seated no overlap with the phalanx (poses above), moved {SHIFT} mm +Y or -Y it overlaps the phalanx by '
          f'more than 0 and at most n_bumps x the bump\'s volume (only the bumps meet the dimple walls; the tongues slide free)', ok_b, '; '.join(rows))
    # insertion path: the whole envelope + tongue (front features are inside the envelope) swept out along the piece's direction
    rows, ok_p = [], True
    for n in ins:
        ph, pc = ph_of[n], pc_of[n]
        y_lo, y_hi = pc['y']
        polys = [pd.envelope(ph)] + [pd.tongue_poly(ph, k) for k in pd.slots(ph)]
        Pp = np.vstack([np.asarray(q) for q in polys])
        lo, hi = Pp.min(0), Pp.max(0)
        g = np.mgrid[lo[0]:hi[0]:0.2, lo[1]:hi[1]:0.2].reshape(2, -1).T
        inside = np.zeros(len(g), bool)
        for q in polys:
            inside |= pd.inpoly(g, q) & (pd.dseg(g, q) > 0.05)
        g = g[inside]
        hits, nmesh = [], 0
        for hn, Th in T.items():
            if hn == n:
                continue
            mn, mx = Th.min(1), Th.max(1)
            sel = (mx[:, 0] >= lo[0]) & (mn[:, 0] <= hi[0]) & (mx[:, 2] >= lo[1]) & (mn[:, 2] <= hi[1])
            sel &= (mx[:, 1] >= y_lo) if pc['out'] > 0 else (mn[:, 1] <= y_hi)
            if not sel.any():
                continue
            nmesh += 1
            Ts = Th[sel]
            for x, z in g:
                t = ray_hits(Ts, (x, -60.0, z), (0.0, 1.0, 0.0)) - 60.0
                for a_, b_ in zip(t[0::2], t[1::2]):
                    if (pc['out'] > 0 and b_ > y_lo) or (pc['out'] < 0 and a_ < y_hi):
                        hits.append((hn, round(float(x), 2), round(float(z), 2), round(float(a_), 2), round(float(b_), 2)))
                        break
                if len(hits) > 5:
                    break
        ok_p &= not hits
        rows.append(f"{n} out {'+Y' if pc['out'] > 0 else '-Y'}: {len(g)} section points, {nmesh} bodies in reach: {hits[:3] or 'free'}")
    bn = {n: [pd.bump_numbers(ph_of[n], sect[n], '90A', k) for k in pd.slots(ph_of[n])] for n in ins}
    b0 = next(iter(bn.values()))[0]
    check('insertion: each insert piece\'s envelope + all tongues section (0.05 inside, bump left out) swept from its seat out along its own '
          'direction (one-piece +Y; split: half a +Y, half b -Y) is free in every other body incl. the other half (all parts fitted, straight '
          f"pose: inserts go on last); the bump rides {b0['ride_mm']} mm over the palm surface, deflecting {b0['deflection']} (drawn TPU snap)",
          ok_p, '; '.join(rows))
    ct = {ph: pd.contact(ph, sect[pieces_of[ph][0]]['frac']) for ph in pd.PH}
    check(f"contact estimate per phalanx (padsv5.contact: rigid indentation 1 mm, width 17.8; flat = whole front face (distal: chord of the "
          f"outer round), cylinder D30 = chord 2 sqrt(2 R_eff 1) capped at the face; x the design's touching share "
          f"{sect[ins[0]]['frac']}; wrap / buckling not modelled): ESTIMATE",
          all(v['flat'] > 0 and v['cyl'] > 0 for v in ct.values()), ct)
    check('snap bump numbers per bump and per insert piece (estimate, NEEDS PRINT TEST): skin-over-cell / plate model (padsv5.bump_numbers; '
          'every bump over a cell with its base 0.9 inside, asserted, except the middle: user 2026-12-10, bump on solid TPU, plate model), in '
          f"series with the TPU column under the bump, width 2 x bump base, E TPU {pd.E_TPU}, mu {pd.MU_TPU_PETG}, 45 deg bump flank; "
          "total = sum (all bumps leave their dimples together)",
          all(v['push_out_N'] > 0 for lst in bn.values() for v in lst),
          {n: ([(v['model'], v['push_out_N']) for v in lst], 'total 90A %.1f / 95A %.1f' % (sum(v['push_out_N'] for v in lst),
               pd.push_out(ph_of[n], sect[n], '95A')[1])) for n, lst in bn.items()})
    if pd.RECESS:
        rows, ok_r = [], True
        for ph, rc in pd.RECESS.items():
            got, want, rec, bb = drops[ph]
            Tm = T[info['phalanges'][ph]]
            wmin = (99.0, None)
            if ph != 'distal':
                pts = [((rc['x'] - 0.01, z), (1.0, 0.0), (0.0, 1.0), 75.0) for z in np.linspace(rc['z'][0] + 0.1, rc['z'][1] - 0.1, 25)]
                # step face (z0, x -8 .. rc x): fan between -Z and +X only; rays turning toward -X leave through the
                # outer palm face 0.1 away (outside air, not a void)
                s2 = math.sqrt(0.5)
                pts += [((x, rc['z'][0] - 0.01), (s2, -s2), (s2, s2), 45.0) for x in np.linspace(-pd.R + 0.1, rc['x'] - 0.1, 5)]
            else:
                pts = []
                for a in np.linspace(rc['a'][0] + 1.0, rc['a'][1] - 0.5, 30):
                    u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
                    q = pd.polar(rc['r'] - 0.01, a)
                    pts.append((q, (-u[0], -u[1]), (-u[1], u[0]), 75.0))
                pts += [((-rc['r'] + 0.01, z), (1.0, 0.0), (0.0, 1.0), 75.0) for z in np.linspace(rc['z'][0] + 0.1, rc['z'][1] - 0.05, 5)]
            sk = own_cut_test(ph, PCS)
            for q, nin, tt, hf in pts:
                for y in np.linspace(-8.8, 8.8, 9) + 0.137:
                    w = wall_fan(Tm, (q[0], y, q[1]), fan(nin, tt, hf, 7), sk)
                    if w < wmin[0]:
                        wmin = (w, (round(q[0], 2), round(y, 2), round(q[1], 2)))
            ok = rec > 0 and abs(got - want) <= max(0.01 * want, 0.5) and bb < 1e-3 and wmin[0] >= WALL_MIN
            ok_r &= ok
            rows.append(f"{ph}: recess area in the material x 18 = {rec:.2f} mm3 (in the drop {got:.2f} = {want:.2f}), bbox diff {bb:.4f}, "
                        f"recess face to the first void >= {wmin[0]:.2f} at {wmin[1]}")
        check(f'thin finger: the recess removes only its band (volume drop == recess area in the material x 18 + slots + dimples, bbox == v5b: '
              f'the palm x min stays -8 outside the band) and every recess face keeps >= {WALL_MIN} to the first void (ray fans +-75 deg, the step face '
              f'between -Z and +X, 9 y each; proximal step at z {pd.RECESS["proximal"]["z"][0]} over the crank room top z 74.84)', ok_r, '; '.join(rows))
    fist = pd.fist_check()
    pr_ = (L['PIP'][0], (cap + 0.5) if cap else L['PIP'][1])
    check(f'2D fist model (padsv5.fist_check, gap {pd.GAP}, PIP {pr_[0]:.2f} .. {pr_[1]:.2f}, DIP coupled): the envelopes clear',
          not fist, fist[:4] or 'clear')
    print(f'== {design}  {len(names)} bodies')
    for n_, ok, val in res:
        print(f"{'PASS' if ok else 'FAIL'}  {n_}\n        {val}")
    with open(os.path.join(scratch, f'{design}.verify.log'), 'w') as fh:
        for n_, ok, val in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {design}: {n_}  {val}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    return res


def merge():
    """Per concept folder: <folder>/cad/<log> from the per-design logs in the scratch folder (DESIGNS order); a missing
    one is a FAIL line. v5_pads -> pads.verify.log, v5_pads_thin -> pads_thin.verify.log."""
    ok_all = True
    for D, logname in ((gp.CDIR, 'pads.verify.log'), (gp.CDIR_THIN, 'pads_thin.verify.log')):
        lines, n_ok, n = [], 0, 0
        for d in gp.designs_in(D):
            p = os.path.join(ROOT, gp.SCRATCH, f'{d}.verify.log')
            if not os.path.exists(p):
                lines.append(f"FAIL  {d}: not verified (no log)\n")
                n += 1
                continue
            body_ = open(p).read().splitlines(True)[:-1]
            lines += body_
            n += len(body_)
            n_ok += sum(x.startswith('PASS') for x in body_)
        os.makedirs(os.path.join(ROOT, D, 'cad'), exist_ok=True)
        with open(os.path.join(ROOT, D, 'cad', logname), 'w') as fh:
            fh.writelines(lines)
            fh.write(f"{n_ok}/{n} PASS\n")
        print(f"{D}/cad/{logname}: {n_ok}/{n} PASS")
        ok_all &= n_ok == n
    return ok_all


if __name__ == '__main__':
    if '--merge' in sys.argv:
        sys.exit(0 if merge() else 1)
    designs = [a for a in sys.argv[1:]] or list(gp.DESIGNS)
    ok_all = True
    for d in designs:
        ok_all &= all(ok for _, ok, _ in main(d))
    sys.exit(0 if ok_all else 1)
