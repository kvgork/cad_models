"""Dense collision scans of the v5g finger (GRIP-9041: v5d finger, slim 12 mm phalanges, slide-in TPU pads) on BOTH bases.

    python3 articulated_finger/tools/scan_v5g.py --base manual [--stage all|export|validate|scan|refresh|report] [--workers 8] [--cases 0,1,2,3,4]
    python3 articulated_finger/tools/scan_v5g.py --base servo  [--stage all|export|validate|scan|swap|report] [--workers 8]

--base manual: scan_v5d.py's method on the kit script (v5d's manual base GRIP-0220 + hand shafts, placed as reference
  parts): every body, printed and bought, 17 sway x 21 MCP x 24 crank = 8568 poses per case, play cases 0 .. 4 (hand
  shafts at the ends of their axial play, covering array), the designed bearings (dowel in its turning part, ball in its
  socket) and the brake shoes left out as in scan_v5d. Report: v5g_slim-pads/cad/GRIP-9041_assy-finger-slim-pads.scan.verify.log
--base servo: scan_v5f.py's method on gen_v5g --servo (the same finger on v5f's servo frame GRIP-0216, 3 SCS0009 and horns
  GRIP-0304..0306): every pair with a base body, drawn pose (no axial play on a servo spline), plus the swap check: the
  finger slides out of the sway bore (-X 45 mm) off BOTH bases (this scan's servo STLs and the manual scan's STLs).
  Report: v5g_slim-pads/cad/GRIP-9041_assy-finger-slim-pads.servo-base.scan.verify.log
Pads: only the mounted set (lattice = the box envelope) is scanned; the 9 parked pads are left out: each pillow lies inside
the lattice pad of its phalanx (verify_v5g checks it exactly), so every clearance of the box holds for the pillows.
"""
import argparse
import glob
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v5g as gg  # noqa: E402   (FIRST: gen_v5_slim patches fingerlinks3 / padsv5)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5d as gd  # noqa: E402
import gen_v5m as vm  # noqa: E402
import kin_v5 as kin  # noqa: E402
import scan_v5 as S  # noqa: E402

ROOT = f.ROOT
ap = argparse.ArgumentParser()
ap.add_argument('--base', choices=('manual', 'servo'), required=True)
ap.add_argument('--stage', default='all')
ap.add_argument('--cases', default='0,1,2,3,4', help='manual base: play cases to scan (resume after a stopped run)')
ap.add_argument('--workers', type=int, default=8)
ARGS = ap.parse_args()
SERVO = ARGS.base == 'servo'
KEY = 'gs' if SERVO else 'g'
PN = gg.pn_map(SERVO)
PARKED = {gg.pad_key(tag, ph) for tag, *_ in gg.PAD_SETS if tag != gg.MOUNTED for ph in ('proximal', 'middle', 'distal')}
LOG_MAN = f"{gg.VDIR}/cad/{f.parts.fname(gg.ASSY)}.scan.verify.log"
LOG_SRV = f"{gg.VDIR}/cad/{f.parts.fname(gg.ASSY)}.servo-base.scan.verify.log"

if SERVO:
    import scan_v5f as M_  # noqa: E402   (patches scan_v5 for the servo base on import)
    import gen_v5f as gf  # noqa: E402
else:
    import scan_v5d as M_  # noqa: E402   (patches scan_v5 for the manual base on import)
v5.SHAFT_PLAY[KEY] = [(0.0, 0.0)] * 3 if SERVO else v5.SHAFT_PLAY['b']
_model = v5.model
v5.model = lambda key: vm.M if key in ('g', 'gs', 'd', 'f') else _model(key)
pad_groups = {}
for tag, _, pns, *_ in gg.PAD_SETS:
    pad_groups.update({pns['proximal']: 'prox', pns['middle']: 'middle', pns['distal']: 'distal'})
kin.GROUP_OF.update({PN['proximal']: 'prox', PN['middle']: 'middle', PN['distal']: 'distal', PN['link2']: 'link2',
                     PN['link_dorsal']: 'ldors', PN['crank_p']: 'crank', PN['crank_n']: 'crank', PN['fork']: 'fork',
                     PN['drive_k0']: 'drive0', PN['drive_k1']: 'drive1', PN['drive_curl']: 'drive2', **pad_groups})
_KIT = {}


def kit(key):
    if key not in _KIT:
        _KIT[key] = gg.build(key == 'gs')
    return _KIT[key][0]


S.kit = kit
S.wdir = lambda key: os.path.join(ROOT, '.agent-state', f'scan_v5{key}')


def hw_groups():
    """Body -> group for every bought part, from v5g's build (as scan_v5d / scan_v5f)."""
    if not M_.HW_GROUP:
        kit(KEY)
        for h in vm.HWLIST:
            grp = h.get('group') or ''
            if h['role'] in ('rod', 'socket', 'nut'):
                M_.HW_GROUP[h['comp']] = 'rod' + grp.split('_')[1]
            elif isinstance(h['holder'], tuple):
                M_.HW_GROUP[h['comp']] = f"drive{h['holder'][1][1]}"
            elif h['key'] == 'dowel_3x4' and h['comp'][-2:] in ('_n', '_p'):
                M_.HW_GROUP[h['comp']] = 'fork'
            else:
                M_.HW_GROUP[h['comp']] = M_.HOLDER_GROUP[h['holder']]
    return M_.HW_GROUP


M_.hw_groups = hw_groups


def drop_parked(key):
    A = kit(key)
    names = {A.cname(k, i) for k, i in A.comps if k in PARKED}
    assert len(names) == 9, names
    n = 0
    for p in glob.glob(os.path.join(S.wdir(key), 'stl', '*.stl')):
        if os.path.basename(p)[:-4] in names:
            os.remove(p)
            n += 1
    assert n == 9, n
    print(f'left out the {n} parked pads (each inside the mounted lattice pad: verify_v5g)')


def refresh(key):
    """After a verify rebuilt the .sc (new bytes, same script): export every scanned body again from the current .sc with the
    scan's own settings into a scratch folder and compare bytes with the scanned STLs. All identical -> the scan is of the
    current build: export_info.json takes the current shas (the proof is kept in refresh.json). Any difference -> stop."""
    import tempfile
    import subprocess
    A, js, sc, _ = S.paths(key)
    w = S.wdir(key)
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(w, 'stl', '*.stl')))
    with tempfile.TemporaryDirectory(dir=w) as td:
        rel = os.path.relpath(td, ROOT)
        cmds = [{"command": "file.export_stl", "params": {"path": f"{rel}/{n}.stl", "bodies": [n], "chord": S.CHORD}} for n in names]
        sp = os.path.join(td, 'export.json')
        json.dump(cmds, open(sp, 'w'))
        S.cli('run', os.path.relpath(sp, ROOT), '--in', os.path.relpath(sc, ROOT), check=True, stdout=subprocess.DEVNULL)
        diff = [n for n in names if open(os.path.join(td, n + '.stl'), 'rb').read() != open(os.path.join(w, 'stl', n + '.stl'), 'rb').read()]
    info = json.load(open(os.path.join(w, 'export_info.json')))
    rec = {'n': len(names), 'differ': diff, 'old': {k: info[k] for k in ('sc_sha', 'json_sha')}, 'new': {'sc_sha': S.sha(sc), 'json_sha': S.sha(js)}}
    json.dump(rec, open(os.path.join(w, 'refresh.json'), 'w'), indent=1)
    assert not diff and info['json_sha'] == S.sha(js), rec
    info.update(rec['new'])
    json.dump(info, open(os.path.join(w, 'export_info.json'), 'w'))
    print(f"refresh: {len(names)} scanned STLs byte-identical to a fresh export of the current .sc; shas updated", flush=True)


def val_count(key):
    """scan_v5.validate stores n = the bodies of the posed .sc, and compares every scanned STL against them; scan_v5d's report
    wants n == the scanned bodies. Here the 9 parked pads are in the .sc but not scanned (drop_parked), so n is set to the
    number of STLs compared (all of them) and the .sc count kept as n_sc."""
    vp = os.path.join(S.wdir(key), 'validate.json')
    val = json.load(open(vp))
    n_stl = len(glob.glob(os.path.join(S.wdir(key), 'stl', '*.stl')))
    for v in val:
        v.setdefault('n_sc', v['n'])
        assert v['n_sc'] - n_stl == 9, (v['n_sc'], n_stl)
        v['n'] = n_stl
    json.dump(val, open(vp, 'w'))


def relabel(src, dst, what):
    txt = open(src).read().split('\n', 1)
    open(os.path.join(ROOT, dst), 'w').write(f"# scan_v5g.py --base {ARGS.base} ({what}); {txt[0][2:]}\n{txt[1]}")


def main_manual():
    os.makedirs(S.wdir(KEY), exist_ok=True)
    st = ARGS.stage
    if st in ('all', 'export'):
        S.export(KEY)
        drop_parked(KEY)
    if st in ('all', 'validate'):
        S.load(KEY)
        S.validate(KEY)
    if st in ('all', 'scan'):
        S.load(KEY)
        print(f'{len(S.PAIRS)} pairs, {len(M_.BEARINGS)} bearings left out', flush=True)
        for c in [int(x) for x in ARGS.cases.split(',')]:
            S.scan_case(KEY, c, ARGS.workers, only_report=(c == 0))
    if st == 'refresh':
        refresh(KEY)
    if st in ('all', 'report'):
        val_count(KEY)
        M_.report(KEY)
        relabel(S.paths(KEY)[3], LOG_MAN, "scan_v5d's checks on the v5g kit, v5d manual base")


def stage_swap():
    w = S.wdir(KEY)
    res = [M_.swap(os.path.join(w, 'stl'), [os.path.join(w, M_.SERVO_DIR)], 'v5g finger on the v5f servo base'),
           M_.swap(os.path.join(S.wdir('g'), 'stl'), (), 'v5g finger on the v5d manual base (scan_v5g --base manual STLs)')]
    json.dump(res, open(os.path.join(w, 'swap.json'), 'w'))


def main_servo():
    os.makedirs(S.wdir(KEY), exist_ok=True)
    st = ARGS.stage
    if st in ('all', 'export'):
        M_.export(KEY)
        drop_parked(KEY)
    if st in ('all', 'validate'):
        M_.load(KEY)
        S.validate(KEY)
    if st in ('all', 'scan'):
        M_.load(KEY)
        print(f'{len(S.PAIRS)} pairs, {len(M_.BEARINGS)} bearings left out', flush=True)
        S.scan_case(KEY, 0, ARGS.workers)
    if st in ('all', 'swap'):
        assert os.path.isdir(os.path.join(S.wdir('g'), 'stl')), 'run --base manual --stage export first'
        stage_swap()
    if st == 'refresh':
        refresh(KEY)
    if st in ('all', 'report'):
        M_.report(KEY)
        relabel(S.paths(KEY)[3], LOG_SRV, "scan_v5f's checks: the v5g finger on the v5f servo base")


if __name__ == '__main__':
    (main_servo if SERVO else main_manual)()
