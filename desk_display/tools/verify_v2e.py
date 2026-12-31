"""Verify desk display v2e (DESK-9006): v2d (DESK-9005) with the lead window into the ballast bore (base DESK-0016).

    python3 desk_display/tools/verify_v2e.py [--no-islands]

1. Every DESK-9002 check (verify_v2.main on the v2e .sc, as verify_v2d runs it), the v2b/v2c bezel checks on DESK-0014
   and v2d's lead checks (the side-slot route still exists in v2e and is checked as v2d checked it).
2. Identity: DESK-0016 script = DESK-0015's (v2d) + the BaseBallastLead cut; DESK-0015 (v2d STEP) cut by the same window
   = DESK-0016 (v2e STEP); the volume drop = window prism cap DESK-0015; DESK-0014 / 0005 / 0008 script segments = v2d's
   and their STLs byte-identical to v2d's.
3. The window: walls to the puck socket seat (>= 1.2) and to every other base cut (tool bodies from the script, the
   window clipped to the material it removes), the connection to the pocket and the bore (overlaps), its open section
   (measured), the flat roof as a print bridge (STL normals), coins stop at the bore front face (y 10).
4. The lead through the bore (route board -> bezel exit -> pocket -> window -> bore tip above the coins -> back face):
   wire-bundle envelope with the plug in, cover on, module docked and the coin stack in; the SH1.0 plug threaded from
   the back face through the bore and window and up the pocket (empty base); tipping with the coins the bore still holds.
Writes desk_display/v2e_ballast-lead/cad/DESK-9006.verify.log ending "N/N PASS".  Run under a memory cap.
"""
import contextlib
import json
import math
import os
import shutil
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
TMP = os.environ.get('DESK_TMP') or tempfile.mkdtemp(prefix='desk_verify2e_')
os.environ['DESK_TMP'] = TMP
os.makedirs(TMP, exist_ok=True)
import numpy as np  # noqa: E402
import parts  # noqa: E402
import board as B  # noqa: E402
import gen_v2 as G  # noqa: E402
import gen_v2d as D  # noqa: E402
import gen_v2e as E  # noqa: E402
import verify_v2 as VV  # noqa: E402
import verify_v2c as VC  # noqa: E402
import verify_v2d as W  # noqa: E402

V = G.V
SC = os.path.join(ROOT, E.VDIR, 'cad', f"{parts.fname(E.ASSY)}.sc")
JS = SC[:-3] + '.json'
LOG = os.path.join(ROOT, E.VDIR, 'cad', 'DESK-9006.verify.log')
ISL_CACHE = os.path.join(ROOT, '.agent-state', '20261227-desk-v2e')
ISL_V2D = os.path.join(ROOT, '.agent-state', '20261226-desk-v2d')
V2D_JS = os.path.join(ROOT, D.VDIR, 'cad', f"{parts.fname(D.ASSY)}.json")
BEZ, BAS = parts.fname(E.BEZEL), parts.fname(E.BASE)
COV, MOD = parts.fname(E.COVER), parts.fname(E.BTNMOD)
B15N = parts.fname(E.SRC_BASE)
check, info, results = W.check, W.info, W.results       # one result list, v2d's dedup / adjust rules
cli, run_on = W.cli, W.run_on


@contextlib.contextmanager
def as_v2e():
    """gen_v2d and verify_v2d globals pointed at the v2e build, so v2d's runners (as_v2d, lead_checks) check v2e"""
    keep_d = (D.VDIR, D.ASSY, D.BASE)
    keep_w = {k: getattr(W, k) for k in ('SC', 'JS', 'LOG', 'ISL_CACHE', 'BAS')}
    try:
        D.VDIR, D.ASSY, D.BASE = E.VDIR, E.ASSY, E.BASE
        W.SC, W.JS, W.LOG, W.ISL_CACHE, W.BAS = SC, JS, os.path.join(TMP, 'verify_v2d_part.log'), ISL_CACHE, BAS
        yield
    finally:
        D.VDIR, D.ASSY, D.BASE = keep_d
        for k, v in keep_w.items():
            setattr(W, k, v)


def load_stl(p):
    d = open(p, 'rb').read()
    n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84 + n * 50], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    return a['v'].astype(float), a['n'].astype(float)


def poly_area(pts):
    return 0.5 * abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])))


def clip_above(poly, z0):
    """the part of a closed (x, z) polygon with z >= z0 (Sutherland-Hodgman against one line)"""
    out = []
    for (xa, za), (xb, zb) in zip(poly, poly[1:] + poly[:1]):
        ina, inb = za >= z0, zb >= z0
        if ina:
            out.append((xa, za))
        if ina != inb:
            t = (z0 - za) / (zb - za)
            out.append((xa + t * (xb - xa), z0))
    return out


# ---------------------------------------------------------------------------------------------- identity
def identity_checks(ev):
    cmds, c2d = json.load(open(JS)), json.load(open(V2D_JS))
    s16, s15 = VC.segment(cmds, BAS), VC.segment(c2d, B15N)
    a, b = W.norm_seg(s16, BAS), W.norm_seg(s15, B15N)
    extra = s16[len(s15):]
    names = [c['params'].get('name') for c in extra]
    check(f'{E.BASE} script = {E.SRC_BASE} script + the lead window cut',
          a[:len(b)] == b and names == ['BaseBallastLead_sk', None, None, 'BaseBallastLead']
          and extra[-1]['params']['operation'] == 'cut',
          f"{len(s15)} commands identical to DESK-0015's (v2d); added {[n for n in names if n]} (sketch, line, finish, "
          f"extrude cut {extra[-1]['params']['distance']} from y {extra[0]['params']['offset']})")
    for pn in (E.BEZEL, E.COVER, E.BTNMOD):
        n = parts.fname(pn)
        same_cmd = VC.segment(cmds, n) == VC.segment(c2d, n)
        f2, fe = (os.path.join(ROOT, d_, 'exports', parts.export(pn, 'X1', 'stl')) for d_ in (D.VDIR, E.VDIR))
        same_stl = open(f2, 'rb').read() == open(fe, 'rb').read()
        check(f'{pn} unchanged from v2d', same_cmd and same_stl,
              f"{len(VC.segment(cmds, n))} script commands identical to DESK-9005's; STL byte-identical to "
              f"v2d_jumper-exit/exports (sha {VV.sha(fe)})")
    got = sorted(b_['name'] for b_ in ev['bodies'] if b_['name'].startswith('DESK-'))
    check('4 printed parts', got == sorted([BEZ, BAS, COV, MOD]), f"{got}")
    return s16


def tool_cmds(seg):
    """the DESK-0016 script segment with every cut made a new tool body T_<name> (the base body is renamed BASE_RAW
    and left uncut): the cuts exactly as the script draws them"""
    out = []
    for c in seg:
        c = json.loads(json.dumps(c).replace(BAS, 'BASE_RAW'))
        p = c['params']
        if c['command'] == 'component.metadata.set':
            continue
        if p.get('operation') == 'cut':
            p.pop('targets', None)
            p['operation'] = 'new'
            p['body_name'] = 'T_' + p['name']
        out.append(c)
    return out


def window_checks(s16):
    """identity by volume, walls, connections, open section, coins (scratch design: both base STEPs + tool bodies)"""
    stp15 = os.path.join(ROOT, D.VDIR, 'exports', parts.export(E.SRC_BASE, 'X1', 'step'))
    stp16 = os.path.join(ROOT, E.VDIR, 'exports', parts.export(E.BASE, E.REV, 'step'))
    js_, sc_ = os.path.join(TMP, 'win_id.json'), os.path.join(TMP, 'win_id.sc')
    json.dump([{"command": "file.insert_step", "params": {"path": stp15, "name": "B15"}},
               {"command": "file.insert_step", "params": {"path": stp16, "name": "B16"}}], open(js_, 'w'))
    cli(['run', js_, '--save', sc_])
    n15, n16 = [b_['name'] for b_ in json.loads(cli(['eval', sc_]))['bodies']]
    others = ['T_BaseSocket', 'T_BaseSocketRecess', 'T_BaseDovetail', 'T_BaseLatchPocket', 'T_BaseLeadSlot'] + \
        [f'T_BaseFoot{i + 1}' for i in range(len(G.BASE_FEET))]
    zb, rb = E.ballast_zc(), V['bal_d'] / 2
    y0w, y1w = E.window_y()
    cmds = tool_cmds(s16)
    cmds += [{"command": "solid.move", "params": {"bodies": ['T_BaseBallastLead'], "translate": [0, 0, 0], "copy": True,
                                                  "body_name": 'WIN_MAT', "name": 'WIN_MAT'}},
             {"command": "solid.combine", "params": {"target": 'WIN_MAT', "tools": [n15], "operation": "intersect",
                                                     "keep_tools": True, "name": 'WIN_MAT_int'}},
             {"command": "solid.move", "params": {"bodies": [n15], "translate": [0, 0, 0], "copy": True,
                                                  "body_name": 'B15CUT', "name": 'B15CUT'}},
             {"command": "solid.combine", "params": {"target": 'B15CUT', "tools": ['T_BaseBallastLead'],
                                                     "operation": "cut", "keep_tools": True, "name": 'B15CUT_cut'}}]
    # coins on the bore bottom (lifted 0.05 off it), front face at y 10.05 / 9.95 / 9.0
    y10 = V['base_back'] - V['bal_len']
    coins = {}
    for d_ in (E.COIN_D, 25.8):
        for yf in (y10 + 0.05, y10 - 0.05, y10 - 1.0):
            nm = f"coin_{d_:.2f}_{yf:.2f}".replace('.', 'p').replace('-', 'm')
            coins[nm] = (d_, yf)
            cmds.append(VV.cyl_w(nm, d_, (0.0, yf, zb - rb + d_ / 2 + 0.05), E.COIN_T, (0, 1, 0)))
    # thin slabs across the window: open section at y 2 (pure window) and at the pocket side (y -5.9)
    slabs = {}
    for yy in (2.0, (y1w - E.V3['lead_win_ovl']) - 0.1):
        nm = f"slab_{yy:.2f}".replace('.', 'p').replace('-', 'm')
        slabs[nm] = yy
        cmds.append(W.box_w(nm, (-14.0, 14.0), (yy - 0.05, yy + 0.05), (zb - rb - 0.5, E.V3['lead_win_ztop'] + 0.5)))
    cmds += [{"command": "inspect.clearance", "params": {"bodies": ['WIN_MAT'], "against": others, "clearance": 6.0,
                                                         "nearest": len(others)}},
             {"command": "inspect.interference", "params": {"bodies": ['T_BaseBallastLead'],
                                                            "against": ['T_BasePlugLeadPocket', 'T_BaseBallast'] + others}},
             {"command": "inspect.interference", "params": {"bodies": ['B15CUT'], "against": [n16]}},
             {"command": "inspect.interference", "params": {"bodies": list(coins) + list(slabs), "against": [n16]}},
             {"command": "inspect.clearance", "params": {"bodies": list(coins), "against": [n16], "clearance": 0.5,
                                                         "nearest": 1}}]
    sc2 = os.path.join(TMP, 'win_id2.sc')
    path = os.path.join(TMP, 'win_chk.json')
    json.dump(cmds, open(path, 'w'))
    out = os.path.join(TMP, 'win_chk_out.json')
    cli(['run', path, '--in', sc_, '--save', sc2, '--results', '--json-out', out])
    r = json.load(open(out))
    cl, itw, itb, itc, clc = r[-5:]
    vol = {b_['name']: b_['volume_mm3'] for b_ in json.loads(cli(['eval', sc2]))['bodies']}
    v15, v16, vcut, vmat = vol[n15], vol[n16], vol['B15CUT'], vol['WIN_MAT']
    ib = sum(i.get('volume_mm3', 0) for i in itb.get('interferences', []))
    check(f'{E.BASE} = {E.SRC_BASE} minus the lead window (volume)',
          abs(vcut - v16) < 1e-5 * v16 and abs(ib - v16) < 1e-3 * v16,
          f"DESK-0015 {v15:.3f} mm3 cut by BaseBallastLead here {vcut:.3f} = DESK-0016 {v16:.3f} (difference "
          f"{vcut - v16:+.2e}); the two solids overlap {ib:.3f} = DESK-0016's volume (same solid)")
    check('volume drop of the new cut = window cap DESK-0015', abs((v15 - v16) - vmat) < 0.01 and vmat > 1000,
          f"drop {v15 - v16:.3f} mm3 = window prism intersected with DESK-0015 {vmat:.3f} mm3 (window prism alone "
          f"{vol['T_BaseBallastLead']:.1f}; the rest was already open: pocket and bore)")
    # walls (clearance from the material the window removes to every other cut)
    m = VV.nearest_map(cl)
    walls = {o: round(VV.pair(m, 'WIN_MAT', o), 3) for o in others}
    hit = [(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in cl.get('overlaps', [])]
    sock = min(walls['T_BaseSocket'], walls['T_BaseSocketRecess'])
    check('wall between the lead window and the puck socket seat >= 1.2', sock >= 1.2 and not hit
          and not cl.get('unchecked_count'),
          f"min distance from the window's removed material to the socket cut {walls['T_BaseSocket']:.3f}, to the "
          f"socket floor recess {walls['T_BaseSocketRecess']:.3f} (both cuts as the script draws them); overlaps {hit}")
    rest = {k: v for k, v in walls.items() if k not in ('T_BaseSocket', 'T_BaseSocketRecess')}
    check('walls between the lead window and the dovetail, latch pocket, side slot and foot pockets >= 0.9 '
          '(those cuts untouched)', min(rest.values()) >= 0.9 and not hit,
          ', '.join(f"{k[2:]} {v:.2f}" for k, v in rest.items()))
    # analytic cross-check of the socket wall (as verify_v2 samples the ballast bore): window surface points outside
    # the pocket slab, distance to the socket cylinder (r puck_r + sock_clr above the seat) and the floor recess
    zp = G.Z_BACK - V['sock_gap']
    prof = E.window_profile()
    dmin, at = 99.0, None
    for i in range(len(prof)):
        (xa, za), (xb, zb_) = prof[i], prof[(i + 1) % len(prof)]
        for k in range(6):
            x, z = xa + (xb - xa) * k / 6, za + (zb_ - za) * k / 6
            for j in range(0, 166):
                y = y0w + (y1w - y0w) * j / 165
                zw = z - G.HC
                yP, zP = G.S * y + G.C * zw, -G.C * y + G.S * zw
                if G.USB_Z0 <= zP <= G.USB_Z1 and abs(x) <= D.V2['lead_pkt_w'] / 2 and yP <= -18.0:
                    continue                                   # inside the pocket slab: open, not a wall
                for R, z0 in ((V['puck_r'] + V['sock_clr'], zp), (V['sock_rec_r'], zp - V['sock_rec_d'])):
                    dd = math.hypot(max(0.0, math.hypot(x, yP) - R), max(0.0, z0 - zP))
                    if dd < dmin:
                        dmin, at = dd, (round(x, 2), round(y, 2), round(z, 2))
    check('socket wall cross-check (sampled on the window surface, puck frame) >= 1.2', dmin >= 1.2,
          f"min sampled distance {dmin:.2f} mm at W {at}; CAD value above {sock:.3f}")
    # connections
    iv = {}
    for i in itw.get('interferences', []):
        o = i['b'] if i['a'] == 'T_BaseBallastLead' else i['a']
        iv[o] = iv.get(o, 0) + i.get('volume_mm3', 0)
    ok = iv.get('T_BasePlugLeadPocket', 0) > 50 and iv.get('T_BaseBallast', 0) > 50 and \
        not any(iv.get(o, 0) > 0 for o in others)
    check('the window connects the USB-C / lead pocket and the ballast bore (and no other cut)', ok,
          f"window overlaps the pocket cut {iv.get('T_BasePlugLeadPocket', 0):.1f} mm3 and the ballast bore cut "
          f"{iv.get('T_BaseBallast', 0):.1f} mm3; other cuts {[(o[2:], round(v_, 3)) for o, v_ in iv.items() if o in others]}")
    # open section
    ic = {}
    for i in itc.get('interferences', []):
        o = i['a'] if i['b'] == n16 else i['b']
        ic[o] = ic.get(o, 0) + i.get('volume_mm3', 0)
    zlo, ztop = zb - rb, E.V3['lead_win_ztop']
    a_prof = poly_area(prof)
    sec = {}
    for nm, yy in slabs.items():
        slab_v = 28.0 * 0.1 * (ztop - zlo + 1.0)
        sec[yy] = (slab_v - ic.get(nm, 0)) / 0.1
    w_chord = 2 * math.sqrt(rb ** 2 - (ztop - zb) ** 2)
    y2 = 2.0
    check('lead window open section (measured) = window profile', abs(sec[y2] - a_prof) < 0.02 * a_prof,
          f"open area across the window at y {y2}: {sec[y2]:.1f} mm2 (thin-slab boolean against DESK-0016) vs the "
          f"profile {a_prof:.1f} mm2: {2 * rb:.1f} wide at the bore axis z {zb}, {ztop - zlo:.1f} high (z {zlo} .. "
          f"{ztop}), roof chord {w_chord:.2f} wide; at y {[k for k in sec if k != y2][0]:.1f} (next to the bore) "
          f"{[v_ for k, v_ in sec.items() if k != y2][0]:.1f} mm2")
    # pocket side: the pocket's back face crosses the window above this z at the window front (y0)
    z_open = G.HC + (G.USB_Z0 + G.C * y0w) / G.S                    # zP = USB_Z0 at y = y0w
    a_open = poly_area(clip_above(prof, z_open))
    info('opening into the pocket', f"at the window front (y {y0w}) the pocket's back face is at z {z_open:.2f}: the "
         f"window is open to the pocket over z {max(z_open, zlo):.1f} .. {ztop} ({a_open:.0f} mm2 seen along Y), and further back "
         f"the pocket face rises through the whole window roof (it meets the roof at y "
         f"{(G.S * (ztop - G.HC) - G.USB_Z0) / G.C:.2f})")
    # coins
    ci = {}
    for i in itc.get('interferences', []):
        o = i['a'] if i['b'] == n16 else i['b']
        if o in coins:
            ci[o] = ci.get(o, 0) + i.get('volume_mm3', 0)
    mc = VV.nearest_map(clc)
    rows, ok = [], not clc.get('unchecked_count')
    for nm, (d_, yf) in coins.items():
        v_ = ci.get(nm, 0.0)
        g = VV.pair(mc, nm, n16)
        if yf > y10:
            ok = ok and v_ == 0.0 and g >= 0.0
            rows.append(f"Ø{d_} front at y {yf:.2f}: free (gap {g:.3f})")
        else:
            ok = ok and v_ > 0.0
            rows.append(f"Ø{d_} front at y {yf:.2f}: overlaps {v_:.3f} mm3 (blocked)")
    check('coins stop at the bore front face y 10 (cannot slide into the window or pocket)', ok,
          '; '.join(rows) + f"; window height {ztop - zlo:.1f} < coin Ø, the coin's top rests on the step face above "
          f"z {ztop}")
    t_free = math.hypot(E.COIN_D, E.COIN_T)
    n_tumble = next(n for n in range(30) if V['bal_len'] - n * E.COIN_T < t_free)
    info('coins turning flat', f"a coin can only turn flat (and then fit under the {w_chord:.1f} wide roof) with "
         f">= {t_free:.2f} mm of free bore length: impossible with {n_tumble} or more coins in the {V['bal_len']} bore "
         f"(the build uses {E.N_COINS}, minimum below), and the tape holds the stack")
    return v15, v16


def roof_checks():
    """the flat window roof as a print bridge (base prints bottom down): downward faces of the DESK-0016 STL"""
    v, n = load_stl(os.path.join(ROOT, E.VDIR, 'exports', parts.export(E.BASE, E.REV, 'stl')))
    tri = v.reshape(-1, 3, 3)
    c = tri.mean(1)
    y0w, y1w = E.window_y()
    zb, rb, ztop = E.ballast_zc(), V['bal_d'] / 2, E.V3['lead_win_ztop']
    inwin = (c[:, 1] > y0w - 1) & (c[:, 1] < y1w + 0.01) & (np.abs(c[:, 0]) < rb + 0.1) & (c[:, 2] > zb - rb - 0.1) \
        & (c[:, 2] < ztop + 0.1)
    down = inwin & (n[:, 2] < -0.7)
    area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    zs = tri[down][:, :, 2]
    xs, ys = tri[down][:, :, 0], tri[down][:, :, 1]
    side = inwin & (np.abs(c[:, 0]) > rb - 1.0) & (c[:, 2] > zb) & (c[:, 2] < ztop - 0.01)
    wall_deg = math.degrees(math.acos(min(1.0, float(np.abs(n[side][:, 2]).max())))) if side.any() else None
    flat = bool(down.any()) and float(zs.max() - zs.min()) < 0.01 and abs(float(zs.mean()) - ztop) < 0.01
    check('lead window roof prints as one flat bridge, held on both long sides (no support)',
          flat and wall_deg is not None and wall_deg >= 80.0,
          f"downward faces (normal z < -0.7) in the window: {int(down.sum())} triangles, {area[down].sum():.1f} mm2, "
          f"all at z {zs.min():.3f} .. {zs.max():.3f}; span x {xs.min():.2f} .. {xs.max():.2f} "
          f"({xs.max() - xs.min():.2f} bridge), y {ys.min():.2f} .. {ys.max():.2f}; the bore walls carrying both long "
          f"edges stand {wall_deg:.1f} deg from horizontal up to the roof (slicer result in docs/plates_slice.log)")


# ---------------------------------------------------------------------------------------------- the lead
def route_pts(d=None):
    """W points of the lead axis: pocket lane -> turn at LEAD_Z -> window -> rise behind the bore front -> bore tip
    -> out of the back face -> down behind the base"""
    d = D.BUNDLE_D if d is None else d
    yP_turn = (E.LEAD_Z - G.S * G.USB_ZC - G.HC) / G.C
    zt = E.tip_z(d)
    yb = V['base_back']
    return [G.p2w((E.LEAD_X, W.Y2[0], G.USB_ZC)), G.p2w((E.LEAD_X, yP_turn, G.USB_ZC)),
            (E.LEAD_X, E.LEAD_RISE_Y, E.LEAD_Z), (0.0, E.LEAD_RISE_Y, zt), (0.0, yb + 12.0, zt), (0.0, yb + 19.0, 14.0)]


def coin_env():
    zb, rb = E.ballast_zc(), V['bal_d'] / 2
    return VV.cyl_w('coin_env', E.COIN_D, (0.0, E.COIN_Y0, zb - rb + E.COIN_D / 2), E.N_COINS * E.COIN_T, (0, 1, 0))


def lead_e_checks(ev):
    board = [b['name'] for b in ev['bodies'] if not b['name'].startswith('DESK-') and b['name'] != G.LENS_BODY]
    printed = [BEZ, COV, BAS, MOD]
    assert E.LEAD_X == W.LANE_X
    pts = route_pts()
    names = ['lead_t1'] + [f'lead_e{i}' for i in range(2, 7)]
    cmds = VV.prism_p('lead_t1', W.rect(W.T1['x'], W.T1['y']), W.T1['z'][0], W.T1['z'][1] - W.T1['z'][0])
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        cmds.append(W.seg_w(names[i + 1], D.BUNDLE_D, a, b))
    p4 = route_pts(2.414)                                           # 4 wires Ø1.0 bunched: enclosing circle 2.414
    cmds.append(W.seg_w('lead4_tip', 2.414, p4[3], p4[4]))
    cmds += W.plug_cmds() + [coin_env()]
    against = printed + board + ['plug_env', 'usb_cab', 'coin_env']
    # SH1.0 plug threaded from the back face (empty base, no coins): bore + window along -Y, then up the pocket
    w, h, dep = (v_ + 2 * E.SH_PLAY for v_ in E.SH_PLUG)
    cmds.append(W.box_w('sh_bore', (-w / 2, w / 2), (-4.0, V['base_back'] + 5.0), (E.LEAD_Z - h / 2, E.LEAD_Z + h / 2)))
    cmds += VV.prism_p('sh_pocket', W.rect((-w / 2, w / 2), (-31.0, -16.0)), G.USB_ZC - h / 2, h)
    cmds += [{"command": "inspect.clearance", "params": {"bodies": names + ['lead4_tip'], "against": against,
                                                         "clearance": 1.0, "nearest": 3}},
             {"command": "inspect.interference", "params": {"bodies": names + ['lead4_tip'], "against": against}},
             {"command": "inspect.clearance", "params": {"bodies": ['sh_bore', 'sh_pocket'], "against": [BAS],
                                                         "clearance": 1.0, "nearest": 1}}]
    r = run_on(cmds, 'lead_e', SC)
    cl, it, cs = r[-3:]
    m = VV.nearest_map(cl)
    ov = [(o['a'], o['b'], round(o['volume_mm3'], 4)) for o in cl.get('overlaps', [])]
    iv = [(i['a'], i['b'], round(i.get('volume_mm3', 0), 4)) for i in it.get('interferences', [])]
    unc = cl.get('unchecked_count', 0) + len(it.get('unchecked', []) or [])
    gaps = {}
    for nm in names + ['lead4_tip']:
        best = min(((dd, b if a == nm else a) for (a, b), dd in m.items() if nm in (a, b)), default=(99, '-'))
        gaps[nm] = (round(best[0], 3), best[1][:30])
    tipseg = ('lead_e4', 'lead_e5')
    g_tip = min(gaps[k][0] for k in tipseg)
    g_rest = min(g for k, (g, _) in gaps.items() if k not in tipseg + ('lead4_tip',))
    check(f'lead through the ballast bore: {D.N_WIRES}-wire bundle (Ø{D.BUNDLE_D}) from the PCB back, down the -X '
          f'lane, through the window, over the {E.N_COINS}-coin stack in the bore tip and out of the back face: free '
          f'with the USB-C plug in, cover on, module docked',
          not ov and not iv and unc == 0 and g_rest >= 0.2 and g_tip >= 0.1,
          f"overlaps {ov}, exact {iv}, unchecked {unc}; nearest per segment {gaps}; >= 0.2 outside the coin zone "
          f"(min {g_rest:.3f}); in the teardrop tip above the coins (e4 rise, e5 run at z {E.tip_z():.2f}) >= 0.1 "
          f"(min {g_tip:.3f}: the Ø{D.BUNDLE_D} round envelope is the 12-wire worst case; real wires flatten into the "
          f"tip: NEEDS PRINT TEST); coins from y {E.COIN_Y0} (lead rises at y {E.LEAD_RISE_Y})")
    check('a 4-wire lead (Ø2.4 bunched) in the bore tip above the coins clears by >= 0.2', gaps['lead4_tip'][0] >= 0.2,
          f"nearest {gaps['lead4_tip']} at z {E.tip_z(2.414):.2f}")
    ms = VV.nearest_map(cs)
    gs = {k: round(VV.pair(ms, k, BAS), 3) for k in ('sh_bore', 'sh_pocket')}
    diag = math.hypot(h, dep)
    zb, rb = E.ballast_zc(), V['bal_d'] / 2
    check('threading: the SH1.0 plug passes from the back face through the bore and window and up the pocket '
          '(empty base, before the coins)', not cs.get('overlaps') and not cs.get('unchecked_count')
          and min(gs.values()) >= 0.1 and diag < min(G.USB_Z1 - G.USB_Z0, E.V3['lead_win_ztop'] - (zb - rb)),
          f"housing {E.SH_PLUG[0]} x {E.SH_PLUG[1]} x {E.SH_PLUG[2]} + {E.SH_PLAY} play: along -Y at z {E.LEAD_Z} gap "
          f"{gs['sh_bore']}, up the pocket (P y -31 .. -16, into the socket) gap {gs['sh_pocket']}; it turns where the "
          f"window meets the pocket: its side-section diagonal {diag:.2f} < pocket thickness {G.USB_Z1 - G.USB_Z0:.1f} "
          f"and window height {E.V3['lead_win_ztop'] - (zb - rb):.1f}")
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:4])) + (V['base_back'] - E.LEAD_RISE_Y)
    hdr = math.dist(G.p2w((E.LEAD_X, 18.0, -7.8)), G.p2w((E.LEAD_X, W.T1['y'][1], -7.8))) + \
        math.dist(G.p2w((E.LEAD_X, W.T1['y'][1], -7.8)), pts[0])
    info('lead length needed (estimate)', f"header (worst case, far edge of the board) to the base back face ~"
         f"{hdr + L:.0f} mm ({hdr:.0f} inside the puck + {L:.0f} through the base); on to the button cable exit behind "
         f"the bar (y {G.BAR_Y[1]:.0f}) ~{G.BAR_Y[1] - V['base_back'] + 30:.0f} mm more (NEEDS CHECK)")


def tipping_checks(ev, v15, v16):
    """verify_v2's tipping model (same constants) with the coin stack moved back to COIN_Y0 and N_COINS coins; the
    printed mass scaled from verify_v2's slicer grams by the solid volume (the window removes base material)"""
    mb = {b['name']: b for b in ev['bodies']}
    zp_w = G.p2w_dir((0, 0, 1))
    pns = (E.BEZEL, E.COVER, E.BASE)
    solid = {p: mb[parts.fname(p)]['volume_mm3'] / 1000 * VV.PLA for p in pns}
    solid_v2d = sum(solid.values()) + (v15 - v16) / 1000 * VV.PLA
    fill = VV.PLATE_G / solid_v2d
    items = [(solid[p] * fill, mb[parts.fname(p)]['center_of_mass'][1], 0) for p in solid]
    bc_ = G.p2w((0, 0, G.Z_PCB_FRONT))
    items.append((VV.BOARD_G, bc_[1], 0))
    items.append((VV.PLUG_G, G.p2w((0, -30, -7.0))[1], 0))
    tap = G.p2w((0, B.ACTIVE_D / 2, G.Z_LENS_FRONT))
    F = [VV.TAP_N * -v for v in zp_w]
    yr = V['tail_end'] - 7.0

    def margin(n, y0):
        extra = [(n * VV.COIN['g'], y0 + n * VV.COIN['t'] / 2, 0)] if n else []
        tot = sum(m_ for m_, _, _ in items + extra)
        yg = sum(m_ * y for m_, y, _ in items + extra) / tot
        Wn = tot / 1000 * 9.81
        restore = Wn * (yr - yg)
        tipm = (tap[2] + VV.FOOT_H) * F[1] + (yr - tap[1]) * F[2]
        return tot, restore / tipm, F[1] / (Wn - F[2])
    y10 = V['base_back'] - V['bal_len']
    tot, f, mu = margin(E.N_COINS, E.COIN_Y0)
    n_min = next((n for n in range(E.N_COINS + 1) if margin(n, E.COIN_Y0)[1] >= 1.5 and margin(n, E.COIN_Y0)[2] <= VV.MU),
                 None)
    f14 = margin(int(V['bal_len'] // VV.COIN['t']), y10)[1]
    check(f'tipping with the lead in the bore: {E.N_COINS} coins from y {E.COIN_Y0} (factor >= 1.5, mu <= {VV.MU})',
          f >= 1.5 and mu <= VV.MU and n_min is not None,
          f"{E.N_COINS} x EUR 2 ({E.N_COINS * VV.COIN['g']:.0f} g): mass {tot:.0f} g, factor {f:.2f}, mu needed "
          f"{mu:.2f}; minimum {n_min} coins with the lead in; (same model, full bore without the lead: factor "
          f"{f14:.2f}, printed mass scaled by fill {fill:.3f} from verify_v2's {VV.PLATE_G:.0f} g)")
    d4 = 2.414                                                     # 4 wires Ø1.0 bunched
    y4 = y10 + d4 + 2 * E.CLR
    n4 = int((V['base_back'] - y4 - E.TAPE_ROOM) // E.COIN_T)
    info('ballast with a lead cut down to 4 wires', f"the lead rises in {d4 + 2 * E.CLR:.1f} instead of "
         f"{E.COIN_Y0 - y10:.1f} mm: coins from y {y4:.2f}, {n4} fit, factor {margin(n4, y4)[1]:.2f}, mu "
         f"{margin(n4, y4)[2]:.2f} (display alone, like the check above; the docked module adds stability)")


def main(argv):
    os.makedirs(ISL_CACHE, exist_ok=True)
    for pn in (E.BEZEL, E.COVER, E.BTNMOD):              # unchanged STLs: reuse v2d's islands result (sha-checked)
        for ext in ('log', 'sha'):
            src = os.path.join(ISL_V2D, f"isl_{parts.fname(pn)}.{ext}")
            if os.path.exists(src) and not os.path.exists(os.path.join(ISL_CACHE, os.path.basename(src))):
                shutil.copy2(src, ISL_CACHE)
    ev = json.loads(cli(['eval', SC]))
    s16 = identity_checks(ev)
    v15, v16 = window_checks(s16)
    roof_checks()
    with as_v2e():
        lead_e_checks(ev)
        tipping_checks(ev, v15, v16)
        with W.as_v2d():
            VC.bezel_checks()
        with D.v2d():
            W.lead_checks(ev)
        with W.as_v2d():
            VV.main(argv)
    n_chk = [r for r in results if r[1] is not None]
    n_ok = sum(1 for r in n_chk if r[1])
    with open(LOG, 'w', encoding='utf-8') as fh:
        fh.write(f"# DESK-9006 verify, {cli(['--version']).strip()}\n")
        fh.write(f"# script sha {VV.sha(JS)}, sc sha {VV.sha(SC)}\n")
        for n, ok, d in results:
            fh.write(f"{'INFO' if ok is None else ('PASS' if ok else 'FAIL')}  {n}: {d}\n")
        fh.write(f"{n_ok}/{len(n_chk)} PASS\n")
    print(f"{n_ok}/{len(n_chk)} PASS -> {LOG}")
    return 0 if n_ok == len(n_chk) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
