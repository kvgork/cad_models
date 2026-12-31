"""Build-plan pictures for phone_holder v1 (PHON-9001), standard of tools/build_guide_named.py.

    python3 phone_holder/tools/build_guide_v1.py      -> phone_holder/v1_se2-clamp/docs/build/step<N>_*.png

Step 1: the phone goes in (left edge under the rigid lip, then the right edge pressed down past the snap rail).
Step 2: portrait: the tripod stud into the bottom face thread (+Y).  Step 3: landscape: into the left face thread (+X).
The tripod head is a helper body made by the drive (D30 x 8 disc + D6.35 x 6 stud, illustrative: the D435 mini
tripod's head was not measured).  Directions (phone frame): +X = toward the snap rail (right side seen from the
screen), +Y = toward the phone's top end (camera end), +Z = out of the screen.  No side effects besides the pictures.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import build_guide_named as bn  # noqa: E402
import parts  # noqa: E402
import gen_v1 as G  # noqa: E402

SC = os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.sc")
OUT = f"{G.VDIR}/docs/build"
HB = parts.fname(G.HOLDER)
PH = G.ENVELOPE
LIFT = 14.0          # phone shown this far above its seat in step 1
GAP = 10.0           # tripod head shown this far from the mount face


def lift_cmds():
    return [{"command": "solid.move", "params": {"bodies": [PH], "translate": [0, 0, LIFT], "name": "GuideLift"}}]


def tripod_cmds(mouth, axis):
    """helper TRIPOD: head disc + stud, GAP short of the face, stud pointing along axis (into the thread)"""
    ax = [float(a) for a in axis]
    head_top = [m - a * GAP for m, a in zip(mouth, ax)]                  # head face GAP from the mount face
    base = [h - a * 8.0 for h, a in zip(head_top, ax)]
    stud_base = head_top
    c = [{"command": "component.activate", "params": {"component": 0}},
         {"command": "solid.cylinder", "params": {"diameter": "30 mm", "height": "8 mm", "base": [round(v, 4) for v in base],
                                                  "axis": ax, "operation": "new", "body_name": "TRIPOD", "name": "TripodHead"}},
         {"command": "solid.cylinder", "params": {"diameter": "6.35 mm", "height": "6 mm",
                                                  "base": [round(v, 4) for v in stud_base], "axis": ax,
                                                  "operation": "join", "targets": ["TRIPOD"], "name": "TripodStud"}}]
    lo = [min(base[k], stud_base[k] + 6 * ax[k]) - (15 if ax[k] == 0 else 0) for k in range(3)]
    hi = [max(base[k], stud_base[k] + 6 * ax[k]) + (15 if ax[k] == 0 else 0) for k in range(3)]
    return c, {'min': lo, 'max': hi}


def build_steps(allb):
    steps = []
    b = allb[PH]
    lifted = {'min': [b['min'][0], b['min'][1], b['min'][2] + LIFT], 'max': [b['max'][0], b['max'][1], b['max'][2] + LIFT]}
    lab1 = {PH: "iPhone SE (2nd gen), bare, screen up:\n1) left edge (volume keys) under the\n   rigid left lip, tilted ~10 deg\n"
                "2) press the right edge down (-Z):\n   the snap rail springs out and clicks"}
    steps.append((f"{OUT}/step1_insert-phone.png", dict(allb, **{PH: lifted}),
                  "Step 1: phone into the holder (left edge first, press the right edge -Z)", [HB], [PH], lab1,
                  [(PH, [0, 0, -1])], bn.cam([0, -5, 8], -25, 38, 250), lift_cmds(), ()))
    names = {m[0]: m for m in G.mounts()}
    for k, (name, cam, txt) in enumerate((
            ('Portrait', bn.cam([0, -70, -10], -35, 22, 250),
             "tripod head (illustrative), stud\nscrewed +Y into the BOTTOM face\nthread: portrait filming"),
            ('Landscape', bn.cam([-36, -4.5, -10], 55, 22, 250),
             "tripod head (illustrative), stud\nscrewed +X into the LEFT face\nthread: landscape filming")), 2):
        _, mouth, axis, _ = names[name]
        tc, tb = tripod_cmds(mouth, axis)
        lab = {'TRIPOD': txt}
        steps.append((f"{OUT}/step{k}_{name.lower()}-tripod.png", dict(allb, TRIPOD=tb),
                      f"Step {k}: {name.lower()}: screw the tripod stud into the {'bottom' if name == 'Portrait' else 'left'} "
                      f"face (+{'Y' if name == 'Portrait' else 'X'})", [HB, PH], ['TRIPOD'], lab,
                      [('TRIPOD', list(axis))], cam, tc, ('TRIPOD',)))
    return steps


def main():
    allb = bn.bodies(SC)
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    for out, ab, title, placed, new, lab, pushes, camera, drive, helpers in build_steps(allb):
        bn.render_step(SC, out, ab, title, placed, new, lab, pushes, camera, drive, helpers=list(helpers))


if __name__ == '__main__':
    main()
