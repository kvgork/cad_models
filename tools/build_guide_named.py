"""Build-plan pictures (the standard for every build plan, user 2026-11-30) that name every part (user 2026-11-30, v4b: "make sure every part is named, and if you use the
+Y direction show it on the pictures, ... orientation so that I can actually see what is happening").

Each step picture:
  - camera aimed at the parts that step adds (their bounding box, at the pose the snapshot drives), from a direction
    chosen per step (yaw / pitch, see `cam`), so small pins fill the picture instead of the whole assembly;
  - every part the step adds in its own colour, named in a legend (colour swatch, PN, name, instance; 26 px, no leader
    lines: user 2026-12-06) in a side panel;
    parts already in place grey;
  - an arrow in the part's colour for each push / slide direction;
  - an X / +Y / +Z axis inset seen from the same camera direction (red X, green +Y, blue +Z).

Use: render_step(sc, png, bodies(sc), title, placed, new, labels, pushes, cam(...), drive_cmds) per step;
example: articulated_finger/tools/build_guide_v4.py (steps_b_named / main_b_named).

Labels are placed from the rendered picture itself (the pixels of each part's colour), so no camera model is needed.

Record-only mode (for the animated manuals, tools/manuals.py): with BUILD_GUIDE_RECORD=<file.jsonl> set, render_step
renders nothing and writes no picture; it appends one JSON line per step with its arguments (and the colours it would
use) to that file. Without the variable the pictures are made exactly as before. The arguments groups / substeps /
moves / hardware only go into that record (move-with groups, authored sub-steps, 3D-only fly-in directions, fasteners
drawn by the viewer): they never change a picture.
"""
import colorsys
import json
import math
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# part colours (distinct hues: the labeller finds each part by its hue)
PALETTE = ['#e8761a', '#1f9fd8', '#d62fa8', '#e6c019', '#2fb36b', '#8a5cf0', '#e0403a', '#16b8b0']
AXES = (('+X', [1, 0, 0], '#d62728'), ('+Y', [0, 1, 0], '#2ca02c'), ('+Z', [0, 0, 1], '#1f63d8'))
W, H, PANEL, INSET = 1100, 760, 420, 210
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def cam(target, yaw_deg, pitch_deg, distance):
    """SolidCraft snapshot camera. yaw 0: looking from -Y; yaw 90: from -X; yaw 180: from +Y; yaw -90: from +X.
    pitch > 0 looks down from above."""
    return {"target": [round(v, 2) for v in target], "yaw": math.radians(yaw_deg), "pitch": math.radians(pitch_deg),
            "distance": round(distance, 1)}


def arrow_cmds(name, tail, d, length=14.0, head=5.0, shaft_d=1.6, head_d=4.5):
    tip0 = [tail[i] + length * d[i] for i in range(3)]
    return [{"command": "solid.cylinder", "params": {"diameter": f"{shaft_d} mm", "height": f"{length} mm",
                                                      "base": [round(v, 3) for v in tail], "axis": d,
                                                      "operation": "new", "body_name": name, "name": name}},
            {"command": "solid.cone", "params": {"diameter": f"{head_d} mm", "top_diameter": "0 mm",
                                                  "height": f"{head} mm", "base": [round(v, 3) for v in tip0],
                                                  "axis": d, "operation": "new", "body_name": name + "_h",
                                                  "name": name + "_h"}}]


def push_arrow(bb, d, gap=3.0, length=14.0, head=5.0):
    """Arrow pointing along d (unit axis vector) that ends `gap` before the part's bbox, centred on it."""
    c = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
    ax = [abs(v) for v in d].index(1)
    half = (bb['max'][ax] - bb['min'][ax]) / 2
    tail = list(c)
    tail[ax] = c[ax] - d[ax] * (half + gap + length + head)
    return tail


def bodies(sc):
    out = subprocess.run(['solidcraft-cli', 'eval', sc], capture_output=True, text=True, check=True, cwd=ROOT)
    return {b['name']: b['bbox'] for b in json.loads(out.stdout)['bodies']}


def _union(bbs):
    lo = [min(b['min'][i] for b in bbs) for i in range(3)]
    hi = [max(b['max'][i] for b in bbs) for i in range(3)]
    return {'min': lo, 'max': hi}


def _hue(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)[0] * 360


def _mask(img, hexc, tol=11.0):
    a = np.asarray(img.convert('RGB')).astype(float) / 255
    mx, mn = a.max(2), a.min(2)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    dh = np.abs((h - _hue(hexc) + 180) % 360 - 180)
    return (dh < tol) & (s > 0.35) & (mx > 0.18)


def _record(**step):
    """Record-only mode: one JSON line per step (no snapshot, no picture written)."""
    with open(os.environ['BUILD_GUIDE_RECORD'], 'a', encoding='utf-8') as fh:
        fh.write(json.dumps(step) + '\n')


def _record_extra(groups, substeps, moves, vis):
    """The record-only arguments, checked: every body named must be drawn in the step."""
    out = {}
    if groups:
        out['groups'] = {k: list(v) for k, v in groups.items() if v}
    if substeps:
        out['substeps'] = [list(g) for g in substeps if g]
    if moves:
        out['moves'] = [[b, list(d)] for b, d in moves]
    named = list(out.get('groups', {})) + [b for v in out.get('groups', {}).values() for b in v] + \
        [b for g in out.get('substeps', []) for b in g] + [b for b, _ in out.get('moves', [])]
    bad = sorted({b for b in named if b not in vis})
    if bad:
        raise ValueError(f'render_step: groups/substeps/moves name bodies not drawn in this step: {bad}')
    return out


HW_KINDS = ('button', 'cap', 'pan', 'pt', 'nut', 'washer', 'dowel', 'insert')


def _record_hardware(hardware, vis):
    """Record-only fasteners for the 3D viewer (drawn there from kind + size, never in the picture), checked.
    Each item: {kind, d, l, at: [x, y, z], axis: [dx, dy, dz]} plus optional head ('cap', 'button', ...: the head shape
    when it differs from the kind), substep (items with the same value are one sub-step; default kind + size), label,
    bom (a text that picks the item's line in fasteners.json, e.g. 'M3×10 socket head'), host ([bodies it fastens]:
    the viewer keeps it on in later steps that draw all of them).
    at = the seat: a screw's head underside, a nut's or washer's face against the part, a dowel's or insert's outer end
    face; axis = the direction it moves going in (head to tip). Head, nut and washer lie behind `at`, shank ahead."""
    out = []
    for k, h in enumerate(hardware or ()):
        h = dict(h)
        miss = [f for f in ('kind', 'd', 'at', 'axis') if f not in h]
        if miss:
            raise ValueError(f'render_step: hardware item {k} lacks {miss}: {h}')
        if h['kind'] not in HW_KINDS:
            raise ValueError(f'render_step: hardware item {k} kind {h["kind"]!r} not in {HW_KINDS}')
        if h['kind'] not in ('nut', 'washer') and not h.get('l'):
            raise ValueError(f'render_step: hardware item {k} ({h["kind"]}) needs a length l')
        at, ax = [float(v) for v in h['at']], [float(v) for v in h['axis']]
        n = math.sqrt(sum(v * v for v in ax))
        if len(at) != 3 or len(ax) != 3 or abs(n - 1) > 1e-6:
            raise ValueError(f'render_step: hardware item {k}: at needs 3 numbers, axis a unit vector: {h}')
        bad = [b for b in h.get('host', ()) if b not in vis]
        if bad:
            raise ValueError(f'render_step: hardware item {k} host bodies not drawn in this step: {bad}')
        h.update(at=[round(v, 4) for v in at], axis=[round(v, 6) for v in ax], d=float(h['d']),
                 l=float(h['l']) if h.get('l') else None, host=list(h.get('host', ())))
        out.append(h)
    return {'hardware': out} if out else {}


def carried(members, pushes):
    """groups for a sub-assembly made earlier (a bench step) that goes in now: its one pushed member leads, the other
    members follow. {} if not exactly one member is pushed."""
    led = [b for b, _ in pushes if b in members]
    return {led[0]: [m for m in members if m != led[0]]} if len(led) == 1 else {}


def _snap(sc, cmds, out, camera, colours, w, h, extra=()):
    if os.environ.get('BUILD_GUIDE_RECORD'):
        raise RuntimeError('build_guide_named: snapshot called in record-only mode (BUILD_GUIDE_RECORD set)')
    with tempfile.TemporaryDirectory() as td:
        s = os.path.join(td, 's.json')
        json.dump(cmds, open(s, 'w'))
        args = ['solidcraft-cli', 'snapshot', s, '--in', sc, '--out', out, '--camera', json.dumps(camera),
                '--no-grid', '--no-axes', '--width', str(w), '--height', str(h), *extra]
        for b, col in colours.items():
            args += ['--body', f'{b}:color={col}']
        subprocess.run(args, check=True, stdout=subprocess.DEVNULL, cwd=ROOT)


def axis_inset(sc, allb, camera, out):
    """The three axes alone, seen from the step's camera direction; labelled at their tips."""
    cmds = [{"command": "browser.visibility", "params": {"visible": False, "items": allb}},
            {"command": "component.activate", "params": {"component": 0}}]
    col = {}
    for nm, d, c in AXES:
        b = 'AX_' + nm.strip('+')
        cmds += arrow_cmds(b, [0, 0, 0], d, length=22, head=8, shaft_d=2.4, head_d=6.5)
        col[b] = col[b + '_h'] = c
    cm = dict(camera, target=[0, 0, 0], distance=105.0)
    _snap(sc, cmds, out, cm, col, INSET, INSET, ('--transparent',))
    img = Image.open(out).convert('RGBA')
    dr = ImageDraw.Draw(img)
    fnt = ImageFont.truetype(FONT_B, 20)
    cx = cy = INSET / 2
    for nm, _, c in AXES:
        ys, xs = np.nonzero(_mask(img, c, 14))
        if not len(xs):
            continue                       # axis points at the camera: the other two show its direction
        k = np.argmax((xs - cx) ** 2 + (ys - cy) ** 2)
        x, y = xs[k], ys[k]
        ux, uy = x - cx, y - cy
        n = math.hypot(ux, uy) or 1
        tx, ty = x + 14 * ux / n - 10, y + 14 * uy / n - 11
        dr.text((min(max(tx, 2), INSET - 34), min(max(ty, 2), INSET - 24)), nm, fill=c, font=fnt)
    img.save(out)
    return img


def render_step(sc, out_png, allb, title, placed, new, labels, pushes, camera, drive=(), leaders=False, legend_font=26,
                helpers=(), groups=None, substeps=None, moves=(), hardware=()):
    """placed: bodies already in place (grey); new: bodies added now (each its own colour, labelled);
    labels: {body: text}; pushes: [(body, unit axis vector)] -> an arrow in the body's colour.
    Default (user 2026-12-06: "make default"): legend only (colour swatch + text, 26 px), no lines from the parts;
    leaders=True draws the old leader lines. The side panel widens to fit the longest legend line.
    helpers: bodies the drive commands create (in allb for their bbox, left out of the axis inset, which has no drive).
    Record-only (animated manual, tools/manuals.py; the picture is the same with or without them):
      groups: {leader body: [follower bodies]}: a sub-assembly that goes in as one. Followers take the leader's fly-in
        offset in the 3D viewer (grey if placed, own colour if new). The leader needs a push or a move.
      substeps: [[bodies], ...]: the build order of the new bodies inside the step (authored sub-steps); new bodies not
        listed follow as automatic sub-steps (same PN + same push direction = one sub-step).
      moves: [(body, unit axis vector)]: a fly-in direction for the 3D viewer only (no arrow in the picture), e.g. a
        group leader that the picture shows without an arrow.
      hardware: [{kind, d, l, at, axis, ...}]: screws, nuts, washers, dowels, inserts drawn by the 3D viewer from kind
        + size (illustrative), inserted along their axis as their own sub-steps (see _record_hardware). Positions
        come from the generator's constants, never guessed."""
    vis = set(placed) | set(new)
    hide = [b for b in allb if b not in vis]
    colours = {b: PALETTE[i % len(PALETTE)] for i, b in enumerate(new)}
    if os.environ.get('BUILD_GUIDE_RECORD'):
        _record(sc=sc, out_png=out_png, title=title, placed=list(placed), new=list(new),
                labels={b: labels[b] for b in new}, pushes=[[b, list(d)] for b, d in pushes], camera=camera,
                drive=list(drive), colours=colours, bbox={b: allb[b] for b in vis if b in allb},
                **_record_extra(groups, substeps, moves, vis), **_record_hardware(hardware, vis))
        print(out_png, '(recorded)')
        return
    cmds = list(drive)
    if hide:
        cmds.append({"command": "browser.visibility", "params": {"visible": False, "items": hide}})
    cmds.append({"command": "component.activate", "params": {"component": 0}})
    acol = {}
    for i, (b, d) in enumerate(pushes):
        nm = f'ARROW_{i}'
        cmds += arrow_cmds(nm, push_arrow(allb[b], d), d)
        acol[nm] = acol[nm + '_h'] = colours[b]
    with tempfile.TemporaryDirectory() as td:
        main = os.path.join(td, 'm.png')
        _snap(sc, cmds, main, camera, {**colours, **acol}, W, H)
        inset = axis_inset(sc, [b for b in allb if b not in helpers], camera, os.path.join(td, 'ax.png'))
        img = Image.open(main).convert('RGB')
        fl = ImageFont.truetype(FONT, legend_font)
        lh = int(legend_font * 1.25)
        sw = max(20, int(legend_font * 1.2))
        tw = max([fl.getlength(t) for b in new for t in (labels[b] + '  (behind)').split('\n')] or [0])
        panel = max(PANEL, int(tw) + sw + 50)
        canvas = Image.new('RGB', (W + panel, H), (250, 250, 252))
        canvas.paste(img, (0, 0))
        canvas.paste(inset, (6, H - INSET - 6), inset)
        dr = ImageDraw.Draw(canvas)
        ft, fs = ImageFont.truetype(FONT_B, 24), ImageFont.truetype(FONT, 14)
        dr.text((16, 12), title, fill=(20, 20, 30), font=ft)
        dr.text((16, H - INSET - 28), 'axes (same view):', fill=(60, 60, 70), font=fs)
        # labels: centroid of each part's colour (its arrow included) -> panel row, sorted by height in the picture
        rows = []
        for b in new:
            ys, xs = np.nonzero(_mask(img, colours[b]))
            rows.append((float(ys.mean()) if len(ys) else 1e9, b, (float(xs.mean()), float(ys.mean())) if len(ys) else None))
        rows.sort()
        y0 = 70
        nl = [labels[b].count('\n') + 1 for _, b, _ in rows]
        step = max(max(nl or [1]) * lh + 12, min(80 * legend_font // 17, (H - 120) // max(1, len(rows))))
        for k, (_, b, pt) in enumerate(rows):
            ly = y0 + k * step
            col = colours[b]
            dr.rectangle((W + 14, ly, W + 14 + sw, ly + sw), fill=col, outline=(40, 40, 40))
            txt = labels[b] + ('' if pt else '  (behind)')
            yy = ly - 2
            for line in txt.split('\n'):
                dr.text((W + sw + 24, yy), line, fill=(20, 20, 30), font=fl)
                yy += lh
            if pt and leaders:
                dr.line((pt[0], pt[1], W + 12, ly + 10), fill=col, width=3)
                dr.ellipse((pt[0] - 6, pt[1] - 6, pt[0] + 6, pt[1] + 6), outline=(20, 20, 20), fill=col, width=2)
        canvas.save(os.path.join(ROOT, out_png))
    print(out_png)
