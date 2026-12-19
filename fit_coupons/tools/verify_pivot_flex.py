"""Verify fit_coupons/v3c_rigid-pivot-flex (GRIP-9035) from the generator's and the model's own data.

    python3 fit_coupons/tools/verify_pivot_flex.py [--no-islands]   # -> .../cad/rigid-pivot-flex-coupons.verify.log

Checks:
  model     pivotflex_results.json newer than its sources; the generalised FE = flexhinge's FE on v3's CW; per planar
            variant: torque at 20 deg under the brake hold, strain at 20 deg <= EPS_ALLOW (R4: reported as a miss, a
            single-stage pivot; R1b: 1.1 %, the thick-wall bracket), Fz14 / Fy5 converge; drawn gaps >= 0.3 at
            rest; FE-deformed leaves >= 0.2 from every body and >= 0.3 from each other, bodies >= 0.2 apart over
            0 .. +-25 (every 5 deg); slot leaves never touch their slot; reference-hole walls >= 0.5
  stops     arm moved by the FE (rotation + pivot shift) first touches the base at +-25 (0.15) on the moved pads;
            >= 0.3 clear of the base up to +-20
  same body v3's frame (rails, scale arc), lever, pointer, base front / sides, arm legs / top; v3c low plate = v3's
            outside the base block
  R3        pin: engagement in hub and yoke >= 2 d, pin inside the part stack; yoke footprint on the base top or over
            the relief; nothing that turns reaches under the yoke above the relief; dowel holes in the base block
  script    regenerated == on disk; metadata on every component; 3 exports per PN, all from unmoved bodies
  build     scratch run with inspect.measure after every solid feature: one closed body after each feature, joins add,
            cuts remove their analytic volume (holes, lead-ins, bore, slot, ticks); holes are cylinder faces where drawn
  stl       exports newer than the script; bbox; every leaf's thickness and centre line (sections at 3 heights);
            reference holes and the R3 bore on their drawn centres
  assembly  R3 coupon + yoke: no interference (inspect.interference)
  print     tools/islands.py: no island (bed face down); print_orient.json; fasteners.json = the R3 hardware;
            printlist --check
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
import pivotflex as pf  # noqa: E402
import gen_pivot_flex as gen  # noqa: E402
import verify_flex_hinges as vf  # noqa: E402  (STL section / raster helpers; read only)

ROOT = pf.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
LOG = os.path.join(VD, 'cad', 'rigid-pivot-flex-coupons.verify.log')
SCRATCH = os.environ.get('PIVOTC_SCRATCH', '/tmp/claude-1000/s/547972511813/scratchpad/pivotv')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemoryHigh=3.2G', '-p', 'MemorySwapMax=0', '--']
PLANAR = ('R1a', 'R1b', 'R2', 'R4')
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


# ----------------------------------------------------------------------------- model
def check_model():
    out("\n== model")
    res = json.load(open(pf.OUT))
    srcs = [os.path.join(HERE, f) for f in ('pivotflex.py', 'flexhinge.py', 'drumflex.py', 'drumflex_results.json')]
    srcs.append(os.path.join(fh.AF, 'flexsway.py'))
    check(os.path.getmtime(pf.OUT) >= max(map(os.path.getmtime, srcs)),
          "pivotflex_results.json newer than pivotflex.py, flexhinge.py, drumflex.py (+ results), flexsway.py")
    g = res['selftest_gfe']
    check(g['ok'], f"generalised 2D FE (free bodies + shared nodes) = flexhinge's FE on v3 CW: torque20 {g['torque20']:.2f} / "
                   f"{g['ref_torque20']:.2f} N mm, strain20 {g['strain20'] * 100:.3f} / {g['ref_strain20'] * 100:.3f} %")
    check(res['selftest_drumflex']['ok'], "drumflex selftest (R3's drum = v3b D1 numbers)")
    rd = open(os.path.join(VD, 'README.md'), encoding='utf-8').read()
    s4 = rd[rd.index('**Step 4b'):]
    s4 = s4[:s4.index('\n- **Step 4c')]
    check(pf.STEP4B['readme_marker'] in s4 and 'angle held' in rd and f"{pf.STEP4B['load_N']:.0f} N" in s4,
          f"README step 4b holds the arm angle ('{pf.STEP4B['readme_marker']}') at {pf.STEP4B['load_N']:.0f} N, the case the "
          "step-4b buckling check below uses; the shift table says its numbers are angle held")
    sb = {v: r['step4b'] for v, r in res['variants'].items()}
    ok = all(d[k]['converged'] for d in sb.values() for k in ('0', '20', '-20'))
    want = [f"{v} {sb[v]['0']['shift']:.2f} / {max(sb[v]['20']['shift'], sb[v]['-20']['shift']):.2f}" for v in sb]
    clip = [abs(sb[v]['20']['clip_N']) for v in sb]
    check(ok and all(w in s4 for w in want) and '19 mm' in s4,
          f"README step 4b quotes the as-tested predictions (0 / 20 deg, clip reaction at r {fh.R_TIP} included: "
          f"{min(clip):.1f} .. {max(clip):.1f} N): {'; '.join(want)}; 19 mm clip")
    eps = pf.fs.EPS_ALLOW['PLA']
    for vid, r in res['variants'].items():
        p = r['PLA']
        check(p['torque20'] < pf.HOLD, f"{vid}: torque at 20 deg {p['torque20']:.1f} N mm < brake hold {pf.HOLD} (PLA)")
        if vid == 'R4':
            check(p['strain20'] > eps, f"{vid}: strain at 20 deg {p['strain20'] * 100:.2f} % reported as ABOVE the {eps * 100:.0f} % "
                                        "target (single-stage four-bar: README says so)")
        else:
            lim = eps * (1.1 if vid == 'R1b' else 1.0)
            check(p['strain20'] <= lim, f"{vid}: strain at 20 deg {p['strain20'] * 100:.2f} % <= {lim * 100:.2f} %"
                                        f"{' (R1b is the thick-wall bracket: 1.1 % allowed, README says so)' if vid == 'R1b' else ''}; "
                                        f"25 deg {p['strain25'] * 100:.2f} %")
        ld = r['loaded']
        check(ld['Fz14']['converged'] and ld['Fy5']['converged'],
              f"{vid}: loaded paths (angle prescribed) converge for Fz14 {ld['Fz14']['shift_max']:.3f} and Fy5 "
              f"{ld['Fy5']['shift_max']:.3f} mm max shift over +-20")
        info(f"{vid}: Fz60 {'%.3f mm max shift' % ld['Fz60']['shift_max'] if ld['Fz60']['converged'] else 'no equilibrium'} "
             "(reported, not a pass criterion)")
        if vid in PLANAR:
            oa, s4 = r['offaxis'], pf.STEP4B
            need = s4['min_factor'] * s4['load_N']
            check(oa[s4['case']] >= need,
                  f"{vid}: test step 4b ({s4['load_N']:.0f} N along the arm, angle held by the pointer clip) is below the clipped "
                  f"buckling load {oa[s4['case']]:.1f} N / {s4['min_factor']:.0f} (free rotation would buckle at "
                  f"{oa['buckle_push_N']:.1f} N{', BELOW the test load' if oa['buckle_push_N'] < s4['load_N'] else ''}; held {oa['buckle_push_held_N']:.1f} N)")
        if vid not in PLANAR:
            continue
        gm = r['gap_min']
        g0 = r['gaps']['0']
        check(g0['leaf_leaf'] >= 0.3 and g0['leaf_body'] >= 0.2 and g0['body_body'] >= 0.3,
              f"{vid}: drawn gaps at rest: leaf-leaf {g0['leaf_leaf']:.3f}, leaf-body {g0['leaf_body']:.3f}, body-body "
              f"{g0['body_body'] if g0['body_body'] < 1e8 else 'n/a'} (>= 0.3 / 0.2 / 0.3)")
        check(gm['leaf_leaf'] >= 0.3 and gm['leaf_body'] >= 0.2 and gm['body_body'] >= 0.2,
              f"{vid}: FE-deformed over 0 .. +-{pf.STOP} (every 5 deg): leaf-leaf {gm['leaf_leaf']:.3f}, leaf-body (slots, root "
              f"arcs, intermediate bodies) {gm['leaf_body']:.3f}, body-body {gm['body_body'] if gm['body_body'] < 1e8 else 'n/a'}")
        L = pf.layout(gen.cad_params(vid), True)
        polys = [L.base, L.arm] + [q for qs in L.bodies.values() for q in qs] + [q for _, q in pf.cad_leaves(L)]
        check(all(pf.simple(q) for q in polys), f"{vid}: all {len(polys)} drawn outlines (base, arm, bodies, leaves) are simple "
                                                "polygons (no edge touches or crosses another)")
        hw = r['hole_walls']
        check(min(hw.values()) >= 0.5, f"{vid}: reference-hole walls (lead-in radius) to slots / root faces / leaves: "
                                       + ', '.join(f"{k} {v:.2f}" for k, v in hw.items()) + " (>= 0.5)")
    return res


def _moved_arm(L, phi, sh):
    out_ = []
    for poly in [L.arm, fh.lever_poly(), fh.pointer_poly()] + L.bodies.get('M', []):
        out_.append(pf.rotT(poly, phi, sh))
    return out_


def _fixed(L):
    return [np.asarray(L.base)] + [np.asarray(q) for q in L.bodies.get('F', [])] + \
        [np.asarray(q) for q in fh.frame_polys()[1:] + pf.lowplate_polys()]


def check_stops(res):
    out("\n== stops (arm moved by the FE: rotation + pivot shift)")
    for vid in PLANAR:
        p = gen.cad_params(vid)
        L = pf.layout(p, True)
        curve = res['variants'][vid]['curve']
        fixed = _fixed(L)

        def gap(phi):
            sh = pf.shift_at(curve, phi)
            mv = _moved_arm(L, phi, sh)
            return min(pf.poly_dist(a, b) for a in mv for b in fixed)
        ok, txt = True, []
        for sg in (1, -1):
            lo, hi = 20.0, pf.STOP + 1.0
            if gap(sg * hi) > 1e-3:
                ok = False
                txt.append(f"{'+' if sg > 0 else '-'}: no contact by {hi}")
                continue
            while hi - lo > 0.01:
                m = (lo + hi) / 2
                if gap(sg * m) > 1e-3:
                    lo = m
                else:
                    hi = m
            ok &= abs(hi - pf.STOP) <= 0.15
            txt.append(f"{'+' if sg > 0 else '-'}{hi:.2f}")
        g20 = min(gap(s * a) for a in np.arange(0.0, 20.0 + 1e-9, 2.0) for s in (1, -1))
        check(ok and g20 >= 0.3, f"{vid}: first contact arm / base at {', '.join(txt)} deg (stop {pf.STOP}, pads moved by the FE shift "
                                 f"{res['variants'][vid]['shift_pad']}); >= 0.3 clear up to +-20 (min {g20:.3f})")


def check_same_body():
    out("\n== same body (v3 outlines)")
    ty = fh.BY_ID['XSC09']
    a3 = fh.arm_poly(ty)
    b3 = fh.base_poly(ty)
    for vid in PLANAR:
        L = pf.layout(gen.cad_params(vid), True)
        a4 = L.arm
        legs = a4[:3] + a4[-7:]
        legs3 = a3[:3] + a3[-7:]
        same_arm = len(legs) == len(legs3) and all(math.dist(a, b) < 1e-9 for a, b in zip(legs[:2] + legs[4:], legs3[:2] + legs3[4:]))
        same_base = L.base[:2] == b3[:2] and L.base[2][0] == b3[2][0]
        check(same_arm and same_base, f"{vid}: arm legs / top / chamfers and base front / sides are v3's (flexhinge.py); "
                                      "root faces new; frame rails, scale arc, lever, pointer, ticks, screws, B holes, "
                                      "label, load slot from flexhinge.py itself")
    lp = pf.lowplate_polys()
    full = fh.frame_polys()[0]
    ok = all(min(x for x, _ in q) >= fh.BASE_X - 1.0 - 1e-9 or max(x for x, _ in q) <= -(fh.BASE_X - 1.0) + 1e-9 for q in lp) and \
        all(min(y for _, y in q) == full[0][1] and max(y for _, y in q) == full[2][1] for q in lp)
    check(ok, "v3c low plate = v3's (y -24 .. -11, z 0 .. 5) outside |x| 21 only: under the flexure and the slots the "
              "bed side stays open")


def check_r3():
    out("\n== R3 pin, yoke, relief")
    gm = pf.pin_geometry(gen.DP)
    d = gen.DP['pin_d']
    check(gm['engage_hub'] >= 2 * d and gm['engage_yoke'] >= 2 * d and gm['pin_bot'] >= 0.0 and gm['pin_top'] < gm['z_y1'],
          f"pin D3 x {gen.DP['pin_len']:.0f}: z {gm['pin_bot']:.1f} .. {gm['pin_top']:.1f}; {gm['engage_hub']:.1f} in the hub bore, "
          f"{gm['engage_yoke']:.1f} in the yoke (>= 2 d), {gm['air']:.1f} air between, top {gen.DP['pin_sink']} under the yoke top")
    # yoke footprint: the part beyond the relief radius lies on the base block top
    res = 0.02
    X, Y = np.meshgrid(np.arange(-20 + res / 2, 20, res), np.arange(-26 + res / 2, 8, res))
    yk = vf.raster(gen.yoke_poly(), X, Y)
    base = vf.raster(df.base_poly(), X, Y)
    rr = np.hypot(X, Y)
    unsup = yk & ~base & (rr > gen.RELIEF_R)
    far = unsup & (rr > df.R_BASE + 0.05)
    check(not far.any(), f"yoke footprint outside the relief circle R {gen.RELIEF_R} lies on the base top except over the "
                         f"{df.R_BASE - gen.RELIEF_R:.1f} gap to the base root arc R {df.R_BASE} ({unsup.sum() * res * res:.2f} mm2 there); "
                         f"{far.sum() * res * res:.2f} mm2 elsewhere")
    yp = np.asarray(gen.yoke_poly())
    bd = min(float(pf._seg_d(np.array([b]), yp, np.roll(yp, -1, 0)).min()) - 1.5 for b in fh.REF_B)
    check(bd >= 1.5, f"yoke stays {bd:.2f} from the B reference dowels (D3, standing out of the base top): caliper jaws reach "
                     "them (>= 1.5)")
    # nothing that turns (top at z H) reaches under the yoke outside the relief, over +-25 deg
    worst = 9.0
    for phi in np.arange(-pf.STOP, pf.STOP + 1e-9, 1.0):
        for poly, z0, z1 in df.arm_parts() + [(df.connector_poly(), df.ZTOP, df.H)]:
            if z1 < fh.H - 1e-6:
                continue
            m = vf.raster([fh.rot(q, phi) for q in poly], X, Y) & (rr > gen.RELIEF_R)
            if m.any():
                yy = vf.raster(gen.yoke_poly(), X, Y)
                if (m & yy).any():
                    worst = -1.0
                else:
                    pts = np.c_[X[m], Y[m]]
                    pg = np.asarray(gen.yoke_poly())
                    worst = min(worst, float(pf._seg_d(pts[::7], pg, np.roll(pg, -1, 0)).min()))
    check(worst >= 0.3, f"over +-{pf.STOP} deg the arm / lever / connector (top z {fh.H}) stay >= 0.3 from the yoke footprint "
                        f"outside the relief (min {worst:.2f}); inside R {gen.RELIEF_R} all of it is {gen.DP['plate_drop']} under the yoke")
    walls = []
    for x, y in gen.DP['dowels']:
        c = np.array([[x + 1.85 * math.cos(t), y + 1.85 * math.sin(t)] for t in np.linspace(0, 2 * math.pi, 120)])
        for pg in (df.base_poly(), gen.yoke_poly()):
            pg = np.asarray(pg)
            walls.append(float(pf._seg_d(c, pg, np.roll(pg, -1, 0)).min()))
        for q in list(fh.REF_B) + list(fh.SCREW_AT):
            walls.append(math.dist((x, y), q) - 1.85 - 1.85)
    check(min(walls) >= 0.8, f"yoke dowel holes: walls to the base / yoke outlines and to the B / screw holes >= 0.8 (min {min(walls):.2f})")


# ----------------------------------------------------------------------------- script and build
def check_script():
    out("\n== script")
    path = gen.script_path()
    text = json.dumps(gen.assembly(), indent=1) + '\n'
    check(open(path, encoding='utf-8').read() == text, f"{os.path.relpath(path, ROOT)} == regenerated")
    cmds = json.loads(text)
    comps = [c['params']['name'] for c in cmds if c['command'] == 'component.create']
    meta = {c['params']['component'] for c in cmds if c['command'] == 'component.metadata.set'}
    built = gen.build_parts()
    pns = sorted({p.pn for _, p in built})
    check(set(comps) == meta and len(comps) == len(built), f"{len(comps)} components, every one with component.metadata.set")
    ex = [c for c in cmds if c['command'].startswith('file.export')]
    first_move = next(i for i, c in enumerate(cmds) if c['command'] == 'occurrence.move')
    check(len(ex) == 3 * len(pns) and all(cmds.index(c) < first_move for c in ex),
          f"{len(ex)} export steps (STEP / STL / 3MF of {len(pns)} PNs), all before the first occurrence.move")
    return cmds


def _cone_vol(r, c):
    return math.pi * (((r + c) ** 3 - r ** 3) / 3 - r * r * c)


def expected_cut(part, step):
    nm = step['name'].split('_', 1)[1]
    r = fh.REF_D / 2
    gm = pf.pin_geometry(gen.DP)
    if (nm.startswith('ref') or nm.startswith('yoke_dowel')) and nm[-1].isdigit():
        return math.pi * r * r * fh.H
    if '_lead_' in nm or nm.endswith('_lead'):
        return _cone_vol(r, fh.LEAD)
    if nm.startswith('screw'):
        return math.pi * (fh.SCREW_D / 2) ** 2 * fh.H_LO
    if nm == 'load_slot':
        return fh.LEV_W * fh.SLOT_W * (fh.H - fh.H / 2)
    if nm.startswith('tick'):
        return {f"tick_{'m' if a < 0 else 'p'}{abs(a):02d}": fh.TICK_W * ln * fh.TICK_D for a, ln in fh.TICKS}[nm]
    if nm == 'pin_bore':
        return math.pi * (gen.DP['bore_d'] / 2) ** 2 * gm['hub_top']
    if nm == 'pin_hole':
        return math.pi * r * r * gen.DP['yoke_t']
    if nm.startswith('dowel') and nm[-1].isdigit():
        return math.pi * r * r * (gen.DOWEL_DEPTH + 0.3)
    return None


def check_build(cmds):
    out("\n== build (scratch copy with measures)")
    os.makedirs(SCRATCH, exist_ok=True)
    vs = os.path.join(SCRATCH, 'GRIP-9035.verify.json')
    rf = vs + '.results.json'
    built = gen.build_parts()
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
    for _, p in built:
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
    k = 0
    vols = {}
    for (vid, p), fcs in zip(built, faces):
        ms = meas[k:k + len(p.steps)]
        k += len(p.steps)
        one = all(len(m['bodies']) == 1 and m['bodies'][0]['closed'] for m in ms)
        vv = [m['bodies'][0]['volume_mm3'] for m in ms]
        dv = [vv[0]] + [b - a for a, b in zip(vv[:-1], vv[1:])]
        bad, nexp = [], 0
        for s, d in zip(p.steps, dv):
            short = s['name'].split('_', 1)[1]
            if s['op'] in ('new', 'join') and not d > 0.05:
                bad.append(f"{short} {d:.3f}")
            if s['op'] == 'cut':
                e = expected_cut(p, s)
                if e is not None:
                    nexp += 1
                    if abs(-d - e) > 2e-3 + 1e-5 * e:
                        bad.append(f"{short} {-d:.4f} vs {e:.4f}")
                elif not -d > 0.05:
                    bad.append(f"{short} removes {-d:.3f}")
        vols[p.body] = vv[-1]
        check(one and not bad, f"{p.body}: one closed body after each of {len(p.steps)} features; joins add, cuts remove "
                               f"({nexp} cuts = analytic volume: holes, lead-ins, bore, slot, ticks)"
                               f"{' BAD ' + str(bad[:5]) if bad else ''}; final {vv[-1]:.1f} mm3")
        lab = [(s, d) for s, d in zip(p.steps, dv) if s['kind'] == 'label']
        check(len(lab) == 1 and 0.5 < -lab[0][1] < 60.0, f"{p.body}: label removes {-lab[0][1] if lab else 0:.2f} mm3")
        want = []
        if any(s['name'].endswith('refB1') for s in p.steps):
            want += [(n, q, fh.REF_D) for n, q in zip(('B1', 'B2'), fh.REF_B)] + [(n, q, fh.SCREW_D) for n, q in zip(('S1', 'S2'), fh.SCREW_AT)]
        if any(s['name'].endswith('refA1') for s in p.steps):
            ra = pf.ref_a(pf.BY_ID[vid]) if vid in PLANAR else fh.REF_A
            want += [(n, q, fh.REF_D) for n, q in zip(('A1', 'A2'), ra)]
        if p.pn == gen.PN['R3']:
            want += [('bore', (0.0, 0.0), gen.DP['bore_d'])] + [(f'D{i + 1}', q, fh.REF_D) for i, q in enumerate(gen.DP['dowels'])]
        if p.pn == gen.PN['R3_yoke']:
            want += [('pin', (0.0, 0.0), gen.DP['press_d'])] + [(f'D{i + 1}', q, fh.REF_D) for i, q in enumerate(gen.DP['dowels'])]
        miss = []
        for nm, (x, y), d in want:
            okh = any(f.get('cylinder') and abs(abs(f['cylinder']['axis'][2]) - 1) < 1e-9 and abs(f['cylinder']['radius'] - d / 2) < 1e-6
                      and math.dist(f['cylinder']['origin'][:2], (x, y)) < 1e-4 for f in fcs)
            if not okh:
                miss.append(nm)
        check(not miss, f"{p.body}: {len(want)} holes ({', '.join(n for n, _, _ in want)}) are cylinder faces with the drawn "
                        f"radius on the drawn axes{' missing ' + str(miss) if miss else ''}")
    return vols


# ----------------------------------------------------------------------------- STL
def stl_path(pn):
    return os.path.join(VD, 'exports', parts.export(pn, gen.REV, 'stl'))


def fit_circle(pts):
    A = np.column_stack([2 * pts[:, 0], 2 * pts[:, 1], np.ones(len(pts))])
    sol = np.linalg.lstsq(A, (pts ** 2).sum(1), rcond=None)[0]
    return sol[:2], math.sqrt(sol[2] + sol[0] ** 2 + sol[1] ** 2)


def hole_centre(tri, z, c, r, tol=0.12):
    p = vf.section(tri, z).reshape(-1, 2)
    d = np.hypot(p[:, 0] - c[0], p[:, 1] - c[1])
    q = p[np.abs(d - r) < tol]
    if len(q) < 12:
        return None, None
    return fit_circle(q)


def check_stl():
    out("\n== exports (STL in the coupon frame)")
    t_script = os.path.getmtime(gen.script_path())
    built = gen.build_parts()
    pns = sorted({p.pn for _, p in built})
    tris = {}
    for pn in pns:
        fs_ = [os.path.join(VD, 'exports', parts.export(pn, gen.REV, e)) for e in ('step', 'stl', '3mf')]
        if check(all(os.path.exists(f) and os.path.getmtime(f) >= t_script for f in fs_), f"{pn}: STEP / STL / 3MF exist, newer than the script"):
            tris[pn] = plates.read_stl(fs_[1])
    for vid in PLANAR + ('R3',):
        T = tris.get(gen.PN[vid])
        if T is None:
            continue
        lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
        check(np.allclose(lo, (-fh.RAIL_X[1], fh.BASE_Y0, 0), atol=0.01) and np.allclose(hi, (fh.RAIL_X[1], fh.R_ARC[1], fh.H), atol=0.01),
              f"{vid}: STL bbox {np.round(lo, 3).tolist()} .. {np.round(hi, 3).tolist()} (= v3 coupon)")
    T = tris.get(gen.PN['R3_yoke'])
    if T is not None:
        lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
        w2 = gen.YOKE_W2
        check(np.allclose(lo, (-w2, gen.DP['yoke_y0'], fh.H), atol=0.01) and np.allclose(hi, (w2, w2, fh.H + gen.DP['yoke_t']), atol=0.01),
              f"yoke: STL bbox {np.round(lo, 3).tolist()} .. {np.round(hi, 3).tolist()} (mounted pose, z {fh.H} .. {fh.H + gen.DP['yoke_t']})")
    # leaves: thickness and centre at 3 heights, 3 points along each leaf's free part
    for vid in PLANAR:
        T = tris.get(gen.PN[vid])
        if T is None:
            continue
        L = pf.layout(gen.cad_params(vid), True)
        th, bad = [], []
        for z in (2.0, fh.H / 2, fh.H - 2.0):
            segs = vf.section(T, z)
            for lf in L.leaves:
                a, b = np.asarray(lf['pts'][0]), np.asarray(lf['pts'][-1])
                d = (b - a) / np.linalg.norm(b - a)
                n = np.array([-d[1], d[0]])
                fr = (0.3, 0.5, 0.7) if not lf['a'].startswith('node:') and not lf['b'].startswith('node:') else (0.4, 0.6, 0.8)
                for u in fr:
                    if lf['a'].startswith('node:'):
                        u = 1 - u
                    o = a + u * (b - a)
                    s = vf.ray_hits(segs, o, n)
                    neg, pos = s[s < 0], s[s > 0]
                    if not len(neg) or not len(pos):
                        bad.append((lf['name'], u, z, 'no hit'))
                        continue
                    lo_, hi_ = neg.max(), pos.min()
                    th.append(hi_ - lo_)
                    if abs((lo_ + hi_) / 2) > 0.01 or abs(hi_ - lo_ - lf['t']) > 0.01:
                        bad.append((lf['name'], u, z, round(hi_ - lo_, 4), round((lo_ + hi_) / 2, 4)))
        ts = sorted({lf['t'] for lf in L.leaves})
        check(not bad and th, f"{vid}: {len(th)} leaf sections (3 heights x 3 points x {len(L.leaves)} leaves): thickness = drawn "
                              f"{ts} (0.01), centre on the drawn line (0.01); min {min(th) if th else 0:.4f} max {max(th) if th else 0:.4f}"
                              f"{' ' + str(bad[:3]) if bad else ''}")
    # reference holes and R3 bore centres
    for vid in PLANAR + ('R3',):
        T = tris.get(gen.PN[vid])
        if T is None:
            continue
        want = list(fh.REF_B) + list(pf.ref_a(pf.BY_ID[vid]) if vid in PLANAR else fh.REF_A)
        if vid == 'R3':
            want += list(gen.DP['dowels'])
        errs = []
        for c in want:
            cc, rr = hole_centre(T, fh.H / 2, c, fh.REF_D / 2)
            errs.append(9.0 if cc is None else max(math.dist(cc, c), abs(rr - fh.REF_D / 2)))
        extra = ''
        ok = max(errs) < 0.02
        if vid == 'R3':
            cc, rr = hole_centre(T, 5.0, (0.0, 0.0), gen.DP['bore_d'] / 2)
            ok &= cc is not None and math.hypot(*cc) < 0.02 and abs(rr - gen.DP['bore_d'] / 2) < 0.02
            extra = f"; pin bore at z 5: centre {np.round(cc, 4).tolist() if cc is not None else None}, r {rr if rr is None else round(rr, 4)}"
        check(ok, f"{vid}: {len(want)} dowel holes on their drawn centres, radius {fh.REF_D / 2} (0.02; worst {max(errs):.4f}){extra}")
    return tris


def check_assembly():
    out("\n== assembly (R3 + yoke)")
    sc = os.path.join(VD, 'cad', parts.fname(gen.ASSY) + '.sc')
    bodies = [p.body for vid, p in gen.build_parts() if vid == 'R3']
    js = os.path.join(SCRATCH, 'interf_R3.json')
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
                vol = None
            cand = x.get('pairs_candidate')
    check(vol is not None and vol < 1e-3, f"R3 coupon + yoke: inspect.interference ({cand} candidate pairs, none unchecked): {n} "
                                          f"interfering, {vol} mm3{'' if r.returncode == 0 else ' (run failed: ' + r.stderr.strip()[-200:] + ')'}")


# ----------------------------------------------------------------------------- print
def check_print():
    out("\n== print")
    pns = sorted({p.pn for _, p in gen.build_parts()})
    orient = json.load(open(os.path.join(VD, 'print_orient.json')))
    check(all(orient.get(pn) == [0, 0, -1] for pn in pns), f"print_orient.json: all {len(pns)} PNs bed face (-Z) down")
    fj = json.load(open(os.path.join(VD, 'fasteners.json')))
    check(fj == gen.FASTENERS and [ln['qty'] for ln in fj['lines']] == [1, 2],
          "fasteners.json: R3 pin (1 x D3 x 16, LIB-0033) and yoke dowels (2 x D3 x 10, LIB-0014), as generated")
    jobs, running = {}, []
    for pn in pns:
        stl = stl_path(pn)
        sha = hashlib.sha256(open(stl, 'rb').read()).hexdigest()
        cache = os.path.join(SCRATCH, f"islands_{sha[:16]}.txt")
        if os.path.exists(cache):
            jobs[pn] = (None, cache)
            continue
        while len(running) >= 3:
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
    r = subprocess.run(['python3', 'tools/printlist.py', '--check', gen.VDIR], capture_output=True, text=True, cwd=ROOT)
    check(r.returncode == 0, f"printlist --check {gen.VDIR} ({(r.stdout + r.stderr).strip()[-120:]})")


def main():
    res = check_model()
    check_stops(res)
    check_same_body()
    check_r3()
    cmds = check_script()
    check_build(cmds)
    check_stl()
    check_assembly()
    if '--no-islands' not in sys.argv:
        check_print()
    out(f"\n{NP[0]}/{NT[0]} PASS")
    with open(LOG, 'w', encoding='utf-8') as f:
        f.write('\n'.join(LINES) + '\n')
    return 0 if NP[0] == NT[0] else 1


if __name__ == '__main__':
    sys.exit(main())
