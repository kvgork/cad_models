"""Massing models of the flexure sway joint concept (articulated_finger/concepts/v5_flex_sway): v5d's frame GRIP-0220 and
fork GRIP-0275, the D8 journal + cap GRIP-0204 replaced by a flexure (model: tools/flexsway.py).

    python3 articulated_finger/tools/gen_v5_flex.py        writes concepts/v5_flex_sway/cad/<V>_<P>.json (+ scan scripts)

Variants (flexsway.VARIANTS): XSC comb cross-spring, CW cartwheel, LH single leaf. Placements:
  A  separate part: fork + flexure + foot in one print; the foot slides from behind into a slot in the modified frame
     (tower and cap gone) and a rear flange is held by 2 x PT 2.5 x 8 (LIB-0028) screwed into the frame's back.
  B  in the frame: fork, flexure and frame are one print (one body).
Concept stage: no part numbers, no exports, no plates. The scripts start from v5d's own frame and fork commands
(read from the v5d assembly script and checked by name), so every other feature of both parts is v5d's.

Changes to the v5d fork (all forced by printing it with the sway axis on build Z, or by the flexure):
  - journal, its flats and bed-edge chamfers, and the bridge (x 18 .. 21.4) removed: the leaves fill x 16.5 .. 35.8 on the
    axis; the cheeks reach the flexure through the outer ribs (y 8.2 .. 11) into the arms (|y| ai .. ao).
  - MCP press holes (D3.1) keep their size; the teardrop point turns from -Z (v5d prints +Z face down) to -X (up in the
    new print direction, frame back / flange on the bed).
  - lobes (no function since v5d removed the flexion lip) get a 45 deg underside toward +X (they would start in mid-air).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import flexsway as fs  # noqa: E402
from finger_common import c, box, prism_yz, prism_xz, fx  # noqa: E402

ZM = f.Z_MCP
CDIR = 'articulated_finger/concepts/v5_flex_sway'
V5D_JS = 'articulated_finger/v5d_metal-hardware/cad/GRIP-9031_assy-finger-metal-hardware.json'
FR0, FK0 = 'GRIP-0220_frame-brick-manual_G', 'GRIP-0275_fork-sway-knuckle-dowel_U'
XB = 35.8                       # frame back (bed face)
X_ZONE = (fs.LEAF_X[0] - 0.1, XB + 0.1)    # frame cleared here (tower, pads, journal relief)
EXT = 0.6                       # leaves run this far into fork / frame blocks
CLR = 0.1                       # A: foot in its slot, per side
FLANGE = 1.5                    # A: rear flange thickness (x), screws PT 2.5 x 8
SCREW = dict(clear=2.7, pilot=1.9, depth=7.5, key='LIB-0028')
PLACEMENTS = {'A': 'separate', 'B': 'in-frame'}
CHK_R, CHK, LOBE_X, LOBE_Z = 3.2, (6.5, 8.5), (-1.5, 3.6), -7.2   # gen_v5 (checked against the v5d commands below)
FRAME_DROP = ('SwayTower', 'SwayStopPad_n', 'SwayStopPad_p', 'SwayBore', 'SwayBoreRelief', 'SwayBoreReliefCone')
FORK_DROP = ('journal', 'journal_flat_top', 'journal_flat_bot', 'journal_ef_n', 'journal_ef_p',
             'stub_turn_n', 'stub_turn_n_tear', 'stub_turn_p', 'stub_turn_p_tear')


def v5d_cmds():
    """v5d's frame and fork commands (component create .. last feature), by name; the cap's are left out."""
    cm = json.load(open(os.path.join(f.ROOT, V5D_JS)))
    i_fr = next(i for i, x in enumerate(cm) if x['command'] == 'component.create' and x['params']['name'] == FR0)
    i_fk = next(i for i, x in enumerate(cm) if x['command'] == 'component.create' and x['params']['name'] == FK0)
    i_cap = next(i for i, x in enumerate(cm) if x['command'] == 'component.create' and x['params']['name'].startswith('GRIP-0204'))
    i_act = next(i for i, x in enumerate(cm) if i > i_cap and x['command'] == 'component.activate' and x['params']['component'] == FK0)
    i_end = next(i for i, x in enumerate(cm) if i > i_act and not (x['command'] == 'solid.box' and FK0 in x['params'].get('name', '')))
    frame = cm[i_fr:i_fk - 1]                    # up to the component.activate 0 before the fork
    fork = cm[i_fk:i_cap - 1] + cm[i_act + 1:i_end]
    assert cm[i_fk - 1]['command'] == 'component.activate' and cm[i_cap - 1]['command'] == 'component.activate'
    # constants used here == v5d's built numbers
    nm = {x['params'].get('name'): x for x in fork}
    lobe = nm[f'{FK0}_lobe_p']['params']
    assert abs(float(lobe['length'].split()[0]) - (LOBE_X[1] - LOBE_X[0])) < 1e-6 and abs(lobe['center'][2] - (ZM + (LOBE_Z - CHK_R + 0.7) / 2)) < 1e-6, lobe
    ch = nm[f'{FK0}_cheek_p_sk']['params']
    assert abs(float(ch['offset'].split()[0]) - CHK[0]) < 1e-9, ch
    st = nm[f'{FK0}_stub_turn_p']['params']
    assert st['diameter'] == '3.1 mm' and st['base'] == [0, 6.2, ZM], st
    fn = {x['params'].get('name'): x for x in frame}
    assert abs(fn['SwayTower']['params']['center'][0] - (21.8 + XB) / 2) < 1e-6, fn['SwayTower']
    return frame, fork


def drop_named(cmds, base, names):
    """Drop the named features (and the sketch triples before a sketched one)."""
    want = {f"{base}_{n}" if base else n for n in names}
    out, done, i = [], set(), 0
    while i < len(cmds):
        x = cmds[i]
        nm = x['params'].get('name')
        if x['command'] == 'sketch.create' and nm and nm.endswith('_sk') and nm[:-3] in want:
            assert cmds[i + 3]['params']['name'] == nm[:-3]
            done.add(nm[:-3])
            i += 4
            continue
        if nm in want:
            done.add(nm)
            i += 1
            continue
        out.append(x)
        i += 1
    assert done == want, sorted(want - done)
    return out


def rename(cmds, old, new):
    return json.loads(json.dumps(cmds).replace(old, new))


def wz(pts):
    return [(y, ZM + z) for y, z in pts]


def fork_section(v):
    """Inverted U in (y, z rel): top block over the fork roots + two arms whose undersides (z -3.2) land on the pads."""
    ai, ao, zf, ZT = v['ai'], v['ao'], v['zf'], v['ZT']
    return [(-ao, -CHK_R), (-ao, ZT), (ao, ZT), (ao, -CHK_R), (ai, -CHK_R), (ai, zf), (-ai, zf), (-ai, -CHK_R)]


def pad_pt(y, sg):
    """The arm's underside point (local y, z -3.2) rotated to the sway stop on side sg (+1: the +y arm goes down)."""
    a = math.radians(fs.SWAY)
    return (sg * (y * math.cos(a) - CHK_R * math.sin(a)), -y * math.sin(a) - CHK_R * math.cos(a))


_SHIFT = {}


def stop_shift(v):
    """FE pivot shift (uy, uz) of the fork at the +y-side stop (phi -20 deg, PLA, unloaded): the pads are drawn under the
    arms where the flexure really puts them (the -y side mirrors it: uy odd, uz even in phi)."""
    k = v['desc']
    if k not in _SHIFT:
        rows = fs.sweep(v, 'PLA', phis=np.arange(0.0, fs.SWAY + 0.01, 1.0))
        r = [x for x in rows if abs(x[0] + fs.SWAY) < 1e-6][0]
        _SHIFT[k] = (float(r[1]), float(r[2]))
    return _SHIFT[k]


def frame_section(v):
    """Frame block in (y, z rel): flat face at zg where the leaves root (|y| <= yflat), up to the pads, whose tops are the
    arms' undersides at the +-20 deg stop, the FE pivot shift included (designed contact over the arm width ai .. ao)."""
    zg, yf = v['zg'], v['yflat']
    zb = min(zg, -9.0) - 0.3
    uy, uz = stop_shift(v)
    pi, po = (pad_pt(v['ai'], 1)[0] + uy, pad_pt(v['ai'], 1)[1] + uz), (pad_pt(v['ao'], 1)[0] + uy, pad_pt(v['ao'], 1)[1] + uz)
    right = [(yf, zg), pi, po, (po[0], zb)]
    left = [(-p[0], p[1]) for p in right[::-1]]
    return left + right


def foot_numbers(v):
    yfoot = v['yflat'] + 0.3
    zfb = max(min(v['zg'] - 4.2, -13.0), -13.8)
    return yfoot, zfb


def prism_xy(pts, z0, z1, op, body, name):
    """Profile in (x, y) extruded from z0 to z1 (XY sketch at z0: sketch x = +X, sketch y = +Y, extruded +Z)."""
    c("sketch.create", plane="XY", offset=f"{fx(z0)} mm", name=f"{name}_sk")
    c("sketch.line", points=[[fx(x), fx(y)] for x, y in pts], closed=True)
    c("sketch.finish")
    c("solid.extrude", **f._op(dict(distance=f"{fx(z1 - z0)} mm", operation=op, name=name), op, body))


def screws(v):
    """A: the 2 flange screws (y, z rel) and the flange boxes [(y0, y1, z0, z1)] behind the frame back. Beside the foot
    where the frame block stands there (XSC, LH). CW's foot takes the whole frame width: its screws go on an ear below
    the foot on the -y side only (the curl shaft and its lever hub GRIP-0236, D14.2 at y 6.2 / z -22, are on +y)."""
    yfoot, zfb = foot_numbers(v)
    po = pad_pt(v['ao'], 1)
    ys = yfoot + CLR + SCREW['pilot'] / 2 + 0.9          # 0.9 wall to the foot slot
    if ys + SCREW['pilot'] / 2 + 0.8 <= po[0]:
        zs = (zfb + v['zg']) / 2
        return [(-ys, zs), (ys, zs)], [(-(ys + 2.0), ys + 2.0, zfb, v['zg'])]
    zs = zfb - 2.0                              # below the slot (0.15 + 0.8 ring), above brake window 2 (z <= -18.5)
    return [(-11.0, zs), (-6.0, zs)], [(-yfoot, yfoot, zfb, v['zg']), (-13.5, -3.5, zs - 2.4, zfb + 0.01)]


def leaf_rect(pg, pf, t=fs.T_LEAF, ext=EXT):
    dy, dz = pf[0] - pg[0], pf[1] - pg[1]
    L = math.hypot(dy, dz)
    uy, uz = dy / L, dz / L
    ny, nz = -uz, uy
    a = (pg[0] - uy * ext, pg[1] - uz * ext)
    b = (pf[0] + uy * ext, pf[1] + uz * ext)
    h = t / 2
    return [(a[0] + ny * h, a[1] + nz * h), (b[0] + ny * h, b[1] + nz * h), (b[0] - ny * h, b[1] - nz * h), (a[0] - ny * h, a[1] - nz * h)]


def cyl_x(d, y, z, x0, x1, op, body, name):
    c("solid.cylinder", **f._op(dict(diameter=f"{fx(d)} mm", height=f"{fx(x1 - x0)} mm", base=[fx(x0), fx(y), fx(z)], axis=[1, 0, 0],
                                     operation=op, name=name), op, body))


def params(v):
    w = fs.widths(v)
    for name, expr, why in [
        ("leaf_t", f"{fs.T_LEAF} mm", "flexure leaf thickness: 2 perimeters of 0.45 at the 0.4 nozzle (PLA strain at +-20 deg, flexsway.py)"),
        ("leaf_L", f"{fx(v['L'])} mm", "free leaf length root to root (strain t*theta/(2L) for a mid-crossing cross-spring / single leaf)"),
        ("leaf_zone_x0", f"{fs.LEAF_X[0]} mm", "leaves start here: 0.5 behind the crank's B' boss / dorsal link sweep (x <= 16.0, scanned)"),
        ("leaf_gap_x", f"{fs.GAP_X} mm", "gap between separated leaves along the sway axis: their first layers bridge, sag room"),
        ("leaf_width_1", f"{fx(w[1])} mm", "total width (along X) of the leaves of orientation 1"),
        ("arm_in", f"{fx(v['ai'])} mm", "fork arms' inner |y|: their undersides (z -3.2) land on the pads at the sway stop"),
        ("arm_out", f"{fx(v['ao'])} mm", "fork arms' outer |y|"),
        ("sway_stop", f"{fs.SWAY} deg", "rigid sway stop (pads), the flexure is never the stop"),
    ]:
        c("parameters.add", name=name, expression=expr, comment=why)


def build(vn, pl, scan=False):
    """Commands for variant vn, placement pl. scan=True: fork-rigid and frame-rigid bodies without the leaves (collision
    scan input; the leaves are checked in 2D by verify_v5_flex)."""
    v = fs.variant(vn)
    f.cmds.clear()
    frame, fork = v5d_cmds()
    FR, FK = f"{vn}-{pl}_frame-flex_G", f"{vn}-{pl}_fork-flex_U"
    one = (pl == 'B' and not scan)
    desc = {'A': 'PLACEMENT A: FORK + FLEXURE + FOOT ONE PART, FOOT IN A FRAME SLOT + 2 PT 2.5X8',
            'B': 'PLACEMENT B: FORK, FLEXURE AND FRAME ONE PART'}[pl]
    c("document.metadata.set", values=dict(part_number=f"CONCEPT-FLEX-{vn}-{pl}", revision="-", project="articulated_finger",
                                           description=f"MASSING, V5D SWAY FLEXURE {vn} ({v['desc'].upper()}), {desc}"))
    params(v)
    # ---- frame: v5d's, minus the tower, pads and journal bore; zone cleared, flexure frame block joined
    frame = rename(drop_named(frame, '', FRAME_DROP), FR0, FR)
    f.cmds.extend(frame)
    zcut = min(v['zg'], -9.0)
    if zcut < -9.0:                             # the leaves root below the spine top (-9): clear the zone down to them
        box(X_ZONE, (-(v['ao'] + 0.5), v['ao'] + 0.5), (ZM + zcut, ZM + 25.0), "cut", FR, "FlexZoneClear")
    prism_yz(wz(frame_section(v)), X_ZONE[0], XB, "join", FR, "FlexFrameBlock")
    yfoot, zfb = foot_numbers(v)
    if pl == 'A' and not scan:
        box((X_ZONE[0], XB + 0.5), (-(yfoot + CLR), yfoot + CLR), (ZM + zfb - CLR, ZM + v['zg'] + 1.0), "cut", FR, "FootSlot")
        for s_, (ys, zs) in zip('np', screws(v)[0]):
            cyl_x(SCREW['pilot'], ys, ZM + zs, XB - SCREW['depth'], XB + 0.5, "cut", FR, f"FlangeScrewPilot_{s_}")
    # ---- fork: v5d's minus journal; arms + top block joined BEFORE the bridge is cut away (the cheeks then hang on
    # the outer ribs -> arms); MCP teardrops point -X, lobe undersides 45 deg. B: the fork is a body of the frame
    # component, combined with the frame after its leaves are on.
    fork = rename(drop_named(fork, FK0, FORK_DROP), FK0, FK)
    if one:
        fork = [x for x in fork if x['command'] != 'component.create']
        for x in fork:
            if x['command'] == 'component.activate':
                x['params']['component'] = FR
    else:
        c("component.activate", component=0)
    f.cmds.extend(fork)
    body = FK
    xe = XB + FLANGE if (pl == 'A' and not scan) else XB      # A prints on the flange's back: block + leaves reach it
    if v['ai'] > 11.0:                          # the wings first: they connect the block's arms to the ribs (below)
        for s_, sg in (('n', -1), ('p', 1)):
            ya, yo = 8.0, v['ai'] + 0.3
            prism_xy([(fs.LEAF_X[0], sg * ya), (17.99, sg * ya), (17.99 + (yo - ya), sg * yo), (fs.LEAF_X[0], sg * yo)],
                     ZM - CHK_R, ZM + CHK_R, "join", body, f"{FK}_wing_{s_}")
    prism_yz(wz(fork_section(v)), fs.LEAF_X[0], xe, "join", body, f"{FK}_flex_block")
    # v5d's bridge (x 18 .. 21.4, |y| <= 11) goes; the cheeks then hang on their outer ribs (y 8.2 .. 11)
    zc = (ZM - CHK_R - 0.1, ZM + CHK_R + 0.1)
    if v['ai'] <= 11.0:                         # arms at |y| 10 .. 12 take the ribs' ends
        box((17.99, 21.5), (-9.99, 9.99), zc, "cut", body, f"{FK}_bridge_removed")
    else:
        # arms further out (CW: 14): a wing joins rib and arm, its +X side 45 deg (printed +X down it grows out of the
        # arm); the bridge then goes over its full width except the wing, else its ends would start in mid-air
        xr, ya, yb = 17.99, 8.0, 11.1
        xw = xr + (yb - ya)
        prism_xy([(xr, -ya), (xr, ya), (xw, yb), (21.5, yb), (21.5, -yb), (xw, -yb)], *zc, "cut", body, f"{FK}_bridge_removed")
    for s_, sg in (('n', -1), ('p', 1)):
        ys = tuple(sorted((sg * (CHK[0] - 0.3), sg * (CHK[1] + 0.3))))
        f.teardrop_y(3.1, 0, ZM, *ys, body, f"{FK}_mcp_press_{s_}", apex=(-1, 0))
        yl = tuple(sorted((sg * (CHK[0] - 0.1), sg * 7.7)))          # the lobe layer (|y| 6.5 .. 7.6)
        xa, za, zb = LOBE_X[1] + 0.1, -CHK_R + 0.1, LOBE_Z - 0.1         # 45 deg from the cheek's underside down
        prism_xz([(xa, ZM + za), (xa, ZM + zb), (xa - (za - zb), ZM + zb)], *yl, "cut", body, f"{FK}_lobe_45_{s_}")
    if not scan:
        for k, (pg, pf) in enumerate(v['leaves'], start=1):
            for j, (xa, xb) in enumerate(v['xs'][k]):
                prism_yz(wz(leaf_rect(pg, pf)), xa, xe if xb >= XB - 1e-6 else xb, "join", body, f"{FK}_leaf_{k}_{j}")
    if pl == 'A' and not scan:
        box((fs.LEAF_X[0], xe), (-yfoot, yfoot), (ZM + zfb, ZM + v['zg']), "join", body, f"{FK}_foot")
        sc, boxes = screws(v)
        for i, (y0, y1, z0, z1) in enumerate(boxes):
            box((XB, XB + FLANGE), (y0, y1), (ZM + z0, ZM + z1), "join", body, f"{FK}_flange" + (f"_ear" if i else ""))
        for s_, (ys, zs) in zip('np', sc):
            cyl_x(SCREW['clear'], ys, ZM + zs, XB - 0.1, XB + FLANGE + 0.1, "cut", body, f"{FK}_flange_screw_{s_}")
    if one:
        c("solid.combine", target=FR, tools=[FK], operation="join", name="FlexForkIntoFrame")
    c("component.activate", component=0)
    return list(f.cmds), dict(FR=FR, FK=FK, one=one, yfoot=yfoot, zfb=zfb, v=v)


def name(vn, pl):
    return f"{vn}_{pl}_{PLACEMENTS[pl]}"


SCAN_DIR = os.path.join(f.ROOT, '.agent-state', 'flex_sway')


def write_all():
    """The six massing scripts (cad/) and, per variant, a scan script (fork-rigid + frame-rigid, no leaves) in
    .agent-state/flex_sway/ (not part of the concept: input of verify_v5_flex's collision checks)."""
    out = {}
    for vn in fs.VARIANTS:
        cm, info = build(vn, 'B', scan=True)
        os.makedirs(SCAN_DIR, exist_ok=True)
        p = os.path.join(SCAN_DIR, f'{vn}_scan.json')
        txt = json.dumps(cm, indent=1)
        if not os.path.exists(p) or open(p).read() != txt:
            open(p, 'w').write(txt)
        out[(vn, 'scan')] = (p, len(cm), info)
        for pl in PLACEMENTS:
            cm, info = build(vn, pl)
            p = os.path.join(f.ROOT, CDIR, 'cad', name(vn, pl) + '.json')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            txt = json.dumps(cm, indent=1)
            if not os.path.exists(p) or open(p).read() != txt:
                open(p, 'w').write(txt)
            out[(vn, pl)] = (p, len(cm), info)
    return out


if __name__ == '__main__':
    for k, (p, n, info) in write_all().items():
        print(k, os.path.relpath(p, f.ROOT), n, 'steps')
