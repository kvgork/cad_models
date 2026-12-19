"""Concept stage: module system for the desk display (massing models, no part numbers, no exports).

    python3 desk_display/concepts/modules/gen_modules.py          # writes cad/<concept>.json
    (build each with solidcraft-cli run cad/<c>.json --save cad/<c>.sc; snapshots + checks: verify_modules.py)

Every concept places the real v1 kit (DESK-0001/0002/0003 STEP exports + the board STEP) and adds module massing.
Layouts (user, 2026-12-17: "Give concepts for each, also give variation for different connection types"):
  A  stack under the base       A1 dovetail rail (the v1 base channel)   A2 twist-lock (bayonet)   A3 magnets + pins
  B  side dock rail             B1 dovetail rails on the base sides
  C  back-mounted               C1 hook-and-snap clip on the base tail / block back
Electrical variants (drawn on A1): E1 SH1.0 lead through the channel (cable pass-through), E2 pogo pins + pads at the
channel's front stop, E3 2.54 mm 6-pin header / socket at the front stop (mates as the base slides on).
S  e-stop safety box module (hardware-test safety box, vault BOM "Full TinyTronics order (enclosed version)") in
   layout A1: shell + lid with the panel parts, perfboard on standoffs, Wago tray, clamp flanges, display on top.
Sizes of bought parts are listing values (TinyTronics, 2026-12-17) or guesses: every one NEEDS CHECK (README).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'desk_display', 'tools'))
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v1 as G  # noqa: E402

CAD = os.path.join(HERE, 'cad')
V1 = G.VDIR
CLR = 0.2                       # rail / channel play per side
GROOVE = dict(w=5.0, d=3.6)     # USB-C cable (+ SH1.0 lead) groove along the rail top: the v1 cable runs in the channel

# ---- module interface "DD rail" (from the v1 base channel; a module = female channel below + male rail on top)
RAIL = dict(w0=G.V['dt_w0'] - 2 * CLR, w1=G.V['dt_w1'] - 2 * CLR, h=G.V['dt_h'] - 0.3)
FEET = [(-20, -14.0), (20, -14.0), (-20, G.V['tail_end'] - 7.0), (20, G.V['tail_end'] - 7.0)]

# ---- bought parts of the safety box (listing values, NEEDS CHECK)
SB = dict(
    estop_hole=22.0, estop_mush_d=40.0, estop_mush_h=32.0, estop_body=(38.0, 36.0), estop_below=52.0,   # 1 + 1 NC block
    reset_hole=16.0, reset_head_d=18.0, reset_head_h=2.5, reset_body_d=16.0, reset_below=32.0,
    led_hole=5.1, led_below=12.0,
    dc_hole=11.0, dc_body_d=12.0, dc_below=16.0,
    fuse_hole=12.5, fuse_cap_d=15.0, fuse_cap_h=14.0, fuse_body_d=14.0, fuse_below=32.0,
    pcb=(90.0, 70.0, 1.6), pcb_standoff=6.0, pcb_parts_h=20.0,           # 7x9 perfboard + relay 19x16x16 + Pico on headers
    pico=(51.0, 21.0), relay=(19.0, 16.0, 16.0),
    wago2=(13.0, 19.0, 8.6), wago3=(19.0, 19.0, 8.6),
    relmod=(72.0, 40.0, 23.0), bb400=(84.0, 55.0, 8.5), dcadapt=(34.0, 14.0, 12.0),   # no-solder variant
)
BOX = dict(L=170.0, D=112.0, H=72.0, wall=2.4, lid=3.0, flange_w=24.0, flange_t=5.0, slot=(6.5, 22.0))


def fx(v, n=4):
    return round(float(v), n)


class S:
    def __init__(self, name):
        self.name, self.cmds = name, []
        self.c("document.metadata.set", values=dict(part_number="", description=f"CONCEPT, DESK DISPLAY MODULES, {name.upper()}",
                                                    revision="", project="desk_display"))

    def c(self, command, **p):
        self.cmds.append({"command": command, "params": p})

    def box(self, body, x, y, z, op="new", name=None):
        p = dict(length=f"{fx(x[1] - x[0])} mm", width=f"{fx(y[1] - y[0])} mm", height=f"{fx(z[1] - z[0])} mm",
                 center=[fx((x[0] + x[1]) / 2), fx((y[0] + y[1]) / 2), fx((z[0] + z[1]) / 2)], operation=op,
                 name=name or f"{body}_{len(self.cmds)}")
        p.update({"body_name": body} if op == "new" else {"targets": [body]})
        self.c("solid.box", **p)

    def cyl(self, body, d, h, base, axis="Z", op="new", name=None):
        p = dict(diameter=f"{fx(d)} mm", height=f"{fx(h)} mm", base=[fx(v) for v in base], axis=axis, operation=op,
                 name=name or f"{body}_{len(self.cmds)}")
        p.update({"body_name": body} if op == "new" else {"targets": [body]})
        self.c("solid.cylinder", **p)

    def prism_xz(self, body, y0, pts, length, op, name=None):
        nm = name or f"{body}_{len(self.cmds)}"
        self.c("sketch.create", plane="XZ", offset=f"{fx(y0)} mm", name=f"{nm}_sk")
        self.c("sketch.line", points=[[fx(a), fx(-b)] for a, b in pts], closed=True)
        self.c("sketch.finish")
        p = dict(distance=f"{fx(length)} mm", operation=op, name=nm)
        p.update({"body_name": body} if op == "new" else {"targets": [body]})
        self.c("solid.extrude", **p)

    def display(self, t=(0, 0, 0), rz=0.0):
        """The v1 kit (exports + board STEP) at desk-frame offset t, turned rz deg about Z."""
        c, s_ = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        R = [[c, -s_, 0, t[0]], [s_, c, 0, t[1]], [0, 0, 1, t[2]]]
        for pn, m in ((G.BASE, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]), (G.BEZEL, G.M_P2W), (G.COVER, G.M_P2W)):
            nm = parts.fname(pn)
            self.c("file.insert_step", path=f"{V1}/exports/{parts.export(pn, G.REV, 'step')}", name=nm)
            self.c("occurrence.move", occurrence=f"{nm}:1", space="world", move_grounded=True,
                   matrix=[[fx(v, 12) for v in row] for row in B.matmul(R, m)])
        self.c("file.insert_step", path=B.STEP, name=B.OCC)
        self.c("occurrence.move", occurrence=f"{B.OCC}:1", space="world", move_grounded=True,
               matrix=[[fx(v, 12) for v in row] for row in B.matmul(R, G.M_V2W)])

    def write(self):
        os.makedirs(CAD, exist_ok=True)
        p = os.path.join(CAD, f"{self.name}.json")
        json.dump(self.cmds, open(p, 'w'), indent=1)
        return p


def dt_profile(w0, w1, h, z0=0.0):
    return [(-w0 / 2, z0), (w0 / 2, z0), (w1 / 2, z0 + h), (-w1 / 2, z0 + h)]


def rail_profile(z_surf):
    """Male rail = the base channel offset by CLR at the sides (same flank slope) and 0.3 under the roof.
    z_surf = the module's top face (= the channel mouth plane); the rail starts 0.3 below it (joined)."""
    k = (G.V['dt_w1'] - G.V['dt_w0']) / G.V['dt_h']            # width change per mm height
    w_at = lambda z: G.V['dt_w0'] - 2 * CLR + k * z
    z0, z1 = -0.3, G.V['dt_h'] - 0.3
    return [(-w_at(z0) / 2, z_surf + z0), (w_at(z0) / 2, z_surf + z0), (w_at(z1) / 2, z_surf + z1), (-w_at(z1) / 2, z_surf + z1)]


def rail_groove(s, body, x, ry, z_surf):
    """Cable groove along the rail top (the USB-C cable leaves the plug pocket into the channel and runs back)."""
    top = z_surf + G.V['dt_h'] - 0.3
    s.box(body, (x - GROOVE['w'] / 2, x + GROOVE['w'] / 2), (ry[0] - 0.1, ry[1] + 0.1), (top - GROOVE['d'], top + 0.1),
          "cut", name=f"{body}_cable_groove")


def y_front():
    return ((G.V['dt_h'] - G.HC) * G.S - G.USB_Z1) / G.C


def rail_module(s, body, x, y, z0, h, top_rail=True, bottom_channel=True, feet=True, rail_y=None):
    """Generic stackable module block: male rail on top (under the display base channel), female channel below."""
    s.box(body, x, y, (z0, z0 + h))
    yf = y_front() + 0.3
    ry = rail_y or (yf, y[1])
    if top_rail:
        s.prism_xz(body, ry[0], rail_profile(z0 + h), ry[1] - ry[0], "join")
        rail_groove(s, body, 0.0, ry, z0 + h)
        s.box(body, (-3, 3), (ry[0] + 6, ry[0] + 14), (z0 + h - 2, z0 + h + RAIL['h'] + 0.1), "cut",
              name=f"{body}_leadhole")            # E1: hole for the SH1.0 lead down into the module
        if feet:
            for fx_, fy in FEET:
                s.cyl(body, 9.0, 2.7, (fx_, fy, z0 + h - 2.6), op="cut", name=f"{body}_foot{fx_}_{fy}")
    if bottom_channel:
        s.prism_xz(body, ry[0], dt_profile(G.V['dt_w0'], G.V['dt_w1'], G.V['dt_h'], z0 - 0.1), ry[1] - ry[0] + 0.5,
                   "cut")


# ----------------------------------------------------------------------------- concepts
def a1():
    s = S('A1_stack-dovetail')
    H = 30.0
    rail_module(s, "module_1", (-27, 27), (-23.3, 85.0), -2 * H, H)
    rail_module(s, "module_2", (-27, 27), (-23.3, 85.0), -H, H)
    s.display()
    return s


def a1_electrical():
    """E2 pogo pins and E3 header at the channel front stop (drawn as envelopes on one module)."""
    s = S('A1_electrical-variants')
    H = 30.0
    rail_module(s, "module_1", (-27, 27), (-23.3, 85.0), -H, H)
    yf = y_front() + 0.3
    # E2: 6 pogo pins (d 1.0, pitch 2.54) in the rail's front face; pads on a small strip in the base channel stop
    for i in range(6):
        s.cyl(f"pogo_{i}", 1.0, 3.0, ((i - 2.5) * 2.54, yf + 0.2, 1.5), axis=[0, -1, 0])
    # E3: 6-pin 2.54 header (male on the module) pointing -Y into a socket in the base stop
    s.box("header_6p", (-7.62, 7.62), (yf - 6.0, yf + 2.5), (-0.5, 2.5))
    s.display()
    return s


def a2():
    s = S('A2_stack-twist-lock')
    H = 30.0
    s.cyl("module_round", 70.0, H, (0, 15, -H))
    for k in range(3):                                    # bayonet lugs on the module top
        a = math.radians(90 + 120 * k)
        cx, cy = 17.0 * math.cos(a), 15 + 17.0 * math.sin(a)
        s.cyl(f"lug_{k}", 8.0, 3.0, (cx, cy, 0.0))
    s.cyl("collar", 30.0, 3.0, (0, 15, 0.0))
    s.display(t=(0, 0, 3.0))
    return s


def a3():
    s = S('A3_stack-magnets')
    H = 30.0
    s.box("module_mag", (-27, 27), (-23.3, 85.0), (-H, 0))
    for (x, y) in [(-19, 5), (19, 5), (-19, 60), (19, 60)]:
        s.cyl("module_mag", 6.2, 3.2, (x, y, -3.2), op="cut", name=f"magpocket_{x}_{y}")
        s.cyl(f"magnet_{x}_{y}", 6.0, 3.0, (x, y, -3.0))
    for (x, y) in [(0, -10), (0, 70)]:
        s.cyl("module_mag", 4.0, 3.0, (x, y, 0.0), op="join", name=f"locpin_{y}")
    s.display(t=(0, 0, 0))
    return s


def b1():
    s = S('B1_side-dock-rail')
    # modules slide along Y on dovetails on the base side walls (rail on the base, channel in the module)
    for side in (-1, 1):
        x0 = side * 27.0
        xs = (x0, x0 + side * 34.0)
        s.box(f"side_module_{'R' if side > 0 else 'L'}", (min(xs), max(xs)), (0.0, 60.0), (0.0, 38.0))
    s.display()
    return s


def c1():
    s = S('C1_back-clip')
    # a module hooks over the block's back face and snaps onto the tail (behind the puck)
    yb = G.V['base_back']
    s.box("back_module", (-27, 27), (yb + 0.5, yb + 38.0), (G.V['tail_t'] + 0.3, 40.0))
    s.box("back_module", (-10, 10), (yb - 3.0, yb + 0.5), (36.0, 44.0), op="join", name="hook")
    s.display()
    return s


def safety_box():
    """E-stop safety box in layout A1 (display docked on the lid)."""
    s = S('S_safety-box')
    L, D, H, w, lid = BOX['L'], BOX['D'], BOX['H'], BOX['wall'], BOX['lid']
    x0, x1, y0, y1 = -L / 2, L / 2, -D / 2, D / 2
    s.box("sb_shell", (x0, x1), (y0, y1), (0, H - lid))
    s.box("sb_shell", (x0 + w, x1 - w), (y0 + w, y1 - w), (w, H), op="cut", name="sb_hollow")
    for side in (-1, 1):                                     # clamp flanges with slots (G-clamp or 2 desk screws)
        xa = side * L / 2
        s.box("sb_shell", (min(xa, xa + side * BOX['flange_w']), max(xa, xa + side * BOX['flange_w'])), (y0, y1),
              (0, BOX['flange_t']), op="join", name=f"flange_{side}")
        for yy in (-30.0, 30.0):
            sx = xa + side * BOX['flange_w'] / 2
            s.box("sb_shell", (sx - BOX['slot'][0] / 2, sx + BOX['slot'][0] / 2),
                  (yy - BOX['slot'][1] / 2, yy + BOX['slot'][1] / 2), (-0.1, BOX['flange_t'] + 0.1), op="cut",
                  name=f"slot_{side}_{yy}")
    # lid with the display rail (right half) and the panel holes
    s.box("sb_lid", (x0, x1), (y0, y1), (H - lid, H))
    dx, dy = 45.0, -28.0                                     # display puck centre on the lid
    s.prism_xz("sb_lid", dy + y_front() + 0.3, [(dx + a, b) for a, b in rail_profile(H)],
               G.V['tail_end'] - y_front() - 0.3 - 30.0, "join", name="lid_rail")
    rail_groove(s, "sb_lid", dx, (dy + y_front() + 0.3, dy + G.V['tail_end'] - 30.0), H)
    holes = dict(estop=(-50.0, -12.0, SB['estop_hole']), reset=(-12.0, -32.0, SB['reset_hole']),
                 led_g=(-12.0, -12.0, SB['led_hole']), led_r=(-12.0, 0.0, SB['led_hole']),
                 lead=(dx, dy + y_front() + 10, 6.0))
    for k, (x, y, d) in holes.items():
        s.cyl("sb_lid", d, lid + 0.2, (x, y, H - lid - 0.1), op="cut", name=f"hole_{k}")
    # back wall: 2 DC jacks (in / out) + fuse holder; side wall: Pico USB slot
    for k, (x, d) in dict(dc_in=(-55.0, SB['dc_hole']), dc_out=(-30.0, SB['dc_hole']), fuse=(-5.0, SB['fuse_hole'])).items():
        s.cyl("sb_shell", d, w + 0.2, (x, y1 - w - 0.1, 30.0), axis=[0, 1, 0], op="cut", name=f"hole_{k}")
    s.box("sb_shell", (x0 - 0.1, x0 + w + 0.1), (-6.0, 6.0), (14.0, 22.0), op="cut", name="slot_pico_usb")
    # inside: bought-part envelopes (listing values, NEEDS CHECK)
    s.cyl("estop_mushroom", SB['estop_mush_d'], SB['estop_mush_h'], (-50.0, -12.0, H + 1.0))
    s.box("estop_body", (-50 - SB['estop_body'][0] / 2, -50 + SB['estop_body'][0] / 2),
          (-12 - SB['estop_body'][1] / 2, -12 + SB['estop_body'][1] / 2), (H - lid - SB['estop_below'], H - lid))
    s.cyl("reset_button", SB['reset_body_d'], SB['reset_below'], (-12.0, -32.0, H - lid - SB['reset_below']))
    for k, y in (('led_g', -12.0), ('led_r', 0.0)):
        s.cyl(k, 5.0, SB['led_below'], (-12.0, y, H - lid - SB['led_below'] + 1.0))
    for k, x in (('dc_in', -55.0), ('dc_out', -30.0)):
        s.cyl(k, SB['dc_body_d'], SB['dc_below'], (x, y1 - w, 30.0), axis=[0, -1, 0])
    s.cyl("fuse_holder", SB['fuse_body_d'], SB['fuse_below'], (-5.0, y1 - w, 30.0), axis=[0, -1, 0])
    px0, py0 = x1 - w - 2.0 - SB['pcb'][0], -D / 2 + w + 3.0     # perfboard on 4 standoffs, right part of the floor, clear of the fuse
    s.box("perfboard", (px0, px0 + SB['pcb'][0]), (py0, py0 + SB['pcb'][1]),
          (w + SB['pcb_standoff'], w + SB['pcb_standoff'] + SB['pcb'][2]))
    s.box("perfboard_parts", (px0 + 2, px0 + SB['pcb'][0] - 2), (py0 + 2, py0 + SB['pcb'][1] - 2),
          (w + SB['pcb_standoff'] + 1.6, w + SB['pcb_standoff'] + 1.6 + SB['pcb_parts_h']))
    for (x, y) in ((px0 + 3.5, py0 + 3.5), (px0 + SB['pcb'][0] - 3.5, py0 + 3.5),
                   (px0 + 3.5, py0 + SB['pcb'][1] - 3.5), (px0 + SB['pcb'][0] - 3.5, py0 + SB['pcb'][1] - 3.5)):
        s.cyl("sb_shell", 6.0, SB['pcb_standoff'] + 0.2, (x, y, w - 0.2), op="join", name=f"standoff_{x}_{y}")
    # Wago tray: 4 x 221-412 + 4 x 221-413 on the left floor (under the panel parts' reach)
    for i in range(4):
        s.box(f"wago2_{i}", (-78 + i * 15.0, -78 + i * 15.0 + SB['wago2'][0]), (-50.0, -50 + SB['wago2'][1]), (w, w + SB['wago2'][2]))
        s.box(f"wago3_{i}", (-78 + i * 20.0, -78 + i * 20.0 + SB['wago3'][0]), (25.0, 25 + SB['wago3'][1]), (w, w + SB['wago3'][2]))
    s.display(t=(dx, dy, H))
    return s


CONCEPTS = [a1, a1_electrical, a2, a3, b1, c1, safety_box]

if __name__ == '__main__':
    for f in CONCEPTS:
        print(f().write())
