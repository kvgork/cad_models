# Strandbeest v10 concept: TPU grip pads on the v9b jaws (GRIP-9042)

Concept + test kit, X1, CAD-checked, not printed yet. **NEEDS PRINT TEST** (every fit, the snap, the grip). User request (2026-12-27): "I want to update the next strandbeest version to have tpu pads for more grip, create a concept for that". The user's choices: pads attach with a **slide-in dovetail**; **keep the gap by recessing the pads**; output **concept + test coupons**; compare **ribs across, lattice (as GRIP-0251), flat + texture**.

The v9b jaw GRIP-0197 (7 wide, 8 high) gets a dovetail pocket where the pad sits, so the TPU grip face lands exactly where today's PETG face is: **clamp gap 10.0, open 17.25, the four-bar, links and pins unchanged.** The test kit is 2 recessed PETG jaws that go onto a built v9b in place of its GRIP-0197 jaws (same pin A hole and pin B slot), plus one pad pair of each surface in TPU 90A.

| Ribs GRIP-0343 | Lattice GRIP-0344 | Dimples GRIP-0345 |
|---|---|---|
| ![ribs](docs/build/option_ribs.png) | ![lattice](docs/build/option_lattice.png) | ![dimples](docs/build/option_dimples.png) |

## How the pad is held (my design choices, not user decisions)

- **The pad goes in from the top (+Z, the top-plate side), not from the jaw tip.** The pocket is a dovetail whose undercut is at the two **ends** (end flanks lean 30° outward into the jaw). It is open at the jaw's top face and closed at the bottom by a 0.9 ledge.
  - Pulling a plug out drags the pad along the jaw (±X). That load presses one end of the pad onto a PETG dovetail flank, in bearing, in both directions.
  - The dovetail also holds the pad against pulling straight off the face.
  - Only Z (up out of the pocket) is held by the snap: 2 bumps on the pad back (Ø1.8, 0.45 high, 45°) click into 2 dimples in the pocket floor.
  - An object clamped on the pad presses the bumps into the dimples, so the pad cannot lift while it grips.
- **Why not from the tip (the natural choice in the brief):** the pull along the jaw would then push on the snap. Two bumps hold about 3.2 N without clamping (TPU E 5.3 MPa, TDS; tools/materials.json marks this E unverified and likely too low for 90A (~20–30 MPa), so the real hold may be several times higher). The drag at the 30 N design force is (μ object-on-TPU − μ pad-on-PETG) × 30, about 12 N if the TPU grips well. The pad would walk out.
- **Swapping pads needs no disassembly:** the pad part of the jaw (x > 50) is beyond the top plate (which ends at x 45.7). Push the pad up from below with a fingertip and slide the next one in.
- **One pad part for both fingers:** the pad is symmetric about its middle in X and in Z. Any pad fits either jaw, either way up.
- **Jaws are a mirrored pair** (2 PNs, "1" / "2" debossed on the top face) because the pocket is on the inner face.
- **Fits:** FIT 0.1 per flank (square to the flank) and SEAT 0.1 behind the pad, as the finger v5g pads (`articulated_finger/tools/padsv5.py`). **NEEDS PRINT TEST.**
- **PETG face set back 0.6** from x 49.9 to the tip, so only TPU touches the object (PETG face gap 11.2 when the TPU closes at 10.0). The TPU must squeeze 0.6 before PETG touches.

## Pad surfaces compared

| | (a) Ribs GRIP-0343 | (b) Lattice GRIP-0344 | (c) Dimples GRIP-0345 |
|---|---|---|---|
| Grip face | 8 grooves 1.0 wide × 0.8 deep across the pull direction (pitch 2.0, ribs 1.0) | solid slab in CAD; **slicer**: gyroid 15 %, 2 walls, no bottom shell, 5 top layers (1.0 skin on the back), printed grip face down = open lattice on the face (as coupon GRIP-0251) | 23 cone pits Ø1.2 × 0.4 deep, hex pitch 2.1 |
| Contact area (face 19.8 × 6.9 = 136 mm²) | 81 mm² (60 %), rib edges across the pull | rim 2 walls ≈ 45 mm² + gyroid lines (my estimate, not measured) | 110 mm² (81 %) |
| How it grips (expected, **NEEDS PRINT TEST**) | rib edges catch on plug edges and ribs bend along the pull: best against slip along the jaw | softest: conforms to round or uneven parts; most squish (gap under load the least exact) | nearly flat, stiffest: gap stays closest to 10.0 under load; pits break up a film or dust |
| Texture depth | 0.8 | 1.3 lattice under a 1.0 skin | 0.4 (the thinnest texture) |
| TPU minimums (my set, below) | rib 1.0, groove 1.0, backing 1.5, end rib 2.38 | walls 1.68, skin 1.0, lattice 1.3 | pit Ø1.2, land 0.90, pit to edge 1.03, backing 1.9 |
| Volume (CAD) | 291.98 mm³ | 336.14 mm³ (CAD; printed mass is less) | 331.13 mm³ |

All 3 pads have the same outline, back, bumps and thickness (2.3), so all 3 fit the same pocket and the test compares surfaces only. That is my assumption for "(c) the thinnest": the pocket is common, so (c) has the thinnest texture (0.4), not a thinner pad. A thinner dimple pad would need its own, shallower pocket.

**TPU 90A minimums used:** cad-print-kit has no TPU table, so these are my set, from `fit_coupons/tools/gen_finray_pads.py` WALL_MIN 0.84 (2 lines at 0.42):
- wall or rib ≥ 0.84;
- gap or pit ≥ 0.9 (stays open, does not bridge);
- feature height ≥ 0.4 (2 layers);
- backing ≥ 1.0.

All three pass (`padsv10.tpu_minima`, checked in the verify log).

## Jaw wall and strength

- **Force:** the v9/v9b READMEs give no gripping force. From the four-bar, d(gap)/dθ = −4.20 mm/rad at the 11.7 RJ45 gap. A stalled STS3215 could push **about 455 N** (C001 7.4 V, assumed 19.5 kg·cm) or **about 700 N** (12 V, assumed 30 kg·cm). Neither the v9b PETG jaw nor this one survives that.
- **I assume a design clamp force of 30 N**, which needs a servo current/torque limit of about 126 N·mm (6.6 % of C001 stall). That limit must be set in the servo; it is **NOT CHECKED** on the arm.
- **Strength:** PETG XY bending 64 MPa, FOS 2. The jaw is a beam on pin A + pin B slot (`padsv10.stress_scan`).

| Load at | v9b jaw: force limit (weakest section) | v10 jaw: force limit (weakest section) |
|---|---|---|
| pad tip end (x 72.5) | 54.2 N (pin B slot, x 45.0) | **32.8 N** (pocket root, x 52.5): FOS 2.19 at 30 N |
| pad centre (x 62.5) | 85.1 N | 65.6 N |
| jaw tip (x 77, beyond the pad) | 46.6 N | 26.8 N: grip on the pad, not on the bare tip |

- Deflection at x 72.5: v9b 0.034 mm/N, v10 0.046 mm/N (1.4 mm at 30 N on the pad end).

**PETG walls left by the pocket** (all at least 3 perimeters except the 2-perimeter ledge):

| Wall | Thickness (mm) |
|---|---|
| floor to back face | 4.6 |
| dimple to back face | 4.0 |
| root flank to the pin-B counterbore | 1.91 |
| tip flank to the tip round | 4.39 (4.07 at the setback) |
| dimple rims to ledge / top | 2.45 |
| ledge | 0.9 |

**Pad load in the pocket:** the end-flank bearing area is 14.3 mm². A 27 N pull (0.9 × 30) gives 1.9 MPa on the TPU.

## Spec vs measured

| Item | Spec | Measured (`verify_v10_pads.py`, eval) |
|---|---|---|
| Padded clamp gap / open (TPU to TPU) | 10.0 / 17.25, = v9b | **10.000 … 17.252** over a full crank turn (121 angles), equal to the v9b jaw-face gap at every angle (0.00000 mm) |
| PETG face gap | TPU + 2 × 0.6 | 11.200 … 18.452 |
| Pull stroke while clamped | v9b 10.6 | 10.6 mm |
| Mechanism | unchanged | traces vs fourbar9 0.00009 mm; jaws keep orientation 0.0000° |
| Jaw vs GRIP-0197 | nothing added; only the pad zone and the label cut | inside GRIP-0197 (overlap = volume); outside the pad zone 0.0000 mm³ different; cut 406.914 mm³ vs analytic 406.915 |
| Jaw volume | | GRIP-0341 2955.43, GRIP-0342 2955.00 mm³ (v9b 3364.39) |
| Pads seated | no overlap, seat 0.1, inside the old jaw envelope | 0.0000 mm³ overlap, gap 0.100, fully inside GRIP-0197's envelope, all 3 designs in both jaws |
| Slide-out path | only the bumps touch, then free | bumps overlap the floor by at most 0.881 mm³ (the click), free above the jaw top |
| Clearance, jaw + pad vs everything over a full turn | ≥ 0.35 | 0.500 mm (coupler B to jaw, as v9b) |
| Pins / shafts at 12 angles | no overlap | 0 overlaps |
| Islands / slender features (print orientation) | none | none for all 5 parts |
| Jaw FOS at 30 N on the pad end | ≥ 2 | 2.19 |

## Checks (`python3 strandbeest_gripper/tools/verify_v10_pads.py`, 34/34 PASS, about 5 min)

The log is `cad/GRIP-9042_assy-strandbeest-tpu-pad-test.verify.log` (ends 34/34 PASS). It runs two SolidCraft scripts on the built `.sc`:
- **A, mechanism:** joints, the drive, traces vs `fourbar9.py`, the padded and PETG gaps, the pull stroke, and the sweeps of each jaw + pad over a full turn against all 25 parts they can reach (housing, servo, the other jaw + pad and the parked pads included). Pins are checked at 12 angles.
- **B, static:** the v9b jaw's STEP export against the new jaws (boolean overlaps in zone boxes); each pad design seated in both jaws as moved copies; the pad lifted in 14 steps along +Z against every body.

It then checks islands (audit's geometry check), walls, TPU minimums, strength and export volumes without SolidCraft. `padsv10.py` is the analytic model behind the numbers (`python3 strandbeest_gripper/tools/padsv10.py` prints them and asserts its own checks).

Assembly: everything of v9b is in the `.sc` as `bom_type: reference` (not printed again). The ribs pads sit in the jaws; the lattice and dimples pairs are parked beyond the jaw tips (x 91 … 140), rigid to the frame, so the print list counts them.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**8 prints from 5 STL files.** Quantities counted from the assembly `cad/GRIP-9042_assy-strandbeest-tpu-pad-test.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0341_jaw-four-bar-so101-pad-f1_X1.stl` | JAW, PARALLEL, AS GRIP-0197 (SAME HOLE + SLOT) WITH A DOVETAIL POCKET FOR A SLIDE-IN TPU PAD (IN FROM THE TOP), 0.6 FACE SETBACK, 2 SNAP DIMPLES, FINGER 1 (MIRROR OF GRIP-0342), STRANDBEEST V10 PAD TEST | PETG, FDM |
| 1 | `GRIP-0342_jaw-four-bar-so101-pad-f2_X1.stl` | JAW, PARALLEL, AS GRIP-0197 (SAME HOLE + SLOT) WITH A DOVETAIL POCKET FOR A SLIDE-IN TPU PAD (IN FROM THE TOP), 0.6 FACE SETBACK, 2 SNAP DIMPLES, FINGER 2 (MIRROR OF GRIP-0341), STRANDBEEST V10 PAD TEST | PETG, FDM |
| 2 | `GRIP-0343_pad-jaw-v10-ribs_X1.stl` | PAD, TPU, JAW GRIP, DOVETAIL SLAB 2.3 THICK, 8 GROOVES = RIBS ACROSS THE PULL DIRECTION, 2 SNAP BUMPS, STRANDBEEST V10 PAD TEST | TPU 90A, FDM |
| 2 | `GRIP-0344_pad-jaw-v10-lattice-gyroid_X1.stl` | PAD, TPU, JAW GRIP, DOVETAIL SLAB 2.3 THICK, SOLID IN CAD, SLICER GYROID 15 % PER-OBJECT SETTING (AS GRIP-0251), 2 SNAP BUMPS, STRANDBEEST V10 PAD TEST | TPU 90A, FDM |
| 2 | `GRIP-0345_pad-jaw-v10-dimples_X1.stl` | PAD, TPU, JAW GRIP, DOVETAIL SLAB 2.3 THICK, FLAT FACE WITH D1.2 DIMPLE TEXTURE, 2 SNAP BUMPS, STRANDBEEST V10 PAD TEST | TPU 90A, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners. The recessed jaws go onto v9b's couplers with v9b's own 4 press pins P (GRIP-0122) and the pads slide in and snap, no hardware. To swap the jaws on the built v9b you take its module off the hub (2 x M3x14 + nuts of the frame tab, reused) and its top plate off (7 snap barbs): see the build plan; reprint any snap pin that breaks from the v9b exports.

<!-- fasteners:end -->

## Print plates

`exports/plates/` (X2D 0.4, Textured PEI), rigid and TPU on separate plates:

| Plate | Parts | Bambu Studio estimate | Slicer warnings |
|---|---|---|---|
| `GRIP-9042_assy-strandbeest-tpu-pad-test_plate1-petg_X1.3mf` | 2 jaws, PETG, back face down (pocket up) | ~5 g, ~13 min | none |
| `GRIP-9042_assy-strandbeest-tpu-pad-test_plate2-tpu-90a_X1.3mf` | 6 pads, TPU 90A, grip face down | ~2.3 g, ~14 min | none |

- **Per-object settings on the TPU plate** (`post_plates.sh` → `tools/plate_settings_v10.py`, keys checked in the project):
  - lattice pads: gyroid 15 %, 2 walls, no bottom shell, 5 top layers;
  - ribs and dimple pads: 100 % (solid as modelled).
- **Print the project file, not the STL**, or the lattice pad comes out solid-skinned.
- Slicer output: `docs/plates_slice.log`.
- **Orientation** (`print_orient.json`):
  - jaws on their back face (the pocket's 30° end flanks overhang 30° from vertical; pin hole and slot horizontal, as v9b already prints GRIP-0197 on its side);
  - pads grip face down (ribs, pits and the open lattice form on the bed).

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9042_assy-strandbeest-tpu-pad-test_sort-sheet_A4.pdf](docs/GRIP-9042_assy-strandbeest-tpu-pad-test_sort-sheet_A4.pdf).

[![Sorting sheet page 1](docs/GRIP-9042_assy-strandbeest-tpu-pad-test_sort-sheet_A4_p1.png)](docs/GRIP-9042_assy-strandbeest-tpu-pad-test_sort-sheet_A4.pdf)

This plan starts from a **built v9b** ([v9b README](../../v9b_so101-housing/README.md)). The v9b P pins (GRIP-0122) sit under the top plate, so the module comes off the hub and the top plate off before the jaws can be swapped. After that, pads swap with step 4 alone.

In every picture the parts of that step have their own colour and are named in the legend; parts already in place are grey. Arrows show which way each part goes. Directions (axis inset): **+Z** = toward the top plate; **+X** = toward the jaw tips.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this to the new jaws and the pads before step 1, so the built v9b is apart for as short a time as possible and a pad that does not slide or click shows up first. **NEEDS PRINT TEST** (every fit).
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, strings, bed-edge lips; Needle file (flat): a first-layer lip on the jaw's dovetail flanks or the pad's end flanks; 2.5 mm hex key and 5.5 mm nut driver or pliers: the 2 M3x14 tab screws and nuts of the v9b module (reused); Small flat screwdriver: squeezing the 7 top-plate snap barbs and levering the P press pins out; Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0341 jaw-four-bar-so101-pad-f1 ×1
- [ ] **Clean up:** brim off; deburr the back face (bed side) edges and the bed-side ends of the pin A hole and pin B slot. Tool: flush cutter, deburring knife. Check: the jaw lies flat on its sort-sheet outline; no lip inside the hole or slot.
- [ ] **Deburr:** the pocket's two 30 deg end flanks and the ledge: strings and blobs off (they print as overhangs). Tool: deburring knife, flat needle file. Check: the pocket floor is clean and the 2 dimples are open.
- [ ] **Test-fit:** a v9b P pin GRIP-0122 into the pin A hole and the pin B slot (a spare, or one of the built v9b's after step 1). Tool: fingers. Check: the shank enters the hole and slides the length of the slot as in the v9b jaw GRIP-0197.
#### GRIP-0342 jaw-four-bar-so101-pad-f2 ×1
- [ ] **Clean up:** as GRIP-0341 (the mirror part, "2" on top). Tool: flush cutter, deburring knife. Check: lies flat on its outline; hole and slot clean.
- [ ] **Deburr:** the pocket flanks and the ledge, as GRIP-0341. Tool: deburring knife, flat needle file. Check: the pocket floor is clean and the 2 dimples are open.
#### GRIP-0343 pad-jaw-v10-ribs ×2
- [ ] **Clean up:** peel the pad off the bed (grip face down); trim strings between the ribs. Tool: flush cutter. Check: 8 grooves open along their full height.
- [ ] **Test-fit:** slide a pad down into each jaw pocket from the top (either way up), then push it out again from below with a fingertip on the ledge side. Tool: fingers. Check: it slides in by hand, clicks once at the bottom (2 bumps in the floor dimples), sits on the ledge with its face level with or proud of the PETG by up to 0.6, and does not drop out with the jaw upside down.
#### GRIP-0344 pad-jaw-v10-lattice-gyroid ×2
- [ ] **Check:** grip face (bed side): the gyroid lattice is open, no bottom skin; the back is a closed skin. Tool: eyes. Check: lattice cells visible over the whole face; if it printed with a skin, the per-object setting was lost: use the project file, not the STL.
- [ ] **Test-fit:** slide and click test as GRIP-0343. Tool: fingers. Check: as GRIP-0343.
#### GRIP-0345 pad-jaw-v10-dimples ×2
- [ ] **Check:** grip face (bed side): 23 pits open. Tool: eyes. Check: every pit is a dent, none closed by stringing.
- [ ] **Test-fit:** slide and click test as GRIP-0343. Tool: fingers. Check: as GRIP-0343.
#### Reused from the built v9b (nothing bought)
- [ ] **Lay out:** the 4 P press pins GRIP-0122 and the 2 M3x14 tab screws + nuts come out of the v9b in step 1 and 2 and go back in; print a spare set of P pins from the v9b exports in case one breaks when pressed out. Check: 4 P pins (+ spares), 2 screws, 2 nuts on the sheet after step 2.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9042_assy-strandbeest-tpu-pad-test_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
| Step | Picture |
|---|---|
| 0. **Preparation (mise en place).** Before step 1 do the step-0 checklist above: clean up all 5 printed part types (brims, supports, deburr); test-fit GRIP-0341, GRIP-0343, GRIP-0344, GRIP-0345; then lay every part out (on the sorting sheet where there is one). | ![0](docs/build/step0_prep.png) |
<!-- prep:end -->

| Step | Picture |
|---|---|
| 1. Take the v9b **module off the hub** (2 × M3×14 + nuts of the frame tab; keep them) and lay it on the bench. Squeeze the 7 snap barbs and **lift the top plate off**. | ![1](docs/build/step1_module-off.png) |
| 2. Press the 4 **P pins** (GRIP-0122) up out of the jaws and couplers, and take the v9b jaws GRIP-0197 off. Put the **recessed jaws** on: "1" (GRIP-0341) on the finger-1 couplers (A1, B1), "2" (GRIP-0342) on A2, B2, pockets facing each other. Press the same P pins back down (the B pins go through the slots). | ![2](docs/build/step2_jaws.png) |
| 3. **Top plate** back down over the 7 barbs, then the **module back onto the hub**: turn the horn until the 2 hub pegs drop into crank A1, then the tab, 2 × M3×14 + nuts (as v9b steps 10 and 11). Turn the crank by hand once: the jaws must open and close as before. | ![3](docs/build/step3_plate-module.png) |
| 4. **Pads:** slide a pad down into each pocket from the top, grip face out, until both bumps click (it then rests on the ledge). To swap, push the pad up from below. Test one surface at a time, the same pair in both jaws. | ![4](docs/build/step4_pads.png) |
| 5. **Other surfaces:** after testing the ribs pair, push both ribs pads up out of the pockets and slide in the lattice pair (GRIP-0344), then the dimples pair (GRIP-0345), as in step 4. The picture shows them where they are parked in the CAD assembly, beside the jaw tips. | ![5](docs/build/step5_other-pads.png) |

Done:

![done](docs/build/done_iso.png)

## Suggested grip test (**NEEDS PRINT TEST**)

For each pad pair and for the bare v9b PETG jaws:
1. Clamp an RJ45 plug (and, as a second object, a smooth Ø10 PETG rod) at the same servo torque limit, about 126 N·mm at the crank (≈ 30 N clamp). **Warning:** the padded jaw holds only 32.8 N at FOS 2 (v9b 54.2 N) and the servo can push 455–700 N at stall: set the LeRobot current limit before gripping, and grip on the pad, not the bare tip.
2. Pull it out along the jaw with a luggage scale or force gauge.
3. Note the peak force, whether the pad moved in its pocket, and whether the lattice or ribs tore.

## Audit warnings kept (`tools/audit.py --geometry`, 0 FAIL)

- **thin, jaws** (0.60 / 0.36 at x ≈ 30, top face): the walls between the strokes of the debossed "1" / "2" label, not structure.
- **overhang, jaws** (~112 mm², up to 90°): the tops of the pin A hole and pin B slot, which print horizontal as in v9b's GRIP-0197, and the label strokes. The pocket's end flanks lean 30° from vertical.
- **thin, ribs pad** (0.80): the rib height, which is intended; the TPU feature minimum is 0.4.
- **overhang, ribs pad** (55.2 mm² = 8 × 1.0 × 6.9): the groove bottoms. They bridge 1.0 mm because the pad prints grip face down, and the slicer gives no warning.
- **overhang, dimples pad** (2.9 mm²): the flat tips of the 23 pits.

## Not checked

- **Every fit and the snap are NEEDS PRINT TEST:**
  - TPU pad in the PETG pocket at FIT / SEAT 0.1;
  - the click and push-out force (≈ 3.2 N calculated, TPU E from the TDS);
  - whether the 30° dovetail flanks print clean as overhangs.
- Friction of each surface, and the grip gain vs bare PETG: not measured. The comparison table's "how it grips" row is expectation.
- **Servo torque limit** for the 30 N design force: assumed, not set or measured. The jaw force limit is 32.8 N on the pad end and 26.8 N on the bare tip at FOS 2.
- TPU creep under a constant clamp, and pad wear.
- The lattice pad's printed result (open face, 1.3 deep lattice under a 1.0 skin): the per-object keys are in the project and sliced, but not printed.
- Taking the P press pins out of a built v9b without breaking them (print spares from the v9b exports).
- The jaw strength model is a beam (no stress concentration at the pocket corners), so a printed jaw could fail at a lower force.
- Printing the 30° flanks without supports: checked by the island check and the slicer only (no warnings), not printed.
