"""Verify desk display v2h (DESK-9009): v2g taped to the table. Minimal stand DESK-0022 (plain block + foot plate, plug
slot open to the front, cable slot through block and plate), button plate DESK-0023 (v2 dock on a thin plate); bezel
DESK-0017, cover DESK-0018 and module DESK-0008 unchanged.

    python3 desk_display/tools/verify_v2h.py [--no-islands]

Derived from verify_v2g.py (same checks where they still apply); what changed:
1. Build: 5 printed parts; the stand = ONE 5-point block prism (7 planar faces) + ONE rounded foot plate prism, no
   fillet / chamfer; block and plate sizes; tape area per part (bottom faces, CAD).
2. Identity: DESK-0017 / 0018 / 0008 script segments and STLs identical to v2g's; DESK-0023 dock = v2 base dock = v2f
   foot dock (profile points and latch box).
3. Puck checks as v2g (same socket, same W frame).
4. USB-C: plug in, plug path from the FRONT (puck with the plug in, and the plug alone pulled 6.6 off the receptacle),
   Ø4 cable on R15 and the largest bend that reaches the table, out of the back through block and plate: >= 1.0.
5. STOP lead over the stand top, down the back face, over the plate.
6. Stand walls (back wall behind the socket recess, socket side walls, plate), every cut removes material, the cable
   slot is open through the plate to the back; stands by itself before taping (CoM over the plate).
   Tipping / sliding / ballast checks are gone: taped to the table (tape area reported).
7. Module docked on the button plate: no overlap, rail play as v2, plate clear of the pod / arm / bar, plate walls.
8. Islands (cached by STL sha; v2g's cache seeds the unchanged parts).
Writes desk_display/v2h_taped-minimal/cad/DESK-9009.verify.log ending "N/N PASS".  Run under a memory cap.
"""
import contextlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
TMP = os.environ.get('DESK_TMP') or tempfile.mkdtemp(prefix='desk_verify2h_')
os.makedirs(TMP, exist_ok=True)
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2f as F  # noqa: E402  (v2f frames, puck, plug, cable)
import gen_v2g as GG  # noqa: E402
import gen_v2h as H  # noqa: E402  (the v2h stand and button plate)
import verify_v2 as VV  # noqa: E402

V, VF = G.V, F.VF
DEG = math.pi / 180
SC = os.path.join(ROOT, H.VDIR, 'cad', f"{parts.fname(H.ASSY)}.sc")
JS = SC[:-3] + '.json'
LOG = os.path.join(ROOT, H.VDIR, 'cad', 'DESK-9009.verify.log')
ISL_CACHE = os.path.join(ROOT, '.agent-state', '20261230-desk-v2h')
ISL_V2G = os.path.join(ROOT, '.agent-state', '20261230-desk-v2g')
V2G_DIR = GG.VDIR
V2G_JS = os.path.join(ROOT, V2G_DIR, 'cad', 'DESK-9008_assy-desk-display-puck-v2g.json')
V2F_JS = os.path.join(ROOT, F.VDIR, 'cad', 'DESK-9007_assy-desk-display-puck-v2f.json')
BEZ, COV, STD = parts.fname(H.BEZEL), parts.fname(H.COVER), parts.fname(H.STAND)
MOD, BPL = parts.fname(H.BTNMOD), parts.fname(H.BPLATE)
PRINTED = [BEZ, COV, STD, MOD, BPL]
LENS = G.LENS_BODY
PLA = VV.PLA
ENGAGE = 6.6                              # USB-C plug engagement (mating length, ~6.6 mm): the plug pulled this far is free
TAPE_SIGMA = 0.1                          # MPa, assumed working tensile strength of generic foam double-sided tape (NEEDS CHECK)
SLICED_SRC = os.path.join(ROOT, H.VDIR, 'docs', 'part_grams.json')

results = []


def check(name, ok, detail):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def info(name, detail):
    results.append((name, None, detail))
    print(f"INFO  {name}: {detail}", flush=True)


def cli(args):
    r = subprocess.run(['solidcraft-cli'] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"solidcraft-cli {args[:2]} failed: {r.stderr[-2000:]}")
    return r.stdout


def run_on(cmds, tag, sc=SC):
    path, out = os.path.join(TMP, f'{tag}.json'), os.path.join(TMP, f'{tag}_out.json')
    json.dump(cmds, open(path, 'w'))
    cli(['run', path] + (['--in', sc] if sc else []) + ['--results', '--json-out', out])
    return json.load(open(out))


def segment(cmds, prefix):
    i = next(k for k, c in enumerate(cmds) if c['command'] == 'component.create' and c['params']['name'].startswith(prefix))
    j = next((k for k in range(i + 1, len(cmds)) if cmds[k]['command'] == 'component.activate'), len(cmds))
    return cmds[i:j]


@contextlib.contextmanager
def as_v2f():
    """gen_v2 globals as the v2f puck and stand: deeper puck (F.deep) and display centre HC"""
    keep = (G.HC, G.H_TOP)
    with F.deep():
        try:
            G.HC, G.H_TOP = F.HC, F.H_TOP
            yield
        finally:
            G.HC, G.H_TOP = keep


def box_w(name, x, y, z):
    return {"command": "solid.box", "params": {"length": f"{x[1] - x[0]:.4f} mm", "width": f"{y[1] - y[0]:.4f} mm",
            "height": f"{z[1] - z[0]:.4f} mm", "center": [round((x[0] + x[1]) / 2, 4), round((y[0] + y[1]) / 2, 4),
                                                          round((z[0] + z[1]) / 2, 4)],
            "operation": "new", "body_name": name, "name": name}}


def seg_w(name, d, a, b):
    L = math.dist(a, b)
    return VV.cyl_w(name, d, a, L, [(b[i] - a[i]) / L for i in range(3)])


def rect(x, y):
    return [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]


def nearest_of(m, nm):
    return min(((d, b if a == nm else a) for (a, b), d in m.items() if nm in (a, b)), default=(99.0, '-'))


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    if ax * ax + ay * ay < 1e-18:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def poly_dist(P, Q):
    """min distance between two closed polylines (no crossing assumed; checked by the caller)"""
    d = 99.0
    for A, Bq in ((P, Q), (Q, P)):
        for p in A:
            for i in range(len(Bq)):
                d = min(d, seg_dist(p, Bq[i], Bq[(i + 1) % len(Bq)]))
    return d


def inside(poly, p):
    c = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


# ---------------------------------------------------------------------------------------------- 1. build
def build_checks(ev):
    tl = ev['timeline']
    names = [b['name'] for b in ev['bodies']]
    warn = [t['name'] for t in tl if t.get('warning') and not t['name'].startswith('LIB-')]
    check('timeline', tl and all(not t.get('error') for t in tl) and not warn and LENS in names,
          f"{len(tl)} features, no errors, no feature warnings (vendor imports excepted) {warn}")
    mb = {b['name']: b for b in ev['bodies']}
    for n in PRINTED:
        b = mb[n]
        check(f'measure {n}', b['closed'] and b['volume_mm3'] > 0,
              f"closed, V {b['volume_mm3']:.1f} mm3, bbox {[round(v, 2) for v in b['bbox']['min']]} .. "
              f"{[round(v, 2) for v in b['bbox']['max']]}")
    got = sorted(n for n in names if n.startswith('DESK-'))
    check('5 printed parts', got == sorted(PRINTED), f"{got}")
    bb = mb[STD]['bbox']
    mn, mx = bb['min'], bb['max']
    exp = ((-H.PW2, H.PY0, H.Z_TABLE), (H.PW2, H.PY1, H.H_TOP))
    check('stand envelope (foot plate + block)', all(abs(a - b) < 0.01 for a, b in zip(mn + mx, exp[0] + exp[1])),
          f"x {mn[0]:.2f} .. {mx[0]:.2f}, y {mn[1]:.2f} .. {mx[1]:.2f}, z {mn[2]:.2f} .. {mx[2]:.2f} (plate "
          f"{H.VH['plate_w']} x {H.PY1 - H.PY0} x {H.VH['plate_t']} on the table z {H.Z_TABLE}, block top {H.H_TOP}); "
          f"display centre {F.HC - H.Z_TABLE:.1f} above the table (v2g: {F.HC - F.ZDESK:.1f} above the desk)")
    plain_block_checks(mb)
    tape_checks(mb)
    return mb


def plain_block_checks(mb):
    """the plain-block style kept from v2g: the block is ONE prism of the 5-point profile (7 planar faces); the only join
    is the foot plate (ONE prism of a rounded rectangle); no fillet / chamfer / rib anywhere in the stand's segment"""
    seg = segment(json.load(open(JS)), STD)
    rounds = [c['params'].get('name') for c in seg if c['command'] in ('solid.fillet', 'solid.chamfer')]
    joins = [c['params'].get('name') for c in seg if c['params'].get('operation') == 'join']
    prof = H.stand_profile()
    area = 0.5 * abs(sum(y0 * z1 - y1 * z0 for (y0, z0), (y1, z1) in zip(prof, prof[1:] + prof[:1])))
    k = next(i for i, c in enumerate(seg) if c['command'] == 'solid.extrude' and c['params'].get('name') == 'StandBlock')
    cmds = [c for c in tool_cmds(seg[:k + 1], STD) if c['command'] != 'component.create']
    cmds.append({"command": "model.faces", "params": {"body": "RAW"}})
    cmds.append({"command": "inspect.center_of_mass", "params": {"bodies": ['RAW']}})
    r = run_on(cmds, 'plain', None)
    faces, vb = r[-2]['faces'], r[-1]['bodies'][0]['volume']
    kinds = sorted({f.get('surface_type') for f in faces})
    vol_exp = area * 2 * H.W2
    check('stand block: one 5-point prism (rectangle + one sloped socket face), no rounds or ribs; the only join is '
          'the foot plate', not rounds and joins == ['StandFootPlate'] and len(prof) == 5 and len(faces) == 7
          and kinds == ['plane'] and abs(vb - vol_exp) < 0.5,
          f"profile {[(round(y, 2), round(z, 2)) for y, z in prof]} (area {area:.1f} mm2 x width {2 * H.W2} = "
          f"{vol_exp / 1000:.2f} cm3, CAD {vb / 1000:.2f}); {len(faces)} faces, types {kinds}; fillets/chamfers "
          f"{rounds}, joins {joins}; sloped face from z {H.Z_TRUNC} to the flat top at y {H.Y_TOPF} (25 deg, the "
          f"display plane)")
    block_d = H.YB - H.YF
    info('stand size vs v2g', f"block {2 * H.W2:.1f} wide x {block_d:.1f} deep x {H.H_TOP:.1f} high (v2g DESK-0021 "
         f"{2 * GG.W2:.1f} x {GG.YB - GG.VF2['y_trunc']:.1f} x {GG.F.H_TOP:.1f}); footprint with the plate "
         f"{H.VH['plate_w']:.0f} x {H.PY1 - H.PY0:.0f} (v2g {2 * GG.W2:.1f} x {GG.YB - GG.VF2['y_trunc']:.1f}); "
         f"stand volume {mb[STD]['volume_mm3'] / 1000:.1f} cm3 (v2g 176.3)")


def bottom_area(body):
    """area of the planar faces that face down at the body's lowest z (what the tape touches)"""
    r = run_on([{"command": "model.faces", "params": {"body": body}}], 'faces_' + body[:9])
    fs = r[-1]['faces']
    zmin = min(f['centroid'][2] for f in fs if f.get('surface_type') == 'plane')
    return sum(f['area'] for f in fs if f.get('surface_type') == 'plane' and f.get('plane_normal')
               and f['plane_normal'][2] < -0.999 and abs(f['centroid'][2] - zmin) < 1e-3), zmin


def tape_checks(mb):
    """taped to the table: no tipping / sliding / ballast checks; tape area per part (CAD bottom faces = the outline
    area minus the open channel), a rough bond estimate (my assumption, not a requirement) and a no-tape stand check"""
    a_s, z_s = bottom_area(STD)
    po = H.plate_outline()
    a_out = 0.5 * abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(po, po[1:] + po[:1])))
    a_exp = a_out - 2 * H.CH_W2 * (H.PY1 - H.CH_Y0)
    check('stand bottom = the foot plate minus the cable channel (tape area)', abs(a_s - a_exp) < 0.5 and
          abs(z_s - H.Z_TABLE) < 1e-3, f"bottom faces at z {z_s:.3f}: {a_s:.0f} mm2 = rounded plate {a_out:.0f} - "
          f"channel {2 * H.CH_W2:.0f} x {H.PY1 - H.CH_Y0:.1f} ({a_exp:.0f})")
    a_b, z_b = bottom_area(BPL)
    bo = H.rrect(H.VH['bp_x0'], H.VH['bp_x1'], H.BP_Y[0], H.BP_Y[1], H.VH['bp_r'])
    b_out = 0.5 * abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(bo, bo[1:] + bo[:1])))
    w_mouth = V['dt_w0'] + 2 * 0.1 * (V['dt_w1'] - V['dt_w0']) / 2 / (V['dt_h'] + 0.1)   # cut drawn from z -0.1
    b_exp = b_out - w_mouth * (H.BP_Y[1] - H.BP_Y[0])
    check('button plate bottom = its outline minus the dovetail channel mouth (tape area)', abs(a_b - b_exp) < 0.5,
          f"bottom faces at z {z_b:.3f}: {a_b:.0f} mm2 = rounded plate {b_out:.0f} - channel mouth {w_mouth:.3f} (at z 0) x "
          f"{H.BP_Y[1] - H.BP_Y[0]:.0f} ({b_exp:.0f})")
    info('taped to the table', f"tape area {a_s:.0f} mm2 under DESK-0022 (two lands {H.PW2 - H.CH_W2:.0f} wide beside "
         f"the channel + the front land), {a_b:.0f} mm2 under DESK-0023 (left land {-H.V['dt_w0'] / 2 - H.VH['bp_x0']:.0f}, "
         f"right land {H.VH['bp_x1'] - H.V['dt_w0'] / 2:.0f} wide); no tipping, sliding or ballast requirement (user "
         f"decision)")
    # rough bond estimate: rigid plate hinged at one bottom edge, tape stress linear from the hinge (sigma at the far
    # edge), against a 10 N push normal to the glass at the top of the image (5 x the v2 2 N tap)
    pts = []
    n = 140
    for i in range(n):
        for j in range(n):
            x = -H.PW2 + (i + 0.5) * 2 * H.PW2 / n
            y = H.PY0 + (j + 0.5) * (H.PY1 - H.PY0) / n
            if abs(x) <= H.CH_W2 and y >= H.CH_Y0:
                continue
            ex, ey = H.PW2 - abs(x), min(y - H.PY0, H.PY1 - y)
            r_ = H.VH['plate_r']
            if ex < r_ and ey < r_ and math.hypot(r_ - ex, r_ - ey) > r_:
                continue
            pts.append((x, y))
    dA = (2 * H.PW2 / n) * ((H.PY1 - H.PY0) / n)
    tap = F.p2w((0, B.ACTIVE_D / 2, G.Z_LENS_FRONT))       # W frame of v2f / v2h (HC 71), not gen_v2's
    nrm = F.p2w_dir((0, 0, 1))
    Fp = [-10.0 * v for v in nrm]
    zt = H.Z_TABLE
    rows = []
    for nm, hinge, ax in (('back edge (push into the glass)', H.PY1, 1), ('front edge (pull the puck out)', H.PY0, 1)):
        sgn = 1 if hinge == H.PY1 else -1
        Fv = Fp if sgn == 1 else [-v for v in Fp]
        m_load = abs(Fv[1] * (tap[2] - zt) - Fv[2] * (tap[1] - hinge))
        dmax = max(abs(hinge - p[1]) for p in pts)
        m_cap = TAPE_SIGMA / dmax * sum((hinge - p[1]) ** 2 for p in pts) * dA
        rows.append(f"about the {nm}: load {m_load / 1000:.2f} N m, tape {m_cap / 1000:.2f} N m (x {m_cap / m_load:.1f})")
    info('tape bond estimate (assumption: generic foam tape 0.1 MPa, rigid plate)', '; '.join(rows) +
         f"; 10 N normal to the glass at the top of the image (z {tap[2] - zt:.0f} above the table)")


# ---------------------------------------------------------------------------------------------- 2. identity
def identity_checks():
    cmds, c2g, c2f = json.load(open(JS)), json.load(open(V2G_JS)), json.load(open(V2F_JS))
    for pn in (H.BEZEL, H.COVER, H.BTNMOD):
        nm = parts.fname(pn)
        a_, b_ = (os.path.join(ROOT, d_, 'exports', parts.export(pn, 'X1', 'stl')) for d_ in (V2G_DIR, H.VDIR))
        same = segment(cmds, nm) == segment(c2g, nm) and open(a_, 'rb').read() == open(b_, 'rb').read()
        check(f'{pn} unchanged from v2g (same PN)', same,
              f"{len(segment(cmds, nm))} script commands identical to DESK-9008's; STL byte-identical (sha {VV.sha(b_)}); "
              f"v2g's log proves them = v2f's (and DESK-0017 / 0018 against DESK-0013 / 0005, DESK-0008 = v2e's)")
    # button plate dock = the v2 base dock = the v2f foot dock (same profile points / box ranges)
    v2 = json.load(open(os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.json")))
    sb, sf, sp = segment(v2, parts.fname(G.BASE)), segment(c2f, parts.fname(F.FOOT)), segment(cmds, BPL)

    def find(seg, nm):
        return next(c for c in seg if c['params'].get('name') == nm)

    def lines(seg, nm):
        return next(seg[i + 1]['params']['points'] for i, c in enumerate(seg) if c['params'].get('name') == nm + '_sk')

    def sk(seg, nm):
        return next(c for c in seg if c['params'].get('name') == nm + '_sk')['params']
    lp_v2, lp_f, lp_p = (find(sb, 'BaseLatchPocket')['params'], find(sf, 'FootLatchPocket')['params'],
                         find(sp, 'BtnPlateLatchPocket')['params'])
    keys = ('length', 'width', 'height', 'center')
    same_lp = all(lp_v2[k] == lp_p[k] == lp_f[k] for k in keys)
    same_dt = lines(sb, 'BaseDovetail') == lines(sp, 'BtnPlateDovetail') == lines(sf, 'FootDovetail')
    ext_f, ext_p = find(sf, 'FootDovetail')['params'], find(sp, 'BtnPlateDovetail')['params']
    same_ext = ext_f['distance'] == ext_p['distance'] and sk(sf, 'FootDovetail')['offset'] == sk(sp, 'BtnPlateDovetail')['offset']
    top = max(c['params']['height'] for c in sp if c['params'].get('name') == 'BtnPlateDock')
    check(f'{H.BPLATE} dock = the v2 base dock = the v2f foot dock (DESK-0008 docks as in v2 / v2f)',
          same_lp and same_dt and same_ext and top == f"{V['tail_t']} mm",
          f"dovetail profile {lines(sp, 'BtnPlateDovetail')} = BaseDovetail's = FootDovetail's, same y range (from y "
          f"{sk(sp, 'BtnPlateDovetail')['offset']}, {ext_p['distance']}) as DESK-0020; latch pocket box "
          f"{lp_p['center']} {lp_p['length']} x {lp_p['width']} x {lp_p['height']} = BaseLatchPocket's = "
          f"FootLatchPocket's; dock bar {top} thick = v2 tail_t (channel roof {V['tail_t'] - V['dt_h']:.1f}); module W "
          f"frame, same HC 51; rear face y {V['tail_end']} = the bar stop as v2 / v2f")


# ---------------------------------------------------------------------------------------------- 3. puck checks
def puck_checks(ev, mb):
    names = [b['name'] for b in ev['bodies']]
    board = [n for n in names if not n.startswith('DESK-') and n != LENS]
    keys = [n for n in board if n.startswith('ts-1185')]
    zp_w = G.p2w_dir((0, 0, 1))
    cyl_p, prism_p, nearest_map, pair = VV.cyl_p, VV.prism_p, VV.nearest_map, VV.pair
    # ---- lens
    zl0, zl1 = -V['lip_t'] - 0.05, G.Z_LENS_BACK + 0.25
    cmds = [cyl_p('lens_nom', B.LENS_D, zl1, zl0), cyl_p('lens_min', B.LENS_D - 2 * V['lens_tol'], zl1, zl0),
            cyl_p('lens_max', B.LENS_D + 2 * V['lens_tol'], zl1, zl0),
            cyl_p('lens_step', B.LENS_STEP_D, -V['lip_t'] - 0.01, G.Z_LENS_FRONT)]
    a0 = math.degrees(math.asin(B.FPC_W / B.FPC_R))
    fpc = [(-B.FPC_W, 15.0), (B.FPC_W, 15.0)] + G.arc(0, 0, B.FPC_R, 90 - a0, 90 + a0)
    cmds += prism_p('fpc_env', fpc, G.Z_PCB_BACK_THICK - 0.3, -V['lip_t'] - G.Z_PCB_BACK_THICK + 0.3)
    cmds += prism_p('fpc_path', fpc, G.Z_BACK - 0.5, -V['lip_t'] - G.Z_BACK + 0.5)
    cmds += [{"command": "inspect.clearance", "params": {"bodies": ['lens_nom', 'lens_min', 'lens_max', 'lens_step',
                                                                    'fpc_env', 'fpc_path', LENS],
                                                         "against": [BEZ, COV], "clearance": 0.6, "nearest": 2}},
             {"command": "inspect.interference", "params": {"bodies": ['lens_nom', 'lens_min', 'lens_max', LENS],
                                                            "against": [BEZ, COV]}}]
    r = run_on(cmds, 'lens')
    cl, it = r[-2], r[-1]
    m = nearest_map(cl)
    ivol = {}
    for i in it.get('interferences', []):
        k = tuple(sorted((i['a'], i['b'])))
        ivol[k] = ivol.get(k, 0) + i.get('volume_mm3', 0)
    L = zl0 - zl1
    exp = {}
    for nm, R in (('lens_nom', B.LENS_D / 2), ('lens_min', B.LENS_D / 2 - V['lens_tol']),
                  ('lens_max', B.LENS_D / 2 + V['lens_tol'])):
        exp[nm] = len(G.RIBS) * VV.circ_overlap(R, V['rib_d'] / 2, G.R_RIB_AX) * L
        got = ivol.get(tuple(sorted((nm, BEZ))), 0.0)
        check(f'crush ribs on the {nm.split("_")[1]} lens (Ø{2 * R:.2f}, crush 0 as DESK-0013)',
              abs(got - exp[nm]) < 0.02 * exp[nm] + 1e-4,
              f"overlap {got:.4f} mm3 = 6 ribs x lens/rib circle overlap x {L:.2f} = {exp[nm]:.4f} (rib tip r "
              f"{G.R_RIB_TIP}); bore r {G.R_BORE}")
    lens_other = [k for k in ivol if LENS in k and BEZ not in k]
    capv = len(G.RIBS) * VV.circ_overlap(B.LENS_D / 2 + V['lens_tol'], V['rib_d'] / 2, G.R_RIB_AX) * \
        (-G.Z_LENS_BACK - V['lip_t'])
    lb = sum(v for k, v in ivol.items() if LENS in k and BEZ in k)
    check('vendor lens body: only the crush ribs may touch it', not lens_other and 0 <= lb <= capv + 1e-3,
          f"LIB-0037 lens / bezel {lb:.4f} mm3 (<= {capv:.4f}, ribs on a +tol lens over the shoulder), other pairs {lens_other}")
    seat = pair(m, LENS, BEZ)
    check('lens shoulder seats on the lip', seat < 0.005, f"LIB-0037 lens / bezel distance {seat}")
    st = pair(m, 'lens_step', BEZ)
    check('lens step free in the window', abs(st - V['win_clr']) < 0.01, f"gap {st:.3f} (spec {V['win_clr']})")
    fe, fp = pair(m, 'fpc_env', BEZ), pair(m, 'fpc_path', BEZ)
    check('FPC fold envelope in its notch and on its way in from the (deeper) back',
          fe >= V['fpc_clr'] - 0.01 and fp >= V['fpc_clr'] - 0.01,
          f"gap {fe:.3f} at the seat, {fp:.3f} along the path from the back face z_P {G.Z_BACK} (spec {V['fpc_clr']})")
    # ---- board over the thickness range
    nub_r = V['nub_d'] / 2
    for case, dz in VV.CASES.items():
        cmds = []
        if dz:
            t = [VV.fx(dz * v, 9) for v in zp_w]
            cmds.append({"command": "occurrence.move", "params": {"occurrence": f"{B.OCC}:1", "space": "world",
                                                                  "matrix": [[1, 0, 0, t[0]], [0, 1, 0, t[1]], [0, 0, 1, t[2]]],
                                                                  "move_grounded": True}})
        kc, knames = VV.keepout_cmds(dz)
        cmds += kc
        clip = {}
        for k, (x, y, zk) in G.KEYS_P.items():
            cmds.append(cyl_p(f"clip_{k}", 1.0, G.Z_BACK - 6.0, zk + dz - 0.05, (x, y)))
            clip[k] = f"clip_{k}"
        cmds += [{"command": "inspect.clearance", "params": {"bodies": [BEZ, COV], "against": board + knames,
                                                             "clearance": 0.5, "nearest": 2}},
                 {"command": "inspect.interference", "params": {"bodies": [BEZ, COV], "against": board + knames}},
                 {"command": "inspect.clearance", "params": {"bodies": list(clip.values()),
                                                             "against": [BEZ, COV] + board, "clearance": 0.3,
                                                             "nearest": 3}}]
        r = run_on(cmds, f'board_{case}')
        cb, ib, cc = r[-3], r[-2], r[-1]
        mm = nearest_map(cb)
        ov = cb.get('overlaps', [])
        nubs = [o for o in ov if {o['a'], o['b']} == {COV, 'Board'}]
        other = [o for o in ov if {o['a'], o['b']} != {COV, 'Board'}]
        dl = G.NUB_TIP - (G.Z_PCB_BACK + dz)
        ev_ = len(G.TNG) * math.pi * nub_r ** 2 * dl
        check(f'[{case}] nub preload on the PCB back', len(nubs) == 1 and abs(nubs[0]['volume_mm3'] - ev_) < 0.01,
              f"PCB shifted {dz:+.2f}: cover/Board overlap {nubs[0]['volume_mm3'] if nubs else 0:.4f} = 4 x pi x "
              f"{nub_r}^2 x {dl:.3f} = {ev_:.4f} (nubs at the v2 height on 1.5 x 3 posts)")
        iboth = [(i['a'], i['b']) for i in ib.get('interferences', []) if {i['a'], i['b']} != {COV, 'Board'}]
        check(f'[{case}] no other overlap with the board / keep-outs', not other and not iboth and
              cb.get('unchecked_count', 0) == 0 and not ib.get('unchecked'),
              f"overlaps {[(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in other]}, exact {iboth}, unchecked "
              f"{cb.get('unchecked_count')} of {cb.get('pairs_checked')}")
        cmin = min((d, b if a == COV else a) for (a, b), d in mm.items() if COV in (a, b) and 'Board' not in (a, b))
        check(f'[{case}] cover >= 0.35 from every component and keep-out', cmin[0] >= 0.35,
              f"min {cmin[0]:.3f} to {cmin[1][:30]}")
        tight = sorted((round(d, 3), a[:24], b[:28]) for (a, b), d in mm.items()
                       if d < 0.18 and not ({a, b} == {COV, 'Board'}))
        check(f'[{case}] printed parts >= 0.18 from every board part and keep-out', not tight, f"under 0.18: {tight[:6]}")
        ccn = {o: [(round(e['distance_mm'], 3), e['body'][:24]) for e in lst] for o, lst in cc.get('nearest', {}).items()}
        cov_ = cc.get('overlaps', [])
        check(f'[{case}] paperclip path free to BOOT and RESET', not cov_ and all(
            lst and lst[0][0] < 0.06 and lst[0][1].startswith('ts-1185') for lst in ccn.values()),
              f"Ø1.0 clip from the back: overlaps {[(o['a'], o['b']) for o in cov_]}; nearest {ccn}; depth from the "
              f"cover back {G.KEYS_P['Key3'][2] + dz - G.Z_BACK:.2f} (v2 {G.KEYS_P['Key3'][2] + dz + 11.78:.2f}: a "
              f"paperclip reaches ~30)")
        tube_gap = (G.KEYS_P['Key3'][2] + dz) - G.TUBE_TOP
        check(f'[{case}] guide tube end behind the plunger', tube_gap >= 0.35, f"gap {tube_gap:.3f}")
    # ---- printed parts, plug, keys (nominal)
    pe = 6.0
    quad = [(G.USB_P[1], G.USB_ZC - 3.5), (G.USB_P[1], G.USB_ZC + 3.5), (F.Y_PLUG_END, G.USB_ZC + 3.5),
            (F.Y_PLUG_END, G.USB_ZC - 3.5)]
    cmds = [{"command": "sketch.create", "params": {"plane": "YZ", "offset": f"{-pe} mm", "name": "plug_sk"}},
            {"command": "sketch.line", "params": {"points": [[VV.fx(v) for v in G.p2w((0, a, b))[1:]] for a, b in quad],
                                                  "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"distance": f"{2 * pe} mm", "operation": "new",
                                                    "body_name": "plug_env", "name": "PlugEnv"}},
            {"command": "inspect.clearance", "params": {"bodies": PRINTED + [LENS], "against": PRINTED,
                                                        "clearance": 0.5, "nearest": 3}},
            {"command": "inspect.clearance", "params": {"bodies": ["plug_env"], "against": [BEZ, COV, STD] + board,
                                                        "clearance": 0.6, "nearest": 4}},
            {"command": "model.faces", "params": {"body": COV}}] + \
        [{"command": "model.faces", "params": {"body": n}} for n in keys]
    r = run_on(cmds, 'parts')
    k0 = len(cmds) - (3 + len(keys))
    cp, cpl, fcov = r[k0:k0 + 3]
    fkeys = r[k0 + 3:]
    ovp = [o for o in cp.get('overlaps', []) if o['a'] != o['b'] and LENS not in (o['a'], o['b'])]
    check('printed parts do not overlap', not ovp and cp.get('unchecked_count', 0) == 0,
          f"overlaps {[(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in ovp]}")
    mp = nearest_map(cp)
    s_ = pair(mp, BEZ, STD)
    check('puck rests in the socket (drawn gap)', abs(s_ - V['sock_gap']) < 0.01, f"bezel / stand {s_}")
    sc_ = pair(mp, COV, STD)
    check('cover tongues clear the socket floor (recess)', sc_ >= V['sock_gap'] - 0.001, f"cover / stand {sc_:.3f}")
    bc = pair(mp, BEZ, COV)
    check('cover barbs on the groove catch face', bc < 0.005, f"bezel / cover {bc} (barb back faces on z_P {G.GRV_Z0:.2f})")
    gm = pair(mp, MOD, STD)
    info("module + button plate beside the stand", f"module / stand {gm:.1f}, button plate / stand {pair(mp, BPL, STD):.1f} mm "
         f"(parked {VF['mod_dx']} to +X; where it stands on the desk is the user's choice)")
    pn = {e['body']: e['distance_mm'] for e in cpl.get('nearest', {}).get('plug_env', [])}
    usb = [n for n in board if n.startswith('698b116')]
    bad = [o for o in cpl.get('overlaps', []) if o['a'] not in usb and o['b'] not in usb]
    gaps = {k[:12]: round(v, 3) for k, v in pn.items() if k in (BEZ, COV, STD)}
    check(f'USB-C plug + overmould envelope 12 x 7 x {F.PLUG_L} in the stand slot, gap >= 0.25',
          not bad and gaps and min(gaps.values()) >= 0.25,
          f"overlaps {[(o['a'], o['b']) for o in bad]}; gaps to printed parts {gaps} (slot {VF['slot_w']} wide, "
          f"{VF['slot_clr']} over/under the 7 mm body)")
    holes = [f for f in fcov['faces'] if f.get('surface_type') == 'cylinder' and f.get('cylinder')
             and abs(f['cylinder']['radius'] - V['pin_d'] / 2) < 1e-3]
    for fk in fkeys:
        top = max((f for f in fk['faces'] if f.get('surface_type') == 'plane' and f.get('plane_normal')
                   and abs(f['area'] - 1.6) < 0.05), key=lambda f: -sum(a * b for a, b in zip(f['plane_normal'], zp_w)))
        t = top['centroid']
        dmin = 99
        for h in holes:
            o, a = h['cylinder']['origin'], h['cylinder']['axis']
            d = [t[i] - o[i] for i in range(3)]
            pr = sum(d[i] * a[i] for i in range(3))
            dmin = min(dmin, math.sqrt(max(0.0, sum(x * x for x in d) - pr * pr)))
        check(f"{'BOOT' if t[0] > 0 else 'RESET'} paperclip hole over its plunger", dmin < 0.02,
              f"hole axis to plunger centre {dmin:.4f} mm")
    check('2 paperclip holes', len(holes) == 2, f"{len(holes)} Ø{V['pin_d']} holes in the cover")
    # ---- analytic (snap, tongues, viewing, walls): the v2 numbers, geometry unchanged at the new depth
    tA, LA, dA = V['arm_t'], V['arm_len'] - V['barb_len'] / 2, V['barb_h'] - V['cov_clr']
    eps = 1.5 * tA * dA / LA ** 2
    check('snap arm strain <= 2.5 % (PLA, arms as v2)', eps <= 0.025, f"eps {eps * 100:.2f} %")
    Lt, tt = V['tng_len'], V['tng_t']
    d_hi = G.NUB_TIP - G.Z_PCB_BACK_THICK
    eps_t = 3 * d_hi * (tt / 2) / Lt ** 2
    check('spring tongue strain <= 2.5 % at the thickest stack (nub tip at the v2 height)', eps_t <= 0.025,
          f"eps {eps_t * 100:.2f} % (d {d_hi:.2f})")
    post_m = VF['post_l'] * V['tng_w'] * (F.Z_POST - (F.Z_BACK + tt - 0.3)) / 1000 * PLA
    info('nub posts on the tongue tips', f"{VF['post_l']} x {V['tng_w']} x {F.Z_POST - (F.Z_BACK + tt - 0.3):.2f} each "
         f"({post_m:.3f} g): the tongue spring (length, thickness) is v2's; the post only carries the nub to the "
         f"v2 height (stiff: {F.Z_POST - (F.Z_BACK + tt - 0.3):.1f} / {VF['post_l']} = "
         f"{(F.Z_POST - (F.Z_BACK + tt - 0.3)) / VF['post_l']:.1f}:1 along the tongue, the tongue "
         f"width {V['tng_w']} across)")
    walls = {'bezel at the groove': V['puck_r'] - G.R_GRV, 'bezel at the FPC notch': V['puck_r'] - G.R_FPC,
             'lip': V['lip_t'], 'cover': V['cov_t'], 'tongue': V['tng_t'],
             'stand socket side wall': VF['st_w'] / 2 - (V['puck_r'] + V['sock_clr'])}
    check('walls >= 0.9 (tongue a 0.9 layer stack); stand socket side wall >= 1.2',
          min(walls.values()) >= 0.9 - 1e-6 and walls['stand socket side wall'] >= 1.2 - 1e-9,
          ', '.join(f"{k} {v:.3f}" for k, v in walls.items()))
    return board


# ---------------------------------------------------------------------------------------------- 4. USB-C cable
def cable_pts(R):
    """W centreline points (x 0) of the cable: overmould end E, the bend of radius R down to its low point, straight
    back past the foot plate's rear edge"""
    arc = F.cable_arc(R, 24)
    low = arc[-1]
    return [(0.0, y, z) for y, z in arc] + [(0.0, H.PY1 + 12.0, low[1])]


def plug_prism(name, py0, py1, pz0, pz1):
    """12 wide (x) envelope over a P (y, z) rectangle, as a W prism"""
    quad = [(py0, pz0), (py0, pz1), (py1, pz1), (py1, pz0)]
    return [{"command": "sketch.create", "params": {"plane": "YZ", "offset": "-6 mm", "name": name + "_sk"}},
            {"command": "sketch.line", "params": {"points": [[VV.fx(v) for v in G.p2w((0, a, b))[1:]] for a, b in quad],
                                                  "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"distance": "12 mm", "operation": "new", "body_name": name,
                                                    "name": name}}]


def cable_checks(board):
    d = VF['usb_cab_d']
    cmds, names = [], {}
    for tag, R in (('r15', VF['usb_cab_r']), ('rmax', H.R_MAX - 0.02)):
        pts = cable_pts(R)
        names[tag] = []
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            nm = f'cab_{tag}_{i:02d}'
            cmds.append(seg_w(nm, d, a, b))
            names[tag].append(nm)
    # plug paths from the FRONT with the stand stuck down: (a) the puck with the plug in it, moved out along +z_P
    # (the plug sweeps from its seat to 20 in front of the display plane); (b) the plug alone pulled ENGAGE down its
    # axis off the receptacle, then out along +z_P. One envelope covers both: P y from the mouth to the overmould end
    # pulled ENGAGE, P z from the plug's back face to +20.
    zb, zf = G.USB_ZC - 3.5, G.USB_ZC + 3.5
    cmds += plug_prism('plug_path', G.USB_P[1] - 0.5, F.Y_PLUG_END - ENGAGE, zb, 20.0)
    # the old way in (from below, v2f / v2g) for comparison: now under the table / the front tape land
    yp_low = (H.Z_TABLE - 2.0 - F.HC - G.S * G.USB_ZC) / G.C
    cmds += plug_prism('plug_below', G.USB_P[1] - 0.5, yp_low, zb, zf)
    allc = names['r15'] + names['rmax']
    cmds += [{"command": "inspect.clearance", "params": {"bodies": allc, "against": [STD, BEZ, COV],
                                                         "clearance": 3.0, "nearest": 1}},
             {"command": "inspect.interference", "params": {"bodies": allc + ['plug_path'], "against": [STD]}},
             {"command": "inspect.clearance", "params": {"bodies": ['plug_path'], "against": [STD], "clearance": 1.0,
                                                         "nearest": 1}},
             {"command": "inspect.interference", "params": {"bodies": ['plug_below'], "against": [STD]}}]
    r = run_on(cmds, 'cable')
    cl, it, cp, ib = r[-4:]
    m = VV.nearest_map(cl)
    g = {tag: min(nearest_of(m, nm)[0] for nm in lst) for tag, lst in names.items()}
    ov = [(o['a'], o['b']) for o in cl.get('overlaps', [])] + [(i['a'], i['b']) for i in it.get('interferences', [])]
    unc = cl.get('unchecked_count', 0) + len(it.get('unchecked', []) or [])
    arc_g = {tag: min(nearest_of(m, nm)[0] for nm in lst[:-1]) for tag, lst in names.items()}
    run_g = {tag: nearest_of(m, lst[-1])[0] for tag, lst in names.items()}
    check(f'USB-C cable Ø{d} bent at R{VF["usb_cab_r"]:.0f} (minimum) and at R{H.R_MAX:.2f} (largest that reaches the '
          f'table) free in the stand: plug slot, cable slot, out of the back through block and plate',
          not ov and unc == 0 and min(g.values()) >= 1.0,
          f"overlaps {ov}, unchecked {unc}; min gap R15 bend {arc_g['r15']:.3f}, its run in the slot "
          f"{run_g['r15']:.3f}; R{H.R_MAX:.1f} bend {arc_g['rmax']:.3f}, its run on the table {run_g['rmax']:.3f} (roof "
          f"z {H.CH_ROOF} sized for 1.0 above the cable where it leaves the plug slot: needs {H.CH_ROOF_NEED}; any bend "
          f"between the two lies between them: circles tangent at the overmould end E {tuple(round(v, 2) for v in H.E_YZ)})")
    nslot = len([c for c in segment(json.load(open(JS)), STD) if c['params'].get('name') == 'StandCableSlot'])
    check('cable slot: one straight box through the block and the foot plate, open at the bottom (table) and out of '
          'the back of the plate', nslot == 1 and H.CH_W2 * 2 >= d + 8.0 and H.CH_Y0 < H.YF
          and H.CH_ROOF >= H.CH_ROOF_NEED,
          f"StandCableSlot {2 * H.CH_W2:.1f} wide (Ø{d} cable: {H.CH_W2 - d / 2:.1f} each side), z {H.Z_TABLE - 0.5} .. "
          f"{H.CH_ROOF} (through the plate bottom), y {H.CH_Y0} .. {H.PY1 + 0.5} (from in front of the block face "
          f"{H.YF} out through the plate's rear edge {H.PY1}); the volume it removes is checked in the stand section")
    low15 = H.C15[1] - VF['usb_cab_r'] - d / 2
    lowmax = H.CMX[1] - H.R_MAX - d / 2
    check('table plane: the cable reaches the table without being forced (R15 bend above it, largest bend on it)',
          low15 >= H.Z_TABLE - 1e-6 and abs(lowmax - H.Z_TABLE) < 1e-6,
          f"table z {H.Z_TABLE} (plate bottom, tape ignored: it only raises the stand); R15 cable bottom z {low15:.2f} "
          f"({low15 - H.Z_TABLE:.2f} above the table, drops onto it in the channel / behind the stand); R{H.R_MAX:.2f} "
          f"cable bottom z {lowmax:.2f} (on the table); display centre {F.HC - H.Z_TABLE:.1f} above the table = exact fit "
          f"{H.HC_EXACT_TABLE:.2f} + margin {F.HC - H.Z_TABLE - H.HC_EXACT_TABLE:.2f}; 71.0 (the brief) would leave the "
          f"R15 bend {H.HC_EXACT_TABLE - 71.0:.2f} below the table")
    gp = VV.pair(VV.nearest_map(cp), 'plug_path', STD)
    check('USB-C plug in and out from the FRONT with the stand stuck down (puck with the plug in, or the plug alone '
          f'pulled {ENGAGE} off the receptacle)', not cp.get('overlaps') and gp >= 0.25,
          f"12 x 7 envelope from the seat to z_P +20 (in front of the display plane), P y {G.USB_P[1] - 0.5:.1f} .. "
          f"{F.Y_PLUG_END - ENGAGE:.1f}: min gap {gp:.3f} (slot sides 1.0, behind the plug {G.USB_ZC - 3.5 - F.SLOT_Z[0]:.2f}"
          f"); nothing of the stand in front of the plug (slot opened to z_P {H.VH['plug_open']})")
    bl = sum(i_.get('volume_mm3', 0) for i_ in ib.get('interferences', []))
    info('plug path from below (v2f / v2g way in)', f"blocked by the front tape land: plug envelope down the axis to z "
         f"{H.Z_TABLE - 2.0} overlaps the plate {bl:.1f} mm3 (and the table is there); with the stand stuck down the plug "
         f"goes in from the front (check above)")
    info('cable route choice', f"out of the BACK, through the plate (open channel): the plug points {V['tilt']:.0f} deg "
         f"forward of straight down, so the cable turns {270 - F.A0:.0f} deg to run back (as v2f / v2g; my assumption)")


# ---------------------------------------------------------------------------------------------- 5. STOP lead
def lead_pts():
    """W points of the 12-wire bundle axis: from an assumed header spot behind the PCB along the free layer to the
    cover hole, out along -z_P, over the stand top and its top-back edge, down the plain back face to the foot plate,
    back over the plate and out behind"""
    zc = F.Z_COV_IN + 0.3 + F.BUNDLE_D / 2                      # bundle centre in the layer 0.3 off the cover face
    h0 = LEAD_START
    p_hole = (F.HOLE_C[0], F.HOLE_C[1])
    a = G.p2w((h0[0], h0[1], zc))
    b = G.p2w((p_hole[0], p_hole[1], zc))
    c = G.p2w((p_hole[0], p_hole[1], F.Z_BACK - 2.5))
    R_l = F.BUNDLE_D / 2 + 0.8                            # over the top-back edge (chords at 15 deg sag 0.03)
    yc, zc_ = H.YB, H.H_TOP
    over = [(0.0, yc + R_l * math.cos(t_ * DEG), zc_ + R_l * math.sin(t_ * DEG)) for t_ in range(90, -1, -15)]
    f = (0.0, over[-1][1], H.PLATE_TOP + F.BUNDLE_D / 2 + 0.4)
    g = (0.0, H.PY1 + 12.0, f[2])
    return [a, b, c] + over + [f, g], zc


LEAD_START = (-8.0, -1.5)    # assumed: the SH1.0 header position is not in the LIB-0031 STEP (NEEDS CHECK); this is
#                              the free area left of the board centre; the bundle may start anywhere in the layer


def lead_checks(board):
    pts, zc = lead_pts()
    names = [f'lead_{i}' for i in range(len(pts) - 1)]
    cmds = []
    dz = VV.CASES['thick']
    t = [VV.fx(dz * v, 9) for v in G.p2w_dir((0, 0, 1))]
    cmds.append({"command": "occurrence.move", "params": {"occurrence": f"{B.OCC}:1", "space": "world",
                                                          "matrix": [[1, 0, 0, t[0]], [0, 1, 0, t[1]], [0, 0, 1, t[2]]],
                                                          "move_grounded": True}})
    for nm, a, b in zip(names, pts, pts[1:]):
        cmds.append(seg_w(nm, F.BUNDLE_D, a, b))
    against = [BEZ, COV, STD] + board
    cmds += [{"command": "inspect.clearance", "params": {"bodies": names, "against": against, "clearance": 1.5,
                                                         "nearest": 3}},
             {"command": "inspect.interference", "params": {"bodies": names, "against": against}}]
    r = run_on(cmds, 'lead')
    cl, it = r[-2:]
    m = VV.nearest_map(cl)
    ov = [(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in cl.get('overlaps', [])]
    iv = [(i['a'], i['b']) for i in it.get('interferences', [])]
    unc = cl.get('unchecked_count', 0) + len(it.get('unchecked', []) or [])
    gaps = {nm: (round(nearest_of(m, nm)[0], 3), nearest_of(m, nm)[1][:28]) for nm in names}
    c26 = min((d for (a, b), d in m.items() if any('C26' in x for x in (a, b))), default=None)
    check(f'STOP lead: {F.N_WIRES}-wire bundle Ø{F.BUNDLE_D} behind the PCB (thick panel stack), out of the cover hole, '
          f'over the stand top and down its back: free with the cover on and the board in',
          not ov and not iv and unc == 0 and min(g for g, _ in gaps.values()) >= 0.2,
          f"overlaps {ov}, exact {iv}, unchecked {unc}; nearest per segment {gaps}; layer z_P {zc - F.BUNDLE_D / 2:.2f} .. "
          f"{zc + F.BUNDLE_D / 2:.2f}; start at P {LEAD_START} (header position unknown: NEEDS CHECK)"
          + (f"; C26 nearest {c26:.2f}" if c26 is not None else ''))
    # free height behind the PCB (the bundle itself is checked in CAD above)
    free = F.FREE_THICK
    check('room behind the PCB for a standing SH1.0 plug and its wire bend (thick stack)',
          free >= F.SH_PLUG[2] + 2 * F.WIRE_D + 0.3,
          f"PCB back to the cover inner face {free:.2f} (v2 {free - F.DEEP:.2f}) >= plug {F.SH_PLUG[2]} standing on its "
          f"header + 2 x Ø{F.WIRE_D} wires bending over its top + 0.3 = {F.SH_PLUG[2] + 2 * F.WIRE_D + 0.3:.2f} (the "
          f"header's own height under the plug is not in the STEP: NEEDS CHECK)")
    # the hole: walls, position over the stand top, threading
    hole = F.hole_outline(24)
    slots = [G.tongue_slot(a, r - V['tng_len'])[0] for a, r, _ in G.TNG]
    tubes = [G.arc(x, y, V['tube_d'] / 2, 0, 360, 24) for x, y, _ in G.KEYS_P.values()]
    d_sl = min(poly_dist(hole, s_) for s_ in slots)
    d_tb = min(poly_dist(hole, t_) for t_ in tubes)
    d_rim = min(G.R_COV - math.hypot(*p) for p in hole)
    cross = any(inside(s_, p) for s_ in slots for p in hole) or any(inside(hole, p) for s_ in slots for p in s_)
    check('cover lead hole walls >= 1.2 (to the tongue slots, tube bases, rim)', not cross and min(d_sl, d_tb, d_rim) >= 1.2,
          f"hole {2 * (VF['hole_a'] + VF['hole_r']):.1f} x {2 * VF['hole_r']:.1f} at P {F.HOLE_C}: to the nearest "
          f"tongue slot {d_sl:.2f}, tube {d_tb:.2f}, rim {d_rim:.2f}")
    zlow = min(G.p2w((x, y, F.Z_BACK))[2] for x, y in hole)
    check('cover lead hole above the stand top (the lead leaves into free air)', zlow >= F.H_TOP + 1.0,
          f"lowest hole edge on the back face z_W {zlow:.2f} vs stand top {F.H_TOP} ({zlow - F.H_TOP:.2f} above)")
    hw, hh = 2 * (VF['hole_a'] + VF['hole_r']), 2 * VF['hole_r']
    sh_end = math.hypot(F.SH_PLUG[1] + 2 * F.SH_PLAY, F.SH_PLUG[2] + 2 * F.SH_PLAY)
    dp1 = F.DUPONT[0] + 0.4
    dp4 = 2 * F.DUPONT[0] + 0.4
    check('threading: Dupont ends (singly or 2 x 2) and the SH1.0 plug (end first) pass the hole',
          dp4 <= hh and sh_end <= hh and F.SH_PLUG[0] <= hw + 2.5,
          f"hole {hw:.1f} x {hh:.1f}; one Dupont housing {F.DUPONT[0]} square + 0.4 = {dp1:.1f}, a 2 x 2 block "
          f"{dp4:.1f} square; SH1.0 plug end-first section {F.SH_PLUG[1]} x {F.SH_PLUG[2]} + play: diagonal "
          f"{sh_end:.2f} < {hh:.1f} (only needed if the lead is threaded plug first)")
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:-1]))
    info('lead length (estimate)', f"header (assumed P {LEAD_START}; worst case far edge of the board +~20) to the stand "
         f"back on the desk ~{L:.0f} mm; then free air to the button module beside the stand (NEEDS CHECK)")


# ---------------------------------------------------------------------------------------------- 6. stand
def tool_cmds(seg, body):
    out = []
    for c in seg:
        c = json.loads(json.dumps(c).replace(body, 'RAW'))
        p = c['params']
        if c['command'] == 'component.metadata.set':
            continue
        if p.get('operation') == 'cut':
            p.pop('targets', None)
            p['operation'] = 'new'
            p['body_name'] = 'T_' + p['name']
        out.append(c)
    return out


def stand_checks(mb):
    seg = segment(json.load(open(JS)), STD)
    cmds = [c for c in tool_cmds(seg, STD) if c['command'] != 'component.create']
    cuts = [c['params']['name'] for c in seg if c['params'].get('operation') == 'cut']
    for n in cuts:
        cmds += [{"command": "solid.move", "params": {"bodies": ['T_' + n], "translate": [0, 0, 0], "copy": True,
                                                      "body_name": 'M_' + n, "name": 'M_' + n}},
                 {"command": "solid.combine", "params": {"target": 'M_' + n, "tools": ['RAW'], "operation": "intersect",
                                                         "keep_tools": True, "name": 'M_' + n + '_int'}}]
    cmds.append(box_w('BACK_SLAB', (-H.W2 - 1, H.W2 + 1), (H.YB, H.YB + 5.0), (H.PLATE_TOP + 0.5, H.H_TOP + 1.0)))
    cmds.append({"command": "inspect.clearance", "params": {"bodies": ['M_StandSocket', 'M_StandSocketRecess'],
                                                            "against": ['BACK_SLAB', 'M_StandCableSlot'],
                                                            "clearance": 25.0, "nearest": 2}})
    cmds.append({"command": "inspect.center_of_mass", "params": {"bodies": ['RAW'] + ['M_' + n for n in cuts]}})
    r = run_on(cmds, 'stand_walls', None)
    cl, cm = r[-2], r[-1]
    vols = {b['body']: b['volume'] for b in cm.get('bodies', [])}
    removed = {n: round(sum(v for k, v in vols.items() if k == 'M_' + n or k.startswith('M_' + n + ' (')), 2) for n in cuts}
    prof = H.stand_profile()
    a_prof = 0.5 * abs(sum(y0 * z1 - y1 * z0 for (y0, z0), (y1, z1) in zip(prof, prof[1:] + prof[:1])))
    po = H.plate_outline()
    a_pl = 0.5 * abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(po, po[1:] + po[:1])))
    bd = H.YB - H.YF
    ov_t = H.PLATE_TOP - 0.0                               # plate top above the block bottom (z 0): the overlap
    v_raw = a_prof * 2 * H.W2 + a_pl * H.VH['plate_t'] - bd * 2 * H.W2 * ov_t
    w = 2 * H.CH_W2
    v_slot = w * (bd * H.CH_ROOF + (H.PY1 - H.CH_Y0) * H.VH['plate_t'] - bd * ov_t)
    check('stand = block + plate (volume = profile area x width + plate - overlap); every cut removes material; the '
          'cable slot box cuts the block AND the plate from in front of the block out through the plate rear edge',
          abs(vols.get('RAW', 0) - v_raw) < 1.0 and all(v > 0.5 for v in removed.values())
          and abs(removed['StandCableSlot'] - v_slot) < 1.0,
          f"block + plate {vols.get('RAW', 0):.1f} mm3 (expected {v_raw:.1f}); cable slot inside them "
          f"{removed['StandCableSlot']:.1f} = {w} x ({bd} x {H.CH_ROOF} block + {H.PY1 - H.CH_Y0} x {H.VH['plate_t']} "
          f"plate - {bd} x {ov_t} overlap) = {v_slot:.1f} (so it is open through the plate bottom and its rear edge); "
          f"removed per cut {removed}")
    m = VV.nearest_map(cl)
    rb, sb = VV.pair(m, 'M_StandSocketRecess', 'BACK_SLAB'), VV.pair(m, 'M_StandSocket', 'BACK_SLAB')
    rc, sc_ = VV.pair(m, 'M_StandSocketRecess', 'M_StandCableSlot'), VV.pair(m, 'M_StandSocket', 'M_StandCableSlot')
    side = H.W2 - H.CH_W2
    check('stand walls >= 1.2: behind the socket recess / socket (back face), cable slot roof to the socket, beside '
          'the plug / cable slot, foot plate', min(rb, sb, H.BACK_WALL, rc, sc_, side, H.VH['plate_t']) >= 1.2 - 1e-6
          and not cl.get('unchecked_count'),
          f"recess to the back face {rb:.2f} (perpendicular to the recess floor at the top-back edge {H.BACK_WALL}), "
          f"socket to the back face {sb:.2f}; cable slot roof to the recess {rc:.2f}, to the socket {sc_:.2f}; side legs "
          f"beside the slot {side:.1f}; plate {H.VH['plate_t']}; socket side wall {H.W2 - V['puck_r'] - V['sock_clr']:.2f} "
          f"(puck section)")
    # stands by itself before it is taped (CoM over the plate) and how little it takes to tip it untaped
    g = json.load(open(SLICED_SRC)) if os.path.exists(SLICED_SRC) else {}
    items = []
    for pn in (H.STAND, H.BEZEL, H.COVER):
        b = mb[parts.fname(pn)]
        items.append((g.get(pn) or b['volume_mm3'] / 1000 * PLA * 0.4, b['center_of_mass'][1]))
    items.append((VV.BOARD_G, G.p2w((0, 0, G.Z_PCB_FRONT))[1]))
    items.append((VV.PLUG_G, G.p2w((0, -35, G.USB_ZC))[1]))
    tot = sum(a for a, _ in items)
    yg = sum(a * y for a, y in items) / tot
    tap = G.p2w((0, B.ACTIVE_D / 2, G.Z_LENS_FRONT))
    Fv = [VV.TAP_N * -v for v in G.p2w_dir((0, 0, 1))]
    tipm = (tap[2] - H.Z_TABLE) * Fv[1] + (H.PY1 - tap[1]) * Fv[2]
    fac = tot / 1000 * 9.81 * (H.PY1 - yg) / tipm
    check('stands by itself on the table before taping (CoM over the foot plate)', H.PY0 + 5 < yg < H.PY1 - 5,
          f"stand + puck + board + plug {tot:.0f} g ({'slicer grams' if g.get(H.STAND) else 'solid x 0.4'}), CoM y "
          f"{yg:.1f} between the plate edges y {H.PY0} .. {H.PY1}")
    info('untaped, a 2 N tap tips it (why the tape)', f"tipping factor {fac:.2f} about the plate's rear edge for the v2 "
         f"2 N tap at the top of the image (v2g needed 1.5 with 38 coins); taped: no tipping requirement")


def grams():
    g = json.load(open(SLICED_SRC)) if os.path.exists(SLICED_SRC) else {}
    return {pn: g.get(pn) for pn in (H.STAND, H.BEZEL, H.COVER, H.BPLATE)}


# ---------------------------------------------------------------------------------------------- 7. module + plate
def module_plate_checks(mb):
    """module docked on the button plate exactly as on the v2 base / v2f foot: fit (rail play, latch pocket), plate
    clear of the module, plate walls; taped: no press stability checks"""
    dx = VF['mod_dx']
    rail = [(-G.rail_w(0.0) / 2, 0.0), (G.rail_w(0.0) / 2, 0.0), (G.rail_w(G.RAIL_TOP) / 2, G.RAIL_TOP),
            (-G.rail_w(G.RAIL_TOP) / 2, G.RAIL_TOP)]
    y_tng = V['rail_y0'] + V['tng_l'] + 1.0
    cmds = VV.prism_xz('rail_probe', y_tng, [(x + dx, z) for x, z in rail], V['tail_end'] - 1.0 - y_tng)
    cmds += [{"command": "inspect.interference", "params": {"bodies": [MOD], "against": [BPL]}},
             {"command": "inspect.clearance", "params": {"bodies": ['rail_probe'], "against": [BPL], "clearance": 0.5,
                                                         "nearest": 2}},
             {"command": "inspect.clearance", "params": {"bodies": [MOD], "against": [BPL], "clearance": 3.0,
                                                         "nearest": 2}}]
    r = run_on(cmds, 'bplate')
    it, crl, cmf = r[-3:]
    bad = [(i['a'], i['b'], round(i['volume_mm3'], 4)) for i in it.get('interferences', [])]
    gmin = VV.pair(VV.nearest_map(cmf), MOD, BPL)
    check('module docked on the button plate: no overlap (latch engaged)', not bad and not it.get('unchecked')
          and not cmf.get('overlaps') and not cmf.get('unchecked_count'),
          f"interferences {bad}; nearest module / plate {gmin:.3f} (the rail in the channel)")
    g = VV.pair(VV.nearest_map(crl), 'rail_probe', BPL)
    exp_g = V['mod_rail_clr'] * math.cos(math.atan(G.RAIL_K / 2))
    check('module rail in the plate channel: play as v2', abs(g - exp_g) < 0.01 and not crl.get('overlaps'),
          f"rail / channel min gap {g:.3f} = {exp_g:.3f} (v2 base value)")
    arm_x, pod_x = G.ARM_X[0], G.POD_X[0]
    gx = min(arm_x, pod_x) - H.VH['bp_x1']
    gy = G.BAR_Y[0] - H.BP_Y[1]
    check('button plate clear of the module outside the dock: pod / arm to the plate edge, rear bar stop play as v2',
          gx >= 1.0 and abs(gy - V['lat_play']) < 1e-9 and gmin >= 0.15,
          f"plate right edge x {H.VH['bp_x1']} vs pod / arm x {min(arm_x, pod_x)}: {gx:.1f}; plate rear face y "
          f"{H.BP_Y[1]} vs bar front {G.BAR_Y[0]}: {gy:.2f} (= lat_play: the bar stop as on the v2 base); CAD nearest "
          f"module / plate {gmin:.3f}")
    lp_wall = H.DK_W2 - (V['dt_w1'] / 2 + 0.3)
    lp_roof = V['tail_t'] - (G.RAIL_TOP + V['lat_h'] + V['lat_play'])
    ch_roof = V['tail_t'] - V['dt_h']
    fl_wall = H.DK_W2 - V['dt_w1'] / 2
    check('button plate walls >= 1.2: dock bar beside the latch pocket / channel, roofs, plate',
          min(lp_wall, lp_roof, ch_roof, fl_wall, H.VH['bp_t']) >= 1.2 - 1e-9,
          f"latch pocket to the dock bar side {lp_wall:.2f}, channel roof flank {fl_wall:.2f}, latch pocket roof "
          f"{lp_roof:.2f} and channel roof {ch_roof:.2f} (as the v2 base tail), plate {H.VH['bp_t']}")
    k = math.tan(math.atan((V['dt_w1'] - V['dt_w0']) / 2 / V['dt_h']))
    lift = V['mod_rail_clr'] / k
    info('tape thickness under the button plate', f"the plate's channel flanks lean {math.degrees(math.atan(k)):.1f} "
         f"deg: lifting the plate {lift:.2f} mm above the surface the module stands on closes the 0.2 rail play (rail "
         f"binds). Thin tape (<= 0.3) under the plate, or the same tape (liner left on) under the module")
    info('button press', "a press pushes the module back (+Y) onto the latch barb's 45 deg back face (v2 design); the "
         "plate is taped, so the latch, not friction, holds the module; the latch release force is not modelled "
         "(NEEDS PRINT TEST)")


# ---------------------------------------------------------------------------------------------- 8. islands
def island_checks():
    orient = json.load(open(os.path.join(ROOT, H.VDIR, 'print_orient.json')))
    for pn in (H.BEZEL, H.COVER, H.STAND, H.BTNMOD, H.BPLATE):
        stl = os.path.join(ROOT, H.VDIR, 'exports', parts.export(pn, H.REV, 'stl'))
        h = VV.sha(stl, 64)
        cache = os.path.join(ISL_CACHE, f"isl_{parts.fname(pn)}.log")
        shaf = os.path.join(ISL_CACHE, f"isl_{parts.fname(pn)}.sha")
        if os.path.exists(cache) and os.path.exists(shaf) and open(shaf).read().split()[0] == h \
                and 'EXIT 0' in open(cache).read():
            out, src = open(cache).read(), 'cached for this STL sha'
        else:
            rr = subprocess.run([sys.executable, 'tools/islands.py', stl] + [str(v) for v in orient[pn]], cwd=ROOT,
                                capture_output=True, text=True)
            out = rr.stdout + ('\nEXIT 0' if rr.returncode == 0 else f'\nEXIT {rr.returncode}')
            open(cache, 'w').write(out)
            open(shaf, 'w').write(h + '\n')
            src = 'run now'
        isl = [ln for ln in out.splitlines() if ln.startswith('island')]
        check(f'islands {pn} (bed-facing {orient[pn]})', 'EXIT 0' in out and not isl,
              f"{len(isl)} islands {isl[:3]} ({src}, stl sha {h[:16]})")


def main(argv):
    os.makedirs(ISL_CACHE, exist_ok=True)
    for nm in (BEZ, COV, MOD):                          # unchanged STLs: seed v2g's islands results (sha-checked)
        for ext in ('log', 'sha'):
            src = os.path.join(ISL_V2G, f"isl_{nm}.{ext}")
            if os.path.exists(src) and not os.path.exists(os.path.join(ISL_CACHE, os.path.basename(src))):
                shutil.copy2(src, ISL_CACHE)
    ev = json.loads(cli(['eval', SC]))
    mb = build_checks(ev)
    identity_checks()
    with as_v2f():
        board = puck_checks(ev, mb)
        cable_checks(board)
        lead_checks(board)
        stand_checks(mb)
    module_plate_checks(mb)
    if '--no-islands' not in argv:
        island_checks()
    n_chk = [r for r in results if r[1] is not None]
    n_ok = sum(1 for r in n_chk if r[1])
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write(f"# DESK-9009 verify, {cli(['--version']).strip()}\n")
        fh.write(f"# script sha {VV.sha(JS)}, sc sha {VV.sha(SC)}\n")
        for n_, ok, d in results:
            fh.write(f"{'INFO' if ok is None else ('PASS' if ok else 'FAIL')}  {n_}: {d}\n")
        fh.write(f"{n_ok}/{len(n_chk)} PASS\n")
    print(f"{n_ok}/{len(n_chk)} PASS -> {LOG}")
    return 0 if n_ok == len(n_chk) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
