"""Step pictures of the v9 build plan (README "Build plan"), in the build-plan standard of tools/build_guide_named.py:
every new part in its own colour and named in a legend, push arrows, axis inset, camera aimed at the step's new parts.

    python3 strandbeest_gripper/tools/build_guide_v9.py [step names]     (needs the built .sc: gen_v9 + verify_v9)

Order: the hub goes on the STS3215 horn first (its screws are under crank A1 later); the mechanism is built on the
bench as v8b (pins and shafts from below, top plate over the barbs last) with crank A1 loose on its bearing; then the
module is offered onto the hub (A1 shaft through the frame bearing, crank A1 onto the two pegs, barb above the plate)
and the bracket is screwed to the follower wall.

All pictures use the as-built pose (no drive commands). Directions (assembly frame of the .sc): +Z = along the horn
axis, away from the gripper servo (the top plate side), +X = toward the jaw tips, -Y = from finger 1 (A1/B1) to
finger 2 (A2/B2).

The animated manual (tools/manuals.py) records one render_step per README step row; the extra pictures (step 4 top
view, done_*) are only made when not recording, so the manifest has exactly the README's 10 steps.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_guide_named as bn  # noqa: E402
import gen_v9 as g  # noqa: E402

parts = g.parts
VDIR = g.VDIR
SC = f'{VDIR}/cad/{parts.fname(g.ASSY)}.sc'
OUT = f'{VDIR}/docs/build'
L = g.LEGS
FOLLOWER, SERVO = 'Wrist_Roll_Follower_SO101 v1', 'STS3215_03a v1'
SO101 = [FOLLOWER, SERVO]
PZ, MZ, PY, MY = [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0]
RECORDING = bool(os.environ.get('BUILD_GUIDE_RECORD'))


def n(key, i):
    return g.cname(key, i)


def lab(key, i, what):
    pn = g.PN[key]
    return f"{pn} {parts.name(pn)}\n= {what}"


HUB = [n('hub', 'A1')]
FRAME = [n('frame', 'F'), n('bracket', 'F')]
IDLERS = [n('idler', 'X1'), n('idler', 'X2'), n('pin_x', 'X1'), n('pin_x', 'X2')]
CRANKS = [n(('crank', x), x) for x in L] + [n('shaft', x) for x in L[1:]]
QPINS = [n('pin_q', x) for x in L]
COUPLERS = [n('coupler', x) for x in L]
ROCKERS = [n('rocker', x) for x in L] + [n('pin_b', x) for x in L]
JAWS = [n('jaw', 'F1'), n('jaw', 'F2')] + [n('pin_p', x) for x in L]
PLATE = [n('plate', 'F')]
MODULE = FRAME + IDLERS + CRANKS + QPINS + COUPLERS + ROCKERS + JAWS + PLATE

LEGNAME = {'A1': 'leg A, finger 1', 'B1': 'leg B, finger 1', 'A2': 'leg A, finger 2', 'B2': 'leg B, finger 2'}
LABELS = {
    FOLLOWER: 'LIB-0005 SO-101 wrist roll follower\n(the gripper, stock moving jaw off)',
    SERVO: 'LIB-0009 STS3215 gripper servo',
    n('hub', 'A1'): lab('hub', 'A1', 'hub on the horn, 4 x M3x10\n(its D4 shaft is crank A1\'s shaft)'),
    n('frame', 'F'): lab('frame', 'F', 'frame (base, D8 idler posts,\nhub bearing)'),
    n('bracket', 'F'): lab('bracket', 'F', 'L bracket under the frame tab,\n2 x M3x12 + nuts'),
    n('plate', 'F'): lab('plate', 'F', 'top plate, down over the 7 barbs'),
}
for f in (1, 2):
    LABELS[n('idler', f'X{f}')] = lab('idler', f'X{f}', f'idler X{f} on its post')
    LABELS[n('pin_x', f'X{f}')] = lab('pin_x', f'X{f}', f'cap pin X{f}, down through the idler')
    LABELS[n('jaw', f'F{f}')] = lab('jaw', f'F{f}', f'jaw, finger {f}')
for x in L:
    LABELS[n(('crank', x), x)] = lab(('crank', x), x, 'crank A1, just laid on its bearing' if x == 'A1' else f'crank {x}')
    LABELS[n('pin_q', x)] = lab('pin_q', x, f'Q column pin {x}, up from below')
    LABELS[n('coupler', x)] = lab('coupler', x, f'coupler {x}, ring over the boss' + (' (flipped)' if x.endswith('2') else ''))
    LABELS[n('rocker', x)] = lab('rocker', x, f'rocker {x} on the Q journal')
    LABELS[n('pin_b', x)] = lab('pin_b', x, f'B pin {x}, pressed down')
    LABELS[n('pin_p', x)] = lab('pin_p', x, f'P pin {x}, pressed down' + (' (slot)' if x.startswith('B') else ''))
    if x != 'A1':
        LABELS[n('shaft', x)] = lab('shaft', x, f'crank shaft {x}, up from below')


# Fasteners for the 3D manual (record-only, drawn by the viewer; the pictures are unchanged). Positions from gen_v9's
# constants (leg frame = the assembly frame of the .sc); `at` = head seat / nut face, `axis` = direction going in.


# Tool hints (manuals.py uses them only where base/ has no size for the item): the M3 hex key size is the README step 0
# tools line ("2.5 mm hex key: M3 socket screws"), the nut size the generator's NUT_AF.
TOOL_CAP3 = 'hex key 2.5 mm (M3 ISO 4762 socket head; size from the README step 0 tools line)'
TOOL_NUT3 = f'nut driver {g.NUT_AF:g} mm or pliers (M3 nut; gen_v9 NUT_AF)'


def hardware(name):
    """Fasteners drawn by the 3D viewer (record-only); positions from gen_v9 constants. Each item carries a tool hint."""
    return [dict(h, tool=TOOL_NUT3 if h['kind'] == 'nut' else TOOL_CAP3) for h in _hardware(name)]


def _hardware(name):
    if name == 'step1_hub':
        # 4 x M3x10 down through the hub counterbores into the horn: heads on CB_FLOOR, on the D14 circle HUB_SCREWS
        return [dict(kind='cap', d=3, l=g.HORN_SCREW_LEN, at=[x, y, g.CB_FLOOR], axis=MZ, bom='M3×10 socket head',
                     label='M3×10 ISO 4762, hub to horn', host=HUB) for x, y in g.HUB_SCREWS]
    if name == 'step2_frame':
        # 2 x M3x12 up through the bracket flange (z -BR_T .. 0) and the frame tab (0 .. BASE_T), nuts on the tab top.
        # Head below / nut on top is this guide's choice (README: "screw the L bracket under the frame tab").
        out = [dict(kind='cap', d=3, l=12, at=[x, y, -g.BR_T], axis=PZ, bom='M3×12 socket head',
                    label='M3×12 ISO 4762, up through bracket + tab', host=FRAME, substep='tab screws')
               for x, y in g.TAB_SCREWS]
        out += [dict(kind='nut', d=3, at=[x, y, g.BASE_T], axis=MZ, bom='M3 hex nut', label='M3 nut ISO 4032, on the tab',
                     host=FRAME, substep='tab nuts') for x, y in g.TAB_SCREWS]
        return out
    if name == 'step10_on-the-so101':
        # 2 x M3x14 through the bracket arm (outer face y BR_Y0 + BR_T) and the follower wall holes (leg x 0,
        # z = WALL_HOLES_X - XB), nuts on the wall's inner face (y = YH - WALL_Y - WALL_T) in the servo pocket
        y_out, y_in = g.BR_Y0 + g.BR_T, g.YH - g.WALL_Y - g.WALL_T
        zs = [xw - g.XB for xw in g.WALL_HOLES_X]
        out = [dict(kind='cap', d=3, l=14, at=[0.0, y_out, z], axis=MY, bom='M3×14 socket head',
                    label='M3×14 ISO 4762, bracket to the follower wall', host=[n('bracket', 'F'), FOLLOWER],
                    substep='wall screws') for z in zs]
        out += [dict(kind='nut', d=3, at=[0.0, y_in, z], axis=PY, bom='M3 hex nut',
                     label='M3 nut ISO 4032, inside the servo pocket', host=[n('bracket', 'F'), FOLLOWER],
                     substep='wall nuts') for z in zs]
        return out
    return []


def view(bbs, yaw, pitch, k=1.25, dmin=110.0):
    """Camera aimed at the centre of the boxes, distance from their size."""
    lo = [min(b['min'][i] for b in bbs) for i in range(3)]
    hi = [max(b['max'][i] for b in bbs) for i in range(3)]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    d = math.dist(lo, hi)
    return bn.cam(c, yaw, pitch, max(dmin, k * d + 40))


def steps(allb):
    """(file, title, placed, new, pushes, camera, labels override, recorded) in README order."""
    bb = lambda names: [allb[b] for b in names]  # noqa: E731
    out = []
    done = []
    out.append(('step1_hub', '1  Hub onto the STS3215 horn (4 x M3x10)', SO101, HUB, [(HUB[0], MZ)],
                view(bb(HUB), -35, 25, dmin=175), {}, True))
    seq = [
        ('step2_frame', '2  Bench: L bracket under the frame tab (2 x M3x12 + nuts)', FRAME,
         [(n('bracket', 'F'), PZ)], (-135, 20), {}),
        ('step3_idlers', '3  Idlers on their posts, cap pins down through them', IDLERS,
         [(n('pin_x', 'X1'), MZ), (n('pin_x', 'X2'), MZ), (n('idler', 'X1'), MZ), (n('idler', 'X2'), MZ)], (-35, 35), {}),
        ('step4_cranks', '4  Cranks on the base, shafts up from below; crank A1 laid on', CRANKS,
         [(n(('crank', 'A1'), 'A1'), MZ)] + [(n('shaft', x), PZ) for x in L[1:]], (-35, 30), {}),
        ('step5_column-pins', '5  The 4 Q column pins up from below', QPINS,
         [(b, PZ) for b in QPINS], (-35, -20), {}),
        ('step6_couplers', '6  Couplers: ring over each eccentric boss', COUPLERS,
         [(b, MZ) for b in COUPLERS], (-35, 35), {}),
        ('step7_rockers', '7  Rockers on the Q journals, B pins pressed down', ROCKERS,
         [(n('pin_b', x), MZ) for x in L] + [(n('rocker', x), MZ) for x in L], (-35, 35), {}),
        ('step8_jaws', '8  Jaws, P pins pressed down through jaw into coupler', JAWS,
         [(b, MZ) for b in JAWS], (-35, 35), {}),
        ('step9_top-plate', '9  Top plate down over the 7 barbs', PLATE, [(PLATE[0], MZ)], (-35, 35), {}),
    ]
    for name, title, new, pushes, (yaw, pitch), over in seq:
        out.append((name, title, list(done), new, pushes, view(bb(new), yaw, pitch), over, True))
        if name == 'step4_cranks' and not RECORDING:
            out.append(('step4_cranks_top', '4  (top view) every eccentric boss the same way', list(done), new, [],
                        view(bb(new), 0, 89.9, k=1.1), {}, False))
        done += new
    # 10: the bench module (grey, moves as one) onto the hub; the parts that meet the SO-101 coloured
    key10 = [n('frame', 'F'), n(('crank', 'A1'), 'A1'), n('plate', 'F'), n('bracket', 'F')]
    over10 = {n('frame', 'F'): f"{g.PN['frame']} {parts.name(g.PN['frame'])}\n= module from step 9 (grey parts too):\n"
                               "down onto the hub, its D4 shaft\nthrough the frame bearing",
              n(('crank', 'A1'), 'A1'): f"{g.PN[('crank', 'A1')]} {parts.name(g.PN[('crank', 'A1')])}\n"
                                        "= crank A1: turn the horn until\nthe 2 hub pegs drop in",
              n('plate', 'F'): f"{g.PN['plate']} {parts.name(g.PN['plate'])}\n= push the module down here;\nthe hub shaft barb clicks above it",
              n('bracket', 'F'): f"{g.PN['bracket']} {parts.name(g.PN['bracket'])}\n"
                                 "= bracket to the follower -Y wall,\n2 x M3x14 + nuts in the servo pocket"}
    out.append(('step10_on-the-so101', '10  Module onto the hub; bracket to the follower wall',
                SO101 + HUB + [b for b in MODULE if b not in key10], key10, [(n('plate', 'F'), MZ)],
                view(bb(MODULE + HUB), -135, 20, k=1.0), over10, True))
    if not RECORDING:
        every = SO101 + HUB + MODULE
        whole = bb(every)
        out += [('done_iso', 'Done: v9 on the SO-101 gripper (iso)', every, [], [], view(whole, -35, 25, k=0.95), {}, False),
                ('done_front', 'Done: side view (from the gripper\'s +Y = assembly -Y)', every, [], [],
                 view(whole, 0, 0, k=0.95), {}, False),
                ('done_top', 'Done: top view (+Z toward the viewer)', every, [], [], view(whole, 0, 89.9, k=0.95), {}, False)]
    return out


def main(only):
    allb = bn.bodies(SC)
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    for name, title, placed, new, pushes, camera, over, _rec in steps(allb):
        if only and name not in only:
            continue
        missing = [b for b in placed + new if b not in allb]
        assert not missing, f'{name}: not in the model: {missing}'
        labels = dict(LABELS, **over)
        # record-only (animated manual): the bench module goes onto the hub as one, led by the pushed top plate
        groups = {PLATE[0]: [b for b in MODULE if b != PLATE[0]]} if name == 'step10_on-the-so101' else None
        bn.render_step(SC, f'{OUT}/{name}.png', allb, title, placed, new, labels, pushes, camera, groups=groups,
                       hardware=hardware(name))
        if not new and not RECORDING:
            # overview pictures (README top, done_*): no legend, so drop the empty side panel
            from PIL import Image
            png = os.path.join(ROOT, OUT, f'{name}.png')
            im = Image.open(png)
            im.crop((0, 0, bn.W, im.height)).save(png)


if __name__ == '__main__':
    main(sys.argv[1:])
