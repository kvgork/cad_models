"""Verify desk display v2 (DESK-9002): fit against the RP2350 board STEP (LIB-0031) AND the real touch lens (LIB-0037),
over the panel-thickness range (thin / nominal / thick stack), crush ribs, FPC notch, keys + paperclip, USB-C plug
envelope, snap strain, spring tongues, viewing cone, walls, tipping / sliding, islands.

    python3 desk_display/tools/verify_v2.py [--sc path.sc] [--no-islands]

Writes desk_display/v2_lens-fit/cad/DESK-9002.verify.log ending "N/N PASS". The SolidCraft check scripts are
generated here (scratch dir) and run with `solidcraft-cli run <check> --in <assy.sc> --results`; nothing is saved.
Run under a memory cap (systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -- python3 -u ...).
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
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402

V = G.V
SC = os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.sc")
LOG = os.path.join(ROOT, G.VDIR, 'cad', 'DESK-9002.verify.log')
ISL_CACHE = os.path.join(ROOT, '.agent-state', '20261219-desk-v2')
BEZ, COV, BAS, CPN = (parts.fname(p) for p in (G.BEZEL, G.COVER, G.BASE, G.COUPON))
MOD = parts.fname(G.BTNMOD)
LENS = G.LENS_BODY
TMP = os.environ.get('DESK_TMP') or tempfile.mkdtemp(prefix='desk_verify2_')
os.makedirs(TMP, exist_ok=True)

# ---- assumptions for the stability / spring checks (NEEDS CHECK; stated in the README)
TAP_N = 2.0
STOP_N = 20.0               # hard STOP slap (coordinator brief: "~20 N"): reported, see module_checks
BTN_N = 2.5                 # button actuation force, top of the Adafruit 16 mm metal button range 1.5-2.5 N
STOP_TILT = 30.0            # press direction up to 30 deg off the button axis (assumption)
MOD_FILL = 0.737            # Bambu Studio 2026-12-19: tilted module alone 34.7 g PETG / (37.98 cm3 x 1.24)
PLA = 1.24
PLATE_G = 52.0              # Bambu Studio 2026-12-19: PETG kit plate ~57 g incl. the coupon (~5 g) -> bezel + cover + base
BOARD_G = 12.0
PLUG_G = 8.0
FOOT_H = 2.5
MU = 0.75
COIN = dict(d=25.75, t=2.20, g=8.5)
E_PLA, E_PETG = 3500.0, 2100.0   # MPa, typical datasheet values (assumption)
KEEP_H = {'P1_BAT': B.BACK_T, 'P2_FPC_socket': 2.0, 'FPC_on_back': 0.4}   # assumed heights (NEEDS CHECK)
CASES = {'nominal': 0.0, 'thin': B.PANEL_T - B.PANEL_T_RANGE[0], 'thick': B.PANEL_T - B.PANEL_T_RANGE[1]}  # PCB shift +z_P

results = []


def check(name, ok, detail):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def info(name, detail):
    print(f"INFO  {name}: {detail}", flush=True)
    results.append((name, None, detail))


def run_cli(cmds, tag):
    path = os.path.join(TMP, f'{tag}.json')
    out = os.path.join(TMP, f'{tag}_out.json')
    json.dump(cmds, open(path, 'w'))
    r = subprocess.run(['solidcraft-cli', 'run', path, '--in', SC, '--results', '--json-out', out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'{tag}: solidcraft-cli failed: {r.stderr[-2000:]}')
    return json.load(open(out))


def sha(p, n=16):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:n]


def fx(v, n=6):
    return round(float(v), n)


def cyl_p(name, d, z0, z1, xy=(0.0, 0.0)):
    """helper cylinder on a P-axis-parallel axis through (x, y), z_P z0 .. z1, as a new body in W"""
    return {"command": "solid.cylinder", "params": {"diameter": f"{fx(d)} mm", "height": f"{fx(z1 - z0)} mm",
            "base": [fx(v) for v in G.p2w((xy[0], xy[1], z0))], "axis": [fx(v, 9) for v in G.p2w_dir((0, 0, 1))],
            "operation": "new", "body_name": name, "name": name}}


def prism_p(name, pts, z0, h):
    """helper prism: P outline pts (x, y) on the plane z_P = z0, extruded h toward +z_P, as a new body in W"""
    return [{"command": "sketch.create", "params": {"plane": {"origin": [fx(v) for v in G.p2w((0, 0, z0))],
                                                              "x_dir": [fx(v, 9) for v in G.p2w_dir((1, 0, 0))],
                                                              "y_dir": [fx(v, 9) for v in G.p2w_dir((0, 1, 0))]},
                                                    "name": f"{name}_sk"}},
            {"command": "sketch.line", "params": {"points": [[fx(a), fx(b)] for a, b in pts], "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"distance": f"{fx(h)} mm", "operation": "new", "body_name": name,
                                                    "name": name}}]


def circ_overlap(R, r, d):
    """area of two circles (radii R, r, centres d apart) overlapping"""
    if d >= R + r:
        return 0.0
    a1 = math.acos((d * d + R * R - r * r) / (2 * d * R))
    a2 = math.acos((d * d + r * r - R * R) / (2 * d * r))
    return R * R * (a1 - math.sin(2 * a1) / 2) + r * r * (a2 - math.sin(2 * a2) / 2)


def nearest_map(res):
    m = {}
    for n in res.get('near', []):
        k = (n['a'], n['b'])
        m[k] = min(m.get(k, 99), n['distance_mm'])
    for o, lst in res.get('nearest', {}).items():
        for e in lst:
            k = (o, e['body'])
            m[k] = min(m.get(k, 99), e['distance_mm'])
    return m


def pair(m, a, b):
    return min(m.get((a, b), 99), m.get((b, a), 99))


def keepout_cmds(dz):
    cmds, names = [], []
    zb = G.Z_PCB_BACK + dz
    for k, (x0, x1, y0, y1) in B.KEEPOUT.items():
        if k not in KEEP_H:
            continue
        a, b = G.v2p(x0, y0)[:2], G.v2p(x1, y1)[:2]
        pts = [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])]
        cmds += prism_p(f"keep_{k}", pts, zb - KEEP_H[k], KEEP_H[k])
        names.append(f"keep_{k}")
    return cmds, names


def main(argv):
    global SC
    if '--sc' in argv:
        SC = argv[argv.index('--sc') + 1]
    ev = json.loads(subprocess.run(['solidcraft-cli', 'eval', SC], capture_output=True, text=True).stdout)
    names = [b['name'] for b in ev['bodies']]
    board = [n for n in names if not n.startswith('DESK-') and n != LENS]
    keys = [n for n in board if n.startswith('ts-1185')]
    zp_w = G.p2w_dir((0, 0, 1))
    tl = ev['timeline']
    warn = [t['name'] for t in tl if t.get('warning') and not t['name'].startswith('LIB-')]
    check('timeline', tl and all(not t.get('error') for t in tl) and not warn and LENS in names,
          f"{len(tl)} features, no errors, no feature warnings (vendor imports excepted) {warn}; {len(board)} LIB-0031 "
          f"bodies + LIB-0037 lens body '{LENS}'")
    mb = {b['name']: b for b in ev['bodies']}
    for n in (BEZ, COV, BAS, CPN, MOD):
        b = mb[n]
        check(f'measure {n}', b['closed'] and b['volume_mm3'] > 0,
              f"closed, V {b['volume_mm3']:.1f} mm3, bbox {[round(v, 2) for v in b['bbox']['min']]} .. "
              f"{[round(v, 2) for v in b['bbox']['max']]}")
    bb = mb[BAS]['bbox']
    check('base envelope', abs(bb['max'][0] - bb['min'][0] - V['base_w']) < 0.01 and abs(bb['max'][1] - V['tail_end']) < 0.01
          and abs(bb['max'][2] - G.H_TOP) < 0.01 and abs(bb['min'][2]) < 1e-6,
          f"W {bb['max'][0] - bb['min'][0]:.2f}, y {bb['min'][1]:.2f} .. {bb['max'][1]:.2f}, H {bb['max'][2]:.2f} (spec {G.H_TOP})")

    # ------------------------------------------------------------------ lens (LIB-0037) in the bezel
    zl0, zl1 = -V['lip_t'] - 0.05, G.Z_LENS_BACK + 0.25           # full-radius band of the lens, clear of the lip
    cmds = [cyl_p('lens_nom', B.LENS_D, zl1, zl0), cyl_p('lens_min', B.LENS_D - 2 * V['lens_tol'], zl1, zl0),
            cyl_p('lens_max', B.LENS_D + 2 * V['lens_tol'], zl1, zl0),
            cyl_p('lens_step', B.LENS_STEP_D, -V['lip_t'] - 0.01, G.Z_LENS_FRONT)]
    # FPC fold envelope: |x| <= FPC_W, y from the PCB edge out to FPC_R, from the touch FPC top (lip back face) to the thickest PCB back - 0.3
    a0 = math.degrees(math.asin(B.FPC_W / B.FPC_R))
    fpc = [(-B.FPC_W, 15.0), (B.FPC_W, 15.0)] + G.arc(0, 0, B.FPC_R, 90 - a0, 90 + a0)
    cmds += prism_p('fpc_env', fpc, G.Z_PCB_BACK_THICK - 0.3, -V['lip_t'] - G.Z_PCB_BACK_THICK + 0.3)
    # the fold must travel in from the back: the same envelope from the back face to its seat
    cmds += prism_p('fpc_path', fpc, G.Z_BACK - 0.5, -V['lip_t'] - G.Z_BACK + 0.5)
    cmds += [{"command": "inspect.clearance", "params": {"bodies": ['lens_nom', 'lens_min', 'lens_max', 'lens_step',
                                                                    'fpc_env', 'fpc_path', LENS],
                                                         "against": [BEZ, COV], "clearance": 0.6, "nearest": 2}},
             {"command": "inspect.interference", "params": {"bodies": ['lens_nom', 'lens_min', 'lens_max', LENS],
                                                            "against": [BEZ, COV]}}]
    r_lens = run_cli(cmds, 'lens')
    cl, it = r_lens[-2], r_lens[-1]
    m = nearest_map(cl)
    ivol = {}
    for i in it.get('interferences', []):
        k = tuple(sorted((i['a'], i['b'])))
        ivol[k] = ivol.get(k, 0) + i.get('volume_mm3', 0)
    L = zl0 - zl1
    exp = {}
    for nm, R in (('lens_nom', B.LENS_D / 2), ('lens_min', B.LENS_D / 2 - V['lens_tol']),
                  ('lens_max', B.LENS_D / 2 + V['lens_tol'])):
        exp[nm] = len(G.RIBS) * circ_overlap(R, V['rib_d'] / 2, G.R_RIB_AX) * L
        got = ivol.get(tuple(sorted((nm, BEZ))), 0.0)
        check(f'crush ribs on the {nm.split("_")[1]} lens (Ø{2 * R:.2f})', abs(got - exp[nm]) < 0.02 * exp[nm] + 1e-4,
              f"overlap {got:.4f} mm3 = 6 ribs x lens/rib circle overlap x {L:.2f} band = {exp[nm]:.4f} (crush "
              f"{R - G.R_RIB_TIP:.3f} per rib); bore r {G.R_BORE} leaves {G.R_BORE - R:.3f} elsewhere")
    lb = [k for k in ivol if LENS in k and BEZ in k]
    lens_other = [k for k in ivol if LENS in k and BEZ not in k]
    cap = exp['lens_nom'] / L * (G.Z_LENS_BACK * -1 - V['lip_t'])     # ribs over the lens' full shoulder thickness
    got = ivol[lb[0]] if lb else 0.0
    check('vendor lens body: only the crush ribs overlap it', not lens_other and 0 < got <= cap + 1e-3,
          f"LIB-0037 lens / bezel {got:.4f} mm3 (0 < v <= {cap:.4f} = ribs over the {G.Z_LENS_BACK * -1 - V['lip_t']:.2f} "
          f"shoulder), other pairs {lens_other}")
    seat = pair(m, LENS, BEZ)
    check('lens shoulder seats on the lip', seat < 0.005,
          f"LIB-0037 lens / bezel distance {seat} (designed contact: shoulder r {B.LENS_SHOULDER_R0} .. {B.LENS_D / 2} "
          f"on the lip back face z_P {-V['lip_t']})")
    st = pair(m, 'lens_step', BEZ)
    check('lens step free in the window', abs(st - V['win_clr']) < 0.01,
          f"Ø{B.LENS_STEP_D} step / window gap {st:.3f} (spec win_clr {V['win_clr']}); step front {-G.Z_LENS_FRONT:.2f} "
          f"behind the bezel front")
    fe, fp = pair(m, 'fpc_env', BEZ), pair(m, 'fpc_path', BEZ)
    fpc_ok = fe >= V['fpc_clr'] - 0.01 and fp >= V['fpc_clr'] - 0.01
    check('FPC fold envelope in its notch and on its way in from the back', fpc_ok,
          f"fold envelope |x| <= {B.FPC_W}, r <= {B.FPC_R} (LIB-0037 tail bbox): gap to the bezel {fe:.3f} at the seat, "
          f"{fp:.3f} along the path from the back face (spec {V['fpc_clr']})")

    # ------------------------------------------------------------------ board (LIB-0031) over the thickness range
    pe = 6.0
    nub_r = V['nub_d'] / 2
    for case, dz in CASES.items():
        cmds = []
        if dz:
            t = [fx(dz * v, 9) for v in zp_w]
            cmds.append({"command": "occurrence.move", "params": {"occurrence": f"{B.OCC}:1", "space": "world",
                                                                  "matrix": [[1, 0, 0, t[0]], [0, 1, 0, t[1]], [0, 0, 1, t[2]]],
                                                                  "move_grounded": True}})
        kc, knames = keepout_cmds(dz)
        cmds += kc
        clip = {}
        for k, (x, y, zk) in G.KEYS_P.items():
            z0 = G.Z_BACK - 6.0
            cmds.append(cyl_p(f"clip_{k}", 1.0, z0, zk + dz - 0.05, (x, y)))
            clip[k] = f"clip_{k}"
        cmds += [{"command": "inspect.clearance", "params": {"bodies": [BEZ, COV], "against": board + knames,
                                                             "clearance": 0.5, "nearest": 2}},
                 {"command": "inspect.interference", "params": {"bodies": [BEZ, COV], "against": board + knames}},
                 {"command": "inspect.clearance", "params": {"bodies": [COV], "against": knames, "clearance": 3.0,
                                                             "nearest": 3}},
                 {"command": "inspect.clearance", "params": {"bodies": list(clip.values()),
                                                             "against": [BEZ, COV] + board, "clearance": 0.3,
                                                             "nearest": 3}}]
        r = run_cli(cmds, f'board_{case}')
        cb, ib, ck, cc = r[-4], r[-3], r[-2], r[-1]
        mm = nearest_map(cb)
        ov = cb.get('overlaps', [])
        nubs = [o for o in ov if {o['a'], o['b']} == {COV, 'Board'}]
        other = [o for o in ov if {o['a'], o['b']} != {COV, 'Board'}]
        dl = G.NUB_TIP - (G.Z_PCB_BACK + dz)
        ev_ = len(G.TNG) * math.pi * nub_r ** 2 * dl
        check(f'[{case}] nub preload on the PCB back', len(nubs) == 1 and abs(nubs[0]['volume_mm3'] - ev_) < 0.01,
              f"PCB shifted {dz:+.2f} along z_P (panel {B.PANEL_T - dz:.3f}): cover/Board overlap "
              f"{nubs[0]['volume_mm3'] if nubs else 0:.4f} mm3 = 4 x pi x {nub_r}^2 x {dl:.3f} = {ev_:.4f}")
        iboth = [(i['a'], i['b']) for i in ib.get('interferences', []) if {i['a'], i['b']} != {COV, 'Board'}]
        check(f'[{case}] no other overlap with the board / keep-outs', not other and not iboth and
              cb.get('unchecked_count', 0) == 0 and not ib.get('unchecked'),
              f"overlaps {[(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in other]}, exact {iboth}, unchecked "
              f"{cb.get('unchecked_count')} of {cb.get('pairs_checked')}")
        tight = sorted((round(d, 3), a[:24], b[:28]) for (a, b), d in mm.items()
                       if d < 0.18 and not ({a, b} == {COV, 'Board'}))
        cmin = min((d, b if a == COV else a) for (a, b), d in mm.items() if COV in (a, b) and 'Board' not in (a, b))
        check(f'[{case}] cover >= 0.35 from every component and keep-out', cmin[0] >= 0.35,
              f"min {cmin[0]:.3f} to {cmin[1][:30]} (comp_gap {V['comp_gap']} over BACK_T {B.BACK_T}; tube_gap {V['tube_gap']})")
        check(f'[{case}] printed parts >= 0.18 from every board part and keep-out (0.2 drawn at the PCB tab)', not tight,
              f"pairs under 0.3: {tight[:6]}; nearest: {sorted((round(d, 3), a[:20], b[:26]) for (a, b), d in mm.items() if not ({a, b} == {COV, 'Board'}))[:5]}")
        mk = nearest_map(ck)
        kt = min(pair(mk, COV, kn) for kn in knames)
        info(f'[{case}] cover to the assumed BAT header / FPC socket / FPC (heights {KEEP_H})', f"min gap {kt:.3f}")
        ccn = {o: [(round(e['distance_mm'], 3), e['body'][:24]) for e in lst] for o, lst in cc.get('nearest', {}).items()}
        cov_ = [o for o in cc.get('overlaps', [])]
        check(f'[{case}] paperclip path free to BOOT and RESET', not cov_ and all(
            lst and lst[0][0] < 0.06 and lst[0][1].startswith('ts-1185') for lst in ccn.values()),
              f"Ø1.0 clip from the back to 0.05 short of each plunger: overlaps {[(o['a'], o['b']) for o in cov_]}; "
              f"nearest {ccn}; depth from the cover back {G.KEYS_P['Key3'][2] + dz - G.Z_BACK:.2f}")
        tube_gap = (G.KEYS_P['Key3'][2] + dz) - G.TUBE_TOP
        check(f'[{case}] guide tube end behind the plunger', tube_gap >= 0.35,
              f"tube top z_P {G.TUBE_TOP} vs plunger {G.KEYS_P['Key3'][2] + dz:.3f}: gap {tube_gap:.3f} (>= 0.35)")
        if case == 'nominal':
            nom_mm = mm

    # ------------------------------------------------------------------ printed parts, plug, keys (nominal)
    quad = [(G.USB_P[1], G.USB_ZC - 3.5), (G.USB_P[1], G.USB_ZC + 3.5), (G.Y_PLUG_END, G.USB_ZC + 3.5),
            (G.Y_PLUG_END, G.USB_ZC - 3.5)]
    cmds = [{"command": "sketch.create", "params": {"plane": "YZ", "offset": f"{-pe} mm", "name": "plug_sk"}},
            {"command": "sketch.line", "params": {"points": [[fx(v) for v in G.p2w((0, a, b))[1:]] for a, b in quad],
                                                  "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"distance": f"{2 * pe} mm", "operation": "new",
                                                    "body_name": "plug_env", "name": "PlugEnv"}},
            {"command": "inspect.clearance", "params": {"bodies": [BEZ, COV, BAS, LENS, MOD], "against": [BEZ, COV, BAS, MOD],
                                                        "clearance": 0.5, "nearest": 3}},
            {"command": "inspect.clearance", "params": {"bodies": ["plug_env"], "against": [BEZ, COV, BAS] + board,
                                                        "clearance": 0.6, "nearest": 4}},
            {"command": "model.faces", "params": {"body": COV}}] + \
        [{"command": "model.faces", "params": {"body": n}} for n in keys]
    r = run_cli(cmds, 'parts')
    k0 = len(cmds) - (3 + len(keys))
    cp, cpl, fcov = r[k0:k0 + 3]
    fkeys = r[k0 + 3:]
    ovp = [o for o in cp.get('overlaps', []) if o['a'] != o['b'] and LENS not in (o['a'], o['b'])]
    check('printed parts do not overlap', not ovp and cp.get('unchecked_count', 0) == 0,
          f"overlaps {[(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in ovp]}")
    mp = nearest_map(cp)
    s_ = pair(mp, BEZ, BAS)
    check('puck rests in the socket (drawn gap)', abs(s_ - V['sock_gap']) < 0.01,
          f"bezel / base {s_} (sock_gap {V['sock_gap']}: designed contact)")
    sc_ = pair(mp, COV, BAS)
    check('cover tongues clear the socket floor (recess)', sc_ >= V['sock_gap'] - 0.001,
          f"cover / base {sc_:.3f}; tongues bend back <= {G.NUB_TIP - G.Z_PCB_BACK_THICK:.2f}, recess "
          f"{V['sock_rec_d']} deep to r {V['sock_rec_r']}")
    bc = pair(mp, BEZ, COV)
    check('cover barbs on the groove catch face', bc < 0.005, f"bezel / cover {bc} (barb back faces on z_P {G.GRV_Z0:.2f})")
    pn = {e['body']: e['distance_mm'] for e in cpl.get('nearest', {}).get('plug_env', [])}
    usb = [n for n in board if n.startswith('698b116')]
    bad = [o for o in cpl.get('overlaps', []) if o['a'] not in usb and o['b'] not in usb]
    gaps = [v for k, v in pn.items() if k in (BEZ, COV, BAS)]
    check('USB-C plug envelope 12 x 7 x plug_l fits, gap >= 0.25', not bad and gaps and min(gaps) >= 0.25,
          f"overlaps {[(o['a'], o['b']) for o in bad]}; min gap to printed parts {min(gaps) if gaps else None:.3f}; "
          f"lowest plug point z {G.p2w((0, G.Y_PLUG_END, G.USB_ZC - 3.5))[2]:.2f} (>= bend_z {V['bend_z']})")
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
        side = 'BOOT' if t[0] > 0 else 'RESET'
        check(f'{side} paperclip hole over its plunger', dmin < 0.02,
              f"hole axis to plunger centre {dmin:.4f} mm at {[round(v, 2) for v in t]} (Key3 = BOOT at P x +, from "
              f"the silkscreen)")
    check('2 paperclip holes', len(holes) == 2, f"{len(holes)} Ø{V['pin_d']} holes in the cover")

    # ------------------------------------------------------------------ analytic checks
    tA, LA, dA = V['arm_t'], V['arm_len'] - V['barb_len'] / 2, V['barb_h'] - V['cov_clr']
    eps = 1.5 * tA * dA / LA ** 2
    check('snap arm strain <= 2.5 % (PLA)', eps <= 0.025,
          f"eps = 1.5 t d / L^2 = 1.5 x {tA} x {dA:.2f} / {LA:.2f}^2 = {eps * 100:.2f} %")
    Lt, tt, wt = V['tng_len'], V['tng_t'], V['tng_w']
    d_lo, d_hi = G.NUB_TIP - G.Z_PCB_BACK_THIN, G.NUB_TIP - G.Z_PCB_BACK_THICK
    eps_t = 3 * d_hi * (tt / 2) / Lt ** 2
    check('spring tongue strain <= 2.5 % at the thickest stack', eps_t <= 0.025,
          f"eps = 3 d c / L^2 = 3 x {d_hi:.2f} x {tt / 2} / {Lt}^2 = {eps_t * 100:.2f} % (drawn d {d_lo:.2f} .. {d_hi:.2f})")
    It, Ia = wt * tt ** 3 / 12, tA * V['cov_t'] ** 3 / 12
    for mat, E in (('PLA', E_PLA), ('PETG', E_PETG)):
        ks, ka = 3 * E * It / Lt ** 3, 3 * E * Ia / V['arm_len'] ** 3
        Ks, Ka = len(G.TNG) * ks, len(G.ARMS) * ka
        f_lo, f_hi = d_lo / (1 / Ks + 1 / Ka), d_hi / (1 / Ks + 1 / Ka)
        check(f'board held forward over the stack range ({mat})', f_lo >= 1.0 and f_hi <= 25.0,
              f"4 tongues k {ks:.2f} N/mm each, 3 arms along the axis k {ka:.1f} N/mm each (in series): preload "
              f"{f_lo:.1f} .. {f_hi:.1f} N total (board 0.12 N); cover pushed back {f_lo / Ka:.2f} .. {f_hi / Ka:.2f} mm "
              f"(E {E:.0f} MPa assumed)")
    # viewing cone: active edge (r 16.2) at the LCD front (lens back - 0.175) to the window's front corners
    z_pix = G.Z_LENS_BACK - 0.175
    rw = G.WIN_D / 2
    r_act = B.ACTIVE_D / 2 + (G.R_BORE - B.LENS_D / 2)        # active edge, lens pushed fully to one side
    edges = [(rw, -V['win_ch']), (rw + V['win_ch'], 0.0)]       # window wall top, chamfer top
    th = min(math.degrees(math.atan((r - r_act) / (z - z_pix))) for r, z in edges)
    check('viewing cone: active edge visible to >= 40 deg off-normal', th >= 40,
          f"first clip at {th:.1f} deg off-normal (eye ~13 deg at desk distance); window Ø{G.WIN_D} round the Ø"
          f"{B.LENS_STEP_D} lens step, active Ø{B.ACTIVE_D}")
    check('glass recess <= 1 mm (touch reaches the edge)', -G.Z_LENS_FRONT <= 1.0,
          f"lens step front {-G.Z_LENS_FRONT:.2f} behind the bezel front (lip {V['lip_t']}, step {B.LENS_STEP_H})")
    walls = {'bezel at the groove': V['puck_r'] - G.R_GRV, 'bezel at the FPC notch': V['puck_r'] - G.R_FPC,
             'lip': V['lip_t'], 'cover': V['cov_t'], 'tongue': V['tng_t'],
             'cover rim beside a tongue': G.R_COV - (B.PRESS_SPOTS[0][1] + V['nub_d'] / 2 + V['tng_slot'])}
    check('walls >= 0.9 (2 perimeters; tongue is a 0.9 layer stack)', min(walls.values()) >= 0.9 - 1e-6,
          ', '.join(f"{k} {v:.3f}" for k, v in walls.items()))
    # base: ballast bore vs socket + recess, sampled (P-frame distance to the socket/recess cylinders)
    zp = G.Z_BACK - V['sock_gap']
    rb = V['bal_d'] / 2
    zb = V['tail_t'] + 1.0 + rb
    y0b = V['base_back'] - V['bal_len']
    dmin = 99
    for i in range(0, 361, 3):
        for rr in [rb * k / 8 for k in range(9)]:
            for yy in [y0b] + ([y0b + j for j in range(1, 34, 2)] if rr == rb else []):
                pw = (rr * math.cos(i * DEG), yy, zb + rr * math.sin(i * DEG))
                # W -> P (inverse of p2w)
                x, yw, zw = pw[0], pw[1], pw[2] - G.HC
                yP, zP = G.S * yw + G.C * zw, -G.C * yw + G.S * zw
                for R, z0 in ((V['puck_r'] + V['sock_clr'], zp), (V['sock_rec_r'], zp - V['sock_rec_d'])):
                    dr = max(0.0, math.hypot(x, yP) - R)
                    dzz = max(0.0, z0 - zP)
                    dmin = min(dmin, math.hypot(dr, dzz))
    check('base wall between ballast bore and socket floor recess >= 1.2', dmin >= 1.2,
          f"min sampled distance {dmin:.2f} mm (bore Ø{V['bal_d']} from y {y0b}, recess {V['sock_rec_d']} below the floor)")

    # ------------------------------------------------------------------ tipping and sliding
    solid = {p: mb[parts.fname(p)]['volume_mm3'] / 1000 * PLA for p in (G.BEZEL, G.COVER, G.BASE)}
    fill = PLATE_G / sum(solid.values())
    items = [(solid[p] * fill, mb[parts.fname(p)]['center_of_mass'][1], mb[parts.fname(p)]['center_of_mass'][2] + FOOT_H)
             for p in solid]
    bc_ = G.p2w((0, 0, G.Z_PCB_FRONT))
    items.append((BOARD_G, bc_[1], bc_[2] + FOOT_H))
    items.append((PLUG_G, G.p2w((0, -30, -7.0))[1], 10.0))
    tap = G.p2w((0, B.ACTIVE_D / 2, G.Z_LENS_FRONT))
    F = [TAP_N * -v for v in zp_w]
    yr, yfr = V['tail_end'] - 7.0, -14.0

    def margin(extra):
        tot = sum(m_ for m_, _, _ in items + extra)
        yg = sum(m_ * y for m_, y, _ in items + extra) / tot
        Wn = tot / 1000 * 9.81
        restore = Wn * (yr - yg)
        tipm = (tap[2] + FOOT_H) * F[1] + (yr - tap[1]) * F[2]
        return tot, yg, restore, tipm, F[1] / (Wn - F[2])

    tot, yg, restore, tipm, mu0 = margin([])
    n_c = int(V['bal_len'] // COIN['t'])

    def coins(n):
        return [(n * COIN['g'], V['base_back'] - V['bal_len'] + n * COIN['t'] / 2, 0)] if n else []
    tot2, yg2, restore2, tipm2, mu2 = margin(coins(n_c))
    info('tipping, 2 N tap at the top of the image, no ballast',
         f"mass {tot:.0f} g (printed {fill:.2f} x solid = slicer {PLATE_G:.0f} g), CoM y {yg:.1f}; tap {tipm:.0f} vs "
         f"restoring {restore:.0f} N mm -> {'stable' if restore > tipm else 'TIPS'} (factor {restore / tipm:.2f}); mu {mu0:.2f}")
    check('tipping with full ballast (factor >= 1.5)', restore2 / tipm2 >= 1.5,
          f"{n_c} x EUR 2 coins ({n_c * COIN['g']:.0f} g): mass {tot2:.0f} g, factor {restore2 / tipm2:.2f}")
    n_min = next((n for n in range(n_c + 1) if margin(coins(n))[2] / margin(coins(n))[3] >= 1.5 and margin(coins(n))[4] <= MU), None)
    r_ = margin(coins(n_min or 0))
    check('ballast: minimum coins for factor >= 1.5 and mu <= MU', n_min is not None,
          f"minimum {n_min} x EUR 2 coins: factor {r_[2] / r_[3]:.2f}, mu needed {r_[4]:.2f}; the bore holds {n_c}")
    check(f'no sliding with full ballast (mu needed <= {MU})', mu2 <= MU, f"mu needed {mu2:.2f} (NEEDS CHECK)")

    # ------------------------------------------------------------------ DESK-0008 stop-button module
    module_checks(mb, items, coins(n_c))

    # ------------------------------------------------------------------ islands (cached by STL sha256)
    if '--no-islands' not in argv:
        orient = json.load(open(os.path.join(ROOT, G.VDIR, 'print_orient.json')))
        for p in (G.BEZEL, G.COVER, G.BASE, G.COUPON, G.BTNMOD):
            stl = os.path.join(ROOT, G.VDIR, 'exports', parts.export(p, G.REV, 'stl'))
            h = sha(stl, 64)
            cache = os.path.join(ISL_CACHE, f"isl_{parts.fname(p)}.log")
            shaf = os.path.join(ISL_CACHE, f"isl_{parts.fname(p)}.sha")
            if os.path.exists(cache) and os.path.exists(shaf) and open(shaf).read().split()[0] == h \
                    and 'EXIT 0' in open(cache).read():
                out = open(cache).read()
                src = 'cached for this STL sha'
            else:
                rr = subprocess.run([sys.executable, 'tools/islands.py', stl] + [str(v) for v in orient[p]], cwd=ROOT,
                                    capture_output=True, text=True)
                out = rr.stdout + ('\nEXIT 0' if rr.returncode == 0 else f'\nEXIT {rr.returncode}')
                src = 'run now'
            isl = [ln for ln in out.splitlines() if ln.startswith('island')]
            check(f'islands {p} (bed-facing {orient[p]})', 'EXIT 0' in out and not isl,
                  f"{len(isl)} islands {isl[:3]} ({src}, stl sha {h[:16]})")

    n_chk = [r for r in results if r[1] is not None]
    n_ok = sum(1 for r in n_chk if r[1])
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write(f"# DESK-9002 verify, {subprocess.run(['solidcraft-cli', '--version'], capture_output=True, text=True).stdout.strip()}\n")
        fh.write(f"# script sha {sha(SC.replace('.sc', '.json'))}, sc sha {sha(SC)}\n")
        for n, ok, d in results:
            fh.write(f"{'INFO' if ok is None else ('PASS' if ok else 'FAIL')}  {n}: {d}\n")
        fh.write(f"{n_ok}/{len(n_chk)} PASS\n")
    print(f"{n_ok}/{len(n_chk)} PASS -> {LOG}")
    return 0 if n_ok == len(n_chk) else 1


def cyl_w(name, d, base, h, axis=(0, 0, 1)):
    return {"command": "solid.cylinder", "params": {"diameter": f"{fx(d)} mm", "height": f"{fx(h)} mm",
            "base": [fx(v) for v in base], "axis": [fx(v, 9) for v in axis], "operation": "new", "body_name": name,
            "name": name}}


def prism_xz(name, y0, pts, length):
    """W profile (x, z) on the plane y = y0, extruded +Y (the gen_v2 Script.prism XZ convention: sketch (x, -z))"""
    return [{"command": "sketch.create", "params": {"plane": "XZ", "offset": f"{fx(y0)} mm", "name": f"{name}_sk"}},
            {"command": "sketch.line", "params": {"points": [[fx(a), fx(-b)] for a, b in pts], "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"distance": f"{fx(length)} mm", "operation": "new",
                                                    "body_name": name, "name": name}}]


def hull(pts):
    pts = sorted(set(pts))
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]                                  # CCW


def inside_margin(poly, c):
    """signed distance of c inside the CCW polygon (negative = outside)"""
    m = 1e9
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        m = min(m, (ex * (c[1] - a[1]) - ey * (c[0] - a[0])) / math.hypot(ex, ey))
    return m


def cop(loads, z_floor):
    """centre of pressure on the floor of loads [(fx, fy, fz_down N, x, y, z)]; returns (x, y, total down, horiz)"""
    fz = sum(l[2] for l in loads)
    cx = sum(l[2] * l[3] + l[0] * (l[5] - z_floor) for l in loads) / fz
    cy = sum(l[2] * l[4] + l[1] * (l[5] - z_floor) for l in loads) / fz
    return cx, cy, fz, math.hypot(sum(l[0] for l in loads), sum(l[1] for l in loads))


def module_checks(mb, items, ballast):
    """DESK-0008 (button face tilted with the display, rail + latch into the base channel from behind): fit against
    the base, button envelopes and cables, analytic latch / clamp / walls, stability of display + module together."""
    n, up = G.N_W, G.UP_P
    bx, byp = G.BTN_PX, V['btn_py']

    def pw(x, yp, zp):
        return G.p2w((x, yp, zp))
    din = [-v for v in n]
    pan = V['pod_panel']
    zdesk = V['foot_dep'] - FOOT_H                            # desk plane (bump-on 2.5 in a 0.8 pocket)
    rail = [(-G.rail_w(0.0) / 2, 0.0), (G.rail_w(0.0) / 2, 0.0), (G.rail_w(G.RAIL_TOP) / 2, G.RAIL_TOP),
            (-G.rail_w(G.RAIL_TOP) / 2, G.RAIL_TOP)]
    y_tng = V['rail_y0'] + V['tng_l'] + 1.0
    cmds = prism_xz('rail_probe', y_tng, rail, V['tail_end'] - 1.0 - y_tng)
    cmds += [cyl_w(f'foot_env{i + 1}', 8.0, (x, y, zdesk), FOOT_H) for i, (x, y) in enumerate(G.BASE_FEET)]
    zc = V['cab_d'] / 2                                       # button cable centre in the bottom grooves
    rear = pw(bx, byp, -V['btn_below'])
    cab0 = (G.CAB_PATH[0][0], G.CAB_PATH[0][1], zc)
    cab_seg = []
    for k, ((xa, ya), (xb, yb)) in enumerate(zip(G.CAB_PATH, G.CAB_PATH[1:])):
        L = math.hypot(xb - xa, yb - ya)
        cmds.append(cyl_w(f'cab_z{k + 1}', 3.5, (xa, ya, zc), L, ((xb - xa) / L, (yb - ya) / L, 0)))
        cab_seg.append(f'cab_z{k + 1}')
    vdn = [cab0[i] - rear[i] for i in range(3)]
    Ld = math.sqrt(sum(v * v for v in vdn))
    # USB-C cable (d 3.5) on the desk under the rail groove, from where it drops off the channel lead to the back
    zu = zdesk + 1.75 + 0.05
    y_lead = ((V['dt_h'] + (V['dt_w1'] - V['usb_w']) / 2 - G.HC) * G.S - G.USB_Z0) / G.C
    cmds += [cyl_w('btn_thread', 16.0, pw(bx, byp, -V['btn_thread_l']), V['btn_thread_l'], n),
             cyl_w('btn_head', V['btn_head_d'], pw(bx, byp, 0.05), V['btn_head_h'], n),   # 0.05 off the face: an
             # envelope coplanar with the tilted face made the 0.68 boolean refuse the pair ('unchecked')
             cyl_w('btn_rear', V['btn_body_d'], rear, V['btn_below'] - V['btn_thread_l'], n),
             cyl_w('nut_room', 2 * G.R_NUT, pw(bx, byp, -pan - 15.0), 15.0 - 0.5, n),
             cyl_w('cab_v', 4.0, rear, Ld, [v / Ld for v in vdn]),
             cyl_w('usb_cab', 3.5, (0.0, V['rail_y0'] - 0.5, zu), G.BAR_Y[1] + 5.0 - V['rail_y0'] + 0.5, (0, 1, 0)),
             {"command": "inspect.interference", "params": {"bodies": [MOD], "against": [BAS, BEZ, COV, CPN]}},
             {"command": "inspect.clearance", "params": {"bodies": ['rail_probe'], "against": [BAS], "clearance": 0.5,
                                                         "nearest": 2}},
             {"command": "inspect.clearance", "params": {"bodies": [f'foot_env{i + 1}' for i in range(4)],
                                                         "against": [MOD], "clearance": 3.0, "nearest": 2}},
             {"command": "inspect.clearance", "params": {"bodies": ['btn_thread'], "against": [MOD], "clearance": 0.5,
                                                         "nearest": 2}},
             {"command": "inspect.clearance", "params": {"bodies": ['btn_head', 'btn_rear', 'nut_room', 'cab_v',
                                                                    'usb_cab'] + cab_seg,
                                                         "against": [MOD, BAS], "clearance": 1.5, "nearest": 2}},
             {"command": "inspect.clearance", "params": {"bodies": [MOD], "against": [BAS], "clearance": 0.5,
                                                         "nearest": 3}},
             {"command": "model.faces", "params": {"body": MOD}}]
    r = run_cli(cmds, 'module')
    it, crl, cft, cth, cenv, cmb, fmod = r[-7:]
    bad = [(i['a'], i['b'], round(i['volume_mm3'], 4)) for i in it.get('interferences', [])]
    check('module: no overlap with the base, puck parts or coupon (docked, latch engaged)', not bad and not it.get('unchecked'),
          f"interferences {bad}; nearest module / base {round(pair(nearest_map(cmb), MOD, BAS), 3)} (rail flank)")
    m = nearest_map(crl)
    g = pair(m, 'rail_probe', BAS)
    exp_g = V['mod_rail_clr'] * math.cos(math.atan(G.RAIL_K / 2))
    check('module rail in the base channel: play', abs(g - exp_g) < 0.01 and not crl.get('overlaps'),
          f"rail / channel min gap {g:.3f} = {V['mod_rail_clr']} per side x cos(flank {math.degrees(math.atan(G.RAIL_K / 2)):.1f} deg) "
          f"= {exp_g:.3f}; rail top {G.RAIL_TOP} = 0.3 under the roof, bottom flush with the base bottom; "
          f"{V['tail_end'] - V['rail_y0']:.0f} mm engaged; slides in from behind")
    m = nearest_map(cft)
    fg = min(pair(m, f'foot_env{i + 1}', MOD) for i in range(4))
    check('module clear of the base bump-ons (8 x 2.5)', not cft.get('overlaps') and fg >= 1.0,
          f"min gap {fg:.2f}; module bottom = base bottom (z 0), both on the same bump-ons")
    # latch: analytic (the barb sits in its pocket in the docked pose; no interference checked above)
    defl = G.RAIL_TOP + V['lat_h'] - V['dt_h']
    eps = 1.5 * G.RAIL_TOP * defl / V['tng_l'] ** 2
    wt = abs(G.LAT_X[0]) + 0.8 - abs(G.TNG_X) - V['tng_gap']
    I_ = wt * G.RAIL_TOP ** 3 / 12
    k_ = 3 * 2000.0 * I_ / V['tng_l'] ** 3
    fn = k_ * defl
    mu_ = 0.3
    pull = fn * (1 + mu_) / (1 - mu_)
    push = fn * (math.tan(30 * DEG) + mu_) / (1 - mu_ * math.tan(30 * DEG))
    check('latch: tongue bends the barb under the roof within the strain limit and the desk gap',
          eps <= 0.02 and defl <= -zdesk - 0.3 and defl >= 0.5,
          f"barb {V['lat_h']} high, catch {defl:.2f} = tongue deflection; strain 1.5 h d / L^2 = {eps * 100:.2f} % "
          f"(<= 2 %, h {G.RAIL_TOP}, L {V['tng_l']}); room under the tongue {-zdesk:.1f} (desk gap); pocket play "
          f"{V['lat_play']} front / back, bar {V['lat_play']} behind the tail end (NEEDS PRINT TEST)")
    info('latch forces (estimate, E 2000 MPa, mu 0.3)',
         f"tongue ~{wt:.1f} x {G.RAIL_TOP} x {V['tng_l']}: k {k_:.0f} N/mm -> {fn:.0f} N at the barb; push in ~{push:.0f} N "
         f"(30 deg lead), pull off ~{pull:.0f} N (45 deg back face): removable by hand, no tools (NEEDS PRINT TEST)")
    ov = cth.get('overlaps', [])
    m = nearest_map(cth)
    gt = pair(m, 'btn_thread', MOD)
    check('button hole Ø16.3 (flat-topped teardrop, axis tilted with the display): thread free', not ov and gt >= 0.1,
          f"Ø16 thread envelope / module gap {gt:.3f} (expected {(V['btn_hole'] - 16) / 2:.2f} radial)")
    m = nearest_map(cenv)
    ovs = [(o['a'], o['b'], round(o['volume_mm3'], 3)) for o in cenv.get('overlaps', [])]
    gaps = {k: round(min(pair(m, k, MOD), pair(m, k, BAS)), 3) for k in
            ['btn_head', 'btn_rear', 'nut_room', 'cab_v', 'usb_cab'] + cab_seg}
    unc = [(u['a'], u['b']) for u in cenv.get('unchecked', [])]
    ok = not ovs and not unc and abs(gaps['btn_head'] - 0.05) < 0.01 and min([gaps[k] for k in ('btn_rear', 'nut_room', 'cab_v')]
                                                     + [gaps[k] for k in cab_seg]) >= 0.2 and gaps['usb_cab'] >= 0.2
    check('button, nut-turning room and both cables are free', ok,
          f"overlaps {ovs}; unchecked {unc}; gaps {gaps} (head envelope 0.05 off the face; nut room Ø{2 * G.R_NUT:.1f} x 14.5 from 0.5 behind the "
          f"panel; button cable Ø4 from the plug down to the desk, Ø3.5 through the back-wall notch, under the arm, along "
          f"the bar (2 bends: strain relief) and out at the back; USB-C cable Ø3.5 on the desk under the rail groove)")
    clamp = pan
    room = V['btn_thread_l'] - V['btn_nut_t']
    check('button clamp stack within the thread', 1.0 <= clamp <= room - 2.0,
          f"face panel {clamp:.1f} mm; thread {V['btn_thread_l']} - nut {V['btn_nut_t']} = {room:.1f} leaves "
          f"{room - clamp:.1f} (>= 2) (NEEDS CHECK on the real button)")
    zr = rear[2] - V['btn_body_d'] / 2 * G.C
    check('button rear end above the desk (cable bend room)', zr >= V['cable_room'] - 1e-6,
          f"rear end incl. plug {V['btn_below']} behind the face: lowest point z {zr:.1f} (spec >= {V['cable_room']})")
    ang = math.degrees(math.acos(max(-1, min(1, sum(a * b for a, b in zip(n, G.p2w_dir((0, 0, 1))))))))
    fz = G.p2w((bx, byp, 0.0))
    face_off = -G.C * fz[1] + G.S * (fz[2] - G.HC)              # P z of the button face point (0 = bezel front plane)
    check('button face tilted with the display (same angle, same plane)', ang < 1e-6 and abs(face_off) < 1e-6,
          f"button axis = display normal (angle {ang:.3f} deg, tilt {V['tilt']} deg back from vertical, from "
          f"gen_v2 V['tilt']); face in the bezel front plane (offset {face_off:.3f}); button centre {fz[2]:.1f} above "
          f"the base bottom, display centre {G.HC}")
    walls = dict(pod_wall=V['pod_wall'], panel=pan, usb_groove_roof=G.RAIL_TOP - V['usb_gd'],
                 arm_groove_walls=(V['arm_w'] - V['cab_w']) / 2, bar_groove_walls=(V['bar_d'] - V['cab_w']) / 2,
                 tongue_to_groove=abs(G.TNG_X) - V['usb_gw'] / 2, pod_to_base=V['pod_x0'] - V['base_w'] / 2)
    check('module walls >= 1.2 (pod to base gap >= 0.9)', all(v >= 1.2 for k, v in walls.items() if k != 'pod_to_base')
          and walls['pod_to_base'] >= 0.9, f"{ {k: round(v, 2) for k, v in walls.items()} }")
    nf = len(fmod.get('faces', fmod if isinstance(fmod, list) else []))
    info('module faces', f"{nf}")
    # ---- stability: display (full ballast) + module, rigidly docked (rail + latch), on all their feet
    solid = mb[MOD]['volume_mm3'] / 1000 * PLA
    mod_g = solid * MOD_FILL
    com = mb[MOD]['center_of_mass']
    z_floor = zdesk
    loads = [(0.0, 0.0, mg / 1000 * 9.81, 0.0, y, z - FOOT_H) for mg, y, z in items + ballast]
    loads.append((0.0, 0.0, mod_g / 1000 * 9.81, com[0], com[1], com[2]))
    feet = G.BASE_FEET + G.MOD_FEET
    poly = hull(feet)
    wtot = sum(l[2] for l in loads)
    pt = G.p2w((bx, byp, V['btn_head_h']))                    # press point: head top centre
    c30, s30 = math.cos(STOP_TILT * DEG), math.sin(STOP_TILT * DEG)
    dirs = {'along the axis': din}
    for nm, e in (('30 deg toward +X', (1, 0, 0)), ('30 deg toward -X', (-1, 0, 0)),
                  ('30 deg downward', [-v for v in up]), ('30 deg upward', list(up))):
        dirs[nm] = [c30 * a + s30 * b for a, b in zip(din, e)]

    def tip_force(d):
        lo, hi = 0.0, 1000.0                                  # largest force (N) with the CoP inside the feet
        for _ in range(60):
            k = (lo + hi) / 2
            c = cop(loads + [(k * d[0], k * d[1], -k * d[2], pt[0], pt[1], pt[2])], z_floor)
            lo, hi = (k, hi) if (c[2] > 0 and inside_margin(poly, c[:2]) > 0) else (lo, k)
        return lo

    def slide_force(d):
        h_, v_ = math.hypot(d[0], d[1]), -d[2]
        return 1e9 if h_ - MU * v_ <= 0 else MU * wtot / (h_ - MU * v_)
    res = {nm: (tip_force(d), slide_force(d)) for nm, d in dirs.items()}
    # where the press line along the axis meets the desk (tipping margin at any force)
    tl = (pt[2] - z_floor) / (-din[2])
    hit = (pt[0] + din[0] * tl, pt[1] + din[1] * tl)
    marg = inside_margin(poly, hit)
    txt = "; ".join(f"{nm}: tips {'never' if t > 999 else f'at {t:.1f} N'}, slides at "
                    f"{'never' if sl > 1e8 else f'{sl:.1f} N'}" for nm, (t, sl) in res.items())
    # a seated user's finger comes from above the 35 mm high button: the 30 deg UPWARD press (5 deg above horizontal) is
    # reported, not required (assumption)
    btn_ok = all(t >= 1.5 * BTN_N for nm, (t, _) in res.items() if nm != '30 deg upward')
    check(f'button press {BTN_N} N (actuation, Adafruit 1.5-2.5 N) x 1.5, along the axis, 30 deg to the sides and 30 deg '
          f'downward: no tipping (30 deg upward reported)',
          btn_ok, f"{txt}; module {mod_g:.0f} g printed, CoM {[round(v, 1) for v in com]}; display "
                  f"{sum(m_ for m_, _, _ in items + ballast):.0f} g with ballast; feet hull {[(round(a, 1), round(b, 1)) for a, b in poly]}")
    sl_ax = res['along the axis'][1]
    check(f'button press {BTN_N} N along the axis: no sliding (mu {MU})', sl_ax >= BTN_N,
          f"slides at {sl_ax:.2f} N = {sl_ax / BTN_N:.2f} x the actuation force; 30 deg downward "
          f"{res['30 deg downward'][1]:.1f} N, 30 deg upward {res['30 deg upward'][1]:.1f} N (NEEDS CHECK: mu of the bump-ons)")
    check('press along the axis: its line meets the desk inside the feet (cannot tip, any force)', marg > 5.0,
          f"axis line from the head ({pt[1]:.1f}, {pt[2]:.1f}) meets the desk at y {hit[1]:.1f}, {marg:.1f} mm inside the hull")
    t20 = min(t for t, _ in res.values())
    info(f'{STOP_N:.0f} N slap (coordinator brief): NOT MET for sliding',
         f"along the axis the unit slides from {sl_ax:.1f} N (mu {MU}); 20 N needs mu "
         f"{(STOP_N * math.hypot(din[0], din[1])) / (wtot + STOP_N * -din[2]):.2f} or ~"
         f"{(STOP_N * (math.hypot(din[0], din[1]) - MU * -din[2]) / MU - wtot) / 9.81 * 1000:.0f} g more mass; "
         f"tipping at 20 N: lowest tip force over the 5 directions {t20:.1f} N")
    # display tap (2 N into the glass at the top of the image) with the module docked
    zp_w = G.p2w_dir((0, 0, 1))
    tap = G.p2w((0, B.ACTIVE_D / 2, G.Z_LENS_FRONT))
    lo, hi = 0.0, 50.0
    for _ in range(60):
        k = (lo + hi) / 2
        c = cop(loads + [(0.0, -k * TAP_N * zp_w[1], k * TAP_N * zp_w[2], 0.0, tap[1], tap[2])], z_floor)
        lo, hi = (k, hi) if inside_margin(poly, c[:2]) > 0 else (lo, k)
    check('display tap 2 N with the module docked: no tipping (factor >= 1.5)', lo >= 1.5, f"tips at {lo:.1f} x the tap")


DEG = math.pi / 180

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
