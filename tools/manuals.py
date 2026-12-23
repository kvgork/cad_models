#!/usr/bin/env python3
"""Data for the animated assembly manuals (served by tools/serve_docs.py at /manuals).

    python3 tools/manuals.py                  # every guide in GUIDES
    python3 tools/manuals.py GRIP-9032 DESK-9001   # only these assemblies (PN) or guide scripts (path substring)
    python3 tools/manuals.py --list           # the guides and what they make
    python3 tools/manuals.py --force          # re-export every pose even if the cached one is newer than the .sc
    python3 tools/manuals.py --step0-only [PN]   # only put the step-0 picture first in existing manifests

For each build guide that uses tools/build_guide_named.render_step:
  1. runs the guide in record-only mode (BUILD_GUIDE_RECORD): no pictures, one JSON line per step with render_step's
     arguments (placed / new bodies, labels, push arrows, camera, drive commands);
  2. exports the assembly once per distinct pose (the step's drive commands, without its visibility commands) as
     binary glTF with SolidCraft's `file.export` (every body placed and named, mm, Z up after the viewer undoes
     glTF's Y up), with a scratch script run on the .sc (`run --in`, no --save: the .sc is not changed);
  3. tags each glTF mesh node with the build guide's body name (`extras.body`; the guide's names for vendor-STEP bodies
     with the same name carry their occurrence path, which is matched against the glTF node tree);
  4. writes build/manuals/<ASSY>/manifest.json (steps, poses, arrows, cameras, colours).
Step 0 (preparation, tools/prep.py) goes first: when the README's folder has a prep.json with picture mode "render",
its laid-out parts are recorded the same way (prep.record_step0) and put before the guide's own steps; with picture
mode "sortsheet" step 0 is a picture-only step (pose null: the viewer shows docs/build/step0_prep.png). A guide that
fails (desk v1: its .sc does not evaluate on SolidCraft 0.68) keeps its older manifest, with that picture step put first.

Output only goes to build/manuals/ (gitignored, never committed); nothing in the product folders is written.
The whole run is put in its own memory-capped systemd scope (MemoryMax 4G, no swap) unless MANUALS_CAPPED is set.
"""
import glob
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'manuals')
CAP = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemoryHigh=3G', '-p', 'MemorySwapMax=0', '--']

# (guide script, arguments, assembly PN it draws). Every guide here calls build_guide_named.render_step.
GUIDES = [
    ('articulated_finger/tools/build_guide_v3.py', ['named'], 'GRIP-9022'),
    ('articulated_finger/tools/build_guide_v4.py', ['a-named'], 'GRIP-9023'),
    ('articulated_finger/tools/build_guide_v4.py', ['b-named'], 'GRIP-9024'),
    ('articulated_finger/tools/build_guide_v4.py', ['c-named'], 'GRIP-9025'),
    ('articulated_finger/tools/build_guide_v5.py', ['a'], 'GRIP-9027'),
    ('articulated_finger/tools/build_guide_v5.py', ['b'], 'GRIP-9028'),
    ('articulated_finger/tools/build_guide_v5c.py', [], 'GRIP-9029'),
    ('articulated_finger/tools/build_guide_v5d.py', [], 'GRIP-9031'),
    ('articulated_finger/tools/build_guide_v5e.py', [], 'GRIP-9032'),
    ('articulated_finger/tools/build_guide_v5f.py', [], 'GRIP-9036'),
    ('desk_display/tools/build_guide_v1.py', [], 'DESK-9001'),
    ('desk_display/tools/build_guide_v2.py', [], 'DESK-9002'),
    ('strandbeest_gripper/tools/build_guide_v9.py', [], 'GRIP-9026'),
    ('strandbeest_gripper/tools/build_guide_v9b.py', [], 'GRIP-9038'),
    ('fit_coupons/tools/docs_finger_flex.py', ['--steps'], 'GRIP-9037'),   # --steps: R3 render_step pictures only
    ('fit_coupons/tools/docs_strength_coupons.py', ['--steps'], 'GRIP-9039'),   # --steps: test-pose render_step pictures only
]
# render_step guides left out on purpose (their scripts also rewrite README text and other pictures when run, and the
# fit_coupons folder may be in use by another session): they get the README slideshow instead.
NOT_RUN = {
    'fit_coupons/tools/docs_drum_flex.py': 'script also rewrites its README and iso pictures',
    'fit_coupons/tools/docs_finray_pads.py': 'script also renders section pictures',
    'fit_coupons/tools/docs_pivot_flex.py': 'script also rewrites its README and iso pictures',
}
# arrow shape of build_guide_named.push_arrow / arrow_cmds
GAP, ALEN, AHEAD = 3.0, 14.0, 5.0


def _read(p):
    with open(p, encoding='utf-8') as fh:
        return fh.read()


def _write_json(p, obj, indent=1):
    with open(p, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=indent)


def guide_manifests(script, args, pn):
    """Assembly PNs of the existing manifests a guide made (its manifests name the guide), plus its GUIDES pn."""
    out = [pn]
    for mp in sorted(glob.glob(os.path.join(OUT, '*', 'manifest.json'))):
        try:
            with open(mp, encoding='utf-8') as fh:
                man = json.load(fh)
        except (OSError, ValueError):
            continue
        if man.get('guide') == script and man.get('guide_args') == args and man.get('assy') not in out:
            out.append(man['assy'])
    return out


def log(*a):
    print(*a, flush=True)


# ---------- glb ----------

def glb_read(path):
    with open(path, 'rb') as fh:
        b = fh.read()
    magic, ver, total = struct.unpack('<III', b[:12])
    assert magic == 0x46546C67, path
    jl, jt = struct.unpack('<II', b[12:20])
    assert jt == 0x4E4F534A
    js = json.loads(b[20:20 + jl])
    rest = b[20 + jl:]
    return js, rest


def glb_write(path, js, rest):
    j = json.dumps(js, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    body = struct.pack('<II', len(j), 0x4E4F534A) + j + rest
    with open(path + '.tmp', 'wb') as fh:
        fh.write(struct.pack('<III', 0x46546C67, 2, 12 + len(body)) + body)
    os.replace(path + '.tmp', path)


def mesh_nodes(js):
    """[(node index, name, [ancestor names from the root])] for every node with a mesh."""
    parent = {}
    for i, n in enumerate(js['nodes']):
        for c in n.get('children', []):
            parent[c] = i
    out = []
    for i, n in enumerate(js['nodes']):
        if 'mesh' not in n:
            continue
        anc, p = [], parent.get(i)
        while p is not None:
            anc.append(js['nodes'][p].get('name', ''))
            p = parent.get(p)
        out.append((i, n.get('name', ''), anc[::-1]))
    return out


def match_bodies(js, names):
    """Guide body name -> glTF node index. Plain names match a node of that name; a name 'base (a:1/b:1/c:2)' (eval's
    name for a body whose plain name is taken) matches the node named base with the most of a, b, c among its
    ancestors' names. Returns (map, [names not found])."""
    nodes = mesh_nodes(js)
    by_name = {}
    for i, nm, anc in nodes:
        by_name.setdefault(nm, []).append((i, anc))
    got, miss, used = {}, [], set()
    pathed = [n for n in names if n not in by_name and re.match(r'^(.*) \((.+)\)$', n)]
    for n in pathed:
        base, path = re.match(r'^(.*) \((.+)\)$', n).groups()
        segs = [s.rsplit(':', 1)[0] for s in path.split('/')]
        cands = [(sum(any(a.rsplit(':', 1)[0] == s for a in anc) for s in segs), i) for i, anc in by_name.get(base, [])
                 if i not in used]
        if cands:
            got[n] = max(cands)[1]
            used.add(got[n])
        else:
            miss.append(n)
    for n in names:
        if n in got or n in pathed:
            continue
        cands = [i for i, _ in by_name.get(n, []) if i not in used]
        if cands:
            got[n] = cands[0]
            used.add(cands[0])
        else:
            miss.append(n)
    return got, miss


# ---------- pose export ----------

def pose_cmds(drive):
    return [c for c in drive if c.get('command') != 'browser.visibility']


def export_pose(sc, cmds, glb, force):
    """glb of the design after cmds (scratch script, run --in sc without --save). Cached by sc mtime + cmds hash."""
    key = hashlib.sha1(json.dumps([os.path.getmtime(os.path.join(ROOT, sc)), cmds], sort_keys=True).encode()).hexdigest()
    stamp = glb + '.key'
    if not force and os.path.exists(glb) and os.path.exists(stamp) and _read(stamp) == key:
        return False
    with tempfile.TemporaryDirectory() as td:
        s = os.path.join(td, 'pose.json')
        _write_json(s, cmds + [{"command": "file.export", "params": {"path": glb + '.raw.glb', "format": "glb"}}], None)
        r = subprocess.run(['solidcraft-cli', 'run', s, '--in', sc, '--quiet'], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f'pose export failed for {sc}: {r.stderr[-2000:]}')
    os.replace(glb + '.raw.glb', glb)
    with open(stamp, 'w') as fh:
        fh.write(key)
    return True


# ---------- record ----------

def record(script, args):
    slug = re.sub(r'[^a-z0-9]+', '-', (script + ' ' + ' '.join(args)).lower()).strip('-')
    rec = os.path.join(OUT, '_rec', slug + '.jsonl')
    os.makedirs(os.path.dirname(rec), exist_ok=True)
    if os.path.exists(rec):
        os.remove(rec)
    env = dict(os.environ, BUILD_GUIDE_RECORD=rec)
    r = subprocess.run([sys.executable, script, *args], cwd=ROOT, env=env, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f'{script} {args} failed in record mode:\n{r.stderr[-3000:]}')
    if not os.path.exists(rec):
        return []
    with open(rec, encoding='utf-8') as fh:
        return [json.loads(l) for l in fh]


def readme_of(png):
    d = os.path.dirname(png)
    while d and d != '.':
        if os.path.isfile(os.path.join(ROOT, d, 'README.md')):
            return os.path.join(d, 'README.md')
        d = os.path.dirname(d)
    return None


def arrow(bb, d):
    """Tail of the push arrow (build_guide_named.push_arrow, any direction) and the part's travel for the fly-in."""
    c = [(bb['min'][i] + bb['max'][i]) / 2 for i in range(3)]
    half = sum(abs(d[i]) * (bb['max'][i] - bb['min'][i]) / 2 for i in range(3))
    tail = [c[i] - d[i] * (half + GAP + ALEN + AHEAD) for i in range(3)]
    return tail, round(2 * half + GAP + ALEN, 2)


def prep_steps(steps):
    """Step 0 (tools/prep.py, "Preparation (mise en place)") of each assembly the guide draws, recorded the same way;
    goes first in the manifest. Only folders whose prep.json renders its picture (picture.mode "render")."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import prep
    out, seen = [], set()
    for s in steps:
        readme = readme_of(s['out_png'])
        if not readme or (readme, s['sc']) in seen:       # one step 0 per README and assembly the guide draws
            continue
        seen.add((readme, s['sc']))
        with tempfile.TemporaryDirectory() as td:
            rec = os.path.join(td, 'step0.jsonl')
            if prep.record_step0(os.path.dirname(readme), rec, sc=s['sc']):
                with open(rec, encoding='utf-8') as fh:
                    out += [json.loads(l) for l in fh]
    return out


def norm_sc(steps):
    """Guides record sc absolute or repo-relative; normalise so one assembly is one group (else the step-0
    manifest is silently overwritten by the guide's, DESK-9002 2026-12-19)."""
    for s in steps:
        s['sc'] = os.path.normpath(os.path.relpath(s['sc'], ROOT) if os.path.isabs(s['sc']) else s['sc'])
    return steps


def picture_step0(readme, steps):
    """steps with a picture-only step 0 put first, when the README's folder has a prep.json and its step-0 picture
    but no recorded 3D step 0 (picture.mode "sortsheet", or a render-mode folder whose step 0 could not be recorded).
    The viewer shows the picture (pose None) instead of the 3D view for that step."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import prep
    folder = os.path.dirname(readme or '')
    png = os.path.normpath(os.path.join(folder, prep.PIC))
    if not readme or prep.load(folder) is None or not os.path.exists(os.path.join(ROOT, png)):
        return steps
    if steps and os.path.normpath(steps[0]['png']) == png:
        return steps
    return [{'png': png, 'title': prep.TITLE, 'pose': None, 'picture_only': True, 'placed': [], 'new': [],
             'pushes': [], 'camera': None, 'missing': []}] + [s for s in steps if os.path.normpath(s['png']) != png]


def ensure_step0(assy):
    """Put the picture-only step 0 first in an existing manifest (a guide that cannot be re-run, e.g. desk v1 whose
    .sc does not evaluate on the current SolidCraft). True if the manifest now starts with step 0."""
    mp = os.path.join(OUT, assy, 'manifest.json')
    if not os.path.exists(mp):
        return False
    with open(mp, encoding='utf-8') as fh:
        man = json.load(fh)
    new = picture_step0(man.get('readme'), man['steps'])
    if new is not man['steps']:
        man['steps'] = new
        man.setdefault('warnings', []).append('step 0 added as a picture to a manifest the guide could not rebuild')
        _write_json(mp, man)
    import prep
    return bool(man['steps']) and os.path.normpath(man['steps'][0]['png']) == os.path.normpath(
        os.path.join(os.path.dirname(man.get('readme') or ''), prep.PIC))


def build(script, args, force):
    steps = norm_sc(record(script, args))
    steps = norm_sc(prep_steps(steps)) + steps   # step 0 (preparation) first
    if not steps:
        log(f'  {script} {args}: no steps recorded')
        return []
    made = []
    by_sc = {}
    for s in steps:
        by_sc.setdefault(s['sc'], []).append(s)
    for sc, ss in by_sc.items():
        assy = os.path.basename(sc).split('_')[0]
        odir = os.path.join(OUT, assy)
        os.makedirs(odir, exist_ok=True)
        poses, pose_of = [], []
        for s in ss:
            cm = pose_cmds(s['drive'])
            if cm not in poses:
                poses.append(cm)
            pose_of.append(poses.index(cm))
        files, maps, warn = [], [], []
        for k, cm in enumerate(poses):
            glb = os.path.join(odir, f'pose{k}.glb')
            fresh = export_pose(sc, cm, glb, force)
            js, rest = glb_read(glb)
            names = sorted({b for s, p in zip(ss, pose_of) if p == k for b in s['placed'] + s['new']})
            got, miss = match_bodies(js, names)
            warn += [f'pose{k}: no glTF node for body {m!r}' for m in miss]
            changed = False
            for n, i in got.items():
                ex = js['nodes'][i].setdefault('extras', {})
                if ex.get('body') != n:
                    ex['body'] = n
                    changed = True
            if changed:
                glb_write(glb, js, rest)
            files.append({'file': f'pose{k}.glb', 'bytes': os.path.getsize(glb), 'commands': len(cm)})
            maps.append(got)
            log(f'  {assy} pose{k}: {"exported" if fresh else "cached"}, {len(got)}/{len(names)} bodies matched')
        out_steps = []
        for s, p in zip(ss, pose_of):
            bb = s.get('bbox', {})
            pushes = []
            for b, d in s['pushes']:
                tail, travel = arrow(bb[b], d) if b in bb else (None, 20.0)
                pushes.append({'body': b, 'dir': d, 'tail': tail, 'travel': travel})
            out_steps.append({
                'png': s['out_png'], 'title': s['title'], 'pose': p,
                'placed': [b for b in s['placed'] if b not in s['new']],
                'new': [{'body': b, 'label': s['labels'].get(b, b), 'colour': s['colours'][b]} for b in s['new']],
                'pushes': pushes, 'camera': s['camera'],
                'missing': sorted(b for b in s['placed'] + s['new'] if b not in maps[p])})
        readme = readme_of(ss[0]['out_png'])
        out_steps = picture_step0(readme, out_steps)      # sortsheet-mode step 0 (no 3D) first
        man = {'assy': assy, 'sc': sc, 'readme': readme, 'guide': script, 'guide_args': args,
               'poses': files, 'steps': out_steps, 'warnings': warn}
        _write_json(os.path.join(odir, 'manifest.json'), man)
        for w in warn:
            log('  WARNING', assy, w)
        log(f'  {assy}: {len(out_steps)} steps, {len(files)} poses -> build/manuals/{assy}/manifest.json')
        made.append(assy)
    return made


def main(argv):
    if '--list' in argv:
        for s, a, pn in GUIDES:
            print(pn, s, *a)
        for s, why in NOT_RUN.items():
            print(s, '(not run:', why + ')')
        return 0
    if not os.environ.get('MANUALS_CAPPED') and '--no-cap' not in argv:
        cmd = CAP + ['env', 'MANUALS_CAPPED=1', sys.executable, os.path.abspath(__file__), *argv]
        return subprocess.run(cmd, cwd=ROOT).returncode
    force = '--force' in argv
    sel = [a for a in argv if not a.startswith('--')]
    os.makedirs(OUT, exist_ok=True)
    ok, bad, stale = [], [], []
    if '--step0-only' in argv:                       # only put step 0 first in existing manifests (no SolidCraft)
        for script, args, pn in GUIDES:
            for a in guide_manifests(script, args, pn):
                if not sel or a in sel or pn in sel:
                    log(a, 'step 0 first' if ensure_step0(a) else 'NO step 0 (no manifest, prep.json or picture)')
        return 0
    for script, args, pn in GUIDES:
        if sel and not any(x == pn or x in script + ' ' + ' '.join(args) for x in sel):
            continue
        log(f'{script} {" ".join(args)}')
        try:
            made = build(script, args, force)
            ok += made
        except (Exception, SystemExit) as e:         # one broken guide (or prep.render_picture exit) must not stop the others
            log(f'  FAILED: {str(e)[-600:]}')
            bad.append(f'{script} {" ".join(args)}')
            for a in guide_manifests(script, args, pn):     # every assembly manifest this guide made
                if ensure_step0(a):
                    log(f'  {a}: kept the existing (older) manifest, step 0 picture put first')
                    stale.append(a)
                else:
                    log(f'  {a}: no usable manifest to repair (no step 0)')
    log(f'done: {len(ok)} manuals ({", ".join(ok)}); failed: {bad or "none"}'
        + (f'; old manifest kept with step 0 first: {", ".join(stale)}' if stale else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
