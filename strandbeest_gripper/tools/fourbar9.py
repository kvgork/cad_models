"""Four-bar leg of v9 (GRIP-9026, SO-101 strandbeest): v8's crank-rocker leg made as small as the real parts allow,
sized for an RJ45 / UTP plug (11.7 wide) between the jaws.

Fitted by differential evolution (scratch fit, 2026-11-29, seed 4 of branch -1), cost = base footprint (both fingers,
gear tips, rocker eyes, idlers), with the real hardware as constraints instead of a pure scale of v8 (below ~0.9 x
v8 the D5 shaft, D3 pins and ring walls no longer fit):
  - D4 crank shaft, 1.0 boss wall, 1.8 coupler ring wall (ring outer radius = e + 5.1), 0.15 play per side;
  - Q column D6 (rocker eye D10, link width 6) clear of the ring sweep, the own and the other crank gear, the idler;
  - the coupler arms clear of the Q column; the rocker clear of the O stubs; the jaw strip (rocker layer) under the
    O stubs and the rockers; legs A and B (D apart, same crank angle) clear of each other (exact capsule gaps);
  - gears module 0.8 (crank Z33, idler Z19; the fit ran with Z28 / Z20, then the crank grew so its tip circle carries the eccentric boss): the eccentric flange inside the crank root circle;
  - opening per jaw 3.6 ... 4.6, flat clamp-and-pull stroke >= 10 mm within 0.15, >= 100 deg of crank in the clamp,
    transmission angle >= 45 deg.

Leg frame (as fourbar.py): crank centre O = (0, 0); the clamp flat runs along x at the bottom of the loop (y min);
crank angle theta from +x, counter-clockwise. Joints: J1 crank pin (ring centre), B coupler-rocker, Q rocker pivot
(fixed), P coupler point = jaw pin.
"""
import math

# design values (rounded to 0.01 mm; the rounding is checked by check() below)
LEG = dict(r=5.25, a=12.33, c=14.93, g=19.77, u=5.01, v=-14.34)
BRANCH = -1
N_FIT = 1440


def _pose_fit(t, L=LEG):
    """Joints in the fit frame (Q on +x)."""
    A = (L['r'] * math.cos(t), L['r'] * math.sin(t))
    Q = (L['g'], 0.0)
    dx, dy = Q[0] - A[0], Q[1] - A[1]
    D = math.hypot(dx, dy)
    a, c = L['a'], L['c']
    if D > a + c or D < abs(a - c):
        return None
    al = (a * a - c * c + D * D) / (2 * D)
    h = math.sqrt(max(a * a - al * al, 0.0))
    ex, ey = dx / D, dy / D
    B = (A[0] + al * ex - BRANCH * h * ey, A[1] + al * ey + BRANCH * h * ex)
    e = ((B[0] - A[0]) / a, (B[1] - A[1]) / a)
    P = (A[0] + L['u'] * e[0] - L['v'] * e[1], A[1] + L['u'] * e[1] + L['v'] * e[0])
    return dict(J1=A, B=B, Q=Q, P=P)


def _flat_run(ys, xs, band):
    n = len(ys)
    ymin = min(ys)
    i0 = ys.index(ymin)
    run, k = [i0], i0
    while ys[(k + 1) % n] - ymin <= band and len(run) < n:
        k = (k + 1) % n
        run.append(k)
    k = i0
    while ys[(k - 1) % n] - ymin <= band and len(run) < n:
        k = (k - 1) % n
        run.insert(0, k)
    f = [xs[i] for i in run]
    return run, max(f) - min(f)


def _flatness_pts(pts, stroke):
    ys, xs = [p[1] for p in pts], [p[0] for p in pts]
    lo, hi = 0.0, 3.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if _flat_run(ys, xs, mid)[1] >= stroke else (mid, hi)
    return hi


def _rot(p, psi):
    c, s = math.cos(psi), math.sin(psi)
    return (c * p[0] - s * p[1], s * p[0] + c * p[1])


def _find_psi(L=LEG, stroke=10.0, n=720, seed=1.0647):
    """Turn of the fit frame that makes the clamp stretch run along x at the loop bottom: golden-section search for
    the flattest bottom within +-4 deg of the fit's value (seed; a turn near 180 deg away finds the flat top instead)."""
    raw = [_pose_fit(2 * math.pi * k / n, L)['P'] for k in range(n)]
    lo, hi = seed - math.radians(4), seed + math.radians(4)
    for _ in range(40):
        m1, m2 = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
        f1 = _flatness_pts([_rot(p, m1) for p in raw], stroke)
        f2 = _flatness_pts([_rot(p, m2) for p in raw], stroke)
        lo, hi = (lo, m2) if f1 < f2 else (m1, hi)
    return round((lo + hi) / 2, 4)


PSI = _find_psi()
Q_LEG = _rot((LEG['g'], 0.0), PSI)


def pose(theta, L=LEG):
    """Joint positions (leg frame) at crank angle theta (rad, leg frame)."""
    p = _pose_fit(theta - PSI, L)
    if p is None:
        return None
    out = {k: _rot(v, PSI) for k, v in p.items()}
    out['O'] = (0.0, 0.0)
    return out


def loop(n=N_FIT):
    return [(2 * math.pi * k / n, pose(2 * math.pi * k / n)) for k in range(n)]


def metrics(n=N_FIT, band=0.2):
    rows = loop(n)
    ys = [p['P'][1] for _, p in rows]
    xs = [p['P'][0] for _, p in rows]
    run, stroke = _flat_run(ys, xs, band)
    mu = []
    for _, p in rows:
        b, a_, q = p['B'], p['J1'], p['Q']
        v1, v2 = (a_[0] - b[0], a_[1] - b[1]), (q[0] - b[0], q[1] - b[1])
        ang = math.degrees(math.acos((v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))))
        mu.append(min(ang, 180 - ang))
    itop = ys.index(max(ys))
    open_to_clamp = ((run[0] - itop) % n) * 360.0 / n        # crank turn from fully open to the clamp start
    return dict(H=max(ys) - min(ys), stroke=stroke, ymin=min(ys), ymax=max(ys), clamp_deg=len(run) * 360.0 / n,
                clamp_theta=(math.degrees(rows[run[0]][0]), math.degrees(rows[run[-1]][0])),
                theta_open=math.degrees(rows[itop][0]), open_to_clamp_deg=open_to_clamp,
                mu_min=min(mu), xrange=(min(xs), max(xs)))


def flatness(L=LEG, stroke=10.0, n=N_FIT):
    """Clamp-gap error per jaw over a stroke of `stroke` mm (as fourbar.flatness)."""
    return _flatness_pts([pose(2 * math.pi * k / n, L)['P'] for k in range(n)], stroke)


def tolerance_flatness(dl=0.1):
    worst = 0.0
    for k in LEG:
        for s in (-dl, dl):
            L = dict(LEG)
            L[k] += s
            worst = max(worst, flatness(L))
    return worst


def check():
    """Asserts the fitted v9 leg (numbers from the fit)."""
    m = metrics()
    assert 3.55 <= m['H'] <= 4.6, m                 # opening per jaw: clamp gap 10 -> max gap ~17.2 (RJ45 11.7)
    assert m['stroke'] >= 10.0, m                   # clamp-and-pull stroke
    m['flatness'] = flatness()
    assert m['flatness'] <= 0.16, m
    m['tolerance_flatness'] = tolerance_flatness()
    assert m['tolerance_flatness'] <= 0.2, m        # any one length +-0.1 mm (v8: 0.200)
    assert m['clamp_deg'] >= 100, m
    assert m['mu_min'] >= 45, m
    assert m['open_to_clamp_deg'] + m['clamp_deg'] <= 300, m   # open -> clamp end within one STS3215 range
    return m


if __name__ == '__main__':
    m = check()
    for k, v in m.items():
        print(f'{k:20s} {v}')
    print('PSI', PSI)
    print('theta=0:', {k: (round(v[0], 3), round(v[1], 3)) for k, v in pose(0.0).items()})
