#!/usr/bin/env python3
"""Small read-only web server to read product READMEs (build plans with pictures) in a browser.

    python3 tools/serve_docs.py                 # http://127.0.0.1:8765 (this computer only)
    python3 tools/serve_docs.py --lan           # also reachable from phone/tablet on the home network
    python3 tools/serve_docs.py --port 9000

Index page lists every README.md in the repo; /view/<folder>/README.md renders one (stdlib only,
small Markdown subset: headings, paragraphs, lists, tables, images, links, bold/italic/code,
HTML comments dropped). Only README.md files and pictures/PDFs inside the repo are served;
nothing can be written.
"""
import html
import http.server
import os
import re
import socket
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif',
         '.svg': 'image/svg+xml', '.pdf': 'application/pdf', '.webp': 'image/webp'}
SKIP = {'.git', '.agent-state', 'node_modules', '_superseded', '.claude'}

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
                             page('cad_models docs', f'<h1>cad_models: READMEs</h1><ul>{items}</ul>'))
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
