#!/usr/bin/env python3
"""Small read-only web server to read product READMEs (build plans with pictures) in a browser.

    python3 tools/serve_docs.py                 # http://127.0.0.1:8765 (this computer only)
    python3 tools/serve_docs.py --lan           # also reachable from phone/tablet on the home network
    python3 tools/serve_docs.py --port 9000

Index page lists every README.md in the repo; /view/<folder>/README.md renders one (stdlib only,
small Markdown subset: headings, paragraphs, lists, tables, images, links, bold/italic/code,
HTML comments dropped). Only README.md files and pictures/PDFs inside the repo are served;
nothing can be written.

Assembly manuals: /manuals lists every README with a "## Build plan" section; /manuals/<ASSY> is one manual on its
own page, /manuals/<ASSY>/print the same as one printable page (A4, one block per step: picture, parts box, text, tick
box). README task lists ("- [ ]", the step-0 checklists) are real checkboxes and "wait N min"-style cure times get a
timer button (tools/web/workshop.js; ticks in this browser's localStorage). A README that opens with a
'> [!WARNING]' "Do not build" callout gets a red banner on its manual pages. Assemblies with data from tools/manuals.py (build/manuals/<ASSY>/manifest.json + pose .glb files) get an
animated 3D viewer (three.js, vendored in tools/web/three, no CDN); the others a slideshow of the README's step
pictures. Step text comes from the README at request time; in it "Warning:" / "Check:" lines become coloured boxes and
"NEEDS PRINT TEST" / "NEEDS CHECK" coloured tags (callouts), and a "**Tools:**" line feeds the viewer's parts box. Also served: /web/ (tools/web: the viewer's scripts)
and /manual-data/ (build/manuals: .json and .glb only).
"""
import hashlib
import html
import http.server
import json
import os
import re
import socket
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif',
         '.svg': 'image/svg+xml', '.pdf': 'application/pdf', '.webp': 'image/webp'}
SKIP = {'.git', '.agent-state', 'node_modules', '_superseded', '.claude'}
WEB = os.path.join(ROOT, 'tools', 'web')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import manuals as manuals_data  # noqa: E402  (stdlib only; mark_relisted: the parts box's "from step N" rule)
MANUAL_DATA = os.path.join(ROOT, 'build', 'manuals')
WEB_TYPES = {'.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.md': 'text/plain; charset=utf-8',
             '': 'text/plain; charset=utf-8'}
DATA_TYPES = {'.json': 'application/json', '.glb': 'model/gltf-binary'}

CSS = """
body{font:16px/1.5 system-ui,sans-serif;max-width:1100px;margin:0 auto;padding:12px 16px;color:#222;background:#fafafa}
img{max-width:100%;height:auto;border:1px solid #ddd;background:#fff}
table{border-collapse:collapse;margin:8px 0;display:block;overflow-x:auto}
td,th{border:1px solid #ccc;padding:3px 7px;vertical-align:top;font-size:14px}
th{background:#eee} code{background:#eee;padding:0 3px;border-radius:3px;font-size:90%}
pre{background:#eee;padding:8px;overflow-x:auto} h1,h2,h3{line-height:1.2}
nav{position:sticky;top:0;background:#fafafa;padding:6px 0;border-bottom:1px solid #ddd;font-size:14px;z-index:1}
nav a{margin-right:10px} .toc{columns:2;font-size:14px} li{margin:2px 0}
"""


def inline(t, base):
    """Inline Markdown on already-escaped text."""
    def img(m):
        return f'<img alt="{m.group(1)}" src="{link(m.group(2), base)}" loading="lazy">'
    def a(m):
        return f'<a href="{link(m.group(2), base)}">{m.group(1)}</a>'
    parts = re.split(r'(`[^`]+`)', t)
    out = []
    for p in parts:
        if p.startswith('`') and p.endswith('`') and len(p) > 1:
            out.append(f'<code>{p[1:-1]}</code>')
            continue
        p = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)[^)]*\)', img, p)
        p = re.sub(r'(?<!!)\[([^\]]+)\]\(([^)\s]+)[^)]*\)', a, p)
        p = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', p)
        p = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', p)
        out.append(p)
    return ''.join(out)


def link(target, base):
    target = html.unescape(target)
    if re.match(r'^[a-z]+:', target) or target.startswith('#'):
        return html.escape(target, quote=True)
    path, _, frag = target.partition('#')
    full = os.path.normpath(os.path.join(base, path))
    if full.endswith('README.md') or os.path.isdir(os.path.join(ROOT, full)):
        if os.path.isdir(os.path.join(ROOT, full)):
            full = os.path.join(full, 'README.md')
        url = '/view/' + urllib.parse.quote(full)
    else:
        url = '/file/' + urllib.parse.quote(full)
    return html.escape(url + ('#' + frag if frag else ''), quote=True)


def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', re.sub(r'<[^>]+>', '', t).lower()).strip('-')


TASK_RE = re.compile(r'^\[( |x|X)\]\s+')
GH_TITLE = {'note': '&#9432; Note', 'tip': '&#10003; Tip', 'important': '&#10071; Important', 'warning': '&#9888; Warning',
            'caution': '&#9888; Caution'}


def task_key(heading, text, n):
    """Key of one '- [ ]' item in localStorage: a hash of its text, with the heading it sits under and its repeat count
    there (the step-0 checklists repeat the same 'Clean up' line for several parts)."""
    return hashlib.sha1(f'{heading}\n{text}\n{n}'.encode()).hexdigest()[:12]


def render(md, base):
    md = re.sub(r'<!--.*?-->', '', md, flags=re.S)
    lines = md.split('\n')
    out, toc, i = [], [], 0
    heading, seen = '', {}                       # for task keys: the last heading and repeats under it
    while i < len(lines):
        l = lines[i]
        if l.startswith('```'):
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'):
                j += 1
            out.append('<pre>' + html.escape('\n'.join(lines[i + 1:j])) + '</pre>')
            i = j + 1
            continue
        m = re.match(r'^(#{1,6})\s+(.*)', l)
        if m:
            n, txt = len(m.group(1)), inline(html.escape(m.group(2)), base)
            heading, seen = m.group(2).strip(), {}
            s = slug(txt)
            if n <= 3:
                toc.append((n, s, re.sub(r'<[^>]+>', '', txt)))
            out.append(f'<h{n} id="{s}">{txt}</h{n}>')
            i += 1
            continue
        if l.startswith('|') and i + 1 < len(lines) and re.match(r'^\|[\s:|-]+\|?\s*$', lines[i + 1]):
            cells = lambda r: [c.strip() for c in r.strip().strip('|').split('|')]
            rows = ['<tr>' + ''.join(f'<th>{inline(html.escape(c), base)}</th>' for c in cells(l)) + '</tr>']
            i += 2
            while i < len(lines) and lines[i].startswith('|'):
                rows.append('<tr>' + ''.join(f'<td>{inline(html.escape(c), base)}</td>' for c in cells(lines[i])) + '</tr>')
                i += 1
            out.append('<table>' + ''.join(rows) + '</table>')
            continue
        if l.startswith('>'):
            # blockquote; a GitHub alert ('> [!WARNING]', NOTE, TIP, IMPORTANT, CAUTION) becomes a coloured callout box
            block = []
            while i < len(lines) and lines[i].startswith('>'):
                block.append(re.sub(r'^>\s?', '', lines[i]))
                i += 1
            m = re.match(r'^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$', block[0].strip(), re.I)
            if m:
                kind = m.group(1).lower()
                inner = render('\n'.join(([m.group(2)] if m.group(2) else []) + block[1:]), base)[1]
                out.append(f'<div class="ghc {kind}"><p class="ght">{GH_TITLE[kind]}</p>{inner}</div>')
            else:
                out.append(f'<blockquote>{render(chr(10).join(block), base)[1]}</blockquote>')
            continue
        if re.match(r'^\s*([-*]|\d+\.)\s+', l):
            tag = 'ol' if re.match(r'^\s*\d+\.', l) else 'ul'
            # a numbered list keeps its first number: a README step '5. …' rendered on its own (manual, print, a
            # list split by pictures) shows 5, not 1
            start = int(re.match(r'^\s*(\d+)', l).group(1)) if tag == 'ol' else 1
            items = []
            while i < len(lines) and (re.match(r'^\s*([-*]|\d+\.)\s+', lines[i]) or
                                      (lines[i].startswith('  ') and lines[i].strip() and items)):
                if re.match(r'^\s*([-*]|\d+\.)\s+', lines[i]):
                    items.append(re.sub(r'^\s*([-*]|\d+\.)\s+', '', lines[i]))
                else:
                    items[-1] += ' ' + lines[i].strip()
                i += 1
            lis = []
            for t in items:
                tm = TASK_RE.match(t)
                if not tm:
                    lis.append(f'<li>{inline(html.escape(t), base)}</li>')
                    continue
                t = t[tm.end():]                 # '- [ ]' / '- [x]': a real checkbox, ticked in this browser only
                seen[t] = seen.get(t, 0) + 1
                lis.append(f'<li class="task"><label><input type="checkbox" class="task" '
                           f'data-task="{task_key(heading, t, seen[t])}"><span>{inline(html.escape(t), base)}</span></label></li>')
            cls = ' class="tasks"' if any('class="task"' in x for x in lis) else ''
            st = f' start="{start}"' if start != 1 else ''
            out.append(f'<{tag}{cls}{st}>' + ''.join(lis) + f'</{tag}>')
            continue
        if not l.strip():
            i += 1
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#|\||```|>|\s*([-*]|\d+\.)\s)', lines[i]):
            para.append(lines[i])
            i += 1
        if not para:
            para, i = [l], i + 1
        out.append('<p>' + inline(html.escape(' '.join(para)), base) + '</p>')
    toc_html = '<ul class="toc">' + ''.join(
        f'<li style="margin-left:{(n - 1) * 12}px"><a href="#{s}">{t}</a></li>' for n, s, t in toc) + '</ul>'
    return toc_html, '\n'.join(out)


def readmes():
    found = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(x for x in dirs if x not in SKIP and not x.startswith('.'))
        if 'README.md' in files:
            found.append(os.path.relpath(os.path.join(d, 'README.md'), ROOT))
    return found


def page(title, body, store=None):
    """A page. store: the localStorage key ('cad-manual:<key>') for its task-list ticks and cure timers
    (tools/web/workshop.js, loaded only then)."""
    attr = f' data-store="{html.escape(store, quote=True)}"' if store else ''
    js = '<script src="/web/workshop.js"></script>' if store else ''
    return (f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>'
            f'<style>{CSS}{TASK_CSS}</style></head><body{attr}>{body}{js}</body></html>').encode()


# task lists, cure timers, the touch hint (tools/web/workshop.js); on every page that loads it
TASK_CSS = """
ul.tasks{list-style:none;padding-left:4px}
li.task label{display:flex;gap:8px;align-items:flex-start;cursor:pointer}
li.task input{flex:0 0 auto;width:20px;height:20px;margin-top:2px}
li.task.ticked label{color:#777}
button.timer{font-size:13px;padding:1px 8px;margin:0 3px;border:1px solid #b5651d;border-radius:10px;background:#fff4e6;
 color:#7a3d00;cursor:pointer;vertical-align:baseline}
#timers{position:fixed;top:8px;right:8px;z-index:40;display:flex;flex-direction:column;gap:6px;max-width:300px}
#timers .tm{background:#fff;border:2px solid #b5651d;border-radius:8px;padding:6px 10px;box-shadow:0 2px 8px rgba(0,0,0,.2);
 font-size:15px;display:flex;gap:8px;align-items:center}
#timers .tm .left{font:700 22px/1 system-ui,sans-serif;font-variant-numeric:tabular-nums}
#timers .tm .what{font-size:12px;color:#555;flex:1}
#timers .tm button{font-size:16px;min-width:34px;min-height:34px;border:1px solid #999;border-radius:6px;background:#fff}
#timers .tm.done{background:#ffe08a;animation:tmflash .5s steps(2) infinite}
@keyframes tmflash{50%{background:#d0352b;color:#fff}}
#hint{position:fixed;left:8px;right:8px;top:8px;z-index:41;background:#1f63d8;color:#fff;border-radius:8px;padding:8px 12px;
 font-size:15px;display:flex;gap:10px;align-items:center}
#hint[hidden]{display:none}
#hint button{font-size:15px;min-height:40px;padding:0 14px;border:0;border-radius:6px}
@media print{button.timer,#timers,#hint{display:none!important}}
#timers .note{font-size:12px;color:#555;background:rgba(255,255,255,.92);border-radius:6px;padding:3px 8px}
#timers .tm .away{display:block;font-size:12px;color:#7a3d00;font-weight:700}
#timers .tm.pulse{animation:tmpulse .6s 2}
@keyframes tmpulse{50%{transform:scale(1.06);box-shadow:0 0 0 4px #f6a623}}
@media (max-width:1100px),(pointer:coarse){button.timer{min-height:40px;font-size:15px;padding:4px 12px;margin:2px 3px}}
/* step-text conventions (serve_docs.callouts) and GitHub alerts ('> [!WARNING]', serve_docs.render) on every page */
.callout{border-left:5px solid;border-radius:4px;padding:4px 8px;margin:6px 0;list-style-position:inside}
.callout.warn{border-color:#d0352b;background:#fdecea}
.callout.check{border-color:#1f63d8;background:#eaf1fd}
.flag{display:inline-block;font-size:12px;font-weight:700;padding:0 5px;border-radius:4px;margin:0 1px}
.flag.needs{background:#f6a623;color:#2a1a00}
.flag.warn{background:#d0352b;color:#fff}
.flag.chk{display:inline;font-size:90%;font-weight:600;color:#1f4fa8;padding:0;margin:0;background:none}
blockquote{border-left:4px solid #ccc;margin:8px 0;padding:2px 12px;color:#444}
.ghc{border-left:5px solid;border-radius:4px;padding:2px 12px;margin:10px 0}
.ghc .ght{font-weight:700;margin:4px 0}
.ghc.note{border-color:#1f63d8;background:#eaf1fd}.ghc.note .ght{color:#1f4fa8}
.ghc.tip{border-color:#2a8a4a;background:#e9f6ee}.ghc.tip .ght{color:#1e6b39}
.ghc.important{border-color:#8a5cf0;background:#f2edfd}.ghc.important .ght{color:#5b35b5}
.ghc.warning{border-color:#d0352b;background:#fdecea}.ghc.warning .ght{color:#a3241c}
.ghc.caution{border-color:#d0352b;background:#fdecea}.ghc.caution .ght{color:#a3241c}
"""


# ---------- assembly manuals ----------

IMG_RE = re.compile(r'!\[[^\]]*\]\(([^)\s]+)[^)]*\)')
PREP_MARK = '\x00prep-step-0-text'


def _step_images(line, base):
    """Repo-relative paths of the step pictures on a line that holds only pictures (not a linked picture: those are
    sorting sheets), else []."""
    t = line.strip()
    if not t.startswith('![') or IMG_RE.sub('', t).strip():
        return []
    out = []
    for m in IMG_RE.finditer(t):
        if 'sort-sheet' in m.group(1) or re.match(r'^[a-z]+:', m.group(1)):
            continue
        out.append(os.path.normpath(os.path.join(base, html.unescape(m.group(1)).partition('#')[0])))
    return out


def _row_images(text, base):
    """Step pictures inside a table row or cell (not linked pictures)."""
    out = []
    for m in re.finditer(r'(\[)?!\[[^\]]*\]\(([^)\s]+)[^)]*\)', text):
        if m.group(1) or 'sort-sheet' in m.group(2) or re.match(r'^[a-z]+:', m.group(2)):
            continue
        out.append(os.path.normpath(os.path.join(base, html.unescape(m.group(2)).partition('#')[0])))
    return out


def _blocks(lines):
    out, cur = [], []
    for l in lines:
        if l.strip():
            cur.append(l)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


NUM_LEAD_RE = re.compile(r'^\s*\*\*(?:step\s+)?\d+[a-z]?[.:)]', re.I)   # a README step's own lead: '**4c. Manual base
#                                                                  first.**', '**Step 5: side stiffness.**'
# test sections that are part of the manual (review theme F, addition 8): a '## Test procedure' / '## How to test' /
# '## Testing' / '## What to test' section anywhere in the README follows the build-plan steps as further steps
TEST_SEC_RE = re.compile(r'^##\s+(test procedure|how to test|testing\b|what to test)', re.I)
# a test step's lead: '**Test 4b: …**', '**Step 4b: …**', '**4b. …**' or a list item '4. **Wrap around a pen**'
TEST_LEAD_RE = re.compile(r'^(?:\*\*(?:step\s+|test\s+)?(\d+[a-z]?)[.:)]|(\d+[a-z]?)[.)]\s+\*\*)\s*(.*)', re.I)


def test_steps(lines, plan_at, base):
    """Text-only steps from the README's test sections (TEST_SEC_RE; never the build-plan section itself): each block
    with a numbered bold lead starts a step titled 'Test <n>: <bold phrase>' (manuals.title_number reads it as 'T<n>',
    so it never clashes with a build step number); text before the first lead is one step titled with the heading.
    Pictures inside a step stay its pictures. The README keeps its own wording; nothing is moved."""
    out = []
    for i, l in enumerate(lines):
        if i == plan_at or not TEST_SEC_RE.match(l) or re.match(r'^##\s+build plan', l, re.I):
            continue
        head = re.sub(r'^##\s+', '', l).strip()
        en = next((k for k in range(i + 1, len(lines)) if re.match(r'^##\s', lines[k])), len(lines))
        chunks, cur = [], {'n': None, 'bold': None, 'lines': []}
        for ln in lines[i + 1:en]:
            m = TEST_LEAD_RE.match(ln)          # unindented only: an indented '1. **…**' belongs to the step above
            if m:
                chunks.append(cur)
                bold = re.split(r'\*\*', m.group(3))[0]
                cur = {'n': m.group(1) or m.group(2), 'bold': re.sub(r'[.:]\s*$', '', bold.strip()), 'lines': []}
            cur['lines'].append(ln)
        chunks.append(cur)
        for c in chunks:
            body = [x for x in c['lines'] if not _step_images(x, base)]
            text = '\n'.join(body).strip()
            if not text:
                continue
            imgs = [p for x in c['lines'] for p in _step_images(x, base)]
            title = (f"Test {c['n']}: {c['bold']}" if c['bold'] else f"Test {c['n']}") if c['n'] else head
            out.append({'title': title, 'text': text, 'images': imgs, 'shared': False, 'test': True})
    return out


def build_plan(rel):
    """The '## Build plan' section of a README -> {title, intro, steps: [{title, text, images}], outro} (Markdown text,
    picture paths repo-relative) or None. Steps under '### ' headings that hold pictures are one step per heading
    (text around the pictures); otherwise each picture is a step and its text is what stands before it (since the
    previous picture; for the first picture only the last paragraph, the rest is the intro); a picture with no text of
    its own shares the previous one's."""
    base = os.path.dirname(rel)
    raw = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    # step 0 (tools/prep.py block): its whole checklist is step 0's text, wherever the block stands (review theme H:
    # in a table-style plan it sat above the table and ended up in the collapsed intro). The block keeps only its
    # picture, table rows and ### heading in place (so the parser below finds step 0 where it was); a marker line
    # stands for the text and is dropped again.
    pm = re.search(r'<!-- prep:start -->(.*?)<!-- prep:end -->', raw, re.S)
    prep_text, prep_heads = None, set()
    if pm:
        keep, txt = [], []
        for l in re.sub(r'<!--.*?-->', '', pm.group(1), flags=re.S).split('\n'):
            if l.startswith('|') or _step_images(l, base):
                keep.append(l)
            elif l.startswith('### '):
                keep.append(l)
                prep_heads.add(l)
            elif l.strip():
                if not txt:
                    keep.append(PREP_MARK)
                txt.append(l)
        prep_text = '\n'.join(txt).strip()
        raw = raw[:pm.start()] + '\n'.join(keep) + raw[pm.end():]
    md = re.sub(r'<!--.*?-->', '', raw, flags=re.S)
    lines = md.split('\n')
    h1 = next((re.sub(r'^#\s+', '', l) for l in lines if l.startswith('# ')), rel)
    st = next((i for i, l in enumerate(lines) if re.match(r'^##\s+build plan', l, re.I)), None)
    if st is None:
        return None
    en = next((i for i in range(st + 1, len(lines)) if re.match(r'^##\s', lines[i])), len(lines))
    sec = lines[st + 1:en]
    segs, cur = [], {'title': None, 'lines': []}
    for l in sec:
        if l.startswith('### '):
            segs.append(cur)
            cur = {'title': l[4:].strip(), 'lines': []}
        else:
            cur['lines'].append(l)
    segs.append(cur)
    with_img = [g for g in segs if g['title'] and any(_step_images(l, base) for l in g['lines'])]
    steps, intro, outro = [], [], []
    rows = [i for i, l in enumerate(sec) if l.startswith('|') and _row_images(l, base)]
    if len(rows) >= 2:
        # table: one row per step, its picture cell(s) and text cell(s); a cell that is only a number names the step
        for i in rows:
            cells = [c.strip() for c in sec[i].strip().strip('|').split('|')]
            txt = [c for c in cells if not _row_images(c, base) and c and not re.fullmatch(r'\d+[a-z]?\.?', c)]
            num = next((c for c in cells if re.fullmatch(r'\d+[a-z]?\.?', c)), None)
            steps.append({'title': f'Step {num.rstrip(".")}' if num else None, 'text': '\n\n'.join(txt),
                          'images': _row_images(sec[i], base)})
        hdr = rows[0]
        while hdr > 0 and sec[hdr - 1].startswith('|'):
            hdr -= 1
        intro, outro = sec[:hdr], sec[rows[-1] + 1:]
    elif len(with_img) >= 2:
        intro = segs[0]['lines']
        for g in segs[1:]:
            imgs = [p for l in g['lines'] for p in _step_images(l, base)]
            if imgs:
                txt = [l for l in g['lines'] if not _step_images(l, base)]
                steps.append({'title': g['title'], 'text': '\n'.join(txt).strip(), 'images': imgs})
            elif steps:
                outro += ['### ' + g['title']] + g['lines']
            else:
                intro += ['### ' + g['title']] + g['lines']
    else:
        buf = []
        for l in sec:
            imgs = _step_images(l, base)
            if not imgs:
                buf.append(l)
                continue
            if steps:
                # README steps with no picture of their own ('**4c. …** (no picture here)') stand between two
                # pictures: each numbered bold lead but the last becomes a text-only step (images [])
                bl = _blocks(buf)
                lead = [k for k, b in enumerate(bl) if NUM_LEAD_RE.match(b[0])]
                if len(lead) >= 2:
                    cuts = [0] + lead[1:]
                    for a_, b_ in zip(cuts, cuts[1:]):
                        steps.append({'title': None, 'text': '\n\n'.join('\n'.join(b) for b in bl[a_:b_]).strip(),
                                      'images': [], 'shared': False})
                    buf = [x for b in bl[lead[-1]:] for x in b + ['']]
            for p in imgs:
                txt = '\n'.join(buf).strip()
                if not steps:
                    bl = _blocks(buf)
                    intro = [x for b in bl[:-1] for x in b + ['']]
                    txt = '\n'.join(bl[-1]).strip() if bl else ''
                shared = not txt and bool(steps)
                if shared:
                    txt = steps[-1]['text']
                steps.append({'title': None, 'text': txt, 'images': [p], 'shared': shared})
                buf = []
        outro = buf
    if not steps:
        return None
    # numbered bold leads after the last picture ('**Step 5: …**' with no picture of its own) are text-only steps too;
    # what stands before the first of them stays the outro
    ob = _blocks(outro)
    lead = [k for k, b in enumerate(ob) if NUM_LEAD_RE.match(b[0])]
    if lead and len(rows) < 2 and len(with_img) < 2:
        cuts = lead + [len(ob)]
        for a_, b_ in zip(cuts, cuts[1:]):
            steps.append({'title': None, 'text': '\n\n'.join('\n'.join(b) for b in ob[a_:b_]).strip(), 'images': [],
                          'shared': False})
        outro = [x for b in ob[:lead[0]] for x in b + ['']]
    steps += test_steps(lines, st, base)
    drop = lambda ls: [l for l in ls if l != PREP_MARK and l not in prep_heads]       # noqa: E731
    intro, outro = drop(intro), drop(outro)
    pic0 = os.path.normpath(os.path.join(base, 'docs/build/step0_prep.png'))
    for st in steps:
        if prep_text is not None and pic0 in st['images']:
            st['text'], st['prep'] = prep_text, True
            st['auto_title'] = 'Step 0: Preparation (mise en place)'
            continue
        st['text'] = '\n'.join(drop(st['text'].split('\n'))).strip()
        st['auto_title'] = auto_title(st['title'], st['text'])
    # a closing 'Check:' paragraph right after the last step (table-style plans) belongs to the last step
    ob = _blocks(outro)
    while ob and re.match(r'^\s*(\*\*)?Check:', ob[0][0]):
        steps[-1]['text'] = (steps[-1]['text'] + '\n\n' + '\n'.join(ob.pop(0))).strip()
        outro = [x for b in ob for x in b + ['']]
    return {'title': h1, 'intro': '\n'.join(intro).strip(), 'steps': steps, 'outro': '\n'.join(outro).strip()}


def auto_title(title, text):
    """A title for a build-plan step without a ### heading (slideshows, table rows): its leading number and first bold
    phrase ('2. **Carriages, screw and knob.** …' -> '2. Carriages, screw and knob'; '**Step 2: torque**' ->
    'Step 2: torque'), else its number and first words; a table row's 'Step N' gets the bold phrase added. None if the
    text has neither."""
    t = re.sub(r'^#+\s*', '', (text or '').strip().split('\n')[0]) if text else ''
    m = re.match(r'^\s*(?:(\d+[a-z]?)[.)]\s+)?\*\*(.+?)\*\*', t)
    got = None
    if m:
        bold = re.sub(r'[.:]\s*$', '', m.group(2).strip())
        got = (m.group(1) + '. ' if m.group(1) else '') + bold
    else:
        m = re.match(r'^\s*(\d+[a-z]?)[.)]\s+(.{3,})', t)
        if m:
            words = re.sub(r'[*`]', '', m.group(2))
            words = re.split(r'(?<=[a-z0-9)])[.;](\s|$)', words)[0]
            got = m.group(1) + '. ' + (words if len(words) <= 70 else words[:68].rsplit(' ', 1)[0] + ' …')
    if title and got and re.fullmatch(r'step\s+\S+', title, re.I) and not manuals_data.title_number(got):
        return f'{title}: {got}'
    return title or got


def _pn(text):
    m = re.search(r'\b([A-Z0-9]{3,5}-9\d{3})\b', text)
    return m.group(1) if m else None


def manuals():
    """{key: {key, readme, title, product, version, steps, animated, manifest}} for every README with a build plan;
    key = the assembly PN (from the manifest, else the README title), else the folder."""
    anim = {}
    if os.path.isdir(MANUAL_DATA):
        for d in sorted(os.listdir(MANUAL_DATA)):
            m = os.path.join(MANUAL_DATA, d, 'manifest.json')
            if os.path.isfile(m):
                try:
                    j = json.load(open(m, encoding='utf-8'))
                    anim[j['readme']] = j
                except (OSError, ValueError, KeyError):
                    pass
    out = {}
    for r in readmes():
        try:
            bp = build_plan(r)
        except OSError:
            bp = None
        if not bp:
            continue
        man = anim.get(r)
        key = (man and man['assy']) or _pn(bp['title']) or os.path.dirname(r).replace('/', '~')
        if key in out:
            key = os.path.dirname(r).replace('/', '~')
        parts = os.path.dirname(r).split('/')
        out[key] = {'key': key, 'readme': r, 'title': bp['title'], 'product': parts[0] or '(repo)',
                    'version': '/'.join(parts[1:]), 'plan': bp, 'manifest': man,
                    'steps': len(man['steps']) if man else len(bp['steps'])}
    return out


# cure / dwell timers: 'wait N min' anywhere; 'N min' / 'N h' next to a glue / cure word (prep.py writes "Wait N min
# (...)"); a test dwell right after for / after / hold / hang / leave ('hang the weight for 60 s', 'read after 10 s')
TIME_RE = re.compile(r'(~|about |approx\.? )?(\d+(?:\.\d+)?)\s?(min|minutes|h|hours|s|sec|secs|seconds)\b')
CURE_WORDS = re.compile(r'\b(wait|glue|glued|CA|cure|cured|curing|set|sets|Loctite|epoxy|cool|cools|dry|harden)\b', re.I)
DWELL_BEFORE = re.compile(r'\b(wait|for|after|hold|holds|hang|hangs|dwell|leave|keep)\s+(?:it\s+)?(?:~|about\s+)?$', re.I)
DWELL_AFTER = re.compile(r'\s+after\s+(each|every)\b', re.I)        # '30 s after each coin'
TIMER_MIN_S = 5                 # shorter second counts are gestures ('hold 2 s'), no button
TIMER_MAX_S = 2 * 3600          # longer ones ("full cure about 24 h") get no button


def timers(t):
    """Text (outside tags) with a 'start N min timer' button after each cure or dwell time it names. Seconds count
    only as a dwell (right after wait / for / after / hold / hang / leave); minutes also next to a cure word."""
    out, last = [], 0
    for m in TIME_RE.finditer(t):
        before, after = t[max(0, m.start() - 80):m.start()], t[m.end():m.end() + 40]
        unit = m.group(3)
        secs = unit.startswith('s')
        dwell = bool(DWELL_BEFORE.search(before) or DWELL_AFTER.match(after)) and not unit.startswith('h')
        if secs and not dwell:
            continue
        if secs and float(m.group(2)) < TIMER_MIN_S:
            continue            # 'hold 2 s = reset' is a gesture, not a wait
        if not (dwell or re.search(r'\bwait\s*$', before, re.I) or CURE_WORDS.search(before) or CURE_WORDS.search(after)):
            continue
        sec = float(m.group(2)) * (3600 if unit.startswith('h') else 1 if secs else 60)
        if not 0 < sec <= TIMER_MAX_S:
            continue
        # label: the clause with the time, from a word start (plus the clause before it when that one is short)
        plain = html.unescape(re.sub(r'<[^>]+>', ' ', before[-400:]))
        parts = re.split(r'(?<=[.;:!?])\s+', plain)
        ctx = parts[-1] if parts else ''
        if len(ctx) < 20 and len(parts) > 1:
            ctx = parts[-2] + ' ' + ctx
        if len(ctx) > 70:
            ctx = ctx[-70:]
            ctx = '…' + ctx[ctx.find(' ') + 1:]
        what = re.sub(r'\s+', ' ', ctx + m.group(0)).strip()
        n = m.group(2) + (' s' if secs else ' min' if unit.startswith('m') else ' h')
        out += [t[last:m.end()], f'<button type="button" class="timer" data-sec="{sec:g}" data-what="{html.escape(what, quote=True)}"'
                f' title="countdown with a beep at the end; it keeps running when you change step and comes back after a '
                f'reload (a sleeping tablet does not beep)">&#9202; start {n} timer</button>']
        last = m.end()
    return ''.join(out) + t[last:]


SKIP_TAGS = re.compile(r'<(/?)(pre|code|a|button|h[1-6]|th|script|style)\b', re.I)     # th: table headers name a
# quantity ('Set after 60 s at 20°'), they are not a wait


def text_parts(h, fn):
    """Apply fn to the text of h outside tags and outside pre / code / a / button / headings."""
    parts, skip = re.split(r'(<[^>]+>)', h), 0
    for i, t in enumerate(parts):
        if t.startswith('<'):
            m = SKIP_TAGS.match(t)
            if m and not t.endswith('/>'):
                skip = max(0, skip + (-1 if m.group(1) else 1))
            continue
        if not skip and t:
            parts[i] = fn(t)
    return ''.join(parts)


def add_timers(h):
    """Timer buttons in rendered HTML (the README page /view; the manual pages get them through callouts)."""
    return text_parts(h, timers)


# 'Check:' inside a line (every step-0 task has one) is quiet small text; only a paragraph or step-text item that
# starts with 'Check:' or 'Warning:' is a box
FLAGS = (('NEEDS PRINT TEST', 'needs'), ('NEEDS CHECK', 'needs'), ('Warning:', 'warn'), ('Check:', 'chk'))


def callouts(h):
    """Step-text conventions (manual and print pages): a paragraph or list item that starts with 'Warning:' or
    'Check:' becomes a red / blue box; 'NEEDS PRINT TEST' and 'NEEDS CHECK' get an orange tag, 'Warning:' inside a
    line a red tag, 'Check:' inside a line (the step-0 task lines) a quiet blue word; cure / dwell times get a timer
    button. Only text outside HTML tags (and outside code, links, buttons) is touched."""
    h = re.sub(r'<(p|li)>(\s*(?:<b>)?\s*)(Warning|Check):',
               lambda m: f'<{m.group(1)} class="callout {"warn" if m.group(3) == "Warning" else "check"}">{m.group(2)}'
                         f'{m.group(3)}:', h)
    pat = re.compile('|'.join(re.escape(t) for t, _ in FLAGS))
    cls = dict(FLAGS)

    def one(t):
        t = timers(t)
        return ''.join(x if x.startswith('<') else pat.sub(lambda m: f'<span class="flag {cls[m.group(0)]}">{m.group(0)}</span>', x)
                       for x in re.split(r'(<[^>]+>[^<]*</button>)', t))
    return text_parts(h, one)


def do_not_build(rel):
    """The first line of a '> [!WARNING]' callout right under a README's title that says 'Do not build' (Markdown
    removed), else None. Generic: any README that starts this way gets a banner on its manual and print pages."""
    try:
        lines = open(os.path.join(ROOT, rel), encoding='utf-8').read().split('\n')
    except OSError:
        return None
    i = next((k for k, l in enumerate(lines) if l.startswith('# ')), -1) + 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines) or not re.match(r'^>\s*\[!WARNING\]', lines[i]):
        return None
    block = []
    for l in lines[i + 1:]:
        if not l.startswith('>'):
            break
        block.append(l.lstrip('>').strip())
    if not block or not re.search(r'do not build', ' '.join(block), re.I):
        return None
    return re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', re.sub(r'[*`]', '', block[0])).strip()


STATUS_RULES = [   # (badge class, label, pattern) in order; the first match in the README's opening lines wins
    ('warn', 'built, superseded', r'superseded|works except|axes bent'),
    ('ok', 'built, works', r'built and work|assembled and work|built, works|printed and assembled|assembled it and'),
    ('test', 'printed, not yet tested', r'\bprinted\b[^.]{0,40}\b(awaiting|not (yet )?(assembled|tested|built))'),
    # 'NEEDS PRINT TEST' alone says the numbers are untested, not that nothing was printed (v8b was printed
    # 2026-12-10): only an explicit 'not printed' gives this badge
    ('todo', 'not printed yet', r'not printed'),
]
STATUS_CSS = ('.badge.st-ok{background:#1e7d47;color:#fff}.badge.st-warn{background:#b5651d;color:#fff}'
              '.badge.st-todo{background:#e3e7ee;color:#333}'
              '.badge.st-test{background:#f6d47a;color:#2a1a00}.badge.st-dnb{background:#d0352b;color:#fff}')


def build_status(rel):
    """(class, label, source line) of a README's build status, for a badge on /manuals and the manual header (review
    addition 7): 'do not build' (do_not_build), else the first STATUS_RULES match in the callout right under the
    title or the first 6 text lines (the status line). None when nothing says. The README stays the source."""
    dnb = do_not_build(rel)
    if dnb:
        return ('dnb', 'do not build', dnb)
    try:
        lines = open(os.path.join(ROOT, rel), encoding='utf-8').read().split('\n')
    except OSError:
        return None
    i = next((k for k, l in enumerate(lines) if l.startswith('# ')), -1) + 1
    txt = []
    for l in lines[i:]:
        if l.startswith('#'):
            break
        if l.strip() and not l.lstrip().startswith(('![', '|')):
            txt.append(re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', re.sub(r'[*`>]', '', l)).strip())
        if len(txt) >= 6:
            break
    for t in txt:
        for cls, label, pat in STATUS_RULES:
            if re.search(pat, t, re.I):
                return (cls, label, t[:200])
    return None


def status_badge(rel):
    st = build_status(rel)
    if not st:
        return ''
    return (f'<span class="badge st-{st[0]}" title="from the README: {html.escape(st[2], quote=True)}">'
            f'{html.escape(st[1])}</span> ')


def banner(m):
    msg = do_not_build(m['readme'])
    if not msg:
        return ''
    return (f'<div class="dnb"><b>Do not build: see the <a href="/view/{urllib.parse.quote(m["readme"])}">README</a>.</b> '
            f'{html.escape(msg)}</div>')


DNB_CSS = '.dnb{background:#d0352b;color:#fff;padding:8px 12px;border-radius:6px;margin:6px 0;font-size:16px}.dnb a{color:#fff}'


def readme_tools(md):
    """The text of a '**Tools:** ...' line in a step's README text (first one), else None."""
    m = re.search(r'\*\*Tools:\*\*\s*(.+)', md or '')
    return re.sub(r'[*`]', '', m.group(1)).strip() if m else None


def _json_script(obj):
    return json.dumps(obj).replace('</', '<\\/')


MANUAL_CSS = """
body{max-width:none;padding:8px 14px}
#mtitle{margin:4px 0 6px;font-size:22px}
#app{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start}
#stagewrap{flex:1 1 640px;min-width:320px}
#stage{position:relative;width:100%;aspect-ratio:1100/760;background:#f4f5f8;border:1px solid #ccc;overflow:hidden}
#stage canvas{display:block;width:100%;height:100%}
#stage img.pic{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#fff;border:0}
#side{flex:0 1 430px;min-width:280px}
#steptitle{font-weight:700;font-size:18px;margin:2px 0 8px}
#legend{margin:6px 0 10px;font-size:15px}
#legend div{display:flex;gap:8px;align-items:flex-start;margin:4px 0}
#legend span.sw{flex:0 0 18px;height:18px;border:1px solid #333;margin-top:2px}
#legend pre{margin:0;padding:0;background:none;font:inherit;white-space:pre-wrap}
#controls{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}
#controls button{font-size:15px;padding:5px 10px;border:1px solid #999;border-radius:5px;background:#fff;cursor:pointer}
#controls button.on{background:#1f63d8;color:#fff;border-color:#1f63d8}
#controls select{font-size:15px;padding:4px;max-width:340px}
#status{font-size:13px;color:#666;min-height:1.2em}
#loading{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:18px;color:#444;
 background:rgba(244,245,248,.85)}
#steptext{border-top:1px solid #ddd;margin-top:6px}
.badge{display:inline-block;font-size:12px;padding:1px 6px;border-radius:9px;background:#ddd;margin-left:4px}
.badge.anim{background:#1e7d47;color:#fff}
#scrubrow{display:flex;gap:8px;align-items:center;margin:4px 0}
#scrubrow[hidden],#subbar[hidden]{display:none}
#scrub{flex:1;min-width:120px}
#tlabel{font-size:13px;color:#555;min-width:80px;font-variant-numeric:tabular-nums}
#subbar{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0}
#subbar button{font-size:13px;padding:3px 8px;border:1px solid #aaa;border-radius:12px;background:#fff;cursor:pointer}
#subbar button.on{background:#1f63d8;color:#fff;border-color:#1f63d8}
#legend div.on{background:#fff6cc;outline:2px solid #e6c019}
#legend div.dim{opacity:.4}
#donerow{display:flex;gap:12px;align-items:center;font-size:15px;margin:2px 0 4px}
#donerow label{cursor:pointer}
#donerow input{transform:scale(1.3);margin-right:6px}
#progress{color:#555;font-size:14px}
#steplist{position:fixed;left:0;top:0;bottom:0;width:320px;max-width:90vw;overflow-y:auto;background:#fff;
 border-right:1px solid #bbb;box-shadow:2px 0 10px rgba(0,0,0,.2);z-index:20;padding:8px}
#steplist[hidden]{display:none}
.slhead{display:flex;justify-content:space-between;align-items:center;gap:8px;position:sticky;top:-8px;background:#fff;
 padding:4px 0}
.slhead button{font-size:18px;border:1px solid #999;border-radius:5px;background:#fff;cursor:pointer}
#slitems{list-style:none;margin:0;padding:0}
#slitems li{display:grid;grid-template-columns:110px 1fr auto;gap:8px;align-items:center;padding:5px;margin:3px 0;
 border:1px solid #ddd;border-radius:6px;cursor:pointer;font-size:14px}
#slitems li.cur{border-color:#1f63d8;background:#eef3fd}
#slitems li.done .sltitle{color:#2a8a4a}
#slitems li.done .sltitle::before{content:"\2713  "}
#slitems .thumb{width:110px;aspect-ratio:1100/760;overflow:hidden;background:#f4f5f8;border:1px solid #ddd}
#slitems .thumb img{width:100%;height:100%;object-fit:cover;object-position:left top;border:0}
#slitems input{transform:scale(1.3)}
#partsbox{border:1px solid #c9ced8;border-radius:6px;background:#fff;padding:6px 8px;margin:4px 0 8px;font-size:15px}
#partsbox[hidden]{display:none}
#partsbox .pbh{font-weight:700;font-size:13px;color:#555;text-transform:uppercase;letter-spacing:.04em;margin-bottom:2px}
#partsbox .pl{display:flex;gap:6px;align-items:baseline;padding:2px 4px;border-radius:4px}
#partsbox .pl.on{background:#fff6cc;outline:2px solid #e6c019}
#partsbox .pl .q{font-weight:700;min-width:2.6em;font-variant-numeric:tabular-nums}
#partsbox .pl .sw{flex:0 0 12px;height:12px;border:1px solid #333;align-self:center}
#partsbox .pl.hw .sw{border-radius:50%}
#partsbox .ill{font-size:12px;color:#777;cursor:help;border-bottom:1px dotted #999}
#partsbox .tools{margin-top:4px;padding-top:4px;border-top:1px dashed #ccc;font-size:14px}
#partsbox .tools b{font-size:13px}
#cue{position:absolute;top:10px;left:50%;transform:translateX(-50%);background:rgba(31,99,216,.92);color:#fff;
 padding:5px 12px;border-radius:14px;font-size:15px;pointer-events:none;transition:opacity .4s;opacity:0}
#cue.show{opacity:1}
#partsbox .pl .sws{display:flex;gap:2px;align-self:center;flex:0 0 auto}
#partsbox .pbh2{font-size:12px;color:#666;margin-top:4px}
#partsbox .pl.rel{color:#555}
#partsbox .pl.rel .q{font-weight:400}
#bottombar{display:none}
#steptitle .pos{font-weight:400;font-size:13px;color:#666;white-space:nowrap}
.slhead .slreset{font-size:13px;padding:4px 8px;margin-left:auto;border:1px solid #b5651d;border-radius:5px;background:#fff4e6;
 color:#7a3d00;cursor:pointer}
#partsbox .pl.component,#partsbox .pl.loose,#partsbox .pl.notdrawn{color:#444}
#partsbox .pl.component .q{font-weight:400}
.navlinks{font-size:14px}
/* tablet / workshop layout (Bundle C): below 1100 px or on a touch screen. Big fixed bottom bar (back / sub-step /
   next / done, >= 56 px), 3D view on top, parts box and text under it, step drawer with big touch rows. No swipe on the
   3D view (it orbits). */
@media (max-width:1100px),(pointer:coarse){
 body{padding-bottom:92px}
 #stagewrap,#side{flex:1 1 100%;min-width:0}
 #controls button{min-height:44px;font-size:16px}
 #controls select{min-height:44px}
 #subbar button{min-height:40px;font-size:15px}
 #bottombar{display:flex;gap:6px;position:fixed;left:0;right:0;bottom:0;z-index:30;background:rgba(250,250,250,.97);
  border-top:1px solid #bbb;padding:8px max(8px,env(safe-area-inset-right)) calc(8px + env(safe-area-inset-bottom)) 8px}
 #bottombar button{flex:1 1 0;min-height:60px;min-width:56px;font-size:20px;border:1px solid #888;border-radius:10px;
  background:#fff;touch-action:manipulation}
 #bottombar button.main{flex:1.6 1 0;background:#1f63d8;color:#fff;border-color:#1f63d8}
 #bottombar button.on{background:#2fb36b;color:#fff;border-color:#2fb36b}
 #bottombar button[disabled]{opacity:.35}
 #steplist{width:420px}
 #slitems li{min-height:64px;grid-template-columns:120px 1fr 48px;font-size:16px}
 #slitems input{width:28px;height:28px;transform:none}
 .slhead button{min-width:52px;min-height:52px;font-size:26px}
 .slhead .slreset{font-size:15px;min-height:52px;min-width:0}
 #donerow input{width:26px;height:26px;transform:none}
 #timers{top:auto;bottom:96px}
}
@media print{nav,#controls,#bottombar,#scrubrow,#subbar,#steplist{display:none!important}}
"""


def manual_steps(m):
    """The steps of one manual, as the viewer and the print page show them: [{num, name, title, images, text, html_src,
    lines, colours, print_colours, alt, readme_only, src (manifest step or None), ps (README step or None)}].
    3D manuals: the manifest steps (with the extra pictures of their README step) plus README steps no guide picture
    covers, as picture-only steps at their README place (review R5-PR1); slideshows: the README steps.
    num = the step number shown (manuals.step_labels: '0b' for a second '0'); name = the title without it."""
    r, plan, man = m['readme'], m['plan'], m['manifest']
    folder = os.path.dirname(r)
    by_img = {}
    for k, ps in enumerate(plan['steps']):
        for p in ps['images']:
            by_img.setdefault(os.path.normpath(p), k)
    out = []
    if man:
        msteps = man['steps']
        pss = [plan['steps'][by_img[os.path.normpath(st['png'])]] if os.path.normpath(st['png']) in by_img else None
               for st in msteps]
        labels = manuals_data.shown_labels(msteps, pss)           # README number first, else the guide's
        msteps = manuals_data.mark_relisted(msteps, labels)       # 'from step N' in the same numbers
        roles = manuals_data.assembly_roles(msteps)
        notdrawn, loose = manuals_data.fastener_steps(msteps, folder, labels)
        covered = {}
        for i, st in enumerate(msteps):
            k = by_img.get(os.path.normpath(st['png']))
            ps = plan['steps'][k] if k is not None else None
            if k is not None:
                covered[k] = len(out)
            cols = step_colours(st)
            extra = notdrawn.get(labels[i] or '', [])
            imgs = [st['png']] + [p for p in (ps or {}).get('images', []) if os.path.normpath(p) != os.path.normpath(st['png'])]
            num = labels[i]
            out.append({'num': num, 'name': manuals_data.title_rest(st.get('title')) or (ps or {}).get('auto_title') or '',
                        'title': st.get('title'), 'images': imgs, 'text': (ps or {}).get('text', ''), 'ps': ps, 'src': st,
                        'lines': manuals_data.parts_lines(st, cols, roles, extra), 'colours': cols,
                        'print_lines': manuals_data.parts_lines(st, {}, roles, extra),
                        'alt': manuals_data.is_alt(st), 'readme_only': False, 'tools': st.get('tools', [])})
        if out and loose:                  # bought items the 3D view does not draw and no step names: on step 0
            ll = [{'q': x['q'], 'text': x['text'], 'colours': ['#8d96a3'], 'members': [], 'kind': 'loose', 'pn': None,
                   'from': None, 'note': x.get('where', '')} for x in loose]
            out[0]['lines'] = out[0]['lines'] + ll
            out[0]['print_lines'] = out[0]['print_lines'] + ll
        for k, ps in enumerate(plan['steps']):                    # README steps no guide picture covers
            if k in covered:
                continue
            prev = max((j for j in covered if j < k), default=None)
            if ps.get('shared') and prev is not None:             # a second picture under the previous step's text
                tgt = out[covered[prev]]
                tgt['images'] += [p for p in ps['images'] if p not in tgt['images']]
                covered[k] = covered[prev]
                continue
            pos = covered[prev] + 1 if prev is not None else len(out)
            title = ps.get('title') or ps.get('auto_title') or (os.path.basename(ps['images'][0]) if ps['images'] else 'README step')
            num = manuals_data.title_number(title) or manuals_data.readme_number(ps)
            out.insert(pos, {'num': num, 'name': manuals_data.title_rest(title) if manuals_data.title_number(title) else title,
                             'title': title, 'images': ps['images'], 'text': ps['text'], 'ps': ps, 'src': None,
                             'lines': [], 'print_lines': [], 'colours': {}, 'alt': False, 'readme_only': True, 'tools': []})
            for j in covered:
                if covered[j] >= pos:
                    covered[j] += 1
            covered[k] = pos
    else:
        labels = []
        for i, ps in enumerate(plan['steps']):
            title = ps.get('title') or ps.get('auto_title')
            n = manuals_data.title_number(title) or manuals_data.readme_number(ps)
            if n is not None and n in labels and re.fullmatch(r'\d+', n):
                n += 'b'
            labels.append(n)
        notdrawn, _ = manuals_data.fastener_steps([], folder, [x for x in labels if x])
        for i, ps in enumerate(plan['steps']):
            title = ps.get('title') or ps.get('auto_title')
            name = (manuals_data.title_rest(title) if manuals_data.title_number(title) else title) if title else f'Picture {i + 1}'
            extra = [] if ps.get('shared') else notdrawn.get(labels[i] or '', [])
            ll = manuals_data.parts_lines({}, {}, {}, extra)
            out.append({'num': labels[i], 'name': name, 'title': ps['title'] or f'Picture {i + 1}', 'images': ps['images'],
                        'text': '' if ps.get('shared') else ps['text'], 'ps': ps, 'src': None, 'lines': ll, 'print_lines': ll,
                        'colours': {}, 'alt': bool(manuals_data.ALT_RE.match(title or '')), 'readme_only': False,
                        'tools': [], 'shared': ps.get('shared')})
    return out


def manual_page(m):
    """One manual: the 3D viewer (manifest) or the slideshow (README pictures)."""
    r, plan, man = m['readme'], m['plan'], m['manifest']
    base = os.path.dirname(r)
    rend = lambda t: callouts(render(t, base)[1]) if t else ''          # noqa: E731
    furl = lambda p: '/file/' + urllib.parse.quote(p)        # noqa: E731
    ms = manual_steps(m)
    common = lambda x: {'num': x['num'], 'name': x['name'], 'alt': x['alt'], 'parts': x['lines'],         # noqa: E731
                        'pics': [furl(p) for p in x['images']], 'readme_tools': readme_tools((x['ps'] or {}).get('text'))}
    if man:
        steps = []
        for x in ms:
            ps = x['ps']
            html_ = rend(x['text']) if ps else '<p><i>(no text for this picture in the README)</i></p>'
            if x['readme_only']:          # a README step the guide does not render: its picture (if any), no 3D
                img = x['images'][0] if x['images'] else None
                steps.append(dict(common(x), png=img, title=x['title'], pose=None, picture_only=True,
                                  readme_only=True, placed=[], new=[], pushes=[], camera=None, missing=[], html=html_,
                                  heading=None, png_url=furl(img) if img else None))
                continue
            steps.append(dict(x['src'], **common(x), html=html_, heading=(ps or {}).get('title'),
                              png_url=furl(x['src']['png']), colours=x['colours']))
        data = {'mode': '3d', 'assy': m['key'], 'dataUrl': '/manual-data/' + urllib.parse.quote(man['assy']) + '/',
                'poses': man['poses'], 'steps': steps}
    else:
        # 'title' stays the old value ('Picture N' when the README has no heading): the done ticks hash it
        data = {'mode': 'slides', 'assy': m['key'],
                'steps': [dict(common(x), title=x['title'], heading=None, html=rend(x['text']),
                               images=[furl(p) for p in x['images']]) for x in ms]}
    kind = ('<span class="badge anim">animated 3D</span>' if man else
            '<span class="badge">pictures only (no animation data)</span>')
    nav = (f'<nav><a href="/manuals">all manuals</a><a href="/view/{urllib.parse.quote(r)}">README</a>'
           f'<a href="/manuals/{urllib.parse.quote(m["key"])}/print">print / PDF</a>'
           f'<a href="/">all READMEs</a></nav>')
    body = (f'{nav}{banner(m)}<h1 id="mtitle">{inline(html.escape(plan["title"]), base)} {kind} {status_badge(r)}</h1>'
            + (f'<details><summary>Before you start (README intro)</summary>{rend(plan["intro"])}</details>' if plan['intro'] else '')
            + '<div id="steplist" hidden><div class="slhead"><b>Steps</b><span id="progress2"></span>'
              '<button id="slreset" class="slreset" title="clear the done ticks, the step-0 task ticks and the timers of '
              'this manual in this browser, and go to step 0">start a new build</button>'
              '<button id="slclose" title="close">×</button></div><ol id="slitems"></ol></div>'
            + '<div id="app"><div id="stagewrap"><div id="stage"><div id="loading">loading…</div></div>'
            '<div id="controls"></div>'
            '<div id="scrubrow"><input type="range" id="scrub" min="0" max="1" step="0.01" value="0" '
            'title="scrub through the step animation"><span id="tlabel"></span></div>'
            '<div id="subbar" hidden></div><div id="status"></div></div>'
            '<div id="side"><div id="donerow"><label><input type="checkbox" id="donechk">done</label>'
            '<span id="progress"></span></div>'
            '<div id="steptitle"></div><div id="partsbox" hidden></div><div id="legend"></div>'
            '<div id="steptext"></div></div></div>'
            '<div id="bottombar"><button id="bb-list" title="list of steps">&#9776;</button>'
            '<button id="bb-prev" title="previous step">&#9664; back</button>'
            '<button id="bb-subprev" title="previous sub-step / picture">&#9650;</button>'
            '<button id="bb-subnext" title="next sub-step / picture">&#9660;</button>'
            '<button id="bb-next" class="main" title="next step">next &#9654;</button>'
            '<button id="bb-done" title="mark this step done">&#10003;</button></div>'
            + (f'<details><summary>After the last step (README)</summary>{rend(plan["outro"])}</details>' if plan['outro'] else '')
            + '<script type="importmap">{"imports":{"three":"/web/three/three.module.js",'
              '"three/addons/":"/web/three/addons/"}}</script>'
            + f'<script id="manual-data" type="application/json">{_json_script(data)}</script>'
            + '<script type="module" src="/web/manual.js"></script>')
    return page(f'{m["key"]} manual', f'<style>{MANUAL_CSS}{DNB_CSS}{STATUS_CSS}</style>' + body, store='cad-manual:' + m['key'])


# ---------- print / PDF view ----------

PAL = ['#e8761a', '#1f9fd8', '#d62fa8', '#e6c019', '#2fb36b', '#8a5cf0', '#e0403a', '#16b8b0']   # build_guide_named.PALETTE


def pn_of(body, label=''):
    """Part number of a body (manuals.body_pn): from its name, else its label's first word, else the vendor name."""
    return manuals_data.body_pn(body, label)


def step_colours(st):
    """{body: colour} for the 3D view and the viewer's parts box (manual.js takes it from here): the picture's colours
    unless two part numbers share one; then one per PN. The print page keeps the picture's colours (review R5-B11)."""
    new = st.get('new', [])
    owner, clash = {}, False
    for n in new:
        p = pn_of(n['body'], n.get('label'))
        if owner.get(n['colour'], p) != p:
            clash = True
        owner[n['colour']] = p
    if not clash:
        return {n['body']: n['colour'] for n in new}
    pns = list(dict.fromkeys(pn_of(n['body'], n.get('label')) for n in new))
    col = {p: PAL[j] if j < len(PAL) else f'hsl({round((j - len(PAL)) * 137.5 + 15) % 360},70%,42%)' for j, p in enumerate(pns)}
    return {n['body']: col[pn_of(n['body'], n.get('label'))] for n in new}


BOX_HEAD = {'from': 'Already built (from earlier steps)', 'loose': 'Also have ready: bought, not drawn and not tied to a '
            'step (fasteners.json)'}


def parts_box_html(lines, tools, readme_tools_line):
    """The print page's parts box (same lines as the viewer's: manuals.parts_lines)."""
    if not lines and not tools and not readme_tools_line:
        return ''
    sw = lambda cs, hw: ''.join(f'<span class="sw{" hw" if hw else ""}" style="background:{c}"></span>' for c in cs)  # noqa: E731
    tag = {'hw': ' <i>(illustrative in the 3D view)</i>', 'notdrawn': ' <i>(not drawn in 3D)</i>',
           'component': ' <i>(not counted)</i>'}

    def row(l):
        q = '' if l['kind'] == 'from' else f'{"~" if l.get("approx") else ""}{l["q"]}×'
        return (f'<div class="pl {l["kind"]}"><span class="sws">{sw(l["colours"], l["kind"] in ("hw", "notdrawn", "loose"))}</span>'
                f'<span class="q">{q}</span><span>{html.escape(l["text"])}{tag.get(l["kind"], "")}</span></div>')
    h = '<div class="pbox"><div class="pbh">Parts for this step</div>' + ''.join(
        row(l) for l in lines if l['kind'] not in ('from', 'loose'))
    for k in ('from', 'loose'):
        sub = [l for l in lines if l['kind'] == k]
        if sub:
            h += f'<div class="pbh2">{BOX_HEAD[k]}</div>' + ''.join(row(l) for l in sub)
    if tools:
        h += f'<div class="tools"><b>Tools:</b> {html.escape("; ".join(tools))}</div>'
    if readme_tools_line:
        h += f'<div class="tools"><b>README tools:</b> {html.escape(readme_tools_line)}</div>'
    return h + '</div>'


def _git_head():
    try:
        import subprocess
        r = subprocess.run(['git', 'log', '-1', '--format=%h %cs'], cwd=ROOT, capture_output=True, text=True, timeout=5)
        return r.stdout.strip() or '?'
    except Exception:          # noqa: BLE001
        return '?'


KEEP_CHARS = 1800
PRINT_CSS = """
body{max-width:190mm}
.pstep{border-top:2px solid #333;padding-top:6px;margin-top:14px}
.pstep.keep,.phead{break-inside:avoid;page-break-inside:avoid}
.phead{break-after:avoid;page-break-after:avoid}
.pstep h2{font-size:18px;margin:2px 0 6px;display:flex;gap:10px;align-items:center}
.pstep .tick{flex:0 0 auto;width:16px;height:16px;border:2px solid #222;border-radius:3px;display:inline-block}
.pstep .tick.done{background:#1e7d47;border-color:#1e7d47;color:#fff;font-size:13px;line-height:16px;text-align:center}
.pmeta{font-size:11px;color:#777}
.pbox .pl.from,.pbox .pl.component,.pbox .pl.loose{color:#555}
.pstep img{display:block;width:100%;max-height:120mm;object-fit:contain;border:1px solid #ccc;margin:4px 0}
.ptext img{display:inline-block;width:48%;max-height:90mm;object-fit:contain;margin:2px}
.pbox{border:1px solid #c9ced8;border-radius:6px;padding:4px 8px;margin:6px 0;font-size:14px;break-inside:avoid}
.pbox .pbh{font-weight:700;font-size:12px;color:#555;text-transform:uppercase;letter-spacing:.04em}
.pbox .pbh2{font-size:12px;color:#666;margin-top:3px}
.pbox .pl{display:flex;gap:6px;align-items:baseline}
.pbox .q{font-weight:700;min-width:2.4em}
.pbox .sws{display:flex;gap:2px;align-self:center}
.pbox .sw{width:11px;height:11px;border:1px solid #333;display:inline-block}
.pbox .sw.hw{border-radius:50%}
.pbox .tools{border-top:1px dashed #ccc;margin-top:3px;padding-top:3px}
.ptext{font-size:14px}
.pnote{font-size:13px;color:#555}
@page{size:A4;margin:12mm}
@media print{
 nav,.noprint{display:none!important}
 body{max-width:none;margin:0;padding:0;background:#fff;font-size:12pt}
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
 .pstep.keep,.phead{break-inside:avoid;page-break-inside:avoid}
 a{color:inherit;text-decoration:none}
}
"""


def print_page(m):
    """/manuals/<ASSY>/print: every step as one block (picture(s), title, parts box, README text with callouts, a tick
    box that shows this browser's done tick), step 0 first, A4 print CSS (the browser makes the PDF). Same steps and
    numbers as the viewer (manual_steps); the parts box uses the pictures' colours. Each block carries a small header
    (assembly, step, date, commit) so loose pages can be put back in order."""
    r, plan, man = m['readme'], m['plan'], m['manifest']
    base = os.path.dirname(r)
    rend = lambda t: callouts(render(t, base)[1]) if t else ''          # noqa: E731
    furl = lambda p: '/file/' + urllib.parse.quote(p)        # noqa: E731
    blocks = []
    for xi, x in enumerate(manual_steps(m)):
        if man and not x['readme_only']:
            hkey = [x['src']['png'], [n['body'] for n in x['src'].get('new', [])], x['src'].get('title') or '']
        elif man:
            hkey = [x['images'][0] if x['images'] else None, [], x['title'] or '']
        else:
            hkey = [[furl(p) for p in x['images']], [], x['title'] or '']
        blocks.append({'num': x['num'], 'name': x['name'], 'images': x['images'], 'text': x['text'], 'alt': x['alt'],
                       'id': os.path.splitext(os.path.basename(x['images'][0]))[0] if x['images'] else f'step-{xi + 1}',
                       'hkey': hkey,
                       'parts': '' if x.get('shared') else parts_box_html(x['print_lines'], x['tools'],
                                                                           readme_tools(x['text']))})
    if not man:
        z = next((i for i, b in enumerate(blocks) if any('step0_prep' in p for p in b['images'])), None)
        if z:
            blocks.insert(0, blocks.pop(z))                 # step 0 (preparation) first
    n = len(blocks)
    head, today = _git_head(), __import__('datetime').date.today().isoformat()
    secs = []
    for i, b in enumerate(blocks):
        imgs = ''.join(f'<img src="{furl(p)}" alt="">' for p in b['images'])
        # a step stays on one page when it can (KEEP_CHARS of text: picture + parts box + text fit A4); a longer one
        # (a step-0 checklist) keeps only picture, title and parts box together and lets its text flow on
        keep = ' keep' if len(b['text']) < KEEP_CHARS else ''
        title = (f'Step {b["num"]}: ' if b['num'] is not None else '') + b['name']
        meta = (f'{m["key"]} · step {b["num"] if b["num"] is not None else "?"} ({i + 1} of {n})'
                + (' · alternative, not counted' if b['alt'] else '') + f' · printed {today} · commit {head}')
        secs.append(f'<section class="pstep{keep}" data-id="{html.escape(b["id"], quote=True)}" '
                    f'data-hkey="{html.escape(json.dumps(b["hkey"], ensure_ascii=False), quote=True)}">'
                    f'<div class="phead"><div class="pmeta">{html.escape(meta)}</div><h2><span class="tick"></span>'
                    f'{inline(html.escape(title), base)}</h2>{imgs}{b["parts"]}</div><div class="ptext">{rend(b["text"])}</div></section>')
    nav = (f'<nav class="noprint"><a href="/manuals/{urllib.parse.quote(m["key"])}">back to the manual</a>'
           f'<a href="/manuals">all manuals</a><a href="/view/{urllib.parse.quote(r)}">README</a>'
           f'<a href="#" onclick="window.print();return false">print / save as PDF</a></nav>')
    kind = 'animated 3D manual (parts from its manifest)' if man else 'README pictures (no 3D data)'
    body = (f'{nav}{banner(m)}<h1>{inline(html.escape(plan["title"]), base)}</h1>'
            f'<p class="pnote">{m["key"]}: {n} steps, from the {kind}; printed {today}, commit {head}. Tick the box of each '
            'step as you go (a step ticked done in this browser prints ticked). Fasteners the 3D viewer draws are '
            'illustrative; the README and fasteners.json are the reference. Print at 100 % on A4.</p>'
            + (f'<section class="pstep"><h2>Before you start (README)</h2><div class="ptext">{rend(plan["intro"])}</div></section>'
               if plan['intro'] else '')
            + ''.join(secs)
            + (f'<section class="pstep"><h2>After the last step (README)</h2><div class="ptext">{rend(plan["outro"])}</div></section>'
               if plan['outro'] else '')
            + PRINT_TICKS_JS)
    return page(f'{m["key"]} manual (print)', f'<style>{PRINT_CSS}{DNB_CSS}</style>' + body, store='cad-manual:' + m['key'])


# the print page's step boxes show the manual's done ticks (same key and hash as tools/web/manual.js stepHash)
PRINT_TICKS_JS = """<script>(function(){var st={};try{st=JSON.parse(localStorage.getItem(document.body.dataset.store))||{};}
catch(e){}var t=st.ticks||{};function fnv(s){var h=0x811c9dc5;for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);
h=Math.imul(h,0x01000193)>>>0;}return h.toString(16);}document.querySelectorAll('section.pstep[data-id]').forEach(function(x){
var h=fnv(JSON.stringify(JSON.parse(x.dataset.hkey)));if(t[x.dataset.id]===h){var k=x.querySelector('.tick');
if(k){k.classList.add('done');k.textContent='\\u2713';}}});})();</script>"""


def manuals_index():
    ms = manuals()
    rows = []
    for m in sorted(ms.values(), key=lambda m: m['readme']):
        kind = '<span class="badge anim">animated 3D</span>' if m['manifest'] else '<span class="badge">pictures</span>'
        dnb = status_badge(m['readme'])                         # built, works / superseded / not printed / do not build
        rows.append(f'<tr><td>{html.escape(m["product"])}</td><td>{html.escape(m["version"])}</td>'
                    f'<td><a href="/manuals/{urllib.parse.quote(m["key"])}">{html.escape(m["key"])}</a></td>'
                    f'<td>{m["steps"]}</td><td>{kind}</td>'
                    f'<td><a href="/manuals/{urllib.parse.quote(m["key"])}/print">print</a></td>'
                    f'<td>{dnb}{html.escape(re.sub(r"[*`]", "", m["title"]))}</td></tr>')
    n_anim = sum(1 for m in ms.values() if m['manifest'])
    body = ('<nav><a href="/">all READMEs</a></nav><h1>Assembly manuals</h1>'
            f'<p>{len(ms)} build plans, {n_anim} with an animated 3D viewer (data from <code>tools/manuals.py</code>), '
            'the others as a slideshow of the README pictures.</p>'
            '<table><tr><th>Product</th><th>Version</th><th>Assembly</th><th>Steps</th><th>Manual</th><th>Print / PDF</th>'
            '<th>Status and title</th></tr>'
            + ''.join(rows) + '</table>')
    return page('Assembly manuals', '<style>.badge{display:inline-block;font-size:12px;padding:1px 6px;border-radius:9px;'
                'background:#ddd}.badge.anim{background:#1e7d47;color:#fff}.badge.dnbb{background:#d0352b;color:#fff}' + STATUS_CSS
                + '</style>' + body)


class Handler(http.server.BaseHTTPRequestHandler):
    def send(self, code, ctype, data):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def safe(self, rel):
        full = os.path.realpath(os.path.join(ROOT, rel))
        if not full.startswith(ROOT + os.sep) or any(p in SKIP for p in rel.split('/')):
            return None
        return full if os.path.isfile(full) else None

    def do_GET(self):
        path = urllib.parse.unquote(urllib.parse.urlparse(self.path).path)
        if path in ('/', '/index.html'):
            items = ''.join(f'<li><a href="/view/{urllib.parse.quote(r)}">{html.escape(os.path.dirname(r) or "(repo)")}</a></li>'
                            for r in readmes())
            return self.send(200, 'text/html; charset=utf-8',
                             page('cad_models docs', f'<h1>cad_models: READMEs</h1>'
                                  f'<p><a href="/manuals">Assembly manuals (animated)</a></p><ul>{items}</ul>'))
        if path in ('/manuals', '/manuals/'):
            return self.send(200, 'text/html; charset=utf-8', manuals_index())
        if path.startswith('/manuals/'):
            key, printing = path[len('/manuals/'):], False
            if key.endswith('/print'):
                key, printing = key[:-len('/print')], True
            m = manuals().get(key.rstrip('/'))
            if not m:
                return self.send(404, 'text/plain', b'no such manual')
            return self.send(200, 'text/html; charset=utf-8', print_page(m) if printing else manual_page(m))
        if path.startswith('/web/') or path.startswith('/manual-data/'):
            web = path.startswith('/web/')
            top = WEB if web else MANUAL_DATA
            full = os.path.realpath(os.path.join(top, path.split('/', 2)[2]))
            ext = os.path.splitext(full)[1].lower()
            types = WEB_TYPES if web else DATA_TYPES
            if not full.startswith(top + os.sep) or not os.path.isfile(full) or ext not in types:
                return self.send(404, 'text/plain', b'not found')
            return self.send(200, types[ext], open(full, 'rb').read())
        if path.startswith('/view/') and path.endswith('README.md'):
            rel = path[len('/view/'):]
            full = self.safe(rel)
            if not full:
                return self.send(404, 'text/plain', b'not found')
            toc, body = render(open(full, encoding='utf-8').read(), os.path.dirname(rel))
            body = add_timers(body)                 # cure / dwell timer buttons here too (shared with the manual pages)
            up = os.path.dirname(os.path.dirname(rel))
            nav = (f'<nav><a href="/">all READMEs</a>'
                   + (f'<a href="/view/{urllib.parse.quote(os.path.join(up, "README.md"))}">up</a>' if os.path.dirname(rel) else '')
                   + '<a href="#top">top</a></nav>')
            key = next((k for k, m in manuals().items() if m['readme'] == rel), None)
            store = 'cad-manual:' + (key or 'readme:' + rel)       # task ticks and timers shared with its manual pages
            return self.send(200, 'text/html; charset=utf-8',
                             page(rel, f'<a id="top"></a>{nav}<details><summary>contents</summary>{toc}</details>{body}',
                                  store=store))
        if path.startswith('/file/'):
            rel = path[len('/file/'):]
            ext = os.path.splitext(rel)[1].lower()
            full = self.safe(rel)
            if not full or ext not in MEDIA:
                return self.send(404, 'text/plain', b'not found')
            return self.send(200, MEDIA[ext], open(full, 'rb').read())
        self.send(404, 'text/plain', b'not found')

    def log_message(self, *a):
        pass


def main(argv):
    port = int(argv[argv.index('--port') + 1]) if '--port' in argv else 8765
    host = '0.0.0.0' if '--lan' in argv else '127.0.0.1'
    srv = http.server.ThreadingHTTPServer((host, port), Handler)
    print(f'serving {ROOT} READMEs on http://127.0.0.1:{port}/')
    if host == '0.0.0.0':
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(('192.168.0.1', 1))
            print(f'  on the home network: http://{s.getsockname()[0]}:{port}/')
        except OSError:
            pass
    srv.serve_forever()


if __name__ == '__main__':
    main(sys.argv[1:])
