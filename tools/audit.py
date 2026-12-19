#!/usr/bin/env python3
"""Repo-wide mechanical audit: the checks a script can do so no agent has to be trusted on them.

    python3 tools/audit.py                    all checks, every version folder
    python3 tools/audit.py <folder> ...       per-folder checks only for these folders (repo checks still run)
    python3 tools/audit.py --geometry [stl …] also print-geometry checks (islands, slender features) on the given
                                              STLs, or on every new/changed export STL when none are given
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
    xs = np.arange(h / 2, mx[0], h)
    ys = np.arange(h / 2, mx[1], h)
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


def geometry(stl, down):
    """Islands (no support under a layer region) and slender features: a run of layers whose region keeps a small
    area and hangs from one region below; flag height / sqrt(min area) > 5 and height > 8 mm (GRIP-0181 X1 handle:
    3.5 x 6 x 30 -> 6.5, failed twice)."""
    import numpy as np
    from scipy import ndimage
    import plates
    T = plates.lay_flat(plates.read_stl(stl).astype(float), down)
    occ, h, lh = voxels(T)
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


def main(argv):
    global QUIET
    QUIET = '-q' in argv
    geo = '--geometry' in argv
    args = [a.rstrip('/') for a in argv if not a.startswith('-')]
    stls = [a for a in args if a.endswith('.stl')]
    sel = [a for a in args if not a.endswith('.stl')]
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
    flush_groups()
    check_index(allf)
    check_lfs()
    check_tools()
    check_view()
    if geo:
        check_geometry(stls)
    n = {k: sum(1 for r in RESULTS if r[0] == k) for k in ('PASS', 'WARN', 'FAIL')}
    print(f"\naudit: {n['PASS']} PASS, {n['WARN']} WARN, {n['FAIL']} FAIL")
    return 1 if n['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
