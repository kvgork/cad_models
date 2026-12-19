"""Put the per-object slicer settings into the v2 pad test TPU plate (run after tools/plates.py): P2a (lattice A) gets
the gyroid lattice settings, every other insert 100 % infill (solid, as modelled; gen_finray_pads.slicer_keys).

P2a is a solid block in CAD: its lattice is the slicer's sparse infill (padsv5 LAT_A: gyroid 15-20 %, 2 walls, open
contact face). tools/plates.py cannot carry per-object settings, and Bambu Studio's CLI cannot slice the X2D project it
exports ("No valid nozzle found"), so this script rebuilds the TPU plate the way tools/plates.py does (same parts, same
packing), adds a Metadata/model_settings.config with gen_finray_pads.LATTICE_A_SLICER for the P2a object to the plain
3MF (and 100 % infill for the other inserts), and lets plates.bambu_project slice it (the check) and write the project. The keys survive into the project
(checked here) and the slice uses them (the gram count changes; printed against the plain plate).

    python3 fit_coupons/tools/plate_settings_finray.py      # from the repo root (Bambu Studio installed)
"""
import glob
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_finray_pads as g  # noqa: E402

sys.path.insert(0, os.path.join(g.ROOT, 'tools'))
import plates  # noqa: E402
import printlist  # noqa: E402

PN = next(v['pn'] for v in g.DESIGNS if v['id'] == 'P2a')
MAT = 'TPU 90A'


def tpu_parts():
    """The TPU plate's parts exactly as tools/plates.py packs them (sorted PNs, print_orient, print-list quantities)."""
    folder = g.VDIR
    exports = os.path.join(g.ROOT, folder, 'exports')
    _, n = printlist.assembly_counts(os.path.join(g.ROOT, folder, 'cad'))
    stls = {printlist.STL_RE.match(os.path.basename(p)).group(1): p for p in sorted(glob.glob(os.path.join(exports, '*.stl')))}
    reg = printlist.parts.register()
    orient = plates.orient_overrides(folder)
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
    out = glob.glob(os.path.join(g.ROOT, g.VDIR, 'exports', 'plates', '*-tpu-90a_*.3mf'))
    if len(out) != 1:
        raise SystemExit(f'run tools/plates.py first: TPU plates found {out}')
    out = out[0]
    parts = tpu_parts()
    by_pn = {g.parts.fname(v['pn']): v for v in g.DESIGNS}
    want = {i: g.slicer_keys(by_pn[nm.split('_X')[0]]) for i, (nm, _) in enumerate(parts, 1)}
    if PN not in [v['pn'] for v in by_pn.values() if any(nm.startswith(g.parts.fname(v['pn'])) for nm, _ in parts)]:
        raise SystemExit(f'{PN} is not on the TPU plate')
    stage = env[2]
    plain = os.path.join(stage, 'p2a_plain.3mf')
    plates.write_3mf(plain, parts)
    g0, m0 = plates.bambu_project(env, plain, os.path.join(stage, 'p2a_ref.3mf'), MAT)
    core = os.path.join(stage, 'p2a_core.3mf')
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
    for o in (plain, core, os.path.join(stage, 'p2a_ref.3mf')):
        os.remove(o)
    print(f'{os.path.relpath(out, g.ROOT)}: {len(parts)} parts; per-object settings in the project: P2a {PN} '
          f'{g.LATTICE_A_SLICER}, the other {len(parts) - 1} {g.SOLID_SLICER}; sliced ~{g1:.1f} g, ~{m1:.0f} min '
          f'(plate defaults ~{g0:.1f} g, ~{m0:.0f} min)')
    for w in plates.WARNINGS[n0:]:
        print('BAMBU WARNING', w)
    return 0


if __name__ == '__main__':
    sys.exit(main())
