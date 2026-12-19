"""Drum flexure test coupons (fit_coupons/v3b_drum-flex): geometry, envelope, predictions.

User (2026-12-18), after the v3 flexure coupons (fit_coupons/v3_flex-hinges) looked hard to print: "what about other
styles of flexing? this seems hard to print, what about a drum flex that is made of multiple parts? So like leafsprings
in the direction of rotation". Variants chosen by the user: one-piece tangential drum, multi-part drum with printed
leaves, the user's split drum ("So I part is connected to the base of the hand and the other part is connected tot he
finger, both have leafsprings and when both parts are combined there is a fully complete system that can rotate. Parts
can be glued") and a spiral / clock spring; own plate.

    python3 fit_coupons/tools/drumflex.py            # predictions -> fit_coupons/tools/drumflex_results.json
    python3 fit_coupons/tools/drumflex.py envelope   # the v5e sway-flexure envelope only

Coupon frame = v3's (flexhinge.py): hinge axis Z = build direction, pivot at x 0 y 0, arm +Y, base -Y, bed face z 0.
The base outline, frame, arm, lever, pointer, scale, stops, load slot, reference holes and label are v3's (imported
from flexhinge.py, which is not changed); only the root faces and the drum differ.

The drum: a fixed RING (base side, R_IN .. R_OUT) and a moving HUB POST (r < RH) joined by N leaves that wind round the
axis "in the direction of rotation": each leaf leaves the hub radially, turns along the rotation direction (polar
angle phi = W * smoothstep(u), radius linear in u) and meets the ring radially. Every leaf is an upright wall from
the bed: no bridge, no crossing, the bending stays in the layers.

Why curved and not straight leaves (model numbers in the results, 'rejected'): a straight leaf between a hub and a
ring must lie on a line through the axis (else rotation stretches it); with the hub at the axis the leaf is then a
short radial spoke (L <= R_IN - RH ~ 6.4) whose ends also move apart as it turns: 9-23 % strain at 20 deg. Leaves
crossing at mid-length (the v3 cross-springs, strain t theta / 2L) cannot cross the hub. Long curved leaves are the
only way to low strain in a drum of R 12.

The hub reaches the arm AXIALLY: a 55 deg cone (overhang from the vertical, printable without support) widens from
the hub post above the leaves into a plate at the top that joins the arm block. So the leaf annulus is free all
round (no neck through it) and the leaves are N-fold symmetric: their unloaded pivot shift is zero. In the finger
the hub would run on along the sway axis into the fork block instead (the same topology). The leaves are shorter
under the cone (their tops follow it with a gap): their height rises from ~10.8 at the hub to ~15.3 at the ring.

Models: 2D co-rotational beams (the flexsway.Plane element, own vectorised solver checked against flexsway on XSC09),
leaf height per element; 3D linear frame with flexsway.beam12 + flexsway_v5e.buckle for off-axis loads and buckling.
E PLA 3500 / PETG 2000 MPa and the strain limits are flexsway's assumptions.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import flexhinge as fh  # noqa: E402  (v3 geometry; read only)

fs = fh.fs
OUT = os.path.join(HERE, 'drumflex_results.json')
G = 9.81

# ----------------------------------------------------------------------------- drum geometry (mm)
H = fh.H                 # 20.8: coupon height = v3's = GRIP-0280's leaf zone + flange
RH = 3.5                 # hub post radius (holds 4 radial slots to r 2.0 in D2 / D3)
R_IN, R_OUT = 9.9, 12.0  # ring: R_OUT = the v5e lane limit (envelope()); 2.1 wall keeps 0.8 behind a 1.3 slot
RP = 13.2                # cone / top plate radius (coupon only: reaches the arm block)
SL = 0.7                 # cone underside slope dz / dr: 55 deg overhang from the vertical
ZTOP = 18.2              # cone underside at RP; plate RP from here to H (2.6 thick)
ZC = ZTOP - SL * (RP - RH)   # cone underside at the hub post (11.41)
GAP_Z = 0.6              # leaf / ring top below the cone underside
RING_TOP = ZC + SL * (R_IN - RH) - GAP_Z
ZF = 12.6                # arm block's pocket bottom (root face); the plate overlaps it by RP - ZF
CONN_X = 6.0             # connector |x| from the plate into the arm block (band ZTOP .. H)
R_BASE = 13.8            # base block face (arc) and support: >= RP + 0.6 so the turning plate clears it
SUP_A = 55.0             # ring support to the base block: |angle from -Y| <= SUP_A, z 0 .. RING_TOP
EXT = 0.6                # fused leaf ends run this far into hub / ring
T_TAB, TAB_HUB, TAB_RING = 1.6, 1.5, 1.3   # D2 / D3 tab thickness, depth into the hub / ring
SLOT_C = 0.05            # D2 slot clearance per side (drawn; vertical slots print ~0.05-0.1 small: snug)
GLUE_C = 0.10            # D3 glue gap per side
END_C = 0.15             # radial end clearance of a tab in its slot / pocket
FLOOR = 0.4              # D2 ring slot floor (the loose leaf stands on it)
JIG_T, JIG_D = 3.0, 3.25  # assembly jig plate over the 4 dowels: thickness, hole (D3 dowel + 0.125 per side)
STOP = fh.STOP

# leaf families: polar angle W * smoothstep, radius R_IN -> RH as u + c sin(2 pi u) / 2 pi (fast radial runs at both
# ends, so the leaf leaves the ring and the hub square and does not hug them)
RC = 0.3
# Why 2 leaves (not 3 or 4): inside R 12 the FE puts neighbouring leaves of every 3- or 4-leaf layout that keeps strain
# <= 1 % into each other before +-25 deg (leaf-leaf gap -0.1 .. -0.9 mm; README, rejected layouts). Two leaves 180 deg
# apart keep the drum point-symmetric, so the unloaded pivot shift is still zero.
FAMILY = {
    'A2': dict(N=2, W=300.0, c=0.3, desc='2 S-spiral leaves, 300 deg wrap, radial ends'),
    'C2': dict(N=2, W=380.0, c=0.25, desc='2 S-spiral arms, 380 deg wrap (clock spring), radial ends'),
}

# ----------------------------------------------------------------------------- the coupons / parts
VARIANTS = [
    dict(id='D1', fam='A2', t=0.9, kind='one', label='D1 DRUM',
         what='one-piece drum: hub + 2 S-spiral leaves (t 0.9, wrap 300 deg) + ring, all printed together'),
    dict(id='D2', fam='A2', t=0.8, kind='slot', label='D2 SLOT',
         what='multi-part drum: base + ring with 2 slots, arm + hub with 2 slots, 2 loose leaves (sets t 0.6 / 0.8 / 1.0) slid in'),
    dict(id='D3', fam='A2', t=0.9, kind='glue', label='D3 GLUE',
         what='split drum (user concept): base half with ring + leaf A, finger half with hub + leaf B, glued tabs, A-B'),
    dict(id='D4', fam='C2', t=0.8, kind='one', label='D4 CLOCK',
         what='one-piece clock-spring drum: hub + 2 S-spiral arms (t 0.8, wrap 380 deg) + ring: the soft reference'),
]
BY_ID = {v['id']: v for v in VARIANTS}
D2_T = (0.6, 0.8, 1.0)   # loose leaf sets; D2 is modelled / mounted with 0.8
PN = {'D1': 'GRIP-0288', 'D2_base': 'GRIP-0289', 'D2_hub': 'GRIP-0290', 'D2_leaf06': 'GRIP-0291', 'D2_leaf08': 'GRIP-0292',
      'D2_leaf10': 'GRIP-0293', 'D3_base': 'GRIP-0294', 'D3_hub': 'GRIP-0295', 'D4': 'GRIP-0296', 'JIG': 'GRIP-0297'}
REJECTED = {}   # filled by predict_rejected()


def smooth(u):
    return 3 * u * u - 2 * u ** 3


def htop(r):
    """Leaf top (z) at radius r: the cone underside minus GAP_Z, capped at RING_TOP outside R_IN."""
    return min(ZC + SL * (max(r, RH) - RH) - GAP_Z, RING_TOP)


def leaf_path(fam, k, m=241):
    """Centre line of leaf k from the RING end (u 0, r R_IN) to the HUB end (u 1, r RH), (x, y) points.
    Polar angle from +Y toward +X; the ring end of leaf k sits at 360 k / N + W, the hub end at 360 k / N; the radius
    falls fast at both ends (radial runs) and slowly in the middle (family 'c')."""
    f = FAMILY[fam]
    u = np.linspace(0.0, 1.0, m)
    c = f.get('c', RC)
    r = R_IN + (RH - R_IN) * (u + c * np.sin(2 * math.pi * u) / (2 * math.pi))
    a = np.radians(360.0 / f['N'] * k + f['W'] * (1.0 - smooth(u)))
    return np.c_[r * np.sin(a), r * np.cos(a)]


def ring_angle(fam, k):
    f = FAMILY[fam]
    return (360.0 / f['N'] * k + f['W']) % 360.0


def hub_angle(fam, k):
    return (360.0 / FAMILY[fam]['N'] * k) % 360.0


def unit(a_deg):
    a = math.radians(a_deg)
    return np.array([math.sin(a), math.cos(a)])


def offset_poly(path, t, ext0=0.0, ext1=0.0, step=0.5):
    """Closed polygon of a leaf of thickness t around the centre line (resampled every `step`), its ends extended
    straight (along the end tangent: radial for these paths) by ext0 / ext1."""
    p = np.asarray(path, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = max(int(math.ceil(s[-1] / step)), 8)
    ss = np.linspace(0, s[-1], n + 1)
    q = np.c_[np.interp(ss, s, p[:, 0]), np.interp(ss, s, p[:, 1])]
    d = np.gradient(q, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    q[0] -= d[0] * ext0
    q[-1] += d[-1] * ext1
    nrm = np.c_[-d[:, 1], d[:, 0]]
    left, right = q + nrm * t / 2, q - nrm * t / 2
    return [tuple(map(float, x)) for x in np.vstack([left, right[::-1]])]


def rect_radial(a_deg, r0, r1, w):
    """Rectangle along the radius at polar angle a from r0 to r1, width w."""
    u = unit(a_deg)
    n = np.array([-u[1], u[0]])
    pts = [u * r0 + n * w / 2, u * r1 + n * w / 2, u * r1 - n * w / 2, u * r0 - n * w / 2]
    return [tuple(map(float, p)) for p in pts]


def circle(r, n=180, a0=0.0, a1=360.0):
    a = np.radians(np.linspace(a0, a1, n, endpoint=(a1 - a0) < 360.0))
    return [(float(r * math.sin(x)), float(r * math.cos(x))) for x in a]


def annulus_sector(r0, r1, a0, a1, n=None):
    """Polygon of the ring sector r0 .. r1 between polar angles a0 .. a1 (deg, from +Y toward +X)."""
    n = n or max(int(abs(a1 - a0)) + 1, 3)
    A = np.linspace(a0, a1, n)
    out = [(r1 * math.sin(math.radians(a)), r1 * math.cos(math.radians(a))) for a in A]
    out += [(r0 * math.sin(math.radians(a)), r0 * math.cos(math.radians(a))) for a in A[::-1]]
    return out


def ring_polys():
    """The ring as 2 half annuli (a full annulus is not one simple polygon)."""
    return [annulus_sector(R_IN, R_OUT, 0.0, 180.0, 181), annulus_sector(R_IN, R_OUT, 180.0, 360.0, 181)]


def support_poly():
    """Ring to base block: the sector |angle - 180| <= SUP_A between R_OUT - 0.5 and R_BASE + 0.6 (fixed)."""
    return annulus_sector(R_OUT - 0.5, R_BASE + 0.6, 180.0 - SUP_A, 180.0 + SUP_A, 2 * int(SUP_A) + 1)


def pads():
    """Rigid stop pads (v3 with zero pivot shift: an N-fold symmetric drum has none, verified by the model)."""
    pi = fh.rot((fh.AI, fh.LEG_Y), -STOP)
    po = fh.rot((fh.AO, fh.LEG_Y), -STOP)
    return pi, po


def base_poly():
    """v3 base block (front y -24, sides, pads) with its root face replaced by an arc r R_BASE between the pads."""
    (pix, piy), (pox, poy) = pads()
    a_pad = math.degrees(math.atan2(pix, piy))          # polar angle of the pad's inner point (~127 deg)
    arc = [(R_BASE * math.sin(math.radians(a)), R_BASE * math.cos(math.radians(a)))
           for a in np.linspace(a_pad + 4.0, 360.0 - a_pad - 4.0, 61)]
    return [(-fh.BASE_X, fh.BASE_Y0), (fh.BASE_X, fh.BASE_Y0), (fh.BASE_X, poy), (pox, poy), (pix, piy)] + arc + \
        [(-pix, piy), (-pox, poy), (-fh.BASE_X, poy)]


def arm_poly():
    """v3 arm block with its pocket bottom (root face) at y ZF."""
    AO, AI, LY, T, C = fh.AO, fh.AI, fh.LEG_Y, fh.ARM_TOP, fh.ARM_CH
    return [(-AO, LY), (-AI, LY), (-AI, ZF), (AI, ZF), (AI, LY), (AO, LY), (AO, T - C), (AO - C, T), (-(AO - C), T), (-AO, T - C)]


def connector_poly():
    """Plate band (ZTOP .. H) from inside the plate disc into the arm block."""
    return [(-CONN_X, RP - 3.0), (CONN_X, RP - 3.0), (CONN_X, ZF + 0.6), (-CONN_X, ZF + 0.6)]


def arm_parts():
    return [(arm_poly(), 0.0, H), (fh.lever_poly(), 0.0, H), (fh.pointer_poly(), 0.0, fh.H_LO)]


def fixed_parts():
    return [(base_poly(), 0.0, H)] + [(p, 0.0, fh.H_LO) for p in fh.frame_polys()]


# ----------------------------------------------------------------------------- leaves per part
def leaf_t(v, mount=None):
    return mount if mount is not None else v['t']


def leaves(v, t=None):
    """[(k, owner, polygon, z0, kind)] in the coupon frame. owner: 'one' (fused both ends), 'loose' (D2 leaf with a tab
    at each end), 'base' / 'hub' (D3: rooted in that half, a glue tab at the other end). Tops follow htop (cut by the
    cone-clearance frustum in CAD)."""
    fam = v['fam']
    t = t if t is not None else v['t']
    out = []
    for k in range(FAMILY[fam]['N']):
        p = leaf_path(fam, k)
        if v['kind'] == 'one':
            out.append((k, 'one', offset_poly(p, t, EXT, EXT), 0.0))
        elif v['kind'] == 'slot':
            out.append((k, 'loose', offset_poly(p, t, 0.3, 0.3), FLOOR))
        else:
            owner = 'base' if k % 2 == 0 else 'hub'
            out.append((k, owner, offset_poly(p, t, EXT if owner == 'base' else 0.3, EXT if owner == 'hub' else 0.3), 0.0))
    return out


def tabs(v, k, owner, clear=0.0):
    """Tab outlines (radial rectangles) of leaf k: [(end, polygon)], end 'hub' / 'ring'. clear > 0 gives the slot /
    pocket outline (clearance per side and END_C at the bottom)."""
    fam = v['fam']
    out = []
    ec = END_C if v['kind'] == 'glue' else SLOT_C      # end clearance: glue room in D3, snug in D2 (pivot wander)
    ends = {'loose': ('hub', 'ring'), 'base': ('hub',), 'hub': ('ring',), 'one': ()}[owner]
    for e in ends:
        if e == 'hub':
            a = hub_angle(fam, k)
            r0, r1 = RH - TAB_HUB - (ec if clear else 0.0), RH + (0.3 if not clear else 0.6)
        else:
            a = ring_angle(fam, k)
            r0, r1 = R_IN - (0.3 if not clear else 0.6), R_IN + TAB_RING + (ec if clear else 0.0)
        out.append((e, rect_radial(a, r0, r1, T_TAB + 2 * clear)))
    return out


# ----------------------------------------------------------------------------- fast 2D co-rotational FE
class FE:
    """The flexsway.Plane element (co-rotational Euler-Bernoulli, Crisfield) with a vectorised element tangent
    (finite differences per element) and per-element EA / EI. selftest() checks it against flexsway on XSC09."""

    def __init__(self):
        self.X, self.el, self.fix, self.fork, self.leafids = [], [], set(), set(), []

    def add_leaf(self, pts, Em, t, hfun, n):
        pts = np.asarray(pts, float)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        ss = np.linspace(0, s[-1], n + 1)
        q = np.c_[np.interp(ss, s, pts[:, 0]), np.interp(ss, s, pts[:, 1])]
        ids = []
        for p in q:
            self.X.append((float(p[0]), float(p[1])))
            ids.append(len(self.X) - 1)
        for a, b in zip(ids[:-1], ids[1:]):
            mid = (np.array(self.X[a]) + np.array(self.X[b])) / 2
            h = hfun(float(np.hypot(*mid)))
            d = np.subtract(self.X[b], self.X[a])
            self.el.append((a, b, Em * h * t, Em * h * t ** 3 / 12, float(np.hypot(*d)), float(math.atan2(d[1], d[0]))))
        self.fix.add(ids[0])
        self.fork.add(ids[-1])
        self.leafids.append(ids)
        return ids

    def setup(self):
        self.X = np.array(self.X)
        self.N = len(self.X)
        e = np.array(self.el, float)
        self.ei, self.ej = e[:, 0].astype(int), e[:, 1].astype(int)
        self.EA, self.EI, self.L0, self.b0 = e[:, 2], e[:, 3], e[:, 4], e[:, 5]
        self.free = np.array([i for i in range(self.N) if i not in self.fix and i not in self.fork], int)
        self.forkl = np.array(sorted(self.fork), int)
        nq = 2 + 3 * len(self.free)
        B = np.zeros((3 * self.N, nq))
        for i in self.forkl:
            B[3 * i, 0] = B[3 * i + 1, 1] = 1.0
        for k, i in enumerate(self.free):
            B[3 * i:3 * i + 3, 2 + 3 * k:5 + 3 * k] = np.eye(3)
        self.B, self.nq = B, nq
        self.idx = np.stack([3 * self.ei, 3 * self.ei + 1, 3 * self.ei + 2, 3 * self.ej, 3 * self.ej + 1, 3 * self.ej + 2], 1)
        return self

    def U(self, q, phi):
        U = np.zeros((self.N, 3))
        c, s = math.cos(phi), math.sin(phi)
        p = self.X[self.forkl]
        U[self.forkl, 0] = c * p[:, 0] - s * p[:, 1] - p[:, 0] + q[0]
        U[self.forkl, 1] = s * p[:, 0] + c * p[:, 1] - p[:, 1] + q[1]
        U[self.forkl, 2] = phi
        U[self.free] = q[2:].reshape(-1, 3)
        return U

    def _elf(self, xi, yi, ti, xj, yj, tj):
        dx, dy = xj - xi, yj - yi
        ln = np.hypot(dx, dy)
        beta = np.arctan2(dy, dx)
        rb = np.angle(np.exp(1j * (beta - self.b0)))
        t1 = np.angle(np.exp(1j * (ti - rb)))
        t2 = np.angle(np.exp(1j * (tj - rb)))
        Nf = self.EA * (ln - self.L0) / self.L0
        k = self.EI / self.L0
        M1, M2 = k * (4 * t1 + 2 * t2), k * (2 * t1 + 4 * t2)
        c, s = dx / ln, dy / ln
        V = (M1 + M2) / ln
        return np.stack([-c * Nf - s * V, -s * Nf + c * V, M1, c * Nf + s * V, s * Nf - c * V, M2], 1), (Nf, M1, M2)

    def _state(self, U):
        P = self.X + U[:, :2]
        return [P[self.ei, 0], P[self.ei, 1], U[self.ei, 2], P[self.ej, 0], P[self.ej, 1], U[self.ej, 2]]

    def internal(self, U):
        f, _ = self._elf(*self._state(U))
        F = np.zeros(3 * self.N)
        np.add.at(F, self.idx.ravel(), f.ravel())
        return F

    def tangent(self, U):
        st = self._state(U)
        f0, _ = self._elf(*st)
        h = 1e-7
        Ke = np.zeros((len(self.ei), 6, 6))
        for d in range(6):
            s2 = list(st)
            s2[d] = s2[d] + h
            Ke[:, :, d] = (self._elf(*s2)[0] - f0) / h
        K = np.zeros((3 * self.N, 3 * self.N))
        np.add.at(K, (self.idx[:, :, None], self.idx[:, None, :]), Ke)
        return K

    def solve(self, phi, F, q0, tol=1e-9, it=50):
        q = q0.copy()
        Fv = np.zeros(self.nq)
        Fv[:2] = F
        for _ in range(it):
            U = self.U(q, phi)
            r = self.B.T @ self.internal(U) - Fv
            if np.abs(r).max() < tol:
                return q, True
            q = q - np.linalg.solve(self.B.T @ self.tangent(U) @ self.B, r)
        r = self.B.T @ self.internal(self.U(q, phi)) - Fv
        return q, bool(np.abs(r).max() < 1e-6)

    def moment(self, q, phi):
        U = self.U(q, phi)
        f = self.internal(U).reshape(-1, 3)
        p = self.X[self.forkl] + U[self.forkl, :2]
        ff = f[self.forkl]
        return float((p[:, 0] * ff[:, 1] - p[:, 1] * ff[:, 0] + ff[:, 2]).sum())

    def strain(self, q, phi, t):
        _, (Nf, M1, M2) = self._elf(*self._state(self.U(q, phi)))
        eb = np.maximum(np.abs(M1), np.abs(M2)) * (t / 2) / self.EI
        return float((eb + np.abs(Nf / self.EA)).max())

    def nodes(self, q, phi):
        return self.X + self.U(q, phi)[:, :2]


def leaf_height_fun(v):
    z0 = FLOOR if v['kind'] == 'slot' else 0.0
    return lambda r: htop(r) - z0


def plane(v, mat='PLA', t=None, n=48):
    """2D model of a drum: every leaf from its ring end (clamped) to its hub end (on the moving hub), heights from
    htop. Joints (fused, slot, glue) are taken as rigid clamps at R_IN / RH (slot play: see slot_wander)."""
    t = t if t is not None else v['t']
    M = FE()
    for k in range(FAMILY[v['fam']]['N']):
        M.add_leaf(leaf_path(v['fam'], k), fs.E[mat], t, leaf_height_fun(v), n)
    return M.setup()


def sweep(M, t, F=(0.0, 0.0), to=STOP, step=1.0):
    """rows (phi, ux, uy, torque, strain), 0 -> +-to; None if a step does not converge."""
    rows = [(0.0, 0.0, 0.0, 0.0, 0.0)]
    if F != (0.0, 0.0):
        q, ok = M.solve(0.0, F, np.zeros(M.nq))
        rows = [(0.0, q[0], q[1], M.moment(q, 0.0), M.strain(q, 0.0, t))]
    for sg in (1, -1):
        q = np.zeros(M.nq)
        for ph in np.arange(step, to + 1e-9, step):
            q, ok = M.solve(math.radians(sg * ph), F, q)
            if not ok:
                return None
            rows.append((sg * ph, q[0], q[1], M.moment(q, math.radians(sg * ph)), M.strain(q, math.radians(sg * ph), t)))
    return sorted(rows)


def leaf_gaps(M, q, phi, t, skip=1.0):
    """Smallest face-to-face gap between different leaves, and from each leaf to the hub post / ring (nodes within
    `skip` of the leaf's own roots left out for its own hub / ring)."""
    P = M.nodes(q, phi)
    hub_c = np.array([q[0], q[1]])
    best_ll, best_lh, best_lr = 9e9, 9e9, 9e9
    for i, ids in enumerate(M.leafids):
        A = P[ids]
        sA = np.r_[0, np.cumsum(np.hypot(*np.diff(M.X[ids], axis=0).T))]
        keep = (sA > skip) & (sA < sA[-1] - skip)
        r_hub = np.hypot(*(A - hub_c).T)
        r_ring = np.hypot(*A.T)
        best_lh = min(best_lh, (r_hub[keep] - RH).min() - t / 2)
        best_lr = min(best_lr, (R_IN - r_ring[keep]).min() - t / 2)
        for j in range(i + 1, len(M.leafids)):
            B = P[M.leafids[j]]
            d = np.sqrt(((A[:, None] - B[None]) ** 2).sum(-1)).min() - t
            best_ll = min(best_ll, d)
    return best_ll, best_lh, best_lr


# ----------------------------------------------------------------------------- 3D frame (off-axis, buckling)
def frame3d(v, mat='PLA', t=None, n=24):
    """3D linear frame in flexsway's world axes (X = hinge axis = coupon z, centred on the load slot bottom H / 2;
    Y = coupon x; Z = coupon y): each leaf element is a beam at its own mid-height with its own height as width.
    Ring ends clamped, hub ends on the rigid hub (master at the pivot, mid-height)."""
    t = t if t is not None else v['t']
    Em = fs.E[mat]
    z0 = FLOOR if v['kind'] == 'slot' else 0.0
    nodes, info = [], []
    fix, fork = set(), set()
    elems = []
    for k in range(FAMILY[v['fam']]['N']):
        p = leaf_path(v['fam'], k)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        ss = np.linspace(0, s[-1], n + 1)
        q = np.c_[np.interp(ss, s, p[:, 0]), np.interp(ss, s, p[:, 1])]
        ids = []
        for i in range(n + 1):
            nodes.append(None)
            ids.append(len(nodes) - 1)
        for i in range(n):
            mid = (q[i] + q[i + 1]) / 2
            h = htop(float(np.hypot(*mid))) - z0
            zc = z0 + h / 2 - H / 2
            elems.append((ids[i], ids[i + 1], (zc, q[i][0], q[i][1]), (zc, q[i + 1][0], q[i + 1][1]), h))
        fix.add(ids[0])
        fork.add(ids[-1])
    # node positions: mean of the element ends that meet there (heights differ slightly between neighbours)
    acc = {}
    for a, b, pa, pb, h in elems:
        acc.setdefault(a, []).append(pa)
        acc.setdefault(b, []).append(pb)
    nodes = [np.mean(acc[i], axis=0) for i in range(len(nodes))]
    N = len(nodes)
    K = np.zeros((6 * N, 6 * N))
    for a, b, pa, pb, h in elems:
        ke, inf = fs.beam12(nodes[a], nodes[b], Em, h, t, None)
        idx = list(range(6 * a, 6 * a + 6)) + list(range(6 * b, 6 * b + 6))
        K[np.ix_(idx, idx)] += ke
        info.append((a, b, inf))
    free = [i for i in range(N) if i not in fix and i not in fork]
    nr = 6 * len(free) + 6
    Tm = np.zeros((6 * N, nr))
    for j, i in enumerate(free):
        Tm[6 * i:6 * i + 6, 6 * j:6 * j + 6] = np.eye(6)
    for i in fork:
        Tm[6 * i:6 * i + 6, nr - 6:] = fs.rigid_link(nodes[i])
    return dict(Kr=Tm.T @ K @ Tm, Tm=Tm, info=info, N=N, Em=Em)


def offaxis(v, mat='PLA', t=None):
    """v3's off-axis cases (flexhinge.offaxis) plus the v5e MCP loads in 3D (sway free) and buckling."""
    import flexsway_v5e as fv
    m = frame3d(v, mat, t)
    C = np.linalg.inv(m['Kr'])[-6:, -6:]

    def u(w):
        return C @ np.asarray(w, float)
    push = u((1.0, 0, 0, 0, fh.R_LOAD, 0))
    twist = u((0, 0, 0, 0, 0, 10.0))
    pull = u((0, 0, 10.0, 0, 0, 0))
    side = u((0, 5.0, 0, 0, 0, 0))
    out = dict(push1N_at_slot_mm=float(push[0] + fh.R_LOAD * push[4]), twist10Nmm_deg=float(math.degrees(twist[5])),
               pull10N_mm=float(pull[2]), side5N_mm=float(math.hypot(side[1], side[2])))
    out['buckle_push_N'] = float(fv.buckle(m, (0, 0, -1.0, 0, 0, 0))[0])
    out['buckle_push_held_N'] = float(fv.buckle(m, (0, 0, -1.0, 0, 0, 0), held=(3,))[0])
    return out


# ----------------------------------------------------------------------------- predictions
def predict(v, t=None):
    t = t if t is not None else v['t']
    r = dict(id=v['id'], what=v['what'], fam=v['fam'], N=FAMILY[v['fam']]['N'], W=FAMILY[v['fam']]['W'], t=t,
             leaf_len=float(np.hypot(*np.diff(leaf_path(v['fam'], 0), axis=0).T).sum()),
             h_hub=htop(RH) - (FLOOR if v['kind'] == 'slot' else 0.0), h_ring=RING_TOP - (FLOOR if v['kind'] == 'slot' else 0.0))
    for mat in ('PLA', 'PETG'):
        M = plane(v, mat, t)
        rows = sweep(M, t)
        assert rows is not None, (v['id'], mat)
        ph = np.array([x[0] for x in rows])

        def at(a, col):
            return max(float(np.interp(a, ph, [abs(x[col]) for x in rows])), float(np.interp(-a, ph, [abs(x[col]) for x in rows])))
        sh = [math.hypot(x[1], x[2]) for x in rows]
        d = dict(torque10=at(10, 3), torque20=at(20, 3), torque25=at(STOP, 3),
                 torque20_pos=float(np.interp(20, ph, [abs(x[3]) for x in rows])),
                 torque20_neg=float(np.interp(-20, ph, [abs(x[3]) for x in rows])),
                 strain20=at(20, 4), strain25=at(STOP, 4),
                 shift10=max(s for s, x in zip(sh, rows) if abs(x[0]) <= 10 + 1e-9),
                 shift20=max(s for s, x in zip(sh, rows) if abs(x[0]) <= 20 + 1e-9),
                 shift25=max(sh))
        for a in (10, 20):
            d[f'grams{a}'] = d[f'torque{a}'] / (fh.R_LOAD * math.cos(math.radians(a))) / G * 1000.0
        if mat == 'PLA':
            r['curve'] = [[round(x[0], 2), round(x[1], 5), round(x[2], 5), round(x[3], 3), round(x[4], 5)] for x in rows]
            # loaded pivot shift over +-20 (v5e loads at the pivot: Fz along the arm toward the base, Fy sideways)
            r['loaded'] = {}
            for nm, F in (('Fz14', (0.0, -fs.F_HOLD)), ('Fz60', (0.0, -fs.F_PEAK)), ('Fy5', (5.0, 0.0))):
                rr = sweep(M, t, F, to=20.0, step=2.0)
                r['loaded'][nm] = dict(converged=rr is not None,
                                       shift_max=None if rr is None else max(math.hypot(x[1], x[2]) for x in rr),
                                       strain=None if rr is None else max(x[4] for x in rr))
            # leaf gaps at rest and at the stops (deformed, unloaded)
            g = {'0': leaf_gaps(M, np.zeros(M.nq), 0.0, t)}
            for sg in (1, -1):
                q = np.zeros(M.nq)
                for a in np.arange(1.0, STOP + 1e-9, 1.0):
                    q, ok = M.solve(math.radians(sg * a), (0.0, 0.0), q)
                    if abs(a % 5.0) < 1e-9:
                        g[f"{'+' if sg > 0 else '-'}{int(a)}"] = leaf_gaps(M, q, math.radians(sg * a), t)
            r['gaps'] = {k: dict(leaf_leaf=x[0], leaf_hub=x[1], leaf_ring=x[2]) for k, x in g.items()}
            r['gap_min'] = {n: min(x[i] for x in g.values()) for i, n in enumerate(('leaf_leaf', 'leaf_hub', 'leaf_ring'))}
        d['offaxis'] = offaxis(v, mat, t)
        r[mat] = d
    return r


def predict_rejected():
    """Straight leaves in the same drum (why the coupons use curved ones): 4 radial spokes RH -> R_IN, t 0.9, full
    coupon height; and 4 straight 'tangential' leaves (on lines 3 mm off the axis) between the same radii."""
    out = {}
    for nm, off in (('radial spokes', 0.0), ('straight tangential (3 mm off axis)', 3.0)):
        M = FE()
        for k in range(4):
            a = math.radians(90.0 * k)
            u_, n_ = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
            r0 = math.sqrt(max(R_IN ** 2 - off ** 2, 0))
            r1 = math.sqrt(max(RH ** 2 - off ** 2, 0))
            M.add_leaf([u_ * r0 + n_ * off, u_ * r1 + n_ * off], fs.E['PLA'], 0.9, lambda r: H, 24)
        M.setup()
        q = np.zeros(M.nq)
        last = None
        for a in np.arange(0.5, 20.0 + 1e-9, 0.5):
            q, ok = M.solve(math.radians(a), (0.0, 0.0), q)
            if not ok:
                break
            last = (float(a), M.moment(q, math.radians(a)), M.strain(q, math.radians(a), 0.9))
        out[nm] = dict(reached_deg=last[0], torque=last[1], strain=last[2],
                       strain_10deg_est=last[2] * 10.0 / last[0] if last[0] < 10 else None)
    REJECTED.update(out)
    return out


REJECTED_CURVED = [   # (N, W, c, t): 3- and 4-leaf S-spiral layouts inside R 12 (the user's "3 or 4 leaves")
    (4, 320.0, 0.0, 0.9), (4, 270.0, 0.8, 0.9), (4, 200.0, 0.4, 0.9), (3, 330.0, 0.0, 0.9), (3, 300.0, 0.8, 0.9),
    (3, 240.0, 0.5, 0.8)]


def _curved_case(args):
    N, W, c, t = args
    FAMILY['_rej'] = dict(N=N, W=W, c=c, desc='rejected')
    v = dict(id='rej', fam='_rej', t=t, kind='one')
    M = plane(v, 'PLA', t)
    g = [leaf_gaps(M, np.zeros(M.nq), 0.0, t)]
    T, e = 0.0, 0.0
    for sg in (1, -1):
        q = np.zeros(M.nq)
        for a in np.arange(1.0, STOP + 1e-9, 1.0):
            q, ok = M.solve(math.radians(sg * a), (0.0, 0.0), q)
            if abs(a % 5.0) < 1e-9:
                g.append(leaf_gaps(M, q, math.radians(sg * a), t))
            if abs(a - 20.0) < 1e-9:
                T = max(T, abs(M.moment(q, math.radians(sg * a))))
                e = max(e, M.strain(q, math.radians(sg * a), t))
    del FAMILY['_rej']
    return dict(N=N, W=W, c=c, t=t, torque20=T, strain20=e, gap_leaf_leaf_rest=g[0][0],
                gap_leaf_leaf_min=min(x[0] for x in g), gap_leaf_ring_min=min(x[2] for x in g))


def predict_rejected_curved():
    """Why D1 has 2 leaves: every 3- / 4-leaf layout tried puts leaves into each other (gap < 0) before +-25 deg or
    strains > 1 %; run in parallel processes."""
    import multiprocessing as mp
    with mp.get_context('fork').Pool(min(len(REJECTED_CURVED), 6)) as pool:
        return pool.map(_curved_case, REJECTED_CURVED)


def xsc09_loaded():
    """v3's XSC09 (= GRIP-0280) with the same loaded-shift cases (2D, PLA), for the side-by-side table."""
    ty = fh.BY_ID['XSC09']
    v = fh.variant(ty)
    w = fs.widths(v)
    M = FE()
    for k, (pg, pf) in enumerate(v['leaves'], 1):
        M.add_leaf([pg, pf], fs.E['PLA'], 0.9, (lambda ww: (lambda r: ww))(w[k]), 20)
    M.setup()
    out = {}
    for nm, F in (('Fz14', (0.0, -fs.F_HOLD)), ('Fz60', (0.0, -fs.F_PEAK)), ('Fy5', (5.0, 0.0))):
        rr = sweep(M, 0.9, F, to=20.0, step=2.0)
        out[nm] = None if rr is None else max(math.hypot(x[1], x[2]) for x in rr)
    rr = sweep(M, 0.9, to=20.0, step=0.5)
    out['torque20'] = max(abs(x[3]) for x in rr if abs(abs(x[0]) - 20) < 1e-9)
    out['shift20'] = max(math.hypot(x[1], x[2]) for x in rr)
    out['strain20'] = max(x[4] for x in rr)
    return out


def selftest():
    """The vectorised FE = flexsway.Plane on XSC09 (kit results: 65.75 N mm, 0.2333 mm, 0.863 %)."""
    k = json.load(open(os.path.join(fh.AF, 'flexsway_v5e_results.json')))
    x = xsc09_loaded()
    return dict(torque20=x['torque20'], ref_torque20=k['torque20'], shift20=x['shift20'], ref_shift=k['shift_max'],
                strain20=x['strain20'], ref_strain=k['strain'],
                ok=abs(x['torque20'] / k['torque20'] - 1) < 1e-4 and abs(x['shift20'] - k['shift_max']) < 1e-4
                and abs(x['strain20'] - k['strain']) < 1e-6, xsc09=x)


def slot_wander():
    """D2 pivot wander from the drawn slot play (rigid leaves; upper bound). Each leaf has a radial tab at the hub and
    at the ring; the 2 leaves lie 180 deg apart, so their tabs are on one line through the axis. Across that line a tab
    can move SLOT_C each way in each slot; along it the hub can move until one tab end reaches its slot end (SLOT_C
    at the hub and at the ring). Hub vs ring: up to 2 SLOT_C in any direction, turn 2 SLOT_C / tab radius.
    How it is kept small: slot = tab + 0.05 per side and at the end (vertical slots print ~0.05-0.1 small, so the
    printed play is likely ~0 and the leaf is a light press); the jig sets the arm at 0 deg while the leaves go in."""
    r_tab = RH - TAB_HUB / 2
    return dict(translate_mm=2 * SLOT_C, turn_deg=math.degrees(2 * SLOT_C / r_tab), note='drawn, upper bound')


# ----------------------------------------------------------------------------- envelope in the finger (v5e)
def envelope():
    """Largest drum round the v5e sway axis (x along the axis, (y, z) about (0, Z_MCP 60.5)) in the leaf zone
    x 16.5 .. 37.3: sections of the v5e flexure part GRIP-0280 and frame GRIP-0279 there, and the lane width."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import plates
    import verify_flex_hinges as vf
    zm = 60.5
    d = os.path.join(ROOT, 'articulated_finger/v5e_flex-sway/exports')
    res = dict(axis='world X through (y 0, z 60.5)', zone_x=[fs.LEAF_X[0], 37.3], length=37.3 - fs.LEAF_X[0])
    for nm, key in (('GRIP-0280_fork-flexure-xsc_X1.stl', 'fork_flexure'), ('GRIP-0279_frame-brick-flex-slot_X1.stl', 'frame')):
        T = plates.read_stl(os.path.join(d, nm))[:, :, [1, 2, 0]].copy()
        ys, zs = [], []
        for x in np.arange(17.0, 37.0, 2.0):
            s = vf.section(T, x)
            if len(s):
                p = s.reshape(-1, 2)
                ys += [p[:, 0].min(), p[:, 0].max()]
                zs += [p[:, 1].min() - zm, p[:, 1].max() - zm]
        res[key] = dict(y=[float(min(ys)), float(max(ys))], z=[float(min(zs)), float(max(zs))])
    lane = 24.0      # v5 lane: finger pitch 22 target / 24 max (cad-mechanism, v5 lane round)
    res['lane_max'] = lane
    res['R_max'] = float(min(lane / 2, max(abs(x) for x in res['fork_flexure']['y']), abs(res['fork_flexure']['z'][0]),
                             res['fork_flexure']['z'][1]))
    res['note'] = ('The v5e flexure part fills |y| <= 12.0, z -13.0 .. +12.66 about the axis over the whole leaf zone '
                   '(the verify / scan found no other body within 0.3 of that zone over the pose grid); the lane allows 24 '
                   'wide. Largest drum: R 12.0 x 20.8 long. The frame top is at z -6.2 there: a drum ring of R 12 needs '
                   'the frame reshaped below it (new frame), as GRIP-0279 was for the XSC.')
    return res


def fits(v):
    return R_OUT <= envelope_cache()['R_max'] + 1e-9


_ENV = {}


def envelope_cache():
    if not _ENV:
        _ENV.update(envelope())
    return _ENV


def main(argv):
    if argv[:1] == ['envelope']:
        print(json.dumps(envelope(), indent=1))
        return 0
    st = selftest()
    print('selftest FE vs flexsway (XSC09):', {k: (round(x, 5) if isinstance(x, float) else x) for k, x in st.items() if k != 'xsc09'})
    assert st['ok'], st
    env = envelope_cache()
    print('envelope R_max', env['R_max'], 'fork part', env['fork_flexure'], 'frame', env['frame'])
    res = dict(geometry=dict(H=H, RH=RH, R_IN=R_IN, R_OUT=R_OUT, RP=RP, SL=SL, ZTOP=ZTOP, ZC=ZC, GAP_Z=GAP_Z, RING_TOP=RING_TOP,
                             ZF=ZF, R_BASE=R_BASE, T_TAB=T_TAB, TAB_HUB=TAB_HUB, TAB_RING=TAB_RING, SLOT_C=SLOT_C, GLUE_C=GLUE_C,
                             END_C=END_C, FLOOR=FLOOR, STOP=STOP, family=FAMILY),
               assumptions=dict(E=fs.E, nu=fs.NU, eps_allow=fs.EPS_ALLOW, loads=dict(Fz14=fs.F_HOLD, Fz60=fs.F_PEAK, Fy5=5.0),
                                brake_hold_nmm=121.0),
               selftest=st, envelope=env, rejected=predict_rejected(),
               rejected_curved=predict_rejected_curved(), slot_wander=slot_wander(), variants={})
    print('rejected straight-leaf drums', REJECTED)
    for x in res['rejected_curved']:
        print('rejected curved', {k: round(y, 4) for k, y in x.items()}, flush=True)
    for v in VARIANTS:
        ts = D2_T if v['kind'] == 'slot' else (v['t'],)
        for t in ts:
            key = v['id'] if t == v['t'] else f"{v['id']}_t{t}"
            r = predict(v, t)
            r['fits_envelope'] = bool(R_OUT <= env['R_max'] + 1e-9)
            res['variants'][key] = r
            p = r['PLA']
            print(f"{key:7s} t {t}: T10 {p['torque10']:.1f} T20 {p['torque20']:.1f} (+{p['torque20_pos']:.1f} / -{p['torque20_neg']:.1f}) "
                  f"T25 {p['torque25']:.1f} | strain20 {p['strain20'] * 100:.2f} % strain25 {p['strain25'] * 100:.2f} % | shift25 "
                  f"{p['shift25']:.4f} | loaded " + ', '.join(f"{k} {x['shift_max']:.3f}" if x['converged'] else f"{k} no conv"
                                                            for k, x in r['loaded'].items()) +
                  f" | gap min (0 .. +-25) leaf-leaf {r['gap_min']['leaf_leaf']:.2f} leaf-hub {r['gap_min']['leaf_hub']:.2f} leaf-ring {r['gap_min']['leaf_ring']:.2f}" +
                  f" | push {p['offaxis']['push1N_at_slot_mm']:.3f} twist {p['offaxis']['twist10Nmm_deg']:.3f} side {p['offaxis']['side5N_mm']:.4f} "
                  f"buckle {p['offaxis']['buckle_push_N']:.1f} / held {p['offaxis']['buckle_push_held_N']:.1f} N", flush=True)
    json.dump(res, open(OUT, 'w'), indent=1, default=float)
    print('wrote', os.path.relpath(OUT, ROOT))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
