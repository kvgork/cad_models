"""Build-plan pictures for desk display v2 (DESK-9002), standard of tools/build_guide_named.py.

    python3 desk_display/tools/build_guide_v2.py       -> desk_display/v2_lens-fit/docs/step<N>_*.png

Step 0 tries the board in the fit coupon DESK-0007 (parked beside the base in the assembly). Steps 1-2 are on the
bench with the puck face down (drive commands move the puck parts there); steps 3-5 use the desk pose.
Directions: +Z up, -Y toward the viewer (display side), +X to the right. The board is LIB-0031 (PCB + parts) with the
real touch lens from LIB-0037; both move together. No side effects besides the pictures (tools/manuals.py records it).
"""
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

V = G.V

SC = os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.sc")
OUT = f"{G.VDIR}/docs"
BEZ, COV, BAS, CPN = (parts.fname(p) for p in (G.BEZEL, G.COVER, G.BASE, G.COUPON))
MOD = parts.fname(G.BTNMOD)
LENS = G.LENS_BODY
FLIP = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0]]          # P -> bench: puck face down on the table


def mv(occ, m):
    return {"command": "occurrence.move", "params": {"occurrence": f"{occ}:1", "move_grounded": True,
                                                     "to_matrix": [round(v, 12) for r in m for v in r]}}


def lift(m, dz=0.0, dvec=None):
    m = [list(r) for r in m]
    d = dvec or (0, 0, dz)
    for i in range(3):
        m[i][3] += d[i]
    return m


def board_at(m_p):
    """board + lens with the puck frame P placed by m_p"""
    return [mv(B.OCC, B.matmul(m_p, G.M_V2P)), mv(G.LENS_OCC, B.matmul(m_p, G.M_LENS2P))]


def bench(board_dz, cover_dz):
    return [mv(BEZ, FLIP), mv(COV, lift(FLIP, cover_dz))] + board_at(lift(FLIP, board_dz))


def bb_of(m, lo, hi):
    pts = [B.matmul(m, [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z]]) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
           for z in (lo[2], hi[2])]
    ps = [[p[0][3], p[1][3], p[2][3]] for p in pts]
    return {'min': [min(p[i] for p in ps) for i in range(3)], 'max': [max(p[i] for p in ps) for i in range(3)]}


BRD_LO, BRD_HI = (-19.3, -21.7, G.Z_PCB_BACK - 3.3), (19.3, 20.8, G.Z_LENS_FRONT)


def board_bodies(allb):
    """The board (LIB-0031), its lens and the board parts the pictures keep."""
    return ['Board', LENS] + [n for n in allb if n.startswith(('ts-1185', '698b116-264-211 (22)'))]


def manual_groups(allb):
    """Record-only move-with groups for the animated manual (tools/manuals.py), by step picture; the pictures do not
    use them. The lens and board parts travel with the board, the puck (cover + board) with the bezel, the 3 other
    feet with FOOT1, the button with its module."""
    keep = board_bodies(allb)
    return {f"{OUT}/step0_fit-coupon.png": {'Board': [LENS]},
            f"{OUT}/step1_board-into-bezel.png": {'Board': [n for n in keep if n != 'Board']},
            f"{OUT}/step3_puck-into-base.png": {BEZ: [COV] + keep},
            f"{OUT}/step4_ballast-feet.png": {'FOOT1': ['FOOT2', 'FOOT3', 'FOOT4']},
            f"{OUT}/step7_module-onto-display.png": {MOD: ['BUTTON']}}


def build_steps(allb):
    """[(out, allb, title, placed, new, labels, pushes, camera, drive)] for every step (no rendering)."""
    keep = board_bodies(allb)
    hide_small = [n for n in allb if n not in keep + [BEZ, COV, BAS, CPN]]
    hide = {"command": "browser.visibility", "params": {"visible": False, "items": hide_small}}
    rP = G.V['puck_r']
    lab = {
        BEZ: f"{G.BEZEL} {parts.name(G.BEZEL)}\n= bezel, face down",
        'Board': "LIB-0031 RP2350-Touch-LCD-1.28\n= board, display down",
        LENS: "its touch lens (glass, Ø38.5)\n(LIB-0037 model)",
        COV: f"{G.COVER} {parts.name(G.COVER)}\n= back cover, nubs down",
        BAS: f"{G.BASE} {parts.name(G.BASE)}\n= base",
        CPN: f"{G.COUPON} {parts.name(G.COUPON)}\n= fit coupon, lip down",
        MOD: f"{G.BTNMOD} {parts.name(G.BTNMOD)}\n= stop-button module",
    }
    steps = []
    # 0: coupon test (board over the Ø39.0 ring, display down)
    p = G.V['cp_pitch'] / 2
    ring = (G.CP_PARK[0] + p, G.CP_PARK[1] + p)
    m0 = [[1, 0, 0, ring[0]], [0, -1, 0, ring[1]], [0, 0, -1, 14.0]]
    cp_bb = {'min': [G.CP_PARK[0] - 56, -48, 0], 'max': [G.CP_PARK[0] + 56, 48, 3]}
    allb0 = dict(allb, **{CPN: cp_bb, 'Board': bb_of(m0, BRD_LO, BRD_HI), LENS: bb_of(m0, BRD_LO, BRD_HI)})
    lab0 = dict(lab, Board="LIB-0031 board, display down\n(try each ring: 38.5 ... 40.0)")
    steps.append((f"{OUT}/step0_fit-coupon.png", allb0, "0  Fit test: drop the board into the coupon rings",
                  [CPN], ['Board', LENS], lab0, [('Board', [0, 0, -1])],
                  bn.cam([ring[0] - 10, 0, 4], 15, 40, 210), board_at(m0) + [hide]))
    # 1: board into the bezel
    bez_bb = bb_of(FLIP, (-rP, -rP, G.Z_BACK), (rP, rP, 0))
    brd_bb = bb_of(lift(FLIP, 14.0), BRD_LO, BRD_HI)
    cov_bb = bb_of(lift(FLIP, 16.0), (-20, -20, G.Z_BACK), (20, 20, G.NUB_TIP))
    allb_b = dict(allb, **{BEZ: bez_bb, 'Board': brd_bb, LENS: brd_bb, COV: cov_bb})
    cam1 = bn.cam([0, 0, 10], 20, 32, 160)
    steps.append((f"{OUT}/step1_board-into-bezel.png", allb_b,
                  "1  Board into the bezel (display down, USB-C into the notch)",
                  [n for n in keep if n not in ('Board', LENS)] + [BEZ], [BEZ, 'Board', LENS], lab,
                  [('Board', [0, 0, -1])], cam1, bench(14.0, 60.0) + [hide]))
    # 2: back cover
    steps.append((f"{OUT}/step2_back-cover.png", allb_b, "2  Back cover on: press until all 3 arms click",
                  [BEZ] + keep, [COV], lab, [(COV, [0, 0, -1])], cam1, bench(0.0, 16.0) + [hide]))
    # 3: puck into the base socket
    out_v = [v * 30.0 for v in G.p2w_dir((0, 0, 1))]
    m_p = lift(G.M_P2W, dvec=out_v)
    puck_bb = bb_of(m_p, (-rP, -rP, G.Z_BACK), (rP, rP, 0))
    allb3 = dict(allb, **{BEZ: puck_bb})
    lab3 = dict(lab, **{BEZ: f"{G.BEZEL} + {G.COVER} + board\n= puck (from steps 1-2)"})
    steps.append((f"{OUT}/step3_puck-into-base.png", allb3, "3  Puck into the base socket (USB notch down)",
                  [COV] + keep, [BEZ, BAS], lab3, [(BEZ, [0, 1, 0])], bn.cam([0, 0, 40], -35, 20, 270),
                  [mv(BEZ, m_p), mv(COV, m_p)] + board_at(m_p) + [hide]))
    # 4: ballast + feet
    n_c = int(G.V['bal_len'] // 2.2)
    yb = G.V['base_back']
    extra = [{"command": "component.activate", "params": {"component": 0}},
             {"command": "solid.cylinder", "params": {"diameter": "25.75 mm", "height": f"{n_c * 2.2} mm",
              "base": [0, yb + 25.0, 21.5], "axis": [0, -1, 0], "operation": "new", "body_name": "BALLAST",
              "name": "BALLAST"}}]
    feet, fxy = [], [(-20, -14.0), (20, -14.0), (-20, G.V['tail_end'] - 7.0), (20, G.V['tail_end'] - 7.0)]
    for i, (x, y) in enumerate(fxy):
        extra.append({"command": "solid.cylinder", "params": {"diameter": "8 mm", "height": "2.5 mm",
                      "base": [x, y, -12.0], "axis": "Z", "operation": "new", "body_name": f"FOOT{i + 1}",
                      "name": f"FOOT{i + 1}"}})
        feet.append(f"FOOT{i + 1}")
    allb4 = dict(allb, BALLAST={'min': [-13, yb + 25 - n_c * 2.2, 8.6], 'max': [13, yb + 25, 34.4]},
                 **{f: {'min': [x - 4, y - 4, -12], 'max': [x + 4, y + 4, -9.5]} for f, (x, y) in zip(feet, fxy)})
    lab4 = dict(lab, BALLAST="ballast: EUR 2 coins (REQUIRED)\n(or steel discs <= 25.8)",
                FOOT1="4 x bump-on foot 8 mm\n(self-adhesive)")
    steps.append((f"{OUT}/step4_ballast-feet.png", allb4, "4  Ballast into the back bore, bump-ons under the 4 pockets",
                  [BAS, BEZ, COV] + feet[1:], ['BALLAST', 'FOOT1'], lab4,
                  [('BALLAST', [0, -1, 0]), ('FOOT1', [0, 0, 1])], bn.cam([0, 30, 10], -140, -20, 300), extra + [hide]))
    # 5: USB-C plug from below
    yp = G.p2w_dir((0, 1, 0))
    y_m, zc, L = G.USB_P[1], G.USB_ZC, G.V['plug_l']
    off = 25.0
    plug = []
    for i, x in enumerate((-2.5, 2.5)):
        base = G.p2w((x, y_m - off - L, zc))
        plug.append({"command": "solid.cylinder", "params": {"diameter": "7 mm", "height": f"{L} mm",
                     "base": [round(v, 3) for v in base], "axis": [round(v, 9) for v in yp],
                     "operation": "new" if i == 0 else "join",
                     **({"body_name": "PLUG"} if i == 0 else {"targets": ["PLUG"]}), "name": f"PLUG{i}"}})
    ch_y0, ch_y1 = -14.0, G.V['tail_end'] + 15.0
    plug.append({"command": "solid.cylinder", "params": {"diameter": "3.5 mm", "height": f"{ch_y1 - ch_y0} mm",
                 "base": [0, ch_y0, 0.05], "axis": [0, 1, 0], "operation": "new", "body_name": "CABLE", "name": "CABLE"}})
    ends = [G.p2w((x, y, z)) for x in (-6, 6) for y in (y_m - off - L, y_m - off) for z in (zc - 3.5, zc + 3.5)]
    allb5 = dict(allb, PLUG={'min': [min(e[i] for e in ends) for i in range(3)],
                             'max': [max(e[i] for e in ends) for i in range(3)]},
                 CABLE={'min': [-1.75, ch_y0, -1.7], 'max': [1.75, ch_y1, 1.8]})
    lab5 = dict(lab, PLUG=f"USB-C plug (overmould <= 12 x 7 x {L:.0f})\npush up the pocket into the board",
                CABLE="USB-C cable: on the desk along the\nbottom channel, out at the back (+Y)")
    steps.append((f"{OUT}/step5_usb-cable.png", allb5, "5  USB-C plug up from below into the board; cable back along the channel",
                  [BEZ, COV, BAS] + keep, ['PLUG', 'CABLE'], lab5, [('PLUG', [round(v, 9) for v in yp])],
                  bn.cam([0, 10, 10], -150, -35, 270), plug + [hide]))
    # 6: button into the pod (module alone): button in from the front along its axis (tilted with the display),
    #    nut on from behind through the open cavity bottom
    n = list(G.N_W)
    bx, byp = G.BTN_PX, V['btn_py']

    def btn_body(lift_, name='BUTTON'):
        c0 = G.p2w((bx, byp, lift_))
        out = [{"command": "solid.cylinder", "params": {"diameter": f"{V['btn_head_d']} mm", "height": "2 mm",
                "base": [round(v, 4) for v in c0], "axis": [round(v, 9) for v in n], "operation": "new",
                "body_name": name, "name": name}}]
        if lift_ > 0:
            for k, (d_, z0, z1) in enumerate(((16.0, -V['btn_thread_l'], 0.0),
                                              (V['btn_body_d'], -V['btn_below'], -V['btn_thread_l']))):
                b_ = G.p2w((bx, byp, lift_ + z0))
                out.append({"command": "solid.cylinder", "params": {"diameter": f"{d_} mm", "height": f"{z1 - z0} mm",
                            "base": [round(v, 4) for v in b_], "axis": [round(v, 9) for v in n], "operation": "join",
                            "targets": [name], "name": f"{name}_{k}"}})
        return out
    lift_btn = 50.0
    nut_back = 18.0
    nb = G.p2w((bx, byp, -V['pod_panel'] - V['btn_nut_t'] - nut_back))
    btn = [{"command": "component.activate", "params": {"component": 0}}] + btn_body(lift_btn) + \
          [{"command": "solid.cylinder", "params": {"diameter": f"{V['btn_nut_ac']} mm", "height": f"{V['btn_nut_t']} mm",
            "base": [round(v, 4) for v in nb], "axis": [round(v, 9) for v in n], "operation": "new",
            "body_name": "NUT", "name": "NUT"}}]
    off = [mv(BEZ, lift(G.M_P2W, dvec=(0, 400, 0))), mv(COV, lift(G.M_P2W, dvec=(0, 400, 0))),
           mv(BAS, [[1, 0, 0, 0], [0, 1, 0, 400], [0, 0, 1, 0]])] + board_at(lift(G.M_P2W, dvec=(0, 400, 0)))
    mod_bb = {'min': [V['bar_x0'], G.POD_A[0], 0.0], 'max': [G.POD_X[1], G.BAR_Y[1], G.POD_B[1]]}

    def bb_pts(pts, r_):
        return {'min': [min(q[i] for q in pts) - r_ for i in range(3)], 'max': [max(q[i] for q in pts) + r_ for i in range(3)]}
    allb6 = dict(allb, **{MOD: mod_bb,
                          'BUTTON': bb_pts([G.p2w((bx, byp, lift_btn + 2)), G.p2w((bx, byp, lift_btn - V['btn_below']))], 9.5),
                          'NUT': bb_pts([nb, G.p2w((bx, byp, -V['pod_panel'] - nut_back))], 11.4)})
    lab6 = dict(lab, BUTTON="16 mm button (bought): cable first,\nin from the front along its axis",
                NUT="its nut, from behind through the\nopen bottom (finger tight + 1/4 turn)")
    hide6 = {"command": "browser.visibility", "params": {"visible": False, "items": [n_ for n_ in allb if n_ != MOD]}}
    steps.append((f"{OUT}/step6_button-into-module.png", allb6,
                  "6  Button into the module: in from the front, nut on from behind",
                  [], [MOD, 'BUTTON', 'NUT'], lab6, [('BUTTON', [round(-v, 9) for v in n]), ('NUT', [round(v, 9) for v in n])],
                  bn.cam([42, 10, 25], -35, 22, 200), off + btn + [hide6]))
    # 7: module rail into the base channel from behind until the latch clicks (display already on the desk)
    dy = 60.0
    m_m = [[1, 0, 0, 0], [0, 1, 0, dy], [0, 0, 1, 0]]
    mod_bb7 = {'min': [mod_bb['min'][0], mod_bb['min'][1] + dy, 0.0], 'max': [mod_bb['max'][0], mod_bb['max'][1] + dy,
                                                                             mod_bb['max'][2]]}
    c7 = G.p2w((bx, byp, 0.0))
    btn_in = [{"command": "component.activate", "params": {"component": 0}}] + btn_body(0.0)
    btn_in[1]['params']['base'][1] += dy
    allb7 = dict(allb, **{MOD: mod_bb7, 'BUTTON': {'min': [c7[0] - 9.5, c7[1] - 9.5 + dy, c7[2] - 9.5],
                                                   'max': [c7[0] + 9.5, c7[1] + 9.5 + dy, c7[2] + 9.5]}})
    lab7 = dict(lab, **{MOD: "stop-button module: rail into the base\nchannel from behind; push until it clicks\n"
                             "(pull firmly to take it off)",
                        'BUTTON': "STOP: press = stop\nhold 2 s = reset"})
    hide7 = {"command": "browser.visibility", "params": {"visible": False, "items": [n_ for n_ in hide_small if n_ != MOD] + [CPN]}}
    steps.append((f"{OUT}/step7_module-onto-display.png", allb7,
                  "7  Button module onto the display from behind: rail in the channel, clicks in; cables in the grooves",
                  [BAS, BEZ, COV] + keep, [MOD, 'BUTTON'], lab7, [(MOD, [0, -1, 0])],
                  bn.cam([20, 40, 15], -50, 28, 300),
                  [mv(MOD, m_m)] + btn_in + [hide7]))
    return steps


def main():
    allb = bn.bodies(SC)
    real = set(allb)
    _inset = bn.axis_inset
    bn.axis_inset = lambda sc, names, camera, out: _inset(sc, [n for n in names if n in real], camera, out)
    _pa = bn.push_arrow

    def push_any(bb, d, gap=3.0, length=14.0, head=5.0):
        c = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
        half = sum(abs(d[i]) * (bb['max'][i] - bb['min'][i]) for i in range(3)) / 2
        return [c[i] - d[i] * (half + gap + length + head) for i in range(3)]
    bn.push_arrow = push_any
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    try:
        groups = manual_groups(allb)
        for out, ab, title, placed, new, lab, pushes, camera, drive in build_steps(allb):
            bn.render_step(SC, out, ab, title, placed, new, lab, pushes, camera, drive, groups=groups.get(out))
    finally:
        bn.push_arrow = _pa
        bn.axis_inset = _inset


if __name__ == '__main__':
    main()
