"""Generate the desk display v2g assembly script DESK-9008: v2f (DESK-9007) with a simpler stand.

    python3 desk_display/tools/gen_v2g.py         # writes desk_display/v2g_simple-stand/cad/DESK-9008_assy-desk-display-puck-v2g.json
    tools/build.sh desk_display/v2g_simple-stand  # or: solidcraft-cli run <json> --save <sc>
    python3 desk_display/tools/verify_v2g.py      # checks -> cad/DESK-9008.verify.log

Why (user 2026-12-30): "make standblock more simple". The user's answers to the follow-up questions (through the
coordinator):
  1. plain block shape: a simple rectangular block with one flat sloped face for the 25 deg puck socket; no curved
     shoulders, ribs or rounded wedge; same display height (centre 71 above the stand bottom), same socket and fit;
  2. open cable channel: the shaped R15 bend chamber and the tunnel become one straight, wide slot open at the bottom
     and the back that the USB-C cable drops into; the plug slot (plug in from below) stays.
Not asked to change, so kept from v2f: the 3 coin bores (7 + 7 side, rear along Y), bump-on feet with pockets at
foot_d/2 + 1.5 from the edge, and the parts DESK-0017 / 0018 / 0008 / 0020 (same generator functions, same PNs).

Parts:
  DESK-0021 stand-block-25-open-slot  side profile = a rectangle (y_trunc .. st_back, 0 .. H_TOP) with its front-top
                              corner cut off by ONE plane parallel to the display (the socket face); no rounds, no tail.
                              The v2f socket, socket recess, plug slot and side coin bores are the same cuts at the same
                              places. One cable slot (ch_w wide = the plug slot width, ch_roof high) runs straight
                              through the whole bottom from the front face to the back face; the rear coin bore sits
                              above its roof. The block reaches back to st_back (sized by the tipping check: without the
                              v2f tail the rear bump-ons are 5.7 inside the block's back face).
  DESK-0017 / 0018 / 0008 / 0020  unchanged: gen_v2f.bezel / cover / foot and gen_v2.btn_module, same commands.

Frames as v2f (gen_v2f docstring): puck frame P, desk frame W with the display centre at HC = 71.
Nothing here edits gen_v2f (or gen_v2 / gen_v2c): its functions are called, its constants read.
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
import gen_v2 as G  # noqa: E402
import gen_v2c as C2  # noqa: E402
import gen_v2f as F  # noqa: E402
from gen_v2f import *  # noqa: E402,F401,F403  (v2f constants: puck, plug, cable, foot; overridden below where v2g differs)

VDIR = 'desk_display/v2g_simple-stand'
REV = 'X1'
ASSY = 'DESK-9008'
STAND = 'DESK-0021'
STAND_V2F = F.STAND                                   # DESK-0019, the stand this one replaces
V = G.V
S, C = G.S, G.C
TAN, DEG = F.TAN, G.DEG

# ----------------------------------------------------------------------------- parameters (design intent in comments)
PG = dict(
    ch_w=(14.0, 'cable slot width = the plug slot width (one opening, no step for the cable to catch on): the Ø4 '
                'cable drops in from below with 5 mm each side'),
    ch_roof=(20.5, 'cable slot roof height: every cable bend from R15 to the largest that reaches the desk stays >= 1.0 '
                   'below it where it is not inside the plug slot (needs CH_ROOF_NEED = 19.87)'),
    st_back=(68.0, 'block back face y (W): sized by the tipping check (factor >= 1.5 with full ballast); the rear '
                   'bump-ons sit foot_d/2 + 1.5 inside it'),
)
VG = {k: v[0] for k, v in PG.items()}
V2F_STAND_ONLY = ('usb_cab_clr', 'tun_w', 'st_back', 'st_round', 'tail_len', 'st_tail_t')   # v2f stand-only values
VF2 = {k: v for k, v in F.VF.items() if k not in V2F_STAND_ONLY}    # v2f values v2g still uses (y_trunc, st_w, ...)
VF2.update(VG)

# ---- the cable slot roof: what the cable needs outside the plug slot, with a 1.0 gap
CAB_GAP = 1.0


def roof_need(gap=CAB_GAP, n=200):
    """lowest roof that keeps the Ø4 cable on every bend R15 .. R_MAX `gap` below it wherever the cable section is not
    fully inside the plug slot's P z band (shrunk by the cable radius + gap)"""
    lo, hi = F.SLOT_Z
    m = F.VF['usb_cab_d'] / 2 + gap
    need = 0.0
    radii = [F.VF['usb_cab_r'] + k * (F.R_MAX - 0.02 - F.VF['usb_cab_r']) / 10 for k in range(11)]
    for R in radii:
        for y, z in F.cable_arc(R, n):
            pz = F.w2p((0.0, y, z))[2]
            if lo + m <= pz <= hi - m:
                continue
            need = max(need, z + m)
    return need


CH_ROOF_NEED = round(roof_need(), 3)
CH_ROOF = VG['ch_roof']
CH_W2 = VG['ch_w'] / 2
TUN_ROOF = CH_ROOF                                   # (v2f name used by shared checks: the roof over the cable run)
# the cable slot starts at the plug slot's REAR edge on the bed (minus 0.05 so no sliver is left at the bed): from there
# forward the plug slot is already open to the bed, so the front face stays closed below the display as on v2f and the
# leaning strip of block in front of the plug slot keeps its v2f underside (the plug slot face, 25 deg from vertical)
# instead of a 3.3 mm flat strip of slot roof with both edges free.
PLUG_REAR_Y0 = round(TAN * (0.0 - F.HC) - F.SLOT_Z[0] / C, 3)    # plug slot rear face (P z = SLOT_Z[0]) at W z 0
CH_Y0 = round(PLUG_REAR_Y0 - 0.05, 3)

# ---- stand block (W)
W2 = F.W2
YB = VG['st_back']
Y_END = YB                                           # no tail: the footprint ends at the block's back face
Y_TOPF = round((F.H_TOP - F.HC) * TAN, 3)            # where the sloped (display-plane) face meets the flat top
FOOT_E = round(V['foot_d'] / 2 + 1.5, 3)             # bump-on pocket centre from the outer edges (1.5 wall)
FX_ = round(W2 - FOOT_E, 3)
FEET = [(-FX_, VF2["y_trunc"] + FOOT_E), (FX_, VF2["y_trunc"] + FOOT_E),
        (-FX_, round(YB - FOOT_E, 3)), (FX_, round(YB - FOOT_E, 3))]
CW, RB = F.CW, F.RB
Z_REAR = round(CH_ROOF + CW + RB, 3)                  # rear bore axis: floor 1.2 over the cable slot roof


def tear_xz(zc, r=None, n=40):
    r = r or RB
    return G.arc(0, zc, r, -45 - 180, 45, n) + [(0, zc + r * math.sqrt(2))]


def _rear_y0():
    """front face of the rear bore: every point of its teardrop (in its x-z section) at least CW behind the plane of the
    socket recess floor (the socket and its recess lie in front of that plane)"""
    n = F.p2w_dir((0, 0, 1))                         # display normal in W (forward-up)
    p0 = F.p2w((0, 0, F.Z_BACK - V['sock_gap'] - V['sock_rec_d']))
    y0 = -99.0
    for x, z in tear_xz(Z_REAR, n=80):
        # n . ((x, y, z) - p0) <= -CW  ->  y >= p0y + (n_z (z - p0z) + CW) / -n_y   (n_y < 0)
        y0 = max(y0, p0[1] + (n[2] * (z - p0[2]) + CW) / -n[1])
    return math.ceil(y0 * 10) / 10


Y_REAR0 = _rear_y0()
Y_SIDE, Z_SIDE, X_SIDE_IN = F.Y_SIDE, F.Z_SIDE, F.X_SIDE_IN
COIN_D, COIN_T, COIN_G, TAPE = F.COIN_D, F.COIN_T, F.COIN_G, F.TAPE
N_SIDE = F.N_SIDE
N_REAR = int((YB - Y_REAR0 - TAPE) // COIN_T)

assert CH_ROOF >= CH_ROOF_NEED, (CH_ROOF, CH_ROOF_NEED)
assert CH_W2 >= F.VF['slot_w'] / 2 - 1e-9          # the plug slot's side walls continue into the cable slot
assert X_SIDE_IN - CH_W2 >= CW - 1e-9, X_SIDE_IN - CH_W2
assert Z_REAR + RB * math.sqrt(2) <= F.H_TOP - CW, Z_REAR
assert Y_REAR0 >= Y_SIDE + RB + CW
assert N_SIDE >= 7 and N_REAR >= 1


def stand_profile():
    """W (y, z) side outline: the block rectangle with its front-top corner cut by the display-plane face"""
    yt = VF2['y_trunc']
    return [(yt, 0.0), (YB, 0.0), (YB, F.H_TOP), (Y_TOPF, F.H_TOP), (yt, F.Z_TRUNC)]


def stand(s):
    s.body = parts.fname(STAND)
    s.c("component.create", name=s.body, activate=True, grounded=True)
    s.prism("StandBlock", "YZ", -W2, stand_profile(), 2 * W2, "new")
    zp = F.Z_BACK - V['sock_gap']
    zw = list(F.p2w_dir((0, 0, 1)))
    s.cyl("StandSocket", 2 * (V['puck_r'] + V['sock_clr']), F.PUCK_D + 6.0, F.p2w((0, 0, zp)), zw, "cut")
    s.cyl("StandSocketRecess", 2 * V['sock_rec_r'], V['sock_rec_d'] + 0.3, F.p2w((0, 0, zp - V['sock_rec_d'])), zw, "cut")
    quad = [(-18.0, F.SLOT_Z[0]), (-18.0, F.SLOT_Z[1]), (-120.0, F.SLOT_Z[1]), (-120.0, F.SLOT_Z[0])]
    s.prism("StandPlugSlot", "YZ", -VF2['slot_w'] / 2, [F.p2w((0, a, b))[1:] for a, b in quad], VF2['slot_w'], "cut")
    s.box("StandCableSlot", (-CH_W2, CH_W2), (CH_Y0, YB + 0.5), (-0.5, CH_ROOF), "cut")
    tear = F.tear_yz(Y_SIDE, Z_SIDE, RB)
    s.prism("StandCoinBoreR", "YZ", X_SIDE_IN, tear, W2 + 0.5 - X_SIDE_IN, "cut")
    s.prism("StandCoinBoreL", "YZ", -W2 - 0.5, tear, W2 + 0.5 - X_SIDE_IN, "cut")
    s.prism("StandCoinBoreBack", "XZ", Y_REAR0, tear_xz(Z_REAR), YB - Y_REAR0 + 0.5, "cut")
    for i, (x, y) in enumerate(FEET):
        s.cyl(f"StandFoot{i + 1}", V['foot_d'], V['foot_dep'] + 0.1, (x, y, -0.1), "Z", "cut")


def params():
    out = [(k, e, com) for k, e, com in F.params() if k not in V2F_STAND_ONLY]
    for k, (v, com) in PG.items():
        out.append((k, f"{v} mm", com))
    return out


def build(root=None):
    root = root or ROOT
    s = G.Script()
    reg = parts.register()
    s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                             revision=REV, project=F.PROJECT))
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
    F.foot(s)                                        # v2f foot, unchanged commands
    s.c("component.activate", component=0)
    s.c("file.insert_step", path=B.STEP, name=B.OCC)
    s.c("file.insert_step", path=G.LENS_STEP, name=G.LENS_OCC)
    s.c("solid.remove", bodies=C2.LENS_DROP)
    for pn in (STAND, F.BEZEL, F.COVER, F.BTNMOD, F.FOOT):
        s.c("component.metadata.set", component=parts.fname(pn), part_number=pn,
            description=reg[pn]['Description'], revision=REV, bom_type="normal")
    for occ, pn in ((B.OCC, 'LIB-0031'), (G.LENS_OCC, 'LIB-0037')):
        s.c("component.metadata.set", component=occ, part_number=pn, description=reg[pn]['Description'],
            bom_type="purchased")
    # exports as v2f: puck parts in the puck frame, stand in W, module + foot in the module frame (before parking)
    for pn in (F.BEZEL, F.COVER, STAND, F.BTNMOD, F.FOOT):
        for ext in ('step', 'stl', '3mf'):
            p = dict(path=f"{VDIR}/exports/{parts.export(pn, REV, ext)}", bodies=[parts.fname(pn)])
            if ext != 'step':
                p['quality'] = 'fine'
            s.c(f"file.export_{ext}", **p)
    for pn in (F.BEZEL, F.COVER):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world",
            matrix=[[G.fx(v, 12) for v in row] for row in F.M_P2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{B.OCC}:1", space="world",
        matrix=[[G.fx(v, 12) for v in row] for row in F.M_V2W], move_grounded=True)
    s.c("occurrence.move", occurrence=f"{G.LENS_OCC}:1", space="world",
        matrix=[[G.fx(v, 12) for v in row] for row in F.M_LENS2W], move_grounded=True)
    for pn in (F.BTNMOD, F.FOOT):
        s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world", matrix=F.MOD_PARK,
            move_grounded=True)
    path = os.path.join(root, VDIR, 'cad', f"{parts.fname(ASSY)}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(s.cmds, fh, indent=1)
        fh.write('\n')
    return path


def summary():
    return dict(HC=F.HC, H_TOP=F.H_TOP, Y_TOPF=Y_TOPF, Z_TRUNC=F.Z_TRUNC, CH_ROOF=CH_ROOF, CH_ROOF_NEED=CH_ROOF_NEED,
                CH_W=VG['ch_w'], CH_Y0=CH_Y0, Y_SIDE=Y_SIDE, Z_SIDE=Z_SIDE, Z_REAR=Z_REAR, Y_REAR0=Y_REAR0, N_SIDE=N_SIDE,
                N_REAR=N_REAR, coins=2 * N_SIDE + N_REAR, YB=YB, FEET=FEET,
                footprint=(round(2 * W2, 2), round(YB - VF2['y_trunc'], 2)))


if __name__ == '__main__':
    print(build())
    print(summary())
