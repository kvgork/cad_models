"""Strength coupons (fit_coupons/v4_strength-coupons, GRIP-9039): geometry, predictions, fit table.

Why (user-confirmed request, 2026-12-23): today's stiffness numbers are hand formulas with E values above the data sheet
(flexsway PLA 3500 / PETG 2000 vs Bambu TDS bending 2750 / 2050). Printed coupons with a simple, measurable load make the
calculations measurable; the same set is the later FEA benchmark. User decisions (refine round 1): strips flat (S-F) and on
edge (S-E) in PLA and PETG, an upright stub (S-Z, printed along Z, tested horizontal), a snap strain ladder (~2-6 %+), a
coin cup; no new flexure coupon: the v3d coupons (GRIP-0307..0312) get predictions and a hook for their load slot.

    python3 fit_coupons/tools/strengthcoupons.py            # -> strengthcoupons_results.json + strengthcoupons_table.json
    python3 fit_coupons/tools/strengthcoupons.py --readme   # also rewrites the generated README blocks

Units N, mm, MPa, g. Loads are euro coins: EUR 2 = 8.50 g (EUR 1 7.50, 50 c 7.80; ECB specifications).
Materials from tools/materials.py (U1): E kind 'bending' (ISO 178; plan decision D6), layout keys XY-skin45 (flat strip:
the bending stress runs through the +-45 deg top / bottom skin), XY-perimeter (on-edge strip, ladder prongs, v3d leaves:
along the perimeters), Z (upright stub: across the layers). 'tds' = data sheet, 'legacy' = flexsway 3500 / 2000.

Model per strip: checks.cantilever_large (elastica, exact for an inextensible Euler-Bernoulli beam) clamped at the block
face, dead load at the hook (arc length a) plus the strip's own weight (materials.density, solid). The reading is the
deflection AT THE HOOK (delta_a), which is what tools/fit_materials.py fits, so the tick scale sits beside the hook.

Coupon frames (print frame, bed z 0; each coupon in its own frame, the assembly moves them apart):
  S-F  strip along +X lying flat (thickness along Z), root at the block face x 0; fin beside it on the -Y side with
       horizontal tick grooves (layer-defined, 1 mm); tested FLIPPED (bed face up) so the load pulls toward print +Z.
  S-E  strip along +X on its long edge (thickness along Y); around the hook it arches 2.2 over a tick plate on the bed;
       tested with print -Y down, read from print +Z.
  S-Z  stub along +Z on a block (thickness along X); fin beside it on the -Y side with vertical ticks; tested with the
       stub horizontal and print -X down.
  P-L  6 prongs (snap barb half section 1.15 x 2.6, on edge) in slots 2.0 wider than the prong each side: a prong pushed
       to the slot wall is bent y = 2.0 at its tip.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.append(os.path.join(ROOT, 'tools'))   # appended: fit_coupons/tools modules win
import checks  # noqa: E402
import materials as M  # noqa: E402

OUT = os.path.join(HERE, 'strengthcoupons_results.json')
TABLE = os.path.join(HERE, 'strengthcoupons_table.json')
VDIR = 'fit_coupons/v4_strength-coupons'
README = os.path.join(ROOT, VDIR, 'README.md')
REV = 'X1'
ASSY = 'GRIP-9039'
PN = {'S-F': 'GRIP-0314', 'S-E': 'GRIP-0315', 'S-Z': 'GRIP-0316', 'P-L': 'GRIP-0317', 'cup': 'GRIP-0318',
      'hook': 'GRIP-0319'}
QTY = {'S-F': 2, 'S-E': 2, 'S-Z': 2, 'P-L': 1, 'cup': 1, 'hook': 1}   # per material set (cup + hook: PETG only)
MATS = ('PLA', 'PETG')
COIN = {'EUR2': 8.50, 'EUR1': 7.50, 'EUR0.50': 7.80}
G = checks.G                     # N per gram
EPS = 0.3                        # join / cut overlap (generous: kernel lesson)

# ----------------------------------------------------------------------------- print process (solid-section rule)
# Read from the Bambu system preset '0.20mm Standard @BBL X2D' (flattened, tools/plates.flat_preset) on 2026-12-23:
PROCESS = {'name': '0.20mm Standard @BBL X2D', 'wall_loops': 2, 'outer_wall_line_width': 0.42,
           'inner_wall_line_width': 0.45, 'layer_height': 0.2, 'top_shell_layers': 5, 'bottom_shell_layers': 3,
           'top_shell_thickness': 1.0, 'sparse_infill_density': '15%'}
TICK = 1.0                       # tick pitch (0.5 is below the 0.4 nozzle / 0.2 layer resolution); read to half a tick
TICK_W_XY, TICK_W_Z, TICK_D = 0.5, 0.4, 0.5   # groove width in XY (S-E, S-Z), in Z (S-F: 2 layers), depth
TICK_MINOR, TICK_MAJOR = 3.0, 7.0             # groove lengths; long every 5 mm
GAP = 1.0                        # strip / stub to fin, rail, plate


def solid_rule():
    """t limits for a section filled by walls / skins with the default process (no sparse infill inside)."""
    p = PROCESS
    loop2 = p['outer_wall_line_width'] + (p['wall_loops'] - 1) * (p['inner_wall_line_width'] - p['layer_height'] * (1 - math.pi / 4))
    return {'on_edge_t_max': round(2 * loop2, 3), 'flat_t_max': round((p['top_shell_layers'] + p['bottom_shell_layers']) * p['layer_height'], 3)}


# ----------------------------------------------------------------------------- coupons
# t = thickness in the bending direction, b = width, a = hook (load and reading point) from the root, L = full length.
STRIPS = {
    'S-F': dict(layout='XY-skin45', t=1.6, b=12.0, a=70.0, L=73.5, full=15.0, targets=(5.0, 10.0, 15.0),
                block=dict(x=(-14.0, 0.0), y=(-9.4, 10.0), z=(0.0, 8.0)), hole_d=2.4),
    'S-E': dict(layout='XY-perimeter', t=1.6, b=12.0, a=70.0, L=77.0, full=15.0, targets=(5.0, 10.0, 15.0),
                block=dict(x=(-14.0, 0.0), y=(-8.0, 4.2), z=(0.0, 12.0)), hole_d=2.4),
    'S-Z': dict(layout='Z', t=1.6, b=16.0, a=45.0, L=48.0, full=6.5, targets=(2.5, 5.0, 6.5),
                block=dict(x=(-14.0, 6.0), y=(-11.4, 11.0), z=(0.0, 8.0)), hole_d=2.4),
}
SF_FIN = dict(y=(-9.4, -7.0), x=(70.0 - 8.0, 70.0 + 8.0), z=(0.0, 21.0), rail_z=6.0)   # fin + rail on the -Y side
SE_RAIL = dict(y=(1.8, 4.2), z=(0.0, 6.0))                     # rail on the +Y side (the strip moves to -Y)
SE_PLATE = dict(x=(70.0 - 2.0, 70.0 + 2.0), y=(-21.0, 4.2), ft=1.2)
SE_ARCH = dict(flat=3.5, lift=SE_PLATE['ft'] + GAP)           # underside z 2.2 for |x - a| <= 3.5, 45 deg ramps
SZ_FIN = dict(y=(-11.4, -9.0), x=(-12.3, 3.8))                  # fin wall beside the stub on the -Y side
SZ_TOP = 5.0                                                    # fin above the hook
# ladder: prongs t 1.15 (snap barb half: (3.1 - 0.8 slot) / 2), h 2.6 (flat-to-flat of a D3.1 pin), gauge gap 2.0
LADDER = dict(layout='XY-perimeter', t=1.15, h=2.6, y=2.0, eps=(0.02, 0.03, 0.04, 0.05, 0.06, 0.07), finger=3.0,
              finger_h=4.0, base_y=8.0, over=2.0, label_h=4.0)
# coin cup and the v3d hook
# twin-bore cup: 2 tubes x 25 coins side by side, joined by their overlapping walls (web 1.2) (one 50-coin tube is 117 mm tall: 585 layers pushed the PETG plate to 149 min)
CUP = dict(id=26.6, wall=1.2, web=1.2, bottom=1.2, bores=2, coins=50, coin_t=2.20, coin_d=25.75, bail_d=2.5, bail_below=4.0)
CUP['per_bore'] = CUP['coins'] // CUP['bores']
CUP['c'] = round(CUP['id'] / 2 + CUP['web'] / 2, 4)          # bore centres at x = +-c
CUP['h'] = round(CUP['bottom'] + CUP['per_bore'] * CUP['coin_t'] + CUP['bail_below'] + CUP['bail_d'] / 2 + 0.5, 2)   # coins stay under the bail
V3D_SLOT = dict(w=2.0, lever_w=6.0, floor=20.8 / 2, H=20.8, R=24.0, slot_x=6.0 + 1.0)   # fingerflex / flexhinge drawn values
HOOK = dict(t=round(V3D_SLOT['w'] - 2 * 0.3, 2), play=0.3, bar=3.0, leg=1.6, lip=1.6, lip_down=3.3, eye_r=4.0, eye_hole=3.2,
            eye_below=14.5, leg_end=-11.0)
LABEL_H, DEB = 4.0, 0.6
LABEL = {'S-F': 'SF', 'S-E': 'SE', 'S-Z': 'SZ', 'P-L': 'PL'}


def ladder_prongs():
    """Prong free lengths for the target strains (Bayer rect: eps = 1.5 y t / L^2), rounded to 0.05.
    Small-deflection formula used at y / L 0.15 .. 0.29, L / t 11.4 .. 6.1: the elastica (checks.cantilever_large, tip
    load kept sideways) reads 1.0 .. 3.6 % higher root strain, Timoshenko shear 0.6 .. 2.2 % lower (README P-L note).
    The fit result is eps_crack_oneoff (one 60 s hold), never eps_allow."""
    t, y = LADDER['t'], LADDER['y']
    out = []
    for i, e in enumerate(LADDER['eps'], 1):
        L = round(math.sqrt(1.5 * y * t / e) / 0.05) * 0.05
        out.append(dict(id=f'P{i}', t_mm=t, L_mm=round(L, 2), y_mm=y, shape='rect',
                        eps=checks.snap_strain(y, t, L), eps_target=e))
    return out


def tick_ks(full):
    return list(range(0, int(full + 3) + 1))


# ----------------------------------------------------------------------------- strip predictions
def E_of(mat, layout, src):
    return M.E(mat, layout, 'bending', source=src)


def delta(cid, mat, E, grams):
    c = STRIPS[cid]
    w = checks.line_weight(c['b'], c['t'], mat)
    return checks.cantilever_large(grams * G, c['L'], c['b'], c['t'], E, w=w, a=c['a'])


def grams_for(cid, mat, E, target):
    """Hanging grams (cup + coins) that bring the hook to `target` mm: secant on F from the linear guess (delta_a rises
    smoothly with F; converged to 1e-6 mm)."""
    c = STRIPS[cid]
    lin = delta(cid, mat, E, 1.0)['delta_linear'] - delta(cid, mat, E, 0.0)['delta_linear']
    g0, g1 = target / lin, target / lin * 1.05
    d0, d1 = delta(cid, mat, E, g0)['delta_a'] - target, delta(cid, mat, E, g1)['delta_a'] - target
    for _ in range(30):
        if abs(d1) < 1e-6:
            break
        g0, g1, d0 = g1, g1 - d1 * (g1 - g0) / (d1 - d0), d1
        d1 = delta(cid, mat, E, g1)['delta_a'] - target
    if abs(d1) > 1e-4 or c is None:
        raise ValueError(f'{cid} {mat}: no load for {target} mm')
    return g1


def cup_outer_area():
    """Plan area of the two overlapping outer circles (radius ro, centres 2c apart): 2 pi ro^2 - lens."""
    r, d = CUP['id'] / 2 + CUP['wall'], 2 * CUP['c']
    lens = 2 * r * r * math.acos(d / (2 * r)) - d / 2 * math.sqrt(4 * r * r - d * d)
    return 2 * math.pi * r * r - lens


def cup_mass():
    """Nominal printed cup mass (solid PETG, per-object 100 % infill): 2 overlapping tubes - 2 bores - bail hole (3 walls)."""
    v = cup_outer_area() * CUP['h'] - CUP['bores'] * math.pi * (CUP['id'] / 2) ** 2 * (CUP['h'] - CUP['bottom'])
    v -= 3 * math.pi * (CUP['bail_d'] / 2) ** 2 * CUP['wall']
    return v * M.density('PETG') * 1e-3


def hook_mass():
    h = HOOK
    a = (h['lip'] + V3D_SLOT['floor'] + 2 * h['play'] + h['leg']) * h['bar'] + h['lip'] * h['lip_down'] \
        + h['leg'] * (h['play'] + 3.0 - h['leg_end']) + math.pi * (h['eye_r'] ** 2 - (h['eye_hole'] / 2) ** 2)
    return a * h['t'] * M.density('PETG') * 1e-3


def ci_strip(cid, mat, E, n_coins, cup_g):
    """95 % CI half-width the fit can reach, with tools/fit_materials.fit_strip's own error model (its docstring): fit
    term = reading resolution (tick / sqrt 12) / sqrt(sum J^2) over the load increments (J = d(delta_i - delta_0)/dE),
    coins 0 .. n_coins one at a time; plus caliper 0.02 mm on t (read at 5 places: / sqrt 5; E ~ 1/t^3: x3), b (x1),
    L (x3), in quadrature. Computed here directly (fit_strip on synthetic rows agrees: the verifier runs it once)."""
    c = STRIPS[cid]
    h = E * 1e-3
    loads = [cup_g + COIN['EUR2'] * n for n in range(0, n_coins + 1)]
    dp = np.array([delta(cid, mat, E + h, g)['delta_a'] for g in loads])
    dm = np.array([delta(cid, mat, E - h, g)['delta_a'] for g in loads])
    J = ((dp[1:] - dp[0]) - (dm[1:] - dm[0])) / (2 * h)
    sr = TICK / math.sqrt(12)
    sig_fit = sr / math.sqrt(float(J @ J))
    st, sb, sL = 0.02 / math.sqrt(5), 0.02, 0.02
    parts = {'fit': sig_fit / E, 't': 3 * st / c['t'], 'b': sb / c['b'], 'L': 3 * sL / c['L']}
    rel = math.sqrt(sum(v * v for v in parts.values()))
    return {'ci95_rel': 1.96 * rel, 'n': n_coins, 'sigma_parts': parts}


def strip_predictions(cup_g):
    out = {}
    for cid, c in STRIPS.items():
        out[cid] = {}
        for mat in MATS:
            q = {}
            for src in ('tds', 'legacy'):
                E = E_of(mat, c['layout'], src)
                rows = []
                for tgt in c['targets']:
                    g = grams_for(cid, mat, E, tgt)
                    d = delta(cid, mat, E, g)
                    rows.append(dict(delta=tgt, grams=g, coins=(g - cup_g) / COIN['EUR2'],
                                     coins_eur1=(g - cup_g) / COIN['EUR1'], coins_50c=(g - cup_g) / COIN['EUR0.50'],
                                     sigma_root=d['sigma_root'], eps_root=d['eps_root'], theta_deg=math.degrees(d['theta']),
                                     delta_linear=d['delta_linear'], delta_tip=d['delta']))
                q[src] = dict(E=E, rows=rows, self_sag=delta(cid, mat, E, 0.0)['delta_a'],
                              cup_sag=delta(cid, mat, E, cup_g)['delta_a'])
            Et = q['tds']['E']
            gf = grams_for(cid, mat, Et, c['full'])
            n_full = max(int(math.ceil((gf - cup_g) / COIN['EUR2'])), 3)
            ci = ci_strip(cid, mat, Et, n_full, cup_g)
            sig_lim = M.strength(mat, c['layout'], 'bending', source='tds') / 3.0
            q['full'] = dict(delta=c['full'], coins=n_full, sigma_root=delta(cid, mat, Et, gf)['sigma_root'],
                             sigma_limit=sig_lim, step_mm=c['full'] / ((gf - cup_g) / COIN['EUR2']))
            q['ci'] = ci
            out[cid][mat] = q
    return out


# ----------------------------------------------------------------------------- v3d flexure coupons
V3D_IDS = ('R1a', 'R1b', 'R2', 'R3', 'XSC')
V3D_PN = {'R1a': 'GRIP-0307', 'R1b': 'GRIP-0308', 'R2': 'GRIP-0309', 'R3': 'GRIP-0310', 'XSC': 'GRIP-0312'}
V3D_FILL = dict(plate_g=80.0, solid_mm3=120098.7, note=(
    'v3d PLA plate (docs/plates_slice.log ~80 g, 15 % grid infill) / solid STL volume of its 6 parts (120 098.7 mm3) x '
    '1.24 g/cm3 = 0.537: the printed arm is taken as 0.54 x solid'))


def _raster(polys, step=0.05):
    from matplotlib.path import Path
    pts = np.vstack([np.asarray(p, float) for p in polys])
    x0, y0 = pts.min(0) - 0.1
    x1, y1 = pts.max(0) + 0.1
    xs = np.arange(x0, x1, step) + step / 2
    ys = np.arange(y0, y1, step) + step / 2
    X, Y = np.meshgrid(xs, ys)
    P = np.c_[X.ravel(), Y.ravel()]
    inside = np.zeros(len(P), bool)
    for p in polys:
        inside |= Path(np.asarray(p, float)).contains_points(P)
    return P, inside, step * step


def v3d_arm(vid):
    """Mass (solid PLA, g per 1.24 g/cm3) and centre radius (mm along the arm) of everything rigid that swings: the
    C-arm, lever (full height), pointer (low), minus the A reference holes and the load slot. Leaves and the R3 hub are
    left out (they sit at r < 12, < 3 % of the arm torque)."""
    import fingerflex as ff
    import gen_finger_flex as gf
    if vid in ('R1a', 'R1b', 'R2'):
        arm = gf.layout(vid).arm
    elif vid == 'XSC':
        arm = ff.xsc_faces(gf.pad_shift('XSC'))[1]
    else:
        arm = ff.drum_arm()
    full = [arm, ff.lever_poly()]
    P, inside, dA = _raster(full + [ff.pointer_poly()])
    from matplotlib.path import Path
    inf = np.zeros(len(P), bool)
    for p in full:
        inf |= Path(np.asarray(p, float)).contains_points(P)
    inp = Path(np.asarray(ff.pointer_poly(), float)).contains_points(P) & ~inf
    hole = np.zeros(len(P), bool)
    for x, y in ff.REF_A:
        hole |= (P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2 < (ff.REF_D / 2) ** 2
    slot = (np.abs(P[:, 0]) < ff.LEV_W / 2 + 0.5) & (np.abs(P[:, 1] - ff.R_LOAD) < ff.SLOT_W / 2)
    h = np.where(inf, ff.H, 0.0) + np.where(inp, ff.H_LO, 0.0)
    h = np.where(hole, 0.0, h)
    h = np.where(slot & inf, ff.H / 2, h)
    vol = float(h.sum() * dA)
    yc = float((h * P[:, 1]).sum() * dA / vol)
    xc = float((h * P[:, 0]).sum() * dA / vol)
    return dict(volume_mm3=vol, y_c=yc, x_c=xc)


def v3d_predictions(cup_g, hook_g):
    res = json.load(open(os.path.join(HERE, 'fingerflex_results.json')))
    fill = V3D_FILL['plate_g'] / (V3D_FILL['solid_mm3'] * M.density('PLA') * 1e-3)
    out = {}
    for vid in V3D_IDS:
        arm = v3d_arm(vid)
        out[vid] = {'pn': V3D_PN[vid], 'arm': arm}
        for mat in MATS:
            E_leg = M.E(mat, source='legacy')
            m_arm = arm['volume_mm3'] * M.density(mat) * 1e-3 * fill
            M_self = m_arm * G * arm['y_c']
            q = {'arm_g': m_arm, 'M_self_Nmm': M_self}
            for src in ('tds', 'legacy'):
                E = E_leg if src == 'legacy' else M.E(mat, 'XY-perimeter', 'bending', source='tds')
                k = E / E_leg      # fingerflex torque is linear in E (FE / beam models; R3 drum alone, no pin friction)
                rows = []
                for ang in (10, 20):
                    T = res['variants'][vid][mat][f'torque{ang}'] * k
                    c = math.cos(math.radians(ang))
                    W = (T - M_self * c) / (ff_R() * c) / G
                    rows.append(dict(angle=ang, torque=T, grams=W, coins=(W - cup_g - hook_g) / COIN['EUR2'],
                                     grams_no_self=T / (ff_R() * c) / G))
                q[src] = dict(E=E, scale=k, rows=rows)
            out[vid][mat] = q
    return out, fill


def ff_R():
    return V3D_SLOT['R']


# ----------------------------------------------------------------------------- fit table (tools/fit_materials.py)
def table_entry(cid):
    if cid in STRIPS:
        c = STRIPS[cid]
        return dict(kind='strip', layout=c['layout'], L_mm=c['L'], b_mm=c['b'], t_mm=c['t'], a_mm=c['a'], tick_mm=TICK,
                    pn=PN[cid])
    if cid == 'P-L':
        return dict(kind='ladder', layout=LADDER['layout'], pn=PN['P-L'],
                    prongs=[{k: p[k] for k in ('id', 't_mm', 'L_mm', 'y_mm', 'shape')} for p in ladder_prongs()])
    vid = cid.split('-', 1)[1]
    return dict(kind='v3d', layout='XY-perimeter', pn=V3D_PN[vid], R_load_mm=V3D_SLOT['R'], angles_deg=[10, 20],
                note='torque model in fit_coupons/tools/fingerflex.py; tools/fit_materials.py prints "v3d rows not fitted"')


def table():
    ids = list(STRIPS) + ['P-L'] + [f'v3d-{v}' for v in V3D_IDS]
    return {'_note': ('Coupon geometry for tools/fit_materials.py, written by fit_coupons/tools/strengthcoupons.py. Lengths '
                      'in mm as drawn; L = block face to strip tip, a = block face to the hook (load and reading point).'),
            'coupons': {cid: table_entry(cid) for cid in ids}}


# ----------------------------------------------------------------------------- README blocks
def fmt_c(x):
    return f'{x:.1f}' if x >= 0 else f'({x:.1f})'


def readme_strips(r):
    L = ['| Coupon | Material | E (MPa) | Cup only: hook at (mm) | δ 5 mm: € 2 coins (g) | δ 10 mm | δ 15 mm | Root σ at full scale / limit (MPa) | 95 % CI on E (± %) |',
         '|---|---|---|---|---|---|---|---|---|']
    for cid in ('S-F', 'S-E'):
        for mat in MATS:
            q = r['strips'][cid][mat]
            for src in ('tds', 'legacy'):
                s = q[src]
                cells = [f"{x['coins']:.1f} ({x['grams']:.0f} g)" for x in s['rows']]
                tail = (f"{q['full']['sigma_root']:.1f} / {q['full']['sigma_limit']:.1f}", f"{q['ci']['ci95_rel'] * 100:.1f}") \
                    if src == 'tds' else ('', '')
                L.append(f"| {cid} {PN[cid]} | {mat} | {s['E']:.0f} {'TDS' if src == 'tds' else 'legacy'} | {s['cup_sag']:.2f} | "
                         + ' | '.join(cells) + f' | {tail[0]} | {tail[1]} |')
    return '\n'.join(L)


def readme_stub(r):
    tg = STRIPS['S-Z']['targets']
    L = ['| Coupon | Material | E (MPa) | Cup only: hook at (mm) | ' + f'δ {tg[0]:g} mm: € 2 coins (g) | '
         + ' | '.join(f'δ {x:g} mm' for x in tg[1:]) + f" | Root σ at {STRIPS['S-Z']['full']:g} mm / limit (MPa) | 95 % CI on E (± %) |",
         '|---' * (len(tg) + 6) + '|']
    cid = 'S-Z'
    for mat in MATS:
        q = r['strips'][cid][mat]
        lim = q['full']['sigma_limit']
        for src in ('tds', 'legacy'):
            s = q[src]
            cells = []
            for x in s['rows']:
                c = f"{x['coins']:.1f} ({x['grams']:.0f} g)"
                cells.append(c if x['sigma_root'] <= lim * 1.0001 else f"do not load (σ {x['sigma_root']:.0f})")
            tail = (f"{q['full']['sigma_root']:.1f} / {lim:.1f}", f"{q['ci']['ci95_rel'] * 100:.1f}") if src == 'tds' else ('', '')
            L.append(f"| {cid} {PN[cid]} | {mat} | {s['E']:.0f} {'TDS' if src == 'tds' else 'legacy'} | {s['cup_sag']:.2f} | "
                     + ' | '.join(cells) + f' | {tail[0]} | {tail[1]} |')
    return '\n'.join(L)


def readme_ladder(r):
    L = ['| Prong | Free length L (mm) | Root strain at the 2.0 gauge (%) | PLA: TDS ε_allow 1.0 % | PETG: TDS ε_allow 2.0 % |',
         '|---|---|---|---|---|']
    for p in r['ladder']['prongs']:
        cells = [('over' if p['eps'] > M.eps_allow(m, 'XY-perimeter', source='tds') else 'under') + ' the design limit'
                 for m in MATS]
        L.append(f"| {p['id']} (label {round(p['eps_target'] * 100)}) | {p['L_mm']:.2f} | {p['eps'] * 100:.2f} | {cells[0]} | {cells[1]} |")
    return '\n'.join(L)


def readme_v3d(r):
    L = ['| v3d coupon | Material | E (MPa) | 10°: € 2 coins (total g) | 20°: € 2 coins (total g) | Arm self-weight torque (N·mm) |',
         '|---|---|---|---|---|---|']
    for vid in V3D_IDS:
        for mat in MATS:
            q = r['v3d'][vid][mat]
            for src in ('tds', 'legacy'):
                s = q[src]
                cells = [f"{x['coins']:.0f} ({x['grams']:.0f} g)" for x in s['rows']]
                L.append(f"| {vid} {V3D_PN[vid]} | {mat} | {s['E']:.0f} {'TDS' if src == 'tds' else 'legacy'} | "
                         + ' | '.join(cells) + f" | {q['M_self_Nmm']:.2f} |")
    return '\n'.join(L)


BLOCKS = {'strips': readme_strips, 'stub': readme_stub, 'ladder': readme_ladder, 'v3d': readme_v3d}


def block_text(r, key):
    return f'<!-- generated by fit_coupons/tools/strengthcoupons.py --readme -->\n{BLOCKS[key](r)}\n'


def write_readme(r):
    t = open(README, encoding='utf-8').read()
    for key in BLOCKS:
        a, b = f'<!-- pred-{key}:start -->', f'<!-- pred-{key}:end -->'
        i, j = t.index(a) + len(a), t.index(b)
        t = t[:i] + '\n' + block_text(r, key) + t[j:]
    open(README, 'w', encoding='utf-8').write(t)


# ----------------------------------------------------------------------------- main
def results():
    cup_g, hook_g = cup_mass(), hook_mass()
    v3d, fill = v3d_predictions(cup_g, hook_g)
    r = dict(
        assumptions=dict(
            materials={m: {lay: dict(E_tds=M.E(m, lay, 'bending', source='tds'), E_legacy=M.E(m, source='legacy'),
                                     strength_bending=M.strength(m, lay, 'bending', source='tds'))
                           for lay in ('XY-skin45', 'XY-perimeter', 'Z')} for m in MATS},
            density={m: M.density(m) for m in MATS}, coin_g=COIN, process=PROCESS, solid_rule=solid_rule(),
            tick_mm=TICK, cup_g_nominal=cup_g, hook_g_nominal=hook_g, v3d_fill=dict(V3D_FILL, factor=fill),
            model='checks.cantilever_large (elastica), dead load at the hook + self-weight; reading = deflection at the hook',
            stress_limit='root bending stress <= 1/3 of the TDS bending strength of the layout direction'),
        geometry=dict(strips=STRIPS, sf_fin=SF_FIN, se_rail=SE_RAIL, se_plate=SE_PLATE, se_arch=SE_ARCH, sz_fin=SZ_FIN,
                      ladder=LADDER, cup=CUP, hook=HOOK, v3d_slot=V3D_SLOT),
        strips=strip_predictions(cup_g),
        ladder=dict(prongs=ladder_prongs()),
        v3d=v3d)
    return r


def main():
    r = results()
    json.dump(r, open(OUT, 'w'), indent=1)
    json.dump(table(), open(TABLE, 'w'), indent=1)
    for cid in STRIPS:
        for mat in MATS:
            q = r['strips'][cid][mat]
            print(f"{cid} {mat}: E tds {q['tds']['E']:.0f}: " + ', '.join(f"d{x['delta']:g} {x['coins']:.1f} coins ({x['grams']:.0f} g, "
                  f"sigma {x['sigma_root']:.1f})" for x in q['tds']['rows']) + f"; full {q['full']['coins']} coins, "
                  f"CI +-{q['ci']['ci95_rel'] * 100:.1f} %, sigma {q['full']['sigma_root']:.1f}/{q['full']['sigma_limit']:.1f}, "
                  f"cup sag {q['tds']['cup_sag']:.2f}")
    print('ladder', [(p['id'], p['L_mm'], round(p['eps'] * 100, 2)) for p in r['ladder']['prongs']])
    print(f"cup {r['assumptions']['cup_g_nominal']:.1f} g, hook {r['assumptions']['hook_g_nominal']:.2f} g, cup h {CUP['h']}")
    for vid in V3D_IDS:
        a = r['v3d'][vid]['arm']
        print(vid, f"arm {a['volume_mm3']:.0f} mm3 y_c {a['y_c']:.2f} x_c {a['x_c']:.2f};", ' '.join(
            f"{m} M_self {r['v3d'][vid][m]['M_self_Nmm']:.2f} tds " + '/'.join(f"{x['grams']:.0f}g({x['coins']:.0f})"
                                                                              for x in r['v3d'][vid][m]['tds']['rows'])
            for m in MATS))
    print(os.path.relpath(OUT, ROOT), os.path.relpath(TABLE, ROOT))
    if '--readme' in sys.argv:
        write_readme(r)
        print('README blocks written')


if __name__ == '__main__':
    main()
