"""Generate the v5g kit (GRIP-9041): the v5d finger (steel dowels, M2 ball joints on threaded rod, printed D8 sway journal)
with 12 mm deep slim phalanges and slide-in TPU pads, ONE finger for both bases (v5d hand-lever base, v5f servo base).

User (2026-12-27): "Great I want to continue with the 251 latice, the 0267 and the 265 and 266. Those have the most
compliance. Make them ready to incorporate into the latest finger model, make 1 plate will all pads on there, then also
make a update finger where I can slide them in. I only need one finger as they should be replacable".
User decisions (2026-12-27): finger body "Slim 12 mm v5d" (concept v5_pads_slim option A on v5d's metal-hardware finger),
base "Fits both" (v5d manual base GRIP-0220 + hand shafts, v5f servo base GRIP-0216 + horns, both unchanged), pads
"4 full sets" (4 designs x proximal / middle / distal on one TPU 90A plate).

    python3 articulated_finger/tools/gen_v5g.py            writes v5g_slim-pads/cad/GRIP-9041_assy-finger-slim-pads.json
    python3 articulated_finger/tools/gen_v5g.py --servo    writes the servo-base check script (scratch, no exports)
    python3 articulated_finger/tools/verify_v5g.py         builds the .sc + exports, then checks (both bases)

What it is (nothing in gen_v5 / gen_v5d / gen_v5_slim / padsv5 is changed; everything is patched here, in-process):
  1. gen_v5_slim is imported FIRST: it re-fits the DIP link in fingerlinks3 before anything else reads it (P1 (0, 4.75) /
     D1 (-2.75, 4.5), coupling <= 1.93 deg from v5) and registers the pillow designs in padsv5.
  2. gen_v5d.build() makes v5d's finger + manual base (all its hooks, dowels, ball joints, reliefs), with:
       phalanges   gen_v5_slim.trim (12 mm: palm x -6 above the proximal palm step z 76.2, back x 6 outside R 8 humps,
                   distal tip R 6 about z 146.5, PIP stop block on the proximal), then gen_v5_pads.slot_cuts (padsv5 set
                   'slimfinger': proximal 2 dovetail slots, middle 1, distal 1 at 118 deg; one snap dimple per slot)
       DIP link    gen_v5_slim.bar_slim / sweep_slim (bar 2.4 x 2.4, bosses r 3.05, sweep cut in the link's true shape)
       reliefs     v5d's relief files with the proximal's host renamed GRIP-0268 -> GRIP-0326 (same lugs, rods, sockets in
                   the same place; the slim trims are above the lug bosses)
     The crank, fork, cap, dorsal link and crank plates are v5d's parts (same solids, checked by verify_v5g).
  3. The pads (padsv5 / pillowpads design functions on the slim envelope, gen_v5_pads.insert): 4 sets x 3 phalanges.
     The lattice set (the box envelope, the largest pads) is mounted on the finger (rigid to its phalanx); the three pillow
     sets are parked rigid on the base behind the frame (x + PARK_DX) so the print list counts them. S5 and S7 share their
     proximal pad (both fin-ray crown 1, corners R 2): one part number, qty 2.
  4. The base (frame, hand shafts, levers, lever screws / washers) is in the assembly for the joints and the checks, with
     bom_type "reference": it is v5d's base, not part of this kit (tools/printlist.py skips reference components).
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v5_slim as sl  # noqa: E402   (FIRST: patches fingerlinks3 / padsv5 on import)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5_pads as gp  # noqa: E402
import gen_v5d as gd  # noqa: E402
import gen_v5m as vm  # noqa: E402
import padsv5 as pd  # noqa: E402
import pillowpads as pp  # noqa: E402
from finger_common import c  # noqa: E402

hw = vm.hw
g = v5.g
VDIR = 'articulated_finger/v5g_slim-pads'
ASSY = 'GRIP-9041'
PN_SLIM = {'proximal': 'GRIP-0326', 'middle': 'GRIP-0327', 'distal': 'GRIP-0328', 'link2': 'GRIP-0329'}
PH_KEY = {'proximal': 'P', 'middle': 'M', 'distal': 'D'}
# pad sets: (tag, padsv5 design key, {phalanx: PN}, coupon it comes from, note)
PAD_SETS = [
    ('L', 'lattice-slicer', {'proximal': 'GRIP-0330', 'middle': 'GRIP-0331', 'distal': 'GRIP-0332'}, 'GRIP-0251 (P2A)',
     'lattice A: solid box envelope, the lattice is the slicer gyroid (per-object setting on the TPU plate)'),
    ('S5', 'pillow-finray-c1', {'proximal': 'GRIP-0333', 'middle': 'GRIP-0334', 'distal': 'GRIP-0335'}, 'GRIP-0265 (PW1)',
     'pillow fin-ray crown 1 / 1 / 1, corners R 2'),
    ('S6', 'pillow-hollow-c2', {'proximal': 'GRIP-0336', 'middle': 'GRIP-0337', 'distal': 'GRIP-0338'}, 'GRIP-0266 (PW2)',
     'hollow pillow crown 1 / 2 / 2, corners R 2, snap cells + air chambers'),
    ('S7', 'pillow-finray-c2', {'proximal': 'GRIP-0333', 'middle': 'GRIP-0339', 'distal': 'GRIP-0340'}, 'GRIP-0267 (PW3)',
     'pillow fin-ray crown 1 / 2 / 2, corners R 2 (proximal = S5\'s: same crown 1 fin-ray, same part)'),
]
MOUNTED = 'L'                   # the box-envelope set: every pillow lies inside it (verify_v5g), so its clearances cover all
PARK_DX = 100.0                 # parked pad sets: behind the frame (frame x <= 35.8, levers to ~x 70), nothing moves there
PARK_DY = {'S5': -30.0, 'S6': 0.0, 'S7': 30.0}
BASE_REF = ('frame', 'lever', 'lever_curl', 'drive_k0', 'drive_k1', 'drive_curl')   # v5d's manual base: reference only
SERVO_REF = ('frame', 'drive_k0', 'drive_k1', 'drive_curl')                         # v5f's servo base (servo variant)
SAME_AS_V5D = ('link_dorsal', 'crank_p', 'crank_n', 'fork', 'cap')                  # finger parts kept from v5d
SERVO_VDIR = '.agent-state/v5g_servo'          # servo-base check script (no exports): verify_v5g builds and checks it
INFO = {}


def pad_key(tag, ph):
    return f'pad_{tag}_{ph}'


def pad_inst(tag, ph):
    return f'{tag}{PH_KEY[ph]}'


def pn_map(servo=False):
    pn = dict(gd.PN_D, **PN_SLIM)
    if servo:
        import gen_v5f as gf
        pn = dict(gf.PN_F, **PN_SLIM)
    for tag, _, pns, _, _ in PAD_SETS:
        for ph, p in pns.items():
            pn[pad_key(tag, ph)] = p
    return pn


def relief_file(src, name, renames):
    """A v5d relief file with hosts renamed (same part in the same place), written to scratch."""
    d = os.path.join(tempfile.gettempdir(), 'v5g_reliefs')
    os.makedirs(d, exist_ok=True)
    data = json.load(open(src))
    out = {}
    for h, v in data.items():
        out[renames.get(h, h)] = v
    assert all(o in data for o in renames), (sorted(data), renames)
    p = os.path.join(d, name)
    json.dump(out, open(p, 'w'), indent=0, sort_keys=True)
    return p


def slot_hook(fn, ph):
    """gen_v5_slim's trim, then gen_v5_pads' slots + dimples (the slim concept's order)."""
    return gp.hook(sl.hook_trim(fn, ph), ph)


def pad_params():
    for name, expr, why in [
        ("pad_seat", f"{pd.SEAT} mm", "insert back face to the palm surface (TPU, NEEDS PRINT TEST)"),
        ("pad_fit", f"{pd.FIT} mm", "dovetail tongue to slot, per face (TPU in PLA, NEEDS PRINT TEST)"),
        ("pad_half_width", f"{pd.YI} mm", "inserts span y +- this: inside the 18 mm finger (hand lane)"),
        ("pad_dovetail_angle", f"{pd.DT_ANG} deg", "slot flank angle from the slot axis"),
        ("pad_bump_y", f"{pd.BUMP_Y} mm", "snap bump / dimple position: the insert slides in from +Y, bump rides 9 - this"),
        ("pad_bump_h", f"{pd.BUMP['h']} mm", "snap bump height (45 deg cone); dimple 0.6 deep (estimate, NEEDS PRINT TEST)"),
    ] + [(f"pad_depth_{ph}", f"{pd.DEPTH[ph]} mm", f"{ph} insert depth (slim concept: fist limit, padsv5.fist_check)") for ph in pd.PH] \
      + [(f"pad_slot_depth_{ph}_{k}", f"{pd.SLOT[ph][k]['depth']} mm", f"{ph} slot {k} depth (wall behind it checked by verify_v5g)")
         for ph in pd.PH for k in pd.slots(ph)]:
        c("parameters.add", name=name, expression=expr, comment=why)
    for name, expr, why in [
            ("slim_half_depth", f"{sl.HALF} mm", "phalanx body x +- this (12 mm deep, user 2026-12-13 / 2026-12-27); joints keep the R 8 hump on the back"),
            ("slim_palm_step_z", f"{sl.PALM_Z0} mm", "proximal palm step: x -8 kept below it (crank room, MCP root, lug bosses), x -6 above"),
            ("slim_pip_stop_x", f"{sl.PIP_STOP_X0} mm", "PIP stop block palm face: the middle's crease corner lands on it at PIP 92.8"),
            ("slim_dip_link_w", f"{2 * sl.L2_BAR} mm", "DIP link bar width (v5: 5), bosses D6.1 round D3.02 dowel turning holes")]:
        c("parameters.add", name=name, expression=expr, comment=why)


def make_pads(A):
    """The 4 pad sets: the mounted one rigid to its phalanges, the others parked rigid on the frame (moved first)."""
    made = {}
    pc = pd.PIECES['one'][0]
    for tag, key, pns, _, _ in PAD_SETS:
        for ph in pd.PH:
            n = gp.insert(A, ph, key, f"{pad_key(tag, ph)}_{pad_inst(tag, ph)}", pc)
            made[(tag, ph)] = n
    c("component.activate", component=0)
    for (tag, ph), n in made.items():
        if tag == MOUNTED:
            f.rigid(A.occ(ph, PH_KEY[ph]), f"{n}:1")
        else:
            c("occurrence.move", occurrence=f"{n}:1", matrix=[[1, 0, 0, PARK_DX], [0, 1, 0, PARK_DY[tag]], [0, 0, 1, 0]])
            f.rigid(A.occ('frame', 'G'), f"{n}:1")
    return made


def finish_g(A, servo=False):
    """Replaces gen_v5d.finish_d: pads + pad parameters, then metadata (base = reference) and the exports of the kit."""
    INFO['pads'] = make_pads(A)
    pad_params()
    if servo:
        # the servo-base check script is no kit (it lives in scratch, nothing counts it): metadata as v5f's own script
        # (servos purchased, base parts normal) so verify_v5f's checks run on it unchanged
        import gen_v5f as gf
        INFO['stripped'] = gf.strip_levers(A)
        c("component.activate", component=0)
        for s_ in gf.SNAME:
            c("component.metadata.set", component=s_, part_number=gf.SERVO_PN, description=gf.SERVO_DESC, bom_type="purchased")
    ref = () if servo else BASE_REF
    c("component.activate", component=0)
    for k, i in A.comps:
        p = A.pn[k]
        c("component.metadata.set", component=A.cname(k, i), part_number=p, description=f.parts.register()[p]['Description'],
          revision=f.REV(p), bom_type="reference" if k in ref else "normal")
    for h in vm.HWLIST:
        # bought parts stay "purchased" (printlist skips them either way); the lever screws + washers belong to v5d's
        # manual base and are left out of this kit's fasteners.json (write_fasteners)
        d = hw.SPECS[h['key']]['desc']
        if h['role'] == 'ball':
            d += ' (BALL; COUNTED WITH ITS SOCKET)'
        c("component.metadata.set", component=h['comp'], part_number=hw.pn_of(h['key']), description=d, bom_type="purchased")
    if servo:
        for k in SERVO_REF:                      # the servo base's printed parts, to compare with v5f's exports
            p = A.pn[k]
            c('file.export_stl', path=f"{SERVO_VDIR}/exports/{f.parts.export(p, f.REV(p), 'stl')}", bodies=[A.cname(k, 'G' if k == 'frame' else 'S')],
              quality="fine")
        return
    done = set()
    for k, i in A.comps:
        p = A.pn[k]
        if p in done or k in ref:
            continue
        done.add(p)
        for ext, cmd in (('step', 'file.export_step'), ('stl', 'file.export_stl'), ('3mf', 'file.export_3mf')):
            pr = dict(path=f"{VDIR}/exports/{f.parts.export(p, f.REV(p), ext)}", bodies=[A.cname(k, i)])
            if ext != 'step':
                pr["quality"] = "fine"
            c(cmd, **pr)


def build(servo=False):
    INFO.clear()
    sl.use_pads()
    gp.PIECES_NOW[0] = 'one'
    prox_old = f"{f.parts.fname(gd.PN_D['proximal'])}_P"
    prox_new = f"{f.parts.fname(PN_SLIM['proximal'])}_P"
    ren = {prox_old: prox_new}
    pren = dict(ren)
    if servo:
        import gen_v5f as gf
        k1o, k1n = f"{f.parts.fname(gd.PN_D['drive_k1'])}_S", f"{f.parts.fname(gf.HORN_PN['drive_k1'])}_S"
        ren[k1o] = k1n
        pren[k1o] = k1n
    rf = relief_file(gd.RELIEF_FILE, 'v5g_reliefs.json' if not servo else 'v5g_servo_reliefs.json', ren)
    prf = relief_file(gd.PLAY_RELIEF_FILE, 'v5g_play_reliefs.json' if not servo else 'v5g_servo_play_reliefs.json', pren)
    saved = dict(VDIR=gd.VDIR, ASSY=gd.ASSY, PN_D=gd.PN_D, finish_d=gd.finish_d, shaft_hook=gd.shaft_hook,
                 RF=gd.RELIEF_FILE, PRF=gd.PLAY_RELIEF_FILE, frame_b=v5.frame_b, SNAME=v5.SNAME,
                 proximal=v5.proximal, middle=v5.middle, distal=g.distal, bar=g.bar, sweep=g.sweep_slots)
    gd.VDIR, gd.ASSY, gd.PN_D = (SERVO_VDIR if servo else VDIR), ASSY, pn_map(servo)
    gd.finish_d = lambda A: finish_g(A, servo)
    gd.RELIEF_FILE, gd.PLAY_RELIEF_FILE = rf, prf
    if servo:
        import gen_v5f as gf
        gd.shaft_hook = gf.horn_hook
        v5.frame_b = v5.frame_a
        v5.SNAME = gf.SNAME
    v5.proximal = slot_hook(saved['proximal'], 'proximal')
    v5.middle = slot_hook(saved['middle'], 'middle')
    g.distal = slot_hook(saved['distal'], 'distal')
    g.bar, g.sweep_slots = sl.bar_slim, sl.sweep_slim
    try:
        A, info = gd.build()
    finally:
        gd.VDIR, gd.ASSY, gd.PN_D, gd.finish_d, gd.shaft_hook = (saved[k] for k in ('VDIR', 'ASSY', 'PN_D', 'finish_d', 'shaft_hook'))
        gd.RELIEF_FILE, gd.PLAY_RELIEF_FILE, v5.frame_b, v5.SNAME = saved['RF'], saved['PRF'], saved['frame_b'], saved['SNAME']
        v5.proximal, v5.middle, g.distal, g.bar, g.sweep_slots = (saved[k] for k in ('proximal', 'middle', 'distal', 'bar', 'sweep'))
    info.update(v5g=dict(INFO), servo=servo)
    return A, info


def write(servo=False):
    A, info = build(servo)
    js = A.write()
    if not servo:
        write_fasteners()
    return A, info, js


FASTENER_TEXT = {k: v for k, v in gd.FASTENER_TEXT.items() if k not in ('pt_k25x6', 'washer_m25_l')}
FASTENER_TEXT['dowel_3x16'] = ("Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033)",
                               "P1: through the slim proximal's cheeks at the re-fitted DIP link point (0, 4.75 above the PIP), "
                               "the DIP link GRIP-0329 turns on it")
FASTENER_TEXT['dowel_3x10'] = ("Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014)",
                               "M1 (middle ears, dorsal link turns) and D1 (slim distal, DIP link GRIP-0329 turns)")
FASTENER_TEXT['screw_m2x8'] = ("Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024)",
                               "ball studs: 2 lugs (proximal) + 3 inputs (v5d hand shafts or v5f servo horns), into M2 tapped 1.6 holes; "
                               "the 3 input studs are the screws you take out to move the finger between bases")


def write_fasteners():
    """fasteners.json: the finger's bought parts counted from the build (gen_v5d's list without the manual base's lever
    screws and washers, which are v5d's base hardware)."""
    n = {}
    for h in vm.HWLIST:
        if h['role'] == 'ball' or (h.get('group') or '').startswith('lever_'):
            continue
        n[h['key']] = n.get(h['key'], 0) + 1
    assert set(n) == set(FASTENER_TEXT), sorted(set(n) ^ set(FASTENER_TEXT))
    lines = [dict(qty=n[k], where=w, items=[it]) for k, (it, w) in FASTENER_TEXT.items()]
    note = ("The finger's bought hardware (counted from the assembly script, gen_v5g.write_fasteners), the same set as v5d's / "
            "v5f's finger: if you built one of those, reuse its dowels, rods and ball joints (the P1 dowel moves to the slim "
            "link's point, same D3 x 16). The pads need no hardware (TPU, slide in, snap bump). Not listed: the base hardware "
            "(v5d manual base: 3 PT screws 2.5 x 6 LIB-0029 + 3 large M2.5 washers LIB-0030 for the levers; v5f servo base: the "
            "SCS0009 screws), see those versions. Dowel holes: press 3.1 (CA glue if loose), turning 3.02 (ream 3.0 H7). "
            "M2 ball studs: drill 1.6, tap M2. MCP dowels: CA in the fork cheek. Fits not printed yet: NEEDS PRINT TEST.")
    p = os.path.join(f.ROOT, VDIR, 'fasteners.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(dict(note=note, lines=lines), open(p, 'w'), indent=1, ensure_ascii=False)
    return n


def hardware_bom(js=None):
    """Purchased parts of the kit counted from the assembly script, the manual base's lever screws + washers left out
    (components named <LIB>_V0 .. V2: gen_v5d.shaft_hook)."""
    cm = json.load(open(os.path.join(f.ROOT, js or f"{VDIR}/cad/{f.parts.fname(ASSY)}.json")))
    lever = {f"{hw.fname(k)}_V{i}" for k in ('pt_k25x6', 'washer_m25_l') for i in range(3)}
    out = {}
    for x in cm:
        p = x['params']
        if x['command'] == 'component.metadata.set' and p.get('bom_type') == 'purchased' and p['component'] not in lever:
            if '(BALL; COUNTED WITH ITS SOCKET)' in p['description']:
                continue
            out[p['part_number']] = out.get(p['part_number'], 0) + 1
    return out


if __name__ == '__main__':
    srv = '--servo' in sys.argv
    A, info, js = write(srv)
    print(js, len(f.cmds), 'steps')
    print('reliefs', info['reliefs'])
    print('pads', {k: v for k, v in info['v5g']['pads'].items()})
    if not srv:
        print('hardware', hardware_bom())
