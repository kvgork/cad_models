"""Test-plan pictures for the desk display v2b bezel fit kit (DESK-9003), standard of tools/build_guide_named.py.

    python3 desk_display/tools/build_guide_v2b.py      -> desk_display/v2b_bezel-fit/docs/test<N>_*.png

One picture per test: the 4 fit bezels face down on the bench in a row (drive moves them there), the board lowered
display-down (-Z) into the bezel under test.  The board is a helper body made by the drive (lens Ø38.51 x 1.35 shoulder
+ front step Ø35.67 x 0.5 + panel / PCB Ø37.5), not the vendor STEP: the kit's assembly has no board.  Order: loosest
first (-10, -05, 0, then the +05 control), so a tight bezel never marks the lens before the loose ones are read.
Directions: +Z up from the bench, -Y toward you, +X to the right.  No side effects besides the pictures.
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
import gen_v2b as F  # noqa: E402

V = G.V
SC = os.path.join(ROOT, F.VDIR, 'cad', f"{parts.fname(F.ASSY)}.sc")
OUT = f"{F.VDIR}/docs"
D = -G.Z_BACK                                    # bezel depth 11.78
TESTS = [('DESK-0012', 'rib-m10'), ('DESK-0011', 'rib-m05'), ('DESK-0010', 'rib-0'), ('DESK-0009', 'rib-p05')]
LIFT = 16.0                                      # board lens front above the bezel back face in the picture


def mv(occ, m):
    return {"command": "occurrence.move", "params": {"occurrence": f"{occ}:1", "move_grounded": True,
                                                     "to_matrix": [round(v, 12) for r in m for v in r]}}


def face_down(i):
    """puck frame -> bench: front face on the table (z 0), back face up at z D, laid at the kit's x"""
    return [[1, 0, 0, F.layout_x(i)], [0, -1, 0, 0], [0, 0, -1, 0]]


def board_cmds(x, z_front):
    """helper BOARD, display down: lens front (step) at z_front, lens shoulder, then the panel + PCB above it"""
    z_sh = z_front + B.LENS_STEP_H                      # lens shoulder plane (rests on the lip)
    z_top = z_front + B.LENS_T + 2.0                     # panel + PCB, simplified
    c = [{"command": "component.activate", "params": {"component": 0}}]
    for k, (d, z0, z1) in enumerate(((B.LENS_STEP_D, z_front, z_sh), (B.LENS_D, z_sh, z_front + B.LENS_T),
                                     (37.5, z_front + B.LENS_T - 0.01, z_top))):
        p = {"diameter": f"{round(d, 3)} mm", "height": f"{round(z1 - z0, 3)} mm", "base": [x, 0, round(z0, 3)],
             "axis": "Z", "operation": "new" if k == 0 else "join", "name": f"BOARD{k}"}
        p.update({"body_name": "BOARD"} if k == 0 else {"targets": ["BOARD"]})
        c.append({"command": "solid.cylinder", "params": p})
    # the PCB's USB tab (Waveshare drawing envelope, F.tab_envelope), face down: P y -> bench -y
    z0 = z_front + B.LENS_T
    c += [{"command": "sketch.create", "params": {"plane": "XY", "offset": f"{round(z0, 3)} mm", "name": "BOARDTAB_sk"}},
          {"command": "sketch.line", "params": {"points": [[round(x + u, 4), round(-v, 4)] for u, v in F.tab_envelope()],
                                                "closed": True}},
          {"command": "sketch.finish", "params": {}},
          {"command": "solid.extrude", "params": {"distance": "1.6 mm", "operation": "join", "targets": ["BOARD"],
                                                  "name": "BOARDTAB"}}]
    return c, {'min': [x - B.LENS_D / 2, -B.LENS_D / 2, z_front], 'max': [x + B.LENS_D / 2, 21.0, z_top]}


def build_steps(allb):
    bez = [parts.fname(pn) for pn, *_ in F.VARIANTS]
    crush = {pn: c for pn, c, *_ in F.VARIANTS}
    text = {pn: t for pn, _, t, _ in F.VARIANTS}
    idx = {pn: i for i, (pn, *_) in enumerate(F.VARIANTS)}
    placed_bb = {n: {'min': [F.layout_x(i) - 23, -23, 0], 'max': [F.layout_x(i) + 23, 23, D]} for i, n in enumerate(bez)}
    steps = []
    for k, (pn, slug) in enumerate(TESTS, 1):
        i = idx[pn]
        x = F.layout_x(i)
        bcmds, bbb = board_cmds(x, D + LIFT)          # PCB Ø37.5 (gen_v2 docstring), panel simplified
        allb_k = dict(allb, **placed_bb, BOARD=bbb)
        n = parts.fname(pn)
        c = crush[pn]
        state = 'tips 0.05 INTO the lens (= DESK-0004, control)' if c > 0 else \
            ('tips on the lens' if c == 0 else f'tips {-c:.2f} clear of the lens')
        lab = {n: f"{pn} {parts.name(pn)}\n= label {text[pn]}: rib {state}\nface down",
               'BOARD': "the board, display down, USB tab\nover the tab pocket (push in with\nboth thumbs)"}
        title = f"Test {k}: board into bezel {text[pn]} ({pn}), display down"
        steps.append((f"{OUT}/test{k}_{slug}.png", allb_k, title, [b for b in bez if b != n], [n, 'BOARD'], lab,
                      [('BOARD', [0, 0, -1])], bn.cam([x, 0, 8], -135, 30, 160),
                      [mv(b, face_down(j)) for j, b in enumerate(bez)] + bcmds))
    return steps


def main():
    allb = bn.bodies(SC)
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    for out, ab, title, placed, new, lab, pushes, camera, drive in build_steps(allb):
        bn.render_step(SC, out, ab, title, placed, new, lab, pushes, camera, drive, helpers=['BOARD'])


if __name__ == '__main__':
    main()
