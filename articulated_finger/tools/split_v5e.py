"""Split GRIP-0280 (the v5e flexure part) into its rigid fork portion (moves with sway), its clamped foot + flange
portion (stays with the frame) and the leaves between them, as STLs in the assembly frame (straight pose), for the
flexure checks of verify_v5e.py and the collision scan scan_v5e.py.

    python3 articulated_finger/tools/split_v5e.py <out dir>     (needs the built .sc)

Rigid = part minus the leaf box (|y| < 9.95 between the foot top zg and the fork face zf, x >= 16.4) minus everything
below z ZM + zg + 0.3 behind x 16.4; fixed = the part's foot / flange (x >= 16.4, z <= ZM + zg). The leaves are what is
left: their volume between the two root planes is t x L x (summed strip width) exactly (slanted strips cut by two
horizontal planes), which verify_v5e checks.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5e as ge  # noqa: E402
import gen_v5_flex as gx  # noqa: E402
import flexsway as fs  # noqa: E402

ZM = f.Z_MCP
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
FK = 'GRIP-0280_fork-flexure-xsc_U'
NAMES = {'rigid': 'SPLIT-RIGID', 'fixed': 'SPLIT-FIXED'}
X0 = 16.4
BAND = 3.0                     # crossing band half height (leaves at |y| <= 2.4 there; the fork's plates start at |y| 4.5)


def leaf_between(pg, pf, zg, zf, t=fs.T_LEAF + 0.1):
    """(zg, zf here: any two z levels.)"""
    """The leaf's section (thickness t, a little more than the leaf) clipped to zg <= z <= zf: a parallelogram."""
    dy, dz = pf[0] - pg[0], pf[1] - pg[1]
    L = (dy * dy + dz * dz) ** 0.5
    ny, nz = -dz / L, dy / L
    out = []
    for zz, sides in ((zg, (1, -1)), (zf, (-1, 1))):
        for sg in sides:
            oy, oz = pg[0] + sg * ny * t / 2, pg[1] + sg * nz * t / 2
            u = (zz - oz) / dz
            out.append((oy + u * dy, zz))
    return out


def cmds(out_rel):
    V = ge.V
    zg, zf = V['zg'], V['zf']
    f.cmds.clear()
    c = f.c
    c("component.activate", component=0)
    for k, nm in NAMES.items():
        c("solid.move", bodies=[FK], translate=[0, 0, 0], copy=True, body_name=nm, name=f"{nm}_copy")
    big = (-30.0, 30.0)
    # order matters: a cut that leaves a lump loose splits the body and later cuts hit only one piece. Foot first, then
    # the leaves' lower ends (still hanging on the crossing), the crossing band, then the upper ends (on the block)
    f.box((X0, 40.0), big, (ZM - 30.0, ZM + zg + 0.3), "cut", NAMES['rigid'], "rigid_foot_box")
    zr = BAND
    for k, (pg, pf) in enumerate(V['leaves']):
        gx.prism_yz(gx.wz(leaf_between(pg, pf, zg, -zr)), X0, 40.0, "cut", NAMES['rigid'], f"rigid_leaf_low_{k}")
    f.box((X0, 40.0), (-3.0, 3.0), (ZM - zr - 0.01, ZM + zr + 0.01), "cut", NAMES['rigid'], "rigid_leaf_band")
    for k, (pg, pf) in enumerate(V['leaves']):
        gx.prism_yz(gx.wz(leaf_between(pg, pf, zr, zf)), X0, 40.0, "cut", NAMES['rigid'], f"rigid_leaf_high_{k}")
    f.box((-10.0, X0), big, (0.0, 120.0), "cut", NAMES['fixed'], "fixed_front_box")
    f.box((X0 - 0.01, 40.0), big, (ZM + zg, ZM + 40.0), "cut", NAMES['fixed'], "fixed_top_box")
    return list(f.cmds)


def main(out):
    os.makedirs(out, exist_ok=True)
    sc = os.path.join(ge.VDIR, 'cad', f.parts.fname(ge.ASSY) + '.sc')
    rel = os.path.relpath(out, f.ROOT)
    sp = os.path.join(out, 'split.json')
    json.dump(cmds(rel), open(sp, 'w'), indent=0)
    so = os.path.join(out, 'split.sc')
    subprocess.run(CAP + ['solidcraft-cli', 'run', os.path.relpath(sp, f.ROOT), '--in', sc, '--save', os.path.relpath(so, f.ROOT)],
                   cwd=f.ROOT, check=True, stdout=subprocess.DEVNULL)
    ev = json.loads(subprocess.run(['solidcraft-cli', 'eval', os.path.relpath(so, f.ROOT)], cwd=f.ROOT, capture_output=True, text=True,
                                   check=True).stdout)
    names = {k: [b['name'] for b in ev['bodies'] if b['name'].startswith(nm)] for k, nm in NAMES.items()}
    assert all(len(v) == 1 for v in names.values()), names
    ex = [{"command": "file.export_stl", "params": {"path": f"{rel}/{k}.stl", "bodies": names[k], "chord": 0.01}} for k in NAMES]
    ex.append({"command": "file.export_stl", "params": {"path": f"{rel}/full.stl", "bodies": [FK], "chord": 0.01}})
    ep = os.path.join(out, 'export.json')
    json.dump(ex, open(ep, 'w'))
    subprocess.run(CAP + ['solidcraft-cli', 'run', os.path.relpath(ep, f.ROOT), '--in', os.path.relpath(so, f.ROOT)], cwd=f.ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    vol = {k: next(b['volume_mm3'] for b in ev['bodies'] if b['name'] == names[k][0]) for k in NAMES}
    vol['full'] = next(b['volume_mm3'] for b in ev['bodies'] if b['name'] == FK)
    bad = [(t['name'], t['error'] or t['warning']) for t in ev['timeline'] if (t['error'] or t['warning']) and not f.sweep_noop(t)]
    json.dump(dict(volumes=vol, flagged=bad), open(os.path.join(out, 'split_info.json'), 'w'), indent=0)
    return vol, bad


if __name__ == '__main__':
    print(main(sys.argv[1]))
