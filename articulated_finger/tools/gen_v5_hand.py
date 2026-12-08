"""Hand concepts from v5 lanes (massing stage, no part numbers, no exports): H2 = 2 fingers + thumb, H3 = 3 fingers +
thumb, each with thumb T1 (fixed base) and T2 (turning base).

    python3 articulated_finger/tools/gen_v5_hand.py              modules + the 4 hands (cad/*.json; build with the verifier)
    python3 articulated_finger/tools/gen_v5_hand.py --pictures   docs/H*.png from the built .sc files (nothing saved)

User (2026-12-07, quoted by the coordinator): "Start with a 2+thumb and then a 3+thumb"; drive "Manual now,
servo-ready".

How a hand is put together (all in the hand frame = the index lane frame, handv5.py):
- modules, each its own design in cad/ (built from gen_v5.py's functions through gen_v5_thumb.py, v5 geometry unchanged):
  F_lane-manual (v5 finger on the manual brick: 3 hand shafts + brakes + knobs behind, lane width 27),
  F_lane-servo (the same finger on v5a's servo brick: the swap), T1 / T2 thumb modules (thumb + its base at thumbv5.POSE,
  without the reference palm);
- the hand: its own palm part (floor under the lane bricks, a riser under the thumb base, the horn pedestal with the
  SO-101 / GRIP-0002 interface underneath), the thumb module and the lanes inserted as flexible copies (joints live,
  grounded), in that order (body names: thumb plain, lanes ' (2)', ' (3)', ' (4)').
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5_thumb as gt  # noqa: E402
import handv5 as hv  # noqa: E402
import thumbv5 as tm  # noqa: E402
from finger_common import c, box, fx  # noqa: E402

CDIR = gt.CDIR
SCRATCH = '.agent-state/20261207-163703-v5-thumb-hand/scratch/hand'
MODULES = {'lane_manual': 'F_lane-manual', 'lane_servo': 'F_lane-servo', 'T1': 'T1_thumb-3dof_module', 'T2': 'T2_thumb-4dof-turn_module'}
HANDS = {('H2', 'T1'): 'H2_hand-2f_T1', ('H2', 'T2'): 'H2_hand-2f_T2', ('H3', 'T1'): 'H3_hand-3f_T1', ('H3', 'T2'): 'H3_hand-3f_T2'}
PALM = 'palm_P'
SUFFIX = {'thumb': '', 'index': ' (2)', 'middle': ' (3)', 'ring': ' (4)'}


def mpath(k):
    return f"{CDIR}/cad/{MODULES[k]}.json"


def hpath(key, th, servo=False):
    return f"{SCRATCH}/{HANDS[(key, th)]}_servo.json" if servo else f"{CDIR}/cad/{HANDS[(key, th)]}.json"


def write_modules():
    out = {}
    for k in ('lane_manual', 'lane_servo'):
        A, info = gt.build('LANE', servo=(k == 'lane_servo'), palm=False, lane=True)
        out[k] = (A, info, A.write(mpath(k)))
    for k in ('T1', 'T2'):
        A, info = gt.build(k, palm=False)
        out[k] = (A, info, A.write(mpath(k)))
    return out


def dump(path):
    assert not any('export' in x['command'] for x in f.cmds)        # concept scripts never export
    os.makedirs(os.path.join(f.ROOT, os.path.dirname(path)), exist_ok=True)
    with open(os.path.join(f.ROOT, path), 'w') as fh:
        fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in f.cmds) + '\n]\n')
    return path


def palm_part(key, th, holes=True):
    """The palm: floor plate under the lane bricks, a riser under the thumb base (floor carried out beside the index
    lane, up to 0.1 under the base, the thumb brick's envelope cut out), the horn pedestal under the floor with the Ø20 x 1 recess, a head pocket and
    4 x M3 counterbored holes on Ø14 at 45° (screws from above, before the lanes go on)."""
    n = PALM
    c("component.activate", component=0)
    c("component.create", name=n, activate=True, grounded=True)
    y0, y1 = hv.floor_y(key)
    box(hv.FLOOR_X, (y0, y1), (hv.FLOOR_Z0, hv.FLOOR_Z1), "new", n, f"{n}_floor")
    # riser under the thumb base: the floor carried out beside the index lane under the base (its bottom is flat at
    # z -15) and up to 0.1 under it; the thumb brick's envelope (local frame, moved by the pose, 0.5 all round, knobs
    # included) is cut out of floor and riser (its lower corner dips under the index lane's bottom)
    T = tm.pose_matrix(tm.POSE)
    (bx0, bx1), (bz0, _) = gt.BASE_RECT
    box((bx0, bx1), (y1 - 0.5, hv.RISER_Y1), (hv.FLOOR_Z0, hv.FLOOR_Z1), "new", f"{n}_floor_ext", f"{n}_floor_ext")
    box((bx0, bx1), (gt.PALM_FACE_Y, hv.RISER_Y1), (hv.FLOOR_Z1 - 0.5, bz0 - hv.BASE_GAP), "new", f"{n}_riser", f"{n}_riser")
    c("solid.combine", target=n, tools=[f"{n}_floor_ext", f"{n}_riser"], operation="join", name=f"{n}_riser_join")
    # T2: the brick turns with TURN, so cut its envelope at every 0.5 deg of the turn range (corners move <= 0.5 mm per step)
    turns = [0.0] if th == 'T1' else [gt.DELTA[0] + k * 0.5 for k in range(int(round((gt.DELTA[1] - gt.DELTA[0]) / 0.5)) + 1)]
    for k, d in enumerate(turns):
        Tk = tm.pose_matrix(tm.POSE, tm.POSE['turn'] + d) if th == 'T2' else T
        gt.local_box_tool(f"{n}_brick_env_{k}", (v5.XFB - 0.5, gt.KNOB_X[1] + 0.5), (-hv.HW - 0.5, hv.HW + 0.5), (v5.ZBOT - 0.5, v5.ZTOP), Tk)
        c("solid.combine", target=n, tools=[f"{n}_brick_env_{k}"], operation="cut", name=f"{n}_brick_env_cut_{k}")
        # in front of the brick: the horn arms and rods sweep (thumbv5.MODULE's second box)
        gt.local_box_tool(f"{n}_arm_env_{k}", (-9.0, v5.XFB), (-hv.HW - 0.5, hv.HW + 0.5), (v5.ZBOT - 0.5, f.Z_MCP - 12.0), Tk)
        c("solid.combine", target=n, tools=[f"{n}_arm_env_{k}"], operation="cut", name=f"{n}_arm_env_cut_{k}")
    Tm = hv.mount_T(key)
    mx, my, mz = Tm[:3, 3]
    c("solid.cylinder", diameter=f"{fx(2 * hv.PED_R)} mm", height=f"{fx(hv.PED_H + 0.3)} mm", base=[fx(mx), fx(my), fx(hv.FLOOR_Z0 - hv.PED_H)],
      operation="join", targets=[n], name=f"{n}_pedestal")
    if holes:
        c("solid.cylinder", diameter=f"{fx(hv.RECESS_D)} mm", height=f"{fx(hv.RECESS_H + 0.01)} mm", base=[fx(mx), fx(my), fx(mz - hv.RECESS_H - 0.01)],
          operation="cut", targets=[n], name=f"{n}_horn_recess")
        c("solid.cylinder", diameter=f"{fx(hv.HEAD_D)} mm", height=f"{fx(hv.HEAD_H)} mm", base=[fx(mx), fx(my), fx(mz - 0.01)],
          operation="cut", targets=[n], name=f"{n}_horn_screw_head")
        b = hv.G2['bc_half']
        for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            x, y = mx + sx * b, my + sy * b
            c("solid.cylinder", diameter=f"{fx(hv.SCREW_D)} mm", height=f"{fx(hv.CBORE_Z + 0.02)} mm", base=[fx(x), fx(y), fx(mz - 0.01)],
              operation="cut", targets=[n], name=f"{n}_mount_screw_{k}")
            c("solid.cylinder", diameter=f"{fx(hv.CBORE_D)} mm", height=f"{fx(hv.FLOOR_Z1 - (mz + hv.CBORE_Z) + 0.5)} mm", base=[fx(x), fx(y), fx(mz + hv.CBORE_Z)],
              operation="cut", targets=[n], name=f"{n}_mount_cbore_{k}")
    c("component.activate", component=0)
    c("component.metadata.set", component=n, part_number="-", description="CONCEPT PART, PALM", bom_type="normal")
    return n


def hand(key, th, servo=False, holes=True):
    f.cmds.clear()
    c("document.metadata.set", values={"part_number": f"CONCEPT-{key}-{th}", "description": f"MASSING, HAND {key[1]} FINGERS + THUMB {th}",
                                       "revision": "-", "project": "articulated_finger"})
    mx, my, mz = hv.mount_T(key)[:3, 3]
    for name, expr, why in [
        ("lane_pitch", f"{fx(hv.PITCH)} mm", "finger pitch (v5a lanes, 27 wide)"),
        ("n_fingers", f"{len(hv.LANES[key])}", "finger lanes (index at y 0, then -28 ...)"),
        ("mount_x", f"{fx(mx)} mm", "roll axis / horn centre in the hand frame: x"),
        ("mount_y", f"{fx(my)} mm", "roll axis / horn centre: y"),
        ("mount_z", f"{fx(mz)} mm", "horn top = recess floor: z (hand frame)"),
        ("thumb_x", f"{tm.POSE['x']} mm", "thumb CMC (THUMB.md pose): x"), ("thumb_y", f"{tm.POSE['y']} mm", "thumb CMC: y"),
        ("thumb_z", f"{tm.POSE['z']} mm", "thumb CMC: z"), ("thumb_opp", f"{tm.POSE['opp']} deg", "thumb opposition"),
        ("thumb_tilt", f"{tm.POSE['tilt']} deg", "thumb tilt"), ("thumb_pitch", f"{tm.POSE['pitch']} deg", "thumb pitch"),
        ("thumb_turn", f"{tm.POSE['turn']} deg", "thumb module turn (T2: joint TURN = turn - this)")]:
        c("parameters.add", name=name, expression=expr, comment=why + " [applied by gen_v5_hand.py / handv5.py]")
    palm_part(key, th, holes)
    c("component.insert_design", path=f"{CDIR}/cad/{MODULES[th]}.sc", name="thumb", flexible=True)
    c("occurrence.ground", occurrence="thumb:1", grounded=True)
    for i, (nm, dy) in enumerate(hv.LANES[key]):
        mod = 'lane_servo' if (servo and nm == 'index') else 'lane_manual'
        c("component.insert_design", path=f"{CDIR}/cad/{MODULES[mod]}.sc", name=nm, flexible=True, **({"translate": [0, dy, 0]} if dy else {}))
        c("occurrence.ground", occurrence=f"{nm}:1", grounded=True)
    return dump(hpath(key, th, servo))


def _main():
    if '--pictures' in sys.argv:
        pictures([a for a in sys.argv[1:] if not a.startswith('--')] or None)
        return
    for k, (_, _, js) in write_modules().items():
        print(js)
    for (key, th) in HANDS:
        print(hand(key, th))


# ---------------------------------------------------------------- pictures (docs/), from built .sc files, nothing saved
def pictures(only=None):
    import subprocess
    import verify_v5_hand as vh
    for name, sc, script, cam, colors in vh.picture_jobs():
        if only and name not in only:
            continue
        out = f"{CDIR}/docs/{name}.png"
        os.makedirs(os.path.join(f.ROOT, CDIR, 'docs'), exist_ok=True)
        cmd = ['solidcraft-cli', 'snapshot', script, '--in', sc, '--out', out, '--camera', json.dumps(cam), '--width', '1400', '--height', '1000', '--no-grid']
        for b, col in colors:
            cmd += ['--body', f"{b}:color={col}"]
        p = subprocess.run(vh.CAP + cmd, cwd=f.ROOT, capture_output=True, text=True)
        print(out, p.returncode, p.stderr[-300:])


if __name__ == '__main__':
    _main()
