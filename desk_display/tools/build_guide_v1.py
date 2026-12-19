"""Build-plan pictures for desk display v1 (DESK-9001), standard of tools/build_guide_named.py.

    python3 desk_display/tools/build_guide_v1.py       -> desk_display/v1_tilted-puck/docs/step<N>_*.png

Steps 1-2 are on the bench with the puck face down (the pictures move the puck parts there with drive commands);
steps 3-5 use the desk pose of the assembly. Directions: +Z up, -Y toward the viewer (display side), +X to the right.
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
import gen_v1 as G  # noqa: E402

SC = os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.sc")
OUT = f"{G.VDIR}/docs"
BEZ, COV, BAS = parts.fname(G.BEZEL), parts.fname(G.COVER), parts.fname(G.BASE)
FLIP = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0]]          # P -> bench: puck face down on the table


def mv(occ, m):
    # absolute placement (a plain `matrix` composes with the current one)
    return {"command": "occurrence.move", "params": {"occurrence": f"{occ}:1", "move_grounded": True,
                                                     "to_matrix": [round(v, 12) for r in m for v in r]}}


def lift(m, dz=0.0, dvec=None):
    m = [list(r) for r in m]
    d = dvec or (0, 0, dz)
    for i in range(3):
        m[i][3] += d[i]
    return m


def bench(board_dz, cover_dz):
    return [mv(BEZ, FLIP), mv(COV, lift(FLIP, cover_dz)), mv(B.OCC, lift(B.matmul(FLIP, B.M_V2P), board_dz))]


def bb_of(m, lo, hi):
    pts = [B.matmul(m, [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z]]) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
           for z in (lo[2], hi[2])]
    ps = [[p[0][3], p[1][3], p[2][3]] for p in pts]
    return {'min': [min(p[i] for p in ps) for i in range(3)], 'max': [max(p[i] for p in ps) for i in range(3)]}


def main():
    allb = bn.bodies(SC)
    real = set(allb)
    _inset = bn.axis_inset
    # the axis inset hides every body by name: leave out the helper bodies (ballast, feet) the step script adds
    bn.axis_inset = lambda sc, names, camera, out: _inset(sc, [n for n in names if n in real], camera, out)
    keep = ['Board'] + [n for n in allb if n.startswith(('ts-1185', '698b116-264-211 (22)'))]
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    pz = (-G.V['puck_d'], 0.0)
    rP = G.V['puck_r']
    # bench boxes (after the drive moves)
    bez_bb = bb_of(FLIP, (-rP, -rP, pz[0]), (rP, rP, 0))
    brd_bb = bb_of(lift(B.matmul(FLIP, B.M_V2P), 14.0), (0, -1.1, -3.2), (37.5, 39.4, 3.3))
    cov_bb = bb_of(lift(FLIP, 16.0), (-18.8, -18.8, -9.7), (18.8, 18.8, -3.8))
    allb_b = dict(allb, **{BEZ: bez_bb, 'Board': brd_bb, COV: cov_bb})
    lab = {
        BEZ: f"{G.BEZEL} {parts.name(G.BEZEL)}\n= bezel, face down",
        'Board': "LIB-0031 RP2350-Touch-LCD-1.28\n= board, display down",
        COV: f"{G.COVER} {parts.name(G.COVER)}\n= back cover, ribs down",
        BAS: f"{G.BASE} {parts.name(G.BASE)}\n= base",
    }
    hide_small = [n for n in allb if n not in keep + [BEZ, COV, BAS]]
    cam1 = bn.cam([0, 0, 14], 20, 32, 230)
    # 1: board into the bezel (USB-C toward the bezel's notch)
    bn.render_step(SC, f"{OUT}/step1_board-into-bezel.png", allb_b, "1  Board into the bezel (display down, USB-C into the notch)",
                   [n for n in keep if n != 'Board'] + [BEZ], [BEZ, 'Board'], lab, [('Board', [0, 0, -1])], cam1,
                   bench(14.0, 60.0) + [{"command": "browser.visibility", "params": {"visible": False, "items": hide_small}}])
    # 2: back cover snaps on
    bn.render_step(SC, f"{OUT}/step2_back-cover.png", allb_b, "2  Back cover on: press until all 3 arms click",
                   [BEZ, 'Board'] + keep, [COV], lab, [(COV, [0, 0, -1])], cam1,
                   bench(0.0, 16.0) + [{"command": "browser.visibility", "params": {"visible": False, "items": hide_small}}])
    # 3: puck into the base socket (drawn lifted out along the display axis)
    out_v = [v * 30.0 for v in G.p2w_dir((0, 0, 1))]
    m_bez, m_cov = lift(G.M_P2W, dvec=out_v), lift(G.M_P2W, dvec=out_v)
    m_brd = lift(G.M_V2W, dvec=out_v)
    puck_bb = bb_of(m_bez, (-rP, -rP, pz[0]), (rP, rP, 0))
    allb3 = dict(allb, **{BEZ: puck_bb})
    drive3 = [mv(BEZ, m_bez), mv(COV, m_cov), mv(B.OCC, m_brd),
              {"command": "browser.visibility", "params": {"visible": False, "items": hide_small}}]
    lab3 = dict(lab, **{BEZ: f"{G.BEZEL} + {G.COVER} + LIB-0031\n= puck (from steps 1-2)", BAS: lab[BAS]})
    bn.render_step(SC, f"{OUT}/step3_puck-into-base.png", allb3, "3  Puck into the base socket (USB notch down)",
                   [COV] + keep, [BEZ, BAS], lab3, [(BEZ, [0, 1, 0])], bn.cam([0, 0, 40], -35, 20, 260), drive3)
    # 4: USB-C plug from below, cable into the channel; ballast + feet
    coin_y0 = G.V['base_back'] - G.V['bal_len']
    n_c = int(G.V['bal_len'] // 2.2)
    extra = [{"command": "component.activate", "params": {"component": 0}},
             {"command": "solid.cylinder", "params": {"diameter": "25.75 mm", "height": f"{n_c * 2.2} mm",
              "base": [0, G.V['base_back'] + 25.0, 21.5], "axis": [0, -1, 0], "operation": "new",
              "body_name": "BALLAST", "name": "BALLAST"}}]
    feet = []
    for i, (x, y) in enumerate([(-20, -14.0), (20, -14.0), (-20, G.V['tail_end'] - 7.0), (20, G.V['tail_end'] - 7.0)]):
        extra.append({"command": "solid.cylinder", "params": {"diameter": "8 mm", "height": "2.5 mm",
                      "base": [x, y, -12.0], "axis": "Z", "operation": "new", "body_name": f"FOOT{i + 1}",
                      "name": f"FOOT{i + 1}"}})
        feet.append(f"FOOT{i + 1}")
    allb4 = dict(allb, BALLAST={'min': [-13, G.V['base_back'] + 25 - n_c * 2.2, 8.6], 'max': [13, G.V['base_back'] + 25, 34.4]},
                 **{f: {'min': [x - 4, y - 4, -12], 'max': [x + 4, y + 4, -9.5]} for f, (x, y) in
                    zip(feet, [(-20, -14.0), (20, -14.0), (-20, G.V['tail_end'] - 7.0), (20, G.V['tail_end'] - 7.0)])})
    lab4 = dict(lab, BALLAST=f"ballast: {n_c} x EUR 2 coins\n(or steel discs <= 25.8)", FOOT1="4 x bump-on foot 8 mm\n(self-adhesive)")
    bn.render_step(SC, f"{OUT}/step4_ballast-feet.png", allb4, "4  Ballast into the back bore, bump-ons under the 4 pockets",
                   [BAS, BEZ, COV] + feet[1:], ['BALLAST', 'FOOT1'], lab4, [('BALLAST', [0, -1, 0]), ('FOOT1', [0, 0, 1])],
                   bn.cam([0, 30, 10], -140, -20, 300),
                   extra + [{"command": "browser.visibility", "params": {"visible": False, "items": hide_small}}])
    # 5: USB-C plug envelope (12 x 7 x plug_l, two Ø7 cylinders) drawn pulled out 25 mm along its axis, cable in the channel
    yp = G.p2w_dir((0, 1, 0))                                   # plug insertion direction (into the board)
    y_m, zc, L = B.USB_P[1], G.USB_ZC, G.V['plug_l']
    off = 25.0
    plug = []
    for i, x in enumerate((-2.5, 2.5)):
        base = G.p2w((x, y_m - off - L, zc))
        plug.append({"command": "solid.cylinder", "params": {"diameter": "7 mm", "height": f"{L} mm",
                     "base": [round(v, 3) for v in base], "axis": [round(v, 9) for v in yp],
                     "operation": "new" if i == 0 else "join", **({"body_name": "PLUG"} if i == 0 else {"targets": ["PLUG"]}),
                     "name": f"PLUG{i}"}})
    ch_y0, ch_y1 = -14.0, G.V['tail_end'] + 15.0
    plug.append({"command": "solid.cylinder", "params": {"diameter": "3.5 mm", "height": f"{ch_y1 - ch_y0} mm",
                 "base": [0, ch_y0, 2.5], "axis": [0, 1, 0], "operation": "new", "body_name": "CABLE", "name": "CABLE"}})
    ends = [G.p2w((x, y, z)) for x in (-6, 6) for y in (y_m - off - L, y_m - off) for z in (zc - 3.5, zc + 3.5)]
    allb5 = dict(allb, PLUG={'min': [min(e[i] for e in ends) for i in range(3)], 'max': [max(e[i] for e in ends) for i in range(3)]},
                 CABLE={'min': [-1.75, ch_y0, 0.75], 'max': [1.75, ch_y1, 4.25]})
    lab5 = dict(lab, PLUG=f"USB-C plug (overmould <= 12 x 7 x {L:.0f})\npush up the pocket into the board",
                CABLE="USB-C cable: lay it in the\nbottom channel, out at the back (+Y)")
    _pa = bn.push_arrow

    def push_any(bb, d, gap=3.0, length=14.0, head=5.0):
        """push_arrow for a direction that is not along an axis: tail behind the box along d."""
        c = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
        half = sum(abs(d[i]) * (bb['max'][i] - bb['min'][i]) for i in range(3)) / 2
        return [c[i] - d[i] * (half + gap + length + head) for i in range(3)]
    bn.push_arrow = push_any
    try:
        bn.render_step(SC, f"{OUT}/step5_usb-cable.png", allb5,
                       "5  USB-C plug up from below into the board; cable back along the channel",
                       [BEZ, COV, BAS] + keep, ['PLUG', 'CABLE'], lab5, [('PLUG', [round(v, 9) for v in yp])],
                       bn.cam([0, 10, 10], -150, -35, 260),
                       plug + [{"command": "browser.visibility", "params": {"visible": False, "items": hide_small}}])
    finally:
        bn.push_arrow = _pa


if __name__ == '__main__':
    main()
