"""Check concept v5_pads_slim in SolidCraft.   python3 articulated_finger/tools/verify_v5_slim.py [design ...] [--merge]

Each design runs verify_v5_pads' checks (the slot / insert / envelope / stop / insertion / fist checks of concepts v5_pads and
v5_pads_thin), with the BARE slim finger (the same build without slots and dimples) as the reference body instead of v5b:
"volume drop == slots + dimples, bbox equal" then proves the pad cuts touch nothing else of the slim phalanges. Then the
slim checks (this file):
  S1 slim outline: every phalanx inside x -6 .. 6 except the R 8 knuckle humps on the back and (proximal) the MCP root
     below z 69 / 70 (lug bosses, heels: kept, user "Bumps below pads"); the distal tip R 6 (bbox and per-height extents
     of the bare STL);
  S2 walls of the slim faces: rays (fans +-60 deg) from the palm face x -6, the back face x +6 and the tip round r 6 into
     the BARE phalanges: >= 1.35 to the first void (crank room, DIP-link sweeps, arc slot, holes);
  S3 the re-fitted DIP link in 2D (generator numbers): pin-hole walls, arc slot web, link inside the outline;
  S4 DIP coupling driven in SolidCraft (MCP 0, crank over its range): DIP == the slim model (<= 0.3 deg) and within 3 deg of
     v5's coupling (user decision 2026-12-13);
  S5 MCP stops with everything in (find_limits, all bodies, PIP 0 and curled): v5's -2 / 90 by the heels / lips;
  S6 crank and curl model: transmission, horn ranges, B-ear swing, rod lengths (fingerv5.Lane.report asserts);
  S7 printability: islands.py in all six bed directions per slotted phalanx; the chosen direction (PRINT_DIR, my
     assumption) has none.
The dense collision scan with play is scan_v5_slim.py (its own log).
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v5_slim as s  # noqa: E402  (patches fingerlinks3 / gen_v5 / padsv5 on import)

s.patch_v5()
s.use_pads()
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5_pads as gp  # noqa: E402
import padsv5 as pd  # noqa: E402
import verify_v5_pads as vp  # noqa: E402

ROOT = f.ROOT
SCR = '.agent-state/20261213-v5-pads-slim/scratch'
LOG = f'{s.CDIR}/cad/pads_slim.verify.log'
WALL_MIN = 1.35
# bed-facing direction per slotted phalanx (my assumption, from the S7 six-direction scan 2026-12-13: the only island-free
# direction of the proximal is back down; middle palm down as v5b; distal back down as v5b). All three lie flat on a big
# face, layers square to X: flexion bending runs along the layers (user rule: layers never sheared)
PRINT_DIR = {'proximal': '+X back down', 'middle': '-X palm down', 'distal': '+X back down'}
DIRS = {'-X palm down': [-1, 0, 0], '+X back down': [1, 0, 0], '-Y side': [0, -1, 0], '+Y side': [0, 1, 0],
        '-Z root down': [0, 0, -1], '+Z tip down': [0, 0, 1]}


def cli(*a, **kw):
    return subprocess.run(vp.CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def build_bare(design):
    """The same finger without the pad interface (slot cuts off, no inserts): the reference body for verify_v5_pads."""
    saved = gp.hook
    gp.hook = lambda fn, ph: fn
    try:
        A, info = s.build(design)
    finally:
        gp.hook = saved
    js = os.path.join(SCR, f'{design}_bare.json')
    A.write(js)
    sc = js[:-5] + '.sc'
    cli('run', js, '--save', sc, check=True, stdout=subprocess.DEVNULL)
    names = [info['phalanges'][ph] for ph in pd.PH]
    stl = {}
    cm = []
    for n in names:
        rel = os.path.join(SCR, f'bare_{design}_{n}.stl')
        stl[n] = os.path.join(ROOT, rel)
        cm.append({"command": "file.export_stl", "params": {"path": rel, "bodies": [n], "quality": "fine"}})
    sp = os.path.join(SCR, f'{design}_bare_stl.json')
    json.dump(cm, open(os.path.join(ROOT, sp), 'w'))
    cli('run', sp, '--in', sc, check=True, stdout=subprocess.DEVNULL)
    return sc, info, stl


def build_untrimmed(design):
    """The same finger without the 12 mm trims and without the pad cuts (v5b outline, slim DIP link): S2's reference for
    openings that are there before the trim."""
    saved = (gp.hook, s.hook_trim)
    gp.hook = lambda fn, ph: fn
    s.hook_trim = lambda fn, ph: fn
    try:
        A, info = s.build(design)
    finally:
        gp.hook, s.hook_trim = saved
    js = os.path.join(SCR, f'{design}_untrimmed.json')
    A.write(js)
    sc = js[:-5] + '.sc'
    cli('run', js, '--save', sc, check=True, stdout=subprocess.DEVNULL)
    stl, cm = {}, []
    for ph in pd.PH:
        n = info['phalanges'][ph]
        rel = os.path.join(SCR, f'untrimmed_{design}_{n}.stl')
        stl[ph] = os.path.join(ROOT, rel)
        cm.append({"command": "file.export_stl", "params": {"path": rel, "bodies": [n], "quality": "fine"}})
    sp = os.path.join(SCR, f'{design}_untrimmed_stl.json')
    json.dump(cm, open(os.path.join(ROOT, sp), 'w'))
    cli('run', sp, '--in', sc, check=True, stdout=subprocess.DEVNULL)
    return stl


def v5_dip(pips):
    """v5's DIP(PIP) (fingerlinks3's original P1 / D1), closed form as tools/depth_v5_slim.py."""
    P = s._V5_LINK['P1']
    D = s._V5_LINK['D1']
    p1 = (P[0] * math.cos(math.radians(P[1])), P[0] * math.sin(math.radians(P[1])))
    d1 = (D[0] * math.cos(math.radians(D[1])), D[0] * math.sin(math.radians(D[1])))
    return _dip_curve(p1, d1, pips)


def _dip_curve(P, D, pips, lm=25.0):
    a = np.radians(np.asarray(pips, float))
    px, pz = P[0] * np.cos(-a) - P[1] * np.sin(-a), P[0] * np.sin(-a) + P[1] * np.cos(-a)
    dx, dz = px, pz - lm
    d = np.hypot(dx, dz)
    rD = math.hypot(*D)
    l_ = math.hypot(P[0] - D[0], P[1] - (lm + D[1]))
    g = np.arccos(np.clip((rD ** 2 + d ** 2 - l_ ** 2) / (2 * rD * d), -1, 1))
    base = np.arctan2(dz, dx)
    a0 = math.atan2(D[1], D[0])
    best = None
    for sg in (1, -1):
        dip = (np.degrees(base + sg * g - a0) + 180) % 360 - 180
        i0 = int(np.argmin(np.abs(np.asarray(pips))))
        if best is None or abs(dip[i0]) < abs(best[i0]):
            best = dip
    return best


def faces(ph):
    """Sample points on the slim faces of a phalanx with inward normal and tangent: (label, (x, z), n_in, t)."""
    zj = f.ZJ
    out = []
    if ph == 'proximal':
        palm = np.linspace(s.PALM_Z0 + 1.0, zj[1] - f.R - f.RG - 0.3, 40)        # up to the middle's cleared disc
        back = np.linspace(s.BACK_Z0 + 1.0, zj[1] - 5.6, 30)
    elif ph == 'middle':
        palm = np.linspace(zj[1] + f.R + f.RG + 0.3, zj[2] - f.R - f.RG - 0.3, 25)   # crease .. the distal's cleared disc
        back = np.linspace(zj[1] + 5.6, zj[2] - 5.6, 20)
    else:
        palm = np.linspace(zj[2] + f.R + f.RG + 0.3, zj[3] - s.HALF - 0.05, 12)
        back = np.linspace(zj[2] + 5.6, zj[3] - s.HALF - 0.05, 14)
    out += [('palm', (-s.HALF + 0.01, z), (1.0, 0.0), (0.0, 1.0)) for z in palm]
    if ph == 'proximal':      # the palm step face (z PALM_Z0, x -8 .. -6) over the crank room: rays between -Z and +X (thin finger's check)
        s2 = math.sqrt(0.5)
        out += [('step', (x, s.PALM_Z0 - 0.01), (s2, -s2), (s2, s2)) for x in np.linspace(-7.9, -6.1, 7)]
    out += [('back', (s.HALF - 0.01, z), (-1.0, 0.0), (0.0, 1.0)) for z in back]
    if ph == 'distal':
        tc = zj[3] - s.HALF
        for a in np.linspace(3.0, 177.0, 30):
            u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            out.append(('tip', (s.HALF * u[0] * 0.998, tc + s.HALF * u[1] * 0.998), (-u[0], -u[1]), (-u[1], u[0])))
    return out


def slim_checks(design, info, stl_bare, stl_slot, sc, stl_untrim):
    res = []

    def check(n, ok, val):
        res.append((n, bool(ok), val))
    T = {ph: vp.plates.read_stl(stl_bare[info['phalanges'][ph]]).astype(float) for ph in pd.PH}
    # S1 outline
    rows, ok1 = [], True
    for ph in pd.PH:
        V = T[ph].reshape(-1, 3)
        z0 = s.PALM_Z0 if ph == 'proximal' else -1e9
        zb = s.BACK_Z0 if ph == 'proximal' else -1e9
        pal = V[V[:, 2] > z0 + 0.05]
        if ph == 'proximal':                            # the PIP stop block (x -8.35, z 93 .. 99.1) is the one palm bump above the step
            blk = (pal[:, 2] >= s.PIP_STOP_Z0 - 0.02) & (pal[:, 2] <= s.stop_top() + 0.02) & (pal[:, 0] >= s.PIP_STOP_X0 - 0.02)
            pal = pal[~blk]
        xmin = float(pal[:, 0].min())
        hump = [f.ZJ[1]] if ph == 'proximal' else [f.ZJ[1], f.ZJ[2]] if ph == 'middle' else [f.ZJ[2]]
        bk = V[(V[:, 2] > max(zb, f.ZJ[2] if ph == 'distal' else -1e9) + 0.05)]   # distal: its root below the DIP is v5b's (spurs)
        r_h = np.min([np.hypot(bk[:, 0], bk[:, 2] - zj) for zj in hump], axis=0)
        outside_hump = bk[(r_h > s.HUMP + 0.02) & (bk[:, 0] > s.HALF + 0.02)]
        if ph == 'middle':                              # the ears for the dorsal link hang below the PIP (v5, kept)
            outside_hump = outside_hump[outside_hump[:, 2] > f.ZJ[1]]
        if ph == 'distal':
            tc = f.ZJ[3] - s.HALF
            top = V[V[:, 2] > tc]
            rt = float(np.hypot(top[:, 0], top[:, 2] - tc).max())
        else:
            rt = None
        ok = xmin >= -s.HALF - 0.02 and not len(outside_hump) and (rt is None or rt <= s.HALF + 0.02)
        ok1 &= ok
        rows.append(f"{ph}: palm x min {xmin:.3f} (z > {z0 if z0 > -1e8 else '-'}), back outside x 6 + humps R 8: {len(outside_hump)} vertices"
                    + (f", tip radius {rt:.3f}" if rt else ''))
    check(f'S1 slim outline (bare STLs): palm x >= -6 (proximal above the palm step z {s.PALM_Z0}: the lug bosses, MCP root and crank room stay below, user "Bumps below pads"; '
          f'except the PIP stop block x {s.PIP_STOP_X0} z {s.PIP_STOP_Z0} .. {s.stop_top():.2f}), '
          'back x <= 6 except inside the R 8 humps about the joint axes (proximal above z 70: heels / MCP root stay; middle: the dorsal-link '
          'ears below the PIP, v5), distal tip round R 6', ok1, '; '.join(rows))
    # S2 face walls: rays (x-z fan +-45 deg, 7 rays) from samples of each slim face (|y| <= 8.4) into the bare part. A sample
    # under WALL_MIN is waived only if the untrimmed (16 mm) part has the same opening: the same rays from the point 2 mm
    # further out (its x -8 / +8 face) also find less than WALL_MIN (crease edges, the crank room and dorsal-link channel
    # open on the back, notches round the humps: all v5b's). Everything else fails.
    Tu = {ph: vp.plates.read_stl(stl_untrim[ph]).astype(float) for ph in pd.PH}
    EDGE = 1.5

    def inside(TT, c):                                  # ray parity, a skew direction off the mesh's axis-aligned edges
        h = vp.ray_hits(TT, c, (0.31, 0.137, 0.9408))
        return int((h > 1e-6).sum()) % 2 == 1
    rows, ok2, waived, edges = [], True, {}, {}
    for ph in pd.PH:
        Tm = T[ph]
        worst, low = {}, []
        for lab, q, nin, t in faces(ph):
            for y in np.linspace(-8.4, 8.4, 13) + 0.037:
                fn_ = vp.fan(nin, t, 45.0, 7)
                w = vp.wall_fan(Tm, (q[0], y, q[1]), fn_)
                pt = (round(q[0], 2), round(float(y), 2), round(q[1], 2))
                if w >= WALL_MIN:
                    if w < worst.get(lab, (99.0,))[0]:
                        worst[lab] = (round(w, 2), pt)
                    continue
                if lab in ('palm', 'back'):
                    q16 = (q[0] - 2.0 * nin[0], y, q[1])
                    w16 = vp.wall_fan(Tu[ph], q16, fn_)
                    if w16 < WALL_MIN:
                        waived.setdefault((ph, lab), []).append((pt[2], pt[1]))
                        continue
                    # edge of an opening: the face itself is open within EDGE mm along it (same y), in the slim and in the
                    # untrimmed part alike: the thin spot is the wedge corner where the opening meets the outer face, not a
                    # membrane over a closed void (v5b has the same corner where the opening meets its x -8 / +8 face)
                    near = [(q[0], y, q[1] + sg * dz) for dz in np.arange(0.1, EDGE + 1e-9, 0.1) for sg in (-1, 1)]
                    op = next((c for c in near if not inside(Tm, c) and not inside(Tu[ph], c)), None)
                    if op is not None:
                        edges.setdefault((ph, lab), []).append((pt[2], pt[1], round(w, 2), round(op[2] - q[1], 1)))
                        continue
                low.append((lab, round(w, 2), pt))
        ok2 &= not low
        rows.append(f"{ph}: min where no v5b opening " + ', '.join(f"{k} {v[0]} at {v[1]}" for k, v in worst.items())
                    + (f"; UNDER {WALL_MIN}: {len(low)} samples, e.g. {low[:8]}" if low else ''))
    wv = '; '.join(f"{ph} {lab}: {len(v)} samples, z {min(z for z, _ in v):.1f} .. {max(z for z, _ in v):.1f}, |y| <= "
                   f"{max(abs(y) for _, y in v):.1f}" for (ph, lab), v in waived.items())
    ev = '; '.join(f"{ph} {lab}: {len(v)} samples, z {min(e[0] for e in v):.2f} .. {max(e[0] for e in v):.2f}, |y| <= "
                   f"{max(abs(e[1]) for e in v):.1f}, wall {min(e[2] for e in v)} .. {max(e[2] for e in v)}, open face "
                   f"{min(abs(e[3]) for e in v)} .. {max(abs(e[3]) for e in v)} mm away" for (ph, lab), v in edges.items())
    check(f'S2 walls behind the slim faces (bare STLs; fans +-45 deg from samples |y| <= 8.4 on the palm face x -6, back face x +6, the '
          f'proximal palm step and the tip r 6): >= {WALL_MIN} to the first void; left out: (a) openings the untrimmed 16 mm part has at '
          f'the same place (rays from its x -8 / +8 face), (b) wedge corners within {EDGE} mm of where such an opening meets the face '
          '(the face is open there in the slim and in the untrimmed part)', ok2,
          '; '.join(rows) + (f"; (a) v5b openings: {wv}" if wv else '') + (f"; (b) opening corners: {ev}" if ev else ''))
    # S3 DIP link in 2D
    p1, d1 = s.P1_SLIM, s.D1_SLIM
    rp, rd = math.hypot(*p1), math.hypot(*d1)
    web = rp - g_slot_half() - v5.PRESS / 2
    rim = s.HUMP - (rp + g_slot_half())
    d1_palm = d1[0] + s.HALF - v5.PRESS / 2
    d1_stub = rd - v5.PRESS / 2 - v5.TURN / 2
    p1_hump = s.HUMP - rp - v5.TURN / 2
    boss_palm = d1[0] - s.L2_BOSS + s.HALF
    zq_top = f.Z_MCP + max(s.M_B.Q[1] + 3.0, max(s.M_B.b_pt(s.CRANK_STOP[0] + (s.CRANK_STOP[1] + 6.0 - s.CRANK_STOP[0]) * j / 20)[1]
                                                    for j in range(21)) + 3.7)      # gen_v5.proximal's crank_room_up top
    q_palm = s.M_B.Q[0] - 2.5 - 0.35 + f.R                    # v5b crank room front to the x -8 face below the palm step
    q_step = s.PALM_Z0 - zq_top                                # crank room top to the palm step (x -6 face above it)
    ok3 = min(web, rim, d1_palm, d1_stub, p1_hump, q_palm, q_step) >= WALL_MIN - 1e-6 and boss_palm >= 0.2 - 1e-6
    check('S3 re-fitted DIP link (2D, generator numbers): middle tongue arc slot web to the PIP stub hole, arc slot rim to the R 8 hump, '
          'D1 hole to the distal palm face and to the DIP stub hole, P1 hole in the proximal cheek hump; v5b\'s crank room (front: Q round '
          f'2.5 + gap 0.35) to the x -8 face below the palm step and its top to the step: all >= {WALL_MIN}; the link\'s D1 boss stays >= 0.2 '
          'inside the palm face', ok3,
          dict(P1=p1, D1=d1, slot_web=round(web, 3), slot_rim=round(rim, 3), D1_palm=round(d1_palm, 3), D1_stub=round(d1_stub, 3),
               P1_hump=round(p1_hump, 3), crank_room_front_to_x8=round(q_palm, 3), crank_room_top=round(zq_top, 2),
               crank_room_top_to_step=round(q_step, 3), link_boss_palm=round(boss_palm, 3)))
    # S4 + S5 driven in SolidCraft
    kk = np.linspace(s.CRANK_STOP[0], s.CRANK_STOP[1], 12)
    P = vp.Poser()
    jl = {"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}}
    cm, idx = [], {}
    for k in kk:
        cm += P.goto((0.0, 0.0, float(k))) + [jl]
        idx[('k', float(k))] = len(cm) - 1
    L = v5.limits()
    foll = ("PIP", "DIP", "HORN0", "HORN1", "HORN2")
    set_f = [vp.lim_j("PIP", *L['PIP']), vp.lim_j("DIP", *L['DIP'])] + [vp.lim_j(f"HORN{k}", *L['HORN'][k]) for k in range(3)]
    for st in ((0.0, 0.0, 0.0), (0.0, 0.0, s.CRANK_STOP[1])):
        cm += P.goto(st)
        cm += [vp.lim_j(vp.INPUTS[k], P.cur[k], P.cur[k]) for k in (0, 2)] + [vp.lim_j("MCP", *L['MCP'])]
        cm += [{"command": "joint.limits", "params": {"joint": q}} for q in foll]
        ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout) if not idx.get('names') else None
        if ev:
            idx['names'] = [b['name'] for b in ev['bodies']]
        cm.append({"command": "joint.find_limits", "params": {"joint": "MCP", "refine": 0.05, "step": 1.0,
                                                               "occurrences": [f"{n}:1" for n in idx['names'] if n != 'frame_G']}})
        idx[('mcp', st)] = len(cm) - 1
        cm += set_f + [vp.lim_j("MCP", *P.lims[1])]
    sp = os.path.join(SCR, f'{design}.slim.json')
    json.dump(cm, open(os.path.join(ROOT, sp), 'w'))
    rf = os.path.join(ROOT, SCR, f'{design}.slim.result.json')
    pr = cli('run', sp, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
    assert pr.returncode == 0, (pr.stdout[-1500:], pr.stderr[-1500:])
    r = json.load(open(rf))
    assert len(r) == len(cm), (len(r), len(cm))
    vals = lambda x: {j['name']: j['values'][0]['value'] for j in x['joints'] if j.get('values')}  # noqa: E731
    rows, e_mod, e_v5, pips = [], 0.0, 0.0, []
    for k in kk:
        v = vals(r[idx[('k', float(k))]])
        pip, dip = v['PIP'], v['DIP']
        dm = m5.dip_of_pip(pip)
        d5 = float(v5_dip([pip])[0])
        e_mod, e_v5 = max(e_mod, abs(dip - dm)), max(e_v5, abs(dip - d5))
        pips.append(pip)
        rows.append(f"{pip:.1f}/{dip:.1f} (model {dm:.1f}, v5 {d5:.1f})")
    check(f'S4 DIP coupling driven (MCP 0, crank {s.CRANK_STOP[0]} .. {s.CRANK_STOP[1]}, 12 poses): DIP == slim model (<= 0.3 deg), within 3 deg of v5\'s '
          'coupling (user decision 2026-12-13), PIP reaches -2 .. 92.8 (+-0.3)',
          e_mod <= 0.3 and e_v5 <= 3.0 and min(pips) <= -1.7 and max(pips) >= 92.5,
          f"max |DIP - model| {e_mod:.3f}, max |DIP - v5| {e_v5:.2f}; PIP/DIP: " + ', '.join(rows))
    short = lambda q: (tuple(sorted(n_.rsplit('_', 1)[0] for n_ in (q.get('a', '?'), q.get('b', '?')))) if isinstance(q, dict) else q)  # noqa: E731
    rows, ok5 = [], True
    for st in ((0.0, 0.0, 0.0), (0.0, 0.0, s.CRANK_STOP[1])):
        x = r[idx[('mcp', st)]]['values'][0]
        lo, hi = x['min'], x['max']
        ok = lo is not None and hi is not None and abs(lo - v5.MCP_STOP[0]) <= 0.3 and abs(hi - v5.MCP_STOP[1]) <= 0.3
        ok5 &= ok
        rows.append(f"crank {st[2]:.2f}: {lo} .. {hi} by {short(x.get('min_by'))} | {short(x.get('max_by'))}")
    check(f'S5 MCP stops with every body in (find_limits, PIP 0 and curled): {v5.MCP_STOP} (+-0.3), nothing of the slim parts first',
          ok5, '; '.join(rows))
    # S6 model
    rep = s.M_B.report()
    ma = v5_report()
    bx = max(s.M_B.b_pt(s.CRANK_STOP[0] + (s.CRANK_STOP[1] - s.CRANK_STOP[0]) * j / 40)[0] for j in range(41))
    check('S6 curl crank model (fingerv5.Lane.report asserts pass: every corner reached, horn-to-rod cos > 0.4, curl-rod-to-crank cos > 0.25): '
          'numbers vs v5b', True,
          {'Q': rep['crank pivot Q'], 'crank stroke PIP 90': rep['crank stroke for PIP 90'], 'v5b stroke': ma['crank stroke for PIP 90'],
           'curl rod/crank cos': rep['worst curl-rod-to-crank transmission (cos), 27 poses'], 'v5b': ma['worst curl-rod-to-crank transmission (cos), 27 poses'],
           'horn 2 range': rep['horn 2 range about mid stroke'], 'v5b horn 2': ma['horn 2 range about mid stroke'],
           'curl tip force stall N': rep['tip force curl (stall N) at PIP 10 / 45 / 80, MCP 0'], 'v5b': ma['tip force curl (stall N) at PIP 10 / 45 / 80, MCP 0'],
           'rod lengths': rep['rod lengths (lug -Y, lug +Y, curl)'], 'B ear max x': round(bx, 2), 'dorsal link': rep['dorsal link']})
    # S7 printability, six directions
    rows, ok7, table = [], True, {}
    for ph in pd.PH:
        n = info['phalanges'][ph]
        free = []
        for lab, dv in DIRS.items():
            r_ = subprocess.run([sys.executable, 'tools/islands.py', stl_slot[n], *[str(v) for v in dv]], cwd=ROOT, capture_output=True, text=True)
            isl = [ln for ln in r_.stdout.splitlines() if ln.startswith('island')]
            table[(ph, lab)] = len(isl) if r_.returncode == 0 else f'exit {r_.returncode}'
            if r_.returncode == 0 and not isl:
                free.append(lab)
        pick = PRINT_DIR.get(ph)
        ok = pick is not None and pick in free
        ok7 &= ok
        rows.append(f"{ph}: islands per direction {({lab: table[(ph, lab)] for lab in DIRS})}; island-free {free}; chosen {pick}")
    check('S7 printability: islands.py (0.25 grid, 0.2 layers) on each slotted phalanx in all six bed directions; the chosen direction '
          '(PRINT_DIR, my assumption) has 0 floating regions', ok7, '; '.join(rows))
    return res


def pillow_checks(design):
    """P1 (pillow designs only): the fist check on the REAL insert outlines (verify_v5_pads' fist check uses the box
    envelope), every outline inside its box envelope with the back face / tongue side unchanged, crown as designed, and
    the curl numbers against the box (pillowpads.study, closed-form DIP past the PIP stop)."""
    import pillowpads as pp
    key = s.DESIGNS[design][0]
    P = pp.PILLOWS[key]
    res = []
    secs = pp.sections_of(key)
    fist = pd.fist_check(secs)
    inside, back = {}, {}
    for i, ph in enumerate(pd.PH):
        o = pd.samples(secs[i], 0.05)
        env = pd.envelope(ph)
        inside[ph] = bool((pd.inpoly(o, env) | (pd.dseg(o, env) < 0.02)).all())
        # the back side (envelope points within 0.6 of the phalanx outline, i.e. seat faces + tongue roots) is in the outline
        eb = pd.samples(env, 0.05)
        near = eb[pd.core(i, eb, pd.SEAT + 0.6)]
        back[ph] = round(float((pd.inpoly(near, secs[i]) | (pd.dseg(near, secs[i]) < 0.02)).mean()), 4)
    cr = {ph: s._with_r(lambda p_: pp.crown_report(p_, P['crown'], P['r_end']))(ph) for ph in pd.PH}
    crown_ok = all(abs(cr[ph]['centre'] - pd.DEPTH[ph]) <= 0.02 and min(cr[ph]['corner lo'], cr[ph]['corner hi']) <= pd.DEPTH[ph] - pp.crown_of(P['crown'], ph) + 0.02
                   for ph in ('proximal', 'middle')) and abs(cr['distal']['max'] - pd.DEPTH['distal']) <= 0.02
    st = pp.study(('box', key))
    b, q = st['box'], st[key]
    gain = (q['pip_at_touch'] or 999) - b['pip_at_touch']
    ok = not fist and all(inside.values()) and all(v >= 0.999 for v in back.values()) and crown_ok and gain > 0 \
        and all(q['pad_gaps_at_stop'][k] >= b['pad_gaps_at_stop'][k] for k in b['pad_gaps_at_stop'])
    res.append((f"P1 pillow {key} (crown {P['crown']}, corners R {P['r_end']}): fist check on the real outlines clear (gap {pd.GAP}, to the PIP stop + 0.5); "
                "outlines inside the box envelope with the whole back side kept (seat faces, tongue roots: share of envelope points within 0.6 of "
                "the phalanx that lie in the outline = 1); peak depth = the box depth, front corners lower by >= the crown; pads touch later "
                "and every pad-to-pad gap at the stop (PIP 92.8) >= the box's (pillowpads.study, 2D, closed-form DIP past the stop)", ok,
                dict(fist=fist[:3] or 'clear', inside=inside, back_kept=back, depth=cr,
                     box=dict(pad_gaps_at_stop=b['pad_gaps_at_stop'], pip_at_touch=b['pip_at_touch'], pip_at_gap04=b['pip_at_gap'], first=b['first_pair_touch'], area=b['area']),
                     pillow=dict(pad_gaps_at_stop=q['pad_gaps_at_stop'], pip_at_touch=q['pip_at_touch'], pip_at_gap04=q['pip_at_gap'],
                                 first=q['first_pair_touch'], first_at_gap04=q['first_pair_gap'], area=q['area']),
                     touch_gain_deg=round(gain, 2))))
    return res


def g_slot_half():
    return v5.g.SLOT_D / 2


def v5_report():
    """v5b's own model numbers (unpatched Lane, as gen_v5 builds it) for the comparison."""
    sa = [dict(y=6.2, z=-55.0, r=10.5, mid=180.0, xe=v5.XE_K), dict(y=-6.2, z=-38.5, r=10.5, mid=0.0, xe=v5.XE_K),
          dict(y=6.2, z=-22.0, r=6.5, mid=180.0, xe=-0.3)]
    return m5.Lane('V5', sa, Y_L=8.5, pitch=28.0, R_E=9.0).report()


def main(design):
    os.makedirs(os.path.join(ROOT, SCR), exist_ok=True)
    gp.SCRATCH = SCR
    sc_bare, info_b, stl_bare = build_bare(design)
    vp.V5B_SC = sc_bare
    vp.V5B_NAMES = {ph: info_b['phalanges'][ph] for ph in pd.PH}
    od = {info_b['phalanges'][ph].split('_')[0]: (DIRS[PRINT_DIR[ph]] if PRINT_DIR.get(ph) else [1, 0, 0]) for ph in pd.PH}
    op = os.path.join(ROOT, SCR, 'print_orient.json')
    json.dump(od, open(op, 'w'))
    vp.V5B_ORIENT = op
    vp.M = v5.M
    path, info = s.write(design)
    key, pieces = gp.setup(design)
    L0 = v5.limits()
    res = vp._main(design, None, info, path, key, pieces, None, L0)
    sc = os.path.join(ROOT, path[:-5] + '.sc')
    stl_slot = {n: os.path.join(ROOT, SCR, f"stl_{design}_{n}.stl") for n in info['phalanges'].values()}
    res2 = slim_checks(design, info, stl_bare, stl_slot, sc, build_untrimmed(design))
    if design in s.PILLOW_DESIGNS:
        res2 += pillow_checks(design)
    # the pad verifier's v5b wording: its "v5b body" is the bare slim body here, its print check uses PRINT_DIR
    res = [(n.replace('v5b body', 'bare slim body (same build without the pad cuts)').replace('keep every v5 interface', 'keep every slim interface'), ok, v)
           for n, ok, v in res if not n.startswith('thin finger: the recess')] + res2
    for n_, ok, val in res2:
        print(f"{'PASS' if ok else 'FAIL'}  {n_}\n        {val}")
    with open(os.path.join(ROOT, SCR, f'{design}.verify.log'), 'w') as fh:
        for n_, ok, val in res:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {design}: {n_}  {val}\n")
        fh.write(f"{sum(ok for _, ok, _ in res)}/{len(res)} PASS\n")
    return res


def merge():
    lines, n_ok, n = [], 0, 0
    for d in s.DESIGNS:
        p = os.path.join(ROOT, SCR, f'{d}.verify.log')
        if not os.path.exists(p):
            lines.append(f"FAIL  {d}: not verified (no log)\n")
            n += 1
            continue
        body_ = open(p).read().splitlines(True)[:-1]
        lines += body_
        n += len(body_)
        n_ok += sum(x.startswith('PASS') for x in body_)
    with open(os.path.join(ROOT, LOG), 'w') as fh:
        fh.writelines(lines)
        fh.write(f"{n_ok}/{n} PASS\n")
    print(f"{LOG}: {n_ok}/{n} PASS")
    return n_ok == n


if __name__ == '__main__':
    if '--merge' in sys.argv:
        sys.exit(0 if merge() else 1)
    ok_all = True
    for d in [a for a in sys.argv[1:]] or list(s.DESIGNS):
        ok_all &= all(ok for _, ok, _ in main(d))
    sys.exit(0 if ok_all else 1)
