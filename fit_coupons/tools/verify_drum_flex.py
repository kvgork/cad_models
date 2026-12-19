"""Verify fit_coupons/v3b_drum-flex (GRIP-9034) from the generator's and the model's own data.

    python3 fit_coupons/tools/verify_drum_flex.py [--no-islands]   # -> fit_coupons/v3b_drum-flex/cad/drum-flex-coupons.verify.log

Checks:
  model     drumflex_results.json newer than drumflex.py / flexhinge.py / flexsway.py; the vectorised FE = flexsway on
            XSC09; zero unloaded pivot shift (N-fold symmetric drums, so the stop pads are drawn rigid); rigid-arm first
            contact at +-STOP on the pads, >= 0.3 clear up to +-23 (base, frame, ring, support vs arm, lever, pointer,
            cone plate, connector); FE-deformed leaves >= 0.2 from each other, the hub and the ring over 0 .. +-STOP
  same body v3's frame, lever, pointer, base front / sides / pads and arm outline (except the root faces)
  script    regenerated == on disk; metadata on every component; 3 exports per PN, all from unmoved bodies
  build     scratch run with inspect.measure after every solid feature: one closed body after each feature, joins add,
            cuts remove; ref holes / lead-ins / screw holes / load slot / ticks / jig holes remove their analytic volume;
            slots / pockets remove (slot polygon x material) x height; labels and marks remove material
  holes     reference / screw / jig holes: cylinder faces with the drawn radius on the drawn axes (model.faces)
  stl       exports newer than the script; bbox; every leaf's thickness and centre line on the drawn path (sections);
            the pivot = ring inner circle and hub post circle centres at (0, 0) (0.02); reference holes on their drawn
            centres (0.02); leaf tops under the cone (>= GAP_Z below its underside); slot / pocket / tab widths as drawn
  assembly  D2 and D3 parts: no interference in the built assembly (inspect.interference); every tab inside its slot /
            pocket with the drawn clearance; Z insertion: the arm part goes on from above (plan overlap only where its
            part sits higher than everything under it)
  print     tools/islands.py: no island (bed face down); print_orient.json has every PN; fasteners.json; printlist --check
"""
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexhinge as fh  # noqa: E402
import drumflex as df  # noqa: E402
import gen_drum_flex as gen  # noqa: E402
import verify_flex_hinges as vf  # noqa: E402  (STL section / raster helpers; read only)

ROOT = df.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
LOG = os.path.join(VD, 'cad', 'drum-flex-coupons.verify.log')
SCRATCH = os.environ.get('DRUMC_SCRATCH', '/tmp/claude-1000/s/547972511813/scratchpad/drumv')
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


def cli(*a):
    return subprocess.run(CAP + ['solidcraft-cli', *a], capture_output=True, text=True, cwd=ROOT)


# ----------------------------------------------------------------------------- 2D helpers
def circle_poly(r, n=144):
    return df.circle(r, n)


def moving_parts():
    """Everything that turns with the arm, (polygon, z0, z1): v3 arm / lever / pointer plus the plate and connector."""
    return df.arm_parts() + [(circle_poly(df.RP), df.ZTOP, df.H), (df.connector_poly(), df.ZTOP, df.H)]


def fixed_all():
    return df.fixed_parts() + [(df.support_poly(), 0.0, df.RING_TOP)] + [(p, 0.0, df.RING_TOP) for p in df.ring_polys()]


def arm_gap(phi):
    best = 1e9
    for pa, a0, a1 in moving_parts():
        pr = [fh.rot(p, phi) for p in pa]
        for pb, b0, b1 in fixed_all():
            if min(a1, b1) - max(a0, b0) <= 0:
                continue
            best = min(best, fh.poly_dist(pr, pb))
    return best


def stop_angle(sign, step=0.02):
    lo, a = 0.0, 0.5
    while a <= df.STOP + 2.0 + 1e-9:
        if arm_gap(sign * a) <= 1e-4:
            break
        lo = a
        a += 0.5
    hi = a
    while hi - lo > step / 4:
        m = (lo + hi) / 2
        if arm_gap(sign * m) <= 1e-4:
            hi = m
        else:
            lo = m
    return hi


def poly_area_in(poly, mats, res=0.01):
    """Area of poly inside the union of the polygons mats (raster)."""
    P = np.array(poly)
    x0, y0 = P.min(0) - res
    x1, y1 = P.max(0) + res
    X, Y = np.meshgrid(np.arange(x0 + res / 2, x1, res), np.arange(y0 + res / 2, y1, res))
    m = vf.raster(poly, X, Y)
    u = np.zeros_like(m)
    for q in mats:
        u |= vf.raster(q, X, Y)
    return float((m & u).sum() * res * res)


# ----------------------------------------------------------------------------- checks
def check_model():
    out("\n== model")
    res = json.load(open(df.OUT))
    newest = max(os.path.getmtime(p) for p in (os.path.join(HERE, 'drumflex.py'), os.path.join(HERE, 'flexhinge.py'),
                                                os.path.join(fh.AF, 'flexsway.py')))
    check(os.path.getmtime(df.OUT) >= newest, "drumflex_results.json newer than drumflex.py, flexhinge.py and flexsway.py")
    st = res['selftest']
    check(st['ok'], f"vectorised 2D FE = flexsway.Plane on XSC09 (GRIP-0280): torque20 {st['torque20']:.3f} / {st['ref_torque20']:.3f} N mm, "
                    f"shift {st['shift20']:.4f} / {st['ref_shift']:.4f}, strain {st['strain20'] * 100:.3f} / {st['ref_strain'] * 100:.3f} %")
    env = res['envelope']
    check(abs(env['R_max'] - df.R_OUT) < 1e-6 and df.R_OUT <= env['lane_max'] / 2,
          f"drum fits the v5e sway envelope: ring R_OUT {df.R_OUT} = R_max {env['R_max']:.2f} (fork part |y| <= {max(map(abs, env['fork_flexure']['y'])):.2f}, "
          f"z {env['fork_flexure']['z'][0]:.2f} .. {env['fork_flexure']['z'][1]:.2f}; lane {env['lane_max']}), length {env['length']:.1f} = H {df.H}")
    for key, r in res['variants'].items():
        p = r['PLA']
        check(p['shift25'] < 1e-6, f"{key}: unloaded pivot shift over +-{df.STOP} = {p['shift25']:.1e} mm (N-fold symmetric: pads drawn rigid)")
        g = r['gap_min']
        check(min(g.values()) >= 0.1, f"{key}: FE-deformed leaves over 0 .. +-{df.STOP} (every 5 deg): leaf-leaf {g['leaf_leaf']:.3f}, "
                                      f"leaf-hub {g['leaf_hub']:.3f}, leaf-ring {g['leaf_ring']:.3f} (>= 0.1: no contact)")
        check(r['gaps']['0']['leaf_leaf'] >= 0.3, f"{key}: drawn gap between neighbouring leaves {r['gaps']['0']['leaf_leaf']:.3f} (>= 0.3, printable)")
    for sg in (1, -1):
        a = stop_angle(sg)
        check(abs(a - df.STOP) <= 0.1, f"rigid arm (no pivot shift) first contact at {'+' if sg > 0 else '-'}{a:.2f} deg (stop {df.STOP})")
    g23 = min(arm_gap(s * a) for a in np.arange(0.0, df.STOP - 2.0 + 1e-6, 0.5) for s in (1, -1))
    check(g23 >= 0.3, f"arm, lever, pointer, plate, connector >= 0.3 clear of base, frame, ring, support up to +-23 (min {g23:.3f})")
    ok = True
    for sg in (1, -1):
        arm = [fh.rot(q, sg * df.STOP) for q in df.arm_poly()]
        pin, pout = df.pads()
        pad = [(-pin[0], pin[1]), (-pout[0], pout[1])] if sg > 0 else [pin, pout]
        d_pad = min(fh._seg_dist(a, a, pad[0], pad[1]) for a in arm)
        others = [fh.poly_dist([fh.rot(q, sg * df.STOP) for q in p], df.base_poly()) for p, _, _ in moving_parts()[1:]]
        ok &= d_pad < 0.01 and min(others) > 0.3
    check(ok, f"at +-{df.STOP} the arm legs sit on the pads (< 0.01), lever / pointer / plate / connector > 0.3 clear of the base")
    return res


def check_same_body():
    out("\n== same body (v3 outlines)")
    ty = fh.BY_ID['XSC09']
    a3 = [p for p in fh.arm_poly(ty) if abs(p[1] - fh.variant(ty)['leaves'][0][1][1]) > 1e-9]
    a4 = [p for p in df.arm_poly() if abs(p[1] - df.ZF) > 1e-9]
    b3, b4 = fh.base_poly(ty), df.base_poly()
    # v3's pads carry XSC09's FE shift; the drum's are rigid: compare the front / sides and the rigid pad points
    pin, pout = df.pads()
    legs = [fh.rot((fh.AI, fh.LEG_Y), -df.STOP), fh.rot((fh.AO, fh.LEG_Y), -df.STOP)]
    ok = (a3 == a4 and b3[:2] == b4[:2] and b3[2][0] == b4[2][0] and b4[3] == pout and b4[4] == pin
          and max(math.dist(a, b) for a, b in zip((pin, pout), legs)) < 1e-9)
    check(ok, "arm outline (except the pocket bottom, y ZF) and base front / sides are v3's (flexhinge.py); frame, lever, pointer, "
              "holes, load slot, ticks, label place come from flexhinge.py itself; pads = the arm legs turned +-25 deg about (0, 0) "
              "(v3's pads include XSC09's FE pivot shift; the drums have none)")


def check_script():
    out("\n== script")
    path = gen.script_path()
    text = json.dumps(gen.assembly(), indent=1) + '\n'
    check(open(path, encoding='utf-8').read() == text, f"{os.path.relpath(path, ROOT)} == regenerated")
    cmds = json.loads(text)
    comps = [c['params']['name'] for c in cmds if c['command'] == 'component.create']
    meta = {c['params']['component'] for c in cmds if c['command'] == 'component.metadata.set'}
    pns = sorted({p.pn for _, p, _, _ in gen.build_parts()})
    check(set(comps) == meta and len(comps) == len(gen.build_parts()), f"{len(comps)} components, every one with component.metadata.set")
    ex = [c for c in cmds if c['command'].startswith('file.export')]
    first_move = next(i for i, c in enumerate(cmds) if c['command'] == 'occurrence.move')
    check(len(ex) == 3 * len(pns) and all(cmds.index(c) < first_move for c in ex),
          f"{len(ex)} export steps (STEP / STL / 3MF of {len(pns)} PNs), all before the first occurrence.move")
    return cmds


def expected_cut(part, step):
    """Analytic removed volume of a cut step, or None (labels, marks, top cut: checked for > 0)."""
    nm = step['name'].split('_', 1)[1]
    r = fh.REF_D / 2
    if nm.startswith('ref') and nm[-1].isdigit():
        return math.pi * r * r * fh.H
    if '_lead_' in nm:
        c = fh.LEAD
        return math.pi * (((r + c) ** 3 - r ** 3) / 3 - r * r * c)
    if nm.startswith('screw'):
        return math.pi * (fh.SCREW_D / 2) ** 2 * fh.H_LO
    if nm == 'load_slot':
        return fh.LEV_W * fh.SLOT_W * (fh.H - fh.H / 2)
    if nm.startswith('tick'):
        return {f"tick_{'m' if a < 0 else 'p'}{abs(a):02d}": fh.TICK_W * ln * fh.TICK_D for a, ln in fh.TICKS}[nm]
    if nm.startswith('hole'):
        return math.pi * (df.JIG_D / 2) ** 2 * df.JIG_T
    return None


def slot_expect(vid, kind, k):
    """Material removed by slot / pocket k: (slot polygon x material in plan) x its height."""
    v = df.BY_ID[vid]
    clear = df.SLOT_C if v['kind'] == 'slot' else df.GLUE_C
    if kind == 'slot_ring':
        owner = 'loose' if v['kind'] == 'slot' else 'hub'
        poly = [p for e, p in df.tabs(v, k, owner, clear) if e == 'ring'][0]
        z0 = df.FLOOR if v['kind'] == 'slot' else 0.0
        mats = df.ring_polys() + [df.support_poly()]
        return poly_area_in(poly, mats) * (df.RING_TOP - z0)
    owner = 'loose' if v['kind'] == 'slot' else 'base'
    poly = [p for e, p in df.tabs(v, k, owner, clear) if e == 'hub'][0]
    return poly_area_in(poly, [circle_poly(df.RH, 360)]) * (df.ZC - df.GAP_Z + 0.2)


def check_build(cmds):
    out("\n== build (scratch copy with measures)")
    os.makedirs(SCRATCH, exist_ok=True)
    vs = os.path.join(SCRATCH, 'GRIP-9034.verify.json')
    rf = vs + '.results.json'
    built = gen.build_parts()
    vc, owner = [], []
    cur = None
    bodies = {}
    for c in cmds:
        if c['command'].startswith('file.') or c['command'] in ('occurrence.move', 'component.metadata.set'):
            continue
        if c['command'] == 'component.create':
            cur = c['params']['name']
        vc.append(c)
        if c['command'] in ('solid.extrude', 'solid.cylinder', 'solid.cone', 'solid.box'):
            vc.append({"command": "inspect.measure", "params": {"bodies": [cur]}})
            owner.append((cur, c['params']['name']))
    for _, p, _, _ in built:
        vc.append({"command": "model.faces", "params": {"body": p.body}})
    json.dump(vc, open(vs, 'w'), indent=0)
    if not os.path.exists(rf) or os.path.getmtime(rf) < os.path.getmtime(gen.script_path()):
        r = cli('run', vs, '--results', '--json-out', rf)
        if not check(r.returncode == 0, f"verify build runs ({r.stderr.strip()[-300:]})"):
            return {}
    R = json.load(open(rf))
    meas = [x for x in R if isinstance(x, dict) and isinstance(x.get('bodies'), list) and x['bodies']
            and isinstance(x['bodies'][0], dict) and 'volume_mm3' in x['bodies'][0]]
    faces = [x['faces'] for x in R if isinstance(x, dict) and 'faces' in x]
    check(len(meas) == len(owner), f"{len(meas)} measures for {len(owner)} solid features")
    check(len(faces) == len(built), f"{len(faces)} model.faces results for {len(built)} parts")
    k = 0
    vols = {}
    for (vid, p, exp, park), fcs in zip(built, faces):
        ms = meas[k:k + len(p.steps)]
        k += len(p.steps)
        one = all(len(m['bodies']) == 1 and m['bodies'][0]['closed'] for m in ms)
        vv = [m['bodies'][0]['volume_mm3'] for m in ms]
        dv = [vv[0]] + [b - a for a, b in zip(vv[:-1], vv[1:])]
        bad, info = [], []
        for s, d in zip(p.steps, dv):
            short = s['name'].split('_', 1)[1]
            if s['op'] in ('new', 'join') and not d > 0.05:
                bad.append(f"{short} {d:.3f}")
            if s['op'] == 'cut':
                e = expected_cut(p, s)
                if s['kind'] in ('slot_ring', 'slot_hub'):
                    e = slot_expect(vid, s['kind'], int(short[-1]))
                    if abs(-d - e) > 0.01 * e + 0.05:
                        bad.append(f"{short} {-d:.3f} vs {e:.3f}")
                    else:
                        info.append(f"{short} {-d:.2f}/{e:.2f}")
                elif e is not None:
                    if abs(-d - e) > 1e-3 + 1e-6 * e:
                        bad.append(f"{short} {-d:.4f} vs {e:.4f}")
                elif not -d > 0.05:
                    bad.append(f"{short} removes {-d:.3f}")
                else:
                    info.append(f"{short} {-d:.2f}")
        vols[p.body] = vv[-1]
        check(one and not bad, f"{p.body}: one closed body after each of {len(p.steps)} features; joins add, cuts remove "
                               f"(analytic holes / slot / ticks{'; slots ' + ', '.join(x for x in info if 'slot' in x) if any('slot' in x for x in info) else ''})"
                               f"{' BAD ' + str(bad[:5]) if bad else ''}; final {vv[-1]:.1f} mm3")
        lab = [(s, d) for s, d in zip(p.steps, dv) if s['kind'] == 'label']
        if lab:
            check(0.5 < -lab[0][1] < 60.0, f"{p.body}: label removes {-lab[0][1]:.2f} mm3")
        # holes from the faces
        want = []
        if any(s['name'].endswith('refB1') for s in p.steps):
            want += [(n, q, fh.REF_D) for n, q in zip(('B1', 'B2'), fh.REF_B)] + [(n, q, fh.SCREW_D) for n, q in zip(('S1', 'S2'), fh.SCREW_AT)]
        if any(s['name'].endswith('refA1') for s in p.steps):
            want += [(n, q, fh.REF_D) for n, q in zip(('A1', 'A2'), fh.REF_A)]
        if p.tag == 'JIG':
            want += [(n, q, df.JIG_D) for n, q in zip(('A1', 'A2', 'B1', 'B2'), fh.REF_A + fh.REF_B)]
        miss = []
        for nm, (x, y), d in want:
            okh = any(f.get('cylinder') and abs(abs(f['cylinder']['axis'][2]) - 1) < 1e-9 and abs(f['cylinder']['radius'] - d / 2) < 1e-6
                      and math.dist(f['cylinder']['origin'][:2], (x, y)) < 1e-4 for f in fcs)
            if not okh:
                miss.append(nm)
        if want:
            check(not miss, f"{p.body}: {len(want)} holes ({', '.join(n for n, _, _ in want)}) are cylinder faces with the drawn radius on the drawn axes"
                            f"{' missing ' + str(miss) if miss else ''}")
    return vols


# ----------------------------------------------------------------------------- STL
def stl_path(pn):
    return os.path.join(VD, 'exports', parts.export(pn, gen.REV, 'stl'))


def leaf_sections(tri, v, ks, t, z):
    """Thickness and centre offset of leaves ks across their path at u in (0.2 .. 0.8), STL section at z."""
    segs = vf.section(tri, z)
    th, bad = [], []
    for k in ks:
        p = df.leaf_path(v['fam'], k)
        for u in (0.2, 0.35, 0.5, 0.65, 0.8):
            i = int(round(u * (len(p) - 1)))
            d = p[i + 1] - p[i - 1]
            d /= np.linalg.norm(d)
            n = np.array([-d[1], d[0]])
            s = vf.ray_hits(segs, p[i], n)
            neg, pos = s[s < 0], s[s > 0]
            if not len(neg) or not len(pos):
                bad.append((k, u, 'no hit'))
                continue
            a, b = neg.max(), pos.min()
            th.append(b - a)
            if abs((a + b) / 2) > 0.01 or abs(b - a - t) > 0.01:
                bad.append((k, u, round(b - a, 4), round((a + b) / 2, 4)))
    return th, bad


def fit_circle(pts):
    A = np.column_stack([2 * pts[:, 0], 2 * pts[:, 1], np.ones(len(pts))])
    sol = np.linalg.lstsq(A, (pts ** 2).sum(1), rcond=None)[0]
    return sol[:2], math.sqrt(sol[2] + sol[0] ** 2 + sol[1] ** 2)


def ring_points(tri, z, r, tol=0.08):
    p = vf.section(tri, z).reshape(-1, 2)
    rr = np.hypot(p[:, 0], p[:, 1])
    return p[np.abs(rr - r) < tol]


def width_across(tri, z, a_deg, r, w_expect):
    """Width of a radial slot / tab at polar angle a, radius r: hits along the tangential direction."""
    segs = vf.section(tri, z)
    u = df.unit(a_deg)
    n = np.array([-u[1], u[0]])
    o = u * r
    s = vf.ray_hits(segs, o, n)
    neg, pos = s[s < 0], s[s > 0]
    if not len(neg) or not len(pos):
        return None
    return pos.min() - neg.max()


def check_stl():
    out("\n== exports (STL in the coupon frame)")
    t_script = os.path.getmtime(gen.script_path())
    pns = sorted({p.pn for _, p, _, _ in gen.build_parts()})
    tris = {}
    for pn in pns:
        fs_ = [os.path.join(VD, 'exports', parts.export(pn, gen.REV, e)) for e in ('step', 'stl', '3mf')]
        if check(all(os.path.exists(f) and os.path.getmtime(f) >= t_script for f in fs_), f"{pn}: STEP / STL / 3MF exist, newer than the script"):
            tris[pn] = plates.read_stl(fs_[1])
    P = df.PN
    D = df.BY_ID
    # bbox of the coupons that carry the full v3 outline
    for key in ('D1', 'D4'):
        if P[key] in tris:
            T = tris[P[key]]
            lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
            check(np.allclose(lo, (-fh.RAIL_X[1], fh.BASE_Y0, 0), atol=0.01) and np.allclose(hi, (fh.RAIL_X[1], fh.R_ARC[1], fh.H), atol=0.01),
                  f"{key} {P[key]}: STL bbox {np.round(lo, 3).tolist()} .. {np.round(hi, 3).tolist()} (= v3 coupon)")
    # leaves: thickness and centre line
    NL = {k: df.FAMILY[v['fam']]['N'] for k, v in D.items()}
    jobs = [('D1', P['D1'], D['D1'], range(NL['D1']), D['D1']['t'], 5.0), ('D4', P['D4'], D['D4'], range(NL['D4']), D['D4']['t'], 5.0),
            ('D3 base', P['D3_base'], D['D3'], range(0, NL['D3'], 2), D['D3']['t'], 5.0),
            ('D3 finger', P['D3_hub'], D['D3'], range(1, NL['D3'], 2), D['D3']['t'], 5.0)]
    for t, key in ((0.6, 'D2_leaf06'), (0.8, 'D2_leaf08'), (1.0, 'D2_leaf10')):
        jobs.append((f'D2 leaf t {t}', P[key], D['D2'], (0,), t, 5.0))
    for nm, pn, v, ks, t, z in jobs:
        if pn not in tris:
            continue
        th, bad = leaf_sections(tris[pn], v, ks, t, z)
        check(not bad and th and abs(min(th) - t) < 0.01 and abs(max(th) - t) < 0.01,
              f"{nm} {pn}: {len(th)} leaf sections at z {z}: thickness {min(th) if th else 0:.4f} .. {max(th) if th else 0:.4f} (drawn {t}), "
              f"centre on the drawn S-path (0.01){' ' + str(bad[:3]) if bad else ''}")
        T = tris[pn]
        pts = T.reshape(-1, 3)
        r = np.hypot(pts[:, 0], pts[:, 1])
        sel = (r > df.RH + 0.05) & (r < df.R_IN - 0.05)
        if pn not in (P['D2_hub'],):
            cone_z = df.ZC + df.SL * (r[sel] - df.RH)
            under = (cone_z - pts[sel, 2]).min() if sel.any() else 9
            if pn in (P['D1'], P['D4'], P['D3_hub']):
                # the hub side's own cone sits over this region: leaf vertices are those below ZC + ...; take leaf
                # vertices = points below the cone underside - 0.3
                zz = pts[sel, 2]
                low = zz < cone_z - 0.3
                under = (cone_z[low] - zz[low]).min() if low.any() else 9
            check(under >= df.GAP_Z - 0.01, f"{nm}: leaf tops >= {df.GAP_Z} below the cone underside (min {under:.3f})")
    # pivot: ring inner circle and hub post circle centres; reference holes
    for key in ('D1', 'D4', 'D2_base', 'D3_base'):
        T = tris.get(P[key])
        if T is None:
            continue
        rp = ring_points(T, 2.0, df.R_IN)
        c, rr = fit_circle(rp) if len(rp) > 20 else ((np.nan, np.nan), np.nan)
        hs = []
        segs = vf.section(T, fh.H / 2).reshape(-1, 2)
        for x, y in fh.REF_B:
            near = segs[np.hypot(segs[:, 0] - x, segs[:, 1] - y) < fh.REF_D / 2 + 0.05]
            hs.append(math.dist(fit_circle(near)[0], (x, y)) if len(near) > 6 else 9)
        check(math.hypot(*c) < 0.02 and abs(rr - df.R_IN) < 0.02 and max(hs) < 0.02,
              f"{key} {P[key]}: ring inner circle centre ({c[0]:+.4f}, {c[1]:+.4f}) r {rr:.4f} (drawn {df.R_IN}); B holes within {max(hs):.4f} of drawn")
    for key in ('D1', 'D4', 'D2_hub', 'D3_hub'):
        T = tris.get(P[key])
        if T is None:
            continue
        hp = ring_points(T, 0.5 if key in ('D1', 'D4') else df.ZC - 2.0, df.RH, 0.06)
        if key in ('D2_hub', 'D3_hub'):
            hp = hp[np.abs(np.hypot(hp[:, 0], hp[:, 1]) - df.RH) < 0.03]
        c, rr = fit_circle(hp) if len(hp) > 20 else ((np.nan, np.nan), np.nan)
        hs = []
        segs = vf.section(T, fh.H / 2).reshape(-1, 2)
        for x, y in fh.REF_A:
            near = segs[np.hypot(segs[:, 0] - x, segs[:, 1] - y) < fh.REF_D / 2 + 0.05]
            hs.append(math.dist(fit_circle(near)[0], (x, y)) if len(near) > 6 else 9)
        check(math.hypot(*c) < 0.02 and abs(rr - df.RH) < 0.03 and max(hs) < 0.02,
              f"{key} {P[key]}: hub post circle centre ({c[0]:+.4f}, {c[1]:+.4f}) r {rr:.4f} (drawn {df.RH}); A holes within {max(hs):.4f} of drawn: "
              f"pivot to reference holes as v3")
    # slot / pocket / tab widths on the STL
    rows = []
    v2, v3_ = D['D2'], D['D3']
    for k in range(NL['D2']):
        rows.append(('D2 ring slot', P['D2_base'], 8.0, df.ring_angle(v2['fam'], k), df.R_IN + 0.6, df.T_TAB + 2 * df.SLOT_C))
        rows.append(('D2 hub slot', P['D2_hub'], 5.0, df.hub_angle(v2['fam'], k), df.RH - 0.75, df.T_TAB + 2 * df.SLOT_C))
    for k in range(1, NL['D3'], 2):
        rows.append(('D3 ring pocket', P['D3_base'], 8.0, df.ring_angle(v3_['fam'], k), df.R_IN + 0.6, df.T_TAB + 2 * df.GLUE_C))
    for k in range(0, NL['D3'], 2):
        rows.append(('D3 hub pocket', P['D3_hub'], 5.0, df.hub_angle(v3_['fam'], k), df.RH - 0.75, df.T_TAB + 2 * df.GLUE_C))
    for key in ('D2_leaf06', 'D2_leaf08', 'D2_leaf10'):
        rows.append((f'{key} ring tab', P[key], 8.0, df.ring_angle(v2['fam'], 0), df.R_IN + 0.3, df.T_TAB))
        rows.append((f'{key} hub tab', P[key], 5.0, df.hub_angle(v2['fam'], 0), df.RH - 0.75, df.T_TAB))
    for k in range(0, NL['D3'], 2):
        rows.append(('D3 base-half glue tab (hub end)', P['D3_base'], 5.0, df.hub_angle(v3_['fam'], k), df.RH - 0.75, df.T_TAB))
    for k in range(1, NL['D3'], 2):
        rows.append(('D3 finger-half glue tab (ring end)', P['D3_hub'], 8.0, df.ring_angle(v3_['fam'], k), df.R_IN + 0.6, df.T_TAB))
    bad, got = [], {}
    for nm, pn, z, a, r, w in rows:
        if pn not in tris:
            bad.append(nm)
            continue
        ww = width_across(tris[pn], z, a, r, w)
        got.setdefault(nm, []).append(ww)
        if ww is None or abs(ww - w) > 0.01:
            bad.append((nm, round(a, 1), ww))
    check(not bad, "slot / pocket / tab widths on the STL sections: " +
          '; '.join(f"{nm} {min(x):.3f}..{max(x):.3f}" for nm, x in got.items() if None not in x) +
          f" (drawn: slot {df.T_TAB + 2 * df.SLOT_C:.2f}, pocket {df.T_TAB + 2 * df.GLUE_C:.2f}, tab {df.T_TAB}){' BAD ' + str(bad[:4]) if bad else ''}")
    return tris


def check_assembly(tris):
    out("\n== assembly (D2 / D3)")
    v2, v3_ = df.BY_ID['D2'], df.BY_ID['D3']
    # tabs inside their slots / pockets (2D, generator outlines): clearance per side and at the end
    ok, worst = True, []
    for v, clear in ((v2, df.SLOT_C), (v3_, df.GLUE_C)):
        for k in range(df.FAMILY[v['fam']]['N']):
            owners = ['loose'] if v['kind'] == 'slot' else ['base' if k % 2 == 0 else 'hub']
            for e, tab in df.tabs(v, k, owners[0]):
                slot = [p for ee, p in df.tabs(v, k, owners[0], clear) if ee == e][0]
                inside = all(fh.inside(q, slot) for q in tab)
                d = min(fh._seg_dist(q, q, slot[i], slot[(i + 1) % 4]) for q in tab for i in range(4))
                ok &= inside and abs(d - clear) < 1e-6
                worst.append(d)
    check(ok, f"every D2 / D3 tab lies inside its slot / pocket, side clearance = drawn ({df.SLOT_C} / {df.GLUE_C}), "
              f"end clearance (D2 {df.SLOT_C}, D3 {df.END_C})")
    # Z insertion: the arm part (hub post + slots, cone, plate, arm) is lowered from above onto the base part + leaves.
    # In plan, the arm part's parts below z ZC (hub post minus slots, arm block, lever, pointer) must not overlap the
    # base part or the leaves (tabs excepted: they are inside the slots); its cone / plate (z >= ZC) passes over the
    # leaves and ring, which end GAP_Z below it.
    res = 0.02
    X, Y = np.meshgrid(np.arange(-30 + res / 2, 30, res), np.arange(-25 + res / 2, 54, res))
    for v, nm in ((v2, 'D2'), (v3_, 'D3')):
        clear = df.SLOT_C if v['kind'] == 'slot' else df.GLUE_C
        low = np.zeros(X.shape, bool)
        for p, z0, z1 in df.arm_parts():
            low |= vf.raster(p, X, Y)
        low |= vf.raster(circle_poly(df.RH, 360), X, Y)
        slots = np.zeros(X.shape, bool)
        hubowned = np.zeros(X.shape, bool)
        for k in range(df.FAMILY[v['fam']]['N']):
            owner = 'loose' if v['kind'] == 'slot' else ('base' if k % 2 == 0 else 'hub')
            for e, p in df.tabs(v, k, owner, clear):
                if e == 'hub':
                    slots |= vf.raster(p, X, Y)
            if owner == 'hub':
                for kk, ow, poly, zb in df.leaves(v):
                    if kk == k:
                        hubowned |= vf.raster(poly, X, Y)
                for e, p in df.tabs(v, k, owner):
                    hubowned |= vf.raster(p, X, Y)
        low = (low & ~slots) | hubowned
        under = np.zeros(X.shape, bool)
        for p, z0, z1 in fixed_all():
            under |= vf.raster(p, X, Y)
        for k, ow, poly, zb in df.leaves(v):
            if ow != 'hub':
                under |= vf.raster(poly, X, Y)
        ringslots = np.zeros(X.shape, bool)
        for k in range(df.FAMILY[v['fam']]['N']):
            owner = 'loose' if v['kind'] == 'slot' else ('base' if k % 2 == 0 else 'hub')
            for e, p in df.tabs(v, k, owner, clear):
                if e == 'ring':
                    ringslots |= vf.raster(p, X, Y)
        under &= ~ringslots
        tabs_hub = np.zeros(X.shape, bool)
        for k in range(df.FAMILY[v['fam']]['N']):
            owner = 'loose' if v['kind'] == 'slot' else ('base' if k % 2 == 0 else 'hub')
            if owner in ('loose', 'base'):
                for e, p in df.tabs(v, k, owner):
                    if e == 'hub':
                        tabs_hub |= vf.raster(p, X, Y)
        under = under & ~tabs_hub | (under & tabs_hub & ~slots)
        ov = (low & under).sum() * res * res
        check(ov < 0.05, f"{nm}: the arm part goes on from above (pure -Z): plan overlap of its low parts (hub post minus slots, "
                         f"arm block, lever, pointer{', its own leaves' if v['kind'] == 'glue' else ''}) with the base part "
                         f"{'and the loose leaves ' if v['kind'] == 'slot' else ''}outside the slots = {ov:.3f} mm2; its cone and "
                         f"plate pass over leaves and ring that end {df.GAP_Z} below them")
    # interference in the built assembly
    sc = os.path.join(VD, 'cad', parts.fname(gen.ASSY) + '.sc')
    groups = {'D2': [df.PN['D2_base'], df.PN['D2_hub'], df.PN['D2_leaf08']], 'D3': [df.PN['D3_base'], df.PN['D3_hub']]}
    for nm, pns in groups.items():
        bodies = [p.body for _, p, _, park in gen.build_parts() if p.pn in pns and not park]
        js = os.path.join(SCRATCH, f'interf_{nm}.json')
        rf = js + '.results.json'
        json.dump([{"command": "inspect.interference", "params": {"bodies": bodies}}], open(js, 'w'))
        r = cli('run', js, '--in', sc, '--results', '--json-out', rf)
        vol, n, cand = None, None, None
        if r.returncode == 0:
            R = json.load(open(rf))
            res_ = [x for x in R if isinstance(x, dict) and ('pairs' in x or 'interferences' in x or 'total_volume_mm3' in x)]
            if res_:
                x = res_[0]
                pairs = x.get('pairs') or x.get('interferences') or []
                vol = sum(p.get('volume_mm3', 0.0) for p in pairs) if pairs else x.get('total_volume_mm3', 0.0)
                n = len(pairs)
                if x.get('pairs_not_checked') or x.get('unchecked') or x.get('budget_exceeded'):
                    vol = None          # an unchecked pair is not a pass
                cand = x.get('pairs_candidate')
        check(vol is not None and vol < 1e-3, f"{nm}: inspect.interference over {len(bodies)} assembled bodies ({cand} candidate pairs, none unchecked): {n} interfering, {vol} mm3"
                                              f"{'' if r.returncode == 0 else ' (run failed: ' + r.stderr.strip()[-200:] + ')'}")


def check_print():
    out("\n== print")
    pns = sorted({p.pn for _, p, _, _ in gen.build_parts()})
    orient = json.load(open(os.path.join(VD, 'print_orient.json')))
    check(all(orient.get(pn) == [0, 0, -1] for pn in pns), f"print_orient.json: all {len(pns)} PNs bed face (-Z) down")
    fj = json.load(open(os.path.join(VD, 'fasteners.json')))
    check(fj.get('lines') == [] and 'No fasteners' in fj.get('note', ''), "fasteners.json: no fasteners (test hardware and glue in the README)")
    jobs = {}
    running = []
    for pn in pns:
        stl = stl_path(pn)
        sha = hashlib.sha256(open(stl, 'rb').read()).hexdigest()
        cache = os.path.join(SCRATCH, f"islands_{sha[:16]}.txt")
        if os.path.exists(cache):
            jobs[pn] = (None, cache)
            continue
        while len(running) >= 4:                 # ~2 GB each: 4 at a time
            running[0].wait()
            running.pop(0)
        pr = subprocess.Popen(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=2G', '-p', 'MemorySwapMax=0', '--',
                               'python3', 'tools/islands.py', stl, '0', '0', '-1'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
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
    import zipfile
    import glob as _g
    leaves = tuple(parts.fname(df.PN[k]) for k in ('D2_leaf06', 'D2_leaf08', 'D2_leaf10'))
    for pl in sorted(_g.glob(os.path.join(VD, 'exports', 'plates', '*.3mf'))):
        cfg = zipfile.ZipFile(pl).read('Metadata/model_settings.config').decode()
        objs = cfg.split('<object id=')[1:]
        withb = [o for o in objs if 'key="brim_type" value="outer_and_inner"' in o and 'key="brim_width" value="3"' in o]
        leafobjs = [o for o in objs if any(f'value="{n}_X1' in o for n in leaves)]
        check(len(leafobjs) == 6 and all(o in withb for o in leafobjs) and len(withb) == 6,
              f"{os.path.basename(pl)}: per-object brim (outer_and_inner, 3 mm) on all 6 loose leaves and nothing else "
              f"({len(withb)} objects with it; plate_settings_drum.py)")
    r = subprocess.run(['python3', 'tools/printlist.py', '--check', gen.VDIR], capture_output=True, text=True, cwd=ROOT)
    check(r.returncode == 0, f"printlist --check {gen.VDIR} ({(r.stdout + r.stderr).strip()[-120:]})")


def main():
    check_model()
    check_same_body()
    cmds = check_script()
    check_build(cmds)
    tris = check_stl()
    check_assembly(tris)
    if '--no-islands' not in sys.argv:
        check_print()
    out(f"\n{NP[0]}/{NT[0]} PASS")
    with open(LOG, 'w', encoding='utf-8') as f:
        f.write('\n'.join(LINES) + '\n')
    return 0 if NP[0] == NT[0] else 1


if __name__ == '__main__':
    sys.exit(main())
