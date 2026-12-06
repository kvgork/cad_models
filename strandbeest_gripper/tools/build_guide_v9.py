"""Render the step pictures of the v9 build plan (README "Build plan") from the built assembly.

    python3 strandbeest_gripper/tools/build_guide_v9.py [step names]     (needs the built .sc)

Order: the hub goes on the STS3215 horn first (its screws are under crank A1 later); the mechanism is built on the
bench as v8b (pins and shafts from below, top plate over the barbs last) with crank A1 loose on its bearing; then the
module is offered onto the hub (A1 shaft through the frame bearing, crank A1 onto the two pegs, barb above the plate)
and the bracket is screwed to the follower wall.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_guide_v4b import render  # noqa: E402
import gen_v9 as g  # noqa: E402

VDIR = g.VDIR
SC = f'{VDIR}/cad/{g.parts.fname(g.ASSY)}.sc'
OUT = f'{VDIR}/docs/build'
L = g.LEGS
SO101 = ['Wrist_Roll_Follower_SO101 v1', 'STS3215_03a v1']


def n(key, i):
    return g.cname(key, i)


HUB = [n('hub', 'A1')]
FRAME = [n('frame', 'F'), n('bracket', 'F')]
IDLERS = [n('idler', 'X1'), n('idler', 'X2'), n('pin_x', 'X1'), n('pin_x', 'X2')]
CRANKS = [n(('crank', x), x) for x in L] + [n('shaft', x) for x in L[1:]]
QPINS = [n('pin_q', x) for x in L]
COUPLERS = [n('coupler', x) for x in L]
ROCKERS = [n('rocker', x) for x in L] + [n('pin_b', x) for x in L]
JAWS = [n('jaw', 'F1'), n('jaw', 'F2')] + [n('pin_p', x) for x in L]
PLATE = [n('plate', 'F')]
MODULE = FRAME + IDLERS + CRANKS + QPINS + COUPLERS + ROCKERS + JAWS + PLATE

STEPS = [('step1_hub', SO101, HUB, 'iso')]
done = []
for name, new, view in (('step2_frame', FRAME, 'iso'), ('step3_idlers', IDLERS, 'iso'), ('step4_cranks', CRANKS, 'iso'),
                        ('step4_cranks_top', [], 'top'), ('step5_column-pins', QPINS, 'iso'),
                        ('step6_couplers', COUPLERS, 'iso'), ('step7_rockers', ROCKERS, 'iso'),
                        ('step8_jaws', JAWS, 'iso'), ('step9_top-plate', PLATE, 'iso')):
    STEPS.append((name, list(done), new, view))
    done += new
STEPS += [('step10_on-the-so101', SO101 + HUB, MODULE, 'iso'),
          ('done_iso', SO101 + HUB + MODULE, [], 'iso'), ('done_front', SO101 + HUB + MODULE, [], 'front'),
          ('done_top', SO101 + HUB + MODULE, [], 'top')]

if __name__ == '__main__':
    only = sys.argv[1:]
    render(SC, OUT, [st for st in STEPS if not only or st[0] in only])
