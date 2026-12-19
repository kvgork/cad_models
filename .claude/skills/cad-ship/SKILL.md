---
name: cad-ship
description: Commit, push and merge work in this CAD repo the way the user wants it: one branch + PR + merge commit per product, tools/CLAUDE.md branch first, shared files (PARTS.md, README.md) split per product with tools/split_stage.py, LFS checks. Load when the user asks to commit, push, open a PR or merge.
---

# Shipping work: one branch per product

User rule (2026-11-15): "commit and push and merge new commits, a branch per project". Only when the user asks. Never commit before `git lfs env` works.

## Before

1. `python3 tools/audit.py`, `python3 tools/printlist.py --check` and `python3 tools/prep.py --check` (step 0 current, later steps pointer-only): fix every FAIL first (or tell the user and leave that product out).
2. `git status --short`: sort every change by product. Unfinished work (a WIP version) stays uncommitted. Products finished in earlier sessions but never committed go in their own branch too (say so).
3. Read HEAD's TOOLS.md before writing a version-bump message (2026-12-06: the 0.52 bump had never been committed, so the bump was 0.41 → 0.55).
4. New file types: every big binary needs an LFS pattern in `.gitattributes` before it is added (`.gif` was missing until 2026-12-06). `audit.py` checks this.

## Order and recipe

1. **Tools branch first**: `tools/`, `.gitattributes`, `CLAUDE.md`, `.claude/`, TOOLS.md. A SolidCraft version bump is its own commit inside it (TOOLS.md + the CLAUDE.md tools line only).
2. **One branch per product** (`<product>-<what>`), built from the current `main` after the previous PR merged:
   ```bash
   git fetch -q && git branch -f main origin/main && git symbolic-ref HEAD refs/heads/main && git reset -q
   git diff --cached --quiet || git reset -q     # staged renames from earlier sessions block this; a mixed reset unstages without touching files
   git checkout -q -b <product>-<what>
   python3 tools/split_stage.py <product> [--final]   # --final on the LAST product branch (PARTS "Next free" line, new README rows)
   git add -A <product>
   git diff --cached --stat                     # only this product + its PARTS/README rows
   ```
   Commit (message body: what changed, PNs, check results, NEEDS PRINT TEST), `git push -u origin <branch>`, `gh pr create --base main`, `gh pr merge --merge`, confirm `gh pr view --json state`.
3. Afterwards: sync main as above, `git status --short` must be empty (or only the WIP you left out), `printlist.py --check` passes.

## Lessons

- 2026-11-22 (PR #15): renames staged earlier for another project rode along into the tools PR: always check `git diff --cached --quiet` before staging a branch.
- Shared files split over sequential branches must be built from the current main; re-inserting from an old HEAD duplicated a README row (fixed in #19).
- A large push (400+ MB LFS) can take minutes: give the command a long timeout.
