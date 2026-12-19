"""Per-object brim for the loose D2 drum leaves on the fit_coupons/v3b_drum-flex plates (run after tools/plates.py,
which cannot carry per-object settings).

The leaves GRIP-0291 / 0292 / 0293 print standing (bending in their layers): free-standing curved walls 14.9 tall and
0.6-1.0 thick on a 16.5 x 13.6 footprint. tools/plates.py gives brim room only when height > 2 x the smaller footprint
side, so they got neither room nor a brim. This script repacks each plate exactly as tools/plates.py does, but with
LEAF_ROOM extra around every leaf (so a BRIM_W brim clears the neighbours by >= GAP), writes
Metadata/model_settings.config with a per-object brim on the leaves only, lets plates.bambu_project slice it (the
check) and write the project, checks the keys in the written project, redraws the plate PNG, and logs grams, minutes
and slicer warnings to <version>/docs/plates_slice.log.

Same method as fit_coupons/tools/plate_settings_finray.py and articulated_finger/tools/plate_settings_v5e.py.

    python3 tools/plates.py fit_coupons/v3b_drum-flex
    python3 tools/plates.py fit_coupons/v3b_drum-flex --only <all PNs> --tag pla --material PLA
    python3 fit_coupons/tools/plate_settings_drum.py
"""
import datetime
import glob
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import drumflex as df  # noqa: E402
import gen_drum_flex as gen  # noqa: E402

ROOT = df.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates  # noqa: E402
import printlist  # noqa: E402

LEAVES = (df.PN['D2_leaf06'], df.PN['D2_leaf08'], df.PN['D2_leaf10'])
BRIM_W = 3.0                     # mm brim round a leaf (outer + inner: the spiral's inside gets one too)
LEAF_ROOM = BRIM_W + 1.0         # extra room per side on the plate: neighbours' brims / parts stay >= GAP + 1 clear
BRIM = {'brim_type': 'outer_and_inner', 'brim_width': f'{BRIM_W:g}', 'brim_object_gap': '0'}
PLATES = [('', None), ('pla', 'PLA')]          # (tag, material override) as made by tools/plates.py (README "Print plates")
LOG = os.path.join(ROOT, gen.VDIR, 'docs', 'plates_slice.log')


def pack(items, area, room):
    """tools/plates.pack with `room` extra round the items named in `room` (dict name -> mm). Everything else as there."""
    x0, y0, x1, y1 = area
    usable_w, usable_h = x1 - x0 - 2 * plates.MARGIN, y1 - y0 - 2 * plates.MARGIN
    items = sorted(items, key=lambda it: (-it[1][..., 1].max() - 2 * room.get(it[0], 0),
                                          -it[1][..., 0].max() - 2 * room.get(it[0], 0)))
    out = []
    for name, tris in items:
        w, h, z = tris[..., 0].max(), tris[..., 1].max(), tris[..., 2].max()
        pad = room.get(name, plates.BRIM if z > 2 * min(w, h) else 0.0)
        if pad:
            tris = tris + [pad, pad, 0]
            w, h = w + 2 * pad, h + 2 * pad
        if w > usable_w or h > usable_h:
            raise SystemExit(f'{name}: does not fit')
        placed = False
        for plate in out:
            for shelf in plate['shelves']:
                if shelf['x'] + w <= usable_w and h <= shelf['h']:
                    plate['parts'].append((name, tris + [plates.MARGIN + shelf['x'], plates.MARGIN + shelf['y'], 0]))
                    shelf['x'] += w + plates.GAP
                    placed = True
                    break
            if not placed and plate['top'] + h <= usable_h:
                plate['shelves'].append({'y': plate['top'], 'h': h, 'x': w + plates.GAP})
                plate['parts'].append((name, tris + [plates.MARGIN, plates.MARGIN + plate['top'], 0]))
                plate['top'] += h + plates.GAP
                placed = True
            if placed:
                break
        if not placed:
            out.append({'shelves': [{'y': 0.0, 'h': h, 'x': w + plates.GAP}], 'top': h + plates.GAP,
                        'parts': [(name, tris + [plates.MARGIN, plates.MARGIN, 0])]})
    res = []
    for plate in out:
        allp = plates.np.concatenate([t.reshape(-1, 3) for _, t in plate['parts']])
        lo, hi = allp.min(0), allp.max(0)
        shift = [x0 + (x1 - x0 - (hi[0] - lo[0])) / 2 - lo[0], y0 + (y1 - y0 - (hi[1] - lo[1])) / 2 - lo[1], 0]
        res.append([(n, t + shift) for n, t in plate['parts']])
    return res


def parts_for(mat_over):
    folder = gen.VDIR
    exports = os.path.join(ROOT, folder, 'exports')
    _, n = printlist.assembly_counts(os.path.join(ROOT, folder, 'cad'))
    stls = {printlist.STL_RE.match(os.path.basename(p)).group(1): p for p in sorted(glob.glob(os.path.join(exports, '*.stl')))}
    reg = printlist.parts.register()
    orient = plates.orient_overrides(folder)
    mats, items, room = set(), [], {}
    for pn in sorted(stls):
        mats.add(mat_over or plates.plate_material(reg[pn]['Material / process']))
        for k in range(n[pn]):
            nm = f'{os.path.basename(stls[pn])[:-4]}#{k + 1}'
            items.append((nm, plates.lay_flat(plates.read_stl(stls[pn]), orient.get(pn))))
            if pn in LEAVES:
                room[nm] = LEAF_ROOM
    assert len(mats) == 1, mats
    packed = pack(items, plates.AREA, room)
    assert len(packed) == 1, f'expected one plate, got {len(packed)}'
    return packed[0], mats.pop(), room


def min_gap_leaf(parts, room):
    """Smallest footprint-box gap from a leaf to any other part (mm), drawn on the plate."""
    box = {nm: (t[..., 0].min(), t[..., 1].min(), t[..., 0].max(), t[..., 1].max()) for nm, t in parts}
    g = 1e9
    for a in room:
        ax0, ay0, ax1, ay1 = box[a]
        for b, (bx0, by0, bx1, by1) in box.items():
            if b == a:
                continue
            dx = max(bx0 - ax1, ax0 - bx1, 0)
            dy = max(by0 - ay1, ay0 - by1, 0)
            g = min(g, (dx * dx + dy * dy) ** 0.5 if dx and dy else max(dx, dy))
    return g


def main():
    env = plates.bambu_env()
    if env is None:
        raise SystemExit('Bambu Studio not found')
    out_dir = os.path.join(ROOT, gen.VDIR, 'exports', 'plates')
    lines = [f'# {datetime.datetime.now().isoformat(timespec="seconds")} fit_coupons/tools/plate_settings_drum.py '
             f'(Bambu Studio CLI slice of each project = the check)']
    for tag, mat_over in PLATES:
        parts, mat, room = parts_for(mat_over)
        slug = re.sub(r'[^a-z0-9]+', '-', mat.lower()).strip('-')
        stem = gen.parts.fname(gen.ASSY) + (f'_{tag}' if tag else '')
        out = os.path.join(out_dir, f'{stem}_plate1-{slug}_X1.3mf')
        if not os.path.exists(out):
            raise SystemExit(f'run tools/plates.py first: {out} missing')
        ids = [i for i, (nm, _) in enumerate(parts, 1) if nm in room]
        assert len(ids) == 6, ids
        core = os.path.join(env[2], 'drum_core.3mf')
        plates.write_3mf(core, parts)
        cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
        for i in ids:
            cfg += f'  <object id="{i}">\n    <metadata key="name" value="{parts[i - 1][0]}"/>\n'
            cfg += ''.join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in BRIM.items()) + '  </object>\n'
        cfg += '</config>\n'
        with zipfile.ZipFile(core, 'a', zipfile.ZIP_DEFLATED) as z:
            info = zipfile.ZipInfo('Metadata/model_settings.config', date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, cfg)
        n0 = len(plates.WARNINGS)
        g1, m1 = plates.bambu_project(env, core, out, mat)
        os.remove(core)
        s = zipfile.ZipFile(out).read('Metadata/model_settings.config').decode()
        for i in ids:
            nm = parts[i - 1][0]
            j = s.index(f'value="{nm}"')
            obj = s[s.rindex('<object id=', 0, j):s.index('</object>', j)]
            missing = [k for k, v in BRIM.items() if f'key="{k}" value="{v}"' not in obj]
            if missing:
                raise SystemExit(f'{out}: per-object keys missing for {nm}: {missing}')
        plates.preview(out[:-4] + '.png', parts, max(plates.AREA[2], plates.AREA[3]), f'{stem} plate 1 ({mat}): {len(parts)} parts, brim on the 6 leaves',
                       plates.AREA)
        warn = plates.WARNINGS[n0:]
        gap = min_gap_leaf(parts, room)
        line = (f'{os.path.relpath(out, ROOT)}: {len(parts)} parts, {mat}; brim {BRIM} on {len(ids)} leaves '
                f'(keys checked in the project); leaf footprint box to nearest part {gap:.1f} mm (brim {BRIM_W:g}); '
                f'sliced ~{g1:.0f} g, ~{m1:.0f} min; slicer warnings: {len(warn)}')
        print(line)
        lines.append(line)
        for w in warn:
            print('BAMBU WARNING', w)
            lines.append(f'BAMBU WARNING {w}')
    with open(LOG, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print(os.path.relpath(LOG, ROOT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
