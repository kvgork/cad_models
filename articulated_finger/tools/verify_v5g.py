"""Verify the v5g kit (GRIP-9041: the v5d finger with 12 mm slim phalanges and slide-in TPU pads) on BOTH bases.

    python3 articulated_finger/tools/verify_v5g.py [--manual-only | --servo-only]

1. Manual base (the kit script, v5g_slim-pads/cad/GRIP-9041_assy-finger-slim-pads.json): verify_v5d.main() runs on
   gen_v5g's build unchanged (every v5d check: joints, model, stops by find_limits, 16 poses exact interference of every
   body (pads included), threaded stacks, dowel seats, ball-joint swing, dowel insertion paths), with v5g's own
   extra checks in place of v5d's (extra_manual): exports of the kit, the kept v5d parts are v5d's solids, islands in the
   print_orient direction, fork bed-edge gaps, fasteners.json, print list (base = reference), the slim outline (concept
   check S1), DIP coupling within 3 deg of v5 (user rule 2026-12-13), walls at the pad slots and between the own cuts
   (concept v5_pads checks on the v5g STLs), the fist check on the real pad outlines, and the pad checks in SolidCraft
   (pad_script): all 12 pads seated in their own slots (copies of the parked ones moved back), bump retention (+-1 mm),
   every pillow inside the mounted lattice pad (exact), slide-out path along +Y, pads at the fist poses (PIP 92.5).
   Log: v5g_slim-pads/cad/GRIP-9041_assy-finger-slim-pads.verify.log.
2. Servo base (gen_v5g --servo: the same finger on v5f's base, a check script in .agent-state, no exports):
   verify_v5f.main() on it, with extra_servo (fork bed-edge gaps to GRIP-0216, the servo base's parts == v5f's solids).
   Log: v5g_slim-pads/cad/GRIP-9041_assy-finger-slim-pads.servo-base.verify.log.
The dense collision scans with play are scan_v5g.py (own logs).
"""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v5g as gg  # noqa: E402   (FIRST: gen_v5_slim patches fingerlinks3 / padsv5)
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5_slim as sl  # noqa: E402
sl.use_pads()                 # padsv5 = the slim envelope set also before the build runs (slot frames, fist)
import gen_v5d as gd  # noqa: E402
import gen_v5f as gf  # noqa: E402
import gen_v5m as vm  # noqa: E402
import numpy as np  # noqa: E402
import padsv5 as pd  # noqa: E402
import pillowpads as pp  # noqa: E402
import verify_v5d as vd  # noqa: E402
import verify_v5f as vf  # noqa: E402
import verify_v5_pads as vp  # noqa: E402
sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import plates  # noqa: E402
import printlist  # noqa: E402

ROOT = f.ROOT
SCRATCH = os.environ.get('V5G_SCRATCH', os.path.join(ROOT, '.agent-state', 'v5g', 'verify'))
ISL_CACHE = os.path.join(ROOT, '.agent-state', 'v5g', 'islands_cache.json')
V5D_DIR, V5F_DIR = 'articulated_finger/v5d_metal-hardware', 'articulated_finger/v5f_metal-servo'
LOG = f"{gg.VDIR}/cad/{f.parts.fname(gg.ASSY)}.verify.log"
LOG_SERVO = f"{gg.VDIR}/cad/{f.parts.fname(gg.ASSY)}.servo-base.verify.log"
SHIFT = 1.0                     # bump retention: pad copy moved this far along Y
OUT_STEP, OUT_N = 1.5, 13       # slide-out path: copies every 1.5 mm along +Y up to 19.5 (the pad is 17.8 long)
PIP_FIST = 92.5                 # pads at the fist: PIP just inside the stop (92.8)
WALL_MIN = 1.35


def cli(*a, **kw):
    return subprocess.run(vd.CAP + ['solidcraft-cli', *a], cwd=ROOT, **kw)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def islands(stl, d):
    """tools/islands.py, cached by STL sha + direction: (islands, ok)."""
    cache = json.load(open(ISL_CACHE)) if os.path.exists(ISL_CACHE) else {}
    key = f"{sha(stl)}:{','.join(str(v) for v in d)}"
    if key not in cache:
        pr = subprocess.run(vd.CAP + [sys.executable, 'tools/islands.py', stl, *map(str, d)], cwd=ROOT, capture_output=True, text=True)
        lines = pr.stdout.strip().splitlines()
        isl = [ln for ln in lines if ln.startswith('island')]
        cache[key] = (isl, pr.returncode == 0 and len(isl) == len(lines))
        json.dump(cache, open(ISL_CACHE, 'w'), indent=0)
    return cache[key]


def pads_all():
    """[(tag, ph, body name, PN)] of the 12 pads (build order)."""
    out = []
    for tag, key, pns, _, _ in gg.PAD_SETS:
        for ph in pd.PH:
            out.append((tag, ph, f"{f.parts.fname(pns[ph])}_{gg.pad_inst(tag, ph)}", pns[ph]))
    return out


def phalanx(ph):
    return f"{f.parts.fname(gg.PN_SLIM[ph])}_{gg.PH_KEY[ph]}"


def pad_script(info, sc):
    """SolidCraft run on the built .sc: pads seated / shifted / inside the lattice / slid out / at the fist poses."""
    cm, idx = [], {}
    lat = {ph: n for tag, ph, n, _ in pads_all() if tag == gg.MOUNTED}
    for tag, ph, n, _ in pads_all():
        back = (0.0, 0.0) if tag == gg.MOUNTED else (-gg.PARK_DX, -gg.PARK_DY[tag])
        for sh in (0.0, SHIFT, -SHIFT):
            cn = f"chk_{n}_{'0' if sh == 0 else ('p' if sh > 0 else 'n')}"
            cm += [{"command": "solid.move", "params": {"bodies": [n], "translate": [back[0], back[1] + sh, 0], "copy": True,
                                                        "body_name": cn, "name": f"mv_{cn}"}},
                   {"command": "inspect.interference", "params": {"bodies": [cn], "against": [phalanx(ph)]}}]
            idx[('shift', n, sh)] = len(cm) - 1
            if sh == 0 and tag != gg.MOUNTED:
                cm.append({"command": "inspect.interference", "params": {"bodies": [cn], "against": [lat[ph]]}})
                idx[('inside', n)] = len(cm) - 1
            if sh == 0:
                cm.append({"command": "inspect.clearance", "params": {"bodies": [cn], "against": [phalanx(ph)], "nearest": 1}})
                idx[('seat', n)] = len(cm) - 1
        outs = []
        for k in range(1, OUT_N + 1):
            cn = f"out_{n}_{k}"
            outs.append(cn)
            cm.append({"command": "solid.move", "params": {"bodies": [n], "translate": [back[0], back[1] + k * OUT_STEP, 0], "copy": True,
                                                           "body_name": cn, "name": f"mv_{cn}"}})
        others = [b for b in info['names'] if b != n and not b.startswith(('chk_', 'out_')) and b not in info['parked']]
        cm.append({"command": "inspect.interference", "params": {"bodies": outs, "against": others}})
        idx[('out', n)] = len(cm) - 1
        cm.append({"command": "solid.remove", "params": {"bodies": outs, "name": f"rm_out_{n}"}})
    # the mounted pads at the fist (PIP just inside the stop), sway 0 / sides, MCP 0 and 89.5
    goto = vd.poser(info['info'])[1]
    mf = v5.MCP_STOP[1] - vd.IN
    mounted = list(lat.values())
    rest = [b for b in info['names'] if b not in mounted and b not in info['parked']]
    for st in [(0.0, 0.0, PIP_FIST), (0.0, mf, PIP_FIST), (15.0, 20.0, PIP_FIST), (-15.0, 20.0, PIP_FIST), (0.0, 45.0, PIP_FIST)]:
        cm += goto(vd.M.inverse(*st))
        cm += [{"command": "joint.list", "params": {"exclude_rigid": True, "quiet": True}},
               {"command": "inspect.interference", "params": {"bodies": mounted, "against": rest}},
               {"command": "inspect.clearance", "params": {"bodies": mounted, "against": rest, "nearest": 2}}]
        idx[('fist', st)] = len(cm) - 3
    p = os.path.join(SCRATCH, 'v5g.pads.json')
    with open(p, 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in cm) + '\n]\n')
    if _cache_ok('v5g.pads', p, sc):
        r = json.load(open(os.path.join(SCRATCH, 'v5g.pads.cached.results.json')))     # same script on the same build: reuse
        print('reuse: v5g.pads.json and the build identical to the cached run, results reused', flush=True)
        REUSED.append('v5g.pads.json (pads seated / shifted / inside / slide-out / fist)')
    else:
        with tempfile.TemporaryDirectory() as td:
            rf = os.path.join(td, 'r.json')
            pr = cli('run', p, '--in', sc, '--results', '--json-out', rf, capture_output=True, text=True)
            assert pr.returncode == 0, (pr.stdout[-1500:], pr.stderr[-1500:])
            r = json.load(open(rf))
            _cache_store('v5g.pads', p, rf, sc)
    assert len(r) == len(cm), (len(r), len(cm))
    json.dump(r, open(os.path.join(SCRATCH, 'v5g.pads.results.json'), 'w'))
    return r, idx


def mesh_inside(pn, pn_lat, park):
    """Pillow pad inside the lattice pad, from the exports (parked pad moved back by the park offset): every pillow triangle
    centroid set 0.02 inward (the scan's mesh tolerance) lies inside the lattice mesh (winding > 0.5). Vertices are not tested:
    on the shared faces they sit on the lattice surface (winding 0 ... 0.5 by corner angle and chord sag)."""
    import scan_mesh
    ex = os.path.join(ROOT, gg.VDIR, 'exports')
    sp, sl_ = (os.path.join(ex, f.parts.export(q, 'X1', 'stl')) for q in (pn, pn_lat))
    cf = os.path.join(SCRATCH, 'mesh_inside_cache.json')
    cache = json.load(open(cf)) if os.path.exists(cf) else {}
    key = f"{sha(sp)}:{sha(sl_)}:{park[0]},{park[1]}"
    if key in cache:
        return tuple(cache[key])
    P = plates.read_stl(sp).astype(float).reshape(-1, 3, 3) - [park[0], park[1], 0.0]
    L = plates.read_stl(sl_).astype(float).reshape(-1, 3, 3)
    nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    ar = np.linalg.norm(nrm, axis=1)
    keep = ar > 1e-9
    c = P[keep].mean(1) - 0.02 * nrm[keep] / ar[keep, None]
    w = np.concatenate([scan_mesh.winding(c[i:i + 2000], L) for i in range(0, len(c), 2000)])
    res = (bool(w.min() > 0.5), f"all {len(c)} pillow triangle centroids 0.02 inward inside the lattice pad (min winding {w.min():.3f})")
    cache[key] = res
    json.dump(cache, open(cf, 'w'), indent=0)
    return res


def pad_checks(check, info, sc):
    r, idx = pad_script(info, sc)
    vol = info['vol']
    bump_v = pd.bump_cone_v()
    seat, shift, inside, out = [], [], [], []
    lat_n = {ph: n for tag, ph, n, _ in pads_all() if tag == gg.MOUNTED}
    lat_pn = {ph: pn for tag, ph, _, pn in pads_all() if tag == gg.MOUNTED}
    ok_seat = ok_shift = ok_in = ok_out = True
    for tag, ph, n, pn in pads_all():
        x0 = r[idx[('shift', n, 0.0)]]
        near = [d['distance_mm'] for lst in r[idx[('seat', n)]]['nearest'].values() for d in lst]
        g0 = min(near) if near else None
        ok = not x0['interferences'] and not x0['unchecked'] and g0 is not None and g0 >= 0.08
        ok_seat &= ok
        seat.append(f"{tag}{gg.PH_KEY[ph]} {g0 if g0 is None else round(g0, 3)}")
        nb = len(pd.SLOT[ph])
        v_ = [sum(q['volume_mm3'] for q in r[idx[('shift', n, sh)]]['interferences']) for sh in (SHIFT, -SHIFT)]
        un = [len(r[idx[('shift', n, sh)]]['unchecked']) for sh in (SHIFT, -SHIFT)]
        ok = all(0 < q <= nb * bump_v * 1.02 for q in v_) and not any(un)
        ok_shift &= ok
        shift.append(f"{tag}{gg.PH_KEY[ph]} +Y {v_[0]:.3f} / -Y {v_[1]:.3f}")
        if tag != gg.MOUNTED:
            xi = r[idx[('inside', n)]]
            vi = sum(q['volume_mm3'] for q in xi['interferences'])
            if xi['unchecked'] and not xi['interferences']:
                # the exact boolean fails on the shared tip-wrap faces ("keeps faces that bound no material"): mesh proof instead
                ok, txt = mesh_inside(pn, lat_pn[ph], (gg.PARK_DX, gg.PARK_DY[tag]))
                inside.append(f"{tag}{gg.PH_KEY[ph]} boolean unchecked, mesh: {txt}")
            else:
                ok = abs(vi - vol[n]) <= 0.002 * vol[n] and not xi['unchecked']
                inside.append(f"{tag}{gg.PH_KEY[ph]} {vi:.1f} / {vol[n]:.1f}")
            ok_in &= ok
        xo = r[idx[('out', n)]]
        # a parked pad's copies start where the mounted lattice pad sits: that pad is not on the finger when this one is (and the
        # pillow lies inside it, check above), so the lattice pad of the same phalanx is left out for the parked sets
        skip = {lat_n[ph]} if tag != gg.MOUNTED else set()
        bad = [(q['a'], q['b'], round(q['volume_mm3'], 4)) for q in xo['interferences']
               if not ({q['a'], q['b']} & skip) and (not (q['b'] == phalanx(ph) or q['a'] == phalanx(ph)) or q['volume_mm3'] > nb * bump_v * 1.02)]
        unc = [u for u in xo['unchecked'] if not ({u['a'], u['b']} & skip)]
        ok_out &= not bad and not unc
        nt = len([q for q in xo['interferences'] if not ({q['a'], q['b']} & skip)])
        out.append(f"{tag}{gg.PH_KEY[ph]}: {nt} bump touches, bad {bad[:2]}, unchecked {len(unc)}"
                   + (f" (+{len(xo['unchecked']) - len(unc)} vs the lattice pad, left out)" if len(xo['unchecked']) > len(unc) else ''))
    check(f'12 pads seated in their own slots (parked sets: copies moved back by the park offset): no overlap with the slim phalanx, '
          f'drawn gap >= 0.08 (seat / dovetail fit {pd.SEAT} / {pd.FIT})', ok_seat, '; '.join(seat))
    check(f'bump retention: every pad moved {SHIFT} mm +Y or -Y overlaps its phalanx by more than 0 and at most n_bumps x the bump cone '
          f'({bump_v:.3f} mm3): only the bumps meet the dimple walls, the tongues slide free', ok_shift, '; '.join(shift))
    check('every pillow pad lies inside the mounted lattice pad of its phalanx (exact interference volume == the pillow\'s volume, '
          '+-0.2 %): the lattice pad is the box envelope, so every clearance of the mounted set holds for the pillows', ok_in, '; '.join(inside))
    check(f'slide-out path: each pad stepped out along +Y ({OUT_N} copies, {OUT_STEP} mm steps, finger straight, every part fitted) touches '
          'nothing but its own phalanx, and that only with the snap bump (overlap <= n_bumps x bump cone); parked sets: the mounted lattice '
          'pad of that phalanx left out (it is not on the finger when they are)', ok_out, '; '.join(out))
    rows, ok_f, worst = [], True, None
    for k, v in idx.items():
        if k[0] != 'fist':
            continue
        j = r[v]
        xi, xc = r[v + 1], r[v + 2]
        # each pad's own seat gap (drawn 0.1, checked >= 0.08 above) is left out: the fist check is pad vs every other body
        own = {lat_n[ph_]: phalanx(ph_) for ph_ in pd.PH}
        near = sorted((d['distance_mm'], a, d['body']) for a, lst in xc['nearest'].items() for d in lst if own.get(a) != d['body'])
        ok = not xi['interferences'] and not xi['unchecked'] and not xc['unchecked'] and near and near[0][0] >= 0.1
        ok_f &= bool(ok)
        got = {q['name']: round(q['values'][0]['value'], 1) for q in j['joints'] if q.get('values')}
        rows.append(f"{k[1]} (PIP {got.get('PIP')}, DIP {got.get('DIP')}): closest {near[0][0]:.3f} {near[0][1].split('_')[0]}/{near[0][2].split('_')[0]}")
    check(f'mounted pads at the fist (PIP {PIP_FIST}, MCP 0 / 20 sway +-15 / 45 / {v5.MCP_STOP[1] - vd.IN}): no overlap with anything, closest >= 0.1',
          ok_f, '; '.join(rows))


def slim_outline(check, stl):
    rows, ok1 = [], True
    for ph in pd.PH:
        V = plates.read_stl(stl[ph]).astype(float).reshape(-1, 3)
        z0 = sl.PALM_Z0 if ph == 'proximal' else -1e9
        zb = sl.BACK_Z0 if ph == 'proximal' else -1e9
        pal = V[V[:, 2] > z0 + 0.05]
        if ph == 'proximal':
            blk = (pal[:, 2] >= sl.PIP_STOP_Z0 - 0.02) & (pal[:, 2] <= sl.stop_top() + 0.02) & (pal[:, 0] >= sl.PIP_STOP_X0 - 0.02)
            pal = pal[~blk]
        xmin = float(pal[:, 0].min())
        hump = [f.ZJ[1]] if ph == 'proximal' else [f.ZJ[1], f.ZJ[2]] if ph == 'middle' else [f.ZJ[2]]
        bk = V[(V[:, 2] > max(zb, f.ZJ[2] if ph == 'distal' else -1e9) + 0.05)]
        r_h = np.min([np.hypot(bk[:, 0], bk[:, 2] - zj) for zj in hump], axis=0)
        outside = bk[(r_h > sl.HUMP + 0.02) & (bk[:, 0] > sl.HALF + 0.02)]
        if ph == 'middle':
            outside = outside[outside[:, 2] > f.ZJ[1]]
        rt = None
        if ph == 'distal':
            tc = f.ZJ[3] - sl.HALF
            top = V[V[:, 2] > tc]
            rt = float(np.hypot(top[:, 0], top[:, 2] - tc).max())
        ok = xmin >= -sl.HALF - 0.02 and not len(outside) and (rt is None or rt <= sl.HALF + 0.02)
        ok1 &= ok
        rows.append(f"{ph}: palm x min {xmin:.3f}, back vertices outside x 6 + R 8 humps {len(outside)}" + (f", tip radius {rt:.3f}" if rt else ''))
    check(f'slim outline (concept check S1 on the v5g STLs): palm x >= -6 (proximal above the palm step z {sl.PALM_Z0}, the PIP stop '
          f'block x {sl.PIP_STOP_X0} left out), back x <= 6 except the R 8 humps (proximal above z {sl.BACK_Z0}; middle: dorsal-link ears '
          'below the PIP), distal tip R 6 about z 146.5', ok1, '; '.join(rows))


def _dip_curve(P, D, pips, lm=25.0):
    """Closed-form DIP(PIP) of a DIP link P (proximal, from PIP) / D (distal, from DIP) (as verify_v5_slim)."""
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


def coupling(check):
    pol = lambda q: (q[0] * math.cos(math.radians(q[1])), q[0] * math.sin(math.radians(q[1])))   # noqa: E731
    pips = np.linspace(0.0, 92.8, 47)
    v5d_ = _dip_curve(pol(sl._V5_LINK['P1']), pol(sl._V5_LINK['D1']), pips)
    slim = _dip_curve(sl.P1_SLIM, sl.D1_SLIM, pips)
    tab = np.array([m5.dip_of_pip(p) for p in pips[pips <= 90.0]])
    e_tab = float(np.abs(tab - slim[:len(tab)]).max())
    d = float(np.abs(slim - v5d_).max())
    check('DIP coupling of the slim DIP link (P1 (0, 4.75) / D1 (-2.75, 4.5)): within 3 deg of v5\'s over PIP 0 .. 92.8 (user rule '
          '2026-12-13), and the model table the build drives by (fingerv5.dip_of_pip) == the closed-form four-bar (<= 0.05)',
          d <= 3.0 and e_tab <= 0.05, f"max |slim - v5| {d:.2f} deg; table vs closed form {e_tab:.4f}")


def slot_walls(check, stl):
    T = {ph: plates.read_stl(stl[ph]).astype(float) for ph in pd.PH}
    PCS = pd.PIECES['one']
    rows, ok_w = [], True
    for ph in pd.PH:
        Tm = T[ph]
        sk = vp.own_cut_test(ph, PCS)
        parts = []
        for k in pd.slots(ph):
            c0, nn, tt = pd.slot_frame(ph, k)
            dd = pd.slot_dims(ph, k)
            nin = (-nn[0], -nn[1])
            wmin = 99.0
            for a in np.linspace(-dd['bottom'] / 2 + 0.1, dd['bottom'] / 2 - 0.1, 7):
                for y in np.linspace(-8.8, 8.8, 7) + 0.137:
                    o = (c0[0] + a * tt[0] - (dd['depth'] + 0.01) * nn[0], y, c0[1] + a * tt[1] - (dd['depth'] + 0.01) * nn[1])
                    wmin = min(wmin, vp.wall_fan(Tm, o, vp.fan(nin, tt, 60.0, 5), sk))
            lips = []
            for sg in (1, -1):
                tdir = (sg * tt[0], sg * tt[1])
                w_ = 99.0
                for y in (-6.8 + 0.137, 0.137, 6.8 + 0.137, -3.4 + 0.137, 3.4 + 0.137):
                    o = (c0[0] + sg * (dd['bottom'] / 2 + 0.01) * tt[0] - (dd['depth'] - 0.05) * nn[0], y,
                         c0[1] + sg * (dd['bottom'] / 2 + 0.01) * tt[1] - (dd['depth'] - 0.05) * nn[1])
                    w_ = min(w_, vp.wall_fan(Tm, o, vp.fan(((tdir[0] + nin[0]) / math.sqrt(2), (tdir[1] + nin[1]) / math.sqrt(2)),
                                                            (nin[0] - tdir[0], nin[1] - tdir[1]), 45.0, 7), sk))
                lips.append(w_)
            p_, n_ = pd.bump_axis(ph, k)
            o = (p_[0] - (pd.DIMPLE['h'] + 0.01) * n_[0], PCS[0]['bump'], p_[1] - (pd.DIMPLE['h'] + 0.01) * n_[1])
            wd = vp.wall_fan(Tm, o, vp.fan((-n_[0], -n_[1]), (-n_[1], n_[0]), 75.0, 7), sk)
            ok_w &= min(wmin, wd, *lips) >= WALL_MIN
            parts.append(f"slot {k}: floor {wmin:.2f}, undercut corners {lips[0]:.2f} / {lips[1]:.2f}, dimple {wd:.2f}")
        rows.append(f"{ph}: " + '; '.join(parts))
    check(f'phalanx walls at every pad slot >= {WALL_MIN} to any void (v5_pads ray fans on the v5g STLs: behind each floor, beside both '
          'undercut corners, behind each dimple; the dowel holes of v5d are among the voids)', ok_w, ' | '.join(rows))
    rows, ok_c = [], True
    for ph in pd.PH:
        cw = pd.cut_walls(ph, 0.02)
        ok_c &= all(w >= th - 0.02 for _, w, th, _ in cw)
        rows.append(f"{ph}: " + ', '.join(f"{lab} {w:.2f}" for lab, w, th, _ in cw))
    check(f'walls between the own cuts (2D, generator polygons): slot / slot, slot / dimple >= {pd.WALL_USER} - 0.02 (user floor 1.2, 2026-12-10)',
          ok_c, ' | '.join(rows))


def fist(check):
    rows, ok = [], True
    for tag, key, _, _, _ in gg.PAD_SETS:
        secs = pp.sections_of(key) if key in pp.PILLOWS else None
        r = pd.fist_check(secs) if secs is not None else pd.fist_check()
        ok &= not r
        rows.append(f"{tag} ({key}): {'clear' if not r else r[:2]}")
    check(f'2D fist model (padsv5.fist_check, gap {pd.GAP}, PIP to the stop + 0.5, DIP by the slim link) on each set\'s real section '
          'outlines (lattice = the box envelope): no pad meets another pad or a phalanx', ok, '; '.join(rows))


def extra_manual(A, check):
    """v5g's checks in place of verify_v5d.extra_checks."""
    exp = os.path.join(ROOT, gg.VDIR, 'exports')
    kit = sorted({A.pn[k] for k, _ in A.comps if k not in gg.BASE_REF})
    base = sorted({A.pn[k] for k, _ in A.comps if k in gg.BASE_REF})
    miss = [f.parts.export(p, f.REV(p), e) for p in kit for e in ('step', 'stl', '3mf') if not os.path.exists(os.path.join(exp, f.parts.export(p, f.REV(p), e)))]
    extra = [p for p in base if any(n.startswith(p) for n in os.listdir(exp))]
    check(f'{len(kit)} kit parts exported (STEP, STL, 3MF): 9 finger parts ({len(gg.PN_SLIM)} new + {len(gg.SAME_AS_V5D)} of v5d\'s) + 11 pads; '
          f'the {len(base)} base parts (reference, v5d\'s manual base) are not exported here',
          not miss and not extra and len(kit) == 20, miss or extra or kit)
    rows = []
    for k in gg.SAME_AS_V5D:
        p = gd.PN_D[k]
        a = open(os.path.join(exp, f.parts.export(p, f.REV(p), 'stl')), 'rb').read()
        b = open(os.path.join(ROOT, V5D_DIR, 'exports', f.parts.export(p, f.REV(p), 'stl')), 'rb').read()
        rows.append((p, a == b or vd._same_mesh(a, b)))
    check("dorsal link GRIP-0272, crank plates GRIP-0273 / 0274, fork GRIP-0275 and cap GRIP-0204 are v5d's parts: STL byte-identical "
          "to v5d's export or the same solid (mesh volume within 1e-5, bbox within 1e-4 mm)", all(ok for _, ok in rows), rows)
    orient = {k: v for k, v in json.load(open(os.path.join(ROOT, gg.VDIR, 'print_orient.json'))).items() if not k.startswith('_')}
    isl = []
    for p in kit:
        lst, ok = islands(os.path.join(exp, f.parts.export(p, f.REV(p), 'stl')), orient[p])
        isl.append((p, len(lst), ok))
    check('no layer islands (tools/islands.py) in any kit part, each in its print_orient.json direction (pads included)',
          all(ok and n == 0 for _, n, ok in isl) and set(orient) == set(kit), isl)
    fk = os.path.join(exp, f.parts.export(gd.PN_D['fork'], 'X1', 'stl'))
    bg = vd.band_gaps(fk, os.path.join(ROOT, V5D_DIR, 'exports', f.parts.export('GRIP-0220', 'X1', 'stl')))
    check('fork journal bed edges: gap to the manual frame GRIP-0220 bore in the first layer bands >= 0.30 / 0.20 (drawn fit 0.10 below)',
          bg[0] >= 0.3 and bg[1] >= 0.2 and abs(bg[3] - 0.1) < 0.02, f'bands 0-0.2 / 0.2-0.4 / 0.4-0.6 / 0.6-0.8 mm: {bg}')
    fj = json.load(open(os.path.join(ROOT, gg.VDIR, 'fasteners.json')))
    got = {}
    for ln in fj['lines']:
        for it in ln['items']:
            for pn_ in __import__('re').findall(r'\((LIB-\d{4})\)', it):
                got[pn_] = got.get(pn_, 0) + ln['qty']
    want = gg.hardware_bom()
    check('fasteners.json (README BOM) == the purchased parts counted from the assembly script, per LIB part number, without the '
          'manual base\'s 3 lever screws + 3 washers (v5d\'s base hardware)', got == want,
          {k: (got.get(k), want.get(k)) for k in sorted(set(got) | set(want))})
    src, n = printlist.assembly_counts(os.path.join(ROOT, gg.VDIR, 'cad'))
    cm = json.load(open(os.path.join(ROOT, gg.VDIR, 'cad', src)))
    ref = sorted({x['params']['part_number'] for x in cm if x['command'] == 'component.metadata.set' and x['params'].get('bom_type') == 'reference'})
    want_n = {p: 1 for p in kit}
    want_n['GRIP-0333'] = 2
    check('print list (tools/printlist.py): every kit part once, GRIP-0333 twice (S5 and S7 share their proximal pad), 21 prints; '
          'the base (frame GRIP-0220, hand shafts GRIP-0276..0278, levers GRIP-0224 / 0236) is bom_type reference and not counted',
          dict(n) == want_n and ref == base and sum(n.values()) == 21, {'counted': dict(n), 'reference': ref})
    stl = {ph: os.path.join(exp, f.parts.export(gg.PN_SLIM[ph], 'X1', 'stl')) for ph in pd.PH}
    slim_outline(check, stl)
    coupling(check)
    slot_walls(check, stl)
    fist(check)
    sc = os.path.join(ROOT, LOG[:-len('.verify.log')] + '.sc')
    ev = json.loads(cli('eval', sc, capture_output=True, text=True, check=True).stdout)
    names = [b['name'] for b in ev['bodies']]
    parked = {n for tag, ph, n, _ in pads_all() if tag != gg.MOUNTED}
    pinfo = dict(names=names, parked=parked, vol={b['name']: b['volume_mm3'] for b in ev['bodies']}, info=INFO['info'])
    tpu = {}
    for tag, ph, n, pn in pads_all():
        tpu.setdefault(tag, []).append(round(pinfo['vol'][n] * 1.21e-3, 2))
    check('pad volumes (CAD) per set, proximal / middle / distal, as TPU grams at 1.21 g/cm3 (lattice: solid envelope, printed at 15 % '
          'gyroid: less) == the slim concept\'s pillow inserts S5 / S6 / S7 (1237.4 / 517.0 / 1389.6, 1139.9 / 504.1 / 1183.1, '
          '1237.4 / 504.6 / 1326.9 mm3, +-0.5)', all(abs(pinfo['vol'][n] - w) <= 0.5 for (tag, ph, n, _), w in zip(
              [q for q in pads_all() if q[0] != 'L'],
              [1237.4, 517.0, 1389.6, 1139.9, 504.1, 1183.1, 1237.4, 504.6, 1326.9])), tpu)
    pad_checks(check, pinfo, sc)


INFO = {}
REUSED = []
ASM_JSON = os.path.join(ROOT, gg.VDIR, 'cad', f"{f.parts.fname(gg.ASSY)}.json")


def _build_key(sc):
    """What a cached SolidCraft result belongs to: sha of the assembly script and of the built .sc it ran on."""
    return {'asm_json_sha': sha(ASM_JSON), 'sc_sha': sha(sc)}


def _cache_ok(stem, script, sc):
    """--reuse only when the check script is byte-identical to the cached one AND the assembly script and .sc shas equal the
    ones stored with the cache (SCRATCH/<stem>.cached.meta.json); otherwise SolidCraft runs."""
    cs, mp = (os.path.join(SCRATCH, f'{stem}.cached.{x}') for x in ('json', 'meta.json'))
    if '--reuse' not in sys.argv or not (os.path.exists(cs) and os.path.exists(mp)):
        return False
    same = open(cs, 'rb').read() == open(script, 'rb').read() and json.load(open(mp)) == _build_key(sc)
    if not same:
        print(f'reuse refused for {stem}: check script or build differs from the cache', flush=True)
    return same


def _cache_store(stem, script, results, sc):
    shutil.copyfile(script, os.path.join(SCRATCH, f'{stem}.cached.json'))
    shutil.copyfile(results, os.path.join(SCRATCH, f'{stem}.cached.results.json'))
    json.dump(_build_key(sc), open(os.path.join(SCRATCH, f'{stem}.cached.meta.json'), 'w'))


def _reuse_cli(orig):
    """--reuse: verify_v5d's big run is skipped when its script is byte-identical to the cached one (results of that run kept in
    SCRATCH/v5d.verify.cached.*); every other call goes to SolidCraft."""
    def run(*a, **kw):
        big = a[:1] == ('run',) and str(a[1]).endswith('v5d.verify.json') and '--json-out' in a and '--in' in a
        if big:
            sc_ = os.path.join(ROOT, a[a.index('--in') + 1])
            if _cache_ok('v5d.verify', os.path.join(ROOT, a[1]), sc_):
                shutil.copyfile(os.path.join(SCRATCH, 'v5d.verify.cached.results.json'), a[a.index('--json-out') + 1])
                print('reuse: v5d.verify.json and the build identical to the cached run, results reused', flush=True)
                REUSED.append('v5d.verify.json (joints, limits, 16-pose interference, stacks, dowels)')
                return subprocess.CompletedProcess(a, 0, '', '')
        pr = orig(*a, **kw)
        if big and pr.returncode == 0:
            _cache_store('v5d.verify', os.path.join(ROOT, a[1]), a[a.index('--json-out') + 1], os.path.join(ROOT, a[a.index('--in') + 1]))
        return pr
    return run


def manual():
    os.makedirs(SCRATCH, exist_ok=True)
    vd.SCRATCH = SCRATCH
    _write = gg.write

    def write():
        A, info, js = _write(False)
        INFO['info'] = info
        return A, info, js
    vd.gd = types.SimpleNamespace(**{k: getattr(gd, k) for k in dir(gd) if not k.startswith('__')})
    vd.gd.write = write
    vd.extra_checks = extra_manual
    vd.cli = _reuse_cli(vd.cli)
    ok = vd.main()
    if REUSED:
        lg = os.path.join(ROOT, gg.VDIR, 'cad', f"{f.parts.fname(gg.ASSY)}.verify.log")
        txt = open(lg).read()
        open(lg, 'w').write(f"# --reuse: SolidCraft results of an earlier run of the byte-identical check script on the same build (assembly script "
                            f"and .sc sha equal to those stored with the cache) reused for: {'; '.join(REUSED)} (cache in {os.path.relpath(SCRATCH, ROOT)})\n" + txt)
    return ok


def extra_servo(A, check):
    """In place of verify_v5f.extra_checks: the servo base's parts == v5f's solids, fork bed edges to GRIP-0216."""
    rows = []
    for k in gg.SERVO_REF:
        p = A.pn[k]
        a = open(os.path.join(ROOT, gg.SERVO_VDIR, 'exports', f.parts.export(p, 'X1', 'stl')), 'rb').read()
        b = open(os.path.join(ROOT, V5F_DIR, 'exports', f.parts.export(p, 'X1', 'stl')), 'rb').read()
        rows.append((p, a == b or vd._same_mesh(a, b)))
    check("the servo base in this check is v5f's: frame GRIP-0216 and horns GRIP-0304 / 0305 / 0306 are the same solids as v5f's exports "
          "(STL bytes, or mesh volume within 1e-5 and bbox within 1e-4 mm)", all(ok for _, ok in rows), rows)
    fk = os.path.join(ROOT, gg.VDIR, 'exports', f.parts.export(gd.PN_D['fork'], 'X1', 'stl'))
    bg = vd.band_gaps(fk, os.path.join(ROOT, V5F_DIR, 'exports', f.parts.export('GRIP-0216', 'X1', 'stl')))
    check('fork journal bed edges: gap to the servo frame GRIP-0216 bore in the first layer bands >= 0.30 / 0.20 (drawn fit 0.10 below)',
          bg[0] >= 0.3 and bg[1] >= 0.2 and abs(bg[3] - 0.1) < 0.02, f'bands 0-0.2 / 0.2-0.4 / 0.4-0.6 / 0.6-0.8 mm: {bg}')


def servo():
    os.makedirs(SCRATCH, exist_ok=True)
    vf.SCRATCH = os.path.join(SCRATCH, 'servo')
    os.makedirs(vf.SCRATCH, exist_ok=True)
    vf.gf = types.SimpleNamespace(**{k: getattr(gf, k) for k in dir(gf) if not k.startswith('__')})
    vf.gf.write = lambda: gg.write(True)
    vf.extra_checks = extra_servo
    ok = vf.main()
    shutil.copyfile(os.path.join(ROOT, gg.SERVO_VDIR, 'cad', f"{f.parts.fname(gg.ASSY)}.verify.log"), os.path.join(ROOT, LOG_SERVO))
    with open(os.path.join(ROOT, LOG_SERVO), 'r+') as fh:
        txt = ''.join(ln for ln in fh.read().splitlines(True) if not ln.startswith('# verify_v5g.py --servo-only'))
        fh.seek(0)
        fh.truncate()
        fh.write(f"# verify_v5g.py --servo-only: the v5g finger on v5f's servo base (gen_v5g --servo, script {gg.SERVO_VDIR}/cad/, "
                 f"sha {sha(os.path.join(ROOT, gg.SERVO_VDIR, 'cad', f.parts.fname(gg.ASSY) + '.json'))}); verify_v5f's checks\n" + txt)
    return ok


if __name__ == '__main__':
    ok = True
    if '--servo-only' not in sys.argv:
        ok &= bool(manual())
    if '--manual-only' not in sys.argv:
        ok &= bool(servo())
    sys.exit(0 if ok else 1)
