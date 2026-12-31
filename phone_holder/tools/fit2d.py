"""2D section checks for phone_holder v1 (exact on the generator's polygons and Apple's edge section).

The jaws are prisms along y and the phone's long sides are straight, so a section x-z is exact for the side fits.
- gaps(): lip underside / wall to the phone section (normal gap) and the lip overlap
- insertion(): the phone rotated in about its left edge (left edge under the rigid lip first, right edge pressed down):
  for each tilt the pose that clears the left jaw and the plate with the least snap-rail spread; returns the largest
  spread needed (the rail must spring this far)
- spring(): the snap rail as a U spring (rib - foot - wall, Castigliano, bending only) -> force per mm and strain for a
  given lip spread; plus the conservative wall-only cantilever check of tools/checks.py
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)
import checks  # noqa: E402
import materials  # noqa: E402
import se2 as P  # noqa: E402
import gen_v1 as G  # noqa: E402


def phone_section(n=40):
    """closed phone section (x, z) in the phone frame, CCW, both edges from Apple's detail E"""
    up = P.section(n)                                   # (u, h) mid-plane -> flat
    right = [(P.W / 2 - u, P.H_HALF - h) for u, h in up[::-1]][:-1] + [(P.W / 2 - u, P.H_HALF + h) for u, h in up]
    left = [(-x, z) for x, z in right[::-1]]
    return np.array(right + left)


def inside(poly, pts):
    """even-odd point in polygon, vectorised"""
    x, y = pts[:, 0][:, None], pts[:, 1][:, None]
    x0, y0 = poly[:, 0][None, :], poly[:, 1][None, :]
    x1, y1 = np.roll(poly[:, 0], -1)[None, :], np.roll(poly[:, 1], -1)[None, :]
    c = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / np.where(y1 != y0, y1 - y0, 1e-12) + x0)
    return c.sum(1) % 2 == 1


def densify(poly, step=0.03):
    out = []
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        k = max(1, int(np.hypot(*(b - a)) / step))
        out += [a + (b - a) * i / k for i in range(k)]
    return np.array(out)


def seg_dist(poly, pts):
    """distance from each point to the polygon boundary"""
    a = poly
    b = np.roll(poly, -1, axis=0)
    ab = b - a
    t = np.clip(((pts[:, None, :] - a[None]) * ab[None]).sum(2) / (ab * ab).sum(1)[None], 0, 1)
    proj = a[None] + t[..., None] * ab[None]
    return np.sqrt(((pts[:, None, :] - proj) ** 2).sum(2)).min(1)


def overlaps(phone, obst, ph_dense=None):
    pd = ph_dense if ph_dense is not None else densify(phone)
    return inside(obst, pd).any() or inside(phone, densify(obst, 0.05)).any()


def plate_poly():
    return np.array([(-G.XO, G.ZB), (G.PLATE_RX, G.ZB), (G.PLATE_RX, 0.0), (-G.XO, 0.0)])


def gaps():
    ph = phone_section(80)
    jl, z_tip = G.jaw_xz(-1)
    jr, _ = G.jaw_xz(+1)
    out = {}
    for tag, j in (('left', np.array(jl)), ('right', np.array(jr))):
        assert not overlaps(ph, j), f'{tag} jaw overlaps the phone section'
        jd = densify(j, 0.02)
        d = seg_dist(ph, jd)
        sgn = 1 if tag == 'right' else -1
        lipm = (jd[:, 1] > P.H_HALF + 0.3) & (sgn * jd[:, 0] < P.W / 2 + 0.1)      # lip underside region
        wallm = (jd[:, 1] > 0.5) & (jd[:, 1] < P.H_HALF - 0.3) & (sgn * jd[:, 0] > P.W / 2)
        tip = min(sgn * x for x, z in j if z > P.H_HALF)
        out[tag] = dict(min_gap=float(d.min()), lip_gap=(float(d[lipm].min()), float(d[lipm].max())),
                        wall_gap=float(d[wallm].min()), overlap=P.W / 2 - tip, z_tip=z_tip)
    out['plate_gap'] = float(seg_dist(ph, densify(plate_poly(), 0.02)).min())
    return out


def _pose(ph, th, px, pz):
    c, s = math.cos(th), math.sin(th)
    q = ph - np.array([px, pz])
    return np.c_[q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c] + np.array([px, pz])


def insertion(th_max=25.0, step=1.0):
    """left edge first, then the right edge pressed down: rotate the phone about a pivot near its left edge by th
    (right side up), search the small lift/shift that clears the left jaw + plate, report the least rail spread"""
    ph = phone_section(40)
    jl = np.array(G.jaw_xz(-1)[0])
    jr = np.array(G.jaw_xz(+1)[0])
    plate = plate_poly()
    res = []
    for th_deg in np.arange(th_max, -0.01, -step):
        th = math.radians(th_deg)
        best = None
        for dx in np.arange(-0.3, 0.31, 0.05):
            for dz in np.arange(0.0, 2.01, 0.05):
                q = _pose(ph, th, -P.W / 2 + 1.0, P.H_HALF) + np.array([dx, dz])
                if q[:, 0].max() > 60:
                    continue
                qd = densify(q, 0.05)
                if overlaps(q, jl, qd) or overlaps(q, plate, qd):
                    continue
                need = 0.0
                if overlaps(q, jr, qd):
                    lo, hi = 0.0, 3.0
                    for _ in range(14):
                        mid = (lo + hi) / 2
                        if overlaps(q, jr + np.array([mid, 0.0]), qd):
                            lo = mid
                        else:
                            hi = mid
                    need = hi
                if best is None or need < best[0]:
                    best = (need, dx, dz)
                if need == 0.0:
                    break
            if best is not None and best[0] == 0.0:
                break
        res.append((float(th_deg), best))
    return res


def slide_in(th_deg, dx0, dz0, travel=5.0):
    """the entry move: at tilt th_deg the left edge slides in (-x) from travel mm out to the seated tilt pose; each
    step must find a lift dz0 .. dz0 + 2 that clears the left jaw and the plate (the right side is high above the rail)"""
    ph = phone_section(40)
    jl = np.array(G.jaw_xz(-1)[0])
    plate = plate_poly()
    th = math.radians(th_deg)
    worst = 0.0
    for sx in np.arange(travel, -0.001, -0.1):
        ok = None
        for dz in np.arange(dz0, dz0 + 2.01, 0.05):
            q = _pose(ph, th, -P.W / 2 + 1.0, P.H_HALF) + np.array([dx0 + sx, dz])
            qd = densify(q, 0.05)
            if not (overlaps(q, jl, qd) or overlaps(q, plate, qd)):
                ok = dz
                break
        if ok is None:
            return False, float(sx)
        worst = max(worst, ok - dz0)
    return True, worst


def spring(delta, t=None, mat='PETG'):
    """U spring of the snap rail: rib (x = rib_x + t/2, from the plate back face down to the root), foot (to the wall),
    wall (up to the lip contact).  Unit lateral load at the lip contact height zc; bending only (Castigliano).
    Returns force per mm of rail length, max strain, and the conservative wall-only cantilever (tools/checks.py)."""
    t = t or G.V['wall_t']
    E = materials.E(mat, 'XY')
    I = t ** 3 / 12.0
    zc = G.jaw_xz(+1)[1]                              # lip underside at the tip = where the phone pushes
    zr, zb = G.Z_ROOT + t / 2, G.ZB
    xr, xw = G.V['rib_x'] + t / 2, G.XI + t / 2
    n = 400

    def integ(f, a, b):
        h = (b - a) / n
        return sum(f(a + (i + 0.5) * h) for i in range(n)) * h
    m = lambda z: zc - z                               # moment per unit lateral load about a point at height z
    flex = (integ(lambda z: m(z) ** 2, zr, zb) +       # rib
            (xw - xr) * m(zr) ** 2 +                   # foot (constant moment)
            integ(lambda z: m(z) ** 2, zr, zc)) / (E * I)
    F = delta / flex                                   # N per mm of rail length
    Mmax = F * m(zr)
    sig = 6 * Mmax / t ** 2
    eps = sig / E
    cons = checks.snap_check(delta, t, zc - (G.Z_ROOT + t), mat)
    return dict(F_per_mm=F, eps=eps, eps_allow=materials.eps_allow(mat, 'XY'), wall_only=cons, z_contact=zc,
                rail_len=G.Y_RIGHT_TOP + G.YO)


if __name__ == '__main__':
    g = gaps()
    for k, v in g.items():
        print(k, v)
    for mat in ('PETG', 'PLA'):
        s = spring(G.V['lip_over'], mat=mat)
        print(mat, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items() if k != 'wall_only'},
              'wall-only eps', round(s['wall_only']['eps'], 4), 'fos', round(s['wall_only']['fos'], 2))
    ins = insertion(th_max=12.0, step=0.5)
    for th, b in ins:
        print(f"tilt {th:5.1f}: {b}")
    th_e, (need, dx, dz) = next((t, b) for t, b in ins if b is not None)
    print('slide in at', th_e, slide_in(th_e, dx, dz))
