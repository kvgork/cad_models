"""One PETG plate: the gripper tester baseplate GRIP-0069 (v2_fe-urt2) + the v3 finger base GRIP-0160.

    python3 articulated_finger/tools/tester_base_plate.py

Each part laid flat as tools/plates.py does (each folder's print_orient.json), packed with plates.pack on the X2D
printable area, sliced as a check. Writes articulated_finger/exports/plates/tester-0069_base-0160_plate1-petg.3mf (+ .png).
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import plates as P  # noqa: E402
import printlist  # noqa: E402

PARTS = [('gripper_tester/v2_fe-urt2', 'GRIP-0069'), ('articulated_finger/v3_inner-links', 'GRIP-0160')]


def main():
    reg = printlist.parts.register()
    items, names = [], []
    for folder, pn in PARTS:
        stl, = glob.glob(os.path.join(ROOT, folder, 'exports', f'{pn}_*.stl'))
        mat = P.plate_material(reg[pn]['Material / process'])
        assert mat == 'PETG', (pn, mat)
        flat = P.lay_flat(P.read_stl(stl), P.orient_overrides(folder).get(pn))
        base = os.path.basename(stl)[:-4]
        items.append((f'{base}#1', flat))
        names.append(base)
    packed = P.pack(items, P.AREA)
    if len(packed) != 1:
        raise SystemExit(f'needs {len(packed)} plates')
    out = os.path.join(ROOT, 'articulated_finger', 'exports', 'plates', 'tester-0069_base-0160_plate1-petg.3mf')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    P.write_3mf(out, packed[0])
    note = ''
    env = P.bambu_env()
    if env:
        g, mins = P.bambu_project(env, out, out, 'PETG')
        note = f', ~{g:.0f} g, ~{mins:.0f} min'
    P.preview(out[:-4] + '.png', packed[0], max(P.AREA[2], P.AREA[3]), ' + '.join(names), P.AREA)
    print(f'{os.path.relpath(out, ROOT)}: {", ".join(names)}{note}')
    for w in P.WARNINGS:
        print('BAMBU WARNING', w)
    return 1 if P.WARNINGS else 0


if __name__ == '__main__':
    sys.exit(main())
