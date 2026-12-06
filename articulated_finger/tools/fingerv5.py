"""Analytic models of the three v5 (3 motions) concepts.   python3 articulated_finger/tools/fingerv5.py

Frame as v1 .. v4: finger up +Z, palm -X, flexion axes along Y (+angle turns +Z toward -X), sway about X
(+angle turns +Z toward +Y). Angles in deg at the interfaces of this module.

The three motions (user 2026-12-05): MCP flexion 0 .. 90 with the finger straight ("rotate"), PIP + DIP curl
0 .. 90 ("close"), MCP sway +-20. All three concepts keep v3's DIP link (P1 -> D1), so DIP follows PIP as in v3.

  A  yoke (sway) carrying the MCP servo (v3's horn -> rod -> lever) and the curl servo, which turns a rocker
     coaxial with the MCP through a 1 : 1 spur gear pair; the rocker carries B0 of v3's PIP link. PIP depends on
     (MCP - rocker): full coupling, compensated by commanding the curl servo with the MCP angle added.
  B  the same yoke and MCP drive; the curl servo rides in the proximal and turns the PIP through a parallelogram
     link (horn = ear radius, link = servo axis to PIP), so PIP = servo angle and nothing couples.
  C  fork on a sway shaft through the MCP centre, all three servos fixed: two parallel rods with ball ends to lugs
     on the proximal (same way = flexion, opposite = sway), a third rod on the sway plane to a bell crank on the
     proximal whose rod pin sits at the knuckle centre when the finger is straight; a dorsal link from the bell
     crank turns the PIP. MCP and sway do not move a straight finger's curl at all; the coupling grows with the curl.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fingerlinks as fl  # noqa: E402
import fingerlinks3 as fl3  # noqa: E402

Q3 = fl3.P
LN3 = fl3.lengths(Q3)
PL3 = fl3.pts_local(Q3)
L = (45.0, 25.0, 22.0)
MCP_T, PIP_T, SWAY_T = 90.0, 90.0, 20.0      # targets (deg)
STALL, RATED = 0.226, 0.074                  # SCS0009 torque, N m
PLAY = 0.30                                  # lost motion of one printed pin joint (0.15 per side), mm
TIP = sum(L)                                 # MCP to tip, straight


# ---------------------------------------------------------------- v3's links as functions (tabulated once)
def _table(fn, x0, x1, step, g0):
    """[(x, fn value)] continued from x = 0 outwards in both directions; stops where the loop opens."""
    out = {0.0: g0}
    for sgn, end in ((1, x1), (-1, x0)):
        g, k = g0, 0
        while abs(k * step) < abs(end) - 1e-9:
            k += 1
            g = fn(sgn * k * step, g)
            if g is None:
                break
            out[round(sgn * k * step, 6)] = g
    return sorted(out.items())


def _interp(tab, x, col=None):
    if not tab[0][0] - 1e-9 <= x <= tab[-1][0] + 1e-9:
        raise ValueError(f'{x:.2f} outside the table {tab[0][0]} .. {tab[-1][0]}')
    step = tab[1][0] - tab[0][0]
    i = min(max(int((x - tab[0][0]) / step), 0), len(tab) - 2)
    u = (x - tab[i][0]) / step
    a, b = tab[i][1], tab[i + 1][1]
    if col is None:
        return a + u * (b - a)
    return a[col] + u * (b[col] - a[col])


def _inv(tab, y, col=None):
    """x with table value y (monotonic tables)."""
    v = (lambda t: t[1]) if col is None else (lambda t: t[1][col])
    for a, b in zip(tab, tab[1:]):
        if (v(a) - y) * (v(b) - y) <= 0 and v(a) != v(b):
            return a[0] + (y - v(a)) / (v(b) - v(a)) * (b[0] - a[0])
    raise ValueError(f'{y} not reached ({v(tab[0]):.2f} .. {v(tab[-1]):.2f})')


def dip_of_pip_rad(t2, guess):
    return fl3._root(lambda t: fl.dist(fl.world(PL3['P1'], fl.frames(0, t2, 0)[0]),
                                       fl.world(PL3['D1'], fl.frames(0, t2, t)[2])) - LN3['l2'], guess)


def _pd_step(d, g):
    t1 = math.radians(d)
    t2 = fl3._root(lambda t: fl.dist(PL3['B0'], fl.world(PL3['M1'], fl.frames(t1, t, 0)[1])) - LN3['l1'], g[0])
    if t2 is None:
        return None
    t3 = dip_of_pip_rad(t2, g[1])
    return None if t3 is None else (t2, t3)


def _mh_step(p, g):
    h = fl3.horn_pt(p, Q3)
    return fl3._root(lambda t: fl.dist(h, fl.world(PL3['L'], (fl.MCP, t))) - LN3['rod'], g)


_PD = [(x, (math.degrees(v[0]), math.degrees(v[1]))) for x, v in _table(_pd_step, -4.0, 100.0, 0.25, (0.0, 0.0))]
_MH = [(x, math.degrees(v)) for x, v in _table(_mh_step, -6.0, 114.0, 0.25, 0.0)]
_DP = [(x, math.degrees(v)) for x, v in _table(lambda p, g: dip_of_pip_rad(math.radians(p), g), -3.0, 96.0, 0.25, 0.0)]


def pip_dip(delta):
    """(PIP, DIP) deg when the carrier of B0 is turned back by delta (deg) against the proximal: v3 with MCP = delta."""
    return _interp(_PD, delta, 0), _interp(_PD, delta, 1)


def dip_of_pip(pip):
    """DIP (deg) from PIP (deg): v3's link P1 -> D1 alone."""
    return _interp(_DP, pip)


def delta_of_pip(pip):
    return _inv(_PD, pip, 0)


def mcp_of_horn(phi):
    """MCP (deg) at horn angle phi (deg): v3's horn -> rod -> lever (A and B)."""
    return _interp(_MH, phi)


def horn_of_mcp(mcp):
    return _inv(_MH, mcp)


def tip_xz(mcp, pip, dip):
    a1, a2, a3 = (math.radians(x) for x in (mcp, mcp + pip, mcp + pip + dip))
    x = -L[0] * math.sin(a1) - L[1] * math.sin(a2) - L[2] * math.sin(a3)
    z = L[0] * math.cos(a1) + L[1] * math.cos(a2) + L[2] * math.cos(a3)
    return x, z


def tip_force(fwd, servo, torque=STALL, d=0.5):
    """Ideal tip force (N) of one servo by virtual work: torque / (tip travel per rad of that servo).
    fwd(servo angle) -> (mcp, pip, dip)."""
    a, b = tip_xz(*fwd(servo - d)), tip_xz(*fwd(servo + d))
    return torque / (math.hypot(b[0] - a[0], b[1] - a[1]) / 1000 / math.radians(2 * d))


def mcp_ratio(mcp):
    """d MCP / d horn at this MCP angle (the rod's transmission ratio)."""
    h = horn_of_mcp(mcp)
    return (mcp_of_horn(h + 0.5) - mcp_of_horn(h - 0.5)) / 1.0


# ---------------------------------------------------------------- A: coaxial curl rocker, 1 : 1 gears
class A:
    Z_W = 46.5                 # sway axis height (MCP 60.5): the palm bearing must stay under the flexed finger
    GEAR_Z = (17, 17)          # curl servo pinion, rocker gear (module 1)
    MODULE = 1.0
    GEAR_BACKLASH = 0.15       # mm at the pitch circle (printed gears, assumed)

    @staticmethod
    def forward(sway, horn, curl):
        """Servo angles (deg) -> (sway, MCP, PIP, DIP). curl = curl servo angle, + = the rocker turns back
        (extension sense), so the finger curls."""
        mcp = mcp_of_horn(horn)
        rocker = -curl * A.GEAR_Z[0] / A.GEAR_Z[1]                 # external gears: opposite sense
        pip, dip = pip_dip(mcp - rocker)
        return sway, mcp, pip, dip

    @staticmethod
    def inverse(sway, mcp, pip):
        """Wanted (sway, MCP, PIP) -> servo angles; the compensation law is curl = delta(PIP) - MCP."""
        return sway, horn_of_mcp(mcp), (delta_of_pip(pip) - mcp) * A.GEAR_Z[1] / A.GEAR_Z[0]

    @staticmethod
    def path(cur, tgt):
        """Servo moves [(input index, value)] from cur to tgt that keep the PIP link's loop closed on the way:
        the rocker may never get ahead of the proximal (delta >= 0), so go through rocker = min(MCP)."""
        m0, m1 = mcp_of_horn(cur[1]), mcp_of_horn(tgt[1])
        mid = -min(m0, m1) * A.GEAR_Z[1] / A.GEAR_Z[0]
        return [(0, 0.0), (2, mid), (1, tgt[1]), (2, tgt[2]), (0, tgt[0])]

    @staticmethod
    def report():
        out = {}
        d90 = delta_of_pip(PIP_T)
        out['delta for PIP 90'] = round(d90, 2)
        out['DIP at PIP 90'] = round(pip_dip(d90)[1], 1)
        out['horn stroke for MCP 0..90'] = round(horn_of_mcp(MCP_T), 1)
        corners = [A.inverse(0, m, p) for m in (0, MCP_T) for p in (0, PIP_T)]
        cs = [c[2] for c in corners]
        out['curl servo range'] = (round(min(cs), 1), round(max(cs), 1))
        out['curl servo stroke'] = round(max(cs) - min(cs), 1)
        # coupling: curl servo held at 0, MCP 0 -> 90
        out['PIP when MCP goes 0->90, curl servo held'] = round(A.forward(0, horn_of_mcp(MCP_T), 0)[2], 1)
        # compensated: the finger stays straight
        worst = max(abs(A.forward(0, *A.inverse(0, m, 0)[1:])[2]) for m in range(0, 91, 10))
        out['PIP while MCP 0..90, compensated (max abs)'] = round(worst, 3)
        assert worst < 1.0, worst
        for m in (0, MCP_T):
            for p in (0, PIP_T):
                s, mm, pp, dd = A.forward(0, *A.inverse(0, m, p)[1:])
                assert abs(mm - m) < 0.05 and abs(pp - p) < 0.05, (m, p, mm, pp)
        assert max(cs) - min(cs) < 300.0
        # forces (stall, ideal): MCP through the rod, curl 1 : 1 through the gears and v3's link, sway direct
        out['tip force MCP (stall N) at MCP 0 / 45 / 90'] = [round(STALL / mcp_ratio(m) / (TIP / 1000), 1) for m in (1, 45, 89)]
        out['tip force curl (stall N) at PIP 10 / 45 / 80, MCP 0'] = [
            round(tip_force(lambda c: A.forward(0, 0, c)[1:], A.inverse(0, 0, p)[2]), 1) for p in (10, 45, 80)]
        out['tip force sway (stall N)'] = round(STALL / ((TIP + 60.5 - A.Z_W) / 1000), 1)
        # lost motion: gear backlash at the pitch radius + 2 pin joints of the PIP link at ~4.8 mm
        r = A.MODULE * A.GEAR_Z[1] / 2
        out['PIP lost motion (deg): gears + B0/M1 pins'] = round(math.degrees(A.GEAR_BACKLASH / r) + math.degrees(2 * PLAY / 4.8), 1)
        out['MCP lost motion (deg): H/L pins at lever 12.2'] = round(math.degrees(2 * PLAY / 12.2), 1)
        return out


# ---------------------------------------------------------------- B: curl servo in the proximal
class B:
    Z_W = A.Z_W
    R = 9.5                    # horn pin radius = ear radius (parallelogram)
    A0 = -45.0                 # crank direction at PIP 0 (deg from +X toward +Z): perpendicular to the link at PIP 45
    Q = (1.0, 27.85)           # curl servo axis in the proximal frame (from the MCP)

    @staticmethod
    def link():
        return math.hypot(B.Q[0], L[0] - B.Q[1])

    @staticmethod
    def forward(sway, horn, curl):
        """curl = curl servo angle = PIP (parallelogram, exact)."""
        return sway, mcp_of_horn(horn), curl, dip_of_pip(curl)

    @staticmethod
    def inverse(sway, mcp, pip):
        return sway, horn_of_mcp(mcp), pip

    @staticmethod
    def path(cur, tgt):
        return [(0, 0.0), (1, tgt[1]), (2, tgt[2]), (0, tgt[0])]

    @staticmethod
    def transmission(pip):
        """Angle between the crank and the link (deg); 90 = best."""
        la = math.degrees(math.atan2(L[0] - B.Q[1], -B.Q[0]))          # link direction
        return abs((B.A0 + pip - la + 180) % 180)

    @staticmethod
    def report():
        out = {'link length': round(B.link(), 2)}
        out['curl servo stroke'] = PIP_T
        out['DIP at PIP 90'] = round(dip_of_pip(PIP_T), 1)
        out['PIP when MCP goes 0->90, curl servo held'] = 0.0
        tr = [B.transmission(p) for p in (0, 45, 90)]
        out['transmission angle at PIP 0 / 45 / 90'] = [round(min(t, 180 - t), 1) for t in tr]
        assert min(min(t, 180 - t) for t in tr) >= 40.0, tr
        out['tip force MCP (stall N) at MCP 0 / 45 / 90'] = [round(STALL / mcp_ratio(m) / (TIP / 1000), 1) for m in (1, 45, 89)]
        out['tip force curl (stall N) at PIP 10 / 45 / 80, MCP 0'] = [
            round(tip_force(lambda c: B.forward(0, 0, c)[1:], p), 1) for p in (10, 45, 80)]
        out['tip force sway (stall N)'] = round(STALL / ((TIP + 60.5 - B.Z_W) / 1000), 1)
        out['PIP lost motion (deg): 2 pins at 9.5'] = round(math.degrees(2 * PLAY / B.R), 1)
        out['MCP lost motion (deg): H/L pins at lever 12.2'] = round(math.degrees(2 * PLAY / 12.2), 1)
        return out


# ---------------------------------------------------------------- C: differential knuckle, three fixed servos
def _rf(v, th):
    """Flexion th (rad) about -Y: +Z turns toward -X."""
    cs, sn = math.cos(th), math.sin(th)
    return (v[0] * cs - v[2] * sn, v[1], v[0] * sn + v[2] * cs)


def _rs(v, s):
    """Sway s (rad) about -X: +Z turns toward +Y."""
    cs, sn = math.cos(s), math.sin(s)
    return (v[0], v[1] * cs + v[2] * sn, -v[1] * sn + v[2] * cs)


def _u(a):
    return (math.cos(math.radians(a)), math.sin(math.radians(a)))


class C:
    """Coordinates from the MCP centre O (world: x, y, z). Ring gimbal: the ring turns on the base about Y
    (flexion), the proximal turns in the ring about the ring's X axis (sway), so the sway stays a side swing at
    every flexion. All rods run up-forward at about 45 deg from behind-below: a rod's pull on a lug that lies on
    the sway axis then has cos(MCP - 45 deg) >= 0.71 of its force for flexion and for sway over MCP 0 .. 90."""
    R_L = 11.0                 # lug radius from the flexion axis (lugs lie on the sway axis line when straight)
    Y_L = 11.5                 # lug / knuckle rod plane (+-)
    R_H = 15.0                 # knuckle horn radius
    L_R = 34.0                 # knuckle rods
    MID = 2.5                  # horn mid stroke sits this far up the rod from the lug chord's middle (far end needs more)
    ROD_A = 135.0              # rod direction (deg from +X toward +Z), horn pin -> lug, at mid stroke
    # curl: bell crank on the proximal (pivot Q), rod pin E at O when the finger is straight
    R_E = 6.0                  # crank arm to E
    SIG = 50.0                 # design crank stroke (deg): E travels 2 R_E sin(SIG / 2) along the finger axis; a
                               # smaller stroke keeps E's arc closer to the rod's direction (see report: transmission)
    R_M = 9.3                  # ear on the middle (M1' from the PIP): outside v3's P1 arc slot (r <= 6.5) + web + hole
    R_B = R_M * math.sqrt(2) / (2 * math.sin(math.radians(SIG / 2)))    # crank arm to the dorsal link pin B' (15.56)
    M0 = -35.0                 # ear direction at PIP 0 (deg from +X toward +Z, middle frame)
    R_H3 = 5.0                 # curl horn radius (spline bore to pin hole: 1.35 of web)
    ROD_A3 = 145.0             # curl rod direction at mid stroke
    L_R3 = 24.0                # curl rod
    ROT = 17.0                 # the crank's zero position turned with the rod (rod 145 instead of 128): the rod then
                               # passes between the sway pivots' front and rear bars at every MCP / curl
    B_LEAD = 11.0              # B' ahead of E about Q: the dorsal link's boss stays clear of the rod beside it
    A0 = -SIG / 2 + ROT
    Q = (-R_E * math.cos(math.radians(A0)), -R_E * math.sin(math.radians(A0)))
    PIPC = (0.0, L[0])

    # ---- curl linkage in the proximal's plane (x, z)
    @staticmethod
    def e_pt(k):
        u = _u(C.A0 + k)
        return (C.Q[0] + C.R_E * u[0], C.Q[1] + C.R_E * u[1])

    @staticmethod
    def b_pt(k):
        u = _u(C.A0 + C.B_LEAD + k)
        return (C.Q[0] + C.R_B * u[0], C.Q[1] + C.R_B * u[1])

    @staticmethod
    def m_pt(pip):
        u = _u(C.M0 + pip)
        return (C.PIPC[0] + C.R_M * u[0], C.PIPC[1] + C.R_M * u[1])

    @staticmethod
    def link_d():
        return math.dist(C.b_pt(0), C.m_pt(0))

    # ---- fixed points
    @staticmethod
    def horn_axis(i):
        """Servo axis (x, z) of horn i (0, 1: knuckle; 2: curl) and the horn direction at the straight pose."""
        d = _u(C.ROD_A)
        if i < 2:
            mid = (C.R_L / 2 + C.MID * d[0], C.R_L / 2 + C.MID * d[1])     # chord middle, moved along the rod
            k = (mid[0] - C.L_R * d[0], mid[1] - C.L_R * d[1])
            n = _u(C.ROD_A - 90.0)                              # horn arm at mid stroke, perpendicular to the rod
            return (k[0] + C.R_H * n[0], k[1] + C.R_H * n[1])
        d = _u(C.ROD_A3)
        e0, e1 = C.e_pt(0), C.e_pt(C.SIG)
        mid = ((e0[0] + e1[0]) / 2, (e0[1] + e1[1]) / 2)
        k = (mid[0] - C.L_R3 * d[0], mid[1] - C.L_R3 * d[1])
        n = _u(C.ROD_A3 + 90.0)                                  # the curl servo sits below / in front of its rod
        return (k[0] + C.R_H3 * n[0], k[1] + C.R_H3 * n[1])

    @staticmethod
    def target(i, sway, mcp, k):
        """World point (x, y, z) the rod of horn i holds: lug 0 (-Y), lug 1 (+Y), or E."""
        if i < 2:
            p = (C.R_L, (-C.Y_L, C.Y_L)[i], 0.0)
        else:
            e = C.e_pt(k)
            p = (e[0], 0.0, e[1])
        w = _rf(_rs(p, math.radians(sway)), math.radians(mcp))
        # a rod turns on a straight pin of its horn and slides along it (it floats: knuckle rods 0.7, curl rod 2.1), so
        # it stays in its plane and holds the target's (x, z) only
        return (w[0], (-C.Y_L, C.Y_L, 0.0)[i], w[2])

    @staticmethod
    def horn_pin(i, beta):
        ax = C.horn_axis(i)
        r = C.R_H if i < 2 else C.R_H3
        u = _u(C._beta0[i] + beta)
        return (ax[0] + r * u[0], (-C.Y_L, C.Y_L, 0.0)[i], ax[1] + r * u[1])

    @staticmethod
    def rod_len(i):
        return C.L_R if i < 2 else C.L_R3

    @staticmethod
    def _beta_of(i, sway, mcp, k, guess):
        t = C.target(i, sway, mcp, k)
        return fl3._root(lambda b: math.dist(C.horn_pin(i, math.degrees(b)), t) - C._len[i], math.radians(guess),
                         span=math.radians(12), n=24)

    @staticmethod
    def horns(sway, mcp, k, guess=None):
        """Inverse: horn angles (deg) for sway, MCP and crank angle k; continued from the straight pose."""
        n = max(2, int(max(abs(sway), abs(mcp), abs(k)) / 3))
        g = [0.0, 0.0, 0.0]
        for j in range(1, n + 1):
            for i in range(3):
                b = C._beta_of(i, sway * j / n, mcp * j / n, k * j / n, g[i])
                if b is None:
                    raise ValueError(f'C: rod {i} cannot reach at {sway}, {mcp}, {k} (step {j}/{n})')
                g[i] = math.degrees(b)
        return tuple(g)

    @staticmethod
    def pip_of_k(k):
        return _interp(C._pk, k)

    @staticmethod
    def k_of_pip(pip):
        return _inv(C._pk, pip)

    @staticmethod
    def pose(b, guess=(0.0, 0.0, 0.0)):
        """Forward: horn angles (deg) -> (sway, MCP, k) by Newton on the three rod lengths."""
        x = list(guess)
        for _ in range(40):
            def res(v):
                return [math.dist(C.horn_pin(i, b[i]), C.target(i, *v)) - C._len[i] for i in range(3)]
            r0 = res(x)
            if max(abs(q) for q in r0) < 1e-9:
                break
            J = []
            for j in range(3):
                v = list(x)
                v[j] += 1e-4
                J.append([(a - c0) / 1e-4 for a, c0 in zip(res(v), r0)])
            # solve J^T dx = -r0 (J is stored by column)
            A_ = [[J[j][i] for j in range(3)] + [-r0[i]] for i in range(3)]
            for p in range(3):
                q = max(range(p, 3), key=lambda t: abs(A_[t][p]))
                A_[p], A_[q] = A_[q], A_[p]
                for t in range(3):
                    if t != p:
                        m = A_[t][p] / A_[p][p]
                        A_[t] = [a - m * c0 for a, c0 in zip(A_[t], A_[p])]
            dx = [A_[i][3] / A_[i][i] for i in range(3)]
            sc = min(1.0, 8.0 / max(1e-9, max(abs(d) for d in dx)))
            x = [a + sc * d for a, d in zip(x, dx)]
        return tuple(x)

    # ---- interface used by the verifier: the pose joints (SWAY, MCP, CRANK) are driven, the horns follow
    @staticmethod
    def forward(sway, mcp, k):
        p = C.pip_of_k(k)
        return sway, mcp, p, dip_of_pip(p)

    @staticmethod
    def inverse(sway, mcp, pip):
        return sway, mcp, C.k_of_pip(pip)

    @staticmethod
    def path(cur, tgt):
        return [(0, 0.0), (1, tgt[1]), (2, tgt[2]), (0, tgt[0])]

    @staticmethod
    def report():
        out = {'crank pivot Q': tuple(round(v, 2) for v in C.Q), 'dorsal link': round(C.link_d(), 2)}
        kmax = C.k_of_pip(PIP_T)
        out['crank stroke for PIP 90'] = round(kmax, 1)
        out['E travel'] = round(math.dist(C.e_pt(0), C.e_pt(kmax)), 2)
        out['servo axes (x, z from the MCP)'] = [tuple(round(v, 1) for v in C.horn_axis(i)) for i in range(3)]
        corners = [(s, m, p) for s in (-SWAY_T, 0, SWAY_T) for m in (0, 45, MCP_T) for p in (0, 45, PIP_T)]
        hs = {cn: C.horns(cn[0], cn[1], C.k_of_pip(cn[2])) for cn in corners}
        for i in range(3):
            v = [h[i] for h in hs.values()]
            out[f'horn {i + 1} range'] = (round(min(v), 1), round(max(v), 1))
            assert max(v) - min(v) < 150, (i, v)
        for cn, h in hs.items():                      # the forward solve returns to every corner
            s, m, k = C.pose(h, (cn[0] * 0.8, cn[1] * 0.8, C.k_of_pip(cn[2]) * 0.8))
            assert abs(s - cn[0]) < 0.01 and abs(m - cn[1]) < 0.01 and abs(C.pip_of_k(k) - cn[2]) < 0.05, (cn, s, m, k)
        # coupling: horn 3 held where it is, the knuckle moved
        def pip_held(c0, c1):
            h0 = hs[c0]
            h1 = C.horns(c1[0], c1[1], C.k_of_pip(c0[2]))
            s, m, k = C.pose((h1[0], h1[1], h0[2]), (c1[0], c1[1], C.k_of_pip(c0[2])))
            return C.pip_of_k(max(min(k, C._pk[-1][0]), C._pk[0][0]))
        out['PIP when MCP goes 0->90, curl servo held, from PIP 0'] = round(pip_held((0, 0, 0), (0, MCP_T, 0)), 2)
        out['PIP when MCP goes 0->90, curl servo held, from PIP 45'] = round(pip_held((0, 0, 45), (0, MCP_T, 45)), 1)
        try:
            out['PIP when MCP goes 0->90, curl servo held, from PIP 90'] = round(pip_held((0, 0, PIP_T), (0, MCP_T, PIP_T)), 1)
        except ValueError as e:
            out['PIP when MCP goes 0->90, curl servo held, from PIP 90'] = f'out of the table ({e})'
        out['PIP when sway goes 0->20, curl servo held, from PIP 0 / 90'] = [
            round(pip_held((0, 0, p), (SWAY_T, 0, p)), 2) for p in (0, PIP_T)]
        assert abs(pip_held((0, 0, 0), (0, MCP_T, 0))) < 1.0
        # rod transmission: cos of the angle between the rod and the pin's travel, at both ends
        worst = 1.0
        for cn, h in hs.items():
            k = C.k_of_pip(cn[2])
            for i in range(3):
                kp, tp = C.horn_pin(i, h[i]), C.target(i, cn[0], cn[1], k)
                rod = [(a - c0) / C._len[i] for a, c0 in zip(tp, kp)]
                kp2 = C.horn_pin(i, h[i] + 0.1)
                dv = [a - c0 for a, c0 in zip(kp2, kp)]
                n_ = math.sqrt(sum(a * a for a in dv))
                worst = min(worst, abs(sum(a * c0 for a, c0 in zip(rod, dv)) / n_))
        out['worst horn-to-rod transmission (cos), 27 poses'] = round(worst, 2)
        assert worst > 0.4, worst
        # the curl rod against E's travel on the crank (E moves on an arc in the proximal, which flexes 90 deg)
        tw = {}
        for cn, h in hs.items():
            k = C.k_of_pip(cn[2])
            kp, tp = C.horn_pin(2, h[2]), C.target(2, cn[0], cn[1], k)
            tp2 = C.target(2, cn[0], cn[1], k + 0.1)
            dv = [a - c0 for a, c0 in zip(tp2, tp)]
            n_ = math.sqrt(sum(a * a for a in dv))
            tw[cn] = abs(sum((a - c0) / C.L_R3 * d for a, c0, d in zip(tp, kp, dv)) / n_)
        wk = min(tw, key=tw.get)
        out['worst curl-rod-to-crank transmission (cos), 27 poses'] = (round(tw[wk], 2), wk)
        out['curl-rod-to-crank transmission at MCP 0: PIP 0 / 45 / 90'] = [round(tw[(0, 0, p)], 2) for p in (0, 45, PIP_T)]
        out['curl-rod-to-crank transmission at MCP 90: PIP 0 / 45 / 90'] = [round(tw[(0, MCP_T, p)], 2) for p in (0, 45, PIP_T)]
        assert tw[wk] > 0.25, tw[wk]
        # forces by virtual work (stall, ideal)
        def tipw(s, m, p):
            x, z = tip_xz(0, p, dip_of_pip(p))
            return _rf(_rs((x, 0.0, z), math.radians(s)), math.radians(m))

        def force(cn, which):
            d = 0.25
            lo = list(cn)
            hi = list(cn)
            lo[which] -= d
            hi[which] += d
            h0 = C.horns(lo[0], lo[1], C.k_of_pip(max(lo[2], 0.0)))
            h1 = C.horns(hi[0], hi[1], C.k_of_pip(hi[2]))
            work = sum(abs(math.radians(a - c0)) for a, c0 in zip(h1, h0)) * STALL
            return work / (math.dist(tipw(*lo), tipw(*hi)) / 1000)
        out['tip force MCP (stall N, both knuckle servos) at MCP 0 / 45 / 90'] = [round(force((0, m, 0), 1), 1) for m in (1, 45, 89)]
        out['tip force sway (stall N) at MCP 0 / 90'] = [round(force((0, m, 0), 0), 1) for m in (0, MCP_T)]
        out['tip force curl (stall N) at PIP 10 / 45 / 80, MCP 0'] = [round(force((0, 0, p), 2), 1) for p in (10, 45, 80)]
        out['MCP lost motion (deg): 2 ball ends at 11'] = round(math.degrees(2 * PLAY / C.R_L), 1)
        out['sway lost motion (deg): 2 ball ends at 11.5 x 0.71'] = round(math.degrees(2 * PLAY / (C.Y_L * 0.71)), 1)
        out['PIP lost motion (deg): rod (2) at 6 + link (2) at 9.3'] = round(
            math.degrees(2 * PLAY / C.R_E) * PIP_T / kmax + math.degrees(2 * PLAY / C.R_M), 1)
        out['crank arm to B'] = round(C.R_B, 2)
        return out


def _c_init():
    C._beta0 = [C.ROD_A + 90.0, C.ROD_A + 90.0, C.ROD_A3 - 90.0]      # axis -> pin at mid stroke
    C._len = [C.L_R, C.L_R, C.L_R3]
    # horn directions at the straight pose: solve each rod at (0, 0, 0) from the mid-stroke direction
    for i in range(3):
        b = C._beta_of(i, 0, 0, 0, 0.0)
        b = b if b is not None else fl3._root(lambda q: math.dist(C.horn_pin(i, math.degrees(q)), C.target(i, 0, 0, 0)) - C._len[i],
                                              0.0, span=math.radians(80), n=160)
        C._beta0[i] += math.degrees(b)
    ld = C.link_d()

    def step(k, g):
        b = C.b_pt(k)
        return fl3._root(lambda t: math.dist(b, C.m_pt(math.degrees(t))) - ld, g)
    C._pk = [(x, math.degrees(v)) for x, v in _table(step, -3.0, 80.0, 0.25, 0.0)]


_c_init()


# ---------------------------------------------------------------- lane concepts (2026-12-05: one finger of a hand)
class Lane:
    """Differential knuckle + centre curl rod for a finger that has neighbours: everything inside one lane (pitch).

    Coordinates from the MCP centre O (x, y, z). AmazingHand's knuckle order: the fork turns on the frame about X
    (sway, + turns +Z toward +Y), the proximal turns in the fork about the fork's Y axis (flexion, + turns +Z toward
    -X). Three SCS0009 stand on edge below the knuckle (12.1 wide, output axes along X, pointing to the palm), so each
    horn turns in a YZ plane and its pin pushes a rod up along Z. The rods have ball ends (hourglass bores on straight
    pins): true 3-D lengths here.
      rod 0 / 1  horn 0 / 1 -> lug on the proximal at y = -Y_L / +Y_L, R_L from the flexion axis on the palm side
                 (same way = flexion, pull = flex; opposite = sway)
      rod 2      horn 2 -> E on the bell crank (old concept C's curl path: crank pivot Q on the proximal, E at O when
                 the finger is straight, dorsal link B' -> ear M1' on the middle)
    Horn angle beta: 0 at the straight pose, + as the CAD joint (about -X: the pin goes from +Z toward +Y)."""

    def __init__(self, name, servos, R_L=7.5, PHI0=135.0, Y_L=8.3, R_E=6.0, SIG=50.0, R_M=9.3, M0=-35.0, ROT=-43.0,
                 B_LEAD=11.0, pitch=22.0):
        self.name, self.S = name, servos
        self.R_L, self.PHI0, self.Y_L = R_L, PHI0, Y_L
        self.R_E, self.SIG, self.R_M, self.M0, self.ROT, self.B_LEAD = R_E, SIG, R_M, M0, ROT, B_LEAD
        self.R_B = R_M * math.sqrt(2) / (2 * math.sin(math.radians(SIG / 2)))
        self.A0 = -SIG / 2 + ROT
        self.Q = (-R_E * math.cos(math.radians(self.A0)), -R_E * math.sin(math.radians(self.A0)))
        self.PIPC = (0.0, L[0])
        self.pitch = pitch
        ld = self.link_d()

        def step(k, g):
            b = self.b_pt(k)
            return fl3._root(lambda t: math.dist(b, self.m_pt(math.degrees(t))) - ld, g)
        self._pk = [(x, math.degrees(v)) for x, v in _table(step, -3.0, 80.0, 0.25, 0.0)]
        self.kmax = self.k_of_pip(PIP_T)
        # rod lengths from the mid pose (MCP 45: the lugs straight in front of the axis; crank at half stroke)
        self.MID = (0.0, MCP_T / 2, self.kmax / 2)
        self._len = [math.dist(self._pin_abs(i, 0.0), self.target(i, *self.MID)) for i in range(3)]
        # horn angles (from mid) at the straight pose, continued from the mid pose
        a = [0.0, 0.0, 0.0]
        n = 15
        for j in range(1, n + 1):
            u = 1 - j / n
            for i in range(3):
                r = self._solve(i, self.target(i, 0.0, self.MID[1] * u, self.MID[2] * u), a[i])
                assert r is not None, (name, i, j)
                a[i] = r
        self._a0 = a

    # ---- curl linkage in the proximal's plane (x, z)
    def e_pt(self, k):
        u = _u(self.A0 + k)
        return (self.Q[0] + self.R_E * u[0], self.Q[1] + self.R_E * u[1])

    def b_pt(self, k):
        u = _u(self.A0 + self.B_LEAD + k)
        return (self.Q[0] + self.R_B * u[0], self.Q[1] + self.R_B * u[1])

    def m_pt(self, pip):
        u = _u(self.M0 + pip)
        return (self.PIPC[0] + self.R_M * u[0], self.PIPC[1] + self.R_M * u[1])

    def link_d(self):
        return math.dist(self.b_pt(0), self.m_pt(0))

    def pip_of_k(self, k):
        return _interp(self._pk, k)

    def k_of_pip(self, pip):
        return _inv(self._pk, pip)

    # ---- rods
    def lug(self, i):
        u = _u(self.PHI0)
        return (self.R_L * u[0], (-self.Y_L, self.Y_L)[i], self.R_L * u[1])

    def target(self, i, sway, mcp, k):
        """World point the rod of horn i holds (proximal frame -> flexion -> sway)."""
        if i < 2:
            p = self.lug(i)
        else:
            e = self.e_pt(k)
            p = (e[0], 0.0, e[1])
        return _rs(_rf(p, math.radians(mcp)), math.radians(sway))

    def _pin_abs(self, i, a):
        """Horn pin with the horn a deg from its mid-stroke direction (same sense as the CAD joint)."""
        s = self.S[i]
        u = _u(s['mid'] - a)                        # (y, z): deg from +Y toward +Z
        return (s['xe'], s['y'] + s['r'] * u[0], s['z'] + s['r'] * u[1])

    def horn_pin(self, i, beta):
        return self._pin_abs(i, self._a0[i] + beta)

    def rod_len(self, i):
        return self._len[i]

    def _solve(self, i, t, guess):
        r = fl3._root(lambda b: math.dist(self._pin_abs(i, math.degrees(b)), t) - self._len[i], math.radians(guess),
                      span=math.radians(12), n=24)
        return None if r is None else math.degrees(r)

    def horns(self, sway, mcp, k):
        """Inverse: horn angles (deg from straight) for sway, MCP and crank angle k; continued from the straight pose."""
        n = max(2, int(max(abs(sway), abs(mcp), abs(k)) / 3))
        g = list(self._a0)
        for j in range(1, n + 1):
            for i in range(3):
                b = self._solve(i, self.target(i, sway * j / n, mcp * j / n, k * j / n), g[i])
                if b is None:
                    raise ValueError(f'{self.name}: rod {i} cannot reach at {sway}, {mcp}, {k} (step {j}/{n})')
                g[i] = b
        return tuple(a - a0 for a, a0 in zip(g, self._a0))

    def pose(self, b, guess=(0.0, 0.0, 0.0)):
        """Forward: horn angles (deg) -> (sway, MCP, k) by Newton on the three rod lengths."""
        x = list(guess)
        for _ in range(40):
            def res(v):
                return [math.dist(self.horn_pin(i, b[i]), self.target(i, *v)) - self._len[i] for i in range(3)]
            r0 = res(x)
            if max(abs(q) for q in r0) < 1e-9:
                break
            J = []
            for j in range(3):
                v = list(x)
                v[j] += 1e-4
                J.append([(a - c0) / 1e-4 for a, c0 in zip(res(v), r0)])
            A_ = [[J[j][i] for j in range(3)] + [-r0[i]] for i in range(3)]
            for p in range(3):
                q = max(range(p, 3), key=lambda t: abs(A_[t][p]))
                A_[p], A_[q] = A_[q], A_[p]
                for t in range(3):
                    if t != p:
                        m = A_[t][p] / A_[p][p]
                        A_[t] = [a - m * c0 for a, c0 in zip(A_[t], A_[p])]
            dx = [A_[i][3] / A_[i][i] for i in range(3)]
            sc = min(1.0, 8.0 / max(1e-9, max(abs(d) for d in dx)))
            x = [a + sc * d for a, d in zip(x, dx)]
        return tuple(x)

    # ---- interface used by the verifier: the pose joints (SWAY, MCP, CRANK) are driven, the horns follow
    def forward(self, sway, mcp, k):
        p = self.pip_of_k(k)
        return sway, mcp, p, dip_of_pip(p)

    def inverse(self, sway, mcp, pip):
        return sway, mcp, self.k_of_pip(pip)

    @staticmethod
    def path(cur, tgt):
        return [(0, 0.0), (1, tgt[1]), (2, tgt[2]), (0, tgt[0])]

    # ---- sway envelope
    SWAY_FULL_TO, SWAY_AT_90 = 20.0, 8.0

    def sway_max(self, mcp):
        """Sway allowed at this MCP angle (deg): full up to SWAY_FULL_TO, then linear down to SWAY_AT_90 at MCP 90.
        The curl rod stays in the palm's plane while the knuckle sways round it, so it needs a wedge of +-sway inside
        the knuckle, and the deeper it runs through the knuckle (MCP up, curled) the less sway fits. With the sway
        axis first, sway at MCP 90 is a twist of the finger anyway; a human MCP cannot abduct when flexed either."""
        if mcp <= self.SWAY_FULL_TO:
            return SWAY_T
        return SWAY_T + (self.SWAY_AT_90 - SWAY_T) * (mcp - self.SWAY_FULL_TO) / (MCP_T - self.SWAY_FULL_TO)

    # ---- neighbours
    def sway_gap_limit(self, width=18.0, length=TIP, other=0.0):
        """Largest sway (deg) of a straight finger toward a straight neighbour that is swayed `other` deg the same way,
        before the two side faces meet (box fingers `width` wide, pivots `pitch` apart)."""
        def gap(s):
            a, b = math.radians(s), math.radians(other)
            # this finger's near edge and the neighbour's facing edge, sampled along the fingers
            return min((self.pitch - width / 2 * math.cos(b) + z * math.sin(b)) - (width / 2 * math.cos(a) + z * math.sin(a))
                       - 0.0 for z in (0.0, length / 2, length))
        lo, hi = other, other + 30.0
        for _ in range(50):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if gap(mid) > 0 else (lo, mid)
        return lo

    def report(self):
        out = {'crank pivot Q': tuple(round(v, 2) for v in self.Q), 'dorsal link': round(self.link_d(), 2),
               'crank stroke for PIP 90': round(self.kmax, 1),
               'E travel': round(math.dist(self.e_pt(0), self.e_pt(self.kmax)), 2),
               'rod lengths (lug -Y, lug +Y, curl)': [round(v, 2) for v in self._len],
               'horn direction at straight (deg from mid)': [round(v, 1) for v in self._a0]}
        corners = [(s, m, p) for s in (-SWAY_T, 0, SWAY_T) for m in (0, 45, MCP_T) for p in (0, 45, PIP_T)]
        hs = {cn: self.horns(cn[0], cn[1], self.k_of_pip(cn[2])) for cn in corners}
        for i in range(3):
            v = [h[i] + self._a0[i] for h in hs.values()]
            out[f'horn {i} range about mid stroke'] = (round(min(v), 1), round(max(v), 1))
            assert max(abs(q) for q in v) < 65, (i, v)
        for cn, h in hs.items():                      # the forward solve returns to every corner
            s, m, k = self.pose(h, (cn[0] * 0.8, cn[1] * 0.8, self.k_of_pip(cn[2]) * 0.8))
            assert abs(s - cn[0]) < 0.01 and abs(m - cn[1]) < 0.01 and abs(self.pip_of_k(k) - cn[2]) < 0.05, (cn, s, m, k)

        def pip_held(c0, c1):
            h0 = hs[c0]
            h1 = self.horns(c1[0], c1[1], self.k_of_pip(c0[2]))
            s, m, k = self.pose((h1[0], h1[1], h0[2]), (c1[0], c1[1], self.k_of_pip(c0[2])))
            return self.pip_of_k(max(min(k, self._pk[-1][0]), self._pk[0][0]))
        for p in (0, 45, PIP_T):
            try:
                out[f'PIP when MCP goes 0->90, curl servo held, from PIP {p}'] = round(pip_held((0, 0, p), (0, MCP_T, p)), 1)
            except ValueError as e:
                out[f'PIP when MCP goes 0->90, curl servo held, from PIP {p}'] = f'out of the table ({e})'
        out['PIP when sway goes 0->20, curl servo held, from PIP 0 / 90'] = [
            round(pip_held((0, 0, p), (SWAY_T, 0, p)), 2) for p in (0, PIP_T)]
        assert abs(pip_held((0, 0, 0), (0, MCP_T, 0))) < 1.0
        # transmission: cos of the angle between each rod and its pin's travel (horn end), and the curl rod against E's
        # travel on the crank
        worst, tw, tilt = 1.0, {}, [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]]
        for cn, h in hs.items():
            k = self.k_of_pip(cn[2])
            for i in range(3):
                kp, tp = self.horn_pin(i, h[i]), self.target(i, cn[0], cn[1], k)
                rod = [(a - c0) / self._len[i] for a, c0 in zip(tp, kp)]
                kp2 = self.horn_pin(i, h[i] + 0.1)
                dv = [a - c0 for a, c0 in zip(kp2, kp)]
                n_ = math.sqrt(sum(a * a for a in dv))
                worst = min(worst, abs(sum(a * c0 for a, c0 in zip(rod, dv)) / n_))
                # rod tilt out of the plane square to each pin: horn pin along X; lug / E pin along the fork's Y
                tilt[i][0] = max(tilt[i][0], math.degrees(math.asin(abs(rod[0]))))
                ypin = _rs((0.0, 1.0, 0.0), math.radians(cn[0]))
                tilt[i][1] = max(tilt[i][1], math.degrees(math.asin(abs(sum(a * c0 for a, c0 in zip(rod, ypin))))))
            kp, tp = self.horn_pin(2, h[2]), self.target(2, cn[0], cn[1], k)
            tp2 = self.target(2, cn[0], cn[1], k + 0.1)
            dv = [a - c0 for a, c0 in zip(tp2, tp)]
            n_ = math.sqrt(sum(a * a for a in dv))
            tw[cn] = abs(sum((a - c0) / self._len[2] * d for a, c0, d in zip(tp, kp, dv)) / n_)
        out['worst horn-to-rod transmission (cos), 27 poses'] = round(worst, 2)
        assert worst > 0.4, worst
        wk = min(tw, key=tw.get)
        out['worst curl-rod-to-crank transmission (cos), 27 poses'] = (round(tw[wk], 2), wk)
        out['curl-rod-to-crank transmission at MCP 0: PIP 0 / 45 / 90'] = [round(tw[(0, 0, p)], 2) for p in (0, 45, PIP_T)]
        out['curl-rod-to-crank transmission at MCP 90: PIP 0 / 45 / 90'] = [round(tw[(0, MCP_T, p)], 2) for p in (0, 45, PIP_T)]
        assert tw[wk] > 0.25, tw[wk]
        out['largest rod tilt on its pins (deg): [horn end, finger end] per rod'] = [[round(v, 1) for v in t] for t in tilt]
        self.tilt = tilt

        def tipw(s, m, p):
            x, z = tip_xz(0, p, dip_of_pip(p))
            return _rs(_rf((x, 0.0, z), math.radians(m)), math.radians(s))

        def force(cn, which):
            d = 0.25
            lo = list(cn)
            hi = list(cn)
            lo[which] -= d
            hi[which] += d
            h0 = self.horns(lo[0], lo[1], self.k_of_pip(max(lo[2], 0.0)))
            h1 = self.horns(hi[0], hi[1], self.k_of_pip(hi[2]))
            work = sum(abs(math.radians(a - c0)) for a, c0 in zip(h1, h0)) * STALL
            return work / (math.dist(tipw(*lo), tipw(*hi)) / 1000)
        out['tip force MCP (stall N, both knuckle servos) at MCP 0 / 45 / 90'] = [round(force((0, m, 0), 1), 1) for m in (1, 45, 89)]
        out['tip force sway (stall N) at MCP 0 / 45 (at MCP 90 sway is a twist: no tip travel)'] = [round(force((0, m, 0), 0), 1) for m in (0, 45)]
        out['tip force curl (stall N) at PIP 10 / 45 / 80, MCP 0'] = [round(force((0, 0, p), 2), 1) for p in (10, 45, 80)]
        out['MCP lost motion (deg): 2 ball ends at R_L'] = round(math.degrees(2 * PLAY / self.R_L), 1)
        out['sway lost motion (deg): 2 ball ends at Y_L'] = round(math.degrees(2 * PLAY / self.Y_L), 1)
        out['PIP lost motion (deg): rod (2) at R_E + link (2) at R_M'] = round(
            math.degrees(2 * PLAY / self.R_E) * PIP_T / self.kmax + math.degrees(2 * PLAY / self.R_M), 1)
        out['rod force at stall (N): knuckle, curl'] = [round(STALL / (self.S[0]['r'] / 1000), 1), round(STALL / (self.S[2]['r'] / 1000), 1)]
        out['sway of a straight finger toward a straight neighbour before the sides meet (deg)'] = round(self.sway_gap_limit(), 2)
        return out


# C2: three servos in single file under the knuckle (22 mm lane). D: AmazingHand's pair side by side + the curl servo
# above them (shorter palm and rods, wider lane).
XE_C2 = (-4.3, -4.3, -0.3)
C2 = Lane('C2', [dict(y=2.0, z=-88.0, r=9.8, mid=180.0, xe=XE_C2[0]),      # horn 0 -> lug -Y (lowest servo, arm toward -Y)
                 dict(y=-2.0, z=-55.0, r=9.8, mid=0.0, xe=XE_C2[1]),       # horn 1 -> lug +Y (middle servo, arm toward +Y)
                 dict(y=3.0, z=-22.0, r=4.0, mid=180.0, xe=XE_C2[2])],     # horn 2 -> E (top servo)
          pitch=22.0)

# C3 (user 2026-12-05: "leave some space between the fingers, so place some servos next to each other? the palm is
# now too high"): two columns of servos, brick pattern. Column +Y: curl servo on top, knuckle servo 0 under it;
# column -Y: knuckle servo 1 half a servo lower than the curl servo. Both knuckle horns point inward and cross the
# centre line at different heights (16.5 apart: horn 0's sweep stays 1.9 under horn 1's hub).
XE_C3 = (-4.3, -4.3, -0.3)
C3 = Lane('C3', [dict(y=6.2, z=-55.0, r=10.5, mid=180.0, xe=XE_C3[0]),     # horn 0 -> lug -Y (column +Y, bottom); r 10.5:
                 #                                 its rod passes horn 1's rod eye, and the pin must stay left of it
                 dict(y=-6.2, z=-38.5, r=9.8, mid=0.0, xe=XE_C3[1]),       # horn 1 -> lug +Y (column -Y)
                 dict(y=6.2, z=-22.0, r=6.5, mid=180.0, xe=XE_C3[2])],     # horn 2 -> E (column +Y, top)
          Y_L=8.5, pitch=28.0)

SERVO = dict(t=12.1, body=23.3, tabs=32.5, along=28.45, top=10.55, bot=21.95)   # SCS0009; top / bot: tab tips from the output axis


def packing_study():
    """Palm height against lane width for three SCS0009 per finger (arithmetic on the servo box with C2's clearances:
    0.2 round a servo, 1.05 walls, first output axis 22 under the knuckle axis, frame 6.5 above the knuckle axis and
    2 under the lowest tab). Buckling: Euler, pinned, PETG 2100 MPa, 2.4 x 2.8 bar, the longer knuckle rod."""
    t, top, bot, first, over, under = SERVO['t'], SERVO['top'], SERVO['bot'], 22.0, 6.5, 2.0
    step = top + bot + 0.5                       # 33: two servos in one column
    col = t + 0.4                                # 12.5: two columns
    wall = 2 * 1.05
    rows = [
        ('1 x 3 single file (C2)', 21.5, 22.0, first + 2 * step + bot + under + over, 47, (88, 55, 25), 'built: the knuckle (21.5) is the widest part'),
        ('2 columns, brick: curl + knuckle | knuckle (C3)', 2 * col + wall, 28.0, first + step + bot + under + over, 47, (55, 38, 25),
         'horns point inward and cross at different heights'),
        ('2 columns, pair level under a centred curl servo', 2 * col + wall, 28.0, first + step + 12.0 + bot + under + over, 47, (67, 55, 25),
         'crossing horns at one height collide: 12 mm stagger, so taller than the brick'),
        ('pair side by side, horns outward (AmazingHand) + curl on top', 2 * (t / 2 + 0.2 + 7.0 + 2.6) + 0.6, 33.0, first + step + bot + under + over, 47, (55, 55, 25),
         'same height as the brick, 5 mm more pitch; horn radius 7 at most'),
        ('3 side by side', 3 * col + wall, 40.0, first + bot + under + over, 47, (25, 25, 25), 'lowest palm; pitch far over AmazingHand'),
        ('3 lying across the lane, stacked', SERVO['tabs'] + 0.4 + wall, 35.0, 16.0 + 2 * col + t / 2 + under + over, 47, (41, 29, 16),
         'output axis 5.7 off the lane centre: rods lean; pitch over AmazingHand'),
        ('2 in file + curl servo behind them (two deep)', 21.5, 22.0, first + step + bot + under + over, 78, (55, 22, 60),
         'human pitch but 78 deep; the curl rod has to come round the sway journal'),
    ]
    out = []
    E, I = 2100.0, 2.8 * 2.4 ** 3 / 12
    for name, lane, pitch, palm, depth, rods, note in rows:
        out.append(dict(layout=name, lane=round(lane, 1), pitch=pitch, palm=round(palm, 1), depth=depth,
                        hand4=round(3 * pitch + lane), finger_gap=round(pitch - 18.0, 1), rods=rods,
                        buckling_N=round(math.pi ** 2 * E * I / max(rods[:2]) ** 2), note=note))
    return out


if __name__ == '__main__':
    fl3.check()
    for n, cls in (('A', A), ('B', B), ('C', C), ('C2', C2), ('C3', C3)):
        print(f'== concept {n}')
        for k, v in cls.report().items():
            print(f'   {k}: {v}')
    print('== packing study')
    for r_ in packing_study():
        print('  ', r_)
