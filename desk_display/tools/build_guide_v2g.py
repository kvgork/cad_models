"""Build-plan pictures for desk display v2g (DESK-9008), standard of tools/build_guide_named.py; build_guide_v2f.py
with the plain block stand DESK-0021 (steps 5 and 6 changed, the others as v2f).

    python3 desk_display/tools/build_guide_v2g.py      -> desk_display/v2g_simple-stand/docs/step<N>_*.png

Helper bodies (drawn by drive commands, not printed): FOOT1-4 / FFOOT1-4 bump-ons, LEAD (the STOP button lead as the
Ø4.4 bundle verify_v2g checks), SHPLUG (its SH1.0 plug), PLUG + CABLE (USB-C, the R15 route verify_v2g checks),
COINS_L / COINS_R / COINS_B (stand ballast), COINS_F (foot ballast), BUTTON / NUT.
  1 bump-ons under the stand
  2 board into the bezel, SH1.0 lead plugged in, its wires up out of the back (bench, face down)
  3 back cover on: the Dupont ends through the lead hole first, then press until the 3 arms click
  4 puck into the stand (USB notch down); the lead hangs out of the back
  5 USB-C plug up from below through the plug slot; the cable bends back and drops into the open slot, out at the back
  6 ballast: 7 coins into each side bore, N_REAR into the rear bore, tape
  7 button into the module (v2 step 6)
  8 foot: 20 coins into the tower + tape, 4 bump-ons
  9 module rail into the foot channel from behind until it clicks
 10 button unit beside the display; lead over the stand to the button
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
import gen_v2g as F  # noqa: E402
import build_guide_v2 as G2  # noqa: E402
import verify_v2g as VF_  # noqa: E402

V, VF = G.V, F.VF2
SC = os.path.join(ROOT, F.VDIR, 'cad', f"{parts.fname(F.ASSY)}.sc")
OUT = f"{F.VDIR}/docs"
BEZ, COV, STD, MOD, FT = (parts.fname(p) for p in (F.BEZEL, F.COVER, F.STAND, F.BTNMOD, F.FOOT))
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


def build_steps(allb, with_v2):
    keep = G2.board_bodies(allb)
    rP = V['puck_r']
    with VF_.as_v2f():
        lead_w, zc = VF_.lead_pts()
    lab = {BEZ: f"{F.BEZEL} {parts.name(F.BEZEL)}\n= bezel, face down",
           'Board': "LIB-0031 RP2350-Touch-LCD-1.28\n= board, display down",
           LENS: "its touch lens (glass, Ø38.5)\n(LIB-0037 model)",
           COV: f"{F.COVER} {parts.name(F.COVER)}\n= back cover, nubs down",
           STD: f"{F.STAND} {parts.name(F.STAND)}\n= stand",
           MOD: f"{F.BTNMOD} {parts.name(F.BTNMOD)}\n= stop-button module",
           FT: f"{F.FOOT} {parts.name(F.FOOT)}\n= button foot"}
    steps = []
    # 1: bump-ons under the stand
    c1, ab1 = [ACT], {}
    for i, (x, y) in enumerate(F.FEET):
        c1.append(cyl(f"FOOT{i + 1}", 8.0, (x, y, -14.0), 2.5, (0, 0, 1)))
        ab1[f"FOOT{i + 1}"] = {'min': [x - 4, y - 4, -14.0], 'max': [x + 4, y + 4, -11.5]}
    steps.append((f"{OUT}/step1_stand-feet.png", dict(allb, **ab1), "1  Bump-ons under the 4 pockets of the stand",
                  ['FOOT2', 'FOOT3', 'FOOT4'], [STD, 'FOOT1'],
                  dict(lab, FOOT1="4 x bump-on foot 8 mm (self-adhesive)\ninto the 4 pockets underneath"),
                  [('FOOT1', [0, 0, 1])], bn.cam([0, 20, 20], -150, -30, 230), c1))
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

    # SH plug on the bench: a box over the assumed header spot, standing on the PCB back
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
    lab4 = dict(lab, **{BEZ: f"{F.BEZEL} + {F.COVER} + board\n= puck (from steps 2-3)",
                        'LEAD': "STOP lead out of the back of the puck"})
    steps.append((f"{OUT}/step4_puck-into-stand.png", ab4, "4  Puck into the stand socket (USB notch down)",
                  [COV, 'LEAD'] + keep, [BEZ, STD], lab4, [(BEZ, [round(-v / 30.0, 9) for v in out_v])],
                  bn.cam([0, 10, 50], -35, 15, 300),
                  [mv(BEZ, m_p), mv(COV, m_p)] + board_at(m_p) + chain(hang, F.BUNDLE_D, 'LEAD')))
    # 5: USB-C plug up from below, cable along the R15 bend into the tunnel
    yp = G.p2w_dir((0, 1, 0))
    off = 22.0
    plug = [ACT]
    for i, x in enumerate((-2.5, 2.5)):
        base = G.p2w((x, F.Y_PLUG_END - off, G.USB_ZC))
        plug.append({"command": "solid.cylinder", "params": {"diameter": "7 mm", "height": f"{F.PLUG_L} mm",
                     "base": [round(v, 3) for v in base], "axis": [round(v, 9) for v in yp],
                     "operation": "new" if i == 0 else "join",
                     **({"body_name": "PLUG"} if i == 0 else {"targets": ["PLUG"]}), "name": f"PLUG{i}"}})
    ends = [G.p2w((x, y, z)) for x in (-6, 6) for y in (F.Y_PLUG_END - off, G.USB_P[1] - off)
            for z in (G.USB_ZC - 3.5, G.USB_ZC + 3.5)]
    cp = VF_.cable_pts(VF['usb_cab_r'])
    cp = [cp[k] for k in range(0, len(cp) - 2, 4)] + [cp[-2], cp[-1]]
    ab5 = dict(allb, PLUG={'min': [min(e[i] for e in ends) for i in range(3)],
                           'max': [max(e[i] for e in ends) for i in range(3)]}, CABLE=bb(cp, 2.0))
    lab5 = dict(lab, PLUG=f"USB-C plug (overmould <= 12 x 7 x {F.PLUG_L:.0f}):\nin through the slot at the front "
                          "bottom,\nup into the board",
                CABLE=f"USB-C cable: bend it back (R >= {VF['usb_cab_r']:.0f})\nand let it drop into the open slot "
                      "under\nthe stand; it leaves at the back")
    steps.append((f"{OUT}/step5_usb-cable.png", ab5,
                  "5  USB-C plug up from below through the plug slot; cable drops into the open slot, out at the back",
                  [BEZ, COV, STD] + keep, ['PLUG', 'CABLE'], lab5, [('PLUG', [round(v, 9) for v in yp])],
                  bn.cam([0, -10, 15], -40, -15, 300), plug + chain(cp, VF['usb_cab_d'], 'CABLE')))
    # 6: ballast
    pull = 30.0
    zs = F.Z_SIDE - F.RB + F.COIN_D / 2
    zr = F.Z_REAR - F.RB + F.COIN_D / 2
    Ls, Lr = F.N_SIDE * F.COIN_T, F.N_REAR * F.COIN_T
    c6 = [ACT, cyl('COINS_R', F.COIN_D, (F.W2 - F.TAPE - Ls + pull, F.Y_SIDE, zs), Ls, (1, 0, 0)),
          cyl('COINS_L', F.COIN_D, (-F.W2 + F.TAPE + Ls - pull, F.Y_SIDE, zs), Ls, (-1, 0, 0)),
          cyl('COINS_B', F.COIN_D, (0, F.YB - F.TAPE - Lr + pull, zr), Lr, (0, 1, 0))]
    r = F.COIN_D / 2
    ab6 = dict(allb, COINS_R=cyl_bb((F.W2 - F.TAPE - Ls + pull, F.Y_SIDE, zs), Ls, (1, 0, 0), r),
               COINS_L=cyl_bb((-F.W2 + F.TAPE + Ls - pull, F.Y_SIDE, zs), Ls, (-1, 0, 0), r),
               COINS_B=cyl_bb((0, F.YB - F.TAPE - Lr + pull, zr), Lr, (0, 1, 0), r))
    lab6 = dict(lab, COINS_R=f"{F.N_SIDE} x EUR 2 into the right side bore",
                COINS_L=f"{F.N_SIDE} x EUR 2 into the left side bore",
                COINS_B=f"{F.N_REAR} x EUR 2 into the rear bore\n(ballast REQUIRED: tape each bore shut)")
    steps.append((f"{OUT}/step6_ballast.png", ab6,
                  f"6  Ballast: {F.N_SIDE} coins into each side bore, {F.N_REAR} into the rear bore, tape them in",
                  [BEZ, COV, STD] + keep, ['COINS_L', 'COINS_R', 'COINS_B'], lab6,
                  [('COINS_R', [-1, 0, 0]), ('COINS_L', [1, 0, 0]), ('COINS_B', [0, -1, 0])],
                  bn.cam([0, 15, 25], -140, 25, 330), c6))
    # 7: button into the module (the v2 step on the module moved back to its v2 pose)
    s6 = with_v2['step6_button-into-module.png']
    drive6 = [c for c in s6[8] if c['command'] == 'solid.cylinder' or c['command'] == 'component.activate']
    ab7 = dict(allb, **{k: s6[1][k] for k in ('BUTTON', 'NUT', G2.MOD) if k in s6[1]})
    steps.append((f"{OUT}/step7_button-into-module.png", ab7, "7  Button into the module: in from the front, nut on from behind",
                  [], [MOD, 'BUTTON', 'NUT'], dict(lab, BUTTON=s6[5]['BUTTON'], NUT=s6[5]['NUT']), s6[6],
                  bn.cam([42, 10, 25], -35, 22, 200), [mv(MOD, I3)] + drive6))
    # 8: foot ballast + bump-ons (foot back in the module W frame)
    c8 = [mv(FT, I3), ACT]
    zc8 = VF['ft_floor'] + 12.0
    Lf = F.FT_N * F.COIN_T
    c8.append(cyl('COINS_F', F.COIN_D, (F.FT_X, F.FT_Y, zc8 + F.FT_H), Lf, (0, 0, 1)))
    ab8 = {'COINS_F': cyl_bb((F.FT_X, F.FT_Y, zc8 + F.FT_H), Lf, (0, 0, 1), r)}
    for i, (x, y) in enumerate(F.FT_FEET):
        c8.append(cyl(f"FFOOT{i + 1}", 8.0, (x, y, -14.0), 2.5, (0, 0, 1)))
        ab8[f"FFOOT{i + 1}"] = {'min': [x - 4, y - 4, -14.0], 'max': [x + 4, y + 4, -11.5]}
    ab8[FT] = {'min': [VF['ft_x0'], VF['ft_y0'], 0], 'max': [VF['ft_x1'], V['tail_end'], F.FT_H]}
    steps.append((f"{OUT}/step8_foot-ballast.png", dict(allb, **ab8),
                  f"8  Button foot: {F.FT_N} coins flat into the tower, tape over; 4 bump-ons underneath",
                  ['FFOOT2', 'FFOOT3', 'FFOOT4'], [FT, 'COINS_F', 'FFOOT1'],
                  dict(lab, COINS_F=f"{F.FT_N} x EUR 2, lying flat (REQUIRED:\nwithout them the module slides)",
                       FFOOT1="4 x bump-on foot 8 mm\ninto the pockets underneath"),
                  [('COINS_F', [0, 0, -1]), ('FFOOT1', [0, 0, 1])], bn.cam([-5, 45, 15], 30, 28, 260), c8))
    # 9: module rail into the foot channel from behind (as v2 step 7 into the base)
    s7 = with_v2['step7_module-onto-display.png']
    dy = 60.0
    btn_in = [c for c in s7[8] if c['command'] in ('solid.cylinder', 'component.activate')]
    ab9 = dict(allb, **{MOD: s7[1][G2.MOD], 'BUTTON': s7[1]['BUTTON'],
                        FT: {'min': [VF['ft_x0'], VF['ft_y0'], 0], 'max': [VF['ft_x1'], V['tail_end'], F.FT_H]}})
    steps.append((f"{OUT}/step9_module-onto-foot.png", ab9,
                  "9  Module onto the foot from behind: rail in the channel until it clicks; cable in the grooves",
                  [FT], [MOD, 'BUTTON'], dict(lab, **{MOD: "stop-button module: rail into the foot\nchannel from "
                                                           "behind; push until it clicks\n(pull firmly to take it off)",
                                                      'BUTTON': "STOP: press = stop\nhold 2 s = reset"}),
                  [(MOD, [0, -1, 0])], bn.cam([0, 50, 15], -50, 28, 300),
                  [mv(FT, I3), mv(MOD, [[1, 0, 0, 0], [0, 1, 0, dy], [0, 0, 1, 0]])] + btn_in))
    # 10: the button unit beside the display; lead over the stand top, down its back, through the air to the button
    tgt = (VF['mod_dx'] + G.CAB_X1, G.BAR_YM + 10.0, 12.0)
    lp10 = list(lead_w[1:-1]) + [tgt]
    ab10 = dict(allb, LEAD=bb(lp10, 2.2))
    steps.append((f"{OUT}/step10_button-beside-display.png", ab10,
                  "10  Button unit beside the display; lead over the stand to the button's cable (Dupont)",
                  [BEZ, COV, STD, MOD, FT] + keep, ['LEAD'],
                  dict(lab, LEAD="STOP lead: out of the cover, over the stand\ntop and down its back, then loose through\n"
                                 "the air to the button cable (Dupont,\n1 kOhm in the button line)"),
                  [], bn.cam([45, 30, 30], -35, 30, 380), chain(lp10, F.BUNDLE_D, 'LEAD')))
    return steps


def manual_groups(allb):
    keep = G2.board_bodies(allb)
    return {f"{OUT}/step1_stand-feet.png": {'FOOT1': ['FOOT2', 'FOOT3', 'FOOT4']},
            f"{OUT}/step2_board-into-bezel.png": {'Board': [n for n in keep if n != 'Board'] + ['SHPLUG', 'LEAD']},
            f"{OUT}/step4_puck-into-stand.png": {BEZ: [COV, 'LEAD'] + keep},
            f"{OUT}/step7_button-into-module.png": {},
            f"{OUT}/step8_foot-ballast.png": {'FFOOT1': ['FFOOT2', 'FFOOT3', 'FFOOT4']},
            f"{OUT}/step9_module-onto-foot.png": {MOD: ['BUTTON']}}


HELP = ('LEAD', 'SHPLUG', 'PLUG', 'CABLE', 'COINS_L', 'COINS_R', 'COINS_B', 'COINS_F', 'BUTTON', 'NUT',
        'FOOT1', 'FOOT2', 'FOOT3', 'FOOT4', 'FFOOT1', 'FFOOT2', 'FFOOT3', 'FFOOT4')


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
