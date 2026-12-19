"""Generate the desk display v2 (lens fit) assembly script DESK-9002.

    python3 desk_display/tools/gen_v2.py      # writes desk_display/v2_lens-fit/cad/DESK-9002_assy-desk-display-puck-v2.json
    tools/build.sh desk_display/v2_lens-fit   # or: solidcraft-cli run <json> --save <sc>
    python3 desk_display/tools/verify_v2.py   # checks -> cad/DESK-9002.verify.log

Why v2: v1 (DESK-9001) sized its bore from the RP2350 board STEP (LIB-0031), which has no touch lens. The real panel
(Waveshare 1.28inch Touch LCD drawing + STEP, LIB-0037) has a Ø38.51 lens in front of a Ø37.5 PCB and is 3.575 thick
(not 1.55), so the board did not go in (user 2026-12-19). Board / panel numbers live in board.py (LENS_D, PANEL_T,
BACK_T: the three numbers to measure); everything below follows them.

Parts (all printed, no fasteners):
  DESK-0004 bezel-puck-lens   lip on the lens shoulder (raised Ø35.67 lens step in the window), Ø39.01 bore with
                              6 crush ribs (tips Ø38.6) round the lens, FPC-fold notch at the top, PCB tab and USB-C
                              notches at the bottom, snap groove + release holes
  DESK-0005 back-cover-spring disc whose outline (with 3 in-plane snap arms) is ONE extrusion (no arm-end slot cuts:
                              SolidCraft 0.68 failed v1's CoverArmEndA2), 4 sprung tongues with nubs that press the PCB
                              forward over the whole panel-thickness range, BOOT / RESET paperclip holes with guide tubes
  DESK-0006 base-tilt-25-d46  v1 base with a Ø46.6 socket for the Ø46 puck and a floor recess for the spring tongues
  DESK-0007 fit-ring-coupon-lens  4 labelled rings: the v2 lens seat at bore Ø38.5 / 39.0 / 39.5 / 40.0 (print first)

Frames as v1 (board.py): puck frame P (display centre at the bezel front, +Z toward the viewer, USB-C at -Y), desk
frame W (Z up, -Y toward the viewer). The coupon is drawn in its own print frame (front face on z 0, ring up +Z).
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

VDIR = 'desk_display/v2_lens-fit'
REV = 'X1'
PROJECT = 'desk_display'
ASSY, BEZEL, COVER, BASE, COUPON = 'DESK-9002', 'DESK-0004', 'DESK-0005', 'DESK-0006', 'DESK-0007'
BTNMOD = 'DESK-0008'
LENS_STEP = 'base/waveshare_1-28inch-touch-lcd/LIB-0037_touch-lcd-1-28-module.step'
LENS_OCC = 'LIB-0037_touch-lcd-1-28-module'
LENS_BODY = '1_28INCH-240X240-TFT-TOUCH'
LENS_DROP = ['1_28INCH-240X240-TFT', '1_28INCH_TOUCH_LCD-PCBA', '1_28INCH_TOUCH_LCD-PCBA (2)', 'STUDS-M2XH2_5'] + \
    [f"STUDS-M2XH2_5 ({LENS_OCC}:1/Next assembly relationship ({i}))" for i in (5, 6, 7)]
LENS_M_FRONT = 2.025          # LIB-0037 module frame: lens step front z (STEP)

# ----------------------------------------------------------------------------- parameters (design intent in comments)
P = dict(
    lip_t=(0.9, 'bezel lip in front of the lens shoulder (2 perimeters); the 0.5 lens step sits in it: glass 0.4 recessed'),
    lens_tol=(0.025, 'lens radius tolerance (drawing OD 38.51 +-0.05): the bore is sized for the largest lens'),
    fit_clr=(0.225, 'radial play largest lens / bezel bore: bore 39.01 covers the listing 39 (ribs centre the lens; NEEDS PRINT TEST)'),
    rib_crush=(0.05, 'crush rib tips inside the NOMINAL lens radius: 0.025 .. 0.075 crush over the lens tolerance (NEEDS PRINT TEST)'),
    rib_d=(1.0, 'crush rib diameter (half-round in the bore wall)'),
    rib_lead=(0.5, 'cone lead-in at the back end of each crush rib'),
    win_clr=(0.3, 'radial gap lens step (Ø35.67) / lip window'),
    win_ch=(0.5, '45 deg chamfer on the front of the window (0.4 clipped the active edge at 39.8 deg, spec 40)'),
    puck_r=(23.0, 'outer radius of the puck: 1.95 wall outside the FPC notch'),
    cov_t=(2.0, 'back cover thickness'),
    cov_clr=(0.2, 'radial gap back cover rim / bezel bore'),
    comp_gap=(0.45, 'cover inner face to the tallest back part (BACK_T) on the THICKEST panel stack'),
    grv_up=(0.35, 'snap groove back (catch) face in front of the bezel back face'),
    grv_w=(1.5, 'snap groove width along the axis (barb 1.2 + 0.3 play toward the front)'),
    grv_d=(0.6, 'snap groove depth into the wall (barb catch 0.5 + 0.1)'),
    arm_t=(1.2, 'snap arm radial thickness'),
    arm_slot=(0.6, 'slot behind / at the end of each snap arm'),
    arm_len=(8.0, 'snap arm length along the rim (shorter than v1 10: stiffer against the spring load along the axis)'),
    barb_h=(0.7, 'barb radial height above the cover rim (0.2 gap + 0.5 catch)'),
    barb_len=(2.5, 'barb length along the rim at the free end'),
    barb_ax=(1.2, 'barb thickness along the axis'),
    tng_w=(3.0, 'spring tongue width'),
    tng_t=(0.9, 'spring tongue thickness (on the bed side of the cover)'),
    tng_slot=(0.5, 'slot round each spring tongue'),
    tng_len=(7.0, 'spring tongue free length, root to nub centre'),
    nub_d=(1.5, 'press nub diameter (component-free spots, board.PRESS_SPOTS); rim beside a tongue 0.9'),
    nub_pre=(0.3, 'nub preload on the THINNEST panel stack (thickest: + 0.4; NEEDS PRINT TEST)'),
    pin_d=(1.8, 'BOOT / RESET paperclip hole (paperclip 0.9 - 1.2)'),
    tube_d=(4.0, 'guide tube around the paperclip hole'),
    tube_gap=(0.4, 'guide tube end to the switch plunger top on the THICKEST stack'),
    fpc_clr=(0.3, 'gap round the panel FPC fold envelope (board.FPC_W / FPC_R); notch runs from the back face'),
    tab_clr=(0.2, 'gap round the PCB USB tab'),
    usb_w=(18.0, 'USB notch / plug pocket width: plug overmould 12 (NEEDS CHECK) + 0.5 + 2 x 2.5 lanes for a lead'),
    usb_clr=(0.3, 'plug pocket / notch gap above and below the 7 mm plug envelope'),
    plug_l=(22.0, 'USB-C plug overmould + strain relief length beyond the receptacle mouth (NEEDS CHECK)'),
    bend_z=(6.0, 'lowest plug point above the desk: room for the cable bend into the channel'),
    tilt=(25.0, 'display tilted back from vertical (deg)'),
    sock_clr=(0.3, 'radial play puck / base socket'),
    sock_gap=(0.05, 'drawn gap puck back / socket floor (designed contact: the puck leans on it)'),
    sock_rec_r=(19.0, 'floor recess radius under the spring tongues (tongue + slot to r 18.45)'),
    sock_rec_d=(1.0, 'floor recess depth (tongues bend back <= 0.7)'),
    base_w=(54.0, 'base width'),
    base_back=(43.0, 'back face of the base block, y from the puck centre'),
    tail_end=(86.0, 'rear end of the flat tail (rear feet = tipping edge for a tap into the display)'),
    tail_t=(7.5, 'tail plate thickness (dovetail channel 5 + 2.5 roof)'),
    base_round=(8.0, 'radius of the base back corners and top-back edge'),
    dt_w0=(18.0, 'dovetail channel width at the bottom face (mouth); same as v1 (module rail)'),
    dt_w1=(24.0, 'dovetail channel width at its roof; same as v1'),
    dt_h=(5.0, 'dovetail channel height; same as v1'),
    bal_d=(26.0, 'ballast bore (coins / steel discs <= 25.8)'),
    bal_len=(33.0, 'ballast bore depth from the block back face'),
    foot_d=(8.4, 'bump-on pocket (8 mm self-adhesive bump-on feet)'),
    foot_dep=(0.8, 'bump-on pocket depth'),
    cp_wall=(1.6, 'coupon ring wall outside the bore'),
    cp_depth=(3.0, 'coupon ring height: lip + the lens (to its back face at 2.25) + 0.75'),
    cp_pitch=(46.0, 'coupon ring centre spacing'),
    # ---- DESK-0008 stop-button module (vault BOM 2026-12-19: ONE momentary 16 mm metal button, TinyTronics
    #      ABS16CP11EB3V; press = stop, hold 2 s = reset).  Button numbers: TinyTronics page refused automated fetches;
    #      taken from the equivalent SparkFun COM-11967 (text: 16 mm thread, 1 mm pitch) and its datasheet renders
    #      scaled to that thread.  ALL NEEDS CHECK on the real button.
    btn_hole=(16.3, 'button panel hole: M16 x 1 thread + 0.3'),
    btn_head_d=(19.0, 'button head envelope (render: >= 18.1, clipped)'),
    btn_head_h=(4.0, 'head envelope above the plateau (render ~1.6 flange + LED ring cap; assumption)'),
    btn_below=(45.0, 'button length below the clamp face incl. its cable plug (render 34.7 to the tab ends + ~10 plug)'),
    btn_body_d=(12.0, 'rear body envelope below the thread (render 10.6)'),
    btn_thread_l=(20.9, 'thread length (render): clamp stack + nut must stay under it'),
    btn_nut_ac=(22.8, 'nut across corners (render: 20 AF / 22.8 AC)'),
    btn_nut_t=(4.0, 'nut thickness envelope (assumption)'),
    mod_rail_clr=(0.2, 'rail / base channel play per side (concept A1)'),
    rail_y0=(5.0, 'rail front end y: 12.9 behind the channel lead, room for the USB-C cable to drop to the desk'),
    usb_gw=(4.6, 'USB-C cable groove in the rail BOTTOM (cable on the desk, rail straddles it): 3.5 + 0.55 per side'),
    usb_gd=(3.0, 'USB-C groove height above the rail bottom (tunnel 1.7 + 3.0 = 4.7 for the 3.5 cable)'),
    tng_l=(24.0, 'latch tongue length (rail front end, cut free by one slot; bends down into the 1.7 desk gap)'),
    tng_gap=(0.6, 'slot beside the latch tongue'),
    lat_h=(1.2, 'latch barb height above the rail top (0.3 roof gap -> 0.9 catch, tongue bends 0.9)'),
    lat_flat=(1.0, 'latch barb flat top length'),
    lat_play=(0.3, 'barb / base pocket play front and back; bar / tail end gap'),
    pod_x0=(28.0, 'pod inner (left) face x: 1 mm beside the 54 wide base'),
    pod_wall=(2.4, 'pod walls (4+ perimeters)'),
    pod_cav=(34.0, 'pod cavity x: nut 22.8 AC + 5.6 finger room per side'),
    pod_panel=(3.0, 'pod face panel thickness = button clamp stack (the face lies in the base front / bezel front plane)'),
    btn_py=(-19.0, 'button centre on the face, puck-frame y (display centre 0, image bottom edge -16.2); as low as the\n'
                   '                 button rear end allows (8 mm cable room under it)'),
    top_flat=(12.0, 'pod top: flat for this length behind the face top (cavity ceiling = 34 wide bridge), then 45 deg down'),
    pod_back=(45.7, 'pod back face y: button rear end + plug (y 35.3) + 8 mm for the cable bend'),
    cable_room=(8.0, 'room under the button plug for the cable bend (open cavity bottom)'),
    cab_w=(6.0, 'button cable groove width (arm and bar bottoms)'),
    cab_d=(4.0, 'button cable groove height'),
    pod_blk=(11.0, 'solid corner blocks in the pod bottom carrying the pod bump-ons'),
    pod_blk_h=(3.0, 'corner block height'),
    arm_w=(10.0, 'side arm width (pod back -> rear bar, beside the base)'),
    arm_h=(9.0, 'side arm and rear bar height'),
    bar_d=(11.0, 'rear bar depth along y (behind the base tail; one bump-on)'),
    bar_x0=(-13.0, 'rear bar left end x (right end = pod outer side: its foot keeps a press along the button axis\n'
                   '                 from tipping the unit back)'),
    cab_x2=(12.0, 'button cable exit x at the back of the bar (beside the USB-C cable)'),
)
V = {k: v[0] for k, v in P.items()}
DEG = math.pi / 180
S, C = math.sin(V['tilt'] * DEG), math.cos(V['tilt'] * DEG)


def fx(v, n=4):
    return round(float(v), n)


# ---- board placement (board.py) and derived z levels (P)
Z_LENS_FRONT = -(V['lip_t'] - B.LENS_STEP_H)                           # -0.4 lens step front
Z_LENS_BACK = -V['lip_t'] - (B.LENS_T - B.LENS_STEP_H)                 # -2.25 lens back (shoulder 1.35 behind the lip)
Z_OFF, M_V2P, v2p = B.placement_v2(V['lip_t'])                         # nominal PANEL_T
Z_PCB_FRONT = v2p(0, 0, -B.PCB_T)[2]                                  # -3.975
Z_PCB_BACK = v2p(0, 0, 0)[2]                                          # -5.575
T_THIN, T_THICK = B.PANEL_T_RANGE
Z_PCB_BACK_THIN = Z_LENS_FRONT - T_THIN - B.PCB_T                      # -5.425
Z_PCB_BACK_THICK = Z_LENS_FRONT - T_THICK - B.PCB_T                    # -5.825
Z_COV_IN = round(Z_PCB_BACK_THICK - B.BACK_T - V['comp_gap'], 2)       # -9.78 cover inner face
Z_BACK = round(Z_COV_IN - V['cov_t'], 2)                               # -11.78 puck back
PUCK_D = -Z_BACK
GRV_Z0 = Z_BACK + V['grv_up']
NUB_TIP = round(Z_PCB_BACK_THIN + V['nub_pre'], 3)                     # -5.125
KEYS_P = {k: v2p(x, y, B.KEY_TOP) for k, (x, y) in B.KEYS.items()}     # plunger tops, nominal stack
TUBE_TOP = round(KEYS_P['Key3'][2] - (T_THICK - B.PANEL_T) - V['tube_gap'], 3)   # -8.725
USB_P = v2p(B.USB_X, B.USB_MOUTH_Y, B.USB_Z)                           # (0, -21.6, -7.245)
USB_ZC = USB_P[2]
USB_Z0, USB_Z1 = USB_ZC - 3.5 - V['usb_clr'], USB_ZC + 3.5 + V['usb_clr']    # pocket / notch z_P range
TAB_TOP = round(Z_LENS_FRONT - T_THIN + 0.4, 3)                        # PCB tab notch stops 0.4 in front of the thinnest PCB
FPC_Z0, FPC_Z1 = Z_BACK - 0.1, -V['lip_t'] + 0.3   # FPC notch: from the back (board enters there) 0.3 into the lip: LIB-0037's
#                                   touch FPC leaves the lens edge at shoulder level (P z -1.175 .. -0.9); 0.6 front wall stays

R_BORE = round(B.LENS_D / 2 + V['lens_tol'] + V['fit_clr'], 4)        # 19.505
R_RIB_TIP = round(B.LENS_D / 2 - V['rib_crush'], 4)                    # 19.205
R_RIB_AX = R_RIB_TIP + V['rib_d'] / 2
RIB_Z0, RIB_Z1 = -V['lip_t'] + 0.3, Z_LENS_BACK - 0.2                  # rib from inside the lip to past the lens back
RIBS = [0.0, 40.0, 140.0, 180.0, 220.0, 320.0]                         # clear of the FPC (60..120) and USB (242..298) notches
WIN_D = round(B.LENS_STEP_D + 2 * V['win_clr'], 3)                     # 36.27
R_COV = R_BORE - V['cov_clr']
R_GRV = R_BORE + V['grv_d']
R_FPC = B.FPC_R + V['fpc_clr']
X_FPC = B.FPC_W + V['fpc_clr'] + 0.2
ARMS = [(144.0, 'A1'), (180.0, 'A2'), (340.0, 'A3')]   # arm roots (deg, P): clear of the tongues, key tubes, FPC + USB notches
TNG = [(a, r, f"T{int(a)}") for a, r in B.PRESS_SPOTS]
TUBE_SIDE = {'Key3': 'BOOT', 'Key4': 'RESET'}

# puck centre height: lowest plug point (y_P mouth - plug_l, z_P centre - 3.5) at bend_z above the desk
Y_PLUG_END = USB_P[1] - V['plug_l']
HC = math.ceil(V['bend_z'] - (Y_PLUG_END * C + (USB_ZC - 3.5) * S))
H_TOP = round(HC + (Z_BACK - V['sock_gap']) * S, 3)
CP_BORES = [-0.5, 0.0, 0.5, 1.0]                                       # coupon bore offsets from 2 * R_BORE


def p2w(p):
    x, y, z = p
    return (x, S * y - C * z, C * y + S * z + HC)


def p2w_dir(d):
    x, y, z = d
    return (x, S * y - C * z, C * y + S * z)


def matmul(a, b):
    return B.matmul(a, b)


M_P2W = [[1, 0, 0, 0], [0, S, -C, 0], [0, C, S, HC]]
M_V2W = matmul(M_P2W, M_V2P)
M_LENS2P = [[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, Z_LENS_FRONT - LENS_M_FRONT]]
M_LENS2W = matmul(M_P2W, M_LENS2P)
CP_PARK = (-(V['base_w'] / 2 + 12.0 + V['cp_pitch'] / 2 + 25.0), 0.0)  # coupon parked beside the base in W (-X: the
#                                                                        button module pod is on the +X side)
# ---- DESK-0008 button module (W frame; the module stands on the desk beside the base on the same 8 mm bump-ons:
#      bottoms at z 0).  The button face lies in the bezel front plane (P z = 0), tilted with the display (V['tilt']).
N_W = p2w_dir((0, 0, 1))                                                # button axis, outward (= display normal)
UP_P = p2w_dir((0, 1, 0))                                               # 'up' in the face plane
POD_X = (V['pod_x0'], V['pod_x0'] + 2 * V['pod_wall'] + V['pod_cav'])
BTN_PX = (POD_X[0] + POD_X[1]) / 2                                     # button x (W = P)
BTN_W = p2w((BTN_PX, V['btn_py'], 0.0))                                 # button centre on the clamp face (W)
R_NUT = (V['btn_nut_ac'] + 9.0) / 2                                     # nut-turning room radius
PY_TOP = V['btn_py'] + R_NUT + V['pod_wall'] / C + 0.5 / C              # face top (P y): ceiling 0.5 over the nut room
POD_A = (-HC * S / C, 0.0)                                              # face meets the desk plane (W y, z)
POD_B = p2w((0, PY_TOP, 0))[1:]                                         # face top
POD_B2 = (POD_B[0] + V['top_flat'], POD_B[1])
POD_C = (V['pod_back'], POD_B[1] - (V['pod_back'] - POD_B2[0]))         # 45 deg down to the back face
RAIL_K = (V['dt_w1'] - V['dt_w0']) / V['dt_h']
RAIL_TOP = V['dt_h'] - 0.3
BAR_Y = (V['tail_end'] + V['lat_play'], V['tail_end'] + V['lat_play'] + V['bar_d'])
BAR_YM = (BAR_Y[0] + BAR_Y[1]) / 2
ARM_X = (POD_X[0], POD_X[0] + V['arm_w'])
CAB_X1 = (ARM_X[0] + ARM_X[1]) / 2
TNG_X = -(V['usb_gw'] / 2 + 1.2)                                        # tongue inner face (slot from here to -x)
LAT_X = (-(V['dt_w0'] - 2 * V['mod_rail_clr'] + RAIL_K * RAIL_TOP) / 2 + 0.8, TNG_X - V['tng_gap'] - 0.5)
LAT_Y0 = V['rail_y0'] + 0.5                                             # barb ramp start
LAT_R = math.tan(30 * DEG)
LAT_Y5 = LAT_Y0 + V['lat_h'] / LAT_R + V['lat_flat'] + (RAIL_TOP + V['lat_h'] - V['dt_h'])   # rear face at the roof
LAT_POCKET = (LAT_Y0 - 0.5, LAT_Y5 + V['lat_play'])                     # base roof pocket y range (rear wall = catch)
# button cable (W x, y) on the desk: pod cavity -> arm groove -> along the bar -> out at the back
CAB_PATH = [(CAB_X1, V['pod_back'] - V['pod_wall'] - 4.0), (CAB_X1, BAR_YM), (V['cab_x2'], BAR_YM),
            (V['cab_x2'], BAR_Y[1] + 3.0)]
MOD_FEET = [(POD_X[0] + 6.2, POD_A[0] + 6.0), (POD_X[1] - 6.2, POD_A[0] + 6.0),
            (POD_X[1] - 6.2, V['pod_back'] - 6.2), (POD_X[0] + V['arm_w'] + 6.2, V['pod_back'] - 6.2),
            (V['bar_x0'] + 5.5, BAR_YM), (POD_X[1] - 5.5, BAR_YM)]
BASE_FEET = [(-20.0, -14.0), (20.0, -14.0), (-20.0, V['tail_end'] - 7.0), (20.0, V['tail_end'] - 7.0)]


def rail_w(z):
    """male rail width at height z above the base bottom: the base channel offset by mod_rail_clr per side"""
    return V['dt_w0'] - 2 * V['mod_rail_clr'] + RAIL_K * z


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

    def label(self, name, text, x, y, z_top, h=4.0, deb=0.6):
        self.c("sketch.create", plane="XY", offset=f"{fx(z_top - deb)} mm", name=f"{name}_sk")
        self.c("sketch.text", text=text, at=[fx(x), fx(y)], height=f"{h} mm", align="center",
               vertical_align="middle", font="Liberation Sans", bold=True)
        self.c("sketch.finish")
        self.c("solid.extrude", **self.tgt(dict(distance=f"{fx(deb + 0.1)} mm", operation="cut", name=name), "cut"))


def arc(cx, cy, r, a0, a1, n=None):
    n = n or max(4, int(abs(a1 - a0) / 3) + 1)
    return [(cx + r * math.cos((a0 + (a1 - a0) * i / n) * DEG), cy + r * math.sin((a0 + (a1 - a0) * i / n) * DEG))
            for i in range(n + 1)]


def rot(pts, a):
    ca, sa = math.cos(a * DEG), math.sin(a * DEG)
    return [(u * ca - v * sa, u * sa + v * ca) for u, v in pts]


def arm_angles(root):
    rm = R_COV - V['arm_t'] / 2
    span = V['arm_len'] / rm / DEG
    end = root + span
    barb0 = end - V['barb_len'] / R_COV / DEG
    w = V['arm_slot'] / R_COV / DEG
    return span, end, barb0, w


def cover_outline():
    """Cover disc outline with the 3 snap-arm slots, CCW, as ONE polygon: outer rim along each arm to its end, in to
    the arm's inner face, back along it to the root, across the slot root, along the slot's body side to past the end
    slot, out to the rim.  rs0 / rs1 = slot body side / arm inner face."""
    rs0 = R_COV - V['arm_t'] - V['arm_slot']
    rs1 = R_COV - V['arm_t']
    arms = sorted([(r,) + arm_angles(r) for r, _ in ARMS])
    pts = []
    for i, (root, span, end, barb0, w) in enumerate(arms):
        nxt = arms[(i + 1) % len(arms)][0] + (360.0 if i == len(arms) - 1 else 0.0)
        pts += arc(0, 0, R_COV, root, end)                       # arm outer face
        pts += arc(0, 0, rs1, end, root)                         # arm inner face back to the root
        pts += arc(0, 0, rs0, root, end + w)                     # slot body side, past the end slot
        pts += arc(0, 0, R_COV, end + w, nxt)                    # rim to the next arm root
    return pts


def tongue_slot(a, r_root):
    tw, ts, rt = V['tng_w'] / 2, V['tng_slot'], B.PRESS_SPOTS[0][1] + V['nub_d'] / 2
    r0 = r_root - 0.4      # slots run 0.4 past the thickness step: a slot end on the step plane failed the 0.68 merge
    u = [(r0, -tw - ts), (rt + ts, -tw - ts), (rt + ts, tw + ts), (r0, tw + ts), (r0, tw), (rt, tw),
         (rt, -tw), (r0, -tw)]
    return rot(u, a), rt


# ----------------------------------------------------------------------------- parts
def bezel(s):
    s.body = parts.fname(BEZEL)
    s.c("component.create", name=s.body, activate=True)
    s.cyl("BezelShell", 2 * V['puck_r'], PUCK_D, (0, 0, Z_BACK), "Z", "new")
    s.c("solid.chamfer", edges=[[V['puck_r'], 0, 0]], distance="1.0 mm", body=s.body, name="BezelFrontChamfer")
    s.cyl("BezelBore", 2 * R_BORE, PUCK_D - V['lip_t'] + 0.1, (0, 0, Z_BACK - 0.1), "Z", "cut")
    s.cyl("BezelWindow", WIN_D, V['lip_t'] + 0.2, (0, 0, -V['lip_t'] - 0.1), "Z", "cut")
    s.cone("BezelWindowChamfer", WIN_D, WIN_D + 2 * (V['win_ch'] + 0.1), V['win_ch'] + 0.1,
           (0, 0, -V['win_ch']), "Z", "cut")
    # PCB USB tab (y -0.09, 45 deg sides) + tab_clr, from the back to TAB_TOP
    o = V['tab_clr'] * math.sqrt(2)
    tab_v = [(B.TAB_L1 - o - 9.0, 9.0), (B.TAB_L1 - o - (B.TAB_Y - V['tab_clr']), B.TAB_Y - V['tab_clr']),
             (B.TAB_L2 + o + (B.TAB_Y - V['tab_clr']), B.TAB_Y - V['tab_clr']), (B.TAB_L2 + o + 9.0, 9.0)]
    s.prism("BezelTabNotch", "XY", Z_BACK - 0.1, [v2p(x, y)[:2] for x, y in tab_v], TAB_TOP - Z_BACK + 0.1, "cut")
    s.box("BezelUsbNotch", (-V['usb_w'] / 2, V['usb_w'] / 2), (-V['puck_r'] - 1, -17.0), (Z_BACK - 0.1, USB_Z1), "cut")
    # panel FPC fold over the PCB's top edge: strip |x| <= X_FPC out to R_FPC
    a0 = math.degrees(math.asin(X_FPC / R_FPC))
    fpc = [(-X_FPC, 12.0), (X_FPC, 12.0)] + arc(0, 0, R_FPC, 90 - a0, 90 + a0)
    s.prism("BezelFpcNotch", "XY", FPC_Z0, fpc, FPC_Z1 - FPC_Z0, "cut")
    s.cyl("BezelSnapGroove", 2 * R_GRV, V['grv_w'], (0, 0, GRV_Z0), "Z", "cut")
    for root, tag in ARMS:
        _, end, barb0, _ = arm_angles(root)
        a = (end + barb0) / 2 * DEG
        d = (math.cos(a), math.sin(a), 0)
        s.cyl(f"BezelRelease{tag}", 1.5, V['puck_r'] - R_BORE + 1.0,
              ((R_BORE - 0.5) * d[0], (R_BORE - 0.5) * d[1], GRV_Z0 + V['barb_ax'] / 2), list(d), "cut")
    # crush ribs round the lens (joined after every bore cut): rib + cone lead at the back end
    for a in RIBS:
        x, y = R_RIB_AX * math.cos(a * DEG), R_RIB_AX * math.sin(a * DEG)
        s.cyl(f"BezelRib{int(a)}", V['rib_d'], RIB_Z0 - RIB_Z1, (x, y, RIB_Z1), "Z", "join")
        s.cone(f"BezelRibLead{int(a)}", 0.2, V['rib_d'], V['rib_lead'], (x, y, RIB_Z1 - V['rib_lead']), "Z", "join")


def cover(s):
    s.body = parts.fname(COVER)
    s.c("component.create", name=s.body, activate=True)
    s.prism("CoverPlate", "XY", Z_BACK, cover_outline(), V['cov_t'], "new")
    for root, tag in ARMS:
        span, end, barb0, w = arm_angles(root)
        bend = end - 0.4                      # stop short of the arm end face (no coplanar faces in the union)
        am = (barb0 + bend) / 2
        z0, z1 = GRV_Z0, GRV_Z0 + V['barb_ax']
        r0, r1 = R_COV - 0.3, R_COV + V['barb_h']
        s.c("sketch.create", plane={"origin": [0, 0, 0], "x_dir": [fx(math.cos(am * DEG), 9), fx(math.sin(am * DEG), 9), 0],
                                    "y_dir": [0, 0, 1]}, name=f"CoverBarb{tag}_sk")
        s.c("sketch.line", points=[[fx(r0), fx(z0)], [fx(r1), fx(z0)], [fx(r1), fx(z1 - 0.6)], [fx(r1 - 0.6), fx(z1)],
                                   [fx(r0), fx(z1)]], closed=True)
        s.c("sketch.finish")
        s.c("solid.revolve", **s.tgt(dict(axis="y", angle=f"{fx(bend - barb0)} deg", direction="symmetric",
                                          operation="join", name=f"CoverBarb{tag}"), "join"))
    for a, r, tag in TNG:
        r_root = r - V['tng_len']
        u, rt = tongue_slot(a, r_root)
        s.prism(f"CoverTongueSlot{tag}", "XY", Z_BACK - 0.1, u, V['cov_t'] + 0.2, "cut")
        tw = V['tng_w'] / 2 + V['tng_slot']
        thin = rot([(r_root, -tw), (rt + V['tng_slot'], -tw), (rt + V['tng_slot'], tw), (r_root, tw)], a)
        s.prism(f"CoverTongueThin{tag}", "XY", Z_BACK + V['tng_t'], thin, Z_COV_IN - Z_BACK - V['tng_t'] + 0.1, "cut")
    for k, (x, y, zk) in KEYS_P.items():
        s.cyl(f"CoverTube{TUBE_SIDE[k]}", V['tube_d'], TUBE_TOP - Z_COV_IN + 0.3, (x, y, Z_COV_IN - 0.3), "Z", "join")
    for a, r, tag in TNG:
        x, y = r * math.cos(a * DEG), r * math.sin(a * DEG)
        zb = Z_BACK + V['tng_t'] - 0.3
        s.cyl(f"CoverNub{tag}", V['nub_d'], NUB_TIP - zb, (x, y, zb), "Z", "join")
    for k, (x, y, zk) in KEYS_P.items():
        s.cyl(f"CoverPin{TUBE_SIDE[k]}", V['pin_d'], PUCK_D, (x, y, Z_BACK - 0.1), "Z", "cut")


def base(s):
    s.body = parts.fname(BASE)
    s.c("component.create", name=s.body, activate=True, grounded=True)
    t = math.tan(V['tilt'] * DEG)
    yb, rr, w = V['base_back'], V['base_round'], V['base_w']
    prof = [(-HC * t, 0.0), (yb, 0.0)] + arc(yb - rr, H_TOP - rr, rr, 0, 90, 6) + [((H_TOP - HC) * t, H_TOP)]
    s.prism("BaseBlock", "YZ", -w / 2, prof, w, "new")
    s.c("solid.fillet", edges=[[w / 2, yb, H_TOP / 3], [-w / 2, yb, H_TOP / 3]], radius=f"{rr} mm", body=s.body,
        name="BaseBackCorners")
    s.box("BaseTail", (-w / 2, w / 2), (yb - rr - 1.0, V['tail_end']), (0, V['tail_t']), "join")
    s.c("solid.fillet", edges=[[w / 2, V['tail_end'], V['tail_t'] / 2], [-w / 2, V['tail_end'], V['tail_t'] / 2]],
        radius=f"{rr} mm", body=s.body, name="BaseTailCorners")
    zp = Z_BACK - V['sock_gap']
    zw = list(p2w_dir((0, 0, 1)))
    s.cyl("BaseSocket", 2 * (V['puck_r'] + V['sock_clr']), 20.0, p2w((0, 0, zp)), zw, "cut")
    s.cyl("BaseSocketRecess", 2 * V['sock_rec_r'], V['sock_rec_d'] + 0.3, p2w((0, 0, zp - V['sock_rec_d'])), zw, "cut")
    quad = [(-18.0, USB_Z0), (-18.0, USB_Z1), (-120.0, USB_Z1), (-120.0, USB_Z0)]
    s.prism("BasePlugPocket", "YZ", -V['usb_w'] / 2, [p2w((0, a, b))[1:] for a, b in quad], V['usb_w'], "cut")
    y_front = ((V['dt_h'] - HC) * S - USB_Z1) / C
    dt = [(-V['dt_w0'] / 2, -0.1), (V['dt_w0'] / 2, -0.1), (V['dt_w1'] / 2, V['dt_h']), (-V['dt_w1'] / 2, V['dt_h'])]
    s.prism("BaseDovetail", "XZ", y_front, dt, V['tail_end'] - y_front + 0.5, "cut")
    d = (V['dt_w1'] - V['usb_w']) / 2
    # SolidCraft 0.68 refused v1's lead ("imprinting on a face failed"): its sides x +-dt_w1/2 ended exactly on the
    # dovetail roof edges.  The lead is 0.3 wider each side (cuts 0.3 into the flanks over these 8 mm only) and its
    # 45 deg slant runs on 0.3 into the pocket void (same shape there)
    e = 0.3
    lead = [(-V['dt_w1'] / 2 - e, -0.1), (V['dt_w1'] / 2 + e, -0.1), (V['dt_w1'] / 2 + e, V['dt_h']),
            (V['usb_w'] / 2 - e, V['dt_h'] + d + 2 * e), (-V['usb_w'] / 2 + e, V['dt_h'] + d + 2 * e),
            (-V['dt_w1'] / 2 - e, V['dt_h'])]
    y_back = ((V['dt_h'] + d - HC) * S - USB_Z0) / C
    y_fw = ((V['dt_h'] + d - HC) * S - USB_Z1) / C
    s.prism("BaseChannelLead", "XZ", y_fw, lead, y_back - y_fw, "cut")
    # DESK-0008 latch: pocket in the channel roof for the barb on the module rail (rear wall = the catch).  Full
    # channel width (+0.3 into the flanks: no edge on the roof edge): a pocket only over the barb cut the roof bridge
    # and Bambu warned "floating cantilever"; full width the pocket roof is one clean 24.6 bridge
    s.box("BaseLatchPocket", (-V['dt_w1'] / 2 - 0.3, V['dt_w1'] / 2 + 0.3), LAT_POCKET,
          (V['dt_h'] - 0.1, RAIL_TOP + V['lat_h'] + V['lat_play']), "cut")
    zb = V['tail_t'] + 1.0 + V['bal_d'] / 2
    r = V['bal_d'] / 2
    tear = arc(0, zb, r, -45 - 180, 45, 40) + [(0, zb + r * math.sqrt(2))]
    s.prism("BaseBallast", "XZ", yb - V['bal_len'], tear, V['bal_len'] + 0.5, "cut")
    for i, (x, y) in enumerate(BASE_FEET):
        s.cyl(f"BaseFoot{i + 1}", V['foot_d'], V['foot_dep'] + 0.1, (x, y, -0.1), "Z", "cut")
    return y_front, zb


def coupon_rings():
    """(bore d, centre x, y, label side) for the 4 coupon rings, 2 x 2."""
    out = []
    p = V['cp_pitch'] / 2
    for i, off in enumerate(CP_BORES):
        cx, cy = (-p if i % 2 == 0 else p), (p if i < 2 else -p)
        out.append((round(2 * R_BORE + off, 2), cx, cy, -1 if i % 2 == 0 else 1))
    return out


def coupon(s):
    """Print frame: front (lip) face on z 0, ring up +Z; per ring the v2 lens seat (window, lip, bore, 6 crush ribs,
    FPC notch toward +Y) at bore d = 2 R_BORE + offset, ribs and window scaled with it, size label on a side tab."""
    s.body = parts.fname(COUPON)
    s.c("component.create", name=s.body, activate=True)
    dep, cw = V['cp_depth'], V['cp_wall']
    rings = coupon_rings()
    # square frame of low bars through the ring centres first (one piece), rings and label tabs join onto it
    p = V['cp_pitch'] / 2
    first = True
    for nm, x, y in (("CpBarTop", (-p - 1.5, p + 1.5), (p - 1.5, p + 1.5)), ("CpBarR", (p - 1.5, p + 1.5), (-p, p)),
                     ("CpBarBot", (-p - 1.5, p + 1.5), (-p - 1.5, -p + 1.5)), ("CpBarL", (-p - 1.5, -p + 1.5), (-p, p))):
        s.box(nm, x, y, (0, 1.6), "new" if first else "join")
        first = False
    for d, cx, cy, side in rings:
        tag = f"{d:.1f}".replace('.', '_')
        s.cyl(f"CpRing{tag}", d + 2 * cw, dep, (cx, cy, 0), "Z", "join")
        ro = d / 2 + cw
        s.box(f"CpTab{tag}", (cx + side * (ro - 1.0), cx + side * (ro + 11.0)) if side > 0 else
              (cx + side * (ro + 11.0), cx + side * (ro - 1.0)), (cy - 4.5, cy + 4.5), (0, dep), "join")
    for d, cx, cy, side in rings:
        tag = f"{d:.1f}".replace('.', '_')
        rb = d / 2
        s.cyl(f"CpBore{tag}", d, dep - V['lip_t'] + 0.1, (cx, cy, V['lip_t']), "Z", "cut")
        s.cyl(f"CpWindow{tag}", WIN_D, V['lip_t'] + 0.2, (cx, cy, -0.1), "Z", "cut")
        s.cone(f"CpWindowCh{tag}", WIN_D + 2 * (V['win_ch'] + 0.1), WIN_D, V['win_ch'] + 0.1, (cx, cy, -0.1), "Z", "cut")
        rf = R_FPC - R_BORE + rb
        a0 = math.degrees(math.asin(X_FPC / rf))
        fpc = [(cx - X_FPC, cy + 12.0), (cx + X_FPC, cy + 12.0)] + arc(cx, cy, rf, 90 - a0, 90 + a0)
        s.prism(f"CpFpc{tag}", "XY", -FPC_Z1, fpc, dep + FPC_Z1 + 0.1, "cut")
        for a in RIBS:
            ra = rb - (R_BORE - R_RIB_AX)
            x, y = cx + ra * math.cos(a * DEG), cy + ra * math.sin(a * DEG)
            s.cyl(f"CpRib{tag}_{int(a)}", V['rib_d'], RIB_Z0 - RIB_Z1, (x, y, -RIB_Z0), "Z", "join")
            s.cone(f"CpRibLead{tag}_{int(a)}", V['rib_d'], 0.2, V['rib_lead'], (x, y, -RIB_Z1), "Z", "join")
        lx = cx + side * (rb + cw + 5.0)
        s.label(f"CpLabel{tag}", f"{d:.1f}", lx, cy, dep)
    return rings


def face_plane(z_p):
    """sketch plane parallel to the button face at puck-frame depth z_p: sketch (u, v) = (x, P y), normal = N_W"""
    return {"origin": [fx(v) for v in p2w((0, 0, z_p))], "x_dir": [1, 0, 0], "y_dir": [fx(v, 9) for v in UP_P]}


def btn_module(s):
    """DESK-0008: a wedge pod beside the base (+X) whose face lies in the bezel front plane (tilted with the display),
    the 16 mm button through it; a side arm and a rear bar behind the base carry a dovetail rail that slides into the
    base channel from behind and clicks in (barb on a tongue at the rail front, pocket in the channel roof).
    Cables on the desk under bottom grooves (rail: USB-C; arm + bar: button cable, 2 bends = strain relief).
    Printed as it stands (bottom on the bed): the cavity is open at the bottom, its ceiling a 34 wide bridge."""
    s.body = parts.fname(BTNMOD)
    s.c("component.create", name=s.body, activate=True)
    wall, pan = V['pod_wall'], V['pod_panel']
    prof = [POD_A, POD_B, POD_B2, POD_C, (V['pod_back'], 0.0)]
    s.prism("ModPod", "YZ", POD_X[0], prof, POD_X[1] - POD_X[0], "new")
    s.box("ModArm", ARM_X, (V['pod_back'] - 1.0, BAR_Y[0] + 1.0), (0.0, V['arm_h']), "join")
    s.box("ModBar", (V['bar_x0'], POD_X[1]), BAR_Y, (0.0, V['arm_h']), "join")
    rail = [(-rail_w(0.0) / 2, 0.0), (rail_w(0.0) / 2, 0.0), (rail_w(RAIL_TOP) / 2, RAIL_TOP),
            (-rail_w(RAIL_TOP) / 2, RAIL_TOP)]
    s.prism("ModRail", "XZ", V['rail_y0'], rail, BAR_Y[0] + 1.0 - V['rail_y0'], "join")
    # latch barb on the tongue (30 deg lead toward the base, 45 deg back face = firm pull releases it)
    rt, h = RAIL_TOP, V['lat_h']
    y1 = LAT_Y0 + h / LAT_R
    barb = [(LAT_Y0, rt - 0.3), (LAT_Y0, rt), (y1, rt + h), (y1 + V['lat_flat'], rt + h),
            (y1 + V['lat_flat'] + h, rt), (y1 + V['lat_flat'] + h, rt - 0.3)]
    s.prism("ModLatchBarb", "YZ", LAT_X[0], barb, LAT_X[1] - LAT_X[0], "join")
    # cavity: inner face pan behind the face, flat ceiling wall below the top, 45 deg ceiling, back wall
    def face_y(z, zp):                                      # W y of the plane P z = zp at height z
        yp = (z - HC + S * zp) / C
        return S * yp - C * zp
    zc = POD_B[1] - wall
    cav = [(face_y(-0.1, -pan), -0.1), (face_y(zc, -pan), zc), (POD_B2[0] + wall - wall * math.sqrt(2), zc),
           (V['pod_back'] - wall, POD_B[1] - (V['pod_back'] - wall - POD_B2[0]) - wall * math.sqrt(2)),
           (V['pod_back'] - wall, -0.1)]
    s.prism("ModPodCavity", "YZ", POD_X[0] + wall, cav, V['pod_cav'], "cut")
    blk, bh = V['pod_blk'], V['pod_blk_h']
    yf = face_y(0.0, -pan)
    for nm, xx, yy in (("ModBlockFL", (POD_X[0] + wall - 0.1, POD_X[0] + wall + blk), (yf - 0.5, yf + blk)),
                       ("ModBlockFR", (POD_X[1] - wall - blk, POD_X[1] - wall + 0.1), (yf - 0.5, yf + blk)),
                       ("ModBlockBR", (POD_X[1] - wall - blk, POD_X[1] - wall + 0.1),
                        (V['pod_back'] - wall - blk, V['pod_back'] - wall + 0.1)),
                       ("ModBlockBL", (ARM_X[1] - 0.1, ARM_X[1] + blk),
                        (V['pod_back'] - wall - blk, V['pod_back'] - wall + 0.1))):
        s.box(nm, xx, yy, (0.0, bh), "join")
    # button hole: flat-topped teardrop (the hole axis is 25 deg off horizontal), cut along the axis through the panel
    r = V['btn_hole'] / 2
    vf = r + 1.0                                            # flat top 1.0 above the circle (45 deg tangents up to it)
    xf = r * math.cos(45 * DEG) - (vf - r * math.sin(45 * DEG))
    hole = arc(BTN_PX, V['btn_py'], r, 135, 405, 60) + [(BTN_PX + xf, V['btn_py'] + vf), (BTN_PX - xf, V['btn_py'] + vf)]
    s.c("sketch.create", plane=face_plane(-pan - 0.1), name="ModButtonHole_sk")
    s.c("sketch.line", points=[[fx(u), fx(v)] for u, v in hole], closed=True)
    s.c("sketch.finish")
    s.c("solid.extrude", **s.tgt(dict(distance=f"{fx(pan + 0.2)} mm", operation="cut", name="ModButtonHole"), "cut"))
    # rail bottom groove (USB-C), latch tongue slot
    s.box("ModUsbGroove", (-V['usb_gw'] / 2, V['usb_gw'] / 2), (V['rail_y0'] - 0.1, BAR_Y[1] + 0.1),
          (-0.1, V['usb_gd']), "cut")
    s.box("ModTongueSlot", (TNG_X - V['tng_gap'], TNG_X), (V['rail_y0'] - 0.1, V['rail_y0'] + V['tng_l']),
          (-0.1, RAIL_TOP + 0.1), "cut")
    # button cable: notch through the pod back wall, groove under the arm, along the bar, out at the back
    hw = V['cab_w'] / 2
    s.box("ModCableNotch", (CAB_X1 - hw, CAB_X1 + hw), (V['pod_back'] - wall - 0.1, V['pod_back'] + 0.1),
          (-0.1, V['cab_d']), "cut")
    for k, ((xa, ya), (xb, yb)) in enumerate(zip(CAB_PATH, CAB_PATH[1:])):
        s.box(f"ModCableGroove{k + 1}", (min(xa, xb) - hw, max(xa, xb) + hw), (min(ya, yb) - hw, max(ya, yb) + hw),
              (-0.1, V['cab_d']), "cut")
    for i, (x, y) in enumerate(MOD_FEET):
        s.cyl(f"ModFoot{i + 1}", V['foot_d'], V['foot_dep'] + 0.1, (x, y, -0.1), "Z", "cut")
    for nm, txt, v, hh in (("ModLabelStop", "STOP", V['btn_py'] - r - 6.5, 6.0),
                           ("ModLabelReset", "HOLD 2 s: RESET", V['btn_py'] - r - 14.0, 3.0)):
        s.c("sketch.create", plane=face_plane(-0.6), name=f"{nm}_sk")
        s.c("sketch.text", text=txt, at=[fx(BTN_PX), fx(v)], height=f"{hh} mm", align="center",
            vertical_align="middle", font="Liberation Sans", bold=True)
        s.c("sketch.finish")
        s.c("solid.extrude", **s.tgt(dict(distance="0.7 mm", operation="cut", name=nm), "cut"))


def build():
    s = Script()
    reg = parts.register()
    s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                             revision=REV, project=PROJECT))
    for k, (v, com) in P.items():
        s.c("parameters.add", name=k, expression=f"{v} {'deg' if k == 'tilt' else 'mm'}", comment=com)
    y_front, zb = base(s)
    for fn in (bezel, cover, coupon, btn_module):
        s.c("component.activate", component=0)
        fn(s)
    s.c("component.activate", component=0)
    s.c("file.insert_step", path=B.STEP, name=B.OCC)
    s.c("file.insert_step", path=LENS_STEP, name=LENS_OCC)
    s.c("solid.remove", bodies=LENS_DROP)
    for pn in (BASE, BEZEL, COVER, COUPON, BTNMOD):
        s.c("component.metadata.set", component=parts.fname(pn), part_number=pn,
            description=reg[pn]['Description'], revision=REV, bom_type="normal")
    for occ, pn in ((B.OCC, 'LIB-0031'), (LENS_OCC, 'LIB-0037')):
        s.c("component.metadata.set", component=occ, part_number=pn, description=reg[pn]['Description'],
            bom_type="purchased")
    # exports: puck parts in the puck frame, the coupon in its print frame (before the moves), base + button module in W
    for pn in (BEZEL, COVER, BASE, COUPON, BTNMOD):
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(pn, REV, ext)}", bodies=[parts.fname(pn)])
            if ext != 'step':
                p['quality'] = 'fine'
            s.c(f"file.export_{ext}", **p)
    for pn in (BEZEL, COVER):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world",
            matrix=[[fx(v, 12) for v in row] for row in M_P2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{parts.fname(COUPON)}:1", space="world",
        matrix=[[1, 0, 0, CP_PARK[0]], [0, 1, 0, CP_PARK[1]], [0, 0, 1, 0]], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{B.OCC}:1", space="world",
        matrix=[[fx(v, 12) for v in row] for row in M_V2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{LENS_OCC}:1", space="world",
        matrix=[[fx(v, 12) for v in row] for row in M_LENS2W], move_grounded=True)
    path = os.path.join(ROOT, VDIR, 'cad', f"{parts.fname(ASSY)}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(s.cmds, fh, indent=1)
        fh.write('\n')
    return path, dict(HC=HC, H_TOP=H_TOP, y_front=y_front, zb=zb, Z_BACK=Z_BACK, Z_COV_IN=Z_COV_IN, R_BORE=R_BORE,
                      NUB_TIP=NUB_TIP, TUBE_TOP=TUBE_TOP, USB=USB_P, WIN_D=WIN_D, TAB_TOP=TAB_TOP, FPC=(FPC_Z0, FPC_Z1))


if __name__ == '__main__':
    p, d = build()
    print(p, d)
