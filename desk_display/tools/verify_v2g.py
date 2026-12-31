"""Verify desk display v2g (DESK-9008): v2f with the plain block stand DESK-0021 (one sloped socket face, open cable
slot underneath); bezel DESK-0017, cover DESK-0018, module DESK-0008 and foot DESK-0020 unchanged from v2f.

    python3 desk_display/tools/verify_v2g.py [--no-islands]

Derived from verify_v2f.py (same checks where they still apply); what changed:
1. Build: timeline, 5 printed parts closed, stand envelope, the stand is a plain block (7 planar faces before the cuts,
   no fillet / chamfer in its script segment, profile area x width = block volume).
2. Identity: DESK-0017 / 0018 / 0008 / 0020 script segments and STLs identical to v2f's (plus the v2f source checks:
   DESK-0008 = v2e's, bezel / cover against DESK-0013 / DESK-0005, foot dock = v2 base dock).
3. Puck checks as v2f (deeper puck in the stand, same socket).
4. USB-C: plug in, plug path up the slot, Ø4 cable on the R15 and the largest bend, run straight back in the open slot
   and out of the back face: clear of the stand by >= 1.0; the slot is open at the bottom along its whole length.
5. STOP lead: as v2f, over the stand's sharp top-back edge and down the plain back face.
6. Stand walls between every cut (tool bodies), coin bores to the outer faces, coins, tipping / sliding (slicer grams).
7. Module + foot as v2f.
8. Islands (cached by STL sha; v2f's cache seeds the unchanged parts).
Writes desk_display/v2g_simple-stand/cad/DESK-9008.verify.log ending "N/N PASS".  Run under a memory cap.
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
TMP = os.environ.get('DESK_TMP') or tempfile.mkdtemp(prefix='desk_verify2g_')
os.makedirs(TMP, exist_ok=True)
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2c as C2  # noqa: E402
import gen_v2f as F2F  # noqa: E402
import gen_v2g as F  # noqa: E402  (v2f constants + the v2g stand)
import verify_v2 as VV  # noqa: E402

V, VF = G.V, F.VF2
DEG = math.pi / 180
SC = os.path.join(ROOT, F.VDIR, 'cad', f"{parts.fname(F.ASSY)}.sc")
JS = SC[:-3] + '.json'
LOG = os.path.join(ROOT, F.VDIR, 'cad', 'DESK-9008.verify.log')
ISL_CACHE = os.path.join(ROOT, '.agent-state', '20261230-desk-v2g')
ISL_V2F = os.path.join(ROOT, '.agent-state', '20261230-desk-v2f')
V2F_DIR = F2F.VDIR
V2F_JS = os.path.join(ROOT, V2F_DIR, 'cad', 'DESK-9007_assy-desk-display-puck-v2f.json')
V2E_DIR = 'desk_display/v2e_ballast-lead'
V2E_JS = os.path.join(ROOT, V2E_DIR, 'cad', 'DESK-9006_assy-desk-display-puck-v2e.json')
BEZ, COV, STD = parts.fname(F.BEZEL), parts.fname(F.COVER), parts.fname(F.STAND)
MOD, FT = parts.fname(F.BTNMOD), parts.fname(F.FOOT)
PRINTED = [BEZ, COV, STD, MOD, FT]
LENS = G.LENS_BODY
FOOT_H, MU, PLA = VV.FOOT_H, VV.MU, VV.PLA
COIN = VV.COIN
BTN_N, PRESS_N = VV.BTN_N, 10.0           # actuation (v2) and the coordinator brief's "~10 N press on the button"
# Bambu Studio 2026-12-30, each part alone (docs/part_grams.json): printed grams used for the masses below
SLICED_G = {F.BEZEL: None, F.COVER: None, F.STAND: None, F.FOOT: None}
SLICED_SRC = os.path.join(ROOT, F.VDIR, 'docs', 'part_grams.json')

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
    w, y0, y1, h = bb['max'][0] - bb['min'][0], bb['min'][1], bb['max'][1], bb['max'][2]
    check('stand envelope', abs(w - VF['st_w']) < 0.01 and abs(y0 - VF['y_trunc']) < 0.01 and abs(y1 - F.Y_END) < 0.01
          and abs(h - F.H_TOP) < 0.01 and abs(bb['min'][2]) < 1e-6,
          f"W {w:.2f} (spec {VF['st_w']}), y {y0:.2f} .. {y1:.2f} (footprint {w:.1f} x {y1 - y0:.1f}), top {h:.2f} (spec "
          f"H_TOP {F.H_TOP}); display centre {F.HC} above the stand bottom ({F.HC - F.ZDESK:.1f} above the desk)")
    plain_block_checks(mb)
    return mb


def plain_block_checks(mb):
    """the user's 'plain block shape': before its cuts the stand is ONE prism of the 5-point profile (a rectangle with
    its front-top corner cut by the display-plane face): 7 planar faces, no fillet / chamfer / round in its segment"""
    seg = segment(json.load(open(JS)), STD)
    rounds = [c['params'].get('name') for c in seg if c['command'] in ('solid.fillet', 'solid.chamfer')]
    joins = [c['params'].get('name') for c in seg if c['params'].get('operation') == 'join']
    prof = F.stand_profile()
    area = 0.5 * abs(sum(y0 * z1 - y1 * z0 for (y0, z0), (y1, z1) in zip(prof, prof[1:] + prof[:1])))
    k = next(i for i, c in enumerate(seg) if c['command'] == 'solid.extrude' and c['params'].get('name') == 'StandBlock')
    cmds = [c for c in tool_cmds(seg[:k + 1], STD) if c['command'] != 'component.create']
    cmds.append({"command": "model.faces", "params": {"body": "RAW"}})
    r = run_on(cmds, 'plain', None)
    faces = r[-1]['faces']
    kinds = sorted({f.get('surface_type') for f in faces})
    vol_exp = area * VF['st_w']
    check('stand is a plain block: one 5-point prism (rectangle + one sloped socket face), no rounds, ribs or joins',
          not rounds and not joins and len(prof) == 5 and len(faces) == 7 and kinds == ['plane'],
          f"profile {[(round(y, 2), round(z, 2)) for y, z in prof]} (area {area:.1f} mm2 x width {VF['st_w']} = "
          f"{vol_exp / 1000:.2f} cm3 before cuts); {len(faces)} faces, types {kinds}; fillets/chamfers {rounds}, "
          f"joins {joins}; sloped face from z {F.Z_TRUNC} to the flat top at y {F.Y_TOPF} (25 deg, the display plane)")


# ---------------------------------------------------------------------------------------------- 2. identity
def identity_checks():
    cmds, c2e = json.load(open(JS)), json.load(open(V2E_JS))
    c2f = json.load(open(V2F_JS))
    for pn in (F.BEZEL, F.COVER, F.BTNMOD, F.FOOT):
        nm = parts.fname(pn)
        a_, b_ = (os.path.join(ROOT, d_, 'exports', parts.export(pn, 'X1', 'stl')) for d_ in (V2F_DIR, F.VDIR))
        same = segment(cmds, nm) == segment(c2f, nm) and open(a_, 'rb').read() == open(b_, 'rb').read()
        check(f'{pn} unchanged from v2f (same PN)', same,
              f"{len(segment(cmds, nm))} script commands identical to DESK-9007's; STL byte-identical (sha {VV.sha(b_)})")
    same_cmd = segment(cmds, MOD) == segment(c2e, MOD)
    f2, ff = (os.path.join(ROOT, d_, 'exports', parts.export(F.BTNMOD, 'X1', 'stl')) for d_ in (V2E_DIR, F.VDIR))
    check(f'{F.BTNMOD} unchanged from v2e', same_cmd and open(f2, 'rb').read() == open(ff, 'rb').read(),
          f"{len(segment(cmds, MOD))} script commands identical to DESK-9006's; STL byte-identical (sha {VV.sha(ff)})")
    # foot dock cuts = the v2 base's (same profile points / box ranges)
    v2 = json.load(open(os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.json")))
    sb, sf = segment(v2, parts.fname(G.BASE)), segment(cmds, FT)

    def find(seg, nm):
        return next(c for c in seg if c['params'].get('name') == nm)

    def lines(seg, nm):
        return next(seg[i + 1]['params']['points'] for i, c in enumerate(seg) if c['params'].get('name') == nm + '_sk')
    lp_v2, lp_f = find(sb, 'BaseLatchPocket')['params'], find(sf, 'FootLatchPocket')['params']
    same_lp = all(lp_v2[k] == lp_f[k] for k in ('length', 'width', 'height', 'center'))
    same_dt = lines(sb, 'BaseDovetail') == lines(sf, 'FootDovetail')
    check(f'{F.FOOT} dock = the v2 base dock (DESK-0008 fits as in v2)', same_lp and same_dt,
          f"dovetail profile {lines(sf, 'FootDovetail')} = BaseDovetail's; latch pocket box {lp_f['center']} "
          f"{lp_f['length']} x {lp_f['width']} x {lp_f['height']} = BaseLatchPocket's (module W frame, same HC 51)")

    # bezel and cover against their sources (STEPs in the puck frame), one scratch design
    stp = {k: os.path.join(ROOT, d_, 'exports', parts.export(pn, 'X1', 'step')) for k, d_, pn in
           (('b13', C2.VDIR, C2.BEZEL), ('b17', F.VDIR, F.BEZEL), ('c05', G.VDIR, G.COVER), ('c18', F.VDIR, F.COVER))}
    js_, sc_ = os.path.join(TMP, 'id.json'), os.path.join(TMP, 'id.sc')
    json.dump([{"command": "file.insert_step", "params": {"path": p, "name": k}} for k, p in stp.items()], open(js_, 'w'))
    cli(['run', js_, '--save', sc_])
    nb = [b['name'] for b in json.loads(cli(['eval', sc_]))['bodies']]
    b13, b17, c05, c18 = nb
    cmds = [{"command": "occurrence.move", "params": {"occurrence": "c05:1", "space": "world",
                                                      "matrix": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -F.DEEP]],
                                                      "move_grounded": True}}]
    zs0 = G.Z_COV_IN                                   # old cover face: the bezel in front of it must be unchanged
    cmds.append(box_w('FRONT_SLAB', (-30, 30), (-30, 30), (zs0, 1.0)))

    def copy_op(src, tool, name, op='intersect'):
        return [{"command": "solid.move", "params": {"bodies": [src], "translate": [0, 0, 0], "copy": True,
                                                     "body_name": name, "name": name}},
                {"command": "solid.combine", "params": {"target": name, "tools": [tool], "operation": op,
                                                        "keep_tools": True, "name": name + '_op'}}]
    cmds += copy_op(b17, b13, 'I_B') + copy_op(c05, c18, 'C_LOST', 'cut') + copy_op(b17, 'FRONT_SLAB', 'S_NEW') + \
        copy_op(b13, 'FRONT_SLAB', 'S_OLD') + copy_op('I_B', 'FRONT_SLAB', 'S_I')
    sc2 = os.path.join(TMP, 'id2.sc')
    json.dump(cmds, open(os.path.join(TMP, 'id_chk.json'), 'w'))
    cli(['run', os.path.join(TMP, 'id_chk.json'), '--in', sc_, '--save', sc2])
    ev2 = json.loads(cli(['eval', sc2]))

    def vol(n):                                       # a boolean result may come back as several lumps "n (k)"
        return sum(b['volume_mm3'] for b in ev2['bodies'] if b['name'] == n or b['name'].startswith(n + ' ('))
    vb13, vb17, vc05, vc18 = vol(b13), vol(b17), vol(c05), vol(c18)
    vib = vol('I_B')
    sn, so, si = vol('S_NEW'), vol('S_OLD'), vol('S_I')
    check(f'{F.BEZEL} = {F.SRC_BEZEL} with a deeper back (front, lens seat, ribs, tab pocket untouched)',
          vb13 - vib < 0.01 and abs(sn - so) < 0.01 and abs(si - so) < 0.01,
          f"DESK-0013 material missing in DESK-0017 {vb13 - vib:.4f} mm3; in front of z_P {zs0} (the old cover face) "
          f"DESK-0017 {sn:.3f} = DESK-0013 {so:.3f} = their overlap {si:.3f} mm3 (same solid); added behind it "
          f"{vb17 - vib:.1f} mm3 (old groove filled, shell, groove, release holes and notches continued {F.DEEP} back)")
    hole = F.hole_outline()
    hole_a = 0.5 * abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(hole, hole[1:] + hole[:1])))
    exp_lost = hole_a * V['cov_t']
    r_n = V['nub_d'] / 2
    post_a = VF['post_l'] * V['tng_w']
    exp_post = (post_a - math.pi * r_n ** 2) * (F.Z_POST - (F.Z_BACK + V['tng_t']))   # beside the moved v2 nub
    exp_nub = math.pi * r_n ** 2 * F.DEEP                                              # nub tip back at the v2 height
    exp_tube = math.pi / 4 * (V['tube_d'] ** 2 - V['pin_d'] ** 2) * F.DEEP              # tubes longer by DEEP
    exp_add = 4 * exp_post + 4 * exp_nub + 2 * exp_tube
    # (the intersection of the two covers is refused by the kernel: coincident faces; old minus new works, and the
    #  added volume follows from the two part volumes: added = V(new) - V(old) + lost)
    lost_c = vol('C_LOST')
    add_c = vc18 - vc05 + lost_c
    check(f'{F.COVER} = {F.SRC_COVER} moved back {F.DEEP} - the lead hole + nub posts, nub tips and longer tubes '
          f'(plate, snap arms, barbs, tongues as v2)', abs(lost_c - exp_lost) < 0.05 and abs(add_c - exp_add) < 0.2,
          f"DESK-0005 (moved) material missing in DESK-0018 {lost_c:.3f} mm3 = lead hole {hole_a:.3f} mm2 x plate "
          f"{V['cov_t']} = {exp_lost:.3f}; added {add_c:.3f} = 4 posts x {exp_post:.3f} + 4 nub tips x {exp_nub:.3f} + "
          f"2 tubes x {exp_tube:.3f} = {exp_add:.3f} (nothing else differs)")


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
    info('module + foot beside the stand', f"module / stand {gm:.1f}, foot / stand {pair(mp, FT, STD):.1f} mm "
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
    back to past the stand's rear end"""
    arc = F.cable_arc(R, 24)
    low = arc[-1]
    return [(0.0, y, z) for y, z in arc] + [(0.0, F.Y_END + 12.0, low[1])]


def cable_checks(board):
    d = VF['usb_cab_d']
    cmds, names = [], {}
    for tag, R in (('r15', VF['usb_cab_r']), ('rmax', F.R_MAX - 0.02)):
        pts = cable_pts(R)
        names[tag] = []
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            nm = f'cab_{tag}_{i:02d}'
            cmds.append(seg_w(nm, d, a, b))
            names[tag].append(nm)
    # insertion path: the 12 x 7 plug pushed up the slot from below the stand (P y from the mouth down to z_W -3)
    yp_low = (-3.0 - F.HC - G.S * G.USB_ZC) / G.C
    quad = [(G.USB_P[1] - 0.5, G.USB_ZC - 3.5), (G.USB_P[1] - 0.5, G.USB_ZC + 3.5), (yp_low, G.USB_ZC + 3.5),
            (yp_low, G.USB_ZC - 3.5)]
    cmds += [{"command": "sketch.create", "params": {"plane": "YZ", "offset": "-6 mm", "name": "ins_sk"}},
             {"command": "sketch.line", "params": {"points": [[VV.fx(v) for v in G.p2w((0, a, b))[1:]] for a, b in quad],
                                                   "closed": True}},
             {"command": "sketch.finish", "params": {}},
             {"command": "solid.extrude", "params": {"distance": "12 mm", "operation": "new", "body_name": "plug_path",
                                                     "name": "PlugPath"}}]
    allc = names['r15'] + names['rmax']
    cmds += [{"command": "inspect.clearance", "params": {"bodies": allc, "against": [STD, BEZ, COV],
                                                         "clearance": 3.0, "nearest": 1}},
             {"command": "inspect.interference", "params": {"bodies": allc + ['plug_path'], "against": [STD]}},
             {"command": "inspect.clearance", "params": {"bodies": ['plug_path'], "against": [STD], "clearance": 1.0,
                                                         "nearest": 1}}]
    r = run_on(cmds, 'cable')
    cl, it, cp = r[-3:]
    m = VV.nearest_map(cl)
    g = {tag: min(nearest_of(m, nm)[0] for nm in lst) for tag, lst in names.items()}
    ov = [(o['a'], o['b']) for o in cl.get('overlaps', [])] + [(i['a'], i['b']) for i in it.get('interferences', [])]
    unc = cl.get('unchecked_count', 0) + len(it.get('unchecked', []) or [])
    arc_g = {tag: min(nearest_of(m, nm)[0] for nm in lst[:-1]) for tag, lst in names.items()}
    run_g = {tag: nearest_of(m, lst[-1])[0] for tag, lst in names.items()}
    check(f'USB-C cable Ø{d} bent at R{VF["usb_cab_r"]:.0f} (minimum) and at R{F.R_MAX:.2f} (largest that reaches the '
          f'desk) free in the stand: plug slot, open cable slot, out of the back', not ov and unc == 0 and
          min(g.values()) >= 1.0,
          f"overlaps {ov}, unchecked {unc}; min gap R15 bend {arc_g['r15']:.3f}, its run in the slot "
          f"{run_g['r15']:.3f}; R{F.R_MAX:.1f} bend {arc_g['rmax']:.3f}, its run on the desk {run_g['rmax']:.3f} (roof "
          f"z {F.CH_ROOF} sized for 1.0 above the cable where it leaves the plug slot: needs {F.CH_ROOF_NEED}; any bend "
          f"between the two lies between them: circles tangent at the overmould end E {tuple(round(v, 2) for v in F.E_YZ)})")
    open_ok = (F.CH_W2 * 2 >= d + 2 * 4.0 and F.CH_Y0 <= F.PLUG_REAR_Y0 and F.YB + 0.5 > F.YB
               and F.CH_ROOF >= F.CH_ROOF_NEED)
    check('cable slot: one straight box, open at the bottom over its whole length and out of the back face; the cable '
          'drops in from below', open_ok and len([c for c in segment(json.load(open(JS)), STD)
                                                  if c['params'].get('name') == 'StandCableSlot']) == 1,
          f"StandCableSlot {2 * F.CH_W2:.1f} wide (Ø{d} cable: {F.CH_W2 - d / 2:.1f} each side), z -0.5 .. {F.CH_ROOF} "
          f"(through the bed face), y {F.CH_Y0} .. {F.YB + 0.5} (from the plug slot's rear edge on the bed, "
          f"{F.PLUG_REAR_Y0}, through the back face {F.YB}); same width as the plug slot (one opening, no step); its "
          f"volume inside the block is checked in the stand section")
    low15 = F.C15[1] - VF['usb_cab_r'] - d / 2
    lowmax = F.CMX[1] - F.R_MAX - d / 2
    check('desk plane: the cable reaches the desk without being forced (R15 bend above it, largest bend on it)',
          low15 >= F.ZDESK - 1e-6 and abs(lowmax - F.ZDESK) < 1e-6,
          f"desk z {F.ZDESK} (under 2.5 bump-ons); R15 cable bottom z {low15:.2f} ({low15 - F.ZDESK:.2f} above the "
          f"desk, runs out of the back of the slot and drops onto the desk behind the stand); R{F.R_MAX:.2f} cable bottom z "
          f"{lowmax:.2f} (on the desk); overmould end E z {F.E_YZ[1]:.2f}; display centre HC {F.HC} = exact fit "
          f"{F.HC_EXACT:.2f} + margin {F.HC - F.HC_EXACT:.2f}")
    gp = VV.pair(VV.nearest_map(cp), 'plug_path', STD)
    check('USB-C plug goes in from below: path up the slot free', not cp.get('overlaps') and gp >= 0.25,
          f"12 x 7 envelope from z_W -3 (under the stand) up the plug axis to the receptacle: min gap {gp:.3f} "
          f"(the slot opens through the front face and the bottom); then the cable bends back and drops into the "
          f"{2 * F.CH_W2:.0f} wide cable slot (open at the bottom)")
    info('cable route choice', f"out of the BACK (open slot under the stand, as v2f): the plug points {V['tilt']:.0f} deg forward of "
         f"straight down, so the cable turns {270 - F.A0:.0f} deg to run back (needs HC {F.HC_EXACT:.1f}); a side exit "
         f"(90 deg turn) would need HC ~62 and a forward exit ~57, but those leave the cable on the desk beside or in "
         f"front of the display. Back keeps it out of the way, toward the computer (my assumption, not a user decision)")


# ---------------------------------------------------------------------------------------------- 5. STOP lead
def lead_pts():
    """W points of the 12-wire bundle axis: from an assumed header spot behind the PCB along the free layer to the
    cover hole, out along -z_P, over the stand top and its sharp top-back edge, down the plain back face to the desk,
    out behind"""
    zc = F.Z_COV_IN + 0.3 + F.BUNDLE_D / 2                      # bundle centre in the layer 0.3 off the cover face
    h0 = LEAD_START
    p_hole = (F.HOLE_C[0], F.HOLE_C[1])
    a = G.p2w((h0[0], h0[1], zc))
    b = G.p2w((p_hole[0], p_hole[1], zc))
    c = G.p2w((p_hole[0], p_hole[1], F.Z_BACK - 2.5))
    R_l = F.BUNDLE_D / 2 + 0.8                            # over the sharp top-back edge (chords at 15 deg sag 0.03)
    yc, zc_ = F.YB, F.H_TOP
    over = [(0.0, yc + R_l * math.cos(t_ * DEG), zc_ + R_l * math.sin(t_ * DEG)) for t_ in range(90, -1, -15)]
    f = (0.0, over[-1][1], F.ZDESK + F.BUNDLE_D / 2 + 0.4)
    g = (0.0, F.Y_END + 12.0, f[2])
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


def stand_checks():
    seg = segment(json.load(open(JS)), STD)
    cmds = [c for c in tool_cmds(seg, STD) if c['command'] != 'component.create']
    cuts = [c['params']['name'] for c in seg if c['params'].get('operation') == 'cut']
    for n in cuts:
        cmds += [{"command": "solid.move", "params": {"bodies": ['T_' + n], "translate": [0, 0, 0], "copy": True,
                                                      "body_name": 'M_' + n, "name": 'M_' + n}},
                 {"command": "solid.combine", "params": {"target": 'M_' + n, "tools": ['RAW'], "operation": "intersect",
                                                         "keep_tools": True, "name": 'M_' + n + '_int'}}]
    bores = ['StandCoinBoreR', 'StandCoinBoreL', 'StandCoinBoreBack']
    others = [n for n in cuts if n not in bores]
    pairs = [(a, b) for i, a in enumerate(bores) for b in bores[i + 1:]] + [(a, b) for a in bores for b in others] + \
        [(a, b) for a in ('StandPlugSlot', 'StandCableSlot') for b in cuts if b.startswith('StandFoot')]
    cmds.append({"command": "inspect.clearance", "params": {"bodies": ['M_' + n for n in bores + ['StandPlugSlot',
                                                                                              'StandCableSlot']],
                                                            "against": ['M_' + n for n in cuts], "clearance": 4.0,
                                                            "nearest": len(cuts)}})
    cmds.append({"command": "inspect.center_of_mass", "params": {"bodies": ['RAW'] + ['M_' + n for n in cuts]}})
    r = run_on(cmds, 'stand_walls', None)
    cl, cm = r[-2], r[-1]
    vols = {b['body']: b['volume'] for b in cm.get('bodies', [])}
    removed = {n: round(sum(v for k, v in vols.items() if k == 'M_' + n or k.startswith('M_' + n + ' (')), 2) for n in cuts}
    prof = F.stand_profile()
    v_raw = 0.5 * abs(sum(y0 * z1 - y1 * z0 for (y0, z0), (y1, z1) in zip(prof, prof[1:] + prof[:1]))) * VF['st_w']
    v_slot = 2 * F.CH_W2 * (F.YB - F.CH_Y0) * F.CH_ROOF
    check('stand block volume = profile area x width; every cut removes material; the cable slot box lies wholly in '
          'the block (open through its bed face and back face)',
          abs(vols.get('RAW', 0) - v_raw) < 0.5 and all(v > 0.5 for v in removed.values())
          and abs(removed['StandCableSlot'] - v_slot) < 0.5,
          f"block {vols.get('RAW', 0):.1f} mm3 (profile x width {v_raw:.1f}); cable slot inside the block "
          f"{removed['StandCableSlot']:.1f} = {2 * F.CH_W2} x {F.YB - F.CH_Y0:.3f} x {F.CH_ROOF} = {v_slot:.1f}; removed "
          f"per cut {removed}")
    m = VV.nearest_map(cl)
    rows = {f"{a[5:]}/{b[5:]}": round(VV.pair(m, 'M_' + a, 'M_' + b), 2) for a, b in pairs}
    check('stand walls between the coin bores and every other cut, and plug / cable slot to the bump-on pockets >= 1.2',
          min(rows.values()) >= 1.2 - 1e-6 and not cl.get('unchecked_count'),
          f"min {min(rows.values()):.2f}: " + ', '.join(f"{k} {v}" for k, v in sorted(rows.items(), key=lambda kv: kv[1])[:8])
          + " ... (cuts as the script draws them, clipped to the uncut block)")
    # coin bores to the outer faces (analytic, sampled on the bore outlines)
    tear = F.tear_yz(F.Y_SIDE, F.Z_SIDE, F.RB)
    tc = math.cos(V['tilt'] * DEG)

    def to_front(y, z):                                  # distance inside the front faces (vertical / display plane)
        d_v = y - VF['y_trunc']
        d_s = (y - (z - F.HC) * F.TAN) * tc                # perpendicular to the 25 deg face
        return min(d_v, d_s) if z <= F.Z_TRUNC else d_s
    side_f = min(to_front(y, z) for y, z in tear)
    side_b = min(z for _, z in tear) - V['foot_dep']
    rear = G.arc(0, F.Z_REAR, F.RB, -45 - 180, 45, 40) + [(0, F.Z_REAR + F.RB * math.sqrt(2))]
    rear_b = min(z for _, z in rear) - F.TUN_ROOF
    rear_side = F.W2 - F.RB
    rear_top = F.H_TOP - max(z for _, z in rear)
    check('coin bores: walls to the front faces, over the bump-on pockets, rear bore over the cable slot roof, to the '
          'sides and to the top >= 1.2', min(side_f, side_b, rear_b, rear_side, rear_top) >= 1.2 - 1e-6,
          f"side bores (axis y {F.Y_SIDE}, z {F.Z_SIDE}) to the front faces {side_f:.2f}, over the bump-on pockets "
          f"{side_b:.2f}; rear bore (axis z {F.Z_REAR}, y {F.Y_REAR0} .. {F.YB}) over the cable slot roof {rear_b:.2f}, "
          f"to the sides {rear_side:.2f}, teardrop tip to the top {rear_top:.2f} (to the socket: CAD pairs above)")
    room_s = F.W2 - F.X_SIDE_IN
    room_r = F.YB - F.Y_REAR0
    check('coins fit (EUR 2 Ø25.75 x 2.2 in Ø26 teardrop bores) with tape room',
          F.N_SIDE * F.COIN_T + F.TAPE <= room_s + 1e-9 and F.N_REAR * F.COIN_T + F.TAPE <= room_r + 1e-9,
          f"side bores {room_s:.2f} long: {F.N_SIDE} coins each ({F.N_SIDE * F.COIN_T:.1f}); rear bore {room_r:.2f}: "
          f"{F.N_REAR} coins; {2 * F.N_SIDE + F.N_REAR} in all ({(2 * F.N_SIDE + F.N_REAR) * COIN['g']:.0f} g); "
          f"{F.TAPE} left at each mouth for tape")


def grams():
    g = json.load(open(SLICED_SRC)) if os.path.exists(SLICED_SRC) else {}
    return {pn: g.get(pn) for pn in SLICED_G}


def tipping_checks(mb):
    sl = grams()
    items = []
    for pn in (F.STAND, F.BEZEL, F.COVER):
        b = mb[parts.fname(pn)]
        items.append((sl[pn] if sl[pn] else b['volume_mm3'] / 1000 * PLA * 0.4, b['center_of_mass'][1]))
    items.append((VV.BOARD_G, G.p2w((0, 0, G.Z_PCB_FRONT))[1]))
    items.append((VV.PLUG_G, G.p2w((0, -35, G.USB_ZC))[1]))
    tap = G.p2w((0, B.ACTIVE_D / 2, G.Z_LENS_FRONT))
    Fv = [VV.TAP_N * -v for v in G.p2w_dir((0, 0, 1))]
    yr, yf = F.FEET[2][1], F.FEET[0][1]

    def margin(extra):
        tot = sum(a for a, _ in items + extra)
        yg = sum(a * y for a, y in items + extra) / tot
        Wn = tot / 1000 * 9.81
        tipm = (tap[2] + FOOT_H) * Fv[1] + (yr - tap[1]) * Fv[2]
        return tot, yg, Wn * (yr - yg) / tipm, Fv[1] / (Wn - Fv[2])

    def coins(ns, nr):
        out = [(2 * ns * COIN['g'], F.Y_SIDE)] if ns else []
        return out + ([(nr * COIN['g'], F.Y_REAR0 + nr * COIN['t'] / 2)] if nr else [])
    tot0, yg0, f0, mu0 = margin([])
    info('tipping, 2 N tap at the top of the image, no coins',
         f"mass {tot0:.0f} g ({'slicer grams' if all(sl.values()) else 'solid x 0.4 (no slicer grams yet)'}: "
         f"{[round(a, 1) for a, _ in items]}), CoM y {yg0:.1f}; factor {f0:.2f}, mu {mu0:.2f}")
    tot, yg, f, mu = margin(coins(F.N_SIDE, F.N_REAR))
    check(f'tipping with full ballast (factor >= 1.5), {2 * F.N_SIDE + F.N_REAR} coins, display centre {F.HC} high',
          f >= 1.5 and all(sl.values()), f"mass {tot:.0f} g, CoM y {yg:.1f}, rear feet y {yr}: factor {f:.2f} "
          f"(tap {VV.TAP_N} N normal to the glass at the top of the image, 2.5 bump-ons, verify_v2 model)")
    check(f'no sliding with full ballast (mu needed <= {MU})', mu <= MU, f"mu needed {mu:.2f} (NEEDS CHECK)")
    n_min = None
    for nr in range(F.N_REAR + 1):
        if margin(coins(F.N_SIDE, nr))[2] >= 1.5:
            n_min = (F.N_SIDE, nr)
            break
    check('ballast: side bores full + the fewest rear coins for factor >= 1.5', n_min is not None,
          f"{n_min and 2 * n_min[0]} side + {n_min and n_min[1]} rear coins (the rear bore holds {F.N_REAR})")
    check('static: CoM between the front and rear bump-ons with and without coins', yf < min(yg0, yg) and max(yg0, yg) < yr,
          f"CoM y {yg0:.1f} (no coins) / {yg:.1f} (full) between feet y {yf:.1f} .. {yr}")
    # the v2e base for comparison (verify log numbers)
    fp_f = F2F.VF['st_w'] * (F2F.Y_END - F2F.VF['y_trunc'])
    info('footprint vs v2f', f"stand {VF['st_w']:.1f} x {F.Y_END - VF['y_trunc']:.1f} = "
         f"{VF['st_w'] * (F.Y_END - VF['y_trunc']):.0f} mm2; v2f DESK-0019 {F2F.VF['st_w']:.1f} x "
         f"{F2F.Y_END - F2F.VF['y_trunc']:.1f} = {fp_f:.0f} mm2 (block to y {F2F.YB} + 20 mm tail); rear bump-ons y "
         f"{F.FEET[2][1]} (v2f {F2F.FEET[2][1]})")


# ---------------------------------------------------------------------------------------------- 7. module + foot
def module_foot_checks(mb):
    """module docked in the foot exactly as in the v2 base: fit (rail play, latch pocket), foot walls, press stability"""
    dx = VF['mod_dx']
    park = lambda p: (p[0] + dx, p[1], p[2])  # noqa: E731
    rail = [(-G.rail_w(0.0) / 2, 0.0), (G.rail_w(0.0) / 2, 0.0), (G.rail_w(G.RAIL_TOP) / 2, G.RAIL_TOP),
            (-G.rail_w(G.RAIL_TOP) / 2, G.RAIL_TOP)]
    y_tng = V['rail_y0'] + V['tng_l'] + 1.0
    cmds = VV.prism_xz('rail_probe', y_tng, [(x + dx, z) for x, z in rail], V['tail_end'] - 1.0 - y_tng)
    cmds += [VV.cyl_w(f'ffoot{i + 1}', 8.0, (x + dx, y, F.ZDESK), FOOT_H) for i, (x, y) in enumerate(F.FT_FEET)]
    cmds += [VV.cyl_w('coin_stack', F.COIN_D, (F.FT_X + dx, F.FT_Y, VF['ft_floor'] + 0.5), F.FT_N * F.COIN_T, (0, 0, 1)),
             {"command": "inspect.interference", "params": {"bodies": [MOD], "against": [FT]}},
             {"command": "inspect.clearance", "params": {"bodies": ['rail_probe'], "against": [FT], "clearance": 0.5,
                                                         "nearest": 2}},
             {"command": "inspect.clearance", "params": {"bodies": [f'ffoot{i + 1}' for i in range(4)] + ['coin_stack'],
                                                         "against": [MOD, FT], "clearance": 3.0, "nearest": 2}},
             {"command": "inspect.clearance", "params": {"bodies": [MOD], "against": [FT], "clearance": 0.5,
                                                         "nearest": 2}}]
    r = run_on(cmds, 'foot')
    it, crl, cfe, cmf = r[-4:]
    bad = [(i['a'], i['b'], round(i['volume_mm3'], 4)) for i in it.get('interferences', [])]
    check('module docked in the foot: no overlap (latch engaged)', not bad and not it.get('unchecked'),
          f"interferences {bad}; nearest module / foot {VV.pair(VV.nearest_map(cmf), MOD, FT):.3f}")
    g = VV.pair(VV.nearest_map(crl), 'rail_probe', FT)
    exp_g = V['mod_rail_clr'] * math.cos(math.atan(G.RAIL_K / 2))
    check('module rail in the foot channel: play as v2', abs(g - exp_g) < 0.01 and not crl.get('overlaps'),
          f"rail / channel min gap {g:.3f} = {exp_g:.3f} (v2 base value)")
    mf = VV.nearest_map(cfe)
    fg = {nm: round(min(VV.pair(mf, nm, MOD), VV.pair(mf, nm, FT)), 3) for nm in [f'ffoot{i + 1}' for i in range(4)]}
    cs = VV.pair(mf, 'coin_stack', FT)
    fov = [(o['a'], o['b']) for o in cfe.get('overlaps', [])]
    check('foot bump-ons clear of the module; coin stack free in the tower',
          not fov and cs >= 0.2 and all(VV.pair(mf, nm, MOD) >= 0.5 for nm in fg),
          f"overlaps {fov}; bump-on envelopes (2.5 under the foot pockets) nearest {fg}; {F.FT_N} coins Ø{F.COIN_D} nearest {cs:.3f} (radial, stack lifted 0.5 off the floor) in the Ø{VF['ft_bore']} bore, top coin "
          f"{VF['ft_floor'] + F.FT_N * F.COIN_T:.1f} of {F.FT_H} (tape room {F.TAPE})")
    wall_lp = abs(F.FT_X) - F.FT_R - (V['dt_w1'] / 2 + 0.3)
    rp = V['foot_d'] / 2
    pk_f = min(min(x - VF['ft_x0'], VF['ft_x1'] - x, y - VF['ft_y0'], V['tail_end'] - y) - rp for x, y in F.FT_FEET)
    pk_f = min(pk_f, min(abs(x) - V['dt_w0'] / 2 - rp for x, y in F.FT_FEET))
    pk_s = min(min(F.W2 - abs(x), y - VF['y_trunc'], F.Y_END - y) - rp for x, y in F.FEET)
    check('bump-on pockets >= 1.2 from the plate edges and the dovetail channel (foot) / the outer faces (stand)',
          min(pk_f, pk_s) >= 1.2 - 1e-9, f"foot {pk_f:.2f}, stand {pk_s:.2f} (pocket Ø{V['foot_d']})")
    check('foot walls: tower bore to the latch pocket / channel, tower wall, bore floor >= 1.2',
          min(wall_lp, VF['ft_wall'], VF['ft_floor']) >= 1.2 - 1e-9,
          f"bore to the latch pocket side {wall_lp:.2f}, tower wall {VF['ft_wall']}, floor {VF['ft_floor']}; plate "
          f"{V['tail_t']} with the v2 channel (roof {V['tail_t'] - V['dt_h']:.1f}, as the v2 base tail)")
    # ---- press stability (verify_v2 module_checks method), module + foot alone on the desk
    n, up = G.N_W, G.UP_P
    din = [-v for v in n]
    sl = grams()
    mod_g = mb[MOD]['volume_mm3'] / 1000 * PLA * VV.MOD_FILL
    ft_g = sl[F.FOOT] if sl[F.FOOT] else mb[FT]['volume_mm3'] / 1000 * PLA * 0.4
    cm_m, cm_f = mb[MOD]['center_of_mass'], mb[FT]['center_of_mass']
    loads = [(0, 0, mod_g / 1000 * 9.81, cm_m[0], cm_m[1], cm_m[2]), (0, 0, ft_g / 1000 * 9.81, cm_f[0], cm_f[1], cm_f[2]),
             (0, 0, F.FT_N * COIN['g'] / 1000 * 9.81, F.FT_X + dx, F.FT_Y, VF['ft_floor'] + F.FT_N * COIN['t'] / 2)]
    feet = [(x + dx, y) for x, y in G.MOD_FEET + F.FT_FEET]
    poly = VV.hull(feet)
    wtot = sum(l_[2] for l_ in loads)
    pt = park(G.p2w((G.BTN_PX, V['btn_py'], V['btn_head_h'])))
    c30, s30 = math.cos(VV.STOP_TILT * DEG), math.sin(VV.STOP_TILT * DEG)
    dirs = {'along the axis': din}
    for nm, e in (('30 deg toward +X', (1, 0, 0)), ('30 deg toward -X', (-1, 0, 0)),
                  ('30 deg downward', [-v for v in up]), ('30 deg upward', list(up))):
        dirs[nm] = [c30 * a + s30 * b for a, b in zip(din, e)]
    zf = F.ZDESK

    def tip_force(d, ld):
        lo, hi = 0.0, 1000.0
        for _ in range(60):
            k = (lo + hi) / 2
            c = VV.cop(ld + [(k * d[0], k * d[1], -k * d[2], pt[0], pt[1], pt[2])], zf)
            lo, hi = (k, hi) if (c[2] > 0 and VV.inside_margin(poly, c[:2]) > 0) else (lo, k)
        return lo

    def slide_force(d, w):
        h_, v_ = math.hypot(d[0], d[1]), -d[2]
        return 1e9 if h_ - MU * v_ <= 0 else MU * w / (h_ - MU * v_)
    res = {nm: (tip_force(d, loads), slide_force(d, wtot)) for nm, d in dirs.items()}
    alone = {nm: (tip_force(d, loads[:1]), slide_force(d, loads[0][2])) for nm, d in dirs.items()}
    fmt = lambda rs: "; ".join(f"{nm}: tips {'never' if t > 999 else f'at {t:.1f} N'}, slides "  # noqa: E731
                                f"{'never' if s_ > 1e8 else f'at {s_:.1f} N'}" for nm, (t, s_) in rs.items())
    info('DESK-0008 alone on the desk (why the foot)', fmt(alone) + f" (module {mod_g:.0f} g printed)")
    req = [nm for nm in dirs if nm != '30 deg upward']
    check(f'module + foot: button press {BTN_N} N x 1.5 and {PRESS_N:.0f} N along the axis, 30 deg to the sides and '
          f'30 deg downward: no tipping (30 deg upward reported)', all(res[nm][0] >= PRESS_N for nm in req),
          fmt(res) + f"; mass {wtot / 9.81 * 1000:.0f} g (module {mod_g:.0f}, foot {ft_g:.0f}, {F.FT_N} coins "
          f"{F.FT_N * COIN['g']:.0f})")
    sl_ax = res['along the axis'][1]
    check(f'button press {BTN_N} N along the axis: no sliding (mu {MU})', sl_ax >= BTN_N,
          f"slides at {sl_ax:.2f} N (NEEDS CHECK: mu of the bump-ons)")
    tl = (pt[2] - zf) / (-din[2])
    hit = (pt[0] + din[0] * tl, pt[1] + din[1] * tl)
    marg = VV.inside_margin(poly, hit)
    check('press along the axis: its line meets the desk inside the feet (cannot tip, any force)', marg > 5.0,
          f"meets the desk at y {hit[1]:.1f}, {marg:.1f} mm inside the hull")
    need = (PRESS_N * (math.hypot(din[0], din[1]) - MU * -din[2]) / MU) / 9.81 * 1000
    info(f'{PRESS_N:.0f} N press along the axis: sliding NOT MET', f"the unit slides from {sl_ax:.1f} N; {PRESS_N:.0f} N "
         f"needs ~{need:.0f} g on mu {MU}, or the foot stuck down (double-sided tape / mounting putty under the bump-ons: "
         f"recommendation, user decision); tipping at {PRESS_N:.0f} N: see the check above")


# ---------------------------------------------------------------------------------------------- 8. islands
def island_checks():
    orient = json.load(open(os.path.join(ROOT, F.VDIR, 'print_orient.json')))
    for pn in (F.BEZEL, F.COVER, F.STAND, F.BTNMOD, F.FOOT):
        stl = os.path.join(ROOT, F.VDIR, 'exports', parts.export(pn, F.REV, 'stl'))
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
    for nm in (BEZ, COV, MOD, FT):                      # unchanged STLs: seed v2f's islands results (sha-checked)
        for ext in ('log', 'sha'):
            src = os.path.join(ISL_V2F, f"isl_{nm}.{ext}")
            if os.path.exists(src) and not os.path.exists(os.path.join(ISL_CACHE, os.path.basename(src))):
                shutil.copy2(src, ISL_CACHE)
    ev = json.loads(cli(['eval', SC]))
    mb = build_checks(ev)
    identity_checks()
    with as_v2f():
        board = puck_checks(ev, mb)
        cable_checks(board)
        lead_checks(board)
        stand_checks()
        tipping_checks(mb)
    module_foot_checks(mb)
    if '--no-islands' not in argv:
        island_checks()
    n_chk = [r for r in results if r[1] is not None]
    n_ok = sum(1 for r in n_chk if r[1])
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write(f"# DESK-9008 verify, {cli(['--version']).strip()}\n")
        fh.write(f"# script sha {VV.sha(JS)}, sc sha {VV.sha(SC)}\n")
        for n_, ok, d in results:
            fh.write(f"{'INFO' if ok is None else ('PASS' if ok else 'FAIL')}  {n_}: {d}\n")
        fh.write(f"{n_ok}/{len(n_chk)} PASS\n")
    print(f"{n_ok}/{len(n_chk)} PASS -> {LOG}")
    return 0 if n_ok == len(n_chk) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
