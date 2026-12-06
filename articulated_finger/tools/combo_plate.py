"""One test plate with both printable fingers (v1 and v2), each kit as its own block, BETWEEN mm apart.

    python3 articulated_finger/tools/combo_plate.py

Each version's parts are packed as in tools/plates.py (same quantities, orientation and spacing), then the two
blocks go side by side (or one above the other if that is the only way they fit), centred on the printable area.
Writes articulated_finger/exports/plates/articulated_finger_v1-v2_plate1-petg_<REV>.3mf (+ .png), sliced as a check.
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates as P  # noqa: E402
import printlist  # noqa: E402

VERSIONS = ['articulated_finger/v1_raptor-cord', 'articulated_finger/v2_rod-fourbar']
BETWEEN = 20.0                     # mm of empty bed between the two fingers' parts
REV = 'X1'
OUT = os.path.join(ROOT, 'articulated_finger', 'exports', 'plates', f'articulated_finger_v1-v2_plate1-petg_{REV}.3mf')


def kit(folder):
    """All printed parts of one version, laid flat, packed as one block with its min corner at the origin."""
    exports = os.path.join(ROOT, folder, 'exports')
    src, n = printlist.assembly_counts(os.path.join(ROOT, folder, 'cad'))
    stls = {printlist.STL_RE.match(os.path.basename(p)).group(1): p for p in sorted(glob.glob(os.path.join(exports, '*.stl')))}
    reg = printlist.parts.register()
    orient = P.orient_overrides(folder)
    items = []
    for pn in sorted(stls):
        mat = P.plate_material(reg.get(pn, {}).get('Material / process', '?'))
        if mat != 'PETG':
            raise SystemExit(f'{pn}: {mat} does not go on the PETG plate')
        flat = P.lay_flat(P.read_stl(stls[pn]), orient.get(pn))
        base = os.path.basename(stls[pn])[:-4]
        items += [(f'{base}#{k + 1}', flat) for k in range(n[pn])]
    packed = P.pack(items, P.AREA)
    if len(packed) != 1:
        raise SystemExit(f'{folder}: needs {len(packed)} plates on its own')
    lo = np.concatenate([t.reshape(-1, 3) for _, t in packed[0]]).min(0) * [1, 1, 0]
    return [(nm, t - lo) for nm, t in packed[0]]


def size(parts):
    return np.concatenate([t.reshape(-1, 3) for _, t in parts]).max(0)[:2]


def main():
    a, b = kit(VERSIONS[0]), kit(VERSIONS[1])
    (wa, ha), (wb, hb) = size(a), size(b)
    x0, y0, x1, y1 = P.AREA
    uw, uh = x1 - x0 - 2 * P.MARGIN, y1 - y0 - 2 * P.MARGIN
    if wa + BETWEEN + wb <= uw and max(ha, hb) <= uh:            # side by side, each block centred in y
        b = [(n, t + [wa + BETWEEN, (max(ha, hb) - hb) / 2, 0]) for n, t in b]
        a = [(n, t + [0, (max(ha, hb) - ha) / 2, 0]) for n, t in a]
    elif ha + BETWEEN + hb <= uh and max(wa, wb) <= uw:          # one above the other
        b = [(n, t + [(max(wa, wb) - wb) / 2, ha + BETWEEN, 0]) for n, t in b]
        a = [(n, t + [(max(wa, wb) - wa) / 2, 0, 0]) for n, t in a]
    else:
        raise SystemExit(f'blocks {wa:.0f}x{ha:.0f} and {wb:.0f}x{hb:.0f} + {BETWEEN} do not fit {uw:.0f}x{uh:.0f}')
    parts = a + b
    w, h = size(parts)
    parts = [(n, t + [x0 + (x1 - x0 - w) / 2, y0 + (y1 - y0 - h) / 2, 0]) for n, t in parts]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    P.write_3mf(OUT, parts)
    note = ''
    env = P.bambu_env()
    if env:
        g, mins = P.bambu_project(env, OUT, OUT, 'PETG')
        note = f', ~{g:.0f} g, ~{mins:.0f} min'
    P.preview(OUT[:-4] + '.png', parts, max(P.AREA[2], P.AREA[3]),
              f'articulated finger v1 + v2 ({len(a)} + {len(b)} parts, {BETWEEN:.0f} mm apart)', P.AREA)
    print(f'{os.path.relpath(OUT, ROOT)}: {len(parts)} parts, blocks {wa:.0f}x{ha:.0f} + {wb:.0f}x{hb:.0f}{note}')
    for wmsg in P.WARNINGS:
        print('BAMBU WARNING', wmsg)
    return 1 if P.WARNINGS else 0


if __name__ == '__main__':
    sys.exit(main())
