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
- **Build plan with pictures (user request 2026-11-09):** an assembly README gets a step-by-step build plan, one picture per step rendered from the assembly. Use a `snapshot` script with `browser.visibility` false for parts not yet placed (`opacity=0` still draws edges) and `--body …:color=` for the new parts. Example (old style, plain colours): `strandbeest_gripper/tools/build_guide_v4b.py`; the current standard is the sub-bullet below. **Order the steps so nothing loose waits for a pin** (user 2026-11-22, v8): put axles and pins that enter from below in right after the part they hold, standing up as guides, and let the last plate drop over all barbs; never "turn the loose stack over and push pins in" at the end. Include a part-dimension table (hole spacing from the generator, overall size measured on the STL) so parts can be told apart and checked (user request 2026-11-10).
  - **This is the standard for EVERY build plan (user 2026-11-30: "much better, make sure this is always done this way"); older plans get it when they are next touched.** **Name every part and show the directions in the pictures (v4b "instructions unclear"):** each step picture colours each new part differently and names it in a legend beside the picture (colour swatch, PN, name, which one; 26 px font, **no leader lines**: user 2026-12-06 "make default"), shows push arrows, and has an axis inset (+X / +Y / +Z) seen from the same side; the camera is aimed at the step's new parts from a side where they show (not one iso of the whole assembly: pins vanish). Split "assemble on the bench, then fit" into a/b steps. Step text self-contained (no "as v3 step 3"), every PN named, directions as ±X/±Y/±Z with a key saying which physical side each is. Tool: `tools/build_guide_named.py` (example: `articulated_finger/tools/build_guide_v4.py b-named`) (labels found from each part's colour in the render, no camera model). Snapshot camera: yaw 0 looks from −Y, 90 from −X, 180 from +Y; pitch > 0 from above.
- **Sorting sheet (user request 2026-11-11):** every product / version gets `docs/<ASSY>_sort-sheet_A4.pdf` (`tools/sortsheet.py`, run by `build.sh`): 1:1 outlines in print orientation, PN, name, rev, qty; a 50 mm check bar. Link it from the build plan **and show its picture there** (user 2026-11-30): sortsheet.py also writes `<...>_sort-sheet_A4_p<k>.png` per page; embed each, linked to the PDF.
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
- **Give every mechanism joint its real limits (articulated_finger v2, 2026-11-25).** Without limits a GUI drive or drag runs past the printed stops (finger bent back through its spurs, folded through itself), and the user reads that as "broken". Set the driver's limits to the contact range from `joint.find_limits` (a named constant the verifier compares with the measurement), and the followers' limits from the model at those ends plus a small margin. `find_limits` ignores the swept joint's own limits but stops at others' ("limit"): clear the followers' limits before it and set them again after.
- **Links inside a finger (articulated_finger v3, 2026-11-28).** A link that crosses a joint on the palm side cuts across the inside of the curl, and a pivot far up a phalanx leaves the link line through the joint axis (no lever arm): a grid of ~50k such layouts found none that curled. What works: links in centre layers, knuckles with twin tongues held by stub pins (one each side, so no joint pin crosses the links), and pivots ~5 mm from the joints (in the child's tongues, or held by the parent's cheeks through an arc slot in the child's tongues). Fit each link alone first (B0/M1 sets PIP, then P1/D1 sets DIP, then the rod): the joint fit with a point-count cost never converged; a continuous outside-depth cost and per-link grids did (`fingerlinks3.py`). Size arc slots from a fixed design range, not from the measured stops (the slot end *is* the stop: circular).
- **Adding a second axis to a linkage finger (articulated_finger v4 wave, 2026-11-29).** Before placing a new axle, map what the existing drive sweeps: behind v3's knuckle the horn pad (r 25), rod and MCP lever fill the centre layers from z 15 to 72, so no axle on y = 0 fits there. Put the bearing behind the swept area (rear tower) on tail arms in free layers (the cheek layers). Tilting the whole drive with the finger (yoke / turntable) keeps the curl planar and independent. Tilting only the knuckle makes the drive rod cross the new joint: ball ends, rod tilt ≈ lateral offset / rod length (17° here), and the curl couples to the wave. Model that coupling first (`gen_v4.b_solve`) and check rod clearance before building. A mechanism with two inputs needs the other input locked in the verifier (`joint.limits` min = max), or the solver moves it instead (v4b curl looked "wrong" until then). A window or slot that stops a swinging lever must be the union of the lever at small steps, never one hull of the end positions: the hull bulges past the stop faces (22° instead of 20°). A frame or arm next to a part that tilts must start outside its x range (+0.4): a rear arm drawn 0.3 into the yoke overlapped it at every pose.
- **From mechanism study to print kit (articulated_finger v4, 2026-11-29).** A study that passes motion checks can still be unprintable: v4a/v4c's tail arms, rear boss and lever hung in the air. Redo the moving parts so every piece starts on the part's bed plane (a rear **leg** standing on the bed; v4b's knuckle tail and boss at its bottom plane) or on a 45° underside from a supported face. Stops without extra parts: a leg's foot in a window that is the union of its section at 1° steps (exact contact at ±W), or the moving part's own bottom corners landing on flat pads (only where the corner's height is monotonic over the range; check, a corner can dip in mid-range). A stop plate over a handle blocks assembly from above: use an open slot (two ears).
  - **Rod across a second joint:** put it on the plane of the new axis (y 0). The H–L length then changes by 2 (z_w − z_H)(z_L − z_w)(1 − cos w), even in w and tiny; off that plane it changes linearly and one-sided (4.9° MCP in v4b's study vs 1.3° centred). Ball ends printed as hourglass bores on straight pins; take the flare from the model's worst tilt at both ends + 3° (v4b: 17.5 / 16.2 → 21°). The rod can slide along its pins: say so (curl play with wave).
  - **Coupled inputs and joint limits:** with coupling the finger's stops move with the other input. Set the driver's limits to the intersection over that range, the followers' from the model over it, and verify "stopped by the finger's own stop pairs, at or past the limits" instead of one fixed range.
  - **Bambu "floating cantilever" hunting:** slice the one part alone with a feature cut away (`plates.bambu_project` on a one-part 3MF) until the warning goes; cheaper than guessing. Causes found: wings of a block that begin past the dovetail head edge with nothing under their front (run the deck from over the head back); a chamfer that starts mid-bridge, leaving the strip before it held at one end (start it at the support).
- **Scaling a mechanism down and putting it on a robot (strandbeest v9 on the SO-101, 2026-11-29).** Pins, shafts, walls and gear modules don't scale: below ~0.9 x v8 the Q column hit the ring sweep. Refit the linkage with the real part sizes as constraints (ring = e + walls, column vs ring / gears / idler, exact capsule gaps between legs A and B that move together; `fourbar9.py`), cost = base footprint. Re-check rules that held at the old size: the eccentric boss reaches 2e + wall from the crank centre, so v8's "flange on the root circle" failed at Z28 (cranks went to Z33).
  - **Find a vendor servo inside a vendor part by interference:** pocket faces give the case size (floor-to-ceiling 24.8 = STS3215 width), then try the few candidate orientations with `inspect.interference` (wrong ones overlapped 500-3500 mm3, the right one 0).
  - **Wrist roll sweeps everything below the gripper:** mesh the wrist bracket (`model.mesh`), map it into the gripper frame and list the max radius per height; keep the module above that envelope (SO-101: r 38 up to gripper z ~4). That decided which shaft the horn drives (A1, not the centred idler).
  - **A hub screwed to a horn goes on first** when later parts cover its screws: build the mechanism on the bench and offer it onto the hub (pegs + shaft through the bearing, barb above the plate). Draw the horn recess 0.05 off so the check proves the seat.
- **Three-DOF finger concepts (articulated_finger v5, 2026-12-05).** Independent MCP flexion + curl + sway: a curl pivot off the MCP axis couples them (v3: MCP 86° curled PIP 79°). A rod with ball joints at both ends has a free spin the solver picks at random: model the straight-pin end as `cylindrical` (what it is), in the analytic model too. A pin head beside a ball end needs head radius × sin(tilt) gap (1.2 at 20°), and plates beside a rod that tilts with sway need (distance from the tilt axis) × sin 20° + half thickness: keep them near the axis. A rod on the sway plane sweeps ~90° relative to the proximal: map its wedge before placing pivot bars, pins, servo cases, and add mid-range poses to corner checks. With serial MCP flex → sway axes, sway at MCP 90 becomes a twist about the finger axis; only a differential knuckle keeps a true side swing. PETG flexures give ~8° here: no use for 90° / ±20° joints.
- **Fingers for a hand fit a lane (v5 lane round, 2026-12-05; user rejected a 49 mm-wide finger: "for a hand there need to be fingers next to each other").** Set the lane (finger pitch, here 22 target / 24 max) as a hard requirement and check it with neighbour copies (`component.insert_design flexible:true`, ground the copies; `joint.limits` is refused on their joints, so drive joint by joint and read every angle back). Stack servos in single file in the palm, on edge (AmazingHand trick: two servos + ball rods make a differential knuckle, same direction = flex, opposite = sway); a width limit is paid in palm length (118 mm for 3 SCS0009). Between neighbours the knuckle is the widest part. A rod through a swaying knuckle sweeps a wedge: per part it passes, clearance c·cos t − r·sin t (face distance c, rim r, tilt t); the sway that fits falls with flexion. Two ball joints: add `joint.create type perpendicular` (or cylindrical) against rod spin. Start hourglass flare cones 0.6 outside the faces. **Palm height follows the servos stacked per lane** (3/2/1 SCS0009 high → 118.5/85.5/~53 mm): user found 118.5 too high and allowed gaps between fingers; a 2-column brick at pitch 28 gave 85.5 (`fingerv5.packing_study()`). Horns crossing a lane centre need a height stagger, check the lower rod against the upper horn's eye at opposite extremes; a servo off the rod plane costs force (bigger horn radius, C3 curl −40 %).
- **From 3-DOF concept to print kits (articulated_finger v5a servo / v5b manual, 2026-12-06).** `joint.find_limits` reads a pair that touches at the start ~0.11 mm late (sway 21.2 vs 20): prove such stops by exact interference ±0.25° around the stop. Hourglass waist ≥ pin Ø / cos(tilt) + play (Ø3.4 left 0.04 at 21.5°). A longer crank arm multiplies rod tilt on its pin: r·sin t gap, necked bar, bigger flare, re-check the crank range. A rod under a swaying knuckle sweeps the arm layer: put stops in the cheek layer (lug pin shanks on lips), and keep horn discs/webs behind the arm layer (cone + flange). Rods printed flat: eyes on one plane + narrow foot (square foot corners hit the proximal mid-flex). Stop heels get a 45° gusset. A manual version keeps the servo-version geometry: hand shafts on the servo output axes, levers behind the frame (gesture = the differential mix, no mixer parts); hold the pose with a printed friction brake (leaf in the frame section, shoe on a shaft drum; verify the drawn squeeze by lens volume and exempt that pair with the reason). Torque from µ 0.3 is a guess: **NEEDS PRINT TEST**.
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
- **Heat-set inserts:** M3 hole Ø4.0–4.2, blind, ≥ 1 mm deeper than the insert. Use inserts for anything unscrewed twice. For a screw that cuts its own thread (rarely undone, e.g. a PCB on bosses; user 2026-11-29), draw an M3 pilot Ø2.7 vertical (prints ~2.5-2.6; NEEDS PRINT TEST).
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
- **Bambu "floating cantilever" is not a floating region** (articulated_finger v3 base, 2026-11-28): `islands.py` finds nothing, the cause is a flat underside carried at one end only (a cheek on one post, a bridge whose far end has nothing under it). List the downward faces of the STL (normal z < -0.7) to find it; fix with 45 deg undersides from the support or a wall to the other side.
- **Tall slender features fail in print (articulated_finger v4b knuckle GRIP-0181 X1, 2026-11-29: failed twice).** A 3.5 × 6 handle 30 mm tall on a 4.5 wide boss, joined to the rest by a 3 × 7 tail. Before a print kit, list features with height / smallest width > ~5 and give them a wider base on the bed. Grow them into space nothing sweeps (proved by the clearances reading the same as before at every check pose), keep the contact faces (stops, bores), and keep the part number at the next X revision. **Also look for necks:** `islands.py` only finds floating regions; a disc joined by a 1 mm sliver passes it (the user saw it in the GUI). Section the STL along X and Y (plot the cut outlines) and check that every overhanging feature has a wide connection below it. A disc (knuckle round) on a 45° strip can touch it at one point only: measure the narrowest section from the notch corner beside the disc perpendicular to the slope (v3 base GRIP-0160 X1 0.3 mm, X2 1.1 mm: the slope can go no lower because the servo slides out under it). Check assembly paths (servo slide-out, horn on from +Y) before adding a post. **An underside that must clear a moving part only has to clear its outline** (v3 base GRIP-0160 X3, 2026-12-04): project the obstacle along its path (servo seen along Y: only a 1.5 mm tab reached z 45, the rest 44.4 or lower), run 45° just past its high point, then rise shallower (35°, 55° overhang, short span: no slicer warning); and add the same section in a free neighbouring layer (tongue layer outside the spur sweep) for depth. Neck 1.06 × 3 → 2.0 × 6.3. **Check the real sweep before keeping a conservative clearance cut**: the same X3 found the palm side under the round free (the proximal palm face exists only past its crease, x < −8.4 at full curl), so a fill to x −7.7 removed the neck completely; sweep the child's sections over its range and take the per-x envelope.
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
