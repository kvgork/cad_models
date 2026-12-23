#!/usr/bin/env python3
"""Filament properties for strength and stiffness checks, read from tools/materials.json.

    python3 tools/materials.py --check        schema + sanity check, exit 0 and "materials: N entries OK"
    python3 tools/materials.py                print a table of the design values

Library use (U2 coupons, checks.py, flexure tools):

    import materials as M
    M.E('PLA')                                  # bending modulus, XY, design source  -> 2750.0 (MPa)
    M.E('PETG', 'Z', 'tensile', source='tds')   # 1540.0
    M.E('PLA', source='legacy')                 # 3500.0 (flexsway assumption, any dir/kind)
    M.strength('PLA', 'XY', 'bending')          # 76.0 (MPa)
    M.eps_allow('PLA', 'Z')                     # 0.010 * 7.5 / 12.2 = 0.00615 (design limit, repeated flexing)
    M.eps_crack_oneoff('PETG', 'XY-perimeter')  # snap-ladder crack strain after ONE 60 s hold (KeyError until fitted)
    M.density('PETG')                           # 1.28 (g/cm3)

dir / layout: 'XY', 'Z', 'XY-perimeter' (bending along perimeters: on-edge strips, flexure leaves), 'XY-skin45' (flat
strips: +-45 deg skin). The TDS has only XY and Z, so both XY layouts read TDS XY. A fitted value (tools/fit_materials.py)
is keyed by layout; 'XY' looks up the 'XY-perimeter' fit.

source: 'tds' (data sheet), 'fitted' (measured on printed coupons; KeyError if none), 'design' (fitted if present, else
tds), 'legacy' (flexsway's E PLA 3500 / PETG 2000; only E has a legacy value).

eps_allow vs eps_crack_oneoff: eps_allow is the design strain for parts that flex again and again (materials.json
eps_allow_XY = flexsway.EPS_ALLOW, Z derived); it is never fitted. The v4 snap ladder measures eps_crack_oneoff (the
highest strain that did not crack in one 60 s hold): only a guide for one-off snap insertion, never a design limit.
fitted keys allowed per layout: E_bending, eps_crack_oneoff (--check fails on any other, e.g. a fitted eps_allow).

Every function takes path= to read another materials file (fit_materials.py --materials uses it).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'materials.json')
LAYOUTS = ('XY-perimeter', 'XY-skin45', 'Z')
DIRS = ('XY', 'Z') + LAYOUTS
KINDS = {'bending': 'E_bending', 'tensile': 'E_tensile'}
STRENGTHS = {'bending': 'bending_strength', 'tensile': 'tensile_strength'}
PROPS = ('E_tensile', 'E_bending', 'tensile_strength', 'bending_strength', 'elongation_break')
SOURCES = ('tds', 'fitted', 'design', 'legacy')
FITTED_KEYS = ('E_bending', 'eps_crack_oneoff')   # the only keys tools/fit_materials.py writes
# Frozen here on purpose: --check fails if materials.json's legacy block or flexsway.E drift from what every
# v3..v3d / v5e result was computed with (user decision D1, 2026-12-23).
LEGACY_FROZEN = {'PLA': 3500.0, 'PETG': 2000.0}

_CACHE = {}


def load(path=None):
    p = os.path.abspath(path or PATH)
    m = os.path.getmtime(p)
    if p not in _CACHE or _CACHE[p][0] != m:
        with open(p, encoding='utf-8') as f:
            _CACHE[p] = (m, json.load(f))
    return _CACHE[p][1]


def names(path=None):
    return list(load(path)['materials'])


def entry(mat, path=None):
    db = load(path)['materials']
    if mat not in db:
        raise KeyError(f'material {mat!r} not in materials.json (have {list(db)})')
    return db[mat]


def _tds_dir(d):
    if d not in DIRS:
        raise ValueError(f'dir {d!r}: use one of {DIRS}')
    return 'Z' if d == 'Z' else 'XY'


def _layout(d):
    if d not in DIRS:
        raise ValueError(f'dir {d!r}: use one of {DIRS}')
    return 'XY-perimeter' if d == 'XY' else d


def _fitted(mat, d, key, path):
    f = entry(mat, path).get('fitted') or {}
    v = (f.get(_layout(d)) or {}).get(key)
    return None if v is None else float(v['value'])


def _tds(mat, d, key, path):
    v = entry(mat, path)[_tds_dir(d)].get(key)
    if v is None:
        raise ValueError(f'{mat} {d} {key}: not on the data sheet (N/A)')
    return float(v['value'])


def _pick(mat, d, key, source, path):
    if source not in SOURCES:
        raise ValueError(f'source {source!r}: use one of {SOURCES}')
    if source == 'tds':
        return _tds(mat, d, key, path)
    fv = _fitted(mat, d, key, path)
    if source == 'fitted':
        if fv is None:
            raise KeyError(f'{mat} {_layout(d)} {key}: no fitted value yet (run tools/fit_materials.py)')
        return fv
    return fv if fv is not None else _tds(mat, d, key, path)


def E(mat, dir='XY', kind='bending', source='design', path=None):
    """Young's modulus in MPa. kind 'bending' (ISO 178, for parts that bend) or 'tensile' (ISO 527)."""
    if kind not in KINDS:
        raise ValueError(f'kind {kind!r}: use one of {tuple(KINDS)}')
    if source == 'legacy':
        lg = entry(mat, path).get('legacy')
        if not lg:
            raise KeyError(f'{mat}: no legacy E')
        return float(lg['E'])
    return _pick(mat, dir, KINDS[kind], source, path)


def strength(mat, dir='XY', kind='bending', source='design', path=None):
    """Bending (ISO 178) or tensile (ISO 527) strength in MPa."""
    if kind not in STRENGTHS:
        raise ValueError(f'kind {kind!r}: use one of {tuple(STRENGTHS)}')
    if source == 'legacy':
        raise KeyError('legacy has only E')
    return _pick(mat, dir, STRENGTHS[kind], source, path)


def eps_allow(mat, dir='XY', source='design', path=None):
    """Allowable design strain for repeated flexing (fraction). XY: the repo's flexsway EPS_ALLOW (PLA 0.010, PETG
    0.020). Z: derived, XY x (TDS elongation at break Z / XY). Never fitted: the snap ladder gives eps_crack_oneoff,
    a different quantity (one hold, no fatigue), which does NOT replace this."""
    e = entry(mat, path)
    if source not in SOURCES:
        raise ValueError(f'source {source!r}: use one of {SOURCES}')
    if source == 'fitted':
        raise KeyError('eps_allow is a design limit, never fitted (the snap ladder gives eps_crack_oneoff)')
    if source == 'legacy':
        raise KeyError('legacy has only E')
    base = e.get('eps_allow_XY')
    if base is None:
        raise ValueError(f'{mat}: no allowable strain defined (elastomer)')
    if _tds_dir(dir) == 'XY':
        return float(base)
    return float(base) * z_ratio(mat, path)


def eps_crack_oneoff(mat, dir='XY', path=None):
    """Snap-ladder crack strain (fraction): the highest prong strain that did not crack in ONE 60 s hold
    (tools/fit_materials.py). Extra information for one-off snap insertion only; KeyError until fitted."""
    fv = _fitted(mat, dir, 'eps_crack_oneoff', path)
    if fv is None:
        raise KeyError(f'{mat} {_layout(dir)} eps_crack_oneoff: not measured yet (v4 snap ladder, tools/fit_materials.py)')
    return fv


def z_ratio(mat, path=None):
    """TDS elongation at break Z / XY (the factor eps_allow uses for Z)."""
    e = entry(mat, path)
    return float(e['Z']['elongation_break']['value']) / float(e['XY']['elongation_break']['value'])


def density(mat, path=None):
    """g/cm3 (= 1e-3 g/mm3)."""
    return float(entry(mat, path)['density']['value'])


def nu(mat, path=None):
    return float(entry(mat, path)['nu']['value'])


def legacy(path=None):
    """{material: E} for every material with a legacy E (flexsway's constants)."""
    return {m: float(v['legacy']['E']) for m, v in load(path)['materials'].items() if v.get('legacy')}


def provenance(mat, path=None):
    return dict(entry(mat, path)['provenance'])


# ---------------------------------------------------------------- check
def check(path=None):
    """Return a list of problems (empty = OK)."""
    bad = []
    db = load(path)
    for k in ('index_page', 'index_fetch', 'materials'):
        if k not in db:
            bad.append(f'top-level key {k} missing')
    mats = db.get('materials', {})
    printer = json.load(open(os.path.join(HERE, 'printer.json'), encoding='utf-8'))['filaments']
    for m in printer:
        if m not in mats:
            bad.append(f'{m}: in printer.json but not in materials.json')
    for m, e in mats.items():
        pv = e.get('provenance') or {}
        for k in ('tds_url', 'tds_fetched', 'tds_version', 'test_standard'):
            if not pv.get(k):
                bad.append(f'{m}: provenance.{k} missing')
        if m in printer and e.get('slicer_filament') != printer[m]:
            bad.append(f'{m}: slicer_filament {e.get("slicer_filament")!r} != printer.json {printer[m]!r}')
        for k in ('density', 'nu'):
            v = (e.get(k) or {}).get('value')
            if not (isinstance(v, (int, float)) and v > 0):
                bad.append(f'{m}: {k} not a positive number')
        if not (e.get('nu') or {}).get('assumed'):
            bad.append(f'{m}: nu must be flagged assumed (no TDS gives it)')
        for d in ('XY', 'Z'):
            sec = e.get(d)
            if not isinstance(sec, dict):
                bad.append(f'{m}: section {d} missing')
                continue
            for p in PROPS:
                if p not in sec:
                    bad.append(f'{m} {d}: {p} missing (use null for N/A)')
                    continue
                v = sec[p]
                if v is None:
                    continue
                val, sd = v.get('value'), v.get('sd')
                if not (isinstance(val, (int, float)) and val > 0):
                    bad.append(f'{m} {d} {p}: value {val!r} not positive')
                    continue
                if sd is None:
                    if v.get('bound') != 'lower':
                        bad.append(f'{m} {d} {p}: sd null without bound "lower"')
                elif not (isinstance(sd, (int, float)) and 0 <= sd < val):
                    bad.append(f'{m} {d} {p}: sd {sd!r} not in [0, value)')
        for p in PROPS:   # XY >= Z where both exist
            a, b = (e.get('XY') or {}).get(p), (e.get('Z') or {}).get(p)
            if a and b and a['value'] < b['value']:
                bad.append(f'{m} {p}: XY {a["value"]} < Z {b["value"]}')
        ea = e.get('eps_allow_XY')
        if ea is not None and not (0 < ea < 0.1):
            bad.append(f'{m}: eps_allow_XY {ea} out of (0, 0.1)')
        f = e.get('fitted')
        if not isinstance(f, dict):
            bad.append(f'{m}: fitted must be a dict')
        else:
            for lay, vals in f.items():
                if lay not in LAYOUTS:
                    bad.append(f'{m}: fitted layout {lay!r} not in {LAYOUTS}')
                for key, v in (vals or {}).items():
                    if key not in FITTED_KEYS:
                        bad.append(f'{m} fitted {lay} {key}: not an allowed fitted key {FITTED_KEYS}'
                                   + (' (eps_allow is the repeated-flexing design limit, never fitted; the ladder '
                                      'writes eps_crack_oneoff)' if key == 'eps_allow' else ''))
                    for k in ('value', 'n', 'residual', 'source_file', 'date'):
                        if k not in v:
                            bad.append(f'{m} fitted {lay} {key}: {k} missing')
                    if not (isinstance(v.get('value'), (int, float)) and v['value'] > 0):
                        bad.append(f'{m} fitted {lay} {key}: value not positive')
    lg = {m: float(v['legacy']['E']) for m, v in mats.items() if v.get('legacy')}
    if lg != LEGACY_FROZEN:
        bad.append(f'legacy E {lg} != frozen {LEGACY_FROZEN}')
    try:   # flexsway reads its E from here; prove it still equals the frozen values (and are floats)
        sys.path.insert(0, os.path.join(HERE, '..', 'articulated_finger', 'tools'))
        import flexsway
        if flexsway.E != LEGACY_FROZEN or not all(type(v) is float for v in flexsway.E.values()):
            bad.append(f'flexsway.E {flexsway.E} != frozen {LEGACY_FROZEN}')
        ea = {m: float(v['eps_allow_XY']) for m, v in mats.items() if v.get('eps_allow_XY') is not None}
        if {k: float(v) for k, v in flexsway.EPS_ALLOW.items()} != ea:
            bad.append(f'flexsway.EPS_ALLOW {flexsway.EPS_ALLOW} != materials.json eps_allow_XY {ea}')
    except Exception as ex:  # noqa: BLE001
        bad.append(f'flexsway import failed: {ex}')
    finally:
        sys.path.pop(0)
    return bad


def main(argv):
    path = None
    if '--materials' in argv:
        path = argv[argv.index('--materials') + 1]
    if '--check' in argv:
        bad = check(path)
        for b in bad:
            print('FAIL', b)
        n = len(load(path)['materials'])
        print(f'materials: {n} entries {"OK" if not bad else f"{len(bad)} problems"}')
        return 1 if bad else 0
    print(f'{"material":9} {"dir":12} {"E_bend":>7} {"E_tens":>7} {"s_bend":>7} {"s_tens":>7} {"eps_allow":>9}  source')
    for m in names(path):
        for d in LAYOUTS:
            def g(fn, *a):
                try:
                    return f'{fn(m, d, *a, path=path):7.1f}'
                except (ValueError, KeyError):
                    return f'{"n/a":>7}'
            try:
                ea = f'{eps_allow(m, d, path=path):9.4f}'
            except (ValueError, KeyError):
                ea = f'{"n/a":>9}'
            src = 'fitted' if any(_fitted(m, d, k, path) is not None for k in PROPS) else 'tds'
            try:
                src += f' (crack one-off {eps_crack_oneoff(m, d, path=path):.4f})'
            except KeyError:
                pass
            print(f'{m:9} {d:12} {g(E, "bending")} {g(E, "tensile")} {g(strength, "bending")} {g(strength, "tensile")} {ea}  {src}')
    print('legacy E:', legacy(path))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
