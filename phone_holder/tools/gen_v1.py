"""Generate phone_holder v1 (PHON-9001): snap-in holder PHON-0001 for a bare iPhone SE (2nd gen) with two printed
1/4"-20 UNC tripod threads (landscape: under the left long side; portrait: under the bottom end).

    python3 phone_holder/tools/gen_v1.py         # writes phone_holder/v1_se2-clamp/cad/PHON-9001_assy-phone-holder-se2.json
    tools/build.sh phone_holder/v1_se2-clamp     # or solidcraft-cli run <json> --save <sc>
    python3 phone_holder/tools/verify_v1.py      # checks -> cad/PHON-9001_assy-phone-holder-se2.verify.log

Phone data: se2.py (Apple dimensional drawing, ADG 2020 section 40.9).  Frame: se2.py (x right seen from the screen,
y to the top end, z out of the screen, z = 0 on the back glass).

How it holds the phone (why this layout):
- LEFT jaw (volume side) is rigid: a wall with a lip whose underside follows the phone's edge section (detail E) 0.2 off,
  reaching 1.2 mm over the front edge, from the bottom end up to 3 mm below the (-) volume key.
- RIGHT jaw is a snap rail: wall + lip (30 deg lead-in) on a U spring (wall -> foot -> rib hanging from the back
  plate 10 mm behind the phone).  The phone goes in left edge first under the rigid lip, then the right edge is pressed
  down; the rail springs out 1.2 mm and back.  All its bending is about the long axis, so the strain lies in the layer
  plane when the part prints standing on its bottom end.  It stops 39 mm below the side key (SIM tray and side key free).
- Corner cups (bottom left, bottom right on the rail, top left) stop the phone along its length; the top-right corner
  (rear camera + flash) is left completely open.  The bottom end is open between the cups: Lightning port, mics and
  speaker holes free.
- Mounts (user: tripod / RealSense D435 mini-tripod stud, 1/4"-20 UNC): two blocks BEHIND the phone, so nothing covers
  the port or the keys: a landscape block whose left face is flush with the holder's left side, 4.5 below mid-length
  (Y_LAND: combined CoM over the screw), and a portrait block whose bottom face is flush with the holder's bottom end, centred on its width.  Each
  face is >= 27 x 27 mm flat (bearing >= D25) with a modelled 1/4"-20 UNC-2B thread from the face (0.5 lead-in only),
  11 mm long, printed with FDM clearance.
Print: standing on the bottom end (portrait face on the bed): the portrait thread is vertical; the landscape thread is
horizontal (no orientation makes both vertical: they are 90 deg apart).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import parts  # noqa: E402
import se2 as P  # noqa: E402

VDIR = 'phone_holder/v1_se2-clamp'
REV = 'X1'
PROJECT = 'phone_holder'
ASSY = 'PHON-9001'
HOLDER = 'PHON-0001'
ENVELOPE = 'PHONE_SE2_ENVELOPE'      # reference body (bare phone, conservative stepped envelope), not printed

# ------------------------------------------------------------------ design values (name: value, intent)
V = dict(
    clr_side=0.25,     # phone outline to the jaw walls (x), per side
    clr_lip=0.20,      # normal gap between the phone's edge section and the lip underside
    clr_end=0.30,      # phone end to the corner cups (y), per end
    lip_over=1.20,     # lip reaches this far in from the phone outline over the front edge
    lip_top=0.80,      # lip top above the cover glass plane
    wall_t=1.80,       # jaw / rail / cup wall thickness (4 perimeters)
    plate_t=2.40,      # back plate thickness
    cup_r=8.00,        # corner-cup radius before clearance: smaller than the phone's ~9 (est.) so any corner R >= 8 fits
    cup_h=4.50,        # corner-cup wall top above the back glass (past the mid-plane 3.655)
    cup_end_x=25.50,   # bottom cups start this far from the centre line (holes end at 23.38 + 0.725)
    key_margin=3.00,   # jaws stop this far short of a key
    rail_top=-10.0,    # snap rail top end y (sets the snap force; well below the side key)
    rail_root=10.0,    # rail spring root depth behind the back glass
    rib_x=28.60,       # rail rib inner face x
    leadin=30.0,       # rail lip lead-in, deg from the push direction
    mount_face=27.0,   # mount face size (>= 25 bearing + 1 each side)
    thread_len=11.0,   # printed thread length from the face (>= 8 required; tripod studs ~4.5..6.5 do not bottom)
    block_d=14.0,      # mount block depth along the screw (thread 11 + drill tip 1.5 + floor)
    thr_clr=0.15,      # FDM clearance on the printed thread profile (radial)
    thr_ch=0.50,       # lead-in chamfer at the thread mouth (radial = axial at 45 deg), <= 0.5 required
    spine_x=3.0,       # right edge of the plate strip that carries the top-left cup (flash 114 deg cone at the plate: x >= 5.0)
    spine_w=5.0,       # spine rib width behind the plate (x), stiffens the top-left cup tower in print
    spine_d=12.0,      # spine rib depth behind the back glass (z)
)
P_COMMENTS = dict(
    clr_side='phone outline to jaw wall, per side (NEEDS PRINT TEST)',
    clr_lip='normal gap phone edge section (Apple detail E) to lip underside (NEEDS PRINT TEST)',
    clr_end='phone end to corner cups, per end (NEEDS PRINT TEST)',
    lip_over='lip overlap over the front edge from the outline (active area is 4.4 in from the outline)',
    lip_top='lip top above the cover glass',
    wall_t='jaw, rail and cup wall thickness (4 perimeters)',
    plate_t='back plate thickness',
    cup_r='corner cup radius before clearance (phone plan radius ~9, not dimensioned by Apple: NEEDS CHECK)',
    cup_h='corner cup height above the back glass (mid-plane 3.655)',
    cup_end_x='bottom cups start this far from the centre line (bottom holes end at 24.1)',
    key_margin='jaws stop this far short of a side key',
    rail_top='snap rail top end y (snap force; below the side key and SIM tray)',
    rail_root='snap rail spring root depth behind the back glass',
    rib_x='snap rail rib inner face x',
    leadin='rail lip lead-in angle from the push direction (deg)',
    mount_face='tripod mount face size (flat bearing >= D25)',
    thread_len='printed 1/4-20 UNC thread length from the face (>= 8 so a long stud does not bottom out)',
    block_d='mount block depth along the screw',
    thr_clr='radial FDM clearance on the printed thread (NEEDS PRINT TEST)',
    thr_ch='thread mouth lead-in chamfer (<= 0.5 so a short stud engages fully)',
    spine_x='right edge x of the plate strip carrying the top-left cup (clear of the flash 114 deg cone)',
    spine_w='spine rib width (x): print tower above the plate cross-section >= (height/5)^2 (audit slender rule)',
    spine_d='spine rib depth behind the back glass',
)

# ------------------------------------------------------------------ derived geometry (phone frame)
HW = P.W / 2                                  # 33.635
HL = P.L / 2                                  # 69.22
XI = HW + V['clr_side']                       # 33.885 wall inner face |x|
XO = XI + V['wall_t']                         # 35.685 outer face |x|
YI = HL + V['clr_end']                        # 69.52 cup inner face |y|
YO = YI + V['wall_t']                         # 71.32 holder ends |y|
ZB = -V['plate_t']                            # -2.4 plate back face
Z_LIP = P.T + V['lip_top']                    # 8.11 lip top
R_CUP = V['cup_r'] + V['clr_end']             # 8.3 pocket corner radius
X_TIP = HW - V['lip_over']                    # 32.435 lip tip |x|
# jaw ends from the keys [D]
Y_LEFT_TOP = round(HL - P.VOL_DN[1] - V['key_margin'], 2)     # 13.74: 3 below the (-) volume key's low end
Y_RIGHT_TOP = V['rail_top']
assert Y_RIGHT_TOP < HL - P.SIM[1] - V['key_margin'], 'rail reaches the SIM tray'
Y_CUP_TL = 58.5                               # top-left cup side wall start (ring switch top end at y 51.66)
assert Y_CUP_TL > HL - P.RING[0] + V['key_margin']
Z_ROOT = -V['rail_root']                      # -10
PLATE_RX = 31.5                               # plate edge on the rail side (slot to the rail wall 2.385)
# mount blocks
MF = V['mount_face']
Z_MC = ZB - MF / 2 - 0.0                      # -15.9 mount axis height (centre of the 27 face below the plate)
Z_MB = ZB - MF                                # -29.4 block back face
Y_LAND = -4.5                                 # landscape mount 4.5 below mid-length: puts the combined CoM (phone 148 g + holder ~30 g, whose blocks sit low) over the screw axis
X_PORT = 0.0                                  # portrait mount on the phone's mid-width


def land_block_yz():
    """landscape block section (y, z): face 27 high, centred on Y_LAND, 45 deg underside from the plate so it prints
    without support standing on the bottom end; the D25 bearing circle + 0.5 stays inside"""
    r = 12.5 + 0.5
    yt = Y_LAND + MF / 2
    # 45 deg line y + z = k tangent (distance r) below the circle centre (Y_LAND, Z_MC)
    k = Y_LAND + Z_MC - r * math.sqrt(2)
    ya = k - ZB                                     # where it meets the plate back face
    yb = k - Z_MB                                   # where it meets the block back face
    return [(yt, ZB + 0.3), (yt, Z_MB), (yb, Z_MB), (ya, ZB), (ya, ZB + 0.3)]


def fx(v, n=4):
    return round(float(v), n)


def lip_underside():
    """lip underside / jaw inner face as (u, h) from the mid-plane offset point out to the lip tip (u = lip_over)"""
    off = P.offset_section(V['clr_lip'])
    pts = []
    for (u0, h0), (u1, h1) in zip(off, off[1:]):
        pts.append((u0, h0))
        if u1 >= V['lip_over']:
            t = (V['lip_over'] - u0) / (u1 - u0)
            pts.append((V['lip_over'], h0 + t * (h1 - h0)))
            break
    return pts


def jaw_xz(side):
    """jaw section (x, z), side -1 = left rigid jaw, +1 = right snap rail; CCW not required (sketch closes it)"""
    under = lip_underside()
    z_tip = P.H_HALF + under[-1][1]                # lip underside height at the tip
    # inner face from the plate to the mid-plane, then the offset edge section out to the tip
    inner = [(XI, 0.0), (XI, P.H_HALF)] + [(HW - u, P.H_HALF + h) for u, h in under]
    if side < 0:
        ch = 0.5                                    # small 45 deg lead-in on the rigid lip tip (phone rotates in)
        top = [(X_TIP, Z_LIP - ch), (X_TIP + ch, Z_LIP), (XO - 0.6, Z_LIP), (XO, Z_LIP - 0.6), (XO, ZB)]
        base = [(XI - 1.0, ZB), (XI - 1.0, 0.0)]    # overlap 1 mm into the plate
        pts = base + inner + top
    else:
        flat = 0.4
        z1 = z_tip + flat
        dx = (Z_LIP - z1) * math.tan(math.radians(V['leadin']))
        top = [(X_TIP, z1), (X_TIP + dx, Z_LIP), (XO - 0.6, Z_LIP), (XO, Z_LIP - 0.6), (XO, Z_ROOT)]
        spring = [(V['rib_x'], Z_ROOT), (V['rib_x'], ZB + 0.3), (V['rib_x'] + V['wall_t'], ZB + 0.3),
                  (V['rib_x'] + V['wall_t'], Z_ROOT + V['wall_t']), (XI, Z_ROOT + V['wall_t'])]
        inner = [(XI, Z_ROOT + V['wall_t'])] + inner[1:]
        pts = spring + inner + top
    return [(side * x, z) for x, z in pts], z_tip


def pocket(step=3.0):
    return P.rounded_rect(XI, YI, R_CUP, step)


def arc(cx, cy, r, a0, a1, step=3.0):
    n = max(2, int(abs(a1 - a0) / step) + 1)
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def cup_bottom(side):
    """bottom corner cup outline (x, y): box from cup_end_x to the outer face minus the pocket corner"""
    cx, cy = XI - R_CUP, -YI + R_CUP
    pts = [(V['cup_end_x'], -YO), (XO, -YO), (XO, -60.0), (XI, -60.0), (XI, cy)] + \
        arc(cx, cy, R_CUP, 0, -90) + [(V['cup_end_x'], -YI)]
    return [(side * x, y) for x, y in pts]


PSI_TL = 50.0                                   # top-left cup arc stops 50 deg round from the side (prints: <= 50 deg)


def cup_top_left():
    cx, cy = -XI + R_CUP, YI - R_CUP
    a_end = 180.0 - PSI_TL
    e = arc(cx, cy, R_CUP, 180.0, a_end)
    return [(-XO, Y_CUP_TL), (-XI, Y_CUP_TL), (-XI, cy)] + e + [(e[-1][0], YO), (-XO, YO)]


def plate_xy():
    ch0 = 22.3                                  # bottom-right 45 deg chamfer: 1.0 slot to the rail's cup
    return [(-XO, -YO), (ch0, -YO), (PLATE_RX, -YO + PLATE_RX - ch0), (PLATE_RX, Y_LEFT_TOP),
            (V['spine_x'], Y_LEFT_TOP), (V['spine_x'], YO), (-XO, YO)]


# no window in the back plate: with one, the two side columns beside it each print as a slender tower (audit rule,
# 2026-12-25); a solid plate costs ~2 g and supports the whole back glass


class Script:
    def __init__(self):
        self.cmds = []
        self.body = None

    def c(self, command, **params):
        self.cmds.append({"command": command, "params": params})

    def tgt(self, p, op):
        p.update({"body_name": self.body} if op == "new" else {"targets": [self.body]})
        return p

    def box(self, name, x, y, z, op):
        self.c("solid.box", **self.tgt(dict(length=f"{fx(x[1] - x[0])} mm", width=f"{fx(y[1] - y[0])} mm",
                                            height=f"{fx(z[1] - z[0])} mm",
                                            center=[fx((x[0] + x[1]) / 2), fx((y[0] + y[1]) / 2),
                                                    fx((z[0] + z[1]) / 2)], operation=op, name=name), op))

    def prism(self, name, plane, offset, pts, dist, op):
        """plane XY: (x, y) extruded +Z from z=offset; YZ: (y, z) extruded +X from x=offset;
        XZ: (x, z) given as world, sketch (x, -z), extruded +Y from y=offset."""
        self.c("sketch.create", plane=plane, offset=f"{fx(offset)} mm", name=f"{name}_sk")
        if plane == 'XZ':
            pts = [(a, -b) for a, b in pts]
        clean = []
        for p in pts:
            q = [fx(p[0]), fx(p[1])]
            if not clean or (abs(q[0] - clean[-1][0]) > 1e-3 or abs(q[1] - clean[-1][1]) > 1e-3):
                clean.append(q)
        if abs(clean[0][0] - clean[-1][0]) < 1e-3 and abs(clean[0][1] - clean[-1][1]) < 1e-3:
            clean.pop()
        self.c("sketch.line", points=clean, closed=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self.tgt(dict(distance=f"{fx(dist)} mm", operation=op, name=name), op))


def mounts():
    """(name, mouth point, axis, wall point for the thread pick) of the two 1/4-20 holes"""
    r = 2.5527                                       # solid.hole's 1/4-20 UNC tap drill radius (#7, H28)
    return [('Portrait', (X_PORT, -YO, Z_MC), (0, 1, 0), (X_PORT, -YO + 5.0, Z_MC - r)),
            ('Landscape', (-XO, Y_LAND, Z_MC), (1, 0, 0), (-XO + 5.0, Y_LAND, Z_MC - r))]


def holder(s):
    s.body = parts.fname(HOLDER)
    s.c("component.create", name=s.body, activate=True, grounded=True)
    s.prism("Plate", "XY", ZB, plate_xy(), V['plate_t'], "new")
    jl, _ = jaw_xz(-1)
    s.prism("JawLeft", "XZ", -YO, jl, Y_LEFT_TOP + YO, "join")
    jr, _ = jaw_xz(+1)
    s.prism("RailRight", "XZ", -YO, jr, Y_RIGHT_TOP + YO, "join")
    s.prism("CupBottomLeft", "XY", ZB, cup_bottom(-1), V['cup_h'] - ZB, "join")
    s.prism("CupBottomRight", "XY", Z_ROOT, cup_bottom(+1), V['cup_h'] - Z_ROOT, "join")
    s.prism("CupTopLeft", "XY", ZB, cup_top_left(), V['cup_h'] - ZB, "join")
    # 45 deg lower end of the top-left cup above the plate (prints standing on the bottom end)
    s.prism("CupTopLeftSlope", "YZ", -XO - 0.5, [(Y_CUP_TL - 0.1, -0.01), (Y_CUP_TL + V['cup_h'] + 0.2, V['cup_h'] + 0.2),
                                                 (Y_CUP_TL - 0.1, V['cup_h'] + 0.2)], XO - XI + 4.0, "cut")
    s.box("SpineRib", (-XO, -XO + V['spine_w']), (Y_LAND + MF / 2, YO), (-V['spine_d'], ZB + 0.3), "join")
    # mount blocks
    s.box("BlockPortrait", (X_PORT - MF / 2, X_PORT + MF / 2), (-YO, -YO + V['block_d']), (Z_MB, ZB + 0.3), "join")
    s.prism("BlockLandscape", "YZ", -XO, land_block_yz(), V['block_d'], "join")
    for name, mouth, axis, wall in mounts():
        s.c("solid.hole", position=[fx(v) for v in mouth], direction=list(axis), thread="1/4-20 UNC",
            depth=f"{V['thread_len']} mm", targets=[s.body], name=f"Hole{name}")
        s.c("solid.thread", face=[fx(v) for v in wall], designation="1/4-20 UNC-2B", modeled=True,
            clearance=f"{V['thr_clr']} mm", to_bottom=True, tip="start", chamfer_depth=f"{V['thr_ch']} mm",
            **{"from": [fx(v) for v in mouth]}, name=f"Thread{name}")


def envelope_levels(du=0.05, u_fine=1.6):
    """slab heights: inset steps <= du up to u_fine (where lips and walls are), then two coarse slabs to the flat"""
    us = [du * k for k in range(int(round(u_fine / du)) + 1)] + [P.PROFILE[3][0]]
    return [round(P.height_at(u), 4) for u in us] + [P.H_HALF]


def envelope(s):
    """bare-phone envelope, conservative: slabs whose plan inset is the smallest over each slab (never inside the
    real phone) + camera turret + the side keys as boxes (their protrusion)"""
    s.c("component.activate", component=0)
    s.body = ENVELOPE
    hs = envelope_levels()
    first = True
    for k, (h0, h1) in enumerate(zip(hs, hs[1:])):
        u = P.inset_at(h0)
        for sgn, tag in ((1, 'F'), (-1, 'B')):
            z0 = P.H_HALF + (h0 if sgn > 0 else -h1)
            s.prism(f"Env{tag}{k}", "XY", z0, P.rounded_rect(HW - u, HL - u, max(P.R_PLAN - u, 0.5), 5.0), h1 - h0,
                    "new" if first else "join")
            first = False
    s.c("solid.cylinder", diameter=f"{P.CAM['turret_d']} mm", height=f"{P.CAM['turret_h'] + 0.3} mm",
        base=[fx(P.CAM['x']), fx(P.CAM['y']), fx(-P.CAM['turret_h'])], axis="Z", operation="join",
        targets=[s.body], name="EnvCamTurret")
    for name, side, (a, b) in (('Ring', -1, P.RING), ('VolUp', -1, P.VOL_UP), ('VolDn', -1, P.VOL_DN),
                               ('SideBtn', 1, P.SIDE_BTN)):
        x = (HW - 0.3, HW + P.KEY_OUT) if side > 0 else (-HW - P.KEY_OUT, -HW + 0.3)
        s.box(f"EnvKey{name}", x, (HL - b, HL - a), P.KEY_Z, "join")


def build(write=True):
    s = Script()
    reg = parts.register()
    s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                             revision=REV, project=PROJECT))
    for k, v in V.items():
        unit = 'deg' if k == 'leadin' else 'mm'
        s.c("parameters.add", name=k, expression=f"{v} {unit}", comment=P_COMMENTS[k])
    holder(s)
    s.c("component.activate", component=0)
    s.c("component.metadata.set", component=parts.fname(HOLDER), part_number=HOLDER,
        description=reg[HOLDER]['Description'], revision=REV, bom_type="normal")
    for ext in ('step', 'stl', '3mf'):
        p = dict(path=f"{VDIR}/exports/{parts.export(HOLDER, REV, ext)}", bodies=[parts.fname(HOLDER)])
        if ext != 'step':
            p['quality'] = 'fine'
        s.c(f"file.export_{ext}", **p)
    envelope(s)
    s.c("component.activate", component=0)
    if not write:
        return s.cmds
    path = os.path.join(ROOT, VDIR, 'cad', f"{parts.fname(ASSY)}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(s.cmds, fh, indent=1)
        fh.write('\n')
    return path


if __name__ == '__main__':
    print(build())
