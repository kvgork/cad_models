"""Generate the v5e print kit (GRIP-9032): v5d (GRIP-9031) with its sway joint replaced by the XSC flexure.

User (2026-12-16): "Make a new concept based on v5d but then instead of a big axle for swaying the arm use a flexible
hinge to make it more robust with less moving parts." Concept: concepts/v5_flex_sway (tools/flexsway.py, gen_v5_flex.py,
verify_v5_flex.py). User decisions 2026-12-17: flexure XSC (comb cross-spring, +-30 deg, 5 strips 1 2 1 2 1, L 20,
t 0.9); placement A (one printed part = fork + flexure + foot, sliding into a slot in a modified frame, flange held by
2 x PT 2.5 x 8, LIB-0028); hard-push buckling (ratio 1.39 at 60 N) "accept for now but note it" (no catcher); PLA test
first; a full print kit.

    python3 articulated_finger/tools/gen_v5e.py        writes v5e_flex-sway/cad/GRIP-9032_assy-finger-flex-sway.json
    python3 articulated_finger/tools/verify_v5e.py     builds the .sc + exports, then checks
    python3 articulated_finger/tools/scan_v5e.py       dense scan of the new parts' pairs (FE pivot shift, shaft play)

What it is: gen_v5d.build() (every v5d part, hook and relief) with
  - frame GRIP-0220 -> GRIP-0279: v5d's sway tower, its D8.2 bore (+ relief cone) and the two stop pads removed;
    gen_v5_flex's XSC frame block joined (its pads = the fork arms' undersides at +-20 deg, FE pivot shift at the stop
    included); foot slot (0.1 per side, open above the foot: the part goes in from above, verify_v5e; from behind the
    fork's MCP lobes reach the frame's stop pads 16.8 mm out of 19.4) with a banded elephant-foot relief at its back
    mouth (the frame prints on its back, the mouth is on the bed); 2 pilots D1.9 x 7.5 for the flange screws.
  - side walls on the fork (WALL_XZ): the part prints +X down for the leaves, so the cheek-to-block sections carry the
    MCP loads across the layers (cad-checker 2026-12-17); walls grown into probed free space (probe_v5e.py) take the
    worst layer interface from 2.6 / 11.0 to 1.03 / 4.42 MPa at Fz 14 / 60 N (flexsway_v5e.interlayer).
  - fork GRIP-0275 -> GRIP-0280: journal, its flats, bed-edge chamfers and the bridge removed; flexure block + arms,
    5 leaf strips, foot, 1.5 flange with 2 clearance holes D2.7; MCP press holes 3.1 with their teardrop to -X (up in
    the new print direction: flange / +X face on the bed); lobes with a 45 deg underside (gen_v5_flex, unchanged).
  - cap GRIP-0204 gone (component, its rigid joint, its metadata and exports).
  - 2 PT screws 2.5 x 8 (LIB-0028) through the flange into the frame back, rigid on the frame.
The sway joint stays v5d's revolute about world X through the MCP centre (y 0, z ZM) = the XSC leaves' crossing line
(the virtual pivot). In the CAD the whole GRIP-0280 body turns with it, foot and flange included (in the real part they
stay clamped in the frame): the verifier leaves GRIP-0280 / frame and GRIP-0280 / flange screws out of the swayed-pose
checks and checks them with the flexure model instead (rigid fork portion vs frame and foot, FE pivot shift included;
deformed leaves in 2D); scan_v5e splits the part the same way.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import flexsway as fs  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5_flex as gx  # noqa: E402
import gen_v5d as gd  # noqa: E402
import gen_v5m as vm  # noqa: E402
from finger_common import c, box, prism_yz  # noqa: E402

hw = vm.hw
ZM = f.Z_MCP
VDIR = 'articulated_finger/v5e_flex-sway'
ASSY = 'GRIP-9032'
PN_E = dict(gd.PN_D, frame='GRIP-0279', fork='GRIP-0280')    # 'cap' stays in the map only so gen_v5 can build it; stripped
NEW = ('frame', 'fork')
VARIANT = 'XSC'
V = fs.variant(VARIANT)
XB = gx.XB                      # frame back = its bed face
FLANGE = gx.FLANGE
CLR = gx.CLR                    # foot in its slot, per side (NEEDS PRINT TEST)
SCREW = dict(gx.SCREW, key='pt_k25x8')
MOUTH = ((0.0, 0.2, 0.30), (0.2, 0.4, 0.20))    # slot mouth relief bands on the frame's bed face: (depth from, to, extra per side)
                                                # (elephant foot ~0.2; GRIP-0203 X3 banded relief, cad-print-kit 2026-12-16)
SCREW_GROUP = 'flange'
# side walls: the fork prints +X on the bed, so every x section between the MCP (x 0) and the flexure block (x 16.5) is a
# layer interface carrying the MCP loads' bending (cad-checker 2026-12-17: v5d's ribs alone 2.6 / 11.0 MPa across the
# layers at Fz 14 / 60). Walls in the rib layer, grown into space nothing reaches (probe_v5e.py over the 8568-pose grid,
# 0.5 clearance, play and FE shift margins); profile in (x, z rel ZM), extruded over |y| WALL_Y. The underside rises at
# 45 deg toward the block (it prints upward from the block, -X), the inner 8.5 .. 10 part starts 45 deg in from the arm.
WALL_Y = (8.4, 12.0)
WALL_ZB = -1.9                  # wall underside next to the arms: the stop pads' surroundings at +-20 reach up to -2.0 there (probe)
WALL_XZ = [(16.6, 12.66), (16.6, WALL_ZB), (15.6, WALL_ZB), (14.3, -3.2), (13.0, -3.2), (10.5, -5.7), (2.0, -5.7), (2.0, 2.0), (10.0, 2.0),
           (10.0, 12.66)]
WALL_ARM_Y = 10.0               # arm inner |y| (block): the wall part inside it starts 45 deg from here
assert abs(XB - v5.XB) < 1e-9, (XB, v5.XB)
INFO = {}


def strip_cap(A):
    """Remove the cap GRIP-0204: its component (create .. the next activate), its rigid joint, and keep it out of
    A.comps so finish_d writes no metadata / exports for it."""
    cp = A.cname('cap', 'U')
    out, i, n = [], 0, 0
    cm = f.cmds
    while i < len(cm):
        x = cm[i]
        p = x['params']
        if x['command'] == 'component.create' and p['name'] == cp:
            i += 1
            while not (cm[i]['command'] == 'component.activate'):
                assert cp in json.dumps(cm[i]), cm[i]
                i += 1
                n += 1
            n += 1
            continue
        if cp in json.dumps(x):
            assert x['command'] == 'joint.as_built' and p['type'] == 'rigid', x
            n += 1
            i += 1
            continue
        out.append(x)
        i += 1
    assert n == 4, n                             # create, ring, press, rigid joint
    f.cmds[:] = out
    A.comps[:] = [k for k in A.comps if k != ('cap', 'U')]
    return n


def drop(names):
    """Drop features by exact name (and the 3 sketch steps before a sketched one)."""
    out, done, i = [], set(), 0
    cm = f.cmds
    while i < len(cm):
        x = cm[i]
        nm = x['params'].get('name')
        if x['command'] == 'sketch.create' and nm and nm.endswith('_sk') and nm[:-3] in names:
            assert cm[i + 3]['params']['name'] == nm[:-3]
            done.add(nm[:-3])
            i += 4
            continue
        if nm in names:
            done.add(nm)
            i += 1
            continue
        out.append(x)
        i += 1
    assert done == set(names), sorted(set(names) - done)
    f.cmds[:] = out


def frame_cmds(A):
    """gen_v5_flex.build's frame side of placement A (XSC): frame block with the pads, foot slot, screw pilots; plus
    the slot mouth relief bands on the bed face."""
    FR = A.cname('frame', 'G')
    c("component.activate", component=FR)
    zcut = min(V['zg'], -9.0)
    assert zcut == -9.0 or zcut >= V['zg'] - 1e-9
    if zcut < -9.0:
        box(gx.X_ZONE, (-(V['ao'] + 0.5), V['ao'] + 0.5), (ZM + zcut, ZM + 25.0), "cut", FR, f"{FR}_flex_zone_clear")
    prism_yz(gx.wz(gx.frame_section(V)), gx.X_ZONE[0], XB, "join", FR, f"{FR}_flex_frame_block")
    yfoot, zfb = gx.foot_numbers(V)
    box((gx.X_ZONE[0], XB + 0.5), (-(yfoot + CLR), yfoot + CLR), (ZM + zfb - CLR, ZM + V['zg'] + 1.0), "cut", FR, f"{FR}_foot_slot")
    for j, (d0, d1, e) in enumerate(MOUTH):
        box((XB - d1, XB - d0 + (0.5 if d0 == 0 else 0.0)), (-(yfoot + CLR + e), yfoot + CLR + e),
            (ZM + zfb - CLR - e, ZM + V['zg'] + 1.0), "cut", FR, f"{FR}_foot_slot_mouth_{j}")
    sc, _ = gx.screws(V)
    for s_, (ys, zs) in zip('np', sc):
        gx.cyl_x(SCREW['pilot'], ys, ZM + zs, XB - SCREW['depth'], XB + 0.5, "cut", FR, f"{FR}_flange_screw_pilot_{s_}")
    c("component.activate", component=0)
    return dict(yfoot=yfoot, zfb=zfb, screws=sc)


def fork_cmds(A):
    """gen_v5_flex.build's fork side (XSC, placement A) on v5d's fork in the assembly."""
    FK = A.cname('fork', 'U')
    c("component.activate", component=FK)
    xe = XB + FLANGE                             # the part prints on the flange's back: block + leaves reach it
    assert V['ai'] <= 11.0                       # XSC: arms take the ribs' ends (no wings)
    prism_yz(gx.wz(gx.fork_section(V)), fs.LEAF_X[0], xe, "join", FK, f"{FK}_flex_block")
    zc = (ZM - gx.CHK_R - 0.1, ZM + gx.CHK_R + 0.1)
    box((17.99, 21.5), (-9.99, 9.99), zc, "cut", FK, f"{FK}_bridge_removed")
    for s_, sg in (('n', -1), ('p', 1)):
        ys = tuple(sorted((sg * (gx.CHK[0] - 0.3), sg * (gx.CHK[1] + 0.3))))
        f.teardrop_y(3.1, 0, ZM, *ys, FK, f"{FK}_mcp_press_{s_}", apex=(-1, 0))
        yl = tuple(sorted((sg * (gx.CHK[0] - 0.1), sg * 7.7)))
        xa, za, zb = gx.LOBE_X[1] + 0.1, -gx.CHK_R + 0.1, gx.LOBE_Z - 0.1
        f.prism_xz([(xa, ZM + za), (xa, ZM + zb), (xa - (za - zb), ZM + zb)], *yl, "cut", FK, f"{FK}_lobe_45_{s_}")
    for k, (pg, pf) in enumerate(V['leaves'], start=1):
        for j, (xa, xb) in enumerate(V['xs'][k]):
            prism_yz(gx.wz(gx.leaf_rect(pg, pf)), xa, xe if xb >= XB - 1e-6 else xb, "join", FK, f"{FK}_leaf_{k}_{j}")
    walls(FK)
    yfoot, zfb = gx.foot_numbers(V)
    box((fs.LEAF_X[0], xe), (-yfoot, yfoot), (ZM + zfb, ZM + V['zg']), "join", FK, f"{FK}_foot")
    sc, boxes = gx.screws(V)
    assert len(boxes) == 1
    for (y0, y1, z0, z1) in boxes:
        box((XB, XB + FLANGE), (y0, y1), (ZM + z0, ZM + z1), "join", FK, f"{FK}_flange")
    for s_, (ys, zs) in zip('np', sc):
        gx.cyl_x(SCREW['clear'], ys, ZM + zs, XB - 0.1, XB + FLANGE + 0.1, "cut", FK, f"{FK}_flange_screw_{s_}")
    c("component.activate", component=0)
    return dict(xe=xe, flange=boxes[0])


def walls(FK):
    """Side walls (WALL_XZ over |y| WALL_Y): the outer part (|y| >= WALL_ARM_Y) straight on the arms; the inner part
    starts at x 16.5 - (WALL_ARM_Y - WALL_Y[0]) and a 45 deg wedge (in x-y) joins it to the arm, so no layer starts over
    the leaf zone."""
    x0 = fs.LEAF_X[0]
    xi = x0 - (WALL_ARM_Y - WALL_Y[0])
    inner = []
    for x, z in WALL_XZ:
        if not inner or (min(x, xi), z) != inner[-1]:
            inner.append((min(x, xi), z))
    for s_, sg in (('n', -1), ('p', 1)):
        yo = tuple(sorted((sg * (WALL_ARM_Y - 0.01), sg * WALL_Y[1])))
        yi = tuple(sorted((sg * WALL_Y[0], sg * (WALL_ARM_Y + 0.3))))
        f.prism_xz([(x, ZM + z) for x, z in WALL_XZ], *yo, "join", FK, f"{FK}_wall_{s_}")
        f.prism_xz([(x, ZM + z) for x, z in inner], *yi, "join", FK, f"{FK}_wall_inner_{s_}")
        zs = [z for _, z in WALL_XZ]
        wedge = [(xi - 0.3, sg * WALL_Y[0]), (x0 + 0.1, sg * (WALL_ARM_Y + 0.1)), (xi - 0.3, sg * (WALL_ARM_Y + 0.1))]
        gx.prism_xy(wedge, ZM + WALL_ZB, ZM + max(zs), "join", FK, f"{FK}_wall_wedge_{s_}")


def screws_cmds(A, sc):
    """The 2 flange screws: head on the flange back (x XB + FLANGE), shank along -X into the frame pilot."""
    out = []
    for s_, (ys, zs) in zip('np', sc):
        comp = f"{hw.fname(SCREW['key'])}_F{s_}"
        vm.place(SCREW['key'], comp, (XB + FLANGE, ys, ZM + zs), (1.0, 0.0, 0.0), role='ptscrew', holder='frame', group=SCREW_GROUP)
        f.rigid(A.occ('frame', 'G'), f"{comp}:1")
        out.append(comp)
    return out


def params():
    """gen_v5_flex.params (the leaf numbers), minus names the assembly already has (sway_stop: v5's), + the foot."""
    have = {x['params']['name'] for x in f.cmds if x['command'] == 'parameters.add'}
    mark = len(f.cmds)
    gx.params(V)
    f.cmds[mark:] = [x for x in f.cmds[mark:] if x['params']['name'] not in have]
    for name, expr, why in [
        ("foot_clearance", f"{CLR} mm", "flexure foot in the frame slot, per side (clamped by the flange screws; NEEDS PRINT TEST)"),
        ("flange_t", f"{FLANGE} mm", "flange behind the frame back: 2 x PT 2.5 x 8 (LIB-0028) through D2.7 into D1.9 x 7.5 pilots"),
        ("slot_mouth_relief", f"{MOUTH[0][2]} mm", "foot slot mouth on the frame's bed face: +0.30 / +0.20 per side over the first 0.2 / 0.4 mm (elephant foot)"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why)


def finish_e(A):
    """Runs where gen_v5d.build calls finish_d: cap out, frame / fork changed, screws in, then v5d's finish_d."""
    INFO['cap_steps'] = strip_cap(A)
    FR, FK = A.cname('frame', 'G'), A.cname('fork', 'U')
    drop({n for n in gx.FRAME_DROP} | {f"{FK}_{n}" for n in gx.FORK_DROP})
    params()
    INFO['frame'] = frame_cmds(A)
    INFO['fork'] = fork_cmds(A)
    INFO['screws'] = screws_cmds(A, INFO['frame']['screws'])
    _FINISH(A)


_FINISH = gd.finish_d


def build():
    INFO.clear()
    saved = (gd.VDIR, gd.ASSY, gd.PN_D, gd.finish_d)
    gd.VDIR, gd.ASSY, gd.PN_D, gd.finish_d = VDIR, ASSY, dict(PN_E), finish_e
    try:
        A, info = gd.build()
    finally:
        gd.VDIR, gd.ASSY, gd.PN_D, gd.finish_d = saved
    assert ('cap', 'U') not in A.comps and A.pn['frame'] == PN_E['frame'] and A.vdir == VDIR
    info.update(flex=dict(INFO))
    return A, info


def write():
    A, info = build()
    js = A.write()
    write_fasteners()
    return A, info, js


FASTENER_TEXT = dict(gd.FASTENER_TEXT)
FASTENER_TEXT['pt_k25x8'] = ("PT screw 2.5 x 8, pan washer head, WN 1411 (LIB-0028)",
                             "flexure part GRIP-0280: through the flange (D2.7) into the frame back (D1.9 x 7.5 pilots), "
                             "6.5 mm in the frame. Length NEEDS CHECK against the pilot (tip 1.0 above its bottom)")


def write_fasteners():
    """fasteners.json from the build's purchased parts (gen_v5d.write_fasteners with the flange screws)."""
    n = {}
    for h in vm.HWLIST:
        if h['role'] == 'ball':
            continue
        n[h['key']] = n.get(h['key'], 0) + 1
    assert set(n) == set(FASTENER_TEXT), sorted(set(n) ^ set(FASTENER_TEXT))
    lines = [dict(qty=n[k], where=w, items=[it]) for k, (it, w) in FASTENER_TEXT.items()]
    note = ("All bought hardware of v5e (counted from the assembly script, gen_v5e.write_fasteners): v5d's list plus the 2 "
            "flange screws of the flexure part; the cap GRIP-0204 is gone (it was printed). Buy stock, not cut lengths: one M2 x "
            "300 threaded rod covers all three rods. Dowel holes: press 3.1 (CA glue if loose), turning 3.02 (ream 3.0 H7). "
            "M2 ball studs: drill 1.6, tap M2. MCP dowels: CA in the fork cheek. Curl rod: its E-end socket has no room for a nut and holds on its own self-tapped plastic thread (gel CA only if it turns easily; no Loctite on the plastic sockets). "
            "Fits not printed yet: NEEDS PRINT TEST (fit coupons GRIP-0227..0235 first).")
    p = os.path.join(f.ROOT, VDIR, 'fasteners.json')
    json.dump(dict(note=note, lines=lines), open(p, 'w'), indent=1, ensure_ascii=False)
    return n


def hardware_bom(js=None):
    return vm.hardware_bom(js or f"{VDIR}/cad/{f.parts.fname(ASSY)}.json")


if __name__ == '__main__':
    A, info, js = write()
    print(js, len(f.cmds), 'steps')
    print('flex', info['flex'])
    print('hardware', hardware_bom())
