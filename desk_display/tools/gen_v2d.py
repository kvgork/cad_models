"""Generate the desk display v2d assembly script DESK-9005: v2c (DESK-9004) with a jumper exit for the STOP button lead.

    python3 desk_display/tools/gen_v2d.py        # writes desk_display/v2d_jumper-exit/cad/DESK-9005_assy-desk-display-puck-v2d.json
    tools/build.sh desk_display/v2d_jumper-exit  # or: solidcraft-cli run <json> --save <sc>
    python3 desk_display/tools/verify_v2d.py     # checks -> cad/DESK-9005.verify.log

Why (user 2026-12-26): asked where the jumper cables go; v2c led the board's SH1.0 lead through 2.5 mm lanes beside the
USB-C tab, down the base plug pocket and under the module rail.  User: "It won't work, open up the big droplet shaped
hole so the jumpers can go through there" -> chose "Bezel USB-tab opening"; the lead is an "SH1.0 to Dupont lead"
(12-pin SH1.0 plug on the board's GPIO header inside the puck, loose Dupont ends outside).

What changes (everything else is v2c, same functions, same parameters, same part numbers):
  DESK-0014 bezel-jumper-exit  = DESK-0013 (gen_v2c.bezel) + ONE cut, BezelLeadNotch: the droplet-shaped USB tab pocket
                                 (|x| <= 13.56) opened through the bottom wall, lead_w 27.2 wide (was the 18 wide
                                 USB notch), from the back face to the USB notch top (USB_Z1).  Lanes beside the USB-C
                                 plug: 2 x 7.3 (were 2 x 2.5).
  DESK-0015 base-tilt-25-jumper-slot = gen_v2.base() with (1) the plug pocket lead_pkt_w 27.8 wide (bezel notch + the
                                 0.3 socket play per side) instead of usb_w 18, (2) no BaseChannelLead (the pocket is now
                                 wider than the 24 channel roof, so the roof ends inside the pocket: the 45 deg lead had
                                 nothing left to do), (3) BaseLeadSlot: a slot in the base bottom from the channel out
                                 to the -X side (in front of the module rail, open to the desk), so the lead leaves at
                                 the side and never goes under the module rail.
Cover DESK-0005 and button module DESK-0008 are unchanged (v2 parts).

Nothing here edits gen_v2 / gen_v2b / gen_v2c: v2 module globals are swapped inside `v2d()` and restored after it.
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
import gen_v2b as F  # noqa: E402
import gen_v2c as C  # noqa: E402

VDIR = 'desk_display/v2d_jumper-exit'
REV = 'X1'
PROJECT = 'desk_display'
ASSY = 'DESK-9005'
BEZEL = 'DESK-0014'
BASE = 'DESK-0015'
COVER, BTNMOD = G.COVER, G.BTNMOD          # v2 parts, same numbers
SRC_BEZEL, SRC_BASE = C.BEZEL, G.BASE      # the parts these two change: DESK-0013, DESK-0006

# ---- the lead (user 2026-12-26: "SH1.0 to Dupont lead").  Sizes are assumptions (stated in the README):
WIRE_D = 1.0              # one SH1.0 lead wire (28 AWG, PVC) outer diameter, assumed <= 1.0
N_WIRES = 12              # the full 12-pin lead (worst case; the button needs 2)
BUNDLE_D = 4.4            # 12 x Ø1.0 bunched: smallest enclosing circle 4.03 (12 circles in a circle) + 0.37
HOUSING = (2.6, 2.6, 14.0)  # one Dupont 2.54 housing (coordinator brief ~2.6 x 2.6 x 14)
H_CLR = 0.2               # play added round a housing block when it is threaded through

TAB_HALF = max(abs(x) for x, _ in F.tab_pocket())     # 13.56: half width of the droplet-shaped tab pocket
P2 = dict(
    lead_w=(27.2, 'bezel jumper exit width: the droplet-shaped USB tab pocket (|x| 13.56) opened through the bottom '
                  'wall; lanes beside the 12 wide plug 2 x 7.3 (v2c 2 x 2.5); NEEDS PRINT TEST'),
    lead_top=(round(G.USB_Z1, 3), 'jumper exit roof (puck frame z): the v2c USB notch top, 3.4 behind the front face '
                                  '(the ribs end 2.95 behind it)'),
    lead_pkt_w=(27.8, 'base pocket width for the USB-C plug + the lead: bezel exit 27.2 + the 0.3 socket play per '
                      'side; wider than the 24 channel roof, so the roof ends inside it (no 45 deg lead needed)'),
    slot_y0=(-7.6, 'lead side slot front face y (W): 1.7 behind the pocket at the channel roof, 2.2 behind the front '
                   'foot pocket'),
    slot_y1=(4.0, 'lead side slot rear face y (W): 1.0 in front of the module rail front end (rail_y0 5)'),
    slot_x1=(-8.5, 'lead side slot inner end x (W): 0.5 into the channel mouth (|x| 9), so the slot opens into it'),
)
V2 = {k: v[0] for k, v in P2.items()}
assert abs(V2['lead_w'] / 2 - TAB_HALF) < 0.1 and V2['lead_w'] / 2 >= TAB_HALF, TAB_HALF
assert V2['lead_pkt_w'] == round(V2['lead_w'] + 2 * G.V['sock_clr'], 3)
NOTCH_Y = (-G.V['puck_r'] - 1.0, max(y for _, y in F.tab_pocket()))   # -24 .. -11.70: from outside to the pocket top


@contextlib.contextmanager
def v2d():
    """gen_v2 globals as the v2d parts need them (bezel as v2c, base renamed); restored on exit"""
    keep = G.BASE
    with C.v2c():
        try:
            G.BEZEL = BEZEL
            G.BASE = BASE
            yield
        finally:
            G.BASE = keep


def bezel(s):
    """DESK-0014: DESK-0013 (gen_v2c.bezel: gen_v2.bezel at crush 0 + the v2b tab pocket) + the jumper exit"""
    C.bezel(s)
    s.box("BezelLeadNotch", (-V2['lead_w'] / 2, V2['lead_w'] / 2), NOTCH_Y, (G.Z_BACK - 0.1, V2['lead_top']), "cut")


def slot_box():
    """W box (x, y, z) of the lead side slot: from the channel mouth out through the -X side, open to the desk; roof
    flush with the channel roof (dt_h) so the slot roof and the channel roof are one bridge"""
    return ((-G.V['base_w'] / 2 - 0.5, V2['slot_x1']), (V2['slot_y0'], V2['slot_y1']), (-0.1, G.V['dt_h']))


def base(s):
    """DESK-0015: gen_v2.base() with the wider plug/lead pocket, no channel lead, plus the lead side slot.  The code
    is gen_v2.base() copied line for line except the three marked changes (verify_v2d compares the commands)."""
    V = G.V
    s.body = parts.fname(BASE)
    s.c("component.create", name=s.body, activate=True, grounded=True)
    t = math.tan(V['tilt'] * G.DEG)
    yb, rr, w = V['base_back'], V['base_round'], V['base_w']
    prof = [(-G.HC * t, 0.0), (yb, 0.0)] + G.arc(yb - rr, G.H_TOP - rr, rr, 0, 90, 6) + [((G.H_TOP - G.HC) * t, G.H_TOP)]
    s.prism("BaseBlock", "YZ", -w / 2, prof, w, "new")
    s.c("solid.fillet", edges=[[w / 2, yb, G.H_TOP / 3], [-w / 2, yb, G.H_TOP / 3]], radius=f"{rr} mm", body=s.body,
        name="BaseBackCorners")
    s.box("BaseTail", (-w / 2, w / 2), (yb - rr - 1.0, V['tail_end']), (0, V['tail_t']), "join")
    s.c("solid.fillet", edges=[[w / 2, V['tail_end'], V['tail_t'] / 2], [-w / 2, V['tail_end'], V['tail_t'] / 2]],
        radius=f"{rr} mm", body=s.body, name="BaseTailCorners")
    zp = G.Z_BACK - V['sock_gap']
    zw = list(G.p2w_dir((0, 0, 1)))
    s.cyl("BaseSocket", 2 * (V['puck_r'] + V['sock_clr']), 20.0, G.p2w((0, 0, zp)), zw, "cut")
    s.cyl("BaseSocketRecess", 2 * V['sock_rec_r'], V['sock_rec_d'] + 0.3, G.p2w((0, 0, zp - V['sock_rec_d'])), zw, "cut")
    quad = [(-18.0, G.USB_Z0), (-18.0, G.USB_Z1), (-120.0, G.USB_Z1), (-120.0, G.USB_Z0)]
    # CHANGE 1: pocket lead_pkt_w wide (v2: usb_w 18), renamed
    s.prism("BasePlugLeadPocket", "YZ", -V2['lead_pkt_w'] / 2, [G.p2w((0, a, b))[1:] for a, b in quad], V2['lead_pkt_w'],
            "cut")
    y_front = ((V['dt_h'] - G.HC) * G.S - G.USB_Z1) / G.C
    dt = [(-V['dt_w0'] / 2, -0.1), (V['dt_w0'] / 2, -0.1), (V['dt_w1'] / 2, V['dt_h']), (-V['dt_w1'] / 2, V['dt_h'])]
    s.prism("BaseDovetail", "XZ", y_front, dt, V['tail_end'] - y_front + 0.5, "cut")
    # CHANGE 2: no BaseChannelLead (the pocket is wider than the channel roof)
    s.box("BaseLatchPocket", (-V['dt_w1'] / 2 - 0.3, V['dt_w1'] / 2 + 0.3), G.LAT_POCKET,
          (V['dt_h'] - 0.1, G.RAIL_TOP + V['lat_h'] + V['lat_play']), "cut")
    zb = V['tail_t'] + 1.0 + V['bal_d'] / 2
    r = V['bal_d'] / 2
    tear = G.arc(0, zb, r, -45 - 180, 45, 40) + [(0, zb + r * math.sqrt(2))]
    s.prism("BaseBallast", "XZ", yb - V['bal_len'], tear, V['bal_len'] + 0.5, "cut")
    for i, (x, y) in enumerate(G.BASE_FEET):
        s.cyl(f"BaseFoot{i + 1}", V['foot_d'], V['foot_dep'] + 0.1, (x, y, -0.1), "Z", "cut")
    # CHANGE 3: the lead side slot (after the feet: it must not touch a foot pocket, checked in verify_v2d)
    x_, y_, z_ = slot_box()
    s.box("BaseLeadSlot", x_, y_, z_, "cut")
    return y_front, zb


def params():
    out = list(C.params())
    for k, (v, com) in P2.items():
        out.append((k, f"{v} mm", com))
    return out


def build(root=None):
    root = root or ROOT
    s = G.Script()
    reg = parts.register()
    with v2d():
        s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                                 revision=REV, project=PROJECT))
        for k, e, com in params():
            s.c("parameters.add", name=k, expression=e, comment=com)
        base(s)
        for fn in (bezel, G.cover, G.btn_module):
            s.c("component.activate", component=0)
            fn(s)
        s.c("component.activate", component=0)
        s.c("file.insert_step", path=B.STEP, name=B.OCC)
        s.c("file.insert_step", path=G.LENS_STEP, name=G.LENS_OCC)
        s.c("solid.remove", bodies=C.LENS_DROP)
        for pn in (BASE, BEZEL, COVER, BTNMOD):
            s.c("component.metadata.set", component=parts.fname(pn), part_number=pn,
                description=reg[pn]['Description'], revision=REV, bom_type="normal")
        for occ, pn in ((B.OCC, 'LIB-0031'), (G.LENS_OCC, 'LIB-0037')):
            s.c("component.metadata.set", component=occ, part_number=pn, description=reg[pn]['Description'],
                bom_type="purchased")
        # exports as v2/v2c: puck parts in the puck frame (before the moves), base + button module in W
        for pn in (BEZEL, COVER, BASE, BTNMOD):
            for ext in ('step', 'stl', '3mf'):
                p = dict(path=f"{VDIR}/exports/{parts.export(pn, REV, ext)}", bodies=[parts.fname(pn)])
                if ext != 'step':
                    p['quality'] = 'fine'
                s.c(f"file.export_{ext}", **p)
        for pn in (BEZEL, COVER):
            s.c("occurrence.move", occurrence=f"{parts.fname(pn)}:1", space="world",
                matrix=[[G.fx(v, 12) for v in row] for row in G.M_P2W], move_grounded=True)
        s.c("occurrence.move", occurrence=f"{B.OCC}:1", space="world",
            matrix=[[G.fx(v, 12) for v in row] for row in G.M_V2W], move_grounded=True)
        s.c("occurrence.move", occurrence=f"{G.LENS_OCC}:1", space="world",
            matrix=[[G.fx(v, 12) for v in row] for row in G.M_LENS2W], move_grounded=True)
    path = os.path.join(root, VDIR, 'cad', f"{parts.fname(ASSY)}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(s.cmds, fh, indent=1)
        fh.write('\n')
    return path


if __name__ == '__main__':
    print(build())
