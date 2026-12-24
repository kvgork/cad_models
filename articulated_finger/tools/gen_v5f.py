"""Generate the v5f kit (GRIP-9036): the v5d finger (GRIP-9031: steel dowels, M2 ball joints on threaded rod, printed D8
sway journal) on a servo base with three Feetech SCS0009, so ONE finger can be tested on both bases.

User (2026-12-20): "Create a plate in bambulab that has the finger design with the ordered parts, both for a manual
control and a base that can use the SCS0009 servos so I can test both." User decisions (2026-12-20): one finger, two
bases (the v5d manual base GRIP-9031 and this servo base); sway joint = v5d's printed journal; PLA bodies + PETG pins.

    python3 articulated_finger/tools/gen_v5f.py         writes v5f_metal-servo/cad/GRIP-9036_assy-finger-metal-servo.json
    python3 articulated_finger/tools/verify_v5f.py      builds the .sc + exports, then checks
    python3 articulated_finger/tools/scan_v5f.py        dense collision scan (pairs with the servo base)

What it is: gen_v5d.build() (every v5d finger part, hook, relief and dowel, unchanged: the finger parts keep v5d's part
numbers and must come out as the same solids) with the manual base swapped for v5a's servo base:
  - frame GRIP-0220 -> GRIP-0216 (v5a's servo frame, gen_v5.frame_a, unchanged: same sway bore D8.2, stop pads,
    dovetail; three SCS0009 pockets with tab pilots and cable windows) + the three SCS0009 STEPs (LIB-0010) placed as v5a.
  - hand shafts GRIP-0276 / 0277 / 0278 + levers -> servo horns GRIP-0304 / 0305 / 0306: v5a's horn (gen_v5.horn_a:
    D4.1 bore on the 20T spline, 1.2 web for the M2 x 4 horn screw) with v5d's ball-stud arm: the same arm layer and
    outline as the hand shafts (gen_v5d keeps v5m's arm layer = v5a's), the K holes tapped M2 (D1.6) for the same
    M2 x 8 ball studs at the same ball centres, so the bought rods fit both bases without re-zeroing. GRIP-0305 gets
    GRIP-0277's K1 boss (D3.4, 2.2 proud) with its K2 flat, and GRIP-0277's arm-front reliefs (v5d's drawn-pose relief
    scan + its play reliefs), and its 0.9 arm-front recess: in the arm layer the horn is the shaft's arm, nothing more.
  - no levers, no lever screws / washers, no brake (the servo holds the pose); the cap GRIP-0204 stays (journal).
The horn joints HORN0..2 are the servo outputs (frame -> horn revolutes, as v5a), driven by the inverse model.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5d as gd  # noqa: E402
import gen_v5m as vm  # noqa: E402
from finger_common import c  # noqa: E402

hw = vm.hw
VDIR = 'articulated_finger/v5f_metal-servo'
ASSY = 'GRIP-9036'
HORN_PN = {'drive_k0': 'GRIP-0304', 'drive_k1': 'GRIP-0305', 'drive_curl': 'GRIP-0306'}
PN_F = dict(gd.PN_D, frame='GRIP-0216', **HORN_PN)    # 'lever' / 'lever_curl' stay in the map only so gen_v5's
#                                                       v5b rig list can name them; their rigid joints are stripped
SAME_AS_V5D = ('proximal', 'middle', 'distal', 'link2', 'link_dorsal', 'crank_p', 'crank_n', 'fork', 'cap')
SAME_AS_V5A = ('frame',)
NEW = tuple(HORN_PN)
SNAME = tuple(f"{f.parts.fname('LIB-0010')}_{k}"
              for k in ('K0', 'K1', 'K2'))     # servo components: <PN>_<name>_<instance>
SERVO_PN, SERVO_DESC = 'LIB-0010', 'SERVO, FEETECH SCS0009, MICRO BUS SERVO, 20T SPLINE (VENDOR STEP)'
SCRATCH = os.environ.get('V5F_SCRATCH', os.path.join(tempfile.gettempdir(), 'v5f_scratch'))
INFO = {}


def relief_file(src, name):
    """v5d's relief data with its GRIP-0277 host renamed to GRIP-0305 (the same arm in the same place), written to
    SCRATCH: v5f derives its reliefs, it has no relief data of its own."""
    os.makedirs(SCRATCH, exist_ok=True)
    old = f"{f.parts.fname(gd.PN_D['drive_k1'])}_S"
    new = f"{f.parts.fname(HORN_PN['drive_k1'])}_S"
    data = json.load(open(src))
    out = {(new if h == old else h): v for h, v in data.items()}
    assert old in data and set(out) - set(data) == {new}, sorted(data)
    p = os.path.join(SCRATCH, name)
    json.dump(out, open(p, 'w'), indent=0, sort_keys=True)
    return p


def horn_hook(_fn):
    """Replaces gen_v5d.shaft_hook: v5a's horn (gen_v5.horn_a) in place of the hand shaft, plus the shaft_hook parts
    that belong to the arm (K1 boss with its tap and flat); no lever pilot, washer or PT screw (no lever)."""
    def w(A, i, K):
        n = v5.horn_a(A, i, K)
        if i == 1 and vm.K1_OUT > 0:
            x0 = K[0] + vm.COLLAR + vm.SEAT
            gd.K1_AT.update(K=K, x0=x0, n=n)
            v5.cyl_x(gd.K1_BOSS_D, K[1], K[2], x0, x0 + vm.K1_OUT + 0.5, "join", n, f"{n}_K1_boss")
            v5.cyl_x(vm.TAP_M2, K[1], K[2], x0 - 0.01, x0 + vm.K1_OUT + 1.0, "cut", n, f"{n}_K1_boss_tap")
            gd.k1_flat(n, K, gd.K1_FLAT['x'], f"{n}_K1_boss_flat")
        return n
    return w


def strip_levers(A):
    """gen_v5.build('b') names the levers in its rig list (rigid joints) and adds the brake parameter: v5f has neither."""
    lev = {A.cname('lever', f'V{i}') for i in range(2)} | {A.cname('lever_curl', 'V2')}
    out, n = [], {'rigid': 0, 'param': 0}
    for x in f.cmds:
        p = x['params']
        if x['command'] == 'joint.as_built' and p.get('type') == 'rigid' and p['b'][:-2] in lev:
            n['rigid'] += 1
            continue
        if x['command'] == 'parameters.add' and p['name'] == 'brake_squeeze':
            n['param'] += 1
            continue
        assert not any(l_ in json.dumps(x) for l_ in lev), x
        out.append(x)
    assert n == {'rigid': 3, 'param': 1}, n
    f.cmds[:] = out
    return n


def finish_f(A):
    """Runs where gen_v5d.build calls finish_d: levers out, servo metadata, then v5d's finish_d (metadata + exports)."""
    INFO['stripped'] = strip_levers(A)
    assert not any(k in ('lever', 'lever_curl') for k, _ in A.comps)
    c("component.activate", component=0)
    for s_ in SNAME:
        c("component.metadata.set", component=s_, part_number=SERVO_PN, description=SERVO_DESC, bom_type="purchased")
    _FINISH(A)


_FINISH = gd.finish_d


def build():
    INFO.clear()
    saved = dict(VDIR=gd.VDIR, ASSY=gd.ASSY, PN_D=gd.PN_D, finish_d=gd.finish_d, shaft_hook=gd.shaft_hook,
                 RF=gd.RELIEF_FILE, PRF=gd.PLAY_RELIEF_FILE, frame_b=v5.frame_b, SNAME=v5.SNAME)
    rf = relief_file(gd.RELIEF_FILE, 'v5f_reliefs.json')
    prf = relief_file(gd.PLAY_RELIEF_FILE, 'v5f_play_reliefs.json')
    gd.VDIR, gd.ASSY, gd.PN_D, gd.finish_d, gd.shaft_hook = VDIR, ASSY, dict(PN_F), finish_f, horn_hook
    gd.RELIEF_FILE, gd.PLAY_RELIEF_FILE = rf, prf
    v5.frame_b = v5.frame_a                    # the servo frame (v5a) where gen_v5.build('b') makes the manual one
    v5.SNAME = SNAME
    try:
        A, info = gd.build()
    finally:
        gd.VDIR, gd.ASSY, gd.PN_D, gd.finish_d, gd.shaft_hook = (saved[k] for k in ('VDIR', 'ASSY', 'PN_D', 'finish_d', 'shaft_hook'))
        gd.RELIEF_FILE, gd.PLAY_RELIEF_FILE, v5.frame_b, v5.SNAME = saved['RF'], saved['PRF'], saved['frame_b'], saved['SNAME']
    assert A.vdir == VDIR and A.pn['frame'] == 'GRIP-0216' and all(A.pn[k] == p for k, p in HORN_PN.items())
    info.update(v5f=dict(INFO))
    return A, info


def write():
    A, info = build()
    js = A.write()
    write_fasteners()
    return A, info, js


FASTENER_TEXT = {k: v for k, v in gd.FASTENER_TEXT.items() if k not in ('pt_k25x6', 'washer_m25_l')}
FASTENER_TEXT['screw_m2x8'] = ("Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024)",
                               "ball studs: 2 lugs (proximal) + 3 horns (servo horns GRIP-0304 / 0305 / 0306), into M2 tapped "
                               "1.6 holes. The 3 horn studs are the screws you take out to move the finger between bases")
SERVO_LINES = [  # bought with the SCS0009 (not modelled as parts); v5a's numbers, NEEDS CHECK on the real servos
    dict(qty=3, where="each horn (GRIP-0304 / 0305 / 0306) onto its SCS0009 spline, from the front (-X) through the horn's "
                      "D4.1 bore; 1.2 mm web under the head (v5a's horn seat)",
         items=["M2 x 4 pan head machine screw, horn screw (supplied with the SCS0009; NEEDS CHECK: head must be <= D3.9 to "
                "enter the knuckle horns' D4.1 bore)"]),
    dict(qty=6, where="SCS0009 mounting tabs onto the frame GRIP-0216 front (2 per servo, D1.6 pilots 7 deep)",
         items=["M2 x 6 self-tapping screw, servo tab screw (supplied with the SCS0009; NEEDS CHECK)"]),
]


def write_fasteners():
    """fasteners.json: the finger's bought parts counted from the build (as gen_v5d) + the servo screws (supplied)."""
    n = {}
    for h in vm.HWLIST:
        if h['role'] == 'ball':
            continue
        n[h['key']] = n.get(h['key'], 0) + 1
    assert set(n) == set(FASTENER_TEXT), sorted(set(n) ^ set(FASTENER_TEXT))
    lines = [dict(qty=n[k], where=w, items=[it]) for k, (it, w) in FASTENER_TEXT.items()] + SERVO_LINES
    note = ("All bought hardware of v5f: the v5d finger's (counted from the assembly script, gen_v5f.write_fasteners) plus "
            "the SCS0009 screws. If you already built v5d, the finger's hardware is the same set: only the servo screws are "
            "new (the 3 horn ball-stud screws move with the balls from the hand shafts to the horns). The 3 servos "
            "(LIB-0010) are listed in the README, not here. Dowel holes: press 3.1 (CA glue if loose), turning 3.02 "
            "(ream 3.0 H7). M2 ball studs: drill 1.6, tap M2. MCP dowels: CA in the fork cheek. "
            "Curl rod: its E-end socket has no room for a nut and holds on its own self-tapped plastic thread (gel CA only if it turns easily; no Loctite on the plastic sockets). Fits not printed yet: NEEDS PRINT TEST (fit coupons GRIP-0227..0235 first). "
            "Test both, manual base first: the v5d manual base also needs v5d's 3 PT screws 2.5 x 6 (LIB-0029) and 3 large M2.5 washers (LIB-0030) for its levers; they are not counted here.")
    p = os.path.join(f.ROOT, VDIR, 'fasteners.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(dict(note=note, lines=lines), open(p, 'w'), indent=1, ensure_ascii=False)
    return n


def hardware_bom(js=None):
    """Purchased parts in the script per PN, the servos (LIB-0010) included."""
    return vm.hardware_bom(js or f"{VDIR}/cad/{f.parts.fname(ASSY)}.json")


if __name__ == '__main__':
    A, info, js = write()
    print(js, len(f.cmds), 'steps')
    print('v5f', info['v5f'])
    print('reliefs', info['reliefs'])
    print('hardware', hardware_bom())
    print('horn limits', info['horn_limits'])
