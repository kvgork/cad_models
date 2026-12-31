"""Generate the desk display v2f assembly script DESK-9007: a compact, taller stand that holds only the puck, a deeper
puck back with the STOP button lead out through the back cover, the button module as a separate box on the desk.

    python3 desk_display/tools/gen_v2f.py         # writes desk_display/v2f_compact-stand/cad/DESK-9007_assy-desk-display-puck-v2f.json
    tools/build.sh desk_display/v2f_compact-stand # or: solidcraft-cli run <json> --save <sc>
    python3 desk_display/tools/verify_v2f.py      # checks -> cad/DESK-9007.verify.log

Why (user 2026-12-30): "give the puck more room in the back for the jumpercables. Let the jumpercables come out of the
back. make the puck holder smaller and taller so that the usb c cable can actually make the bend. update the assembly
guide doc".  Decisions (coordinator brief, the user's answers): the leads leave through the back of the puck and hang
free to the button (no lead channel in the stand); a straight USB-C plug, "assume typical" (28 mm overmould, Ø4 cable,
15 mm minimum bend radius: assumptions, NEEDS CHECK); the holder holds only the puck (the STOP module is no longer
docked: it stands on the desk as its own box).

Parts:
  DESK-0017 bezel-deep-back   DESK-0013 (gen_v2c.bezel: fit-tested lens seat, crush ribs 0, USB tab pocket, FPC notch,
                              18 wide USB notch) with its back face DEEP (4.5) further back: the shell, bore, notches,
                              snap groove and release holes are the same functions with Z_BACK moved back (deep()).
                              Why the bezel changes (the brief preferred keeping it): a deeper COVER alone cannot keep the
                              v2 snap (in-plane arms in the bezel groove, printed flat on the bed) AND carry the PCB nubs and
                              BOOT/RESET tubes without a bridged roof or arms printed in the air; moving the bezel's back
                              face back keeps the snap, the cover's print orientation and the fit-tested front unchanged.
                              The v2d jumper exit (DESK-0014) is not needed any more: the lead leaves through the cover.
  DESK-0018 back-cover-deep-lead-hole  DESK-0005 (gen_v2.cover) at the deeper back: same disc outline, snap arms,
                              barbs and spring tongues; nubs on 1.5 x 3 posts (a Ø1.5 nub 11 mm tall would be a slender
                              tower), tubes longer by DEEP, plus a lead hole (stadium 11.5 x 6.5 at P y 5, the only spot
                              between the tongue roots that sits above the stand top) for the SH1.0 to Dupont lead.
  DESK-0019 stand-tall-25-usb-bend  puck holder only: the v2 socket (25 deg) at display centre height HC (from the
                              cable bend: plug 28 + R15 bend + cable on the desk), a plug slot down along the plug axis
                              (open at the bottom front: the plug goes in from below), a cable chamber shaped round the R15
                              and the largest fitting bend, a tunnel along the bottom out of the back, coin bores (2 along X
                              in the front, 1 along Y from the back) and 4 bump-on pockets.
  DESK-0008 button-module-stop unchanged (gen_v2.btn_module, same script commands).
  DESK-0020 button-foot-ballast  the module alone (35 g printed) slides at 0.4 N and tips at 0.7 N pressed 30 deg to
                              the side: the foot is the v2 base's dock (same dovetail channel + latch pocket) in a flat
                              plate with a coin tower (20 EUR 2 coins lying flat). Module + foot stand beside the stand.

Frames as v2: puck frame P (display centre on the bezel front, +Z out of the display, USB-C at -Y), desk frame W (Z up,
-Y toward the viewer, +X to the right, stand bottom z 0, desk z ZDESK under the bump-ons).  W here has the display
centre at HC (not gen_v2.HC): p2w() below, never gen_v2.p2w.

Nothing here edits gen_v2 / gen_v2b / gen_v2c: module globals are swapped inside `deep()` and restored after it.
"""
import contextlib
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
import gen_v2 as G  # noqa: E402
import gen_v2c as C2  # noqa: E402

VDIR = 'desk_display/v2f_compact-stand'
REV = 'X1'
PROJECT = 'desk_display'
ASSY = 'DESK-9007'
BEZEL, COVER, STAND = 'DESK-0017', 'DESK-0018', 'DESK-0019'
BTNMOD = G.BTNMOD                                     # DESK-0008, unchanged
FOOT = 'DESK-0020'                                    # button foot: dock plate + coin tower
SRC_BEZEL, SRC_COVER = C2.BEZEL, G.COVER              # DESK-0013, DESK-0005: the parts the new ones are made from
V = G.V
S, C = G.S, G.C
TAN = math.tan(V['tilt'] * G.DEG)
DEG = G.DEG

# ----------------------------------------------------------------------------- parameters (design intent in comments)
PF = dict(
    deep=(4.5, 'puck back moved back (bezel deeper, cover further back): room behind the PCB 3.95 -> 8.45 on the '
               'thickest panel stack; a Ø4.4 12-wire bundle passes over the tallest part (3.5) with 0.28 per side'),
    plug_l2=(28.0, 'USB-C straight plug: overmould + strain relief beyond the receptacle mouth (user: "assume typical"; '
                   'assumption, NEEDS CHECK); section 12 x 7 as v2 (NEEDS CHECK)'),
    usb_cab_d=(4.0, 'USB-C cable diameter (assumption, NEEDS CHECK)'),
    usb_cab_r=(15.0, 'USB-C cable minimum bend radius at its centreline (assumption, NEEDS CHECK)'),
    hc_margin=(1.0, 'display centre raised this much above the exact fit of plug + R15 bend + cable on the desk '
                    '(bump-on squash, cable stiffness); the largest bend that still reaches the desk grows to ~R15.9'),
    slot_w=(14.0, 'plug slot width in the stand: overmould 12 + 1.0 per side (straight in from below)'),
    slot_clr=(0.8, 'plug slot gap above / below the 7 mm overmould (P z)'),
    usb_cab_clr=(1.5, 'cable chamber gap round the Ø4 cable on its bend (R15 inner side, largest bend outer side)'),
    tun_w=(8.0, 'cable chamber and bottom tunnel width (Ø4 cable + 2 per side)'),
    st_w=(49.2, 'stand width: 2 x (side coin bore inner end 8.2 + 7 coins 15.4 + 1 tape + 0.4); socket side wall 1.3'),
    st_back=(48.0, 'stand block back face y (W): sets the rear coin bore length (sized by the tipping check)'),
    st_round=(8.0, 'radius of the stand back corners and top-back edge'),
    y_trunc=(-25.0, 'front of the stand at the desk (W y): below z 17.4 the display-plane front face is cut vertical '
                    '(the footprint ends 8 mm behind where the 25 deg face meets the desk)'),
    tail_len=(20.0, 'flat tail behind the block (rear bump-ons 6 from its end = tipping edge for a tap into the display)'),
    st_tail_t=(6.5, 'tail plate thickness (tunnel 4.8 + roof 1.7); also the rear coin bore floor height'),
    coin_wall=(1.2, 'wall round every coin bore (to the front face, the plug slot, the tunnel, the other bores)'),
    hole_y=(4.7, 'cover lead hole centre (P y): between the T62 / T118 tongue slots (walls 1.4) with its bottom edge '
                 '1.3 above the stand top'),
    hole_r=(3.25, 'cover lead hole half height (stadium radius)'),
    hole_a=(2.5, 'cover lead hole half length of its straight part (along P x): 11.5 x 6.5 in all'),
    post_l=(1.5, 'nub post length along the tongue (radial): the Ø1.5 nub footprint, ends at the tongue tip'),
    mod_dx=(75.0, 'button module + foot parked this far to +X of the v2 docked position (separate unit on the desk)'),
    ft_y0=(2.0, 'foot plate front edge y (module W frame): 3 in front of the rail front end'),
    ft_x0=(-41.5, 'foot plate left edge x: room for the coin tower left of the dovetail channel'),
    ft_x1=(27.0, 'foot plate right edge x: 1 mm left of the button pod (x 28)'),
    ft_bore=(26.4, 'foot coin tower bore (coins Ø25.75 lie flat; vertical printed hole drawn +0.65, NEEDS PRINT TEST)'),
    ft_coins=(20, 'EUR 2 coins in the foot tower: sized so a 2.5 N press along the button axis does not slide the '
                  'unit (mu 0.75) and a 10 N press 30 deg to the side does not tip it'),
    ft_floor=(1.2, 'tower bore floor thickness'),
    ft_wall=(1.2, 'tower wall; also tower bore to the latch pocket / channel'),
)
VF = {k: v[0] for k, v in PF.items()}

# ---- the deeper puck (puck frame P)
DEEP = VF['deep']
Z_BACK = round(G.Z_BACK - DEEP, 3)                 # -16.28 puck back = bezel back face = cover back face
Z_COV_IN = round(G.Z_COV_IN - DEEP, 3)             # -14.28 cover inner face
PUCK_D = -Z_BACK
GRV_Z0 = Z_BACK + V['grv_up']
FPC_Z0 = Z_BACK - 0.1
Z_POST = G.Z_COV_IN                                # -9.78: post top = the v2 cover face (Ø1.5 nub above it as v2)
FREE_THICK = round(G.Z_PCB_BACK_THICK - Z_COV_IN, 3)   # 8.455 PCB back to cover inner face, thickest stack

# ---- the USB-C plug and cable (P, then W through HC)
PLUG_L = VF['plug_l2']
ZDESK = V['foot_dep'] - 2.5                        # -1.7: desk plane under 2.5 bump-ons in 0.8 pockets (verify_v2 FOOT_H)
Y_PLUG_END = G.USB_P[1] - PLUG_L                   # -49.597 (P y of the overmould end face)
_Z_END_REL = C * Y_PLUG_END + S * G.USB_ZC         # W z of the overmould end centre minus HC
HC_EXACT = ZDESK + VF['usb_cab_d'] / 2 + (1 + S) * VF['usb_cab_r'] - _Z_END_REL
HC = math.ceil(HC_EXACT + VF['hc_margin'])         # 71 display centre above the stand bottom
H_TOP = round(HC + (Z_BACK - V['sock_gap']) * S, 3)


def p2w(p):
    x, y, z = p
    return (x, S * y - C * z, C * y + S * z + HC)


def p2w_dir(d):
    return G.p2w_dir(d)


def w2p(p):
    x, y, z = p
    zw = z - HC
    return (x, S * y + C * zw, -C * y + S * zw)


M_P2W = [[1, 0, 0, 0], [0, S, -C, 0], [0, C, S, HC]]
M_V2W = G.matmul(M_P2W, G.M_V2P)
M_LENS2W = G.matmul(M_P2W, G.M_LENS2P)

# cable: overmould end centre E (W y, z), heading D (down, 25 deg forward), bend centre side N (up-back)
E_YZ = p2w((0.0, Y_PLUG_END, G.USB_ZC))[1:]
D_YZ = (-S, -C)
N_YZ = (C, -S)
R_MAX = (E_YZ[1] - (ZDESK + VF['usb_cab_d'] / 2)) / (1 + S)       # largest bend that still lays the cable on the desk
C15 = (E_YZ[0] + VF['usb_cab_r'] * N_YZ[0], E_YZ[1] + VF['usb_cab_r'] * N_YZ[1])
CMX = (E_YZ[0] + R_MAX * N_YZ[0], E_YZ[1] + R_MAX * N_YZ[1])
A0 = 180.0 - V['tilt']                                         # 155 deg: E seen from either bend centre
R_IN = VF['usb_cab_r'] - VF['usb_cab_d'] / 2 - VF['usb_cab_clr']           # 11.5 chamber inner (roof) radius about C15
R_OUT = R_MAX + VF['usb_cab_d'] / 2 + VF['usb_cab_clr']                # chamber outer radius about CMX
TUN_ROOF = round(C15[1] - R_IN, 3)                             # flat tunnel roof continues the inner arc


def cable_arc(R, n=24):
    """W (y, z) centreline of a cable leaving the overmould end and bending back with radius R down to its lowest
    point (heading +Y); then it runs straight back on the desk"""
    c = (E_YZ[0] + R * N_YZ[0], E_YZ[1] + R * N_YZ[1])
    return G.arc(c[0], c[1], R, A0, 270.0, n)


# ---- stand (W)
W2 = VF['st_w'] / 2
YB = VF['st_back']
Y_END = YB + VF['tail_len'] if VF['tail_len'] > 0 else YB      # rear end of the footprint
Z_TRUNC = round(HC + VF['y_trunc'] / TAN, 3)                   # where the vertical front meets the display-plane face
SLOT_Z = (G.USB_ZC - 3.5 - VF['slot_clr'], G.USB_ZC + 3.5 + VF['slot_clr'])   # plug slot P z range
CW = VF['coin_wall']
RB = V['bal_d'] / 2                                            # coin bore radius (Ø26 as v2)
X_SIDE_IN = VF['slot_w'] / 2 + CW                              # 8.2: side bore inner end
Z_SIDE = RB + CW + V['foot_dep']                               # 15.0: side bore axis (1.2 wall over the bump-on pockets)
Y_SIDE = round(max((Z_SIDE - HC) * TAN + (RB + CW) / C, VF['y_trunc'] + RB + CW), 3)   # as far forward as the
#                                                                front face allows (1.2 wall to the 25 deg face)
Z_REAR = round(max(TUN_ROOF + CW, VF['st_tail_t']) + RB, 3)       # rear bore axis: floor flush with the tail top
Y_REAR0 = round(Y_SIDE + RB + CW, 3)                           # rear bore front face: 1.2 behind the side bores
COIN_D, COIN_T, COIN_G = 25.75, 2.20, 8.5                      # EUR 2 coin (verify_v2.COIN)
TAPE = 1.0                                                     # left at a bore mouth for the tape
N_SIDE = int((W2 + 0.0 - X_SIDE_IN - TAPE) // COIN_T)          # coins per side bore
N_REAR = int((YB - Y_REAR0 - TAPE) // COIN_T)                  # coins in the rear bore
FOOT_X = round(W2 - V['foot_d'] / 2 - 1.5, 3)
FEET = [(-FOOT_X, VF['y_trunc'] + V['foot_d'] / 2 + 1.5), (FOOT_X, VF['y_trunc'] + V['foot_d'] / 2 + 1.5),
        (-FOOT_X, Y_END - 6.0), (FOOT_X, Y_END - 6.0)]
MOD_PARK = [[1, 0, 0, VF['mod_dx']], [0, 1, 0, 0], [0, 0, 1, 0]]
# foot (module W frame = v2 W frame with gen_v2.HC: the module is docked as in v2)
FT_N = int(VF['ft_coins'])
FT_R = VF['ft_bore'] / 2
FT_X = round(-(V['dt_w1'] / 2 + 0.3 + VF['ft_wall'] + FT_R), 3)           # tower axis x: 1.2 wall to the latch pocket
FT_Y = round(VF['ft_y0'] + FT_R + VF['ft_wall'], 3)
FT_H = round(VF['ft_floor'] + FT_N * COIN_T + TAPE, 3)                    # tower height: coins + tape room
FT_EDGE = round(V['foot_d'] / 2 + 1.5, 3)                                # bump-on pocket centre from the plate's side edge: 1.5 wall
FT_FEET = [(VF['ft_x0'] + FT_EDGE, FT_Y + FT_R + VF['ft_wall'] + 5.0), (VF['ft_x0'] + FT_EDGE, V['tail_end'] - 6.0),
           (VF['ft_x1'] - FT_EDGE, VF['ft_y0'] + 6.0), (VF['ft_x1'] - FT_EDGE, V['tail_end'] - 6.0)]
assert FT_X - FT_R - VF['ft_wall'] >= VF['ft_x0'] - 1e-9, FT_X

# ---- the lead (SH1.0 to Dupont, user 2026-12-26) : sizes are assumptions as v2d / v2e
SH_PLUG = (14.0, 2.9, 4.25)        # 12-pin SH1.0 plug w x d x h (coordinator brief), NEEDS CHECK
SH_PLAY = 0.2
WIRE_D, N_WIRES, BUNDLE_D = 1.0, 12, 4.4      # gen_v2d: 12 x Ø1.0 bunched to a Ø4.4 envelope
DUPONT = (2.6, 2.6, 14.0)                     # one Dupont 2.54 housing (gen_v2d.HOUSING)
HOLE_C = (0.0, VF['hole_y'])

assert HC_EXACT + VF['hc_margin'] <= HC < HC_EXACT + VF['hc_margin'] + 1
assert R_MAX >= VF['usb_cab_r'], R_MAX
assert N_SIDE >= 7 and N_REAR >= 1, (N_SIDE, N_REAR)
assert TUN_ROOF + CW <= VF['st_tail_t'] + 1e-9 or VF['tail_len'] == 0


@contextlib.contextmanager
def deep():
    """gen_v2 globals as the deeper bezel (DESK-0013 front, crush 0, back face at Z_BACK) needs them; restored on exit"""
    keep = (G.BEZEL, G.Z_BACK, G.PUCK_D, G.Z_COV_IN, G.GRV_Z0, G.FPC_Z0)
    with C2.v2c():
        try:
            G.BEZEL = BEZEL
            G.Z_BACK, G.PUCK_D, G.Z_COV_IN, G.GRV_Z0, G.FPC_Z0 = Z_BACK, PUCK_D, Z_COV_IN, GRV_Z0, FPC_Z0
            yield
        finally:
            G.BEZEL, G.Z_BACK, G.PUCK_D, G.Z_COV_IN, G.GRV_Z0, G.FPC_Z0 = keep


def bezel(s):
    """DESK-0017: gen_v2c.bezel() (gen_v2.bezel at crush 0 + the v2b tab pocket) inside deep()"""
    C2.bezel(s)


def hole_outline(n=12):
    """cover lead hole: stadium along P x, centre HOLE_C"""
    cx, cy = HOLE_C
    a, r = VF['hole_a'], VF['hole_r']
    return G.arc(cx + a, cy, r, -90, 90, n) + G.arc(cx - a, cy, r, 90, 270, n)


def post_outline(a, r):
    """nub post footprint (P x, y): post_l along the tongue, tongue width across, centred on the nub"""
    hl, hw = VF['post_l'] / 2, V['tng_w'] / 2
    return G.rot([(r - hl, -hw), (r + hl, -hw), (r + hl, hw), (r - hl, hw)], a)


def cover(s):
    """DESK-0018: gen_v2.cover() at the deeper back (same commands with Z_BACK / Z_COV_IN / GRV_Z0 moved back) except
    the nubs (post + the v2 Ø1.5 nub above Z_POST) and the added lead hole"""
    s.body = parts.fname(COVER)
    s.c("component.create", name=s.body, activate=True)
    s.prism("CoverPlate", "XY", Z_BACK, G.cover_outline(), V['cov_t'], "new")
    for root, tag in G.ARMS:
        span, end, barb0, w = G.arm_angles(root)
        bend = end - 0.4
        am = (barb0 + bend) / 2
        z0, z1 = GRV_Z0, GRV_Z0 + V['barb_ax']
        r0, r1 = G.R_COV - 0.3, G.R_COV + V['barb_h']
        s.c("sketch.create", plane={"origin": [0, 0, 0], "x_dir": [G.fx(math.cos(am * DEG), 9),
                                                                   G.fx(math.sin(am * DEG), 9), 0],
                                    "y_dir": [0, 0, 1]}, name=f"CoverBarb{tag}_sk")
        s.c("sketch.line", points=[[G.fx(r0), G.fx(z0)], [G.fx(r1), G.fx(z0)], [G.fx(r1), G.fx(z1 - 0.6)],
                                   [G.fx(r1 - 0.6), G.fx(z1)], [G.fx(r0), G.fx(z1)]], closed=True)
        s.c("sketch.finish")
        s.c("solid.revolve", **s.tgt(dict(axis="y", angle=f"{G.fx(bend - barb0)} deg", direction="symmetric",
                                          operation="join", name=f"CoverBarb{tag}"), "join"))
    for a, r, tag in G.TNG:
        r_root = r - V['tng_len']
        u, rt = G.tongue_slot(a, r_root)
        s.prism(f"CoverTongueSlot{tag}", "XY", Z_BACK - 0.1, u, V['cov_t'] + 0.2, "cut")
        tw = V['tng_w'] / 2 + V['tng_slot']
        thin = G.rot([(r_root, -tw), (rt + V['tng_slot'], -tw), (rt + V['tng_slot'], tw), (r_root, tw)], a)
        s.prism(f"CoverTongueThin{tag}", "XY", Z_BACK + V['tng_t'], thin, Z_COV_IN - Z_BACK - V['tng_t'] + 0.1, "cut")
    for k, (x, y, zk) in G.KEYS_P.items():
        s.cyl(f"CoverTube{G.TUBE_SIDE[k]}", V['tube_d'], G.TUBE_TOP - Z_COV_IN + 0.3, (x, y, Z_COV_IN - 0.3), "Z",
              "join")
    for a, r, tag in G.TNG:
        zb = Z_BACK + V['tng_t'] - 0.3
        s.prism(f"CoverPost{tag}", "XY", zb, post_outline(a, r), Z_POST - zb, "join")
        x, y = r * math.cos(a * DEG), r * math.sin(a * DEG)
        s.cyl(f"CoverNub{tag}", V['nub_d'], G.NUB_TIP - (Z_POST - 0.3), (x, y, Z_POST - 0.3), "Z", "join")
    for k, (x, y, zk) in G.KEYS_P.items():
        s.cyl(f"CoverPin{G.TUBE_SIDE[k]}", V['pin_d'], PUCK_D, (x, y, Z_BACK - 0.1), "Z", "cut")
    s.prism("CoverLeadHole", "XY", Z_BACK - 0.1, hole_outline(), V['cov_t'] + 0.2, "cut")


def stand_profile():
    """W (y, z) side outline of the stand block: vertical front below Z_TRUNC, display-plane face up to H_TOP, flat top,
    rounded top-back edge, back face YB"""
    rr = VF['st_round']
    return [(VF['y_trunc'], 0.0), (YB, 0.0)] + G.arc(YB - rr, H_TOP - rr, rr, 0, 90, 6) + \
        [((H_TOP - HC) * TAN, H_TOP), (VF['y_trunc'], Z_TRUNC)]


def chamber_profile():
    """W (y, z) outline of the cable chamber + bottom tunnel: outside the largest bend (CMX, R_OUT) down through the
    stand bottom, back along under z 0 to behind the stand, up to the tunnel roof, forward to below C15, up round the R15
    bend's inner side (C15, R_IN) to the overmould end"""
    out = G.arc(CMX[0], CMX[1], R_OUT, A0, 270.0, 30)
    cut = next(i for i, (y, z) in enumerate(out) if z < -0.5)
    outer = out[:cut + 1]
    inner = G.arc(C15[0], C15[1], R_IN, 270.0, A0, 30)
    return outer + [(outer[-1][0], -0.5), (Y_END + 0.5, -0.5), (Y_END + 0.5, TUN_ROOF), (C15[0], TUN_ROOF)] + inner


def tear_yz(yc, zc, r):
    return G.arc(yc, zc, r, -45 - 180, 45, 40) + [(yc, zc + r * math.sqrt(2))]


def stand(s):
    s.body = parts.fname(STAND)
    s.c("component.create", name=s.body, activate=True, grounded=True)
    rr = VF['st_round']
    s.prism("StandBlock", "YZ", -W2, stand_profile(), 2 * W2, "new")
    s.c("solid.fillet", edges=[[W2, YB, H_TOP / 3], [-W2, YB, H_TOP / 3]], radius=f"{rr} mm", body=s.body,
        name="StandBackCorners")
    if VF['tail_len'] > 0:
        s.box("StandTail", (-W2, W2), (YB - rr - 1.0, Y_END), (0, VF['st_tail_t']), "join")
        s.c("solid.fillet", edges=[[W2, Y_END, VF['st_tail_t'] / 2], [-W2, Y_END, VF['st_tail_t'] / 2]],
            radius=f"{rr} mm", body=s.body, name="StandTailCorners")
    zp = Z_BACK - V['sock_gap']
    zw = list(p2w_dir((0, 0, 1)))
    s.cyl("StandSocket", 2 * (V['puck_r'] + V['sock_clr']), PUCK_D + 6.0, p2w((0, 0, zp)), zw, "cut")
    s.cyl("StandSocketRecess", 2 * V['sock_rec_r'], V['sock_rec_d'] + 0.3, p2w((0, 0, zp - V['sock_rec_d'])), zw, "cut")
    quad = [(-18.0, SLOT_Z[0]), (-18.0, SLOT_Z[1]), (-120.0, SLOT_Z[1]), (-120.0, SLOT_Z[0])]
    s.prism("StandPlugSlot", "YZ", -VF['slot_w'] / 2, [p2w((0, a, b))[1:] for a, b in quad], VF['slot_w'], "cut")
    s.prism("StandCableChamber", "YZ", -VF['tun_w'] / 2, chamber_profile(), VF['tun_w'], "cut")
    tear = tear_yz(Y_SIDE, Z_SIDE, RB)
    s.prism("StandCoinBoreR", "YZ", X_SIDE_IN, tear, W2 + 0.5 - X_SIDE_IN, "cut")
    s.prism("StandCoinBoreL", "YZ", -W2 - 0.5, tear, W2 + 0.5 - X_SIDE_IN, "cut")
    tear_r = G.arc(0, Z_REAR, RB, -45 - 180, 45, 40) + [(0, Z_REAR + RB * math.sqrt(2))]
    s.prism("StandCoinBoreBack", "XZ", Y_REAR0, tear_r, YB - Y_REAR0 + 0.5, "cut")
    for i, (x, y) in enumerate(FEET):
        s.cyl(f"StandFoot{i + 1}", V['foot_d'], V['foot_dep'] + 0.1, (x, y, -0.1), "Z", "cut")


def foot(s):
    """DESK-0020: the v2 base's dock for DESK-0008 (BaseDovetail channel + BaseLatchPocket, same profiles and module
    W frame) in a flat plate, plus a coin tower on the left; the module rail slides in from behind and latches as in v2"""
    s.body = parts.fname(FOOT)
    s.c("component.create", name=s.body, activate=True)
    s.box("FootPlate", (VF['ft_x0'], VF['ft_x1']), (VF['ft_y0'], V['tail_end']), (0, V['tail_t']), "new")
    s.cyl("FootTower", 2 * (FT_R + VF['ft_wall']), FT_H, (FT_X, FT_Y, 0), "Z", "join")
    dt = [(-V['dt_w0'] / 2, -0.1), (V['dt_w0'] / 2, -0.1), (V['dt_w1'] / 2, V['dt_h']), (-V['dt_w1'] / 2, V['dt_h'])]
    s.prism("FootDovetail", "XZ", VF['ft_y0'] - 0.5, dt, V['tail_end'] - VF['ft_y0'] + 1.0, "cut")
    s.box("FootLatchPocket", (-V['dt_w1'] / 2 - 0.3, V['dt_w1'] / 2 + 0.3), G.LAT_POCKET,
          (V['dt_h'] - 0.1, G.RAIL_TOP + V['lat_h'] + V['lat_play']), "cut")
    s.cyl("FootCoinBore", VF['ft_bore'], FT_H, (FT_X, FT_Y, VF['ft_floor']), "Z", "cut")
    for i, (x, y) in enumerate(FT_FEET):
        s.cyl(f"FootFoot{i + 1}", V['foot_d'], V['foot_dep'] + 0.1, (x, y, -0.1), "Z", "cut")


V2_BASE_ONLY = ('base_w', 'base_back', 'tail_end', 'tail_t', 'base_round', 'dt_w0', 'dt_w1', 'dt_h', 'bal_len',
                'plug_l', 'bend_z', 'sock_rec_r', 'mod_rail_clr')


def params():
    out = [(k, e, com) for k, e, com in C2.params() if k not in V2_BASE_ONLY]
    out.append(('sock_rec_r', f"{V['sock_rec_r']} mm", 'stand floor recess radius under the spring tongues (as v2)'))
    for k, (v, com) in PF.items():
        out.append((k, f"{v}" if k == 'ft_coins' else f"{v} mm", com))
    return out


def build(root=None):
    root = root or ROOT
    s = G.Script()
    reg = parts.register()
    s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                             revision=REV, project=PROJECT))
    for k, e, com in params():
        s.c("parameters.add", name=k, expression=e, comment=com)
    with deep():
        stand(s)
        for fn in (bezel, cover):
            s.c("component.activate", component=0)
            fn(s)
    s.c("component.activate", component=0)
    G.btn_module(s)                                  # v2 module, unchanged commands (gen_v2 globals as v2)
    s.c("component.activate", component=0)
    foot(s)
    s.c("component.activate", component=0)
    s.c("file.insert_step", path=B.STEP, name=B.OCC)
    s.c("file.insert_step", path=G.LENS_STEP, name=G.LENS_OCC)
    s.c("solid.remove", bodies=C2.LENS_DROP)
    for pn in (STAND, BEZEL, COVER, BTNMOD, FOOT):
        s.c("component.metadata.set", component=parts.fname(pn), part_number=pn,
            description=reg[pn]['Description'], revision=REV, bom_type="normal")
    for occ, pn in ((B.OCC, 'LIB-0031'), (G.LENS_OCC, 'LIB-0037')):
        s.c("component.metadata.set", component=occ, part_number=pn, description=reg[pn]['Description'],
            bom_type="purchased")
    # exports: puck parts in the puck frame, stand + module in W (module before it is parked: same STL as v2e)
    for pn in (BEZEL, COVER, STAND, BTNMOD, FOOT):
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(pn, REV, ext)}", bodies=[parts.fname(pn)])
            if ext != 'step':
                p['quality'] = 'fine'
            s.c(f"file.export_{ext}", **p)
    for pn in (BEZEL, COVER):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world",
            matrix=[[G.fx(v, 12) for v in row] for row in M_P2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{B.OCC}:1", space="world",
        matrix=[[G.fx(v, 12) for v in row] for row in M_V2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{G.LENS_OCC}:1", space="world",
        matrix=[[G.fx(v, 12) for v in row] for row in M_LENS2W], move_grounded=True)
    for pn in (BTNMOD, FOOT):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world", matrix=MOD_PARK, move_grounded=True)
    path = os.path.join(root, VDIR, 'cad', f"{parts.fname(ASSY)}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(s.cmds, fh, indent=1)
        fh.write('\n')
    return path


def summary():
    return dict(HC_exact=round(HC_EXACT, 3), HC=HC, H_TOP=H_TOP, Z_BACK=Z_BACK, Z_COV_IN=Z_COV_IN, free=FREE_THICK,
                R_MAX=round(R_MAX, 3), E=[round(v, 3) for v in E_YZ], C15=[round(v, 3) for v in C15],
                TUN_ROOF=TUN_ROOF, Z_TRUNC=Z_TRUNC, Y_SIDE=Y_SIDE, Z_REAR=Z_REAR, Y_REAR0=Y_REAR0, N_SIDE=N_SIDE,
                N_REAR=N_REAR, coins=2 * N_SIDE + N_REAR, Y_END=Y_END, FEET=FEET,
                footprint=(round(2 * W2, 2), round(Y_END - VF['y_trunc'], 2)), FT=(FT_X, FT_Y, FT_H, FT_N), FT_FEET=FT_FEET)


if __name__ == '__main__':
    print(build())
    print(summary())
