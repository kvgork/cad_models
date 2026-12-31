"""Build-plan pictures for desk display v2h (DESK-9009), standard of tools/build_guide_named.py; build_guide_v2g.py
with the taped stand DESK-0022 and the taped button plate DESK-0023.

    python3 desk_display/tools/build_guide_v2h.py      -> desk_display/v2h_taped-minimal/docs/step<N>_*.png

Helper bodies (drawn by drive commands, not printed): TAPE_L / TAPE_R (tape strips under the stand plate), TAPE_BL /
TAPE_BR (under the button plate), LEAD (the STOP button lead as the Ø4.4 bundle verify_v2h checks), SHPLUG (its SH1.0
plug), PLUG + CABLE (USB-C, the R15 route verify_v2h checks), BUTTON / NUT.
  1 tape strips onto the bottom of the stand's foot plate (liners stay on)
  2 board into the bezel, SH1.0 lead plugged in, its wires up out of the back (bench, face down)
  3 back cover on: the Dupont ends through the lead hole first, then press until the 3 arms click
  4 puck into the stand (USB notch down); the lead hangs out of the back
  5 USB-C plug in from the FRONT through the open plug slot, up into the board; cable into the channel, out at the back
  6 liners off, the stand pressed onto the cleaned table
  7 button into the module (v2 step 6)
  8 tape strips under the button plate, plate stuck down beside the stand
  9 module rail into the plate channel from behind until it clicks
 10 lead over the stand to the button
Directions: +Z up, -Y toward the viewer (display side), +X to the right. No side effects besides the pictures.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import build_guide_named as bn  # noqa: E402
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2f as F  # noqa: E402
import gen_v2h as H  # noqa: E402
import build_guide_v2 as G2  # noqa: E402
import verify_v2h as VF_  # noqa: E402

V, VF = G.V, F.VF
SC = os.path.join(ROOT, H.VDIR, 'cad', f"{parts.fname(H.ASSY)}.sc")
OUT = f"{H.VDIR}/docs"
BEZ, COV, STD, MOD, BPL = (parts.fname(p) for p in (H.BEZEL, H.COVER, H.STAND, H.BTNMOD, H.BPLATE))
LENS = G.LENS_BODY
FLIP = G2.FLIP
mv, lift, bb_of = G2.mv, G2.lift, G2.bb_of
I3 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]
ACT = {"command": "component.activate", "params": {"component": 0}}


def board_at(m_p):
    return [mv(B.OCC, B.matmul(m_p, G.M_V2P)), mv(G.LENS_OCC, B.matmul(m_p, G.M_LENS2P))]


def chain(pts, d, name):
    """one body through the points: cylinders vertex to vertex + a sphere at each inner vertex"""
    out = [ACT]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.dist(a, b)
        u = [(b[k] - a[k]) / L for k in range(3)]
        p = {"diameter": f"{d} mm", "height": f"{round(L, 4)} mm", "base": [round(v, 4) for v in a],
             "axis": [round(v, 9) for v in u], "name": f"{name}{i}"}
        p.update({"operation": "new", "body_name": name} if i == 0 else {"operation": "join", "targets": [name]})
        out.append({"command": "solid.cylinder", "params": p})
        if i:
            out.append({"command": "solid.sphere", "params": {"diameter": f"{round(1.08 * d, 3)} mm",
                        "center": [round(v, 4) for v in a], "operation": "join", "targets": [name],
                        "name": f"{name}_j{i}"}})
    return out


def bb(pts, r):
    return {'min': [min(p[i] for p in pts) - r for i in range(3)], 'max': [max(p[i] for p in pts) + r for i in range(3)]}


def cyl(name, d, base, h, axis):
    return {"command": "solid.cylinder", "params": {"diameter": f"{d} mm", "height": f"{round(h, 4)} mm",
            "base": [round(v, 4) for v in base], "axis": [round(v, 9) for v in axis], "operation": "new",
            "body_name": name, "name": name}}


def cyl_bb(base, h, axis, r):
    end = [base[i] + h * axis[i] for i in range(3)]
    return bb([base, end], r)


def m_apply(m, p):
    return tuple(sum(m[i][k] * p[k] for k in range(3)) + m[i][3] for i in range(3))


def lead_p(zc):
    """P points of the lead inside the puck: header (assumed) -> under the hole -> out of the back"""
    return [(VF_.LEAD_START[0], VF_.LEAD_START[1], zc), (F.HOLE_C[0], F.HOLE_C[1], zc)]


def tape(name, x, y, z0, t=0.8):
    """a strip of double-sided tape (helper body) and its bbox"""
    c = [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z0 + t / 2]
    return ({"command": "solid.box", "params": {"length": f"{round(x[1] - x[0], 3)} mm",
             "width": f"{round(y[1] - y[0], 3)} mm", "height": f"{t} mm", "center": [round(v, 4) for v in c],
             "operation": "new", "body_name": name, "name": name}},
            {'min': [x[0], y[0], z0], 'max': [x[1], y[1], z0 + t]})


# tape strips: one 25 mm strip on each stand land (beside the 14 mm channel), 56 long; button plate: 25 + 15 mm, 80 long
TAPE_S = {'TAPE_L': ((-H.PW2 + 1.5, -H.PW2 + 26.5), (H.PY0 + 2.0, H.PY1 - 2.0)),
          'TAPE_R': ((H.PW2 - 26.5, H.PW2 - 1.5), (H.PY0 + 2.0, H.PY1 - 2.0))}
TAPE_B = {'TAPE_BL': ((H.VH['bp_x0'] + 1.5, H.VH['bp_x0'] + 26.5), (H.BP_Y[0] + 2.0, H.BP_Y[1] - 2.0)),
          'TAPE_BR': ((V['dt_w0'] / 2 + 1.0, V['dt_w0'] / 2 + 16.0), (H.BP_Y[0] + 2.0, H.BP_Y[1] - 2.0))}


def build_steps(allb, with_v2):
    keep = G2.board_bodies(allb)
    rP = V['puck_r']
    with VF_.as_v2f():
        lead_w, zc = VF_.lead_pts()
    lab = {BEZ: f"{H.BEZEL} {parts.name(H.BEZEL)}\n= bezel, face down",
           'Board': "LIB-0031 RP2350-Touch-LCD-1.28\n= board, display down",
           LENS: "its touch lens (glass, Ø38.5)\n(LIB-0037 model)",
           COV: f"{H.COVER} {parts.name(H.COVER)}\n= back cover, nubs down",
           STD: f"{H.STAND} {parts.name(H.STAND)}\n= stand",
           MOD: f"{H.BTNMOD} {parts.name(H.BTNMOD)}\n= stop-button module",
           BPL: f"{H.BPLATE} {parts.name(H.BPLATE)}\n= button plate"}
    steps = []
    # 1: tape strips onto the bottom of the stand's foot plate (pulled 12 below it), liners stay on
    c1, ab1 = [ACT], {}
    for nm, (x, y) in TAPE_S.items():
        cmd, bbx = tape(nm, x, y, H.Z_TABLE - 12.8)
        c1.append(cmd)
        ab1[nm] = bbx
    steps.append((f"{OUT}/step1_stand-tape.png", dict(allb, **ab1),
                  "1  Double-sided tape onto the bottom of the stand's foot plate (liners stay on)",
                  [], [STD, 'TAPE_L', 'TAPE_R'],
                  dict(lab, TAPE_L="25 mm double-sided tape, ~55 long:\none strip on each side of the channel\n"
                                   "(keep the channel open; liner stays on)",
                       TAPE_R="second strip"),
                  [('TAPE_L', [0, 0, 1]), ('TAPE_R', [0, 0, 1])], bn.cam([0, 0, 15], -150, -35, 220), c1))
    # 2-3: bench (puck face down: P -> FLIP)
    bez_bb = bb_of(FLIP, (-rP, -rP, F.Z_BACK), (rP, rP, 0))
    brd_dz = 14.0

    def bench(board_dz, cover_dz):
        return [mv(BEZ, FLIP), mv(COV, lift(FLIP, cover_dz))] + board_at(lift(FLIP, board_dz))
    brd_bb = bb_of(lift(FLIP, brd_dz), G2.BRD_LO, G2.BRD_HI)
    cov_bb = bb_of(lift(FLIP, 16.0), (-20, -20, F.Z_BACK), (20, 20, G.NUB_TIP))
    w, h, dep = F.SH_PLUG

    def lead_bench(dz, up):
        lp = [m_apply(lift(FLIP, dz), p) for p in lead_p(zc)]
        return [lp[0], lp[1], (lp[-1][0], lp[-1][1], lp[-1][2] + up)], None

    def shplug_bench(dz):
        sx, sy = VF_.LEAD_START
        c0 = m_apply(lift(FLIP, dz), (sx, sy, G.Z_PCB_BACK - h / 2))
        return [ACT, {"command": "solid.box", "params": {"length": f"{w} mm", "width": f"{dep} mm", "height": f"{h} mm",
                      "center": [round(v, 4) for v in c0], "operation": "new", "body_name": "SHPLUG",
                      "name": "SHPLUG"}}], {'min': [c0[0] - w / 2, c0[1] - dep / 2, c0[2] - h / 2],
                                            'max': [c0[0] + w / 2, c0[1] + dep / 2, c0[2] + h / 2]}
    pts2, _ = lead_bench(brd_dz, 30.0)
    sh2, shb2 = shplug_bench(brd_dz)
    ab2 = dict(allb, **{BEZ: bez_bb, 'Board': brd_bb, LENS: brd_bb, COV: cov_bb, 'LEAD': bb(pts2, 2.2), 'SHPLUG': shb2})
    lab2 = dict(lab, SHPLUG="SH1.0 plug of the STOP lead: onto the\nboard's 12-pin GPIO header first",
                LEAD="its wires (drawn as one Ø4.4 bundle):\nflat over the back parts, then straight\nup at the "
                     "middle (they leave through\nthe cover's lead hole, step 3)")
    cam2 = bn.cam([0, 0, 14], 20, 32, 150)
    steps.append((f"{OUT}/step2_board-into-bezel.png", ab2,
                  "2  SH1.0 lead onto the board, then the board into the bezel (display down, USB-C into the notch)",
                  [n for n in keep if n not in ('Board', LENS)] + [BEZ], [BEZ, 'Board', LENS, 'SHPLUG', 'LEAD'], lab2,
                  [('Board', [0, 0, -1])], cam2, bench(brd_dz, 80.0) + sh2 + chain(pts2, F.BUNDLE_D, 'LEAD')))
    pts3, _ = lead_bench(0.0, 40.0)
    sh3, shb3 = shplug_bench(0.0)
    ab3 = dict(ab2, **{'Board': bb_of(FLIP, G2.BRD_LO, G2.BRD_HI), LENS: bb_of(FLIP, G2.BRD_LO, G2.BRD_HI),
                       'LEAD': bb(pts3, 2.2), 'SHPLUG': shb3})
    lab3 = dict(lab, **{COV: lab[COV] + "\nthread the lead's Dupont ends\nthrough the lead hole first,\n"
                                         "then press until all 3 arms click"})
    steps.append((f"{OUT}/step3_back-cover.png", ab3,
                  "3  Back cover: Dupont ends through the lead hole, then press until all 3 arms click",
                  [BEZ, 'LEAD', 'SHPLUG'] + keep, [COV], lab3, [(COV, [0, 0, -1])], cam2,
                  bench(0.0, 16.0) + sh3 + chain(pts3, F.BUNDLE_D, 'LEAD')))
    # 4: puck into the stand, along the display normal; the lead hangs out of the back
    out_v = [v * 30.0 for v in G.p2w_dir((0, 0, 1))]
    m_p = lift(F.M_P2W, dvec=out_v)
    puck_bb = bb_of(m_p, (-rP, -rP, F.Z_BACK), (rP, rP, 0))
    hole_w = [m_apply(m_p, (F.HOLE_C[0], F.HOLE_C[1], F.Z_BACK + 2.0))]
    hang = hole_w + [m_apply(m_p, (F.HOLE_C[0], F.HOLE_C[1], F.Z_BACK - 12.0)),
                     (0.0, hole_w[0][1] + 25.0, hole_w[0][2] - 30.0)]
    ab4 = dict(allb, **{BEZ: puck_bb, 'LEAD': bb(hang, 2.2)})
    lab4 = dict(lab, **{BEZ: f"{H.BEZEL} + {H.COVER} + board\n= puck (from steps 2-3)",
                        'LEAD': "STOP lead out of the back of the puck"})
    steps.append((f"{OUT}/step4_puck-into-stand.png", ab4, "4  Puck into the stand socket (USB notch down)",
                  [COV, 'LEAD'] + keep, [BEZ, STD], lab4, [(BEZ, [round(-v / 30.0, 9) for v in out_v])],
                  bn.cam([0, 10, 50], -35, 15, 300),
                  [mv(BEZ, m_p), mv(COV, m_p)] + board_at(m_p) + chain(hang, F.BUNDLE_D, 'LEAD')))
    # 5: USB-C plug in from the front: drawn pulled ENGAGE down its axis and 18 out along +z_P (in front of the slot)
    yp = G.p2w_dir((0, 1, 0))
    zp = G.p2w_dir((0, 0, 1))

    def plug_cmds(dy, dz, tag='PLUG', dvec=(0, 0, 0)):
        out = [ACT]
        for i, x in enumerate((-2.5, 2.5)):
            base = [a + b for a, b in zip(G.p2w((x, F.Y_PLUG_END - dy, G.USB_ZC + dz)), dvec)]
            out.append({"command": "solid.cylinder", "params": {"diameter": "7 mm", "height": f"{F.PLUG_L} mm",
                        "base": [round(v, 3) for v in base], "axis": [round(v, 9) for v in yp],
                        "operation": "new" if i == 0 else "join",
                        **({"body_name": tag} if i == 0 else {"targets": [tag]}), "name": f"{tag}{i}"}})
        ends = [[a + b for a, b in zip(G.p2w((x, y, z)), dvec)] for x in (-6, 6)
                for y in (F.Y_PLUG_END - dy, G.USB_P[1] - dy) for z in (G.USB_ZC + dz - 3.5, G.USB_ZC + dz + 3.5)]
        return out, {'min': [min(e[i] for e in ends) for i in range(3)], 'max': [max(e[i] for e in ends) for i in range(3)]}
    p5, pb5 = plug_cmds(VF_.ENGAGE, 18.0)
    cp = VF_.cable_pts(VF['usb_cab_r'])
    cp = [cp[k] for k in range(0, len(cp) - 2, 4)] + [cp[-2], cp[-1]]
    ab5 = dict(allb, PLUG=pb5, CABLE=bb(cp, 2.0))
    lab5 = dict(lab, PLUG=f"USB-C plug (overmould <= 12 x 7 x {F.PLUG_L:.0f}):\ninto the open slot from the front,\n"
                          "then push it up into the board\n(hold the puck with a thumb)",
                CABLE=f"USB-C cable: bend it back (R >= {VF['usb_cab_r']:.0f})\ninto the channel under the stand\n"
                      "(lift the stand's back); out at the back")
    steps.append((f"{OUT}/step5_usb-cable.png", ab5,
                  "5  USB-C plug in from the front, up into the board; cable into the channel, out at the back",
                  [BEZ, COV, STD] + keep, ['PLUG', 'CABLE'], lab5, [('PLUG', [round(-v, 9) for v in zp])],
                  bn.cam([0, -10, 20], -40, 10, 300), p5 + chain(cp, VF['usb_cab_d'], 'CABLE')))
    # 6: liners off, the whole stand pressed onto the table (drawn 20 above it)
    up = 20.0
    m6 = lift(F.M_P2W, up)
    p6, pb6 = plug_cmds(0.0, 0.0, dvec=(0, 0, up))
    cp6 = [(x, y, z + up) for x, y, z in cp]
    c6 = [mv(STD, lift(I3, up)), mv(BEZ, m6), mv(COV, m6)] + board_at(m6) + p6 + chain(cp6, VF['usb_cab_d'], 'CABLE')
    ab6 = dict(allb, PLUG=pb6, CABLE=bb(cp6, 2.0))
    for nm, (x, y) in TAPE_S.items():
        cmd, bbx = tape(nm, x, y, H.Z_TABLE - 0.8 + up)
        c6 += [ACT, cmd]
        ab6[nm] = bbx
    ab6[STD] = {'min': [-H.PW2, H.PY0, H.Z_TABLE + up], 'max': [H.PW2, H.PY1, H.H_TOP + up]}
    steps.append((f"{OUT}/step6_stand-onto-table.png", ab6,
                  "6  Liners off, stand straight down onto the cleaned table, press 30 s",
                  [BEZ, COV, 'PLUG', 'CABLE', 'TAPE_L', 'TAPE_R'] + keep, [STD],
                  dict(lab, **{STD: f"{H.STAND} stand with the puck and cable:\npeel the 2 liners, set it down "
                                    "on the\ncleaned table, press the plate 30 s\n(cable stays in the channel)"}),
                  [(STD, [0, 0, -1])], bn.cam([0, 0, 40], -35, 20, 300), c6))
    # 7: button into the module (the v2 step on the module moved back to its v2 pose)
    s6 = with_v2['step6_button-into-module.png']
    drive6 = [c for c in s6[8] if c['command'] == 'solid.cylinder' or c['command'] == 'component.activate']
    ab7 = dict(allb, **{k: s6[1][k] for k in ('BUTTON', 'NUT', G2.MOD) if k in s6[1]})
    steps.append((f"{OUT}/step7_button-into-module.png", ab7, "7  Button into the module: in from the front, nut on from behind",
                  [], [MOD, 'BUTTON', 'NUT'], dict(lab, BUTTON=s6[5]['BUTTON'], NUT=s6[5]['NUT']), s6[6],
                  bn.cam([42, 10, 25], -35, 22, 200), [mv(MOD, I3)] + drive6))
    # 8: tape under the button plate (plate back in the module W frame), then stick it down beside the stand
    c8, ab8 = [mv(BPL, I3), ACT], {}
    for nm, (x, y) in TAPE_B.items():
        cmd, bbx = tape(nm, x, y, -12.8)
        c8.append(cmd)
        ab8[nm] = bbx
    bpl_bb = {'min': [H.VH['bp_x0'], H.BP_Y[0], 0], 'max': [H.VH['bp_x1'], H.BP_Y[1], V['tail_t']]}
    ab8[BPL] = bpl_bb
    steps.append((f"{OUT}/step8_button-plate-tape.png", dict(allb, **ab8),
                  "8  Tape under the button plate, then stick it down beside the stand (channel along Y)",
                  [], [BPL, 'TAPE_BL', 'TAPE_BR'],
                  dict(lab, TAPE_BL="25 mm tape on the left land\n(thin tape <= 0.3 mm: see the text)",
                       TAPE_BR="15 mm tape on the right land\n(keep the channel mouth clear)"),
                  [('TAPE_BL', [0, 0, 1]), ('TAPE_BR', [0, 0, 1])], bn.cam([-5, 45, 0], 30, -30, 230), c8))
    # 9: module rail into the plate channel from behind (as v2 step 7 into the base)
    s7 = with_v2['step7_module-onto-display.png']
    dy = 60.0
    btn_in = [c for c in s7[8] if c['command'] in ('solid.cylinder', 'component.activate')]
    ab9 = dict(allb, **{MOD: s7[1][G2.MOD], 'BUTTON': s7[1]['BUTTON'], BPL: bpl_bb})
    steps.append((f"{OUT}/step9_module-onto-plate.png", ab9,
                  "9  Module onto the plate from behind: rail in the channel until it clicks; cable in the grooves",
                  [BPL], [MOD, 'BUTTON'], dict(lab, **{MOD: "stop-button module: rail into the plate\nchannel from "
                                                            "behind; push until it clicks\n(pull firmly to take it off)",
                                                       'BUTTON': "STOP: press = stop\nhold 2 s = reset"}),
                  [(MOD, [0, -1, 0])], bn.cam([0, 50, 15], -50, 28, 300),
                  [mv(BPL, I3), mv(MOD, [[1, 0, 0, 0], [0, 1, 0, dy], [0, 0, 1, 0]])] + btn_in))
    # 10: the button unit beside the display; lead over the stand top, down its back, through the air to the button
    tgt = (VF['mod_dx'] + G.CAB_X1, G.BAR_YM + 10.0, 12.0)
    lp10 = list(lead_w[1:-1]) + [tgt]
    ab10 = dict(allb, LEAD=bb(lp10, 2.2))
    steps.append((f"{OUT}/step10_button-beside-display.png", ab10,
                  "10  Lead over the stand to the button's cable (Dupont)",
                  [BEZ, COV, STD, MOD, BPL] + keep, ['LEAD'],
                  dict(lab, LEAD="STOP lead: out of the cover, over the stand\ntop and down its back, then loose through\n"
                                 "the air to the button cable (Dupont,\n1 kOhm in the button line)"),
                  [], bn.cam([45, 30, 30], -35, 30, 380), chain(lp10, F.BUNDLE_D, 'LEAD')))
    return steps


def manual_groups(allb):
    keep = G2.board_bodies(allb)
    return {f"{OUT}/step2_board-into-bezel.png": {'Board': [n for n in keep if n != 'Board'] + ['SHPLUG', 'LEAD']},
            f"{OUT}/step4_puck-into-stand.png": {BEZ: [COV, 'LEAD'] + keep},
            f"{OUT}/step6_stand-onto-table.png": {STD: [BEZ, COV, 'PLUG', 'CABLE', 'TAPE_L', 'TAPE_R'] + keep},
            f"{OUT}/step7_button-into-module.png": {},
            f"{OUT}/step9_module-onto-plate.png": {MOD: ['BUTTON']}}


HELP = ('LEAD', 'SHPLUG', 'PLUG', 'CABLE', 'BUTTON', 'NUT', 'TAPE_L', 'TAPE_R', 'TAPE_BL', 'TAPE_BR')


def main():
    allb = bn.bodies(SC)
    real = set(allb)
    _inset = bn.axis_inset
    bn.axis_inset = lambda sc, names, camera, out: _inset(sc, [n for n in names if n in real], camera, out)
    _pa = bn.push_arrow

    def push_any(bb_, d, gap=3.0, length=14.0, head=5.0):
        c = [(bb_['min'][i] + bb_['max'][i]) / 2 for i in range(3)]
        half = sum(abs(d[i]) * (bb_['max'][i] - bb_['min'][i]) for i in range(3)) / 2
        return [c[i] - d[i] * (half + gap + length + head) for i in range(3)]
    bn.push_arrow = push_any
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    only = sys.argv[1:]
    try:
        groups = manual_groups(allb)
        with_v2 = {os.path.basename(st[0]): st for st in G2.build_steps(allb)}    # v2 module steps: gen_v2 HC 51
        with VF_.as_v2f():
            steps = build_steps(allb, with_v2)
        for out, ab, title, placed, new, lab, pushes, camera, drive in steps:
            if only and not any(o in out for o in only):
                continue
            bn.render_step(SC, out, ab, title, placed, new, lab, pushes, camera, drive, groups=groups.get(out),
                           helpers=[h for h in HELP if h in ab])
    finally:
        bn.push_arrow = _pa
        bn.axis_inset = _inset


if __name__ == '__main__':
    main()
