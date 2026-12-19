"""Concept v5_pads_slim: the v5b finger with 12 mm deep phalanges and deeper slide-in TPU pads (massing stage: NO part
numbers, NO exports).

User (2026-12-13), after concepts/v5_pads_thin: "How is this thinner? The structure should be smaller in x diretion. so
there is more space to slide in larger pads". Chosen: phalanx depth "12 mm", "Concept first". Decision after the
feasibility study (tools/depth_v5_slim.py; option A, user 2026-12-13): body 12 deep (palm face -8 -> -6, back +8 -> +6
between the knuckles), the joints keep an R 8 hump on the back, the DIP link is re-fitted (coupling within 3 deg of
v5), lugs stay where they are as local bosses below the pad band ("Bumps below pads"), the crank pivot Q and the crank
room move as needed.

    python3 articulated_finger/tools/gen_v5_slim.py [S1_finray ...]      concepts/v5_pads_slim/cad/<design>.json
    python3 articulated_finger/tools/verify_v5_slim.py [design ...]      (builds the .sc, then checks; --merge)

How it is built (gen_v5.py, gen_v5_pads.py, padsv5.py are NOT changed: everything is patched here, before / after import):
  DIP link     fingerlinks3.P['P1'] / ['D1'] re-fitted for the 12 mm body (depth_v5_slim.py, corrected search 2026-12-13:
               the search's first pick P1 (-1.95, -4.5) below the PIP would put the P1 pin through the middle's tongue
               layers; this layout keeps v5's arrangement, P1 above the PIP in the proximal's cheeks through an arc slot
               in the middle's tongues). Link bar 2.4 x 2.4 (v5: 5 wide), bosses r 3.05 (D3.4 turning hole + 1.35); its sweep
               slots are cut in the link's true shape (bosses and bar hulled separately, sweep_slim).
  curl crank   v5b's, unchanged (CRANK_V5; Q (-3.37, 8.34), R_E 9, crank stops, rods). Moving Q behind x -6 + 1.35 was
               tried and fails (see CRANK_V5 below); the crank room stays below the proximal's palm step instead.
  phalanges    the v5b X2 phalanges, then trimmed: palm side x < -6 (proximal from the palm step z 76.2: the MCP root,
               lug bosses and crank room stay at x -8 below it, "bumps below pads"), back side x > 6 except inside R 8
               about each joint axis (the knuckle humps; proximal from z 70.0: heels and the MCP stay), distal tip round
               R 6 about (0, 146.5) (v5b R 8 about 144.5: the tip stays at z 152.5).
  pads         padsv5 envelope set 'slimfinger': middle and distal palm faces x -6 / tip r 6 (padsv5 runs with R 6 for
               them), proximal as concept v5_pads_thin (R 8 with a recess to x -6 above z 76.2, same slots and dimples);
               the front faces at the fist limit: inserts 6.5 / 7.5 / 6.5 deep (ENVSETS below).
Everything else (fork, brick, rods, levers, brakes, pins) is v5b X2's, built by gen_v5.build('b').
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# ---------------------------------------------------------------- 1. DIP link (before anything imports fingerlinks3)
import fingerlinks3 as fl3  # noqa: E402

P1_SLIM = (0.0, 4.75)          # proximal frame, from the PIP axis (x, z): above the PIP in the cheeks (arc slot in the middle)
D1_SLIM = (-2.75, 4.5)         # distal frame, from the DIP axis
_V5_LINK = dict(P1=fl3.P['P1'], D1=fl3.P['D1'])
fl3.P = dict(fl3.P, P1=(round(math.hypot(*P1_SLIM), 6), round(math.degrees(math.atan2(P1_SLIM[1], P1_SLIM[0])), 6)),
             D1=(round(math.hypot(*D1_SLIM), 6), round(math.degrees(math.atan2(D1_SLIM[1], D1_SLIM[0])), 6)))
fl3.check = lambda q=None: None   # v3's check asserts the 16 mm outline; the slim link is checked by depth_v5_slim + the verifier

import finger_common as f  # noqa: E402
import fingerv5 as m5  # noqa: E402   (dip_of_pip tables now from the slim link)
import gen_v5 as v5  # noqa: E402
import gen_v5_pads as gp  # noqa: E402
import padsv5 as pd  # noqa: E402
import pillowpads as pp  # noqa: E402   (registers the pillow designs in padsv5.DESIGN_FNS before _wrap_pd wraps them)
from finger_common import c, prism_xz  # noqa: E402

g = v5.g
CDIR = 'articulated_finger/concepts/v5_pads_slim'
VIEW = '~/Documents/cad_view/articulated_finger_v5_pads_slim'
HALF = 6.0                     # body half depth (palm face -6, back face +6)
HUMP = 8.0                     # knuckle round on the back (v5's R 8, kept)
WALL = 1.35                    # minimum printed wall (3 perimeters, cad-print-kit)
L2_BAR, L2_BOSS = 1.2, 3.05    # DIP link: half width (bar 2.4 x 2.4, v5: 5 x 2.4; the middle pad slot floor keeps 1.35 to its sweep), boss radius (D3.4 turning hole + 1.35)
BACK_Z0 = 70.0                 # proximal back trim starts here: heels (top z 69.8) and the MCP below stay
CRANK_V5 = True                # curl crank = v5b's (Q (-3.37, 8.34), R_E 9, same rods, stops, horn ranges). The alternative
#   (CRANK_V5 = False: Q moved to x Q_X on the R_E circle, slim_lanes) keeps the crank room 1.35 behind the x -6 face but fails:
#   with Q.x -1.8 the transmission floor (cos 0.25 at sway 20) needs R_E <= 6.5, and then the curl rod passes 1.88 from Q's
#   axis (v5b 3.54): at MCP 90 / full curl it hits the Q axle (find_limits: MCP stops at 79.6 by pin_q / rod_curl,
#   verify 2026-12-13); Q.x -1.2 .. -0.6 or -2.2 .. -3.0 at R_E 6 .. 9 all fall under the transmission floor (scan 2026-12-13).
Q_X = -1.8                     # CRANK_V5 = False only: crank pivot x (crank room front = Q_X - 2.85 = -6 + 1.35)
R_E = 6.5                      # CRANK_V5 = False only: crank arm to E (v5: 9)
PIP_STOPS = (-2.0, 92.8)       # v3's spur / crease stops (unchanged geometry)


# ---------------------------------------------------------------- 2. curl crank with Q moved back
B0_V5 = (5.1, -4.71)           # crank point B at the straight pose: kept where v5 has it (the crank's B boss then clears the
#                                brick's low block and the fork bridge as in v5; the dorsal link keeps v5's length 44.45)


def slim_lanes():
    """Lanes with Q at (Q_X, ...) on the R_E circle through E = O, and B at B0_V5: SIG from |B - Q| (Lane: R_B =
    R_M sqrt2 / (2 sin(SIG / 2))), ROT from Q, B_LEAD from B's direction."""
    a0 = -math.degrees(math.acos(-Q_X / R_E))
    q = (-R_E * math.cos(math.radians(a0)), -R_E * math.sin(math.radians(a0)))
    d = (B0_V5[0] - q[0], B0_V5[1] - q[1])
    sig = 2 * math.degrees(math.asin(9.3 * math.sqrt(2) / (2 * math.hypot(*d))))
    rot = a0 + sig / 2                                # Lane: A0 = -SIG / 2 + ROT
    blead = math.degrees(math.atan2(d[1], d[0])) - a0
    kw = dict(Y_L=8.5, pitch=28.0, R_E=R_E, ROT=rot, SIG=sig, B_LEAD=blead)
    sa = [dict(y=6.2, z=-55.0, r=10.5, mid=180.0, xe=v5.XE_K), dict(y=-6.2, z=-38.5, r=10.5, mid=0.0, xe=v5.XE_K),
          dict(y=6.2, z=-22.0, r=6.5, mid=180.0, xe=-0.3)]
    ma = m5.Lane('V5S', sa, **kw)
    sb = [dict(s) for s in sa]
    for s in sb[:2]:
        s['xe'] = v5.XE_K - v5.ARM_SHIFT_B
    mb = v5._keep_lengths(m5.Lane('V5SB', sb, **kw), ma._len)
    return ma, mb, dict(rot=rot, sig=sig, b_lead=blead)


V5_CRANK_STOP = v5.CRANK_STOP
if CRANK_V5:
    M_A, M_B, ROT, R_E = v5.M_A, v5.M_B, dict(rot=None, sig=None, b_lead=None, note="v5b's lanes"), v5.R_E
    CRANK_STOP = tuple(V5_CRANK_STOP)
else:
    M_A, M_B, ROT = slim_lanes()
    CRANK_STOP = (round(M_B.k_of_pip(PIP_STOPS[0]), 2), round(M_B.k_of_pip(PIP_STOPS[1]), 2))
# proximal palm step: x -8 below (the MCP root, lug bosses and v5b's crank room, whose front is x -6.22 up to its top
# z 74.84), x -6 above. z 76.2 = concept v5_pads_thin's recess step (user approved there 2026-12-10): the crank-room top
# keeps 1.35 under the x -6 face, and the proximal insert keeps the thin finger's layout (band from z 71, 4.5 deep below
# the step, snap dimple 0 at z 73.8 on the x -8 face). A lower step (73.2, with the crank room's front cut back to -4.65
# above Q's round) was tried 2026-12-13: then no z is left for dimple 0 (>= 1.2 from the step and from slot 0, over a
# fin-ray / lattice cell that the step does not clip), see README.
PALM_Z0 = 76.2


def patch_v5():
    v5.R_E = R_E
    v5.M_A, v5.M_B = M_A, M_B
    v5.M = M_B                 # gen_v5.build sets M = model('b') only for its own Kit
    v5.LEVER_A0 = list(M_A._a0)
    v5.CRANK_STOP = CRANK_STOP
    v5.model = lambda key: M_B if key == 'b' else M_A
    v5.b_x2 = lambda A: v5.B_X2 and A.key == 'b'      # the desk v5b X2 brick (PadKit is not gen_v5's Kit)
    v5.mcp_x2 = lambda A: v5.MCP_X2


# ---------------------------------------------------------------- 3. DIP link bar and its sweeps with the slim sizes
_bar, _sweep = g.bar, g.sweep_slots


def bar_slim(key, inst, a, b, yrng):
    if key != 'link2':
        return _bar(key, inst, a, b, yrng)
    sv = (g.BAR, g.BOSS)
    g.BAR, g.BOSS = L2_BAR, L2_BOSS
    try:
        return _bar(key, inst, a, b, yrng)
    finally:
        g.BAR, g.BOSS = sv


def sweep_slim(body, part, link, ends, ylayer, window=3, step=2.0):
    """gen_v3.sweep_slots for every link but the DIP link. The DIP link's sweep is cut in its true shape: hulls of each
    boss (r 3.05 + SWEEP_CLR) and, separately, of the bar (half L2_BAR + SWEEP_CLR) over `window` poses. gen_v3 hulls
    both bosses together, i.e. a capsule as wide as the bosses: 1.05 too wide along the bar, which put the middle's
    sweep 0.2 behind the middle pad slot's floor (verify 2026-12-13)."""
    if link != 'l2':
        return _sweep(body, part, link, ends, ylayer, window=window, step=step)
    ps = g.poses(step)
    rb, hb = L2_BOSS + g.SWEEP_CLR, L2_BAR + g.SWEEP_CLR
    y0, y1 = max(ylayer[0] - 0.3, -g.CZ), min(ylayer[1] + 0.3, g.CZ)
    if ylayer[0] < 0 < ylayer[1]:
        raise ValueError(ylayer)
    y0, y1 = (y0, min(y1, 0.0)) if ylayer[1] < 0 else (max(y0, 0.0), y1)
    k, n = 0, 0
    while k < len(ps) - 1:
        boss = {e: [] for e in ends}
        bar = []
        for phi, t in ps[k:k + window + 1]:
            fr, w = g.world_pts(phi, t)
            a, b = (g.to_part(w[e], part, fr) for e in ends)
            for e, p_ in zip(ends, (a, b)):
                boss[e] += g.circle(p_, rb, 16)
            ux, uz = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(ux, uz)
            nx, nz = -uz / ln * hb, ux / ln * hb
            bar += [(a[0] + nx, a[1] + nz), (a[0] - nx, a[1] - nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz)]
        for poly in [g.hull(boss[e]) for e in ends] + [g.hull(bar)]:
            if g._hits(poly, part):
                prism_xz(poly, y0, y1, "cut", body, f"{body}_{link}_sweep_{n}")
                n += 1
        k += window
    return n


# ---------------------------------------------------------------- 4. trims
def _back_region(z0, z1, joints, x1=20.0, step=0.25):
    """(x, z) polygon x > HALF between z0 and z1, outside the HUMP discs about the joint axes (0, zj)."""
    zs = [z0 + (z1 - z0) * k / max(1, int((z1 - z0) / step)) for k in range(int((z1 - z0) / step) + 1)]
    left = []
    for z in zs:
        x = HALF
        for zj in joints:
            if abs(z - zj) < HUMP:
                x = max(x, math.sqrt(HUMP ** 2 - (z - zj) ** 2))
        left.append((round(x, 4), round(z, 4)))
    pts = left + [(x1, z1), (x1, z0)]
    out = []
    for p in pts:                      # drop repeats (SolidCraft refuses zero-length lines)
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.003:
            out.append(p)
    return out


def _arc(r, a0, a1, n, cz):
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


Y_ALL = (-f.W / 2 - 0.5, f.W / 2 + 0.5)


def trim(ph, n):
    zj = f.ZJ
    if ph == 'proximal':
        prism_xz([(-20.0, PALM_Z0), (-HALF, PALM_Z0), (-HALF, zj[1] + HUMP + 0.5), (-20.0, zj[1] + HUMP + 0.5)], *Y_ALL, "cut", n, f"{n}_slim_palm")
        prism_xz(_back_region(BACK_Z0, zj[1], [zj[1]]), *Y_ALL, "cut", n, f"{n}_slim_back")
        # PIP flexion stop (v3: the middle's crease corner meets the proximal's palm face). With both palm faces at -6 the
        # corner (-6, 8.4 above the PIP) only reaches x -6 again at 108.9 deg; v5's stop is 92.8 (corner at -8 on the -8
        # face). A stop block below the PIP puts its top face where the corner is at 92.8 (stop_top() = PIP - 6.40)
        prism_xz(stop_block(), -f.W / 2, f.W / 2, "join", n, f"{n}_pip_stop_block")
    elif ph == 'middle':
        prism_xz([(-20.0, zj[1] - HUMP - 0.5), (-HALF, zj[1] - HUMP - 0.5), (-HALF, zj[2] + HUMP + 0.5), (-20.0, zj[2] + HUMP + 0.5)], *Y_ALL, "cut", n, f"{n}_slim_palm")
        prism_xz(_back_region(zj[1], zj[2], [zj[1], zj[2]]), *Y_ALL, "cut", n, f"{n}_slim_back")
    else:
        tc = zj[3] - HALF                             # tip round R 6 about (0, 146.5): the tip stays at z 152.5 (v5b: R 8 about 144.5)
        prism_xz([(-20.0, zj[2] - HUMP - 0.5), (-HALF, zj[2] - HUMP - 0.5), (-HALF, tc), (-20.0, tc)], *Y_ALL, "cut", n, f"{n}_slim_palm")
        prism_xz(_back_region(zj[2], tc, [zj[2]]), *Y_ALL, "cut", n, f"{n}_slim_back")
        prism_xz([(-20.0, tc)] + _arc(HALF, 180.0, 0.0, 48, tc) + [(20.0, tc), (20.0, tc + 12.0), (-20.0, tc + 12.0)], *Y_ALL, "cut", n, f"{n}_slim_tip")
    return n


PIP_STOP_X0 = -8.35           # stop block's palm face: the corner lands 0.25 inside its top face; the middle insert's back
#                                corner passes 0.34 beside it at full curl
PIP_STOP_Z0 = 93.0            # block bottom: 1.5 above the proximal insert band (91.5)


def stop_top():
    """z of the stop face: the middle's crease corner (-HALF, R + RG above the PIP) turned by the PIP stop angle."""
    a = math.radians(PIP_STOPS[1])
    return f.ZJ[1] - HALF * math.sin(a) + (f.R + f.RG) * math.cos(a)


def stop_block():
    zt = stop_top()
    return [(PIP_STOP_X0, PIP_STOP_Z0), (-HALF + 0.05, PIP_STOP_Z0), (-HALF + 0.05, zt), (PIP_STOP_X0, zt)]


def hook_trim(fn, ph):
    def w(*a, **kw):
        return trim(ph, fn(*a, **kw))
    return w


# ---------------------------------------------------------------- 5. pads: padsv5 with the palm face at x -6 / r 6
pd.SLOTSETS['slimfinger'] = {k: [dict(s) for s in v] for k, v in pd.SLOTSETS['thinfinger'].items()}
# depths: the pads' front face is limited by the fist (padsv5.fist_check, full curl, no cap): the slim palm face (x -6) gives the
# depth that v5b's front face allowed + 2. Fist-check limits found 2026-12-13 (0.5 steps, others at these values): proximal 7.0
# (7.5 hits the distal pad at PIP 93.3), middle 7.5 (8.0 hits the proximal pad), distal 6.5 (7.0 hits the proximal pad); proximal
# 7.0 and distal 6.5 together collide. Chosen 6.5 / 7.5 / 6.5 (my assumption: the fingertip pad gets the extra 0.5, not the proximal).
pd.ENVSETS['slimfinger'] = dict(depth={'proximal': 6.5, 'middle': 7.5, 'distal': 6.5},
                                env_z={k: dict(v) for k, v in pd.ENVSETS['thinfinger']['env_z'].items()},
                                recess='slimfinger',
                                tip=dict(zb=145.0, zf=146.5, a_end=45.0), cap=None, slots='slimfinger')   # thin's tip, +2 (centre 146.5)
pd.RECESSES['slimfinger'] = {'proximal': dict(x=-HALF, z=(PALM_Z0, 92.0))}   # as v5_pads_thin (padsv5 sees the -8 PIP stop block above)
pd.LAT_B['period']['slimfinger'] = pd.LAT_B['period']['thinfinger']   # sheet-core period as concept v5_pads_thin
DESIGNS = {
    'S1_finray': ('finray', 'slimfinger', 'one', "MASSING, V5B FINGER 12 MM DEEP + 6.5/7.5/6.5 MM FIN-RAY TPU INSERTS"),
    'S2b_lattice-sheet': ('lattice-sheet', 'slimfinger', 'one', "MASSING, V5B FINGER 12 MM DEEP + 6.5/7.5/6.5 MM SHEET-CORE TPU INSERTS"),
    'S4_finray-split': ('finray', 'slimfinger', 'split', "MASSING, V5B FINGER 12 MM DEEP + TWO-PART 6.5/7.5/6.5 MM FIN-RAY TPU INSERTS"),
    # pillow pads (user 2026-12-14: "what about more rounded pads, like pillows? That will also allow for some more room to
    # curl"): same interface and peak depths, grip face crowned and corners rounded (pillowpads.py); variants my choice
    'S5_pillow-finray': ('pillow-finray-c1', 'slimfinger', 'one', "MASSING, V5B FINGER 12 MM DEEP + PILLOW FIN-RAY TPU INSERTS, CROWN 1"),
    'S6_pillow-hollow': ('pillow-hollow-c2', 'slimfinger', 'one', "MASSING, V5B FINGER 12 MM DEEP + HOLLOW PILLOW TPU INSERTS, CROWN 1/2/2"),
    'S7_pillow-finray-c2': ('pillow-finray-c2', 'slimfinger', 'one', "MASSING, V5B FINGER 12 MM DEEP + PILLOW FIN-RAY TPU INSERTS, CROWN 1/2/2"),
}
PILLOW_DESIGNS = [d for d, v in DESIGNS.items() if v[0] in pp.PILLOWS]
SLOTTED_SLIM = {'proximal': 'proximal-slim', 'middle': 'middle-slim', 'distal': 'distal-slim'}
gp.DESIGNS.update(DESIGNS)
_cdir, _slotted = gp.cdir, gp.slotted
gp.cdir = lambda d: CDIR if d in DESIGNS else _cdir(d)
gp.slotted = lambda d: SLOTTED_SLIM if d in DESIGNS else _slotted(d)
gp.VIEW[CDIR] = VIEW


class SlimKit(gp.PadKit):
    def export_now(self, *a, **kw):
        """gen_v5 exports the X1 knuckle rods before moving them (v5b X2): concepts export nothing."""

    def metadata(self):
        c("component.activate", component=0)
        for k, i in self.comps:
            desc = ("CONCEPT PART (V5B GEOMETRY, 12 MM DEEP + PAD SLOTS)" if k in SLOTTED_SLIM else
                    "CONCEPT TPU INSERT" if k.startswith('insert') else
                    "CONCEPT PART (V5B GEOMETRY, SLIM DIP LINK / CRANK)" if k in ('link2', 'crank_p', 'crank_n', 'link_dorsal', 'rod_curl') else
                    "CONCEPT PART (V5B GEOMETRY)")
            c("component.metadata.set", component=self.cname(k, i), part_number="-", description=desc, bom_type="normal")


# padsv5 knows one knuckle radius R for all phalanges (palm face -R, tip round R about TIP_C) plus a 'recess' (thin
# finger). Here the middle and the distal are R 6 everywhere (tip round R 6 about (0, 146.5)), and the proximal is v5b's
# R 8 with a recess to x -6 above the palm step (PALM_Z0): its insert keeps the thin finger's band from z 71 and steps
# on its back at the palm step (4.5 deep below it, as in concept v5_pads_thin). Every padsv5 function whose first
# argument is the phalanx (name or index) runs with that phalanx's R (module state, restored after the call).
R_PH = {'proximal': f.R, 'middle': HALF, 'distal': HALF}
_PD_WRAPPED = {}


def _with_r(fn):
    def w(*a, **kw):
        key = a[0] if a else kw.get('ph', kw.get('i'))
        ph = pd.PH[key] if isinstance(key, (int,)) else key
        old = pd.R
        pd.R = R_PH.get(ph, old)
        try:
            return fn(*a, **kw)
        finally:
            pd.R = old
    w.__name__, w.__doc__, w.__wrapped__ = fn.__name__, fn.__doc__, fn
    return w


def _wrap_pd():
    import inspect
    if _PD_WRAPPED:
        return
    for name, fn in list(vars(pd).items()):
        if inspect.isfunction(fn) and fn.__module__ == pd.__name__:
            args = list(inspect.signature(fn).parameters)
            if args and args[0] in ('ph', 'i'):
                _PD_WRAPPED[name] = fn
                setattr(pd, name, _with_r(fn))
    pd.surf_r = _with_r_fixed(pd.surf_r, HALF)          # distal only (phi): R 6
    pd.DESIGN_FNS.update({k: _with_r(v) for k, v in pd.DESIGN_FNS.items()})
    pd.TIP_C = (0.0, f.ZJ[3] - HALF)                     # tip round centre (0, 146.5): the CAD's (trim)
    pd.recess_poly = lambda ph, out=0.5: None             # the proximal's x -6 face is cut by trim(), not as a pad recess
    pd.polar.__defaults__ = (pd.TIP_C,)


def _with_r_fixed(fn, r):
    def w(*a, **kw):
        old = pd.R
        pd.R = r
        try:
            return fn(*a, **kw)
        finally:
            pd.R = old
    return w


def use_pads():
    _wrap_pd()
    pd.R = f.R                     # outside a phalanx call: v5b's 8 (padsv5's default)
    pd.use('slimfinger')


def build(design='S1_finray'):
    """The whole concept for one insert design: (A, info) with the commands in f.cmds."""
    patch_v5()
    use_pads()
    saved = (gp.PadKit, v5.proximal, v5.middle, g.distal, g.bar, g.sweep_slots)
    gp.PadKit = SlimKit
    v5.proximal, v5.middle, g.distal = hook_trim(v5.proximal, 'proximal'), hook_trim(v5.middle, 'middle'), hook_trim(g.distal, 'distal')
    g.bar, g.sweep_slots = bar_slim, sweep_slim
    try:
        A, info = gp.build(design)
    finally:
        gp.PadKit, v5.proximal, v5.middle, g.distal, g.bar, g.sweep_slots = saved
    params = [("slim_half_depth", f"{HALF} mm", "phalanx body x +- this (12 mm deep, user 2026-12-13); the joints keep the R 8 hump on the back"),
              ("slim_hump", f"{HUMP} mm", "knuckle round about each joint axis on the back (v5's R 8, kept: the DIP link's pivots need it)"),
              ("slim_palm_step_z", f"{PALM_Z0} mm", "proximal palm step: x -8 kept below it for v5b's crank room (top z 74.84, 1.36 under it), MCP root and lug bosses; x -6 above"),
              ("slim_pip_stop_x", f"{PIP_STOP_X0} mm", "PIP stop block palm face (z 93.0 .. 99.10): the middle's crease corner lands on its top at PIP 92.8 (both palms at -6 would stop at 108.9)"),
              ("slim_dip_link_w", f"{2 * L2_BAR} mm", "DIP link bar width (v5: 5), bosses D6.1 round D3.4 turning holes")]
    for name, expr, why in params:
        c("parameters.add", name=name, expression=expr, comment=why)
    info.update(crank_stop=CRANK_STOP, rot=ROT, p1=P1_SLIM, d1=D1_SLIM)
    return A, info


def write(design):
    A, info = build(design)
    return A.write(f"{CDIR}/cad/{design}.json"), info


def report():
    """Model numbers for the README / log."""
    import numpy as np
    out = {}
    out['Q'] = tuple(round(v, 3) for v in M_B.Q)
    out['lane'] = {k: round(v, 3) for k, v in ROT.items()}
    out['crank stop (PIP -2.0 / 92.8)'] = CRANK_STOP
    out['v5 crank stop'] = V5_CRANK_STOP
    out['B at the stops'] = [tuple(round(v, 2) for v in M_B.b_pt(k)) for k in CRANK_STOP]
    out['E at the stops'] = [tuple(round(v, 2) for v in M_B.e_pt(k)) for k in CRANK_STOP]
    out['rod lengths'] = [round(v, 3) for v in M_B._len]
    dips = {p: round(m5.dip_of_pip(p), 2) for p in (0, 30, 60, 90, 92.8)}
    out['DIP of PIP (slim link)'] = dips
    return out


def pictures(design='S1_finray'):
    """docs/<design>_*.png: gen_v5_pads.pictures' shots (S1 gets all, the others straight / side / curled) + a section sheet."""
    import json
    import subprocess
    import verify_v5_pads as vp
    patch_v5()
    use_pads()
    gp.setup(design)
    gp.section_picture(design)
    D = CDIR
    scr = '.agent-state/20261213-v5-pads-slim/scratch'
    os.makedirs(os.path.join(f.ROOT, scr), exist_ok=True)
    sc = f"{D}/cad/{design}.sc"
    ins, bodies = gp._colours(design)
    curl = 92.0
    shots = [(f"{design}_straight", (0.0, 0.0, 0.0), (-8, 0, 110), 1.1, 0.3, 150, False),
             (f"{design}_side-straight", (0.0, 0.0, 0.0), (-6, 0, 110), 0, 0, 140, False),
             (f"{design}_curled", (0.0, 0.0, curl), (-10, 0, 100), 0, 0, 120, False)]
    if design == 'S1_finray':
        shots += [(f"{design}_flexed-curled", (0.0, 89.5, curl), (-25, 0, 60), 0, 0, 150, False),
                  (f"{design}_slots", (0.0, 0.0, 0.0), (-8, 0, 110), 1.0, 0.25, 130, True),
                  (f"{design}_side-bare", (0.0, 0.0, 0.0), (-2, 0, 105), 0, 0, 120, True),
                  (f"{design}_back", (0.0, 0.0, 0.0), (6, 0, 105), -1.9, 0.25, 140, False)]
    if DESIGNS[design][2] == 'split':
        shots.append((f"{design}_from-below", (0.0, 0.0, 0.0), (-8, 0, 110), 1.57, -0.9, 120, False))
    for name, pz, tgt, yaw, pitch, dist, hide in shots:
        js = f"{scr}/shot_{name}.json"
        cm = vp.pose_cmds(pz)
        if hide:
            cm.append({"command": "browser.visibility", "params": {"items": ins, "visible": False}})
        open(os.path.join(f.ROOT, js), 'w').write(json.dumps(cm))
        out = f"{D}/docs/{name}.png"
        cam = json.dumps(dict(target=list(tgt), yaw=yaw, pitch=pitch, distance=dist))
        r = subprocess.run(gp.CAP + ['solidcraft-cli', 'snapshot', js, '--in', sc, '--out', out, '--width', '1200', '--height', '900',
                                     '--camera', cam, '--no-grid'] + bodies, cwd=f.ROOT, capture_output=True, text=True)
        print(out, r.returncode, r.stderr[-300:])


def anim(designs):
    """anim_<design>.gif per design + anim_all-pads.gif (grid) in the cad_view folder (gen_v5_pads.anim's method)."""
    from PIL import Image
    patch_v5()
    use_pads()
    gp.SCRATCH = '.agent-state/20261213-v5-pads-slim/scratch'
    frames = {}
    for d in designs:
        fr = gp.anim_frames(d, os.path.join(f.ROOT, gp.SCRATCH, 'anim', d))
        frames[d] = [Image.open(p).convert('RGB') for p in fr]
        out = os.path.expanduser(f"{VIEW}/anim_{d}.gif")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        gp._gif(frames[d], out)
        print(out)
    if all(d in frames for d in DESIGNS):
        w, h = [int(v * 0.6) for v in gp.ANIM['size']]
        cols = 3                                   # box designs on the first row, pillows below (2026-12-14)
        rows = (len(DESIGNS) + cols - 1) // cols
        grid = []
        for k in range(gp.ANIM['n']):
            im = Image.new('RGB', (w * cols, h * rows), 'white')
            for i, d in enumerate(DESIGNS):
                im.paste(frames[d][k].resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h))
            grid.append(im)
        out = os.path.expanduser(f"{VIEW}/anim_all-pads.gif")
        gp._gif(grid, out)
        print(out)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if '--pictures' in sys.argv:
        for d in (args or list(DESIGNS)):
            pictures(d)
        sys.exit(0)
    if '--anim' in sys.argv:
        anim(args or list(DESIGNS))
        sys.exit(0)
    if '--report' in sys.argv:
        for k_, v_ in report().items():
            print(k_, v_)
        sys.exit(0)
    for d in (args or list(DESIGNS)):
        path, info = write(d)
        print(path, len(f.cmds), 'steps', info['crank_stop'])
