#!/usr/bin/env python3
"""Step 0 of every build plan: "Preparation (mise en place)" (user request 2026-12-19).

Everything done to loose parts before step 1 of a build plan: supports and brims off, deburr, ream pivot holes and
test-fit the dowel, tap M2 / M3 holes, cut and chamfer dowels or rod, pre-press / pre-glue sub-assemblies (with the
glue's cure time), lay the parts out on the sorting sheet. Why: nobody has to stop in the middle of the build to tap,
ream, cut a pin or wait for glue, and a part that fails its check shows up before anything is assembled.

    python3 tools/prep.py                      # every folder with a prep.json: rewrite its README section
    python3 tools/prep.py <folder> ...         # only these folders
    python3 tools/prep.py --pictures [<folder>]   # also (re)make docs/build/step0_prep.png
    python3 tools/prep.py --check              # exit 1 if a section is stale / missing its picture, or a later
                                               # build step (to the end of the build plan, plus sections like
                                               # "Test procedure" / "Rod zeroing") still has a tap/ream/cut/glue/
                                               # drill/saw/heat-set insert/threadlocker/epoxy/solder instruction
                                               # without "(prepared in step 0)", or build/manuals/<ASSY>/
                                               # manifest.json does not start with step 0; lists plans without one

Source of truth: <folder>/prep.json (hand-maintained, like fasteners.json):
    {"assembly": "GRIP-9028",                      # optional, for titles
     "intro": "one or two sentences",               # optional
     "tools": [{"tool": "Hand reamer Ø3.0 H7", "ref": "base/README.md In stock (not stated)", "for": "pivot holes"}],
     "parts": [{"pn": "GRIP-0203", "qty": 1,       # qty optional: counted from the assembly like the print list
                "label": "optional group title",    # default "<PN> <name> ×qty" (PARTS.md name)
                "items": [{"action": "ream", "feature": "Ø3.3 cheek holes (2)", "tool": "Ø3.3 drill by hand",
                           "check": "MCP pin GRIP-0237 turns in the cheek without play", "cure_min": 0}]}],
     "layout": "text for the last line (lay out on the sort sheet)",   # optional; default text
     "later_ok": [{"match": "| C2 |", "why": "reaming is the coupon test itself"}],   # optional: later lines whose
                                                    # tap/ream/... word is not preparation (shown by --check, with why)
     "before": "**1. Bench",                        # first insert: the block goes before the first line starting
                                                    # with this (later runs replace the block between the markers)
     "heading": 3,                                  # heading level of "Step 0" (default 3)
     "picture": {"mode": "render" | "sortsheet",    # render: build_guide_named.render_step of every printed part
                 "highlight": ["GRIP-0203", ...]}}  # copied out of the assembly and laid out in a grid (prep parts
                                                    # coloured + named, max 8); sortsheet: sort-sheet page + checklist
Actions: supports, deburr, ream, tap, cut, chamfer, glue, press, test-fit, insert, check, layout.
Every block carries the standard NEEDS PRINT TEST line (PRINT_TEST): the step-0 procedure is new for every kit.

The section is written between <!-- prep:start --> and <!-- prep:end -->, right before build step 1, as ONE block
without blank lines (tools/serve_docs.py takes the first step's text from the last paragraph block before its picture),
part groups as #### headings (they end a list without a blank line in CommonMark too). Build plans whose steps are
table rows get a one-row table (step 0) at the end of the block, so the manual lists step 0 first.
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts  # noqa: E402
import printlist  # noqa: E402

ROOT = parts.ROOT
START, END = '<!-- prep:start -->', '<!-- prep:end -->'
PIC = 'docs/build/step0_prep.png'
TITLE = 'Step 0: Preparation (mise en place)'
POINTER = '(prepared in step 0)'
POINTER_RE = re.compile(r'\(prepared in step 0[^)]*\)')
VERB = {'supports': 'Clean up', 'deburr': 'Deburr', 'ream': 'Ream', 'tap': 'Tap', 'cut': 'Cut',
        'chamfer': 'Chamfer', 'glue': 'Pre-glue', 'press': 'Pre-press', 'test-fit': 'Test-fit', 'check': 'Check',
        'layout': 'Lay out', 'insert': 'Set heat-set inserts'}
TRIVIAL = {'supports', 'deburr', 'layout', 'check'}
# instruction words that belong in step 0: a later build-step line holding one needs the POINTER
LATER_RE = re.compile(r'\b(tap|taps|tapped|tapping|ream|reams|reamed|reaming|reamer|cut|cuts|cutting|glue|glues|'
                      r'glued|gluing|superglue|drill|drills|drilled|drilling|saw|sawn|sawing|loctite|threadlocker|'
                      r'thread-?locker|thread-?lock|epoxy|solder|soldered|soldering|heat-?set|heatset|melt|melted)\b|'
                      r'\b(threaded|brass|knurled)\s+inserts?\b|\binserts?\s+tip\b|'
                      r'\b(cyanoacrylate|countersinks?|countersunk|countersinking|sand|sanded|sanding|sandpaper)\b|'
                      r'\bpress[- ]fit(s|ted|ting)?\b|'
                      # bare insert as hardware: "4 M3 inserts", "M3 lock insert"; "insert the pin" is a verb
                      # (a number or an M size before it; "the insert" is often a TPU pad, "into the inserts" a screw)
                      r'\b(\d+|two|three|four|five|six)\s*(×\s*)?(M\d(\.\d)?\s+)?inserts?\b|'
                      r'\bM\d(\.\d)?\s+(lock\s+)?inserts?\b', re.I)
# '## ' sections after the build plan that are still build instructions (scanned for LATER words like the plan)
CONT_RE = re.compile(r'^##\s+(build\b|assembl|test procedure|how to test|calibrat|[^\n]*\bzeroing\b)', re.I)
PRINT_TEST = ('**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a '
              'real build of this kit yet; note what fails or is missing and fix prep.json.')
# '## ' sections ABOVE the build plan that are procedures step 0 refers to (Assembly/Build there are descriptions)
BEFORE_RE = re.compile(r'^##\s+([^\n]*\bzeroing\b|test procedure|how to test|calibrat)', re.I)
CA_RE = re.compile(r'\bCA\b')
ITEM_RE = re.compile(r'^\s*(\d+[a-z]?\.|[-*+])\s')       # list item start: a block of its own


def load(folder):
    p = os.path.join(ROOT, folder, 'prep.json')
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as fh:
        return json.load(fh)


def counts(folder):
    """Printed qty per PN, as the print list counts them (assembly components, else 1 per STL)."""
    a = printlist.assembly_counts(os.path.join(ROOT, folder, 'cad'))
    if a:
        return dict(a[1])
    out = {}
    for p in glob.glob(os.path.join(ROOT, folder, 'exports', '*.stl')):
        m = printlist.STL_RE.match(os.path.basename(p))
        if m:
            out[m.group(1)] = 1
    return out


def sort_sheet_pngs(folder):
    return sorted(glob.glob(os.path.join(ROOT, folder, 'docs', '*_sort-sheet_A4_p*.png')),
                  key=lambda p: int(re.search(r'_p(\d+)\.png$', p).group(1)))


def sort_sheet_pdf(folder):
    g = sorted(glob.glob(os.path.join(ROOT, folder, 'docs', '*_sort-sheet_A4.pdf')))
    return os.path.relpath(g[0], os.path.join(ROOT, folder)) if g else None


def group_title(folder, g, qty):
    if g.get('label'):
        return g['label']
    pn = g.get('pn', '')
    nm = parts.register().get(pn, {}).get('Name', '?') if pn.split('-')[0] != 'LIB' else ''
    q = g.get('qty', qty.get(pn))
    return f'{pn} {nm}'.strip() + (f' ×{q}' if q else '')


def item_text(it):
    s = f"**{VERB.get(it['action'], it['action'].capitalize())}:**"
    if it.get('feature'):
        s += ' ' + it['feature'].rstrip('.')
    s += '.'
    if it.get('tool'):
        s += f" Tool: {it['tool'].rstrip('.')}."
    if it.get('check'):
        s += f" Check: {it['check'].rstrip('.')}."
    if it.get('cure_min'):
        s += f" Wait {it['cure_min']} min ({it.get('cure_why', 'glue cure')}) before you use the part."
    return s


def summary(folder, data, qty, numbered=False):
    """One-paragraph version of the checklist for a table cell (no '|'): the parts per kind of work."""
    by_act, n = {}, len(qty) or sum(1 for g in data['parts'] if g.get('pn'))
    for g in data['parts']:
        for it in g['items']:
            if it['action'] in TRIVIAL:
                continue
            who = g.get('pn') or g.get('label', '')
            by_act.setdefault(VERB.get(it['action'], it['action']).lower(), [])
            if who not in by_act[VERB.get(it['action'], it['action']).lower()]:
                by_act[VERB.get(it['action'], it['action']).lower()].append(who)
    head = '**Preparation (mise en place).**' if numbered else f'**{TITLE}.**'
    work = '; '.join(f"{a} {', '.join(w)}" for a, w in by_act.items())
    t = (f"{head} Before step 1 do the step-0 checklist above: clean up all {n} printed part types (brims, supports, "
         f"deburr)" + (f"; {work}" if work else '') + '; then lay every part out (on the sorting sheet where there is one).')
    return t.replace('|', '/')


def is_table_plan(text):
    """True if the build plan's steps are table rows with pictures (2 or more rows outside the prep block)."""
    t = strip_block(text)
    sec = build_plan_section(t)
    if sec is None:
        return None
    rows = [l for l in sec[2].split('\n') if l.startswith('|') and re.search(r'!\[[^\]]*\]\((?!.*sort-sheet)', l)]
    return rows if len(rows) >= 2 else None


def build_block(folder, data, text):
    qty = counts(folder)
    h = '#' * data.get('heading', 3)
    out = [START, '<!-- generated by tools/prep.py from prep.json; edit that file -->', f'{h} {TITLE}']
    intro = data.get('intro') or ('Do all of this to the loose parts before step 1, so the build never stops for a '
                                  'tap, a reamer, a cut or glue, and a part that fails its check shows up now.')
    out.append(intro if intro.rstrip().endswith(('.', ')', '!', ':')) else intro.rstrip() + '.')
    out.append(PRINT_TEST)
    if data.get('tools'):
        ts = []
        for t in data['tools']:
            s = t['tool']
            if t.get('ref'):
                s += f" ({t['ref']})"
            if t.get('for'):
                s += f": {t['for']}"
            ts.append(s)
        out.append('**Tools:** ' + '; '.join(ts) + '.')
    hh = h + '#'
    for g in data['parts']:
        out.append(f'{hh} {group_title(folder, g, qty)}')
        out += [f'- [ ] {item_text(it)}' for it in g['items']]
    out.append(f'{hh} Lay out')
    pdf = sort_sheet_pdf(folder)
    lay = data.get('layout') or (('Lay every part on its outline on the sorting sheet' +
                                  f' ([PDF]({pdf}), print at 100 %)' +
                                  ', the prepared ones with their checks done. Check: no outline is left empty.') if pdf
                                 else ('Lay every part out on the bench, grouped by build step, as in the step-0 '
                                       'picture (this version has no sorting-sheet PDF). Check: every print-list '
                                       'quantity is there.'))
    out.append(f'- [ ] **Lay out:** {lay}')
    rows = is_table_plan(text)
    alt = 'Step 0: the parts laid out, the ones with preparation work coloured and named'
    if rows:
        out += first_row_table(text, rows, f'![0]({PIC})', lambda num: summary(folder, data, qty, num))
    else:
        out.append(f'![{alt}]({PIC})')
    out.append(END)
    return '\n'.join(out)


def first_row_table(text, rows, img, summ):
    """Copy the header of the step table and write a step-0 row in the same cell layout."""
    lines = strip_block(text).split('\n')
    i = lines.index(rows[0])
    j = i
    while j > 0 and lines[j - 1].startswith('|'):
        j -= 1
    head = lines[j:i]                    # header + separator
    cells = [c.strip() for c in rows[0].strip().strip('|').split('|')]
    new, done = [], False
    for c in cells:
        if re.search(r'!\[', c):
            new.append(img)
        elif re.fullmatch(r'\d+[a-z]?\.?', c):
            new.append('0')
        elif not done:
            new.append(('0. ' + summ(True)) if re.match(r'^\d+[a-z]?\.\s', c) else summ(False))
            done = True
        else:
            new.append('')
    return head + ['| ' + ' | '.join(new) + ' |']


def strip_block(text):
    if START in text and END in text:
        a, b = text.index(START), text.index(END) + len(END)
        return text[:a] + text[b:].lstrip('\n')
    return text


def build_plan_section(text):
    """(start, end, section text) of the '## Build plan…' section, else of the section holding the prep block."""
    lines = text.split('\n')
    st = next((i for i, l in enumerate(lines) if re.match(r'^##\s+build plan', l, re.I)), None)
    if st is None:
        st = next((i for i, l in enumerate(lines) if START in l), None)
        if st is None:
            return None
        while st > 0 and not re.match(r'^#{1,2}\s', lines[st]):
            st -= 1
    en = next((i for i in range(st + 1, len(lines)) if re.match(r'^#{1,2}\s', lines[i])), len(lines))
    return st, en, '\n'.join(lines[st:en])


def place(text, block, data, folder):
    if START in text and END in text:
        a, b = text.index(START), text.index(END) + len(END)
        return text[:a] + block + text[b:]
    anchor = data.get('before')
    if not anchor:
        raise SystemExit(f'{folder}/prep.json: no prep markers in the README yet and no "before" anchor')
    lines = text.split('\n')
    k = next((i for i, l in enumerate(lines) if l.startswith(anchor)), None)
    if k is None:
        raise SystemExit(f'{folder}/prep.json: anchor {anchor!r} not found in README.md')
    return '\n'.join(lines[:k] + [block, ''] + lines[k:])


def later_regions(text):
    """[(first line number, region text)] to scan: from the end of the prep block to the end of the build plan, running
    on over following '## ' sections that are still build instructions (CONT_RE: Test procedure, How to test, Rod
    zeroing, ...), plus any other CONT_RE section of the README (e.g. a Rod zeroing procedure above the build plan)."""
    if END not in text:
        return []
    hd = re.compile(r'^#{1,2}\s', re.M)
    a = text.index(END) + len(END)
    rest = text[a:]
    m = hd.search(rest)
    while m and CONT_RE.match(rest[m.start():].split('\n', 1)[0]):
        m = hd.search(rest, m.end())
    end = a + (m.start() if m else len(rest))
    out = [(text[:a].count('\n') + 1, text[a:end])]
    for mm in re.finditer(r'^##\s.*$', text, re.M):
        if a <= mm.start() < end or not CONT_RE.match(mm.group(0)):
            continue
        if mm.start() < a and not BEFORE_RE.match(mm.group(0)):       # above the plan only reference procedures
            continue
        n = hd.search(text, mm.end())
        stop = n.start() if n else len(text)
        if START in text[mm.start():stop] or END in text[mm.start():stop]:    # the build plan itself: done above
            continue
        out.append((text[:mm.start()].count('\n') + 1, text[mm.start():stop]))
    return out


def later_violations(text):
    """Paragraph blocks after the prep block (later_regions) with a tap/ream/cut/glue/drill/saw/insert/... word and no
    "(prepared in step 0…)" pointer anywhere in the same block (a block = lines up to a blank line or the next list item; a table row
    or a heading is its own block). Link targets, picture paths and code spans are not read."""
    bad = []
    for base_line, region in later_regions(text):
        region = re.sub(r'<!--.*?-->', lambda mm: '\n' * mm.group(0).count('\n'), region, flags=re.S)
        blocks, cur = [], []
        for k, line in enumerate(region.split('\n')):
            if cur and ITEM_RE.match(line):              # a list item starts its own block (its pointer is its own)
                blocks.append(cur)
                cur = []
            if not line.strip() or line.startswith(('|', '#')):
                if cur:
                    blocks.append(cur)
                cur = []
                if line.strip():
                    blocks.append([(k, line)])
                continue
            cur.append((k, line))
        if cur:
            blocks.append(cur)
        for bl in blocks:
            if any(POINTER_RE.search(l) for _, l in bl):
                continue
            for k, line in bl:
                plain = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', line)      # link targets / picture paths
                plain = re.sub(r'`[^`]*`', '', plain)                        # code spans (file names)
                if LATER_RE.search(plain) or CA_RE.search(plain):
                    bad.append((base_line + k, line.strip()[:160]))
    return sorted(set(bad))


def first_step_ok(folder):
    """The manual (tools/serve_docs.py's README parser) must list the step-0 picture as its first step."""
    import serve_docs
    rel = os.path.join(folder, 'README.md')
    bp = serve_docs.build_plan(rel)
    if bp is None:
        return True, 'no "## Build plan" section (no manual)'
    if not bp.get('steps'):
        return False, 'the build plan has no picture steps'
    first = bp['steps'][0]['images']
    want = os.path.normpath(os.path.join(folder, PIC))
    return (want in first), f'first manual step pictures {first}'


def manifest_ok(folder):
    """build/manuals/<ASSY>/manifest.json of this folder (tools/manuals.py, gitignored) must start with step 0.
    [(manifest path, ok, first step png)] for every manifest whose README is in this folder ([] if none)."""
    out = []
    want = os.path.normpath(os.path.join(folder, PIC))
    for mp in sorted(glob.glob(os.path.join(ROOT, 'build', 'manuals', '*', 'manifest.json'))):
        try:
            with open(mp, encoding='utf-8') as fh:
                man = json.load(fh)
        except (OSError, ValueError):
            out.append((os.path.relpath(mp, ROOT), False, 'unreadable'))
            continue
        if os.path.normpath(os.path.dirname(man.get('readme') or '')) != os.path.normpath(folder):
            continue
        first = os.path.normpath(man['steps'][0]['png']) if man.get('steps') else None
        out.append((os.path.relpath(mp, ROOT), first == want, first))
    return out


# ---------- pictures ----------

def picture(folder, data, record=None):
    mode = (data.get('picture') or {}).get('mode', 'sortsheet')
    if mode == 'render':
        return render_picture(folder, data, record)
    if record:
        return None
    return sortsheet_picture(folder, data)


def _assembly_sc(folder):
    for p in sorted(glob.glob(os.path.join(ROOT, folder, 'cad', '*.json'))):
        if printlist.ASSY_RE.match(os.path.basename(p)):
            sc = p[:-5] + '.sc'
            if os.path.exists(sc):
                return os.path.relpath(sc, ROOT)
    return None


def render_picture(folder, data, record=None, sc=None):
    """Every printed part copied out of the assembly (solid.move copy) and laid out in a grid beside it; the parts
    with preparation work coloured and named (build_guide_named.render_step), the others grey."""
    import build_guide_named as bg
    sc = sc or _assembly_sc(folder)
    if not sc:
        raise SystemExit(f'{folder}: picture.mode "render" needs an assembly .sc in cad/ (none found); '
                         'use picture.mode "sortsheet"')
    allb = bg.bodies(sc)
    qty = counts(folder)
    reg = parts.register()
    pn_of = lambda b: b.split('_')[0]                       # noqa: E731
    one = {}
    for b in allb:                                         # one body per printed PN
        pn = pn_of(b)
        if pn in qty and pn not in one:
            one[pn] = b
    if not one:
        raise SystemExit(f'{folder}: no body of {sc} matches a printed PN of the print list; '
                         'use picture.mode "sortsheet"')
    hl = (data.get('picture') or {}).get('highlight')
    unknown = [p for p in hl or [] if p not in one]
    if unknown:
        print(f'WARNING {folder}: picture.highlight PNs not among the assembly bodies, left out: {unknown}')
    if hl is None:
        hl = [g['pn'] for g in data['parts'] if g.get('pn') and any(it['action'] not in TRIVIAL for it in g['items'])][:8]
    hl = [p for p in hl if p in one][:8]
    # grid: biggest first, rows of fixed width
    order = sorted(one, key=lambda p: -(allb[one[p]]['max'][1] - allb[one[p]]['min'][1]))
    order = [p for p in hl] + [p for p in order if p not in hl]
    lo = [min(allb[b]['min'][i] for b in allb) for i in range(3)]
    hi = [max(allb[b]['max'][i] for b in allb) for i in range(3)]
    gap = 8.0
    sizes = {p: [allb[one[p]]['max'][i] - allb[one[p]]['min'][i] for i in range(3)] for p in order}
    tot = sum((s[0] + gap) * (s[1] + gap) for s in sizes.values())
    row_w = max(max(s[0] for s in sizes.values()), (tot ** 0.5) * 1.4)
    x0, y0 = hi[0] + 60.0, lo[1]
    x, y, row_h = x0, y0, 0.0
    drive, lay = [], {}
    for p in order:
        s = sizes[p]
        if x > x0 and x + s[0] > x0 + row_w:
            x, y, row_h = x0, y + row_h + gap, 0.0
        b = one[p]
        t = [x - allb[b]['min'][0], y - allb[b]['min'][1], 0.0 - allb[b]['min'][2]]
        nm = f'PREP_{p.replace("-", "")}'
        drive.append({"command": "solid.move", "params": {"bodies": [b], "translate": [round(v, 3) for v in t],
                                                          "copy": True, "body_name": nm, "name": nm}})
        lay[nm] = {'min': [allb[b]['min'][i] + t[i] for i in range(3)], 'max': [allb[b]['max'][i] + t[i] for i in range(3)]}
        x += s[0] + gap
        row_h = max(row_h, s[1])
    names = {f'PREP_{p.replace("-", "")}': p for p in order}
    new = [n for n, p in names.items() if p in hl]
    placed = [n for n in names if n not in new]
    labels = {}
    for n in new:
        p = names[n]
        g = next((g for g in data['parts'] if g.get('pn') == p), {'items': []})   # highlighted, no prep group
        acts = ', '.join(dict.fromkeys(VERB.get(it['action'], it['action']).lower() for it in g['items']
                                       if it['action'] not in TRIVIAL))
        acts = acts or ', '.join(dict.fromkeys(VERB.get(it['action'], it['action']).lower() for it in g['items'])) or 'see step 0'
        labels[n] = f"{p} {reg.get(p, {}).get('Name', '')} ×{qty.get(p, 1)}\n  {acts}"
    ub = bg._union(list(lay.values()))
    c = [(ub['min'][i] + ub['max'][i]) / 2 for i in range(3)]
    diag = sum((ub['max'][i] - ub['min'][i]) ** 2 for i in range(2)) ** 0.5     # footprint (seen from above)
    k = float((data.get('picture') or {}).get('distance_scale', 1.0))   # >1 zooms out (a tall layout cut by the title)
    camera = bg.cam([c[0] - 0.08 * diag, c[1], c[2]], 0, 88, max(90.0, 0.95 * diag + 30) * k)
    allb2 = dict(allb, **lay)
    out_png = os.path.join(folder, PIC)
    os.makedirs(os.path.join(ROOT, folder, 'docs', 'build'), exist_ok=True)
    title = 'Step 0: preparation - every printed part laid out; coloured = prep work'
    if record:
        os.environ['BUILD_GUIDE_RECORD'] = record
    try:
        bg.render_step(sc, out_png, allb2, title, placed, new, labels, [], camera, drive, helpers=list(lay))
    finally:
        if record:
            del os.environ['BUILD_GUIDE_RECORD']
    return out_png


def _font(bold, size):
    """DejaVu Sans if installed, else Liberation Sans, else PIL's built-in font."""
    from PIL import ImageFont
    for p in (('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else
               '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
              ('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf' if bold else
               '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf')):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size)
    except TypeError:                                    # Pillow < 10.1
        return ImageFont.load_default()


def sortsheet_picture(folder, data):
    """Sorting-sheet page(s) with a title band and the step-0 checklist (counts per part) beside it."""
    from PIL import Image, ImageDraw
    import textwrap
    import tempfile
    pngs = sort_sheet_pngs(folder)
    td = None
    if not pngs:                       # sorting sheet without page PNGs (older): draw its pages in a temp dir only
        import sortsheet
        td = tempfile.mkdtemp(prefix='prep-sort-')
        stem, items = sortsheet.part_items(folder)
        pages_ = sortsheet.paginate(items)
        root = sortsheet.ROOT
        try:
            sortsheet.ROOT = td
            sortsheet.render(folder, stem, pages_, (stem, 'sorting-sheet outlines (the PDF in docs/ has no page pictures yet)'))
        finally:
            sortsheet.ROOT = root
        pngs = sorted(glob.glob(os.path.join(td, folder, 'docs', '*_p*.png')))
    pages = [Image.open(p).convert('RGB') for p in pngs[:2]]
    if td:
        import shutil
        shutil.rmtree(td)
    H = 1000
    pages = [im.resize((int(im.width * H / im.height), H)) for im in pages]
    PW = 720
    W = sum(im.width for im in pages) + 20 * (len(pages) + 1) + PW
    img = Image.new('RGB', (W, H + 90), (250, 250, 252))
    dr = ImageDraw.Draw(img)
    fb, f, fpb = _font(True, 30), _font(False, 19), _font(True, 19)
    dr.text((20, 22), 'Step 0: preparation (mise en place) - lay the parts on the sorting sheet', fill=(20, 20, 30), font=fb)
    x = 20
    for im in pages:
        img.paste(im, (x, 80))
        dr.rectangle((x - 1, 79, x + im.width, 80 + H), outline=(120, 120, 130))
        x += im.width + 20
    px, py = x + 10, 86
    qty = counts(folder)
    for g in data['parts']:
        head = group_title(folder, g, qty)
        dr.text((px, py), head[:58], fill=(20, 20, 30), font=fpb)
        py += 26
        acts = [VERB.get(it['action'], it['action']).lower() + (f" ({it['feature']})" if it['action'] not in TRIVIAL
                                                                 and it.get('feature') else '') for it in g['items']]
        for ln in textwrap.wrap('- ' + '; '.join(acts), 62)[:3]:
            col = (180, 60, 20) if any(it['action'] not in TRIVIAL for it in g['items']) else (60, 60, 70)
            dr.text((px + 10, py), ln, fill=col, font=f)
            py += 23
        py += 6
        if py > H + 40:
            dr.text((px, py), '... (full list in the README)', fill=(60, 60, 70), font=f)
            break
    out = os.path.join(ROOT, folder, PIC)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    print(os.path.relpath(out, ROOT))
    return out


def record_step0(folder, rec, sc=None):
    """For tools/manuals.py: append step 0's render_step record line (render mode only), drawn from `sc` (the
    assembly .sc the guide records; default: the folder's first assembly). True if recorded."""
    data = load(folder)
    if not data or (data.get('picture') or {}).get('mode') != 'render':
        return False
    render_picture(folder, data, record=rec, sc=sc)
    return True


# ---------- main ----------

def folders():
    return sorted(os.path.relpath(os.path.dirname(p), ROOT) for p in glob.glob(os.path.join(ROOT, '**', 'prep.json'),
                                                                                 recursive=True)
                  if '/_superseded/' not in p and '/.agent-state/' not in p and '/build/' not in p)


def no_prep_plans():
    import serve_docs
    out = []
    for r in serve_docs.readmes():
        with open(os.path.join(ROOT, r), encoding='utf-8') as fh:
            t = fh.read()
        if START in t:
            continue
        try:
            if serve_docs.build_plan(r):
                out.append(r)
        except OSError:
            pass
    return out


def main(argv):
    check = '--check' in argv
    pics = '--pictures' in argv
    targets = [a.rstrip('/') for a in argv if not a.startswith('--')] or folders()
    bad = 0
    for folder in targets:
        data = load(folder)
        if data is None:
            print(f'MISSING {folder}/prep.json')
            bad = 1
            continue
        readme = os.path.join(ROOT, folder, 'README.md')
        with open(readme, encoding='utf-8') as fh:
            text = fh.read()
        new = place(text, build_block(folder, data, text), data, folder)
        if pics and not check:
            picture(folder, data)
        if new == text:
            print(f'ok      {folder}')
        elif check:
            print(f'STALE   {folder}/README.md')
            bad = 1
        else:
            with open(readme, 'w', encoding='utf-8') as fh:
                fh.write(new)
            print(f'updated {folder}/README.md')
        if check:
            if not os.path.exists(os.path.join(ROOT, folder, PIC)):
                print(f'NOPIC   {folder}/{PIC}')
                bad = 1
            allowed = data.get('later_ok', [])
            for ln, t in later_violations(new):
                ok_ = next((a for a in allowed if a['match'] in t), None)
                if ok_:
                    print(f'later-ok {folder}/README.md:{ln}: {t[:70]}… (prep.json later_ok: {ok_["why"]})')
                    continue
                print(f'LATER   {folder}/README.md:{ln}: tap/ream/cut/glue after step 0 without "{POINTER}": {t}')
                bad = 1
            ok, why = first_step_ok(folder)
            if not ok:
                print(f'ORDER   {folder}: step 0 is not the first manual step ({why})')
                bad = 1
            mans = manifest_ok(folder)
            if not mans:
                print(f'note    {folder}: no build/manuals manifest (manual is the README slideshow; not checked)')
            for mp, ok, first in mans:
                if not ok:
                    print(f'MANIFEST {mp}: steps[0] is {first}, not step 0 ({PIC}); run tools/manuals.py')
                    bad = 1
            if PRINT_TEST not in new:
                print(f'NOTEST  {folder}: step-0 block without the NEEDS PRINT TEST line')
                bad = 1
    if check and not [a for a in argv if not a.startswith('--')]:
        for r in no_prep_plans():
            print(f'NOPREP  {r} (build plan without a step 0)')
            bad = 1
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
