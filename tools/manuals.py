#!/usr/bin/env python3
"""Data for the animated assembly manuals (served by tools/serve_docs.py at /manuals).

    python3 tools/manuals.py                  # every guide in GUIDES
    python3 tools/manuals.py GRIP-9032 DESK-9001   # only these assemblies (PN) or guide scripts (path substring)
    python3 tools/manuals.py --list           # the guides and what they make
    python3 tools/manuals.py --force          # re-export every pose even if the cached one is newer than the .sc
    python3 tools/manuals.py --step0-only [PN]   # only put the step-0 picture first in existing manifests
    python3 tools/manuals.py --hw-check [PN]     # placed fasteners (3D) vs fasteners.json totals; INFO = not placed
    python3 tools/manuals.py --check [--info] [PN]   # drift: README pictures vs manifest both ways, manifest older than
                                                 # guide/.sc/prep.json, parts-box sums vs print list + fasteners.json,
                                                 # title numbers vs README numbers (FAIL/WARN/INFO; no SolidCraft)

For each build guide that uses tools/build_guide_named.render_step:
  1. runs the guide in record-only mode (BUILD_GUIDE_RECORD): no pictures, one JSON line per step with render_step's
     arguments (placed / new bodies, labels, push arrows, camera, drive commands);
  2. exports the assembly once per distinct pose (the step's drive commands, without its visibility commands) as
     binary glTF with SolidCraft's `file.export` (every body placed and named, mm, Z up after the viewer undoes
     glTF's Y up), with a scratch script run on the .sc (`run --in`, no --save: the .sc is not changed);
  3. tags each glTF mesh node with the build guide's body name (`extras.body`; the guide's names for vendor-STEP bodies
     with the same name carry their occurrence path, which is matched against the glTF node tree);
  4. writes build/manuals/<ASSY>/manifest.json (steps, poses, arrows, cameras, colours).
Fasteners (render_step hardware=[...], record-only) go into the manifest with their drawing sizes (base/ SOURCE.md
where base/ has the kind and size, else generic proportions: illustrative) and a tool (hex key size from SOURCE.md, else
the guide's per-item 'tool' hint naming its source, else '?'); hw_prev carries them into later steps that draw their host bodies. Every step also gets the tools
for its new LIB bodies of a known kind (not for bodies re-listed from an earlier step: those get new[k].from_step, shown
as "from step N" in the parts box). `--hw-check` compares the placed totals with fasteners.json.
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
    ('articulated_finger/tools/build_guide_v5g.py', [], 'GRIP-9041'),
    ('desk_display/tools/build_guide_v1.py', [], 'DESK-9001'),
    ('desk_display/tools/build_guide_v2.py', [], 'DESK-9002'),
    ('desk_display/tools/build_guide_v2b.py', [], 'DESK-9003'),
    ('desk_display/tools/build_guide_v2c.py', [], 'DESK-9004'),
    ('desk_display/tools/build_guide_v2d.py', [], 'DESK-9005'),
    ('desk_display/tools/build_guide_v2e.py', [], 'DESK-9006'),
    ('desk_display/tools/build_guide_v2f.py', [], 'DESK-9007'),
    ('desk_display/tools/build_guide_v2g.py', [], 'DESK-9008'),
    ('desk_display/tools/build_guide_v2h.py', [], 'DESK-9009'),
    ('strandbeest_gripper/tools/build_guide_v9.py', [], 'GRIP-9026'),
    ('strandbeest_gripper/tools/build_guide_v9b.py', [], 'GRIP-9038'),
    ('strandbeest_gripper/tools/build_guide_v10_pads.py', [], 'GRIP-9042'),
    ('fit_coupons/tools/docs_finger_flex.py', ['--steps'], 'GRIP-9037'),   # --steps: R3 render_step pictures only
    ('fit_coupons/tools/docs_strength_coupons.py', ['--steps'], 'GRIP-9039'),   # --steps: test-pose render_step pictures only
    ('fit_coupons/tools/docs_dropin_flex.py', ['--steps'], 'GRIP-9040'),   # --steps: build / test render_step pictures only
    ('phone_holder/tools/build_guide_v1.py', [], 'PHON-9001'),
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


def step_extras(st, rec):
    """Copy the record-only move-with groups and authored sub-steps into the manifest step st; return warnings.
    groups {leader: [followers]}: followers take the leader's fly-in offset in the viewer. substeps [[new bodies]]:
    the authored order of the new bodies (the viewer adds automatic sub-steps for new bodies not listed)."""
    warn, name = [], os.path.basename(rec['out_png'])
    drawn = set(st['placed']) | {n['body'] for n in st['new']}
    moving = {p['body'] for p in st['pushes']}
    groups = {}
    for lead, fol in (rec.get('groups') or {}).items():
        if lead not in moving:
            warn.append(f'{name}: group leader {lead!r} has no push or move: its group cannot move')
        fol = [b for b in fol if b != lead]
        bad = [b for b in [lead] + fol if b not in drawn]
        if bad:
            warn.append(f'{name}: group bodies not drawn in the step: {bad}')
        groups[lead] = [b for b in fol if b in drawn]
    led = [b for v in groups.values() for b in v]
    if len(led) != len(set(led)):
        warn.append(f'{name}: a body follows two group leaders')
    if groups:
        st['groups'] = groups
    if rec.get('substeps'):
        new = [n['body'] for n in st['new']]
        subs = [[b for b in g if b in new] for g in rec['substeps']]
        flat = [b for g in subs for b in g]
        if len(flat) != len(set(flat)):
            warn.append(f'{name}: a body is in two authored sub-steps')
        if any(len(g) != len(r) for g, r in zip(subs, rec['substeps'])):
            warn.append(f'{name}: authored sub-steps name bodies that are not new in the step')
        st['substeps'] = [g for g in subs if g]
    return warn


# ---------- fasteners drawn by the viewer (render_step hardware=[...]) ----------

BASE = os.path.join(ROOT, 'base')
# base/ folder prefix -> viewer kind; the size is the folder's m<d> / d<d> / k<10 d> suffix (own models, SOURCE.md)
BASE_KINDS = (('iso7380_screw-m', 'button'), ('ejot_pt-screw-k', 'pt'), ('iso4032_nut-m', 'nut'),
              ('iso7089_washer-m', 'washer'), ('iso8734_dowel-pin-d', 'dowel'))
STD = {'button': 'ISO 7380 button head', 'cap': 'ISO 4762 socket head', 'pan': 'pan head', 'pt': 'self-tapping',
       'nut': 'ISO 4032 hex nut', 'washer': 'ISO 7089 washer', 'dowel': 'dowel pin', 'insert': 'heat-set insert'}
# drawing proportions (x d) where base/ has no model: illustrative only, marked 'generic' in the manifest
GENERIC = {'cap': dict(dk=1.83, k=1.0, s=0.83), 'button': dict(dk=1.75, k=0.55, s=0.65), 'pan': dict(dk=1.9, k=0.65),
           'pt': dict(dk=2.0, k=0.72), 'nut': dict(s=1.83, m=0.8), 'washer': dict(d2=2.3, h=0.17),
           'dowel': dict(c=0.15), 'insert': dict(od=1.55)}
_BASE_CACHE = {}


def base_hardware():
    """{(kind, d): {dims..., src, unverified: [keys]}} and {LIB PN: (kind, d)} from base/*/SOURCE.md (the dimension
    lines '- `name`: k v, k v' and the PN table)."""
    if _BASE_CACHE:
        return _BASE_CACHE['dims'], _BASE_CACHE['pn']
    dims, pns = {}, {}
    for folder in sorted(os.listdir(BASE)) if os.path.isdir(BASE) else []:
        kind = next((k for pre, k in BASE_KINDS if folder.startswith(pre)), None)
        src = os.path.join(BASE, folder, 'SOURCE.md')
        if not kind or not os.path.isfile(src):
            continue
        txt = _read(src)
        size = re.search(r'(\d+)$', folder).group(1)
        d = int(size) / 10 if kind == 'pt' else float(size)
        names = {}
        for m in re.finditer(r'^- `([a-z0-9-]+)`: (.+)$', txt, re.M):
            kv = dict(re.findall(r'([a-z0-9]+) ([\d.]+)', m.group(2)))
            names[m.group(1)] = {k: float(v) for k, v in kv.items()}
        for m in re.finditer(r'^\| (LIB-\d{4}) \| ([a-z0-9-]+) \|', txt, re.M):
            pns[m.group(1)] = (kind, d, names.get(m.group(2), {}).get('l'))
        if not names:
            continue
        first = next(iter(names.values()))
        ent = {k: v for k, v in first.items() if k not in ('d', 'l')}
        unv = []
        if kind == 'button' and re.search(r'socket s [\d.]+ \(U', txt):
            unv.append('hexs')
        ent.update(src=os.path.relpath(src, ROOT), unverified=unv)
        dims[(kind, d)] = ent
    _BASE_CACHE.update(dims=dims, pn=pns)
    return dims, pns


def hw_dims(kind, d, head=None):
    """Drawing sizes for one item: from base/ SOURCE.md when it has the kind and size, else GENERIC x d."""
    dims, _ = base_hardware()
    b = dims.get((kind, float(d)))
    if b:
        out = dict(b)
        if kind == 'button':
            out = dict(dk=b['dk'], k=b['k'], s=b.get('hexs') or None, src=b['src'], unverified=b['unverified'])
        elif kind == 'pt':
            out = dict(dk=b['dk'], k=b['k'], src=b['src'], unverified=[])
        elif kind == 'nut':
            out = dict(s=b['s'], m=b['m'], src=b['src'], unverified=[])
        elif kind == 'washer':
            out = dict(d2=b['d2'], h=b['h'], src=b['src'], unverified=[])
        return out
    g = GENERIC[head if head in GENERIC and kind not in ('nut', 'washer', 'dowel', 'insert') else kind]
    return dict({k: round(v * float(d), 2) for k, v in g.items()}, src='generic proportions (no base/ model)', generic=True)


def hw_tool(kind, d, dims, head=None):
    """Tool for one item, from its kind and the base/ sizes; '?' where the repo has no verified size."""
    h = head or kind
    m = f'M{d:g}'
    if kind in ('button', 'cap') and h in ('button', 'cap'):
        s = dims.get('s')
        if s and not dims.get('generic'):
            return f'hex key {s:g} mm ({m} {STD[kind]}' + (', size unverified)' if 'hexs' in dims.get('unverified', []) else ')')
        return f'hex key ? ({m} {STD[kind]})'
    if kind in ('pan', 'pt') or h == 'pan':
        return f'screwdriver ? ({m} {STD[kind]})'
    if kind == 'nut':
        s = dims.get('s')
        return (f'spanner / nut driver {s:g} mm ({m} nut)' if s and not dims.get('generic') else
                f'spanner / nut driver ? ({m} nut)') + ' or pliers'
    if kind == 'dowel':
        return f'vise or clamp to press D{d:g} dowels'
    if kind == 'insert':
        return f'soldering iron with an {m} insert tip'
    return None


def step_hardware(st, rec, k_step):
    """Copy render_step's hardware into the manifest step: id, sizes, tool, sub-step key, fly-in travel."""
    out = []
    for k, h in enumerate(rec.get('hardware') or []):
        dm = hw_dims(h['kind'], h['d'], h.get('head'))
        name = f"M{h['d']:g}" + (f"×{h['l']:g}" if h.get('l') and h['kind'] not in ('dowel', 'insert') else '')
        if h['kind'] == 'dowel':
            name = f"D{h['d']:g}×{h['l']:g}"
        lab = h.get('label') or f"{name} {STD[h['kind']]}"
        out.append({'id': f's{k_step}h{k}', 'kind': h['kind'], 'head': h.get('head') or h['kind'], 'd': h['d'],
                    'l': h.get('l'), 'at': h['at'], 'axis': h['axis'], 'label': lab, 'name': f"{name} {STD[h['kind']]}",
                    'bom': h.get('bom'), 'host': h.get('host', []),
                    'sub': h.get('substep') or f"{h['kind']}|{h['d']}|{h.get('l')}",
                    'travel': round(max(12.0, (h.get('l') or 0) + 8.0), 2), 'dims': dm,
                    'tool': tool_with_hint(hw_tool(h['kind'], h['d'], dm, h.get('head')), h.get('tool'))})
    if out:
        st['hardware'] = out


def tool_with_hint(tool, hint):
    """base/ SOURCE.md sizes win; a guide's explicit per-item tool hint (render_step hardware 'tool', which names its
    source: the README step 0 tools line or a generator constant) replaces a tool whose size is unknown ('?'). Without a
    hint the '?' stays: never a silent guess."""
    return hint if hint and (tool is None or '?' in tool) else tool


# a step that is an alternative to the one before ("1b  Or: ... onto the tester"): its parts are collected for that
# path too, so its re-listed bodies are not "from step N"
ALT_RE = re.compile(r'^\s*(?:step\s*)?\d+[a-z]?\.?\s+or\b', re.I)


# the step number at the start of a title: '10  Module …', 'Step 0: …', '4b. …', 'R3 step 1: …', 'Steps 2–6: …'
NUM_RE = re.compile(r'^\s*(?:R\d+\s+)?(?:steps?\s*)?(\d+[a-z]?(?:\s*[–-]\s*\d+[a-z]?)?)(?![\w.]*\d)\s*[.:)]?\s*', re.I)


TEST_NUM_RE = re.compile(r'^\s*test\s+(\d+[a-z]?)\s*[.:)]?\s*', re.I)   # serve_docs.test_steps: 'Test 4b: …' -> 'T4b'


def title_number(title):
    """The number a step title starts with ('10', '0', '4b', '2–6'; a test step 'Test 4b: …' -> 'T4b'), else None."""
    m = TEST_NUM_RE.match(title or '')
    if m:
        return 'T' + m.group(1)
    m = NUM_RE.match(title or '')
    return re.sub(r'\s+', '', m.group(1)) if m else None


def title_rest(title):
    """A step title without its leading number ('4b. Bench: …' -> 'Bench: …', 'Test 4b: pivot shift' -> 'pivot shift')."""
    m = TEST_NUM_RE.match(title or '') or NUM_RE.match(title or '')
    return (title[m.end():] if m else (title or '')).strip()


def step_labels(steps):
    """Display number of every step: the number its title starts with; a number already used by an earlier step gets
    the next letter (the bench step titled '0.' after step 0 shows as '0b', as its README text says). None for a
    title without a number."""
    out, used = [], set()
    for st in steps:
        n = title_number(st.get('title'))
        if n is not None and n in used and re.fullmatch(r'\d+', n):
            k = 'b'
            while n + k in used:
                k = chr(ord(k) + 1)
            n += k
        if n is not None:
            used.add(n)
        out.append(n)
    return out


def step_number(st, i):
    """The README's number of a manifest step (from its title: '10  Module …' -> '10', 'Step 0: …' -> '0', '4b. …' ->
    '4b'), else its 1-based index."""
    return title_number(st.get('title')) or str(i + 1)


def is_alt(st):
    return bool(ALT_RE.match(st.get('title') or ''))


def mark_relisted(steps, labels=None):
    """Bodies a guide lists as new again in a later step (to colour a bench sub-assembly going in, v9 step 10, v5f
    step 8) get new[k]['from_step'] = the display number (step_labels) of the LAST earlier step that drew them, i.e.
    the step that finished that sub-assembly (review R5-B3: the step where each body was first new gave one module
    three origins). The parts box shows them as one 'from step N' line, not as parts to collect, and step_tools leaves
    their tools out. Picture-only steps and alternative steps ('1b  Or: …') register nothing; an alternative step's
    bodies are never marked. Idempotent (serve_docs.py runs it on older manifests too). Returns steps."""
    labels = labels or step_labels(steps)     # serve_docs passes the shown numbers (README number first)
    last = {}
    for i, st in enumerate(steps):
        alt = is_alt(st)
        for n in st.get('new', []):
            if n['body'] in last and not alt:
                n['from_step'] = last[n['body']]
            else:
                n.pop('from_step', None)
        if alt or st.get('pose') is None:
            continue
        # a printed part drawn grey (placed) in the first step that shows it was never collected: the parts box lists
        # it there as 'first_placed' (DESK-9002 step 0b: the fit coupon is grey under the board; the PNGs stay as
        # they are). Step 0's layout copies (PREP_*) do not count.
        if not st['png'].endswith('step0_prep.png'):
            st['first_placed'] = [b for b in st.get('placed', []) if b not in last and not b.startswith('PREP_')
                                  and PN_RE.match(b)]
            if not st['first_placed']:
                st.pop('first_placed')
        lab = labels[i] or str(i + 1)
        for b in st.get('placed', []) + [n['body'] for n in st.get('new', [])]:
            last[b] = lab
    return steps


# ---------- parts box data (tools/serve_docs.py renders it in the viewer and the print page; --check sums it) ----------

PN_RE = re.compile(r'^([A-Z][A-Z0-9]*-\d{4})(?=[_ ,:]|$)')
# a bought part drawn as several bodies of one PN is counted by one of them: a ball joint = socket + ball (sockets)
COUNT_ROLES = ('socket',)


def body_pn(body, label=''):
    """Part number of a body: from its name ('GRIP-0187_…'), else from its legend label's first word (a guide's helper
    body 'DOWEL_1' labelled 'LIB-0014 dowel …', a vendor STEP body labelled 'LIB-0010 servo'), else the body name
    without ' (2)' (vendor bodies: copies count as one part)."""
    m = PN_RE.match(body) or PN_RE.match((label or '').split('\n')[0].strip())
    return m.group(1) if m else re.sub(r' \(\d+\)$', '', body)


def assembly_roles(steps):
    """{PN: counted role} for bought parts drawn as several bodies (body names '<PN>_<slug>_<role>_<n>'): every
    PN that has a body named '…_socket_…' is counted by its sockets (review P1-7: 4 joints bought, 10 bodies)."""
    roles = {}
    for st in steps:
        for b in st.get('placed', []) + [n['body'] for n in st.get('new', [])]:
            for r in COUNT_ROLES:
                if f'_{r}_' in b and PN_RE.match(b):
                    roles[PN_RE.match(b).group(1)] = r
    roles['_parent'] = component_parents(steps, roles)
    return roles


def component_parents(steps, roles):
    """{component body: PN of the bought part it really belongs to}. A guide may name every ball after one PN
    (LIB-0018) while some sit in the sockets of a modified variant (LIB-0019, shanks cut): take the counted body
    (socket) drawn in the same sub-step, else the socket whose index is the component's trailing digit
    ('…_ball_K2' -> '…_socket_2a'), else nothing (the component's own PN stays)."""
    counted = {}
    for st in steps:
        for b in st.get('placed', []) + [n['body'] for n in st.get('new', [])]:
            m = PN_RE.match(b)
            if m and m.group(1) in roles and f'_{roles[m.group(1)]}_' in b:
                counted[b] = m.group(1)
    by_idx = {}
    for b, pn in counted.items():
        m = re.search(r'_(\d+)[a-z]?$', b)
        if m:
            by_idx.setdefault(m.group(1), set()).add(pn)
    out = {}
    for st in steps:
        subs = st.get('substeps') or []
        for b in [n['body'] for n in st.get('new', [])]:
            m = PN_RE.match(b)
            if not m or m.group(1) not in roles or b in counted:
                continue
            same = {counted[x] for sub in subs if b in sub for x in sub if x in counted}
            if len(same) != 1:
                d = re.search(r'(\d+)[a-z]?$', b)
                same = by_idx.get(d.group(1), set()) if d else set()
            if len(same) == 1:
                out[b] = same.pop()
    return out


def component_of(body, roles):
    """'ball' for the ball of a ball joint (a body of a PN counted by another role), else None."""
    m = PN_RE.match(body)
    if not m or m.group(1) not in roles or f'_{roles[m.group(1)]}_' in body:
        return None
    parts = body.split('_')
    return parts[2] if len(parts) > 2 else 'part'


def label_qty(body, label):
    """(quantity, text) of one legend label in the parts box. Step-0 layout copies (PREP_*) carry their real count in
    the label ('GRIP-0198 shaft ×3'); a body without a part number may start with one ('4 x bump-on foot'); its label
    lines are joined (the box would otherwise cut 'USB-C cable: lay it in the' mid-sentence)."""
    lines = [l.strip() for l in (label or body).split('\n') if l.strip()]
    first = lines[0] if lines else body
    if body.startswith('PREP_'):
        m = re.search(r'\s×(\d+)\s*$', first)
        return (int(m.group(1)), first[:m.start()].rstrip()) if m else (1, first)
    if PN_RE.match(body) or PN_RE.match(first):
        return 1, first
    text = ' '.join(re.sub(r'^= ', '', l) for l in lines)
    m = re.match(r'^(\d+)\s*[x×]\s+(.+)$', text)
    return (int(m.group(1)), m.group(2)) if m else (1, text)


def _desc(label):
    """The '= …' line of a legend label (what this copy is), else its first line."""
    lines = (label or '').split('\n')
    d = next((l.strip()[2:] for l in lines if l.strip().startswith('= ')), None)
    return d or lines[0].strip()


def parts_lines(st, colours=None, roles=None, extra=()):
    """Parts box lines of one manifest step: [{q, text, colours, members, kind, pn, from, note}] in this order:
    new parts per PN ('new'; a bought assembly's other bodies as 'component': listed, not counted), viewer-drawn
    fasteners per name ('hw'), fasteners.json items for this step that the 3D view does not draw ('notdrawn', passed
    in as extra), then bodies re-listed from earlier steps, one line per step they were built in ('from')."""
    colours, roles = colours or {}, roles or {}
    out, by, rel = [], {}, {}
    groups = st.get('groups') or {}
    for n in st.get('new', []):
        b, lab = n['body'], n.get('label') or n['body']
        pn = body_pn(b, lab)
        c = colours.get(b, n.get('colour'))
        if n.get('from_step'):
            e = rel.get(n['from_step'])
            if not e:
                e = rel[n['from_step']] = {'q': 0, 'text': '', 'colours': [], 'members': [], 'kind': 'from',
                                           'pn': None, 'from': n['from_step'], 'descs': [], 'lead': None}
            e['q'] += 1
            e['members'].append(b)
            if groups and not e['lead']:
                e['lead'] = True
            d = _desc(lab)
            if d not in e['descs']:
                e['descs'].append(d)
            if c and c not in e['colours']:
                e['colours'].append(c)
            continue
        role = component_of(b, roles)
        q, text = label_qty(b, lab)
        parent = (roles.get('_parent') or {}).get(b, pn) if role else pn
        k = ('component', parent, role) if role else ('new', pn if PN_RE.match(pn) else b)
        if k not in by:
            by[k] = {'q': 0, 'text': text, 'colours': [], 'members': [], 'kind': k[0], 'pn': parent, 'from': None}
            if role:
                if parent != pn:        # a ball drawn as LIB-0018 that sits in a LIB-0019 socket
                    text = f'{parent} {role}'
                by[k]['text'] = f'{text}: {role} (part of a bought {parent} assembly, counted with its {roles[pn]})'
                by[k]['note'] = f'comes with the {roles[pn]}: not collected separately'
            out.append(by[k])
        e = by[k]
        e['q'] += q
        e['members'].append(b)
        if c and c not in e['colours']:
            e['colours'].append(c)
    for b in st.get('first_placed', []):          # mark_relisted: shown grey, but this is the step that uses it first
        pn = body_pn(b)
        k = ('new', pn)
        if k not in by:
            by[k] = {'q': 0, 'text': f'{pn} {b[len(pn) + 1:].split("_")[0]}', 'colours': ['#b8bec7'], 'members': [],
                     'kind': 'new', 'pn': pn, 'from': None, 'note': 'shown grey (already in place in the picture)'}
            out.append(by[k])
        by[k]['q'] += 1
        by[k]['members'].append(b)
    hb = {}
    for h in st.get('hardware', []):
        if h['name'] not in hb:
            hb[h['name']] = {'q': 0, 'text': h['name'], 'colours': ['#8d96a3'], 'members': [], 'kind': 'hw',
                             'pn': None, 'from': None, 'src': (h.get('dims') or {}).get('src'), 'bom': h.get('bom')}
            out.append(hb[h['name']])
        hb[h['name']]['q'] += 1
        hb[h['name']]['members'].append(h['id'])
    for x in extra:
        out.append({'q': x['q'], 'text': x['text'], 'colours': ['#8d96a3'], 'members': [], 'kind': 'notdrawn',
                    'pn': None, 'from': None, 'note': x.get('where', ''), 'approx': x.get('approx', False)})
    for frm, e in rel.items():
        # one name for what you pick up: the first re-listed body's description when the step moves a group (a bench
        # sub-assembly going in: 'module from step 9'), else up to three descriptions
        ds = [re.sub(r'\s*\((?:with [^)]*, )?from (?:step )?[0-9a-z]+\)|\s*from step [0-9a-z]+|[;,:]\s*$', '', d).strip(' ;,:')
              for d in e.pop('descs')]
        lead = e.pop('lead')
        what = ds[0] if (lead or len(ds) == 1) else ', '.join(ds[:3]) + (' …' if len(ds) > 3 else '')
        e['text'] = f'{what} ({e["q"]} part{"s" if e["q"] != 1 else ""}): from step {frm}'
        out.append(e)
    return out


def fastener_bom(folder):
    """fasteners.json lines of a folder ([] if none)."""
    fj = os.path.join(ROOT, folder or '', 'fasteners.json')
    if not os.path.isfile(fj):
        return []
    with open(fj, encoding='utf-8') as fh:
        return json.load(fh).get('lines', [])


def placed_items(steps, lines):
    """{fasteners.json item: how many the 3D manual places} (viewer-drawn items by their bom text, LIB bodies by the
    '(LIB-NNNN)' in the item, a bought assembly by its counted role), plus a list of bom texts that pick no / several
    items."""
    bom = {}
    for ln in lines:
        for it in ln.get('items', []):
            bom[it] = bom.get(it, 0) + ln.get('qty', 0)
    placed, bad = {it: 0 for it in bom}, []
    hws = {h['id']: h for s in steps for h in s.get('hardware', [])}
    for h in hws.values():
        hit = [it for it in bom if h.get('bom') and _norm(h['bom']) in _norm(it)]
        if len(hit) != 1:
            bad.append((h, len(hit)))
            continue
        placed[hit[0]] += 1
    labels = {n['body']: n.get('label', '') for s in steps for n in s.get('new', [])}
    bodies = {b for s in steps for b in s.get('placed', []) + [n['body'] for n in s.get('new', [])]
              if not b.startswith('PREP_')}
    roles = assembly_roles(steps)
    for it in bom:
        m = re.search(r'\((LIB-\d{4})\)', it)
        if m:
            mine = [b for b in bodies if body_pn(b, labels.get(b, '')) == m.group(1)]
            if m.group(1) in roles:
                mine = [b for b in mine if f'_{roles[m.group(1)]}_' in b]
            placed[it] += len(mine)
    return bom, placed, bad, hws


def fastener_steps(steps, folder, labels=None):
    """fasteners.json items the 3D manual does not place: ({step label: [{q, text, where}]}, [loose items]). An item
    goes to the step its line names ("step": "6", the README step number); without a step (or one that is not in the
    manual) it is loose hardware, listed once in step 0's parts box."""
    lines = fastener_bom(folder)
    if not lines:
        return {}, []
    labels = labels if labels is not None else step_labels(steps)
    _, placed, _, _ = placed_items(steps, lines)
    by, loose = {}, []
    for ln in lines:
        for it in ln.get('items', []):
            if placed.get(it):
                continue
            e = {'q': ln.get('qty', 0), 'text': it, 'where': ln.get('where', ''), 'approx': bool(ln.get('approx'))}
            s = ln.get('step')
            if s is not None and str(s) in labels:
                by.setdefault(str(s), []).append(e)
            else:
                loose.append(dict(e, step=s))
    return by, loose


def step_tools(st):
    """Tools derived from the step's hardware and its new LIB bodies of a known kind (base/ SOURCE.md); bodies
    re-listed from an earlier step (mark_relisted) are left out."""
    _, pns = base_hardware()
    tools = [h['tool'] for h in st.get('hardware', []) if h.get('tool')]
    for n in st['new']:
        if n.get('from_step'):
            continue
        pn = n['body'].split('_')[0]
        if pn in pns:
            kind, d, _l = pns[pn]
            t = hw_tool(kind, d, hw_dims(kind, d))
            if t:
                tools.append(t)
    tools = list(dict.fromkeys(tools))
    if tools:
        st['tools'] = tools


def carry_hardware(out_steps):
    """hw_prev: hardware of earlier steps (same pose) whose host bodies are all drawn in this step, so screws stay in
    their holes in later steps (grey). Items without a host are not carried."""
    seen = []
    for st in out_steps:
        drawn = set(st.get('placed', [])) | {n['body'] for n in st.get('new', [])}
        prev = [dict(h, from_png=src) for h, pose, src in seen if pose == st.get('pose') and h['host'] and
                all(b in drawn for b in h['host'])]
        if prev:
            st['hw_prev'] = prev
        seen += [(h, st.get('pose'), st['png']) for h in st.get('hardware', [])]


def _norm(t):
    t = t.lower().replace('×', 'x')
    return re.sub(r'\s*x\s*(?=\d)', 'x', re.sub(r'\s+', ' ', t))


def hardware_check(assy):
    """Placed hardware (viewer-drawn items + LIB bodies) against fasteners.json totals. Returns (lines, mismatches):
    OK = placed total equals the fasteners.json total; INFO = an item not placed in 3D (allowed); MISMATCH = a placed
    total that differs, or a bom text that picks no / several fasteners.json items."""
    mp = os.path.join(OUT, assy, 'manifest.json')
    man = json.load(open(mp, encoding='utf-8'))
    fj = os.path.join(ROOT, os.path.dirname(man.get('readme') or ''), 'fasteners.json')
    if not man.get('readme') or not os.path.isfile(fj):
        return [f'{assy}: INFO no fasteners.json beside {man.get("readme")}'], 0
    # LIB bodies by name or label PN (helper bodies 'DOWEL_1' labelled 'LIB-0014 …'), a ball joint by its sockets
    bom, placed, badhw, hws = placed_items(man['steps'], fastener_bom(os.path.dirname(man['readme'])))
    lines, bad = [], 0
    for h, k in badhw:
        lines.append(f'{assy}: MISMATCH {h["id"]} {h["name"]}: bom {h.get("bom")!r} picks {k} fasteners.json items')
        bad += 1
    for it, tot in bom.items():
        short = it if len(it) < 70 else it[:67] + '...'
        if not placed[it]:
            lines.append(f'{assy}: INFO not placed in 3D: {tot} x {short}')
        elif placed[it] == tot:
            lines.append(f'{assy}: OK {placed[it]}/{tot} x {short}')
        else:
            lines.append(f'{assy}: MISMATCH placed {placed[it]}, fasteners.json {tot}: {short}')
            bad += 1
    n_hw = len(hws)
    lines.append(f'{assy}: {n_hw} viewer-drawn items, {sum(1 for it in bom if placed[it])}/{len(bom)} fasteners.json '
                 f'items placed, {bad} mismatch(es)')
    return lines, bad


# ---------- --check: drift between README, guide, manifest and BOM (reads files only: no SolidCraft) ----------

README_NUM_RE = re.compile(r'^\s*(?:#+\s*)?(?:\*\*)?\s*(?:R\d+\s+)?(?:steps?\s*)?(\d+[a-z]?)\s*(?:\*\*)?\s*[.:)]', re.I)
README_LEAD_RE = re.compile(r'^\s*(?:(\d+[a-z]?)[.)]\s+\*\*|\*\*(\d+[a-z]?)[.:)])')
GLUE_RE = re.compile(r'\b(CA|Loctite|epoxy|glue|glued)\b')
WAIT_RE = re.compile(r'\d+(?:\.\d+)?\s?(?:s|sec|seconds|min|minutes|h|hours)\b|prepared in step 0', re.I)


def shown_labels(steps, readme_steps):
    """The step number the viewer, the print page and the parts box show (review R5-L1, one number everywhere): the
    README step's own number where the step has one, else the guide label (step_labels). readme_steps[i] = the README
    step of manifest step i or None. A README number already used by an earlier step falls back to the guide label."""
    g = step_labels(steps)
    out, seen = [], set()
    for i, st in enumerate(steps):
        n = readme_number(readme_steps[i]) if readme_steps[i] else None
        if not n or n in seen:
            n = g[i]
        out.append(n)
        seen.add(n)
    return out


def readme_number(ps):
    """The number a README build-plan step gives itself: its ### heading, else the start of its text."""
    if title_number(ps.get('title')):
        return title_number(ps.get('title'))
    text = ps.get('text') or ''
    m = README_NUM_RE.match(text)
    if m:
        return m.group(1)
    # a heading-like bold paragraph can stand before the step's own lead ('**Stage 2: split artifact W30**' then
    # '3. **Cell on jaw A.**', grasp GRIP-9015): take the first later paragraph that opens with a numbered bold lead
    for para in re.split(r'\n\s*\n', text)[1:]:
        m = README_LEAD_RE.match(para)
        if m:
            return m.group(1) or m.group(2)
    return None


def print_counts(folder):
    """{printed PN: qty} as tools/printlist.py counts them (assembly script, else 1 per STL); {} on error."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    try:
        import printlist
        stls = {m.group(1) for p in glob.glob(os.path.join(ROOT, folder, 'exports', '*.stl'))
                if (m := printlist.STL_RE.match(os.path.basename(p)))}
        a = printlist.assembly_counts(os.path.join(ROOT, folder, 'cad'))
    except (Exception, SystemExit):           # noqa: BLE001  (a broken assembly script is printlist --check's FAIL)
        return {}
    return dict(a[1]) if a else {pn: 1 for pn in stls}


def check_manual(man, plan):
    """[(level, message)] for one manifest against its README build plan (serve_docs.build_plan), sources and BOM."""
    out = []
    add = lambda lv, msg: out.append((lv, msg))      # noqa: E731
    readme, folder = man.get('readme') or '', os.path.dirname(man.get('readme') or '')
    steps = mark_relisted(man['steps'])
    labels = step_labels(steps)
    # 1. pictures, both ways
    by_img = {}
    for k, ps in enumerate(plan['steps'] if plan else []):
        for p in ps['images']:
            by_img.setdefault(os.path.normpath(p), k)
    mpngs = [os.path.normpath(s['png']) for s in steps]
    for p in mpngs:
        if p not in by_img:
            add('FAIL', f'{os.path.basename(p)}: guide picture with no README step (the manual shows "no text")')
    for p in by_img:
        if p not in mpngs:
            add('WARN', f'{os.path.basename(p)}: README step picture the guide does not render (shown as a picture '
                        'only in the manual and print page; render it in the guide)')
    # 2. staleness
    mt = os.path.getmtime(os.path.join(OUT, man['assy'], 'manifest.json'))
    for src, lv in ((man.get('guide'), 'WARN'), (man.get('sc'), 'WARN'), (os.path.join(folder, 'prep.json'), 'WARN'),
                    (readme, 'INFO'), (os.path.join(folder, 'fasteners.json'), 'INFO')):
        fp = os.path.join(ROOT, src or '')
        if src and os.path.isfile(fp) and os.path.getmtime(fp) > mt + 1:
            add(lv, f'manifest older than {src}' + (': run tools/manuals.py ' + man['assy'] if lv == 'WARN' else
                                                    ' (text is read live; pictures checked above)'))
    # 3. manifest warnings
    for w in man.get('warnings') or []:
        add('WARN', f'manifest warning: {w}')
    # 4. title numbers vs README numbers
    for i, s in enumerate(steps):
        k = by_img.get(mpngs[i])
        rn = readme_number(plan['steps'][k]) if k is not None and plan else None
        raw = title_number(s.get('title'))
        if raw is not None and labels[i] != raw:
            add('INFO', f'{os.path.basename(s["png"])}: title number {raw} shown as {labels[i]} (repeats an earlier step)')
        if i == 0:
            continue
        if labels[i] and rn and labels[i] != rn:
            add('WARN', f'{os.path.basename(s["png"])}: guide title says step {labels[i]}, README text says {rn}')
        elif labels[i] and k is not None and not rn:
            add('INFO', f'{os.path.basename(s["png"])}: README step text does not start with a step number')
        if k is not None and plan:
            t = re.sub(r'`[^`]*`', '', plan['steps'][k]['text'])
            if GLUE_RE.search(t) and not WAIT_RE.search(t):
                add('INFO', f'{os.path.basename(s["png"])}: names glue / CA / Loctite but states no wait time')
    # 5. parts-box sums vs print list + fasteners.json
    roles = assembly_roles(steps)
    nd, loose = fastener_steps(steps, folder, labels)
    lines_bom = fastener_bom(folder)
    printed = print_counts(folder)
    if '--steps' in (man.get('guide_args') or []):   # a docs script's test poses only (coupon kits): not the whole kit
        printed = {}
        add('INFO', 'partial manual (guide in --steps mode): print-list sums not checked')
    lib_exp, item_exp = {}, {}
    for ln in lines_bom:
        for it in ln.get('items', []):
            item_exp[it] = item_exp.get(it, 0) + ln.get('qty', 0)
            m = re.search(r'\((LIB-\d{4})\)', it)
            if m:
                lib_exp[m.group(1)] = lib_exp.get(m.group(1), 0) + ln.get('qty', 0)
    got, got_alt, items, items_alt = {}, {}, {}, {}
    for i, s in enumerate(steps):
        if i == 0 and s['png'].endswith('step0_prep.png') or s.get('pose') is None:
            continue
        g, gi = (got_alt, items_alt) if is_alt(s) else (got, items)
        for l in parts_lines(s, roles=roles, extra=nd.get(labels[i] or '', [])):
            if l['kind'] == 'new':
                g[l['pn']] = g.get(l['pn'], 0) + l['q']
            elif l['kind'] == 'hw':
                hit = [it for it in item_exp if l.get('bom') and _norm(l['bom']) in _norm(it)]
                if len(hit) == 1:
                    gi[hit[0]] = gi.get(hit[0], 0) + l['q']
            elif l['kind'] == 'notdrawn':
                gi[l['text']] = gi.get(l['text'], 0) + l['q']
                m = re.search(r'\((LIB-\d{4})\)', l['text'])
                if m:
                    g[m.group(1)] = g.get(m.group(1), 0) + l['q']
    for pn, q in sorted(list(printed.items()) + list(lib_exp.items())):
        c = got.get(pn, 0) or got_alt.get(pn, 0)
        if c == q:
            continue
        if not c and pn.startswith('LIB-') and any(pn in it and it in [x['text'] for x in loose] for it in item_exp):
            continue                                   # loose hardware (no step): reported below
        add('WARN' if not c else 'FAIL', f'parts box collects {c} x {pn}, '
            + (f'print list says {q}' if pn in printed else f'fasteners.json says {q}')
            + (' (drawn only as placed, or not in any step)' if not c else ''))
    for it, q in item_exp.items():
        if re.search(r'\(LIB-\d{4}\)', it):
            continue
        c = items.get(it, 0) or items_alt.get(it, 0)
        if c and c != q:
            add('FAIL', f'parts box collects {c} x "{it[:60]}", fasteners.json says {q}')
    extra = sorted(pn for pn in got if PN_RE.match(pn) and pn not in printed and pn not in lib_exp)
    if extra:
        add('INFO', f'collected but in neither print list nor fasteners.json (README-listed parts?): {", ".join(extra)}')
    if loose:
        add('INFO', f'{len(loose)} fasteners.json item(s) not drawn and with no "step": listed as loose hardware in '
                    'step 0: ' + '; '.join(f'{x["q"]} x {x["text"][:40]}' for x in loose))
    return out


def check_all(sel=()):
    """--check over every manifest (or the selected assemblies): [(level, assy, message)]."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import serve_docs
    res = []
    for mp in sorted(glob.glob(os.path.join(OUT, '*', 'manifest.json'))):
        assy = os.path.basename(os.path.dirname(mp))
        if sel and assy not in sel:
            continue
        try:
            man = json.load(open(mp, encoding='utf-8'))
            plan = serve_docs.build_plan(man['readme']) if man.get('readme') else None
        except (OSError, ValueError, KeyError) as e:
            res.append(('FAIL', assy, f'manifest or README unreadable: {e}'))
            continue
        if not plan:
            res.append(('FAIL', assy, f'{man.get("readme")} has no build plan'))
            continue
        res += [(lv, assy, msg) for lv, msg in check_manual(man, plan)]
    return res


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
            for b, d in s.get('moves', []):              # 3D-only fly-in (no arrow in the README picture)
                tail, travel = arrow(bb[b], d) if b in bb else (None, 20.0)
                pushes.append({'body': b, 'dir': d, 'tail': tail, 'travel': travel, 'only3d': True})
            st = {
                'png': s['out_png'], 'title': s['title'], 'pose': p,
                'placed': [b for b in s['placed'] if b not in s['new']],
                'new': [{'body': b, 'label': s['labels'].get(b, b), 'colour': s['colours'][b]} for b in s['new']],
                'pushes': pushes, 'camera': s['camera'],
                'missing': sorted(b for b in s['placed'] + s['new'] if b not in maps[p])}
            warn += step_extras(st, s)
            step_hardware(st, s, len(out_steps))
            out_steps.append(st)
        readme = readme_of(ss[0]['out_png'])
        out_steps = picture_step0(readme, out_steps)      # sortsheet-mode step 0 (no 3D) first
        mark_relisted(out_steps)                          # 'from step N' bodies: not collected again, no tools
        for st in out_steps:
            step_tools(st)
        carry_hardware(out_steps)
        man = {'assy': assy, 'sc': sc, 'readme': readme, 'guide': script, 'guide_args': args,
               'poses': files, 'steps': out_steps, 'warnings': warn}
        _write_json(os.path.join(odir, 'manifest.json'), man)
        if any(st.get('hardware') for st in out_steps):
            for ln in hardware_check(assy)[0]:
                log('  ' + ln)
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
    if '--check' in argv:                            # drift checks (reads files only: no SolidCraft, no cap)
        sel = [a for a in argv if not a.startswith('--')]
        res = check_all(sel)
        for lv, assy, msg in res:
            if lv != 'INFO' or '--info' in argv or '-v' in argv:
                log(f'{lv:4} {assy}: {msg}')
        n = {k: sum(1 for r in res if r[0] == k) for k in ('FAIL', 'WARN', 'INFO')}
        n_man = len({a for _, a, _ in res}) if sel else len(glob.glob(os.path.join(OUT, '*', 'manifest.json')))
        log(f'manuals check: {n["FAIL"]} FAIL, {n["WARN"]} WARN, {n["INFO"]} INFO ({n_man} manifests; '
            'INFO lines with --info; slideshow manuals have no manifest and are not checked)')
        return 1 if n['FAIL'] else 0
    if '--hw-check' in argv:                         # placed hardware vs fasteners.json (reads manifests only: no SolidCraft, no cap)
        sel = [a for a in argv if not a.startswith('--')]
        bad = 0
        for mp in sorted(glob.glob(os.path.join(OUT, '*', 'manifest.json'))):
            assy = os.path.basename(os.path.dirname(mp))
            if sel and assy not in sel:
                continue
            ls, b = hardware_check(assy)
            bad += b
            for ln in ls:
                log(ln)
        log(f'hardware check: {bad} mismatch(es)')
        return 1 if bad else 0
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
