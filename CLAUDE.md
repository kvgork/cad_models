# CLAUDE.md

Personal CAD models (SO-101 arm, JeTank, gripper R&D), built with SolidCraft and kept in git.

These rules come from the Second Brain vault (`/home/koen/Documents/Vaults/Local/05-Wiki/research/`):
- `2026-11-06-cad-project-structure-best-practices.md`: naming, folders, git, revisions
- `2026-11-06-ai-assisted-cad-claude.md`: the SolidCraft MCP verification loop
- `2026-11-06-cad-rapid-prototyping-3d-printing.md`: print iterations and FDM parameters

If a rule here conflicts with those notes, the notes win; update this file to match.

## Tools (pinned, see TOOLS.md; never upgrade without asking)

- SolidCraft 0.55.0 (user Flatpak; `solidcraft-cli` in `~/.local/bin` runs its native binary, see TOOLS.md). It writes format 78 (older versions can't open those); format-75, -55 and -48 files still open. It warns on cuts that remove no material (0.41 was silent); a swept slot built from many small-step cuts has some by design, so verifiers accept that warning only on `_sweep_` cuts (`finger_common.sweep_noop`). No nightly or RC builds for committed files. The GUI (Flatpak) reads only `~/Documents`: stage view files there.
  - **Probe a new CLI only with `eval` or on a copy:** `run` executes the script's export steps and overwrote committed exports (2026-11-17, restored with `git restore`).
- git with git-lfs (patterns in `.gitattributes`).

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
  - PROJ is `SO101`, `JTNK`, `GRIP`, `STOR` or `LIB`.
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
- **Build plan with pictures (user request 2026-11-09):** an assembly README gets a step-by-step build plan, one picture per step rendered from the assembly. Use a `snapshot` script with `browser.visibility` false for parts not yet placed (`opacity=0` still draws edges) and `--body …:color=` for the new parts. Example: `strandbeest_gripper/tools/build_guide_v4b.py`. **Order the steps so nothing loose waits for a pin** (user 2026-11-22, v8): put axles and pins that enter from below in right after the part they hold, standing up as guides, and let the last plate drop over all barbs; never "turn the loose stack over and push pins in" at the end. Include a part-dimension table (hole spacing from the generator, overall size measured on the STL) so parts can be told apart and checked (user request 2026-11-10).
- **Sorting sheet (user request 2026-11-11):** every product / version gets `docs/<ASSY>_sort-sheet_A4.pdf` (`tools/sortsheet.py`, run by `build.sh`): 1:1 outlines in print orientation, PN, name, rev, qty; a 50 mm check bar. Link it from the build plan.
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
4. **Parameter range:** `check_parameters` (MCP) or a `parameters.change` run confirms the model rebuilds across the parameter range.
5. **Fit and motion:** `inspect.clearance` / `inspect.section` for fit; `joint.sweep` for mechanisms.
6. **Screenshot last:** a sanity check, never proof. Never claim a dimension from an image.
7. **Export:** re-eval the export, report the numbers against the spec in a table, and say plainly what was not checked.

## Mechanisms, linkages and gears (lessons from strandbeest_gripper, 2026-11-07)

**Modelling the mechanism**
- **Analytic model first.** Write a small Python model, and have it assert a published reference value: `jansen.py` checks Ghassaei's stride / height / ymin, which also catches a wrong branch choice. Generate the assembly script from that model.
- **Build in place, then joint.** Build every link in place at one pose. Then add `joint.as_built` revolutes with `at: {point, z: [0,0,1]}`. Verify with `motion.trace` against the model: joint centres should agree within about 0.0001 mm.
- **Closed loops solve.** `joint.drive` handles them. A redundant parallelogram (two identical legs plus a bar pinned at both ends) loses the loop, so make one end a `pin_slot`. Do the same in the real part: a short slot keeps print tolerances from binding it.
- **Planar stacks need a layer plan.** Work it out over the motion range, including hubs, screw heads and nuts (`strandbeest_gripper/tools/layers.py`).
  - Fill empty layers in a pin column with printed hubs on the lower link, never loose spacers.
  - Limit the range with hard stops if you don't need a full turn: it needs fewer layers, and stops keep the mechanism away from toggle points.
  - **Hold fixed axes at both ends (user, 2026-11-15: v6 axes bent).** In a Jansen leg K sweeps over G and J/K over O, so no straight base-to-top axle fits: use a crank arm on top (J1 pin pressed into gear and arm, arm turning in a top plate) and split G into a base post + a top-plate stub with K between them (v7, `gen_v7.py`). Pillars only outside every swept area (map them first).
- **Replacing a linkage by a fitted one (v8 four-bar, 2026-11-15).** A fit can sit on a knife edge: the first four-bar met every target but lost its flat clamp stroke with a 0.1 mm length error (stroke 19.9 → 4 mm). Fit for robustness (every length ±0.1 mm) and judge with a **continuous** metric (the gap band needed for the stroke), not a stroke length inside a fixed band, which jumps when a bump crosses the band. Assert the fitted model against the old one (`fourbar.check_against_jansen`).
  - If the coupler sweeps over the crank centre, use an **eccentric** (coupler ring on a boss on the gear) so the crank shaft can run straight to the top plate. Rocker pivots make good plate supports: post + journal + plate stub with a snap pin through (no pillars).
- **Fin-ray roots (finray v2, 2026-11-17).** To bend a fin ray by moving one root corner (pull), the corners may only be joined through the ribs: a solid root block or a root rib turns the pull into a rigid rotation. Hold such roots with pins through corner bosses (holds in Z and in tension); a TPU cylinder in an open C-socket can neither clamp nor stop pull-out (kept only as a test, v2b). A fin ray bends toward a load on its flank, so pushing its back face swings the tip away from the object.
- **An idler axle is a fixed axis too (v8 → v8b, 2026-11-22).** A D3 snap pin as idler axle failed: held by only 2 mm of base under its barb recess, split by the snap slot, flats = 0.4 play, so the idler tilted, lifted off and jumped teeth. Carry idlers on a solid post printed with the frame (Ø8, 0.15 per side) and keep them down with a big cap head on the post top (lift ≤ 0.2); the pin then only retains. If links sweep over the idler, probe the space with a column swept over the full turn before planning a top bearing.
- **Printed finger knuckles (articulated_finger v1, 2026-11-22):** round both ends with R = half the thickness about the pin. Clear the child's palm side up to R + gap above the axis (the crease, else its palm corner digs into the parent as soon as it flexes), and the flex stops near 93° by itself. Make the extension stop a spur on the tongue in a pocket of the parent (stop 2° past straight). Check the range with `joint.find_limits` on the printed parts only (with the servo STEP included it ran out of budget at 18°).
- **Rigid tools on a rotating link swing with it.** Before lengthening a tip or jaw, compute its orientation over the stroke. The fix is a pivot or a parallel twin linkage, not a longer rigid part.
- **Mirror parts.** The mirror image of an asymmetric plate is a different part: give it its own part number and mark it (UP1/UP2) so it can't be assembled wrong. A planar linkage can also be assembled in its mirror branch, so put θ = 0 joint coordinates in the README.

**Gears**
- Generate involutes in the script.
- Use **z ≥ 17 teeth at 20° pressure angle**; z16 interfered with its partner.
- Tooth phase per mesh depends on the parity of the tooth count. Use a general mesh-phase formula (`gen_v3.mesh_phase`), never a rule that only works for even counts.
- **Test a phase formula on a mesh that is NOT on the line of centres.** The collinear case (offset 0) hid a sign error that made off-axis meshes overlap. After building, always check each mesh for overlap with `inspect.clearance`.
- Couple motion with `joint.gear`.
- **Mind what rides on top of a gear.** Hubs or pins on a gear sweep over its partner's tooth tips. Make driven gears 0.5 mm thinner (no flush tops), and check every mesh over the full turn, not just one tooth pitch.

**Verifying and inspecting**
- **A joint on the driven side of a motion link (`joint.screw`, `joint.rack_pinion`, `joint.gear` b) ignores `joint.drive`/`motion.trace` on itself, silently.** Drive the source joint, and make the verifier assert that the motion really happened (range reached), not just that nothing collided (finray, 2026-11-08).
- **`pin_slot`: the slot axis belongs to `a`.** Put the part with the slot first, or the slot turns with the pin's part (v6 jaw turned 38.6°).
- **Motion-link signs:** a wrong `reverse` flag looks perfect at the as-built pose and only shows once driven, as teeth overlapping. Always run the mesh clearance check at several driven positions.
- **`inspect.clearance` "unchecked" pairs are not "clear".** Pins in holes often come back unchecked (kernel intersect failed). The verifier must count them and fail on any it doesn't expect (v4b's J1 press fits were silently unchecked).
- **A new gear in the gear layer:** re-check every pin head / barb that sits under the lowest link; pin-vs-all clearance at 12 angles catches it (v5: J3 heads vs the z60 idler; v3b's screws were never checked).
- **Kernel boolean failures that depend on position:** overlap joined features generously (0.3 mm into a wider feature, same final shape), not by 0.01 mm.
- **A join after a hole fills it (v7 GRIP-0070, 2026-11-15):** a boss joined after a bore closed the wheel pin hole; the pin-vs-all check at 12 angles found 3.6 mm³ overlap. Re-cut every bore after any later join over it. Also: `joint.sweep` tessellation under-reports tight bearing gaps (0.045 vs exact 0.200); confirm with `inspect.clearance` before calling it a collision.
- **A sweep never checks one `occurrences` group against itself.** A driver and its follower in the same group (cam plate + slider, finray v2 2026-11-17) leave the boss-in-slot contact unchecked: give every moving pair its own sweep, one part as `occurrences`, the other in `against`.
- **Exclusions in a sweep need a reason in the label.** A rigid CAD model can't bend a TPU finger: in finray v2's pull check the inner pin moving through its boss is expected, so it's left out and said so.
- **`joint.sweep` has work budgets.**
  - Leave vendor STEPs and dense gear meshes out of big sweeps.
  - Split `occurrences`/`against` into chunks (gears 2 at a time, other parts 8).
  - Check gear meshes statically: `joint.drive` steps plus `inspect.clearance` over one tooth pitch.
- **Verify scripts assert result counts.** A `zip()` over a short result list or an empty trace passes silently. Generate the verify script from the same generator, never with hard-coded coordinates.
- **Check feature warnings in the GUI** (`inspect_design` over the bridge); `eval` doesn't show them. A join that only touches a face doesn't fuse, so make joined features overlap.
- **Renames and moves:** rebuild afterwards and compare every body's volume with the volumes from before.
- **Reloading in the GUI:** opening a file that is already open just switches to its tab. Ask the user to close it (without saving) first.

## FDM printability (defaults; calibrate per printer and material, then write the measured value back)

- **Walls:** `nozzle 0.4`, `line_w 0.45`, `layer_h 0.2`. Walls on the perimeter grid (0.9 / 1.35 / 1.8 mm); nothing under one perimeter.
- **Clearances:** `fdm_clearance 0.2` (sliding). Moving parts 0.3. Rotating pin holes for M3: Ø3.4 (ISO 273 medium).
  - **Printed pin in printed hole (user rule 2026-11-08): 0.10–0.15 mm play per side** (default 0.15, as a named parameter). Press fits on printed pins: 0.2 mm interference on the diameter.
  - **Small vertical holes print 0.1–0.2 mm small** (v8 couplers, 2026-11-19: Ø3.1 pins would not go into Ø2.9 holes, 3.5 mm deep in PETG). For a printed pin pressed into a small vertical hole, draw the hole **0.1 mm larger** than the pin (Ø3.2 for a Ø3.1 pin; the shrink makes the grip, glue if loose) and put a 0.3 × 45° lead-in on the entry end(s). Drawn 0.05 interference (v8 X2, 2026-11-22) was still too tight. `tools/plates.py --only PN,PN --tag reprint` makes a reprint plate of just the fixed parts.
- **Heat-set inserts:** M3 hole Ø4.0–4.2, blind, ≥ 1 mm deeper than the insert. Use inserts for anything unscrewed twice.
- **Orientation and overhangs:**
  - Chamfer bed-facing edges; don't fillet them.
  - Overhangs ≤ 45–60° without supports.
  - Don't grow snap hooks straight up off the bed.
- **Horizontal holes:** they print small; use a teardrop or a measured offset.
- **Elephant foot:** about 0.2 mm, handled by the slicer; don't also chamfer the same edge in CAD.
- **Strength:** more perimeters, not more infill.
- **Materials:**
  - PLA only for static fit checks.
  - PETG for links.
  - ASA/PETG next to servos (they run warm).
- **Part marking:** bold capitals ≥ 4 mm, debossed ≈ 0.6 mm on a top or low-stress face. Too small for text: dots or a bag label.
- **Printed fasteners (strandbeest v4a/v4b, 2026-11-08):**
  - Keep printed pins inside the envelope of the screws/nuts they replace (`layers.py`): the existing parts are then reused unchanged.
  - **Axles, pins and printed screws get TWO parallel flats** (user rule 2026-11-15), 0.25 mm deep each, top and bottom: they print lying down on one flat (layers along the pin), the other removes the drooping top ridge and makes the part symmetric. A snap pin's slot plane stands upright in that pose (flats ⟂ slot, so the barb catch is untouched). v4a–v6 pins have one flat (made before the rule).
  - Snap barb: shoulder 0.2 mm above the stack top, 0.3 mm catch per side, 0.8 mm slot. One-piece snap pins replace pin + cap: half the pin part count.
- **Variants of one part in one assembly** (finray fingers): mount one, park the others rigid on the base so the print list counts them. Keep the mounting outline identical across variants so one mounted check covers all.
- **A part printed on a side face needs that face flush** (finray v2, 2026-11-17: a bracket block 2 mm past its wall left the wall floating, Bambu warned "floating cantilever"). Design the print face in: end block, wall and cap on one plane, or raise a block flush with a cap and print cap down (also makes vertical bores true).
- **Plate generator lessons:** pick the bed face by real mesh contact area, not convex-hull area (a hull face can span a recess); override with `<folder>/print_orient.json` when that face is wrong. (x, y) → (y, −x) is a 90° turn, not a mirror. Bambu CLI: flatten the `inherits` chain of system presets (else defaults, PETG came out PLA), add `<model_instance>` per object to the exported plate (else it reloads empty), set `curr_bed_type` (PETG fails on Cool Plate), retry its random heap-corruption aborts, stage files under `~/snap/bambu-studio/common` (snap can't read /mnt).
- **Find slicer "floating regions" with `tools/islands.py <stl> [bed-facing dir]`** (voxel scan for layer islands). Typical causes (articulated_finger v1, 2026-11-22): a feature tip a hair (0.12) off the face that lies on the bed (make it flush), a post that stops 0.35 short of the foot under it (overlap joins generously).
- **Parts on the tester dovetail (GRIP-0002) print dovetail down:** anything past the 28 mm head is over air. Put the dovetail under the middle of the footprint (`dt_y`) and give both overhangs a 45° underside from 0.2 above the rail top (z 6.2); keep the servo path open (`finger_common.base(centre_dovetail=True)`).
- **First print on a new printer or material:** print a coupon first.
- **Long sliding parts (storage drawers, 2026-11-19):** 0.5 mm per side and 0.2 mm rail-to-gusset bound a 223 mm drawer printed on its floor. Use ≥ 1.0 mm on wide side walls (they bow), ≥ 0.4 mm next to a rail edge, ≥ 0.8 mm over the top. When only one part may change (a fixed shelf), freeze its numbers as constants of the version it was drawn around (`gen_storage.py` `*_V1`) and derive the new part from those.
- **Handles:** a flat ledge with a 45° underside gives no grip (only friction). Put an upward lip on the tip (fingers hook over it); it still prints without supports.
- **Concept stage (articulated_finger, 2026-11-20):** when the user asks for several designs, build massing models first (`<product>/concepts/`, no part numbers, no exports) on the real interfaces (the dovetail numbers copied and compared with the source script, the vendor servo STEP placed) and a comparison page; allocate part numbers only for the 1–2 the user picks.
  - **Designed contacts in a clearance check** (tabs on a seat, a horn on a spline): draw the driver 0.1 off and lift the vendor part 0.05 with a *relative* `occurrence.move` (the matrix composes with the current placement), so each designed contact reads exactly 0.05 and a real overlap still shows. Exact face contact otherwise comes back `unchecked`.
  - **`inspect.clearance` can read 0 at a cut's mouth edge** (a part seated in a slot/recess, C4 and C7): the reported point moves with the part, but there is no overlap. Prove the seat gap another way: exact `inspect.interference`, plus the cut's volume drop equal to the computed oversize pocket. Then exempt that pair with the reason in the label.
  - **Servo tabs reach lower than the case:** a plinth under a hanging servo must stay below the tab tips (SCS0009: tabs 4.6 below the case bottom), not just below the case.

## SolidCraft MCP server

- **Tools:** `skill_reference {"skill":"solidcraft-modeling"}` first, then `inspect_design`, `batch`, `measure`, `body_topology`, `check_parameters`, `screenshot`.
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
