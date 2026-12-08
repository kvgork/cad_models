"""Hand concepts H2 (2 fingers + thumb) and H3 (3 fingers + thumb) from v5 lanes: the numbers the generator and the
verifier share (no CAD here).

User (2026-12-07, quoted by the coordinator): "Start with a 2+thumb and then a 3+thumb"; drive "Manual now,
servo-ready". Each hand is built with both thumbs (T1 fixed base, T2 turning base: thumbv5.py / gen_v5_thumb.py).

Frames
- Hand frame = the index lane frame of thumbv5 (index MCP centre (0, 0, 60.5), palm side -X, fingers up +Z, +Y toward
  the thumb). Lanes at y 0, -28 (middle), -56 (ring, H3). The thumb module and its base sit at thumbv5.POSE as in
  THUMB.md (the same pose for H2 and H3: the ring lane is on the far side, the thumb does not reach it).
- Mount frame = the STS3215 horn of the arm (or the GRIP-0002 boss on the tester): origin on the roll axis at the horn
  top (= the floor of the hand's Ø20 x 1 recess), +Z along the roll axis into the hand. Mount -> hand: a pure
  translation by MOUNT[key] (hand frame axes = mount axes at roll 0).

SO-101 wrist (lib/so101, vendor STEPs read-only; found on the STEPs, 2026-12-07, see README):
- LIB-0005 follower (the stock gripper): roll axis = its +Z through (0, -0.22); Ø20 x 1 horn recess from z -0.05 to
  0.95, 4 x Ø3.2 on Ø14 at 45° (model.faces). The hand copies that interface.
- LIB-0006 wrist roll/pitch bracket: pitch axis along its X through (y 0, z 28) (the 2 x 4 horn holes at x ±21.1);
  the roll STS3215 hangs in its lower box, output axis along -Z through (0, 0), case toward +X, case bottom on the
  bracket's 1.5 face, so the horn top is at z -34.9 (placement by fit; an exact interference check still finds
  854 mm3 between the vendor servo's rear top and the box floor ribs: the vendor models disagree by ~1-2 mm, see the
  README). LIB-0006 -> mount at roll 0: (x, y, z) -> (x, -y, -34.9 - z). The bracket then reaches z 2.9 at r 15-27
  and z -0.5 out to r 39 (mount frame).
"""
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import thumbv5 as tm  # noqa: E402

PITCH = tm.PITCH
HW = tm.HW
LANES = {'H2': (('index', 0.0), ('middle', -PITCH)),
         'H3': (('index', 0.0), ('middle', -PITCH), ('ring', -2 * PITCH))}
THUMBS = ('T1', 'T2')

# ---------------------------------------------------------------- palm part (hand frame)
FLOOR_T = 5.0                     # floor plate under the lane bricks
FLOOR_Z1 = v5.ZBOT - 0.1          # drawn 0.1 under the bricks' bottom faces: the clearance check reads the seats
FLOOR_Z0 = FLOOR_Z1 - FLOOR_T
FLOOR_X = (v5.XFB, v5.XB)         # under the manual brick (v5b-style front 4.5 .. back 35.8; the servo brick 13.2 .. 35.8)
PED_R, PED_H = 11.0, 6.0          # horn pedestal under the floor: r 11 stays inside the wrist bracket's free disc (r < 12)
SCREW_D, CBORE_D, CBORE_Z = 3.4, 6.5, 4.0   # 4 x M3 through the pedestal into the horn; counterbore floor at mount z 4
HEAD_D, HEAD_H = 7.0, 2.0         # room for the horn's centre screw head (1.5 above the horn top)
BASE_GAP = 0.1                    # riser drawn 0.1 under the thumb base
RISER_Y1 = 41.5                   # riser out to the thumb base's far edge (y 41.1)


def _grip0002():
    """The horn interface numbers from the tester adapter's own script (GRIP-0002): boss Ø19.6 x 0.9 for a Ø20 x 1
    recess, 4 holes on a Ø14 circle at 45° (bc_half = 7 / sqrt 2)."""
    p = os.path.join(f.ROOT, 'gripper_tester/cad/GRIP-0002_gripper-adapter.json')
    P = {}
    for x in json.load(open(p)):
        if x['command'] == 'parameters.add':
            P[x['params']['name']] = float(re.match(r'[-\d.]+', x['params']['expression']).group())
    return dict(boss_d=P['horn_d'], boss_h=P['horn_h'], bc_half=P['bc_half'], dt_h=P['dt_h'], head_h=P['head_h'],
                dt_len=P['dt_len'], dt_bot=P['dt_bot'], insert_d=P['insert_d'])


G2 = _grip0002()
RECESS_D = 20.0                   # = LIB-0005's recess (r 10.00 measured) and GRIP-0002's comment "20 mm horn recess"
RECESS_H = 1.0                    # boss 0.9 -> 0.1 under the recess floor on the tester; the horn top sits on it on the arm
BC_R = G2['bc_half'] * math.sqrt(2)   # 7.0


def mount_z_hand():
    """Hand z of the mount origin (horn top = recess floor)."""
    return FLOOR_Z0 - PED_H + RECESS_H


# mount (x, y) under the hand: near the centre of mass of the manual hand in xy (gen_v5_hand.py --com prints it)
MOUNT_XY = {'H2': (20.0, -6.0), 'H3': (20.0, -20.0)}


def mount_T(key):
    x, y = MOUNT_XY[key]
    T = np.eye(4)
    T[:3, 3] = (x, y, mount_z_hand())
    return T


def floor_y(key):
    return (LANES[key][-1][1] - HW, HW)


# ---------------------------------------------------------------- SO-101 wrist and the tester
HORN_TOP_L6 = -34.9               # LIB-0006 z of the roll horn top (fit, see the docstring)
PITCH_AXIS_L6 = (28.0,)           # LIB-0006: pitch axis along X through (y 0, z 28)
SERVO_IN_L6 = [[-1, 0, 0, 12.5], [0, 1, 0, 0.0], [0, 0, -1, -16.2]]   # LIB-0009 model frame -> LIB-0006 (roll servo)


def rz(a):
    c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c_, -s_, 0, 0], [s_, c_, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])


L6_TO_MOUNT = np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, HORN_TOP_L6], [0, 0, 0, 1.0]])


def wrist_T(key, roll):
    """LIB-0006 frame -> hand frame with the hand turned by `roll` on the wrist (the bracket turns by -roll)."""
    return mount_T(key) @ rz(-roll) @ L6_TO_MOUNT


def pitch_axis_mount():
    return np.array([0, 0, HORN_TOP_L6 - PITCH_AXIS_L6[0]])      # z -62.9 on the roll axis (the axes cross)


# tester: GRIP-0001 baseplate frame; the adapter sits at (-40, 0, 5) (GRIP-9001 overlay); its head top at plate z 15
ADAPTER_IN_PLATE = (-40.0, 0.0, 5.0)


def plate_to_hand(key):
    """GRIP-0001 plate frame -> hand frame: the hand's bottom face (mount z -1) on the adapter head top (plate z 15)."""
    head_top = ADAPTER_IN_PLATE[2] + G2['dt_h'] + G2['head_h']
    T = np.eye(4)
    T[:3, 3] = (-ADAPTER_IN_PLATE[0], -ADAPTER_IN_PLATE[1], -(head_top + RECESS_H))   # plate -> mount
    return mount_T(key) @ T


# ---------------------------------------------------------------- mass and moment
PETG = 1.27                       # g/cm3
FILL = 0.55                       # my assumption: printed mass / solid mass (3 walls, 15 % gyroid, small parts)
STS3215_TORQUE = dict(stall=19.5, rated=5.0)   # kg.cm at 7.4 V, C001 (Seeed listing; UNVERIFIED: not in base/feetech_sts3215/SOURCE.md)
G = 9.81


def moment(mass_g, com_mount):
    """Largest moment about the wrist pitch axis over all pitch and roll angles: m g x distance from the axis line
    (the axis crosses the roll axis at pitch_axis_mount(); the largest distance over roll is sqrt(dz^2 + r^2))."""
    dz = com_mount[2] - pitch_axis_mount()[2]
    r = math.hypot(com_mount[0], com_mount[1])
    d = math.hypot(dz, r)
    return mass_g / 1000.0 * G * d / 1000.0, d          # N.m, mm


def kgcm(nm):
    return nm / G * 100.0


# ---------------------------------------------------------------- tripod (thumb pad on index + middle pads at once)
def tripod(pose, turn=None, guesses=None):
    """Thumb (s, m, p) and index / middle (s, m, p): both finger distals GAP from the thumb distal, the finger pads'
    normals within the thumb's opposed normal, the two fingers apart (>= GAP) and side by side over the thumb pad.
    Returns the best solution with its errors (the caller judges against the thresholds)."""
    from scipy.optimize import least_squares
    M = tm.M
    sw = M.sway_max(0) - 1.0
    lo = [-sw, tm.MCP_R[0], tm.PIP_R[0], -sw, tm.FMCP_R[0], tm.FPIP_R[0], -sw, tm.FMCP_R[0], tm.FPIP_R[0]]
    hi = [sw, tm.MCP_R[1], tm.PIP_R[1], sw, tm.FMCP_R[1], tm.FPIP_R[1], sw, tm.FMCP_R[1], tm.FPIP_R[1]]

    def frames(u):
        Tt = tm.pose_matrix(pose, turn) @ tm.finger_frames(u[0], u[1], u[2])['distal']
        Ti = tm.lane(0.0) @ tm.finger_frames(u[3], u[4], u[5])['distal']
        Tm = tm.lane(-PITCH) @ tm.finger_frames(u[6], u[7], u[8])['distal']
        return Tt, Ti, Tm

    def res(u):
        Tt, Ti, Tm = frames(u)
        pt, nt = tm.pad(Tt)
        pi, ni = tm.pad(Ti)
        pm, nm = tm.pad(Tm)
        mid = (pi + pm) / 2
        d = pt - mid
        tang = d - np.dot(d, nt) * nt                     # thumb pad under the middle of the two finger pads
        over = [max(0.0, abs(u[k]) - (M.sway_max(u[k + 1]) - 1.0)) for k in (0, 3, 6)]
        apart = max(0.0, tm.GAP - tm.distal_gap(Ti, Tm))
        return np.concatenate([5.0 * tang, [10.0 * (tm.distal_gap(Tt, Ti) - tm.GAP), 10.0 * (tm.distal_gap(Tt, Tm) - tm.GAP)],
                               1.0 * (nt + ni), 1.0 * (nt + nm), [10.0 * apart], 10.0 * np.array(over)])
    best = None
    for g in guesses or [(2.3, 28.5, 0.0, 11.3, 64.8, 0.0, 12.0, 60.9, 0.0),     # found by 40 random starts (seed 1)
                         (0, 40, 20, -10, 60, 20, 10, 70, 20), (-10, 30, 40, -15, 50, 40, 15, 60, 40),
                         (10, 20, 10, -5, 70, 10, 5, 80, 10), (0, 50, 50, -18, 40, 60, 18, 50, 60)]:
        r = least_squares(res, np.clip(np.array(g, float), np.array(lo) + 1e-6, np.array(hi) - 1e-6), bounds=(lo, hi))
        if best is None or r.cost < best.cost:
            best = r
    u = best.x
    Tt, Ti, Tm = frames(u)
    pt, nt = tm.pad(Tt)
    pi, ni = tm.pad(Ti)
    pm, nm = tm.pad(Tm)
    return dict(thumb=tuple(float(v) for v in u[:3]), index=tuple(float(v) for v in u[3:6]), middle=tuple(float(v) for v in u[6:9]),
                gap_i=tm.distal_gap(Tt, Ti), gap_m=tm.distal_gap(Tt, Tm), gap_im=tm.distal_gap(Ti, Tm),
                normal_i=tm.angle(nt, -ni), normal_m=tm.angle(nt, -nm), cost=float(best.cost))


def tripod_ok(t):
    return (abs(t['gap_i'] - tm.GAP) <= tm.DIST_MAX - tm.GAP and abs(t['gap_m'] - tm.GAP) <= tm.DIST_MAX - tm.GAP
            and t['gap_i'] > 0 and t['gap_m'] > 0 and t['gap_im'] > 0 and t['normal_i'] <= tm.NORMAL_MAX and t['normal_m'] <= tm.NORMAL_MAX)


def thumb_low(pose, turn=None):
    """Lowest thumb phalanx point (model boxes) over its pose grid, in the hand frame: the moving thumb vs the wrist."""
    M = tm.M
    low = None
    for s in (-19.0, 0.0, 19.0):
        for m in (0.0, 30.0, 60.0, 89.5):
            for p in (0.0, 45.0, 90.0):
                if abs(s) > M.sway_max(m):
                    continue
                P = tm.thumb_points(pose, s, m, p, turn, module=False)
                k = int(np.argmin(P[:, 2]))
                if low is None or P[k, 2] < low[0]:
                    low = (float(P[k, 2]), tuple(np.round(P[k], 1)), (s, m, p))
    return low


if __name__ == '__main__':
    print('GRIP-0002', G2, 'BC_R', round(BC_R, 4), 'mount z (hand)', mount_z_hand())
    for t in ('T1', 'T2'):
        turn = tm.T2_PINCH['index'] if t == 'T2' else None
        tr = tripod(tm.POSE, turn)
        print(t, 'tripod', {k: (np.round(v, 2).tolist() if isinstance(v, tuple) else round(v, 3)) for k, v in tr.items()}, tripod_ok(tr))
        print(t, 'thumb low', thumb_low(tm.POSE, turn))
