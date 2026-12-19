"""Generate the desk display v1 (tilted puck) assembly script DESK-9001.

    python3 desk_display/tools/gen_v1.py           # writes desk_display/v1_tilted-puck/cad/DESK-9001_assy-desk-display-puck.json
    solidcraft-cli run desk_display/v1_tilted-puck/cad/DESK-9001_assy-desk-display-puck.json \
        --save desk_display/v1_tilted-puck/cad/DESK-9001_assy-desk-display-puck.sc
    python3 desk_display/tools/verify_v1.py        # checks -> cad/DESK-9001.verify.log

Parts (all printed, no fasteners):
  DESK-0001 bezel-puck       round shell: lip in front of the display glass, bore for the board, snap groove, USB notch
  DESK-0002 back-cover-puck  disc that snaps into the bezel (3 in-plane arms), presses the board forward with 3 ribs,
                             2 pin holes for BOOT / RESET
  DESK-0003 base-tilt-25     wedge base: socket that holds the puck tilted back TILT, USB-C plug pocket down to a
                             dovetail channel in the bottom (cable exit at the back = module interface rail),
                             ballast bore (coins / steel discs), 4 bump-on pockets

Frames: the puck parts are drawn in the puck frame P (board.py), exported there, then moved to the desk frame W
(Z up, -Y toward the viewer, origin on the desk under the puck centre).  The board STEP is placed V -> P -> W.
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
import board as B  # noqa: E402

VDIR = 'desk_display/v1_tilted-puck'
REV = 'X1'
PROJECT = 'desk_display'
ASSY, BEZEL, COVER, BASE = 'DESK-9001', 'DESK-0001', 'DESK-0002', 'DESK-0003'

# ----------------------------------------------------------------------------- parameters (design intent in comments)
P = dict(
    fit_clr=(0.2, 'radial play board / display in the bezel bore (NEEDS PRINT TEST)'),
    wall=(1.8, 'bezel wall outside the snap groove (4 perimeters)'),
    lip_t=(B.LIP_T, 'bezel lip in front of the display glass: glass recessed this much (<= 1 so a finger reaches the edge)'),
    win_d=(33.6, 'lip window at the glass: active area 32.4 + 2 x 0.6 margin (display offset 0.13 + play 0.2)'),
    win_ch=(0.8, '45 deg chamfer of the window toward the front (viewing cone > 56 deg)'),
    puck_r=(22.0, 'outer radius of the puck (USB-C mouth at r 21.6)'),
    puck_d=(9.7, 'puck depth: bezel front to back-cover back'),
    cov_t=(2.0, 'back cover thickness'),
    cov_clr=(0.2, 'radial gap back cover rim / bezel bore'),
    grv_z0=(-9.35, 'snap groove back face (catch face, P z): barbs sit on it'),
    grv_w=(1.5, 'snap groove width along the axis (barb 1.2 + 0.3 play toward the front)'),
    grv_d=(0.6, 'snap groove depth into the wall (barb catch 0.5 + 0.1)'),
    arm_t=(1.2, 'snap arm radial thickness'),
    arm_slot=(0.6, 'slot behind / at the end of each snap arm'),
    arm_len=(10.0, 'snap arm length along the rim (root to free end)'),
    barb_h=(0.7, 'barb radial height above the cover rim (0.2 gap + 0.5 catch)'),
    barb_len=(3.0, 'barb length along the rim at the free end'),
    barb_ax=(1.2, 'barb thickness along the axis'),
    rib_d=(2.4, 'press rib diameter'),
    rib_r=(15.5, 'press rib radius from the display axis (component-free spots, from the STEP)'),
    rib_pre=(0.15, 'rib preload into the PCB back (cover bends; removes rattle; NEEDS PRINT TEST)'),
    pin_d=(1.8, 'BOOT / RESET paperclip hole (paperclip 0.9 - 1.2)'),
    tube_d=(4.0, 'guide tube around the paperclip hole'),
    tube_gap=(0.5, 'guide tube end to the switch plunger top'),
    usb_w=(18.0, 'USB notch / plug pocket width: plug overmould 12 (NEEDS CHECK) + 0.5 + 2 x 2.5 lanes for the SH1.0 lead'),
    usb_wall=(1.82, 'wall between the plug pocket and the base front face'),
    usb_h=(7.6, 'plug pocket height across: overmould 7 (NEEDS CHECK) + 0.6'),
    plug_l=(22.0, 'USB-C plug overmould + strain relief length beyond the receptacle mouth (NEEDS CHECK)'),
    bend_z=(6.0, 'lowest plug point above the desk: room for the cable bend into the channel'),
    tilt=(25.0, 'display tilted back from vertical (deg)'),
    sock_clr=(0.3, 'radial play puck / base socket'),
    sock_gap=(0.05, 'drawn gap puck back / socket floor (designed contact: the puck leans on it)'),
    base_w=(54.0, 'base width'),
    base_back=(42.0, 'back face of the base block, y from the puck centre'),
    tail_end=(85.0, 'rear end of the flat tail (rear feet = tipping edge for a tap into the display; see verify)'),
    tail_t=(7.5, 'tail plate thickness (dovetail channel 5 + 2.5 roof)'),
    base_round=(8.0, 'radius of the base back corners and top-back edge'),
    dt_w0=(18.0, 'dovetail channel width at the bottom face (mouth)'),
    dt_w1=(24.0, 'dovetail channel width at its roof'),
    dt_h=(5.0, 'dovetail channel height'),
    bal_d=(26.0, 'ballast bore (coins / steel discs <= 25.8)'),
    bal_len=(33.0, 'ballast bore depth from the block back face (stops 3 mm short of the socket floor)'),
    foot_d=(8.4, 'bump-on pocket (8 mm self-adhesive bump-on feet)'),
    foot_dep=(0.8, 'bump-on pocket depth'),
    bed_ch=(0.5, 'bed-edge chamfer (elephant foot)'),
)
V = {k: v[0] for k, v in P.items()}
DEG = math.pi / 180
S, C = math.sin(V['tilt'] * DEG), math.cos(V['tilt'] * DEG)

# ---- derived numbers (all from the parameters above + board.py)
R_BORE = B.PCB_R + V['fit_clr']                       # 18.96 about the PCB centre
BC = B.PCB_C_P                                        # (0.015, 0.133) board circle centre in P
R_COV = R_BORE - V['cov_clr']                         # 18.76
Z_BACK = -V['puck_d']                                 # -9.7
Z_COV_IN = Z_BACK + V['cov_t']                        # -7.7
R_GRV = R_BORE + V['grv_d']                           # 19.56
USB_ZC = B.USB_P[2]                                   # -5.72 port centre
USB_Z0, USB_Z1 = USB_ZC - 3.5 - 0.3, -V['usb_wall']  # pocket z_P: 0.3 behind the 7 mm plug envelope .. usb_wall from the front (-9.52 .. -1.82)
# puck centre height: lowest plug point (y_P -(mouth + plug_l), z_P centre - 3.5) at bend_z above the desk
Y_PLUG_END = B.USB_P[1] - V['plug_l']
HC = math.ceil(V['bend_z'] - (Y_PLUG_END * C + (USB_ZC - 3.5) * S))
H_TOP = round(HC + (Z_BACK - V['sock_gap']) * S, 3)   # base top = socket floor centre height
ARMS = [(53.0, 'A1'), (196.0, 'A2'), (310.0, 'A3')]   # arm roots (deg, P, about BC); free end at root + arm_len
RIBS = [0.0, 90.0, 180.0]                             # rib angles (deg, P, about the display axis)
TUBE_SIDE = {'Key3': 'K3', 'Key4': 'K4'}


def fx(v, n=4):
    return round(float(v), n)


def p2w(p):
    """P -> W (desk) point."""
    x, y, z = p
    return (x, S * y - C * z, C * y + S * z + HC)


def p2w_dir(d):
    x, y, z = d
    return (x, S * y - C * z, C * y + S * z)


M_P2W = [[1, 0, 0, 0], [0, S, -C, 0], [0, C, S, HC]]
M_V2W = B.matmul(M_P2W, B.M_V2P)


class Script:
    def __init__(self):
        self.cmds = []
        self.body = None

    def c(self, command, **params):
        self.cmds.append({"command": command, "params": params})

    def tgt(self, p, op):
        p.update({"body_name": self.body} if op == "new" else {"targets": [self.body]})
        return p

    def cyl(self, name, d, h, base, axis, op):
        self.c("solid.cylinder", **self.tgt(dict(diameter=f"{fx(d)} mm", height=f"{fx(h)} mm",
                                                 base=[fx(v) for v in base], axis=[fx(v, 9) for v in axis] if
                                                 isinstance(axis, (list, tuple)) else axis, operation=op, name=name), op))

    def cone(self, name, d0, d1, h, base, axis, op):
        self.c("solid.cone", **self.tgt(dict(diameter=f"{fx(d0)} mm", top_diameter=f"{fx(d1)} mm",
                                             height=f"{fx(h)} mm", base=[fx(v) for v in base], axis=axis,
                                             operation=op, name=name), op))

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
            if not clean or q != clean[-1]:
                clean.append(q)
        if clean[0] == clean[-1]:
            clean.pop()
        self.c("sketch.line", points=clean, closed=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self.tgt(dict(distance=f"{fx(dist)} mm", operation=op, name=name), op))


def arc(cx, cy, r, a0, a1, n=None):
    n = n or max(4, int(abs(a1 - a0) / 3) + 1)
    return [(cx + r * math.cos((a0 + (a1 - a0) * i / n) * DEG), cy + r * math.sin((a0 + (a1 - a0) * i / n) * DEG))
            for i in range(n + 1)]


def sector(cx, cy, r0, r1, a0, a1):
    return arc(cx, cy, r1, a0, a1) + arc(cx, cy, r0, a1, a0)


def arm_angles(root):
    rm = R_COV - V['arm_t'] / 2
    span = V['arm_len'] / rm / DEG
    end = root + span
    barb0 = end - V['barb_len'] / R_COV / DEG
    return span, end, barb0


# ----------------------------------------------------------------------------- parts
def bezel(s):
    s.body = parts.fname(BEZEL)
    s.c("component.create", name=s.body, activate=True)
    s.cyl("BezelShell", 2 * V['puck_r'], V['puck_d'], (0, 0, Z_BACK), "Z", "new")
    s.c("solid.chamfer", edges=[[V['puck_r'], 0, 0]], distance="1.0 mm", body=s.body, name="BezelFrontChamfer")
    s.cyl("BezelBore", 2 * R_BORE, V['puck_d'] - V['lip_t'] + 0.1, (BC[0], BC[1], Z_BACK - 0.1), "Z", "cut")
    s.cyl("BezelWindow", V['win_d'], V['lip_t'] + 0.2, (0, 0, -V['lip_t'] - 0.1), "Z", "cut")
    s.cone("BezelWindowChamfer", V['win_d'], V['win_d'] + 2 * V['win_ch'] + 0.2, V['win_ch'] + 0.1,
           (0, 0, -V['lip_t']), "Z", "cut")
    # USB tab notch: the PCB tab (y -0.09, 45 deg sides) + fit_clr, from the bore to the lip
    o = V['fit_clr'] * math.sqrt(2)
    tab_v = [(B.TAB_L1 - o - 9.0, 9.0), (B.TAB_L1 - o - (B.TAB_Y - V['fit_clr']), B.TAB_Y - V['fit_clr']),
             (B.TAB_L2 + o + (B.TAB_Y - V['fit_clr']), B.TAB_Y - V['fit_clr']), (B.TAB_L2 + o + 9.0, 9.0)]
    tab_p = [B.v2p(x, y)[:2] for x, y in tab_v]
    s.prism("BezelTabNotch", "XY", Z_BACK - 0.1, tab_p, V['puck_d'] - V['lip_t'] + 0.1, "cut")
    # USB-C plug + SH1.0 lead notch through the bottom wall
    s.box("BezelUsbNotch", (-V['usb_w'] / 2, V['usb_w'] / 2), (-V['puck_r'] - 1, -17.0), (Z_BACK - 0.1, USB_Z1), "cut")
    # snap groove (full ring) and the barb release holes
    s.cyl("BezelSnapGroove", 2 * R_GRV, V['grv_w'], (BC[0], BC[1], V['grv_z0']), "Z", "cut")
    for root, tag in ARMS:
        _, end, barb0 = arm_angles(root)
        a = (end + barb0) / 2 * DEG
        d = (math.cos(a), math.sin(a), 0)
        z = V['grv_z0'] + V['barb_ax'] / 2
        s.cyl(f"BezelRelease{tag}", 1.5, V['puck_r'] - R_BORE + 1.0,
              (BC[0] + (R_BORE - 0.5) * d[0], BC[1] + (R_BORE - 0.5) * d[1], z), list(d), "cut")


def cover(s):
    s.body = parts.fname(COVER)
    s.c("component.create", name=s.body, activate=True)
    s.cyl("CoverDisc", 2 * R_COV, V['cov_t'], (BC[0], BC[1], Z_BACK), "Z", "new")
    z_pcb = B.Z_PCB_BACK + V['rib_pre']
    for a in RIBS:
        x, y = V['rib_r'] * math.cos(a * DEG), V['rib_r'] * math.sin(a * DEG)
        s.cyl(f"CoverRib{int(a)}", V['rib_d'], z_pcb - Z_COV_IN + 0.3, (x, y, Z_COV_IN - 0.3), "Z", "join")
    for k, (x, y, zk) in B.KEYS_P.items():
        ztube = zk - V['tube_gap']
        s.cyl(f"CoverTube{TUBE_SIDE[k]}", V['tube_d'], ztube - Z_COV_IN + 0.3, (x, y, Z_COV_IN - 0.3), "Z", "join")
    for k, (x, y, zk) in B.KEYS_P.items():
        s.cyl(f"CoverPin{TUBE_SIDE[k]}", V['pin_d'], V['puck_d'], (x, y, Z_BACK - 0.1), "Z", "cut")
    rs0 = R_COV - V['arm_t'] - V['arm_slot']
    rs1 = R_COV - V['arm_t']
    for root, tag in ARMS:
        span, end, barb0 = arm_angles(root)
        # slot behind the arm (root .. end) + the end slot across the rim
        s.prism(f"CoverArmSlot{tag}", "XY", Z_BACK - 0.1,
                sector(BC[0], BC[1], rs0, rs1, root, end), V['cov_t'] + 0.2, "cut")
        w = V['arm_slot'] / R_COV / DEG
        s.prism(f"CoverArmEnd{tag}", "XY", Z_BACK - 0.1,
                sector(BC[0], BC[1], rs0, R_COV + 1.0, end, end + w), V['cov_t'] + 0.2, "cut")
        # barb: (r, z) profile with a 0.6 x 45 deg lead on its front (+Z) outer edge, revolved over the barb arc
        bend = end - 0.4                    # stop short of the end slot face (no coplanar faces in the union)
        am = (barb0 + bend) / 2
        z0, z1 = V['grv_z0'], V['grv_z0'] + V['barb_ax']
        r0, r1 = R_COV - 0.1, R_COV + V['barb_h']
        s.c("sketch.create", plane={"origin": [fx(BC[0]), fx(BC[1]), 0],
                                    "x_dir": [fx(math.cos(am * DEG), 9), fx(math.sin(am * DEG), 9), 0],
                                    "y_dir": [0, 0, 1]}, name=f"CoverBarb{tag}_sk")
        s.c("sketch.line", points=[[fx(r0), fx(z0)], [fx(r1), fx(z0)], [fx(r1), fx(z1 - 0.6)], [fx(r1 - 0.6), fx(z1)],
                                   [fx(r0), fx(z1)]], closed=True)
        s.c("sketch.finish")
        s.c("solid.revolve", **s.tgt(dict(axis="y", angle=f"{fx(bend - barb0)} deg", direction="symmetric",
                                          operation="join", name=f"CoverBarb{tag}"), "join"))


def base(s):
    s.body = parts.fname(BASE)
    s.c("component.create", name=s.body, activate=True, grounded=True)
    t = math.tan(V['tilt'] * DEG)
    yb, rr, w = V['base_back'], V['base_round'], V['base_w']
    prof = [(-HC * t, 0.0), (yb, 0.0)] + arc(yb - rr, H_TOP - rr, rr, 0, 90, 6) + [((H_TOP - HC) * t, H_TOP)]
    s.prism("BaseBlock", "YZ", -w / 2, prof, w, "new")
    s.c("solid.fillet", edges=[[w / 2, yb, H_TOP / 3], [-w / 2, yb, H_TOP / 3]], radius=f"{rr} mm", body=s.body,
        name="BaseBackCorners")
    # flat tail behind the block: moves the rear feet (tipping edge) back without much mass
    s.box("BaseTail", (-w / 2, w / 2), (yb - rr - 1.0, V['tail_end']), (0, V['tail_t']), "join")
    s.c("solid.fillet", edges=[[w / 2, V['tail_end'], V['tail_t'] / 2], [-w / 2, V['tail_end'], V['tail_t'] / 2]],
        radius=f"{rr} mm", body=s.body, name="BaseTailCorners")
    # socket for the puck (axis Z_P through the puck centre)
    zp = Z_BACK - V['sock_gap']
    s.cyl("BaseSocket", 2 * (V['puck_r'] + V['sock_clr']), 20.0, p2w((0, 0, zp)), list(p2w_dir((0, 0, 1))), "cut")
    # USB-C plug pocket: P box x +-usb_w/2, z_P USB_Z0 .. USB_Z1, from y_P -18 down through the bottom
    quad = [(-18.0, USB_Z0), (-18.0, USB_Z1), (-120.0, USB_Z1), (-120.0, USB_Z0)]
    s.prism("BasePlugPocket", "YZ", -V['usb_w'] / 2, [p2w((0, a, b))[1:] for a, b in quad], V['usb_w'], "cut")
    # dovetail channel in the bottom (cable exit to the back; module rail interface)
    y_front = ((V['dt_h'] - HC) * S - USB_Z1) / C     # pocket front wall at the channel roof: channel stays behind the front face
    dt = [(-V['dt_w0'] / 2, -0.1), (V['dt_w0'] / 2, -0.1), (V['dt_w1'] / 2, V['dt_h']), (-V['dt_w1'] / 2, V['dt_h'])]
    s.prism("BaseDovetail", "XZ", y_front, dt, V['tail_end'] - y_front + 0.5, "cut")
    # under the plug pocket the channel roof (x +-dt_w1/2) would hang 3 mm past the pocket side (x +-usb_w/2) with a
    # free edge (Bambu "floating cantilever"): open it and rise to the pocket width at 45 deg
    d = (V['dt_w1'] - V['usb_w']) / 2
    lead = [(-V['dt_w1'] / 2, -0.1), (V['dt_w1'] / 2, -0.1), (V['dt_w1'] / 2, V['dt_h']), (V['usb_w'] / 2, V['dt_h'] + d),
            (-V['usb_w'] / 2, V['dt_h'] + d), (-V['dt_w1'] / 2, V['dt_h'])]
    y_back = ((V['dt_h'] + d - HC) * S - USB_Z0) / C        # pocket back wall at the top of the lead
    y_fw = ((V['dt_h'] + d - HC) * S - USB_Z1) / C          # pocket front wall at the top of the lead (keeps usb_wall)
    s.prism("BaseChannelLead", "XZ", y_fw, lead, y_back - y_fw, "cut")
    # ballast bore (teardrop, tip up), from the back face
    zb = V['tail_t'] + 1.0 + V['bal_d'] / 2        # bore clears the tail top, so discs slide in from the back
    r = V['bal_d'] / 2
    tear = arc(0, zb, r, -45 - 180, 45, 40) + [(0, zb + r * math.sqrt(2))]
    s.prism("BaseBallast", "XZ", yb - V['bal_len'], tear, V['bal_len'] + 0.5, "cut")
    # bump-on pockets
    for i, (x, y) in enumerate([(-20, -14.0), (20, -14.0), (-20, V['tail_end'] - 7.0), (20, V['tail_end'] - 7.0)]):
        s.cyl(f"BaseFoot{i + 1}", V['foot_d'], V['foot_dep'] + 0.1, (x, y, -0.1), "Z", "cut")
    return y_front, zb


def build():
    s = Script()
    s.c("document.metadata.set", values=dict(part_number=ASSY, description=parts.register()[ASSY]['Description'],
                                             revision=REV, project=PROJECT))
    for k, (v, com) in P.items():
        s.c("parameters.add", name=k, expression=f"{v} {'deg' if k == 'tilt' else 'mm'}", comment=com)
    y_front, zb = base(s)
    s.c("component.activate", component=0)
    bezel(s)
    s.c("component.activate", component=0)
    cover(s)
    s.c("component.activate", component=0)
    s.c("file.insert_step", path=B.STEP, name=B.OCC)
    reg = parts.register()
    for pn in (BASE, BEZEL, COVER):
        s.c("component.metadata.set", component=parts.fname(pn), part_number=pn,
            description=reg[pn]['Description'], revision=REV, bom_type="normal")
    s.c("component.metadata.set", component=B.OCC, part_number='LIB-0031', description=reg['LIB-0031']['Description'],
        bom_type="purchased")
    # exports: puck parts in the puck frame (before the move), the base in the desk frame
    for pn in (BEZEL, COVER, BASE):
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(pn, REV, ext)}", bodies=[parts.fname(pn)])
            if ext != 'step':
                p['quality'] = 'fine'
            s.c(f"file.export_{ext}", **p)
    for pn in (BEZEL, COVER):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world",
            matrix=[[fx(v, 12) for v in row] for row in M_P2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{B.OCC}:1", space="world",
        matrix=[[fx(v, 12) for v in row] for row in M_V2W], move_grounded=True)
    path = os.path.join(ROOT, VDIR, 'cad', f"{parts.fname(ASSY)}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(s.cmds, fh, indent=1)
        fh.write('\n')
    return path, dict(HC=HC, H_TOP=H_TOP, y_front=y_front, zb=zb)


if __name__ == '__main__':
    p, d = build()
    print(p, d)
