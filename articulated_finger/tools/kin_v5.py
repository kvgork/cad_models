"""Rigid-body kinematics of the v5 kits from the analytic model, for the dense collision scan (scan_v5.py).

    import kin_v5 as kin; kin.init('b'); G = kin.groups(sway, mcp, k, play={'ax2': -0.5})

Pose = (sway, MCP, crank k): the finger joints; the three inputs follow from the model's inverse (gen_v5.model(key)).
Every body of the .sc belongs to a moving group; group transform = 4x4 world matrix relative to the built (straight)
pose. play: {'axI': dx} slides input I's shaft (and lever, K pin) along X; its rod follows the K pin.
{'spinI': deg} spins rod I about its line, {'fxI': dx} / {'floatI': d} float it on its pins.
Checked against SolidCraft bounding boxes at driven poses by scan_v5.py (stage validate).
Ported from the v5b collision analysis (2026-12-11, .agent-state/20261211-v5b-collision-scan/kin.py).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402
import gen_v5 as v5  # noqa: E402

ZM = f.Z_MCP
O = np.array([0.0, 0.0, ZM])
M = None


def T(R=None, t=None):
    m = np.eye(4)
    if R is not None:
        m[:3, :3] = R
    if t is not None:
        m[:3, 3] = t
    return m


def about(R, p):
    """Rotation R about point p (world)."""
    p = np.asarray(p, float)
    return T(R, p - R @ p)


def Rf(deg):  # flexion about -Y: CCW in (x, z)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def Rs(deg):  # sway about -X: +Z toward +Y
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


def Raxis(a, deg):
    a = np.asarray(a, float) / np.linalg.norm(a)
    th = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K


def Rmin(a0, a):
    a0, a = a0 / np.linalg.norm(a0), a / np.linalg.norm(a)
    v = np.cross(a0, a)
    s, c = np.linalg.norm(v), float(a0 @ a)
    if s < 1e-12:
        return np.eye(3)
    return Raxis(v, math.degrees(math.atan2(s, c)))


def xp(T_, p):
    return (T_ @ np.append(np.asarray(p, float), 1.0))[:3]


def init(key):
    """Model and built-pose points of kit `key` (v5b X2: knuckle horn pins 1.0 toward the palm, rod lengths kept)."""
    global M, PIP_C, DIP_C, QW, P1, D1, B0, E0, M10, AX, K0, LUG0
    M = v5.model(key)
    PIP_C = np.array([0.0, 0.0, f.ZJ[1]])
    DIP_C = np.array([0.0, 0.0, f.ZJ[2]])
    QW = np.array([M.Q[0], 0.0, ZM + M.Q[1]])
    P1 = np.array([v5.g.P1[0], 0.0, v5.g.P1[1]])
    D1 = np.array([v5.g.D1[0], 0.0, v5.g.D1[1]])
    B0 = np.array([M.b_pt(0)[0], 0.0, ZM + M.b_pt(0)[1]])
    E0 = np.array([M.e_pt(0)[0], 0.0, ZM + M.e_pt(0)[1]])
    M10 = np.array([M.m_pt(0)[0], 0.0, ZM + M.m_pt(0)[1]])
    AX = [np.array([0.0, s['y'], ZM + s['z']]) for s in M.S]          # drive axes (along X)
    K0 = [np.array(v5.wp(M.horn_pin(i, 0.0))) for i in range(3)]
    LUG0 = [np.array(v5.wp(M.lug(i))) for i in range(2)]


def planar_angle(v):
    return math.degrees(math.atan2(v[2], v[0]))      # CCW in (x, z) = Rf sense


def groups(sway, mcp, k, play=None, horns=None):
    play = play or {}
    pip = M.pip_of_k(k)
    dip = m5.dip_of_pip(pip)
    G = {'frame': np.eye(4)}
    G['fork'] = about(Rs(sway), O)
    G['prox'] = G['fork'] @ about(Rf(mcp), O)
    Lc = about(Rf(k), QW)
    G['crank'] = G['prox'] @ Lc
    Lm = about(Rf(pip), PIP_C)
    G['middle'] = G['prox'] @ Lm
    Ld = Lm @ about(Rf(dip), DIP_C)
    G['distal'] = G['prox'] @ Ld
    d1 = xp(Ld, D1)                                                         # in proximal frame
    G['link2'] = G['prox'] @ about(Rf(planar_angle(d1 - P1) - planar_angle(D1 - P1)), P1)
    b, m1 = xp(Lc, B0), xp(Lm, M10)
    G['ldors'] = G['prox'] @ T(t=b - B0) @ about(Rf(planar_angle(m1 - b) - planar_angle(M10 - B0)), B0)
    h = horns if horns is not None else M.horns(sway, mcp, k)
    for i in range(3):
        G[f'drive{i}'] = T(t=[play.get(f'ax{i}', 0.0), 0, 0]) @ about(Rs(h[i]), AX[i])
    tgt = [xp(G['prox'], LUG0[0]), xp(G['prox'], LUG0[1]), xp(G['crank'], E0)]
    tgt0 = [LUG0[0], LUG0[1], E0]
    for i in range(3):
        kn = xp(G[f'drive{i}'], K0[i])
        a0, a = tgt0[i] - K0[i], tgt[i] - kn
        Rm = Rmin(a0, a)
        v = Rm @ np.array([0.0, 1.0, 0.0])
        an = a / np.linalg.norm(a)
        # spin th about a so that the rod's Y stays square to X (nospin); root nearest 0
        best = None
        for th0 in np.linspace(-60, 60, 25):
            th = th0
            for _ in range(30):
                fv = (Raxis(an, th) @ v)[0]
                dfv = ((Raxis(an, th + 1e-4) @ v)[0] - fv) / 1e-4
                if abs(dfv) < 1e-12:
                    break
                th -= fv / dfv
            if abs((Raxis(an, th) @ v)[0]) < 1e-9 and (best is None or abs(th) < abs(best)):
                best = th
        th = best + play.get(f'spin{i}', 0.0)
        R = Raxis(an, th) @ Rm
        G[f'rod{i}'] = T(t=kn) @ T(R) @ T(t=-K0[i])
        # rod float along its finger pin (Y for lugs / E): shift along the rod's own local Y
        if play.get(f'fx{i}'):
            G[f'rod{i}'] = T(t=[play[f'fx{i}'], 0, 0]) @ G[f'rod{i}']
        if play.get(f'float{i}'):
            G[f'rod{i}'] = T(t=R @ np.array([0, play[f'float{i}'], 0])) @ G[f'rod{i}']
    G['_pip'], G['_dip'], G['_horns'] = pip, dip, h
    return G


GROUP_OF = {  # body suffix after PN_name_ -> group (keys: PN, instance)
    'GRIP-0220': 'frame', 'GRIP-0216': 'frame', 'GRIP-0203': 'fork', 'GRIP-0204': 'fork', 'GRIP-0200': 'prox',
    'GRIP-0225': 'prox', 'GRIP-0213': 'prox', 'GRIP-0226': 'prox', 'GRIP-0171': 'prox',
    'GRIP-0205': 'crank', 'GRIP-0206': 'crank', 'GRIP-0212': 'crank', 'GRIP-0201': 'middle', 'GRIP-0202': 'distal',
    'GRIP-0165': 'link2', 'GRIP-0207': 'ldors', 'GRIP-0208': 'rod0', 'GRIP-0209': 'rod1', 'GRIP-0210': 'rod2',
    'GRIP-0221': 'drive0', 'GRIP-0222': 'drive1', 'GRIP-0223': 'drive2', 'GRIP-0236': 'drive2',
    'GRIP-0237': 'prox', 'GRIP-0238': 'prox',
    'GRIP-0217': 'drive0', 'GRIP-0218': 'drive1', 'GRIP-0219': 'drive2',
}


def group_of(body):
    pn, inst = body.split('_')[0], body.rsplit('_', 1)[1]
    if pn in GROUP_OF:
        return GROUP_OF[pn]
    if pn == 'GRIP-0169':
        return 'middle' if inst.startswith('PIP') else 'distal'
    if pn == 'GRIP-0170':
        return 'middle' if inst == 'M1' else 'distal'
    if pn in ('GRIP-0215', 'GRIP-0224'):
        return f'drive{inst[1]}'
    if body.startswith('SJ-'):
        return 'frame'
    raise KeyError(body)
