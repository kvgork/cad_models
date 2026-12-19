"""v5e copy of plate_settings_v5d.py (GRIP-0277 is the same part on the v5e plates). Per-object tree support for GRIP-0277 on the v5e plates (run after tools/plates.py, which cannot carry per-object
settings).

GRIP-0277 (upper knuckle hand shaft) prints standing on its arm's front face like every hand shaft (drum and square
up: the drum prints round without support). Its K1 ball-stud boss stands 2.2 proud of that face (gen_v5m K1_OUT: the
K1 ball has to sit 2.2 further toward the palm), so the part stands on the boss and the arm floats 2.2 above the bed:
Bambu Studio's "floating cantilever" warning. Only this object gets tree support from the build plate (2.2 high, under
the arm); every other part keeps the plate defaults (no support). Same method as
fit_coupons/tools/plate_settings_finray.py: rebuild each v5e plate exactly as tools/plates.py packs it, add
Metadata/model_settings.config, let plates.bambu_project slice it (the check) and write the project; the keys are
checked in the written project.

    python3 articulated_finger/tools/plate_settings_v5e.py      # from the repo root (Bambu Studio installed)
"""
import glob
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5d as gd  # noqa: E402
import gen_v5e as ge  # noqa: E402

sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import plates  # noqa: E402
import printlist  # noqa: E402

PN = gd.PN_D['drive_k1']
ASSY = ge.ASSY
SUPPORT = {'enable_support': '1', 'support_type': 'tree(auto)', 'support_on_build_plate_only': '1'}
PLATES = [('', None), ('test', 'PLA')]          # (tag, material override) as made by tools/plates.py (README "Print plates")


def parts_for(mat_over):
    """The plate's parts exactly as tools/plates.py packs them (sorted PNs, print_orient, print-list quantities)."""
    folder = ge.VDIR
    exports = os.path.join(f.ROOT, folder, 'exports')
    _, n = printlist.assembly_counts(os.path.join(f.ROOT, folder, 'cad'))
    stls = {printlist.STL_RE.match(os.path.basename(p)).group(1): p for p in sorted(glob.glob(os.path.join(exports, '*.stl')))}
    reg = printlist.parts.register()
    orient = plates.orient_overrides(folder)
    mats, items = set(), []
    for pn in sorted(stls):
        mat = plates.plate_material(reg[pn]['Material / process'])
        mats.add(mat_over or mat)
        items += [(f'{os.path.basename(stls[pn])[:-4]}#{k + 1}', plates.lay_flat(plates.read_stl(stls[pn]), orient.get(pn)))
                  for k in range(n[pn])]
    assert len(mats) == 1, mats
    packed = plates.pack(items, plates.AREA)
    assert len(packed) == 1, f'expected one plate, got {len(packed)}'
    return packed[0], mats.pop()


def main():
    env = plates.bambu_env()
    if env is None:
        raise SystemExit('Bambu Studio not found')
    out_dir = os.path.join(f.ROOT, ge.VDIR, 'exports', 'plates')
    for tag, mat_over in PLATES:
        parts, mat = parts_for(mat_over)
        slug = re.sub(r'[^a-z0-9]+', '-', mat.lower()).strip('-')
        stem = f.parts.fname(ASSY) + (f'_{tag}' if tag else '')
        out = os.path.join(out_dir, f'{stem}_plate1-{slug}_X1.3mf')
        if not os.path.exists(out):
            raise SystemExit(f'run tools/plates.py first: {out} missing')
        ids = [i for i, (nm, _) in enumerate(parts, 1) if nm.startswith(PN + '_')]
        assert len(ids) == 1, ids
        core = os.path.join(env[2], 'v5e_core.3mf')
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
        g1, m1 = plates.bambu_project(env, core, out, mat)
        os.remove(core)
        s = zipfile.ZipFile(out).read('Metadata/model_settings.config').decode()
        nm = parts[ids[0] - 1][0]
        j = s.index(f'value="{nm}"')
        obj = s[s.rindex('<object id=', 0, j):s.index('</object>', j)]
        missing = [k for k, v in SUPPORT.items() if f'key="{k}" value="{v}"' not in obj]
        if missing:
            raise SystemExit(f'{out}: per-object keys missing in the project: {missing}')
        warn = plates.WARNINGS[n0:]
        print(f'{os.path.relpath(out, f.ROOT)}: {len(parts)} parts, {mat}; tree support on {nm} only ({SUPPORT}); '
              f'sliced ~{g1:.0f} g, ~{m1:.0f} min; slicer warnings: {len(warn)}')
        for w in warn:
            print('BAMBU WARNING', w)
    return 0


if __name__ == '__main__':
    sys.exit(main())
