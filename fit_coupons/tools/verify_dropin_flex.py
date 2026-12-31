"""Verify fit_coupons/v3e_finger-sway-dropin (GRIP-9040) from the generator's and the model's own data.

    python3 fit_coupons/tools/verify_dropin_flex.py [--no-islands]   # -> .../cad/finger-sway-dropin.verify.log

Checks:
  model     dropinflex_results.json newer than its sources; R2D strain at 20 deg <= PETG's limit and <= the strain of
            v3d's R1a / R2 that the user printed in PLA ("PLA also fine"); torque at 20 under the v5e brake hold; loaded
            paths converge; Fz14 under the buckling load (Fz60 reported, as XSC); 2D FE gap scan every 5 deg to +-25
            (unloaded and Fz14); stop at +-20 with the trimmed arms and the R2D shift (and the method gives XSC's +-20 on
            XSC's curve); leaves clear the frame at rest; FE self-tests
  script    regenerated == on disk; metadata; 3 exports per PN, newer than the script; eval: one body per part, no
            timeline error or warning
  shape     GRIP-0321 vs GRIP-0280 (STL sections every 0.5 mm in x): what is new lies in the leaf zone box, what is gone
            lies in the XSC leaf zone, the 2 arm trims or the label; bbox equal; R2D leaf thickness and centre line at 3 x
            and 2 radii per leaf
  mount     GRIP-0322 vs GRIP-0279: their sections in the mount window (pads, foot slot, pilots) equal at 3 x; foot slot
            width; pilot positions
  motion    3D (STL): GRIP-0321's rigid part turned with the R2D shift: first contact with GRIP-0279 and with GRIP-0322 at
            +-20 (+-0.3), >= 0.3 clear at 18, flange screws never touched; insertion from above into both: no overlap
  rod       M3 test rod: clear of the base at every angle; pointer inside the scale; tick angles
  scan      the v5e collision scan rerun with GRIP-0321 (scan_dropin_flex.py log): current and N/N PASS
  print     islands (print_orient), print_orient / fasteners as generated, printlist --check
"""
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
AF = os.path.join(ROOT, 'articulated_finger', 'tools')
sys.path.insert(0, HERE)
sys.path.insert(0, AF)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import dropinflex as dx  # noqa: E402
import wideflex as wf  # noqa: E402
import gen_dropin_flex as gen  # noqa: E402
import pivotflex as pf  # noqa: E402
import fingerflex as ff  # noqa: E402
import flexsway_v5e as fe  # noqa: E402
import gen_v5_flex as gx  # noqa: E402
import scan_mesh as sm  # noqa: E402
import materials  # noqa: E402
import parts  # noqa: E402

VD = os.path.join(ROOT, gen.VDIR)
LOG = os.path.join(VD, 'cad', 'finger-sway-dropin.verify.log')
SCRATCH = os.environ.get('DROPIN_SCRATCH', '/tmp/claude-1000/s/547972511813/scratchpad/v3e')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=6G', '-p', 'MemoryHigh=5G', '-p', 'MemorySwapMax=0', '--']
V5E_EXP = os.path.join(ROOT, 'articulated_finger', 'v5e_flex-sway', 'exports')
OLD_STL = os.path.join(V5E_EXP, 'GRIP-0280_fork-flexure-xsc_X1.stl')
FRAME_STL = os.path.join(V5E_EXP, 'GRIP-0279_frame-brick-flex-slot_X1.stl')
RIGID_STL = os.path.join(ROOT, '.agent-state', 'scan_v3e', 'split_v3e', 'rigid.stl')
SCAN_LOG = os.path.join(VD, 'cad', parts.fname(gen.ASSY) + '.v5e-scan.verify.log')
ZM = dx.ZM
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


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def stl(pn):
    return os.path.join(VD, 'exports', parts.export(pn, gen.REV, 'stl'))


# ----------------------------------------------------------------------------- model
def check_model():
    out("\n== model")
    srcs = [os.path.join(HERE, n) for n in ('dropinflex.py', 'pivotflex.py', 'fingerflex.py')] + \
        [os.path.join(AF, n) for n in ('flexsway.py', 'flexsway_v5e.py', 'gen_v5_flex.py')]
    t = os.path.getmtime(dx.OUT)
    check(all(t >= os.path.getmtime(s) for s in srcs), f"{os.path.relpath(dx.OUT, ROOT)} newer than its {len(srcs)} sources")
    R = json.load(open(dx.OUT))
    r = R['r2d']
    pla, petg = r['PLA'], r['PETG']
    v3d = json.load(open(os.path.join(HERE, 'fingerflex_results.json')))
    tested = {k: v3d['variants'][k]['PLA']['strain20'] for k in ('R1a', 'R2')}
    lim = materials.eps_allow('PETG')
    check(pla['strain20'] <= lim and pla['strain20'] <= min(tested.values()) + 1e-9,
          f"R2D strain at 20 deg {pla['strain20'] * 100:.2f} % <= PETG limit {lim * 100:.1f} % and <= v3d's printed R1a / R2 "
          f"{ {k: round(v * 100, 2) for k, v in tested.items()} } % (user: \"PLA also fine\"); PLA design limit "
          f"{materials.eps_allow('PLA') * 100:.1f} % missed, as v3d's (25 deg, past the stop: {pla['strain25'] * 100:.2f} %)")
    D = r['design']
    xk = {m_: R['assumptions']['E_design'][m_] / R['assumptions']['E'][m_] for m_ in ('PLA', 'PETG')}
    check(all(D[m_]['torque20'] < dx.HOLD for m_ in D),
          f"torque at 20 deg (design E, tools/materials.py: PLA {D['PLA']['E']:.0f} / PETG {D['PETG']['E']:.0f} MPa) PLA "
          f"{D['PLA']['torque20']:.1f} / PETG {D['PETG']['torque20']:.1f} N mm < v5e brake hold {dx.HOLD:.0f} N mm (legacy E "
          f"{pla['torque20']:.1f} / {petg['torque20']:.1f}, as v3d was predicted; XSC design PLA {R['v5e_xsc']['torque20'] * xk['PLA']:.1f})")
    check(all(v['converged'] for m_ in D for v in D[m_]['loaded'].values()), "loaded FE paths converge (design E): " +
          '; '.join(f"{m_} " + ', '.join(f"{k} {v['shift_max']:.3f}" for k, v in D[m_]['loaded'].items()) for m_ in D))
    bd = r['buckling_design']
    held = {m_: {k: v for k, v in bd[m_].items() if k.startswith('Fz14') and 'leaves only' not in k} for m_ in bd}
    check(all(v['ratio'] < 1.0 for m_ in held for v in held[m_].values()),
          "Fz14 below the buckling load with the sway held by the rods or rigidly (design E): " +
          '; '.join(f"{m_} {k.split('| ')[1]} crit {v['crit_N']:.0f} N ratio {v['ratio']:.2f}" for m_ in held for k, v in held[m_].items()))
    lo = {m_: next(v for k, v in bd[m_].items() if k.startswith('Fz14 | leaves only')) for m_ in bd}
    xl = R['v5e_xsc']['buckling']['Fz14 | leaves only (fork free to sway)']
    info("leaves only (fork free to sway: brakes released, rods slack), design E: R2D crit " +
         ', '.join(f"{m_} {v['crit_N']:.1f} N (Fz14 ratio {v['ratio']:.2f})" for m_, v in lo.items()) +
         f"; XSC the same way {xl * xk['PLA']:.1f} / {xl * R['assumptions']['E_design']['PETG'] / R['assumptions']['E']['PLA']:.1f} N. "
         "Fz60 buckles in every case except held (PETG ratio " +
         f"{next(v['ratio'] for k, v in bd['PETG'].items() if k.startswith('Fz60 | rods')):.2f} with rods), as XSC (user: \"accept for now but note it\")")
    for key, nm in (('gaps', 'unloaded'), ('gaps_Fz14', 'Fz14')):
        g = r[key]
        gm = r['gap_min' if key == 'gaps' else 'gap_min_Fz14']
        check(len(g) == 11 and gm['fork'] >= dx.MIN_LEAF_BODY and gm['fixed'] >= dx.MIN_LEAF_BODY and gm['zone_out'] == 0,
              f"FE-deformed leaves ({nm}) at {sorted(g, key=lambda s: float(s))}: min gap to the fork {gm['fork']:.3f}, to the "
              f"foot / frame {gm['fixed']:.3f} (>= {dx.MIN_LEAF_BODY}), nodes outside the leaf zone box {gm['zone_out']}")
        gp = r['gap_past_stop' if key == 'gaps' else 'gap_past_stop_Fz14']
        info(f"R2D ({nm}) past the stops (+-25, where the stop pads hold the fork at +-20.0): to the fork {gp['fork']:.3f}, "
             f"to the foot / frame {gp['fixed']:.3f} (GRIP-0280's inner blocks x 16.5 .. 17.99 in the gap model)")
    st, sx = r['stop'], r['stop_xsc_check']
    check(all(abs(abs(v[0]) - dx.SWAY) <= 0.3 for v in st.values()) and all(v[1] >= 0.3 for v in st.values()),
          f"stop (2D, R2D shift, arms trimmed {r['arm_dz']}): first contact {[round(v[0], 2) for v in st.values()]} deg, "
          f"{min(v[1] for v in st.values()):.3f} clear at 18; untrimmed it would be {[round(v[0], 2) for v in r['stop_untrimmed'].values()]}")
    check(all(abs(abs(v[0]) - dx.SWAY) <= 0.05 for v in sx.values()),
          f"stop method on XSC's own curve and untrimmed arms: {[round(v[0], 3) for v in sx.values()]} deg (GRIP-0279 drawn for 20)")
    rest = r['rest']
    check(rest['leaf_vs_frame'] >= 0.5 and rest['slot_top_z'] < rest['fork_top'] - 1.5 and
          all(abs(y) <= dx.YFOOT - 0.3 for y, z in rest['leaf_root_in_foot']),
          f"at rest: leaves {rest['leaf_vs_frame']:.3f} from the frame, {rest['leaf_vs_arms']:.2f} from the arms; slot top z "
          f"{rest['slot_top_z']:.2f} under the fork top {rest['fork_top']:.2f}; leaf roots in the foot at |y| <= "
          f"{max(abs(y) for y, z in rest['leaf_root_in_foot']):.2f} (foot {dx.YFOOT})")
    check(abs(r['selftest_column'] - 1.0) < 1e-3 and abs(r['frame3d_check']['rot_per_Nmm_pivot'] / r['frame3d_check']['rot_per_Nmm_mcp'] - 1) < 1e-6,
          f"FE self-tests: Euler column {r['selftest_column']:.6f}; 3D frame rotation per N mm at the pivot == at the MCP")
    m = r['mcp']
    info("MCP deflection R2D: " + ', '.join(f"{k} {v['d_mcp']:.3f} mm" for k, v in m.items()))
    info(f"shift change vs XSC up to {r['shift_delta_vs_xsc_max']:.3f} mm over +-20: the v5e scan is rerun (scan section)")
    return R


# ----------------------------------------------------------------------------- script / build
def check_script():
    out("\n== script")
    path = gen.script_path()
    text = json.dumps(gen.assembly(), indent=1) + '\n'
    check(open(path, encoding='utf-8').read() == text, f"{os.path.relpath(path, ROOT)} == regenerated")
    cmds = json.loads(text)
    check(cmds[0]['command'] == 'document.metadata.set', "first command document.metadata.set")
    meta = {c['params']['component'] for c in cmds if c['command'] == 'component.metadata.set'}
    names = {gen.fname(k) for k in gen.PN}
    check(names <= meta and sum(1 for m in meta if m.startswith('LIB-0028')) == 4,
          f"component.metadata.set on all {len(names)} parts and the 4 screws ({len(meta)})")
    ex = [c for c in cmds if c['command'].startswith('file.export')]
    check(len(ex) == 3 * len(gen.PN), f"{len(ex)} export steps (STEP / STL / 3MF of {len(gen.PN)} PNs)")
    mv = [i for i, c in enumerate(cmds) if c['command'] == 'occurrence.move']
    check(mv and max(i for i, c in enumerate(cmds) if c['command'].startswith('file.export')) < min(mv),
          f"every export comes before the first occurrence.move: parts exported in the v5e assembly frame")
    ts = os.path.getmtime(path)
    files = [os.path.join(ROOT, c['params']['path']) for c in ex]
    check(all(os.path.exists(p) and os.path.getmtime(p) >= ts for p in files), "every export exists and is newer than the script")
    sc = path[:-5] + '.sc'
    ev = json.loads(subprocess.run(CAP + ['solidcraft-cli', 'eval', os.path.relpath(sc, ROOT)], cwd=ROOT, capture_output=True,
                                   text=True, check=True).stdout)
    bodies = {b['name']: b for b in ev['bodies']}
    bad = [(t['name'], t.get('error') or t.get('warning')) for t in ev['timeline'] if t.get('error') or t.get('warning')]
    check(sorted(bodies) == sorted(names | {m for m in meta if m.startswith('LIB')}) and not bad,
          f"eval {os.path.basename(sc)}: bodies {sorted(bodies)}, timeline flags {bad}")
    fk = bodies[gen.fname('fork')]
    info("volumes: " + ', '.join(f"{gen.PN[k]} {bodies[gen.fname(k)]['volume_mm3']:.2f}" for k in gen.PN) + f" mm3 (GRIP-0280 {gen.SRC_VOL})")
    return ev


# ----------------------------------------------------------------------------- shape
H = 0.05
YR, ZR = (-12.6, 12.6), (-14.0, 13.4)


def sec_mask(tri, x):
    P, _ = fe.section(tri, x, h=H, yr=YR, zr=ZR)
    ny, nz = int(round((YR[1] - YR[0]) / H)), int(round((ZR[1] - ZR[0]) / H))
    M = np.zeros((ny, nz), bool)
    if len(P):
        iy = np.floor((P[:, 0] - YR[0]) / H).astype(int)
        iz = np.floor((P[:, 1] - ZR[0]) / H).astype(int)
        M[np.clip(iy, 0, ny - 1), np.clip(iz, 0, nz - 1)] = True
    return M


def grid_yz():
    ys = np.arange(YR[0], YR[1] - 1e-9, H) + H / 2
    zs = np.arange(ZR[0], ZR[1] - 1e-9, H) + H / 2
    return np.meshgrid(ys, zs, indexing='ij')


def check_shape():
    out("\n== shape (GRIP-0321 vs GRIP-0280)")
    new, old = sm.read_stl(stl(gen.PN['fork'])), sm.read_stl(OLD_STL)
    bn = np.array([new.reshape(-1, 3).min(0), new.reshape(-1, 3).max(0)])
    bo = np.array([old.reshape(-1, 3).min(0), old.reshape(-1, 3).max(0)])
    check(np.abs(bn - bo).max() < 0.02, f"bbox equal to GRIP-0280's: {np.round(bn, 3).tolist()} (max diff {np.abs(bn - bo).max():.4f})")
    Y, Z = grid_yz()
    zone_new = (np.abs(Y) <= dx.ZONE_Y) & (Z >= dx.ZG - 0.05) & (Z <= 10.4)
    trim = (np.abs(Y) >= dx.TRIM_Y0 - 0.05) & (np.abs(Y) <= dx.AO + 0.05) & (Z >= -gx.CHK_R - 0.35) & (Z <= -gx.CHK_R + dx.ARM_DZ + 0.05)
    label = (np.abs(Y) <= 6.0) & (Z >= dx.ZT - gen.DEB - 0.05)
    worst_new, worst_old, n = [], [], 0
    xs = list(np.arange(-2.6, 37.2, 0.5)) + [16.45, 37.25]
    for x in xs:
        a, b = sec_mask(new, x), sec_mask(old, x)
        inz = dx.X0 - 0.15 <= x <= dx.XE + 0.15
        add = ndimage.binary_opening(a & ~b, iterations=2)
        gone = ndimage.binary_opening(b & ~a, iterations=2)
        okadd = zone_new if inz else np.zeros_like(a)
        okgone = (zone_new | trim | label) if inz else np.zeros_like(a)
        worst_new.append(((add & ~okadd).sum() * H * H, round(float(x), 2)))
        worst_old.append(((gone & ~okgone).sum() * H * H, round(float(x), 2)))
        n += 1
    wn, wo = max(worst_new), max(worst_old)
    check(wn[0] < 0.01 and wo[0] < 0.01,
          f"{n} sections (x -2.6 .. 37.25, grid {H}, slivers < 0.1 opened away): material added outside the leaf zone box "
          f"(|y| <= {dx.ZONE_Y}, z {dx.ZG:.2f} .. 10.4) max {wn[0]:.3f} mm2 at x {wn[1]}; removed outside the leaf zone / arm trims / "
          f"label max {wo[0]:.3f} mm2 at x {wo[1]}: fork, MCP side, foot, flange and screw holes are GRIP-0280's")
    # leaves: thickness and centre line along the normal at 2 radii per half leaf, 3 x
    T = []
    for x in (dx.X0 + 1.5, dx.XC, dx.XE - 1.5):
        S = fe.segments(new, x + 1e-6)
        for nm, poly in dx.leaves_cad():
            q = np.array(poly)
            e = [(np.linalg.norm(q[(i + 1) % 4] - q[i]), i) for i in range(4)]
            i_long = max(e)[1]
            a0, a1 = q[i_long], q[(i_long + 1) % 4]
            u = (a1 - a0) / np.linalg.norm(a1 - a0)
            nrm = np.array([-u[1], u[0]])
            c0 = q.mean(0)
            for s_ in (-6.0, -3.0, 3.0, 6.5):
                p0 = c0 + u * s_
                ts = np.arange(-0.8, 0.8, 0.002)
                pts = p0[None, :] + ts[:, None] * nrm[None, :]
                ins = inside_section(S, pts)
                if not ins.any():
                    T.append((nm, x, s_, 0.0, 9.9))
                    continue
                run = ts[ins]
                T.append((nm, round(float(x), 2), s_, float(run.max() - run.min() + 0.002), float((run.max() + run.min()) / 2)))
    tmax = max(abs(t[3] - dx.R2D['t']) for t in T)
    cmax = max(abs(t[4]) for t in T)
    check(tmax <= 0.03 and cmax <= 0.03, f"R2D leaves at x {sorted({t[1] for t in T})}, 4 points each: thickness "
          f"{min(t[3] for t in T):.3f} .. {max(t[3] for t in T):.3f} (drawn {dx.R2D['t']}), centre line off by <= {cmax:.3f}")


def inside_section(S, pts):
    """Even-odd: points (y, z rel ZM) inside the section segments S (y0, z0, y1, z1)."""
    if not len(S):
        return np.zeros(len(pts), bool)
    y0, z0, y1, z1 = S.T
    res = np.zeros(len(pts), bool)
    for i, (y, z) in enumerate(pts):
        m = (np.minimum(z0, z1) <= z) & (np.maximum(z0, z1) > z)
        if not m.any():
            continue
        yy = y0[m] + (z - z0[m]) * (y1[m] - y0[m]) / (z1[m] - z0[m])
        res[i] = (yy > y).sum() % 2 == 1
    return res


# ----------------------------------------------------------------------------- mount
def check_mount():
    out("\n== mount (GRIP-0322 vs GRIP-0279)")
    base, frame = sm.read_stl(stl(gen.PN['base'])), sm.read_stl(FRAME_STL)
    Y, Z = grid_yz()
    sc, _ = gx.screws(dx.V)
    win = (np.abs(Y) <= gen.BLOCK_Y - 0.1) & (Z >= -13.5) & (Z <= 0.0)
    for ys_, zs_ in sc:                  # pilots: teardrop here (printed lying), round in GRIP-0279 (printed upright)
        win &= np.hypot(Y - ys_, Z - zs_) > gx.SCREW['pilot'] / 2 * math.sqrt(2) + 0.1
    rows = []
    for x in (17.0, 26.9, 34.0):
        a, b = sec_mask(base, x), sec_mask(frame, x)
        xr = ndimage.binary_opening((a ^ b) & win, iterations=2)
        rows.append((round(x, 1), round(float(xr.sum() * H * H), 3)))
    check(max(r[1] for r in rows) < 0.05, f"mount window (|y| <= {gen.BLOCK_Y - 0.1}, z -13.5 .. 0) of GRIP-0322 == GRIP-0279 "
          f"(XOR area per x {rows}; the 2 pilot teardrops left out): pads, foot slot and its floor are the frame's")
    S = fe.segments(base, 30.0 + 1e-6)
    zs = -12.5
    ys = np.arange(-8.0, 8.0, 0.002)
    ins = inside_section(S, np.c_[ys, np.full_like(ys, zs)])
    gap = ys[~ins]
    w = float(gap.max() - gap.min() + 0.002) if len(gap) else 0.0
    yfoot, zfb = gx.foot_numbers(dx.V)
    check(abs(w - 2 * (yfoot + gx.CLR)) < 0.02, f"foot slot width at x 30, z -12.5: {w:.3f} (foot {2 * yfoot:.3f} + 2 x {gx.CLR})")
    xs_ = gx.XB - 3.0
    Sp = fe.segments(base, xs_ + 1e-6)
    res = []
    for ys_, zs_ in sc:
        ang = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        r_in = inside_section(Sp, np.c_[ys_ + 0.85 * np.cos(ang), zs_ + 0.85 * np.sin(ang)])
        r_out = inside_section(Sp, np.c_[ys_ + 1.1 * np.cos(ang), zs_ + 1.1 * np.sin(ang)])
        res.append((round(ys_, 2), round(zs_, 2), int(r_in.sum()), int(r_out[(ang > np.radians(150)) | (ang < np.radians(30))].sum())))
    check(all(r[2] == 0 for r in res), f"2 pilots D{gx.SCREW['pilot']} on GRIP-0279's screw axes {[(r[0], r[1]) for r in res]} at x {xs_}: "
          f"no material within r 0.85 of the axis, wall at r 1.1 below the teardrop point ({[r[3] for r in res]} of 36 points)")


# ----------------------------------------------------------------------------- motion
def T_pose(phi_deg, sh):
    uy, uz = sh(phi_deg)
    p = math.radians(phi_deg)
    c, s = math.cos(p), math.sin(p)
    T = np.eye(4)
    T[1:3, 1:3] = [[c, -s], [s, c]]
    T[1:3, 3] = np.array([0, ZM]) - T[1:3, 1:3] @ np.array([0, ZM]) + np.array([uy, uz])
    return T


def gap(A, B, TA):
    d, dep, _ = sm.pair_distance(A, B, TA, np.eye(4), margin=2.0)
    if d is None:
        return 9.0
    return -dep if dep > 0 else d


def check_motion():
    out("\n== motion (3D, STL)")
    R = json.load(open(dx.OUT))['r2d']
    sh = dx.shift_fn(R['curve'])
    rig = sm.Body('rigid', RIGID_STL, 0.2)
    targets = {'GRIP-0279': sm.Body('frame', FRAME_STL, 0.2), 'GRIP-0322': sm.Body('base', stl(gen.PN['base']), 0.2)}
    import gen_v5m as vm
    scr = vm.hw.path('pt_k25x8', 'stl') if hasattr(vm.hw, 'path') else None
    for nm, B in targets.items():
        firsts, at18 = {}, {}
        for sg in (1, -1):
            prev = None
            for a in np.arange(15.0, 23.01, 0.05):
                g = gap(rig, B, T_pose(sg * a, sh))
                if g <= 0.0:
                    firsts[sg] = round(float(sg * (a if prev is None else a - 0.025)), 3)
                    break
                prev = g
            at18[sg] = round(gap(rig, B, T_pose(sg * 18.0, sh)), 3)
        check(len(firsts) == 2 and all(abs(abs(v) - dx.SWAY) <= 0.3 for v in firsts.values()) and min(at18.values()) >= 0.3,
              f"GRIP-0321 rigid part (split, sha {sha(RIGID_STL)}) turned with the R2D shift vs {nm}: first contact {firsts} deg, "
              f"clear at 18: {at18}")
        g0 = gap(rig, B, T_pose(0.0, sh))
        info(f"{nm}: rigid part at rest {g0:.3f} from it")
    # insertion from above (whole part, straight) into the frame and the base
    full = sm.Body('full', stl(gen.PN['fork']), 0.2)
    for nm, B in targets.items():
        worst = (9.0, None)
        for dz in np.arange(0.0, 25.01, 0.25):
            T = np.eye(4)
            T[2, 3] = dz
            g = gap(full, B, T)
            if g < worst[0]:
                worst = (g, round(float(dz), 2))
        check(worst[0] >= -sm_tol(), f"insertion from above into {nm} (dz 25 -> 0, step 0.25): min gap {worst[0]:.3f} at dz {worst[1]} "
                                     f"(the flange slides on the back face x {gx.XB}: touch, as GRIP-0280; no overlap deeper than {sm_tol()})")
    # flange screws vs the moving rigid part (screws from the assembly STL are not exported: their placed STEP shank / head)
    info("flange screws: placed as gen_v5e (same pilots / flange); the v5e scan rerun covers them against every moving part")


def sm_tol():
    return 0.02


# ----------------------------------------------------------------------------- rod
def check_rod():
    out("\n== rod (M3 test rod through the MCP holes)")
    base = sm.read_stl(stl(gen.PN['base']))
    xmin = float(base[:, :, 0].min())
    r = gen.ROD['d'] / 2
    check(xmin - r >= 1.0, f"rod (D{gen.ROD['d']} at x 0, turns about X so x stays) to the base's front-most face x {xmin:.2f}: "
                           f"{xmin - r:.2f} at every angle")
    check(gen.ROD['y1'] == dx.R_TIP and gen.TICK_R0 >= dx.R_TIP + 0.5 and min(gen.TICKS) <= -25 and max(gen.TICKS) >= 25,
          f"pointer end r {dx.R_TIP}, ticks from r {gen.TICK_R0} every 5 deg to +-25 (stops +-20); weights at r {dx.R_TEST}")
    S = fe.segments(base, gen.SCALE_X + 0.3)
    hit = []
    for a in gen.TICKS:
        for side in (1, -1):
            u = np.array([side * math.cos(math.radians(a)), math.sin(math.radians(a))])
            p = u * (gen.TICK_R0 + 1.0)
            hit.append(not inside_section(S, p[None, :])[0])
    check(all(hit), f"{len(hit)} ticks debossed {gen.DEB} into the scale faces (x {gen.SCALE_X} .. {gen.SCALE_X + gen.DEB}): "
                    f"air at r {gen.TICK_R0 + 1} on every tick line")


# ----------------------------------------------------------------------------- R1a / R2 wide forks + GRIP-0325 (base only)
WIDE_PN = {'R1a': 'fork_r1a', 'R2': 'fork_r2'}
V3D_PN = {'R1a': 'GRIP-0307', 'R2': 'GRIP-0309'}


def check_wide_model():
    out("\n== model R1a / R2 (wideflex: v3d leaves, base-only test base GRIP-0325)")
    srcs = [os.path.join(HERE, n) for n in ('wideflex.py', 'dropinflex.py', 'pivotflex.py', 'fingerflex.py')] + \
        [os.path.join(AF, n) for n in ('flexsway.py', 'flexsway_v5e.py', 'gen_v5_flex.py')]
    t = os.path.getmtime(wf.OUT)
    check(all(t >= os.path.getmtime(s_) for s_ in srcs), f"{os.path.relpath(wf.OUT, ROOT)} newer than its {len(srcs)} sources")
    W = json.load(open(wf.OUT))
    v3d = json.load(open(os.path.join(HERE, 'fingerflex_results.json')))['variants']
    for vid in ('R1a', 'R2'):
        r, v = W[vid], v3d[vid]
        same = all(abs(r[m_][k] - v[m_][k]) <= 1e-6 * max(1.0, abs(v[m_][k])) for m_ in ('PLA', 'PETG') for k in ('torque20', 'strain20'))
        same &= abs(r['PLA']['shift20'] - v['PLA']['shift20']) <= 1e-6
        check(same and r['params'] == v['params'],
              f"{vid}: leaf parameters == v3d's {V3D_PN[vid]}; legacy-E PLA T20 {r['PLA']['torque20']:.1f} N mm, strain "
              f"{r['PLA']['strain20'] * 100:.2f} %, shift {r['PLA']['shift20']:.4f}, PETG T20 {r['PETG']['torque20']:.1f} == v3d (printed, "
              f"user: \"PLA also fine\")")
        D = r['design']
        info(f"{vid} design E (tools/materials.py): T20 PLA {D['PLA']['torque20']:.1f} / PETG {D['PETG']['torque20']:.1f} N mm "
             f"(v5e brake hold {dx.HOLD:.0f}: a coupon on GRIP-0325, no brake); weight at r {dx.R_TEST} for 10 / 20 deg PLA "
             f"{D['PLA']['grams10_r24']:.0f} / {D['PLA']['grams20_r24']:.0f} g, PETG {D['PETG']['grams10_r24']:.0f} / {D['PETG']['grams20_r24']:.0f} g")
        g = r['gaps']
        for key, nm in (('gap_min', 'unloaded'), ('gap_min_Fz14', 'Fz14')):
            gm = r[key]
            inner = {k: gm[k] for k in ('leaf_leaf', 'leaf_body', 'body_body')}
            check(len(g) == 11 and min(inner.values()) >= dx.MIN_LEAF_BODY and gm['arm_base'] >= -1e-3,
                  f"{vid} FE-deformed ({nm}) every 5 deg within +-20, v3d leaves + GRIP-0323/0324's rigid parts + GRIP-0325's "
                  f"pads: min gaps {', '.join(f'{k} {x:.3f}' for k, x in inner.items() if x < 1e8)} (>= {dx.MIN_LEAF_BODY}); "
                  f"fork vs pads {gm['arm_base']:.3f} (0 = on the stop at 20)")
        gp = r['gap_past_stop']
        vr = r['v3d_gap_min_recomputed']
        info(f"{vid} past the stops (+-25, held at +-20 by the pads): " + ', '.join(f"{k} {x:.3f}" for k, x in gp.items() if x < 1e8) +
             "; v3d alone (recomputed): " + ', '.join(f"{k} {x:.3f}" for k, x in vr.items() if x < 1e8))
        st = r['stop']
        check(all(abs(abs(x[0]) - dx.SWAY) <= 0.05 for x in st.values()) and all(x[1] >= 0.3 for x in st.values()),
              f"{vid} stop on GRIP-0325's pads (2D, {vid}'s own shift, its arms' underside dz {r['arm_dz']:+.3f}): first contact "
              f"{[round(x[0], 3) for x in st.values()]} deg, {min(x[1] for x in st.values()):.3f} clear at 18; pads drawn for the "
              f"mean shift: without dz {[round(x[0], 2) for x in r['stop_nominal'].values()]}")
        bd = r['buckling_design']
        rods = {m_: next(x for k, x in bd[m_].items() if k.startswith('Fz14 | rods')) for m_ in bd}
        free = {m_: next(x for k, x in bd[m_].items() if k.startswith('Fz14 | leaves only')) for m_ in bd}
        check(all(x['ratio'] < 1.0 for x in rods.values()),
              f"{vid} Fz14 below buckling with rods (design E): " + ', '.join(f"{m_} crit {x['crit_N']:.0f} N ratio {x['ratio']:.2f}" for m_, x in rods.items()))
        info(f"{vid} leaves only (free sway): " + ', '.join(f"{m_} crit {x['crit_N']:.1f} N" for m_, x in free.items()) +
             "; MCP deflection PLA " + ', '.join(f"{k} {x['d_mcp']:.3f}" for k, x in r['mcp'].items()))
    G = W['geometry']
    check(G['r1a_roof_min'] >= 1.9 and G['pilot_to_pocket'] >= 0.8 and G['r2_fixed_root_max_y'] <= wf.HEAD_Y - 0.5
          and G['r2_fixed_root_min_z'] >= wf.HEAD_Z0 + 0.5 and G['r1a_moving_max_r'] <= wf.R_CLR - 0.5,
          f"geometry: R1a roof over the disc {G['r1a_roof_min']:.2f}, moving bodies to r {G['r1a_moving_max_r']:.2f} (disc "
          f"{wf.R_CLR}); R2 fixed roots |y| <= {G['r2_fixed_root_max_y']:.2f}, z >= {G['r2_fixed_root_min_z']:.2f} inside the head "
          f"(|y| {wf.HEAD_Y}, z {wf.HEAD_Z0}); pilot wall to the head pocket {G['pilot_to_pocket']:.2f}")
    return W


def leaf_runs(tri, vid):
    """Leaf thickness / centre offset at 3 x and 4 points per leaf, along the drawn leaf normal (contiguous run through the
    drawn centre line only)."""
    T = []
    for x in (dx.X0 + 1.5, dx.XC, dx.XE - 1.5):
        S = fe.segments(tri, x + 1e-6)
        for nm, poly in pf.cad_leaves(wf.layout(vid)):
            q = np.array(poly, float)
            e = sorted((np.linalg.norm(q[(i + 1) % 4] - q[i]), i) for i in range(4))
            t_draw, (ln, i_long) = e[0][0], e[-1]
            a0, a1 = q[i_long], q[(i_long + 1) % 4]
            u = (a1 - a0) / np.linalg.norm(a1 - a0)
            nrm = np.array([-u[1], u[0]])
            c0 = q.mean(0)
            fr = (-0.3, -0.1, 0.1, 0.3) if vid == 'R1a' else (-0.35, -0.2, 0.2, 0.35)
            for s_ in fr:
                if vid == 'R2' and abs(s_) < 0.15:
                    continue
                p0 = c0 + u * s_ * ln
                ts = np.arange(-0.8, 0.8, 0.002)
                ins = inside_section(S, p0[None, :] + ts[:, None] * nrm[None, :])
                i0 = int(np.argmin(np.abs(ts)))
                if not ins[i0]:
                    T.append((nm, round(float(x), 2), s_, 0.0, 9.9, t_draw))
                    continue
                lo = i0
                while lo > 0 and ins[lo - 1]:
                    lo -= 1
                hi = i0
                while hi < len(ts) - 1 and ins[hi + 1]:
                    hi += 1
                T.append((nm, round(float(x), 2), s_, float(ts[hi] - ts[lo] + 0.002), float((ts[hi] + ts[lo]) / 2), t_draw))
    return T


def wide_ok_masks(vid, x, Y, Z, dz):
    """Regions of a (y, z) section where GRIP-0323 / 0324 may differ from GRIP-0280 (add, gone)."""
    R = np.hypot(Y, Z)
    e = 0.05
    zt = wf.ZT_R1A if vid == 'R1a' else dx.ZT
    arms = (np.abs(Y) >= dx.AO - e) & (np.abs(Y) <= wf.ARM_O[1] + e) & (Z >= wf.ARM_Z + dz - e) & (Z <= zt + e) & (x >= gen.ARM_X0 - 0.15)
    label = (np.abs(Y) <= 6.0) & (Z >= zt - gen.DEB - e)
    flange = (x >= gx.XB - 0.15) & (np.abs(Y) <= wf.FLANGE_Y + e) & (Z >= dx.ZFB - e) & (Z <= dx.ZG + e)
    inz = dx.X0 - 0.15 <= x <= dx.XE + 0.15
    z0 = np.zeros_like(Y, bool)
    if vid == 'R1a':
        disc = (R <= wf.R_CLR + e) if x >= wf.XCUT0 - 0.15 else (R <= wf.R_CLR - (wf.XCUT0 - x) + e)
        top = (np.abs(Y) <= dx.AO + e) & (Z >= dx.ZT - 0.35) & (Z <= zt + e) & inz
        add = (disc & inz) | top | arms | flange | label
        gone = disc | label | flange
    else:
        zone = (np.abs(Y) <= dx.ZONE_Y) & (Z >= dx.ZG - e) & (Z <= 10.4) if inz else z0
        slots = (R <= wf.R2['R_base'] + 0.8) & (R >= 7.0) if inz else z0
        inner = (np.abs(Y) >= 4.35) & (np.abs(Y) <= dx.AI + e) & (np.abs(Z) <= gx.CHK_R + 0.15) & \
            (x >= wf.XCUT0 - gx.CHK_R - 0.25) & (x <= wf.INNER_X1 + 0.15)
        head = (np.abs(Y) <= wf.HEAD_Y + e) & (Z >= wf.HEAD_Z0 - e) & (Z <= dx.ZG + e) if inz else z0
        add = zone | slots | head | arms | flange | label      # slots: the R2 leaves' fork roots reach |y| 7.3 > ZONE_Y
        gone = zone | slots | inner | flange | label
    return add, gone


def check_wide_shape(W):
    out("\n== shape (GRIP-0323 R1a, GRIP-0324 R2 vs GRIP-0280)")
    old = sm.read_stl(OLD_STL)
    bo = np.array([old.reshape(-1, 3).min(0), old.reshape(-1, 3).max(0)])
    Y, Z = grid_yz_wide()
    for vid, k in WIDE_PN.items():
        new = sm.read_stl(stl(gen.PN[k]))
        bn = np.array([new.reshape(-1, 3).min(0), new.reshape(-1, 3).max(0)])
        dz = W[vid]['arm_dz']
        check(abs(bn[0, 0] - bo[0, 0]) < 0.02 and abs(bn[1, 0] - bo[1, 0]) < 0.02 and abs(bn[0, 2] - bo[0, 2]) < 0.02,
              f"{gen.PN[k]} bbox x {bn[0, 0]:.3f} .. {bn[1, 0]:.3f}, z min {bn[0, 2] - ZM:.3f} == GRIP-0280's; |y| {bn[1, 1]:.2f} "
              f"(stop arms to {wf.ARM_O[1]}), z max {bn[1, 2] - ZM:.2f} (GRIP-0280 {bo[1, 2] - ZM:.2f})")
        wn, wo, n = [], [], 0
        for x in list(np.arange(-2.6, 37.2, 0.5)) + [16.25, 16.45, 37.25]:
            a, b = sec_mask_wide(new, x), sec_mask_wide(old, x)
            okadd, okgone = wide_ok_masks(vid, x, Y, Z, dz)
            add = ndimage.binary_opening(a & ~b, iterations=2)
            gone = ndimage.binary_opening(b & ~a, iterations=2)
            wn.append(((add & ~okadd).sum() * H * H, round(float(x), 2)))
            wo.append(((gone & ~okgone).sum() * H * H, round(float(x), 2)))
            n += 1
        a_, g_ = max(wn), max(wo)
        what = ("disc R 12.6 (x >= 16.0) + 45 deg cone in front, top block raised to 14.6, stop arms, flange widened / re-holed, label"
                if vid == 'R1a' else "XSC leaf zone, R 7 .. 12.2 (R2 leaf roots, root slots), inner blocks (45 deg gable), foot head, stop arms, flange widened / re-holed, label")
        check(a_[0] < 0.01 and g_[0] < 0.01,
              f"{gen.PN[k]}: {n} sections x -2.6 .. 37.25: added outside the allowed regions max {a_[0]:.3f} mm2 at x {a_[1]}, removed "
              f"max {g_[0]:.3f} mm2 at x {g_[1]} (allowed: {what}); MCP side, cheeks, foot and the rest are GRIP-0280's")
        T = leaf_runs(new, vid)
        tmax = max(abs(t[3] - t[5]) for t in T)
        cmax = max(abs(t[4]) for t in T)
        check(tmax <= 0.03 and cmax <= 0.03,
              f"{gen.PN[k]} {vid} leaves ({len({t[0] for t in T})} drawn rects) at x {sorted({t[1] for t in T})}: thickness "
              f"{min(t[3] for t in T):.3f} .. {max(t[3] for t in T):.3f} (drawn {sorted({round(t[5], 3) for t in T})}), centre line off <= {cmax:.3f}")


YRW = (-16.0, 16.0)


def grid_yz_wide():
    ys = np.arange(YRW[0], YRW[1] - 1e-9, H) + H / 2
    zs = np.arange(ZR[0], ZR[1] + 1.6 - 1e-9, H) + H / 2
    return np.meshgrid(ys, zs, indexing='ij')


def sec_mask_wide(tri, x):
    zr = (ZR[0], ZR[1] + 1.6)
    P, _ = fe.section(tri, x, h=H, yr=YRW, zr=zr)
    ny, nz = int(round((YRW[1] - YRW[0]) / H)), int(round((zr[1] - zr[0]) / H))
    M = np.zeros((ny, nz), bool)
    if len(P):
        iy = np.floor((P[:, 0] - YRW[0]) / H).astype(int)
        iz = np.floor((P[:, 1] - zr[0]) / H).astype(int)
        M[np.clip(iy, 0, ny - 1), np.clip(iz, 0, nz - 1)] = True
    return M


def check_wide_mount():
    out("\n== mount (GRIP-0325: foot slot, R2 head pocket, pilots, disc)")
    base = sm.read_stl(stl(gen.PN['base_w']))
    yfoot, zfb = gx.foot_numbers(dx.V)
    S = fe.segments(base, 30.0 + 1e-6)
    res = {}
    for zs_, want in ((-12.5, 2 * (yfoot + gx.CLR)), (-10.2, 2 * wf.POCKET_Y)):
        ys = np.arange(-12.0, 12.0, 0.002)
        ins = inside_section(S, np.c_[ys, np.full_like(ys, zs_)])
        i0 = int(np.argmin(np.abs(ys)))
        lo, hi = i0, i0
        while lo > 0 and not ins[lo - 1]:
            lo -= 1
        while hi < len(ys) - 1 and not ins[hi + 1]:
            hi += 1
        res[zs_] = (float(ys[hi] - ys[lo] + 0.002), want)
    check(all(abs(a - b) < 0.02 for a, b in res.values()),
          f"at x 30: foot slot width (z -12.5) {res[-12.5][0]:.3f} (foot {2 * yfoot:.3f} + 2 x {gx.CLR}), R2 head pocket (z -10.2) "
          f"{res[-10.2][0]:.3f} (head {2 * wf.HEAD_Y} + 2 x {gx.CLR})")
    xs_ = gx.XB - 3.0
    Sp = fe.segments(base, xs_ + 1e-6)
    rr = []
    for sg in (-1, 1):
        ys_, zs_ = sg * wf.SCREW_NEW[0], wf.SCREW_NEW[1]
        ang = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        r_in = inside_section(Sp, np.c_[ys_ + 0.85 * np.cos(ang), zs_ + 0.85 * np.sin(ang)])
        r_out = inside_section(Sp, np.c_[ys_ + 1.1 * np.cos(ang), zs_ + 1.1 * np.sin(ang)])
        rr.append((round(ys_, 2), round(zs_, 2), int(r_in.sum()), int(r_out.sum())))
    check(all(r[2] == 0 and r[3] >= 30 for r in rr),
          f"2 pilots D{gx.SCREW['pilot']} on GRIP-0323 / 0324's new flange holes {[(r[0], r[1]) for r in rr]} at x {xs_}: no material within "
          f"r 0.85, wall at r 1.1 on {[r[3] for r in rr]} of 72 points (teardrop top open)")
    ang = np.linspace(0, 2 * np.pi, 180, endpoint=False)
    hits = []
    for x in (dx.X0 + 0.3, dx.XC, gx.XB - 0.3):
        Sx = fe.segments(base, x + 1e-6)
        for r_ in (8.0, 10.0, wf.R_CLR - 0.05):
            p = np.c_[r_ * np.sin(ang), r_ * np.cos(ang)]
            p = p[p[:, 1] > dx.ZG + 0.05]
            hits.append(int(inside_section(Sx, p).sum()))
    check(sum(hits) == 0, f"no base material inside R {wf.R_CLR - 0.05} above the foot (z > {dx.ZG + 0.05:.2f}) at x 16.8 / 26.9 / 35.5 "
                          f"({sum(hits)} hits): the disc is clear for R1a / R2")


def check_wide_motion(W):
    out("\n== motion (3D, STL): GRIP-0323 / 0324 on GRIP-0325")
    B = sm.Body('base_w', stl(gen.PN['base_w']), 0.2)
    os.makedirs(SCRATCH, exist_ok=True)
    for vid, k in WIDE_PN.items():
        tri = sm.read_stl(stl(gen.PN[k]))
        cen = tri.mean(1)
        ylim = dx.AO if vid == 'R1a' else 9.9
        keep = (cen[:, 0] < wf.XCUT0 + 0.2) | ((np.abs(cen[:, 1]) >= ylim - 1e-6) & (cen[:, 2] - ZM > -4.5))
        p = os.path.join(SCRATCH, f"rigid_{gen.PN[k]}.stl")
        write_stl(p, tri[keep])
        rig = sm.Body('rig', p, 0.2)
        sh = dx.shift_fn(W[vid]['curve'])
        firsts, at18 = {}, {}
        for sg in (1, -1):
            prev = None
            for a in np.arange(17.0, 23.01, 0.02):
                g = gap(rig, B, T_pose(sg * a, sh))
                if g <= 0.005:
                    firsts[sg] = round(float(sg * (a if prev is None else a - 0.01)), 3)
                    break
                prev = g
            at18[sg] = round(gap(rig, B, T_pose(sg * 18.0, sh)), 3)
        g0 = gap(rig, B, T_pose(0.0, sh))
        check(len(firsts) == 2 and all(abs(abs(x) - dx.SWAY) <= 0.3 for x in firsts.values()) and min(at18.values()) >= 0.3,
              f"{gen.PN[k]} ({vid}) moving rigid part (front x < {wf.XCUT0 + 0.2} + arms |y| >= {ylim}, {int(keep.sum())} triangles) turned "
              f"with {vid}'s shift vs GRIP-0325: first contact {firsts} deg, clear at 18 {at18}, at rest {g0:.3f}")
        full = sm.Body('full', stl(gen.PN[k]), 0.2)
        worst = (9.0, None)
        for dzz in np.arange(0.0, 25.01, 0.25):
            T = np.eye(4)
            T[2, 3] = dzz
            g = gap(full, B, T)
            if g < worst[0]:
                worst = (g, round(float(dzz), 2))
        check(worst[0] >= -sm_tol(), f"{gen.PN[k]} insertion from above into GRIP-0325 (dz 25 -> 0, step 0.25): min gap {worst[0]:.3f} at "
                                     f"dz {worst[1]} (flange on the back face x {gx.XB}: touch)")
    info("no v5e scan for GRIP-0323 / 0324: they are base-only (their R 12.6 clearance needs a new finger frame); "
         "GRIP-0279 and the v5e finger were not checked with them")


def write_stl(p, tri):
    import struct
    with open(p, 'wb') as fh:
        fh.write(b'\0' * 80 + struct.pack('<I', len(tri)))
        for t in tri:
            fh.write(struct.pack('<12fH', 0, 0, 0, *t[0], *t[1], *t[2], 0))


def check_wide_rod():
    out("\n== rod on GRIP-0325")
    base = sm.read_stl(stl(gen.PN['base_w']))
    xmin = float(base[:, :, 0].min())
    r = gen.ROD['d'] / 2
    check(xmin - r >= 1.0, f"rod D{gen.ROD['d']} at x 0 to GRIP-0325's front-most face x {xmin:.2f}: {xmin - r:.2f}")
    S = fe.segments(base, gen.SCALE_X + 0.3)
    hit = []
    for a in gen.TICKS:
        for side in (1, -1):
            u = np.array([side * math.cos(math.radians(a)), math.sin(math.radians(a))])
            hit.append(not inside_section(S, (u * (gen.TICK_R0 + 1.0))[None, :])[0])
    check(all(hit), f"GRIP-0325: {len(hit)} ticks debossed into the scale faces")


# ----------------------------------------------------------------------------- scan / print
def check_scan():
    out("\n== v5e scan with GRIP-0321")
    if not os.path.exists(SCAN_LOG):
        check(False, f"{os.path.relpath(SCAN_LOG, ROOT)} missing (run scan_dropin_flex.py)")
        return
    txt = open(SCAN_LOG).read().strip().splitlines()
    head = txt[0]
    js, sc = gen.script_path(), gen.script_path()[:-5] + '.sc'
    cur = f"script sha {sha(js)}, .sc sha {sha(sc)}" in head
    last = txt[-1]
    n, m = last.split()[0].split('/')
    check(cur and n == m, f"{os.path.relpath(SCAN_LOG, ROOT)}: {last}, {'current' if cur else 'STALE'} ({head[:160]})")
    for ln in txt:
        if ln.startswith('#   '):
            info('closest scanned: ' + ln[4:].strip())
            break


def check_print():
    out("\n== print")
    orient = json.load(open(os.path.join(VD, 'print_orient.json')))
    check(orient == gen.ORIENT, "print_orient.json as generated: forks (flange back down, leaves upright, sway axis = build Z) " +
          ', '.join(f"{pn} {orient[pn]}" for pn in gen.PN.values()))
    fj = json.load(open(os.path.join(VD, 'fasteners.json')))
    check(fj == gen.FASTENERS and [ln['qty'] for ln in fj['lines']] == [4, 1], "fasteners.json as generated: 4 PT 2.5 x 8 (LIB-0028, 2 per base), 1 M3 rod")
    for pn in gen.PN.values():
        p = stl(pn)
        cache = os.path.join(SCRATCH, f"islands_{sha(p)}.txt")
        if os.path.exists(cache):
            text, rc = open(cache).read(), 0
        else:
            d = [str(v) for v in orient[pn]]
            r = subprocess.run(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=3G', '-p', 'MemorySwapMax=0', '--',
                                'python3', 'tools/islands.py', p, *d], capture_output=True, text=True, cwd=ROOT)
            text, rc = r.stdout + r.stderr, r.returncode
            if rc == 0:
                os.makedirs(SCRATCH, exist_ok=True)
                open(cache, 'w').write(text)
        isl = [x for x in text.splitlines() if x.startswith('island')]
        check(rc == 0 and not isl, f"{pn}: tools/islands.py, bed face {orient[pn]}: no island {isl[:3] if isl else ''}")
    r = subprocess.run(['python3', 'tools/printlist.py', '--check', gen.VDIR], capture_output=True, text=True, cwd=ROOT)
    check(r.returncode == 0, f"printlist --check {gen.VDIR} ({(r.stdout + r.stderr).strip()[-120:]})")


def main():
    check_model()
    check_script()
    check_shape()
    check_mount()
    check_motion()
    check_rod()
    W = check_wide_model()
    check_wide_shape(W)
    check_wide_mount()
    check_wide_motion(W)
    check_wide_rod()
    check_scan()
    if '--no-islands' not in sys.argv:
        check_print()
    out(f"\n{NP[0]}/{NT[0]} PASS")
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LINES) + '\n')
    return 0 if NP[0] == NT[0] else 1


if __name__ == '__main__':
    sys.exit(main())
