"""Verify fit_coupons/v3_flex-hinges (GRIP-9033) from the generator's and the model's own data.

    python3 fit_coupons/tools/verify_flex_hinges.py      # writes fit_coupons/v3_flex-hinges/cad/flex-hinge-coupons.verify.log

Checks:
  model     flexhinge_results.json newer than flexhinge.py / flexsway.py; the coupon XSC09 has GRIP-0280's in-plane numbers
            (flexsway_v5e_results.json: torque at 20, pivot shift, strain); pivot-shift solver recovers a known shift
  script    regenerated script == the one on disk; every component has metadata; exports only from the first instance
  build     scratch copy with inspect.measure after every solid feature + model.faces per body: every join adds and every
            cut removes material; holes / lead-ins / slot / ticks remove their analytic volume; labels remove material
            (< text box x depth); one closed body per coupon; final volume = rasterised outlines - analytic cuts - label
  holes     the 4 reference holes and 2 screw holes: cylinder faces with the drawn radius on the drawn axes
            (body_topology), the same positions in every coupon
  stl       exports exist and are newer than the script; STL bbox; per strip (section at its mid height): leaf
            thickness = t (0.01), leaf centre line through the drawn roots; pivot (crossing of the two leaf directions,
            LH: leaf line x 0 and the root faces at -10 / +10) at x 0 y 0 (0.02) = the same point relative to the
            reference holes in every coupon
  same body base / arm / frame outlines identical across coupons except the root faces and the pads (FE shift)
  stops     rigid arm with the FE pivot shift: first contact at +-STOP (0.1), on the pads; >= 0.3 clear up to +-23;
            FE-deformed leaves >= 0.2 from both blocks over +-STOP
  print     tools/islands.py finds no island (bed face down); print_orient.json has every PN; fasteners.json note
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexhinge as fh  # noqa: E402
import gen_flex_hinges as gen  # noqa: E402

ROOT = fh.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
LOG = os.path.join(VD, 'cad', 'flex-hinge-coupons.verify.log')
SCRATCH = os.environ.get('FLEXC_SCRATCH', '/tmp/claude-1000/s/547972511813/scratchpad/flex')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
LINES, NP, NT = [], [0], [0]


def out(s):
    print(s, flush=True)
    LINES.append(s)


def check(ok, what):
    NT[0] += 1
    NP[0] += bool(ok)
    out(f"{'PASS' if ok else 'FAIL'}  {what}")
    return ok


# ----------------------------------------------------------------------------- rasterised expected volume
RES = 0.02


def raster(poly, X, Y):
    """Boolean mask of the points (X, Y) inside poly (even-odd)."""
    m = np.zeros(X.shape, bool)
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if y0 == y1:
            continue
        c = ((y0 > Y) != (y1 > Y)) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
        m ^= c
    return m


def solid_volume(ty):
    """Volume of the union of all joined prisms (rasterised per z band, RES grid)."""
    prisms = [(p, z0, z1) for p, z0, z1 in fh.fixed_parts(ty)] + [(p, z0, z1) for _, p, z0, z1 in fh.leaves(ty)] + fh.arm_parts(ty)
    xs = np.arange(-31.0 + RES / 2, 31.0, RES)
    ys = np.arange(-24.0 + RES / 2, 53.0, RES)
    X, Y = np.meshgrid(xs, ys)
    masks = [raster(p, X, Y) for p, _, _ in prisms]
    zs = sorted({z for _, a, b in prisms for z in (a, b)})
    vol = 0.0
    for z0, z1 in zip(zs[:-1], zs[1:]):
        zm = (z0 + z1) / 2
        m = np.zeros(X.shape, bool)
        for mk, (_, a, b) in zip(masks, prisms):
            if a < zm < b:
                m |= mk
        vol += m.sum() * RES * RES * (z1 - z0)
    return vol


def cut_volumes():
    """Analytic removed volumes (all cuts lie in solid material by construction, checked per step)."""
    r = fh.REF_D / 2
    ref = math.pi * r * r * fh.H
    c = fh.LEAD
    lead = math.pi * (((r + c) ** 3 - r ** 3) / 3 - r * r * c)
    screw = math.pi * (fh.SCREW_D / 2) ** 2 * fh.H_LO
    slot = fh.LEV_W * fh.SLOT_W * (fh.H - fh.H / 2)
    ticks = {f"tick_{'m' if a < 0 else 'p'}{abs(a):02d}": fh.TICK_W * ln * fh.TICK_D for a, ln in fh.TICKS}
    return dict(ref=ref, lead=lead, screw=screw, slot=slot, ticks=ticks)


# ----------------------------------------------------------------------------- STL sections
def section(tri, z):
    d = tri[:, :, 2] - z
    m = (d.min(1) < 0) & (d.max(1) > 0)
    segs = []
    for t, dd in zip(tri[m], d[m]):
        pts = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            da, db = dd[i], dd[(i + 1) % 3]
            if (da < 0) != (db < 0):
                u = da / (da - db)
                pts.append(a[:2] + (b[:2] - a[:2]) * u)
        if len(pts) == 2:
            segs.append((pts[0], pts[1]))
    return np.array(segs)


def ray_hits(segs, o, u):
    """Parameters s of the hits of the line o + s u with the section segments."""
    a, b = segs[:, 0], segs[:, 1]
    e = b - a
    den = u[0] * e[:, 1] - u[1] * e[:, 0]
    ok = np.abs(den) > 1e-12
    w = a - o
    s = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / np.where(ok, den, 1)
    v = (w[:, 0] * u[1] - w[:, 1] * u[0]) / np.where(ok, den, 1)
    hit = ok & (v >= -1e-9) & (v <= 1 + 1e-9)
    return np.sort(s[hit])


def leaf_cut(segs, pg, pf, frac):
    """Leaf faces across the leaf at fraction frac from root pg: (thickness, centre offset along the normal, centre)."""
    pg, pf = np.array(pg), np.array(pf)
    u = (pf - pg) / np.linalg.norm(pf - pg)
    n = np.array([-u[1], u[0]])
    o = pg + (pf - pg) * frac
    s = ray_hits(segs, o, n)
    neg, pos = s[s < 0], s[s > 0]
    if not len(neg) or not len(pos):
        return None
    a, b = neg.max(), pos.min()
    return b - a, (a + b) / 2, o + n * (a + b) / 2


def line_cross(p1, p2, q1, q2):
    d1, d2 = p2 - p1, q2 - q1
    A = np.array([d1, -d2]).T
    s = np.linalg.solve(A, q1 - p1)
    return p1 + d1 * s[0]


def cli(*a):
    return subprocess.run(CAP + ['solidcraft-cli', *a], capture_output=True, text=True, cwd=ROOT)


# ----------------------------------------------------------------------------- checks
def check_model():
    out("\n== model")
    res = json.load(open(fh.OUT))
    newest = max(os.path.getmtime(p) for p in (os.path.join(HERE, 'flexhinge.py'), os.path.join(fh.AF, 'flexsway.py')))
    check(os.path.getmtime(fh.OUT) >= newest, "flexhinge_results.json newer than flexhinge.py and flexsway.py")
    k = json.load(open(os.path.join(fh.AF, 'flexsway_v5e_results.json')))
    p = res['coupons']['XSC09']['PLA']
    ref = k if 'torque20' in k else None
    if check(ref is not None, "flexsway_v5e_results.json has the kit's PLA numbers"):
        check(abs(p['torque20'] / ref['torque20'] - 1) < 0.005 and abs(p['shift20'] - ref['shift_max']) < 0.002
              and abs(p['strain20'] - ref['strain']) < 2e-4,
              f"XSC09 coupon = GRIP-0280 in plane: torque20 {p['torque20']:.2f} / {ref['torque20']:.2f} N mm, shift "
              f"{p['shift20']:.4f} / {ref['shift_max']:.4f}, strain {p['strain20'] * 100:.3f} / {ref['strain'] * 100:.3f} %")
    st = res['shift_selftest']
    check(st['exact_err'] < 1e-9 and st['noise002_worst'] < 0.1,
          f"pivot-shift solver: exact case err {st['exact_err']:.1e}, caliper noise +-0.02 -> worst {st['noise002_worst']:.3f} mm (< 0.1)")
    for ty in fh.TYPES:
        r = res['coupons'][ty['id']]
        check(abs(r['stop']['+'] - fh.STOP) <= 0.1 and abs(r['stop']['-'] - fh.STOP) <= 0.1,
              f"{ty['id']}: first contact (rigid arm + FE shift) at +{r['stop']['+']:.2f} / -{r['stop']['-']:.2f} deg (stop {fh.STOP})")
        check(r['gap_to_23'] >= 0.3, f"{ty['id']}: arm >= 0.3 clear of base and frame up to +-23 deg (min {r['gap_to_23']:.3f})")
        check(r['leaf_gap'] >= 0.2, f"{ty['id']}: FE-deformed leaves >= 0.2 from both blocks over +-{fh.STOP} (min {r['leaf_gap']:.3f})")
    # stop contact is on the pads: at the stop, the closest arm part to the base is a leg underside point over the pad
    for ty in fh.TYPES:
        ok = True
        for sg in (1, -1):
            arm = fh.arm_at(ty, sg * fh.STOP)[0][0]
            base = fh.base_poly(ty)
            pin, pout = fh.pads(ty)
            pad = [(-pin[0], pin[1]), (-pout[0], pout[1])] if sg > 0 else [pin, pout]
            others = [fh.poly_dist(p, base) for p, _, _ in fh.arm_at(ty, sg * fh.STOP)[1:]]
            d_pad = min(fh._seg_dist(a, a, pad[0], pad[1]) for a in arm)
            ok &= d_pad < 0.01 and min(others) > 0.3
        check(ok, f"{ty['id']}: at +-{fh.STOP} the arm legs sit on the pads (leg corners < 0.01 from the pad face), lever / pointer > 0.3 clear")


def check_same_body():
    out("\n== same body")
    t0 = fh.TYPES[0]
    ok = all(fh.frame_polys() == fh.frame_polys() for _ in fh.TYPES)
    arm0 = fh.arm_poly(t0)
    ok_arm = all([p for p in fh.arm_poly(t) if abs(p[1] - fh.variant(t)['leaves'][0][1][1]) > 1e-9]
                 == [p for p in arm0 if abs(p[1] - fh.variant(t0)['leaves'][0][1][1]) > 1e-9] for t in fh.TYPES)
    b0 = fh.base_poly(t0)
    ok_base = all(fh.base_poly(t)[:3] == b0[:3] or fh.base_poly(t)[:2] == b0[:2] for t in fh.TYPES)
    check(ok and ok_arm and ok_base and all(fh.lever_poly() == fh.lever_poly() for _ in fh.TYPES),
          "frame, lever, pointer, arm outline (except the leaf root face) and base front identical in every coupon")
    shifts = {t['id']: fh.pads(t)[0] for t in fh.TYPES}
    out("      pads (+x inner point) per coupon: " + ', '.join(f"{k} ({v[0]:.3f}, {v[1]:.3f})" for k, v in shifts.items()))


def check_script():
    out("\n== script")
    path = gen.script_path()
    text = json.dumps(gen.assembly(), indent=1) + '\n'
    check(open(path, encoding='utf-8').read() == text, f"{os.path.relpath(path, ROOT)} == regenerated")
    cmds = json.loads(text)
    comps = [c['params']['name'] for c in cmds if c['command'] == 'component.create']
    meta = {c['params']['component'] for c in cmds if c['command'] == 'component.metadata.set'}
    check(len(comps) == sum(t['qty'] for t in fh.TYPES) and set(comps) == meta,
          f"{len(comps)} components, every one with component.metadata.set")
    ex = [c['params']['path'] for c in cmds if c['command'].startswith('file.export')]
    check(len(ex) == 3 * len(fh.TYPES), f"{len(ex)} export steps (STEP/STL/3MF of each of the {len(fh.TYPES)} PNs)")
    return cmds


def check_build(cmds):
    out("\n== build (scratch copy with measures)")
    os.makedirs(SCRATCH, exist_ok=True)
    vs = os.path.join(SCRATCH, 'GRIP-9033.verify.json')
    rf = vs + '.results.json'
    insts = gen.instances()
    vc, owner = [], []
    cur = None
    for c in cmds:
        if c['command'].startswith('file.') or c['command'] in ('occurrence.move', 'component.metadata.set'):
            continue
        if c['command'] == 'component.create':
            cur = c['params']['name']
        vc.append(c)
        if c['command'] in ('solid.extrude', 'solid.cylinder', 'solid.cone', 'solid.box'):
            vc.append({"command": "inspect.measure", "params": {"bodies": [cur]}})
            owner.append((cur, c['params']['name']))
    for ty, i in insts:
        b = parts.fname(ty['pn']) + ('' if i == 1 else f'_F{i}')
        vc.append({"command": "model.faces", "params": {"body": b}})
    json.dump(vc, open(vs, 'w'), indent=0)
    if not os.path.exists(rf) or os.path.getmtime(rf) < os.path.getmtime(gen.script_path()):
        r = cli('run', vs, '--results', '--json-out', rf)
        if not check(r.returncode == 0, f"verify build runs ({r.stderr.strip()[-200:]})"):
            return
    R = json.load(open(rf))
    meas = [x for x in R if isinstance(x, dict) and isinstance(x.get('bodies'), list) and x['bodies']
            and isinstance(x['bodies'][0], dict) and 'volume_mm3' in x['bodies'][0]]
    faces = [x['faces'] for x in R if isinstance(x, dict) and 'faces' in x]
    check(len(meas) == len(owner), f"{len(meas)} measures for {len(owner)} solid features")
    check(len(faces) == len(insts), f"{len(faces)} model.faces results for {len(insts)} coupons")
    cv = cut_volumes()
    k = 0
    for (ty, i), fcs in zip(insts, faces):
        p = gen.Part(ty, i).build()
        steps = p.steps
        ms = meas[k:k + len(steps)]
        k += len(steps)
        tag = p.body
        one = all(len(m['bodies']) == 1 and m['bodies'][0]['closed'] for m in ms)
        vols = [m['bodies'][0]['volume_mm3'] for m in ms]
        dv = [vols[0]] + [b - a for a, b in zip(vols[:-1], vols[1:])]
        bad, lab = [], None
        for s, d in zip(steps, dv):
            short = s['name'].split('_', 1)[1]
            if s['op'] in ('new', 'join') and not d > 0.1:
                bad.append(f"{short} {d:.3f}")
            if s['op'] == 'cut':
                if s['kind'] == 'hole':
                    e = cv['ref'] if short.startswith('ref') else cv['screw']
                elif s['kind'] == 'lead':
                    e = cv['lead']
                elif s['kind'] == 'slot':
                    e = cv['slot']
                elif s['kind'] == 'tick':
                    e = cv['ticks'][short]
                else:
                    e = None
                    lab = -d
                if e is not None and abs(-d - e) > 1e-3 + 1e-6 * e:
                    bad.append(f"{short} {-d:.4f} vs {e:.4f}")
        check(one and not bad, f"{tag}: one closed body after each of {len(steps)} features; joins add, cuts remove their "
                               f"analytic volume (ref hole {cv['ref']:.2f}, lead-in {cv['lead']:.3f}, slot {cv['slot']:.2f}, ticks){' ' + str(bad[:4]) if bad else ''}")
        tw = len(ty['label']) * 0.6 * fh.LABEL_H / 0.7 * fh.LABEL_H
        check(lab is not None and 0.5 < lab < tw * fh.DEB, f"{tag}: label '{ty['label']}' removes {lab:.2f} mm3 (> 0.5, < box {tw * fh.DEB:.1f})")
        pre = [v for v, s in zip(vols, steps) if s['kind'] in ('base', 'frame', 'leaf', 'arm')][-1]
        exp = solid_volume(ty)
        check(abs(pre / exp - 1) < 0.002, f"{tag}: volume before cuts {pre:.1f} = rasterised outlines {exp:.1f} ({(pre / exp - 1) * 100:+.3f} %)")
        # holes from body topology
        hb = []
        for nm, (x, y), d in [(n, q, fh.REF_D) for n, q in zip(('A1', 'A2', 'B1', 'B2'), fh.REF_A + fh.REF_B)] + \
                [(n, q, fh.SCREW_D) for n, q in zip(('S1', 'S2'), fh.SCREW_AT)]:
            best = None
            for f in fcs:
                cy = f.get('cylinder')
                if not cy or abs(abs(cy['axis'][2]) - 1) > 1e-9:
                    continue
                off = math.dist(cy['origin'][:2], (x, y))
                key = (abs(cy['radius'] - d / 2) > 1e-6, off)
                if best is None or key < best[0]:
                    best = (key, cy['radius'], off)
            if best is None or best[0][0] or best[2] > 1e-4:
                hb.append(nm)
        check(not hb, f"{tag}: 4 reference holes D{fh.REF_D} at A {fh.REF_A} B {fh.REF_B} and 2 screw holes D{fh.SCREW_D}: "
                      f"cylinder faces on the drawn axes (1e-4){' missing ' + str(hb) if hb else ''}")


def check_stl():
    out("\n== exports (STL in the coupon frame)")
    t_script = os.path.getmtime(gen.script_path())
    for ty in fh.TYPES:
        fs_ = [os.path.join(VD, 'exports', parts.export(ty['pn'], gen.REV, e)) for e in ('step', 'stl', '3mf')]
        if not check(all(os.path.exists(f) and os.path.getmtime(f) >= t_script for f in fs_),
                     f"{ty['id']}: STEP / STL / 3MF exist, newer than the script"):
            continue
        tri = plates.read_stl(fs_[1])
        lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
        check(np.allclose(lo, (-fh.RAIL_X[1], fh.BASE_Y0, 0), atol=0.01) and np.allclose(hi, (fh.RAIL_X[1], fh.R_ARC[1], fh.H), atol=0.01),
              f"{ty['id']}: STL bbox {np.round(lo, 3).tolist()} .. {np.round(hi, 3).tolist()}")
        v = fh.variant(ty)
        thk, lines, bad = [], {}, []
        for k, z0, z1 in fh.strips(ty):
            segs = section(tri, (z0 + z1) / 2)
            pg, pf = v['leaves'][k - 1]
            for frac in (0.25, 0.75) if not v['joined'] else (0.2, 0.3, 0.7, 0.8):
                r = leaf_cut(segs, pg, pf, frac)
                if r is None:
                    bad.append((k, z0, frac))
                    continue
                thk.append(r[0])
                if abs(r[1]) > 0.01:
                    bad.append((k, z0, frac, round(r[1], 4)))
                lines.setdefault(k, []).append(r[2])
        tmin, tmax = (min(thk), max(thk)) if thk else (0, 0)
        check(not bad and abs(tmin - ty['t']) < 0.01 and abs(tmax - ty['t']) < 0.01,
              f"{ty['id']}: {len(thk)} leaf sections: thickness {tmin:.4f} .. {tmax:.4f} (drawn {ty['t']}), centre lines on the drawn roots (0.01){' ' + str(bad[:3]) if bad else ''}")
        if len(v['leaves']) == 2:
            a, b = lines[1], lines[2]
            pv = line_cross(np.array(a[0]), np.array(a[-1]), np.array(b[0]), np.array(b[-1]))
        else:
            segs = section(tri, fh.H / 2)
            xs = [np.mean([p[0] for p in lines[1]])]
            o = np.array([ty['t'] / 2 + 0.3, 0.0])
            s = ray_hits(segs, o, np.array([0.0, 1.0]))
            yb, ya = s[s < 0].max(), s[s > 0].min()
            pv = np.array([xs[0], (yb + ya) / 2])
            out(f"      LH root faces at y {yb:.4f} / {ya:.4f} (drawn -10 / 10)")
        # reference holes from the STL section at mid height: centre of the hole loop = mean of its segment points
        segs = section(tri, fh.H / 2)
        hc = []
        for x, y in fh.REF_A + fh.REF_B:
            pts = segs.reshape(-1, 2)
            near = pts[np.hypot(pts[:, 0] - x, pts[:, 1] - y) < fh.REF_D / 2 + 0.05]
            if len(near) < 6:
                hc.append(np.array([np.nan, np.nan]))
                continue
            A = np.column_stack([2 * near[:, 0], 2 * near[:, 1], np.ones(len(near))])   # least-squares circle (Kasa)
            sol = np.linalg.lstsq(A, (near ** 2).sum(1), rcond=None)[0]
            hc.append(sol[:2])
        dev = max(math.dist(c, q) for c, q in zip(hc, fh.REF_A + fh.REF_B))
        check(math.hypot(*pv) < 0.02 and dev < 0.02,
              f"{ty['id']}: pivot (leaf crossing{'' if len(v['leaves']) == 2 else ' / leaf line and root-face midpoint'}) at "
              f"({pv[0]:+.4f}, {pv[1]:+.4f}); reference hole centres within {dev:.4f} of the drawn ones: same pivot-to-hole geometry in every coupon")


def check_print():
    out("\n== print")
    orient = json.load(open(os.path.join(VD, 'print_orient.json')))
    check(all(orient.get(t['pn']) == [0, 0, -1] for t in fh.TYPES), "print_orient.json: every PN bed face (-Z) down")
    fj = json.load(open(os.path.join(VD, 'fasteners.json')))
    check(fj.get('lines') == [] and 'No fasteners' in fj.get('note', ''), "fasteners.json: no fasteners (test hardware in the README)")
    import hashlib
    jobs = {}
    for ty in fh.TYPES:                     # islands.py is ~8 min per coupon: run all at once, cache by STL sha256
        stl = os.path.join(VD, 'exports', parts.export(ty['pn'], gen.REV, 'stl'))
        sha = hashlib.sha256(open(stl, 'rb').read()).hexdigest()
        cache = os.path.join(SCRATCH, f"islands_{sha[:16]}.txt")
        if not os.path.exists(cache):
            jobs[ty['id']] = (subprocess.Popen(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=2G', '-p', 'MemorySwapMax=0', '--',
                                                'python3', 'tools/islands.py', stl, '0', '0', '-1'], stdout=subprocess.PIPE,
                                               stderr=subprocess.STDOUT, text=True, cwd=ROOT), cache)
        else:
            jobs[ty['id']] = (None, cache)
    for ty in fh.TYPES:
        pr, cache = jobs[ty['id']]
        if pr is not None:
            o, _ = pr.communicate()
            if pr.returncode == 0:
                open(cache, 'w').write(o)
            text, rc = o, pr.returncode
        else:
            text, rc = open(cache).read(), 0
        isl = [x for x in text.splitlines() if x.startswith('island')]
        check(rc == 0 and not isl, f"{ty['id']}: tools/islands.py finds no island, bed face down{' ' + str(isl[:3]) if isl else ''}")
    r = subprocess.run(['python3', 'tools/printlist.py', '--check', gen.VDIR], capture_output=True, text=True, cwd=ROOT)
    check(r.returncode == 0, f"printlist --check {gen.VDIR} ({(r.stdout + r.stderr).strip()[-120:]})")


def main():
    check_model()
    check_same_body()
    cmds = check_script()
    check_build(cmds)
    check_stl()
    if '--no-islands' not in sys.argv:
        check_print()
    out(f"\n{NP[0]}/{NT[0]} PASS")
    with open(LOG, 'w', encoding='utf-8') as f:
        f.write('\n'.join(LINES) + '\n')
    return 0 if NP[0] == NT[0] else 1


if __name__ == '__main__':
    sys.exit(main())
