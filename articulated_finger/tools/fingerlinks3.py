"""Planar model of v3's coupled finger: v2's drive (horn -> rod -> MCP lever; crossed links B0 -> M1 and P1 -> D1)
with every link INSIDE the finger (user 2026-11-28: v2's links, ears, rod and hand lever got in the way of
grasping; "keep the links inside the gripper, it can stick out a bit on the back").

Layers across the finger (Y), 18 wide (see gen_v3.LAYERS):
    |y| 5.95 .. 9.0    parent cheeks at a knuckle (and the walls of a phalanx)
    |y| 2.95 .. 5.65   child tongues at a knuckle (two per joint, one each side)
    -2.65 .. -0.25     link layer A: PIP link (B0 -> M1)
     0.25 ..  2.65     link layer B: DIP link (P1 -> D1), rod (H -> L), horn
A knuckle is held by two stub pins (cheek + tongue, one each side), so no joint pin crosses the link layers.
Each link must then
  - stay inside the finger's side outline over the stroke: nothing past the palm face, at most DORSAL past the
    back face, inside the knuckle discs at the joints (a link that crosses a joint on the palm side cuts across
    the inside of the curl, so the links cross near the joint axes);
  - pivot about RPIV from a joint: a link needs a lever arm about the joint it drives, and a pivot far up a
    phalanx leaves the link line running through the joint axis (searched 2026-11-28: none of ~50k such
    layouts curled the finger). M1 and D1 sit in the child's tongues; B0 and P1 are held by the parent's cheeks
    and pass through an arc slot in the child's tongues;
  - clear every pivot pin that crosses its layer (pivot pins span both link layers).

Frame and conventions as fingerlinks.py: MCP at (0, 60.5), finger +Z, palm -X, flexion positive (+Z toward -X).
Pivots are given in polar form about their joint (r, angle from +X toward +Z) in the frame of the part that
carries them: B0 base (world), M1 middle, P1 proximal, D1 distal; L in the proximal frame (from the MCP).

    python3 articulated_finger/tools/fingerlinks3.py          asserts check() and prints the motion table
    python3 articulated_finger/tools/fingerlinks3.py fit      refits from the stored values (Nelder-Mead)
"""
import math
import sys

import fingerlinks as fl
from fingerlinks import MCP, SERVO, L_PROX, L_MID, rot, add, dist, frames, world, _tang, _seg_pt

L_DIST = 22.0
T = 16.0
HALF = T / 2
DORSAL = 6.0           # links may stick out this far past the back face (user: "a bit on the back")
BASE_BACK = 22.0       # base housing reaches x 22 behind the axis below the MCP
BAR = 2.5              # link half width (5 wide, 2.4 thick bars)
BOSS = 3.4             # boss radius round a link pin
PIN_R = 1.55           # pivot pins D3.1
PIN_CLR = BAR + PIN_R + 0.4      # a link's centre line to a foreign pin axis
BOSS_CLR = BOSS + PIN_R + 0.4    # a link end (boss) to a foreign pin axis
MARGIN = 0.3           # link outline inside the finger outline by this much
OUT_TOL = 0.05         # a link may use this much of MARGIN (it is then still 0.25 inside the outline)
LEVER_DOWN = 16.0      # the proximal's MCP lever reaches this far below the MCP (back half only)
RPIV = (4.7, 5.0)      # pivot radius about its joint: arc slot (D3.6) / pin hole (D3.2) keeps 1.2 of tongue
                       # to the stub-pin hole (r 1.7) and to the tongue's rim (R 8)
SLOT_HALF = 1.8        # arc slot half width (pin D3.1 + 0.25 per side)
HOLE_HALF = 1.6        # pivot pin hole in a tongue (press fit, D3.2)
WEB = 1.2              # tongue material between an arc slot and a pin hole
MCP_END = 85.8         # the stroke: MCP 0 .. MCP_END

# fitted 2026-11-28 (near-joint grid, then fit() with hard pin / outline penalties), rounded to 0.01
P = dict(
    B0=(4.98, 80.84),      # about the MCP, base (world)
    M1=(4.70, 156.48),     # about the PIP, middle frame
    P1=(4.70, 86.43),      # about the PIP, proximal frame
    D1=(4.79, 138.13),     # about the DIP, distal frame
    L=(8.05, -9.12),       # MCP lever pin, proximal frame (from the MCP)
    rh=10.95,              # horn radius
    phi0=-50.15,           # horn angle at the straight pose (deg from +X toward +Z)
)


def polar(c, ra):
    r, a = ra
    return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def pts_local(q):
    """Pivot points: B0 world; M1 in the middle frame (origin PIP); P1 in the proximal frame (origin MCP);
    D1 in the distal frame (origin DIP); L in the proximal frame."""
    return dict(B0=polar(MCP, q['B0']), M1=polar((0, 0), q['M1']), P1=polar((0, L_PROX), q['P1']),
                D1=polar((0, 0), q['D1']), L=q['L'])


def horn_pt(phi, q):
    a = math.radians(q['phi0'] + phi)
    return add(SERVO, (q['rh'] * math.cos(a), q['rh'] * math.sin(a)))


def lengths(q):
    p, f = pts_local(q), frames(0, 0, 0)
    return dict(rod=dist(horn_pt(0, q), world(p['L'], f[0])),
                l1=dist(p['B0'], world(p['M1'], f[1])),
                l2=dist(world(p['P1'], f[0]), world(p['D1'], f[2])))


def _root(fn, x0, span=math.radians(10), n=40):
    return fl._root(fn, x0, span, n)


def sweep(q, ln=None, n=40, mend=MCP_END):
    """[(horn deg, (t1, t2, t3) rad)] for MCP 0 .. mend; None if a loop cannot close."""
    ln = ln or lengths(q)
    p = pts_local(q)
    out, g, phi = [], (0.0, 0.0), 0.0
    for k in range(n + 1):
        t1 = math.radians(mend * k / n)
        Lw = world(p['L'], (MCP, t1))
        ph = _root(lambda a: dist(horn_pt(math.degrees(a), q), Lw) - ln['rod'], math.radians(phi), span=math.radians(20))
        if ph is None:
            return None
        phi = math.degrees(ph)
        t2 = _root(lambda t: dist(p['B0'], world(p['M1'], frames(t1, t, 0)[1])) - ln['l1'], g[0])
        if t2 is None:
            return None
        t3 = _root(lambda t: dist(world(p['P1'], frames(t1, t2, 0)[0]), world(p['D1'], frames(t1, t2, t)[2])) - ln['l2'], g[1])
        if t3 is None:
            return None
        out.append((phi, (t1, t2, t3)))
        g = (t2, t3)
    return out


def solve(phi, guess, q, ln=None):
    """Joint angles (rad) at horn angle phi (deg), continuing from guess."""
    ln = ln or lengths(q)
    p = pts_local(q)
    h = horn_pt(phi, q)
    t1 = _root(lambda t: dist(h, world(p['L'], (MCP, t))) - ln['rod'], guess[0])
    if t1 is None:
        return None
    t2 = _root(lambda t: dist(p['B0'], world(p['M1'], frames(t1, t, 0)[1])) - ln['l1'], guess[1])
    if t2 is None:
        return None
    t3 = _root(lambda t: dist(world(p['P1'], frames(t1, t2, 0)[0]), world(p['D1'], frames(t1, t2, t)[2])) - ln['l2'], guess[2])
    return None if t3 is None else (t1, t2, t3)


# ---------------------------------------------------------------- the finger's side outline
def _rect_d(x, z, x0, x1, z0, z1):
    return math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))


def depth(p, f, margin=MARGIN):
    """How far world point p lies outside the finger's side outline at pose f (0 = inside)."""
    lens = (L_PROX, L_MID, L_DIST)
    best = 1e9
    for i, fr in enumerate(f):
        x, z = rot((p[0] - fr[0][0], p[1] - fr[0][1]), -fr[1])
        best = min(best, _rect_d(x, z, -HALF + margin, HALF + DORSAL - margin, 0, lens[i] - (HALF if i == 2 else 0)),
                   max(0, math.hypot(x, z) - HALF + margin))
        if i == 2:
            best = min(best, max(0, math.hypot(x, z - (lens[i] - HALF)) - HALF + margin))
        if i == 0:      # the MCP lever: behind and below the MCP, on the back side (swings up behind the finger)
            best = min(best, _rect_d(x, z, margin, HALF + DORSAL - margin, -LEVER_DOWN, 0))
    return min(best, _rect_d(p[0], p[1], -HALF + margin, BASE_BACK - margin, -1e3, MCP[1]))


def link_outline(a, b, r_bar=BAR, r_end=BOSS, n=10):
    dx, dz = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dz)
    nx, nz = -dz / ln, dx / ln
    pts = []
    for k in range(n + 1):
        cx, cz = a[0] + dx * k / n, a[1] + dz * k / n
        pts += [(cx + nx * r_bar, cz + nz * r_bar), (cx - nx * r_bar, cz - nz * r_bar)]
    for c in (a, b):
        pts += [(c[0] + r_end * math.cos(2 * math.pi * k / 16), c[1] + r_end * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    return pts


def poses(q, ln=None, sw=None):
    sw = sw or sweep(q, ln)
    if sw is None:
        return None
    pl = pts_local(q)
    out = []
    for phi, t in sw:
        f = frames(*t)
        out.append((phi, f, dict(MCP=MCP, PIP=f[1][0], DIP=f[2][0], B0=pl['B0'], M1=world(pl['M1'], f[1]),
                                 P1=world(pl['P1'], f[0]), D1=world(pl['D1'], f[2]), L=world(pl['L'], f[0]),
                                 H=horn_pt(phi, q))))
    return out


LINKS = {'l1': ('B0', 'M1'), 'l2': ('P1', 'D1'), 'rod': ('H', 'L')}
PIVOTS = ('B0', 'M1', 'P1', 'D1', 'L', 'H')     # pins across both link layers (H: the horn's rod pin)


def tongue_web(q, sw):
    """Middle tongue at the PIP: material between the M1 hole and the arc slot P1 sweeps (middle frame) minus
    WEB (>= 0 = enough). The proximal tongue at the MCP only has B0's slot; the distal tongue only D1's hole."""
    rp, ap = q['P1']
    m1 = polar((0, 0), q['M1'])
    worst = 1e9
    for _, t in sw:
        a = math.radians(ap) - t[1]
        worst = min(worst, dist((rp * math.cos(a), rp * math.sin(a)), m1) - SLOT_HALF - HOLE_HALF - WEB)
    return worst


def lever_ok(q):
    """L boss inside the back allowance and outside the base cheeks' knuckle disc (>= 0 = ok)."""
    x, z = q['L']
    return min(HALF + DORSAL - BOSS - MARGIN - x, math.hypot(x, z) - (HALF + 0.4 + BOSS))


def metrics(q, ln=None, mend=MCP_END):
    sw = sweep(q, ln, mend=mend)
    if sw is None:
        return None
    ps = poses(q, ln, sw)
    ta, out_n, out_d, pin_c, rod_l2 = [], 0, 0.0, 1e9, 1e9
    worst_out, worst_pin = None, None
    for phi, f, p in ps:
        ta += [_tang(p['H'], p['L'], MCP), _tang(p['B0'], p['M1'], p['PIP']), _tang(p['P1'], p['D1'], p['DIP']),
               _tang(p['L'], p['H'], SERVO)]
        for name, (a, b) in LINKS.items():
            for v in link_outline(p[a], p[b]):
                dd = depth(v, f)
                out_d += dd * dd
                if dd > OUT_TOL:
                    out_n += 1
                    if worst_out is None or dd > worst_out[0]:
                        worst_out = (round(dd, 2), name, round(phi, 1))
            for k in PIVOTS:
                if k in (a, b):
                    continue
                c = min(_seg_pt(p[a], p[b], p[k]) - PIN_CLR, min(dist(p[a], p[k]), dist(p[b], p[k])) - BOSS_CLR)
                if c < pin_c:
                    pin_c, worst_pin = c, (name, k, round(phi, 1), round(c, 2))
        rod_l2 = min(rod_l2, fl.seg_seg(p['H'], p['L'], p['P1'], p['D1']) - 2 * BAR - 0.5)   # both in layer B
    t = sw[-1]
    return dict(mcp=math.degrees(t[1][0]), pip=math.degrees(t[1][1]), dip=math.degrees(t[1][2]), stroke=t[0],
                tmin=min(min(ta), 180 - max(ta)), out=out_n, out_d=out_d, worst_out=worst_out,
                pin=pin_c, worst_pin=worst_pin, rod_l2=rod_l2, web=tongue_web(q, sw), lever=lever_ok(q),
                mono=all(b[1][i] >= a[1][i] - 1e-6 for a, b in zip(sw, sw[1:]) for i in range(3))
                and all(b[0] > a[0] for a, b in zip(sw, sw[1:])))


def robust(q, mend=MCP_END):
    base = metrics(q, mend=mend)
    worst = {'pip': 0, 'dip': 0, 'stroke': 0}
    for k in ('rod', 'l1', 'l2'):
        for d in (-0.1, 0.1):
            ln = lengths(q)
            ln[k] += d
            m = metrics(q, ln, mend=mend)
            if m is None:
                return None
            for j in worst:
                worst[j] = max(worst[j], abs(m[j] - base[j]))
    return worst


def radii_ok(q):
    return all(RPIV[0] - 1e-9 <= q[k][0] <= RPIV[1] + 1e-9 for k in ('B0', 'M1', 'P1', 'D1'))


def check(q=P):
    m = metrics(q)
    assert m is not None, 'a loop does not close over the stroke'
    assert m['mono'], 'not monotonic'
    assert radii_ok(q), q
    assert 70 <= m['pip'] <= 95 and 62 <= m['dip'] <= 78 and 40 <= m['stroke'] <= 140, m
    assert m['tmin'] >= 28, m
    assert m['out'] == 0, m                 # every link inside the finger outline over the stroke
    assert m['pin'] >= 0, m                 # links clear every foreign pivot pin
    assert m['rod_l2'] >= 0 and m['web'] >= 0 and m['lever'] >= 0, m
    r = robust(q)
    assert r is not None and max(r['pip'], r['dip']) <= 3.0 and r['stroke'] <= 4.0, r
    return m, r


KEYS = [('B0', 0), ('B0', 1), ('M1', 0), ('M1', 1), ('P1', 0), ('P1', 1), ('D1', 0), ('D1', 1), ('L', 0), ('L', 1),
        ('rh', None), ('phi0', None)]


def unpack(v, q0=P):
    q = dict(q0)
    for (k, i), x in zip(KEYS, v):
        if i is None:
            q[k] = x
        else:
            t = list(q[k])
            t[i] = x
            q[k] = tuple(t)
    return q


def cost(v):
    q = unpack(v)
    if not radii_ok(q) or not 5.0 <= q['rh'] <= 11.0:
        return 1e6
    m = metrics(q)
    if m is None:
        return 1e5
    c = (0 if m['mono'] else 500) + (m['pip'] - 85) ** 2 + (m['dip'] - 70) ** 2 + 0.01 * (m['stroke'] - 90) ** 2
    pen = [(32 - m['tmin'], 10), (0.3 - m['pin'], 50), (0.3 - m['rod_l2'], 50), (0.3 - m['web'], 50),
           (0.3 - m['lever'], 50)]
    return c + 300.0 * m['out_d'] + sum(w * max(0, x) ** 2 for x, w in pen)


def fit(starts=6, seed=1):
    import random
    from scipy.optimize import minimize
    rnd = random.Random(seed)
    v0 = [P[a][b] if b is not None else P[a] for a, b in KEYS]
    best = None
    for k in range(starts):
        v = v0 if k == 0 else [x + rnd.uniform(-1, 1) * (8 if i % 2 else 0.1) if i < 8 else x + rnd.uniform(-3, 3)
                               for i, x in enumerate(v0)]
        v = [min(max(x, RPIV[0]), RPIV[1]) if i < 8 and i % 2 == 0 else x for i, x in enumerate(v)]
        if cost(v) >= 1e5:
            continue
        r = minimize(cost, v, method='Nelder-Mead', options=dict(maxiter=3000, xatol=1e-3, fatol=1e-4))
        print(f'start {k}: cost {r.fun:.3f}', file=sys.stderr, flush=True)
        if best is None or r.fun < best[1]:
            best = (unpack(r.x), r.fun)
    return best


if __name__ == '__main__':
    if 'fit' in sys.argv:
        q, f_ = fit()
        print('cost', round(f_, 4))
        for k in ('B0', 'M1', 'P1', 'D1', 'L', 'rh', 'phi0'):
            print(k, tuple(round(x, 2) for x in q[k]) if isinstance(q[k], tuple) else round(q[k], 2))
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in metrics(q).items()}, robust(q))
    else:
        m, r = check()
        print('lengths', {k: round(v, 3) for k, v in lengths(P).items()})
        print('end', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in m.items()}, 'robust',
              {k: round(v, 2) for k, v in r.items()})
        for phi, t in sweep(P)[::4]:
            print(f'horn {phi:6.1f}  MCP {math.degrees(t[0]):6.1f}  PIP {math.degrees(t[1]):6.1f}  DIP {math.degrees(t[2]):6.1f}')
