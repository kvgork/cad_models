#!/usr/bin/env python3
"""Stage one product's share of the shared files, for one-branch-per-product commits.

    python3 tools/split_stage.py <product> [--final] [--claude]

Writes blobs straight into the index (the working tree is never touched):
  - PARTS.md: HEAD's file plus the working-tree rows whose Folder cell names <product>/...;
    rows of other products stay as in HEAD (new ones left out). The "Next free:" line
    stays as in HEAD unless --final (use --final on the last product branch).
  - README.md (root): the product's row from the working tree, other rows as in HEAD
    (a new product row is appended to the table only with --final).
  - CLAUDE.md, .claude/: only with --claude (normally they go in the tools branch).
Then `git add -A <product>` and commit. Run `git diff --cached --quiet` first: anything
already staged would ride along. Build each branch from the current main (after the
previous one merged), never from an old HEAD.
"""
import re, subprocess, sys

def git(*a, inp=None):
    return subprocess.run(['git', *a], input=inp, capture_output=True, text=True, check=True).stdout

def head(path):
    try:
        return git('show', f'HEAD:{path}')
    except subprocess.CalledProcessError:
        return ''

def stage(path, text):
    sha = git('hash-object', '-w', '--path', path, '--stdin', inp=text).strip()
    git('update-index', '--add', '--cacheinfo', f'100644,{sha},{path}')

PN = re.compile(r'\| ((?:[A-Z0-9]+)-\d{4}) \|')

def pn(line):
    m = PN.match(line)
    return m and m.group(1)

def folder_cell(line):
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    return cells[4] if len(cells) > 4 else ''

def parts(product, final):
    base = head('PARTS.md').splitlines(True)
    work = open('PARTS.md', encoding='utf-8').read().splitlines(True)
    if final:
        return ''.join(work)
    bmap = {pn(l): l for l in base if pn(l)}
    mine = lambda l: any(f.strip().split('/')[0] == product for f in folder_cell(l).split(','))
    out = []
    for l in work:
        k = pn(l)
        if k:
            if mine(l):
                out.append(l)
            elif k in bmap:
                out.append(bmap[k])
        elif l.startswith('Next free:'):
            out.append(next((x for x in base if x.startswith('Next free:')), l))
        else:
            out.append(l)
    return ''.join(out)

def readme(product, final):
    key = f'[{product}]'
    base = head('README.md').splitlines(True)
    work = open('README.md', encoding='utf-8').read().splitlines(True)
    if final:
        return ''.join(work)
    row = next((l for l in work if l.startswith('| ' + key)), None)
    out = [row if (row and l.startswith('| ' + key)) else l for l in base]
    if row and row not in out:
        sys.exit(f'{product}: new README row; stage it with --final or by hand')
    return ''.join(out)

def main(argv):
    if not argv or argv[0].startswith('-'):
        sys.exit(__doc__)
    product, final = argv[0].rstrip('/'), '--final' in argv
    stage('PARTS.md', parts(product, final))
    stage('README.md', readme(product, final))
    if '--claude' in argv:
        git('add', 'CLAUDE.md', '.claude')
    print(git('diff', '--cached', '--stat', '--', 'PARTS.md', 'README.md', 'CLAUDE.md', '.claude'))

if __name__ == '__main__':
    main(sys.argv[1:])
