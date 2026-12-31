"""Verify desk display v2d (DESK-9005): v2c (DESK-9004) with the jumper exit (bezel DESK-0014, base DESK-0015).

    python3 desk_display/tools/verify_v2d.py [--no-islands]

1. Every DESK-9002 check (verify_v2.main on the v2d .sc, as verify_v2c runs it: lens + board fit over the panel range,
   ribs, FPC notch, keys + paperclip, USB-C plug envelope, snap cover, tongues, walls, tipping / sliding, button module,
   islands per STL), with v2c's crush-0 adjustment.
2. The v2b/v2c bezel checks on DESK-0014 (verify_v2c.bezel_checks: bore, rib tips, PCB per the Waveshare drawing, lens,
   ribs vs the tab pocket).  Its "wall outside the tab pocket" check no longer applies (that wall is the jumper exit now):
   replaced by the exit checks in 4.
3. Identity: DESK-0014 = DESK-0013 minus the BezelLeadNotch box (script: DESK-0013's commands + that one cut; volume:
   DESK-0013 cut by the same box here = DESK-0014); DESK-0015 script = DESK-0006's with exactly the 3 changes listed in
   gen_v2d.base; DESK-0005 / 0008 commands = v2c's and their STLs byte-identical to v2c's.
4. The lead (user 2026-12-26: "SH1.0 to Dupont lead"): wire-bundle envelope along the route (PCB back -> -X lane of the
   bezel exit -> base pocket -> channel on the desk -> side slot -> out at -X) with the USB-C plug in, cover on, module
   docked; Dupont housing blocks threaded down the base pocket (plug out: 1x4, 2x2, 2x6; plug in: 2x2 down the lane)
   and through the side slot (1x4, 2x2); walls round the new cuts.
Writes desk_display/v2d_jumper-exit/cad/DESK-9005.verify.log ending "N/N PASS".  Run under a memory cap.
"""
import contextlib
import difflib
import json
import math
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
TMP = os.environ.get('DESK_TMP') or tempfile.mkdtemp(prefix='desk_verify2d_')
os.environ['DESK_TMP'] = TMP
os.makedirs(TMP, exist_ok=True)
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2c as C  # noqa: E402
import gen_v2d as D  # noqa: E402
import verify_v2 as VV  # noqa: E402
import verify_v2c as VC  # noqa: E402

V = G.V
SC = os.path.join(ROOT, D.VDIR, 'cad', f"{parts.fname(D.ASSY)}.sc")
JS = SC[:-3] + '.json'
LOG = os.path.join(ROOT, D.VDIR, 'cad', 'DESK-9005.verify.log')
ISL_CACHE = os.path.join(ROOT, '.agent-state', '20261226-desk-v2d')
ISL_V2C = os.path.join(ROOT, '.agent-state', '20261226-desk-v2c')
BEZ, BAS = parts.fname(D.BEZEL), parts.fname(D.BASE)
COV, MOD = parts.fname(D.COVER), parts.fname(D.BTNMOD)
V2C_JS = os.path.join(ROOT, C.VDIR, 'cad', f"{parts.fname(C.ASSY)}.json")
results = []
REPLACED = {'wall outside the tab pocket':
            'superseded in v2d: the wall outside the tab pocket is the jumper exit now (see the exit checks)'}


def check(name, ok, detail):
    if name in REPLACED:
        info(name + ' (v2c check, not applicable)', f"{REPLACED[name]}; v2c value: {detail}")
        return
    if any(r[0] == name for r in results):          # coupon slot mapped onto the base in verify_v2: same check twice
        return
    if name in VC.ADJUST:
        got = float(re.search(r'LIB-0037 lens / bezel ([-\d.]+) mm3', detail).group(1))
        cap = float(re.search(r'<= ([\d.]+) = ribs', detail).group(1))
        ok = got <= cap + 1e-3 and 'other pairs []' in detail
        name, detail = name + ' (crush 0)', detail + f"; ADJUSTED: {VC.ADJUST[name]}"
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def info(name, detail):
    results.append((name, None, detail))
    print(f"INFO  {name}: {detail}", flush=True)


def cli(args):
    return VC.cli(args)


def run_on(cmds, tag, sc=None):
    path, out = os.path.join(TMP, f'{tag}.json'), os.path.join(TMP, f'{tag}_out.json')
    json.dump(cmds, open(path, 'w'))
    cli(['run', path] + (['--in', sc] if sc else []) + ['--results', '--json-out', out])
    return json.load(open(out))


@contextlib.contextmanager
def as_v2d():
    """verify_v2 / verify_v2c / gen_v2 / gen_v2c globals pointed at the v2d build (restored on exit)"""
    keep_g = (G.VDIR, G.COUPON)
    keep_c = (C.VDIR, C.BEZEL)
    keep_v = {k: getattr(VV, k) for k in ('SC', 'LOG', 'ISL_CACHE', 'BEZ', 'BAS', 'CPN', 'check', 'info', 'results')}
    keep_vc = VC.check
    with D.v2d():
        try:
            G.VDIR, G.COUPON = D.VDIR, D.BASE                 # no coupon: its slots point at the base (deduplicated)
            C.VDIR, C.BEZEL = D.VDIR, D.BEZEL
            VV.SC, VV.LOG, VV.ISL_CACHE = SC, os.path.join(TMP, 'verify_v2_part.log'), ISL_CACHE
            VV.BEZ, VV.BAS, VV.CPN = BEZ, BAS, BAS
            VV.check, VV.info, VV.results = check, info, results
            VC.check = check
            yield
        finally:
            G.VDIR, G.COUPON = keep_g
            C.VDIR, C.BEZEL = keep_c
            VC.check = keep_vc
            for k, v in keep_v.items():
                setattr(VV, k, v)


# ---------------------------------------------------------------------------------------------- identity
def norm_seg(cmds, body):
    return [json.dumps(c, sort_keys=True).replace(body, 'PART') for c in cmds]


def identity_checks(ev):
    cmds, c2c = json.load(open(JS)), json.load(open(V2C_JS))
    # bezel: DESK-0013's commands + one cut
    sb, s13 = VC.segment(cmds, BEZ), VC.segment(c2c, parts.fname(C.BEZEL))
    a, b = norm_seg(sb, BEZ), norm_seg(s13, parts.fname(C.BEZEL))
    extra = sb[len(s13):]
    check(f'{D.BEZEL} script = {D.SRC_BEZEL} script + the jumper exit cut',
          a[:len(b)] == b and len(extra) == 1 and extra[0]['params'].get('name') == 'BezelLeadNotch',
          f"{len(s13)} commands identical to DESK-0013's (v2c); added {[c['params'].get('name') for c in extra]}")
    # bezel volume: DESK-0013 (v2c STEP) cut by the same box here == DESK-0014 (v2d STEP)
    stp13 = os.path.join(ROOT, C.VDIR, 'exports', parts.export(D.SRC_BEZEL, 'X1', 'step'))
    stp14 = os.path.join(ROOT, D.VDIR, 'exports', parts.export(D.BEZEL, D.REV, 'step'))
    box = dict(extra[0]['params'])
    box.update(targets=['B13cut'])
    box.pop('body_name', None)
    js_ = os.path.join(TMP, 'bez_id.json')
    json.dump([{"command": "file.insert_step", "params": {"path": stp13, "name": "B13"}},
               {"command": "file.insert_step", "params": {"path": stp13, "name": "B13cut"}},
               {"command": "file.insert_step", "params": {"path": stp14, "name": "B14"}}], open(js_, 'w'))
    sc_ = os.path.join(TMP, 'bez_id.sc')
    cli(['run', js_, '--save', sc_])
    ev0 = json.loads(cli(['eval', sc_]))
    names = [b_['name'] for b_ in ev0['bodies']]
    assert len(names) == 3, names
    n13, n13c, n14 = names
    box['targets'] = [n13c]
    r = run_on([{"command": "solid.box", "params": box},
                {"command": "inspect.interference", "params": {"bodies": [n13c], "against": [n14]}}], 'bez_id_cut', sc_)
    sc2 = os.path.join(TMP, 'bez_id2.sc')
    json.dump([{"command": "solid.box", "params": box}], open(os.path.join(TMP, 'bez_id_cut2.json'), 'w'))
    cli(['run', os.path.join(TMP, 'bez_id_cut2.json'), '--in', sc_, '--save', sc2])
    vol = {b_['name']: b_['volume_mm3'] for b_ in json.loads(cli(['eval', sc2]))['bodies']}
    v13, v13c, v14 = vol[n13], vol[n13c], vol[n14]
    iv = sum(i.get('volume_mm3', 0) for i in r[-1].get('interferences', []))
    check(f'{D.BEZEL} = {D.SRC_BEZEL} minus the jumper exit box (volume)',
          abs(v13c - v14) < 1e-5 * v14 and v13 - v14 > 100 and abs(iv - v14) < 1e-3 * v14,
          f"DESK-0013 {v13:.4f} mm3, cut by BezelLeadNotch here {v13c:.4f} = DESK-0014 {v14:.4f} (difference "
          f"{v13c - v14:+.2e}); the exit removes {v13 - v14:.2f} mm3 (> 0: the cut hits material); the two solids "
          f"overlap {iv:.4f} = DESK-0014's volume (same solid)")
    # base: DESK-0006's commands with exactly the 3 changes
    s15, s06 = VC.segment(cmds, BAS), VC.segment(c2c, parts.fname(D.SRC_BASE))
    a, b = norm_seg(s15, BAS), norm_seg(s06, parts.fname(D.SRC_BASE))
    sm = difflib.SequenceMatcher(a=b, b=a, autojunk=False)
    ops = [(t, [json.loads(x)['params'].get('name') for x in b[i1:i2]], [json.loads(x)['params'].get('name') for x in a[j1:j2]])
           for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal']
    want = {'BasePlugPocket_sk', 'BasePlugPocket', 'BaseChannelLead_sk', 'BaseChannelLead'}
    gone = {n for _, old, _ in ops for n in old if n}
    new = {n for _, _, nw in ops for n in nw if n}
    ok = gone == want and new == {'BasePlugLeadPocket_sk', 'BasePlugLeadPocket', 'BaseLeadSlot'}
    check(f'{D.BASE} script = {D.SRC_BASE} script with the 3 listed changes', ok,
          f"{len(s06)} -> {len(s15)} commands; changed: removed {sorted(gone)}, added {sorted(new)} (the pocket sketch "
          f"line differs only in width {V['usb_w']} -> {D.V2['lead_pkt_w']}; lead gone; slot added); everything else identical")
    for pn in (D.COVER, D.BTNMOD):
        n = parts.fname(pn)
        same_cmd = VC.segment(cmds, n) == VC.segment(c2c, n)
        f2, fd = (os.path.join(ROOT, d, 'exports', parts.export(pn, 'X1', 'stl')) for d in (C.VDIR, D.VDIR))
        same_stl = open(f2, 'rb').read() == open(fd, 'rb').read()
        check(f'{pn} unchanged from v2c', same_cmd and same_stl,
              f"{len(VC.segment(cmds, n))} script commands identical to DESK-9004's; STL byte-identical to "
              f"v2c_bezel-fixed/exports (sha {VV.sha(fd)})")
    check('4 printed parts, no coupon', sorted(b_['name'] for b_ in ev['bodies'] if b_['name'].startswith('DESK-')) ==
          sorted([BEZ, BAS, COV, MOD]), f"{sorted(b_['name'] for b_ in ev['bodies'] if b_['name'].startswith('DESK-'))}")


# ---------------------------------------------------------------------------------------------- the lead
def box_w(name, x, y, z):
    return {"command": "solid.box", "params": {"length": f"{x[1] - x[0]:.4f} mm", "width": f"{y[1] - y[0]:.4f} mm",
            "height": f"{z[1] - z[0]:.4f} mm", "center": [round((x[0] + x[1]) / 2, 4), round((y[0] + y[1]) / 2, 4),
                                                          round((z[0] + z[1]) / 2, 4)],
            "operation": "new", "body_name": name, "name": name}}


def seg_w(name, d, a, b):
    L = math.dist(a, b)
    return VV.cyl_w(name, d, a, L, [(b[i] - a[i]) / L for i in range(3)])


def rect(x, y):
    return [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]


ZDESK = V['foot_dep'] - VV.FOOT_H          # desk plane z (bump-on 2.5 in a 0.8 pocket): -1.7
LANE_X = -9.8                              # -X lane centre in the bezel exit: (-13.6 + -6.0) / 2
T1 = dict(x=(-12.4, -8.4), y=(-21.2, -14.5), z=(-9.45, -6.15))    # flat wire stack between the PCB back and the cover
#    (x outside capacitor C26 at x -8.2 .. -6.2; y below tongue nub T228 at (-11.5, -12.7))
Y2 = (-21.0, -52.3)                        # round bundle down the lane: from past the tab bottom to its axis 0.5 above
#                                            the base bottom (out of the pocket mouth)
SLOT_YC = (D.V2['slot_y0'] + D.V2['slot_y1']) / 2
X4 = -6.5                                  # desk run x in the channel (clear of the flank corner and the USB cable)
ZB = ZDESK + D.BUNDLE_D / 2                # bundle centre on the desk


def lead_route():
    """(commands, body names, path points W) for the lead wire envelope in the assembled pose"""
    cmds = VV.prism_p('lead_t1', rect(T1['x'], T1['y']), T1['z'][0], T1['z'][1] - T1['z'][0])
    p2a = G.p2w((LANE_X, Y2[0], G.USB_ZC))
    p2b = G.p2w((LANE_X, Y2[1], G.USB_ZC))
    p4a = (X4, -12.5, ZB)
    p4b = (X4, SLOT_YC, ZB)
    p5b = (-40.0, SLOT_YC, ZB)
    cmds += [seg_w('lead_t2', D.BUNDLE_D, p2a, p2b), seg_w('lead_t3', D.BUNDLE_D, p2b, p4a),
             seg_w('lead_t4', D.BUNDLE_D, p4a, p4b), seg_w('lead_t5', D.BUNDLE_D, p4b, p5b)]
    return cmds, ['lead_t1', 'lead_t2', 'lead_t3', 'lead_t4', 'lead_t5'], [p2a, p2b, p4a, p4b, p5b]


def plug_cmds():
    """USB-C plug envelope (as verify_v2) + its cable from the pocket mouth along the channel"""
    pe = 6.0
    quad = [(G.USB_P[1], G.USB_ZC - 3.5), (G.USB_P[1], G.USB_ZC + 3.5), (G.Y_PLUG_END, G.USB_ZC + 3.5),
            (G.Y_PLUG_END, G.USB_ZC - 3.5)]
    return [{"command": "sketch.create", "params": {"plane": "YZ", "offset": f"{-pe} mm", "name": "plug_sk"}},
            {"command": "sketch.line", "params": {"points": [[VV.fx(v) for v in G.p2w((0, a, b))[1:]] for a, b in quad],
                                                  "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"distance": f"{2 * pe} mm", "operation": "new",
                                                    "body_name": "plug_env", "name": "PlugEnv"}},
            seg_w('usb_cab', 3.5, (0.0, -14.0, ZDESK + 1.8), (0.0, G.BAR_Y[1] + 5.0, ZDESK + 1.8))]


def housing(n_x, n_z):
    """(w across, t thick) of an n_x x n_z block of Dupont housings + H_CLR play round it"""
    return n_x * D.HOUSING[0] + 2 * D.H_CLR, n_z * D.HOUSING[1] + 2 * D.H_CLR


def lead_checks(ev):
    board = [b['name'] for b in ev['bodies'] if not b['name'].startswith('DESK-') and b['name'] != G.LENS_BODY]
    lc, lnames, pts = lead_route()
    cmds = lc + plug_cmds()
    printed = [BEZ, COV, BAS, MOD]
    # threading blocks down the base pocket, plug out, puck not yet in (only the base matters)
    blocks = {'1x4': housing(4, 1), '2x2': housing(2, 2), '2x6': housing(6, 2), '1x12': housing(12, 1),
              '4x3': housing(3, 4)}
    yt0, yt1 = -18.0, -60.0
    for k, (w, t) in blocks.items():
        cmds += VV.prism_p(f'pkt_{k}', rect((-w / 2, w / 2), (yt1, yt0)), G.USB_ZC - t / 2, t)
    w22, t22 = blocks['2x2']
    xl = -((6.0 + 0.25) + D.V2['lead_pkt_w'] / 2) / 2         # lane centre in the base pocket (plug env + 0.25)
    cmds += VV.prism_p('lane_2x2', rect((xl - w22 / 2, xl + w22 / 2), (yt1, -21.0)), G.USB_ZC - t22 / 2, t22)
    # through the side slot along -X, lying on the desk (base standing on its bump-ons)
    for k in ('1x4', '2x2'):
        w, t = blocks[k]
        cmds.append(box_w(f'slot_{k}', (-45.0, -6.0), (SLOT_YC - w / 2, SLOT_YC + w / 2), (ZDESK, ZDESK + t)))
    cmds += [{"command": "inspect.clearance", "params": {"bodies": lnames, "against": printed + board + ['plug_env', 'usb_cab'],
                                                         "clearance": 1.0, "nearest": 3}},
             {"command": "inspect.interference", "params": {"bodies": lnames, "against": printed + board + ['plug_env', 'usb_cab']}},
             {"command": "inspect.clearance", "params": {"bodies": [f'pkt_{k}' for k in blocks], "against": [BAS],
                                                         "clearance": 1.0, "nearest": 1}},
             {"command": "inspect.clearance", "params": {"bodies": ['lane_2x2'], "against": [BAS, BEZ, COV, 'plug_env'] + board,
                                                         "clearance": 1.0, "nearest": 2}},
             {"command": "inspect.clearance", "params": {"bodies": ['slot_1x4', 'slot_2x2'], "against": [BAS, MOD],
                                                         "clearance": 1.0, "nearest": 2}}]
    r = run_on(cmds, 'lead', SC)
    cl, it, cp, cln, cs = r[-5:]
    m = VV.nearest_map(cl)
    ov = [(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in cl.get('overlaps', [])]
    iv = [(i['a'], i['b'], round(i.get('volume_mm3', 0), 4)) for i in it.get('interferences', [])]
    unc = cl.get('unchecked_count', 0) + len(it.get('unchecked', []) or [])
    gaps = {}
    for nm in lnames:
        best = min(((d, b if a == nm else a) for (a, b), d in m.items() if nm in (a, b)), default=(99, '-'))
        gaps[nm] = (round(best[0], 3), best[1][:30])
    gmin = min(g for g, _ in gaps.values())
    check(f'lead: {D.N_WIRES}-wire bundle (Ø{D.BUNDLE_D}) from the PCB back out through the -X lane, the base pocket, '
          f'the channel and the side slot: free with the USB-C plug in, cover on, module docked',
          not ov and not iv and unc == 0 and gmin >= 0.2,
          f"overlaps {ov}, exact {iv}, unchecked {unc}; nearest per segment {gaps} (>= 0.2); t1 = flat wire stack "
          f"{T1['x'][1] - T1['x'][0]:.1f} x {T1['z'][1] - T1['z'][0]:.1f} between the PCB back and the cover (y_P "
          f"{T1['y'][1]} .. {T1['y'][0]}); t2 Ø{D.BUNDLE_D} at x {LANE_X} down the lane; t3-t5 on the desk "
          f"(z {ZDESK}) in the channel at x {X4}, out through the slot at y {SLOT_YC:.1f}")
    mp = VV.nearest_map(cp)
    res = {}
    for k, (w, t) in blocks.items():
        g = VV.pair(mp, f'pkt_{k}', BAS)
        hit = [o for o in cp.get('overlaps', []) if f'pkt_{k}' in (o['a'], o['b'])]
        res[k] = (round(g, 3) if not hit else -round(sum(o['volume_mm3'] for o in hit), 3))
    ok = all(res[k] >= 0.1 for k in ('1x4', '2x2', '2x6')) and not cp.get('unchecked_count')
    check('threading: Dupont housing blocks pass down the base pocket (plug out, before the puck goes in)', ok,
          f"block (w x t incl. {D.H_CLR} play) -> gap to the base (negative = overlap mm3): "
          f"{ {k: (f'{blocks[k][0]:.1f} x {blocks[k][1]:.1f}', res[k]) for k in blocks} }; pocket {D.V2['lead_pkt_w']} x "
          f"{G.USB_Z1 - G.USB_Z0:.1f}; required 1x4, 2x2 and 2x6 (all 12 ends in one go as 2 rows of 6); 1x12 / 4x3 reported")
    for k in ('1x12', '4x3'):
        info(f'threading block {k} down the pocket', f"{'passes' if res[k] >= 0 else 'does not pass'} ({res[k]}): "
             f"feed such a set in two batches")
    ml = VV.nearest_map(cln)
    gl = min(((d, b if a == 'lane_2x2' else a) for (a, b), d in ml.items() if 'lane_2x2' in (a, b)), default=(99, '-'))
    check('threading with the USB-C plug already in: a 2x2 housing block passes down the -X lane', not cln.get('overlaps')
          and not cln.get('unchecked_count') and gl[0] >= 0.1,
          f"{w22:.1f} x {t22:.1f} block at x {xl:.2f} from past the tab bottom (y_P -21.0) down the pocket: nearest "
          f"{gl[0]:.3f} to {gl[1][:30]}; overlaps {[(o['a'], o['b']) for o in cln.get('overlaps', [])]}")
    ms = VV.nearest_map(cs)
    gs = {k: round(min(VV.pair(ms, f'slot_{k}', BAS), VV.pair(ms, f'slot_{k}', MOD)), 3) for k in ('1x4', '2x2')}
    check('threading: 1x4 and 2x2 housing blocks pass out through the side slot (base on its bump-ons, module docked)',
          not cs.get('overlaps') and not cs.get('unchecked_count') and min(gs.values()) >= 0.1,
          f"lying on the desk, along -X from the channel (x -6) to outside (x -45): gaps {gs}; slot "
          f"{D.V2['slot_y1'] - D.V2['slot_y0']:.1f} wide (y {D.V2['slot_y0']} .. {D.V2['slot_y1']}) x {V['dt_h']} + "
          f"{-ZDESK:.1f} desk gap high")
    # walls round the new cuts (generator numbers; the cuts are boxes / planes)
    foot = min(G.BASE_FEET, key=lambda f: math.hypot(f[0] + 20, f[1] + 14))
    pk_back = ((V['dt_h'] - G.HC) * G.S - G.USB_Z0) / G.C          # pocket back face y at the channel roof
    pk_back0 = ((0.0 - G.HC) * G.S - G.USB_Z0) / G.C               # ... at the base bottom
    walls = {'slot front / front-left foot pocket': D.V2['slot_y0'] - (foot[1] + V['foot_d'] / 2),
             'slot rear / module rail front (rail_y0)': V['rail_y0'] - D.V2['slot_y1'],
             'pocket back face / slot front, at the channel roof (z 5)': D.V2['slot_y0'] - pk_back,
             'pocket side / front foot pocket': abs(foot[0]) - V['foot_d'] / 2 - D.V2['lead_pkt_w'] / 2,
             'base side wall beside the pocket': V['base_w'] / 2 - D.V2['lead_pkt_w'] / 2,
             'bezel exit side / rib (220, 320 deg) in x': G.R_RIB_AX * abs(math.cos(math.radians(220))) - V['rib_d'] / 2
             - D.V2['lead_w'] / 2}
    check('walls round the jumper exit and the side slot >= 0.9 (2 perimeters)', min(walls.values()) >= 0.9,
          ', '.join(f"{k} {v:.2f}" for k, v in walls.items()) + f"; pocket back face at the base bottom y {pk_back0:.2f}")
    ribz = G.RIB_Z1 - V['rib_lead']
    check('jumper exit stays behind the crush ribs and the lens', D.V2['lead_top'] < ribz - 0.4 and D.V2['lead_top'] < G.Z_LENS_BACK - 1.0,
          f"exit roof z_P {D.V2['lead_top']} vs rib lead-in end {ribz:.2f} and lens back {G.Z_LENS_BACK:.2f}: the lens "
          f"seat, ribs and lip are not touched (bezel checks above)")
    arms = [(G.arm_angles(r)[0], r) for r, _ in G.ARMS]
    a_lo = math.degrees(math.atan2(-math.sqrt(G.R_BORE ** 2 - (D.V2['lead_w'] / 2) ** 2), -D.V2['lead_w'] / 2)) % 360
    a_hi = (540 - a_lo) % 360                                      # mirror about -Y

    def overlaps(r0, r1):                                           # arm span [r0, r1] (deg, may pass 360) vs the exit
        return any(max(r0 + k, a_lo - 1) <= min(r1 + k, a_hi + 1) for k in (-360, 0, 360))
    arm_ok = not any(overlaps(r, r + s) for s, r in arms)
    check('jumper exit clear of the snap arms and release holes', arm_ok,
          f"exit spans {a_lo:.1f} .. {a_hi:.1f} deg at the bore (r {G.R_BORE}); arms {[(r, round(r + s, 1)) for s, r in arms]} deg")
    # lead length (INFO): from the SH1.0 header (position on the board unknown: worst case at the far edge, y_P +18)
    p_in = [G.p2w((LANE_X, 18.0, -7.8)), G.p2w((LANE_X, T1['y'][1], -7.8))] + pts
    L_in = sum(math.dist(a, b) for a, b in zip(p_in, p_in[1:])) - math.dist(pts[-2], pts[-1]) + \
        (pts[-2][0] + V['base_w'] / 2)
    L_back = math.dist((-V['base_w'] / 2 - 3, SLOT_YC), (-V['base_w'] / 2 - 3, G.BAR_Y[1] + 5)) + \
        math.dist((-V['base_w'] / 2 - 3, G.BAR_Y[1] + 5), (V['cab_x2'], G.BAR_Y[1] + 5))
    info('lead length needed (estimate)', f"header (worst case, far edge of the board) to the side slot exit ~{L_in:.0f} mm; "
         f"on to the button cable exit behind the bar (x {V['cab_x2']}, y {G.BAR_Y[1]:.0f}) along the left side "
         f"~{L_back:.0f} mm more: ~{L_in + L_back:.0f} mm in all, plus slack (the header position is not in the STEP: NEEDS CHECK)")
    return lc


def main(argv):
    os.makedirs(ISL_CACHE, exist_ok=True)
    for pn in (D.COVER, D.BTNMOD):                       # unchanged STLs: reuse v2c's islands result (sha-checked)
        for ext in ('log', 'sha'):
            src = os.path.join(ISL_V2C, f"isl_{parts.fname(pn)}.{ext}")
            if os.path.exists(src) and not os.path.exists(os.path.join(ISL_CACHE, os.path.basename(src))):
                shutil.copy2(src, ISL_CACHE)
    ev = json.loads(cli(['eval', SC]))
    identity_checks(ev)
    with as_v2d():
        VC.bezel_checks()
    with D.v2d():
        lead_checks(ev)
    with as_v2d():
        VV.main(argv)
    n_chk = [r for r in results if r[1] is not None]
    n_ok = sum(1 for r in n_chk if r[1])
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write(f"# DESK-9005 verify, {cli(['--version']).strip()}\n")
        fh.write(f"# script sha {VV.sha(JS)}, sc sha {VV.sha(SC)}\n")
        for n, ok, d in results:
            fh.write(f"{'INFO' if ok is None else ('PASS' if ok else 'FAIL')}  {n}: {d}\n")
        fh.write(f"{n_ok}/{len(n_chk)} PASS\n")
    print(f"{n_ok}/{len(n_chk)} PASS -> {LOG}")
    return 0 if n_ok == len(n_chk) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
