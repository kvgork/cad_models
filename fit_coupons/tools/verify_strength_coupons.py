"""Verify fit_coupons/v4_strength-coupons (GRIP-9039) from the generator's and the model's own data.

    python3 fit_coupons/tools/verify_strength_coupons.py [--no-islands]   # -> .../cad/strength-coupons.verify.log

Checks:
  model     results / table JSON = a fresh strengthcoupons.results(); every strip / stub: >= 10 EUR 2 coin steps to full
            scale, root stress at full scale <= 1/3 of the TDS bending strength, section solid by walls / skins with
            the default process (values = the Bambu preset), CI from fit_materials.fit_strip on synthetic rows = the
            model's; ladder strains 2 .. 7 %; v3d loads: TDS scale = E ratio, coin step <= 10 % of the load
  fit tool  tools/fit_materials.py --dry-run on the measurements template (0 rows) and on a v3d row ("v3d rows not
            fitted"); the table holds every coupon id of measurements.json
  script    regenerated == on disk; metadata on every component; 2 components per strip / stub PN; 3 exports per PN,
            all before any move
  build     scratch run with inspect.measure after every solid feature: one closed body; joins add; cuts remove their
            analytic volume (holes, ticks, arch, bore); final volume = exact union of the drawn boxes / cylinders - cuts
            - labels; holes are cylinder faces on the drawn axes; no timeline warnings
  stl       exports newer than the script; bbox per part; strip / stub sections (t, b) at 3 stations; tick grooves:
            pitch 1.0, zero tick at the strip's loaded face, centred on the hook; ladder prong lengths
  v3d hook  the v3d load slot measured on every v3d coupon STL (width, floor, lever width, radius) and the hook drawn
            0.3 clear of it on every side; cup holds 50 EUR 2 coins
  readme    the generated prediction blocks == the results JSON; NEEDS PRINT TEST present
  print     print_orient.json, fasteners.json, tools/islands.py (cached by STL sha), printlist --check
  plates    plates_slice.log newer than the projects; per-object wall_loops 6 on every object of both shipped projects;
            post_plates.sh (run by tools/build.sh after tools/plates.py) re-makes the PLA plate and re-applies them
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
import strengthcoupons as sc  # noqa: E402
import gen_strength_coupons as gen  # noqa: E402

ROOT = sc.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402

VD = os.path.join(ROOT, sc.VDIR)
LOG = os.path.join(VD, 'cad', 'strength-coupons.verify.log')
SCRATCH = os.environ.get('STRENGTH_SCRATCH', '/tmp/claude-1000/s/547972511813/scratchpad/strengthv')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=6G', '-p', 'MemoryHigh=5G', '-p', 'MemorySwapMax=0', '--']
LINES, NP, NT = [], [0], [0]


def out(s):
    print(s, flush=True)
    LINES.append(s)


def info(what):
    out(f"INFO  {what}")


def check(ok, what):
    NT[0] += 1
    NP[0] += bool(ok)
    out(f"{'PASS' if ok else 'FAIL'}  {what}")
    return ok


def cli(*a):
    return subprocess.run(CAP + ['solidcraft-cli', *a], capture_output=True, text=True, cwd=ROOT)


def rel(p):
    return os.path.relpath(p, ROOT)


def _round(o):
    if isinstance(o, float):
        return round(o, 9)
    if isinstance(o, dict):
        return {k: _round(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_round(v) for v in o]
    return o


# ----------------------------------------------------------------------------- model
def check_model():
    out("== model")
    r = json.load(open(sc.OUT))
    fresh = json.loads(json.dumps(sc.results()))
    check(_round(r) == _round(fresh), f"{rel(sc.OUT)} == a fresh strengthcoupons.results()")
    check(json.load(open(sc.TABLE)) == json.loads(json.dumps(sc.table())), f"{rel(sc.TABLE)} == strengthcoupons.table()")
    rule = sc.solid_rule()
    env = plates.bambu_env()
    if env:
        p = plates.flat_preset(env[1], 'process', sc.PROCESS['name'])
        diff = {k: (v, p.get(k)) for k, v in sc.PROCESS.items() if k != 'name' and str(p.get(k)) != str(v)}
        check(not diff, f"process values = Bambu preset '{sc.PROCESS['name']}' (wall loops {p['wall_loops']}, lines "
                        f"{p['outer_wall_line_width']} / {p['inner_wall_line_width']}, shells {p['bottom_shell_layers']} + "
                        f"{p['top_shell_layers']}){' DIFF ' + str(diff) if diff else ''}")
    for cid, c in sc.STRIPS.items():
        lim = rule['flat_t_max'] if cid == 'S-F' else rule['on_edge_t_max']
        check(c['t'] <= lim + 1e-9, f"{cid}: t {c['t']} <= {lim} ({'top + bottom shells' if cid == 'S-F' else '2 x 2 wall loops'}): "
                                     f"the section is walls / skins only, no sparse infill")
        for mat in sc.MATS:
            q = r['strips'][cid][mat]
            f = q['full']
            check(f['coins'] >= 10 and f['step_mm'] <= 0.1 * c['full'] + 1e-9,
                  f"{cid} {mat}: {f['coins']} EUR 2 coins to the {c['full']:g} mm full scale, {f['step_mm']:.2f} mm per coin "
                  f"(<= 10 % of full scale)")
            check(f['sigma_root'] <= f['sigma_limit'] * 1.0001,
                  f"{cid} {mat}: root stress at full scale {f['sigma_root']:.1f} MPa <= 1/3 TDS bending strength {f['sigma_limit']:.1f}")
            ci = q['ci']['ci95_rel']
            if cid in ('S-F', 'S-E'):
                check(ci <= 0.10, f"{cid} {mat}: reachable 95 % CI on E +-{ci * 100:.1f} % (<= 10 %)")
            else:
                info(f"{cid} {mat}: reachable 95 % CI on E +-{ci * 100:.1f} % (XY vs Z differ ~14-15 %: a 2-sigma split "
                     f"needs CI < ~7 %)")
            t = q['tds']['rows']
            check(all(b['grams'] > a['grams'] for a, b in zip(t, t[1:])) and q['tds']['cup_sag'] < t[0]['delta'],
                  f"{cid} {mat}: loads rise with the target ({', '.join(f'{x['grams']:.0f}' for x in t)} g); the cup alone "
                  f"({r['assumptions']['cup_g_nominal']:.1f} g) moves the hook {q['tds']['cup_sag']:.2f} mm < the first tick target")
    # CI model = fit_materials' own: one synthetic fit
    import fit_materials as FM
    cid, mat = 'S-F', 'PETG'
    E = r['strips'][cid][mat]['tds']['E']
    n = r['strips'][cid][mat]['full']['coins']
    cup = r['assumptions']['cup_g_nominal']
    rows = []
    for k in range(n + 1):
        d = sc.delta(cid, mat, E, cup + 8.5 * k)['delta_a']
        rows.append({'coupon': cid, 'material': mat, 'layout': 'XY-skin45', 'method': 'increment',
                     'measured': {'t_mm': [1.6] * 5, 'b_mm': 12.0, 'L_mm': sc.STRIPS[cid]['L']},
                     'load': {'coins': {'EUR2': k}, 'cup_g': cup}, 'reading': {'value': d, 'unit': 'mm'}})
    fr = FM.fit_strip(rows, sc.table_entry(cid))
    mine = r['strips'][cid][mat]['ci']['ci95_rel']
    check(abs(fr['value'] / E - 1) < 1e-3 and abs(fr['ci95_rel'] / mine - 1) < 0.05,
          f"fit_materials.fit_strip on exact synthetic {cid} {mat} readings: E {fr['value']:.0f} (model {E:.0f}), CI "
          f"+-{fr['ci95_rel'] * 100:.2f} % vs strengthcoupons +-{mine * 100:.2f} %")
    pr = r['ladder']['prongs']
    check(len(pr) == 6 and all(abs(p['eps'] - p['eps_target']) < 0.0006 for p in pr) and pr[0]['eps'] < 0.021 and pr[-1]['eps'] > 0.069,
          f"ladder: 6 prongs, strains {', '.join(f'{p['eps'] * 100:.2f}' for p in pr)} % (targets 2 .. 7 %; U1: v4b barbs 2.93 %)")
    check(all(p['L_mm'] / p['t_mm'] >= 6 for p in pr), f"ladder: L / t >= 6 for every prong (shortest {pr[-1]['L_mm'] / pr[-1]['t_mm']:.1f})")
    bad = []
    for vid in sc.V3D_IDS:
        for mat in sc.MATS:
            q = r['v3d'][vid][mat]
            k = q['tds']['scale']
            if abs(k - q['tds']['E'] / q['legacy']['E']) > 1e-12:
                bad.append(f'{vid} {mat} scale')
            for row in q['tds']['rows'] + q['legacy']['rows']:
                if 8.5 / row['grams'] > 0.11:
                    bad.append(f"{vid} {mat} {row['angle']} step")
    check(not bad, f"v3d: TDS torque = legacy x E_tds / E_legacy for 5 coupons x 2 materials; one EUR 2 coin <= 11 % of every "
                   f"load (lightest {min(x['grams'] for v in r['v3d'].values() for m in sc.MATS for s in ('tds', 'legacy') for x in v[m][s]['rows']):.0f} g)"
                   f"{' ' + str(bad[:4]) if bad else ''}")
    return r


def check_fit_tool():
    out("\n== fit tool (tools/fit_materials.py)")
    mf = os.path.join(VD, 'measurements.json')
    m = json.load(open(mf))
    tab = json.load(open(sc.TABLE))['coupons']
    check(set(m['coupons']) <= set(tab) and not m['rows'], f"measurements.json: template, 0 rows, its {len(m['coupons'])} coupon ids all in the table")
    r = subprocess.run(['python3', 'tools/fit_materials.py', '--dry-run', rel(mf)], capture_output=True, text=True, cwd=ROOT)
    check(r.returncode == 0 and '0 rows' in r.stdout, f"fit_materials --dry-run {rel(mf)}: exit {r.returncode}, '{r.stdout.strip().splitlines()[0]}'")
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, 'm.json')
        json.dump({'rows': [dict(m['example_row_v3d'])]}, open(f, 'w'))
        r = subprocess.run(['python3', 'tools/fit_materials.py', '--dry-run', f], capture_output=True, text=True, cwd=ROOT)
    check(r.returncode == 0 and 'v3d rows not fitted' in r.stdout, f"fit_materials --dry-run on a v3d row: exit {r.returncode}, "
          f"'{[x for x in r.stdout.splitlines() if 'v3d' in x][:1]}'")
    # the template's example rows say exactly what to record: none may be skipped as malformed by the fit tool
    ex = [k for k in m if k.startswith('example_row')]
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, 'm.json')
        json.dump({'rows': [dict(m[k]) for k in ex]}, open(f, 'w'))
        r = subprocess.run(['python3', 'tools/fit_materials.py', '--dry-run', f], capture_output=True, text=True, cwd=ROOT)
    sk = [x for x in r.stdout.splitlines() if 'row skipped' in x]
    check(not sk and 'Traceback' not in r.stderr and all(m[k].get('repeat') == 1 for k in ex if k.startswith('example_row_strip')),
          f"measurements.json: its {len(ex)} example rows ({', '.join(ex)}) are all accepted by fit_materials (no 'row skipped'"
          f"{': ' + str(sk[:2]) if sk else ''}); strip examples carry repeat")


# ----------------------------------------------------------------------------- script
def check_script():
    out("\n== script")
    path = gen.script_path()
    text = json.dumps(gen.assembly(), indent=1) + '\n'
    check(open(path, encoding='utf-8').read() == text, f"{rel(path)} == regenerated")
    cmds = json.loads(text)
    comps = [c['params']['name'] for c in cmds if c['command'] == 'component.create']
    meta = {c['params']['component']: c['params']['part_number'] for c in cmds if c['command'] == 'component.metadata.set'}
    built = gen.build_parts()
    check(set(comps) == set(meta) and len(comps) == len(built), f"{len(comps)} components, every one with component.metadata.set")
    cnt = {pn: list(meta.values()).count(pn) for pn in set(meta.values())}
    want = {sc.PN[k]: v for k, v in sc.QTY.items()}
    check(cnt == want, f"components per PN {dict(sorted(cnt.items()))} = QTY")
    ex = [c for c in cmds if c['command'].startswith('file.export')]
    first_move = next(i for i, c in enumerate(cmds) if c['command'] == 'occurrence.move')
    check(len(ex) == 3 * len(want) and all(cmds.index(c) < first_move for c in ex),
          f"{len(ex)} export steps (STEP / STL / 3MF of {len(want)} PNs), all before the first occurrence.move")
    return cmds


# ----------------------------------------------------------------------------- build
def box_union(boxes):
    """Exact volume of a union of axis-aligned boxes (coordinate compression)."""
    xs = sorted({v for b in boxes for v in b['x']})
    ys = sorted({v for b in boxes for v in b['y']})
    zs = sorted({v for b in boxes for v in b['z']})
    vol = 0.0
    for i in range(len(xs) - 1):
        cx = 0.5 * (xs[i] + xs[i + 1])
        for j in range(len(ys) - 1):
            cy = 0.5 * (ys[j] + ys[j + 1])
            for k in range(len(zs) - 1):
                cz = 0.5 * (zs[k] + zs[k + 1])
                if any(b['x'][0] < cx < b['x'][1] and b['y'][0] < cy < b['y'][1] and b['z'][0] < cz < b['z'][1] for b in boxes):
                    vol += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j]) * (zs[k + 1] - zs[k])
    return vol


def clip(b, c):
    q = {a: [max(b[a][0], c[a][0]), min(b[a][1], c[a][1])] for a in 'xyz'}
    return None if any(q[a][0] >= q[a][1] for a in 'xyz') else q


def expected_cut(p, f, joins):
    """Analytic volume a cut removes (None: only '> 0')."""
    g, nm = f['geom'], f['name'].split('_', 1)[1]
    if f['kind'] == 'box':      # tick grooves: box clipped by the join boxes it cuts (S-E: the plate only, the strip is arched there)
        if p.tag.startswith('SE'):
            joins = [x['geom'] for x in p.feats if x['name'].endswith('_plate')]
        hits = [clip(g, j) for j in joins]
        hits = [h for h in hits if h]
        return box_union(hits) if hits else 0.0
    if f['kind'] == 'xzprism':  # S-E arch: trapezoid above z 0 times the strip thickness
        fl, lift = sc.SE_ARCH['flat'], sc.SE_ARCH['lift']
        return (2 * fl + lift) * lift * sc.STRIPS['S-E']['t']
    if f['kind'] == 'cyl':
        r = g['d'] / 2
        if nm == 'hook_hole':
            return math.pi * r * r * {'SF': sc.STRIPS['S-F']['t'], 'SE': sc.STRIPS['S-E']['t'], 'SZ': sc.STRIPS['S-Z']['t']}[p.tag[:2]]
        if nm == 'eye_hole':
            return math.pi * r * r * sc.HOOK['t']
        if nm.startswith('bore'):
            return math.pi * r * r * (sc.CUP['h'] - sc.CUP['bottom'])
    return None


def eye_outside_leg():
    """Hook eye disc area outside the leg box (the eye's join adds this x t)."""
    B = gen.hook_boxes()
    (ex, ey), R = B['eye'], sc.HOOK['eye_r']
    (x0, x1), (y0, y1) = B['leg']
    n = 4000
    u = (np.arange(n) + 0.5) / n * 2 * R - R
    du = 2 * R / n
    top, bot = ey + np.sqrt(R * R - u * u), ey - np.sqrt(R * R - u * u)
    x = ex + u
    inleg = (x > x0) & (x < x1)
    ov = np.clip(np.minimum(top, y1) - np.maximum(bot, y0), 0, None)
    return float(((top - bot) - np.where(inleg, ov, 0.0)).sum() * du)


def expected_solid(p):
    joins = [f['geom'] for f in p.feats if f['op'] in ('new', 'join') and f['kind'] == 'box']
    if p.tag == 'CUP':      # two overlapping tubes: circle union (2 circles - lens) x h
        return sc.cup_outer_area() * sc.CUP['h'], joins
    v = box_union(joins)
    for f in p.feats:
        if f['op'] in ('new', 'join') and f['kind'] == 'cyl':
            g = f['geom']
            v += eye_outside_leg() * sc.HOOK['t'] if f['name'].endswith('_eye') else math.pi * (g['d'] / 2) ** 2 * g['h']
    if p.tag.startswith('SE'):
        # the tick plate is joined AFTER the arch cut: it refills the arch where the two overlap (plate under the strip)
        a, fl, t = sc.STRIPS['S-E']['a'], sc.SE_ARCH['flat'], sc.STRIPS['S-E']['t']
        pl = next(f['geom'] for f in p.feats if f['name'].endswith('_plate'))
        q = clip(pl, dict(x=[a - fl, a + fl], y=[-t / 2, t / 2], z=[0.0, sc.SE_ARCH['lift']]))
        v += box_union([q]) if q else 0.0
    return v, joins


def check_build(cmds):
    out("\n== build (scratch copy with measures)")
    os.makedirs(SCRATCH, exist_ok=True)
    vs = os.path.join(SCRATCH, 'GRIP-9039.verify.json')
    rf = vs + '.results.json'
    built = gen.build_parts()
    vc, owner, cur = [], [], None
    for c in cmds:
        if c['command'].startswith('file.') or c['command'] in ('occurrence.move', 'component.metadata.set'):
            continue
        if c['command'] == 'component.create':
            cur = c['params']['name']
        vc.append(c)
        if c['command'] in ('solid.extrude', 'solid.cylinder', 'solid.box'):
            vc.append({"command": "inspect.measure", "params": {"bodies": [cur]}})
            owner.append((cur, c['params']['name']))
    for _, p, _ in built:
        vc.append({"command": "model.faces", "params": {"body": p.body}})
    text = json.dumps(vc, indent=0)
    if not os.path.exists(vs) or open(vs).read() != text or not os.path.exists(rf) or os.path.getmtime(rf) < os.path.getmtime(vs):
        open(vs, 'w').write(text)
        r = cli('run', vs, '--results', '--json-out', rf)
        if not check(r.returncode == 0, f"verify build runs ({r.stderr.strip()[-300:]})"):
            return {}
    R = json.load(open(rf))
    meas = [x for x in R if isinstance(x, dict) and isinstance(x.get('bodies'), list) and x['bodies']
            and isinstance(x['bodies'][0], dict) and 'volume_mm3' in x['bodies'][0]]
    faces = [x['faces'] for x in R if isinstance(x, dict) and 'faces' in x]
    check(len(meas) == len(owner), f"{len(meas)} measures for {len(owner)} solid features")
    check(len(faces) == len(built), f"{len(faces)} model.faces results for {len(built)} parts")
    k, vols = 0, {}
    for (cid, p, first), fcs in zip(built, faces):
        ms = meas[k:k + len(p.feats)]
        k += len(p.feats)
        one = all(len(m['bodies']) == 1 and m['bodies'][0]['closed'] for m in ms)
        vv = [m['bodies'][0]['volume_mm3'] for m in ms]
        dv = [vv[0]] + [b - a for a, b in zip(vv[:-1], vv[1:])]
        sol, joins = expected_solid(p)
        bad, nexp, cuts, labels = [], 0, 0.0, 0.0
        for f, d in zip(p.feats, dv):
            short = f['name'].split('_', 1)[1]
            if f['op'] in ('new', 'join') and not d > 0.05:
                bad.append(f"{short} {d:.3f}")
            if f['op'] == 'cut':
                if f['kind'] == 'label':
                    labels += -d
                    if not 0.5 < -d < 60:
                        bad.append(f"label {short} {-d:.3f}")
                    continue
                e = expected_cut(p, f, joins)
                if e is not None:
                    nexp += 1
                    cuts += e
                    if abs(-d - e) > 2e-3 + 1e-5 * e:
                        bad.append(f"{short} {-d:.4f} vs {e:.4f}")
                else:
                    cuts += -d
                    if not -d > 0.05:
                        bad.append(f"{short} removes {-d:.3f}")
        exp = sol - cuts - labels
        vols[p.body] = vv[-1]
        check(one and not bad and abs(vv[-1] - exp) < 0.01,
              f"{p.body}: one closed body after each of {len(p.feats)} features; joins add; {nexp} cuts = analytic volume; "
              f"final {vv[-1]:.3f} mm3 = drawn solid {sol:.3f} - cuts {cuts:.3f} - labels {labels:.3f} ({exp:.3f})"
              f"{' BAD ' + str(bad[:5]) if bad else ''}")
        want = [(f['name'], f['geom']) for f in p.feats if f['kind'] == 'cyl' and f['op'] == 'cut' and f['name'].split('_', 1)[1] != 'bail']
        miss = []
        for nm, g in want:
            ax = {'X': 0, 'Y': 1, 'Z': 2}[g['axis']]
            o = list(g['base'])
            okh = False
            for fc in fcs:
                cy = fc.get('cylinder')
                if not cy or abs(abs(cy['axis'][ax]) - 1) > 1e-9 or abs(cy['radius'] - g['d'] / 2) > 1e-6:
                    continue
                d = [cy['origin'][i] - o[i] for i in range(3)]
                d[ax] = 0.0
                okh |= math.hypot(*d) < 1e-4
            if not okh:
                miss.append(nm)
        if want:
            check(not miss, f"{p.body}: {len(want)} hole(s) {', '.join(n.split('_', 1)[1] + ' ' + str([round(v, 2) for v in g['base']]) + ' ' + g['axis'] for n, g in want)} "
                            f"are cylinder faces with the drawn radius on the drawn axis{' missing ' + str(miss) if miss else ''}")
    r = cli('eval', rel(os.path.join(VD, 'cad', parts.fname(sc.ASSY) + '.sc')))
    ev = json.loads(r.stdout)
    warn = [(t['name'], t['warning'] or t['error']) for t in ev['timeline'] if t.get('warning') or t.get('error')]
    check(r.returncode == 0 and not warn and ev['body_count'] == len(built),
          f"eval of the built .sc: {ev['body_count']} bodies, no timeline warnings or errors{' ' + str(warn[:3]) if warn else ''}")
    for b in ev['bodies']:
        if b['name'] in vols:
            vols[b['name']] = (vols[b['name']], b['volume_mm3'])
    check(all(isinstance(v, tuple) and abs(v[0] - v[1]) < 1e-6 for v in vols.values()),
          f"built .sc volumes = the scratch build's ({len(vols)} bodies)")
    return vols


# ----------------------------------------------------------------------------- STL
def stl(pn, vdir=None):
    return plates.read_stl(os.path.join(ROOT, vdir or sc.VDIR, 'exports', parts.export(pn, sc.REV, 'stl')))


def normals(T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    a = np.linalg.norm(n, axis=1)
    return n / np.where(a > 0, a, 1)[:, None], a / 2


def faces_at(T, axis, sign, coord, tol=1e-3, box=None):
    """Triangles whose normal is sign * axis and that lie on the plane axis = coord (optionally inside box)."""
    n, a = normals(T)
    sel = (n[:, axis] * sign > 0.999) & (np.abs(T[:, :, axis] - coord).max(1) < tol) & (a > 1e-9)
    if box:
        c = T.mean(1)
        for ax, (lo, hi) in box.items():
            sel &= (c[:, ax] > lo) & (c[:, ax] < hi)
    return T[sel]


def section_extent(T, axis, at, other, box=None):
    """Coordinates along `other` of the edges cut by the plane axis = at (box {axis: (lo, hi)} keeps points inside)."""
    vals = []
    for i in range(3):
        a, b = T[:, i], T[:, (i + 1) % 3]
        s = (a[:, axis] - at) * (b[:, axis] - at) < 0
        w = ((at - a[s, axis]) / (b[s, axis] - a[s, axis]))[:, None]
        vals.append(a[s] + w * (b[s] - a[s]))
    P = np.concatenate(vals)
    for ax, (lo, hi) in (box or {}).items():
        P = P[(P[:, ax] >= lo) & (P[:, ax] <= hi)]
    return P[:, other]


def groove_centres(F, ax):
    """Centre along ax of each groove floor: triangles clustered by centroid, centre = (min + max) of their vertices."""
    cen = F[:, :, ax].mean(1)
    order = np.argsort(cen)
    groups, cur = [], [order[0]]
    for i in order[1:]:
        if cen[i] - cen[cur[-1]] > 0.3:
            groups.append(cur)
            cur = [i]
        else:
            cur.append(i)
    groups.append(cur)
    return [0.5 * (F[g][:, :, ax].min() + F[g][:, :, ax].max()) for g in groups]


def clusters(v, gap=0.2):
    v = np.sort(v)
    out, cur = [], [v[0]]
    for x in v[1:]:
        if x - cur[-1] > gap:
            out.append(cur)
            cur = [x]
        else:
            cur.append(x)
    out.append(cur)
    return [(min(c), max(c)) for c in out]


def check_stl():
    out("\n== stl")
    script_t = os.path.getmtime(gen.script_path())
    pns = sorted(set(sc.PN.values()))
    exps = [os.path.join(VD, 'exports', parts.export(pn, sc.REV, e)) for pn in pns for e in ('stl', 'step', '3mf')]
    check(all(os.path.getmtime(p) >= script_t for p in exps), f"{len(exps)} exports newer than the script")
    c = sc.STRIPS
    exp_bb = {
        'S-F': ([c['S-F']['block']['x'][0], sc.SF_FIN['y'][0], 0.0], [sc.SF_FIN['x'][1], c['S-F']['block']['y'][1], sc.SF_FIN['z'][1]]),
        'S-E': ([c['S-E']['block']['x'][0], sc.SE_PLATE['y'][0], 0.0], [c['S-E']['L'], sc.SE_RAIL['y'][1], c['S-E']['b']]),
        'S-Z': ([c['S-Z']['block']['x'][0], c['S-Z']['block']['y'][0], 0.0], [c['S-Z']['block']['x'][1], c['S-Z']['block']['y'][1],
                                                                              c['S-Z']['block']['z'][1] + c['S-Z']['a'] + sc.SZ_TOP]),
        'cup': ([-sc.CUP['c'] - sc.CUP['id'] / 2 - sc.CUP['wall'], -sc.CUP['id'] / 2 - sc.CUP['wall'], 0.0],
                [sc.CUP['c'] + sc.CUP['id'] / 2 + sc.CUP['wall'], sc.CUP['id'] / 2 + sc.CUP['wall'], sc.CUP['h']]),
    }
    xs, last, w = gen.ladder_x()
    ymax = max(p['L_mm'] for p in sc.ladder_prongs()) + sc.LADDER['over']
    exp_bb['P-L'] = ([-10.0, -sc.LADDER['base_y'], 0.0], [w, ymax, sc.LADDER['finger_h']])
    B = gen.hook_boxes()
    exp_bb['hook'] = ([B['bar'][0][0], B['eye'][1] - sc.HOOK['eye_r'], 0.0], [max(B['bar'][0][1], B['eye'][0] + sc.HOOK['eye_r']), B['bar'][1][1], sc.HOOK['t']])
    T = {k: stl(sc.PN[k]) for k in exp_bb}
    for k, (lo, hi) in exp_bb.items():
        P = T[k].reshape(-1, 3)
        got = (P.min(0), P.max(0))
        ok = np.allclose(got[0], lo, atol=0.02) and np.allclose(got[1], hi, atol=0.02)
        check(ok, f"{sc.PN[k]} {k}: STL bbox {np.round(got[0], 2).tolist()} .. {np.round(got[1], 2).tolist()} (drawn "
                  f"{np.round(lo, 2).tolist()} .. {np.round(hi, 2).tolist()})")
    # sections: S-F at x 20 / 40 / 60 (y extent of the z 0.8 band -> b; z extent at y 0 -> t)
    for k, ax_len, ax_w, ax_t in (('S-F', 0, 1, 2), ('S-E', 0, 2, 1)):
        res = []
        for x in (20.0, 40.0, 60.0):
            Ts = T[k]
            # strip = points inside the strip's own band in the width direction (the rail / fin are >= 1 mm away)
            cen_w = 0.0 if k == 'S-F' else c[k]['b'] / 2
            cen_t = 0.5 * c[k]['t'] if k == 'S-F' else 0.0
            zz = section_extent(Ts, ax_len, x, ax_t, box={ax_w: (cen_w - c[k]['b'] / 2 + 0.01, cen_w + c[k]['b'] / 2 - 0.01),
                                                          ax_t: (cen_t - c[k]['t'] / 2 - 0.5, cen_t + c[k]['t'] / 2 + 0.5)})
            res.append(max(zz) - min(zz))
        cen = 0.0 if k == 'S-F' else c[k]['b'] / 2
        cen_t = 0.5 * c[k]['t'] if k == 'S-F' else 0.0
        bb = section_extent(T[k], ax_len, 40.0, ax_w, box={ax_t: (cen_t - c[k]['t'] / 2 - 0.01, cen_t + c[k]['t'] / 2 + 0.01),
                                                           ax_w: (cen - c[k]['b'] / 2 - 0.5, cen + c[k]['b'] / 2 + 0.5)})
        check(all(abs(r - c[k]['t']) < 0.01 for r in res) and abs((max(bb) - min(bb)) - c[k]['b']) < 0.01,
              f"{k}: strip t at x 20 / 40 / 60 = {', '.join(f'{r:.3f}' for r in res)} (drawn {c[k]['t']}); b {max(bb) - min(bb):.3f} (drawn {c[k]['b']})")
    z0 = c['S-Z']['block']['z'][1]
    res = []
    for z in (z0 + 10, z0 + 25, z0 + 40):
        xv = section_extent(T['S-Z'], 2, z, 0, box={1: (-7.99, 7.99), 0: (-2.0, 2.0)})
        res.append(max(xv) - min(xv))
    yv = section_extent(T['S-Z'], 2, z0 + 25, 1, box={0: (-0.79, 0.79), 1: (-8.5, 8.5)})
    check(all(abs(r - c['S-Z']['t']) < 0.01 for r in res) and abs(max(yv) - min(yv) - c['S-Z']['b']) < 0.01,
          f"S-Z: stub t at z +10 / +25 / +40 = {', '.join(f'{r:.3f}' for r in res)}; b {max(yv) - min(yv):.3f}")
    # ticks
    a = c['S-F']['a']
    yf = sc.SF_FIN['y'][1] - sc.TICK_D
    F = faces_at(T['S-F'], 1, 1, yf)
    zc = groove_centres(F, 2)
    xc = 0.5 * (F[:, :, 0].min() + F[:, :, 0].max())
    check(len(zc) >= 18 and abs(zc[0] - c['S-F']['t']) < 0.01 and np.allclose(np.diff(zc), sc.TICK, atol=0.01) and abs(xc - a) < 0.01,
          f"S-F ticks: {len(zc)} grooves, zero at z {zc[0]:.2f} (strip's loaded face {c['S-F']['t']}), pitch "
          f"{np.mean(np.diff(zc)):.3f}, centred on x {xc:.2f} (hook {a})")
    zf = sc.SE_PLATE['ft'] - sc.TICK_D
    F = faces_at(T['S-E'], 2, 1, zf, box={0: (sc.SE_PLATE['x'][0] - 0.5, sc.SE_PLATE['x'][1] + 0.5)})
    yc = sorted(groove_centres(F, 1), reverse=True)
    xc = 0.5 * (F[:, :, 0].min() + F[:, :, 0].max())
    check(len(yc) >= 18 and abs(yc[0] + c['S-E']['t'] / 2) < 0.01 and np.allclose(np.diff(yc), -sc.TICK, atol=0.01) and abs(xc - a) < 0.01,
          f"S-E ticks: {len(yc)} grooves, zero at y {yc[0]:.2f} (strip's loaded face {-c['S-E']['t'] / 2}), pitch "
          f"{-np.mean(np.diff(yc)):.3f}, centred on x {xc:.2f} (hook {a})")
    yf = sc.SZ_FIN['y'][1] - sc.TICK_D
    F = faces_at(T['S-Z'], 1, 1, yf)
    xcs = sorted(groove_centres(F, 0), reverse=True)
    zc = 0.5 * (F[:, :, 2].min() + F[:, :, 2].max())
    check(len(xcs) >= 10 and abs(xcs[0] + c['S-Z']['t'] / 2) < 0.01 and np.allclose(np.diff(xcs), -sc.TICK, atol=0.01)
          and abs(zc - (z0 + c['S-Z']['a'])) < 0.01,
          f"S-Z ticks: {len(xcs)} grooves, zero at x {xcs[0]:.2f} (stub's loaded face {-c['S-Z']['t'] / 2}), pitch "
          f"{-np.mean(np.diff(xcs)):.3f}, centred on z {zc:.2f} (hook {z0 + c['S-Z']['a']})")
    # ladder prongs: top faces z h, cluster by x
    L = sc.LADDER
    F = faces_at(T['P-L'], 2, 1, L['h'])
    got = []
    for (xc_, _), p in zip(xs, sc.ladder_prongs()):
        sel = F[(np.abs(F[:, :, 0].mean(1) - xc_) < 1.0)]
        got.append((sel[:, :, 1].max(), sel[:, :, 0].max() - sel[:, :, 0].min()))
    want = [p['L_mm'] for p in sc.ladder_prongs()]
    check(all(abs(g[0] - w_) < 0.01 and abs(g[1] - L['t']) < 0.01 for g, w_ in zip(got, want)),
          f"ladder prongs: L {', '.join(f'{g[0]:.2f}' for g in got)} (drawn {want}), t {got[0][1]:.3f}; gauge gap "
          f"{L['y']} each side")
    gaps = []
    n, _ = normals(T['P-L'])
    cen = T['P-L'].mean(1)
    for (xc_, _), p in zip(xs, sc.ladder_prongs()):
        # gap = from the prong's +x face to the next finger's -x face, both beside the prong (y 1 .. L - 1)
        band = (cen[:, 1] > 1.0) & (cen[:, 1] < p['L_mm'] - 1.0) & (cen[:, 2] < L['h'])
        right = cen[band & (n[:, 0] > 0.999) & (np.abs(cen[:, 0] - xc_) < 1.0), 0]
        wall = cen[band & (n[:, 0] < -0.999) & (cen[:, 0] > xc_ + 0.1), 0]
        gaps.append(wall.min() - right.max())
    check(all(abs(g - L['y']) < 0.01 for g in gaps), f"ladder gauge: prong to slot wall {', '.join(f'{g:.3f}' for g in gaps)} mm "
                                                     f"(= the tip deflection y {L['y']})")


# ----------------------------------------------------------------------------- v3d hook and cup
def check_hook():
    out("\n== v3d hook and coin cup")
    s, h = sc.V3D_SLOT, sc.HOOK
    rows = []
    for vid in sc.V3D_IDS:
        T = stl(sc.V3D_PN[vid], 'fit_coupons/v3d_finger-size-flex')
        bx = {0: (-3.0, 3.0), 2: (s['floor'] + 0.5, s['H'] - 0.5)}
        lo = faces_at(T, 1, 1, s['R'] - s['w'] / 2, box=bx)
        hi = faces_at(T, 1, -1, s['R'] + s['w'] / 2, box=bx)
        fl = faces_at(T, 2, 1, s['floor'], box={1: (s['R'] - 0.9, s['R'] + 0.9)})
        lw = [faces_at(T, 0, sg, sg * s['lever_w'] / 2, box={1: (s['R'] - 0.9, s['R'] + 0.9), 2: (0.5, s['floor'] - 0.5)})
              for sg in (1, -1)]
        ok = len(lo) and len(hi) and len(fl) and all(len(x) for x in lw)
        rows.append((vid, ok, s['w'] if ok else None, fl[:, :, 0].max() - fl[:, :, 0].min() if len(fl) else None))
    check(all(r[1] for r in rows),
          f"v3d load slot on all 5 coupons (STL faces): walls at y {s['R'] - s['w'] / 2} / {s['R'] + s['w'] / 2} (width "
          f"{s['w']}, centre r {s['R']}), floor z {s['floor']} across x {rows[0][3]:.1f}, lever faces x +-{s['lever_w'] / 2} under it")
    Th = stl(sc.PN['hook']).reshape(-1, 3)
    t = Th[:, 2].max() - Th[:, 2].min()
    B = gen.hook_boxes()
    clear = {'slot side (each)': (s['w'] - t) / 2, 'bar over the lever face': B['bar'][1][0] - s['lever_w'] / 2,
             'leg past the slot floor': B['leg'][0][0] - s['floor'], 'lip behind the lever bed face': -B['lip'][0][1]}
    check(all(abs(v - h['play']) < 1e-6 for v in clear.values()) and B['leg'][0][1] < s['H'] and B['leg'][1][0] < -s['lever_w'] / 2 - 2,
          f"hook GRIP-0319 (STL thickness {t:.3f}) in the v3d slot: " + ', '.join(f'{k} {v:.3f}' for k, v in clear.items())
          + f"; leg inside the slot depth (u {B['leg'][0][1]:.1f} < {s['H']}), leg ends {-B['leg'][1][0] - s['lever_w'] / 2:.1f} "
          f"below the lever; load line at r {s['R']} = the prediction radius")
    cp = sc.CUP
    Tc = stl(sc.PN['cup'])
    fl = faces_at(Tc, 2, 1, cp['bottom'])
    nb = len(groove_centres(fl, 0))
    deep = cp['h'] - cp['bottom'] - cp['bail_below'] - cp['bail_d'] / 2
    check(cp['id'] - cp['coin_d'] >= 0.5 and nb == cp['bores'] and deep >= cp['per_bore'] * cp['coin_t'] and cp['bores'] * cp['per_bore'] >= cp['coins'],
          f"cup GRIP-0318: {nb} bore floors at z {cp['bottom']} (STL), bores {cp['id']} for {cp['coin_d']} coins, {deep:.2f} deep under "
          f"the bail >= {cp['per_bore']} x {cp['coin_t']} = {cp['per_bore'] * cp['coin_t']:.0f}: {cp['bores'] * cp['per_bore']} coins")


# ----------------------------------------------------------------------------- README
def check_readme(r):
    out("\n== readme")
    t = open(os.path.join(VD, 'README.md'), encoding='utf-8').read()
    for key in sc.BLOCKS:
        a, b = f'<!-- pred-{key}:start -->', f'<!-- pred-{key}:end -->'
        ok = a in t and b in t and t[t.index(a) + len(a):t.index(b)] == '\n' + sc.block_text(r, key)
        check(ok, f"README block pred-{key} == strengthcoupons.py output (predictions = results JSON)")
    secs = [x for x in t.split('\n## ') if x.startswith(('Predicted', 'Test'))]
    check('NEEDS PRINT TEST' in t and t.count('€ 2') >= 4, f"README: NEEDS PRINT TEST present; '€ 2' {t.count('€ 2')} times")
    return secs


# ----------------------------------------------------------------------------- print
def check_print():
    out("\n== print")
    pns = sorted(set(sc.PN.values()))
    orient = json.load(open(os.path.join(VD, 'print_orient.json')))
    check(all(orient.get(pn) == [0, 0, -1] for pn in pns), f"print_orient.json: all {len(pns)} PNs bed face (-Z) down")
    fj = json.load(open(os.path.join(VD, 'fasteners.json')))
    check(fj == gen.FASTENERS and not fj['lines'], "fasteners.json: no fasteners, as generated")
    os.makedirs(SCRATCH, exist_ok=True)
    jobs, running = {}, []
    for pn in pns:
        p = os.path.join(VD, 'exports', parts.export(pn, sc.REV, 'stl'))
        sha = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        cache = os.path.join(SCRATCH, f"islands_{sha[:16]}.txt")
        if os.path.exists(cache):
            jobs[pn] = (None, cache)
            continue
        while len(running) >= 3:
            running[0].wait()
            running.pop(0)
        pr = subprocess.Popen(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=2G', '-p', 'MemorySwapMax=0', '--',
                               'python3', 'tools/islands.py', p, '0', '0', '-1'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, cwd=ROOT)
        running.append(pr)
        jobs[pn] = (pr, cache)
    for pn in pns:
        pr, cache = jobs[pn]
        if pr is not None:
            o, _ = pr.communicate()
            if pr.returncode == 0:
                open(cache, 'w').write(o)
            text, rc = o, pr.returncode
        else:
            text, rc = open(cache).read(), 0
        isl = [x for x in text.splitlines() if x.startswith('island')]
        check(rc == 0 and not isl, f"{pn}: tools/islands.py finds no island, bed face down{' ' + str(isl[:3]) if isl else ''}")
    r = subprocess.run(['python3', 'tools/printlist.py', '--check', sc.VDIR], capture_output=True, text=True, cwd=ROOT)
    check(r.returncode == 0, f"printlist --check {sc.VDIR} ({(r.stdout + r.stderr).strip()[-120:]})")


def check_plates():
    out("\n== plates (docs/plates_slice.log from mixed_plate_strength.py)")
    lp = os.path.join(VD, 'docs', 'plates_slice.log')
    t = open(lp, encoding='utf-8').read()
    import mixed_plate_strength as mp
    plog = [os.path.join(VD, 'exports', 'plates', f) for f in os.listdir(os.path.join(VD, 'exports', 'plates')) if f.endswith('.3mf')]
    check(all(os.path.getmtime(lp) >= os.path.getmtime(f) - 1 for f in plog) and len(plog) == 2,
          f"log newer than the {len(plog)} plate projects (re-running tools/plates.py drops the per-object settings)")
    bed = 'NO   one bed temperature in both ranges' in t and 'overlap none' in t
    check(bed and 'mixed plate feasible: NO' in t, "mixed PLA + PETG plate recorded NOT feasible: bed temperature ranges do not overlap "
                                                   "(step 5b criterion)")
    import re
    ok = re.findall(r"slice: ~([\d.]+) g, ~(\d+) min; warning_message '([^']*)'", t)
    sol = t.count('no sparse infill): YES')
    kept = re.findall(r"kept in the project for (\d+)/(\d+) objects", t)
    check(len(ok) == 2 and all(int(m) < 120 and not w for g, m, w in ok) and sol == 2 and all(a == b for a, b in kept),
          f"2 plates: {', '.join(f'~{g} g ~{m} min, warning {w!r}' for g, m, w in ok)}; per-object {mp.SOLID} kept; "
          f"0 sparse-infill moves in loaded sections on {sol}/2 plates")
    for f in plog:
        z = __import__('zipfile').ZipFile(f).read('Metadata/model_settings.config').decode()
        n = z.count('<object id=')
        check(all(z.count(f'key="{k}" value="{v}"') == n for k, v in mp.SOLID.items()),
              f"{os.path.basename(f)}: per-object {mp.SOLID} on all {n} objects in the shipped project")
    # reproducible: tools/build.sh runs <folder>/post_plates.sh after tools/plates.py, and the hook re-makes the PLA
    # plate (same PNs as mixed_plate_strength.PLA_PNS) and re-applies the per-object settings
    hook = os.path.join(VD, 'post_plates.sh')
    ht = open(hook, encoding='utf-8').read() if os.path.exists(hook) else ''
    bt = open(os.path.join(ROOT, 'tools', 'build.sh'), encoding='utf-8').read()
    import re
    only = re.search(r'--only\s+([\w,-]+)', ht)
    check(bool(ht) and 'fit_coupons/tools/mixed_plate_strength.py' in ht and only is not None
          and sorted(only.group(1).split(',')) == sorted(mp.PLA_PNS) and '--material PLA' in ht
          and ht.index('tools/plates.py') < ht.index('mixed_plate_strength.py')
          and 'post_plates.sh' in bt and bt.index('tools/plates.py "${PRODUCTS[@]}"') < bt.index('post_plates.sh'),
          f"{rel(hook)}: re-makes the PLA plate ({only.group(1) if only else '?'}) then runs mixed_plate_strength.py; "
          f"tools/build.sh runs it after tools/plates.py (a rebuild re-applies {mp.SOLID})")


def main():
    r = check_model()
    check_fit_tool()
    cmds = check_script()
    check_build(cmds)
    check_stl()
    check_hook()
    check_readme(r)
    check_plates()
    if '--no-islands' not in sys.argv:
        check_print()
    out(f"\n{NP[0]}/{NT[0]} PASS")
    with open(LOG, 'w', encoding='utf-8') as f:
        f.write('\n'.join(LINES) + '\n')
    return 0 if NP[0] == NT[0] else 1


if __name__ == '__main__':
    sys.exit(main())
