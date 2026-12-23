"""Plates of fit_coupons/v4_strength-coupons (GRIP-9039): the mixed PLA + PETG probe (plan U2 step 5) and the per-object
100 % infill of the shipped plates. Writes <version>/docs/plates_slice.log.

    python3 tools/plates.py fit_coupons/v4_strength-coupons                                   # PETG plate
    python3 tools/plates.py fit_coupons/v4_strength-coupons --only GRIP-0314,GRIP-0315,GRIP-0316,GRIP-0317 \\
        --tag pla --material PLA                                                             # PLA plate
    python3 fit_coupons/tools/mixed_plate_strength.py                                        # probe + solid + log

1. probe: every v4 coupon of BOTH sets on one X2D plate (PLA objects on filament 1, PETG on filament 2, per-object
   'extruder' key), sliced with the Bambu CLI in the scratch stage (never written to exports/). Feasible only if ALL
   hold (plan step 5b): the parts fit one plate, slice OK, no warning, one bed temperature inside both filaments'
   ranges (Bambu filament presets AND the vault TDS table), prime tower inside the printable area, time < 180 min.
2. solid: rebuilds the two shipped plates exactly as tools/plates.py packs them, with per-object wall_loops 6
   (a ~2.6 mm solid rim on every clamp-block face, so each strip root sits in solid plastic), slices them with the
   plate presets, maps every sparse-infill move of the G-code back into its part's model frame and checks none lies
   in a bending section, and writes the Bambu project over the tools/plates.py file (same parts, same places).
   Re-running tools/plates.py drops these keys: tools/build.sh runs <version>/post_plates.sh (PLA plate + this script)
   right after it, and verify_strength_coupons.py fails if a shipped plate lacks them.
"""
import glob
import json
import os
import re
import shutil
import sys
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import strengthcoupons as sc  # noqa: E402

ROOT = sc.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import printlist  # noqa: E402

VD = os.path.join(ROOT, sc.VDIR)
LOG = os.path.join(VD, 'docs', 'plates_slice.log')
PLA_PNS = [sc.PN[k] for k in ('S-F', 'S-E', 'S-Z', 'P-L')]
# per-object 6 wall loops (~2.6 mm solid rim on every block face, the strip roots included) around the 15 % core:
# 110 min PETG; 100 % sparse infill (grid 125 min, zig-zag 121, 60 % 119) does not fit the 120 min plate budget
SOLID = {'wall_loops': '6'}
# vault 05-Wiki/research/2026-11-17-bambu-lab-filaments-and-alternatives.md (Bambu TDS): bed temperature ranges
VAULT_BED = {'PLA': (35, 45, 'PLA Basic (M-001), table line 110'), 'PETG': (65, 75, 'PETG HF (M-021), table line 130')}
LINES = []


def log(s=''):
    print(s, flush=True)
    LINES.append(s)


def items_for(pns, n, orient, stls):
    out = []
    for pn in sorted(pns):
        flat = plates.lay_flat(plates.read_stl(stls[pn]), orient.get(pn))
        base = os.path.basename(stls[pn])[:-4]
        out += [(f'{base}#{k + 1}', flat) for k in range(n[pn])]
    return out


def kit():
    _, n = printlist.assembly_counts(os.path.join(VD, 'cad'))
    stls = {printlist.STL_RE.match(os.path.basename(p)).group(1): p for p in sorted(glob.glob(os.path.join(VD, 'exports', '*.stl')))}
    return n, stls, plates.orient_overrides(sc.VDIR)


def add_config(core, keys_per_obj):
    """Metadata/model_settings.config with per-object keys (1-based object ids, the order of write_3mf)."""
    cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
    for i, (name, keys) in enumerate(keys_per_obj, 1):
        cfg += f'  <object id="{i}">\n    <metadata key="name" value="{name}"/>\n'
        cfg += ''.join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in keys.items()) + '  </object>\n'
    cfg += '</config>\n'
    with zipfile.ZipFile(core, 'a', zipfile.ZIP_DEFLATED) as z:
        info = zipfile.ZipInfo('Metadata/model_settings.config', date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, cfg)


def presets(env, mats):
    _, sysdir, stage = env
    proc = plates.flat_preset(sysdir, 'process', plates.PRINTER['process'])
    proc['curr_bed_type'] = plates.PRINTER['bed_type']
    mach = plates.flat_preset(sysdir, 'machine', plates.PRINTER['machine'])
    fil = [plates.flat_preset(sysdir, 'filament', plates.PRINTER['filaments'][m]) for m in mats]
    json.dump(mach, open(os.path.join(stage, 'm.json'), 'w'), indent=1)
    json.dump(proc, open(os.path.join(stage, 'p.json'), 'w'), indent=1)
    names = []
    for k, f in enumerate(fil, 1):
        json.dump(f, open(os.path.join(stage, f'f{k}.json'), 'w'), indent=1)
        names.append(f'f{k}.json')
    return mach, proc, fil, names


def slice_gcode(env, core, mats):
    """Slice core with the plate presets and the given filaments; returns (rc, result json, plate dict, G-code text, log)."""
    _, _, stage = env
    for g in glob.glob(os.path.join(stage, '*.gcode')):
        os.remove(g)
    _, _, _, names = presets(env, mats)
    shutil.copy(core, os.path.join(stage, 'in.3mf'))
    args = ['--load-settings', 'm.json;p.json', '--load-filaments', ';'.join(names), '--arrange', '0', '--orient', '0',
            '--slice', '1', '--outputdir', stage, 'in.3mf']
    rc, res, text = plates.bambu_run(env, args)
    gc = sorted(glob.glob(os.path.join(stage, '*.gcode')))
    code = open(gc[0], errors='replace').read() if gc else ''
    for g in gc:
        os.remove(g)
    return rc, res, (res.get('sliced_plates') or [{}])[0], code, text


def features(code):
    feats = {}
    for m in re.finditer(r'^; FEATURE: (.+)$', code, re.M):
        feats[m.group(1).strip()] = feats.get(m.group(1).strip(), 0) + 1
    return feats


def gcode_meta(code, key):
    m = re.search(rf'^; {re.escape(key)} = (.*)$', code, re.M)
    return m.group(1).strip() if m else None


def sparse_points(code):
    """(x, y, z) end points of the extruding moves inside '; FEATURE: Sparse infill' blocks."""
    pts, z, x, y, on = [], 0.0, 0.0, 0.0, False
    for line in code.splitlines():
        if line.startswith('; FEATURE:'):
            on = 'Sparse infill' in line
        elif line.startswith('; Z_HEIGHT:'):
            z = float(line.split(':')[1])
        elif line.startswith(('G1', 'G0')):
            m = dict((w[0], w[1:]) for w in line.split(';')[0].split()[1:] if w[0] in 'XYZE')
            nx, ny = float(m.get('X', x)), float(m.get('Y', y))
            if 'Z' in m:
                z = float(m['Z'])
            if on and float(m.get('E', 0) or 0) > 0:
                pts.append((0.5 * (x + nx), 0.5 * (y + ny), z - 0.1))
            x, y = nx, ny
    return np.array(pts).reshape(-1, 3)


def rigid(src, dst):
    """R, t with dst = src @ R.T + t (Kabsch on the vertex lists)."""
    a, b = src.reshape(-1, 3), dst.reshape(-1, 3)
    ca, cb = a.mean(0), b.mean(0)
    u, _, vt = np.linalg.svd((a - ca).T @ (b - cb))
    d = np.sign(np.linalg.det(vt.T @ u.T))
    R = vt.T @ np.diag([1, 1, d]) @ u.T
    return R, cb - ca @ R.T


HOOK_ZONE = 4.0   # mm before the hook centre: hook hole r 1.2 + its 6 wall loops; moment there <= 4 / 45 of the root moment


def beam(pn, p):
    """True where model point p lies in a loaded bending section: strip / stub / prong from 0.3 off the root face to
    HOOK_ZONE before the hook (prongs: to 1 mm before the tip)."""
    c = sc.STRIPS
    if pn == sc.PN['S-F']:
        return (p[:, 0] > 0.3) & (p[:, 0] < c['S-F']['a'] - HOOK_ZONE) & (np.abs(p[:, 1]) < c['S-F']['b'] / 2) & (p[:, 2] < c['S-F']['t'])
    if pn == sc.PN['S-E']:
        return (p[:, 0] > 0.3) & (p[:, 0] < c['S-E']['a'] - HOOK_ZONE) & (np.abs(p[:, 1]) < c['S-E']['t'] / 2)
    if pn == sc.PN['S-Z']:
        z0 = c['S-Z']['block']['z'][1]
        return (p[:, 2] > z0 + 0.3) & (p[:, 2] < z0 + c['S-Z']['a'] - HOOK_ZONE) & (np.abs(p[:, 0]) < c['S-Z']['t'] / 2) \
            & (np.abs(p[:, 1]) < c['S-Z']['b'] / 2)
    if pn == sc.PN['P-L']:
        import gen_strength_coupons as gen
        xs, _, _ = gen.ladder_x()
        m = np.zeros(len(p), bool)
        for (xc, _), q in zip(xs, sc.ladder_prongs()):
            m |= (np.abs(p[:, 0] - xc) < sc.LADDER['t'] / 2) & (p[:, 1] > 0.3) & (p[:, 1] < q['L_mm'] - 1.0) & (p[:, 2] < sc.LADDER['h'])
        return m
    return np.zeros(len(p), bool)


def classify(code, parts, stls):
    """Sparse-infill points per part: in a beam section / elsewhere in the part / in no part's bbox."""
    P = sparse_points(code)
    left = np.ones(len(P), bool)
    out = {}
    for name, tris in parts:
        pn = name.split('_')[0]
        R, t = rigid(plates.read_stl(stls[pn]).astype(float), tris)
        lo, hi = tris.reshape(-1, 3).min(0) - 0.5, tris.reshape(-1, 3).max(0) + 0.5
        inb = left & np.all((P >= lo) & (P <= hi), axis=1)
        q = (P[inb] - t) @ R
        nb = int(beam(pn, q).sum())
        out[name] = (nb, int(inb.sum()) - nb)
        left &= ~inb
    return len(P), out, int(left.sum())


def probe(env):
    log('== 1. mixed PLA + PETG probe (plan U2 step 5a / 5b)')
    n, stls, orient = kit()
    pla = items_for(PLA_PNS, n, orient, stls)
    petg = items_for(sorted(stls), n, orient, stls)
    items = [(f'PLA_{nm}', t) for nm, t in pla] + [(f'PETG_{nm}', t) for nm, t in petg]
    packed = plates.pack(items, plates.AREA)
    crit = {}
    crit['fits one plate'] = (len(packed) == 1, f'{len(items)} parts ({len(pla)} PLA + {len(petg)} PETG) -> {len(packed)} plate(s) '
                                                f'in the printable area {plates.AREA}')
    _, sysdir, stage = env
    fil = {m: plates.flat_preset(sysdir, 'filament', plates.PRINTER['filaments'][m]) for m in ('PLA', 'PETG')}
    key = 'textured_plate_temp'
    t = {m: [float(v) for v in fil[m][key]] for m in fil}
    t0 = {m: [float(v) for v in fil[m][key + '_initial_layer']] for m in fil}
    lo = max(VAULT_BED['PLA'][0], VAULT_BED['PETG'][0])
    hi = min(VAULT_BED['PLA'][1], VAULT_BED['PETG'][1])
    crit['one bed temperature in both ranges'] = (
        lo <= hi and t['PLA'][0] == t['PETG'][0],
        f"Bambu presets on {plates.PRINTER['bed_type']} ({key}): PLA {t['PLA'][0]:.0f} C (first layer {t0['PLA'][0]:.0f}), "
        f"PETG HF {t['PETG'][0]:.0f} C (first layer {t0['PETG'][0]:.0f}); vault TDS bed ranges: PLA "
        f"{VAULT_BED['PLA'][0]}-{VAULT_BED['PLA'][1]} C ({VAULT_BED['PLA'][2]}), PETG HF {VAULT_BED['PETG'][0]}-"
        f"{VAULT_BED['PETG'][1]} C ({VAULT_BED['PETG'][2]}): overlap {'none' if lo > hi else f'{lo}-{hi} C'}")
    if len(packed) == 1:
        parts = packed[0]
        core = os.path.join(stage, 'v4_mixed_probe.3mf')
        plates.write_3mf(core, parts)
        add_config(core, [(nm, dict(SOLID, extruder='1' if nm.startswith('PLA_') else '2')) for nm, _ in parts])
        rc, res, pl, code, text = slice_gcode(env, core, ['PLA', 'PETG'])
        os.remove(core)
        ok = rc == 0 and res.get('return_code') == 0
        mins = pl.get('total_predication', 0) / 60
        grams = {f.get('id', i): round(f.get('total_used_g', 0), 1) for i, f in enumerate(pl.get('filaments', []))}
        crit['slice OK'] = (ok, f"return code {rc} / {res.get('return_code')} (negative = the CLI crashed; tools/plates.bambu_run "
                                f"retries a crash 6 times), error '{res.get('error_string', '')}'"
                                + ('' if ok else f" {[l for l in text.splitlines() if 'glfw' not in l][-3:]}"))
        crit['no slicer warning'] = (ok and not pl.get('warning_message'), f"warning_message '{(pl.get('warning_message') or '').strip()}'")
        crit['time < 180 min'] = (ok and 0 < mins < 180, f'{mins:.0f} min, filament grams {grams}')
        bed = gcode_meta(code, 'textured_plate_temp') or '?'
        fmap = gcode_meta(code, 'filament_map') or '?'
        crit['prime tower inside the printable area'] = (
            ok and 'Prime tower' in features(code),
            f"G-code features {sorted(features(code))[:12]}; textured_plate_temp in G-code '{bed}', filament_map '{fmap}' "
            f"(filament 1 PLA, filament 2 PETG; extruder types {fil and plates.flat_preset(sysdir, 'machine', plates.PRINTER['machine']).get('extruder_type')})")
    else:
        crit['slice OK'] = (False, 'not sliced: the parts do not fit one plate')
    feasible = all(v[0] for v in crit.values())
    for k, (ok, ev) in crit.items():
        log(f"  {'yes' if ok else 'NO '}  {k}: {ev}")
    log(f"  mixed plate feasible: {'YES' if feasible else 'NO'}"
        + ('' if feasible else f" (fails: {', '.join(k for k, v in crit.items() if not v[0])})"))
    return feasible


def solid(env):
    log(f'\n== 2. shipped plates: per-object {SOLID}, sliced, G-code checked')
    n, stls, orient = kit()
    out = os.path.join(VD, 'exports', 'plates')
    jobs = [('PETG', sorted(stls), glob.glob(os.path.join(out, f'{printlist.parts.fname(sc.ASSY)}_plate1-petg_{sc.REV}.3mf'))),
            ('PLA', PLA_PNS, glob.glob(os.path.join(out, f'{printlist.parts.fname(sc.ASSY)}_pla_plate1-pla_{sc.REV}.3mf')))]
    _, _, stage = env
    res_all = []
    for mat, pns, path in jobs:
        if len(path) != 1:
            raise SystemExit(f'run tools/plates.py first ({mat} plate): found {path}')
        path = path[0]
        packed = plates.pack(items_for(pns, n, orient, stls), plates.AREA)
        if len(packed) != 1:
            raise SystemExit(f'{mat}: expected one plate, got {len(packed)}')
        parts = packed[0]
        core = os.path.join(stage, f'v4_{mat.lower()}_solid.3mf')
        plates.write_3mf(core, parts)
        add_config(core, [(nm, SOLID) for nm, _ in parts])
        rc, res, pl, code, text = slice_gcode(env, core, [mat])
        if rc != 0 or res.get('return_code') != 0:
            raise SystemExit(f'{mat}: Bambu refused the slice: {res.get("error_string")}')
        fe = features(code)
        mins, grams = pl.get('total_predication', 0) / 60, sum(f.get('total_used_g', 0) for f in pl.get('filaments', []))
        warn = (pl.get('warning_message') or '').strip()
        n0 = len(plates.WARNINGS)
        g2, m2 = plates.bambu_project(env, core, path, mat)
        s = zipfile.ZipFile(path).read('Metadata/model_settings.config').decode()
        kept = sum(s.count(f'key="{k}" value="{v}"') == len(parts) for k, v in SOLID.items()) and len(parts)
        os.remove(core)
        npts, per, stray = classify(code, parts, stls)
        in_beam = sum(v[0] for v in per.values())
        rel = os.path.relpath(path, ROOT)
        log(f"  {rel}: {len(parts)} parts ({', '.join(sorted({nm.split('_X1')[0] for nm, _ in parts}))}), "
            f"{plates.PRINTER['filaments'][mat]}, {plates.PRINTER['process']}, {plates.PRINTER['bed_type']}")
        log(f"    slice: ~{grams:.1f} g, ~{mins:.0f} min; warning_message '{warn}'; project slice ~{g2:.1f} g ~{m2:.0f} min, "
            f"new Bambu warnings {plates.WARNINGS[n0:]}")
        log(f"    per-object {SOLID} kept in the project for {kept}/{len(parts)} objects")
        log(f"    G-code features (blocks): {dict(sorted(fe.items()))}")
        log(f"    'Sparse infill' extrusions mapped back into each part's model frame: {npts} moves, "
            f"{in_beam} inside a loaded strip / stub / prong section (root + 0.3 to hook - {HOOK_ZONE}; prong tip - 1), {stray} outside every part; per part (in beam, elsewhere = "
            f"blocks / base): {per}")
        log(f"    -> the loaded bending sections are walls + skins only (no sparse infill): {'YES' if in_beam == 0 and stray == 0 else 'NO'}")
        res_all.append(dict(mat=mat, path=rel, grams=grams, mins=mins, warn=warn, sparse=in_beam + stray, kept=kept, n=len(parts),
                            ok=not warn and in_beam == 0 and stray == 0 and kept == len(parts) and mins < 120))
    return res_all


def main():
    env = plates.bambu_env()
    if env is None:
        raise SystemExit('Bambu Studio not found')
    log(f'# {sc.VDIR} plates, written by fit_coupons/tools/mixed_plate_strength.py')
    log(f"# printer {plates.PRINTER['machine']}, process {plates.PRINTER['process']}, bed {plates.PRINTER['bed_type']}, "
        f"printable {plates.PRINTER['printable']}")
    feasible = probe(env)
    rs = solid(env)
    log('\n== decision')
    if feasible:
        log('  the mixed plate is feasible: see plan step 5c (not taken automatically by this script)')
    else:
        log('  two plates (plan step 5d): ' + '; '.join(f"{r['mat']} {r['path'].split('/')[-1]} ~{r['grams']:.0f} g ~{r['mins']:.0f} min "
                                                         f"{'OK' if r['ok'] else 'NOT OK'}" for r in rs))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, 'w', encoding='utf-8') as f:
        f.write('\n'.join(LINES) + '\n')
    return 0 if all(r['ok'] for r in rs) else 1


if __name__ == '__main__':
    sys.exit(main())
