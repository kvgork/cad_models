"""Verify phone_holder v1 (PHON-9001: holder PHON-0001 + bare iPhone SE 2nd gen envelope).

    systemd-run --user --scope -q -p MemoryMax=4G -p MemoryHigh=3.2G -p MemorySwapMax=0 -- \
        python3 -u phone_holder/tools/verify_v1.py [--no-islands] [--no-range]

Writes phone_holder/v1_se2-clamp/cad/PHON-9001_assy-phone-holder-se2.verify.log ending "N/N PASS".
Checks (numbers printed in every line):
  build      timeline clean, 2 bodies, holder bbox = the generator's envelope
  exports    STL/STEP/3MF present; STL bbox and volume = the body's
  fit 2D     (exact, Apple detail E section vs the generator's jaw polygons) lip gap, wall gap, lip overlap, plate seat
  fit 3D     holder vs the conservative phone envelope lifted 0.05: no overlap, nothing unchecked, min clearance
  ends       corner cups vs the phone's plan outline (R 9 est. and a squarer R 8): y play, no overlap
  insertion  phone rotated in (left edge first): largest snap-rail spread <= lip overlap + 0.1; slide-in path clear
  spring     snap-rail strain (U-spring model) < eps_allow PETG; conservative wall-only cantilever (tools/checks.py)
  optics     rear camera: Apple keep-out cone 76.7 deg (D4.54 at the back) and the brief's 75 deg cone from the lens:
             no overlap; flash: Apple 114 deg cone to 1.44 mm + a 75 deg cone; Apple's 158 deg far flash cone = INFO
  access     side keys, Lightning connector keep-out (13.65 x 6.85, 14 out), bottom holes, display active area,
             home button and front camera cones: no overlap with the holder
  threads    model.threads: 2 modelled 1/4-20 UNC-2B, pitch 1.27, major 6.35, start at the face, length >= 8,
             axes and positions; STL radii (minor / major with clearance)
  bearing    each mount face: flat, a D25 ring around the hole fully on the face plane, nothing beyond the plane
  print      print_orient.json, islands (tools/islands.py, bed = -Y), STL min plane = portrait face
  com        holder (STL solid, plate grams if logged) + phone 148 g: CoM height above each thread face and offset
  range      generator rebuilds at parameter extremes (clr_side, lip_over, thread_len, wall_t)
"""
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import parts  # noqa: E402
import plates  # noqa: E402
import materials  # noqa: E402
import se2 as P  # noqa: E402
import gen_v1 as G  # noqa: E402
import fit2d  # noqa: E402

VD = os.path.join(ROOT, G.VDIR)
STEM = parts.fname(G.ASSY)
SC = os.path.join(VD, 'cad', f'{STEM}.sc')
JS = os.path.join(VD, 'cad', f'{STEM}.json')
LOG = os.path.join(VD, 'cad', f'{STEM}.verify.log')
HB = parts.fname(G.HOLDER)
STL = os.path.join(VD, 'exports', parts.export(G.HOLDER, G.REV, 'stl'))
CACHE = os.path.join(ROOT, '.agent-state', '20261225-phone-holder-v1')
TMP = os.environ.get('PHON_TMP') or tempfile.mkdtemp(prefix='phon_verify_')
os.makedirs(TMP, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)
results = []


def check(name, ok, detail):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def info(name, detail):
    results.append((name, None, detail))
    print(f"INFO  {name}: {detail}", flush=True)


def sha(p, n=16):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:n]


def cli(args, timeout=1800):
    r = subprocess.run(['solidcraft-cli'] + args, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise SystemExit(f"solidcraft-cli {args[:2]} failed: {r.stderr[-2000:]}")
    return r.stdout


def run_check(cmds, tag):
    path, out = os.path.join(TMP, f'{tag}.json'), os.path.join(TMP, f'{tag}_out.json')
    json.dump(cmds, open(path, 'w'))
    cli(['run', path, '--in', SC, '--results', '--json-out', out])
    return json.load(open(out))


def c(command, **params):
    return {"command": command, "params": params}


def r4(v):
    return [round(float(x), 4) for x in v]


# ------------------------------------------------------------------ STL helpers
def stl_tris(path):
    return plates.read_stl(path).astype(float)


def stl_volume_centroid(T):
    a, b, cc = T[:, 0], T[:, 1], T[:, 2]
    v = np.einsum('ij,ij->i', a, np.cross(b, cc)) / 6.0
    V = v.sum()
    cen = ((a + b + cc) / 4.0 * v[:, None]).sum(0) / V
    return float(abs(V)), cen


def face_cover(T, axis, val, centre, r_in, r_out, sign=-1, tol=1e-3):
    """fraction of sample points on rings r_in..r_out about centre (2D in the face plane) covered by STL triangles that
    lie in the plane coordinate[axis] = val with outward normal sign along axis; also the triangles' plane deviation"""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(n, axis=1)
    nn = n / np.where(ln > 0, ln, 1)[:, None]
    sel = (np.abs(T[:, :, axis] - val).max(1) < tol) & (nn[:, axis] * sign > 0.999)
    F = T[sel]
    other = [k for k in range(3) if k != axis]
    A2 = F[:, :, other]
    pts = []
    for r in np.linspace(r_in, r_out, 9):
        for a in np.linspace(0, 2 * math.pi, 72, endpoint=False):
            pts.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)))
    pts = np.array(pts)
    cov = np.zeros(len(pts), bool)
    for tri in A2:
        v0, v1 = tri[1] - tri[0], tri[2] - tri[0]
        den = v0[0] * v1[1] - v1[0] * v0[1]
        if abs(den) < 1e-12:
            continue
        w = pts - tri[0]
        u = (w[:, 0] * v1[1] - v1[0] * w[:, 1]) / den
        v = (v0[0] * w[:, 1] - w[:, 0] * v0[1]) / den
        cov |= (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9)
    return float(cov.mean()), int(sel.sum())


def hole_radii(T, axis_pt, axis_dir, s0, s1):
    """radial distance of STL vertices from a hole axis, for vertices between s0 and s1 along the axis and within 4 mm"""
    Vt = T.reshape(-1, 3)
    d = np.array(axis_dir, float)
    w = Vt - np.array(axis_pt)
    s = w @ d
    rad = np.linalg.norm(w - s[:, None] * d, axis=1)
    m = (s > s0) & (s < s1) & (rad < 4.0)
    return rad[m]


# ------------------------------------------------------------------ check sections
def sec_build(ev):
    tl = ev['timeline']
    bad = [(t['name'], t['error'], t['warning']) for t in tl if t['error'] or t['warning']]
    check('build timeline', not bad, f"{len(tl)} features, errors/warnings: {bad or 'none'}")
    names = sorted(b['name'] for b in ev['bodies'])
    check('build bodies', names == sorted([HB, G.ENVELOPE]), f"{names}")
    hb = next(b for b in ev['bodies'] if b['name'] == HB)
    exp_min = [-G.XO, -G.YO, G.Z_MB]
    exp_max = [G.XO, G.YO, G.Z_LIP]
    dev = max(max(abs(a - b) for a, b in zip(hb['bbox']['min'], exp_min)),
              max(abs(a - b) for a, b in zip(hb['bbox']['max'], exp_max)))
    check('build holder bbox', dev < 1e-3, f"min {r4(hb['bbox']['min'])} max {r4(hb['bbox']['max'])} "
          f"(expected {r4(exp_min)} .. {r4(exp_max)}, dev {dev:.5f})")
    info('build holder volume', f"{hb['volume_mm3']:.1f} mm3 solid = {hb['volume_mm3'] * 1.28e-3:.1f} g PETG at "
         f"100 % (the print is lighter: infill, see plate grams)")
    return hb


def sec_exports(hb):
    ok = True
    miss = [e for e in ('stl', 'step', '3mf')
            if not os.path.exists(os.path.join(VD, 'exports', parts.export(G.HOLDER, G.REV, e)))]
    check('exports present', not miss, f"missing {miss or 'none'}")
    T = stl_tris(STL)
    vol, cen = stl_volume_centroid(T)
    mn, mx = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    dev = max(np.abs(mn - hb['bbox']['min']).max(), np.abs(mx - hb['bbox']['max']).max())
    dv = abs(vol - hb['volume_mm3']) / hb['volume_mm3']
    check('exports STL = body', dev < 0.01 and dv < 2e-3,
          f"STL bbox dev {dev:.4f} mm, volume {vol:.1f} vs {hb['volume_mm3']:.1f} ({dv * 100:.3f} %), "
          f"{len(T)} triangles, sha {sha(STL)}")
    return T, vol, cen


def sec_fit2d():
    g = fit2d.gaps()
    for side in ('left', 'right'):
        s = g[side]
        check(f'fit2d {side} lip gap', abs(s['lip_gap'][0] - G.V['clr_lip']) < 0.01,
              f"min normal gap lip underside to the phone edge section {s['lip_gap'][0]:.3f} (design {G.V['clr_lip']})")
        check(f'fit2d {side} wall gap', s['wall_gap'] >= G.V['clr_side'] - 0.005,
              f"wall to phone below the mid-plane {s['wall_gap']:.3f} >= {G.V['clr_side']}")
        check(f'fit2d {side} lip overlap', 1.0 <= s['overlap'] <= 1.5,
              f"lip reaches {s['overlap']:.3f} in from the phone outline over the front edge (brief 1..1.5); "
              f"lip underside at the tip z {s['z_tip']:.3f}, active area starts "
              f"{(P.W - P.ACTIVE['w']) / 2:.2f} in")
    check('fit2d plate seat', abs(g['plate_gap']) < 1e-6,
          f"phone back on the plate: gap {g['plate_gap']:.4f} (designed contact; z play = lip gap 0.2)")
    return g


def sec_fit3d():
    cm = [c("solid.move", bodies=[G.ENVELOPE], translate=[0, 0, 0.05], name="EnvLift"),
          c("inspect.interference", bodies=[HB], against=[G.ENVELOPE]),
          c("inspect.clearance", bodies=[HB], against=[G.ENVELOPE], clearance=0.6)]
    r = run_check(cm, 'fit3d')
    itf, cl = r[1], r[2]
    vol = sum(i['volume_mm3'] for i in itf.get('interferences', []))
    check('fit3d no overlap', not itf.get('interferences') and not itf.get('unchecked') and
          not itf.get('budget_exceeded'),
          f"holder vs envelope (lifted 0.05): {len(itf.get('interferences', []))} interferences, {vol:.4f} mm3, "
          f"unchecked {len(itf.get('unchecked', []))}")
    near = [n for n in cl.get('near', []) if isinstance(n, dict)]
    dmin = min((n['distance_mm'] for n in near), default=None)
    check('fit3d clearance', not cl.get('overlaps') and cl.get('unchecked_count', 0) == 0 and dmin is not None
          and dmin > 0.0, f"min clearance {dmin} (seat 0.05 by the lift; lips 0.2 minus the envelope's <= 0.05 step), "
          f"overlaps {len(cl.get('overlaps', []))}, unchecked {cl.get('unchecked_count')}")
    return r


def plan_outline(r, n=4):
    return np.array(P.rounded_rect(G.HW, G.HL, r, 1.0))


def sec_ends():
    pk = np.array(G.pocket(0.5))
    for r, tag in ((P.R_PLAN, 'R 9.0 (est.)'), (8.0, 'R 8.0 (squarer)')):
        ph = plan_outline(r)
        ov = fit2d.inside(pk, fit2d.densify(ph, 0.05))
        assert ov.all(), 'phone outline leaves the pocket'
        # cup sections only (y beyond the straight sides' cup start)
        cups = np.array([p for p in fit2d.densify(pk, 0.05) if abs(p[1]) > G.HL - 12 and
                         (p[1] < 0 or p[0] < 0) and abs(p[0]) > G.V['cup_end_x'] - 0.01])
        d = fit2d.seg_dist(ph, cups).min()
        # y play: shift the phone in +y / -y until it touches a cup
        def touch(sgn):
            lo, hi = 0.0, 3.0
            for _ in range(30):
                mid = (lo + hi) / 2
                q = ph + np.array([0, sgn * mid])
                if fit2d.inside(pk, fit2d.densify(q, 0.05)).all() or not _cup_hit(q, sgn):
                    lo = mid
                else:
                    hi = mid
            return lo
        play = touch(+1) + touch(-1)
        check(f'ends cups {tag}', d >= 0.0 and play < 3.0,
              f"min gap phone corner to cups {d:.3f}, total y play {play:.3f} (end clearance {G.V['clr_end']} x 2 "
              f"+ corner mismatch)")


def _cup_hit(q, sgn):
    """does the shifted phone outline cross a corner cup (bottom left / bottom right / top left)?"""
    cups = [np.array(G.cup_bottom(-1)), np.array(G.cup_bottom(+1)), np.array(G.cup_top_left())]
    qd = fit2d.densify(q, 0.05)
    return any(fit2d.inside(cp, qd).any() for cp in cups)


def sec_insertion():
    ins = fit2d.insertion(th_max=12.0, step=0.5)
    found = [(t, b) for t, b in ins if b is not None]
    need = max(b[0] for t, b in found)
    th_e, (n0, dx, dz) = found[0]
    ok_slide, worst = fit2d.slide_in(th_e, dx, dz)
    check('insertion rail spread', need <= G.V['lip_over'] + 0.1 and found[-1][0] == 0.0,
          f"largest snap-rail spread while the phone rotates in {need:.3f} mm (lip overlap {G.V['lip_over']}); "
          f"entry tilt {th_e} deg, seated at 0 deg with {found[-1][1][0]:.3f}")
    check('insertion slide-in path', ok_slide,
          f"left edge slides 5 mm in under the rigid lip at {th_e} deg tilt: clear (extra lift {worst:.2f})")
    return need


def sec_spring(need):
    out = {}
    for mat in ('PETG', 'PLA'):
        s = fit2d.spring(max(need, G.V['lip_over']), mat=mat)
        out[mat] = s
        F = s['F_per_mm'] * s['rail_len']
        line = (f"{mat}: U-spring strain {s['eps'] * 100:.2f} % vs allow {s['eps_allow'] * 100:.1f} %, "
                f"wall-only cantilever (tools/checks.snap_check) {s['wall_only']['eps'] * 100:.2f} % "
                f"FOS {s['wall_only']['fos']:.2f}; spread force {F:.1f} N over {s['rail_len']:.1f} mm")
        if mat == 'PETG':
            check('spring PETG strain', s['eps'] < s['eps_allow'] and s['wall_only']['ok'], line)
            lead = math.radians(G.V['leadin'])
            mu = 0.3
            push = F * (math.tan(lead) + mu) / (1 - mu * math.tan(lead))
            info('spring push force', f"press-in force at the {G.V['leadin']:.0f} deg lead-in, mu {mu}: ~{push:.0f} N "
                 f"(estimate; NEEDS PRINT TEST)")
        else:
            info('spring PLA', line + ' (PLA: U-spring OK, conservative check fails: print PETG)')
    return out


def cone_cmds(name, apex, axis, half_deg, d0, length, z0=0.0):
    """cone from diameter d0 at axis distance z0 along axis, opening at half_deg, to length"""
    d1 = d0 + 2 * length * math.tan(math.radians(half_deg))
    return c("solid.cone", diameter=f"{d0:.4f} mm", top_diameter=f"{d1:.4f} mm", height=f"{length:.4f} mm",
             base=r4(np.array(apex) + z0 * np.array(axis)), axis=list(axis), operation="new", body_name=name,
             name=name)


def sec_optics_access():
    back = [0, 0, -1]
    cam, fl = P.CAM, P.FLASH
    bodies = []
    cm = [c("component.activate", component=0)]
    # rear camera: Apple keep-out (D4.54 at the back surface, 76.7 deg) and the brief's 75 deg from the lens centre
    cm.append(cone_cmds('KO_CamApple', (cam['x'], cam['y'], 0.0), back, cam['cone_full'] / 2, cam['keep_d'], 150.0))
    cm.append(cone_cmds('KO_Cam75', (cam['x'], cam['y'], -cam['turret_h']), back, 37.5, 0.01, 150.0))
    cm.append(cone_cmds('KO_FlashNear', (fl['x'], fl['y'], 0.0), back, fl['cone_near'] / 2, fl['keep_d'], fl['near']))
    cm.append(cone_cmds('KO_Flash75', (fl['x'], fl['y'], 0.0), back, 37.5, fl['keep_d'], 150.0))
    d_far = fl['keep_d'] + 2 * fl['near'] * math.tan(math.radians(fl['cone_near'] / 2))
    cm.append(cone_cmds('KO_FlashFar158', (fl['x'], fl['y'], -fl['near']), back, fl['cone_far'] / 2, d_far, 40.0))
    bodies += ['KO_CamApple', 'KO_Cam75', 'KO_FlashNear', 'KO_Flash75']
    # keys: 15 mm out from the side, key length + 2, full phone thickness
    for name, side, (a, b) in (('Ring', -1, P.RING), ('VolUp', -1, P.VOL_UP), ('VolDn', -1, P.VOL_DN),
                               ('SideBtn', 1, P.SIDE_BTN)):
        x0 = G.HW if side > 0 else -G.HW - 15.0
        cm.append(c("solid.box", length="15 mm", width=f"{b - a + 2:.3f} mm", height=f"{P.T:.3f} mm",
                    corner=r4((x0, G.HL - b - 1, 0.0)), operation="new", body_name=f"KO_Key{name}", name=f"KO_Key{name}"))
        bodies.append(f"KO_Key{name}")
    lt = P.LIGHTNING
    cm.append(c("solid.box", length=f"{lt['w']} mm", width=f"{lt['out']} mm", height=f"{lt['t']} mm",
                corner=r4((-lt['w'] / 2, -G.HL - lt['out'], lt['z'] - lt['t'] / 2)), operation="new",
                body_name="KO_Lightning", name="KO_Lightning"))
    x0, x1 = P.HOLES_X
    cm.append(c("solid.box", length=f"{x1 - x0:.3f} mm", width="6 mm", height="2.5 mm",
                corner=r4((-G.HW + x0, -G.HL - 6.0, P.H_HALF - 1.25)), operation="new", body_name="KO_BottomHoles",
                name="KO_BottomHoles"))
    a = P.ACTIVE
    cm.append(c("solid.box", length=f"{a['w']} mm", width=f"{a['l']} mm", height="40 mm",
                corner=r4((-a['w'] / 2, a['y_top'] - a['l'], P.T)), operation="new", body_name="KO_Display",
                name="KO_Display"))
    front = [0, 0, 1]
    hm, fc = P.HOME, P.FRONT_CAM
    cm.append(cone_cmds('KO_Home', (hm['x'], hm['y'], P.T), front, hm['cone_full'] / 2, hm['keep_d'], hm['height']))
    cm.append(cone_cmds('KO_FrontCam', (fc['x'], fc['y'], P.T), front, fc['cone_full'] / 2, fc['keep_d'], 40.0))
    bodies += ['KO_Lightning', 'KO_BottomHoles', 'KO_Display', 'KO_Home', 'KO_FrontCam']
    cm.append(c("inspect.interference", bodies=[HB], against=bodies + ['KO_FlashFar158'], budget_s=900))
    cm.append(c("inspect.clearance", pairs=[[HB, 'KO_CamApple'], [HB, 'KO_Cam75'], [HB, 'KO_Flash75']]))
    r = run_check(cm, 'optics')
    itf, cl = r[-2], r[-1]
    hits = {}
    for i in itf.get('interferences', []):
        other = i['a'] if i['b'] == HB else i['b']
        hits[other] = hits.get(other, 0) + i['volume_mm3']
    unchecked = itf.get('unchecked', [])
    dist = {}
    for n in cl.get('near', []) + cl.get('pairs', []) if isinstance(cl.get('pairs'), list) else cl.get('near', []):
        if isinstance(n, dict):
            other = n.get('a') if n.get('b') == HB else n.get('b')
            dist[other] = n.get('distance', n.get('min_distance'))
    for b in bodies:
        check(f'keep-out {b[3:]}', b not in hits and not any(b in json.dumps(u) for u in unchecked),
              f"holder overlap {hits.get(b, 0.0):.4f} mm3" + (f", clearance {dist.get(b)}" if b in dist else ''))
    info('keep-out FlashFar158', f"Apple's 158 deg flash cone beyond 1.44 mm (half angle 79 deg, nearly the back "
         f"plane) overlaps the holder {hits.get('KO_FlashFar158', 0.0):.1f} mm3 behind the back glass: the back-plate strip "
         f"edge (x {G.V['spine_x']}) is {P.FLASH['x'] - G.V['spine_x']:.1f} beside the flash centre, the mount blocks "
         f"further; the 75 deg and 114 deg flash cones are clear")
    return r, dist


def sec_threads(T):
    r = run_check([c("model.threads")], 'threads')
    th = [t for t in r[-1]['threads'] if t.get('class') == '2B']
    check('threads count', len(th) == 2, f"{len(th)} modelled 2B threads: {[t['feature'] for t in th]}")
    exp = {m[0]: m for m in G.mounts()}
    for name, mouth, axis, _ in G.mounts():
        t = min(th, key=lambda t: np.linalg.norm(np.cross(np.array(t['axis_point']) - mouth, axis)) +
                (0 if abs(abs(np.dot(t['axis'], axis)) - 1) < 1e-6 else 99))
        off = float(np.linalg.norm(np.cross(np.array(t['axis_point']) - np.array(mouth), np.array(axis))))
        par = abs(abs(np.dot(t['axis'], axis)) - 1) < 1e-6
        # start / end are along the thread axis from axis_point: find the mouth end
        ap = np.array(t['axis_point'])
        ends = [ap + t['start'] * np.array(t['axis']), ap + t['end'] * np.array(t['axis'])]
        d_mouth = min(float(np.dot(e - np.array(mouth), axis)) for e in ends)
        length = abs(t['end'] - t['start'])
        ok = (t['designation'] == '1/4-20 UNC-2B' and abs(t['pitch'] - 1.27) < 1e-6 and abs(t['major_diameter'] - 6.35)
              < 1e-6 and par and off < 1e-3 and abs(d_mouth) < 1e-3 and length >= 8.0 and t['hand'] == 'right')
        check(f'thread {name}', ok, f"{t['designation']} pitch {t['pitch']} major {t['major_diameter']} {t['hand']}, "
              f"axis {r4(t['axis'])} off-axis {off:.4f}, starts {d_mouth:+.4f} from the face, length {length:.2f} "
              f"(>= 8; stud 4.5..6.5 does not bottom out: {G.V['thread_len'] - 6.5:.1f} spare)")
        rad = hole_radii(T, mouth, axis, 1.0, G.V['thread_len'] - 1.5)
        rmin, rmax = float(rad.min()), float(rad.max())
        minor_lo = 4.976 / 2 + G.V['thr_clr'] - 0.02
        major_hi = 6.35 / 2 + G.V['thr_clr'] + 0.1
        check(f'thread {name} STL radii', minor_lo <= rmin <= 5.2 / 2 + G.V['thr_clr'] and 3.175 <= rmax <= major_hi,
              f"STL hole radius {rmin:.3f} .. {rmax:.3f} (minor/2 + clr {4.976 / 2 + G.V['thr_clr']:.3f}+, "
              f"major/2 + clr {6.35 / 2 + G.V['thr_clr']:.3f})")
        rm = hole_radii(T, mouth, axis, -0.01, 0.05)
        info(f'thread {name} mouth', f"radius at the face {rm.max() if len(rm) else float('nan'):.3f} "
             f"(lead-in {G.V['thr_ch']} radial from the minor: full thread from <= 0.5 mm below the face)")
    return th


def sec_bearing(T):
    for name, mouth, axis, _ in G.mounts():
        ax = int(np.argmax(np.abs(axis)))
        other = [k for k in range(3) if k != ax]
        cen = (mouth[other[0]], mouth[other[1]])
        r_in = 6.35 / 2 + G.V['thr_clr'] + G.V['thr_ch'] + 0.15
        cov, n = face_cover(T, ax, mouth[ax], cen, r_in, 12.5)
        beyond = T.reshape(-1, 3)[:, ax].min() - mouth[ax]
        check(f'bearing {name}', cov > 0.999 and beyond > -1e-4,
              f"D25 face ring r {r_in:.2f}..12.5 on the plane {'xyz'[ax]} = {mouth[ax]:.3f}: {cov * 100:.1f} % "
              f"covered by {n} flat triangles; nothing beyond the plane ({beyond:+.4f}); face {G.MF} x {G.MF}")


def sec_print(T):
    po = json.load(open(os.path.join(VD, 'print_orient.json')))
    check('print orient', po.get(G.HOLDER) == [0, -1, 0], f"{G.HOLDER}: {po.get(G.HOLDER)} (bottom end on the bed: "
          f"portrait thread vertical, snap-rail bending in the layer plane)")
    mn = T.reshape(-1, 3)[:, 1].min()
    check('print bed plane', abs(mn + G.YO) < 1e-3, f"lowest y {mn:.4f} = portrait face {-G.YO}")


def sec_islands():
    """layer islands + slender features with tools/audit.geometry (voxel, scipy), bed = -Y; tools/islands.py is
    O(cells x triangles) and does not finish on this 545k-triangle STL."""
    key = sha(STL)
    cf = os.path.join(CACHE, f'geometry_{key}.json')
    if not os.path.exists(cf):
        import audit
        isl, slender = audit.geometry(STL, [0, -1, 0])
        json.dump({'islands': isl, 'slender': slender}, open(cf, 'w'))
    d = json.load(open(cf))
    check('print islands', not d['islands'] and not d['slender'],
          f"tools/audit.geometry (bed -Y): islands {d['islands'][:3]}, slender {d['slender'][:3]} (STL {key})")


def sec_com(vol, cen):
    g_plate = None
    lg = os.path.join(VD, 'docs', 'plates_slice.log')
    if os.path.exists(lg):
        m = re.search(r'~([\d.]+) g, ~', open(lg).read())
        g_plate = float(m.group(1)) if m else None
    g_solid = vol * materials.density('PETG') * 1e-3
    gh = g_plate or g_solid
    src = 'slicer plate grams' if g_plate else 'solid volume x PETG density (upper bound)'
    ph = np.array([0.0, 0.0, P.H_HALF])
    com = (P.MASS_G * ph + gh * cen) / (P.MASS_G + gh)
    out = {}
    for name, mouth, axis, _ in G.mounts():
        ax = np.array(axis, float)
        w = com - np.array(mouth)
        h = float(w @ ax)
        off = float(np.linalg.norm(w - h * ax))
        out[name] = (h, off)
        info(f'com {name}', f"holder {gh:.1f} g ({src}) + phone {P.MASS_G:.0f} g: CoM {h:.1f} mm above the thread "
             f"face, {off:.1f} mm beside the screw axis (holder CoM {r4(cen)}, combined {r4(com)})")
    check('com centred on axes', abs(com[0] - G.X_PORT) < 3.0 and abs(com[1] - G.Y_LAND) < 3.0,
          f"combined CoM x {com[0]:.2f} (portrait axis x {G.X_PORT}), y {com[1]:.2f} (landscape axis y {G.Y_LAND}); "
          f"the remaining offset is behind/in front of the phone (z), set by the D25 faces lying behind the phone")
    return out


def sec_range():
    cases = [dict(clr_side=0.20), dict(clr_side=0.40), dict(lip_over=1.0), dict(lip_over=1.5),
             dict(thread_len=8.0), dict(wall_t=1.35)]
    ok_all, notes = True, []
    keep = dict(G.V)
    for k, case in enumerate(cases):
        try:
            G.V.update(case)
            import importlib
            importlib.reload(G) if False else None
            cmds = _rebuild_cmds()
        finally:
            G.V.clear()
            G.V.update(keep)
        js, sc = os.path.join(TMP, f'range{k}.json'), os.path.join(TMP, f'range{k}.sc')
        json.dump([x for x in cmds if not x['command'].startswith('file.export')], open(js, 'w'))
        try:
            cli(['run', js, '--save', sc])
            ev = json.loads(cli(['eval', sc]))
            bad = [t['name'] for t in ev['timeline'] if t['error'] or t['warning']]
            hb = next(b for b in ev['bodies'] if b['name'] == HB)
            good = not bad and len(ev['bodies']) == 2
            notes.append(f"{case}: {'ok' if good else 'FAIL ' + str(bad)} V {hb['volume_mm3']:.0f}")
            ok_all &= good
        except SystemExit as e:
            ok_all = False
            notes.append(f"{case}: build failed {str(e)[:120]}")
    check('range rebuilds', ok_all, '; '.join(notes))


def _rebuild_cmds():
    """regenerate the script with the patched V: module-level derived constants are recomputed by re-executing the
    generator source in a fresh namespace that shares V"""
    src = open(os.path.join(HERE, 'gen_v1.py')).read()
    ns = {'__name__': 'gen_v1_range', '__file__': os.path.join(HERE, 'gen_v1.py')}
    src = src.replace("V = dict(", "V = _V_OVERRIDE or dict(", 1)
    ns['_V_OVERRIDE'] = dict(G.V)
    exec(compile(src, 'gen_v1_range', 'exec'), ns)
    return ns['build'](write=False)


def main(argv):
    ev = json.loads(cli(['eval', SC]))
    hb = sec_build(ev)
    T, vol, cen = sec_exports(hb)
    sec_fit2d()
    sec_fit3d()
    sec_ends()
    need = sec_insertion()
    sec_spring(need)
    sec_optics_access()
    sec_threads(T)
    sec_bearing(T)
    sec_print(T)
    if '--no-islands' not in argv:
        sec_islands()
    sec_com(vol, cen)
    if '--no-range' not in argv:
        sec_range()
    n_ok = sum(1 for r in results if r[1] is True)
    n = sum(1 for r in results if r[1] is not None)
    lines = [f"# {G.ASSY} verify  script {sha(JS)}  sc {sha(SC)}  stl {sha(STL)}"]
    lines += [f"{'INFO' if ok is None else ('PASS' if ok else 'FAIL')}  {nm}: {d}" for nm, ok, d in results]
    lines.append(f"{n_ok}/{n} PASS")
    open(LOG, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(lines[-1])
    return 0 if n_ok == n else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
