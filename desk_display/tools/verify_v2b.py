"""Verify the desk display v2b bezel fit kit (DESK-9003, fit bezels DESK-0009 .. DESK-0012).

    python3 desk_display/tools/verify_v2b.py [--no-islands]

Checks: timeline, 4 bodies, bbox = DESK-0004's, each bezel = DESK-0004 apart from ribs + label (reference builds in
scratch: no label, no ribs), rib tip radius 19.255 - crush and bore Ø39.01 from body_topology (MCP), rib volume per
rib vs an analytic integral, lens probe interference / gap per crush, label cuts material and keeps the wall, exports
present and = the bodies, islands per STL (front face down).  Writes desk_display/v2b_bezel-fit/cad/DESK-9003.verify.log
ending "N/N PASS".  Run under a memory cap (systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 -- python3 -u ...).
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import parts  # noqa: E402
import plates  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2b as F  # noqa: E402

V = G.V
SC = os.path.join(ROOT, F.VDIR, 'cad', f"{parts.fname(F.ASSY)}.sc")
SC_V2 = os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.sc")
LOG = os.path.join(ROOT, F.VDIR, 'cad', 'DESK-9003.verify.log')
ISL_CACHE = os.path.join(ROOT, '.agent-state', '20261225-desk-v2b')
TMP = os.environ.get('DESK_TMP') or tempfile.mkdtemp(prefix='desk_verify2b_')
os.makedirs(TMP, exist_ok=True)
REF_STL = os.path.join(ROOT, G.VDIR, 'exports', parts.export(G.BEZEL, G.REV, 'stl'))
results = []


def check(name, ok, detail):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def info(name, detail):
    results.append((name, None, detail))
    print(f"INFO  {name}: {detail}", flush=True)


def sha(p, n=16):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:n]


def cli(args):
    r = subprocess.run(['solidcraft-cli'] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"solidcraft-cli {args[:2]} failed: {r.stderr[-2000:]}")
    return r.stdout


def evaluate(sc):
    return json.loads(cli(['eval', sc]))


def run_check(cmds, tag, sc=None):
    path, out = os.path.join(TMP, f'{tag}.json'), os.path.join(TMP, f'{tag}_out.json')
    json.dump(cmds, open(path, 'w'))
    cli(['run', path, '--in', sc or SC, '--results', '--json-out', out])
    return json.load(open(out))


def ref_build(tag, label=True, ribs=True, pocket=True):
    """the kit script without labels / ribs / tab pocket, exports stripped, built in scratch -> {body: volume}"""
    keep_lbl, keep_ribs, keep_pk = F.side_label, list(G.RIBS), F.cut_tab_pocket
    try:
        if not label:
            F.side_label = lambda *a, **k: None
        if not ribs:
            G.RIBS[:] = []
        if not pocket:
            F.cut_tab_pocket = lambda *a, **k: None
        cmds = script_cmds()
    finally:
        F.side_label, F.cut_tab_pocket = keep_lbl, keep_pk
        G.RIBS[:] = keep_ribs
    cmds = [c for c in cmds if not c['command'].startswith('file.export')]
    js, sc = os.path.join(TMP, f'ref_{tag}.json'), os.path.join(TMP, f'ref_{tag}.sc')
    json.dump(cmds, open(js, 'w'))
    cli(['run', js, '--save', sc])
    return {b['name']: b['volume_mm3'] for b in evaluate(sc)['bodies']}


def script_cmds():
    """F.build()'s command list without writing the repo script (writes to scratch, then reads it back)"""
    real_root = F.ROOT
    try:
        F.ROOT = TMP
        p = F.build()
    finally:
        F.ROOT = real_root
    return json.load(open(p))


def rib_vol_expected(crush):
    """material one rib adds inside the bore: rib circle (r 0.5, axis at R_ax) inside the bore circle, over the rib
    length, plus the cone lead (d 0.2 -> 1.0 over rib_lead) on the same axis; numeric over 400 slices"""
    _, r_ax = F.rib_radii(crush)

    def seg(r):
        return circ_overlap(G.R_BORE, r, r_ax)
    L = -V['lip_t'] - G.RIB_Z1          # the rib starts at RIB_Z0 inside the lip; only its part behind the lip adds
    n = 400
    lead = sum(seg((0.2 + (V['rib_d'] - 0.2) * (i + 0.5) / n) / 2) for i in range(n)) * V['rib_lead'] / n
    return seg(V['rib_d'] / 2) * L + lead


def circ_overlap(R, r, d):
    if d >= R + r:
        return 0.0
    if d <= abs(R - r):
        return math.pi * min(R, r) ** 2
    a1 = math.acos((d * d + R * R - r * r) / (2 * d * R))
    a2 = math.acos((d * d + r * r - R * R) / (2 * d * r))
    return R * R * (a1 - math.sin(2 * a1) / 2) + r * r * (a2 - math.sin(2 * a2) / 2)


def topology(sc, bodies):
    sys.path.insert(0, TMP)
    p = subprocess.Popen(['solidcraft-cli', 'mcp', '--headless', '--structured', '--in', sc],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    n = [0]

    def rpc(method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            n[0] += 1
            msg["id"] = n[0]
        p.stdin.write(json.dumps(msg) + "\n")
        p.stdin.flush()
        if notify:
            return None
        while True:
            line = p.stdout.readline()
            if not line:
                raise SystemExit('mcp session closed')
            r = json.loads(line)
            if r.get('id') == n[0]:
                return r
    rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "verify_v2b", "version": "1"}})
    rpc("notifications/initialized", {}, notify=True)
    out = {}
    for b in bodies:
        r = rpc("tools/call", {"name": "body_topology", "arguments": {"body": b}})['result']
        out[b] = r['structuredContent']['result'] if 'structuredContent' in r else json.loads(r['content'][0]['text'])
    p.stdin.close()
    p.wait(timeout=60)
    return out


def inside(poly, p, tol=0.0):
    """point in convex CCW polygon (tol < 0 allows that much outside)"""
    for a, b in zip(poly, poly[1:] + poly[:1]):
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if cr / math.hypot(b[0] - a[0], b[1] - a[1]) < tol:
            return False
    return True


def seg_dist(poly, p):
    best = 1e9
    for a, b in zip(poly, poly[1:] + poly[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1)))
        best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy))
    return best


def sample(a, b, step):
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]


def stl_bbox(path):
    T = plates.read_stl(path).reshape(-1, 3)
    return T.min(0), T.max(0)


def stl_volume(path):
    T = plates.read_stl(path).astype(float)
    return float(abs(sum((a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) +
                          a[2] * (b[0] * c[1] - b[1] * c[0])) for a, b, c in T) / 6.0))


def main(argv):
    ev = evaluate(SC)
    names = [b['name'] for b in ev['bodies']]
    mb = {b['name']: b for b in ev['bodies']}
    tl = ev['timeline']
    warn = [t['name'] for t in tl if t.get('warning')]
    check('timeline', tl and all(not t.get('error') for t in tl) and not warn,
          f"{len(tl)} features, no errors, no feature warnings {warn}")
    bez = [parts.fname(pn) for pn, *_ in F.VARIANTS]
    check('bodies', sorted(names) == sorted(bez) and len(names) == 4, f"{len(names)} bodies {names}")

    # ---- envelope = DESK-0004 (its puck-frame export)
    rmin, rmax = stl_bbox(REF_STL)
    rsz = rmax - rmin
    for i, (pn, crush, text, pre) in enumerate(F.VARIANTS):
        b = mb[parts.fname(pn)]
        sz = [b['bbox']['max'][k] - b['bbox']['min'][k] for k in range(3)]
        cx = (b['bbox']['max'][0] + b['bbox']['min'][0]) / 2
        check(f'envelope {pn}', b['closed'] and all(abs(sz[k] - rsz[k]) < 0.01 for k in range(3))
              and abs(cx - F.layout_x(i)) < 1e-3,
              f"closed, bbox {sz[0]:.3f} x {sz[1]:.3f} x {sz[2]:.3f} = DESK-0004 X1 export {rsz[0]:.3f} x {rsz[1]:.3f} x "
              f"{rsz[2]:.3f} (spec 46.0 x 46.0 x {-G.Z_BACK}); laid at x {cx:.2f}")

    # ---- same geometry as DESK-0004 apart from ribs and label (reference builds in scratch)
    v_nolbl = ref_build('nolabel', label=False)                     # tab pocket + ribs
    v_plain = ref_build('plain', label=False, pocket=False)          # = DESK-0004 geometry with this crush
    v_norib = ref_build('norib', label=False, ribs=False, pocket=False)
    v_0004 = next(b['volume_mm3'] for b in evaluate(SC_V2)['bodies'] if b['name'] == parts.fname(G.BEZEL))
    b09 = parts.fname('DESK-0009')
    check('control DESK-0009 = DESK-0004 (without its tab pocket and label)', abs(v_plain[b09] - v_0004) < 1e-6 * v_0004,
          f"V {v_plain[b09]:.4f} vs DESK-0004 in DESK-9002 {v_0004:.4f} mm3 (both crush +0.05: same gen_v2.bezel())")
    pk = {n: v_plain[n] - v_nolbl[n] for n in bez}
    check('tab pocket cuts material, same in all 4', min(pk.values()) > 10.0 and max(pk.values()) - min(pk.values()) < 1e-3,
          f"pocket removes {[round(v, 3) for v in pk.values()]} mm3 (Waveshare drawing tab U STEP tab + {F.TAB_CLR}, "
          f"z {G.Z_LENS_BACK} .. back face)")
    vb = {v_norib[n] for n in bez}
    check('shell without ribs identical for all 4', max(vb) - min(vb) < 1e-6 * max(vb),
          f"V no ribs, no label {sorted(round(v, 4) for v in vb)} mm3 (only ribs + label differ)")
    for pn, crush, text, pre in F.VARIANTS:
        n = parts.fname(pn)
        per = (v_plain[n] - v_norib[n]) / len(G.RIBS)
        exp = rib_vol_expected(crush)
        check(f'ribs present {pn} (crush {crush:+.2f})', abs(per - exp) < 0.03 * exp,
              f"volume per rib {per:.4f} mm3 vs analytic {exp:.4f} (rib circle inside the Ø{2 * G.R_BORE} bore x "
              f"{-V['lip_t'] - G.RIB_Z1:.2f} behind the lip + lead), {len(G.RIBS)} ribs")
        lbl = v_nolbl[n] - mb[n]['volume_mm3']
        check(f'label "{text}" cuts material {pn}', lbl > 1.0,
              f"label removes {lbl:.3f} mm3 (V {mb[n]['volume_mm3']:.3f} vs {v_nolbl[n]:.3f} without it)")
    # ---- tab pocket in 2D (generator polygons): STEP tab inside the envelope, ribs clear, wall left to the shell
    env, pkt = F.tab_envelope(), F.tab_pocket()
    step_pts = F.TAB_STEP + [(-x, y) for x, y in F.TAB_STEP]
    check('STEP tab inside the tab envelope', all(inside(env, p_, -1e-6) for p_ in step_pts),
          f"LIB-0031 tab points {step_pts[:4]} .. inside the drawing/STEP hull ({len(env)} points)")
    for pn, crush, text, pre in F.VARIANTS:
        _, r_ax = F.rib_radii(crush)
        dmin = min((seg_dist(pkt, (r_ax * math.cos(math.radians(a)), r_ax * math.sin(math.radians(a)))) - V['rib_d'] / 2, a)
                   for a in G.RIBS)
        check(f'ribs clear of the tab pocket {pn}', dmin[0] >= 0.5,
              f"nearest rib ({dmin[1]:.0f} deg) {dmin[0]:.3f} mm from the pocket outline (>= 0.5)")
    edge = [q for a_, b_ in zip(pkt, pkt[1:] + pkt[:1]) for q in sample(a_, b_, 0.05)]
    wall_min = min((V['puck_r'] - math.hypot(*q), q) for q in edge)
    check('wall outside the tab pocket', wall_min[0] >= 0.84,
          f"min shell wall {wall_min[0]:.3f} at ({wall_min[1][0]:.2f}, {wall_min[1][1]:.2f}) (>= 0.84 = 2 x 0.42 Bambu "
          f"X2D wall lines; at |x| < 9 this is only the 1.2 high strip z -3.445 .. -2.25 in front of the USB notch)")
    wall = F.LBL['r_floor'] - G.R_BORE
    check('label keeps the wall', wall >= 1.35 and F.LBL['z'] - F.LBL['h'] / 2 > G.GRV_Z0 + V['grv_w'] + 0.5
          and F.LBL['z'] + F.LBL['h'] / 2 < -1.0 - 0.5,
          f"label floor r {F.LBL['r_floor']} -> {wall:.3f} wall to the bore (>= 1.35, 3 perimeters); text z "
          f"{F.LBL['z'] - F.LBL['h'] / 2:.2f} .. {F.LBL['z'] + F.LBL['h'] / 2:.2f} clear of the groove top "
          f"{G.GRV_Z0 + V['grv_w']:.2f} and the 1.0 front chamfer")

    # ---- body_topology: bore and rib tip radius per bezel
    topo = topology(SC, bez)
    for i, (pn, crush, text, pre) in enumerate(F.VARIANTS):
        n = parts.fname(pn)
        c0 = (F.layout_x(i), 0.0)
        cyl = [f['cylinder'] for f in topo[n]['faces'] if f.get('surface_type') == 'cylinder' and f.get('cylinder')]
        bore = [c for c in cyl if abs(c['radius'] - G.R_BORE) < 1e-4 and abs(c['origin'][0] - c0[0]) < 1e-4
                and abs(c['origin'][1]) < 1e-4 and abs(abs(c['axis'][2]) - 1) < 1e-9]
        ribs = list({(round(c['origin'][0], 3), round(c['origin'][1], 3)): c
                     for c in cyl if abs(c['radius'] - V['rib_d'] / 2) < 1e-6}.values())   # a rib can be 2 faces (seam)
        tips = sorted(round(math.hypot(c['origin'][0] - c0[0], c['origin'][1] - c0[1]) - V['rib_d'] / 2, 5) for c in ribs)
        ang = sorted(round(math.degrees(math.atan2(c['origin'][1], c['origin'][0] - c0[0])) % 360, 2) for c in ribs)
        want = round(B.LENS_D / 2 - crush, 4)
        check(f'bore {pn}', len(bore) >= 1, f"cylinder r {G.R_BORE} (Ø{2 * G.R_BORE:.2f}) on the bezel axis: {len(bore)} face(s)")
        check(f'rib tips {pn} (crush {crush:+.2f})', len(ribs) == len(G.RIBS) and all(abs(t - want) < 1e-4 for t in tips),
              f"{len(ribs)} rib cylinders r 0.5 at {ang} deg, tip radius {tips} vs spec {B.LENS_D / 2} - ({crush:+.2f}) = "
              f"{want} (Ø{2 * want:.2f} across tips); bore wall {G.R_BORE - want:.3f} behind the tip")

    # ---- lens probes: interference for +0.05, radial gap for the others (probe r 19.245 = nominal - 0.01)
    zl0, zl1 = -V['lip_t'] - 0.05, G.Z_LENS_BACK + 0.25
    L = zl0 - zl1
    cmds = []
    for i, (pn, crush, text, pre) in enumerate(F.VARIANTS):
        # nominal lens over the v2 band (as verify_v2); the radial probe stops 0.3 behind the lip (an axial gap to the
        # lip back face would otherwise be the nearest distance)
        for tag, d, z0, h in (('nom', B.LENS_D, zl1, L), ('probe', B.LENS_D - 0.02, zl1, L - 0.25)):
            nm = f"lens_{tag}_{pre}"
            cmds.append({"command": "solid.cylinder", "params": {"diameter": f"{d} mm", "height": f"{round(h, 4)} mm",
                         "base": [F.layout_x(i), 0, round(z0, 4)], "axis": "Z", "operation": "new", "body_name": nm,
                         "name": nm}})
    zb0, zb1 = G.Z_PCB_BACK_THICK, G.Z_LENS_FRONT - G.T_THIN      # PCB over all 3 stack cases: -5.825 .. -3.825
    outline = F.tab_envelope()          # board = R18.76 disc UNION the tab envelope (not their hull: the STEP tab side
    for i, (pn, crush, text, pre) in enumerate(F.VARIANTS):   # enters the circle, a hull would bridge past it)
        nm = f"pcb_draw_{pre}"
        cmds += [{"command": "solid.cylinder", "params": {"diameter": f"{2 * F.TAB_DRAW['r']} mm",
                                                          "height": f"{round(zb1 - zb0, 4)} mm",
                                                          "base": [F.layout_x(i), 0, round(zb0, 4)], "axis": "Z",
                                                          "operation": "new", "body_name": nm, "name": nm}},
                 {"command": "sketch.create", "params": {"plane": "XY", "offset": f"{round(zb0, 4)} mm", "name": f"{nm}T_sk"}},
                 {"command": "sketch.line", "params": {"points": [[round(x + F.layout_x(i), 4), round(y, 4)] for x, y in outline],
                                                       "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"distance": f"{round(zb1 - zb0, 4)} mm", "operation": "join",
                                                         "targets": [nm], "name": f"{nm}T"}}]
    for i, (pn, crush, text, pre) in enumerate(F.VARIANTS):
        cmds.append({"command": "inspect.clearance", "params": {"bodies": [f"pcb_draw_{pre}"], "against": [parts.fname(pn)],
                                                                "clearance": 0.6, "nearest": 1}})
    for i, (pn, crush, text, pre) in enumerate(F.VARIANTS):
        cmds.append({"command": "inspect.interference", "params": {"bodies": [f"lens_nom_{pre}"], "against": [parts.fname(pn)]}})
        cmds.append({"command": "inspect.clearance", "params": {"bodies": [f"lens_probe_{pre}"], "against": [parts.fname(pn)],
                                                                "clearance": 0.5, "nearest": 1}})
    res = run_check(cmds, 'lens')
    # the cause, measured: the same drawing board against the bezel WITHOUT the tab pocket (= DESK-0004 geometry)
    k0 = next(i for i, c in enumerate(cmds) if c['params'].get('name') == 'pcb_draw_F09')
    r0 = run_check(cmds[k0:k0 + 5] + [{"command": "inspect.interference", "params": {"bodies": ['pcb_draw_F09'],
                                                                                      "against": [b09]}}],
                   'cause', os.path.join(TMP, 'ref_plain.sc'))
    v_hit = sum(x.get('volume_mm3', 0) for x in r0[-1].get('interferences', []))
    info('cause: drawing board in the v2 bezel geometry (no tab pocket)',
         f"PCB per Waveshare drawing overlaps the DESK-0004-geometry bezel by {v_hit:.3f} mm3 (z {zb0:.3f} .. {zb1:.3f}): "
         f"the tab corners hit the bore wall beside the 18 wide USB notch")
    rr = res[-2 * len(F.VARIANTS):]
    rp = res[-3 * len(F.VARIANTS):-2 * len(F.VARIANTS)]
    for i, (pn, crush, text, pre) in enumerate(F.VARIANTS):
        cl = rp[i]
        d = [e['distance_mm'] for lst in cl.get('nearest', {}).values() for e in lst] + \
            [e['distance_mm'] for e in cl.get('near', [])]
        unc = cl.get('unchecked', [])
        gap = min(d) if d else None
        check(f'board per Waveshare drawing clears {pn}', gap is not None and gap >= 0.25 and not unc,
              f"PCB prism (R{F.TAB_DRAW['r']} + drawing/STEP USB tab, z {zb0:.3f} .. {zb1:.3f} = thick back .. thin front) "
              f"nearest {None if gap is None else round(gap, 4)} (>= 0.25; pocket drawn {F.TAB_CLR}), unchecked {len(unc)}")
    for i, (pn, crush, text, pre) in enumerate(F.VARIANTS):
        it, cl = rr[2 * i], rr[2 * i + 1]
        vol = sum(x.get('volume_mm3', 0) for x in it.get('interferences', []))
        _, r_ax = F.rib_radii(crush)
        exp_i = len(G.RIBS) * circ_overlap(B.LENS_D / 2, V['rib_d'] / 2, r_ax) * L
        d = [e['distance_mm'] for lst in cl.get('nearest', {}).values() for e in lst] + \
            [e['distance_mm'] for e in cl.get('near', [])]
        unc = cl.get('unchecked', [])
        gap = min(d) if d else None
        exp_g = round(B.LENS_D / 2 - crush - (B.LENS_D / 2 - 0.01), 4)
        if crush > 0:
            ok = abs(vol - exp_i) < 0.03 * exp_i + 1e-4
        else:
            ok = vol < 1e-4 and gap is not None and abs(gap - exp_g) < 0.003 and not unc
        check(f'lens probe {pn} (crush {crush:+.2f})', ok,
              f"Ø{B.LENS_D:.2f} lens overlap {vol:.4f} mm3 (expected {exp_i:.4f}); Ø{B.LENS_D - 0.02:.2f} probe gap {None if gap is None else round(gap, 4)} "
              f"(expected {exp_g if exp_g > 0 else 'overlap'}), unchecked {len(unc)}")

    # ---- exports
    for i, (pn, *_rest) in enumerate(F.VARIANTS):
        files = [os.path.join(ROOT, F.VDIR, 'exports', parts.export(pn, F.REV, e)) for e in ('step', 'stl', '3mf')]
        stl = files[1]
        mn, mx = stl_bbox(stl)
        vs = stl_volume(stl)
        vb_ = mb[parts.fname(pn)]['volume_mm3']
        check(f'exports {pn}', all(os.path.exists(f) for f in files) and abs(vs - vb_) < 0.002 * vb_
              and all(abs((mx - mn)[k] - rsz[k]) < 0.02 for k in range(3)) and abs(mx[2]) < 1e-3,
              f"STEP/STL/3MF present; STL V {vs:.2f} vs body {vb_:.2f}, size {[round(float(v), 3) for v in mx - mn]}, "
              f"puck frame (front face z {mx[2]:.3f}) as DESK-0004")

    # ---- islands, front face down (cached by STL sha256)
    if '--no-islands' not in argv:
        os.makedirs(ISL_CACHE, exist_ok=True)
        orient = json.load(open(os.path.join(ROOT, F.VDIR, 'print_orient.json')))
        for pn, *_rest in F.VARIANTS:
            stl = os.path.join(ROOT, F.VDIR, 'exports', parts.export(pn, F.REV, 'stl'))
            h = sha(stl, 64)
            cache, shaf = (os.path.join(ISL_CACHE, f"isl_{parts.fname(pn)}.{e}") for e in ('log', 'sha'))
            if os.path.exists(cache) and os.path.exists(shaf) and open(shaf).read().split()[0] == h \
                    and 'EXIT 0' in open(cache).read():
                out, src = open(cache).read(), 'cached for this STL sha'
            else:
                r = subprocess.run([sys.executable, 'tools/islands.py', stl] + [str(v) for v in orient[pn]], cwd=ROOT,
                                   capture_output=True, text=True)
                out = r.stdout + ('\nEXIT 0' if r.returncode == 0 else f'\nEXIT {r.returncode}')
                open(cache, 'w').write(out)
                open(shaf, 'w').write(h + '\n')
                src = 'run now'
            isl = [ln for ln in out.splitlines() if ln.startswith('island')]
            check(f'islands {pn} (bed-facing {orient[pn]})', 'EXIT 0' in out and not isl,
                  f"{len(isl)} islands {isl[:3]} ({src}, stl sha {h[:16]})")

    n_chk = [r for r in results if r[1] is not None]
    n_ok = sum(1 for r in n_chk if r[1])
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write(f"# DESK-9003 verify, {cli(['--version']).strip()}\n")
        fh.write(f"# script sha {sha(SC.replace('.sc', '.json'))}, sc sha {sha(SC)}\n")
        for n, ok, d in results:
            fh.write(f"{'INFO' if ok is None else ('PASS' if ok else 'FAIL')}  {n}: {d}\n")
        fh.write(f"{n_ok}/{len(n_chk)} PASS\n")
    print(f"{n_ok}/{len(n_chk)} PASS -> {LOG}")
    return 0 if n_ok == len(n_chk) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
