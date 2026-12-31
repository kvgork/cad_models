"""Verify desk display v2c (DESK-9004): v2 (DESK-9002) with the bezel DESK-0013 (= fit bezel DESK-0010 without label).

    python3 desk_display/tools/verify_v2c.py [--no-islands]

1. Every DESK-9002 check (verify_v2.main, run on the v2c .sc with DESK-0013 as the bezel and no coupon): lens (LIB-0037)
   + board (LIB-0031) fit over the panel-thickness range, crush ribs, FPC notch, keys + paperclip, USB-C plug, snap
   cover, spring tongues, walls, tipping / sliding, button module, islands per STL.  One check is adjusted for crush 0
   (listed in ADJUST below, with the reason), the coupon checks drop out (no coupon in v2c).
2. The v2b checks on the new bezel (as verify_v2b, in the puck frame on the exported STEP): bore + rib tips by
   body_topology, the PCB per the Waveshare drawing clears it, nominal lens touches the rib tips, probe gap, tab pocket
   walls and rib distance in 2D.
3. Identity: DESK-0013 volume = DESK-0010 (v2b, built now without its label) = DESK-0010 + its label volume; its script
   commands = DESK-0010's without the label; DESK-0005 / 0006 / 0008 commands = DESK-9002's and their STLs = v2's.
Writes desk_display/v2c_bezel-fixed/cad/DESK-9004.verify.log ending "N/N PASS".  Run under a memory cap
(systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 -- python3 -u ...).
"""
import contextlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
TMP = os.environ.get('DESK_TMP') or tempfile.mkdtemp(prefix='desk_verify2c_')
os.environ['DESK_TMP'] = TMP
os.makedirs(TMP, exist_ok=True)
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2b as F  # noqa: E402
import gen_v2c as C  # noqa: E402
import verify_v2 as VV  # noqa: E402
import verify_v2b as VB  # noqa: E402

V = G.V
SC = os.path.join(ROOT, C.VDIR, 'cad', f"{parts.fname(C.ASSY)}.sc")
JS = SC[:-3] + '.json'
LOG = os.path.join(ROOT, C.VDIR, 'cad', 'DESK-9004.verify.log')
ISL_CACHE = os.path.join(ROOT, '.agent-state', '20261226-desk-v2c')
BEZ = parts.fname(C.BEZEL)
SRC = parts.fname(C.SOURCE_FIT)
V2_SCRIPT = os.path.join(ROOT, G.VDIR, 'cad', f"{parts.fname(G.ASSY)}.json")
V2B_SCRIPT = os.path.join(ROOT, F.VDIR, 'cad', f"{parts.fname(F.ASSY)}.json")
V2B_SC = os.path.join(ROOT, F.VDIR, 'cad', f"{parts.fname(F.ASSY)}.sc")
REF_STL = os.path.join(ROOT, G.VDIR, 'exports', parts.export(G.BEZEL, G.REV, 'stl'))
results = []
# verify_v2 checks re-judged for crush 0 (name prefix -> reason).  The detail line keeps the measured numbers.
ADJUST = {
    'vendor lens body: only the crush ribs overlap it':
        'crush 0: the LIB-0037 lens body (Ø38.51 = nominal) touches the rib tips, so 0 overlap is right; '
        'pass = overlap <= ribs-over-shoulder cap and no other pair',
}


def check(name, ok, detail):
    if any(r[0] == name for r in results):          # coupon slot mapped onto the base in verify_v2: same check twice
        return
    if name in ADJUST:
        got = float(re.search(r'LIB-0037 lens / bezel ([-\d.]+) mm3', detail).group(1))
        cap = float(re.search(r'<= ([\d.]+) = ribs', detail).group(1))
        ok = got <= cap + 1e-3 and 'other pairs []' in detail
        name, detail = name + ' (crush 0)', detail + f"; ADJUSTED: {ADJUST[name]}"
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def info(name, detail):
    results.append((name, None, detail))
    print(f"INFO  {name}: {detail}", flush=True)


def sha(p, n=16):
    return VV.sha(p, n)


def cli(args):
    r = subprocess.run(['solidcraft-cli'] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"solidcraft-cli {args[:2]} failed: {r.stderr[-2000:]}")
    return r.stdout


def segment(cmds, comp_prefix):
    i = next(k for k, c in enumerate(cmds) if c['command'] == 'component.create'
             and c['params']['name'].startswith(comp_prefix))
    j = next(k for k in range(i + 1, len(cmds)) if cmds[k]['command'] == 'component.activate')
    return cmds[i:j]


def norm(cmds, pre, body):
    out = []
    for c in cmds:
        c = json.loads(json.dumps(c))
        n = c['params'].get('name')
        if n and c['command'] != 'component.create' and n.startswith(pre):
            c['params']['name'] = n[len(pre):]
        out.append(json.dumps(c).replace(body, 'BEZEL'))
    return out


@contextlib.contextmanager
def as_v2c():
    """verify_v2 / gen_v2 globals pointed at the v2c build (restored on exit)"""
    keep_g = (G.VDIR, G.COUPON)
    keep_v = {k: getattr(VV, k) for k in ('SC', 'LOG', 'ISL_CACHE', 'BEZ', 'CPN', 'check', 'info', 'results')}
    with C.v2c():
        try:
            G.VDIR, G.COUPON = C.VDIR, G.BASE                 # no coupon: its slots point at the base (deduplicated)
            VV.SC, VV.LOG, VV.ISL_CACHE = SC, os.path.join(TMP, 'verify_v2_part.log'), ISL_CACHE
            VV.BEZ, VV.CPN = BEZ, VV.BAS
            VV.check, VV.info, VV.results = check, info, results
            yield
        finally:
            G.VDIR, G.COUPON = keep_g
            for k, v in keep_v.items():
                setattr(VV, k, v)


def identity_checks(ev):
    mb = {b['name']: b for b in ev['bodies']}
    # v2b reference: the fit kit built now without labels (gen_v2 globals untouched here)
    v_nolbl = VB.ref_build('nolabel_for_v2c', label=False)
    v_src = next(b['volume_mm3'] for b in json.loads(cli(['eval', V2B_SC]))['bodies'] if b['name'] == SRC)
    v = mb[BEZ]['volume_mm3']
    lbl = v_nolbl[SRC] - v_src
    check(f'{C.BEZEL} = {C.SOURCE_FIT} without its label (volume)', abs(v - v_nolbl[SRC]) < 1e-6 * v,
          f"V {v:.4f} mm3 vs DESK-0010 built now without label {v_nolbl[SRC]:.4f} (= DESK-0010 in DESK-9003 {v_src:.4f} "
          f"+ its label {lbl:.4f}); difference {v - v_nolbl[SRC]:+.2e}")
    cmds, c2, c2b = (json.load(open(p)) for p in (JS, V2_SCRIPT, V2B_SCRIPT))
    sb = segment(cmds, BEZ)
    s10 = segment(c2b, SRC)
    a, b_ = norm(sb, '', BEZ), norm(s10[:len(sb)], 'F10', SRC)
    tail = s10[len(sb):]
    check(f'{C.BEZEL} script = {C.SOURCE_FIT} script minus the label', a == b_ and all(
        'Label' in str(c['params'].get('name', '')) or c['command'] in ('sketch.line', 'sketch.text', 'sketch.finish')
        for c in tail) and not any('Label' in str(c['params'].get('name', '')) for c in sb),
          f"{len(sb)} commands identical to DESK-0010's first {len(sb)} (names unprefixed, rib_crush 0 in both); DESK-0010 "
          f"adds only {len(tail)} label commands {[c['params'].get('name') for c in tail if c['params'].get('name')]}; "
          f"no label feature in {C.BEZEL}")
    for pn in (C.COVER, C.BASE, C.BTNMOD):
        n = parts.fname(pn)
        same_cmd = segment(cmds, n) == segment(c2, n)
        f2, fc = (os.path.join(ROOT, d, 'exports', parts.export(pn, 'X1', 'stl')) for d in (G.VDIR, C.VDIR))
        same_stl = open(f2, 'rb').read() == open(fc, 'rb').read()
        check(f'{pn} unchanged from v2', same_cmd and same_stl,
              f"{len(segment(cmds, n))} script commands identical to DESK-9002's; STL byte-identical to "
              f"v2_lens-fit/exports (sha {sha(fc)}); STEP/3MF re-exported by 0.70 (header / product name differ, "
              f"geometry = the STL)")
    check('no coupon in v2c', not any(b['name'].startswith(G.COUPON) for b in ev['bodies']),
          f"bodies {[b['name'] for b in ev['bodies'] if b['name'].startswith('DESK-')]}")


def bezel_checks():
    """v2b checks on DESK-0013 in the puck frame: its exported STEP inserted alone in scratch"""
    stp = os.path.join(ROOT, C.VDIR, 'exports', parts.export(C.BEZEL, C.REV, 'step'))
    stl = os.path.join(ROOT, C.VDIR, 'exports', parts.export(C.BEZEL, C.REV, 'stl'))
    js, sc = os.path.join(TMP, 'bez_p.json'), os.path.join(TMP, 'bez_p.sc')
    json.dump([{"command": "file.insert_step", "params": {"path": stp, "name": "BEZ_P"}}], open(js, 'w'))
    cli(['run', js, '--save', sc])
    ev = json.loads(cli(['eval', sc]))
    assert len(ev['bodies']) == 1, ev['bodies']
    bn = ev['bodies'][0]['name']
    bb = ev['bodies'][0]['bbox']
    sz = [bb['max'][k] - bb['min'][k] for k in range(3)]
    rmin, rmax = VB.stl_bbox(REF_STL)
    rsz = rmax - rmin
    check(f'envelope {C.BEZEL} (puck frame)', all(abs(sz[k] - rsz[k]) < 0.01 for k in range(3)) and abs(bb['max'][2]) < 1e-3,
          f"STEP bbox {sz[0]:.3f} x {sz[1]:.3f} x {sz[2]:.3f} = DESK-0004 X1 export {rsz[0]:.3f} x {rsz[1]:.3f} x "
          f"{rsz[2]:.3f}; front face z {bb['max'][2]:.3f}")
    vs = VB.stl_volume(stl)
    check(f'export {C.BEZEL} STL = body', abs(vs - ev['bodies'][0]['volume_mm3']) < 0.002 * vs,
          f"STL V {vs:.2f} vs STEP body {ev['bodies'][0]['volume_mm3']:.2f}")
    topo = VB.topology(sc, [bn])[bn]
    cyl = [f['cylinder'] for f in topo['faces'] if f.get('surface_type') == 'cylinder' and f.get('cylinder')]
    bore = [c for c in cyl if abs(c['radius'] - G.R_BORE) < 1e-4 and math.hypot(*c['origin'][:2]) < 1e-4]
    ribs = list({(round(c['origin'][0], 3), round(c['origin'][1], 3)): c
                 for c in cyl if abs(c['radius'] - V['rib_d'] / 2) < 1e-6}.values())
    tips = sorted(round(math.hypot(*c['origin'][:2]) - V['rib_d'] / 2, 5) for c in ribs)
    ang = sorted(round(math.degrees(math.atan2(c['origin'][1], c['origin'][0])) % 360, 2) for c in ribs)
    want = round(B.LENS_D / 2 - C.RIB_CRUSH, 4)
    check(f'bore {C.BEZEL}', len(bore) >= 1, f"cylinder r {G.R_BORE} (Ø{2 * G.R_BORE:.2f}) on the axis: {len(bore)} face(s)")
    check(f'rib tips {C.BEZEL} (crush {C.RIB_CRUSH:+.2f})', len(ribs) == len(G.RIBS) and all(abs(t - want) < 1e-4 for t in tips),
          f"{len(ribs)} rib cylinders r 0.5 at {ang} deg, tip radius {tips} vs {B.LENS_D / 2} - {C.RIB_CRUSH:.2f} = {want} "
          f"(Ø{2 * want:.2f} across tips, calipers); bore wall {G.R_BORE - want:.3f} behind the tip")
    # PCB per the Waveshare drawing (disc UNION tab envelope) over the panel range; lens nominal + probe
    zb0, zb1 = G.Z_PCB_BACK_THICK, G.Z_LENS_FRONT - G.T_THIN
    nm = 'pcb_draw'
    cmds = [{"command": "solid.cylinder", "params": {"diameter": f"{2 * F.TAB_DRAW['r']} mm", "height": f"{round(zb1 - zb0, 4)} mm",
                                                     "base": [0, 0, round(zb0, 4)], "axis": "Z", "operation": "new",
                                                     "body_name": nm, "name": nm}},
            {"command": "sketch.create", "params": {"plane": "XY", "offset": f"{round(zb0, 4)} mm", "name": f"{nm}T_sk"}},
            {"command": "sketch.line", "params": {"points": [[round(x, 4), round(y, 4)] for x, y in F.tab_envelope()],
                                                  "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"distance": f"{round(zb1 - zb0, 4)} mm", "operation": "join",
                                                    "targets": [nm], "name": f"{nm}T"}}]
    zl0, zl1 = -V['lip_t'] - 0.05, G.Z_LENS_BACK + 0.25
    L = zl0 - zl1
    for tag, d, h in (('nom', B.LENS_D, L), ('max', B.LENS_D + 2 * V['lens_tol'], L), ('probe', B.LENS_D - 0.02, L - 0.25)):
        cmds.append({"command": "solid.cylinder", "params": {"diameter": f"{d} mm", "height": f"{round(h, 4)} mm",
                                                             "base": [0, 0, round(zl1, 4)], "axis": "Z", "operation": "new",
                                                             "body_name": f"lens_{tag}", "name": f"lens_{tag}"}})
    cmds += [{"command": "inspect.clearance", "params": {"bodies": [nm], "against": [bn], "clearance": 0.6, "nearest": 1}},
             {"command": "inspect.interference", "params": {"bodies": ['lens_nom', 'lens_max'], "against": [bn]}},
             {"command": "inspect.clearance", "params": {"bodies": ['lens_probe'], "against": [bn], "clearance": 0.5,
                                                         "nearest": 1}}]
    out = os.path.join(TMP, 'bez_chk_out.json')
    json.dump(cmds, open(os.path.join(TMP, 'bez_chk.json'), 'w'))
    cli(['run', os.path.join(TMP, 'bez_chk.json'), '--in', sc, '--results', '--json-out', out])
    res = json.load(open(out))
    cp, it, cl = res[-3:]

    def mind(c):
        d = [e['distance_mm'] for lst in c.get('nearest', {}).values() for e in lst] + [e['distance_mm'] for e in c.get('near', [])]
        return (min(d) if d else None), c.get('unchecked', []), c.get('overlaps', [])
    g, unc, ov = mind(cp)
    check(f'board per Waveshare drawing clears {C.BEZEL}', g is not None and g >= 0.25 and not unc and not ov,
          f"PCB prism (R{F.TAB_DRAW['r']} + drawing/STEP USB tab, z {zb0:.3f} .. {zb1:.3f}) nearest {g if g is None else round(g, 4)} "
          f"(>= 0.25; pocket drawn {F.TAB_CLR}), overlaps {len(ov)}, unchecked {len(unc)} (DESK-0004 X1: 4.98 mm3 overlap)")
    iv = {}
    for x in it.get('interferences', []):
        k = x['a'] if x['a'] != bn else x['b']
        iv[k] = iv.get(k, 0) + x.get('volume_mm3', 0)
    with C.v2c():
        r_ax = G.R_RIB_AX
        exp_max = len(G.RIBS) * VB.circ_overlap(B.LENS_D / 2 + V['lens_tol'], V['rib_d'] / 2, r_ax) * L
    check(f'lens {C.BEZEL}: nominal Ø{B.LENS_D} on the rib tips, largest Ø{B.LENS_D + 2 * V["lens_tol"]:.2f} crushes 0.025',
          iv.get('lens_nom', 0.0) < 1e-4 and abs(iv.get('lens_max', 0.0) - exp_max) < 0.03 * exp_max,
          f"overlap nominal {iv.get('lens_nom', 0.0):.4f} mm3 (0 expected: tips at r {B.LENS_D / 2}), largest "
          f"{iv.get('lens_max', 0.0):.4f} vs circle-overlap formula {exp_max:.4f}")
    g, unc, ov = mind(cl)
    check(f'lens probe Ø{B.LENS_D - 0.02:.2f} gap {C.BEZEL}', g is not None and abs(g - 0.01) < 0.003 and not unc and not ov,
          f"gap {g if g is None else round(g, 4)} (expected 0.010: tips on the nominal lens radius), unchecked {len(unc)}")
    # 2D on the generator polygons (as verify_v2b)
    pkt = F.tab_pocket()
    with C.v2c():
        r_ax = G.R_RIB_AX
    dmin = min((VB.seg_dist(pkt, (r_ax * math.cos(math.radians(a)), r_ax * math.sin(math.radians(a)))) - V['rib_d'] / 2, a)
               for a in G.RIBS)
    check(f'ribs clear of the tab pocket {C.BEZEL}', dmin[0] >= 0.5,
          f"nearest rib ({dmin[1]:.0f} deg) {dmin[0]:.3f} mm from the pocket outline (>= 0.5)")
    edge = [q for a_, b_ in zip(pkt, pkt[1:] + pkt[:1]) for q in VB.sample(a_, b_, 0.05)]
    wall_min = min((V['puck_r'] - math.hypot(*q), q) for q in edge)
    check('wall outside the tab pocket', wall_min[0] >= 0.84,
          f"min shell wall {wall_min[0]:.3f} at ({wall_min[1][0]:.2f}, {wall_min[1][1]:.2f}) (>= 0.84 = 2 X2D wall lines; "
          f"at |x| < 9 only the strip in front of the USB notch)")


def main(argv):
    ev = json.loads(cli(['eval', SC]))
    identity_checks(ev)
    bezel_checks()
    os.makedirs(ISL_CACHE, exist_ok=True)
    with as_v2c():
        VV.main(argv)
    n_chk = [r for r in results if r[1] is not None]
    n_ok = sum(1 for r in n_chk if r[1])
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write(f"# DESK-9004 verify, {cli(['--version']).strip()}\n")
        fh.write(f"# script sha {sha(JS)}, sc sha {sha(SC)}\n")
        for n, ok, d in results:
            fh.write(f"{'INFO' if ok is None else ('PASS' if ok else 'FAIL')}  {n}: {d}\n")
        fh.write(f"{n_ok}/{len(n_chk)} PASS\n")
    print(f"{n_ok}/{len(n_chk)} PASS -> {LOG}")
    return 0 if n_ok == len(n_chk) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
