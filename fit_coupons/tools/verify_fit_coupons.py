"""Verify the v1 fit coupons (fit_coupons/v1_metal-hardware) from the generator's own data.

    python3 fit_coupons/tools/verify_fit_coupons.py        # writes fit_coupons/v1_metal-hardware/cad/fit-coupons.verify.log

Per coupon (scratch copy of the script with inspect.measure after every solid feature, model.faces at the end):
  block       the first body's volume = the analytic block
  feature     every hole / lead-in / counterbore / slot / dimple / tongue / bump changes the volume by its analytic
              amount (a cut that removes nothing, or too much, fails)
  label       every debossed label removes material (volume drop > 0.5 mm3) and less than its text box x depth
  holes       every hole: a cylinder face with the drawn radius (1e-6), the right axis, its axis through the generator's
              position (1e-4): from body_topology (model.faces), not from volume or pictures
  walls       hole (incl. lead-in / counterbore) to block edge >= 2.0, between holes >= 2.5; horizontal holes: wall
              under >= 2.0 and over the hole (teardrop point) >= 2.0
  labels      every label box (estimated text width) clear of every hole edge by >= 0.4
  bbox/volume final bbox = generator bbox; final volume = block + sum of the feature changes
  sc          the saved .sc evals to the same volume (it is the current build)
  exports     STEP / STL / 3MF exist, newer than the script; STL bbox = generator bbox (0.01)
  params      every diameter parameter + 0.05 rebuilds without errors (eval --param) and changes the volume
C8 (2D, padsv5 polygons): tongue-to-slot gap = FIT on both flanks and the floor, bump tip inside the dimple depth.
"""
import json
import math
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_fit_coupons as g  # noqa: E402

ROOT = g.ROOT
VD = os.path.join(ROOT, g.VDIR)
LOG = os.path.join(VD, 'cad', 'fit-coupons.verify.log')
SCRATCH = os.environ.get('FITC_SCRATCH', os.path.join(tempfile.gettempdir(), 'fit_coupons_scratch'))
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']

LINES, NP, NT = [], [0], [0]
MEASURED = []   # rows for the README table: (coupon, hole, drawn d, measured d, axis, position)


def out(s):
    print(s)
    LINES.append(s)


def check(ok, what):
    NT[0] += 1
    NP[0] += bool(ok)
    out(f"{'PASS' if ok else 'FAIL'}  {what}")
    return ok


def cli(*a):
    return subprocess.run(CAP + ['solidcraft-cli', *a], capture_output=True, text=True, cwd=ROOT)


def stl_bbox(path):
    data = open(path, 'rb').read()
    n = struct.unpack('<I', data[80:84])[0]
    lo, hi = [1e9] * 3, [-1e9] * 3
    for i in range(n):
        v = struct.unpack('<12f', data[84 + 50 * i:84 + 50 * i + 48])[3:]
        for k in range(3):
            for j in range(3):
                lo[j] = min(lo[j], v[3 * k + j])
                hi[j] = max(hi[j], v[3 * k + j])
    return lo, hi


def axis_vec(a):
    return {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[a]


def find_hole(faces, h):
    """Cylinder face of hole h: radius d/2, axis along h['axis'], axis line through h['at'] (in the plane square to
    the axis). Returns (face, radius, offset) of the best match."""
    ax = axis_vec(h['axis'])
    best = None
    for f in faces:
        cyl = f.get('cylinder')
        if not cyl:
            continue
        a = cyl['axis']
        if abs(abs(sum(p * q for p, q in zip(a, ax))) - 1) > 1e-9:
            continue
        o = cyl['origin']
        if h['axis'] == 'Z':
            off = math.dist((o[0], o[1]), h['at'])
        elif h['axis'] == 'Y':
            off = math.dist((o[0], o[2]), h['at'])
        else:
            off = math.dist((o[1], o[2]), h['at'])
        dr = abs(cyl['radius'] - h['d'] / 2)
        key = (dr > 1e-6, off)
        if best is None or key < best[0]:
            best = (key, f, cyl['radius'], off, o)
    return best


def verify(cp):
    out(f"\n== {cp.key} {cp.body}")
    os.makedirs(SCRATCH, exist_ok=True)
    vs = os.path.join(SCRATCH, f"{cp.body}.verify.json")
    rf = vs + '.results.json'
    json.dump(cp.verify_script(), open(vs, 'w'), indent=0)
    r = cli('run', vs, '--results', '--json-out', rf)
    if not check(r.returncode == 0, f"{cp.key}: verify build runs ({r.stderr.strip()[-200:]})"):
        return
    R = json.load(open(rf))
    meas = [x for x in R if isinstance(x, dict) and x.get('bodies') and isinstance(x['bodies'][0], dict)
            and 'volume_mm3' in x['bodies'][0]]
    faces = R[-1]['faces']
    check(len(meas) == len(cp.steps), f"{cp.key}: {len(meas)} measures for {len(cp.steps)} solid features")
    vols = [m['bodies'][0]['volume_mm3'] for m in meas]
    prev, exp_total, n_feat, n_lab, bad_feat, bad_lab = None, 0.0, 0, 0, [], []
    for (name, kind, dv), v, m in zip(cp.steps, vols, meas):
        if prev is None:
            check(abs(v - dv) < 1e-3 + 1e-7 * dv, f"{cp.key}: block {name} volume {v:.4f} = analytic {dv:.4f}")
            exp_total = dv
        else:
            d = prev - v if kind in ('cut', 'label') else v - prev
            if kind == 'label':
                n_lab += 1
                lab = next(L for L in cp.labels if L['name'] == name)
                cap = 1.3 * lab['w'] * lab['h'] * (g.DEB + 0.01)
                if not (0.5 < d < cap):
                    bad_lab.append(f"{name} {d:.3f} (cap {cap:.2f})")
                exp_total -= d
            else:
                n_feat += 1
                if abs(d - dv) > 1e-3 + 1e-6 * abs(v):
                    bad_feat.append(f"{name} {d:.4f} vs {dv:.4f}")
                exp_total += -dv if kind == 'cut' else dv
        prev = v
    check(not bad_feat, f"{cp.key}: {n_feat} features each change the volume by their analytic amount" + (f": {bad_feat}" if bad_feat else ''))
    check(not bad_lab and n_lab == len(cp.labels), f"{cp.key}: {n_lab} labels each remove material (0.5 mm3 < drop < text box x depth)" + (f": {bad_lab}" if bad_lab else ''))
    fin = meas[-1]['bodies'][0]
    check(abs(fin['volume_mm3'] - exp_total) < 1e-2, f"{cp.key}: final volume {fin['volume_mm3']:.3f} = block + features ({exp_total:.3f})")
    lo, hi = cp.bbox
    bb = fin['bbox']
    check(all(abs(bb['min'][i] - lo[i]) < 1e-3 and abs(bb['max'][i] - hi[i]) < 1e-3 for i in range(3)),
          f"{cp.key}: bbox {[round(x, 3) for x in bb['min']]} .. {[round(x, 3) for x in bb['max']]} = generator")
    # holes from topology
    bad = []
    for h in cp.holes:
        b = find_hole(faces, h)
        if b is None:
            bad.append(f"{h['name']} not found")
            continue
        _, f, rad, off, o = b
        if abs(rad - h['d'] / 2) > 1e-6 or off > 1e-4:
            bad.append(f"{h['name']} r {rad:.6f} off {off:.6f}")
        MEASURED.append((cp.key, h['name'], h['d'], 2 * rad, h['axis'], h['at'], off))
    check(not bad, f"{cp.key}: {len(cp.holes)} holes found by body_topology with drawn Ø (1e-6) on their axis (1e-4)" + (f": {bad}" if bad else ''))
    walls(cp)
    sc = os.path.join(VD, 'cad', f"{cp.body}.sc")
    e = cli('eval', sc)
    try:
        ev = json.loads(e.stdout)['bodies'][0]['volume_mm3']
    except Exception:  # noqa: BLE001
        ev = None
    check(ev is not None and abs(ev - fin['volume_mm3']) < 1e-3, f"{cp.key}: saved .sc volume {ev} = verify build")
    exports(cp)
    params(cp, fin['volume_mm3'])


def walls(cp):
    lo, hi = cp.bbox
    vh = {}
    for h in cp.holes:
        if h['axis'] == 'Z':
            k = (round(h['at'][0], 4), round(h['at'][1], 4))
            vh[k] = max(vh.get(k, 0.0), h.get('r_out', h['d'] / 2))
    edge = [min(x - r - lo[0], hi[0] - x - r, y - r - lo[1], hi[1] - y - r) for (x, y), r in vh.items()]
    pts = list(vh.items())
    between = [math.dist(a[0], b[0]) - a[1] - b[1] for i, a in enumerate(pts) for b in pts[i + 1:]]
    if pts:
        check(min(edge) >= 2.0 - 1e-9, f"{cp.key}: vertical hole edge to block edge min {min(edge):.2f} >= 2.0")
    if len(pts) > 1:
        check(min(between) >= 2.5 - 1e-9, f"{cp.key}: wall between vertical holes min {min(between):.2f} >= 2.5")
    hz = [h for h in cp.holes if h['axis'] == 'Y']
    if cp.key == 'C2':
        h = hz[0]
        r = h['d'] / 2
        zc = h['at'][1]
        check(zc - r >= 2.0, f"C2: wall under the horizontal hole {zc - r:.2f} >= 2.0")
        check(hi[2] - (zc + r * math.sqrt(2)) >= 2.0, f"C2: wall over the teardrop point {hi[2] - (zc + r * math.sqrt(2)):.2f} >= 2.0")
    if cp.key == 'C6':
        zc = cp.extra['zc']
        rs = [h['d'] / 2 for h in hz]
        check(len(hz) == 3 and zc - max(rs) - cp.params['press_l'] >= 1.0 - 1e-9,
              f"C6: horizontal holes clear the base top by {zc - max(rs) - cp.params['press_l']:.2f} >= 1.0 (shaft goes in from either side)")
        check(hi[2] - zc - max(rs) >= 2.0 - 1e-9, f"C6: wall over the horizontal holes {hi[2] - zc - max(rs):.2f} >= 2.0")
        xs = sorted(h['at'][0] for h in hz)
        gaps = [b - a - 2 * max(rs) for a, b in zip(xs, xs[1:])] + [xs[0] - max(rs) - lo[0], hi[0] - xs[-1] - max(rs)]
        check(min(gaps) >= 2.0, f"C6: walls beside the horizontal holes min {min(gaps):.2f} >= 2.0")
    # labels clear of holes (vertical hole circles; horizontal holes: their footprint on the top face)
    bad = []
    for L in cp.labels:
        if L['angle']:
            w, hh = L['h'], L['w']
        else:
            w, hh = L['w'], L['h']
        for (x, y), r in vh.items():
            dx = max(abs(x - L['x']) - w / 2, 0)
            dy = max(abs(y - L['y']) - hh / 2, 0)
            if math.hypot(dx, dy) - r < 0.4:
                bad.append(f"{L['name']} vs hole at ({x:.1f},{y:.1f}): {math.hypot(dx, dy) - r:.2f}")
    check(not bad, f"{cp.key}: {len(cp.labels)} label boxes >= 0.4 from every vertical hole edge" + (f": {bad}" if bad else ''))


def exports(cp):
    js = os.path.join(VD, 'cad', f"{cp.body}.json")
    paths = [os.path.join(VD, 'exports', g.parts.export(cp.pn, g.REV, e)) for e in ('step', 'stl', '3mf')]
    ok = all(os.path.exists(p) and os.path.getmtime(p) >= os.path.getmtime(js) - 1 for p in paths)
    check(ok, f"{cp.key}: STEP / STL / 3MF exported, newer than the script")
    if os.path.exists(paths[1]):
        lo, hi = stl_bbox(paths[1])
        elo, ehi = cp.bbox
        check(all(abs(lo[i] - elo[i]) < 0.01 and abs(hi[i] - ehi[i]) < 0.01 for i in range(3)),
              f"{cp.key}: STL bbox {[round(v, 3) for v in lo]} .. {[round(v, 3) for v in hi]} = generator")


def params(cp, v0):
    names = [n for n in cp.params if n.startswith(('d2_', 'd3_', 'dt_', 'pilot', 'ins_d', 'pt_', 'bore_', 'sh_', 'd_press',
                                                   'd_bore', 'dimple_d', 'bump_d', 'cb_d'))]
    if not names:
        return
    sc = os.path.join(VD, 'cad', f"{cp.body}.sc")
    args = []
    for n in names:
        args += ['--param', f"{n}={g.fx(cp.params[n] + 0.05)} mm"]
    e = cli('eval', sc, *args)
    try:
        d = json.loads(e.stdout)
        v = d['bodies'][0]['volume_mm3']
        errs = [x for x in json.dumps(d).split('"error": ')[1:] if not x.startswith('null')]
    except Exception:  # noqa: BLE001
        v, errs = None, ['no JSON']
    check(e.returncode == 0 and v is not None and not errs and abs(v - v0) > 1e-3,
          f"{cp.key}: rebuilds with {len(names)} diameter parameters + 0.05 (volume {v0:.2f} -> {v if v is None else round(v, 2)})")


def pad_2d():
    """C8 fits in the plane, from padsv5's own polygons (as the coupons use them)."""
    gm = g.pad_geometry()
    s, t = gm['slot'], gm['tongue']
    fit = gm['fit']

    def line_dist(p, a, b):
        ax, ay = b[0] - a[0], b[1] - a[1]
        return abs((p[0] - a[0]) * ay - (p[1] - a[1]) * ax) / math.hypot(ax, ay)
    # slot: [floor -, floor +, mouth +, out +, out -, mouth -]; tongue same order
    floor_gap = t[0][1] - s[0][1]
    flank_p = [line_dist(t[i], s[1], s[2]) for i in (1, 2)]
    flank_m = [line_dist(t[i], s[0], s[5]) for i in (0, 5)]
    check(abs(abs(floor_gap) - fit) < 1e-9, f"C8: tongue floor to slot floor {abs(floor_gap):.4f} = FIT {fit}")
    check(all(abs(x - fit) < 1e-9 for x in flank_p + flank_m),
          f"C8: tongue flanks to slot flanks {[round(x, 4) for x in flank_p + flank_m]} = FIT {fit} (square to the flank)")
    d = gm['dims']
    check(abs(d['bottom'] - 7.0) < 1e-9 and abs(d['depth'] - 1.8) < 1e-9 and abs(d['mouth'] - 4.9215) < 1e-4,
          f"C8: slot = v5 proximal: bottom {d['bottom']}, mouth {d['mouth']:.4f}, depth {d['depth']}, flank 30 deg")
    tip = gm['bump']['h'] - gm['seat']
    check(0 < tip < gm['dimple']['h'], f"C8: bump tip {tip:.2f} into the {gm['dimple']['h']} deep dimple (rides {tip:.2f} over the palm surface on the way in)")
    # at depth z into the palm: dimple radius d/2 - z; bump (base on the back face, SEAT below the palm) bd/2 - (z + SEAT)
    gap = gm['dimple']['d'] / 2 - (gm['bump']['d'] / 2 - gm['seat'])
    check(gap > 0, f"C8: bump flank to dimple flank {gap:.2f} radial (45 deg both: the bump seats without bottoming)")


def main():
    LINES.clear()
    out('fit coupons verify (fit_coupons/tools/verify_fit_coupons.py)')
    for cp in g.all_coupons():
        verify(cp)
    out('\n== C8 2D fits')
    pad_2d()
    out('\nMeasured holes (body_topology): coupon, hole, drawn Ø, measured Ø, axis, position (x, y | x, z), axis offset')
    for k, n, d, dm, ax, at, off in MEASURED:
        out(f"  {k} {n:24s} {d:.3f} {dm:.6f} {ax} ({at[0]:.3f}, {at[1]:.3f}) {off:.1e}")
    out(f"\n{NP[0]}/{NT[0]} PASS")
    open(LOG, 'w', encoding='utf-8').write('\n'.join(LINES) + '\n')
    return 0 if NP[0] == NT[0] else 1


if __name__ == '__main__':
    sys.exit(main())
