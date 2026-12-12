"""Insertion-path check for printed pins: can each pin be pushed in from outside along its own axis?

Lesson (articulated_finger v5b, 2026-12-07): the user could not press the crank pivot pins (GRIP-0211) in "from the
outside" as the build plan said: the proximal's outer wall covered the top 0.9 mm of the pin's path. Clearance and
sweep checks only look at parts in place, so nothing caught it. This check sweeps the pin's cross-section (round,
minus its two flats) from its seated position out to infinity along its axis and ray-casts the host meshes (STLs in
the assembly frame, at the assembly pose) for material in that swept prism.

    from insertion import Pin, check
    res = check(pins, {name: stl_path})      # -> list of (pin, ok, side, hits)

Pin.side: +1 / -1 = it must go in from that end (a head on that end, or a pin seated off-centre on that side);
0 = either end will do (a centred through pin). Pass = at least one allowed end is free.
"""
import math
from dataclasses import dataclass

import numpy as np

import plates

AX = {'x': 0, 'y': 1, 'z': 2}


@dataclass
class Pin:
    name: str
    axis: str            # 'x' | 'y' | 'z'
    c: tuple             # the two other coordinates of the axis, in xyz order without the axis
    lo: float            # shank from lo to hi along the axis (seated)
    hi: float
    r: float             # shank radius
    flat_e: float = None  # half width across the flats (None: round)
    flat_dir: str = None  # coordinate the flats bound ('x' / 'z' ...)
    side: int = 0
    r_in: float = 0.0     # ring section: material only outside this radius (a lever hub over its shaft)


def load(path):
    return plates.read_stl(path).astype(float)


def _intervals(T, ax, p, q):
    """Material intervals along axis ax of the ray through the point (p, q) in the other two coordinates."""
    o = [i for i in range(3) if i != ax]
    a = T[:, 0][:, o]
    v0 = T[:, 1][:, o] - a
    v1 = T[:, 2][:, o] - a
    v2 = np.array([p, q]) - a
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    ok = np.abs(den) > 1e-12
    dd = np.where(ok, den, 1)
    u = np.where(ok, (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / dd, -1)
    v = np.where(ok, (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / dd, -1)
    h = ok & (u >= 0) & (v >= 0) & (u + v <= 1)
    A, B, C = T[h, 0, ax], T[h, 1, ax], T[h, 2, ax]
    s = np.unique(np.round(A + u[h] * (B - A) + v[h] * (C - A), 4))
    return list(zip(s[0::2], s[1::2]))


def samples(pin, margin=0.05, n_r=4, n_a=24):
    """Points of the pin's cross-section (shrunk by margin, so a drawn hole 0.05 bigger reads free)."""
    o = [k for k in 'xyz' if k != pin.axis]
    r = pin.r - margin
    pts = [tuple(pin.c)] if not pin.r_in else []
    for i in range(1, n_r + 1):
        for j in range(n_a):
            a = 2 * math.pi * j / n_a
            rr = r * i / n_r if not pin.r_in else pin.r_in + margin + (r - pin.r_in - margin) * (i - 1) / max(1, n_r - 1)
            d = (rr * math.cos(a), rr * math.sin(a))
            if pin.flat_e is not None and abs(d[o.index(pin.flat_dir)]) > pin.flat_e - margin:
                continue
            pts.append((pin.c[0] + d[0], pin.c[1] + d[1]))
    return pts


def blocked(pin, meshes, side, tol=0.05):
    """Hits (host, depth into the path, coord) for the pin pushed in from `side` (+1: from +axis)."""
    ax = AX[pin.axis]
    start = pin.lo if side > 0 else pin.hi           # the seated end the path starts from (the inner end)
    hits = []
    for name, T in meshes.items():
        for p, q in samples(pin):
            for a, b in _intervals(T, ax, p, q):
                if side > 0 and b > start + tol:
                    hits.append((name, round(b - max(a, start), 2), (round(p, 2), round(q, 2))))
                    break
                if side < 0 and a < start - tol:
                    hits.append((name, round(min(b, start) - a, 2), (round(p, 2), round(q, 2))))
                    break
    return hits


def check(pins, stls):
    meshes = {n: load(p) for n, p in stls.items()}
    res = []
    for pin in pins:
        sides = (pin.side,) if pin.side else (1, -1)
        best = None
        for s in sides:
            h = blocked(pin, meshes, s)
            if not h:
                best = (True, s, [])
                break
            if best is None or len(h) < len(best[2]):
                best = (False, s, h)
        res.append((pin, *best))
    return res
