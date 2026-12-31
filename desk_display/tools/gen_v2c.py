"""Generate the desk display v2c assembly script DESK-9004: v2 (DESK-9002) with the bezel replaced by DESK-0013.

    python3 desk_display/tools/gen_v2c.py       # writes desk_display/v2c_bezel-fixed/cad/DESK-9004_assy-desk-display-puck-v2c.json
    tools/build.sh desk_display/v2c_bezel-fixed # or: solidcraft-cli run <json> --save <sc>
    python3 desk_display/tools/verify_v2c.py    # checks -> cad/DESK-9004.verify.log

Why (user 2026-12-26, after printing the v2b bezel fit kit DESK-9003): "Tested the desktop display envelopes and 0 was
best", so crush rib 0 (DESK-0010) is the bezel fix.  DESK-0013 = DESK-0010's geometry without its fit-test label:
gen_v2.bezel() with rib_crush 0 + gen_v2b.cut_tab_pocket() (PCB USB tab pocket per the Waveshare drawing U the vendor
STEP tab, + 0.3), in that order, exactly as gen_v2b.fit_bezel() builds DESK-0010, minus gen_v2b.side_label().

Every other part is the v2 part, unchanged and with its v2 part number: back cover DESK-0005, base DESK-0006, stop-button
module DESK-0008 (gen_v2.cover / base / btn_module, the same functions and parameters).  The lens fit coupon DESK-0007
is left out: its test is done (39.0 bore, user 2026-12-20) and the bezel's fit came from the v2b kit.

Nothing here edits gen_v2 / gen_v2b: the v2 module globals the bezel reads (BEZEL, rib_crush, R_RIB_TIP / R_RIB_AX) are
swapped inside `v2c()` and restored after it, so v2 and v2b scripts generated in the same process stay as they were.
"""
import contextlib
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
import gen_v2b as F  # noqa: E402

VDIR = 'desk_display/v2c_bezel-fixed'
REV = 'X1'
PROJECT = 'desk_display'
ASSY = 'DESK-9004'
BEZEL = 'DESK-0013'
COVER, BASE, BTNMOD = G.COVER, G.BASE, G.BTNMOD        # v2 parts, same numbers
RIB_CRUSH = 0.00          # v2b fit kit result (user 2026-12-26): "0 was best" = DESK-0010
SOURCE_FIT = 'DESK-0010'  # the fit bezel this one copies (without its label)
DROP_P = ('cp_wall', 'cp_depth', 'cp_pitch')            # coupon parameters: no coupon in v2c
# LIB-0037 bodies to drop (keep only the touch lens body G.LENS_BODY).  SolidCraft 0.70 names the repeated studs
# "STUDS-M2XH2_5 (<occ>:1/STUDS-M2XH2_5:<k>)"; gen_v2.LENS_DROP has the 0.68 names ("Next assembly relationship"),
# which 0.70 refuses ("no body"), so DESK-9002's script does not build on 0.70 as it is (found 2026-12-26).
LENS_DROP = ['1_28INCH-240X240-TFT', '1_28INCH_TOUCH_LCD-PCBA', '1_28INCH_TOUCH_LCD-PCBA (2)', 'STUDS-M2XH2_5'] + \
    [f"STUDS-M2XH2_5 ({G.LENS_OCC}:1/STUDS-M2XH2_5:{k})" for k in (2, 3, 4)]


@contextlib.contextmanager
def v2c():
    """gen_v2 globals as DESK-0013 needs them; restored on exit"""
    keep = (G.BEZEL, G.V['rib_crush'], G.R_RIB_TIP, G.R_RIB_AX)
    try:
        G.BEZEL = BEZEL
        G.V['rib_crush'] = RIB_CRUSH
        G.R_RIB_TIP, G.R_RIB_AX = F.rib_radii(RIB_CRUSH)
        yield
    finally:
        G.BEZEL, G.V['rib_crush'], G.R_RIB_TIP, G.R_RIB_AX = keep


def bezel(s):
    """DESK-0013: gen_v2.bezel() (inside v2c()) + the v2b tab pocket, no label"""
    G.bezel(s)
    F.cut_tab_pocket(s, '')


def params():
    out = []
    for k, (v, com) in G.P.items():
        if k in DROP_P:
            continue
        if k == 'rib_crush':
            v, com = RIB_CRUSH, ('crush rib tips inside the NOMINAL lens radius: 0 = tips on the nominal lens (v2b fit '
                                 'kit DESK-0010, user 2026-12-26 "0 was best"; NEEDS PRINT TEST in the full assembly)')
        out.append((k, f"{v} {'deg' if k == 'tilt' else 'mm'}", com))
    out.append(('tab_pocket_clr', f"{F.TAB_CLR} mm", 'pocket clearance round the PCB USB tab envelope (Waveshare drawing '
                                                    'U LIB-0031 STEP), as DESK-0010 (v2b)'))
    return out


def build(root=None):
    root = root or ROOT
    s = G.Script()
    reg = parts.register()
    with v2c():
        s.c("document.metadata.set", values=dict(part_number=ASSY, description=reg[ASSY]['Description'],
                                                 revision=REV, project=PROJECT))
        for k, e, com in params():
            s.c("parameters.add", name=k, expression=e, comment=com)
        G.base(s)
        for fn in (bezel, G.cover, G.btn_module):
            s.c("component.activate", component=0)
            fn(s)
        s.c("component.activate", component=0)
        s.c("file.insert_step", path=B.STEP, name=B.OCC)
        s.c("file.insert_step", path=G.LENS_STEP, name=G.LENS_OCC)
        s.c("solid.remove", bodies=LENS_DROP)
        for pn in (BASE, BEZEL, COVER, BTNMOD):
            s.c("component.metadata.set", component=parts.fname(pn), part_number=pn,
                description=reg[pn]['Description'], revision=REV, bom_type="normal")
        for occ, pn in ((B.OCC, 'LIB-0031'), (G.LENS_OCC, 'LIB-0037')):
            s.c("component.metadata.set", component=occ, part_number=pn, description=reg[pn]['Description'],
                bom_type="purchased")
        # exports as v2: puck parts in the puck frame (before the moves), base + button module in W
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
