"""Flexure sway joint for the v5d finger: analytic + beam models of the candidate flexures (concept v5_flex_sway).

User (2026-12-16): "Make a new concept based on v5d but then instead of a big axle for swaying the arm use a flexible
hinge to make it more robust with less moving parts." Asked: "Try and compare different methods, but the point of
rotation must stay at the same place as much as possible"; placement "compare both" (A separate part, B in the frame);
material "PLA test first".

    python3 articulated_finger/tools/flexsway.py            self-tests + every variant -> flexsway_results.json (stdout summary)

Frame of reference: the sway axis is world X through (y 0, z ZM) (v5d: fork GRIP-0275's journal in frame GRIP-0220's
D8.2 bore). Sections are drawn in (y, z) with z relative to ZM; the leaves are prisms along X between x LEAF_X. The fork's
MCP centre (x 0, y 0, z ZM) lies ON the sway axis, so the in-plane (y, z) translation of the fork = the drift of the MCP
centre = the PIVOT SHIFT this concept is judged by.

Models (all in N, mm, MPa):
  2D  geometrically non-linear (co-rotational Euler-Bernoulli beams, Crisfield) in the (y, z) plane: leaves of one
      orientation in parallel (summed width), frame roots clamped, fork roots on the rigid fork (uy, uz, phi). Sway phi is
      prescribed 0 -> +-20 deg in steps, uy / uz are solved with the given force at the MCP centre: pure moment (F = 0),
      or with the load cases below. Out: pivot shift (uy, uz)(phi), restoring torque M(phi), peak bending strain.
  3D  linear frame (12-dof beams, each leaf at its own x centre, its own width) at phi 0: 6x6 stiffness of the fork at
      the MCP centre, sway rotation held (the rods hold it), off-axis compliance and leaf stresses per load case.
Reference checks (asserted): cantilever under an end moment = circular arc (elastica, exact); separated cross-spring
linear torque K = 2 EI / L (Wittrick / Haringx); cartwheel K = 8 EI / L (Henein); Euler buckling of a clamped leaf.

Assumptions (stated in the README, not measured): E_PLA 3500, E_PETG 2000 MPa (printed along the lines), nu 0.35;
allowable bending strain for a cyclic flexure PLA 1.0 %, PETG 2.0 % (yield ~2-3.5 %; creep and fatigue below that);
leaf t 0.9 (2 perimeters of 0.45 at the 0.4 nozzle). Load cases at the MCP centre: Fz +-60 N (rod forces holding a 5 N
tip force at 92 mm on the 7.5 lug radius), Fx +-5 N, Fy +-5 N (tip forces), Mz +-100 N mm (off-centre tip force / rod
difference), stop overload 1000 N mm of sway torque on the stops (pads at |y| ~10).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _legacy_E():
    """E PLA 3500 / PETG 2000 MPa: the 'legacy' block of tools/materials.json (user decision D1, 2026-12-23: every
    v3..v3d / v5e result keeps these; new work uses materials.E(..., source='design')). Loaded by file path so this
    folder's modules never shadow the repo tools/."""
    import importlib.util
    p = os.path.join(HERE, '..', '..', 'tools', 'materials.py')
    spec = importlib.util.spec_from_file_location('_repo_materials', p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {m: mod.E(m, source='legacy') for m in ('PLA', 'PETG')}


E = _legacy_E()
NU = 0.35
EPS_ALLOW = {'PLA': 0.010, 'PETG': 0.020}
T_LEAF = 0.9                    # 2 perimeters of 0.45 at the 0.4 nozzle
SWAY = 20.0                     # deg, rigid stops (v5d pads)
LEAF_X = (16.5, 35.8)           # leaf zone (x): from just behind the crank's B' boss sweep (x <= 16.0, scan probe) to the
                                # frame back (the frame's bed face); the v5d fork bridge (x 18 .. 21.4) is replaced by the arms
GAP_X = 0.8                     # between separated leaves (x): their first layers bridge, keep sag off the leaf below
F_HOLD, F_PEAK = 14.0, 60.0     # Fz at the MCP centre: brake-limited hold (2 rods x 71 N mm / 10.5 horn = 13.5 N) and a firm
                                # push on the levers (assumed)
LOADS = {                       # at the MCP centre (x 0, y 0, z 0 rel.), world frame: (Fx, Fy, Fz, Mx, My, Mz)
    'Fz14': (0, 0, -F_HOLD, 0, 0, 0), 'Fz60': (0, 0, -F_PEAK, 0, 0, 0), 'Fx5': (5, 0, 0, 0, 0, 0), 'Fy5': (0, 5, 0, 0, 0, 0),
    'Mz100': (0, 0, 0, 0, 0, 100)}
STOP_OVERLOAD = 1000.0          # N mm sway torque pushed into a stop (hand ~20 N on a 30 lever, 2 shafts, J ~ 0.85..1.07)
JOURNAL = dict(d=8.0, bore=8.2, lands=((21.8, 25.8), (31.8, 35.8)))   # v5d sway bearing (gen_v5_concepts L_*)
BRAKE_HOLD = None               # filled from gen_v5.brake_numbers() when available


def strips(pattern, zone=LEAF_X, gap=GAP_X):
    """x ranges of separated leaves along the zone, pattern of '1' / '2' (orientation) from the bed side (x high) down;
    widths so both orientations have the same total width."""
    x0, x1 = zone
    n1, n2 = pattern.count('1'), pattern.count('2')
    tot = (x1 - x0 - (len(pattern) - 1) * gap) / 2.0
    w = {'1': tot / n1, '2': tot / n2}
    out, x = {1: [], 2: []}, x1
    for ch in pattern:
        out[int(ch)].append((round(x - w[ch], 4), round(x, 4)))
        x -= w[ch] + gap
    return out


def variant(name):
    """Geometry of a variant: leaves as (frame root, fork root) in (y, z) + their x ranges; fork / frame section numbers
    (zf fork face, zg frame face, ZT fork top, ai / ao arm inner / outer |y|, yflat frame face half width)."""
    if name in ('XS3', 'XSC', 'XSC45') or name.startswith('XS:'):
        # XSC (chosen by the design sweep, verify log): half angle 30 deg from the vertical (steeper leaves carry the
        # rod load Fz more directly), 5 strips 1 2 1 2 1, L 20 (PLA strain 0.86 %); XSC45 / XS3: the 45 deg comparisons
        L, half = 20.0, (30.0 if name == 'XSC' else 45.0)    # half angle between the leaves, from the vertical
        pat = {'XS3': '121', 'XSC': '12121', 'XSC45': '1212121'}.get(name, '12121')
        if name.startswith('XS:'):                            # 'XS:<half>:<pattern>[:<L>]' (design sweep)
            parts = name.split(':')
            half, pat = float(parts[1]), parts[2]
            L = float(parts[3]) if len(parts) > 3 else L
        r = L / 2
        s_, c_ = math.sin(math.radians(half)), math.cos(math.radians(half))
        lv = [((r * s_, -r * c_), (-r * s_, r * c_)), ((-r * s_, -r * c_), (r * s_, r * c_))]
        return dict(name=name, kind='cross', L=L, leaves=lv, joined=False, xs=strips(pat), pattern=pat, zf=r * c_, zg=-r * c_,
                    ZT=r * c_ + 4.0, ai=10.0, ao=12.0, yflat=r * s_ + T_LEAF / 2 / c_ + 0.2,
                    desc=(f'cross-spring, {len(pat)} separated leaves ({" ".join(pat)}), crossing at mid-length, half angle {half:.0f} deg'))
    if name == 'CW':
        L = 32.0
        r = L / 2 / math.sqrt(2)
        lv = [((r, -r), (-r, r)), ((-r, -r), (r, r))]
        return dict(name=name, kind='cartwheel', L=L, leaves=lv, joined=True, xs={1: [LEAF_X], 2: [LEAF_X]}, zf=r, zg=-r, ZT=r + 3.2,
                    ai=14.0, ao=16.0, yflat=r + T_LEAF / 2 * math.sqrt(2) + 0.2,
                    desc='cartwheel: two full-width leaves crossing, joined at the axis')
    if name == 'LH':
        L = 20.0
        lv = [((0.0, -L / 2), (0.0, L / 2))]
        return dict(name=name, kind='leaf', L=L, leaves=lv, joined=False, xs={1: [LEAF_X]}, zf=L / 2, zg=-L / 2, ZT=L / 2 + 3.0,
                    ai=10.0, ao=12.0, yflat=1.5, desc='single leaf (living hinge) centred on the axis, full width')
    raise KeyError(name)


VARIANTS = ('XSC', 'CW', 'LH')         # built as CAD massing models; XS3, XSC45, TB, TPU are model-only


def widths(v):
    return {k: sum(b - a for a, b in r) for k, r in v['xs'].items()}


# ---------------------------------------------------------------- 2D co-rotational beam FE
class Plane:
    """Nodes (y, z, theta); elements i, j, EA, EI, L0, beta0. Frame nodes clamped; fork nodes rigid to the fork."""

    def __init__(self):
        self.X, self.el, self.fix, self.fork = [], [], set(), set()

    def node(self, p):
        for i, q in enumerate(self.X):
            if abs(q[0] - p[0]) < 1e-9 and abs(q[1] - p[1]) < 1e-9:
                return i
        self.X.append((float(p[0]), float(p[1])))
        return len(self.X) - 1

    def leaf(self, p0, p1, n, EA, EI, joined_nodes=None):
        ids = []
        for k in range(n + 1):
            p = (p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n)
            if joined_nodes is not None:
                ids.append(self.node(p))
            else:
                self.X.append((float(p[0]), float(p[1])))
                ids.append(len(self.X) - 1)
        for a, b in zip(ids[:-1], ids[1:]):
            d = np.subtract(self.X[b], self.X[a])
            self.el.append((a, b, EA, EI, float(np.hypot(*d)), float(math.atan2(d[1], d[0]))))
        return ids

    def setup(self):
        self.X = np.array(self.X)
        self.N = len(self.X)
        e = np.array(self.el, dtype=float)
        self.ei, self.ej = e[:, 0].astype(int), e[:, 1].astype(int)
        self.EA, self.EI, self.L0, self.b0 = e[:, 2], e[:, 3], e[:, 4], e[:, 5]
        self.free = [i for i in range(self.N) if i not in self.fix and i not in self.fork]
        self.fork_l = sorted(self.fork)

    def state(self, q, phi):
        """Full nodal displacement (N, 3) from the reduced vector q = [uy, uz, free node dofs...]."""
        U = np.zeros((self.N, 3))
        c, s = math.cos(phi), math.sin(phi)
        R = np.array([[c, -s], [s, c]])
        for i in self.fork_l:
            p = self.X[i]
            U[i, :2] = R @ p - p + q[:2]
            U[i, 2] = phi
        U[self.free] = q[2:].reshape(-1, 3)
        return U

    def forces(self, U):
        """Internal nodal forces (N, 3) and element local (N, M1, M2) of the co-rotational elements."""
        xi = self.X[self.ei] + U[self.ei, :2]
        xj = self.X[self.ej] + U[self.ej, :2]
        d = xj - xi
        ln = np.hypot(d[:, 0], d[:, 1])
        beta = np.arctan2(d[:, 1], d[:, 0])
        rb = np.angle(np.exp(1j * (beta - self.b0)))
        t1 = np.angle(np.exp(1j * (U[self.ei, 2] - rb)))
        t2 = np.angle(np.exp(1j * (U[self.ej, 2] - rb)))
        Nf = self.EA * (ln - self.L0) / self.L0
        k = self.EI / self.L0
        M1, M2 = k * (4 * t1 + 2 * t2), k * (2 * t1 + 4 * t2)
        c, s = np.cos(beta), np.sin(beta)
        f = np.zeros((self.N, 3))
        fi = np.column_stack([-c * Nf - s / ln * (M1 + M2), -s * Nf + c / ln * (M1 + M2), M1])
        fj = np.column_stack([c * Nf + s / ln * (M1 + M2), s * Nf - c / ln * (M1 + M2), M2])
        np.add.at(f, self.ei, fi)
        np.add.at(f, self.ej, fj)
        return f, (Nf, M1, M2)

    def residual(self, q, phi, F):
        U = self.state(q, phi)
        f, _ = self.forces(U)
        r_fork = f[self.fork_l, :2].sum(0) - np.asarray(F, float)
        return np.concatenate([r_fork, f[self.free].ravel()])

    def moment(self, q, phi):
        """Torque needed on the fork about the MCP centre to hold it at phi (= the restoring torque of the leaves)."""
        U = self.state(q, phi)
        f, _ = self.forces(U)
        m = 0.0
        for i in self.fork_l:
            p = self.X[i] + U[i, :2]
            m += p[0] * f[i, 1] - p[1] * f[i, 0] + f[i, 2]
        return m

    def solve(self, phi, F, q0, tol=1e-9, it=40):
        q = q0.copy()
        for _ in range(it):
            r = self.residual(q, phi, F)
            if np.abs(r).max() < tol:
                return q, True
            n = len(q)
            J = np.empty((n, n))
            h = 1e-7
            for k in range(n):
                dq = q.copy()
                dq[k] += h
                J[:, k] = (self.residual(dq, phi, F) - r) / h
            q = q - np.linalg.solve(J, r)
        return q, np.abs(self.residual(q, phi, F)).max() < 1e-6

    def strain(self, q, phi, t):
        """Peak bending + axial strain in the leaves (fibre at t/2)."""
        U = self.state(q, phi)
        _, (Nf, M1, M2) = self.forces(U)
        A = self.EA / E_CUR[0]
        I = self.EI / E_CUR[0]
        eb = np.maximum(np.abs(M1), np.abs(M2)) * (t / 2) / self.EI
        ea = Nf / self.EA
        return float((eb + np.abs(ea)).max()), float(eb.max()), float(ea.min()), A, I


E_CUR = [E['PLA']]


def plane_model(v, mat='PLA', n=20, t=T_LEAF):
    """2D model of variant v: leaves of one orientation summed (parallel, same section line)."""
    Em = E[mat]
    E_CUR[0] = Em
    P = Plane()
    w = widths(v)
    for k, (pg, pf) in enumerate(v['leaves'], start=1):
        b = w[k]
        EA, EI = Em * b * t, Em * b * t ** 3 / 12.0
        if v['joined']:
            mid = ((pg[0] + pf[0]) / 2, (pg[1] + pf[1]) / 2)
            a = P.leaf(pg, mid, n // 2, EA, EI, joined_nodes=True)
            bb = P.leaf(mid, pf, n // 2, EA, EI, joined_nodes=True)
            ids = a + bb[1:]
        else:
            ids = P.leaf(pg, pf, n, EA, EI)
        P.fix.add(ids[0])
        P.fork.add(ids[-1])
    P.setup()
    return P


def sweep(v, mat='PLA', F=(0.0, 0.0), phis=None, n=20):
    """phi 0 -> each end of the range; returns rows (phi deg, uy, uz, torque N mm, strain, bend strain, min axial)."""
    P = plane_model(v, mat, n)
    phis = phis if phis is not None else np.arange(0.0, SWAY + 0.01, 0.5)
    out = []
    for sg in (1, -1):
        q = np.zeros(2 + 3 * len(P.free))
        for ph in phis:
            q, ok = P.solve(math.radians(sg * ph), F, q)
            if not ok:
                out.append((sg * ph, None, None, None, None, None, None))
                break
            st = P.strain(q, math.radians(sg * ph), T_LEAF)
            out.append((sg * ph, q[0], q[1], P.moment(q, math.radians(sg * ph)), st[0], st[1], st[2]))
    out = sorted({r[0]: r for r in out}.values())
    return out


# ---------------------------------------------------------------- 3D linear frame
def beam12(p0, p1, Em, b_x, t, nrm):
    """12x12 global stiffness of a rectangular beam p0 -> p1; section width b_x along world X (e2), thickness t
    along nrm (e3)."""
    d = np.subtract(p1, p0)
    L = float(np.linalg.norm(d))
    e1 = d / L
    e2 = np.array([1.0, 0.0, 0.0])
    e3 = np.cross(e1, e2)              # right-handed (e1, e2, e3); nrm is only the leaf normal for reference
    G = Em / (2 * (1 + NU))
    A = b_x * t
    I2 = b_x * t ** 3 / 12.0          # about e2 (X): the flexing bend (bending in the e1-e3 plane)
    I3 = t * b_x ** 3 / 12.0          # about e3: in-plane (wide) bending
    J = b_x * t ** 3 / 3.0 * (1 - 0.63 * t / b_x)
    k = np.zeros((12, 12))
    # axial
    k[0, 0] = k[6, 6] = Em * A / L
    k[0, 6] = k[6, 0] = -Em * A / L
    # torsion
    k[3, 3] = k[9, 9] = G * J / L
    k[3, 9] = k[9, 3] = -G * J / L
    # bending in plane e1-e2 (displacement v along e2, rotation about e3): I3
    for (v1, r1, v2, r2, I, sg) in ((1, 5, 7, 11, I3, 1.0), (2, 4, 8, 10, I2, -1.0)):
        a = Em * I / L ** 3
        kk = a * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                           [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
        S = np.diag([1, sg, 1, sg])
        kk = S @ kk @ S
        idx = [v1, r1, v2, r2]
        for ii in range(4):
            for jj in range(4):
                k[idx[ii], idx[jj]] += kk[ii, jj]
    R = np.vstack([e1, e2, e3])
    T = np.zeros((12, 12))
    for q in range(4):
        T[3 * q:3 * q + 3, 3 * q:3 * q + 3] = R
    return T.T @ k @ T, dict(L=L, A=A, I2=I2, I3=I3, J=J, T=T, k=k, b=b_x)


def rigid_link(p):
    """6x6: node dofs = C @ master dofs, node at p, master at the origin (MCP centre)."""
    C = np.eye(6)
    x, y, z = p
    C[0:3, 3:6] = np.array([[0, z, -y], [-z, 0, x], [y, -x, 0]])
    return C


def frame3d(v, mat='PLA', n=10, t=T_LEAF):
    """Assemble: every leaf piece (its own x centre and width), n elements each; fork roots -> master (6 dof at the
    MCP centre), frame roots clamped. Returns master stiffness (6x6) and a recovery function for leaf forces."""
    Em = E[mat]
    nodes, elems = [], []
    def nid(p):
        for i, q in enumerate(nodes):
            if np.allclose(q, p, atol=1e-9):
                return i
        nodes.append(np.array(p, float))
        return len(nodes) - 1
    roots_fix, roots_fork = set(), set()
    for k, (pg, pf) in enumerate(v['leaves'], start=1):
        for (xa, xb) in v['xs'][k]:
            xc, b = (xa + xb) / 2, xb - xa
            pg3, pf3 = (xc, pg[0], pg[1]), (xc, pf[0], pf[1])
            d = np.subtract(pf3, pg3)
            nrm = np.cross([1.0, 0, 0], d / np.linalg.norm(d))
            if v['joined']:
                mid = tuple((np.array(pg3) + np.array(pf3)) / 2)
                pts = [tuple(np.array(pg3) + (np.array(mid) - np.array(pg3)) * i / (n // 2)) for i in range(n // 2 + 1)]
                pts += [tuple(np.array(mid) + (np.array(pf3) - np.array(mid)) * i / (n // 2)) for i in range(1, n // 2 + 1)]
                ids = [nid(p) for p in pts]
            else:
                ids = []
                for i in range(n + 1):
                    nodes.append(np.array(pg3) + d * i / n)
                    ids.append(len(nodes) - 1)
            roots_fix.add(ids[0])
            roots_fork.add(ids[-1])
            for a, bnode in zip(ids[:-1], ids[1:]):
                elems.append((a, bnode, b, nrm))
    N = len(nodes)
    K = np.zeros((6 * N, 6 * N))
    info = []
    for a, bnode, b, nrm in elems:
        ke, inf = beam12(nodes[a], nodes[bnode], Em, b, t, nrm)
        idx = list(range(6 * a, 6 * a + 6)) + list(range(6 * bnode, 6 * bnode + 6))
        K[np.ix_(idx, idx)] += ke
        info.append((a, bnode, inf))
    # reduce: dofs = free nodes + master
    free = [i for i in range(N) if i not in roots_fix and i not in roots_fork]
    nr = 6 * len(free) + 6
    Tm = np.zeros((6 * N, nr))
    for j, i in enumerate(free):
        Tm[6 * i:6 * i + 6, 6 * j:6 * j + 6] = np.eye(6)
    for i in roots_fork:
        Tm[6 * i:6 * i + 6, nr - 6:] = rigid_link(nodes[i])
    Kr = Tm.T @ K @ Tm
    return dict(Kr=Kr, Tm=Tm, info=info, N=N, free=free, nodes=nodes, elems=elems, Em=Em)


def off_axis(v, mat='PLA'):
    """Per load case: MCP-centre displacement (mm), axis tilt (deg) about Y / Z, peak leaf stress in the layers (MPa),
    interlayer shear (MPa), worst leaf compression (N) vs its clamped Euler load. Sway (rotation about X) held."""
    m = frame3d(v, mat)
    Kr, Tm = m['Kr'], m['Tm']
    nr = Kr.shape[0]
    held = nr - 6 + 3                  # master rotation about X: held by the rods
    keep = [i for i in range(nr) if i != held]
    Kk = Kr[np.ix_(keep, keep)]
    res = {}
    loadcases = dict(LOADS)
    for name, Fv in loadcases.items():
        F = np.zeros(nr)
        F[nr - 6:] = Fv
        u = np.zeros(nr)
        u[keep] = np.linalg.solve(Kk, F[keep])
        res[name] = _recover(m, u, v, mat)
    # master compliance (rotation about X held): 5x5 -> report diag
    Cm = np.linalg.inv(Kk)[-5:, -5:]
    return res, Cm


def _recover(m, u, v, mat):
    U = m['Tm'] @ u
    um = u[-6:]
    sig, tau, Nmin, ratio = 0.0, 0.0, 0.0, 0.0
    t = T_LEAF
    for a, b, inf in m['info']:
        de = np.concatenate([U[6 * a:6 * a + 6], U[6 * b:6 * b + 6]])
        fl = inf['k'] @ (inf['T'] @ de)          # local end forces (N, V2, V3, T, M2, M3) x 2
        for o in (0, 6):
            N_, V2, V3, Tq, M2, M3 = fl[o:o + 6]
            s = abs(N_) / inf['A'] + abs(M2) * (t / 2) / inf['I2'] + abs(M3) * (inf['b'] / 2) / inf['I3']
            sig = max(sig, s)
            tau = max(tau, abs(Tq) * t / inf['J'] + 1.5 * abs(V2) / inf['A'])
        Nc = -fl[0] if fl[0] > 0 else 0.0                    # compression (local N at node a positive = compression)
        Pcr = 4 * math.pi ** 2 * m['Em'] * inf['I2'] / (v['L'] ** 2 if not v['joined'] else (v['L'] / 2) ** 2)
        Nmin = max(Nmin, abs(fl[0]))
        ratio = max(ratio, abs(min(0.0, -fl[0])) / Pcr if fl[0] > 0 else 0.0)
    return dict(d_mcp=float(np.linalg.norm(um[:3])), u=[float(x) for x in um[:3]],
                tilt_y=float(math.degrees(um[4])), tilt_z=float(math.degrees(um[5])), sigma=float(sig), tau=float(tau),
                N=float(Nmin), buckle=float(ratio))


def stop_overload(v, mat='PLA'):
    """Sway torque STOP_OVERLOAD held by one stop: the pad force (perpendicular to the pad, at the arm's mid radius, mid
    x of the pad length x 18.1 .. 35.8) acts on the fork, the torque comes in through the MCP pins (pure Mx at the
    centre). The flexure carries the pad force as an off-axis load (sway held at the stop): linear 3D model at phi 0."""
    m = frame3d(v, mat)
    Kr = m['Kr']
    nr = Kr.shape[0]
    held = nr - 6 + 3
    keep = [i for i in range(nr) if i != held]
    r = (v['ai'] + v['ao']) / 2
    a = math.radians(SWAY)
    Fn = STOP_OVERLOAD / r                                  # pad force magnitude
    x = (18.1 + 35.8) / 2
    p = np.array([x, r, -3.2])                              # contact on the +y arm (fork frame)
    f = np.array([0.0, 0.0, Fn])                            # pad pushes the arm up (fork frame; pad face at 20 deg)
    Mv = np.cross(p, f)
    F = np.zeros(nr)
    F[nr - 6:] = np.concatenate([f, Mv])
    u = np.zeros(nr)
    Kk = Kr[np.ix_(keep, keep)]
    u[keep] = np.linalg.solve(Kk, F[keep])
    out = _recover(m, u, v, mat)
    out['pad_force'] = Fn
    return out


# ---------------------------------------------------------------- reference checks
def selftest():
    out = {}
    # 1. cantilever, pure end moment (fork = the free end, its reference point at the tip): exact circular arc
    P = Plane()
    Em, b, t, L = 3500.0, 10.0, 0.9, 20.0
    ids = P.leaf((0.0, 0.0), (L, 0.0), 40, Em * b * t, Em * b * t ** 3 / 12)
    P.fix.add(ids[0])
    P.fork.add(ids[-1])
    P.setup()
    P.X = P.X - np.array([L, 0.0])           # reference (origin) at the tip
    th = math.radians(40.0)
    q = np.zeros(2 + 3 * len(P.free))
    for ph in np.linspace(0, th, 9)[1:]:
        q, ok = P.solve(ph, (0.0, 0.0), q)
    tip = (L * math.sin(th) / th - L, L * (1 - math.cos(th)) / th)
    err = math.hypot(q[0] - tip[0], q[1] - tip[1])
    out['cantilever_arc_err_mm'] = err
    assert err < 2e-3 * L, (q[:2], tip)
    # 2. separated cross-spring K = 2 EI / L; cartwheel K = 8 EI / L (one width b per leaf)
    for nm, kind, ref in (('cross', False, 2.0), ('cartwheel', True, 8.0)):
        r = L / 2 / math.sqrt(2)
        v = dict(leaves=[((r, -r), (-r, r)), ((-r, -r), (r, r))], joined=kind, xs={1: [(0, b)], 2: [(0, b)]}, L=L)
        Pm = plane_model(v, 'PLA', 20)
        ph = math.radians(0.05)
        q, ok = Pm.solve(ph, (0.0, 0.0), np.zeros(2 + 3 * len(Pm.free)))
        K = Pm.moment(q, ph) / ph
        Kref = ref * E['PLA'] * b * t ** 3 / 12 / L
        out[f'{nm}_K_ratio'] = K / Kref
        assert abs(K / Kref - 1) < 0.01, (nm, K, Kref)
    # 3. 3D frame: the same cross-spring's rotational stiffness about X (no hold) = 2 EI / L
    v = dict(leaves=[((7.0710678, -7.0710678), (-7.0710678, 7.0710678)), ((-7.0710678, -7.0710678), (7.0710678, 7.0710678))],
             joined=False, xs={1: [(20.0, 30.0)], 2: [(31.0, 41.0)]}, L=20.0)
    m = frame3d(v, 'PLA')
    Kr = m['Kr']
    nr = Kr.shape[0]
    Cm = np.linalg.inv(Kr)
    Kx = 1.0 / Cm[nr - 3, nr - 3]
    out['frame3d_Kx_ratio'] = Kx / (2 * E['PLA'] * 10 * t ** 3 / 12 / 20.0)
    assert abs(out['frame3d_Kx_ratio'] - 1) < 0.02, out
    return out


# ---------------------------------------------------------------- the variants
def tpu_estimate():
    """TPU-insert hinge (model only, not built): a TPU 90A web clamped between fork and frame, sized to the same
    envelope (web 13.2 wide along X, 2.0 thick, 6.0 free). E_TPU ~26 MPa (assumed; datasheets 20-40 for 90A)."""
    Et, b, t, L = 26.0, 13.2, 2.0, 6.0
    G = Et / 3.0
    k_ax = Et * b * t / L
    k_sh = 1.0 / (L ** 3 / (12 * Et * b * t ** 3 / 12) + L / (G * b * t / 1.2))
    K = Et * b * t ** 3 / 12 / L
    return dict(E=Et, k_axial=k_ax, shift_Fz60=60.0 / k_ax, shift_Fy5=5.0 / k_sh, K=K, torque20=K * math.radians(SWAY),
                strain20=t * math.radians(SWAY) / (2 * L))


def torsion_bar(h=18.0, t=T_LEAF, x0=18.5, x1=35.8, mat='PLA'):
    """Model only: a cruciform torsion bar along the sway axis (two blades h x t crossing on the axis, x0 .. x1; fork
    block in front of x0, frame behind x1). Twist about its own axis: no kinematic pivot shift; the blades shorten the
    bar (Wagner) by theta^2 / (2 L) * h^2 / 12 along X. Shear strain gamma = t theta / L, principal strain gamma / 2.
    Off-axis: Timoshenko cantilever (frame end clamped) loaded at the MCP centre, lever a = x0 from the bar's front end.
    Printed along X (the bend axis on build Z, as the leaves), its twist puts the shear tau_xz ACROSS the layers."""
    Em = E[mat]
    G = Em / (2 * (1 + NU))
    L = x1 - x0
    th = math.radians(SWAY)
    J = 2 * h * t ** 3 / 3.0
    K = G * J / L
    I = t * h ** 3 / 12 + h * t ** 3 / 12
    A = 2 * h * t
    a = x0

    def defl(F, M=0.0):                       # MCP-centre deflection: force F at the MCP (lever a) + moment M
        Mt = M + F * a
        th_tip = F * L ** 2 / (2 * Em * I) + Mt * L / (Em * I)
        d_tip = F * L ** 3 / (3 * Em * I) + Mt * L ** 2 / (2 * Em * I) + F * L / (5 / 6 * G * h * t)
        return d_tip + th_tip * a
    return dict(L=L, h=h, t=t, K=K, torque20=K * th, gamma=t * th / L, strain=t * th / L / 2, axial_shortening=th ** 2 / (2 * L) * h ** 2 / 12,
                d_Fz14=defl(F_HOLD), d_Fz60=defl(F_PEAK), d_Fy5=defl(5.0), d_Mz100=defl(0.0, 100.0),
                tau_interlayer20=G * t * th / L, mat=mat)


def evaluate(name):
    v = variant(name)
    r = dict(name=name, desc=v['desc'], L=v['L'], t=T_LEAF, widths=widths(v), xs=v['xs'])
    for mat in ('PLA', 'PETG'):
        rows = sweep(v, mat)
        ok = all(x[1] is not None for x in rows)
        sh = max(math.hypot(x[1], x[2]) for x in rows if x[1] is not None)
        m20 = max(abs(x[3]) for x in rows if x[1] is not None and abs(abs(x[0]) - SWAY) < 1e-6)
        st = max(x[4] for x in rows if x[1] is not None)
        r[mat] = dict(converged=ok, shift_max=sh, torque20=m20, strain=st, strain_ok=st <= EPS_ALLOW[mat],
                      K0=(rows[len(rows) // 2 + 1][3] / math.radians(rows[len(rows) // 2 + 1][0])))
        if mat == 'PLA':
            r['curve'] = [[round(x[0], 2), round(x[1], 5), round(x[2], 5), round(x[3], 3), round(x[4], 5)] for x in rows]
    # in-plane loads with the sway range (non-linear, PLA): shift and torque at +-20 with Fz / Fy at the MCP centre
    r['loaded'] = {}
    for nm, F in (('Fz14', (0.0, -F_HOLD)), ('Fz60', (0.0, -F_PEAK)), ('Fz+60', (0.0, F_PEAK)), ('Fy5', (5.0, 0.0))):
        rows = sweep(v, 'PLA', F, phis=np.arange(0.0, SWAY + 0.01, 1.0))
        okk = all(x[1] is not None for x in rows)
        r['loaded'][nm] = dict(converged=okk,
                               shift_max=max(math.hypot(x[1], x[2]) for x in rows if x[1] is not None),
                               torque20=max(abs(x[3]) for x in rows if x[1] is not None and abs(abs(x[0]) - SWAY) < 1e-6) if okk else None,
                               strain=max(x[4] for x in rows if x[1] is not None))
    oa, Cm = off_axis(v, 'PLA')
    r['off_axis'] = oa
    r['compliance_diag'] = [float(x) for x in np.diag(Cm)]
    r['stop'] = stop_overload(v, 'PLA')
    r['off_axis_PETG'] = off_axis(v, 'PETG')[0]
    return r


def journal_baseline():
    """v5d's rigid journal: D8 in D8.2, two lands (x 21.8-25.8, 31.8-35.8): radial play 0.1 at the journal, tilt play
    0.2 / (35.8 - 21.8); the MCP centre (x 0) is 21.8 .. 35.8 in front of the lands."""
    c = (JOURNAL['bore'] - JOURNAL['d']) / 2
    span = JOURNAL['lands'][1][1] - JOURNAL['lands'][0][0]
    tilt = 2 * c / span
    x_front, x_back = JOURNAL['lands'][0][0], JOURNAL['lands'][1][1]
    # worst MCP-centre float: journal cocked (front land on one side, back land on the other), pivot at the back land
    d = c + tilt * x_front
    return dict(radial_play=c, tilt_deg=math.degrees(tilt), mcp_float_max=d)


def main():
    st = selftest()
    print('selftest', {k: round(v, 5) for k, v in st.items()})
    sys.path.insert(0, HERE)
    try:
        import gen_v5 as v5
        global BRAKE_HOLD
        BRAKE_HOLD = v5.brake_numbers()['torque_nmm']
    except Exception as e:  # pragma: no cover
        print('brake numbers unavailable', e)
    res = dict(selftest=st, journal=journal_baseline(), tpu=tpu_estimate(), brake_torque_nmm=BRAKE_HOLD,
               assumptions=dict(E=E, nu=NU, eps_allow=EPS_ALLOW, t=T_LEAF, sway=SWAY, loads=LOADS, stop_overload=STOP_OVERLOAD,
                                leaf_x=LEAF_X, gap_x=GAP_X))
    res['variants'] = {}
    for nm in VARIANTS + ('XS3', 'XSC45'):
        r = evaluate(nm)
        res['variants'][nm] = r
        p, q = r['PLA'], r['PETG']
        print(f"{nm}: shift {p['shift_max']:.4f} torque20 PLA {p['torque20']:.1f} PETG {q['torque20']:.1f} strain {p['strain'] * 100:.2f} % "
              f"| loaded shift " + ', '.join(f"{k} {x['shift_max']:.3f}{'' if x['converged'] else '(no conv)'}" for k, x in r['loaded'].items()) +
              f" | off-axis d_mcp " + ', '.join(f"{k} {x['d_mcp']:.3f}" for k, x in r['off_axis'].items()) +
              f" | buckle {max(x['buckle'] for x in r['off_axis'].values()):.2f} stop {r['stop']['d_mcp']:.3f} sig {r['stop']['sigma']:.1f} bk {r['stop']['buckle']:.2f}")
    res['TB'] = torsion_bar()
    print('TB', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res['TB'].items()})
    out = os.path.join(HERE, 'flexsway_results.json')
    json.dump(res, open(out, 'w'), indent=1, default=float)
    print('wrote', out)
    return res


if __name__ == '__main__':
    main()
