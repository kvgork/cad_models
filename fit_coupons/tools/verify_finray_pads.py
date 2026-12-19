"""Verify fit_coupons/v2_finray-pad-tests (GRIP-9030) from the generator's own data.

    python3 fit_coupons/tools/verify_finray_pads.py     # writes fit_coupons/v2_finray-pad-tests/cad/finray-pad-tests.verify.log

Per insert (all 25 in gen_finray_pads.DESIGNS; scratch script: GRIP-0234 as v1 builds it + the insert,
inspect.measure after every solid feature):
  features    section, every cell, every padsv5 feature (chevron ridge, pillar, dome), the move into the coupon frame,
              tongue, bump and every ID mark change the volume by their analytic amount
  final       volume and bbox = generator
  seat        insert moved into the slot (back face SEAT 0.1 under the palm): no interference, min distance >= FIT 0.1
              (inspect.clearance, exact) -- tongue 0.1 per face, bump in the dimple
  path        insert slid out along +X in steps to fully out (18.0): every overlap with the block is the snap bump
              riding over the palm (volume <= the bump cap above the palm, overlap box inside the bump's footprint,
              z <= the 0.35 ride height); nothing else touches on the way in (P4b, no bump: nothing at all)
  2D          walls (cell to cell / to the outside, padsv5 feature sizes) >= 0.84 (2 lines); tongue to slot = FIT on
              the floor and all four flanks (frozen v1 polygons; padsv5's tongue_poly on the C8 rectangle gives the same);
              tongue neck and bump base inside the solid back; ID marks inside the solid -Y end face; which cell the bump
              sits over
  pillow      PW1 ... PW3: grip face depth at the centre = the insert depth, at the box corners lower by >= the crown;
              the grip face (z < 0.5) lies inside the centre half, and the -Y end face stays flat over the ID marks
  matrix      FR2 ... FR9 each differ from FR1 in exactly one variable (walls = flanks + ribs together); ID numbers
  exports     STEP / STL / 3MF exist and are newer than the script; STL bbox and volume = generator; prism designs: STL
              section 0.4 inside the -X end = the generator's section area (+ tongue); no layer islands on the print
              face (tools/islands.py, in the print_orient.json direction)
Assembly (the saved .sc): 27 bodies; each insert volume = generator and placed where the layout says; both GRIP-0234
copies have the v1 .sc volume and bbox; the v2 GRIP-0234 exports are byte-identical to v1; print_orient.json has every
PN; a rebuild with ins_len -0.2 and bump_d +0.05 runs without errors and changes the volume.
"""
import hashlib
import json
import math
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_finray_pads as g  # noqa: E402

ROOT = g.ROOT
VD = os.path.join(ROOT, g.VDIR)
LOG = os.path.join(VD, 'cad', 'finray-pad-tests.verify.log')
SCRATCH = os.environ.get('FRP_SCRATCH', os.path.join(tempfile.gettempdir(), 'finray_pads_scratch'))
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=6G', '-p', 'MemoryHigh=4.8G', '-p', 'MemorySwapMax=0', '--']
if os.environ.get('FRP_NOCAP'):
    CAP = []
ASSY_JS = os.path.join(VD, 'cad', g.parts.fname(g.ASSY) + '.json')
ASSY_SC = os.path.join(VD, 'cad', g.parts.fname(g.ASSY) + '.sc')
PATH_S = [0.25 * k for k in range(1, 13)] + [float(k) for k in range(4, 19)]   # slide-out offsets along +X
SECT_X = -8.5

LINES, NP, NT = [], [0], [0]
TABLE = []      # README rows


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


def read_stl(path):
    data = open(path, 'rb').read()
    n = struct.unpack('<I', data[80:84])[0]
    rec = np.frombuffer(data[84:84 + 50 * n], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    return rec['v'].astype(float)


def stl_section_area(T, x0):
    """Area of the STL's section at x = x0 (signed sum over the cut segments, oriented by the triangle normals)."""
    tot = 0.0
    for tri in T:
        d = tri[:, 0] - x0
        if (d > 0).all() or (d < 0).all():
            continue
        pts = []
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]
            da, db = a[0] - x0, b[0] - x0
            if (da < 0) != (db < 0):
                t = da / (da - db)
                pts.append(a + t * (b - a))
        if len(pts) != 2:
            continue
        n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
        p, q = pts[0][1:], pts[1][1:]
        dd = q - p
        if n[1] * dd[1] - n[2] * dd[0] < 0:      # outward normal must be right of the segment (material on the left)
            p, q = q, p
        tot += 0.5 * (p[0] * q[1] - p[1] * q[0])
    return tot


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    L2 = ax * ax + ay * ay
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L2)) if L2 else 0.0
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def poly_dist(A, B):
    """Min distance between two disjoint polygon outlines (vertex to edge both ways: exact for straight edges)."""
    m = 1e9
    for P, Q in ((A, B), (B, A)):
        for p in P:
            for a, b in zip(Q, Q[1:] + Q[:1]):
                m = min(m, seg_dist(p, a, b))
    return m


def line_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    return abs((p[0] - a[0]) * ay - (p[1] - a[1]) * ax) / math.hypot(ax, ay)


def inpoly(p, poly):
    c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


# ----------------------------------------------------------------------------- per insert
def insert_script(v):
    B, BLK = 'INS', g.body(g.SLOT_PN, 'A')
    cmds = g.block_params() + g.shared_params() + g.block_cmds('A')
    for c in g.insert_build(v, B).c:
        cmds.append(c)
        if c['command'] in ('solid.box', 'solid.extrude', 'solid.cone', 'solid.revolve', 'solid.move'):
            cmds.append({"command": "inspect.measure", "params": {"bodies": [B]}})
    D = v['depth']
    cmds.append({"command": "solid.move", "params": {"bodies": [B], "translate": [0, 0, -g.fx(D + g.SEAT)], "name": "Seat"}})
    cmds.append({"command": "inspect.clearance", "params": {"pairs": [[B, BLK]], "clearance": 0.5}})
    cmds.append({"command": "inspect.interference", "params": {"bodies": [B], "against": [BLK]}})
    names = []
    for i, s in enumerate(PATH_S):
        nm = f'P{i}'
        names.append(nm)
        cmds.append({"command": "solid.move", "params": {"bodies": [B], "copy": True, "translate": [s, 0, 0],
                                                          "body_name": nm, "name": f"Path{i}"}})
    cmds.append({"command": "inspect.interference", "params": {"bodies": names, "against": [BLK]}})
    return cmds, B, BLK, names


def bump_cap():
    """Bump material above the palm when the insert is seated (the snap ride): frustum from the palm up to the tip."""
    b = g.C8['bump']
    ride = b['h'] - g.SEAT                                # 0.35
    r_tip = b['d'] / 2 - b['h']
    return g.frustum(2 * (r_tip + ride), 2 * r_tip, ride), ride


def verify_insert(v):
    out(f"\n== {v['id']} {v['pn']} ({v['what']})")
    os.makedirs(SCRATCH, exist_ok=True)
    cmds, B, BLK, names = insert_script(v)
    vs = os.path.join(SCRATCH, f"{v['id']}.verify.json")
    rf = vs + '.results.json'
    json.dump(cmds, open(vs, 'w'), indent=0)
    r = cli('run', vs, '--results', '--json-out', rf)
    if not check(r.returncode == 0, f"{v['id']}: verify build runs ({r.stderr.strip()[-200:]})"):
        return None
    R = json.load(open(rf))
    meas = [x for x in R if isinstance(x, dict) and isinstance(x.get('bodies'), list) and x['bodies'] and isinstance(x['bodies'][0], dict)
            and 'volume_mm3' in x['bodies'][0]]
    E = g.expected(v)
    check(len(meas) == len(E['steps']), f"{v['id']}: {len(meas)} measures for {len(E['steps'])} features")
    vols = [m['bodies'][0]['volume_mm3'] for m in meas]
    bad, prev = [], None
    for (name, kind, dv), vol in zip(E['steps'], vols):
        if prev is None:
            d = vol
        else:
            d = prev - vol if kind == 'cut' else vol - prev
        if abs(d - dv) > 2e-3 + 1e-6 * vol:
            bad.append(f"{name} {d:.4f} vs {dv:.4f}")
        prev = vol
    kinds = {}
    for name, kind, dv in E['steps']:
        kinds[kind] = kinds.get(kind, 0) + 1
    check(not bad, f"{v['id']}: {len(E['steps'])} solid steps ({', '.join(f'{n} {k}' for k, n in kinds.items())}) each change the volume by the analytic amount" + (f": {bad}" if bad else ''))
    fin = meas[-1]['bodies'][0]
    check(abs(fin['volume_mm3'] - E['volume']) < 1e-2, f"{v['id']}: volume {fin['volume_mm3']:.3f} = generator {E['volume']:.3f}")
    lo, hi = E['bbox']
    bb = fin['bbox']
    check(all(abs(bb['min'][i] - lo[i]) < 1e-3 and abs(bb['max'][i] - hi[i]) < 1e-3 for i in range(3)),
          f"{v['id']}: bbox {[round(x, 3) for x in bb['min']]} .. {[round(x, 3) for x in bb['max']]} = generator")
    # seat
    cl = next(x for x in R if isinstance(x, dict) and 'near' in x)
    near = [n for n in cl['near'] if {n['a'], n['b']} == {B, BLK}]
    dmin = min((n['distance_mm'] for n in near), default=None)
    check(not cl['overlaps'] and not cl['unchecked'] and dmin is not None and dmin >= g.FIT - 1e-5,
          f"{v['id']}: seated in GRIP-0234: no overlap, 0 unchecked, min distance {dmin if dmin is None else round(dmin, 5)} >= FIT {g.FIT} (exact clearance)")
    inter = [x for x in R if isinstance(x, dict) and 'interferences' in x]
    check(len(inter) == 2 and inter[0]['count'] == 0 and not inter[0]['unchecked'],
          f"{v['id']}: seated: interference count {inter[0]['count'] if inter else '?'} (0), unchecked {len(inter[0]['unchecked']) if inter else '?'}")
    # path
    P = inter[1]
    cap, ride = bump_cap()
    b = g.C8['bump']
    rb = b['d'] / 2 + b['sink']                            # bump base radius (inside the flank)
    bad, peak = [], (0.0, None)
    by = {x['b'] if x['a'] == BLK else x['a']: x for x in P['interferences']}
    for nm, s in zip(names, PATH_S):
        x = by.get(nm)
        if x is None:
            continue
        bx = x['bbox']
        ok = (x['volume_mm3'] <= cap + 1e-4 and bx['min'][0] >= b['x'] + s - rb - 1e-6 and bx['max'][0] <= b['x'] + s + rb + 1e-6
              and bx['min'][1] >= b['y'] - rb - 1e-6 and bx['max'][1] <= b['y'] + rb + 1e-6 and bx['min'][2] >= -1e-6
              and bx['max'][2] <= ride + 1e-6)
        if not ok:
            bad.append(f"s {s}: {x['volume_mm3']:.4f} {bx}")
        if x['volume_mm3'] > peak[0]:
            peak = (x['volume_mm3'], s)
    if not v['bump']:
        check(P['checked'] == len(names) and not P['unchecked'] and not P['truncated'] and not by,
              f"{v['id']}: slide-in path, {len(names)} steps s 0.25 .. 18, no bump: nothing overlaps the block ({len(by)} steps)")
        return dict(volume=fin['volume_mm3'], dmin=dmin, peak=(0.0, None))
    check(P['checked'] == len(names) and not P['unchecked'] and not P['truncated'] and not bad and peak[1] is not None,
          f"{v['id']}: slide-in path, {len(names)} steps s 0.25 .. 18: only the snap bump overlaps the block "
          f"(peak {peak[0]:.3f} mm3 at s {peak[1]}, <= bump cap {cap:.3f} above the palm, ride {ride:.2f}), {len(by)} steps with the bump on the palm" + (f": {bad[:3]}" if bad else ''))
    return dict(volume=fin['volume_mm3'], dmin=dmin, peak=peak)


def section_of(v):
    """(outline, cells, back solid z from, note) in the coupon (y, z) frame for any design."""
    if v['kind'] == 'fr':
        S = g.section(v)
        return S['rect'], S['cells'], v['depth'] - max(p[1] for c in S['cells'] for p in c)
    if v['kind'] == 'round':
        S = g.round_section(v)
        D = v['depth']
        return [(g.C8['y0'], 0.0), (g.C8['y1'], 0.0), (g.C8['y1'], D), (g.C8['y0'], D)], S['cells'], \
            D - max(p[1] for c in S['cells'] for p in c)
    r = g.pad_design(v)
    ol = [g.f2c(x, z, v['depth']) for x, z in g.clean(r['outline'])]
    cells = [[g.f2c(x, z, v['depth']) for x, z in g.clean(c)] for c in r['cells']]
    D = v['depth']
    back = D - max((p[1] for c in cells for p in c), default=min(p[1] for p in ol))
    return ol, cells, back


def feature_sizes(v):
    """padsv5 feature sizes that must be >= 2 lines (TPU)."""
    pd = g.pd
    if v['kind'] != 'pad':
        return {}
    k = v['key']
    if k == 'chevron':
        return {'ridge width': pd.CHEV['w']}
    if k == 'pillars':
        return {'pillar tip d': pd.PIL['d1'], 'pillar base d': pd.PIL['d0']}
    if k == 'domes':
        return {'dome wall': pd.DOME['wall']}
    if k == 'lattice-sheet':
        return {'sheet wall': pd.LAT_B['wall'], 'back skin': pd.LAT_B['back'], 'front skin': pd.LAT_B['front']}
    if k == 'finray':
        return {'flank': pd.FR['flank'], 'rib': pd.FR['rib'], 'end wall': pd.FR['end_wall']}
    return {}


def verify_2d(v):
    ol, cells, back = section_of(v)
    D = v['depth']
    y0 = g.C8['y0']
    to_out = min((poly_dist(c, ol) for c in cells), default=None)
    between = min((poly_dist(a, b) for i, a in enumerate(cells) for b in cells[i + 1:]), default=None)
    fs = feature_sizes(v)
    ws = [x for x in (to_out, between) if x is not None] + list(fs.values())
    if v['kind'] == 'fr':
        ws += [v['flank'], v['rib'], g.END_WALL]
    check(all(w >= g.WALL_MIN - 1e-3 for w in ws) and (v['kind'] != 'fr' or (to_out >= min(v['flank'], g.END_WALL) - 1e-3 and between >= v['rib'] - 1e-3)),
          f"{v['id']}: walls >= {g.WALL_MIN}: {len(cells)} cells, cell to outside {'-' if to_out is None else f'{to_out:.3f}'}, "
          f"cell to cell {'-' if between is None else f'{between:.3f}'}" + (f", {', '.join(f'{k} {x}' for k, x in fs.items())}" if fs else '')
          + (f", flank {v['flank']} rib {v['rib']} end {g.END_WALL}" if v['kind'] == 'fr' else ''))
    s, t = g.slot_in_insert(v), g.tongue(v)
    floor = abs(t[0][1] - s[0][1])
    flanks = [line_dist(t[i], s[1], s[2]) for i in (1, 2)] + [line_dist(t[i], s[0], s[5]) for i in (0, 5)]
    check(abs(floor - g.FIT) < 1e-3 and all(abs(x - g.FIT) < 1e-3 for x in flanks),
          f"{v['id']}: tongue to slot floor {floor:.4f}, flanks {[round(x, 4) for x in flanks]} = FIT {g.FIT}")
    if v['kind'] == 'pad':
        r = g.pad_design(v)
        tf = [g.f2c(x, z, v['depth']) for x, z in r['tongue_f']]
        same = all(any(abs(a[0] - b[0]) < 1e-3 and abs(a[1] - b[1]) < 1e-3 for b in t) for a in tf) and len(tf) == len(t)
        check(same, f"{v['id']}: padsv5 tongue_poly on the C8 rectangle = the frozen v1 tongue (coupon frame)")
    if v['kind'] == 'pad' and v['key'] in g.pp.PILLOWS:
        r = g.pad_design(v)
        crown = g.pp.crown_of(r['crown'], 'proximal')

        def zfront(y):
            zs = [a[1] + (y - a[0]) / (b[0] - a[0]) * (b[1] - a[1]) for a, b in zip(ol, ol[1:] + ol[:1])
                  if (a[0] - y) * (b[0] - y) <= 0 and a[0] != b[0]]
            return min(zs)
        yc = (g.C8['y0'] + g.C8['y1']) / 2
        zc_, zlo, zhi = zfront(yc), zfront(g.C8['y0'] + 1e-4), zfront(g.C8['y1'] - 1e-4)
        touch = [q[0] for q in ol if q[1] < 0.5]
        span = (min(touch), max(touch))
        hw = (g.C8['y1'] - g.C8['y0']) / 2 * math.sqrt(0.5 / crown)      # parabola: drop 0.5 at this distance from the centre
        check(abs(zc_) < 1e-3 and min(zlo, zhi) >= crown - 1e-3 and yc - hw - 0.05 <= span[0] and span[1] <= yc + hw + 0.05,
              f"{v['id']}: pillow, crown {crown} corners R {r['r_end']}: grip face at the centre z {zc_:.3f} (depth {D}), at the ends "
              f"z {zlo:.2f} / {zhi:.2f} (>= crown {crown}); a 0.5 indentation touches y {span[0]:.2f} .. {span[1]:.2f} (parabola: +-{hw:.2f} about {yc})")
    neck = min(p[1] for p in t)
    bump_base = D - g.C8['bump']['sink']
    check(neck >= D - back - 1e-9 and (not v['bump'] or bump_base >= D - back - 1e-9),
          f"{v['id']}: tongue neck (z {neck:.2f})" + (f" and bump base (z {bump_base:.2f})" if v['bump'] else '') +
          f" inside the solid back (z >= {D - back:.2f}, back skin {back:.2f})")
    # ID marks: inside the solid -Y end face
    z0, z1 = g.face_z(v)
    zc = (z0 + z1) / 2
    rdot = g.MARK['d'] / 2 + g.MARK['sink']
    first = min((min(p[0] for p in c) for c in cells), default=y0 + D)
    mk = g.marks(v)
    x0, x1 = g.xrange_(v)
    half = [rdot if k == 'dot' else g.bar_len(v) / 2 for k, _ in mk]
    xs = [x for _, x in mk]
    ok = (first >= y0 + g.MARK['sink'] + 1e-6 and all(zc - h >= z0 - 1e-6 and zc + h <= z1 + 1e-6 for h in half)
          and min(xs) - rdot >= x0 and max(xs) + rdot <= x1 and g.bar_len(v) >= 1.0)
    nb = sum(k == 'bar' for k, _ in mk)
    check(ok and nb * 5 + len(mk) - nb == v['num'],
          f"{v['id']}: ID {v['num']} = {nb} bar(s) + {len(mk) - nb} dot(s) on the solid -Y end face (z {z0:.2f} .. {z1:.2f}, "
          f"bar {g.bar_len(v)} long, x {min(xs) - rdot:.2f} .. {max(xs) + rdot:.2f}; cells from y {first:.2f})")
    k, span = None, None
    if v['bump']:
        by = g.C8['bump']['y']
        zs = D - back - 0.05
        k = next((i for i, c in enumerate(cells) if g_inpoly((by, zs), c)), None)
        if k is not None:
            xs_ = []
            c = cells[k]
            for a, b in zip(c, c[1:] + c[:1]):
                if (a[1] - zs) * (b[1] - zs) <= 0 and a[1] != b[1]:
                    xs_.append(a[0] + (zs - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
            span = (min(xs_), max(xs_))
        check(True, f"{v['id']}: snap bump (y {by}) on the back skin {back:.2f} " +
              (f"over cell {k} (cell y {span[0]:.2f} .. {span[1]:.2f})" if k is not None else "over solid material (no cell under it)"))
    return dict(to_out=to_out, between=between, bump_cell=k, bump_span=span, back=back, ol=ol, cells=cells)


g_inpoly = inpoly


def verify_matrix():
    base = g.VARIANTS[0]
    keys = ['depth', 'ribs', 'lean', 'walls']
    val = lambda v, k: (v['flank'], v['rib']) if k == 'walls' else v[k]   # noqa: E731
    bad = []
    for v in g.VARIANTS[1:]:
        diff = [k for k in keys if val(v, k) != val(base, k)]
        if len(diff) != 1:
            bad.append((v['id'], diff))
    check(not bad and base['change'] == {}, f"matrix: FR2 ... FR{len(g.VARIANTS)} each differ from FR1 in exactly one of {keys}" + (f": {bad}" if bad else ''))
    nums = [v['num'] for v in g.DESIGNS]
    dup = sorted({n for n in nums if nums.count(n) > 1})
    pair = sorted(v['id'] for v in g.DESIGNS if v['num'] in dup)
    check(sorted(set(nums)) == list(range(1, len(g.DESIGNS))) and nums == sorted(nums) and dup == [10] and pair == ['P4a', 'P4b'],
          f"matrix: ID numbers 1 ... {len(g.DESIGNS) - 1} in table order, only the two P4 halves share one (10)")
    slim = [v for v in g.DESIGNS if v['num'] >= 19]
    check(all(v['depth'] == 4.5 for v in g.DESIGNS if v['kind'] != 'fr' and v['num'] < 19)
          and all(v['depth'] in (6.5, 7.5) for v in slim),
          "matrix: every v5 pad design and rounded insert (IDs 9 ... 18) has the P1 depth 4.5; the slim-finger inserts (IDs 19 ... "
          f"{len(g.DESIGNS) - 1}) have the slim depths: " + ', '.join(f"{v['id']} {v['depth']}" for v in slim))


def stl_volume(T):
    return float(np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6)


def verify_exports(v, r2):
    js_t = os.path.getmtime(ASSY_JS)
    paths = [os.path.join(VD, 'exports', g.parts.export(v['pn'], g.REV, e)) for e in ('step', 'stl', '3mf')]
    check(all(os.path.exists(p) and os.path.getmtime(p) >= js_t - 1 for p in paths), f"{v['id']}: STEP / STL / 3MF exported, newer than the script")
    T = read_stl(paths[1])
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    E = g.expected(v)
    elo, ehi = E['bbox']
    check(all(abs(lo[i] - elo[i]) < 0.01 and abs(hi[i] - ehi[i]) < 0.01 for i in range(3)),
          f"{v['id']}: STL bbox {[round(x, 3) for x in lo]} .. {[round(x, 3) for x in hi]} = generator")
    sv = stl_volume(T)
    check(abs(sv / E['volume'] - 1) < 0.003, f"{v['id']}: STL volume {sv:.2f} = generator {E['volume']:.2f} ({sv / E['volume'] - 1:+.3%}, tessellation < 0.3 %)")
    if v['kind'] != 'pad' or v['key'] in ('finray', 'lattice-slicer', 'lattice-sheet') or v['key'] in g.pp.PILLOWS:
        x0 = g.xrange_(v)[0] + 0.4
        want = g.area(r2['ol']) - sum(g.area(c) for c in r2['cells']) + g.area(g.clip_above(g.tongue(v), v['depth']))
        got = stl_section_area(T, x0)
        check(abs(got - want) < 5e-3 + 2e-4 * want, f"{v['id']}: STL section at x {x0:.1f}: area {got:.3f} = generator section + tongue {want:.3f} mm2")
    d = ['-1', '0', '0'] if v['orient'] == 'x' else ['0', '0', '-1']
    r = subprocess.run([sys.executable, 'tools/islands.py', paths[1], *d], capture_output=True, text=True, cwd=ROOT)
    isl = [l for l in r.stdout.splitlines() if l.startswith('island')]
    face = '-X end face' if v['orient'] == 'x' else 'grip face down'
    check(r.returncode == 0 and not isl, f"{v['id']}: no layer islands printed {face} (tools/islands.py)" + (f": {isl[:3]}" if isl else ''))


def verify_assembly(per):
    out('\n== assembly GRIP-9030 (saved .sc)')
    e = cli('eval', ASSY_SC)
    try:
        d = json.loads(e.stdout)
    except Exception:  # noqa: BLE001
        check(False, 'assembly .sc evals')
        return
    bodies = {b['name']: b for b in d['bodies']}
    check(len(bodies) == 2 + len(g.DESIGNS), f"assembly: {len(bodies)} bodies (2 slot blocks + {len(g.DESIGNS)} inserts)")
    errs = [t for t in d.get('timeline', []) if t.get('error')]
    check(not errs, f"assembly: timeline without errors ({len(d.get('timeline', []))} features)")
    pos, seat = g.layout()
    bad = []
    for v in g.DESIGNS:
        nm = g.body(v['pn'], v['id'])
        b = bodies.get(nm)
        E = g.expected(v)
        t = pos[v['id']]
        if b is None:
            bad.append(f"{nm} missing")
            continue
        lo = [E['bbox'][0][i] + t[i] for i in range(3)]
        hi = [E['bbox'][1][i] + t[i] for i in range(3)]
        if abs(b['volume_mm3'] - E['volume']) > 1e-2 or any(abs(b['bbox']['min'][i] - lo[i]) > 1e-3 or abs(b['bbox']['max'][i] - hi[i]) > 1e-3 for i in range(3)):
            bad.append(f"{nm} vol {b['volume_mm3']:.3f} bbox {b['bbox']}")
    check(not bad, f"assembly: {len(g.DESIGNS)} inserts with the generator volume, placed as the layout (FR1 seated in block A, FR2 in block B, {len(g.DESIGNS) - 2} parked)" + (f": {bad}" if bad else ''))
    v1 = cli('eval', os.path.join(ROOT, g.V1, 'cad', g.parts.fname(g.SLOT_PN) + '.sc'))
    vb = json.loads(v1.stdout)['bodies'][0]
    bad = []
    for inst, t in (('A', pos['A']), ('B', pos['B'])):
        b = bodies.get(g.body(g.SLOT_PN, inst))
        if b is None or abs(b['volume_mm3'] - vb['volume_mm3']) > 1e-4 or any(
                abs(b['bbox']['min'][i] - vb['bbox']['min'][i] - t[i]) > 1e-4 or abs(b['bbox']['max'][i] - vb['bbox']['max'][i] - t[i]) > 1e-4 for i in range(3)):
            bad.append(inst)
    check(not bad, f"assembly: both GRIP-0234 copies = the v1 part (volume {vb['volume_mm3']:.4f}, bbox, offset by their placement)" + (f": {bad}" if bad else ''))
    same = []
    for ext in ('step', 'stl', '3mf'):
        f = g.parts.export(g.SLOT_PN, g.REV, ext)
        a = open(os.path.join(ROOT, g.V1, 'exports', f), 'rb').read()
        b = open(os.path.join(VD, 'exports', f), 'rb').read()
        same.append(hashlib.sha256(a).hexdigest() == hashlib.sha256(b).hexdigest())
    check(all(same), f"GRIP-0234 exports in v2 byte-identical to v1 (sha256, STEP / STL / 3MF): {same}")
    po = json.load(open(os.path.join(VD, 'print_orient.json')))
    want = {v['pn']: ([-1, 0, 0] if v['orient'] == 'x' else [0, 0, -1]) for v in g.DESIGNS}
    want[g.SLOT_PN] = [0, 0, -1]
    check(all(po.get(k) == w for k, w in want.items()), f"print_orient.json: every insert as the generator says (P2a grip face down, the rest -X end face), GRIP-0234 palm face down (as v1)")
    check(os.path.exists(os.path.join(VD, 'fasteners.json')), 'fasteners.json exists')
    import glob
    import zipfile
    tp = glob.glob(os.path.join(VD, 'exports', 'plates', '*-tpu-90a_*.3mf'))
    miss = ['no TPU plate'] if len(tp) != 1 else []
    if tp:
        cfg = zipfile.ZipFile(tp[0]).read('Metadata/model_settings.config').decode()
        for v in g.DESIGNS:
            nm = g.parts.export(v['pn'], g.REV, 'stl')[:-4]
            j = cfg.find(f'value="{nm}#1"')
            if j < 0:
                miss.append(f'{v["id"]} not on the plate')
                continue
            obj = cfg[cfg.rindex('<object id=', 0, j):cfg.index('</object>', j)]
            miss += [f'{v["id"]} {k}' for k, x in g.slicer_keys(v).items() if f'key="{k}" value="{x}"' not in obj]
    check(not miss, f"TPU plate: all {len(g.DESIGNS)} inserts on it, P2a with the lattice A per-object settings, the rest 100 % infill (plate_settings_finray.py)" + (f": {miss[:4]}" if miss else ''))
    # parameter range: the scripted parameters rebuild
    v0 = d['total']['volume_mm3']
    e2 = cli('eval', ASSY_SC, '--param', 'ins_len=17.6 mm', '--param', 'bump_d=1.85 mm')
    try:
        d2 = json.loads(e2.stdout)
        v2 = d2['total']['volume_mm3']
        errs = [t for t in d2.get('timeline', []) if t.get('error')]
    except Exception:  # noqa: BLE001
        v2, errs = None, ['no JSON']
    check(e2.returncode == 0 and v2 is not None and not errs and v2 < v0 - 10,
          f"assembly: rebuilds with ins_len 17.6 and bump_d 1.85 (volume {v0:.1f} -> {v2 if v2 is None else round(v2, 1)}, no timeline errors)")


def main():
    LINES.clear()
    out('fin-ray pad tests verify (fit_coupons/tools/verify_finray_pads.py)')
    out(f"C8 frozen from {g.V1}: footprint {g.C8['L']} x {g.C8['y1'] - g.C8['y0']} (y {g.C8['y0']} .. {g.C8['y1']}), "
        f"bump {g.C8['bump']}, dimple {g.C8['dimple']}, SEAT {g.SEAT}, FIT {g.FIT}")
    verify_matrix()
    res = {}
    for v in g.DESIGNS:
        r3 = verify_insert(v)
        r2 = verify_2d(v)
        verify_exports(v, r2)
        res[v['id']] = (r3, r2)
    verify_assembly(res)
    out('\nSummary: ID, PN, ID number, depth, cells, volume (mm3), TPU 90A g (1.21), min wall measured (cells), back skin, '
        'seat gap, bump cell, peak bump overlap on the way in')
    for v in g.DESIGNS:
        r3, r2 = res[v['id']]
        E = g.expected(v)
        w = [x for x in (r2['to_out'], r2['between']) if x is not None]
        out(f"  {v['id']} {v['pn']} {v['num']} {v['depth']} {len(r2['cells'])} {E['volume']:.1f} {E['volume'] * 1.21 / 1000:.2f} "
            f"{min(w) if w else float('nan'):.3f} {r2['back']:.2f} {r3['dmin'] if r3 else float('nan'):.4f} {r2['bump_cell']} "
            f"{r3['peak'][0] if r3 else 0:.3f}")
    out(f"\n{NP[0]}/{NT[0]} PASS")
    open(LOG, 'w', encoding='utf-8').write('\n'.join(LINES) + '\n')
    return 0 if NP[0] == NT[0] else 1


if __name__ == '__main__':
    sys.exit(main())
