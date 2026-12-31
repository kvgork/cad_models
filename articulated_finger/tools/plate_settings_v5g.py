"""Per-object slicer settings for the v5g plates (run after tools/plates.py, which cannot carry per-object settings).

TPU pad plate: the lattice pads GRIP-0330 / 0331 / 0332 are solid blocks in CAD: their lattice is the slicer's sparse
infill, as on the tested coupon GRIP-0251 (P2A, fit_coupons/v2_finray-pad-tests). The proximal and middle lattice pads
print grip face down (print_orient.json) and get the coupon's own keys (gen_finray_pads.LATTICE_A_SLICER, read from there,
not copied): gyroid 15 %, 2 walls, no bottom shell (the open gyroid is the grip face, as on the coupon), 5 top layers (1.0
skin under the tongues). The distal tip wrap cannot lie grip face down (curved): it stands on its -Y end face like the
pillows, so its grip face is the 2 walls; both end faces stay open (top / bottom shells 0) like the coupon's grip face
(DISTAL_LATTICE, my assumption, NEEDS PRINT TEST). Every pillow pad prints solid as modelled (100 % infill, as the coupons:
gen_finray_pads.SOLID_SLICER): the plate default (15 % grid) would hollow the tongues, ribs and crowns.

PLA plates (the default PLA plate of the new parts and the "finger" plate of all 9 rigid parts): the slim proximal
GRIP-0326 prints on its back (+X) and its x +6 back face starts 2 mm above the R 8 PIP humps and the MCP heels: only this
object gets tree support from the build plate (as v5d's GRIP-0277, plate_settings_v5d.py); every other part none.

Method as fit_coupons/tools/plate_settings_finray.py: rebuild each plate exactly as tools/plates.py packs it, add
Metadata/model_settings.config, let plates.bambu_project slice it (the check) and write the project; the keys are checked
in the written project. The TPU plate is sliced once without its keys too (grams / minutes printed against it).

    python3 articulated_finger/tools/plate_settings_v5g.py      # from the repo root (Bambu Studio installed)
"""
import glob
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402

sys.path.insert(0, os.path.join(f.ROOT, 'fit_coupons', 'tools'))
sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import gen_finray_pads as fc  # noqa: E402   (read only: the coupon's slicer keys)
import plates  # noqa: E402
import printlist  # noqa: E402

VDIR = 'articulated_finger/v5g_slim-pads'
TPU = 'TPU 90A'
LATTICE_PM = ('GRIP-0330', 'GRIP-0331')
LATTICE_D = 'GRIP-0332'
DISTAL_LATTICE = {**fc.LATTICE_A_SLICER, 'top_shell_layers': '0', 'top_shell_thickness': '0'}
SUPPORT_PN = 'GRIP-0326'
SUPPORT = {'enable_support': '1', 'support_type': 'tree(auto)', 'support_on_build_plate_only': '1'}
FINGER = ('GRIP-0204', 'GRIP-0272', 'GRIP-0273', 'GRIP-0274', 'GRIP-0275', 'GRIP-0326', 'GRIP-0327', 'GRIP-0328', 'GRIP-0329')
# (file glob, PNs on it or None = by material, material of the plate, material override) as tools/plates.py makes them
PLATES = [('GRIP-9041_assy-finger-slim-pads_plate*-tpu-90a_X1.3mf', None, TPU, None),
          ('GRIP-9041_assy-finger-slim-pads_plate*-pla_X1.3mf', None, 'PLA', None),
          ('GRIP-9041_assy-finger-slim-pads_finger_plate1-pla_X1.3mf', FINGER, 'PLA', 'PLA')]


def keys_of(pn):
    if pn in LATTICE_PM:
        return dict(fc.LATTICE_A_SLICER)
    if pn == LATTICE_D:
        return dict(DISTAL_LATTICE)
    if pn == SUPPORT_PN:
        return dict(SUPPORT)
    reg = printlist.parts.register()
    return dict(fc.SOLID_SLICER) if plates.plate_material(reg[pn]['Material / process']) == TPU else {}


def plate_parts(only, mat, over):
    """The plate's parts exactly as tools/plates.py packs them (sorted PNs, print_orient, print-list quantities)."""
    exports = os.path.join(f.ROOT, VDIR, 'exports')
    _, n = printlist.assembly_counts(os.path.join(f.ROOT, VDIR, 'cad'))
    stls = {printlist.STL_RE.match(os.path.basename(p)).group(1): p for p in sorted(glob.glob(os.path.join(exports, '*.stl')))}
    reg = printlist.parts.register()
    orient = plates.orient_overrides(VDIR)
    items = []
    for pn in sorted(stls):
        if only is not None and pn not in only:
            continue
        if only is None and plates.plate_material(reg[pn]['Material / process']) != mat:
            continue
        flat = plates.lay_flat(plates.read_stl(stls[pn]), orient.get(pn))
        items += [(f'{os.path.basename(stls[pn])[:-4]}#{k + 1}', flat) for k in range(n[pn])]
    packed = plates.pack(items, plates.AREA)
    if len(packed) != 1:
        raise SystemExit(f'expected one plate, got {len(packed)}')
    return packed[0]


def apply(env, out, parts, mat, ref=False):
    want = {i: keys_of(nm.split('_')[0]) for i, (nm, _) in enumerate(parts, 1)}
    want = {i: k for i, k in want.items() if k}
    stage = env[2]
    g0 = m0 = None
    if ref:
        plain = os.path.join(stage, 'v5g_plain.3mf')
        plates.write_3mf(plain, parts)
        g0, m0 = plates.bambu_project(env, plain, os.path.join(stage, 'v5g_ref.3mf'), mat)
        for o in (plain, os.path.join(stage, 'v5g_ref.3mf')):
            os.remove(o)
    core = os.path.join(stage, 'v5g_core.3mf')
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
    g1, m1 = plates.bambu_project(env, core, out, mat)
    os.remove(core)
    s = zipfile.ZipFile(out).read('Metadata/model_settings.config').decode()
    missing = []
    for i, keys in want.items():
        nm = parts[i - 1][0]
        j = s.index(f'value="{nm}"')
        obj = s[s.rindex('<object id=', 0, j):s.index('</object>', j)]
        missing += [(nm, k) for k, v in keys.items() if f'key="{k}" value="{v}"' not in obj]
    if missing:
        raise SystemExit(f'{out}: per-object keys missing in the project: {missing[:5]}')
    what = {}
    for i, k in want.items():
        what.setdefault(str(k), []).append(parts[i - 1][0].split('_')[0])
    print(f'{os.path.relpath(out, f.ROOT)}: {len(parts)} parts, {mat}; per-object settings in the project: '
          + '; '.join(f'{sorted(set(v))} {k}' for k, v in what.items())
          + f'; sliced ~{g1:.1f} g, ~{m1:.0f} min' + (f' (plate defaults ~{g0:.1f} g, ~{m0:.0f} min)' if ref else '')
          + f'; slicer warnings: {len(plates.WARNINGS) - n0}')
    for w in plates.WARNINGS[n0:]:
        print('BAMBU WARNING', w)
    return len(plates.WARNINGS) - n0


def main():
    env = plates.bambu_env()
    if env is None:
        raise SystemExit('Bambu Studio not found')
    nw = 0
    for pat, only, mat, over in PLATES:
        out = [o for o in glob.glob(os.path.join(f.ROOT, VDIR, 'exports', 'plates', pat)) if only is not None or '_finger_' not in o]
        if len(out) != 1:
            raise SystemExit(f'run tools/plates.py (and post_plates.sh) first: {pat} found {out}')
        parts = plate_parts(only, mat, over)
        if mat == TPU and len(parts) != 12:
            raise SystemExit(f'expected the 12 pads on the TPU plate, got {len(parts)}')
        nw += apply(env, out[0], parts, mat, ref=(mat == TPU))
    return 1 if nw else 0


if __name__ == '__main__':
    sys.exit(main())
