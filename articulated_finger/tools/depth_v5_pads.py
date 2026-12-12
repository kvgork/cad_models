"""Thinner-finger study for the v5b TPU pad concept (P3b): how far each phalanx's palm face could move in (toward +X /
toward the tip centre) inside the insert band while every v5 feature keeps its wall, and how much insert depth that buys.

    python3 articulated_finger/tools/depth_v5_pads.py        prints the table, writes concepts/v5_pads/docs/DEPTH_recess.png

Method (on the v5b export STLs GRIP-0200 X3 / 0201 X1 / 0202 X1, design frame, no slot cut):
  straight phalanges: rays along +X from x -20 on a grid y -8.8 .. 8.8 (offset 0.137 off the y 0 mirror plane) x z over
  the insert band; the first material interval starts at the palm face; its end is the first void (pin hole, link slot,
  crank room, sweep channel) or the dorsal face. distal: the same along +X on its straight palm part, and rays toward
  the tip centre (0, 144.5) on the tip round (angles 45 .. 180 deg).
  recess s(y, z) = (first void - palm face) - WALL - (slot depth if the point is inside the slot's band, else 0);
  the phalanx's possible recess = min over the band. The insert's front face stays where it is (the fist model is
  unchanged), so the insert gains exactly s in depth.
Rays along X miss diagonal walls: the proximal crank room's TOP face (z 74.84, x > -6.22) sits 0.16 under a face
recessed from z 75, so the thin-finger recess starts at z 76.2 (1.35 over it; padsv5.RECESSES, checked by
verify_v5_pads' recess check with ray fans). study() prints room_top for that reason.
Not modelled: strength / stiffness of the thinner phalanx, the knuckle rounds (outside the band, unchanged), printing.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import padsv5 as pd  # noqa: E402
sys.path.insert(0, os.path.join(f.ROOT, 'tools'))
import plates  # noqa: E402
from verify_v5_pads import ray_hits  # noqa: E402

EXP = 'articulated_finger/v5b_differential-manual/exports'
STL = {'proximal': 'GRIP-0200_phalanx-proximal-diff_X3.stl', 'middle': 'GRIP-0201_phalanx-middle-ears_X1.stl',
       'distal': 'GRIP-0202_phalanx-distal-curl90_X1.stl'}
WALL = 1.35
BAND = {'proximal': (71.0, 92.0), 'middle': (114.5, 123.5)}      # the envelopes of both sets (thin, deep6)


def first_interval(T, o, d):
    t = ray_hits(T, o, d)
    if len(t) < 2:
        return None
    return float(t[0]), float(t[1])


def slot_band(ph):
    """[(lo, hi)] of every slot along the palm surface: z (straight) or phi (distal), bottom width + 0.2 (v5b slot set)."""
    out = []
    for k in pd.slots(ph):
        s, dd = pd.SLOT[ph][k], pd.slot_dims(ph, k)
        if ph == 'distal':
            half = np.degrees((dd['bottom'] / 2 + 0.2) / pd.R)
            out.append((s['phi'] - half, s['phi'] + half))
        else:
            out.append((s['z'] - dd['bottom'] / 2 - 0.2, s['z'] + dd['bottom'] / 2 + 0.2))
    return out


def in_band(sb, v):
    return any(lo <= v <= hi for lo, hi in sb)


def study():
    pd.use('thin')                                     # the v5b slot set
    out = {}
    ys = np.linspace(-8.8, 8.8, 23) + 0.137
    for ph in pd.PH:
        T = plates.read_stl(os.path.join(f.ROOT, EXP, STL[ph])).astype(float)
        rows = []                                      # (param, y, palm, void, slot?)
        sb = slot_band(ph)
        if ph != 'distal':
            for z in np.arange(BAND[ph][0], BAND[ph][1] + 1e-9, 0.25):
                for y in ys:
                    iv = first_interval(T, (-20.0, y, z), (1, 0, 0))
                    if iv:
                        rows.append((z, y, iv[0] - 20, iv[1] - 20, in_band(sb, z)))
        else:
            for z in np.arange(pd.ZJ[2] + pd.CRE, pd.TIP_C[1], 0.25):        # straight palm part below the round
                for y in ys:
                    iv = first_interval(T, (-20.0, y, z), (1, 0, 0))
                    if iv:
                        rows.append((('z', z), y, iv[0] - 20, iv[1] - 20, False))
            for a in np.arange(45.0, 180.01, 1.0):
                u = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
                for y in ys:
                    o = np.array(pd.TIP_C) + 20 * u
                    iv = first_interval(T, (o[0], y, o[1]), (-u[0], 0, -u[1]))
                    if iv:                             # depth from the surface inward
                        rows.append((('a', a), y, 0.0, iv[1] - iv[0], in_band(sb, a)))
        wall = np.array([r[3] - r[2] for r in rows])
        slot = np.array([r[4] for r in rows])
        s = wall - WALL - np.where(slot, max(q['depth'] for q in pd.SLOT[ph]), 0.0)
        k = int(np.argmin(s))
        ks = int(np.argmin(np.where(slot, s, 99)))
        if ph == 'proximal':                           # the crank room top under the band (rays along +Z from inside the room)
            t = ray_hits(T, (-6.1, 0.137, 60.0), (0, 0, 1))
            room_top = float(t[0] + 60.0) if len(t) else None
        else:
            room_top = None
        out[ph] = dict(n=len(rows), room_top=room_top, s=float(s[k]), at=rows[k][:2], wall=float(wall[k]), in_slot=bool(slot[k]),
                       s_slot=float(s[ks]) if slot.any() else None, at_slot=rows[ks][:2] if slot.any() else None,
                       wall_min=float(wall.min()), rows=rows, svals=s)
    return out


def picture(res):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(16, 5))
    for a, ph in zip(ax, pd.PH):
        r = res[ph]
        if ph != 'distal':
            zs = sorted(set(x[0] for x in r['rows']))
            smin = [min(sv for x, sv in zip(r['rows'], r['svals']) if x[0] == z) for z in zs]
            a.plot(zs, smin, '-', color='#2a9d8f')
            a.set_xlabel('z (mm)')
        else:
            keys = [x[0] for x in r['rows']]
            ang = sorted(set(k_[1] for k_ in keys if k_[0] == 'a'))
            smin = [min(sv for x, sv in zip(r['rows'], r['svals']) if x[0] == ('a', q)) for q in ang]
            a.plot(ang, smin, '-', color='#2a9d8f')
            a.set_xlabel('tip round angle (deg from +X)')
        a.axhline(0, color='k', lw=.6)
        a.set_ylabel('possible palm-face recess s (mm), min over y')
        a.set_title(f"{ph}: min s = {r['s']:.2f} at {r['at']}", fontsize=10)
        a.grid(alpha=.3)
    fig.suptitle('v5b phalanges: wall from the palm face to the first void minus 1.35 (minus the slot depth inside the slot band)')
    plt.tight_layout()
    p = os.path.join(f.ROOT, 'articulated_finger/concepts/v5_pads/docs/DEPTH_recess.png')
    plt.savefig(p, dpi=90)
    return p


if __name__ == '__main__':
    res = study()
    for ph, r in res.items():
        print(ph, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k not in ('rows', 'svals')})
    print(picture(res))
