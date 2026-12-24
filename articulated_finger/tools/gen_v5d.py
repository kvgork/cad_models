"""Generate the v5d print kit (GRIP-9031): the v5b X2 finger with the v5m metal hardware, as a real version.

User (2026-12-14), on the v5m concept (concepts/v5_materials): "where is the shaft used? ... can that be turned in a
printed part?" -> option A, "yes go for A" (sway joint back to v5b's printed D8 journal on the fork + pressed cap
GRIP-0204: no D6 shaft LIB-0027, no igus bushings LIB-0026, no clamp collar, no 2.5 x 8 PT screw), then "create the full
print plates for this concept".

    python3 articulated_finger/tools/gen_v5d.py         writes v5d_metal-hardware/cad/GRIP-9031_assy-finger-metal-hardware.json
    python3 articulated_finger/tools/verify_v5d.py      builds the .sc + exports, then checks
    python3 articulated_finger/tools/gen_v5d.py --scan-reliefs --grid 1|2|3     relief scan (as gen_v5m), into v5d_reliefs.json

What it is: gen_v5.build('b') with v5b X2's own parts and gates ON (gen_v5.b_x2: proximal without snap counterbores =
GRIP-0238's base, MCP thrust rings, curl lever GRIP-0236 with its hub sleeve, fork GRIP-0203 X3 with its bed-edge
chamfers, the levers clocked as v5b), plus gen_v5m's hardware hooks (steel dowels, M2 ball joints on threaded rods, ball
studs, lever screws) on gen_v5m's lane model (the rod ends where the bought joints need them; the threaded rods LIB-0020
.. 0022 keep their cut lengths). Differences from the v5m concept (all because of option A or v5b X2):
  - sway: printed D8 journal + cap GRIP-0204 (v5b X2 / GRIP-0203 X3), frame GRIP-0220 unchanged (D8.2 bore);
    no bushings, shaft, clamp collar, clamp screw; the curl lever stays where v5b X2 has it (v5m moved it 0.8 back for the
    collar) and is GRIP-0236 (hub sleeve: curl shaft axial play -0.5 / +0.1).
  - MCP dowels (3 x 4, as v5m: pressed in the fork cheek, turning in the proximal arm, 0.25 proud of the cheek): the
    concept's open retention point is closed as v5b X2 closed it for its printed pin GRIP-0237: glued, here in the part
    it does not turn in (the cheek, 2.0 long press, drawn 3.1 with a matching teardrop) with CA; the proximal's thrust
    ring (v5b MCP X2) keeps the arm off the cheek.
  - the knuckle hand shafts' arm layer stays where v5m has it (v5b X2 moved it 1.0 toward the palm to clear its printed
    K2 pin head, which v5d does not have): the bought rods keep their lengths, the scanned reliefs stay valid.
Printed parts whose fit changes get new part numbers (PN_D); frame, cap and levers are v5b's parts, unchanged.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finger_common as f  # noqa: E402
import gen_v5 as v5  # noqa: E402
import gen_v5m as vm  # noqa: E402
from finger_common import c, fx  # noqa: E402
hw = vm.hw
g, c5 = v5.g, v5.c5
ZM = v5.ZM
M = vm.M

VDIR = 'articulated_finger/v5d_metal-hardware'
ASSY = 'GRIP-9031'
PN_D = {'proximal': 'GRIP-0268', 'middle': 'GRIP-0269', 'distal': 'GRIP-0270', 'link2': 'GRIP-0271', 'link_dorsal': 'GRIP-0272',
        'crank_p': 'GRIP-0273', 'crank_n': 'GRIP-0274', 'fork': 'GRIP-0275',
        'drive_k0': 'GRIP-0276', 'drive_k1': 'GRIP-0277', 'drive_curl': 'GRIP-0278',
        'frame': 'GRIP-0220', 'cap': 'GRIP-0204', 'lever': 'GRIP-0224', 'lever_curl': 'GRIP-0236'}   # last four: v5b's parts
SAME_AS_V5B = ('frame', 'cap', 'lever', 'lever_curl')
RELIEF_FILE = os.path.join(HERE, 'v5d_reliefs.json')
K1_BOSS_D = 3.4                # K1 stud boss (v5m: 6.0): the curl horn's K2 stud screw passes its side; with the shafts' axial
                               # play the 6.0 boss came within 0 of it and 4.6 still overlapped 0.023 (scan case 4), and inputs
                               # must stay >= 0.5 apart. 3.4 carries the ball's Ø2.8 collar, 0.9 wall round the Ø1.6 tap
                               # (NEEDS PRINT TEST)
K1_FLAT = dict(r=1.45, ang=38.0, x=(-6.9, -5.0))   # flat on the K1 boss side facing the curl horn's K2 stud screw tip
                               # (it passes the boss root): chord at r from the boss axis, normal at ang deg from +Y toward +Z
                               # (the nearest boss facet's normal, scan), x range = the root half of the boss + 0.2 into
                               # the arm front. Gap with play 0.30 -> >= 0.5 (inputs apart); wall to the Ø1.6 tap 0.65
                               # on the flat's centre line only. NEEDS PRINT TEST
ARM_RECESS = 0.9               # GRIP-0277's arm front (the bed face, on tree support beside the K1 boss) set back this far:
                               # the play reliefs split its first layers into two regions, one starting as an island
                               # (audit --geometry); past the reliefs' depth the section is one region again (x -4.3)
K1_AT = {}                     # K1 ball centre and boss axis, recorded by shaft_hook for arm_recess
PLAY_RELIEF_FILE = os.path.join(HERE, 'v5d_play_reliefs.json')   # scan_v5d --play-reliefs: overlaps seen only with shaft play
CONCEPT_HOST = {'proximal_P': ('proximal', 'P'), 'crank-plate-p_C': ('crank_p', 'C'), 'crank-plate-n_C': ('crank_n', 'C'),
                'hand-shaft-k1_S': ('drive_k1', 'S')}
MCP_GLUE = 'CA (cyanoacrylate) on the dowel end in the fork cheek'   # README / fasteners.json
DOWEL_D = {'pin_cheek': 'dowel_3x16'}   # hardware in stock (2026-12-18): P1 D3 x 16 (LIB-0033) in place of the concept's x 18
                               # (LIB-0016, not in stock). Centred in the cheek holes (y +-9): 2.05 pressed in each 3.05 cheek
                               # (was 3.05), ends 1.0 under the cheek faces; no printed part changes. NEEDS PRINT TEST.
                               # E stays the D2 x 8 shape (LIB-0017): a D2 x 12 (in stock) cannot fit, see FASTENER_TEXT.


class KitD(v5.Kit):
    """gen_v5.Kit for v5d: part numbers PN_D for the printed parts, gen_v5m's names for the purchased parts (LIB);
    finish() is deferred (the hardware hooks add features after gen_v5.build), see finish_d()."""

    def __init__(self, key='b'):
        assert key == 'b'
        f.Assy.__init__(self, VDIR, ASSY, dict(PN_D))
        self.key = 'b'
        self.early = set()

    def cname(self, k, i):
        if k in vm.DOWEL or (k, i) in vm.DOWEL:
            return f"{hw.fname(vm.DOWEL.get((k, i), vm.DOWEL.get(k)))}_{i}"
        if k in vm.STUD:
            return f"{hw.fname('screw_m2x8')}_{i}"
        if k in vm.RODKEY:
            return f"{hw.fname(vm.RODKEY[k])}_{i}"
        return f.Assy.cname(self, k, i)

    def export_now(self, key, i):
        """gen_v5's v5b X2 rod branch exports the printed X1 rods here; v5d's rods are bought: nothing to export."""

    def finish(self):
        """Called at the end of gen_v5.build: deferred to finish_d (after the hardware features)."""


def finish_d(A):
    """Metadata of every component (printed: normal, bought: purchased), then the exports of the printed parts."""
    c("component.activate", component=0)
    for k, i in A.comps:
        p = A.pn[k]
        c("component.metadata.set", component=A.cname(k, i), part_number=p, description=f.parts.register()[p]['Description'],
          revision=f.REV(p), bom_type="normal")
    for h in vm.HWLIST:
        d = hw.SPECS[h['key']]['desc']
        if h['role'] == 'ball':
            d += ' (BALL; COUNTED WITH ITS SOCKET)'
        c("component.metadata.set", component=h['comp'], part_number=hw.pn_of(h['key']), description=d, bom_type="purchased")
    done = set()
    for k, i in A.comps:
        p = A.pn[k]
        if p in done:
            continue
        done.add(p)
        for ext, cmd in (('step', 'file.export_step'), ('stl', 'file.export_stl'), ('3mf', 'file.export_3mf')):
            pr = dict(path=f"{VDIR}/exports/{f.parts.export(p, f.REV(p), ext)}", bodies=[A.cname(k, i)])
            if ext != 'step':
                pr["quality"] = "fine"
            c(cmd, **pr)


# ---------------------------------------------------------------- hooks (gen_v5m's, adapted to v5b X2 + option A)
def mcp_dowel(A, inst, sg):
    """Replaces gen_v5.mcp_glue_pin (v5b X2's printed GRIP-0237): the v5m MCP dowel (gen_v5m.pin_y_hook 'pin_flex')."""
    ya, yb = sg * (c5.L_ARM[0] + 0.1), sg * (v5.CHK[1] - 0.1)
    return c5.pin_y(A, 'pin_flex', inst, 0.0, ZM, min(ya, yb), max(ya, yb))


def proximal_hook(fn):
    """gen_v5m.proximal_hook without its thrust rings (gen_v5's MCP X2 already makes them on the v5b X2 proximal)."""
    def w(A, LUG, Qw, M1):
        n = fn(A, LUG, Qw, M1)
        for i in range(2):
            p, s = v5.wp(M.lug(i)), vm.lug_axis(i)
            vm.cyl_axis(3.2, vm.add(p, s, -(vm.COLLAR + vm.SEAT)), s, 2.4, "cut", n, f"{n}_lug_seat_{i}")
            vm.cyl_axis(vm.TAP_M2, vm.add(p, s, -6.0), s, 6.0 - vm.COLLAR - vm.SEAT + 0.01, "cut", n, f"{n}_lug_tap_{i}")
        for i, sg in ((0, -1), (1, 1)):
            p = v5.wp(M.lug(i))
            f.cyl_y(vm.WALL_RELIEF, p[0], p[2], *sorted((sg * (c5.L_ARM[1] + 0.25), sg * (f.W / 2 + 0.5))), "cut", n, f"{n}_socket_relief_{i}")
        for sg, s_ in ((-1, 'n'), (1, 'p')):
            ys = sorted((sg * (c5.L_ARM[1] - 0.05), sg * (f.W / 2 + 0.5)))
            f.teardrop_y(vm.ACCESS, Qw[0], Qw[1], *ys, n, f"{n}_Q_access_d3_{s_}", apex=(1, 0))
        mx, mz = vm.m1_at_pip(M1, vm.M1_ACCESS_PIP)
        f.cyl_y(vm.ACCESS, mx, mz, -f.W / 2 - 1.0, f.W / 2 + 1.0, "cut", n, f"{n}_M1_access_d3")
        return n
    return w


def fork_hook(fn):
    """v5b X2 / GRIP-0203 X3 fork (journal, bed-edge chamfers) + gen_v5m's cheek flats (the socket shank passes at
    MCP -2); lobes narrowed and the lip removed in edit_cmds. The cap GRIP-0204 is v5b's."""
    def w(A):
        n = fn(A)
        c("component.activate", component=A.cname('fork', 'U'))
        for s_, sg in (("n", -1), ("p", 1)):
            v5.box((-v5.CHK_R - 1.0, vm.CHEEK_FLAT), tuple(sorted((sg * (c5.L_CHK[0] - 0.01), sg * (c5.L_CHK[1] + 0.5)))),
                   (ZM + v5.LOBE_Z + 4.6, ZM + v5.CHK_R + 0.5), "cut", n, f"{n}_cheek_flat_{s_}")
        return n
    return w


def shaft_hook(fn):
    """gen_v5m.shaft_hook on v5b X2's shafts: lever screw pilot, K1 boss, washer + PT screw on each lever (the curl
    lever is GRIP-0236)."""
    def w(A, i, K):
        n = fn(A, i, K)
        sv = v5.M.S[i]
        axis = (sv['y'], ZM + sv['z'])
        lx = v5.LEVER_X[i]
        c("component.activate", component=A.cname(v5.DRIVE[i], 'S'))
        v5.cyl_x(vm.PT_PILOT, *axis, lx[1] - vm.LEVER_SCREW_DEPTH, lx[1] + 0.5, "cut", n, f"{n}_lever_screw_pilot")
        if i == 1 and vm.K1_OUT > 0:
            x0 = K[0] + vm.COLLAR + vm.SEAT
            K1_AT.update(K=K, x0=x0, n=n)
            v5.cyl_x(K1_BOSS_D, K[1], K[2], x0, x0 + vm.K1_OUT + 0.5, "join", n, f"{n}_K1_boss")
            v5.cyl_x(vm.TAP_M2, K[1], K[2], x0 - 0.01, x0 + vm.K1_OUT + 1.0, "cut", n, f"{n}_K1_boss_tap")
            a_ = math.radians(K1_FLAT['ang'])
            nrm, tng = (math.cos(a_), math.sin(a_)), (-math.sin(a_), math.cos(a_))
            r0, r1, w_ = K1_FLAT['r'], K1_BOSS_D / 2 + 0.5, K1_BOSS_D / 2 + 0.5
            quad = [(K[1] + nrm[0] * r + tng[0] * t, K[2] + nrm[1] * r + tng[1] * t) for r, t in ((r0, -w_), (r0, w_), (r1, w_), (r1, -w_))]
            f.prism_yz(quad, *K1_FLAT['x'], "cut", n, f"{n}_K1_boss_flat")
        wh = hw.SPECS['washer_m25_l']['h']
        lev = ('lever_curl', 'V2') if i == 2 else ('lever', f'V{i}')
        vm.place('washer_m25_l', f"{hw.fname('washer_m25_l')}_V{i}", (lx[1] + vm.SEAT, axis[0], axis[1]), (1.0, 0.0, 0.0),
                 role='washer', holder=lev, group=f'lever_{i}')
        vm.place('pt_k25x6', f"{hw.fname('pt_k25x6')}_V{i}", (lx[1] + vm.SEAT + wh, axis[0], axis[1]), (1.0, 0.0, 0.0),
                 role='ptscrew', holder=v5.DRIVE[i], group=f'lever_{i}')
        return n
    return w


def edit_cmds(A):
    """gen_v5m.edit_cmds for v5d: drop the printed-rod / pin features the hardware replaces, tap the K holes, E holes for
    the D2 dowel, MCP turning holes in the proximal (stub bore + thrust-ring bore), narrow lobes, no lip. The journal,
    its flats and the cap stay (option A)."""
    rc = A.cname('rod_curl', 'R')
    drop = {f"{rc}_eye_lo_foot", f"{rc}_neck_back", f"{rc}_neck_front", f"{rc}_bore_lo2", f"{rc}_flare_lo2n", f"{rc}_flare_lo2p",
            f"{rc}_waist_up2", f"{rc}_flare_up2n", f"{rc}_flare_up2p"}
    fk, pr = A.cname('fork', 'U'), A.cname('proximal', 'P')
    drop |= {f"{A.cname(d, 'S')}_K_leadin" for d in v5.DRIVE}
    drop |= {f"{A.cname(k, 'C')}_E_collar" for k in ('crank_p', 'crank_n')}
    drop_prism = {f"{pr}_lug_press_n", f"{pr}_lug_press_p", f"{fk}_stop_lip_n", f"{fk}_stop_lip_p"}
    tap = {f"{A.cname(d, 'S')}_K_press" for d in v5.DRIVE}
    epress = {f"{A.cname(k, 'C')}_E_press" for k in ('crank_p', 'crank_n')}
    turn = {f"{pr}_stub_press_{s_}" for s_ in 'np'} | {f"{pr}_mcp_ring_bore_{s_}" for s_ in 'np'}
    lobes = {f"{fk}_lobe_n": (-vm.LOBE_Y[1], -vm.LOBE_Y[0]), f"{fk}_lobe_p": vm.LOBE_Y}
    why = {'press_hole': "Ø3 steel dowel (ISO 8734 m6) pressed into a printed hole: pin + 0.1 (prints 0.1-0.2 small). NEEDS PRINT TEST",
           'turn_hole': "Ø3 steel dowel turning: drawn at the finished size, print then ream Ø3.0 H7 and run the pin in. NEEDS PRINT TEST",
           'lug_y': "lug ball centres, +- from the centre plane (v5b 8.5): the ball's inner collar on the proximal arm's face",
           'mcp_stop_flex': "flexion range end (model): v5d has no printed flexion stop (v5b lip removed, see README)",
           'crank_arm_e': "bell crank arm to the curl rod's ball centre E (v5b value)"}
    cm = f.cmds
    for x in cm:
        if x['command'] == 'parameters.add' and x['params']['name'] in why:
            x['params']['comment'] = why[x['params']['name']]
    drop_param = {'ball_waist'}
    out, done = [], set()
    i = 0
    rods = {A.cname(k, 'R') for k in v5.RODS}
    while i < len(cm):
        x = cm[i]
        nm = x['params'].get('name')
        if x['command'] == 'sketch.create' and nm and nm.endswith('_sk') and (nm[:-3] in drop_prism or nm[:-len('_tear_sk')] in drop_prism):
            assert cm[i + 3]['params']['name'] == nm[:-3], cm[i + 3]
            done.add(nm[:-3])
            i += 4
            continue
        if x['command'] == 'parameters.add' and nm in drop_param:
            done.add(nm)
            i += 1
            continue
        if nm in drop or nm in drop_prism:
            done.add(nm)
            i += 1
            continue
        if x['command'] == 'occurrence.move' and x['params']['occurrence'][:-2] in rods and 'tolerance' in x['params']:
            # gen_v5's v5b X2 rod branch moves the X1 rods from v5a's horn pin onto v5b X2's; here both are the same
            # model point (identity): drop the step
            mtx = x['params']['matrix']
            assert all(abs(mtx[r][k] - (1.0 if r == k else 0.0)) < 1e-9 for r in range(3) for k in range(4)), mtx
            done.add('rod_move_identity')
            i += 1
            continue
        if nm in tap:
            x['params']['diameter'] = f"{vm.TAP_M2} mm"
            done.add(nm)
        if nm in turn:
            x['params']['diameter'] = f"{vm.TURN3} mm"
            done.add(nm)
        if nm in epress:
            x['params']['diameter'] = f"{vm.PRESS2} mm"
            done.add(nm)
        if nm in lobes:
            y0, y1 = lobes[nm]
            x['params']['width'] = f"{fx(y1 - y0)} mm"
            x['params']['center'][1] = fx((y0 + y1) / 2)
            done.add(nm)
        out.append(x)
        i += 1
    want = drop | {p + '_tear' for p in drop_prism if 'lug_press' in p} | drop_prism | tap | epress | turn | set(lobes) | drop_param
    want.add('rod_move_identity')
    missing = want - done
    assert not missing, f'edit_cmds: not found {sorted(missing)}'
    f.cmds[:] = out
    return sorted(done)


def print_reliefs(A):
    """Layer islands left by the scanned reliefs, removed for printing (proximal on its palm, -X down).
    The x-axis relief that clears the long rod's top socket on the -Y lug cuts the -Y arm's MCP lobe down to x = its hi
    end between z ~59.5 and 63; the lobe's arc below that (x -3.4 .. hi, z 57.7 .. 59.6) then hangs from the relief's
    ceiling with nothing under it (tools/islands.py: island at 4.6 above the bed, Bambu "floating regions"). Cut the
    lobe to the same x from the arc's crossing up to the MCP height (more clearance only; the MCP bore wall stays
    >= 1.2)."""
    data = json.load(open(RELIEF_FILE))
    host = A.cname('proximal', 'P')
    boxes = [b for part in sorted(data.get(host, {})) for b in data[host][part]]
    xs = []
    for cl in vm.relief_clusters(boxes):
        ax, h, lo, hi = vm.relief_prism(cl)
        if ax == 0 and max(p[0] for p in h) < 0:          # x prism on the -Y arm (hull in (y, z))
            xs.append(hi)
    assert len(xs) == 1, xs
    made = {}
    nm = f"{host}_print_relief_n"
    f.box((-4.5, xs[0]), (-c5.L_ARM[1] - 0.3, -c5.L_ARM[0] + 0.15), (ZM - 3.5, ZM), "cut", host, nm)
    made[nm] = round(xs[0], 3)
    return made


def bed_lead_ins(A):
    """gen_v5m.bed_lead_ins without the frame (GRIP-0220 is v5b's part, unchanged) and the clamp collar (gone):
    crank plates E / B / Q (outer faces), link turning holes (+Y), hand-shaft stud taps (arm fronts, -X)."""
    made = []

    def go(k, inst, d, centre, out, tag):
        n = A.cname(k, inst)
        c("component.activate", component=n)
        vm.lead_in(n, d, centre, out, f"{n}_bed_lead_in_{tag}")
        made.append(f"{n}_bed_lead_in_{tag}")
    pc = {p[7]: p[2] for p in vm.PINS}
    for k, sg in (('crank_p', 1.0), ('crank_n', -1.0)):
        for t, d in (('E', vm.PRESS2), ('B', vm.PRESS3), ('Q', vm.TURN3)):
            x, z = pc[t]
            go(k, 'C', d, (x, sg * c5.L_PLATE[1], z), (0.0, sg, 0.0), t)
    for k, inst, pins in (('link_dorsal', 'L1', ('B', 'M1')), ('link2', 'L2', ('P1', 'D1'))):
        y_bed = {'L1': g.LA[1], 'L2': g.LB[1]}[inst]
        for t in pins:
            x, z = pc[t]
            go(k, inst, vm.TURN3, (x, y_bed, z), (0.0, 1.0, 0.0), t)
    for i in range(3):
        _, y, z = v5.wp(M.horn_pin(i, 0.0))
        xf = M.S[i]['xe'] + vm.COLLAR + vm.SEAT
        go(v5.DRIVE[i], 'S', vm.TAP_M2, (xf, y, z), (-1.0, 0.0, 0.0), f"K{i}")
    c("component.activate", component=0)
    return made


def play_reliefs(A):
    """Reliefs for the overlaps the dense scan finds only with the hand shafts at the ends of their axial play
    (scan_v5d.play_reliefs: per pose, the box round the bought part's points that lie > 0.015 inside the printed part by
    winding number). Clustered per (printed part, bought part) only, never merged with the drawn-pose reliefs (merged
    hulls grew across the K1 stud boss and cut its tapped hole), each cut RELIEF_GAP clear."""
    if not os.path.exists(PLAY_RELIEF_FILE):
        return {}
    data = json.load(open(PLAY_RELIEF_FILE))
    made = {}
    for host in sorted(data):
        c("component.activate", component=host)
        for part in sorted(data[host]):
            for j, cl in enumerate(vm.relief_clusters(data[host][part])):
                ax, h, lo, hi = vm.relief_prism(cl)
                nm = f"{host}_play_relief_{part.split('_')[0][4:]}_{part.split('_')[-1]}_{j}"
                if ax == 1:
                    f.prism_xz(h, lo, hi, "cut", host, nm)
                elif ax == 0:
                    f.prism_yz(h, lo, hi, "cut", host, nm)
                else:
                    v5.prism_xy(h, lo, hi, "cut", host, nm)
                made[nm] = ('xyz'[ax], round(hi - lo, 2), len(cl) // 8)
    c("component.activate", component=0)
    return made


def k1_flat(n, K, x, name):
    """The K1 boss flat (K1_FLAT) as a cut over x."""
    a_ = math.radians(K1_FLAT['ang'])
    nrm, tng = (math.cos(a_), math.sin(a_)), (-math.sin(a_), math.cos(a_))
    r0, r1, w_ = K1_FLAT['r'], K1_BOSS_D / 2 + 0.5, K1_BOSS_D / 2 + 0.5
    quad = [(K[1] + nrm[0] * r + tng[0] * t, K[2] + nrm[1] * r + tng[1] * t) for r, t in ((r0, -w_), (r0, w_), (r1, w_), (r1, -w_))]
    f.prism_yz(quad, *x, "cut", n, name)


def arm_recess(A):
    """GRIP-0277: arm front set back ARM_RECESS (after the play reliefs, which it partly takes in); the K1 boss is joined
    again over the recess (0.3 into the boss and the arm), its tap and flat cut again over that length."""
    K, x0, n = K1_AT['K'], K1_AT['x0'], K1_AT['n']
    xf = x0 + vm.K1_OUT                          # arm front
    xr = xf + ARM_RECESS
    c("component.activate", component=A.cname(v5.DRIVE[1], 'S'))
    # the arm front (y -13.4 .. 5.6, z 14.8 .. 30.8) in four boxes round a square core inside the boss circle (one box
    # would cut the boss off the arm: two bodies); the boss root joined again round the core
    y0, y1, z0, z1, h_ = K[1] - 18.0, K[1] + 5.0, K[2] - 16.0, K[2] + 5.0, 1.2
    for j, (yy, zz) in enumerate((((y0, K[1] - h_), (z0, z1)), ((K[1] + h_, y1), (z0, z1)),
                                  ((K[1] - h_, K[1] + h_), (z0, K[2] - h_)))):          # (nothing of the arm above the core)
        f.box((xf - 0.1, xr), yy, zz, "cut", n, f"{n}_arm_recess_{j}")
    v5.cyl_x(K1_BOSS_D, K[1], K[2], xf - 0.3, xr + 0.3, "join", n, f"{n}_K1_boss_root")
    v5.cyl_x(vm.TAP_M2, K[1], K[2], xf - 0.4, x0 + vm.K1_OUT + 1.0, "cut", n, f"{n}_K1_boss_root_tap")
    k1_flat(n, K, (xf - 0.3, xr + 0.3), f"{n}_K1_boss_root_flat")     # the K2 screw tip also passes the recessed root
    c("component.activate", component=0)
    return {f"{n}_arm_recess": round(xr, 3)}


def reliefs_init():
    """v5d_reliefs.json starts from the concept's scan (gen_v5m's v5m_reliefs.json, host names mapped to v5d's PNs: the
    same parts in the same places, frames = the parts' own built-in-place frames); the v5d scan adds to it."""
    if os.path.exists(RELIEF_FILE):
        return
    A = KitD()
    data = json.load(open(vm.RELIEF_FILE))
    out = {A.cname(*CONCEPT_HOST[h]): v for h, v in data.items()}
    json.dump(out, open(RELIEF_FILE, 'w'), indent=0, sort_keys=True)


def build():
    vm.HWLIST.clear()
    vm.PINS.clear()
    vm.ROD_INFO.clear()
    reliefs_init()
    saved = dict(Kit=v5.Kit, KIT=v5._KIT_V5, model=v5.model, ARM_B=v5.ARM_B, M_A=v5.M_A, MGH=v5.MCP_GLUE_HOLE,
                 PRESS=v5.PRESS, TURN=v5.TURN, gP=g.PRESS, gT=g.TURN, cP=c5.PRESS, cT=c5.TURN,
                 pin_y=c5.pin_y, pin_xh=c5.pin_xh, gpin=g.pin, rod_knuckle=v5.rod_knuckle, twist_rod=c5.twist_rod,
                 proximal=v5.proximal, fork=v5.fork, shaft_b=v5.shaft_b, mcp_glue_pin=v5.mcp_glue_pin, RF=vm.RELIEF_FILE,
                 DOWEL=dict(vm.DOWEL))
    v5.Kit = v5._KIT_V5 = KitD                 # gen_v5's v5b X2 / MCP X2 gates on: v5d gets every v5b X2 part
    v5.model = lambda key: M                   # ... on gen_v5m's lane (rod ends for the bought joints)
    v5.ARM_B = v5.ARM_A                        # knuckle shafts' arm layer as v5m (see the docstring)
    v5.M_A = M                                 # the rod branch's "old" horn pin = the new one (its move is dropped)
    v5.MCP_GLUE_HOLE = vm.PRESS3               # fork cheek: the MCP dowel is pressed + glued there (teardrop matches)
    v5.PRESS = g.PRESS = c5.PRESS = vm.PRESS3
    v5.TURN = g.TURN = c5.TURN = vm.TURN3
    c5.pin_y, c5.pin_xh, g.pin = vm.pin_y_hook, vm.pin_xh_hook, vm.g_pin_hook
    v5.rod_knuckle, c5.twist_rod = vm.rod_knuckle_hook, vm.twist_rod_hook
    v5.proximal, v5.fork, v5.shaft_b = proximal_hook(saved['proximal']), fork_hook(saved['fork']), shaft_hook(saved['shaft_b'])
    v5.mcp_glue_pin = mcp_dowel
    vm.RELIEF_FILE = RELIEF_FILE
    vm.DOWEL.update(DOWEL_D)                   # stock lengths (P1 3 x 16), in place: gen_v5m's hooks read vm.DOWEL
    try:
        A, info = v5.build('b')
        edits = edit_cmds(A)
        vm.extras(A)
        reliefs = vm.apply_reliefs(A)
        reliefs.update(play_reliefs(A))
        reliefs.update(arm_recess(A))
        c("component.activate", component=A.cname('proximal', 'P'))
        reliefs.update(print_reliefs(A))
        c("component.activate", component=0)
        lead_ins = bed_lead_ins(A)
        for name, expr, why in [
            ("ball_stud_tap", f"{vm.TAP_M2} mm", "M2 tapped in the print for the ball studs (AmazingHand method). NEEDS PRINT TEST"),
            ("lug_tilt_n", f"{vm.LUG_TILT[0]} deg", "lug -Y stud axis tilt about X (swing at sway +-20 shared by both ends)"),
            ("lug_tilt_p", f"{vm.LUG_TILT[1]} deg", "lug +Y stud axis tilt about X"),
            ("mcp_dowel_glued", f"{vm.PRESS3} mm", "MCP dowel hole in the fork cheek: pressed and glued (CA), turns in the proximal arm. NEEDS PRINT TEST"),
        ]:
            c("parameters.add", name=name, expression=expr, comment=why)
        finish_d(A)
    finally:
        v5.Kit, v5._KIT_V5, v5.model, v5.ARM_B, v5.M_A = saved['Kit'], saved['KIT'], saved['model'], saved['ARM_B'], saved['M_A']
        v5.MCP_GLUE_HOLE, v5.PRESS, v5.TURN = saved['MGH'], saved['PRESS'], saved['TURN']
        g.PRESS, g.TURN, c5.PRESS, c5.TURN = saved['gP'], saved['gT'], saved['cP'], saved['cT']
        c5.pin_y, c5.pin_xh, g.pin = saved['pin_y'], saved['pin_xh'], saved['gpin']
        v5.rod_knuckle, c5.twist_rod = saved['rod_knuckle'], saved['twist_rod']
        v5.proximal, v5.fork, v5.shaft_b, v5.mcp_glue_pin = saved['proximal'], saved['fork'], saved['shaft_b'], saved['mcp_glue_pin']
        vm.RELIEF_FILE = saved['RF']
        vm.DOWEL.clear()
        vm.DOWEL.update(saved['DOWEL'])
    info.update(edits=edits, reliefs=reliefs, lead_ins=lead_ins, rods=dict(vm.ROD_INFO), M=M)
    return A, info


def write():
    A, info = build()
    js = A.write()
    write_fasteners()
    return A, info, js


FASTENER_TEXT = {   # key -> (item, where); quantities are counted from the build (HWLIST)
    'dowel_3x6': ("Dowel pin D3 x 6, hardened, m6, ISO 8734 style (LIB-0012)",
                  "PIP / DIP stub axles: pressed in the middle (PIP) / distal (DIP) tongues 3.1, turning in the parent cheeks 3.02 (ream 3.0 H7)"),
    'dowel_3x10': ("Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014)",
                   "M1 (middle ears, dorsal link turns) and D1 (distal, DIP link turns)"),
    'dowel_3x16': ("Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033)",
                   "P1: through the proximal cheeks (2.05 pressed in each, ends 1.0 under the cheek faces), the DIP link turns on it"),
    'dowel_3x4': ("Dowel pin D3 x 4, hardened, m6 (LIB-0011)",
                  "Q crank pivot (2 stubs, pressed in the proximal arms, crank plates turn) + MCP (2, pressed and glued (CA) in the fork cheeks, the proximal arms turn on them)"),
    'dowel_3x8': ("Dowel pin D3 x 8, hardened, m6, ISO 8734 (LIB-0013)", "B: pressed in both crank plates, the dorsal link turns on it"),
    'dowel_2x8': ("Dowel pin D2 x 8, hardened, m6, ISO 8734 (LIB-0017): not in stock, cut a D2 x 12 to 8.0",
                  "E: pressed in both crank plates 2.1, carries the curl rod's ball. Make it from a D2 x 12 (LIB-0034, in stock): "
                  "abrasive cut-off disc, then chamfer the cut end ~0.3 (no x 12 fits: E lies on the MCP axis between the MCP "
                  "dowels, which start at y +-4.75; the plates end at y +-4.0). Alternative: an 8.0 piece of M2 threaded rod (LIB-0035 stock) with CA"),
    'ball_joint': ("Ball joint M2 L19, socket + D5 ball (LIB-0018)", "knuckle rods: 2 per rod (horn end + lug end)"),
    'ball_joint_cut': ("Ball joint M2 L19, shank sawn to 12 from the ball centre (LIB-0019)", "curl rod: both ends (horn K2 + crank E)"),
    'rod_k0': ("Threaded rod M2 x 36.7, cut from M2 x 300 stock (LIB-0020)", "long knuckle rod (lower horn K0 to the -Y lug)"),
    'rod_k1': ("Threaded rod M2 x 20.3, cut from M2 x 300 stock (LIB-0021)", "short knuckle rod (upper horn K1 to the +Y lug)"),
    'rod_curl': ("Threaded rod M2 x 11.5, cut from M2 x 300 stock (LIB-0022)", "curl rod (curl horn K2 to E)"),
    'nut_m2': ("Hex nut M2, ISO 4032 / DIN 934 (LIB-0023)", "lock nuts on the rods: 2 per knuckle rod, 1 on the curl rod (horn end)"),
    'screw_m2x8': ("Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024)",
                   "ball studs: 2 lugs (proximal) + 3 horns (hand shafts), into M2 tapped 1.6 holes"),
    'washer_m2': ("Washer M2, ISO 7089 (LIB-0025)", "under the 2 lug stud screw heads"),
    'pt_k25x6': ("PT screw 2.5 x 6, pan washer head, WN 1411 (LIB-0029)", "levers: into the 1.9 pilot in each hand shaft's square end"),
    'washer_m25_l': ("Washer M2.5 large, OD 8, DIN 9021 (LIB-0030)", "levers: under each lever screw head"),
}


def write_fasteners():
    """fasteners.json from the build's purchased parts (counts from HWLIST, balls counted with their sockets)."""
    n = {}
    for h in vm.HWLIST:
        if h['role'] == 'ball':
            continue
        n[h['key']] = n.get(h['key'], 0) + 1
    assert set(n) == set(FASTENER_TEXT), sorted(set(n) ^ set(FASTENER_TEXT))
    lines = [dict(qty=n[k], where=w, items=[it]) for k, (it, w) in FASTENER_TEXT.items()]
    note = ("All bought hardware of v5d (counted from the assembly script, gen_v5d.write_fasteners). Buy stock, not cut "
            "lengths: one M2 x 300 threaded rod covers all three rods (cut, deburr, run a nut over each cut end). Dowel "
            "holes: press 3.1 (prints ~3.0; CA glue if loose), turning 3.02 (ream 3.0 H7 after printing, run the pin in). "
            "M2 ball studs: drill 1.6, tap M2. MCP dowels: CA glue in the fork cheek (they turn in the proximal arm). "
            "Curl rod: its E-end socket has no room for a nut and holds on its own self-tapped plastic thread (gel CA only if it turns easily; no Loctite on the plastic sockets). Fits from the "
            "concept, not printed yet: NEEDS PRINT TEST (fit coupons GRIP-0227..0235 first).")
    p = os.path.join(f.ROOT, VDIR, 'fasteners.json')
    json.dump(dict(note=note, lines=lines), open(p, 'w'), indent=1, ensure_ascii=False)
    return n


def hardware_bom(js=None):
    return vm.hardware_bom(js or f"{VDIR}/cad/{f.parts.fname(ASSY)}.json")


if __name__ == '__main__':
    if '--scan-reliefs' in sys.argv:
        gr_ = int(sys.argv[sys.argv.index('--grid') + 1]) if '--grid' in sys.argv else 1
        vm.RELIEF_FILE = RELIEF_FILE
        n_, hh_ = vm.scan_reliefs(os.path.join(f.ROOT, VDIR, 'cad', f'{f.parts.fname(ASSY)}.sc'), vm.scan_poses(gr_))
        print('new relief boxes', n_)
        for x_ in hh_:
            print('bought-bought', x_)
    else:
        A, info, js = write()
        print(js, len(f.cmds), 'steps')
        print('rods', {i: {k: round(v, 3) for k, v in r.items()} for i, r in info['rods'].items()})
        print('reliefs', info['reliefs'])
        print('hardware', hardware_bom())
