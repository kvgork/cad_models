"""Generate the desk display v2h assembly script DESK-9009: v2g (DESK-9008) taped to the table: a minimal stand block
on a thin foot plate, and the STOP button module on a thin taped plate instead of the coin-tower foot.

    python3 desk_display/tools/gen_v2h.py          # writes desk_display/v2h_taped-minimal/cad/DESK-9009_assy-desk-display-puck-v2h.json
    tools/build.sh desk_display/v2h_taped-minimal  # or: solidcraft-cli run <json> --save <sc>
    python3 desk_display/tools/verify_v2h.py       # checks -> cad/DESK-9009.verify.log

Why (user 2026-12-30): "I want the stand block to be minimized, why is it so deep(large in Y)? I will stick it to the
table so it won't need to be that big. A bigger foot is okay but now thw whole structure is big".  Decisions (the user's
answers through the coordinator): the stand is stuck to the table (no tipping requirement, no ballast: no coin bores,
no bump-ons) on a wide thin foot plate for double-sided tape, printed as one part with the block; the STOP button box is
stuck too (a thin taped plate with the v2 dock replaces the coin-tower foot DESK-0020; DESK-0008 unchanged).

Parts:
  DESK-0022 stand-block-25-taped-plate  the v2g plain block (one 5-point prism: a rectangle with its front-top corner cut
                              by the display plane) cut down to what it needs: front face at y_front (just in front of
                              the plug + cable bend), back face st_back (wall behind the socket recess), the v2f/v2g
                              socket + recess unchanged, the plug slot OPEN TO THE FRONT (v2g's 2.9 mm strip in front of
                              the plug removed, so the plug and the puck with the plug in it go in and out with the stand
                              stuck down), the v2g cable slot (14 wide, roof 20.5) through the block and the foot plate
                              out of the back; a rounded plate_w x (plate_y1 - plate_y0) x plate_t foot plate.
  DESK-0023 button-plate-taped  v2f's foot without its coin tower and bump-ons: a dock bar (tail_t thick, the v2 channel
                              and latch pocket, same profile and box) on a bp_t plate for tape.
  DESK-0017 / 0018 / 0008     unchanged (gen_v2f.bezel / cover, gen_v2.btn_module).

Frames as v2f / v2g: puck frame P, desk frame W with the display centre at HC = 71 above W z 0 (gen_v2f.p2w, M_P2W).
The TABLE is at Z_TABLE = HC - disp_h (W): the foot plate's bottom. Nothing here edits gen_v2f / gen_v2g.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2c as C2  # noqa: E402
import gen_v2f as F  # noqa: E402
import gen_v2g as GG  # noqa: E402

VDIR = 'desk_display/v2h_taped-minimal'
REV = 'X1'
ASSY = 'DESK-9009'
STAND = 'DESK-0022'
BPLATE = 'DESK-0023'
BEZEL, COVER, BTNMOD = F.BEZEL, F.COVER, F.BTNMOD
PROJECT = F.PROJECT
V = G.V
S, C = G.S, G.C
TAN, DEG = F.TAN, G.DEG

# ----------------------------------------------------------------------------- parameters (design intent in comments)
PH = dict(
    disp_h=(72.0, 'display centre above the table: the R15 bend of the Ø4 cable from the 28 mm overmould needs 71.35 '
                  '(cable on the table, no force), + 0.65 margin; the tape under the plate only adds height (v2g: 72.7)'),
    plate_t=(2.5, 'stand foot plate thickness (one part with the block; 2.5 = 12 layers, stiff enough to spread the '
                  'tape load, prints flat)'),
    plate_w=(70.0, 'stand foot plate width (X): two tape lands 28 wide beside the 14 mm cable channel, each takes one '
                   '25 mm (1 in) strip of double-sided tape with 1.5 to spare'),
    plate_y0=(-30.0, 'stand foot plate front edge (W y): 11 in front of the block, a full-width front tape land'),
    plate_y1=(30.0, 'stand foot plate rear edge (W y): 12 behind the block; plate 60 deep, centred under the display'),
    plate_r=(5.0, 'stand foot plate corner radius (rounded corners: no sharp corner to start a peel or lift in print)'),
    y_front=(-19.0, 'stand block front face (W y): 1.2 in front of the plug overmould / cable bend (front-most -17.84), '
                    'so the plug and the bend stay between the slot side walls'),
    st_back=(18.0, 'stand block back face (W y): 1.9 wall behind the socket recess floor at the top edge (>= 1.8, '
                   '4 perimeters); the socket needs nothing further back'),
    plug_open=(10.0, 'plug slot opened to the front: the slot cut runs from its rear face (P z SLOT_Z[0]) to P z +10, '
                     'past the display plane (P z 0), so nothing of the stand is in front of the plug'),
    bp_x0=(-37.0, 'button plate left edge (module W x): left tape land 28 wide (channel mouth at x -9)'),
    bp_x1=(26.0, 'button plate right edge: 2 mm left of the button pod / arm (x 28); right tape land 17 wide'),
    bp_t=(2.5, 'button plate thickness outside the dock bar'),
    bp_dock_w=(32.0, 'button plate dock bar width (X), tail_t thick: the v2 channel (roof 24 wide) and latch pocket '
                     '(24.6 wide) with 3.7 walls'),
    bp_r=(5.0, 'button plate corner radius'),
)
VH = {k: v[0] for k, v in PH.items()}

# ---- table, cable (W)
Z_TABLE = round(F.HC - VH['disp_h'], 3)                    # -1.0: table plane under the stand plate (tape ignored)
PLATE_TOP = round(Z_TABLE + VH['plate_t'], 3)              # 1.5
CAB_D = F.VF['usb_cab_d']
CAB_R = F.VF['usb_cab_r']
HC_EXACT_TABLE = F.HC_EXACT - F.ZDESK                      # 71.35: exact display height above the desk for R15
E_YZ = F.E_YZ
R_MAX = (E_YZ[1] - (Z_TABLE + CAB_D / 2)) / (1 + S)        # largest bend that still lays the cable on the table
CMX = (E_YZ[0] + R_MAX * F.N_YZ[0], E_YZ[1] + R_MAX * F.N_YZ[1])
C15 = F.C15
CAB_GAP = 1.0


def roof_need(gap=CAB_GAP, n=200):
    """lowest cable slot roof keeping the Ø4 cable on every bend R15 .. R_MAX `gap` below it wherever the cable section
    is not fully inside the plug slot's P z band (as gen_v2g.roof_need, with this version's R_MAX)"""
    lo, hi = F.SLOT_Z
    m = CAB_D / 2 + gap
    need = 0.0
    for k in range(11):
        R = CAB_R + k * (R_MAX - 0.02 - CAB_R) / 10
        for y, z in F.cable_arc(R, n):
            pz = F.w2p((0.0, y, z))[2]
            if lo + m <= pz <= hi - m:
                continue
            need = max(need, z + m)
    return need


CH_ROOF_NEED = round(roof_need(), 3)
CH_ROOF = GG.VG['ch_roof']                                 # 20.5 as v2g
CH_W2 = GG.VG['ch_w'] / 2                                  # 7.0 as v2g (= the plug slot width)

# ---- stand block (W)
W2 = F.W2                                                  # 24.6: socket side walls 1.3 (as v2f / v2g)
YF, YB = VH['y_front'], VH['st_back']
H_TOP = F.H_TOP
Y_TOPF = GG.Y_TOPF
Z_TRUNC = round(F.HC + YF / TAN, 3)                        # vertical front meets the display-plane face
CH_Y0 = round(YF - 0.5, 3)                                 # cable slot starts in front of the block face
PY0, PY1, PW2 = VH['plate_y0'], VH['plate_y1'], VH['plate_w'] / 2
Z_SOCK = F.Z_BACK - V['sock_gap']                          # socket floor (P z)
Z_REC = Z_SOCK - V['sock_rec_d']                           # socket recess floor (P z)
# wall behind the recess floor at the block's top-back edge (perpendicular to the floor plane)
BACK_WALL = round(Z_REC - F.w2p((0.0, YB, H_TOP))[2], 3)
PLUG_FRONT_Y = min(F.p2w((0.0, F.Y_PLUG_END, G.USB_ZC + 3.5))[1],
                   min(c[0] - R - CAB_D / 2 for c, R in ((C15, CAB_R), (CMX, R_MAX))))

# ---- button plate (module W frame as v2 / v2f; the module docks exactly as on the v2 base and the v2f foot)
BP_Y = (F.VF['ft_y0'], V['tail_end'])                      # 2 .. 86: the v2f foot's y range (rail latch .. bar stop)
DK_W2 = VH['bp_dock_w'] / 2

assert R_MAX >= CAB_R, R_MAX
assert CH_ROOF >= CH_ROOF_NEED, (CH_ROOF, CH_ROOF_NEED)
assert BACK_WALL >= 1.8 - 1e-9, BACK_WALL
assert YF <= PLUG_FRONT_Y - 1.0, (YF, PLUG_FRONT_Y)
assert PY0 < CH_Y0 and PY1 > YB and PW2 > W2
assert DK_W2 - (V['dt_w1'] / 2 + 0.3) >= 1.2
assert VH['bp_x1'] > DK_W2 and VH['bp_x0'] < -DK_W2


def rrect(x0, x1, y0, y1, r, n=6):
    """rounded rectangle outline (x, y), corners of radius r"""
    return (G.arc(x1 - r, y0 + r, r, -90, 0, n) + G.arc(x1 - r, y1 - r, r, 0, 90, n) +
            G.arc(x0 + r, y1 - r, r, 90, 180, n) + G.arc(x0 + r, y0 + r, r, 180, 270, n))


def stand_profile():
    """W (y, z) side outline of the block: rectangle (YF .. YB, 0 .. H_TOP) with its front-top corner cut by the
    display-plane face (5 points, as gen_v2g.stand_profile with the new front and back)"""
    return [(YF, 0.0), (YB, 0.0), (YB, H_TOP), (Y_TOPF, H_TOP), (YF, Z_TRUNC)]


def plate_outline():
    return rrect(-PW2, PW2, PY0, PY1, VH['plate_r'])


def plug_quad():
    """plug slot section (P y, P z): v2f's slot (P y -18 .. -120, from SLOT_Z[0]) opened to P z plug_open"""
    z0, z1 = F.SLOT_Z[0], VH['plug_open']
    return [(-18.0, z0), (-18.0, z1), (-120.0, z1), (-120.0, z0)]


def stand(s):
    s.body = parts.fname(STAND)
    s.c("component.create", name=s.body, activate=True, grounded=True)
    s.prism("StandBlock", "YZ", -W2, stand_profile(), 2 * W2, "new")
    zw = list(F.p2w_dir((0, 0, 1)))
    s.cyl("StandSocket", 2 * (V['puck_r'] + V['sock_clr']), F.PUCK_D + 6.0, F.p2w((0, 0, Z_SOCK)), zw, "cut")
    s.cyl("StandSocketRecess", 2 * V['sock_rec_r'], V['sock_rec_d'] + 0.3, F.p2w((0, 0, Z_REC)), zw, "cut")
    s.prism("StandPlugSlot", "YZ", -F.VF['slot_w'] / 2, [F.p2w((0, a, b))[1:] for a, b in plug_quad()],
            F.VF['slot_w'], "cut")
    # the foot plate joins after the plug slot: in front of the block it stays whole (front tape land)
    s.prism("StandFootPlate", "XY", Z_TABLE, plate_outline(), VH['plate_t'], "join")
    s.box("StandCableSlot", (-CH_W2, CH_W2), (CH_Y0, PY1 + 0.5), (Z_TABLE - 0.5, CH_ROOF), "cut")


def bplate(s):
    """DESK-0023: the v2 dock (channel + latch pocket, same profile / box as gen_v2f.foot = gen_v2 base) in a dock bar
    on a thin plate; no tower, no bump-on pockets"""
    s.body = parts.fname(BPLATE)
    s.c("component.create", name=s.body, activate=True)
    s.prism("BtnPlate", "XY", 0.0, rrect(VH['bp_x0'], VH['bp_x1'], BP_Y[0], BP_Y[1], VH['bp_r']), VH['bp_t'], "new")
    s.box("BtnPlateDock", (-DK_W2, DK_W2), BP_Y, (0.0, V['tail_t']), "join")
    dt = [(-V['dt_w0'] / 2, -0.1), (V['dt_w0'] / 2, -0.1), (V['dt_w1'] / 2, V['dt_h']), (-V['dt_w1'] / 2, V['dt_h'])]
    s.prism("BtnPlateDovetail", "XZ", F.VF['ft_y0'] - 0.5, dt, V['tail_end'] - F.VF['ft_y0'] + 1.0, "cut")
    s.box("BtnPlateLatchPocket", (-V['dt_w1'] / 2 - 0.3, V['dt_w1'] / 2 + 0.3), G.LAT_POCKET,
          (V['dt_h'] - 0.1, G.RAIL_TOP + V['lat_h'] + V['lat_play']), "cut")


V2F_GONE = ('usb_cab_clr', 'tun_w', 'st_back', 'st_round', 'tail_len', 'st_tail_t', 'coin_wall', 'ft_bore',
            'ft_coins', 'ft_floor', 'ft_wall', 'ft_x0', 'ft_x1')


def params():
    out = [(k, e, com) for k, e, com in F.params() if k not in V2F_GONE + ('y_trunc', 'hc_margin', 'foot_d', 'foot_dep', 'bal_d')]
    for k, (v, com) in GG.PG.items():
        if k != 'st_back':
            out.append((k, f"{v} mm", com))
    for k, (v, com) in PH.items():
        out.append((k, f"{v} mm", com))
    return out


def build(root=None):
    root = root or ROOT
    s = G.Script()
    reg = parts.register()
    s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                             revision=REV, project=PROJECT))
    for k, e, com in params():
        s.c("parameters.add", name=k, expression=e, comment=com)
    with F.deep():
        stand(s)
        for fn in (F.bezel, F.cover):
            s.c("component.activate", component=0)
            fn(s)
    s.c("component.activate", component=0)
    G.btn_module(s)                                  # v2 module, unchanged commands
    s.c("component.activate", component=0)
    bplate(s)
    s.c("component.activate", component=0)
    s.c("file.insert_step", path=B.STEP, name=B.OCC)
    s.c("file.insert_step", path=G.LENS_STEP, name=G.LENS_OCC)
    s.c("solid.remove", bodies=C2.LENS_DROP)
    for pn in (STAND, BEZEL, COVER, BTNMOD, BPLATE):
        s.c("component.metadata.set", component=parts.fname(pn), part_number=pn,
            description=reg[pn]['Description'], revision=REV, bom_type="normal")
    for occ, pn in ((B.OCC, 'LIB-0031'), (G.LENS_OCC, 'LIB-0037')):
        s.c("component.metadata.set", component=occ, part_number=pn, description=reg[pn]['Description'],
            bom_type="purchased")
    # exports as v2f / v2g: puck parts in the puck frame, stand in W, module + plate in the module frame (before parking)
    for pn in (BEZEL, COVER, STAND, BTNMOD, BPLATE):
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(pn, REV, ext)}", bodies=[parts.fname(pn)])
            if ext != 'step':
                p['quality'] = 'fine'
            s.c(f"file.export_{ext}", **p)
    for pn in (BEZEL, COVER):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world",
            matrix=[[G.fx(v, 12) for v in row] for row in F.M_P2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{B.OCC}:1", space="world",
        matrix=[[G.fx(v, 12) for v in row] for row in F.M_V2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{G.LENS_OCC}:1", space="world",
        matrix=[[G.fx(v, 12) for v in row] for row in F.M_LENS2W], move_grounded=True)
    for pn in (BTNMOD, BPLATE):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world", matrix=F.MOD_PARK,
            move_grounded=True)
    path = os.path.join(root, VDIR, 'cad', f"{parts.fname(ASSY)}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(s.cmds, fh, indent=1)
        fh.write('\n')
    return path


def summary():
    return dict(HC=F.HC, Z_TABLE=Z_TABLE, disp_h=VH['disp_h'], HC_exact_table=round(HC_EXACT_TABLE, 3),
                R_MAX=round(R_MAX, 3), H_TOP=H_TOP, Y_TOPF=Y_TOPF, Z_TRUNC=Z_TRUNC, CH_ROOF=CH_ROOF,
                CH_ROOF_NEED=CH_ROOF_NEED, CH_Y0=CH_Y0, BACK_WALL=BACK_WALL, PLUG_FRONT_Y=round(PLUG_FRONT_Y, 3),
                block=(round(2 * W2, 2), round(YB - YF, 2), H_TOP), plate=(VH['plate_w'], PY1 - PY0, VH['plate_t']),
                bplate=(VH['bp_x1'] - VH['bp_x0'], BP_Y[1] - BP_Y[0], V['tail_t'], VH['bp_t']))


if __name__ == '__main__':
    print(build())
    print(summary())
