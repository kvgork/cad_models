"""Verify fit_coupons/v3d_finger-size-flex (GRIP-9037) from the generator's and the model's own data.

    python3 fit_coupons/tools/verify_finger_flex.py [--no-islands]   # -> .../cad/finger-size-flex-coupons.verify.log

Checks:
  model     fingerflex_results.json newer than its sources; R1 / R2 at R 12 = v3c's R 12 numbers (same FE; R1's P2 / P3
            moved 35 -> 45 deg: within 2 %); every flexure inside R 12; strain at 20 deg <= the PETG limit (2 %), the
            PLA 1 % miss reported; torque at 20 deg in PETG under the brake hold (PLA reported); loaded paths converge;
            step 4b (14 N, angle clipped) under half the clipped buckling load; drawn gaps at rest; FE-deformed gaps
            over 0 .. +-25 (every 5 deg); outlines simple polygons; reference-hole walls >= 0.5
  stops     arm moved by the FE (rotation + pivot shift) first touches the base at +-25 (0.15); >= 0.3 clear to +-20
  body      compact body: footprint, rails / scale arc clear of the turning arm, A / B holes, label inside its face
  R3        pin engagement, yoke on the base top, nothing that turns under the yoke, yoke clear of the B dowels,
            dowel-hole walls
  script    regenerated == on disk; metadata on every component; 3 exports per PN, all before any move
  build     scratch run with inspect.measure after every solid feature: one closed body; joins add; cuts remove their
            analytic volume; holes are cylinder faces where drawn
  stl       exports newer than the script; bbox; leaf thickness / centre line at 3 heights; holes on their centres
  assembly  R3 coupon + yoke: no interference
  print     tools/islands.py: no island; print_orient.json; fasteners.json; printlist --check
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
import fingerflex as ff  # noqa: E402
import gen_finger_flex as gen  # noqa: E402
import verify_flex_hinges as vf  # noqa: E402  (STL section / raster helpers; read only)

ROOT = pf.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import parts  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
LOG = os.path.join(VD, 'cad', 'finger-size-flex-coupons.verify.log')
SCRATCH = os.environ.get('FINGERFLEX_SCRATCH', '/tmp/claude-1000/s/547972511813/scratchpad/fingerv')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=6G', '-p', 'MemoryHigh=5G', '-p', 'MemorySwapMax=0', '--']
PLANAR = ('R1a', 'R1b', 'R2')
STOPPED = PLANAR + ('XSC', 'R3')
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
def readme():
    return open(os.path.join(VD, 'README.md'), encoding='utf-8').read()


def check_model():
    out("\n== model")
    res = json.load(open(ff.OUT))
    srcs = [os.path.join(HERE, f) for f in ('fingerflex.py', 'pivotflex.py', 'flexhinge.py', 'drumflex.py', 'drumflex_results.json',
                                             'flexhinge_results.json', 'pivotflex_results.json')]
    srcs.append(os.path.join(fh.AF, 'flexsway.py'))
    check(os.path.getmtime(ff.OUT) >= max(map(os.path.getmtime, srcs)),
          "fingerflex_results.json newer than fingerflex.py, pivotflex.py, flexhinge.py, drumflex.py (+ results), flexsway.py")
    st = res['shift_selftest']
    check(st['exact_err'] < 1e-9 and st['noise002_worst'] < 0.1,
          f"caliper readout with this body's holes (A x +-6.5 y 15.5, B x +-10 y -16): exact {st['exact_err']:.1e} mm, "
          f"+-0.02 caliper noise -> worst {st['noise002_worst']:.3f} mm")
    v3c = res['v3c']
    for vid in PLANAR:
        r, ref = res['variants'][vid], v3c[vid]['R12']
        tol = 0.005 if vid == 'R2' else 0.02
        check(abs(r['PLA']['torque20'] / ref['torque20'] - 1) < tol and abs(r['PLA']['strain20'] / ref['strain20'] - 1) < tol,
              f"{vid}: torque20 {r['PLA']['torque20']:.1f} / strain20 {r['PLA']['strain20'] * 100:.2f} % = v3c's R 12 numbers "
              f"{ref['torque20']:.1f} / {ref['strain20'] * 100:.2f} % within {tol * 100:.1f} %"
              f"{' (P2 / P3 lines moved 35 -> 45 deg)' if vid != 'R2' else ''}")
    xs = res['xsc09_v3']
    r = res['variants']['XSC']
    check(abs(r['PLA']['torque20'] - xs['torque20']) < 1e-9 and abs(r['loaded']['Fz14']['shift_max'] - xs['Fz14']) < 0.01,
          f"XSC = v3 XSC09 (GRIP-0280 leaves): torque20 {r['PLA']['torque20']:.1f} N mm, Fz14 shift {r['loaded']['Fz14']['shift_max']:.3f} "
          f"(v3c table {xs['Fz14']})")
    for vid in ff.IDS:
        r = res['variants'][vid]
        check(r['R_flexure'] <= ff.R_ENV + 1e-6, f"{vid}: flexure (leaves + EXT, free bodies) inside R {r['R_flexure']:.2f} <= "
                                                 f"{ff.R_ENV} (the v5e envelope)" + (" ; drum top plate R 13.2 joins the coupon arm, "
                                                                                     "coupon only" if vid == 'R3' else ''))
    rd = readme()
    s4 = rd[rd.index('**Step 4b'):]
    s4 = s4[:s4.index('\n- **Step 4c')]
    check(pf.STEP4B['readme_marker'] in s4 and 'angle held' in rd and f"{pf.STEP4B['load_N']:.0f} N" in s4 and '19 mm' in s4,
          f"README step 4b holds the arm angle ('{pf.STEP4B['readme_marker']}', 19 mm) at {pf.STEP4B['load_N']:.0f} N; the shift "
          "table says its numbers are angle held")
    want = []
    for vid in ff.IDS:
        sb = res['variants'][vid]['step4b']
        if all(sb[k]['converged'] for k in ('0', '20', '-20')):
            want.append(f"{vid} {sb['0']['shift']:.2f} / {max(sb['20']['shift'], sb['-20']['shift']):.2f}")
    check(len(want) == len(ff.IDS) and all(w in s4 for w in want),
          f"README step 4b quotes the as-tested predictions (clip at r {ff.R_TIP}): {'; '.join(want)}")
    epsP, epsG = fs_eps('PLA'), fs_eps('PETG')
    for vid in ff.IDS:
        r = res['variants'][vid]
        p, g = r['PLA'], r['PETG']
        check(g['torque20'] < ff.HOLD, f"{vid}: PETG torque at 20 deg {g['torque20']:.1f} N mm < brake hold {ff.HOLD} "
                                       f"(PLA {p['torque20']:.1f}{', ABOVE: README says so' if p['torque20'] >= ff.HOLD else ''})")
        check(p['strain20'] <= epsG + 1e-9, f"{vid}: strain at 20 deg {p['strain20'] * 100:.2f} % <= PETG limit {epsG * 100:.0f} % "
                                            f"(25 deg {p['strain25'] * 100:.2f} %)")
        if p['strain20'] > epsP:
            check(vid in rd.split('## Summary')[1].split('##')[0] and 'expected to crack' in rd,
                  f"{vid}: strain at 20 deg {p['strain20'] * 100:.2f} % is ABOVE the PLA {epsP * 100:.0f} % target: the README "
                  "summary names it and says the PLA set is expected to crack")
        else:
            info(f"{vid}: strain at 20 deg {p['strain20'] * 100:.2f} % <= PLA {epsP * 100:.0f} %")
        ld = r['loaded']
        check(ld['Fz14']['converged'] and ld['Fy5']['converged'],
              f"{vid}: loaded paths (angle prescribed) converge: Fz14 {ld['Fz14']['shift_max']:.3f}, Fy5 {ld['Fy5']['shift_max']:.3f} mm")
        info(f"{vid}: Fz60 {'%.3f mm max shift' % ld['Fz60']['shift_max'] if ld['Fz60']['converged'] else 'no equilibrium'} (reported)")
        oa = r['offaxis']
        if oa.get('buckle_push_clip_N') is not None:
            need = pf.STEP4B['min_factor'] * pf.STEP4B['load_N']
            check(oa['buckle_push_clip_N'] >= need,
                  f"{vid}: step 4b ({pf.STEP4B['load_N']:.0f} N along the arm, angle clipped at r {ff.R_TIP}) below half the clipped "
                  f"buckling load {oa['buckle_push_clip_N']:.0f} N (free {oa['buckle_push_N']:.1f} N"
                  f"{', BELOW 2 x the test load: README warns' if oa['buckle_push_N'] < need else ''}; held {oa['buckle_push_held_N']:.0f} N)")
        hw = r['hole_walls']
        check(min(hw.values()) >= 0.5, f"{vid}: reference-hole walls (lead-in radius) to outlines / leaves: "
                                       + ', '.join(f"{k} {v:.2f}" for k, v in hw.items()) + " (>= 0.5)")
    for vid in PLANAR:
        r = res['variants'][vid]
        gm, g0 = r['gap_min'], r['gaps']['0']
        check(g0['leaf_leaf'] >= 0.3 and g0['leaf_body'] >= 0.2 and g0['body_body'] >= 0.3,
              f"{vid}: drawn gaps at rest: leaf-leaf {g0['leaf_leaf']:.3f}, leaf-body {g0['leaf_body']:.3f}, body-body "
              f"{_bb(g0['body_body'])} (>= 0.3 / 0.2 / 0.3)")
        check(gm['leaf_leaf'] >= 0.3 and gm['leaf_body'] >= 0.2 and gm['body_body'] >= 0.2,
              f"{vid}: FE-deformed over 0 .. +-{ff.STOP} (every 5 deg): leaf-leaf {gm['leaf_leaf']:.3f}, leaf-body {gm['leaf_body']:.3f}, "
              f"body-body {_bb(gm['body_body'])} (>= 0.3 / 0.2 / 0.2)")
        L = gen.layout(vid)
        polys = [L.base, L.arm] + [q for qs in L.bodies.values() for q in qs] + [q for _, q in pf.cad_leaves(L)]
        check(all(pf.simple(q) for q in polys), f"{vid}: all {len(polys)} drawn outlines are simple polygons")
    r = res['variants']['XSC']
    check(r['leaf_gap'] >= 0.2, f"XSC: FE-deformed strips >= 0.2 from the base root face and the moved arm over 0 .. +-{ff.STOP} "
                                f"(min {r['leaf_gap']:.3f}); strips of the two orientations lie at different heights (no 2D contact)")
    base, arm = ff.xsc_faces(gen.pad_shift('XSC'))
    check(pf.simple(base) and pf.simple(arm), "XSC: base / arm outlines are simple polygons")
    check(all(pf.simple(q) for q in (ff.drum_base(), ff.drum_arm(), ff.drum_support())), "R3: base / arm / support outlines simple")
    return res


def _bb(v):
    return f'{v:.3f}' if v < 1e8 else 'n/a'


def fs_eps(mat):
    return ff.fs.EPS_ALLOW[mat]


# ----------------------------------------------------------------------------- stops and body
def arm_set(vid):
    if vid in PLANAR:
        L = gen.layout(vid)
        return [L.arm, ff.lever_poly(), ff.pointer_poly()] + L.bodies.get('M', []), \
            [np.asarray(L.base)] + [np.asarray(q) for q in L.bodies.get('F', [])]
    if vid == 'XSC':
        base, arm = ff.xsc_faces(gen.pad_shift('XSC'))
        return [arm, ff.lever_poly(), ff.pointer_poly()], [np.asarray(base)]
    return [ff.drum_arm(), ff.lever_poly(), ff.pointer_poly()], [np.asarray(ff.drum_base()), np.asarray(ff.drum_support())]


def check_stops(res):
    out("\n== stops (arm moved by the FE: rotation + pivot shift)")
    low = [np.asarray(q) for q in ff.frame_polys().values()]
    for vid in STOPPED:
        arm, fixed = arm_set(vid)
        if vid in PLANAR:
            curve = res['variants'][vid]['curve']

            def shift(phi, c=curve):
                return pf.shift_at(c, phi)
        elif vid == 'XSC':
            def shift(phi):
                return fh.shift_at(ff.XSC_TY, phi)
        else:
            def shift(phi):
                return (0.0, 0.0)

        def gap(phi, arm=arm, fixed=fixed, shift=shift):
            mv = [pf.rotT(p, phi, shift(phi)) for p in arm]
            return min(pf.poly_dist(a, b) for a in mv for b in fixed + low)
        ok, txt = True, []
        for sg in (1, -1):
            lo, hi = 20.0, ff.STOP + 1.0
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
            ok &= abs(hi - ff.STOP) <= 0.15
            txt.append(f"{'+' if sg > 0 else '-'}{hi:.2f}")
        g20 = min(gap(s * a) for a in np.arange(0.0, 20.0 + 1e-9, 2.0) for s in (1, -1))
        check(ok and g20 >= 0.3, f"{vid}: first contact arm / base at {', '.join(txt)} deg (stop {ff.STOP}, pads moved by the FE "
                                 f"shift {np.round(res['variants'][vid]['shift_pad'], 3).tolist()}); >= 0.3 clear to +-20 (min {g20:.3f})")


def check_body(res):
    out("\n== compact body")
    fp = res['body']['footprint']
    w, h = fp['x'][1] - fp['x'][0], fp['y'][1] - fp['y'][0]
    check(abs(w - 47.0) < 1e-6 and abs(h - 57.0) < 1e-6, f"footprint {w:.1f} x {h:.1f} mm = {w * h:.0f} mm2 "
                                                       f"(v3c 58 x 77 = 4466 mm2: {w * h / 4466 * 100:.0f} %)")
    # the arm sweep (circle R_A + lever + pointer, any shift <= 0.4) stays clear of rails, scale arc, low pieces
    fr = ff.frame_polys()
    worst = 9.0
    for phi in np.arange(-ff.STOP, ff.STOP + 1e-9, 1.0):
        for p in (gen.layout('R1a').arm, ff.lever_poly(), ff.pointer_poly()):
            mv = pf.rotT(p, phi)
            for nm in ('rail_n', 'rail_p', 'scale_arc', 'low_n', 'low_p'):
                worst = min(worst, pf.poly_dist(mv, np.asarray(fr[nm])))
    check(worst >= 0.9, f"turning arm / lever / pointer over +-{ff.STOP} stay {worst:.2f} from the rails, scale arc and low pieces "
                        "(>= 0.9: room for 0.4 pivot shift + 0.5)")
    lab_ok = abs(ff.LABEL_AT[0]) + 5.5 < ff.REF_B[1][0] - 1.85 and ff.LABEL_AT[1] - ff.LABEL_H / 2 - 1.0 > ff.BASE_Y0
    check(lab_ok, f"base label box (+-5.5 x {ff.LABEL_H} at {ff.LABEL_AT}) clear of the B holes (x +-{ff.REF_B[1][0]}) and >= 1 "
                  "from the base front")


def check_r3():
    out("\n== R3 pin, yoke, relief")
    gm = pf.pin_geometry(gen.DP)
    d = gen.DP['pin_d']
    check(gm['engage_hub'] >= 2 * d and gm['engage_yoke'] >= 2 * d and gm['pin_bot'] >= 0.0 and gm['pin_top'] < gm['z_y1'],
          f"pin D3 x {gen.DP['pin_len']:.0f}: z {gm['pin_bot']:.1f} .. {gm['pin_top']:.1f}; {gm['engage_hub']:.1f} in the hub bore, "
          f"{gm['engage_yoke']:.1f} in the yoke (>= 2 d), {gm['air']:.1f} air between, top {gen.DP['pin_sink']} under the yoke top")
    res = 0.02
    X, Y = np.meshgrid(np.arange(-20 + res / 2, 20, res), np.arange(-24 + res / 2, 8, res))
    yk = vf.raster(gen.yoke_poly(), X, Y)
    base = vf.raster(ff.drum_base(), X, Y)
    rr = np.hypot(X, Y)
    unsup = yk & ~base & (rr > gen.RELIEF_R)
    far = unsup & (rr > df.R_BASE + 0.05)
    check(not far.any(), f"yoke footprint outside the relief R {gen.RELIEF_R} lies on the base top except over the "
                         f"{df.R_BASE - gen.RELIEF_R:.1f} gap to the root arc R {df.R_BASE} ({unsup.sum() * res * res:.2f} mm2); "
                         f"{far.sum() * res * res:.2f} mm2 elsewhere")
    yp = np.asarray(gen.yoke_poly())
    bd = min(float(pf._seg_d(np.array([b]), yp, np.roll(yp, -1, 0)).min()) - 1.5 for b in ff.REF_B)
    check(bd >= 1.5, f"yoke stays {bd:.2f} from the B reference dowels: caliper jaws reach them (>= 1.5)")
    worst = 9.0
    yy = vf.raster(gen.yoke_poly(), X, Y)
    for phi in np.arange(-ff.STOP, ff.STOP + 1e-9, 1.0):
        for poly in (ff.drum_arm(), ff.lever_poly(), df.connector_poly()):
            m = vf.raster([fh.rot(q, phi) for q in poly], X, Y) & (rr > gen.RELIEF_R)
            if m.any():
                if (m & yy).any():
                    worst = -1.0
                else:
                    pts = np.c_[X[m], Y[m]]
                    worst = min(worst, float(pf._seg_d(pts[::7], yp, np.roll(yp, -1, 0)).min()))
    check(worst >= 0.3, f"over +-{ff.STOP} deg the arm / lever / connector (top z {ff.H}) stay >= 0.3 from the yoke footprint "
                        f"outside the relief (min {worst:.2f}); inside R {gen.RELIEF_R} all of it is {gen.DP['plate_drop']} under the yoke")
    walls = []
    for x, y in gen.DP['dowels']:
        c = np.array([[x + 1.85 * math.cos(t), y + 1.85 * math.sin(t)] for t in np.linspace(0, 2 * math.pi, 120)])
        for pg in (ff.drum_base(), gen.yoke_poly()):
            pg = np.asarray(pg)
            walls.append(float(pf._seg_d(c, pg, np.roll(pg, -1, 0)).min()))
        for q in list(ff.REF_B) + list(ff.SCREW_AT) + [p for p in gen.DP['dowels'] if p != (x, y)]:
            walls.append(math.dist((x, y), q) - 1.85 - 1.85)
    check(min(walls) >= 0.8, f"yoke dowel holes: walls to the base / yoke outlines, the B / screw holes and each other >= 0.8 "
                             f"(min {min(walls):.2f})")
    pm = json.load(open(ff.OUT))['variants']['R3']['pin']
    info(f"R3 pin model (yoke {gen.DP['yoke_w']} wide): shift Fz14 {pm['Fz14']:.4f}, Fz60 {pm['Fz60']:.4f}, Fy5 {pm['Fy5']:.4f} mm; "
         f"friction {pm['friction_Nmm']['Fz14']:.1f} N mm at 14 N")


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
    r = ff.REF_D / 2
    gm = pf.pin_geometry(gen.DP)
    if (nm.startswith('ref') or nm.startswith('yoke_dowel')) and nm[-1].isdigit():
        return math.pi * r * r * ff.H
    if '_lead_' in nm or nm.endswith('_lead'):
        return _cone_vol(r, ff.LEAD)
    if nm.startswith('screw'):
        return math.pi * (ff.SCREW_D / 2) ** 2 * ff.H_LO
    if nm == 'load_slot':
        return ff.LEV_W * ff.SLOT_W * (ff.H - ff.H / 2)
    if nm.startswith('tick'):
        return {n: ff.TICK_W * ln * ff.TICK_D for n, ln, _ in ff.tick_polys()}[nm]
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
    vs = os.path.join(SCRATCH, 'GRIP-9037.verify.json')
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
            want += [(n, q, ff.REF_D) for n, q in zip(('B1', 'B2'), ff.REF_B)] + [(n, q, ff.SCREW_D) for n, q in zip(('S1', 'S2'), ff.SCREW_AT)]
        if any(s['name'].endswith('refA1') for s in p.steps):
            want += [(n, q, ff.REF_D) for n, q in zip(('A1', 'A2'), ff.REF_A)]
        if p.pn == gen.PN['R3']:
            want += [('bore', (0.0, 0.0), gen.DP['bore_d'])] + [(f'D{i + 1}', q, ff.REF_D) for i, q in enumerate(gen.DP['dowels'])]
        if p.pn == gen.PN['R3_yoke']:
            want += [('pin', (0.0, 0.0), gen.DP['press_d'])] + [(f'D{i + 1}', q, ff.REF_D) for i, q in enumerate(gen.DP['dowels'])]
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


def leaf_sections(T, leaves, zs):
    """leaves: [(name, p0, p1, t, fracs)]; thickness and centre offset by rays across each leaf at each z."""
    th, bad = [], []
    for z, names in zs:
        segs = vf.section(T, z)
        for nm, a, b, t, fr in leaves:
            if names is not None and nm not in names:
                continue
            a, b = np.asarray(a), np.asarray(b)
            d = (b - a) / np.linalg.norm(b - a)
            n = np.array([-d[1], d[0]])
            for u in fr:
                o = a + u * (b - a)
                s = vf.ray_hits(segs, o, n)
                neg, pos = s[s < 0], s[s > 0]
                if not len(neg) or not len(pos):
                    bad.append((nm, u, z, 'no hit'))
                    continue
                lo_, hi_ = neg.max(), pos.min()
                th.append(hi_ - lo_)
                if abs((lo_ + hi_) / 2) > 0.01 or abs(hi_ - lo_ - t) > 0.01:
                    bad.append((nm, u, z, round(hi_ - lo_, 4), round((lo_ + hi_) / 2, 4)))
    return th, bad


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
    fp = json.load(open(ff.OUT))['body']['footprint']
    for vid in ff.IDS:
        T = tris.get(gen.PN[vid])
        if T is None:
            continue
        lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
        check(np.allclose(lo, (fp['x'][0], fp['y'][0], 0), atol=0.01) and np.allclose(hi, (fp['x'][1], fp['y'][1], ff.H), atol=0.01),
              f"{vid}: STL bbox {np.round(lo, 3).tolist()} .. {np.round(hi, 3).tolist()} (compact body {fp['x'][1] - fp['x'][0]:.1f} x "
              f"{fp['y'][1] - fp['y'][0]:.1f} x {ff.H})")
    T = tris.get(gen.PN['R3_yoke'])
    if T is not None:
        lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
        w2 = gen.YOKE_W2
        check(np.allclose(lo, (-w2, gen.DP['yoke_y0'], ff.H), atol=0.01) and np.allclose(hi, (w2, w2, ff.H + gen.DP['yoke_t']), atol=0.01),
              f"yoke: STL bbox {np.round(lo, 3).tolist()} .. {np.round(hi, 3).tolist()} (mounted pose)")
    for vid in PLANAR:
        T = tris.get(gen.PN[vid])
        if T is None:
            continue
        L = gen.layout(vid)
        lv = []
        for lf in L.leaves:
            a, b = lf['pts'][0], lf['pts'][-1]
            node = lf['a'].startswith('node:') or lf['b'].startswith('node:')
            fr = (0.4, 0.6, 0.8) if node else (0.3, 0.5, 0.7)
            if lf['a'].startswith('node:'):
                fr = tuple(1 - u for u in fr)
            lv.append((lf['name'], a, b, lf['t'], fr))
        th, bad = leaf_sections(T, lv, [(z, None) for z in (2.0, ff.H / 2, ff.H - 2.0)])
        ts = sorted({lf['t'] for lf in L.leaves})
        check(not bad and th, f"{vid}: {len(th)} leaf sections (3 heights x 3 points x {len(L.leaves)} leaves): thickness = drawn "
                              f"{ts} (0.01), centre on the drawn line (0.01); min {min(th) if th else 0:.4f} max {max(th) if th else 0:.4f}"
                              f"{' ' + str(bad[:3]) if bad else ''}")
    T = tris.get(gen.PN['XSC'])
    if T is not None:
        v = fh.variant(ff.XSC_TY)
        zs, lv = [], []
        for nm, poly, z0, z1 in fh.leaves(ff.XSC_TY):
            k = int(nm[4])
            pg, pf_ = v['leaves'][k - 1]
            lv.append((nm, pg, pf_, ff.XSC_TY['t'], (0.25, 0.75)))       # away from the crossing (other strips above / below)
            zs.append(((z0 + z1) / 2, {nm}))
        th, bad = leaf_sections(T, lv, zs)
        check(not bad and len(th) == 2 * len(lv), f"XSC: {len(th)} strip sections (mid-height of each of {len(lv)} strips x 2 points): "
                                                  f"thickness {ff.XSC_TY['t']} (0.01), centre on the drawn line; min "
                                                  f"{min(th) if th else 0:.4f} max {max(th) if th else 0:.4f}{' ' + str(bad[:3]) if bad else ''}")
    for vid in ff.IDS:
        T = tris.get(gen.PN[vid])
        if T is None:
            continue
        want = list(ff.REF_B) + list(ff.REF_A)
        if vid == 'R3':
            want += list(gen.DP['dowels'])
        errs = []
        for c in want:
            cc, rr = hole_centre(T, ff.H / 2, c, ff.REF_D / 2)
            errs.append(9.0 if cc is None else max(math.dist(cc, c), abs(rr - ff.REF_D / 2)))
        extra = ''
        ok = max(errs) < 0.02
        if vid == 'R3':
            cc, rr = hole_centre(T, 5.0, (0.0, 0.0), gen.DP['bore_d'] / 2)
            ok &= cc is not None and math.hypot(*cc) < 0.02 and abs(rr - gen.DP['bore_d'] / 2) < 0.02
            extra = f"; pin bore at z 5: centre {np.round(cc, 4).tolist() if cc is not None else None}, r {rr if rr is None else round(rr, 4)}"
        check(ok, f"{vid}: {len(want)} dowel holes on their drawn centres, radius {ff.REF_D / 2} (0.02; worst {max(errs):.4f}){extra}")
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
    check_body(res)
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
