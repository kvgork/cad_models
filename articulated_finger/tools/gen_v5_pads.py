"""Concept: the v5b finger with a palm-side slot along Y in each phalanx and slide-in TPU grip inserts (massing stage:
NO part numbers, NO exports).

User (2026-12-08): "I want an concept based on v5b that has finray inserts for each finger section, this should slide in
from the side so they can be easily swapped for different designs. These finray sections are used to increase surface
area and grip on the item that is too be grabbed." Intake (user): lock "TPU snap bump", coverage "Palm side + fingertip
wrap".

    python3 articulated_finger/tools/gen_v5_pads.py [P1_finray ...]     concepts/v5_pads/cad/<design>.json
    python3 articulated_finger/tools/verify_v5_pads.py [P1_finray ...]  (builds the .sc, then checks)
    python3 articulated_finger/tools/gen_v5_pads.py --pictures          docs/*.png from the built .sc (nothing saved)

How it is built (one SolidCraft design per insert set; frame and numbers = v5b, gen_v5.py is not changed):
  1. gen_v5.build('b') makes the whole v5b finger + manual brick, with hooks set here:
       Kit                  -> PadKit: concept names <key>_<inst>, no part numbers, no export steps; the three
                               phalanges are renamed <phalanx>-slot (they are no longer GRIP-0200 / 0201 / 0202)
       proximal / middle /  -> the v5 function, then padsv5's dovetail slot (along Y, open both sides) and the snap
       g.distal                dimple cut into the palm surface. Nothing else of the phalanx changes.
  2. one insert per phalanx, built seated in place (straight pose) from the design's section (padsv5.DESIGNS),
     the shared tongue and bump, rigid to its phalanx.
Designs (DESIGNS below): an insert design function in padsv5.DESIGN_FNS (section, cells, front features), an
envelope set (thin = full curl; deep6 = PIP capped at 85, the cap set as joint limits at the end of the script) and
pieces (one insert per phalanx, or split = two halves with their own bump; the phalanx then gets a dimple per half).
Tongue, bump, slot and dimple are the same for every design.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import padsv5 as pd  # noqa: E402
from finger_common import c, prism_xz, fx  # noqa: E402

CDIR = 'articulated_finger/concepts/v5_pads'
SCRATCH = '.agent-state/20261208-080743-v5-tpu-pads/scratch/pads'
# design -> (insert design key in padsv5.DESIGN_FNS, envelope set, pieces, description)
DESIGNS = {
    'P1_finray': ('finray', 'thin', 'one', "MASSING, V5B FINGER + FIN-RAY TPU INSERTS"),
    'P2a_lattice-slicer': ('lattice-slicer', 'thin', 'one', "MASSING, V5B FINGER + SLICER-GYROID TPU INSERTS"),
    'P2b_lattice-sheet': ('lattice-sheet', 'thin', 'one', "MASSING, V5B FINGER + SHEET-CORE TPU INSERTS"),
    'P2c_chevron': ('chevron', 'thin', 'one', "MASSING, V5B FINGER + CHEVRON TREAD TPU INSERTS"),
    'P2d_pillars': ('pillars', 'thin', 'one', "MASSING, V5B FINGER + PILLAR TPU INSERTS"),
    'P2e_domes': ('domes', 'thin', 'one', "MASSING, V5B FINGER + DOME TPU INSERTS"),
    'P3_finray-deep6': ('finray', 'deep6', 'one', "MASSING, V5B FINGER PIP CAP 85 + 6 MM FIN-RAY TPU INSERTS"),
    'P3_lattice-sheet-deep6': ('lattice-sheet', 'deep6', 'one', "MASSING, V5B FINGER PIP CAP 85 + 6 MM SHEET-CORE TPU INSERTS"),
    'P4_finray-split': ('finray', 'thin', 'split', "MASSING, V5B FINGER + TWO-PART FIN-RAY TPU INSERTS"),
}


def setup(design):
    """Switch padsv5 to the design's envelope set; returns (key, pieces)."""
    key, es, pieces, _ = DESIGNS[design]
    pd.use(es)
    return key, pieces


def insert_names(design):
    """{ph: [(component / body name, piece)]} in build order."""
    key, pieces = setup(design)
    out = {}
    for ph in pd.PH:
        out[ph] = [(f"insert-{key}{'-' + pc['sfx'] if pc.get('sfx') else ''}_{PH_KEY[ph]}", pc) for pc in pd.PIECES[pieces]]
    return out
PH_KEY = {'proximal': 'P', 'middle': 'M', 'distal': 'D'}
SLOTTED = {'proximal': 'proximal-slot', 'middle': 'middle-slot', 'distal': 'distal-slot'}


class PadKit:
    """gen_v5's Assy interface without part numbers or exports: components <key>_<inst>."""
    LABEL = dict(SLOTTED)
    design = 'P1_finray'

    def __init__(self, key):
        self.key, self.comps, self.pn = key, [], {}

    def cname(self, k, i):
        return f"{self.LABEL.get(k, k)}_{i}"

    def occ(self, k, i):
        return f"{self.cname(k, i)}:1"

    def new(self, k, i, grounded=False):
        c("component.activate", component=0)
        c("component.create", name=self.cname(k, i), activate=True, grounded=grounded)
        self.comps.append((k, i))
        return self.cname(k, i)

    def header(self):
        f.cmds.clear()
        c("document.metadata.set", values={"part_number": f"CONCEPT-{self.design.split('_')[0]}",
                                           "description": DESIGNS[self.design][3], "revision": "-",
                                           "project": "articulated_finger"})

    def finish(self):
        """gen_v5.build() calls this at its end: nothing (no exports); metadata() runs after the inserts."""

    def metadata(self):
        c("component.activate", component=0)
        for k, i in self.comps:
            desc = ("CONCEPT PART (V5 GEOMETRY + PAD SLOT)" if k in SLOTTED else
                    "CONCEPT TPU INSERT" if k.startswith('insert') else "CONCEPT PART (V5 GEOMETRY)")
            c("component.metadata.set", component=self.cname(k, i), part_number="-", description=desc, bom_type="normal")

    def write(self, path=None):
        out = path or f"{CDIR}/cad/{self.design}.json"
        os.makedirs(os.path.join(f.ROOT, os.path.dirname(out)), exist_ok=True)
        assert not any('export' in x['command'] for x in f.cmds)        # concept scripts never export
        with open(os.path.join(f.ROOT, out), 'w') as fh:
            fh.write('[\n' + ',\n'.join(' ' + json.dumps(x, separators=(',', ':')) for x in f.cmds) + '\n]\n')
        return out


def clean(pts, tol=0.003):
    """Drop points that round (fx) onto their neighbour: SolidCraft refuses zero-length sketch lines."""
    out = []
    for q in pts:
        q = (fx(q[0]), fx(q[1]))
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > tol:
            out.append(q)
    while len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


def cone(base, axis, d0, d1, h, op, body, name):
    c("solid.cone", diameter=f"{fx(d0)} mm", top_diameter=f"{fx(d1)} mm", height=f"{fx(h)} mm",
      base=[fx(v) for v in base], axis=[fx(v) for v in axis], operation=op, targets=[body], name=name)


def xz3(p, n_out, y, s):
    """3D point on the axis (x, z) = p + s n_out at y."""
    return (p[0] + s * n_out[0], y, p[1] + s * n_out[1])


PIECES_NOW = ['one']     # set by build(): the dimples follow the pieces' bumps


def slot_cuts(ph, n):
    """The interface in the phalanx: dovetail slot along Y (open at both sides) + one snap dimple per insert piece."""
    prism_xz(clean(pd.slot_poly(ph)), -f.W / 2 - 0.5, f.W / 2 + 0.5, "cut", n, f"{n}_pad_slot")
    p, no = pd.bump_axis(ph)
    dm = pd.DIMPLE
    for k, pc in enumerate(pd.PIECES[PIECES_NOW[0]]):
        cone(xz3(p, no, pc['bump'], 0.01), (-no[0], 0.0, -no[1]), dm['d'] + 0.02, dm['d'] - 2 * dm['h'], dm['h'] + 0.01, "cut", n,
             f"{n}_pad_dimple" + (f"_{k}" if k else ""))


def hook(fn, ph):
    def w(*a, **kw):
        n = fn(*a, **kw)
        slot_cuts(ph, n)
        return n
    return w


def feature(ft, op, n, name):
    """One front-face feature of a design (padsv5): prism in YZ / XZ, cone, or a revolved profile."""
    if ft['k'] == 'yz':
        f.prism_yz(clean(ft['pts']), ft['x0'], ft['x1'], op, n, name)
    elif ft['k'] == 'xz':
        prism_xz(clean(ft['pts']), ft['y0'], ft['y1'], op, n, name)
    elif ft['k'] == 'cone':
        cone(ft['base'], ft['axis'], ft['d0'], ft['d1'], ft['h'], op, n, name)
    elif ft['k'] == 'rev':
        c("sketch.create", plane="XZ", offset=f"{fx(ft['y'])} mm", name=f"{name}_sk")
        c("sketch.line", points=[[x, -z] for x, z in clean(ft['pts'])], closed=True)
        c("sketch.finish")
        c("solid.revolve", sketch=f"{name}_sk", axis={"origin": [fx(v) for v in ft['axis_o']], "dir": [round(v, 9) for v in ft['axis_d']]},
          angle="360 deg", operation=op, targets=[n], name=name)
    else:
        raise ValueError(ft['k'])


def insert(A, ph, key, cname, pc):
    """One insert piece, seated (straight pose): section prism over the piece's y range, cells cut, front features,
    tongue + bump joined."""
    k_, i_ = cname.rsplit('_', 1)
    n = A.new(k_, i_)
    y0, y1 = pc['y']
    s = pd.DESIGN_FNS[key](ph, pc['y'])
    prism_xz(clean(s['outline']), y0, y1, "new", n, f"{n}_section")
    for k, cell in enumerate(s['cells']):
        prism_xz(clean(cell), y0 - 0.5, y1 + 0.5, "cut", n, f"{n}_cell_{k}")
    for k, ft in enumerate(s['feats']):
        feature(ft, "join", n, f"{n}_{ft.get('tag', 'feat')}_{k}")
    prism_xz(clean(pd.tongue_poly(ph)), y0, y1, "join", n, f"{n}_tongue")
    p, no = pd.bump_axis(ph)
    b, inn = pd.BUMP, 0.3                       # the cone starts 0.3 inside the back wall (the join overlaps)
    cone(xz3(p, no, pc['bump'], pd.SEAT + inn), (-no[0], 0.0, -no[1]), b['d'] + 2 * inn, b['d'] - 2 * b['h'], b['h'] + inn,
         "join", n, f"{n}_bump")
    return n


def cap_limits():
    """Reduced-curl sub-version: (CRANK, PIP, DIP) limits with the crank stop at the cap (v5.limits with CRANK_STOP
    moved; nothing of the geometry changes)."""
    saved = v5.CRANK_STOP
    v5.CRANK_STOP = (saved[0], v5.M.k_of_pip(pd.CUR['cap']))
    try:
        return v5.limits()
    finally:
        v5.CRANK_STOP = saved


def build(design='P1_finray'):
    key, pieces = setup(design)
    PadKit.design = design
    PIECES_NOW[0] = pieces
    saved = (v5.Kit, v5.proximal, v5.middle, v5.g.distal)
    v5.Kit = PadKit
    v5.proximal, v5.middle, v5.g.distal = hook(v5.proximal, 'proximal'), hook(v5.middle, 'middle'), hook(v5.g.distal, 'distal')
    try:
        A, info = v5.build('b')
    finally:
        v5.Kit, v5.proximal, v5.middle, v5.g.distal = saved
    for name, expr, why in [
        ("pad_seat", f"{pd.SEAT} mm", "insert back face to the palm surface (TPU, NEEDS PRINT TEST)"),
        ("pad_fit", f"{pd.FIT} mm", "dovetail tongue to slot, per face (TPU in PETG, NEEDS PRINT TEST)"),
        ("pad_half_width", f"{pd.YI} mm", "inserts span y +- this: inside the 18 mm finger (hand lane)"),
        ("pad_dovetail_angle", f"{pd.DT_ANG} deg", "slot flank angle from the slot axis"),
        ("pad_bump_y", f"{pd.BUMP_Y} mm", "snap bump / dimple position: the insert slides in from +Y, bump rides 9 - this"),
        ("pad_bump_h", f"{pd.BUMP['h']} mm", "snap bump height (45 deg cone); dimple 0.6 deep (estimate, NEEDS PRINT TEST)"),
    ] + [(f"pad_depth_{ph}", f"{pd.DEPTH[ph]} mm", f"{ph} insert depth: the fist (curl stop) sets it, padsv5.fist_check") for ph in pd.PH] \
      + [(f"pad_slot_depth_{ph}", f"{pd.SLOT[ph]['depth']} mm", f"{ph} slot depth (wall behind it checked by verify_v5_pads)") for ph in pd.PH]:
        c("parameters.add", name=name, expression=expr, comment=why)
    if pd.CUR['cap'] is not None:
        c("parameters.add", name="pad_pip_cap", expression=f"{pd.CUR['cap']} deg",
          comment="reduced curl: PIP stop (crank stop on the proximal web, concept, not modelled) so 6 mm inserts clear the fist")
    names = insert_names(design)
    ins = {ph: [insert(A, ph, key, cn, pc) for cn, pc in names[ph]] for ph in pd.PH}
    c("component.activate", component=0)
    for ph in pd.PH:
        for n in ins[ph]:
            f.rigid(A.occ(ph, PH_KEY[ph]), f"{n}:1")
    if pd.CUR['cap'] is not None:
        L = cap_limits()
        for j in ("CRANK", "PIP", "DIP"):
            c("joint.limits", joint=j, min=round(L[j][0], 4), max=round(L[j][1], 4))
        info['cap_limits'] = {j: L[j] for j in ("CRANK", "PIP", "DIP")}
    A.metadata()
    info.update(inserts=ins, phalanges={ph: A.cname(ph, PH_KEY[ph]) for ph in pd.PH}, key=key, pieces=pieces)
    return A, info


# ---------------------------------------------------------------- pictures (docs/), from the built .sc, nothing saved
def pictures(design='P1_finray'):
    import subprocess
    sys.path.insert(0, HERE)
    import verify_v5_pads as vp
    cap = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemoryHigh=6G', '-p', 'MemorySwapMax=0', '--']
    os.makedirs(os.path.join(f.ROOT, CDIR, 'docs'), exist_ok=True)
    sc = f"{CDIR}/cad/{design}.sc"
    ins = [n for ph, lst in insert_names(design).items() for n, _ in lst]
    curl = min(92.0, pd.CUR['cap'] or 92.0)
    phl = [f"{SLOTTED[ph]}_{PH_KEY[ph]}" for ph in pd.PH]
    shots = [  # name, pose (sway, MCP, PIP), camera target, yaw, pitch (rad; yaw 0 looks from -Y, pi/2 from -X), distance, hide inserts
        (f"{design}_straight", (0.0, 0.0, 0.0), (-8, 0, 110), 1.1, 0.3, 150, False),
        (f"{design}_side-straight", (0.0, 0.0, 0.0), (-6, 0, 110), 0, 0, 140, False),
        (f"{design}_curled", (0.0, 0.0, curl), (-10, 0, 100), 0, 0, 120, False),
        (f"{design}_flexed-curled", (0.0, 89.5, curl), (-25, 0, 60), 0, 0, 150, False),
        (f"{design}_slots", (0.0, 0.0, 0.0), (-8, 0, 110), 1.0, 0.25, 130, True),
    ]
    if design != 'P1_finray':      # P1 has the full set; the others: the pad face, its side and the curl
        shots = [sh for sh in shots if not sh[0].endswith(('_flexed-curled', '_slots'))]
        if DESIGNS[design][2] == 'split':
            shots.append((f"{design}_from-below", (0.0, 0.0, 0.0), (-8, 0, 110), 1.57, -0.9, 120, False))
    for name, pz, tgt, yaw, pitch, dist, hide in shots:
        js = f"{SCRATCH}/shot_{name}.json"
        cm = vp.pose_cmds(pz)
        if hide:
            cm.append({"command": "browser.visibility", "params": {"items": ins, "visible": False}})
        open(os.path.join(f.ROOT, js), 'w').write(json.dumps(cm))
        bodies = []
        for b in ins:
            bodies += ['--body', f"{b}:color=#2a9d8f"]
        for b in phl:
            bodies += ['--body', f"{b}:color=#e8862a"]
        out = f"{CDIR}/docs/{name}.png"
        cam = json.dumps(dict(target=list(tgt), yaw=yaw, pitch=pitch, distance=dist))
        p = subprocess.run(cap + ['solidcraft-cli', 'snapshot', js, '--in', sc, '--out', out, '--width', '1200', '--height', '900',
                                  '--camera', cam, '--no-grid'] + bodies, cwd=f.ROOT, capture_output=True, text=True)
        print(out, p.returncode, p.stderr[-300:])


def section_picture(design='P1_finray'):
    """docs/<design>_sections.png: each insert's section in its phalanx (padsv5's simplified palm-side outline), matplotlib."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    key, pieces = setup(design)
    sect = pd.DESIGN_FNS[key]
    fig, ax = plt.subplots(1, 3, figsize=(16, 8), gridspec_kw=dict(width_ratios=[1, 0.8, 1.3]))
    for a, ph in zip(ax, pd.PH):
        fr, i = sect(ph), pd.PH.index(ph)
        xs, zs = np.arange(-9, 9, 0.04), np.arange(pd.ZJ[i] - 9, pd.ZJ[i + 1] + 9, 0.04)
        X, Z = np.meshgrid(xs, zs)
        g = np.c_[X.ravel(), Z.ravel()]
        m = (pd.core(i, g, 0.0) & ~pd.inpoly(g, pd.slot_poly(ph))).reshape(X.shape)
        a.contourf(X, Z, m.astype(float), levels=[0.5, 1.5], colors=['#f4c08a'])
        a.fill(*np.array(fr['outline']).T, color='#2a9d8f', alpha=.85)
        for q in fr['cells']:
            a.fill(*np.array(q).T, color='w')
        a.fill(*np.array(pd.tongue_poly(ph)).T, color='#2a9d8f', alpha=.85)
        for ft in fr['feats']:                   # front features: their outline in (x, z) (pillars: axis lines)
            if ft['k'] in ('xz', 'rev'):
                pts = np.array(ft['pts'])
                if ft['k'] == 'rev':             # half profile -> mirror about the axis for the picture
                    o, dv = np.array(ft['axis_o'])[[0, 2]], np.array(ft['axis_d'])[[0, 2]]
                    q = pts - o
                    pts = np.r_[pts, (o + 2 * np.outer(q @ dv, dv) - q)[::-1]]
                a.fill(*pts.T, color='#2a9d8f', alpha=.85)
            elif ft['k'] == 'cone':
                b0, ax_ = np.array(ft['base']), np.array(ft['axis'])
                e = b0 + ax_ * ft['h']
                a.plot([b0[0], e[0]], [b0[2], e[2]], '-', color='#2a9d8f', lw=3)
            elif ft['k'] == 'yz':
                zz_ = np.array(ft['pts'])[:, 1]
                a.fill([ft['x0'], ft['x1'], ft['x1'], ft['x0']], [zz_.min(), zz_.min(), zz_.max(), zz_.max()], color='#2a9d8f', alpha=.35)
        a.fill(*np.array(pd.envelope(ph)).T, fill=False, ls='--', ec='0.4', lw=.8)
        a.plot(*pd.bump_axis(ph)[0], 'o', color='#c0392b', ms=5)
        d = pd.slot_dims(ph)
        extra = f"{fr['ribs']} ribs" if fr.get('ribs') is not None else f"{len(fr['cells'])} cells, {len(fr['feats'])} features"
        a.set_title(f"{ph}: depth {pd.DEPTH[ph]}, {extra}, slot {d['depth']} deep, mouth {d['mouth']:.1f}", fontsize=10)
        a.set_aspect('equal')
        a.grid(alpha=.3)
        a.set_xlabel('x (mm, palm -X)')
        a.set_ylabel('z (mm)')
        a.set_xlim(-15, 11 if ph == 'distal' else 2)
        zz = np.array(fr['outline'])[:, 1]
        a.set_ylim(zz.min() - 2, zz.max() + 2)
    fig.suptitle(f'{design}: inserts (teal, section at y = const) in the slotted phalanges (orange: padsv5 simplified palm-side outline, '
                 'not the CAD section); dashed = envelope (fist); red = snap bump axis' + (' (PIP cap %g)' % pd.CUR['cap'] if pd.CUR['cap'] else ''), fontsize=11)
    plt.tight_layout()
    out = f"{CDIR}/docs/{design}_sections.png"
    plt.savefig(os.path.join(f.ROOT, out), dpi=100)
    print(out)


def _main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--pictures' in sys.argv:
        for d in (args or list(DESIGNS)):
            section_picture(d)
            pictures(d)
        return
    for d in (args or list(DESIGNS)):
        A, info = build(d)
        print(A.write(), len(f.cmds), 'steps')


if __name__ == '__main__':
    _main()
