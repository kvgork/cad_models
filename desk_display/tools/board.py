"""Waveshare RP2350-Touch-LCD-1.28 (LIB-0031): interfaces measured on the vendor STEP.

All numbers below were read with `solidcraft-cli run ... model.faces` / `eval` on
base/waveshare_rp2350-touch-lcd-1-28/LIB-0031_rp2350-touch-lcd-1-28.step (2026-12-17), never from a picture.
Vendor frame V: PCB component (back) face z = 0, PCB from z -1.6 to 0, display on the -Z side,
USB-C mouth toward -Y.  See base/waveshare_rp2350-touch-lcd-1-28/SOURCE.md.

Puck frame P (used by desk_display): origin = display centre on the front face of the bezel,
+Z out of the display (toward the viewer), +Y up along the display (USB-C at -Y), +X to the viewer's right.
The board sits with its display glass against the bezel lip (LIP_T behind the bezel front).
"""
import math

STEP = 'base/waveshare_rp2350-touch-lcd-1-28/LIB-0031_rp2350-touch-lcd-1-28.step'
OCC = 'LIB-0031_rp2350-touch-lcd-1-28'

# ---- measured in V (mm)
PCB_T = 1.6                     # Board body z -1.6 .. 0 (faces n -Z at -1.6, +Z at 0, area 1062.78 each)
PCB_C = (18.745, 20.65)         # PCB circle centre: facets x 0.00 .. 37.49, y top 39.40 (apothem 18.745)
PCB_R = 18.76                   # circumradius of the 90-facet polygon (apothem 18.745 / cos 2 deg)
TAB_Y = -0.09                   # USB tab: flat edge y -0.09, x 13.59 .. 23.90 (+ small rounds 12.5 .. 25.0)
TAB_L1 = 12.87                  # left 45 deg tab edge  x + y = 12.87  (face n (-0.71,-0.71) through (8.93, 3.94))
TAB_L2 = 24.63                  # right 45 deg tab edge x - y = 24.63  (face n (0.71,-0.71) through (28.57, 3.94))
DISP_C = (18.76, 20.517)        # display ("Cylinder" body) axis, z -3.15 .. -1.6
DISP_R = 17.80                  # display glass radius (cylinder face r 17.8): OD 35.6
DISP_T = 1.55                   # display thickness in the STEP (z -3.15 .. -1.6)  NEEDS CHECK (listing: 8 mm total)
ACTIVE_D = 32.4                 # active area (Waveshare wiki "Φ32.4mm"); not in the STEP, assumed concentric NEEDS CHECK
USB_X = 18.76                   # USB-C shell: two R1.28 ends at x 15.57 / 21.95, z 1.97 (and 1.37): 8.94 x 3.16
USB_Z = 1.67                    # mouth centre z (0.09 .. 3.25)
USB_W, USB_H = 8.94, 3.16
USB_MOUTH_Y = -1.08             # mouth face (plane n -Y) at y -1.08: 0.99 past the tab edge
COMP_TOP = 3.25                 # tallest part on the back: USB-C shell top z 3.25
KEYS = {'Key3': (7.80, 31.25), 'Key4': (29.70, 31.25)}   # TS-1185 tact switches, plunger top face z 2.50
KEY_BODY_TOP = 1.35             # switch body top z 1.35; body 4.65 x 3.0 (x +-2.33, y +-1.5)
KEY_TOP = 2.50
PCB_CUTOUT = (16.0, 25.0, 11.9, 20.9)   # 9 x 9 rounded cut-out through the PCB (x0, x1, y0, y1)

# ---- placement V -> P (display front at z = -LIP_T)
LIP_T = 0.9                     # bezel lip in front of the glass: 2 perimeters (0.9 grid); glass recessed 0.9 <= 1.0
DZ = -(DISP_T + PCB_T) - LIP_T  # vendor z -3.15 -> P z -LIP_T  =>  z_P = -z_V + DZ ... see v2p()
# rotation 180 deg about Y: x_P = -(x_V - DISP_C.x), y_P = y_V - DISP_C.y, z_P = -z_V - (3.15 + LIP_T)
Z_OFF = -(DISP_T + PCB_T + LIP_T)
M_V2P = [[-1, 0, 0, DISP_C[0]], [0, 1, 0, -DISP_C[1]], [0, 0, -1, Z_OFF]]


def v2p(x, y, z=0.0):
    return (-(x - DISP_C[0]), y - DISP_C[1], -z + Z_OFF)


# handy derived P values
PCB_C_P = v2p(*PCB_C)[:2]                 # (0.015, 0.133)
Z_GLASS = -LIP_T                          # display front
Z_PCB_FRONT = v2p(0, 0, -PCB_T)[2]        # -2.35
Z_PCB_BACK = v2p(0, 0, 0)[2]              # -4.05 (lip 0.9)
Z_COMP = v2p(0, 0, COMP_TOP)[2]           # -7.30
KEYS_P = {k: v2p(x, y, KEY_TOP) for k, (x, y) in KEYS.items()}
USB_P = v2p(USB_X, USB_MOUTH_Y, USB_Z)    # (0, -21.6, -5.72)


# ============================================================================ v2 (2026-12-19): the real panel
# LIB-0031 has no touch lens.  Panel numbers from Waveshare's 1.28inch Touch LCD drawing + STEP (LIB-0037,
# base/waveshare_1-28inch-touch-lcd/SOURCE.md).  **The three numbers to measure on the real board** (calipers) go here;
# then `python3 desk_display/tools/gen_v2.py && tools/build.sh desk_display/v2_lens-fit` rebuilds everything:
LENS_D = 38.51                  # (1) lens outer diameter: drawing 38.51 +-0.05 (STEP r 19.255).  Measure across the glass.
PANEL_T = 3.575                 # (2) lens front (raised step) to the PCB front: drawing 3.575 +-0.15 (STEP 3.725).
#                                     Measure lens front to the PCB back, minus PCB_T 1.6.
BACK_T = 3.5                    # (3) tallest part on the PCB back above the PCB: USB-C 3.25 (STEP); BAT header P1 not in the
#                                     STEP, assumed <= 3.5 (NEEDS CHECK).  Measure PCB back to the highest part.
PANEL_T_RANGE = (3.425, 3.825)  # stack the cover springs must hold: drawing -0.15 .. STEP 3.725 + 0.1 tape (NEEDS CHECK)
LENS_STEP_D = 35.67             # raised front step of the lens (drawing "step" 35.67, STEP r 17.835), 0.5 high
LENS_STEP_H = 0.5
LENS_SHOULDER_R0 = 18.0         # flat shoulder of the lens r 18.0 .. LENS_D/2 (STEP z 1.525); the lip rests on it
LENS_T = 1.85                   # touch panel (lens + sensor) thickness, drawing TP 1.85 +-0.1
LENS_CH = 0.2                   # 45 deg back chamfer of the lens edge (STEP)
FPC_W = 12.43                   # panel touch/LCD FPC where it leaves the lens edge (+Y in P): half-width.  LIB-0037 body
FPC_R = 21.64                   #   '1_28INCH-...-TOUCH', all its points at r > 19.3: |x| <= 12.43, r <= 21.64, P z -2.36 .. -0.9
#                                 (2026-12-19; 9.0 / 20.75 had been read off the narrow folded tail only).  Photo: ~6.5 wide
# parts on the back missing from LIB-0031 (vendor frame V boxes x0, x1, y0, y1, from the silkscreen map, +-0.5)
KEEPOUT = {'P1_BAT': (31.0, 37.0, 16.8, 23.6), 'P2_FPC_socket': (10.6, 26.6, 28.8, 32.2),
           'FPC_on_back': (14.0, 24.0, 31.8, 40.0), 'P4_pads': (32.0, 35.2, 24.5, 29.0), 'TP_pads': (-1.0, 1.5, 18.0, 25.0)}
KEY_NAMES = {'Key3': 'BOOT', 'Key4': 'RESET'}    # silkscreen map (RP2350-Touch-LCD-1.28.pdf p.2)
# component-free press spots on the PCB back (P angle about the display axis, r): nearest LIB-0031 body / keep-out box
# 2.97 / 2.81 / 2.85 / 1.61 mm from the spot centre (grid search over ALL LIB-0031 body bboxes: the STEP sinks its 0201
# capacitors into the PCB at V z -1.18 .. -0.86, but the silkscreen shows them on the back; see v2 README)
PRESS_SPOTS = [(62.0, 17.15), (118.0, 17.15), (228.0, 17.15), (326.0, 17.15)]


def placement_v2(lip_t=0.9, panel_t=None):
    """V -> P for v2: the lens step sits LENS_STEP_H into a lip of lip_t, so its front is at -(lip_t - LENS_STEP_H)
    and the PCB front at that minus panel_t.  Returns (Z_OFF2, M_V2P2, v2p2)."""
    panel_t = PANEL_T if panel_t is None else panel_t
    z_pcb_front = -(lip_t - LENS_STEP_H) - panel_t
    z_off = z_pcb_front - PCB_T               # z_P = -z_V + z_off  (V z -1.6 = PCB front)
    m = [[-1, 0, 0, DISP_C[0]], [0, 1, 0, -DISP_C[1]], [0, 0, -1, z_off]]

    def f(x, y, z=0.0):
        return (-(x - DISP_C[0]), y - DISP_C[1], -z + z_off)
    return z_off, m, f


def matmul(a, b):
    """3x4 rigid matrices (rows), a after b."""
    r = [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    for i in range(3):
        r[i].append(sum(a[i][k] * b[k][3] for k in range(3)) + a[i][3])
    return r


if __name__ == '__main__':
    print('PCB centre P', PCB_C_P, 'z pcb front/back', Z_PCB_FRONT, Z_PCB_BACK, 'comp', Z_COMP)
    print('keys P', KEYS_P)
    print('usb P', USB_P)
