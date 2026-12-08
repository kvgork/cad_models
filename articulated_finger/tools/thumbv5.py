"""Analytic model of the v5 thumb concepts T1 / T2 (concepts/v5_hand).   python3 articulated_finger/tools/thumbv5.py [fit]

The thumb is the v5 finger unchanged (fingerv5.Lane `gen_v5.M`, GRIP-0200 .. 0215 geometry) on a thumb base:
    v5 proximal (45)        = thumb metacarpal
    v5 MCP flexion (fork)   = CMC opposition swing (the metacarpal swings across the palm front toward the fingers)
    v5 sway (frame -> fork) = CMC abduction
    v5 curl (PIP, DIP)      = thumb MCP + IP
T1: the module (frame + finger) on a fixed, angled base. T2: the same pose, plus a turn of the whole module about an
axis parallel to its long axis (local Z) through TURN_AXIS: pronation of the pad toward the fingers.

Frames
  thumb local (L): v5's frame, finger up +Z, its palm side -X, CMC (= v5 MCP centre) at (0, 0, ZM = 60.5).
  palm (P):        the INDEX lane's v5 frame (v5a): index MCP centre at (0, 0, 60.5), palm side -X, fingers up +Z,
                   +Y toward the thumb. Middle lane at y -28 (pitch 28), ring (3-finger hand) at y -56. The palm side
                   face on the thumb side is y = +HW = 13.5 for both the 2- and the 3-finger hand: the thumb pose is
                   given in this frame, so one base fits either palm.
  p_P = C + R Rz(turn) (p_L - CL),  R = Rz(opp) Rx(-tilt) Ry(pitch) R0   (T1)
      R0    base orientation: local +Z (the metacarpal at MCP 0) -> palm -X (forward), local -X (the metacarpal at
            MCP 90) -> palm +Z (up), local Y -> palm -Y. So MCP 90 (on its stop) = thumb OPEN, swung up beside the
            palm; MCP toward 0 = the opposition swing forward and across; the curl lifts the tip toward the fingers
            (pad up). The frame (brick) lies behind/below the CMC, its long axis along -Z_L.
      pitch about palm Y: + raises the opposition direction (local +Z) above horizontal
      tilt  about palm X: + leans the open thumb (local -X) out, away from the palm (+Y_P)
      opp   about palm Z: + turns the opposition direction from forward (-X_P) toward the fingers (-Y_P)
      turn  about local Z through the CMC (T1, fixed); T2 adds turn - POSE['turn'] about local Z through TURN_AXIS
      CL    the CMC in L (0, 0, ZM); C = (x, y, z) its place in P (T1)
  Why this orientation (fit, `fit` / scratch least squares): with the v5 curl the pad of a curled digit faces back
  along its own palm side, so a thumb that opened upward would meet the finger pads face to back; opposing forward
  with the pad up and curling upward meets them face to face.

Pad: the palm face of each distal, PAD = (-8, 0, ZJ[2] + 9.5) in the distal (straight pose), normal -X. A pinch =
thumb pad and finger pad GAP apart along the pad normals; quality = angle between the thumb pad normal and the
reversed finger pad normal.

Human guide (ESTIMATES, not measured, no source read for the numbers): thumb metacarpal ~45, proximal phalanx ~30,
distal ~22 mm (v5: 45 / 25 / 22); CMC ~50 mm below and ~25 mm in front-beside the index MCP; resting thumb abducted
~30-45 deg from the palm plane and pronated ~30-40 deg at full opposition.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v5 as v5  # noqa: E402

M = v5.M
ZM = f.Z_MCP
ZJ = f.ZJ
PITCH = M.pitch                     # 28: v5a lanes
HW = v5.HW                          # 13.5: lane half width; palm side face at y = +HW
CL = np.array([0.0, 0.0, ZM])
PAD = np.array([-8.0, 0.0, ZJ[2] + 9.5])
PAD_N = np.array([-1.0, 0.0, 0.0])
GAP = 0.5                           # pads this far apart in a modelled pinch (the CAD reads it back)
NORMAL_MAX = 30.0                   # my threshold: pad normals within 30 deg of opposed (a pad of PETG, NEEDS PRINT TEST)
DIST_MAX = 1.5                      # my threshold for the CAD pinch: thumb distal to finger distal <= 1.5 mm, no overlap
TURN_AXIS = (0.0, 13.5)             # T2 turn axis (local x, y), parallel to local Z: on the metacarpal's plane, at the
#                                     module's palm-side face (an axis through the metacarpal swung the frame into the palm)
TURN_RANGE = (-37.5, -30.0)         # T2 turn stops (deg, absolute; T1 is fixed at POSE['turn']). Past these the open or
#                                     curled thumb meets the index finger (scan in THUMB.md): this pose leaves T2 little room
T2_PINCH = {'index': -37.5, 'middle': -37.5}   # T2: turn used for each pinch (best normals inside TURN_RANGE)
# ranges of the thumb joints used by the model: the v5 stops less the verifier margins
MCP_R = (0.0, v5.MCP_STOP[1] - 0.5)
PIP_R = (0.0, 90.0)
FMCP_R, FPIP_R = (0.0, 89.5), (0.0, 90.0)

# ---- the pose (fit by `fit()`, then rounded; the generator and verifier import these)
POSE = dict(x=-27.58, y=21.94, z=31.44, opp=34.0, tilt=31.0, pitch=13.0, turn=-35.0)
# pinch poses found with the pose (seeds for pinch()): thumb (sway, MCP, PIP), finger (MCP, PIP)
PINCH_SEED = {'index': ((-4.0, 34.0, 0.0), (60.0, 0.0)), 'middle': ((15.0, 10.0, 0.0), (80.0, 0.0)),
              'index_T2': ((-9.0, 20.0, 89.0), (59.0, 89.0))}


def rx(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def hom(R, t):
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R, t
    return T


def about(R, p):
    """Rotation R about point p as a 4x4."""
    p = np.asarray(p, float)
    return hom(R, p - R @ p)


# base orientation: thumb local +Z (the metacarpal at MCP 0 = the opposed pose) along palm -X (forward), local -X
# (where the metacarpal points at MCP 90 = the open pose) along palm +Z (up), local Y along palm -Y
R0 = np.array([[0.0, 0.0, -1.0], [0.0, -1.0, 0.0], [-1.0, 0.0, 0.0]])


def pose_rot(pose):
    return rz(pose['opp']) @ rx(-pose['tilt']) @ ry(pose['pitch']) @ R0


def pose_matrix(pose, turn=None):
    """4x4 thumb local -> palm. T1: the CMC to (x, y, z), turned by R Rz(turn) about it. T2 (turn given): then turned
    by turn - pose['turn'] about the local axis through TURN_AXIS parallel to local Z (the module's long axis)."""
    C = np.array([pose['x'], pose['y'], pose['z']])
    Tb = hom(pose_rot(pose) @ rz(pose['turn']), C) @ hom(np.eye(3), -CL)
    if turn is None:
        return Tb
    return Tb @ about(rz(turn - pose['turn']), (TURN_AXIS[0], TURN_AXIS[1], 0.0))


def turn_axis(pose):
    """T2 turn axis in the palm frame: (point, unit direction)."""
    T = pose_matrix(pose)
    return (T @ np.array([TURN_AXIS[0], TURN_AXIS[1], ZM, 1.0]))[:3], T[:3, :3] @ np.array([0, 0, 1.0])


def finger_frames(sway, mcp, pip, dip=None):
    """4x4 per link in the lane's own frame (v5 conventions: sway = Rx(-s) about the MCP centre, flexion = Ry(-a))."""
    dip = m5.dip_of_pip(pip) if dip is None else dip
    Ts = about(rx(-sway), CL)
    Tm = Ts @ about(ry(-mcp), CL)
    Tp = Tm @ about(ry(-pip), (0, 0, ZJ[1]))
    Td = Tp @ about(ry(-dip), (0, 0, ZJ[2]))
    return dict(fork=Ts, proximal=Tm, middle=Tp, distal=Td)


def lane(dy):
    return hom(np.eye(3), (0.0, dy, 0.0))


def pad(T):
    return (T @ np.append(PAD, 1))[:3], T[:3, :3] @ PAD_N


def thumb_pad(pose, s, m, p, turn=None):
    return pad(pose_matrix(pose, turn) @ finger_frames(s, m, p)['distal'])


def finger_pad(dy, m, p, s=0.0):
    return pad(lane(dy) @ finger_frames(s, m, p)['distal'])


def angle(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b) / np.linalg.norm(a) / np.linalg.norm(b))))))


# ---------------------------------------------------------------- pinch
def _distal_pts(h=1.5):
    """Points on a distal's outside (straight pose): the 16 x 18 block up to the tip round, the R8 round."""
    zr = ZJ[3] - f.R
    pts = []
    for z in np.arange(ZJ[2] + 2.0, zr + 1e-6, h):
        pts += [(x, y, z) for x in (-f.R, f.R) for y in np.arange(-9.0, 9.01, h)]
        pts += [(x, y, z) for y in (-9.0, 9.0) for x in np.arange(-f.R, f.R + 1e-6, h)]
    for a in np.arange(0.0, 180.01, 7.5):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts += [(f.R * ca, y, zr + f.R * sa) for y in np.arange(-9.0, 9.01, h)]
    return np.array(pts)


DPTS = _distal_pts()


def distal_sdf(q):
    """Signed distance of points q (in a distal's straight-pose frame) to that distal (block + R8 tip round, sides at
    y +-9); the knuckle end is not modelled (pinch contact is near the tip)."""
    zr = ZJ[3] - f.R
    dy = np.abs(q[:, 1]) - 9.0
    lo = q[:, 2] <= zr
    dxz = np.where(lo, np.maximum(np.abs(q[:, 0]) - f.R, ZJ[2] - q[:, 2]), np.hypot(q[:, 0], q[:, 2] - zr) - f.R)
    out = np.maximum(dxz, dy)
    both = (dxz > 0) & (dy > 0)
    return np.where(both, np.hypot(dxz, dy), out)


def distal_gap(Ta, Tb):
    """Smallest signed distance between two distals placed by Ta, Tb (sampled both ways)."""
    def one(T1, T2):
        P = (np.linalg.inv(T2) @ T1 @ np.c_[DPTS, np.ones(len(DPTS))].T).T[:, :3]
        return float(distal_sdf(P).min())
    return min(one(Ta, Tb), one(Tb, Ta))


def pinch(pose, dy, turn=None, guesses=None, fsway=0.0):
    """Thumb (sway, mcp, pip) + finger (mcp, pip) with the pads GAP apart along the normals and the normals as nearly
    opposed as the ranges allow. Returns dict or None."""
    from scipy.optimize import least_squares
    lo = [-M.sway_max(0) + 1.0, MCP_R[0], PIP_R[0], FMCP_R[0], FPIP_R[0]]
    hi = [M.sway_max(0) - 1.0, MCP_R[1], PIP_R[1], FMCP_R[1], FPIP_R[1]]

    def res(u):
        Tt = pose_matrix(pose, turn) @ finger_frames(u[0], u[1], u[2])['distal']
        Tf = lane(dy) @ finger_frames(fsway, u[3], u[4])['distal']
        pt, nt = pad(Tt)
        pf, nf = pad(Tf)
        d = pt - pf
        tang = d - np.dot(d, nf) * nf                     # the pads centred on each other ...
        sm = M.sway_max(u[1]) - 1.0
        over = max(0.0, abs(u[0]) - sm)
        # ... and the distals GAP apart where they are nearest (not only at the pad centres: the pads are tilted)
        return np.concatenate([10.0 * tang, [10.0 * (distal_gap(Tt, Tf) - GAP)], 1.0 * (nt + nf), [10.0 * over]])
    best = None
    for g in guesses or [(0, 40, 40, 40, 40), (-10, 60, 30, 50, 60), (10, 30, 60, 30, 70), (0, 70, 20, 60, 30), (-15, 50, 60, 70, 50)]:
        r = least_squares(res, np.clip(np.array(g, float), np.array(lo) + 1e-6, np.array(hi) - 1e-6), bounds=(lo, hi))
        if best is None or r.cost < best.cost:
            best = r
    u = best.x
    pt, nt = thumb_pad(pose, u[0], u[1], u[2], turn)
    pf, nf = finger_pad(dy, u[3], u[4], fsway)
    d = pt - pf
    gap = distal_gap(pose_matrix(pose, turn) @ finger_frames(u[0], u[1], u[2])['distal'], lane(dy) @ finger_frames(fsway, u[3], u[4])['distal'])
    return dict(thumb=tuple(float(v) for v in u[:3]), finger=(fsway, float(u[3]), float(u[4])),
                pos_err=float(max(np.linalg.norm(d - np.dot(d, nf) * nf), abs(gap - GAP))), gap=gap, offset=float(np.linalg.norm(d - np.dot(d, nf) * nf)),
                normal=angle(nt, -nf), pt=pt, pf=pf)


# ---------------------------------------------------------------- massing for the fit (boxes, sampled on their faces)
def _box_pts(x, y, z, h=2.5):
    pts = []
    xs, ys, zs = (np.linspace(a, b, max(2, int((b - a) / h) + 1)) for a, b in (x, y, z))
    for X in (x[0], x[1]):
        pts += [(X, Y, Z) for Y in ys for Z in zs]
    for Y in (y[0], y[1]):
        pts += [(X, Y, Z) for X in xs for Z in zs]
    for Z in (z[0], z[1]):
        pts += [(X, Y, Z) for X in xs for Y in ys]
    return np.array(pts)


SEG = dict(proximal=((-8, 8), (-9, 9), (ZM - 8, ZJ[1])), middle=((-8, 8), (-9, 9), (ZJ[1], ZJ[2])),
           distal=((-8, 8), (-9, 9), (ZJ[2], ZJ[3])))
FORK = ((-8, 21.4), (-11, 11), (ZM - 7.2, ZM + 3.2))
MODULE = [((v5.XFB, v5.XB), (-HW, HW), (v5.ZBOT, v5.ZTOP)),                 # thumb frame (v5b-style, lane width)
          ((-8.0, v5.XFB), (-HW, HW), (ZM - 66.0, ZM - 12.0)),              # horn arms / rods in front of it (swept)
          ((v5.c5.L_TOWER[0], v5.c5.L_CAP[1]), (-6.5, 6.5), (v5.ZTOP, ZM + 6.5)),  # sway tower + cap
          ((v5.XB, v5.XB + 9.0), (-HW, HW), (ZM - 62.0, ZM - 15.0))]        # knobs
LANE = [((-9.0, v5.XB), (-HW, HW), (v5.DT_Z0, ZM - 7.0)),                   # v5a lane below the knuckle (horns swept)
        ((v5.c5.L_TOWER[0], v5.c5.L_CAP[1]), (-6.5, 6.5), (v5.ZTOP, ZM + 6.5)), FORK]
_P = {k: _box_pts(*b) for k, b in SEG.items()}
_PM = np.vstack([_box_pts(*b) for b in MODULE + [FORK]])


def _inside(pts, T, box, m):
    """Points (palm) inside the box (in frame T) grown by m."""
    q = (np.linalg.inv(T) @ np.c_[pts, np.ones(len(pts))].T).T[:, :3]
    ok = np.ones(len(q), bool)
    for k, (a, b) in enumerate(box):
        ok &= (q[:, k] > a - m) & (q[:, k] < b + m)
    return int(ok.sum())


def _xf(T, P):
    return (T @ np.c_[P, np.ones(len(P))].T).T[:, 3 - 3:3]


def palm_boxes(n_fingers=2, fposes=None):
    """[(T, box)] of the reference palm: lanes 0, -28 (, -56) with their fingers at fposes [(s, m, p)]."""
    out = []
    for i in range(n_fingers):
        L_ = lane(-PITCH * i)
        out += [(L_, b) for b in LANE]
        fr = finger_frames(*(fposes[i] if fposes else (0, 0, 0)))
        out += [(L_ @ fr[k], SEG[k]) for k in SEG]
    return out


def thumb_points(pose, s, m, p, turn=None, module=True, segs=('proximal', 'middle', 'distal')):
    T = pose_matrix(pose, turn)
    fr = finger_frames(s, m, p)
    P = [_xf(T @ fr[k], _P[k]) for k in segs]
    if module:
        P.append(_xf(T, _PM))
    return np.vstack(P)


def depth(pts, boxes, m=1.5):
    """Root sum square of how deep the points sit in the boxes (grown by m): a smooth-ish collision measure."""
    tot = 0.0
    P1 = np.c_[pts, np.ones(len(pts))].T
    for T, box in boxes:
        q = (np.linalg.inv(T) @ P1)[:3].T
        d = np.full(len(q), np.inf)
        for k, (a, b) in enumerate(box):
            d = np.minimum(d, np.minimum(q[:, k] - (a - m), (b + m) - q[:, k]))
        tot += float((np.clip(d, 0, None) ** 2).sum())
    return math.sqrt(tot)


def hits(pts, boxes, m=1.5):
    return sum(_inside(pts, T, b, m) for T, b in boxes)


# ---------------------------------------------------------------- open pose, fit, report
OPEN = (0.0, v5.MCP_STOP[1] - 0.5, 0.0)       # thumb open: straight, swung up beside the palm (MCP stop 90)


def open_check(pose, turn=None):
    """Thumb open: clear of the straight palm, and the fingers can curl fully past it (MCP 0..90 x PIP 0..90 grid)."""
    tp = thumb_points(pose, *OPEN, turn=turn)
    worst = 0
    for fm in (0, 30, 60, 89.5):
        for fp in (0, 45, 90):
            worst = max(worst, hits(tp, palm_boxes(2, [(0, fm, fp)] * 2), 1.0))
    return worst


def cost(pose, turns=None):
    pen, out = 0.0, {}
    for nm, dy in (('index', 0.0), ('middle', -PITCH)):
        r = pinch(pose, dy, turn=turns[nm] if turns else None)
        out[nm] = r
        pen += 10 * r['pos_err'] + max(0.0, r['normal'] - 15.0)
        # thumb (segments + module) vs palm at the pinch, the touching distals left out
        fp = [(0, 0, 0), (0, 0, 0)]
        fp[0 if dy == 0 else 1] = r['finger']
        tp = thumb_points(pose, *r['thumb'], turn=turns[nm] if turns else None, segs=('proximal', 'middle'))
        h = hits(tp, palm_boxes(2, fp), 1.0)
        out[nm + '_hits'] = h
        pen += 0.2 * h
    oc = open_check(pose)
    out['open_hits'] = oc
    pen += 0.2 * oc
    zb = min(_xf(pose_matrix(pose), _PM)[:, 2])
    out['module_bottom_z'] = zb
    pen += 0.2 * max(0.0, -45.0 - zb)            # my limit: the module ends above z -45 (the wrist mount below)
    return pen, out


def fit(seeds=None):
    """Nelder-Mead on cost() from a few seeds (explicit simplex: steps 5 mm / 10 deg)."""
    from scipy.optimize import minimize
    keys = ('x', 'y', 'z', 'opp', 'tilt', 'pitch', 'turn')
    step = np.array([5.0, 5.0, 5.0, 10.0, 10.0, 10.0, 10.0])
    best = None
    for p0 in seeds or [dict(x=-15, y=30, z=z, opp=o, tilt=t, lean=0, turn=tu)
                        for z in (25, 40) for o in (35, 55) for t in (0, 15) for tu in (0, 20)]:
        v0 = np.array([p0[k] for k in keys], float)
        simplex = np.vstack([v0] + [v0 + np.eye(7)[i] * step[i] for i in range(7)])
        r = minimize(lambda v: cost(dict(zip(keys, v)))[0], v0, method='Nelder-Mead',
                     options=dict(maxiter=220, xatol=0.3, fatol=0.02, initial_simplex=simplex))
        cand = dict(zip(keys, (round(float(v), 1) for v in r.x)))
        if best is None or r.fun < best[0]:
            best = (r.fun, cand)
        print(p0, '->', round(r.fun, 3), cand, flush=True)
    return best


def seeded(pose, name, turn=None):
    """pinch() for 'index' / 'middle' from the stored seeds (T2: also the curled seed)."""
    dy = 0.0 if name == 'index' else -PITCH
    g = [PINCH_SEED[name][0] + PINCH_SEED[name][1]]
    if turn is not None and name == 'index':
        g.append(PINCH_SEED['index_T2'][0] + PINCH_SEED['index_T2'][1])
    return pinch(pose, dy, turn=turn, guesses=g + [(0, 30, 30, 45, 30)])


def pinch_poses(pose=POSE):
    """The pinch poses the generator and verifier use: {(concept, finger): (turn or None, thumb (s, m, p), finger (m, p),
    model normal angle)}."""
    out = {}
    for nm in ('index', 'middle'):
        for key, turn in (('T1', None), ('T2', T2_PINCH[nm])):
            r = seeded(pose, nm, turn)
            assert r['pos_err'] < 0.1 and r['normal'] <= NORMAL_MAX, (key, nm, r)
            out[(key, nm)] = (turn, tuple(round(v, 2) for v in r['thumb']), tuple(round(v, 2) for v in r['finger'][1:]),
                              round(r['normal'], 1))
    return out


def report(pose=POSE):
    T = pose_matrix(pose)
    rows = {'pose (CMC in the index lane frame, angles deg)': pose,
            'CMC to the palm side face (y = 13.5) / in front of the palm face (x = -9)': (round(pose['y'] - HW, 1), round(-9.0 - pose['x'], 1)),
            'module lowest z': round(float(min(_xf(T, _PM)[:, 2])), 1),
            'open pose: fingers curled past the open thumb, points in boxes (margin 1)': open_check(pose)}
    for (key, nm), (turn, th, fg, n) in pinch_poses(pose).items():
        rows[f'{key} pinch {nm}' + (f' (turn {turn})' if turn is not None else '')] = dict(thumb_sway_mcp_pip=th, finger_mcp_pip=fg, normal_deg=n)
    for tu in (TURN_RANGE[0], pose['turn'], TURN_RANGE[1]):
        rows[f'T2 turn {tu}: module points in the palm boxes (margin 1, horn sweep massing)'] = hits(thumb_points(pose, *OPEN, turn=tu, segs=()), palm_boxes(2), 1.0)
    return rows


if __name__ == '__main__':
    if sys.argv[1:] == ['fit']:
        print(fit())
    else:
        for k, v in report().items():
            print(f'{k}: {v}')
