"""Feasibility for concepts/v5_pads_slim (user 2026-12-13: phalanges 16 -> 12 mm deep in X): can v5's DIP coupling
(one rigid link P1 on the proximal -> D1 on the distal, v3's fingerlinks3) fit a thinner finger with D3.1 pins and
1.35 walls? Planar model, closed-form DIP(PIP); validated on v5's own P1 / D1 at 8 / 8 (DIP equal to
fingerv5.dip_of_pip to 0.1 deg, link inside).

Grid over P1 (above the PIP in the parent's cheeks with an arc slot through the middle's tongue, as v3 / v5, or on
the proximal body below the PIP) and D1 (distal tongue or body). Each pivot hole: 1.35 to the outline, >= 4.75 from
the joint's stub hole; arc slot web to the stub hole WEB (v5 accepted 1.2). Coupling error = max |DIP - v5 DIP| over
PIP -3 .. 93.5; the link (bar half width BAR, bosses 3.05) must stay 0.3 inside the union of the phalanx outlines.

    python3 articulated_finger/tools/depth_v5_slim.py p b [bar_half step web round_R pin_hole_r]
        p, b      palm / back extent of the phalanges from the joint axes (v5: 8 8)
        round_R   knuckle round radius, clipped at the palm face (default b)
Results 2026-12-13 (no commit): see the v5_pads_slim feasibility report.
"""
import math, sys
import numpy as np
sys.path.insert(0, '/mnt/data/workspaces/cad_models/articulated_finger/tools')
import fingerv5 as m5
p, b = float(sys.argv[1]), float(sys.argv[2])
BAR = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
STEP = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
WEB = float(sys.argv[5]) if len(sys.argv) > 5 else 1.35
W = 1.35; HP, HT = (1.6, 1.7) if len(sys.argv) < 8 else (float(sys.argv[7]), float(sys.argv[7]))   # press / turn hole radii
BOSS = HT + W                    # 3.05 link boss
MARG = 0.3
SLOT_H = HT + 0.1
LM, LD = 25.0, 22.0
RT = float(sys.argv[6]) if len(sys.argv) > 6 else b   # knuckle round radius (clipped at the palm face)
PIPS = np.arange(-3.0, 93.51, 0.5)
REF = np.array([m5.dip_of_pip(min(max(x, -2.9), 95.9)) for x in PIPS])
def rot(x, z, a):
    c, s = np.cos(a), np.sin(a); return x * c - z * s, x * s + z * c
def in_tongue_body(x, z, m):
    """depth inside (positive) of child region: disc RT about axis U body z>=0, x in [-p, b]; m margin"""
    body = np.minimum(np.minimum(x + p, b - x), np.where(z >= 0, 1e9, -z * 0 - 1e9))
    body = np.where(z >= 0, np.minimum(x + p, b - x), -1e9)
    disc = np.minimum(RT - np.hypot(x, z), x + p)
    return np.maximum(body, disc) - m
def dip_curve(P, D):
    a = np.radians(PIPS)
    px, pz = rot(P[0], P[1], -a)                 # P1 in the middle frame (origin PIP)
    dx, dz = px - 0.0, pz - LM                   # from DIP
    d = np.hypot(dx, dz)
    rD = math.hypot(*D)
    l = math.hypot(P[0] - D[0], P[1] - (LM + D[1]))
    cosg = (rD ** 2 + d ** 2 - l ** 2) / (2 * rD * d)
    if np.any(np.abs(cosg) > 1): return None
    g = np.arccos(cosg)
    base = np.arctan2(dz, dx)
    a0 = math.atan2(D[1], D[0])
    out = None
    for s in (1, -1):
        ang = base + s * g
        dip = np.degrees(np.unwrap(ang - a0 + 0 * ang))
        dip = (dip + 180) % 360 - 180
        i0 = np.argmin(np.abs(PIPS))
        if abs(dip[i0]) < 1e-6:
            out = dip
    return out
def link_ok(P, D, dip):
    """worst distance outside (bar + bosses) of the union outline, over the stroke; middle frame."""
    a = np.radians(PIPS); worst = 0.0
    px, pz = rot(P[0], P[1], -a)
    dxw, dzw = rot(D[0], D[1], np.radians(dip)); dzw = dzw + LM
    for u in np.linspace(0, 1, 15):
        cx, cz = px + u * (dxw - px), pz + u * (dzw - pz)
        tx, tz = dxw - px, dzw - pz; tl = np.hypot(tx, tz); nx, nz = -tz / tl, tx / tl
        hw = BOSS if u in (0.0, 1.0) else BAR
        for s in (-1, 0, 1):
            x, z = cx + s * hw * nx, cz + s * hw * nz
            # middle: body z in [0, LM], x in [-p, b] + discs RT at both joints
            mid = np.maximum(np.minimum.reduce([x + p, b - x, z + 0 * x + 1e9 * 0, LM - z]) * (z >= 0) * (z <= LM) - 1e9 * ((z < 0) | (z > LM)),
                             np.minimum(np.maximum(RT - np.hypot(x, z), RT - np.hypot(x, z - LM)), x + p))
            # proximal (in the middle frame: rotate by +pip about PIP): body z<=0
            qx, qz = rot(x, z, a)
            prox = np.where(qz <= 0, np.minimum(qx + p, b - qx), -1e9)
            # distal (frame at DIP, rotated by dip)
            rx, rz = rot(x, z - LM, -np.radians(dip))
            dist_ = np.where(rz >= 0, np.minimum.reduce([rx + p, b - rx, (LD - RT) - rz + RT]), -1e9)
            ins = np.maximum.reduce([mid, prox, dist_]) - MARG
            worst = max(worst, float(np.max(-ins)))
    return worst
res = []
for mode in ('above', 'below'):
    for xp in np.arange(-p + HT + W, b - HT - W + 1e-9, STEP):
        for zp in np.arange(-12, 12.01, STEP):
            r = math.hypot(xp, zp)
            if r < HP + W + HT: continue
            if mode == 'above':
                if zp <= 0: continue
                # arc slot in the middle tongue over the stroke (+3 deg margins): every slot point inside the child region by W
                ok = True
                for pip in np.arange(-5.5, 96.31, 2.0):
                    x, z = rot(xp, zp, -math.radians(pip))
                    for ex in (-SLOT_H, SLOT_H):
                        rr = r + ex
                        if in_tongue_body(np.array(x * rr / r), np.array(z * rr / r), W) < 0: ok = False
                    if r - SLOT_H < HP + WEB: ok = False
                if not ok: continue
            else:
                if zp >= 0: continue
                # below the PIP the P1 pin crosses the middle's tongue layers: either it lies outside the tongue's
                # turning disc (pin clear of R_T + 0.15) or the tongue gets an arc slot (same wall check as 'above')
                if r - HT < RT + 0.15:
                    ok = True
                    for pip in np.arange(-5.5, 96.31, 2.0):
                        x, z = rot(xp, zp, -math.radians(pip))
                        for ex in (-SLOT_H, SLOT_H):
                            rr = r + ex
                            if in_tongue_body(np.array(x * rr / r), np.array(z * rr / r), W) < 0: ok = False
                        if r - SLOT_H < HP + WEB: ok = False
                    if not ok: continue
            for xd in np.arange(-p + HP + W, b - HP - W + 1e-9, STEP):
                for zd in np.arange(-6, 12.01, STEP):
                    if math.hypot(xd, zd) < HP + W + HT: continue
                    if in_tongue_body(np.array(xd), np.array(zd), HP + W) < 0: continue
                    dip = dip_curve((xp, zp), (xd, zd))
                    if dip is None: continue
                    if np.any(np.abs(np.diff(dip)) > 3): continue
                    err = float(np.max(np.abs(dip - REF)))
                    if err > 8: continue
                    res.append((err, mode, round(xp, 2), round(zp, 2), round(xd, 2), round(zd, 2)))
res.sort()
print(f'p {p} b {b}: {len(res)} layouts with coupling error <= 8 deg (before the link-in-outline check)')
shown = 0
for r in res[:400]:
    dip = dip_curve((r[2], r[3]), (r[4], r[5]))
    out = link_ok((r[2], r[3]), (r[4], r[5]), dip)
    if out <= 0.05:
        print('OK', r, 'link outside', round(out, 2), 'DIP at 92.8:', round(float(np.interp(92.8, PIPS, dip)), 1))
        shown += 1
        if shown >= 5: break
if not shown:
    print('none of the best 400 keep the link inside; best by coupling:', res[:3])
    if res:
        r = res[0]; print('  its link outside by', round(link_ok((r[2], r[3]), (r[4], r[5]), dip_curve((r[2], r[3]), (r[4], r[5]))), 2))
