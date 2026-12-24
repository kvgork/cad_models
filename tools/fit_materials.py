#!/usr/bin/env python3
"""Fit effective material values from printed-coupon measurements and write them to tools/materials.json ('fitted').

    python3 tools/fit_materials.py [measurements.json ...] [--dry-run] [--materials PATH] [--table PATH]
        default measurements: fit_coupons/v4_*/measurements.json; default table: fit_coupons/tools/strengthcoupons_table.json
        --dry-run prints the fits and the diff, writes nothing
    python3 tools/fit_materials.py --demo --materials PATH       synthetic strip + ladder data from known values (PLA
        XY-skin45 E 2400, crack strain 2.5 %) -> fit, CI, write into PATH (copied from tools/materials.json if missing);
        the synthetic inputs go to a temp dir (deleted), never next to PATH
    python3 tools/fit_materials.py --demo-noisy --materials PATH  reading noise above the tick resolution: the fit term
        uses Student t_{0.975, n-1} instead of 1.96 (printed as k)
    python3 tools/fit_materials.py --demo-wide --materials PATH  a synthetic set too weak to fit: refused, "CI too wide"
    python3 tools/fit_materials.py --demo-bound --materials PATH an E outside the search range: refused, "E at the
        search bound"
    python3 tools/fit_materials.py --selftest      input guards + the 4 demos (temp files only); "selftest: N/N PASS"

What is fitted
  E_bending per (material, layout) from cantilever strips / stubs: least squares over load INCREMENTS of one series
  (reading_i - reading_0 vs the elastica's delta(F_i) - delta(F_0), so a zero offset and the strip's own sag cancel),
  using each row's MEASURED t, b, L (E goes with 1/t^3: a 0.02 mm caliper error on t 1.6 is 3.8 % of E, 7.4 % at 95 %:
  the largest term; give t_mm as a list of 4-5 readings along the strip to divide it by sqrt k). The model is
  checks.cantilever_large (dead load at the hook, self-weight from materials.density). Two methods per row:
  'increment' (coins hung, deflection read on the scale) and 'null' (the load needed to bring the tip to a tick).
  eps_crack_oneoff per (material, layout) from the snap ladder: the highest prong strain (checks.snap_strain with
  measured t, L and the gauge deflection) that did not crack in ONE 60 s hold; residual = gap to the lowest strain that
  cracked. It is NOT eps_allow: eps_allow (materials.json eps_allow_XY) is the design limit for repeated flexing and is
  never fitted; eps_crack_oneoff only tells how far a one-off snap insertion can go (checks.snap_check prints it as
  extra information).
  Repeats: rows carry 'repeat' (1, 2, 3; default 1). Increments are taken WITHIN each repeat (reading - that repeat's
  base reading) and pooled over the repeats of one specimen, so a zero that drifts between repeats cancels.
  Readings: effective reading = reading.value - reading.zero (zero default 0). 'null' rows: the cup-only state (cup_g +
  hook_g, no coins / extra) is added as an implicit row with effective reading 0 per repeat, so 3 targets (5 / 10 /
  15 mm) give 3 increments; record reading.zero = the tick where the hook hangs with the empty cup, else the values
  are taken as relative to that position. 'increment' rows get the implicit cup-only row only when every row of the
  repeat gives reading.zero (else the measured cup-only row is the base).
  Rows with missing / null values, an unknown prong or unknown load keys are skipped and listed ('skip ...'), and so
  are implausible rows (row_problem guards, 2026-12-24): a layout that is not the coupon's; measured L more than 3 %
  from the drawn L (S-F 73.5, S-E 77.0, S-Z 48.0: an example row copied to the wrong coupon puts the hook in the wrong
  place and E ~13 % off); t / b outside 0.75 .. 1.33 x drawn (wrong unit or part); coin counts that are negative or not
  whole; cup_g outside 5 .. 60 g, hook_g outside 0 .. 5 g; a reading over half the strip length (not mm); a ladder
  gauge gap y_mm outside 1.5 .. 2.5.
  v3d flexure rows: NOT fitted here ("v3d rows not fitted"): their torque model lives in fit_coupons/tools/fingerflex.py;
  the v4 README compares them by hand (E_eff = E_legacy x M_meas / M_pred_legacy).

Uncertainty (95 % CI, reported per fit): fit term sigma_E^2 = max(sigma_r^2, s^2) / sum(J^2) (J = d delta / d E at the
fit, sigma_r = reading resolution: tick / sqrt 12 for 'increment', one coin step's deflection / sqrt 12 for 'null',
s^2 = residual variance), plus caliper +-0.02 mm on t (3x), b (1x) and L (3x), added in quadrature. The fit term is
scaled by k = 1.96 when the resolution term dominates (a known sigma) and by Student t_{0.975, n-1} when the residual
variance s^2 dominates (sigma estimated from n - 1 degrees of freedom); the caliper terms by 1.96.
A fit with n < 3 increments, a CI half-width over 10 % or an E within 1 % of the search bounds (100 / 20000 MPa) is
refused (exit 1, "n < 3" / "CI too wide" / "E at the search bound"); nothing is written for it.
materials.json is written atomically (temp file in the same folder + os.replace) and only the changed 'fitted' blocks
are re-serialised: the rest of the file keeps its layout, so a fit gives a small diff.

Measurements file (fit_coupons/v4_*/measurements.json, made by U2): {"rows": [{coupon, specimen?, material, layout,
repeat?, measured: {t_mm, b_mm, L_mm} (or for a ladder prong {prong, t_mm, L_mm, y_mm?}), method: increment|null|ladder, load:
{coins: {EUR2: n, ...}, cup_g, hook_g, extra_g} (other load keys are refused), reading: {value, unit: mm|deg, zero?},
cracked?, ...}]}.
Table (strengthcoupons_table.json, made by U2's model): {"coupons": {<id>: {"kind": "strip"|"ladder"|"v3d", "layout",
"L_mm", "b_mm", "t_mm", "a_mm" (hook arc length, default L), "tick_mm" (scale pitch, default 0.5),
"prongs": [{"id", "t_mm", "L_mm", "y_mm", "shape"}] (ladder)}}}.
"""
import copy
import datetime
import glob
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
if HERE not in sys.path:   # appended, so a caller's own modules (fit_coupons/tools) are never shadowed
    sys.path.append(HERE)
import checks  # noqa: E402
import materials as M  # noqa: E402

TABLE = os.path.join(ROOT, 'fit_coupons', 'tools', 'strengthcoupons_table.json')
COIN_G = {'EUR2': 8.50, 'EUR1': 7.50, 'EUR0.50': 7.80, 'EUR0.20': 5.74, 'EUR0.10': 4.10, 'EUR0.05': 3.92,
          'EUR0.02': 3.06, 'EUR0.01': 2.30}   # ECB coin specifications (g)
CALIPER = 0.02      # mm
CI_MAX = 0.10       # refuse fits with a 95 % half-width over 10 %
N_MIN = 3
E_LO, E_HI = 100.0, 20000.0   # MPa, search range of the strip fit
BOUND_TOL = 0.01              # refuse a fit within 1 % of either bound (the minimum is outside the range)
LOAD_KEYS = ('coins', 'cup_g', 'hook_g', 'extra_g')
# Student t_{0.975, dof} (two-sided 95 %), dof 1..30, then 40 / 60 / 120 / inf (standard table; no scipy needed)
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
        21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042,
        40: 2.021, 60: 2.000, 120: 1.980}


def t975(dof):
    """Student t_{0.975, dof}: table value, linear in 1/dof between 30 / 40 / 60 / 120 / inf (1.960)."""
    dof = int(dof)
    if dof < 1:
        raise ValueError('dof < 1')
    if dof in T975:
        return T975[dof]
    knots = [(30, 2.042), (40, 2.021), (60, 2.000), (120, 1.980), (math.inf, 1.960)]
    for (d0, v0), (d1, v1) in zip(knots, knots[1:]):
        if d0 < dof < d1:
            x0, x1, x = 1 / d0, (0.0 if d1 == math.inf else 1 / d1), 1 / dof
            return v0 + (v1 - v0) * (x - x0) / (x1 - x0)
    return 1.960


def load_g(load):
    """Total hung mass (g): coins + cup_g + hook_g + extra_g. Unknown load or coin keys are refused."""
    unknown = [k for k in load if k not in LOAD_KEYS]
    if unknown:
        raise ValueError(f'unknown load keys {unknown}: use {list(LOAD_KEYS)}')
    coins = load.get('coins') or {}
    bad = [k for k in coins if k not in COIN_G]
    if bad:
        raise ValueError(f'unknown coin keys {bad}: use {list(COIN_G)}')
    return sum(COIN_G[k] * n for k, n in coins.items()) + sum(float(load.get(k) or 0) for k in ('cup_g', 'hook_g', 'extra_g'))


def base_load(load):
    """The cup-only state of a load: cup + hook, no coins, no extra."""
    return {k: load[k] for k in ('cup_g', 'hook_g') if k in load}


def eff_reading(r):
    """reading.value - reading.zero (zero default 0)."""
    rd = r['reading']
    return float(rd['value']) - float(rd.get('zero') or 0)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


# input guards (review R4-39-4 / 39-7 / 39-8, 2026-12-24): a row copied from another coupon's example or typed in the
# wrong unit is refused with the reason, never fitted
L_TOL = 0.03              # measured L (block face to strip tip) vs the drawn L: S-F 73.5 / S-E 77.0 (4.8 % apart)
SIZE_RANGE = (0.75, 1.33)  # measured t / b (and a ladder prong's t / L) vs drawn: outside = wrong unit or wrong part
CUP_G = (5.0, 60.0)       # empty coin cup GRIP-0318 with its thread: 17.8 g drawn at full density
HOOK_G_MAX = 5.0          # hook GRIP-0319: 0.2 g drawn (a 1 g scale cannot weigh it: write 0.2)
GAUGE_Y = (1.5, 2.5)      # ladder gauge gap measured beside a prong: 2.0 drawn (step 0 reads 1.9-2.1)


def _vals(v):
    return v if isinstance(v, (list, tuple)) else [v]


def row_problem(r, geo):
    """Why a row cannot be used (str), or None. Catches template rows with null / empty values, an unknown prong,
    unknown load keys, and implausible inputs: a layout that is not the coupon's, L more than L_TOL from the drawn
    length (an example row copied from another coupon), t / b / prong sizes outside SIZE_RANGE of the drawn value
    (inches, cm, the wrong part), negative or fractional coin counts, a cup or hook mass outside its range, a reading
    larger than half the strip, a ladder gauge gap outside GAUGE_Y."""
    kind = geo.get('kind')
    m = r.get('measured')
    if not isinstance(m, dict):
        return 'measured missing'
    if r.get('material') not in M.names():
        return f'material {r.get("material")!r} not in materials.json'
    if r.get('layout') is not None and geo.get('layout') and r['layout'] != geo['layout']:
        return f'layout {r["layout"]!r} is not this coupon\'s ({geo["layout"]!r})'
    if kind == 'strip':
        for k in ('t_mm', 'b_mm', 'L_mm'):
            v = m.get(k)
            vals = _vals(v)
            if not vals or not all(_num(x) and x > 0 for x in vals):
                return f'measured.{k} {v!r} is not a positive number (or list of them)'
        for k in ('t_mm', 'b_mm'):
            ref = geo.get(k)
            if _num(ref) and not all(SIZE_RANGE[0] <= x / ref <= SIZE_RANGE[1] for x in _vals(m[k])):
                return (f'measured.{k} {m[k]!r} is implausible for this coupon (drawn {ref} mm): wrong unit or wrong '
                        f'part? (accepted {SIZE_RANGE[0] * ref:.2f} .. {SIZE_RANGE[1] * ref:.2f})')
        Lref = geo.get('L_mm')
        if _num(Lref):
            L = float(np.mean(_vals(m['L_mm'])))
            if abs(L / Lref - 1) > L_TOL:
                return (f'measured.L_mm {L:g} is {abs(L / Lref - 1) * 100:.1f} % from the drawn {Lref} mm (block face to '
                        f'strip tip; more than {L_TOL * 100:.0f} %): copied from another coupon\'s example row?')
        if not isinstance(r.get('load'), dict):
            return 'load missing'
        try:
            load_g(r['load'])
        except (ValueError, TypeError) as e:
            return f'load: {e}'
        ld = r['load']
        for k, n in (ld.get('coins') or {}).items():
            if not (_num(n) and n >= 0 and float(n).is_integer()):
                return f'load.coins.{k} {n!r} is not a whole number of coins'
        # the cup range is GRIP-0318's: only rows of a real coupon (table entry with a pn) are held to it
        if geo.get('pn') and ld.get('cup_g') is not None and not (_num(ld['cup_g']) and CUP_G[0] <= ld['cup_g'] <= CUP_G[1]):
            return f'load.cup_g {ld["cup_g"]!r} is not a weighed cup mass ({CUP_G[0]:g} .. {CUP_G[1]:g} g; drawn 17.8)'
        if ld.get('hook_g') is not None and not (_num(ld['hook_g']) and 0 <= ld['hook_g'] <= HOOK_G_MAX):
            return f'load.hook_g {ld["hook_g"]!r}: the hook weighs about 0.2 g (0 .. {HOOK_G_MAX:g} accepted)'
        if ld.get('extra_g') is not None and not (_num(ld['extra_g']) and ld['extra_g'] >= 0):
            return f'load.extra_g {ld["extra_g"]!r} is not a mass in g'
        rd = r.get('reading')
        if not isinstance(rd, dict) or not _num(rd.get('value')):
            return f'reading.value {None if not isinstance(rd, dict) else rd.get("value")!r} is not a number'
        if rd.get('zero') is not None and not _num(rd.get('zero')):
            return f'reading.zero {rd.get("zero")!r} is not a number'
        if rd.get('unit', 'mm') != 'mm':
            return f'reading unit {rd.get("unit")!r}: strip readings must be mm'
        if _num(Lref) and max(abs(float(rd['value'])), abs(float(rd.get('zero') or 0))) > 0.5 * Lref:
            return f'reading {rd["value"]!r} (zero {rd.get("zero")!r}) is more than half the strip ({Lref} mm): not mm?'
        if r.get('method', 'increment') not in ('increment', 'null'):
            return f'method {r.get("method")!r}: use increment or null'
        if r.get('repeat') is not None and not _num(r.get('repeat')):
            return f'repeat {r.get("repeat")!r} is not a number'
    elif kind == 'ladder':
        prongs = {p['id']: p for p in geo.get('prongs', [])}
        if m.get('prong') not in prongs:
            return f'prong {m.get("prong")!r} not in the table ({list(prongs)})'
        p = prongs[m['prong']]
        for k in ('t_mm', 'L_mm'):
            if k in m and not (_num(m[k]) and m[k] > 0):
                return f'measured.{k} {m[k]!r} is not a positive number'
            if k in m and _num(p.get(k)) and not SIZE_RANGE[0] <= m[k] / p[k] <= SIZE_RANGE[1]:
                return f'measured.{k} {m[k]!r} is implausible for prong {p["id"]} (drawn {p[k]} mm): wrong unit or prong?'
        if 'y_mm' in m and not (_num(m['y_mm']) and GAUGE_Y[0] <= m['y_mm'] <= GAUGE_Y[1]):
            return f'measured.y_mm {m["y_mm"]!r}: the gauge gap is drawn 2.0 ({GAUGE_Y[0]:g} .. {GAUGE_Y[1]:g} accepted)'
        if not isinstance(r.get('cracked'), bool):
            return f'cracked {r.get("cracked")!r}: record true / false'
    return None


def step_g(load):
    """Smallest coin present (the load resolution of a null reading)."""
    coins = [COIN_G[k] for k, n in (load.get('coins') or {}).items() if n]
    return min(coins) if coins else COIN_G['EUR2']


def dim(m, key):
    """(mean, 1-sigma) of a measured size: a number (one caliper reading, sigma CALIPER) or a list of readings
    (mean, sigma CALIPER / sqrt k): measuring t at 4-5 places halves the largest error term."""
    v = m[key]
    if isinstance(v, (list, tuple)):
        return float(np.mean(v)), CALIPER / math.sqrt(len(v))
    return float(v), CALIPER


def predict(E, row, geo):
    m = row['measured']
    t, b, L = dim(m, 't_mm')[0], dim(m, 'b_mm')[0], dim(m, 'L_mm')[0]
    a = float(geo.get('a_mm', L)) * L / float(geo.get('L_mm', L))   # hook keeps its place relative to the measured L
    w = checks.line_weight(b, t, row['material'])
    F = load_g(row['load']) * checks.G
    return checks.cantilever_large(F, L, b, t, E, w=w, a=a)['delta_a']


def fit_strip(rows, geo):
    """One specimen (all its repeats): E by 1-D least squares on increments taken within each repeat. Returns dict or
    raises ValueError."""
    method = rows[0].get('method', 'increment')
    reps = {}
    for r in rows:
        reps.setdefault(r.get('repeat', 1), []).append(r)
    series, implicit = [], 0
    for rp in sorted(reps, key=str):
        rs = sorted(reps[rp], key=lambda r: load_g(r['load']))
        bl = base_load(rs[0]['load'])
        has_base = any(abs(load_g(r['load']) - load_g(bl)) < 1e-9 for r in rs)
        if not has_base and (method == 'null' or all(r['reading'].get('zero') is not None for r in rs)):
            # the cup-only state, reading 0 (effective readings are relative to reading.zero)
            rs = [{**rs[0], 'load': bl, 'reading': {'value': 0.0, 'unit': 'mm'}, '_implicit': True}] + rs
            implicit += 1
        if len(rs) >= 2:
            series.append(rs)
    dmeas = np.array([eff_reading(r) - eff_reading(rs[0]) for rs in series for r in rs[1:]])
    n = len(dmeas)
    if n < N_MIN:
        raise ValueError(f'n < {N_MIN} load increments ({n})')
    tick = float(geo.get('tick_mm', 0.5))

    def resid(E):
        out = []
        for rs in series:
            p = [predict(E, r, geo) for r in rs]
            out += [pi - p[0] for pi in p[1:]]
        return np.array(out) - dmeas

    # 1-D least squares: golden section on log E in [E_LO, E_HI] MPa
    lo, hi = math.log(E_LO), math.log(E_HI)
    g = (math.sqrt(5) - 1) / 2
    f = lambda x: float(np.sum(resid(math.exp(x)) ** 2))  # noqa: E731
    c, d = hi - g * (hi - lo), lo + g * (hi - lo)
    fc, fd = f(c), f(d)
    for _ in range(60):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - g * (hi - lo)
            fc = f(c)
        else:
            lo, c, fc = c, d, fd
            d = lo + g * (hi - lo)
            fd = f(d)
    E = math.exp(0.5 * (lo + hi))
    if E < E_LO * (1 + BOUND_TOL) or E > E_HI * (1 - BOUND_TOL):
        raise ValueError(f'E at the search bound ({E:.0f} MPa within {BOUND_TOL * 100:.0f} % of [{E_LO:.0f}, '
                         f'{E_HI:.0f}]): the readings do not fit a strip of this size')
    r = resid(E)
    h = E * 1e-4
    J = (resid(E + h) - resid(E - h)) / (2 * h)
    dof = max(n - 1, 1)
    s2 = float(r @ r) / dof
    last = max((x for rs in series for x in rs), key=lambda x: load_g(x['load']))
    if method == 'null':   # the load is quantised by one coin: its deflection step is the reading resolution
        F1 = step_g(last['load']) * checks.G
        dd = abs(predict(E, {**last, 'load': {'extra_g': load_g(last['load']) + F1 / checks.G}}, geo) - predict(E, last, geo))
        sr2 = (dd / math.sqrt(12)) ** 2
    else:
        sr2 = (tick / math.sqrt(12)) ** 2
    # known resolution dominates: normal 1.96; residual scatter dominates: sigma estimated from dof -> Student t
    k_fit = t975(dof) if s2 > sr2 else 1.96
    sig_fit = math.sqrt(max(sr2, s2) / float(J @ J))
    m0 = rows[0]['measured']
    (t, st), (b, sb), (L, sL) = dim(m0, 't_mm'), dim(m0, 'b_mm'), dim(m0, 'L_mm')
    half = math.sqrt((k_fit * sig_fit / E) ** 2 + 1.96 ** 2 * ((3 * st / t) ** 2 + (sb / b) ** 2 + (3 * sL / L) ** 2))
    return {'value': round(E, 1), 'n': n, 'residual': round(math.sqrt(float(r @ r) / n), 4),
            'ci95': round(half * E, 1), 'ci95_rel': round(half, 4), 'method': method,
            'k_fit': round(k_fit, 3), 'repeats': len(series), 'implicit_zero_rows': implicit,
            'sigma_parts': {'fit': round(sig_fit / E, 4), 't': round(3 * st / t, 4), 'b': round(sb / b, 4),
                            'L': round(3 * sL / L, 4)}}


def fit_ladder(rows, geo):
    """eps_crack_oneoff = highest prong strain without a crack after one 60 s hold (NOT the repeated-flexing design
    limit eps_allow). rows: one per prong with measured {prong, t_mm, L_mm, y_mm?} (y_mm: the measured gauge gap on the
    side the tip was pushed to; default the drawn 2.0)."""
    prongs = {p['id']: p for p in geo.get('prongs', [])}
    pts = []
    for r in rows:
        m = r['measured']
        p = prongs[m['prong']]
        # the gauge gap measured beside this prong (measured.y_mm, the slot wall the tip was pushed to) when given
        eps = checks.snap_strain(float(m.get('y_mm', p['y_mm'])), float(m.get('t_mm', p['t_mm'])), float(m.get('L_mm', p['L_mm'])),
                                 p.get('shape', 'rect'))
        pts.append((eps, bool(r.get('cracked'))))
    if len(pts) < N_MIN:
        raise ValueError(f'n < {N_MIN} prongs ({len(pts)})')
    ok = [e for e, c in pts if not c]
    bad = [e for e, c in pts if c]
    if not ok:
        raise ValueError('every prong cracked: crack strain below the lowest step, no fit')
    best = max(ok)
    above = [e for e in bad if e > best]
    out = {'value': round(best, 5), 'n': len(pts), 'method': 'ladder: highest strain without crack, one 60 s hold',
           'residual': round(min(above) - best, 5) if above else None}
    if bad and min(bad) < best:
        out['note'] = f'a prong cracked at {min(bad):.4f}, below an intact one: scatter, use with care'
    if not above:
        out['note'] = 'no prong cracked: value is a lower bound'
    return out


def git_head():
    try:
        return subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    except Exception:  # noqa: BLE001
        return ''


def _reindent(text, n):
    return text.replace('\n', '\n' + ' ' * n)


def write_materials(path, db):
    """Write db to path atomically, keeping the file's layout: only each material's 'fitted' value is re-serialised
    (json indent 1, the file's own indent) and spliced in where it was; everything else stays byte for byte. Falls back
    to a full json.dump(indent=1) only if the splice does not reproduce db."""
    with open(path, encoding='utf-8') as f:
        text = f.read()
    old = json.loads(text)
    dec = json.JSONDecoder()
    edits = []
    for mat, e in db['materials'].items():
        if old['materials'].get(mat, {}).get('fitted') == e.get('fitted'):
            continue
        start = text.index(f'\n  {json.dumps(mat, ensure_ascii=False)}: {{')
        k = text.index('"fitted":', start)
        v0 = k + len('"fitted":')
        while text[v0] == ' ':
            v0 += 1
        _, v1 = dec.raw_decode(text, v0)
        line0 = text.rfind('\n', 0, k) + 1
        ind = k - line0
        edits.append((v0, v1, _reindent(json.dumps(e.get('fitted', {}), indent=1, ensure_ascii=False), ind)))
    new = text
    for v0, v1, rep in sorted(edits, reverse=True):
        new = new[:v0] + rep + new[v1:]
    if json.loads(new) != db:   # anything else changed (or the splice missed): plain dump
        new = json.dumps(db, indent=1, ensure_ascii=False) + '\n'
    d = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(prefix='.materials-', suffix='.json.tmp', dir=d)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(new)
            f.flush()
            os.fsync(f.fileno())
        try:
            os.chmod(tmp, os.stat(path).st_mode & 0o777)
        except OSError:
            pass
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def run(meas_files, table_path, mat_path, dry):
    table = json.load(open(table_path, encoding='utf-8'))['coupons'] if os.path.exists(table_path) else {}
    rows = []
    for mf in meas_files:
        for r in json.load(open(mf, encoding='utf-8')).get('rows', []):
            rows.append((mf, r))
    print(f'{len(rows)} rows from {len(meas_files)} file(s)')
    if not rows:
        return 0
    groups = {}
    skipped = []
    for i, (mf, r) in enumerate(rows):
        where = f'{os.path.basename(mf)} row {i + 1}'
        if not isinstance(r, dict) or not isinstance(r.get('coupon'), str):
            skipped.append(f'{where}: no coupon id')
            continue
        geo = table.get(r['coupon'])
        if geo is None:
            skipped.append(f'{r["coupon"]}: not in the table')
            continue
        kind = geo.get('kind')
        if kind == 'v3d':
            skipped.append(f'{r["coupon"]}: v3d rows not fitted')
            continue
        why = row_problem(r, geo)
        if why:
            skipped.append(f'{r["coupon"]} ({where}): row skipped, {why}')
            continue
        meth = r.get('method', 'increment') if kind == 'strip' else 'ladder'
        key = (r['material'], r.get('layout') or geo['layout'], kind, r['coupon'], str(r.get('specimen') or ''), meth, mf)
        groups.setdefault(key, []).append(r)
    for s in sorted(set(skipped)):
        print('skip', s)
    fits, refused = {}, []
    for (mat, lay, kind, cid, spec, meth, mf), rs in sorted(groups.items()):
        geo = table[cid]
        try:
            res = fit_strip(rs, geo) if kind == 'strip' else fit_ladder(rs, geo)
        except ValueError as e:
            refused.append(f'{mat} {lay} {cid}{spec and " " + spec}: {e}')
            continue
        prop = 'E_bending' if kind == 'strip' else 'eps_crack_oneoff'
        if prop == 'E_bending' and res['ci95_rel'] > CI_MAX:
            refused.append(f'{mat} {lay} {cid}: CI too wide (+-{res["ci95_rel"] * 100:.1f} % > {CI_MAX * 100:.0f} %, '
                           f'E {res["value"]})')
            continue
        res.update(source_file=os.path.relpath(mf, ROOT) if mf.startswith(ROOT) else mf,
                   coupon=cid + (f' {spec}' if spec else ''), date=datetime.date.today().isoformat(), commit=git_head())
        fits.setdefault((mat, lay, prop), []).append(res)
        if prop == 'E_bending':
            tds = M.E(mat, lay, 'bending', source='tds', path=mat_path)
            print(f'fit {mat:5} {lay:12} E_bending {res["value"]:.0f} MPa +-{res["ci95"]:.0f} (95 %, '
                  f'+-{res["ci95_rel"] * 100:.1f} %, fit term k {res["k_fit"]:.3f}), n {res["n"]} over {res["repeats"]} '
                  f'repeat(s) ({res["implicit_zero_rows"]} implicit cup-only rows), rms {res["residual"]} mm, '
                  f'TDS {tds:.0f} ({cid} {res["method"]})')
        else:
            print(f'fit {mat:5} {lay:12} eps_crack_oneoff {res["value"] * 100:.2f} % (one 60 s hold; NOT eps_allow), '
                  f'n {res["n"]} prongs ({cid}) {res.get("note", "")}')
    for r in refused:
        print('REFUSED', r)
    # combine specimens of one (material, layout, property): inverse-variance mean for E, min for the crack strain
    db = json.load(open(mat_path, encoding='utf-8'))
    before = copy.deepcopy(db)
    for (mat, lay, prop), lst in fits.items():
        if prop == 'E_bending':
            wts = [1 / r['ci95'] ** 2 for r in lst]
            val = sum(w * r['value'] for w, r in zip(wts, lst)) / sum(wts)
            ci = 1 / math.sqrt(sum(wts))
            rec = {'value': round(val, 1), 'n': sum(r['n'] for r in lst), 'residual': max(r['residual'] for r in lst),
                   'ci95': round(ci, 1), 'ci95_rel': round(ci / val, 4), 'specimens': lst}
        else:
            best = min(lst, key=lambda r: r['value'])
            rec = {**{k: best[k] for k in ('value', 'n', 'residual', 'method')}, 'specimens': lst}
        rec.update(source_file=lst[0]['source_file'], date=lst[0]['date'], commit=lst[0]['commit'])
        db['materials'][mat].setdefault('fitted', {}).setdefault(lay, {})[prop] = rec
    if db == before:
        print('nothing to write')
    else:
        for (mat, lay, prop) in fits:
            print(f'diff: materials.{mat}.fitted.{lay}.{prop} = {db["materials"][mat]["fitted"][lay][prop]["value"]}')
        if dry:
            print('dry run: nothing written')
        else:
            write_materials(mat_path, db)
            print(f'wrote {mat_path} (atomic, fitted blocks only)')
    return 1 if refused else 0


# ---------------------------------------------------------------- synthetic demo
DEMOS = {   # name: (strip geometry, EUR 2 coin counts, reading noise sd mm, true E, ladder rows?)
    'demo': ({'L_mm': 80.0, 'b_mm': 10.0, 't_mm': 1.6, 'tick_mm': 0.5}, list(range(0, 11)), 0.1, 2400.0, True),
    'noisy': ({'L_mm': 80.0, 'b_mm': 10.0, 't_mm': 1.6, 'tick_mm': 0.5}, [0, 2, 4, 6, 8, 10], 0.5, 2400.0, False),
    'wide': ({'L_mm': 40.0, 'b_mm': 10.0, 't_mm': 3.0, 'tick_mm': 1.0}, [0, 2, 4, 6], 0.1, 2400.0, False),
    'bound': ({'L_mm': 80.0, 'b_mm': 10.0, 't_mm': 1.6, 'tick_mm': 0.5}, list(range(0, 11)), 0.0, 40000.0, False),
}


def demo(mat_path, kind='demo'):
    """Synthetic measurements from known values (seeded noise), fitted back. 'demo': must fit within 2 %; 'noisy':
    residual-dominated, fit term uses Student t; 'wide': too weak to fit (CI too wide); 'bound': E outside the search
    range (refused at the bound). Inputs are written to a temp dir that is deleted afterwards."""
    rng = np.random.default_rng(20261223)
    if not os.path.exists(mat_path):
        shutil.copyfile(M.PATH, mat_path)
    g, coins, noise, E_true, ladder = DEMOS[kind]
    eps_true = 0.025
    geo = {'kind': 'strip', 'layout': 'XY-skin45', **g}
    table = {'coupons': {'DEMO-S': geo, 'DEMO-P': {'kind': 'ladder', 'layout': 'XY-perimeter', 'prongs': [
        {'id': f'P{i}', 't_mm': 1.2, 'L_mm': L, 'y_mm': 0.6, 'shape': 'rect'} for i, L in enumerate((8.5, 7.0, 6.0, 5.4, 4.9), 1)]}}}
    rows = []
    for n in coins:
        r = {'coupon': 'DEMO-S', 'material': 'PLA', 'layout': 'XY-skin45', 'method': 'increment', 'repeat': 1,
             'measured': {'t_mm': geo['t_mm'], 'b_mm': geo['b_mm'], 'L_mm': geo['L_mm']},
             'load': {'coins': {'EUR2': n}, 'cup_g': 3.0}}
        true = predict(E_true, {**r, 'reading': {}}, geo)
        noisy = true + 2.0 + rng.normal(0, noise) if noise else true + 2.0   # 2.0 mm zero offset
        r['reading'] = {'value': round(round(noisy / (geo['tick_mm'] / 2)) * geo['tick_mm'] / 2, 3), 'unit': 'mm'}  # read to half a tick
        rows.append(r)
    if ladder:
        for p in table['coupons']['DEMO-P']['prongs']:
            eps = checks.snap_strain(p['y_mm'], p['t_mm'], p['L_mm'])
            rows.append({'coupon': 'DEMO-P', 'material': 'PLA', 'layout': 'XY-perimeter', 'method': 'ladder',
                         'measured': {'prong': p['id'], 't_mm': p['t_mm'], 'L_mm': p['L_mm']}, 'cracked': eps > eps_true})
    print(f'synthetic ({kind}): PLA XY-skin45 E {E_true:.0f} MPa, reading noise sd {noise} mm'
          + (f', ladder crack strain {eps_true * 100:.1f} %' if ladder else '') + f'; {len(coins)} loads, tick {geo["tick_mm"]} mm')
    with tempfile.TemporaryDirectory(prefix='fit_materials_demo_') as td:
        mf, tf = os.path.join(td, f'measurements_{kind}.json'), os.path.join(td, f'table_{kind}.json')
        with open(mf, 'w') as f:
            json.dump({'_note': f'synthetic ({kind}): E {E_true}, crack strain {eps_true}', 'rows': rows}, f, indent=1)
        with open(tf, 'w') as f:
            json.dump(table, f, indent=1)
        print(f'synthetic inputs in temp dir {td} (deleted afterwards)')
        code = run([mf], tf, mat_path, dry=False)
    if kind != 'demo':
        return code
    got = M.E('PLA', 'XY-skin45', source='fitted', path=mat_path)
    err = got / E_true - 1
    ec = M.eps_crack_oneoff('PLA', 'XY-perimeter', path=mat_path)
    ea = M.eps_allow('PLA', 'XY-perimeter', path=mat_path)
    print(f'demo: fitted E {got:.1f} vs synthetic {E_true:.0f}: {err * 100:+.2f} % '
          f'({"PASS" if abs(err) <= 0.02 else "FAIL"} within 2 %); eps_crack_oneoff {ec * 100:.2f} % (true {eps_true * 100:.1f} %); '
          f'eps_allow (design, repeated flexing) stays {ea * 100:.2f} %')
    return code or (0 if abs(err) <= 0.02 else 1)


def selftest():
    """Input guards on the real table + the measurements.json template, and the four synthetic demos (expected exit
    codes). Writes nothing in the repo (demos use a temp materials copy). Last line 'selftest: N/N PASS'."""
    res = []

    def ok(cond, msg):
        res.append(bool(cond))
        print(('PASS ' if cond else 'FAIL ') + msg)
    tab = json.load(open(TABLE, encoding='utf-8'))['coupons']
    tmpl = json.load(open(os.path.join(ROOT, 'fit_coupons', 'v4_strength-coupons', 'measurements.json'), encoding='utf-8'))
    ex = {k: v for k, v in tmpl.items() if k.startswith('example_row')}
    for k, r in ex.items():
        geo = tab[r['coupon']]
        why = None if geo.get('kind') == 'v3d' else row_problem(r, geo)
        ok(why is None, f'template {k} ({r["coupon"]}) accepted' + (f': {why}' if why else ''))
    sf = copy.deepcopy(tmpl['example_row_strip'])
    se = {**copy.deepcopy(sf), 'coupon': 'S-E', 'layout': 'XY-perimeter'}
    cases = [
        ('S-F row copied to S-E (L 73.5 vs drawn 77.0)', se, 'S-E', 'L_mm'),
        ('S-E row with its own L 77.0', {**se, 'measured': {**se['measured'], 'L_mm': 77.0}}, 'S-E', None),
        ('t in cm (0.16)', {**sf, 'measured': {**sf['measured'], 't_mm': [0.16] * 5}}, 'S-F', 't_mm'),
        ('b in inches (0.47)', {**sf, 'measured': {**sf['measured'], 'b_mm': 0.47}}, 'S-F', 'b_mm'),
        ('wrong layout (Z on S-F)', {**sf, 'layout': 'Z'}, 'S-F', 'layout'),
        ('negative coins', {**sf, 'load': {**sf['load'], 'coins': {'EUR2': -1}}}, 'S-F', 'coins'),
        ('half a coin', {**sf, 'load': {**sf['load'], 'coins': {'EUR2': 2.5}}}, 'S-F', 'coins'),
        ('hook_g 8 g (a bag written as hook)', {**sf, 'load': {**sf['load'], 'hook_g': 8}}, 'S-F', 'hook_g'),
        ('cup_g 0.0178 (kg)', {**sf, 'load': {**sf['load'], 'cup_g': 0.0178}}, 'S-F', 'cup_g'),
        ('reading in 0.1 mm (55)', {**sf, 'reading': {**sf['reading'], 'value': 55}}, 'S-F', 'half the strip'),
        ('reading in cm', {**sf, 'reading': {**sf['reading'], 'unit': 'cm'}}, 'S-F', 'unit'),
    ]
    for name, r, cid, want in cases:
        why = row_problem(r, tab[cid])
        ok((why is None) if want is None else (why is not None and want in why), f'{name}: {why or "accepted"}')
    lad = copy.deepcopy(tmpl['example_row_ladder'])
    pr = {p['id']: p for p in tab['P-L']['prongs']}[lad['measured']['prong']]
    good = {**lad, 'measured': {**lad['measured'], 'y_mm': 2.1}}
    ok(row_problem(good, tab['P-L']) is None, 'ladder row with a measured gauge gap y_mm 2.1 accepted')
    e_drawn = fit_ladder([{**lad, 'cracked': False}] * 3, tab['P-L'])['value']
    e_meas = fit_ladder([{**good, 'cracked': False}] * 3, tab['P-L'])['value']
    ok(abs(e_meas / e_drawn - 2.1 / pr['y_mm']) < 1e-3, f'fit_ladder uses measured y_mm: strain {e_drawn:.4f} -> {e_meas:.4f} (x 2.1 / {pr["y_mm"]})')
    ok('y_mm' in (row_problem({**lad, 'measured': {**lad['measured'], 'y_mm': 20}}, tab['P-L']) or ''), 'ladder y_mm 20 refused')
    with tempfile.TemporaryDirectory(prefix='fit_materials_selftest_') as td:
        mp = os.path.join(td, 'materials.json')
        for kind, want in (('demo', 0), ('noisy', 0), ('wide', 1), ('bound', 1)):
            code = demo(mp, kind)
            ok(code == want, f'demo {kind}: exit {code} (expected {want})')
    print(f'selftest: {sum(res)}/{len(res)} PASS')
    return all(res)


def main(argv):
    if '--selftest' in argv:
        return 0 if selftest() else 1
    mat_path = M.PATH
    if '--materials' in argv:
        mat_path = os.path.abspath(argv[argv.index('--materials') + 1])
    table = TABLE
    if '--table' in argv:
        table = argv[argv.index('--table') + 1]
    dk = [k for k in DEMOS if ('--demo' if k == 'demo' else f'--demo-{k}') in argv]
    if dk:
        if os.path.abspath(mat_path) == os.path.abspath(M.PATH):
            print('the demo never writes tools/materials.json: give --materials <scratch path>')
            return 2
        return demo(mat_path, dk[0])
    skip = {'--materials', '--table'}
    files = [a for i, a in enumerate(argv) if not a.startswith('-') and (i == 0 or argv[i - 1] not in skip)]
    if not files:
        files = sorted(glob.glob(os.path.join(ROOT, 'fit_coupons', 'v4_*', 'measurements.json')))
    return run([os.path.abspath(f) for f in files], table, mat_path, dry='--dry-run' in argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
