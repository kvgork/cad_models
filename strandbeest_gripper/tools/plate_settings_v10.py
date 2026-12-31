"""Put the per-object slicer settings into the v10 TPU pad plate (run after tools/plates.py; post_plates.sh does):
the lattice pads GRIP-0344 get padsv10.LATTICE_SLICER (gyroid 15 %, 2 walls, no bottom shell, 5 top layers: as coupon
GRIP-0251), the ribs and dimples pads padsv10.SOLID_SLICER (100 %, solid as modelled: the plate default 15 % grid would
hollow a 2.3 mm slab and change what is compared).

tools/plates.py cannot carry per-object settings and Bambu Studio's CLI cannot re-slice the X2D project it exports
("No valid nozzle found"), so this rebuilds the TPU plate the way tools/plates.py does (same parts, same packing),
writes Metadata/model_settings.config into the plain 3MF, lets plates.bambu_project slice it (the check) and write the
project, then checks the keys in the project (as fit_coupons/tools/plate_settings_finray.py). Prints grams / minutes /
warnings; appends them to <folder>/docs/plates_slice.log.

    python3 strandbeest_gripper/tools/plate_settings_v10.py      # from the repo root (Bambu Studio installed)
"""
import glob
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import padsv10 as P  # noqa: E402
import plates  # noqa: E402
import printlist  # noqa: E402

VDIR = 'strandbeest_gripper/concepts/v10_tpu-pads'
MAT = 'TPU 90A'
LATTICE_PN = 'GRIP-0344'


def tpu_parts():
    exports = os.path.join(ROOT, VDIR, 'exports')
    _, n = printlist.assembly_counts(os.path.join(ROOT, VDIR, 'cad'))
    stls = {printlist.STL_RE.match(os.path.basename(p)).group(1): p for p in sorted(glob.glob(os.path.join(exports, '*.stl')))}
    reg = printlist.parts.register()
    orient = plates.orient_overrides(VDIR)
    items = []
    for pn in sorted(stls):
        if plates.plate_material(reg[pn]['Material / process']) != MAT:
            continue
        flat = plates.lay_flat(plates.read_stl(stls[pn]), orient.get(pn))
        items += [(f'{os.path.basename(stls[pn])[:-4]}#{k + 1}', flat) for k in range(n[pn])]
    packed = plates.pack(items, plates.AREA)
    if len(packed) != 1:
        raise SystemExit(f'expected one TPU plate, got {len(packed)}')
    return packed[0]


def main():
    env = plates.bambu_env()
    if env is None:
        raise SystemExit('Bambu Studio not found')
    out = glob.glob(os.path.join(ROOT, VDIR, 'exports', 'plates', '*-tpu-90a_*.3mf'))
    if len(out) != 1:
        raise SystemExit(f'run tools/plates.py first: TPU plates found {out}')
    out = out[0]
    parts = tpu_parts()
    want = {i: (P.LATTICE_SLICER if nm.startswith(LATTICE_PN) else P.SOLID_SLICER) for i, (nm, _) in enumerate(parts, 1)}
    if not any(nm.startswith(LATTICE_PN) for nm, _ in parts):
        raise SystemExit(f'{LATTICE_PN} is not on the TPU plate')
    stage = env[2]
    plain = os.path.join(stage, 'v10_plain.3mf')
    plates.write_3mf(plain, parts)
    g0, m0 = plates.bambu_project(env, plain, os.path.join(stage, 'v10_ref.3mf'), MAT)
    core = os.path.join(stage, 'v10_core.3mf')
    plates.write_3mf(core, parts)
    cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
    for i, keys in want.items():
        cfg += f'  <object id="{i}">\n    <metadata key="name" value="{parts[i - 1][0]}"/>\n'
        cfg += ''.join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in keys.items()) + '  </object>\n'
    cfg += '</config>\n'
    with zipfile.ZipFile(core, 'a', zipfile.ZIP_DEFLATED) as z:
        info = zipfile.ZipInfo('Metadata/model_settings.config', date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, cfg)
    n0 = len(plates.WARNINGS)
    g1, m1 = plates.bambu_project(env, core, out, MAT)
    s = zipfile.ZipFile(out).read('Metadata/model_settings.config').decode()
    missing = []
    for i, keys in want.items():
        nm = parts[i - 1][0]
        j = s.index(f'value="{nm}"')
        obj = s[s.rindex('<object id=', 0, j):s.index('</object>', j)]
        missing += [(nm, k) for k, v in keys.items() if f'key="{k}" value="{v}"' not in obj]
    if missing:
        raise SystemExit(f'{out}: per-object keys missing in the project: {missing[:5]}')
    for o in (plain, core, os.path.join(stage, 'v10_ref.3mf')):
        if os.path.exists(o):
            os.remove(o)
    nl = sum(1 for nm, _ in parts if nm.startswith(LATTICE_PN))
    msg = (f'{os.path.relpath(out, ROOT)}: {len(parts)} pads; per-object settings in the project: {nl} lattice {LATTICE_PN} '
           f'{P.LATTICE_SLICER}, the other {len(parts) - nl} {P.SOLID_SLICER}; sliced ~{g1:.1f} g, ~{m1:.0f} min '
           f'(plate defaults ~{g0:.1f} g, ~{m0:.0f} min)')
    warn = plates.WARNINGS[n0:]
    print(msg)
    for w in warn:
        print('BAMBU WARNING', w)
    with open(os.path.join(ROOT, VDIR, 'docs', 'plates_slice.log'), 'a') as fh:
        fh.write(msg + '\n' + ''.join(f'BAMBU WARNING {w}\n' for w in warn) + ('slicer warnings: none\n' if not warn else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
