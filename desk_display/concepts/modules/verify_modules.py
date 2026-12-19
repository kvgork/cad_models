"""Checks + pictures for the module concepts (desk_display/concepts/modules).

    python3 desk_display/concepts/modules/verify_modules.py      (after building cad/*.sc; run under a memory cap)

Writes cad/modules.verify.log ("N/N PASS") and pictures/<concept>.png.  Massing models only: these checks prove that
the drawn envelopes fit together (no overlaps, the A1 rail in the v1 base channel), and work out tipping for the
display stacks and the e-stop box.  Bought-part sizes are listing values or guesses (NEEDS CHECK, see README).
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import gen_modules as M  # noqa: E402

G = M.G
CAD = M.CAD
PIC = os.path.join(HERE, 'pictures')
LOG = os.path.join(CAD, 'modules.verify.log')
BAS = M.parts.fname(G.BASE)
results = []


def check(name, ok, detail):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def run(sc, cmds, tag):
    p = os.path.join(CAD, f'_{tag}.check.json')
    out = os.path.join(CAD, f'_{tag}.out.json')
    json.dump(cmds, open(p, 'w'))
    r = subprocess.run(['solidcraft-cli', 'run', p, '--in', sc, '--results', '--json-out', out], capture_output=True,
                       text=True)
    os.remove(p)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    d = json.load(open(out))
    os.remove(out)
    return d


def names(sc):
    ev = json.loads(subprocess.run(['solidcraft-cli', 'eval', sc], capture_output=True, text=True).stdout)
    return [b['name'] for b in ev['bodies']], ev


BOUGHT = ('estop', 'reset', 'led_', 'dc_', 'fuse', 'perfboard', 'wago', 'pogo', 'header', 'magnet')


def colour(n):
    if n.startswith('DESK-'):
        return '#2f7fd0'                          # v1 printed parts
    if n.startswith(BOUGHT):
        return '#d0342c'                          # bought-part envelopes (NEEDS CHECK sizes)
    if n.startswith(('module', 'side', 'back', 'sb_', 'lug', 'collar', 'rail', 'hook', 'clip')):
        return '#e8861a'                          # concept printed parts
    return None


def snap(sc, png, cam, bodies=(), extra=()):
    os.makedirs(PIC, exist_ok=True)
    args = ['solidcraft-cli', 'snapshot', '--in', sc, '--out', png, '--width', '1000', '--height', '720', '--no-grid',
            '--camera', json.dumps(cam), *extra]
    for b in bodies:
        c = colour(b)
        if c:
            args += ['--body', f'{b}:color={c}']
    if os.path.exists(png):
        os.remove(png)
    subprocess.run(args, capture_output=True)
    return os.path.exists(png)


def overlaps(d):
    return [(o['a'], o['b'], round(o['volume_mm3'], 3)) for o in d.get('overlaps', [])]


def main():
    cams = {
        'A1_stack-dovetail': dict(target=[0, 20, 10], yaw=-0.7, pitch=0.35, distance=330),
        'A1_electrical-variants': dict(target=[0, 10, 12], yaw=1.5708, pitch=0.0, distance=240),
        'A2_stack-twist-lock': dict(target=[0, 15, 10], yaw=-0.7, pitch=0.35, distance=300),
        'A3_stack-magnets': dict(target=[0, 20, 0], yaw=-0.7, pitch=0.35, distance=300),
        'B1_side-dock-rail': dict(target=[0, 20, 20], yaw=-0.7, pitch=0.45, distance=330),
        'C1_back-clip': dict(target=[0, 30, 20], yaw=-2.3, pitch=0.4, distance=300),
        'S_safety-box': dict(target=[0, 0, 60], yaw=-0.6, pitch=0.45, distance=520),
    }
    for c, cam in cams.items():
        sc = os.path.join(CAD, f'{c}.sc')
        n, ev = names(sc)
        errs = [t['name'] for t in ev['timeline'] if t.get('error')]
        check(f'{c} builds', os.path.exists(sc) and not errs, f"{len(n)} bodies, timeline errors {errs}")
        ex = ('--section', 'x=0.3,flip') if c == 'A1_electrical-variants' else ()
        check(f'{c} picture', snap(sc, os.path.join(PIC, f'{c}.png'), cam, n, ex), f"pictures/{c}.png")

    # A1: the module rail sits in the v1 base channel, base on the module top, module on module
    sc = os.path.join(CAD, 'A1_stack-dovetail.sc')
    d = run(sc, [{"command": "inspect.clearance", "params": {"bodies": ["module_2"], "against": [BAS, "module_1"],
                                                             "clearance": 0.4, "nearest": 2}}], 'a1')[0]
    near = {e['body']: round(e['distance_mm'], 3) for e in d.get('nearest', {}).get('module_2', [])}
    check('A1 rail in the base channel and in the lower module', not overlaps(d),
          f"overlaps {overlaps(d)}; nearest {near} (0 = the faces that stand on each other)")

    # S: bought-part envelopes inside the box, no collisions; display rail on the lid
    sc = os.path.join(CAD, 'S_safety-box.sc')
    n, _ = names(sc)
    env = [x for x in n if x.split('_')[0] in ('estop', 'reset', 'led', 'dc', 'fuse', 'perfboard', 'wago2', 'wago3')]
    d = run(sc, [{"command": "inspect.clearance", "params": {"bodies": env, "against": ["sb_shell", "sb_lid"] + env,
                                                             "clearance": 1.0, "nearest": 2}},
                 {"command": "inspect.clearance", "params": {"bodies": [BAS], "against": ["sb_lid", "estop_mushroom"],
                                                             "clearance": 2.0, "nearest": 2}},
                 {"command": "inspect.measure", "params": {"bodies": ["sb_shell", "sb_lid"]}}], 'sb')
    ov = [o for o in overlaps(d[0]) if o[0] != o[1]]
    ok_ov = [o for o in ov if not ({o[0], o[1]} & {'sb_lid'} and o[0].split('_')[0] in ('estop', 'reset', 'led')
                                   or {o[0], o[1]} & {'sb_shell'} and o[0].split('_')[0] in ('dc', 'fuse'))]
    check('S bought-part envelopes fit (no collisions)', not ok_ov,
          f"{len(env)} envelopes; overlaps other than the panel-mount parts in their holes: {ok_ov}")
    near = sorted({(round(x['distance_mm'], 2), x['a'], x['b']) for x in d[0].get('near', []) if x['a'] != x['b']})[:6]
    check('S envelopes: closest gaps (info)', True, f"{near}")
    nb = {e['body']: round(e['distance_mm'], 3) for e in d[1].get('nearest', {}).get(BAS, [])}
    check('S display docks on the lid rail, clear of the mushroom', not overlaps(d[1]) and nb.get('estop_mushroom', 0) > 5,
          f"overlaps {overlaps(d[1])}; nearest {nb}")
    meas = {b['name']: b for b in d[2]['bodies']}

    # ---- tipping / sliding (analytic, assumptions in README)
    g = 9.81
    shell_g = sum(meas[k]['volume_mm3'] for k in meas) / 1000 * 1.27 * 0.55    # PETG, walls + infill ~0.55 of solid
    parts_g = 39 + 11 + 15 + 8 + 3 + 15 + 14 + 8 + 20 + 40 + 5                  # e-stop, NC block, reset, relay, Pico,
    #                                                                           perfboard, 2 DC jacks, fuse, Wagos, wire, LEDs
    disp_g = 71.0                                                                # v1 display unit without ballast
    W = (shell_g + parts_g + disp_g) / 1000 * g
    F, ang = 30.0, 30.0
    Fv, Fh = F * math.cos(math.radians(ang)), F * math.sin(math.radians(ang))
    H = M.BOX['H'] + 1.0 + M.SB['estop_mush_h']
    ex, ey = -50.0, -12.0
    half_y = M.BOX['D'] / 2
    worst = None
    for edge_y, sgn in ((half_y, 1), (-half_y, -1)):
        resist = Fv * abs(edge_y - ey) + W * abs(edge_y)
        tip = Fh * H
        f = resist / tip
        worst = f if worst is None else min(worst, f)
    check('S e-stop press 30 N at 30 deg, unclamped (info)', True,
          f"box ~{shell_g:.0f} g printed + {parts_g} g parts + display {disp_g:.0f} g = {W / g * 1000:.0f} g; mushroom top z {H:.0f}; "
          f"worst tip factor {worst:.2f} ({'tips' if worst < 1 else 'stands'}) toward -Y (the e-stop sits 12 mm in front of centre)")
    knock = 20.0
    fk = W * half_y / (knock * H)
    check('S needs the clamp (sideways knock 20 N on the mushroom tips it unclamped)', fk < 1,
          f"restoring {W * half_y:.0f} vs knock {knock * H:.0f} N mm (factor {fk:.2f}): clamp flanges required; "
          f"sliding under the 30 deg press needs mu {Fh / (Fv + W):.2f} (< 0.75 bump-ons: ok)")
    # display stacked on modules: tap 2 N at the top of the image, module mass m_mod
    tapz = G.HC + 16.2 * G.C
    for lay, dz, m_mod, depth in (('A (stack, 30 mm module, 60 g)', 30.0, 60.0, G.V['tail_end'] - 7.0),
                                  ('S (on the safety box, clamped)', M.BOX['H'], None, None)):
        if m_mod is None:
            check(f'display tap on {lay}', True, 'box clamped to the table: the display rail is the only path; '
                  'tap 2 N x lever ~0.13 m is carried by the rail and its detent (NEEDS PRINT TEST)')
            continue
        Wt = (200.0 + m_mod) / 1000 * g        # display with full ballast (verify_v1) + module
        tip = 2.0 * G.C * (tapz + dz) - 2.0 * G.S * (depth - 7.0)
        res = Wt * (depth - 20.0)
        check(f'display tap on {lay}', res / tip >= 1.0, f"tap moment {tip:.0f} vs restoring {res:.0f} N mm, factor {res / tip:.2f}")

    n_ok = sum(1 for _, ok, _ in results if ok)
    with open(LOG, 'w') as fh:
        for n_, ok, d_ in results:
            fh.write(f"{'PASS' if ok else 'FAIL'}  {n_}: {d_}\n")
        fh.write(f"{n_ok}/{len(results)} PASS\n")
    print(f"{n_ok}/{len(results)} PASS")


if __name__ == '__main__':
    main()
