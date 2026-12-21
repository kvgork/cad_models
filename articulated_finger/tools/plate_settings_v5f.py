"""v5f plates with per-object tree support, and the "test both" plate set (run after tools/plates.py).

1. The v5f kit plates tools/plates.py made (PETG, and `--tag test --material PLA`), rebuilt exactly as it packs them,
   with tree support from the build plate on GRIP-0305 only: the upper knuckle horn prints on its arm front like v5d's
   GRIP-0277 and stands on its K1 stud boss (2.2 proud), so its arm floats 2.2 above the bed (Bambu's floating
   cantilever warning without support). Same method as plate_settings_v5d.py.
2. "Test both" (user 2026-12-20: "a plate in bambulab that has the finger design with the ordered parts, both for a
   manual control and a base that can use the SCS0009 servos so I can test both"; decisions: one finger, two bases;
   PLA bodies + PETG pins): ONE finger + the v5f servo base + the v5d manual base, all PLA (v5d / v5f have no printed
   pins: every pin is a steel dowel, so there is no PETG plate), plus 1 spare journal cap GRIP-0204 (the cap is pulled
   off at every base swap). The manual base parts are v5d's export files (read only) in v5d's print orientation;
   tree support on GRIP-0305 and GRIP-0277 (both stand on their K1 boss). Written as
   <v5f>/exports/plates/GRIP-9036_assy-finger-metal-servo_test-both_plate<k>-pla_X1.3mf (+ PNG), sliced as the check.

    python3 articulated_finger/tools/plate_settings_v5f.py      # from the repo root (Bambu Studio installed)
"""
import glob
import json
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5f as gf  # noqa: E402

sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import plates  # noqa: E402
import printlist  # noqa: E402

ASSY = 'GRIP-9036'
SUPPORT = {'enable_support': '1', 'support_type': 'tree(auto)', 'support_on_build_plate_only': '1'}
SUPPORTED = ('GRIP-0305', 'GRIP-0277')         # stand on their K1 boss, arm 2.2 above the bed
PLATES = [('', None), ('test', 'PLA')]          # (tag, material override) as made by tools/plates.py
V5D = 'articulated_finger/v5d_metal-hardware'
MANUAL = ['GRIP-0220', 'GRIP-0276', 'GRIP-0277', 'GRIP-0278', 'GRIP-0224', 'GRIP-0236']   # v5d manual base (frame, hand shafts, levers)
SPARE = {'GRIP-0204': 1}                        # assumption (not a user decision): one spare cap for the swaps
BOTH_TAG, BOTH_MAT = 'test-both', 'PLA'
LOG = os.path.join(f.ROOT, '.agent-state', 'v5f', 'plates.log')    # work log (not in the repo): numbers go in the README


def kit_items(folder, mat_over, only=None, extra=None):
    """[(name, tris)] of a folder's kit as tools/plates.py lays it out (print-list quantities, print_orient)."""
    exports = os.path.join(f.ROOT, folder, 'exports')
    _, n = printlist.assembly_counts(os.path.join(f.ROOT, folder, 'cad'))
    stls = {printlist.STL_RE.match(os.path.basename(p)).group(1): p for p in sorted(glob.glob(os.path.join(exports, '*.stl')))}
    reg = printlist.parts.register()
    orient = plates.orient_overrides(folder)
    mats, items = set(), []
    for pn in sorted(stls):
        if only is not None and pn not in only:
            continue
        mats.add(mat_over or plates.plate_material(reg[pn]['Material / process']))
        q = n[pn] + (extra or {}).get(pn, 0)
        items += [(f'{os.path.basename(stls[pn])[:-4]}#{k + 1}', plates.lay_flat(plates.read_stl(stls[pn]), orient.get(pn)))
                  for k in range(q)]
    return items, mats


def project(env, parts, out, mat, label):
    """Write parts as a Bambu project with tree support on SUPPORTED, slice it; returns (grams, minutes, warnings)."""
    ids = [i for i, (nm, _) in enumerate(parts, 1) if nm.split('_')[0] in SUPPORTED]
    core = os.path.join(env[2], 'v5f_core.3mf')
    plates.write_3mf(core, parts)
    cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
    for i in ids:
        cfg += f'  <object id="{i}">\n    <metadata key="name" value="{parts[i - 1][0]}"/>\n'
        cfg += ''.join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in SUPPORT.items()) + '  </object>\n'
    cfg += '</config>\n'
    with zipfile.ZipFile(core, 'a', zipfile.ZIP_DEFLATED) as z:
        info = zipfile.ZipInfo('Metadata/model_settings.config', date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, cfg)
    n0 = len(plates.WARNINGS)
    g, m = plates.bambu_project(env, core, out, mat)
    os.remove(core)
    s = zipfile.ZipFile(out).read('Metadata/model_settings.config').decode()
    for i in ids:
        nm = parts[i - 1][0]
        j = s.index(f'value="{nm}"')
        obj = s[s.rindex('<object id=', 0, j):s.index('</object>', j)]
        missing = [k for k, v in SUPPORT.items() if f'key="{k}" value="{v}"' not in obj]
        if missing:
            raise SystemExit(f'{out}: per-object keys missing for {nm}: {missing}')
    warn = plates.WARNINGS[n0:]
    sup = [parts[i - 1][0] for i in ids]
    line = (f'{os.path.relpath(out, f.ROOT)}: {len(parts)} parts, {mat}; tree support on {sup} only; '
            f'sliced ~{g:.0f} g, ~{m:.0f} min; slicer warnings: {len(warn)} {warn}')
    print(line, flush=True)
    return line, warn


def main():
    env = plates.bambu_env()
    if env is None:
        raise SystemExit('Bambu Studio not found')
    out_dir = os.path.join(f.ROOT, gf.VDIR, 'exports', 'plates')
    lines, warns = [], []
    for tag, mat_over in PLATES:
        items, mats = kit_items(gf.VDIR, mat_over)
        assert len(mats) == 1, mats
        mat = mats.pop()
        packed = plates.pack(items, plates.AREA)
        assert len(packed) == 1, f'expected one plate, got {len(packed)}'
        slug = re.sub(r'[^a-z0-9]+', '-', mat.lower()).strip('-')
        stem = f.parts.fname(ASSY) + (f'_{tag}' if tag else '')
        out = os.path.join(out_dir, f'{stem}_plate1-{slug}_X1.3mf')
        if not os.path.exists(out):
            raise SystemExit(f'run tools/plates.py first: {out} missing')
        ln, w = project(env, packed[0], out, mat, tag)
        lines.append(ln)
        warns += w
    # test both: the v5f kit (finger + servo base) + the v5d manual base + a spare cap, PLA
    items, _ = kit_items(gf.VDIR, BOTH_MAT, extra=SPARE)
    m_items, _ = kit_items(V5D, BOTH_MAT, only=set(MANUAL))
    items += m_items
    stem = f'{f.parts.fname(ASSY)}_{BOTH_TAG}'
    for old in glob.glob(os.path.join(out_dir, f'{stem}_plate*')):
        os.remove(old)
    packed = plates.pack(items, plates.AREA)
    slug = BOTH_MAT.lower()
    for k, parts in enumerate(packed, 1):
        out = os.path.join(out_dir, f'{stem}_plate{k}-{slug}_X1.3mf')
        ln, w = project(env, parts, out, BOTH_MAT, BOTH_TAG)
        plates.preview(out[:-4] + '.png', parts, max(plates.AREA[2], plates.AREA[3]),
                       f'{stem} plate {k} ({BOTH_MAT}, {k}/{len(packed)}): {len(parts)} parts', plates.AREA)
        lines.append(ln + ' | parts: ' + ', '.join(sorted(n.split('#')[0].rsplit('_', 1)[0] + ('#' + n.split('#')[1]) for n, _ in parts)))
        warns += w
    with open(LOG, 'w') as fh:
        fh.write('\n'.join(lines) + f'\nslicer warnings total: {len(warns)}\n')
    print(f'slicer warnings total: {len(warns)}')
    return 1 if warns else 0


if __name__ == '__main__':
    sys.exit(main())
