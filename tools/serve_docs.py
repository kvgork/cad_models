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
own page. Assemblies with data from tools/manuals.py (build/manuals/<ASSY>/manifest.json + pose .glb files) get an
animated 3D viewer (three.js, vendored in tools/web/three, no CDN); the others a slideshow of the README's step
pictures. Step text comes from the README at request time. Also served: /web/ (tools/web: the viewer's scripts)
and /manual-data/ (build/manuals: .json and .glb only).
"""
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


def render(md, base):
    md = re.sub(r'<!--.*?-->', '', md, flags=re.S)
    lines = md.split('\n')
    out, toc, i = [], [], 0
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
        if re.match(r'^\s*([-*]|\d+\.)\s+', l):
            tag = 'ol' if re.match(r'^\s*\d+\.', l) else 'ul'
            items = []
            while i < len(lines) and (re.match(r'^\s*([-*]|\d+\.)\s+', lines[i]) or
                                      (lines[i].startswith('  ') and lines[i].strip() and items)):
                if re.match(r'^\s*([-*]|\d+\.)\s+', lines[i]):
                    items.append(re.sub(r'^\s*([-*]|\d+\.)\s+', '', lines[i]))
                else:
                    items[-1] += ' ' + lines[i].strip()
                i += 1
            out.append(f'<{tag}>' + ''.join(f'<li>{inline(html.escape(t), base)}</li>' for t in items) + f'</{tag}>')
            continue
        if not l.strip():
            i += 1
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#|\||```|\s*([-*]|\d+\.)\s)', lines[i]):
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


def page(title, body):
    return (f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>'
            f'<style>{CSS}</style></head><body>{body}</body></html>').encode()


# ---------- assembly manuals ----------

IMG_RE = re.compile(r'!\[[^\]]*\]\(([^)\s]+)[^)]*\)')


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


def build_plan(rel):
    """The '## Build plan' section of a README -> {title, intro, steps: [{title, text, images}], outro} (Markdown text,
    picture paths repo-relative) or None. Steps under '### ' headings that hold pictures are one step per heading
    (text around the pictures); otherwise each picture is a step and its text is what stands before it (since the
    previous picture; for the first picture only the last paragraph, the rest is the intro); a picture with no text of
    its own shares the previous one's."""
    base = os.path.dirname(rel)
    md = re.sub(r'<!--.*?-->', '', open(os.path.join(ROOT, rel), encoding='utf-8').read(), flags=re.S)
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
    return {'title': h1, 'intro': '\n'.join(intro).strip(), 'steps': steps, 'outro': '\n'.join(outro).strip()}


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
.badge.anim{background:#2fb36b;color:#fff}
"""


def manual_page(m):
    """One manual: the 3D viewer (manifest) or the slideshow (README pictures)."""
    r, plan, man = m['readme'], m['plan'], m['manifest']
    base = os.path.dirname(r)
    rend = lambda t: render(t, base)[1] if t else ''          # noqa: E731
    by_img = {}
    for i, st in enumerate(plan['steps']):
        for p in st['images']:
            by_img.setdefault(p, i)
    furl = lambda p: '/file/' + urllib.parse.quote(p)        # noqa: E731
    if man:
        steps = []
        for st in man['steps']:
            k = by_img.get(os.path.normpath(st['png']))
            ps = plan['steps'][k] if k is not None else None
            steps.append(dict(st, html=rend(ps['text']) if ps else '<p><i>(no text for this picture in the README)</i></p>',
                              heading=(ps or {}).get('title'), png_url=furl(st['png'])))
        data = {'mode': '3d', 'assy': m['key'], 'dataUrl': '/manual-data/' + urllib.parse.quote(man['assy']) + '/',
                'poses': man['poses'], 'steps': steps}
    else:
        data = {'mode': 'slides', 'assy': m['key'],
                'steps': [{'title': st['title'] or f'Picture {i + 1}', 'heading': None, 'html': rend(st['text']),
                           'images': [furl(p) for p in st['images']]} for i, st in enumerate(plan['steps'])]}
    kind = ('<span class="badge anim">animated 3D</span>' if man else
            '<span class="badge">pictures only (no animation data)</span>')
    nav = (f'<nav><a href="/manuals">all manuals</a><a href="/view/{urllib.parse.quote(r)}">README</a>'
           f'<a href="/">all READMEs</a></nav>')
    body = (f'{nav}<h1 id="mtitle">{inline(html.escape(plan["title"]), base)} {kind}</h1>'
            + (f'<details><summary>Before you start (README intro)</summary>{rend(plan["intro"])}</details>' if plan['intro'] else '')
            + '<div id="app"><div id="stagewrap"><div id="stage"><div id="loading">loading…</div></div>'
            '<div id="controls"></div><div id="status"></div></div>'
            '<div id="side"><div id="steptitle"></div><div id="legend"></div><div id="steptext"></div></div></div>'
            + (f'<details><summary>After the last step (README)</summary>{rend(plan["outro"])}</details>' if plan['outro'] else '')
            + '<script type="importmap">{"imports":{"three":"/web/three/three.module.js",'
              '"three/addons/":"/web/three/addons/"}}</script>'
            + f'<script id="manual-data" type="application/json">{_json_script(data)}</script>'
            + '<script type="module" src="/web/manual.js"></script>')
    return page(f'{m["key"]} manual', f'<style>{MANUAL_CSS}</style>' + body)


def manuals_index():
    ms = manuals()
    rows = []
    for m in sorted(ms.values(), key=lambda m: m['readme']):
        kind = '<span class="badge anim">animated 3D</span>' if m['manifest'] else '<span class="badge">pictures</span>'
        rows.append(f'<tr><td>{html.escape(m["product"])}</td><td>{html.escape(m["version"])}</td>'
                    f'<td><a href="/manuals/{urllib.parse.quote(m["key"])}">{html.escape(m["key"])}</a></td>'
                    f'<td>{m["steps"]}</td><td>{kind}</td><td>{html.escape(re.sub(r"[*`]", "", m["title"]))}</td></tr>')
    n_anim = sum(1 for m in ms.values() if m['manifest'])
    body = ('<nav><a href="/">all READMEs</a></nav><h1>Assembly manuals</h1>'
            f'<p>{len(ms)} build plans, {n_anim} with an animated 3D viewer (data from <code>tools/manuals.py</code>), '
            'the others as a slideshow of the README pictures.</p>'
            '<table><tr><th>Product</th><th>Version</th><th>Assembly</th><th>Steps</th><th>Manual</th><th>Title</th></tr>'
            + ''.join(rows) + '</table>')
    return page('Assembly manuals', '<style>.badge{display:inline-block;font-size:12px;padding:1px 6px;border-radius:9px;'
                'background:#ddd}.badge.anim{background:#2fb36b;color:#fff}</style>' + body)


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
            m = manuals().get(path[len('/manuals/'):])
            if not m:
                return self.send(404, 'text/plain', b'no such manual')
            return self.send(200, 'text/html; charset=utf-8', manual_page(m))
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
            up = os.path.dirname(os.path.dirname(rel))
            nav = (f'<nav><a href="/">all READMEs</a>'
                   + (f'<a href="/view/{urllib.parse.quote(os.path.join(up, "README.md"))}">up</a>' if os.path.dirname(rel) else '')
                   + '<a href="#top">top</a></nav>')
            return self.send(200, 'text/html; charset=utf-8',
                             page(rel, f'<a id="top"></a>{nav}<details><summary>contents</summary>{toc}</details>{body}'))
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
