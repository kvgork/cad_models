"""Build-plan pictures for desk display v2c (DESK-9004), standard of tools/build_guide_named.py.

    python3 desk_display/tools/build_guide_v2c.py      -> desk_display/v2c_bezel-fixed/docs/step<N>_*.png

The v2 guide (build_guide_v2.build_steps) with the v2c assembly, the bezel DESK-0013 and no coupon step (v2c has no
fit coupon).  Steps 1-7 are v2's steps, same cameras, same drive commands.  No side effects besides the pictures
(tools/manuals.py records it).
"""
import contextlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import build_guide_named as bn  # noqa: E402
import parts  # noqa: E402
import gen_v2c as C  # noqa: E402
import build_guide_v2 as G2  # noqa: E402

SC = os.path.join(ROOT, C.VDIR, 'cad', f"{parts.fname(C.ASSY)}.sc")
OUT = f"{C.VDIR}/docs"
SKIP = ('step0_fit-coupon.png',)          # coupon step: no coupon in v2c


@contextlib.contextmanager
def as_v2c():
    keep = {k: getattr(G2, k) for k in ('SC', 'OUT', 'BEZ')}
    with C.v2c():
        try:
            G2.SC, G2.OUT, G2.BEZ = SC, OUT, parts.fname(C.BEZEL)
            yield
        finally:
            for k, v in keep.items():
                setattr(G2, k, v)


def build_steps(allb):
    with as_v2c():
        steps = [st for st in G2.build_steps(allb) if os.path.basename(st[0]) not in SKIP]
    for st in steps:                     # v2's step 7 hides the coupon by name: not a body here
        for c in st[-1]:
            if c['command'] == 'browser.visibility':
                c['params']['items'] = [n for n in c['params']['items'] if n != G2.CPN]
    return steps


def main():
    allb = bn.bodies(SC)
    real = set(allb)
    _inset = bn.axis_inset
    bn.axis_inset = lambda sc, names, camera, out: _inset(sc, [n for n in names if n in real], camera, out)
    _pa = bn.push_arrow

    def push_any(bb, d, gap=3.0, length=14.0, head=5.0):
        c = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
        half = sum(abs(d[i]) * (bb['max'][i] - bb['min'][i]) for i in range(3)) / 2
        return [c[i] - d[i] * (half + gap + length + head) for i in range(3)]
    bn.push_arrow = push_any
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    try:
        with as_v2c():
            groups = G2.manual_groups(allb)
        for out, ab, title, placed, new, lab, pushes, camera, drive in build_steps(allb):
            bn.render_step(SC, out, ab, title, placed, new, lab, pushes, camera, drive, groups=groups.get(out))
    finally:
        bn.push_arrow = _pa
        bn.axis_inset = _inset


if __name__ == '__main__':
    main()
