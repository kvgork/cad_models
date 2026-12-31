"""Generate strandbeest_gripper/concepts/v10_tpu-pads/cad/GRIP-9042_assy-strandbeest-tpu-pad-test.json: the v9b
gripper (GRIP-9038) with two recessed jaws that take slide-in TPU grip pads, plus three pad pairs (ribs, lattice,
dimples) to compare: the concept for the next strandbeest version and its test kit.

User request (2026-12-27): "I want to update the next strandbeest version to have tpu pads for more grip, create a
concept for that". Decisions (relayed by the coordinator): slide-in dovetail; keep the gap by recessing the pads;
surfaces ribs across / lattice (as GRIP-0251) / flat + texture; concept + test coupons. The geometry and every number is
in padsv10.py.

What is built:
  - everything of v9b (gen_v9b: frame, housing, top plate, hub, gears, couplers, rockers, shafts, pins, gripper STS3215,
    the same joints) with bom_type "reference": the user already has it built, it is not part of this kit;
  - instead of the two GRIP-0197 jaws: GRIP-0341 (finger 1) and GRIP-0342 (finger 2, its mirror): v9's jaw commands
    unchanged (same slot outline, pin A hole, pin B slot, counterbores) + the pad pocket, face setback, 2 snap dimples
    and a "1" / "2" label on the top face (padsv10);
  - the ribs pads GRIP-0343 seated in both jaws (rigid to their jaw); the lattice GRIP-0344 and dimples GRIP-0345 pairs
    parked rigid to the frame beyond the jaw tips (x + PARK_DX), finger-1 orientation, so the print list counts them.
    All pads have the same outline and back, so the clearance checks with the ribs pads cover the other two (verify
    also seats each of them in its jaw).
Exports: only the 5 new parts (exported before any occurrence move but the servo's, which moves only the servo).

    python3 strandbeest_gripper/tools/gen_v10_pads.py
    tools/build.sh strandbeest_gripper/concepts/v10_tpu-pads
    python3 strandbeest_gripper/tools/verify_v10_pads.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v9b as v  # noqa: E402
import padsv10 as P  # noqa: E402

g = v.g
parts = g.parts
c, fx = g.c, g.fx
REV = g.REV

VDIR = 'strandbeest_gripper/concepts/v10_tpu-pads'
ASSY = 'GRIP-9042'
NEW = {'jawpad1': 'GRIP-0341', 'jawpad2': 'GRIP-0342', 'pad_ribs': 'GRIP-0343', 'pad_lattice': 'GRIP-0344',
       'pad_dimples': 'GRIP-0345'}
g.PN.update(NEW)
PN = g.PN
MOUNTED = 'ribs'                                   # the pair seated in the jaws
PARK_DX = {'K1': 40.0, 'K2': 66.0}                  # parked pads: s + dx (x 91 ... 140, beyond the jaw tips x <= 79.6)
PARK_DY = {'lattice': 0.0, 'dimples': -8.0}         # dimples pair 8 mm toward finger 2 (no overlap with the lattice pair)


def jaw_pad(f):
    """v9's jaw (gen_v9.jaw, same commands) + the TPU pad pocket (padsv10)."""
    key, inst = f'jawpad{f}', f'F{f}'
    name = g.cname(key, inst)
    g.new_component(name)
    g.COMPS.append((key, inst))
    pa, pb = g.JP[f'A{f}']['P'], g.JP[f'B{f}']['P']
    assert abs(pa[1] - pb[1]) < 1e-9
    tip = (pb[0] + g.L_FREE, pb[1])
    g.slot(f"jaw_{f}", pa, tip, g.JAW_W, g.Z_L2, g.JAW_H, "new", name)
    g.cyl("pin_d", g.Z_L2 - 0.5, g.JAW_H + 1, pa, "cut", name, f"bore_A_{f}")
    g.cyl("head_d", g.Z_JAWT - 2.0, 2.5, pa, "cut", name, f"cbore_A_{f}")
    s0, s1 = (pb[0] - g.JAW_SLOT / 2, pb[1]), (pb[0] + g.JAW_SLOT / 2, pb[1])
    g.slot(f"slot_B_{f}", s0, s1, 3.4, g.Z_L2 - 0.5, g.JAW_H + 1, "cut", name)
    g.slot(f"cslot_B_{f}", s0, s1, 6.5, g.Z_JAWT - 2.0, 2.5, "cut", name)
    # --- v10: pad pocket (dovetail, open at the top, ledge at the bottom), PETG face setback, 2 snap dimples, label
    to = lambda s, n: P.to_leg(f, s, n)            # noqa: E731
    z0, z1 = P.POCKET_Z
    g.poly(f"pk_pocket_{f}", [to(s, n) for s, n in P.pocket_poly()], z0, z1 - z0, "cut", name)
    sb = [to(P.SB0, -P.EPS), to(P.JAW_S[1] + 1.0, -P.EPS), to(P.JAW_S[1] + 1.0, P.SETBACK), to(P.SB0, P.SETBACK)]
    g.poly(f"pk_setback_{f}", sb, g.Z_L2 - P.EPS, g.JAW_H + 2 * P.EPS, "cut", name)
    for k, s in enumerate(P.BUMP_S):
        lead = 0.2                                 # the cone starts 0.2 in front of the floor (45 deg continued)
        x, y = to(s, P.D - lead)
        c("solid.cone", diameter=f"{fx(P.DIMPLE['d'] + 2 * lead)} mm", top_diameter=f"{fx(P.DIMPLE['d'] - 2 * P.DIMPLE['h'])} mm",
          height=f"{fx(P.DIMPLE['h'] + lead)} mm", base=[fx(x), fx(y), fx(P.PAD_ZC)], axis=[0, P.dn(f), 0],
          operation="cut", targets=[name], name=f"pk_dimple_{f}_{k}")
    xc, yc = to(P.LABEL_S, g.JAW_W / 2)
    g.deboss(name, str(f), (xc, yc), P.LABEL_H, g.Z_JAWT, f"label_jaw_{f}", angle=0.0 if f == 1 else 180.0)
    return name


def pad(surf, f, inst, dx=0.0, dy=0.0):
    """one TPU pad: seated in jaw f (dx = dy = 0) or parked (finger-1 frame shifted by dx, dy)."""
    key = f'pad_{surf}'
    name = g.cname(key, inst)
    g.new_component(name)
    g.COMPS.append((key, inst))
    fr = f if dx == 0.0 and dy == 0.0 else 1

    def to(s, n):
        x, y = P.to_leg(fr, s + dx, n)
        return (x, y + dy)
    z0, z1 = P.PAD_Z
    g.poly(f"pd_{surf}_{inst}_slab", [to(s, n) for s, n in P.pad_poly()], z0, z1 - z0, "new", name)
    d = P.dn(fr)
    lead = 0.3                                     # bump cone starts 0.3 inside the back face (45 deg continued)
    for k, s in enumerate(P.BUMP_S):
        x, y = to(s, P.PAD_T - lead)
        c("solid.cone", diameter=f"{fx(P.BUMP['d'] + 2 * lead)} mm", top_diameter=f"{fx(P.BUMP['d'] - 2 * P.BUMP['h'])} mm",
          height=f"{fx(P.BUMP['h'] + lead)} mm", base=[fx(x), fx(y), fx(P.PAD_ZC)], axis=[0, d, 0],
          operation="join", targets=[name], name=f"pd_{surf}_{inst}_bump_{k}")
    if surf == 'ribs':
        for k, (s0, s1) in enumerate(P.grooves()):
            g.poly(f"pd_{surf}_{inst}_groove_{k}", [to(s0, -P.EPS), to(s1, -P.EPS), to(s1, P.RIB_H), to(s0, P.RIB_H)],
                   z0 - P.EPS, z1 - z0 + 2 * P.EPS, "cut", name)
    elif surf == 'dimples':
        lead = 0.2
        for k, (s, z) in enumerate(P.pits()):
            x, y = to(s, -lead)
            c("solid.cone", diameter=f"{fx(P.PIT_D + 2 * lead)} mm", top_diameter=f"{fx(P.PIT_D - 2 * P.PIT_H)} mm",
              height=f"{fx(P.PIT_H + lead)} mm", base=[fx(x), fx(y), fx(z)], axis=[0, d, 0],
              operation="cut", targets=[name], name=f"pd_{surf}_{inst}_pit_{k}")
    return name


def joints():
    """gen_v9b.joints() with the v10 jaws (same joint names and frames)."""
    c("component.activate", component=0)
    fr = g.occ('frame', 'F')
    g.rev("O_A1", fr, g.occ('hub', 'A1'), g.JP['A1']['O'], g.Z_GEAR)
    g.ATTACH.append((g.occ('hub', 'A1'), g.occ(('crank', 'A1'), 'A1')))
    for leg in g.LEGS:
        j = g.JP[leg]
        cr, co, ro = g.occ(('crank', leg), leg), g.occ('coupler', leg), g.occ('rocker', leg)
        if leg != 'A1':
            g.rev(f"O_{leg}", fr, cr, j['O'], g.Z_GEAR)
        g.rev(f"J1_{leg}", cr, co, j['J1'], g.Z_L1)
        g.rev(f"B_{leg}", co, ro, j['B'], g.Z_L2)
        g.rev(f"Q_{leg}", fr, ro, j['Q'], g.Z_L2)
    for f in (1, 2):
        g.rev(f"X_{f}", fr, g.occ('idler', f'X{f}'), g.XC[f], g.Z_GEAR)
        ja = g.occ(f'jawpad{f}', f'F{f}')
        g.rev(f"PA_{f}", g.occ('coupler', f'A{f}'), ja, g.JP[f'A{f}']['P'], g.Z_L2)
        p = g.JP[f'B{f}']['P']
        c("joint.as_built", type="pin_slot", a=ja, b=g.occ('coupler', f'B{f}'),
          at={"point": [fx(p[0]), fx(p[1]), g.Z_L2], "z": [0, 0, 1], "x": [1, 0, 0]}, name=f"PB_{f}")
    for a, b, ra, rb in (("O_A1", "X_1", g.RC, g.RX), ("X_1", "O_B1", g.RX, g.RC), ("X_1", "X_2", g.RX, g.RX),
                         ("X_2", "O_A2", g.RX, g.RC), ("X_2", "O_B2", g.RX, g.RC)):
        c("joint.gear", a=a, b=b, ra=ra, rb=rb)
    for a, b in g.ATTACH:
        c("joint.as_built", type="rigid", a=a, b=b, name=f"fix_{b.split(':')[0]}")
    c("joint.as_built", type="rigid", a=fr, b=f"{v.SERVO[1]}:1", name=f"fix_{v.SERVO[1]}")


PARAMS_V10 = [
    ("pad_pocket_depth", f"{P.D} mm", "pad pocket floor below the v9b grip face (pad 2.3 + seat 0.1): the TPU face lands on the old jaw face, gap 10.0 / 17.25 kept"),
    ("pad_seat", f"{P.SEAT} mm", "pad back face to the pocket floor (padsv5 SEAT)"),
    ("pad_fit", f"{P.FIT} mm", "pad end flank to pocket flank, per face (padsv5 FIT; TPU in PETG, NEEDS PRINT TEST)"),
    ("pad_flank_angle", f"{P.DT_ANG} deg", "dovetail end flank lean from the depth direction: the pocket is 2 x 2.4 tan 30 longer at its floor"),
    ("pad_setback", f"{P.SETBACK} mm", "PETG face around the pad cut back: only TPU touches the object until the pad is squeezed 0.6"),
    ("pad_ledge", f"{P.LEDGE_H} mm", "bottom ledge under the pocket (2 perimeters): the pad rests on it, slides in from the top"),
]


def build():
    g.cmds.clear()
    g.ATTACH.clear()
    g.COMPS.clear()
    c("document.metadata.set", values={"part_number": ASSY, "description": parts.register()[ASSY]['Description'],
                                       "revision": REV(ASSY), "project": "strandbeest_gripper"})
    v9b_params = []
    for x in json.load(open(os.path.join(v.HERE, '..', '..', v.VDIR, 'cad', f"{parts.fname(v.ASSY)}.json"))):
        if x['command'] == 'parameters.add':
            v9b_params.append((x['params']['name'], x['params']['expression'], x['params'].get('comment', '')))
    for name, expr, why in v9b_params + PARAMS_V10:
        c("parameters.add", name=name, expression=expr, comment=why)
    g.frame()
    v.housing()
    g.plate()
    g.hub()
    for leg in g.LEGS:
        g.crank(leg)
    for f in (1, 2):
        g.idler(f)
    for leg in g.LEGS:
        g.coupler(leg)
        g.rocker(leg)
    for f in (1, 2):
        jaw_pad(f)
    for leg in g.LEGS:
        if leg != 'A1':
            g.shaft(leg)
    g.pins()
    for f in (1, 2):
        pad(MOUNTED, f, f'F{f}')
        g.ATTACH.append((g.occ(f'jawpad{f}', f'F{f}'), g.occ(f'pad_{MOUNTED}', f'F{f}')))
    for surf in ('lattice', 'dimples'):
        for inst, dx in PARK_DX.items():
            pad(surf, 1, inst, dx=dx, dy=PARK_DY[surf])
            g.ATTACH.append((g.occ('frame', 'F'), g.occ(f'pad_{surf}', inst)))
    v.servo()
    joints()
    for key, i in g.COMPS:
        p = PN[key]
        c("component.metadata.set", component=g.cname(key, i), part_number=p,
          description=parts.register()[p]['Description'], revision=REV(p),
          bom_type="normal" if key in NEW else "reference")
    done = set()
    for key, i in g.COMPS:
        p = PN[key]
        if key not in NEW or p in done:
            continue
        done.add(p)
        for ext, cmd in (('step', 'file.export_step'), ('stl', 'file.export_stl'), ('3mf', 'file.export_3mf')):
            pr = dict(path=f"{VDIR}/exports/{parts.export(p, REV(p), ext)}", bodies=[g.cname(key, i)])
            if ext != 'step':
                pr["quality"] = "fine"
            c(cmd, **pr)
    return g.cmds


def write():
    for sub in ('cad', 'exports', 'docs'):
        os.makedirs(os.path.join(v.HERE, '..', '..', VDIR, sub), exist_ok=True)
    out = f"{VDIR}/cad/{parts.fname(ASSY)}.json"
    with open(os.path.join(v.HERE, '..', '..', out), 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in g.cmds) + '\n]\n')
    return out


if __name__ == '__main__':
    v.fb.check()
    P.check()
    build()
    out = write()
    print(f"v10 pads: {out} {len(g.cmds)} steps; pits {len(P.pits())}, grooves {len(P.grooves())}")
