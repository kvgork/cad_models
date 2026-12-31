"""Generate the desk display v2e assembly script DESK-9006: v2d (DESK-9005) with the STOP button lead out through the
ballast bore at the back of the base.

    python3 desk_display/tools/gen_v2e.py        # writes desk_display/v2e_ballast-lead/cad/DESK-9006_assy-desk-display-puck-v2e.json
    tools/build.sh desk_display/v2e_ballast-lead # or: solidcraft-cli run <json> --save <sc>
    python3 desk_display/tools/verify_v2e.py     # checks -> cad/DESK-9006.verify.log

Why (user 2026-12-27, after v2d): "I still don thing the jumper cable hole is enugh, just open a path straigh to the
back of the base"; after a preview of options: "baseBalles can be extuded further to use as opening for the jumper
cables"; after the preview of that cut: "yes that looks good! create a pla build plate".

What changes (everything else is v2d, same functions, same parameters, same part numbers):
  DESK-0016 base-tilt-25-ballast-lead = DESK-0015 (gen_v2d.base) + ONE cut, BaseBallastLead: the ballast bore's circle
      section (centre z = tail_t + 1 + bal_d / 2 = 21.5, r 13, x 0) clipped by a flat chord at z lead_win_ztop (23),
      extruded along +Y from y lead_win_y0 (-7.83, inside the USB-C / lead pocket; the approved preview had -6,
      which left a 0.3 knife edge) to the ballast bore's front face
      (base_back - bal_len = 10) + lead_win_ovl (0.5, into the bore).  The lead goes board -> bezel exit (DESK-0014) ->
      pocket -> this window -> ballast bore -> out at the base back face (y 43).  v2d's side slot (BaseLeadSlot) stays.
Bezel DESK-0014, cover DESK-0005 and button module DESK-0008 are the v2d parts, unchanged.

Nothing here edits gen_v2 / gen_v2c / gen_v2d: module globals are swapped inside `v2e()` and restored after it.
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
import gen_v2c as C  # noqa: E402
import gen_v2d as D  # noqa: E402

VDIR = 'desk_display/v2e_ballast-lead'
REV = 'X1'
PROJECT = 'desk_display'
ASSY = 'DESK-9006'
BASE = 'DESK-0016'
BEZEL, COVER, BTNMOD = D.BEZEL, D.COVER, D.BTNMOD     # v2d parts, same numbers
SRC_BASE = D.BASE                                     # the part this version changes: DESK-0015

P3 = dict(
    lead_win_ztop=(23.0, 'lead window roof (W z): flat chord across the ballast bore circle (centre z 21.5, r 13); '
                         'above z ~24.5 the window would break into the puck socket seat (socket r 23.3 + 1.2 wall); '
                         'the user approved the preview at 23 (2026-12-27); flat roof = one 25.8 wide bridge'),
    lead_win_y0=(round((G.S * (G.V['tail_t'] + 1.0 - G.HC) - G.USB_Z0) / G.C - 0.2, 2),
                 'lead window front face (W y): 0.2 inside the USB-C / lead pocket at the window floor (z 8.5, pocket '
                 'back face y -7.63), so the whole front of the window opens into the pocket; the previewed -6 left a '
                 '0.3 mm knife edge between the window face and the pocket face below z 12'),
    lead_win_ovl=(0.5, 'lead window overlap past the ballast bore front face (base_back - bal_len = 10) into the bore'),
)
V3 = {k: v[0] for k, v in P3.items()}


def ballast_zc():
    """W z of the ballast bore axis (gen_v2.base: tail_t + 1 + bal_d / 2)"""
    return G.V['tail_t'] + 1.0 + G.V['bal_d'] / 2


def window_profile():
    """(x, z) W outline of the lead window: the bore circle below the chord z = lead_win_ztop (closed by the chord)"""
    zc, rb = ballast_zc(), G.V['bal_d'] / 2
    a = math.degrees(math.asin((V3['lead_win_ztop'] - zc) / rb))
    return G.arc(0, zc, rb, 180 - a, 360 + a, 40)


def window_y():
    """(y0, y1) W extent of the lead window"""
    return V3['lead_win_y0'], G.V['base_back'] - G.V['bal_len'] + V3['lead_win_ovl']


# chord below the bore top, above the bore axis (so the window is wider than a coin is tall: coins stop at y 10)
assert ballast_zc() < V3['lead_win_ztop'] < ballast_zc() + G.V['bal_d'] / 2

# ---- the lead through the bore: assembly constants (no geometry), used by verify_v2e / build_guide_v2e / the README.
# Lead sizes are v2d's assumptions (gen_v2d WIRE_D / N_WIRES / BUNDLE_D: 12 x Ø1.0 bunched to Ø4.4).
COIN_D, COIN_T = 25.75, 2.2       # EUR 2 coin (verify_v2.COIN); steel discs <= 25.8 also stop at y 10 (checked)
LEAD_X = -9.8                     # lead axis x in the pocket's -X lane (= verify_v2d.LANE_X, beside the USB-C plug)
LEAD_Z = 20.0                     # W z of the lead axis where it turns from the pocket into the window (window
#                                   half-width at z 20 is 12.9; bundle edge at x -12.0)
CLR = 0.3                         # gap kept between the lead and a wall / the coin stack where it turns


def tip_z(d=None):
    """W z of a Ø d bundle axis in the ballast bore's teardrop tip, above the coin stack: equal gaps to the coin top
    (coins lie on the bore bottom) and to the 45 deg flanks of the teardrop (gen_v2.base BaseBallast)"""
    d = D.BUNDLE_D if d is None else d
    zc, r = ballast_zc(), G.V['bal_d'] / 2
    top, apex = zc - r + COIN_D, zc + r * math.sqrt(2)
    return (top + apex / math.sqrt(2)) / (1 + 1 / math.sqrt(2))


LEAD_RISE_Y = G.V['base_back'] - G.V['bal_len'] + D.BUNDLE_D / 2 + CLR   # 12.5: the lead rises behind the bore's
#                                                                          front face (y 10) to the teardrop tip
COIN_Y0 = LEAD_RISE_Y + D.BUNDLE_D / 2 + CLR                             # 15.0: front of the coin stack
TAPE_ROOM = 1.0                                                          # left at the back face for the tape
N_COINS = int((G.V['base_back'] - COIN_Y0 - TAPE_ROOM) // COIN_T)        # 12 coins fit with the lead in the bore
SH_PLUG = (14.0, 2.9, 4.25)       # 12-pin SH1.0 housing (JST SHR-12V-S class) w x h x depth, assumed: NEEDS CHECK
SH_PLAY = 0.2                     # play added round the housing when it is threaded through


@contextlib.contextmanager
def v2e():
    """gen_v2 / gen_v2d globals as the v2e parts need them (v2d, base renamed DESK-0016); restored on exit"""
    keep = D.BASE
    try:
        D.BASE = BASE
        with D.v2d():
            yield
    finally:
        D.BASE = keep


def base(s):
    """DESK-0016: DESK-0015 (gen_v2d.base, unchanged) + the lead window into the ballast bore"""
    out = D.base(s)
    y0, y1 = window_y()
    s.prism("BaseBallastLead", "XZ", y0, window_profile(), y1 - y0, "cut")
    return out


def params():
    out = list(D.params())
    for k, (v, com) in P3.items():
        out.append((k, f"{v} mm", com))
    return out


def build(root=None):
    root = root or ROOT
    s = G.Script()
    reg = parts.register()
    with v2e():
        s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                                 revision=REV, project=PROJECT))
        for k, e, com in params():
            s.c("parameters.add", name=k, expression=e, comment=com)
        base(s)
        for fn in (D.bezel, G.cover, G.btn_module):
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
        # exports as v2d: puck parts in the puck frame (before the moves), base + button module in W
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
