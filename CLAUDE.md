# CLAUDE.md

Personal CAD models (SO-101 arm, JeTank, gripper R&D), built with SolidCraft and kept in git.

These rules come from the Second Brain vault (`/home/koen/Documents/Vaults/Local/05-Wiki/research/`):
- `2026-11-06-cad-project-structure-best-practices.md`: naming, folders, git, revisions
- `2026-11-06-ai-assisted-cad-claude.md`: the SolidCraft MCP verification loop
- `2026-11-06-cad-rapid-prototyping-3d-printing.md`: print iterations and FDM parameters

If a rule here conflicts with those notes, the notes win; update this file to match.

## Tools (pinned, see TOOLS.md; never upgrade without asking)

- SolidCraft 0.70.0 (user Flatpak, upgraded from 0.68.0 on 2026-12-23, see TOOLS.md; `solidcraft-cli` in `~/.local/bin` runs its native binary, see TOOLS.md). It writes format 78 (older versions can't open those); format-75, -55 and -48 files still open. It warns on cuts that remove no material (0.41 was silent); a swept slot built from many small-step cuts has some by design, so verifiers accept that warning only on `_sweep_` cuts (`finger_common.sweep_noop`). No nightly or RC builds for committed files. The GUI (Flatpak) reads only `~/Documents`: stage view files there. 0.55 also refuses two features with the same name (0.52 allowed it): helpers called twice in one script need a per-body prefix (v4 frames: `FrameDovetail`, `Frame…`). **After any upgrade, rebuild and verify every version**, not just one smoke test: v4a/b/c did not build on 0.55, found only by `audit.py`'s stale-log check (2026-12-06).
  - **Probe a new CLI only with `eval` or on a copy:** `run` executes the script's export steps and overwrote committed exports (2026-11-17, restored with `git restore`).
- git with git-lfs (patterns in `.gitattributes`).


## Skills and agents (this repo, `.claude/`)

Domain lessons live in project skills, loaded only when needed. **Load the skill before the work it covers** (and name it in any agent brief):
- `cad-mechanism`: linkages, fingers, multi-DOF joints, gears, concept stage.
- `cad-print-kit`: FDM rules, printed pins and fits, slender features, slicer warnings, plates.
- `cad-verify`: verifier and clearance/sweep pitfalls.
- `cad-build-plan`: build-plan pictures and sorting sheets.
- `cad-ship`: commit, push and merge one branch per product (`tools/split_stage.py`).

Agents: `cad-designer` (builds a version end to end, never commits) and `cad-checker` (read-only, independent pass/fail with evidence; run it before calling work done). `tools/audit.py` is the repo-wide mechanical check (run before every commit and by `cad-checker`).
New lessons go in the matching skill; CLAUDE.md keeps only rules every session needs.

## Layout

```
<product>/README.md                    what it is, interfaces, print notes
<product>/cad/<PN>_<name>.json         command script: the source of truth (parametric)
<product>/cad/<PN>_<name>.sc           built design, regenerated from the script (LFS)
<product>/cad/<PN>_<name>.check.json   overlay: fit/clearance check run with --in <part>.sc
<product>/exports/<PN>_<name>_<REV>.{step,stl,3mf}   generated only; never hand-edit
<product>/exports/_superseded/         replaced exports are moved here, never deleted
<product>/tools/                       generator / analysis scripts (python), repo-relative paths
lib/<group>/<LIB-NNNN>_<name>.<ext> + SOURCE.md   vendor parts, READ-ONLY (older ones; new ones go in base/)
base/<maker>_<model>/                  general reusable CAD: vendor STEP (LIB-NNNN, READ-ONLY) + SOURCE.md with measured interfaces + Z-up matrix; see base/README.md
tools/build.sh                         rebuild all (`--assemblies` runs overlays, ~10 min), then refresh print lists; tools/parts.py reads PARTS.md
tools/printlist.py                     writes each README's print list (qty per STL) + fastener BOM; `--check` fails if stale
tools/sortsheet.py                     A4 sorting sheet <folder>/docs/*_sort-sheet_A4.pdf: 1:1 part outlines + PN/qty
tools/plates.py                        ready-to-slice plates <folder>/exports/plates/*.3mf (+ PNG), 256 mm bed; `--bed 180`; <folder>/print_orient.json {PN: bed-facing dir} overrides the lay-flat guess
tools/audit.py                         repo-wide mechanical audit (PARTS, export names, version folders, verify logs, links, LFS, tool version; `--geometry` islands + slender features); run before every commit
tools/split_stage.py                   stages one product's PARTS.md / README.md rows for one-branch-per-product commits (skill cad-ship)
.claude/skills/, .claude/agents/       project skills (domain lessons) and agents (cad-designer, cad-checker)
<product>/fasteners.json               fastener BOM source (screws, nuts, washers, inserts, spacers per position)
PARTS.md                               part register (PN, name, folder); TOOLS.md pinned versions
```

**Products with several design versions** get one folder per version, each a complete product (see `strandbeest_gripper/`):

```
<product>/README.md                    overview: version table + comparison
<product>/tools/                       generators/verifiers shared by all versions
<product>/v<N>[x]_<short-name>/        e.g. v2_dual-finger, v3a_pivot-jaws
    README.md  cad/  exports/  docs/   exports = the COMPLETE print kit for that version,
                                       shared parts included (LFS stores identical files once)
```

- A new version gets a new folder and a new assembly number. Earlier versions are left untouched.
- Parts that don't fit an earlier version get new part numbers; parts that do fit keep theirs.
- `tools/build.sh <product>/<version>` builds one version.

## Naming and revisions

- **File names are readable: `<PN>_<name>`**, where name is lower-case `a-z 0-9 -` from the Name column of `PARTS.md` (e.g. `GRIP-0015_link-j-hub.json`). There is never a revision in a native file name.
  - **User decision (2026-11-07):** this deliberately extends the vault rule "file name = part number". A bare code isn't readable.
  - Component and body names in assemblies use the same `<PN>_<name>` (+ `_F1`/`_F2` instance suffixes).
  - Generators get names from `tools/parts.py`, never typed by hand.
- **Part numbers:** `<PROJ>-<NNNN>`.
  - PROJ is `SO101`, `JTNK`, `GRIP`, `STOR`, `DESK` (desk display, 2026-12-17), `PHON` (phone holders, 2026-12-25) or `LIB`.
  - 0001–8999 are parts and 9000–9999 are assemblies.
  - Never reuse or renumber a part number.
- **New part number:** take the next free one from `PARTS.md`, add a row there **with a name and folder**, and tell the user it was allocated. **Re-read `PARTS.md` right before allocating** (2026-11-15: another session had taken GRIP-0098…0106 in the working tree while v8 was being designed).
- **Print list (user rule 2026-11-07): every product / version README has one.** It says how many of each exported STL to print (file name, qty, part, material) and the total.
  - Generated by `tools/printlist.py` between `<!-- printlist:start/end -->` markers, never hand-written.
  - Quantities are counted from the assembly script's components (purchased `lib/` parts left out). Without an assembly it is 1 of each STL.
  - It fails if an export is missing from the assembly or the other way round. Run `tools/printlist.py --check` before every commit that touches exports.
- **Fastener BOM (user rule 2026-11-07): every product / version README has one.** It is generated from `<folder>/fasteners.json` (qty, where, items; `"approx": true` for washers) as a shopping list with totals plus a where-it-goes table.
  - Every screw, nut, washer, insert and spacer goes in it, with standard and length. Lengths come from the stack; mark unverified ones **NEEDS CHECK**.
  - If there are no fasteners, use `{"note": "No fasteners.", "lines": []}`. A missing file fails `--check`.
  - Never hand-write quantities in other README tables.
- **Print plate (user rules 2026-11-08, 2026-11-15): every product / version gets ready-to-slice Bambu Studio projects** in `exports/plates/`, made by `tools/plates.py` (run by `build.sh`) from the print-list quantities. Printer, plate type and filament per material live in `tools/printer.json` (now: X2D 0.4, Textured PEI, PETG HF / TPU 90A). Bambu Studio's own CLI writes each project and slices it as a check; a refused slice fails the build, slicer warnings (floating regions) are printed: fix them, don't ship them. **Placement:** only inside the area every nozzle reaches (X2D: x ≥ 20.5), 5 mm from its edges, 4 mm between parts, +3 mm brim room around tall slender parts, block centred. **Rigid and TPU on separate plates** (grouped by the PARTS.md material). Mention the plate file in the README with the slicer notes.
- **Build plan with pictures + sorting sheet (user requests 2026-11-09, 2026-11-11, standard 2026-11-30):** every assembly README gets a step-by-step build plan with one rendered picture per step, a part-dimension table, and its `docs/<ASSY>_sort-sheet_A4.pdf` linked and shown. How (the required standard): skill `cad-build-plan`.
- **Labels on existing parts** (v5): a debossed label keeps fit, so the part keeps its PN at the next revision (X2), used only by the new version; parts whose geometry doesn't change stay X1. After any later thickness change, re-check each label cut by its volume drop (a thinner z60 idler left its label cutting air).
- **Export name:** `<PN>_<name>_<REV>.<ext>`.
  - Unreleased print iterations are `X1`, `X2`, ….
  - A release takes a letter `A`, `B`, … (skip I O Q S X Z) and a git tag `<PN>/<REV>`.
  - A change that breaks fit or function with the old part gets a **new part number**. A change that keeps fit gets the next revision.
- **First command of every part script:** `document.metadata.set` with `part_number`, `description` (`NOUN, MODIFIER`, upper case), `revision` and `project`.
- **Assemblies:** set `component.metadata.set` (`part_number`, `description`, `bom_type`; `purchased` for `lib/` parts) on every component.
- **Names inside the model:** every feature, body, parameter and interface gets a name. Parameters get a comment that says the design intent.

## git

- `.sc .step .stp .stl .3mf .pdf .png` go through LFS (`.gitattributes`). Never commit before `git lfs env` works.
- `cad/*.json` use `diff merge=binary`: never let git auto-merge a command script.
- Commit **before** every export that will be printed; the export and the print log refer to that commit.
- Commit the script and its regenerated `.sc`/exports together.
- Before every commit: `python3 tools/audit.py -q` (no FAIL), `tools/printlist.py --check` and `tools/prep.py --check` (every build plan starts with a generated Step 0: Preparation, user rule 2026-12-19). Audit also runs `tools/manuals.py --check` (3D-manual drift, WARN only): run `python3 tools/manuals.py` after README, prep or guide edits. How to commit (branch per product): skill `cad-ship`.
- A SolidCraft version bump is its own commit. Ignored: `.agent-state/`, `*.bak`, `.~*.lock`.

## Modelling with SolidCraft

- **Script first.** Write or edit `<PN>.json`, then `tools/build.sh <product>` or `solidcraft-cli run cad/<PN>.json --save cad/<PN>.sc`.
  - Script paths are relative to the repo root.
  - Exports are steps in the script.
  - The `.sc` is never the master.
- **Parametric:** sizes, fits and positions are named parameters or expressions. No magic numbers in features.
- **Feature order:** fully define sketches, sketch on planes, origin-centred. Order is base → add/cut → holes → fillets and chamfers last.
- **Picks:** picking an edge or face by a coordinate breaks when dimensions change. Re-verify after every parameter change.
- **Assemblies and mechanisms:**
  - Ground one fixed reference.
  - Use `joint.create` (revolute, slider…) with limits.
  - Check motion with `joint.drive`, `motion.trace` and `joint.sweep` (collisions over the range).
- **`solidcraft-cli` subcommands:**
  - `run x.json --save x.sc [--in base.sc] [--results] [--json-out f]`
  - `eval x.sc` (bodies, bbox, volume, timeline errors)
  - `snapshot --in x.sc --out shot.png --view iso`
  - `commands` (the full catalog; grep it)
- **Fit checks:** `file.insert_step` the `lib/` part, place it with `occurrence.move` (`"<name>:1"`, `move_grounded: true`, a 3×4 `matrix`), then run `inspect.clearance` with `against: [...]`. Without `against` it checks 0 pairs. Against big vendor STEPs it is slow (~10 min) and can return `unchecked`; confirm those pairs with `inspect.section`.

## Verification loop (required before saying a part is done)

1. **Spec first.** Write down the envelope, interface positions and diameters, wall thickness and expected volume/bbox in the README or the request.
2. **Build in small stages:**
   - MCP: `batch` with `expect` (bodies, bbox, `volume_mm3`).
   - CLI: `eval` after each stage.
3. **Measure:** `measure`/`eval` after each stage. Get hole and boss positions from `body_topology` (cylinder origin, axis, radius), never from volume or a picture. A cut that leaves the volume unchanged missed.
4. **Parameter range:** a `batch` dry run with `set_parameter` steps (MCP; 0.70 has no `check_parameters`) or a `parameters.change` run confirms the model rebuilds across the parameter range.
5. **Fit and motion:** `inspect.clearance` / `inspect.section` for fit; `joint.sweep` for mechanisms.
6. **Screenshot last:** a sanity check, never proof. Never claim a dimension from an image.
7. **Export:** re-eval the export, report the numbers against the spec in a table, and say plainly what was not checked.

## Mechanisms, verifiers and printability

Lessons for these are in the skills `cad-mechanism`, `cad-verify` and `cad-print-kit` (see above). Load them before mechanism, verifier or print work.

## SolidCraft MCP server

- **Tools:** `skill_reference {"skill":"solidcraft-modeling"}` first, then `inspect_design`, `batch`, `measure`, `body_topology`, `run_script` (`dry_run`), `screenshot`. Strength: `tools/materials.py` + `tools/checks.py` (see agent cad-designer).
- **Path sandbox:** MCP `open` and `save` only work inside `/tmp/solidcraft-mcp-<pid>-*`.
  - Build with the CLI in the repo, then copy the `.sc` there to view it in the GUI.
  - To fix this permanently, start the server with `--allow-path /mnt/data/workspaces/cad_models`.
- **Live GUI:** port in `~/.local/share/solidcraft/control/current.port`, token in `<port>.token`. Bridge with `solidcraft-cli mcp --connect 127.0.0.1:<port> --token <t>`.

## Hard limits

- Never modify anything under `lib/`, a vendor file in `base/`, `exports/_superseded/` or a released (tagged) revision.
- Never call `new_design` over an existing file, and never use `--allow-any-path`.
- Never upload CAD files to external services.
- Never start a print. Uploads to a printer use auto-start off; a human starts every print.
- Tolerances, fits and DFM sign-off are drafts until printed and measured. Mark them **NEEDS PRINT TEST** in the README.
- Before moving or renaming files: make a backup, or make sure the tree is committed. Then rebuild and compare volume and bbox per part.
