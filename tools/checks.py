#!/usr/bin/env python3
"""Hand-formula strength and stiffness checks for printed parts (pure Python + numpy, no SolidCraft).

    python3 tools/checks.py --selftest        textbook cases with known answers; last line "selftest: N/N PASS"

Units: N, mm, MPa (N/mm2), strain as a fraction. Material values come from tools/materials.py (materials.json); every
check that needs one takes mat= and dir= (see materials.py: 'XY', 'Z', 'XY-perimeter', 'XY-skin45') and source=
('design' = fitted if measured, else data sheet; 'tds'; 'legacy').

What each check assumes (state it next to any number taken from here):
  snap_strain      Bayer cantilever snap-fit formula y = K eps L^2 / t (small deflection, linear elastic, root strain).
  lewis_bending    Lewis tooth bending, full load at the tooth tip on one tooth (no contact-ratio sharing): conservative
                   for printed gears; no wear, no heat, no fatigue factor.
  pin_bearing      mean projected bearing stress F / (d t); allowable = tensile strength (assumed: compressive >= tensile
                   for PLA / PETG; no TDS value).
  pin_shear        mean shear F / (n pi d^2 / 4); allowable = tensile strength / sqrt(3) (von Mises; assumed).
  cantilever       Euler-Bernoulli, small slopes (< ~10 deg). cantilever_large = elastica (exact for an inextensible
                   Euler-Bernoulli beam at any slope) under a dead vertical load at s = a plus optional self-weight w.
  from_load_case   reads a SolidCraft 0.70 motion.load_case result; forces are what the neighbour puts on the part, in
                   part axes, moments about the interface frame origin. A closed loop of joints is statically
                   indeterminate: the solver's split is one of many (min-norm): such numbers are flagged, not for FOS.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:   # appended, so a caller's own modules (fit_coupons/tools) are never shadowed
    sys.path.append(HERE)
import materials as M  # noqa: E402

G = 9.80665e-3   # N per gram

# ---------------------------------------------------------------- snap fits
# Bayer MaterialScience, "Snap-Fit Joints for Plastics - A Design Guide" (2000), cantilever deflection table:
#   y = K * eps * L^2 / t     (t = thickness at the root, in the bending direction)
#   type 1 constant rectangular section                       K = 0.67 (exactly 2/3 from beam theory)
#   type 2 thickness tapers linearly to t/2 at the hook       K = 1.09
#   type 3 width tapers linearly to b/4 at the hook           K = 0.86
# NOTE: type 3 tapers the WIDTH to one quarter; it is not a thickness taper to 3/4 t. 'taper_quarter' is kept as an
# alias of 'width_quarter' only because the plan text used that name. The self-test re-derives each K by integrating
# the tapered beam.
SNAP_K = {'rect': 2.0 / 3.0, 'taper_half': 1.09, 'width_quarter': 0.86, 'taper_quarter': 0.86}


def snap_strain(y, t, L, shape='rect'):
    """Root strain of a cantilever snap arm deflected y at its hook: eps = y t / (K L^2).
    rect: eps = 1.5 y t / L^2 (the repo's barb form 3 delta c / L^2 with c = t/2)."""
    if shape not in SNAP_K:
        raise ValueError(f'shape {shape!r}: use one of {tuple(SNAP_K)}')
    if L <= 0 or t <= 0:
        raise ValueError('L and t must be > 0')
    return y * t / (SNAP_K[shape] * L * L)


def snap_check(y, t, L, mat, dir='XY', shape='rect', source='design'):
    """eps vs materials.eps_allow(mat, dir) (the repeated-flexing design limit: decides fos / ok). Returns {eps,
    eps_allow, fos, ok, eps_crack_oneoff, fos_crack_oneoff}; the last two are extra information only (the v4 snap
    ladder's crack strain after one 60 s hold, None until measured) and never change ok."""
    eps = snap_strain(y, t, L, shape)
    ea = M.eps_allow(mat, dir, source=source)
    fos = ea / eps if eps > 0 else math.inf
    try:
        ec = M.eps_crack_oneoff(mat, dir)
    except KeyError:
        ec = None
    return {'eps': eps, 'eps_allow': ea, 'fos': fos, 'ok': fos >= 1.0, 'shape': shape, 'mat': mat, 'dir': dir,
            'eps_crack_oneoff': ec, 'fos_crack_oneoff': (ec / eps if eps > 0 else math.inf) if ec is not None else None}


# ---------------------------------------------------------------- gears
# Lewis form factor Y, 20 deg pressure angle, full-depth teeth (Shigley's Mechanical Engineering Design, Table 14-2).
LEWIS_Y_20 = [(12, 0.245), (13, 0.261), (14, 0.277), (15, 0.290), (16, 0.296), (17, 0.303), (18, 0.309), (19, 0.314),
              (20, 0.322), (21, 0.328), (22, 0.331), (24, 0.337), (26, 0.346), (28, 0.353), (30, 0.359), (34, 0.371),
              (38, 0.384), (43, 0.397), (50, 0.409), (60, 0.422), (75, 0.435), (100, 0.447), (150, 0.460),
              (300, 0.472), (400, 0.480)]
LEWIS_Y_RACK = 0.485


def lewis_Y(z, pressure_angle=20):
    """Lewis form factor, linear interpolation in the table (z 12 .. 400; above 400 the 400 value, rack 0.485)."""
    if pressure_angle != 20:
        raise ValueError('only the 20 deg full-depth table is stored')
    zs = [a for a, _ in LEWIS_Y_20]
    if z < zs[0]:
        raise ValueError(f'z {z} below the table (12); the repo rule is z >= 17')
    if z >= zs[-1]:
        return LEWIS_Y_20[-1][1]
    return float(np.interp(z, zs, [b for _, b in LEWIS_Y_20]))


def lewis_bending(Ft, b, m, z, pressure_angle=20, Kv=1.0, mat=None, dir='XY', source='design'):
    """Tooth root bending stress sigma = Kv Ft / (b m Y) (Ft tangential load at the pitch circle, b face width, m module;
    consistent units). Kv: velocity factor (1.0 for slow hand-driven or servo gears). With mat: FOS vs the material's
    bending strength in dir (teeth of a gear printed flat bend in the layer plane: dir 'XY')."""
    Y = lewis_Y(z, pressure_angle)
    sigma = Kv * Ft / (b * m * Y)
    out = {'sigma': sigma, 'Y': Y}
    if mat is not None:
        s = M.strength(mat, dir, 'bending', source=source)
        out.update(strength=s, fos=s / sigma if sigma > 0 else math.inf)
    return out


def gear_Ft(torque_Nmm, m, z):
    """Tangential load at the pitch circle (N) from a torque (N mm): Ft = 2 T / (m z)."""
    return 2.0 * torque_Nmm / (m * z)


# ---------------------------------------------------------------- pins
def pin_bearing(F, d, t):
    """Mean bearing stress F / (d t) (MPa) of a pin of diameter d in a hole of length t."""
    return F / (d * t)


def pin_shear(F, d, n_planes=1):
    """Mean shear stress F / (n pi d^2 / 4) (MPa)."""
    return F / (n_planes * math.pi * d * d / 4.0)


def pin_check(F, d, t, mat, dir='XY', n_planes=1, source='design'):
    """Bearing (vs tensile strength) and shear (vs tensile / sqrt 3) FOS. dir = the layer direction of the loaded
    section: a pin printed lying flat is sheared in its layer plane ('XY'); a pin printed standing is sheared across
    its layers ('Z')."""
    st = M.strength(mat, dir, 'tensile', source=source)
    sb, ss = pin_bearing(F, d, t), pin_shear(F, d, n_planes)
    return {'bearing': sb, 'fos_bearing': st / sb if sb > 0 else math.inf,
            'shear': ss, 'fos_shear': st / math.sqrt(3) / ss if ss > 0 else math.inf, 'strength_tensile': st}


# ---------------------------------------------------------------- cantilevers
def cantilever(F, L, b, t, E):
    """Linear cantilever, point load F at the tip, rectangular b x t (t in the bending direction).
    delta = F L^3 / (3 E I), theta = F L^2 / (2 E I), sigma_root = 6 F L / (b t^2)."""
    I = b * t ** 3 / 12.0
    sig = 6.0 * F * L / (b * t * t)
    return {'delta': F * L ** 3 / (3 * E * I), 'theta': F * L * L / (2 * E * I), 'sigma_root': sig,
            'eps_root': sig / E, 'M_root': F * L, 'I': I}


def line_weight(b, t, mat, path=None):
    """Self-weight per length (N/mm) of a solid b x t strip of mat."""
    return M.density(mat, path) * 1e-3 * b * t * G


def _elastica_run(k0, L, EI, F, w, a, n):
    """RK4 along the arc: theta' = kappa, EI kappa' = -V(s) cos theta, V(s) = F [s <= a] + w (L - s).
    Integrated in two segments [0, a] and [a, L] so the step in V at the load point never falls inside a step
    (inside one it drops RK4 to first order)."""
    th, k, x, y = 0.0, k0, 0.0, 0.0
    ya = None
    n1 = max(1, round(n * a / L)) if a < L else n
    for s0, s1, Fseg, m in ((0.0, a, F, n1), (a, L, 0.0, n - n1)):
        if s0 > 0 and ya is None:
            ya = y
        if m <= 0 or s1 <= s0:
            continue
        h = (s1 - s0) / m

        def f(si, th_, k_):
            return k_, -(Fseg + w * (L - si)) * math.cos(th_) / EI, math.cos(th_), math.sin(th_)

        for i in range(m):
            s = s0 + i * h
            a1 = f(s, th, k)
            a2 = f(s + h / 2, th + h / 2 * a1[0], k + h / 2 * a1[1])
            a3 = f(s + h / 2, th + h / 2 * a2[0], k + h / 2 * a2[1])
            a4 = f(s + h, th + h * a3[0], k + h * a3[1])
            th += h / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
            k += h / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
            x += h / 6 * (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2])
            y += h / 6 * (a1[3] + 2 * a2[3] + 2 * a3[3] + a4[3])
    return th, k, x, y, (y if ya is None else ya)


def cantilever_large(F, L, b, t, E, w=0.0, a=None, n=200):
    """Elastica of a cantilever clamped horizontal at s = 0, dead vertical load F at arc length a (default the tip L)
    plus self-weight w (N/mm, e.g. line_weight()). Shooting on the root curvature (bisection; the root moment of the
    bent beam is below the linear one, so kappa0 lies in (0, kappa_linear]).
    Returns delta (vertical deflection of the tip), delta_a (at the load point s = a), delta_x (tip moves in by), theta (tip slope, rad), M_root,
    sigma_root, eps_root, and the linear values for comparison."""
    a = L if a is None else a
    if not 0 < a <= L:
        raise ValueError('load position a must be in (0, L]')
    I = b * t ** 3 / 12.0
    EI = E * I
    m_lin = F * a + w * L * L / 2.0
    hi = m_lin / EI
    if hi == 0:
        return {'delta': 0.0, 'delta_a': 0.0, 'delta_x': 0.0, 'theta': 0.0, 'M_root': 0.0, 'sigma_root': 0.0, 'eps_root': 0.0}
    lo = 0.0
    for _ in range(60):   # residual kappa(L) is increasing in kappa0: negative at 0, >= 0 at the linear bound
        mid = 0.5 * (lo + hi)
        if _elastica_run(mid, L, EI, F, w, a, n)[1] < 0:
            lo = mid
        else:
            hi = mid
    k0 = 0.5 * (lo + hi)
    th, _, x, y, ya = _elastica_run(k0, L, EI, F, w, a, n)
    Mr = EI * k0
    lin_d = F * a * a * (3 * L - a) / (6 * EI) + w * L ** 4 / (8 * EI)
    lin_th = F * a * a / (2 * EI) + w * L ** 3 / (6 * EI)
    return {'delta': y, 'delta_a': ya, 'delta_x': L - x, 'theta': th, 'M_root': Mr, 'sigma_root': Mr * (t / 2) / I,
            'eps_root': Mr * (t / 2) / I / E, 'delta_linear': lin_d, 'theta_linear': lin_th, 'kappa_root': k0}


# ---------------------------------------------------------------- SolidCraft motion.load_case adapter
def from_load_case(result):
    """Per interface of a motion.load_case result (dict, or path to its JSON output file):
    {name, kind, joint_kind, other_occurrence, origin, axis (frame z, part axes), F_axial, F_radial (N),
     M_axis, M_bend (N mm), force, moment (vectors at the max-force / max-moment peaks), t_force, t_moment, note}.
    F values come from the max-force peak, M values from the max-moment peak (may be different instants: envelope,
    conservative). axis = the interface frame's z (a revolute's axis). M_axis is what a drive / stop / other joint
    carries about the axis, not the pin. 'note' says when the numbers are not fit for a FOS."""
    if isinstance(result, str):
        with open(result, encoding='utf-8') as f:
            result = json.load(f)
    bal = result.get('balance', {})
    warn = ' '.join(result.get('warnings', []))
    indeterminate = 'indeterminate' in warn or 'closed loop' in warn
    out = []
    for it in result.get('interfaces', []):
        if it.get('kind') not in ('moving_joint', 'rigid_cut'):
            continue
        z = np.array(it['frame']['z'], float)
        z /= np.linalg.norm(z)
        pf, pm = it['peaks']['max_force'], it['peaks']['max_moment']
        Fv = np.array(pf['force'], float)
        Mv = np.array(pm['moment'], float) * 1000.0   # N m -> N mm
        fa = float(Fv @ z)
        ma = float(Mv @ z)
        note = ''
        if not bal.get('complete', False):
            note = 'balance incomplete (a stop / nesting acts): not for FOS'
        elif indeterminate:
            note = 'min-norm / indeterminate, not for FOS'
        out.append({'name': it.get('name'), 'kind': it['kind'], 'joint_kind': it.get('joint_kind'),
                    'other_occurrence': it.get('other_occurrence'), 'origin': it['frame']['origin'],
                    'axis': z.tolist(), 'F_axial': fa, 'F_radial': float(np.linalg.norm(Fv - fa * z)),
                    'M_axis': ma, 'M_bend': float(np.linalg.norm(Mv - ma * z)),
                    'force': Fv.tolist(), 'moment': Mv.tolist(), 't_force': pf['time'], 't_moment': pm['time'],
                    'note': note})
    return out


# ---------------------------------------------------------------- self-test
def _ellint(phi, k, second=False, n=400):
    """Incomplete elliptic integral F(phi, k) or E(phi, k) by Gauss-Legendre quadrature (independent of the RK4)."""
    x, wq = np.polynomial.legendre.leggauss(n)
    p = 0.5 * phi * (x + 1)
    g = np.sqrt(1 - (k * np.sin(p)) ** 2)
    return float(0.5 * phi * np.sum(wq * (g if second else 1 / g)))


def _elastica_closed(alpha):
    """Tip-loaded cantilever elastica in closed form (Bisshopp & Drucker 1945): solve
    sqrt(alpha) = K(k) - F(phi1, k), k = sqrt((1 + sin theta0) / 2), sin phi1 = 1 / (sqrt 2 k), for the tip slope
    theta0; delta_v / L = 1 - 2 (E(k) - E(phi1, k)) / sqrt(alpha)."""
    def resid(th):
        k = math.sqrt((1 + math.sin(th)) / 2)
        p1 = math.asin(1 / (math.sqrt(2) * k))
        return _ellint(math.pi / 2, k) - _ellint(p1, k) - math.sqrt(alpha)
    lo, hi = 1e-9, math.pi / 2 - 1e-9
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if resid(mid) < 0:
            lo = mid
        else:
            hi = mid
    th = 0.5 * (lo + hi)
    k = math.sqrt((1 + math.sin(th)) / 2)
    p1 = math.asin(1 / (math.sqrt(2) * k))
    dv = 1 - 2 * (_ellint(math.pi / 2, k, True) - _ellint(p1, k, True)) / math.sqrt(alpha)
    return th, dv


def selftest():
    res = []

    def ok(name, got, want, rel, why):
        err = abs(got - want) / abs(want) if want else abs(got)
        good = err <= rel
        res.append(good)
        print(f'{"PASS" if good else "FAIL"}  {name}: got {got:.6g}, want {want:.6g} (rel err {err:.2e} <= {rel:g}; {why})')

    # 1-4 snap fits. Hand: y 1.0, t 2.0, L 15 -> eps = 1.5 * 1 * 2 / 225 = 0.013333 (1.33 %)
    ok('snap rect hand y1 t2 L15', snap_strain(1.0, 2.0, 15.0), 0.0133333, 5e-5, 'hand 1.5 y t / L^2, printed 6 digits')
    ok('snap rect = barb form 3 d c / L^2', snap_strain(0.3, 1.15, 4.2), 3 * 0.3 * 0.575 / 4.2 ** 2, 1e-9, 'internal')
    u = np.linspace(0, 1, 200001)
    for shape, I_rel, kb in (('rect', np.ones_like(u), 0.67), ('taper_half', (1 - u / 2) ** 3, 1.09),
                             ('width_quarter', 1 - 0.75 * u, 0.86)):
        K = 2 * float(np.trapz((1 - u) ** 2 / I_rel, u))   # unit-load deflection of the tapered beam, root strain
        ok(f'snap K {shape} integrated vs Bayer table', K, kb, 0.005 / kb + 1e-4, 'Bayer prints 2 decimals')
        ok(f'snap K {shape} used = table', SNAP_K[shape], kb, 0.005 / kb + 1e-4, 'Bayer table')

    # 5-6 Lewis. Shigley Example 14-1 (9th ed.): P 8 teeth/in (m = 1/8 in), F 1.5 in, z 16 (Y 0.296), V 628.3 ft/min,
    # Kv = (1200 + 628.3) / 1200 = 1.524, sigma_all = 30 kpsi / 3 = 10 kpsi -> Wt = 364 lbf. Reverse: Wt 364 -> 10 kpsi.
    ok('Lewis Shigley Ex 14-1 sigma (psi)', lewis_bending(364.0, 1.5, 1 / 8, 16, Kv=1.524)['sigma'], 10000.0, 0.005,
       'book rounds Wt to 3 digits')
    ok('Lewis Y z16 table node', lewis_Y(16), 0.296, 1e-12, 'table')
    ok('Lewis Y z23 interpolated', lewis_Y(23), (0.331 + 0.337) / 2, 1e-12, 'linear between z22 and z24')
    ok('gear Ft 100 Nmm m0.8 z19', gear_Ft(100.0, 0.8, 19), 2 * 100 / (0.8 * 19), 1e-12, 'internal')

    # 7 pins. Hand: 100 N, D3, 4 mm -> 100 / 12 = 8.333 MPa; single shear 100 / (pi 9 / 4) = 14.147 MPa
    ok('pin bearing 100 N D3 t4', pin_bearing(100, 3, 4), 8.33333, 1e-5, 'hand')
    ok('pin shear 100 N D3 1 plane', pin_shear(100, 3, 1), 14.1471, 1e-5, 'hand')

    # 8-10 cantilevers: linear vs elastica at small load, elastica vs the closed form and Bisshopp & Drucker
    E, b, t, L = 2750.0, 10.0, 1.6, 80.0
    EI = E * b * t ** 3 / 12
    F = 0.01 * EI / L ** 2          # alpha = F L^2 / EI = 0.01
    lin, big = cantilever(F, L, b, t, E), cantilever_large(F, L, b, t, E)
    ok('elastica = linear, alpha 0.01 (delta)', big['delta'], lin['delta'], 0.005, 'small load')
    ok('elastica = linear, alpha 0.01 (theta)', big['theta'], lin['theta'], 0.005, 'small load')
    w = 0.002 * EI / L ** 3         # small self-weight only
    bw = cantilever_large(0.0, L, b, t, E, w=w)
    ok('elastica self-weight = w L^4 / 8 EI', bw['delta'], w * L ** 4 / (8 * EI), 0.005, 'small load')
    a_ = 50.0
    ba = cantilever_large(F, L, b, t, E, a=a_)
    ok('elastica load at a<L = F a^2 (3L - a) / 6EI', ba['delta'], F * a_ ** 2 * (3 * L - a_) / (6 * EI), 0.005,
       'small load')
    ok('elastica deflection at the load point a = F a^3 / 3EI', ba['delta_a'], F * a_ ** 3 / (3 * EI), 0.005,
       'small load')
    F1 = 1.0 * EI / L ** 2          # alpha = 1
    b1 = cantilever_large(F1, L, b, t, E)
    th_c, dv_c = _elastica_closed(1.0)
    ok('elastica alpha 1 tip slope vs closed form', b1['theta'], th_c, 1e-4, 'independent elliptic quadrature')
    ok('elastica alpha 1 delta/L vs closed form', b1['delta'] / L, dv_c, 1e-4, 'independent elliptic quadrature')
    ok('elastica alpha 1 delta/L vs Bisshopp-Drucker 0.3017', b1['delta'] / L, 0.3017, 0.005, 'table, 4 digits')
    # (the plan quoted 0.4565 rad for alpha 1; the closed form and the RK4 agree on 0.46135 rad = 26.43 deg instead)
    ok('elastica alpha 1: linear slope 0.5 overestimates by', b1['theta_linear'] / b1['theta'], 0.5 / th_c, 1e-4,
       'linear 0.5 rad vs closed form')
    ok('elastica root moment = F x_tip', b1['M_root'], F1 * (L - b1['delta_x']), 1e-4, 'statics')

    # 11 materials derived strain (PLA Z = XY x 7.5 / 12.2)
    ok('eps_allow PLA Z derived', M.eps_allow('PLA', 'Z', source='tds'), 0.010 * 7.5 / 12.2, 1e-12, 'internal')

    # 12 load_case adapter on the committed fixture (real SolidCraft 0.70 output, see tools/loadcase.py)
    import loadcase
    fx = os.path.join(HERE, 'fixtures', 'load_case_example.json')
    fxd = json.load(open(fx, encoding='utf-8'))
    hand = loadcase.hand_check(fxd['_case']['force'], pivot_point=fxd['_case']['pivot'])   # pivot stored in the fixture
    got = {r['name']: r for r in from_load_case(fxd)}[fxd['_case']['joint']]
    ok('load_case F_radial = |F applied|', got['F_radial'], hand['F_radial'], 0.02, 'hand balance, 2 %')
    ok('load_case M_axis = F x lever', got['M_axis'], hand['M_axis'], 0.02, 'hand moment balance, 2 %')
    ok('load_case M_bend = F x height', got['M_bend'], hand['M_bend'], 0.02, 'hand moment balance, 2 %')
    ok('load_case F_axial ~ 0', abs(got['F_axial']) + 1.0, 1.0, 1e-6, 'load in the joint plane')

    n = len(res)
    print(f'selftest: {sum(res)}/{n} PASS')
    return all(res)


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
