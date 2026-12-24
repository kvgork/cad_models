"""Step pictures of the v9b build plan (README "Build plan"), in the build-plan standard of tools/build_guide_named.py:
every new part in its own colour and named in a legend, push arrows, axis inset, camera aimed at the step's new parts.

    python3 strandbeest_gripper/tools/build_guide_v9b.py [step names]     (needs the built .sc: gen_v9b + verify_v9b)

Order: the housing goes on the wrist-roll horn first (2 of its 4 roll screws are under the servo pocket), or on the
tester adapter GRIP-0002 (step 1b); then the gripper STS3215 slides in from the rear and gets its 2 screws from the
front (the frame covers that face later); then the hub onto the horn through the bulkhead bore; the mechanism is built
on the bench as v9 (pins and shafts from below, top plate over the barbs last) with crank A1 loose; then the module
goes onto the hub and its tab is screwed to the housing wing.

The SO-101 wrist (LIB-0006 + the roll STS3215) and the tester (GRIP-0069 X2 + GRIP-0002 STEP exports) are not in the
assembly .sc: the steps that show them insert them with drive commands (render_step's `drive`), placed as in
verify_v9b.py. Assembly frame of the .sc (v9's leg frame): +Z = along the gripper horn axis, toward the top plate;
+X = toward the jaw tips (= along the wrist-roll axis, away from the arm); the wrist is at -X.

The animated manual (tools/manuals.py) records one render_step per README step row; the done_* pictures are only
made when not recording.
"""
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_guide_named as bn  # noqa: E402
import gen_v9b as v  # noqa: E402
import verify_v9b as vf  # noqa: E402

g = v.g
parts = g.parts
VDIR = v.VDIR
SC = f'{VDIR}/cad/{parts.fname(v.ASSY)}.sc'
OUT = f'{VDIR}/docs/build'
L = g.LEGS
SERVO = 'STS3215_03a v1'
L6B, RSB = vf.L6[1], vf.RB
PZ, MZ, PX, MX = [0, 0, 1], [0, 0, -1], [1, 0, 0], [-1, 0, 0]
RECORDING = bool(os.environ.get('BUILD_GUIDE_RECORD'))


def n(key, i):
    return g.cname(key, i)


def lab(key, i, what):
    pn = g.PN[key]
    return f"{pn} {parts.name(pn)}\n= {what}"


def wrist_cmds():
    Tw = vf.LEG_FROM_MOUNT @ vf.L6_TO_MOUNT
    return [{"command": "file.insert_step", "params": {"path": vf.L6[0], "name": "wrist_L6"}},
            {"command": "occurrence.move", "params": {"occurrence": "wrist_L6:1", "move_grounded": True, "to_matrix": vf.m34(Tw)}},
            {"command": "file.insert_step", "params": {"path": vf.ROLL_SERVO[0], "name": vf.ROLL_SERVO[1]}},
            {"command": "occurrence.move", "params": {"occurrence": f"{vf.ROLL_SERVO[1]}:1", "move_grounded": True,
                                                      "to_matrix": vf.m34(Tw @ vf.SERVO_IN_L6)}}]


def tester_cmds():
    P2M = np.eye(4)
    P2M[:3, 3] = (-vf.MOUNT_IN_PLATE[0], -vf.MOUNT_IN_PLATE[1], -vf.MOUNT_IN_PLATE[2])
    Tp = vf.LEG_FROM_MOUNT @ P2M
    Ta = Tp @ np.array([[1, 0, 0, vf.ADAPTER_IN_PLATE[0]], [0, 1, 0, vf.ADAPTER_IN_PLATE[1]], [0, 0, 1, vf.ADAPTER_IN_PLATE[2]], [0, 0, 0, 1.0]])
    out = []
    for (path, nm), T in zip(vf.TESTER, (Tp, Ta)):
        out += [{"command": "file.insert_step", "params": {"path": path, "name": nm}},
                {"command": "occurrence.move", "params": {"occurrence": f"{nm}:1", "move_grounded": True, "to_matrix": vf.m34(T)}}]
    return out


WRIST = [L6B, RSB]
TESTER = list(vf.TESTER_B)
HOUSING = [n('housing', 'H')]
HUB = [n('hub', 'A1')]
FRAME = [n('frame', 'F')]
IDLERS = [n('idler', 'X1'), n('idler', 'X2'), n('pin_x', 'X1'), n('pin_x', 'X2')]
CRANKS = [n(('crank', x), x) for x in L] + [n('shaft', x) for x in L[1:]]
QPINS = [n('pin_q', x) for x in L]
COUPLERS = [n('coupler', x) for x in L]
ROCKERS = [n('rocker', x) for x in L] + [n('pin_b', x) for x in L]
JAWS = [n('jaw', 'F1'), n('jaw', 'F2')] + [n('pin_p', x) for x in L]
PLATE = [n('plate', 'F')]
MODULE = FRAME + IDLERS + CRANKS + QPINS + COUPLERS + ROCKERS + JAWS + PLATE

LABELS = {
    L6B: 'LIB-0006 SO-101 wrist bracket (stays)',
    RSB: 'LIB-0009 STS3215 wrist-roll servo (stays)',
    'baseplate': 'GRIP-0069 X2 tester baseplate',
    'adapter': 'GRIP-0002 tester adapter (horn copy)',
    SERVO: 'LIB-0009 STS3215 gripper servo, horn on\n= in from the rear, horn through the bore;\n'
           '2 stock servo screws from the front',
    n('housing', 'H'): lab('housing', 'H', 'housing onto the roll horn:\n4 x stock M3x6, 2 down the\nbulkhead-top access bores'),
    n('hub', 'A1'): lab('hub', 'A1', 'hub on the horn, 4 x M3x10\n(its D4 shaft is crank A1\'s shaft)'),
    n('frame', 'F'): lab('frame', 'F', 'frame, base down (bench)'),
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


# ---------------------------------------------------------------------------- fasteners (record-only, 3D viewer)
# Tool hints: the README step 0 tools line ("2.5 mm hex key: M3 socket screws; 5.5 mm nut driver or pliers: M3 nuts")
# and gen_v9 NUT_AF (the v9b tab nut is v9's). Used by manuals.py only where base/ has no size for the item.
TOOL_CAP3 = 'hex key 2.5 mm (M3 ISO 4762 socket head; size from the README step 0 tools line)'
TOOL_NUT3 = f'nut driver {g.NUT_AF:g} mm or pliers (M3 nut; gen_v9 NUT_AF)'
MX_ = [-1, 0, 0]


def _roll_screws(length, bom, what):
    """4 x M3 down (mount -Z = leg -X) through the housing roll hub into the roll horn (or the GRIP-0002 inserts): heads
    on the counterbore floor v.ROLL_CB_Z at v.ROLL_SCREWS (mount x, y). Mount y > 0: the 2 at the rear, straight in
    from the open pocket; y < 0: the 2 under the bulkhead, down its access bores (README step 1)."""
    out = []
    for x, y in v.ROLL_SCREWS:
        rear = y > 0
        out.append(dict(kind='cap', d=3, l=length, at=list(v.L(x, y, v.ROLL_CB_Z)), axis=MX_, bom=bom,
                        label=f'M3×{length:g} ISO 4762 {what}, ' + ('rear, from the pocket' if rear else 'down an access bore'),
                        host=HOUSING, substep='roll screws, rear' if rear else 'roll screws, access bores'))
    return out


def hardware(name):
    """Fasteners drawn by the 3D viewer (record-only), positions from gen_v9b / gen_v9 constants. Not placed: the 2
    stock M2 servo screws of step 2 (their length is NEEDS CHECK in fasteners.json, so the viewer would guess it)."""
    if name == 'step1_housing-on-wrist':
        out = _roll_screws(6, 'M3×6 socket head', 'stock roll-horn screw (NEEDS CHECK)')
    elif name == 'step1b_housing-on-tester':
        out = _roll_screws(8, 'M3×8 socket head', 'into the GRIP-0002 inserts')
    elif name == 'step3_hub':
        # as v9 step 1: 4 x M3x10 down through the hub counterbores into the horn, heads on gen_v9 CB_FLOOR
        out = [dict(kind='cap', d=3, l=g.HORN_SCREW_LEN, at=[x, y, g.CB_FLOOR], axis=MZ, bom='M3×10 socket head',
                    label='M3×10 ISO 4762, hub to horn', host=HUB) for x, y in g.HUB_SCREWS]
    elif name == 'step11_module-on':
        # frame tab (leg z 0 .. gen_v9 BASE_T) on the housing wing (mount y WING_Y = leg z -0.05 .. -6.05): heads on the
        # tab top, down (-Z) through tab + wing, nuts on the wing's back face (README step 11); at gen_v9 TAB_SCREWS
        back = v.L(0, v.WING_Y[1], 0)[2]
        out = [dict(kind='cap', d=3, l=14, at=[x, y, g.BASE_T], axis=MZ, bom='M3×14 socket head',
                    label='M3×14 ISO 4762, frame tab to housing wing', host=[n('frame', 'F'), HOUSING[0]],
                    substep='tab screws') for x, y in g.TAB_SCREWS]
        out += [dict(kind='nut', d=3, at=[x, y, back], axis=PZ, bom='M3 hex nut', label="M3 nut ISO 4032, on the wing's back face",
                     host=[n('frame', 'F'), HOUSING[0]], substep='tab nuts') for x, y in g.TAB_SCREWS]
    else:
        out = []
    return [dict(h, tool=TOOL_NUT3 if h['kind'] == 'nut' else TOOL_CAP3) for h in out]


def view(bbs, yaw, pitch, k=1.25, dmin=110.0):
    lo = [min(b['min'][i] for b in bbs) for i in range(3)]
    hi = [max(b['max'][i] for b in bbs) for i in range(3)]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    return bn.cam(c, yaw, pitch, max(dmin, k * math.dist(lo, hi) + 40))


def helper_boxes():
    """bboxes of the wrist / tester bodies the drive commands insert (from a scratch overlay of the .sc)."""
    out = {}
    with tempfile.TemporaryDirectory() as td:
        for cm in (wrist_cmds(), tester_cmds()):
            s, o = os.path.join(td, 's.json'), os.path.join(td, 'o.sc')
            import json
            json.dump(cm, open(s, 'w'))
            subprocess.run(['solidcraft-cli', 'run', s, '--in', SC, '--save', o], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
            for b, bb in bn.bodies(o).items():
                if b in WRIST + TESTER:
                    out[b] = bb
    return out


def steps(allb):
    """(file, title, placed, new, pushes, camera, labels override, drive, recorded) in README order."""
    bb = lambda names: [allb[b] for b in names]  # noqa: E731
    W, T = wrist_cmds(), tester_cmds()
    out = [('step1_housing-on-wrist', '1  Housing onto the wrist-roll horn (4 x stock M3x6)', WRIST, HOUSING, [(HOUSING[0], MX)],
            view(bb(HOUSING + WRIST), -60, 20, k=0.9, dmin=200), {}, W, True),
           ('step1b_housing-on-tester', '1b  Or: housing onto the tester adapter GRIP-0002 (4 x M3x8)', TESTER, HOUSING,
            [(HOUSING[0], MX)], view(bb(HOUSING + ['adapter']), -60, 20, k=1.0, dmin=220),
            {HOUSING[0]: lab('housing', 'H', 'housing onto the adapter boss:\n4 x M3x8 into its inserts, 2 down\nthe bulkhead-top access bores')}, T, True),
           ('step2_servo', '2  Gripper STS3215 in from the rear; 2 stock servo screws from the front', WRIST + HOUSING, [SERVO],
            [(SERVO, PZ)], view(bb(HOUSING + [SERVO]), -150, 25, dmin=200), {}, W, True),
           ('step3_hub', '3  Hub onto the horn through the bulkhead bore (4 x M3x10)', WRIST + HOUSING + [SERVO], HUB,
            [(HUB[0], MZ)], view(bb(HOUSING + HUB), -35, 30, dmin=190), {}, W, True)]
    done = []
    seq = [
        ('step4_idlers', '4  Bench: idlers on the frame posts, cap pins down through them', FRAME + IDLERS,
         [(n('pin_x', 'X1'), MZ), (n('pin_x', 'X2'), MZ), (n('idler', 'X1'), MZ), (n('idler', 'X2'), MZ)], (-35, 35)),
        ('step5_cranks', '5  Cranks on the base, shafts up from below; crank A1 laid on', CRANKS,
         [(n(('crank', 'A1'), 'A1'), MZ)] + [(n('shaft', x), PZ) for x in L[1:]], (-35, 30)),
        ('step6_column-pins', '6  The 4 Q column pins up from below', QPINS, [(b, PZ) for b in QPINS], (-35, -20)),
        ('step7_couplers', '7  Couplers: ring over each eccentric boss', COUPLERS, [(b, MZ) for b in COUPLERS], (-35, 35)),
        ('step8_rockers', '8  Rockers on the Q journals, B pins pressed down', ROCKERS,
         [(n('pin_b', x), MZ) for x in L] + [(n('rocker', x), MZ) for x in L], (-35, 35)),
        ('step9_jaws', '9  Jaws, P pins pressed down through jaw into coupler', JAWS, [(b, MZ) for b in JAWS], (-35, 35)),
        ('step10_top-plate', '10  Top plate down over the 7 barbs', PLATE, [(PLATE[0], MZ)], (-35, 35)),
    ]
    for name, title, new, pushes, (yaw, pitch) in seq:
        out.append((name, title, list(done), new, pushes, view(bb(new), yaw, pitch), {}, [], True))
        done += new
    key = [n('frame', 'F'), n(('crank', 'A1'), 'A1'), n('plate', 'F')]
    over = {n('frame', 'F'): f"{g.PN['frame']} {parts.name(g.PN['frame'])}\n= module from step 10 (grey parts too):\n"
                             "down onto the hub, D4 shaft through the\nframe bearing; tab on the housing wing,\n2 x M3x14 + nuts",
            n(('crank', 'A1'), 'A1'): f"{g.PN[('crank', 'A1')]} {parts.name(g.PN[('crank', 'A1')])}\n"
                                      "= crank A1: turn the horn until\nthe 2 hub pegs drop in",
            n('plate', 'F'): f"{g.PN['plate']} {parts.name(g.PN['plate'])}\n= push the module down here;\nthe hub shaft barb clicks above it"}
    out.append(('step11_module-on', '11  Module onto the hub; frame tab to the housing wing (2 x M3x14 + nuts)',
                WRIST + HOUSING + [SERVO] + HUB + [b for b in MODULE if b not in key], key, [(n('plate', 'F'), MZ)],
                view(bb(MODULE + HOUSING), -135, 20, k=1.0), over, W, True))
    if not RECORDING:
        every = WRIST + HOUSING + [SERVO] + HUB + MODULE
        whole = bb(every)
        out += [('done_iso', 'Done: v9b on the SO-101 wrist (iso)', every, [], [], view(whole, -50, 25, k=0.85), {}, W, False),
                ('done_side', 'Done: side view (from -Y)', every, [], [], view(whole, 0, 0, k=0.85), {}, W, False),
                ('done_tester', 'Done: v9b on the gripper tester (GRIP-0069 + GRIP-0002)', TESTER + HOUSING + [SERVO] + HUB + MODULE, [], [],
                 view(bb(TESTER + HOUSING + MODULE), -50, 25, k=0.8), {}, T, False)]
    return out


def main(only):
    base = bn.bodies(SC)
    extra = helper_boxes()
    allb = dict(base, **extra)
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    for name, title, placed, new, pushes, camera, over, drive, _rec in steps(allb):
        if only and name not in only:
            continue
        helpers = [b for b in extra if b in placed]
        step_b = dict(base, **{b: extra[b] for b in helpers})
        missing = [b for b in placed + new if b not in step_b]
        assert not missing, f'{name}: not in the model: {missing}'
        labels = dict(LABELS, **over)
        # record-only (animated manual): the bench module goes onto the hub as one, led by the pushed top plate
        groups = {PLATE[0]: [b for b in MODULE if b != PLATE[0]]} if name == 'step11_module-on' else None
        bn.render_step(SC, f'{OUT}/{name}.png', step_b, title, placed, new, labels, pushes, camera, drive=drive, helpers=helpers,
                       groups=groups, hardware=hardware(name))
        if not new and not RECORDING:
            from PIL import Image
            png = os.path.join(ROOT, OUT, f'{name}.png')
            im = Image.open(png)
            im.crop((0, 0, bn.W, im.height)).save(png)


if __name__ == '__main__':
    main(sys.argv[1:])
