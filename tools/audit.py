#!/usr/bin/env python3
"""Repo-wide mechanical audit: the checks a script can do so no agent has to be trusted on them.

    python3 tools/audit.py                    all checks, every version folder
    python3 tools/audit.py <folder> ...       per-folder checks only for these folders (repo checks still run)
    python3 tools/audit.py --geometry [stl …] also print-geometry checks (islands, slender features) on the given
                                              STLs, or on every new/changed export STL when none are given; plus thin
                                              walls / overhangs (SolidCraft) on the folders' parts or given .step/.sc
    -q                                        print only WARN and FAIL lines

Exit status 1 if any FAIL. WARN = look at it, it may be fine (heuristics, older versions made before a rule).

Checks (each one comes from a real miss in this repo, see .claude/agents/cad-checker.md):
  parts       PARTS.md: unique PNs, folders exist, "Next free" above every used number
  exports     export file names = <PN>_<name>_<REV> with PN and name from PARTS.md
  version     each version folder: README, fasteners.json, plate 3MF, sort sheet PDF (+ page PNGs), print-test status
  verify      every cad/*.verify.log ends in "N/N PASS"
  links       every relative link / image in every README.md resolves
  index       root README lists every product; each product README links each of its version folders
  lfs         every big or binary file (tracked or new) goes through LFS
  tools       TOOLS.md / CLAUDE.md SolidCraft version = installed solidcraft-cli
  view        ~/Documents/cad_view copies of repo .sc files are not stale
  geometry    (--geometry) layer islands and tall slender features in print orientation (voxel heuristic)
  thin        (--geometry) walls under 0.9 mm on each printed part (SolidCraft inspect.thickness): WARN / INFO only
  overhang    (--geometry) faces over 45 deg in print orientation (inspect.overhang.report): WARN / INFO only
              parts = export STEPs of the named folders (or named .step/.sc files; default: changed ones, max 10),
              cached in .agent-state/audit-geometry-cache; --no-thin switches both off; <folder>/thin_ok.json
              {PN: {min_mm, reason}} marks intended thin walls (flexure leaves) as INFO; readings under 0.3 mm on a
              sharp STL edge are edge artefacts (INFO), away from every edge WARN "thin (possible artefact)"; a failed
              eval / inspect run WARNs "not checked" (never cached); never FAIL
"""
import glob, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
os.chdir(ROOT)
import parts as partreg  # noqa: E402
import printlist  # noqa: E402

RESULTS = []
QUIET = False


GROUPS = {}   # (check, kind) -> [folders]: old-version WARNs shown as one line each


def group(check, kind, folder):
    GROUPS.setdefault((check, kind), []).append(folder)


def flush_groups():
    for (check, kind), fs in GROUPS.items():
        report('WARN', check, f'{kind}: {len(fs)} folders: ' + ', '.join(fs))
    GROUPS.clear()


def report(level, check, msg):
    RESULTS.append((level, check, msg))
    if not (QUIET and level == 'PASS'):
        print(f'{level:4}  {check:8}  {msg}')


def git(*a):
    return subprocess.run(['git', *a], capture_output=True, text=True).stdout


# ---------------------------------------------------------------- parts
def check_parts():
    reg = partreg.register()
    lines = open('PARTS.md', encoding='utf-8').read().splitlines()
    pns = [l.split('|')[1].strip() for l in lines if re.match(r'\| [A-Z0-9]+-\d{4} \|', l)]
    dup = sorted({p for p in pns if pns.count(p) > 1})
    report('FAIL' if dup else 'PASS', 'parts', f'duplicate PNs: {dup}' if dup else f'{len(pns)} PNs, all unique')
    missing = []
    for pn, row in reg.items():
        cells = [re.sub(r'\s*\(.*?\)', '', x).strip() for x in row.get('Folder', '').split(',')]
        prod = ''
        for f in [c for c in cells if c]:
            if '/' in f:
                prod = f.split('/')[0]
            if not (os.path.isdir(f) or (prod and os.path.isdir(f'{prod}/{f}'))):   # 'v3b_twin-legs' = same product
                missing.append(f'{pn}: {f}')
    report('FAIL' if missing else 'PASS', 'parts', f'folders missing: {missing[:8]}' if missing else 'every Folder cell exists')
    nf = next((l for l in lines if l.startswith('Next free:')), '')
    bad = []
    for code in re.findall(r'([A-Z0-9]+-\d{4})', nf):
        proj, num = code.split('-')
        num = int(num)
        lo, hi = (9000, 9999) if num >= 9000 else (1, 8999)
        used = [int(p.split('-')[1]) for p in pns if p.split('-')[0] == proj and lo <= int(p.split('-')[1]) <= hi]
        if used and max(used) >= num:
            bad.append(f'{code} but {proj}-{max(used):04d} used')
    report('FAIL' if bad else 'PASS', 'parts', f'Next free stale: {bad}' if bad else 'Next free above every used number')


# ---------------------------------------------------------------- exports
EXP = re.compile(r'^([A-Z0-9]+-\d{4})_([a-z0-9-]+)_([A-Z]|X\d+)$')


def check_exports(folders):
    reg = partreg.register()
    bad, n = [], 0
    for f in folders:
        for p in glob.glob(f'{f}/exports/*.*'):
            stem, ext = os.path.splitext(os.path.basename(p))
            if ext.lower() not in ('.stl', '.step', '.stp', '.3mf'):
                continue
            n += 1
            m = EXP.match(stem)
            if not m:
                bad.append(f'{p}: name not <PN>_<name>_<REV>')
            elif m.group(1) not in reg:
                bad.append(f'{p}: {m.group(1)} not in PARTS.md')
            elif reg[m.group(1)]['Name'] != m.group(2):
                bad.append(f'{p}: name {m.group(2)} != PARTS {reg[m.group(1)]["Name"]}')
    report('FAIL' if bad else 'PASS', 'exports', '; '.join(bad[:10]) + (f' (+{len(bad) - 10})' if len(bad) > 10 else '') if bad else f'{n} export files named from PARTS.md')


# ---------------------------------------------------------------- version folders
def check_version(f):
    miss = [x for x in ('README.md', 'fasteners.json') if not os.path.exists(f'{f}/{x}')]
    if not glob.glob(f'{f}/exports/plates/*.3mf'):
        miss.append('exports/plates/*.3mf')
    pdfs = glob.glob(f'{f}/docs/*sort-sheet_A4.pdf')
    if not pdfs:
        miss.append('docs/*sort-sheet_A4.pdf')
    report('FAIL' if miss else 'PASS', 'version', f'{f}: missing {miss}' if miss else f'{f}: README, fasteners, plate, sort sheet')
    if pdfs and not glob.glob(f'{f}/docs/*sort-sheet_A4_p*.png'):
        group('version', 'no sort-sheet page PNG (standard 2026-11-30; older plans get it when next touched)', f)
    if os.path.exists(f'{f}/README.md'):
        t = open(f'{f}/README.md', encoding='utf-8').read()
        if 'NEEDS PRINT TEST' not in t and not re.search(r'\b[Pp]rinted\b', t):
            group('version', 'README says neither NEEDS PRINT TEST nor printed', f)
        if glob.glob(f'{f}/cad/*-9[0-9][0-9][0-9]_*.json') and not re.search(r'(?i)build plan', t):
            group('version', 'assembly README without a build plan', f)


def check_verify(folders):
    logs = [p for f in folders for p in glob.glob(f'{f}/cad/*.verify.log')]
    bad = []
    for p in logs:
        lines = [l for l in open(p, encoding='utf-8', errors='replace').read().splitlines() if l.strip()]
        m = re.search(r'(\d+)/(\d+) PASS', lines[-1]) if lines else None
        if m:   # newer verifiers end in "N/N PASS"
            if m.group(1) != m.group(2):
                bad.append(f'{p}: "{lines[-1][:60]}"')
            continue
        fails = [l for l in lines if l.startswith('FAIL')]   # older ones: one PASS/FAIL line per check
        if fails or not any(l.startswith('PASS') for l in lines):
            bad.append(f'{p}: {len(fails)} FAIL lines' if fails else f'{p}: no PASS line')
    report('FAIL' if bad else 'PASS', 'verify', '; '.join(bad) if bad else f'{len(logs)} verify logs pass')
    stale = []
    for p in logs:   # a script edited after its verify run: the log no longer proves it
        js = p.replace('.verify.log', '.json')
        if os.path.exists(js) and os.path.getmtime(js) > os.path.getmtime(p) + 1:
            stale.append(p)
    report('FAIL' if stale else 'PASS', 'verify', f'logs older than their script (re-run the verifier): {stale}' if stale else 'no verify log older than its script')


# ---------------------------------------------------------------- links
LINK = re.compile(r'(?:\]\(|src=")([^)"\s]+)')


def check_links():
    files = [l for l in git('ls-files', '--cached', '--others', '--exclude-standard', '*README.md').splitlines()]
    bad, n = [], 0
    for r in files:
        if r.startswith('lib/') or not os.path.exists(r):
            continue
        for target in LINK.findall(open(r, encoding='utf-8').read()):
            if re.match(r'^(https?:|mailto:|#)', target):
                continue
            n += 1
            path = os.path.normpath(os.path.join(os.path.dirname(r), target.split('#')[0]))
            if not os.path.exists(path):
                bad.append(f'{r} -> {target}')
    report('FAIL' if bad else 'PASS', 'links', '; '.join(bad[:10]) + (f' (+{len(bad) - 10})' if len(bad) > 10 else '') if bad else f'{n} relative links resolve')


def check_index(folders):
    root = open('README.md', encoding='utf-8').read()
    products = sorted({f.split('/')[0] for f in folders})
    miss = [p for p in products if f'({p}/README.md)' not in root]
    report('FAIL' if miss else 'PASS', 'index', f'root README misses {miss}' if miss else f'root README lists all {len(products)} products')
    bad = []
    for f in folders:
        if '/' not in f:
            continue
        prod, ver = f.split('/', 1)
        pr = f'{prod}/README.md'
        if os.path.exists(pr) and f'{ver}/' not in open(pr, encoding='utf-8').read():
            bad.append(f)
    report('FAIL' if bad else 'PASS', 'index', f'product README does not link {bad}' if bad else 'every version linked from its product README')


# ---------------------------------------------------------------- prep (build-plan step 0)
def check_prep():
    """Every build plan starts with "Step 0: Preparation (mise en place)" (tools/prep.py, user 2026-12-19). A README
    with a build plan and no prep block is a WARN (older plans get it when next touched); a stale block too."""
    import prep
    import serve_docs
    miss, stale, n = [], [], 0
    for r in serve_docs.readmes():
        try:
            bp = serve_docs.build_plan(r)
        except OSError:
            continue
        t = open(r, encoding='utf-8').read()
        folder = os.path.dirname(r)
        if prep.START in t:
            n += 1
            data = prep.load(folder)
            if data is None or prep.place(t, prep.build_block(folder, data, t), data, folder) != t:
                stale.append(folder)
        elif bp:
            miss.append(folder)
    for f in miss:
        group('prep', 'build plan without a step 0 (tools/prep.py)', f)
    if stale:
        report('WARN', 'prep', f'stale or orphan step-0 block (run tools/prep.py): {stale}')
    report('PASS', 'prep', f'{n} READMEs carry a step-0 preparation block')


# ---------------------------------------------------------------- assembly manuals (drift)
def check_manuals():
    """Drift of the animated manuals (tools/manuals.py --check: README step pictures vs manifest both ways, manifest
    older than its guide / .sc / prep.json, parts-box sums vs print list + fasteners.json, title numbers vs README).
    Always WARN, never FAIL: build/manuals is gitignored and remade by tools/manuals.py, so it cannot block a commit."""
    try:
        import manuals          # inside the try: an error in manuals.py is a WARN here, not an audit crash
        if not os.path.isdir(manuals.OUT):
            report('PASS', 'manuals', 'no build/manuals yet (tools/manuals.py makes it); nothing to check')
            return
        res = manuals.check_all()
    except Exception as e:  # noqa: BLE001
        report('WARN', 'manuals', f'tools/manuals.py --check could not run: {e}')
        return
    per = {}
    for lv, assy, msg in res:
        if lv in ('FAIL', 'WARN'):
            per.setdefault(assy, []).append(f'{lv.lower()}: {msg}')
    for assy, ms in sorted(per.items()):
        report('WARN', 'manuals', f'{assy}: {len(ms)} issue(s) (tools/manuals.py --check {assy}): '
               + '; '.join(x[:150] for x in ms[:3]) + (' ...' if len(ms) > 3 else ''))
    n = len({a for _, a, _ in res}) or len([d for d in os.listdir(manuals.OUT) if not d.startswith('_')])
    if not per:
        report('PASS', 'manuals', f'{n} manual manifests agree with their READMEs, sources and BOMs')


# ---------------------------------------------------------------- lfs
BIN = ('.sc', '.step', '.stp', '.stl', '.3mf', '.pdf', '.png', '.gif', '.jpg', '.jpeg', '.zip', '.mp4', '.webp')


def check_lfs():
    files = [l for l in git('ls-files', '--cached', '--others', '--exclude-standard').splitlines() if os.path.isfile(l)]
    want = [f for f in files if f.lower().endswith(BIN) or os.path.getsize(f) > 512 * 1024]
    out = subprocess.run(['git', 'check-attr', '--stdin', 'filter'], input='\n'.join(want), capture_output=True, text=True).stdout
    bad = [l.split(': filter:')[0] for l in out.splitlines() if not l.endswith(': lfs')]
    report('FAIL' if bad else 'PASS', 'lfs', f'{len(bad)} big/binary files not in LFS, e.g. {bad[:6]}' if bad else f'{len(want)} big/binary files all in LFS')


# ---------------------------------------------------------------- tools
def check_tools():
    try:
        inst = re.search(r'(\d+\.\d+\.\d+)', subprocess.run(['solidcraft-cli', '--version'], capture_output=True, text=True, timeout=30).stdout).group(1)
    except Exception as e:  # noqa: BLE001
        report('WARN', 'tools', f'solidcraft-cli --version failed: {e}')
        return
    t = re.search(r'SolidCraft[^|]*\|\s*(\d+\.\d+\.\d+)', open('TOOLS.md', encoding='utf-8').read())
    c = re.search(r'- SolidCraft (\d+\.\d+\.\d+)', open('CLAUDE.md', encoding='utf-8').read())
    got = {'TOOLS.md': t and t.group(1), 'CLAUDE.md': c and c.group(1)}
    bad = {k: v for k, v in got.items() if v != inst}
    report('FAIL' if bad else 'PASS', 'tools', f'installed {inst}, but {bad}' if bad else f'SolidCraft {inst} matches TOOLS.md and CLAUDE.md')
    if subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'TOOLS.md']).returncode:
        report('WARN', 'tools', 'TOOLS.md has uncommitted changes (a version bump is its own commit)')


def check_view():
    view = os.path.expanduser('~/Documents/cad_view')
    if not os.path.isdir(view):
        return
    repo = {os.path.basename(p): p for p in glob.glob('**/cad/*.sc', recursive=True) if '/lib/' not in p}
    stale = []
    for v in glob.glob(f'{view}/*.sc'):
        b = os.path.basename(v)
        if b in repo and os.path.getsize(v) != os.path.getsize(repo[b]) and os.path.getmtime(v) < os.path.getmtime(repo[b]):
            stale.append(b)
    report('WARN' if stale else 'PASS', 'view', f'stale view copies (older than repo): {stale}' if stale else 'cad_view copies of repo .sc files are current')


# ---------------------------------------------------------------- geometry
def voxels(T, h=0.3, lh=0.2):
    import numpy as np
    T = T - T.reshape(-1, 3).min(0)
    mx = T.reshape(-1, 3).max(0)
    # sample columns a little off the half-grid: a column exactly on a vertical edge (a part whose features sit on
    # 0.15 multiples from its min corner) reads the edge twice and breaks the ray parity (false island, v5g 2026-12-27)
    xs = np.arange(h / 2 + 0.0137, mx[0], h)
    ys = np.arange(h / 2 + 0.0171, mx[1], h)
    nz = int(mx[2] / lh) + 1
    occ = np.zeros((len(xs), len(ys), nz), bool)
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    tx0 = np.minimum(np.minimum(A[:, 0], B[:, 0]), C[:, 0]); tx1 = np.maximum(np.maximum(A[:, 0], B[:, 0]), C[:, 0])
    for i, x in enumerate(xs):
        sel = (tx0 <= x) & (tx1 >= x)
        if not sel.any():
            continue
        a, b, c = A[sel], B[sel], C[sel]
        v0 = b[:, :2] - a[:, :2]; v1 = c[:, :2] - a[:, :2]
        den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
        ok = np.abs(den) > 1e-12
        dd = np.where(ok, den, 1)
        for j, y in enumerate(ys):
            v2 = np.array([x, y]) - a[:, :2]
            u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / dd
            v = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / dd
            hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1)
            if not hit.any():
                continue
            z = np.unique(np.round(np.sort(a[hit, 2] + u[hit] * (b[hit, 2] - a[hit, 2]) + v[hit] * (c[hit, 2] - a[hit, 2])), 4))
            for z0, z1 in zip(z[0::2], z[1::2]):
                occ[i, j, int(z0 / lh + 0.5):int(z1 / lh + 0.5)] = True
    return occ, h, lh


def geometry(stl, down, h=0.3):
    """Islands (no support under a layer region) and slender features: a run of layers whose region keeps a small
    area and hangs from one region below; flag height / sqrt(min area) > 5 and height > 8 mm (GRIP-0181 X1 handle:
    3.5 x 6 x 30 -> 6.5, failed twice). Islands found on the 0.3 grid are checked again on a 0.1 grid (only those
    parts): a contact band narrower than the grid (a rounded crest 0.07 under the bed plane, v5g GRIP-0326 2026-12-27)
    can fall between the sample columns and read as a region starting one layer up."""
    import numpy as np
    from scipy import ndimage
    import plates
    T = plates.lay_flat(plates.read_stl(stl).astype(float), down)
    occ, h, lh = voxels(T, h)
    islands, slender = [], []
    run = {}  # label at previous layer -> (start layer, min area)
    prev_lab = None
    for k in range(occ.shape[2]):
        lab, n = ndimage.label(occ[:, :, k])
        cur = {}
        for c in range(1, n + 1):
            m = lab == c
            area = m.sum() * h * h
            if k == 0:
                cur[c] = (0, area)
                continue
            below = set(np.unique(prev_lab[m])) - {0}
            if not below:
                if m.sum() >= 3:
                    islands.append(f'z {k * lh:.1f} ({area:.1f} mm2)')
                cur[c] = (k, area)
                continue
            if len(below) == 1:
                b = below.pop()
                b_area = (prev_lab == b).sum() * h * h
                if b in run and b_area <= 1.5 * area + 1:
                    s, a_min = run[b]
                    cur[c] = (s, min(a_min, area))
                else:
                    cur[c] = (k, area)
            else:
                cur[c] = (k, area)
            s, a_min = cur[c]
            H = (k - s + 1) * lh
            if H > 8 and H / max(a_min, 0.1) ** 0.5 > 5:
                slender.append((H / a_min ** 0.5, H, a_min, s * lh))
        run, prev_lab = cur, lab
    if islands and h > 0.1:
        return geometry(stl, down, 0.1)[0], slender
    return islands, slender


def check_geometry(paths):
    if not paths:
        st = git('status', '--porcelain', '--untracked-files=all').splitlines()
        paths = [l[3:].split(' -> ')[-1] for l in st if l[3:].endswith('.stl') and '/exports/' in l and '_superseded' not in l]
    for p in paths:
        folder = p.split('/exports/')[0]
        pn = os.path.basename(p).split('_')[0]
        down = __import__('plates').orient_overrides(folder).get(pn)
        try:
            isl, sl = geometry(p, down)
        except Exception as e:  # noqa: BLE001
            report('WARN', 'geometry', f'{p}: not checked ({e})')
            continue
        if isl:
            report('FAIL', 'geometry', f'{p}: {len(isl)} layer islands, first {isl[:3]} (confirm with tools/islands.py)')
        if sl:
            worst = max(sl)
            report('WARN', 'geometry', f'{p}: slender feature, ratio {worst[0]:.1f}: {worst[1]:.1f} mm tall on {worst[2]:.1f} mm2 from z {worst[3]:.1f} (widen its base?)')
        if not isl and not sl:
            report('PASS', 'geometry', f'{p}: no islands, no slender features')


# ---------------------------------------------------------------- thin walls + overhangs (SolidCraft 0.70)
THIN_MIN = 0.9          # mm: 2 perimeters at 0.45 (cad-print-kit walls); thinner = WARN unless in <folder>/thin_ok.json
THIN_ARTEFACT = 0.3     # mm: readings below this are usually rays starting at a sharp edge (0.70 reads 0.001-0.3 there)
EDGE_NEAR = 0.1         # mm: a sub-THIN_ARTEFACT reading this close to a sharp STL edge (dihedral > EDGE_DEG) is an edge
EDGE_DEG = 30.0         #     reading (INFO); farther away it is WARNed as "thin (possible artefact)"
OVH_ANGLE = 45          # deg from vertical (cad-print-kit: overhangs <= 45-60 deg without supports)
OVH_TOL = 1.0           # deg added to the limit: the repo's 45 deg chamfers and undersides are by design
OVH_WARN_MM2 = 1.0      # smaller overhang areas only INFO
THIN_CAP = 10           # parts per run in the default (changed files) scope; more are listed as not checked
THIN_TIMEOUT = 60       # s per part
CACHE = os.path.join(ROOT, '.agent-state', 'audit-geometry-cache')


def _sc_version():
    try:
        return subprocess.run(['solidcraft-cli', '--version'], capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:  # noqa: BLE001
        return 'unknown'


def _bed_dir(folder, path):
    """Bed-facing model direction: <folder>/print_orient.json by PN, else tools/plates.py's lay-flat guess on the part's
    STL (same stem), else -Z. Returns (dir, how)."""
    import numpy as np
    import plates
    pn = os.path.basename(path).split('_')[0]
    o = plates.orient_overrides(folder).get(pn)
    if o is not None:
        return [float(v) for v in o], 'print_orient.json'
    stl = os.path.splitext(path)[0] + '.stl'
    if os.path.exists(stl):
        from scipy.spatial import ConvexHull
        tris = plates.read_stl(stl).astype(float)
        pts = tris.reshape(-1, 3)
        hull = ConvexHull(pts)
        planes = {}
        for simplex, eq in zip(hull.simplices, hull.equations):
            a, b, c = pts[simplex]
            planes[tuple(np.round(eq, 3))] = planes.get(tuple(np.round(eq, 3)), 0.0) + np.linalg.norm(np.cross(b - a, c - a)) / 2
        nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        tri_area = np.linalg.norm(nrm, axis=1) / 2

        def contact(k):
            on = np.all(np.abs(tris @ np.array(k[:3]) + k[3]) < 0.02, axis=1)
            return tri_area[on].sum()
        best = max(sorted(planes, key=planes.get, reverse=True)[:12], key=lambda k: (round(contact(k), 1), k[2] < 0))
        n = np.array(best[:3]) / np.linalg.norm(best[:3])
        return [round(float(v), 6) for v in n], 'lay-flat guess (plates.py)'
    return [0.0, 0.0, -1.0], 'default -Z'


def _write_json_atomic(path, obj):
    """json.dump to a temp file in the same folder, then os.replace: a killed run never leaves half a cache file."""
    import tempfile
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.tmp-', suffix='.json', dir=d)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(obj, f)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def _read_cache(cf, valid):
    """Cached object, or None when missing or malformed (a malformed entry is deleted, so it is recomputed)."""
    if not os.path.exists(cf):
        return None
    try:
        with open(cf, encoding='utf-8') as f:
            obj = json.load(f)
        if valid(obj):
            return obj
    except (OSError, ValueError):
        pass
    try:
        os.remove(cf)
    except OSError:
        pass
    return None


def _sc_bodies(path, ver):
    """Body count of a .sc from a capped `solidcraft-cli eval` (cached by sha256 of file + tool version).
    Returns ('assembly', None) for -9xxx assembly files (no eval), ('ok', n) or ('error', message); errors are never
    cached."""
    import hashlib
    if re.search(r'-9\d{3}_', os.path.basename(path)):
        return 'assembly', None
    key = hashlib.sha256(open(path, 'rb').read() + json.dumps(['eval-bodies', ver]).encode()).hexdigest()
    cf = os.path.join(CACHE, key + '.json')
    c = _read_cache(cf, lambda o: isinstance(o, dict) and isinstance(o.get('bodies'), int))
    if c is not None:
        return 'ok', c['bodies']
    cmd = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemoryHigh=3.2G', '-p', 'MemorySwapMax=0',
           '--', 'timeout', str(THIN_TIMEOUT), 'solidcraft-cli', 'eval', path]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=THIN_TIMEOUT + 30)
        out = p.stdout
        n = json.JSONDecoder().raw_decode(out[out.index('{'):])[0].get('body_count')
    except Exception as e:  # noqa: BLE001
        return 'error', f'eval failed ({type(e).__name__}: {str(e)[:120]})'
    if not isinstance(n, int):
        return 'error', f'eval gave no body_count ({n!r})'
    _write_json_atomic(cf, {'bodies': n})
    return 'ok', n


def _edge_dist(stl, pts):
    """Distance (mm) from each point to the nearest sharp edge of the STL (dihedral > EDGE_DEG, or an open /
    non-manifold edge). None if the STL cannot be read."""
    import numpy as np
    import plates
    try:
        T = plates.read_stl(stl).astype(float)
    except Exception:  # noqa: BLE001
        return None
    V, inv = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True)
    F = inv.reshape(-1, 3)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(n, axis=1)
    keep = ln > 1e-12
    F, n = F[keep], n[keep] / ln[keep, None]
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    fi = np.tile(np.arange(len(F)), 3)
    e.sort(axis=1)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, fi = e[order], fi[order]
    uniq, start, cnt = np.unique(e, axis=0, return_index=True, return_counts=True)
    sharp = cnt != 2
    two = np.where(cnt == 2)[0]
    a, b = fi[start[two]], fi[start[two] + 1]
    cosang = np.clip(np.einsum('ij,ij->i', n[a], n[b]), -1, 1)
    sharp[two] = cosang < np.cos(np.radians(EDGE_DEG))
    E = uniq[sharp]
    if not len(E):
        return [float('inf')] * len(pts)
    A, B = V[E[:, 0]], V[E[:, 1]]
    AB = B - A
    L2 = np.maximum(np.einsum('ij,ij->i', AB, AB), 1e-18)
    out = []
    for p in np.asarray(pts, float):
        t = np.clip(np.einsum('ij,ij->i', p - A, AB) / L2, 0, 1)
        out.append(float(np.min(np.linalg.norm(A + t[:, None] * AB - p, axis=1))))
    return out


_THIN_OK = {}


def _thin_ok(folder):
    """<folder>/thin_ok.json as {PN: {min_mm, reason}}; a malformed file or entry is dropped with a WARN (once)."""
    if folder not in _THIN_OK:
        _THIN_OK[folder] = _thin_ok_read(folder)
    return _THIN_OK[folder]


def _thin_ok_read(folder):
    tj = f'{folder}/thin_ok.json'
    if not os.path.exists(tj):
        return tj, {}
    try:
        raw = json.load(open(tj, encoding='utf-8'))
        if not isinstance(raw, dict):
            raise ValueError('not a JSON object')
    except (OSError, ValueError) as e:
        report('WARN', 'thin', f'{tj}: unreadable, ignored ({e})')
        return tj, {}
    ok = {}
    for k, v in raw.items():
        if k.startswith('_'):
            continue
        try:
            ok[k] = {'min_mm': float(v.get('min_mm', 0)), 'reason': str(v.get('reason', ''))}
        except (AttributeError, TypeError, ValueError):
            report('WARN', 'thin', f'{tj}: entry {k!r} malformed ({v!r}), dropped')
    return tj, ok


def _thin_targets(sel, explicit):
    """(folder, path) pairs: explicit .step/.sc args; else export STEPs of the selected folders (a folder without STEP
    exports: its cad/*.sc); else STEPs / .sc changed in git status (capped at THIN_CAP)."""
    if explicit:
        return [(p.split('/exports/')[0].split('/cad/')[0], p) for p in explicit], False
    if sel:
        out = []
        for f in sel:
            steps = sorted(p for p in glob.glob(f'{f}/exports/*.step') + glob.glob(f'{f}/exports/*.stp'))
            out += [(f, p) for p in steps] or [(f, p) for p in sorted(glob.glob(f'{f}/cad/*.sc'))]
        return out, False
    st = git('status', '--porcelain', '--untracked-files=all').splitlines()
    ch = [l[3:].split(' -> ')[-1] for l in st if l[:2].strip() != 'D']
    out = [(p.split('/exports/')[0], p) for p in ch if p.lower().endswith(('.step', '.stp')) and '/exports/' in p
           and '_superseded' not in p]
    out += [(p.split('/cad/')[0], p) for p in ch if p.endswith('.sc') and '/cad/' in p]
    return out, True


def _inspect_steps(up):
    """The inspect commands of one thin / overhang run (also the cache key: any parameter change re-runs)."""
    return [{'command': 'inspect.thickness', 'params': {'min': f'{THIN_MIN} mm', 'method': 'ray', 'places': 256}},
            {'command': 'inspect.overhang.report', 'params': {'direction': up, 'angle': OVH_ANGLE, 'angle_tolerance_deg': OVH_TOL}}]


def _thin_run(path, up, workdir):
    """One inspect-only SolidCraft run on a copy: thickness (ray, no edge_margin) + overhang report. Memory-capped."""
    import shutil
    ext = os.path.splitext(path)[1].lower()
    cp = os.path.join(workdir, 'part' + ext)
    shutil.copyfile(path, cp)
    script = [] if ext == '.sc' else [{'command': 'file.insert_step', 'params': {'path': cp}}]
    script += _inspect_steps(up)
    sp, out = os.path.join(workdir, 'probe.json'), os.path.join(workdir, 'out.json')
    with open(sp, 'w') as f:
        json.dump(script, f)
    cmd = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=4G', '-p', 'MemoryHigh=3.2G', '-p', 'MemorySwapMax=0',
           '--', 'timeout', str(THIN_TIMEOUT), 'solidcraft-cli', 'run', sp] + (['--in', cp] if ext == '.sc' else []) + \
          ['--results', '--json-out', out]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=THIN_TIMEOUT + 30)
    if not os.path.exists(out):
        raise RuntimeError(f'exit {p.returncode}: {(p.stderr or p.stdout).strip()[-200:]}')
    with open(out, encoding='utf-8') as f:
        res = json.load(f)
    if isinstance(res, dict) and res.get('error'):
        raise RuntimeError(str(res['error'])[:200])
    return res[-2], res[-1]


def check_thin_overhang(sel, explicit):
    """WARN (never FAIL) on walls thinner than THIN_MIN and on overhangs steeper than OVH_ANGLE in print orientation,
    with SolidCraft 0.70 inspect.thickness / inspect.overhang.report on each printed part (export STEP, or a part .sc).
    0.70 findings (2026-12-23 probes): thickness edge_margin (even 0.001) leaves ~1 point measured (all near_edge), so
    it is not used; method 'ball' reads 0.0 everywhere; ray samples ~1100 points per part ('about a second') and reads
    0.001-0.3 mm where a ray starts at a sharp edge: a thin place below THIN_ARTEFACT within EDGE_NEAR of a sharp edge
    of the part's STL is counted as an edge reading (INFO when they are all there is); one farther from every sharp
    edge (or with no STL to test against) is WARNed as "thin (possible artefact)": it may be a real sliver. Overhang
    reports come back complete: false with trimmed faces unchecked: INFO. Assemblies (.sc with > 3 bodies) are skipped;
    a .sc whose eval fails is WARNed "not checked". Cached by sha256 of the file + the full inspect commands + bed-up
    direction + tool version; cache files are written atomically and a malformed one is dropped and recomputed."""
    import hashlib
    import shutil
    import tempfile
    targets, default_scope = _thin_targets(sel, explicit)
    if default_scope and len(targets) > THIN_CAP:
        report('INFO', 'thin', f'{len(targets) - THIN_CAP} changed parts over the per-run cap {THIN_CAP} not checked '
                               f'(name the folder or files to check them): {[p for _, p in targets[THIN_CAP:]][:6]} ...')
        targets = targets[:THIN_CAP]
    os.makedirs(CACHE, exist_ok=True)
    ver = _sc_version()
    for folder, p in targets:
        if not os.path.exists(p):
            continue
        pn = os.path.basename(p).split('_')[0]
        if p.endswith('.sc'):
            st, nb = _sc_bodies(p, ver)
            if st == 'error':
                report('WARN', 'thin', f'{p}: not checked ({nb})')
                continue
            if st == 'assembly' or nb > 3:
                report('INFO', 'thin', f'{p}: {nb if nb is not None else "assembly (-9xxx)"} bodies (assembly or concept), skipped')
                continue
        try:
            bed, how = _bed_dir(folder, p)
        except Exception as e:  # noqa: BLE001
            bed, how = [0.0, 0.0, -1.0], f'default -Z ({e})'
        up = [-v for v in bed]
        key = hashlib.sha256(open(p, 'rb').read() + json.dumps(['thin-overhang', _inspect_steps(up), ver],
                                                               sort_keys=True).encode()).hexdigest()
        cf = os.path.join(CACHE, key + '.json')
        c = _read_cache(cf, lambda o: isinstance(o, list) and len(o) == 2 and all(isinstance(x, dict) for x in o))
        if c is not None:
            th, ov = c
        else:
            wd = tempfile.mkdtemp(prefix='audit_thin_')
            try:
                th, ov = _thin_run(p, up, wd)
            except Exception as e:  # noqa: BLE001
                report('WARN', 'thin', f'{p}: not checked ({e})')
                continue
            finally:
                shutil.rmtree(wd, ignore_errors=True)
            if not (isinstance(th, dict) and isinstance(ov, dict)):
                report('WARN', 'thin', f'{p}: not checked (unexpected inspect result)')
                continue
            _write_json_atomic(cf, [th, ov])
        bodies = th.get('bodies', [])
        if len(bodies) > 3:
            report('INFO', 'thin', f'{p}: {len(bodies)} bodies (assembly or concept), skipped')
            continue
        tj, ok_thin = _thin_ok(folder)
        real, low = [], []
        for b in bodies:
            for t in b.get('thin_places', []):
                (low if t['thickness'] < THIN_ARTEFACT else real).append(t)
        art, susp = 0, []
        if low:
            stl = os.path.splitext(p)[0] + '.stl'
            dist = _edge_dist(stl, [t['point'] for t in low]) if os.path.exists(stl) else None
            for i, t in enumerate(low):
                if dist is not None and dist[i] <= EDGE_NEAR:
                    art += 1
                else:
                    susp.append((t, None if dist is None else dist[i]))
        if susp:
            ts, dd = min(susp, key=lambda x: x[0]['thickness'])
            report('WARN', 'thin', f'{p}: {len(susp)} readings under {THIN_ARTEFACT} mm away from every sharp edge: thin '
                                   f'(possible artefact), thinnest {ts["thickness"]:.3f} at {[round(v, 2) for v in ts["point"]]} '
                                   f'({ts.get("face_name")}; ' + (f'{dd:.2f} mm from the nearest sharp STL edge' if dd is not None
                                                                  else 'no STL to test edges against') + '): look in the GUI')
        meas = sum(b.get('measured', 0) for b in bodies)
        if real:
            tmin = min(real, key=lambda t: t['thickness'])
            msg = (f'{p}: {len(real)} faces thinner than {THIN_MIN} mm, thinnest {tmin["thickness"]:.2f} at '
                   f'{[round(v, 2) for v in tmin["point"]]} ({tmin["face_name"]}); {meas} points sampled, {art} more faces under {THIN_ARTEFACT} mm (edge readings)')
            lim = ok_thin.get(pn)
            if lim is not None and tmin['thickness'] >= float(lim.get('min_mm', 0)) - 1e-6:
                report('INFO', 'thin', f'{msg}; intended ({tj}: {lim.get("reason", "")})')
            else:
                report('WARN', 'thin', msg)
        elif art:
            report('INFO', 'thin', f'{p}: no wall between {THIN_ARTEFACT} and {THIN_MIN} mm; {art} faces read under '
                                   f'{THIN_ARTEFACT} mm (sharp-edge rays, likely artefacts: look in the GUI if unsure)')
        else:
            report('PASS', 'thin', f'{p}: no wall under {THIN_MIN} mm ({meas} points sampled)')
        area = ov.get('total_area_mm2') or 0.0
        unc = len(ov.get('unchecked', []))
        where = f'build-up {[round(v, 3) for v in up]} from {how}'
        if area >= OVH_WARN_MM2:
            report('WARN', 'overhang', f'{p}: {area:.1f} mm2 over {OVH_ANGLE} deg, steepest {ov.get("steepest_angle_deg") or 0:.0f} deg '
                                       f'at {ov.get("steepest_point_mm")} ({ov.get("face_count")} faces; {where})')
        elif area > 0:
            report('INFO', 'overhang', f'{p}: {area:.2f} mm2 over {OVH_ANGLE} deg ({where})')
        else:
            report('PASS', 'overhang', f'{p}: no overhang over {OVH_ANGLE} deg on measured faces ({where})')
        if not ov.get('complete', True):
            report('INFO', 'overhang', f'{p}: report incomplete, {unc} trimmed faces unchecked by SolidCraft')


def main(argv):
    global QUIET
    QUIET = '-q' in argv
    geo = '--geometry' in argv
    args = [a.rstrip('/') for a in argv if not a.startswith('-')]
    stls = [a for a in args if a.endswith('.stl')]
    parts = [a for a in args if a.lower().endswith(('.step', '.stp', '.sc'))]
    sel = [a for a in args if not a.lower().endswith(('.stl', '.step', '.stp', '.sc'))]
    allf = printlist.folders()
    folders = [f for f in allf if not sel or any(f == s or f.startswith(s + '/') for s in sel)]
    check_parts()
    check_exports(folders)
    for f in folders:
        check_version(f)
    flush_groups()
    check_verify(folders)
    check_links()
    check_prep()
    check_manuals()
    flush_groups()
    check_index(allf)
    check_lfs()
    check_tools()
    check_view()
    if geo:
        check_geometry(stls)
        if '--no-thin' not in argv:
            check_thin_overhang(sel, parts)
    n = {k: sum(1 for r in RESULTS if r[0] == k) for k in ('PASS', 'WARN', 'FAIL')}
    print(f"\naudit: {n['PASS']} PASS, {n['WARN']} WARN, {n['FAIL']} FAIL")
    return 1 if n['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
