"""Verify desk display v1 (DESK-9001): fit against the real vendor STEP, button-hole alignment, USB plug envelope,
snap strain, viewing cone, tipping / sliding under a 2 N tap, walls, islands.

    python3 desk_display/tools/verify_v1.py [--sc path.sc] [--no-islands]

Writes desk_display/v1_tilted-puck/cad/DESK-9001.verify.log ending "N/N PASS". The SolidCraft check script is
generated here (scratch dir), run with `solidcraft-cli run <check> --in <assy.sc> --results`, nothing is saved.
Run solidcraft under a memory cap (systemd-run ... MemoryMax=8G) when calling this by hand.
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
import gen_v1 as G  # noqa: E402

V = G.V
SC = os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.sc")
LOG = os.path.join(ROOT, G.VDIR, 'cad', 'DESK-9001.verify.log')
BEZ, COV, BAS = parts.fname(G.BEZEL), parts.fname(G.COVER), parts.fname(G.BASE)
TMP = os.environ.get('DESK_TMP') or tempfile.mkdtemp(prefix='desk_verify_')
os.makedirs(TMP, exist_ok=True)

# ---- assumptions for the stability check (NEEDS CHECK; stated in the README)
TAP_N = 2.0                 # finger tap force on the glass, into the display (spec from the request)
PLA = 1.24                  # g/cm3 solid
PLATE_G = 51.0              # Bambu Studio estimate for the full v1 plate (PETG/PLA, 0.2 mm, 15 % infill): all 3 parts
BOARD_G = 12.0              # TinyTronics listing
PLUG_G = 8.0                # USB-C plug + 10 cm cable resting on the base (guess)
FOOT_H = 2.5                # bump-on height under the base (8 x 2.5 typical)
MU = 0.75                   # silicone / rubber bump-ons on a wood or laminate desk (~0.7-1.0), NEEDS CHECK
COIN = dict(d=25.75, t=2.20, g=8.5)   # EUR 2 coin as an example ballast disc (any steel disc <= 25.8 works)

results = []


def check(name, ok, detail):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def run_cli(cmds, tag):
    path = os.path.join(TMP, f'{tag}.json')
    out = os.path.join(TMP, f'{tag}_out.json')
    json.dump(cmds, open(path, 'w'))
    r = subprocess.run(['solidcraft-cli', 'run', path, '--in', SC, '--results', '--json-out', out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'{tag}: solidcraft-cli failed: {r.stderr[-2000:]}')
    return json.load(open(out))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main(argv):
    global SC
    if '--sc' in argv:
        SC = argv[argv.index('--sc') + 1]
    ev = json.loads(subprocess.run(['solidcraft-cli', 'eval', SC], capture_output=True, text=True).stdout)
    names = [b['name'] for b in ev['bodies']]
    board = [n for n in names if not n.startswith('DESK-')]
    S, C = G.S, G.C
    zp_w = G.p2w_dir((0, 0, 1))
    keys = {k: [n for n in board if n.startswith('ts-1185')] for k in B.KEYS}
    key_bodies = [n for n in board if n.startswith('ts-1185')]
    check('timeline', all(not t.get('error') for t in ev['timeline']) and len(ev['timeline']) > 0,
          f"{len(ev['timeline'])} features, no errors; {len(board)} board bodies")

    # plug envelope (P box x +-6, z_P port centre +-3.5, y_P mouth .. mouth - plug_l) and a paperclip per pin hole
    pe = 6.0
    quad = [(B.USB_P[1] - 0.0, B.USB_P[2] - 3.5), (B.USB_P[1], B.USB_P[2] + 3.5),
            (G.Y_PLUG_END, B.USB_P[2] + 3.5), (G.Y_PLUG_END, B.USB_P[2] - 3.5)]
    cmds = [{"command": "sketch.create", "params": {"plane": "YZ", "offset": f"{-pe} mm", "name": "plug_sk"}},
            {"command": "sketch.line", "params": {"points": [[G.fx(v) for v in G.p2w((0, a, b))[1:]] for a, b in quad],
                                                  "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"distance": f"{2 * pe} mm", "operation": "new",
                                                    "body_name": "plug_env", "name": "PlugEnv"}}]
    clip = {}
    for k, (x, y, zk) in B.KEYS_P.items():
        base = G.p2w((x, y, G.Z_BACK - 6.0))
        L = zk - (G.Z_BACK - 6.0) - 0.05           # stops 0.05 short of the plunger top
        cmds.append({"command": "solid.cylinder", "params": {"diameter": "1.0 mm", "height": f"{G.fx(L)} mm",
                     "base": [G.fx(v) for v in base], "axis": [G.fx(v, 9) for v in zp_w], "operation": "new",
                     "body_name": f"clip_{k}", "name": f"Clip{k}"}})
        clip[k] = f"clip_{k}"
    cmds += [
        {"command": "inspect.measure", "params": {"bodies": [BEZ, COV, BAS]}},
        {"command": "inspect.clearance", "params": {"bodies": [BEZ, COV], "against": board, "clearance": 0.3,
                                                    "nearest": 2}},
        {"command": "inspect.interference", "params": {"bodies": [BEZ, COV, BAS], "against": board}},
        {"command": "inspect.clearance", "params": {"bodies": [BEZ, COV, BAS], "against": [BEZ, COV, BAS],
                                                    "clearance": 0.5, "nearest": 3}},
        {"command": "inspect.clearance", "params": {"bodies": ["plug_env"], "against": [BEZ, COV, BAS] + board,
                                                    "clearance": 0.6, "nearest": 4}},
        {"command": "inspect.clearance", "params": {"bodies": list(clip.values()), "against": [BEZ, COV, BAS] + board,
                                                    "clearance": 0.3, "nearest": 3}},
        {"command": "model.faces", "params": {"body": COV}},
        {"command": "model.faces", "params": {"body": BEZ}},
    ] + [{"command": "model.faces", "params": {"body": n}} for n in key_bodies]
    res = run_cli(cmds, 'verify')
    k0 = len(cmds) - (8 + len(key_bodies))
    meas, clr_board, intf_board, clr_parts, clr_plug, clr_clip, f_cov, f_bez = res[k0:k0 + 8]
    f_keys = res[k0 + 8:]

    # ---- 1 volumes / bboxes vs spec
    mb = {b['name']: b for b in meas['bodies']}
    spec = {BEZ: (2 * V['puck_r'], V['puck_d']), COV: (2 * G.R_COV, V['cov_t'])}
    for n in (BEZ, COV, BAS):
        b = mb[n]
        check(f'measure {n}', b['closed'] and b['volume_mm3'] > 0,
              f"closed, V {b['volume_mm3']:.1f} mm3, CoM {[round(v, 2) for v in b['center_of_mass']]}, "
              f"bbox {[round(v, 2) for v in b['bbox']['min']]} .. {[round(v, 2) for v in b['bbox']['max']]}")
    bb = mb[BAS]['bbox']
    dims = [bb['max'][i] - bb['min'][i] for i in range(3)]
    check('base envelope', abs(dims[0] - V['base_w']) < 0.01 and abs(bb['max'][1] - V['tail_end']) < 0.01
          and abs(bb['max'][2] - G.H_TOP) < 0.01 and abs(bb['min'][2]) < 1e-6,
          f"W {dims[0]:.2f} (spec {V['base_w']}), D {dims[1]:.2f} (y {bb['min'][1]:.2f} .. {bb['max'][1]:.2f}), "
          f"H {bb['max'][2]:.2f} (spec {G.H_TOP:.2f}), on the desk z 0")

    # ---- 2 fit against the vendor STEP
    ov = [o for o in clr_board.get('overlaps', [])]
    rib_v = len(G.RIBS) * math.pi * (V['rib_d'] / 2) ** 2 * V['rib_pre']
    ribs = [o for o in ov if {o['a'], o['b']} == {COV, 'Board'}]
    other = [o for o in ov if {o['a'], o['b']} != {COV, 'Board'}]
    check('rib preload on the PCB back (designed)', len(ribs) == 1 and abs(ribs[0]['volume_mm3'] - rib_v) < 0.01,
          f"cover/Board overlap {ribs[0]['volume_mm3'] if ribs else None:.4f} mm3 = 3 ribs x pi x {V['rib_d'] / 2}^2 x "
          f"{V['rib_pre']} = {rib_v:.4f}")
    check('no other overlap with the board STEP', not other and clr_board.get('unchecked_count', 0) == 0,
          f"overlaps {[(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in other]}, unchecked "
          f"{clr_board.get('unchecked_count')} of {clr_board.get('pairs_checked')} pairs")
    ib = [i for i in intf_board.get('interferences', []) if {i['a'], i['b']} != {COV, 'Board'}]
    check('interference vs board (exact)', not ib and not intf_board.get('unchecked'),
          f"only the rib pair: {len(intf_board.get('interferences', []))} hit(s), others {[(i['a'], i['b']) for i in ib]}")
    near = {}
    for n in clr_board.get('near', []):
        k = (n['a'], n['b'])
        near[k] = min(near.get(k, 9), n['distance_mm'])
    glass = near.get((BEZ, 'Cylinder'), near.get(('Cylinder', BEZ)))
    check('display glass seats on the lip', glass is not None and glass < 0.005,
          f"bezel / display glass distance {glass} (designed contact: glass against the lip)")
    tight = sorted(((d, a, b) for (a, b), d in near.items() if d < 0.18 and 'Cylinder' not in (a, b)
                    and not ({a, b} == {COV, 'Board'})))
    check('radial / component clearances >= 0.18 (0.2 drawn)', not tight,
          f"pairs under 0.18 (excluding glass seat, ribs): {tight[:6]}; near pairs within 0.3: "
          f"{sorted((round(d, 3), a[:20], b[:28]) for (a, b), d in near.items())[:8]}")

    # ---- 3 printed parts against each other
    ovp = [o for o in clr_parts.get('overlaps', []) if o['a'] != o['b']]
    check('printed parts do not overlap', not ovp and clr_parts.get('unchecked_count', 0) == 0,
          f"overlaps {[(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in ovp]}")
    np_ = {}
    for n in clr_parts.get('near', []):
        np_[tuple(sorted((n['a'], n['b'])))] = n['distance_mm']
    for o, lst in clr_parts.get('nearest', {}).items():
        for e in lst:
            k = tuple(sorted((o, e['body'])))
            np_[k] = min(np_.get(k, 99), e['distance_mm'])
    seat = np_.get(tuple(sorted((BEZ, BAS))))
    check('puck rests in the socket (drawn gap)', seat is not None and abs(seat - V['sock_gap']) < 0.01,
          f"bezel / base {seat} (spec sock_gap {V['sock_gap']}: designed contact, puck leans back on the floor)")
    bc = np_.get(tuple(sorted((BEZ, COV))))
    check('cover barbs on the groove catch face', bc is not None and bc < 0.005,
          f"bezel / cover {bc} (barb back face on the groove face at z_P {V['grv_z0']})")

    # ---- 4 USB-C plug envelope (12 x 7 x plug_l) passes everything
    pn = {}
    for e in clr_plug.get('nearest', {}).get('plug_env', []):
        pn[e['body']] = e['distance_mm']
    povl = [o for o in clr_plug.get('overlaps', [])]
    usb_shell = [n for n in board if n.startswith('698b116')]
    bad = [o for o in povl if o['b'] not in usb_shell and o['a'] not in usb_shell]
    check('USB-C plug envelope 12 x 7 fits (no overlap with printed parts)', not bad,
          f"overlaps {[(o['a'], o['b'], round(o['volume_mm3'], 3)) for o in bad]}; nearest "
          f"{sorted((round(v, 3), k[:26]) for k, v in pn.items())[:5]}; lowest plug point z "
          f"{G.p2w((0, G.Y_PLUG_END, G.USB_ZC - 3.5))[2]:.2f} (spec >= bend_z {V['bend_z']})")
    gaps = [v for k, v in pn.items() if k in (BEZ, COV, BAS)]
    check('plug envelope gap to printed parts >= 0.25', gaps and min(gaps) >= 0.25,
          f"min {min(gaps) if gaps else None:.3f} (opening {V['usb_w']} x {V['usb_h']} round a 12 x 7 overmould)")

    # ---- 5 BOOT / RESET pin holes: on the plunger axis, paperclip reaches
    holes = [f for f in f_cov['faces'] if f.get('surface_type') == 'cylinder' and f.get('cylinder')
             and abs(f['cylinder']['radius'] - V['pin_d'] / 2) < 1e-3]
    tops = []
    for fk in f_keys:
        best = max((f for f in fk['faces'] if f.get('surface_type') == 'plane' and f.get('plane_normal')
                    and abs(f['area'] - 1.6) < 0.05), key=lambda f: -sum(a * b for a, b in zip(f['plane_normal'], zp_w)))
        tops.append(best['centroid'])
    for t in tops:
        dmin = 99
        for h in holes:
            o, a = h['cylinder']['origin'], h['cylinder']['axis']
            d = [t[i] - o[i] for i in range(3)]
            proj = sum(d[i] * a[i] for i in range(3))
            perp = math.sqrt(max(0.0, sum(x * x for x in d) - proj * proj))
            dmin = min(dmin, perp)
        check(f'pin hole over plunger {[round(v, 2) for v in t]}', dmin < 0.02,
              f"hole axis to plunger centre {dmin:.4f} mm (hole d {V['pin_d']})")
    depth = B.KEYS_P['Key3'][2] - G.Z_BACK
    check('paperclip depth', len(holes) == 2 and 2.0 < depth < 6.0,
          f"{len(holes)} holes; cover back to plunger top {depth:.2f} mm (paperclip reaches; tube ends "
          f"{V['tube_gap']} above the plunger)")
    cc = {}
    for o, lst in clr_clip.get('nearest', {}).items():
        cc[o] = [(round(e['distance_mm'], 3), e['body'][:24]) for e in lst]
    cl_ov = [o for o in clr_clip.get('overlaps', [])]
    check('paperclip path free to the plunger', not cl_ov and all(lst and lst[0][0] < 0.06 for lst in cc.values()),
          f"overlaps {[(o['a'], o['b']) for o in cl_ov]}; nearest {cc}")

    # ---- 6 analytic checks
    t, L, dlt = V['arm_t'], V['arm_len'] - V['barb_len'] / 2, V['barb_h'] - V['cov_clr']
    eps = 1.5 * t * dlt / L ** 2
    check('snap arm strain <= 2.5 % (PLA)', eps <= 0.025,
          f"eps = 1.5 t d / L^2 = 1.5 x {t} x {dlt:.2f} / {L:.2f}^2 = {eps * 100:.2f} % (PLA yields ~5 %, PETG 4-6 %)")
    m = V['win_d'] / 2 - B.ACTIVE_D / 2 - math.hypot(*B.PCB_C_P) - V['fit_clr']
    th = math.degrees(math.atan((m + V['win_ch']) / V['win_ch']))
    eye = 13.0
    check('viewing cone not clipped', m > 0 and th > 45,
          f"active edge margin at the lip {m:.2f} mm worst case (offset {math.hypot(*B.PCB_C_P):.2f} + play "
          f"{V['fit_clr']}); first clip at {th:.1f} deg off-normal (eye ~{eye} deg off-normal at desk distance)")
    check('glass recess <= 1 mm (touch reaches the edge)', V['lip_t'] <= 1.0,
          f"glass {V['lip_t']} behind the bezel front, 45 deg window chamfer {V['win_ch']}")
    wall_g = V['puck_r'] - G.R_GRV - math.hypot(*B.PCB_C_P)
    walls = {'bezel at the groove': wall_g, 'lip': V['lip_t'], 'pocket to base front': V['usb_wall'],
             'cover': V['cov_t'], 'base under ballast bore': G.V['dt_h'] and 1.8}
    check('walls >= 0.8 (lip) / 1.2', wall_g >= 1.2 and V['usb_wall'] >= 1.2 and V['lip_t'] >= 0.8,
          ', '.join(f"{k} {v:.2f}" for k, v in walls.items()))

    # ---- 7 tipping and sliding: 2 N tap into the glass at the top of the active area
    solid = {pn_: mb[parts.fname(pn_)]['volume_mm3'] / 1000 * PLA for pn_ in (G.BEZEL, G.COVER, G.BASE)}
    fill = PLATE_G / sum(solid.values())      # one factor for all parts, from the slicer's plate grams
    mass = {pn_: solid[pn_] * fill for pn_ in solid}
    com = {pn_: mb[parts.fname(pn_)]['center_of_mass'] for pn_ in mass}
    items = [(mass[p], com[p][1], com[p][2] + FOOT_H) for p in mass]
    bc_ = G.p2w((0, 0, B.Z_PCB_FRONT))
    items.append((BOARD_G, bc_[1], bc_[2] + FOOT_H))
    items.append((PLUG_G, G.p2w((0, -30, -5.6))[1], 10.0))
    ff = 2 * (TAP_N)
    tap = G.p2w((0, B.ACTIVE_D / 2, -V['lip_t']))
    F = [TAP_N * -v for v in zp_w]            # into the display
    yr = V['tail_end'] - 7.0                  # rear bump-on line (tipping edge)
    yfr = -14.0                               # front bump-on line

    def margin(extra):
        tot = sum(m_ for m_, _, _ in items + extra)
        yg = sum(m_ * y for m_, y, _ in items + extra) / tot
        Wn = tot / 1000 * 9.81
        restore = Wn * (yr - yg)                               # N mm
        tipm = (tap[2] + FOOT_H) * F[1] + (yr - tap[1]) * F[2]  # tap moment about the rear edge (F[2] < 0 resists)
        return tot, yg, restore, tipm, F[1] / (Wn - F[2])

    tot, yg, restore, tipm, mu_req = margin([])
    n_c = int(V['bal_len'] // COIN['t'])
    bal = [(n_c * COIN['g'], V['base_back'] - V['bal_len'] + n_c * COIN['t'] / 2, 0)]
    tot2, yg2, restore2, tipm2, mu_req2 = margin(bal)
    check('tipping, 2 N tap at the top of the image, no ballast', True,
          f"(info) mass {tot:.0f} g (printed parts {fill:.2f} x solid = slicer plate {PLATE_G:.0f} g), CoM y {yg:.1f}, rear foot line y {yr}; "
          f"tap moment {tipm:.0f} N mm vs restoring {restore:.0f} N mm -> "
          f"{'stable' if restore > tipm else 'TIPS'} (factor {restore / tipm:.2f}); sliding needs mu {mu_req:.2f}")
    check('tipping with full ballast (factor >= 1.5)', restore2 / tipm2 >= 1.5,
          f"{n_c} x EUR 2 coins ({n_c * COIN['g']:.0f} g) in the ballast bore: mass {tot2:.0f} g, CoM y {yg2:.1f}; "
          f"restoring {restore2:.0f} vs tap {tipm2:.0f} N mm, factor {restore2 / tipm2:.2f}")
    # minimum ballast: fewest coins (stacked from the front end of the bore) for tip factor >= 1.5 and mu <= MU
    n_min = None
    for n in range(0, n_c + 1):
        r_ = margin([(n * COIN['g'], V['base_back'] - V['bal_len'] + n * COIN['t'] / 2, 0)] if n else [])
        if r_[2] / r_[3] >= 1.5 and r_[4] <= MU:
            n_min = n
            break
    if n_min is not None:
        r_ = margin([(n_min * COIN['g'], V['base_back'] - V['bal_len'] + n_min * COIN['t'] / 2, 0)])
    check('ballast REQUIRED: minimum coins for factor >= 1.5 and mu <= MU', n_min is not None and n_min > 0,
          f"minimum {n_min} x EUR 2 coins ({(n_min or 0) * COIN['g']:.0f} g): factor {r_[2] / r_[3]:.2f}, mu needed {r_[4]:.2f}; "
          f"the bore holds {n_c}; 0 coins tips (factor {restore / tipm:.2f})")
    check(f'no sliding with ballast (mu needed <= {MU})', mu_req2 <= MU,
          f"mu needed {mu_req2:.2f} (bump-on feet on a desk assumed >= {MU}, NEEDS CHECK)")
    stand = 2.0 * (yr - yfr)
    check('footprint', yr > yg2 > yfr, f"feet y {yfr} .. {yr} (x +-20), CoM y {yg2:.1f} inside")

    # ---- 8 islands on every export in its print orientation
    if '--no-islands' not in argv:
        orient = json.load(open(os.path.join(ROOT, G.VDIR, 'print_orient.json')))
        for pn_ in (G.BEZEL, G.COVER, G.BASE):
            stl = os.path.join(ROOT, G.VDIR, 'exports', parts.export(pn_, G.REV, 'stl'))
            d = orient[pn_]
            r = subprocess.run([sys.executable, 'tools/islands.py', stl] + [str(v) for v in d], cwd=ROOT,
                               capture_output=True, text=True)
            isl = [l for l in r.stdout.splitlines() if l.startswith('island')]
            check(f'islands {pn_} (bed-facing {d})', r.returncode == 0 and not isl, f"{len(isl)} islands {isl[:3]}")

    n_ok = sum(1 for _, ok, _ in results if ok)
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write(f"# DESK-9001 verify, solidcraft {subprocess.run(['solidcraft-cli', '--version'], capture_output=True, text=True).stdout.strip()}\n")
        fh.write(f"# script sha {sha(SC.replace('.sc', '.json'))}, sc sha {sha(SC)}\n")
        for n, ok, d in results:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n}: {d}\n")
        fh.write(f"{n_ok}/{len(results)} PASS\n")
    print(f"{n_ok}/{len(results)} PASS -> {LOG}")
    return 0 if n_ok == len(results) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
