"""iPhone SE (2nd generation, model MXCW2LL/A) geometry for the phone holders, from Apple's dimensional drawing.

Source: Apple, "Accessory Design Guidelines for Apple Devices" (release 2020-10-30), section 40.9 "iPhone SE (2nd
generation)", page 169 (drawing dated 04/21/20), archived copy
https://web.archive.org/web/20201119105215/https://developer.apple.com/accessories/Accessory-Design-Guidelines.pdf
Overall size also on Apple's tech-specs page (138.4 x 67.3 x 7.3 mm, 148 g).

Frame used everywhere in phone_holder (the "phone frame"): seen from the screen side, x to the right, y toward the top
end (receiver), z out of the screen; origin at the plan centre, z = 0 on the back glass, z = T on the cover glass.
The drawing's back view is mirrored: its "10.44 from the left" is 10.44 from the RIGHT edge here.

Every value read off the drawing is marked [D]; values not dimensioned there are marked [EST] (NEEDS CHECK).
"""
import math

L = 138.44            # [D] overall length (y)
W = 67.27             # [D] overall width (x)
T = 7.31              # [D] product thickness (z)
MASS_G = 148.0        # Apple tech specs (MXCW2LL/A): 148 g
R_PLAN = 9.0          # [EST] plan corner radius: not dimensioned (detail A only gives a profile tolerance); read off the
#                       drawing at 400 dpi as ~8.6..10 with a curvature-continuous blend. NEEDS CHECK.
# [D] detail E "PROFILE (ALL SIDES)": edge section, inset u from the outline vs height h from the mid-plane
PROFILE = [(0.0, 0.0), (0.41, 1.76), (1.02, 2.60), (2.46, 3.45), (4.50, 3.655)]
H_HALF = T / 2

XL, XR = -W / 2, W / 2
YB, YT = -L / 2, L / 2

# ---- side keys, distances from the TOP end along the side [D] (front view: left side = volume side)
RING = (17.56, 23.17)                    # ring/silent switch: from 17.56, 5.61 long; sticks out 0.42
VOL_UP = (34.56 - 5.31, 34.56 + 5.31)    # (+) volume: centre 34.56, 2x 5.31 half lengths; sticks out 0.40
VOL_DN = (47.17 - 5.31, 47.17 + 5.31)    # (-) volume: centre 47.17
SIDE_BTN = (34.64 - 5.31, 34.64 + 5.31)  # right side: side (sleep/wake) button, centre 34.64; sticks out 0.40
SIM = (52.72, 52.72 + 15.67)             # right side: SIM tray 52.72 .. 68.39 (flush, eject hole near the low end)
KEY_OUT = 0.42                           # largest key protrusion [D]
KEY_Z = (H_HALF - 1.3, H_HALF + 1.3)     # [EST] key height band about the mid-plane (keys ~2.5 tall in the side view)

# ---- bottom end [D] (detail F, bottom view; from the left edge)
HOLES_X = (10.26 - 0.725, 57.01 + 0.725)  # mic / speaker holes Ø1.45 span 10.26 .. 57.01 from the left edge
LIGHTNING = dict(x=0.0, z=H_HALF, w=13.65, t=6.85, out=14.0)  # recommended connector keep-out 13.65 x 6.85,
#                                                              mating connector keep-out 14.0 outward from the end face
# ---- back [D] (back view, distances from the top end and from the RIGHT edge in this frame)
CAM = dict(x=XR - 10.44, y=YT - 10.24, turret_d=9.70, turret_h=0.87,
           cone_full=76.7, keep_d=4.54, apex_in=2.00)   # rear camera: keep-out cone 76.7 deg, Ø4.54 at the back surface,
#                                                         apex 2.00 inside the back glass; turret Ø9.70 x 0.87 [D detail C/D]
FLASH = dict(x=XR - 22.84, y=YT - 10.24, keep_d=4.16, apex_in=1.35, cone_near=114.0, near=1.44, cone_far=158.0)
REAR_MIC = dict(x=XR - 18.13, y=YT - 10.24, d=1.50)
# ---- front [D]
FRONT_CAM = dict(x=XL + 22.99, y=YT - 9.10, cone_full=77.0, keep_d=3.21)
HOME = dict(x=0.0, y=YB + 9.25, d=10.90, cone_full=100.0, keep_d=14.60, height=12.46)
ACTIVE = dict(w=58.50, l=104.05, y_top=YT - 17.19)   # display active area


def _pchip(xs, ys):
    """monotone cubic (Fritsch-Carlson) through the points; returns f(x)"""
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 3 * (xs[i + 1] - xs[i - 1]) /
                  ((2 * xs[i + 1] - xs[i] - xs[i - 1]) / d[i - 1] + (xs[i + 1] + xs[i] - 2 * xs[i - 1]) / d[i])
                  for i in range(1, n - 1)] + [0.0]

    def f(x):
        if x <= xs[0]:
            return ys[0] + m[0] * (x - xs[0])
        if x >= xs[-1]:
            return ys[-1]
        i = max(k for k in range(n - 1) if xs[k] <= x)
        h = xs[i + 1] - xs[i]
        t = (x - xs[i]) / h
        return (ys[i] * (2 * t ** 3 - 3 * t ** 2 + 1) + h * m[i] * (t ** 3 - 2 * t ** 2 + t) +
                ys[i + 1] * (-2 * t ** 3 + 3 * t ** 2) + h * m[i + 1] * (t ** 3 - t ** 2))
    return f


# the edge section is steep at u = 0 (vertical tangent): interpolate u as a function of h instead
_U_OF_H = _pchip([p[1] for p in PROFILE], [p[0] for p in PROFILE])


def inset_at(h):
    """inset of the edge from the outline at height h from the mid-plane (|h| <= T/2)"""
    return _U_OF_H(min(abs(h), H_HALF))


def height_at(u):
    """height of the surface above the mid-plane at inset u (bisection on inset_at)"""
    if u <= 0:
        return 0.0
    if u >= PROFILE[-1][0]:
        return H_HALF
    lo, hi = 0.0, H_HALF
    for _ in range(60):
        mid = (lo + hi) / 2
        if inset_at(mid) < u:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def section(n=60):
    """upper-half edge section as (u, h) points from the mid-plane outline to the flat (fine, for offsets / checks)"""
    return [(inset_at(H_HALF * i / n), H_HALF * i / n) for i in range(n + 1)]


def offset_section(c, n=120):
    """upper-half edge section offset outward (away from the phone) by c along its normal, as (u, h); u < 0 = outside"""
    pts = section(n)
    out = []
    for i, (u, h) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        tu, th = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tu, th)
        nu, nh = -th / ln, tu / ln         # left normal of the tangent (u, h increasing): points to -u, +h = outside
        out.append((u + c * nu, h + c * nh))
    return out


def rounded_rect(hw, hl, r, step=5.0):
    """CCW outline of a rounded rectangle (half width hw, half length hl, corner radius r) centred on the origin"""
    pts = []
    for cx, cy, a0 in ((hw - r, -hl + r, -90), (hw - r, hl - r, 0), (-hw + r, hl - r, 90), (-hw + r, -hl + r, 180)):
        n = max(2, int(90 / step))
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cy + r * math.sin(math.radians(a0 + 90 * k / n)))
                for k in range(n + 1)]
    return pts


if __name__ == '__main__':
    for h in (0, 1.76, 2.6, 3.45, 3.655):
        print(f"h {h:.3f} -> u {inset_at(h):.3f}")
    for u in (0.41, 1.0, 1.2, 1.5, 2.0):
        print(f"u {u:.2f} -> h {height_at(u):.3f}")
    print('camera', CAM['x'], CAM['y'], 'flash', FLASH['x'])
