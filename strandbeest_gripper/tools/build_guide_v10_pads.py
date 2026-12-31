"""Pictures of the v10 TPU pad concept / test kit (GRIP-9042) README: the 3 pad options on the jaws, and the build plan
(swap the v9b jaws for the recessed ones on the built v9b, then slide the pads in), in the build-plan standard of
tools/build_guide_named.py (new parts coloured and named in a legend, push arrows, axis inset).

    python3 strandbeest_gripper/tools/build_guide_v10_pads.py [step names]   (needs the built .sc: gen_v10_pads + build.sh)

Frame of the .sc (v9's leg frame): +Z toward the top plate, +X toward the jaw tips. The lattice and dimples pairs sit
parked beyond the jaw tips in the assembly; the option pictures move them into the jaws with drive commands (solid.move,
the 180 deg turn about the clamp line for finger 2 as in verify_v10_pads) and leave the ribs pads out.
Steps (README order): 1 module off the hub, top plate off; 2 the v9b jaws off, the recessed jaws on with v9b's P pins;
3 top plate on, module on the hub; 4 pads slid down into the pockets until they click; 5 the other 2 pairs (drawn where
they are parked in the assembly), swapped in the same way.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_guide_named as bn  # noqa: E402
import gen_v10_pads as G  # noqa: E402
import padsv10 as P  # noqa: E402

v, g = G.v, G.g
parts = g.parts
SC = f'{G.VDIR}/cad/{parts.fname(G.ASSY)}.sc'
OUT = f'{G.VDIR}/docs/build'
L = g.LEGS
SERVO = 'STS3215_03a v1'
PZ, MZ = [0, 0, 1], [0, 0, -1]
RECORDING = bool(os.environ.get('BUILD_GUIDE_RECORD'))


def n(key, i):
    return g.cname(key, i)


def lab(key, i, what):
    pn = g.PN[key]
    return f"{pn} {parts.name(pn)}\n= {what}"


HOUSING = [n('housing', 'H')]
HUB = [n('hub', 'A1')]
FRAME = [n('frame', 'F')]
IDLERS = [n('idler', 'X1'), n('idler', 'X2'), n('pin_x', 'X1'), n('pin_x', 'X2')]
CRANKS = [n(('crank', x), x) for x in L] + [n('shaft', x) for x in L[1:]]
QPINS = [n('pin_q', x) for x in L]
COUPLERS = [n('coupler', x) for x in L]
ROCKERS = [n('rocker', x) for x in L] + [n('pin_b', x) for x in L]
JAWS = [n('jawpad1', 'F1'), n('jawpad2', 'F2')]
PPINS = [n('pin_p', x) for x in L]
PLATE = [n('plate', 'F')]
BASE = HOUSING + [SERVO] + HUB
MECH = FRAME + IDLERS + CRANKS + QPINS + COUPLERS + ROCKERS
PADS = {s: ([n(f'pad_{s}', 'F1'), n(f'pad_{s}', 'F2')] if s == G.MOUNTED else [n(f'pad_{s}', 'K1'), n(f'pad_{s}', 'K2')])
        for s in ('ribs', 'lattice', 'dimples')}

LABELS = {
    n('plate', 'F'): lab('plate', 'F', 'top plate (v9b part)'),
    n('jawpad1', 'F1'): lab('jawpad1', 'F1', 'recessed jaw, finger 1 ("1" on top)'),
    n('jawpad2', 'F2'): lab('jawpad2', 'F2', 'recessed jaw, finger 2 ("2" on top)'),
}
for x in L:
    LABELS[n('pin_p', x)] = lab('pin_p', x, f'v9b P pin {x}, pressed down' + (' (slot)' if x.startswith('B') else ''))
SURF_TXT = {'ribs': f'{len(P.grooves())} grooves 1.0 wide, 0.8 deep across the pull',
            'lattice': 'solid slab in CAD; slicer: gyroid 15 %, no bottom shell\n(open lattice on the grip face, as GRIP-0251)',
            'dimples': f'{len(P.pits())} pits d {P.PIT_D:g}, {P.PIT_H:g} deep'}
for s, bs in PADS.items():
    for k, b in enumerate(bs):
        LABELS[b] = lab(f'pad_{s}', 'F1' if s == G.MOUNTED else 'K1', f'{s} pad, finger {k + 1}: ' + SURF_TXT[s])


def seat_moves(s):
    """drive commands: the parked pair of surface s into the two jaws (as verify_v10_pads' seat copies, no copy)."""
    dx0, dy0 = G.PARK_DX['K1'], G.PARK_DY[s]
    dx1 = G.PARK_DX['K2']
    b1, b2 = PADS[s]
    return [{"command": "solid.move", "params": {"bodies": [b1], "matrix": [[1, 0, 0, -dx0], [0, 1, 0, -dy0], [0, 0, 1, 0]], "name": f"seat_{s}_1"}},
            {"command": "solid.move", "params": {"bodies": [b2], "matrix": [[-1, 0, 0, round(dx1 + 2 * P.PAD_SC, 6)],
                                                                             [0, -1, 0, round(dy0 + 2 * g.YC, 6)], [0, 0, 1, 0]],
                                                 "name": f"seat_{s}_2"}}]


def view(bbs, yaw, pitch, k=1.25, dmin=110.0):
    lo = [min(b['min'][i] for b in bbs) for i in range(3)]
    hi = [max(b['max'][i] for b in bbs) for i in range(3)]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    return bn.cam(c, yaw, pitch, max(dmin, k * math.dist(lo, hi) + 40))


def steps(allb):
    """(file, title, placed, new, pushes, camera, labels override, drive, bbox override)."""
    bb = lambda names: [allb[b] for b in names]  # noqa: E731
    out = []
    jaw_view = view(bb(JAWS + PADS['ribs']), -35, 40, k=1.0, dmin=95)
    if not RECORDING:
        for s in ('ribs', 'lattice', 'dimples'):
            drive = [] if s == G.MOUNTED else seat_moves(s)
            over_bb = {} if s == G.MOUNTED else {PADS[s][k]: allb[PADS['ribs'][k]] for k in (0, 1)}
            # finger-1 jaw alone, seen from -Y onto its grip face (finger 2 is its mirror; the other parts would hide it)
            out.append((f'option_{s}', f'Option: {s} pad in the recessed jaw 1 (TPU face on the old jaw face, PETG set back 0.6)',
                        [JAWS[0]], PADS[s][:1], [], view(bb([JAWS[0]]), -20, 22, k=0.4, dmin=45), {}, drive, over_bb))
    mod = MECH + JAWS + PPINS
    out += [
        ('step1_module-off', '1  On the built v9b: module off the hub (2 x M3x14 + nuts), top plate up off the 7 barbs',
         BASE + mod, PLATE, [(PLATE[0], PZ)], view(bb(mod + PLATE), -35, 35),
         {PLATE[0]: lab('plate', 'F', 'top plate: lift it off its 7 snap barbs\n(module already off the hub, on the bench)')}, [], {}),
        ('step2_jaws', '2  P pins out, v9b jaws GRIP-0197 off; recessed jaws on, the same P pins pressed back down',
         BASE + MECH, JAWS + PPINS, [(b, MZ) for b in JAWS + PPINS], view(bb(JAWS + PPINS), -35, 35), {}, [], {}),
        ('step3_plate-module', '3  Top plate back over the barbs; module back onto the hub (as v9b steps 10 and 11)',
         BASE + mod, PLATE, [(PLATE[0], MZ)], view(bb(mod + PLATE + BASE), -135, 20, k=1.0),
         {PLATE[0]: lab('plate', 'F', 'top plate down over the 7 barbs;\nthen the module onto the hub,\ntab: 2 x M3x14 + nuts')}, [], {}),
        ('step4_pads', '4  Pads slide down into the pockets from the top until the 2 bumps click (any pad, either way up)',
         BASE + mod + PLATE, PADS[G.MOUNTED], [(b, MZ) for b in PADS[G.MOUNTED]], jaw_view, {}, [], {}),
        ('step5_other-pads', '5  The other 2 pairs (shown beside the gripper): after testing the ribs, push those up out and slide these in',
         BASE + mod + PLATE + PADS[G.MOUNTED], PADS['lattice'] + PADS['dimples'], [(b, MZ) for b in PADS['lattice'] + PADS['dimples']],
         view(bb(JAWS + PADS['lattice'] + PADS['dimples']), -35, 35, k=0.9), {}, [], {}),
    ]
    if not RECORDING:
        every = BASE + mod + PLATE + PADS[G.MOUNTED]
        out.append(('done_iso', 'Done: v9b with the recessed jaws and ribs pads', every, [], [], view(bb(every), -50, 25, k=0.85), {}, [], {}))
    return out


def main(only):
    base = bn.bodies(SC)
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    for name, title, placed, new, pushes, camera, over, drive, over_bb in steps(base):
        if only and name not in only:
            continue
        step_b = dict(base, **over_bb)
        missing = [b for b in placed + new if b not in step_b]
        assert not missing, f'{name}: not in the model: {missing}'
        bn.render_step(SC, f'{OUT}/{name}.png', step_b, title, placed, new, dict(LABELS, **over), pushes, camera, drive=drive)
        if not new and not RECORDING:
            from PIL import Image
            png = os.path.join(ROOT, OUT, f'{name}.png')
            im = Image.open(png)
            im.crop((0, 0, bn.W, im.height)).save(png)


if __name__ == '__main__':
    main(sys.argv[1:])
