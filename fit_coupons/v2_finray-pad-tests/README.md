# fit_coupons v2 pad tests (GRIP-9030): 25 TPU pad inserts for the C8 pad slot

User requests (2026-12-13):

- *"Create a tpu pad structre test plate with different finray configurations that can slide in the small test slot
  then therefore be tested"*;
- *"The pads you designed on the fingers have different structure, also add those structure to the test plate. Also
  try more rounded structures"*.

User request (2026-12-14), about the 12 mm slim finger (`articulated_finger/concepts/v5_pads_slim`): *"Are these taller
pads also on the test plate? If not place them as well. The pads are all very box like, what about more rounded pads,
like pillows?"* Six inserts were added for it (GRIP-0262 … 0267, IDs 19 … 24).

Twenty-five TPU inserts in four groups:

- **FR1 … FR9**: a fin-ray matrix, one variable at a time (FR9 = the slim middle depth 7.5).
- **P2a … P2e, P4a/P4b**: the v5 finger pad designs (`articulated_finger/concepts/v5_pads`), mapped onto the test section.
- **R1 … R4**: rounded structures.
- **S2b 6.5 / 7.5, PW1 … PW3**: the slim finger's deeper pads: its lattice sheet at both slim depths and the three
  pillow pads.

Each insert has exactly the **C8 interface** of [v1](../v1_metal-hardware/README.md): the 17.8 × 20.5 footprint, the
dovetail tongue (0.1 play per face) and the snap bump. So every insert slides into the same **GRIP-0234 C8 pad-slot
block**, which is reused unchanged (same STL as v1). Two slot blocks are printed, so you can compare two inserts side by
side.

**Every fit, force, snap and stiffness on this page is NEEDS PRINT TEST.** Nothing here has been printed yet.

![FR1 and FR2 in their slot blocks, the other 17 parked in front](docs/finray-pad-tests_iso.png)

## ID marks

Each insert carries its ID number as a **tally on the −Y end face** (the face without the bump):

- a raised **bar** (2.6 long along Z, 1.3 on P2d / P2e) counts **5**;
- a raised **dot** counts **1**;
- example: ID 13 = 2 bars + 3 dots.

Text would not work at this size: 4 mm text on a 4.5 mm TPU face, debossed into a 1.0 mm end wall. The two P4 halves
share ID 10 (they are one design). The sorting sheet also shows each section 1:1.

The first eight IDs were rows of 1 … 8 dots. FR5 … FR8 now use a bar instead of five dots. They were never printed, so
they stay at X1.

## Test matrix

### Fin-ray matrix (FR)

Baseline FR1 = the **P1 fin-ray** of the v5 pad concepts at the proximal depth 4.5 (`articulated_finger/tools/padsv5.py`
`FR`):

- flank 1.0, rib 0.9;
- lean 15°;
- cell fillet 0.5, end wall 1.0.

Its 3 ribs are what `padsv5.finray` lays over the 18.5 mm between the end walls. **Each other FR insert changes one
value only.** "Walls" means the grip flank, back flank and ribs together; the end walls stay 1.0.

| ID | Tally | PN | Changed vs FR1 | Depth | Ribs | Lean | Flank / rib | Rib pitch | Narrowest cell | TPU (g) | Section |
|---|---|---|---|---|---|---|---|---|---|---|---|
| FR1 (1) | • | GRIP-0243 | — (baseline P1) | **4.5** | **3** | **15°** | **1.0 / 0.9** | 4.62 | 3.69 | 1.38 | ![FR1](docs/sections/FR1.png) |
| FR2 (2) | •• | GRIP-0244 | depth | **6.5** | 3 | 15° | 1.0 / 0.9 | 4.62 | 3.56 | 1.59 | ![FR2](docs/sections/FR2.png) |
| FR3 (3) | ••• | GRIP-0245 | depth (preview of the 12 mm slim finger) | **8.5** | 3 | 15° | 1.0 / 0.9 | 4.62 | 3.29 | 1.80 | ![FR3](docs/sections/FR3.png) |
| FR4 (4) | •••• | GRIP-0246 | rib count | 4.5 | **5** | 15° | 1.0 / 0.9 | 3.08 | 2.15 | 1.49 | ![FR4](docs/sections/FR4.png) |
| FR5 (5) | ▮ | GRIP-0247 | rib angle: square to the faces | 4.5 | 3 | **0°** | 1.0 / 0.9 | 4.62 | 3.72 | 1.38 | ![FR5](docs/sections/FR5.png) |
| FR6 (6) | ▮• | GRIP-0248 | rib angle: more lean | 4.5 | 3 | **30°** | 1.0 / 0.9 | 4.62 | 3.38 | 1.41 | ![FR6](docs/sections/FR6.png) |
| FR7 (7) | ▮•• | GRIP-0249 | walls thin | 4.5 | 3 | 15° | **0.85 / 0.85** | 4.62 | 3.75 | 1.27 | ![FR7](docs/sections/FR7.png) |
| FR8 (8) | ▮••• | GRIP-0250 | walls thick | 4.5 | 3 | 15° | **1.2 / 1.2** | 4.62 | 3.38 | 1.56 | ![FR8](docs/sections/FR8.png) |
| FR9 (19) | ▮▮▮•••• | GRIP-0262 | depth (slim finger middle, concept S1) | **7.5** | 3 | 15° | 1.0 / 0.9 | 4.62 | 3.42 | 1.70 | ![FR9](docs/sections/FR9.png) |

- **Depth** = grip face to back face (the face on the palm), without the 1.8 mm tongue.
- **Lean:** from the grip face toward the back face, each rib leans toward **+Y** (the bump end, the finger-tip side in
  the v5 proximal), as in padsv5. The ribs are spaced evenly between the end walls, measured at mid-depth.
- **The thin wall is 0.85, not 0.8:** 0.8 is under two 0.42 extrusion lines, and the brief asked for walls ≥ 0.84 in TPU.
- **TPU grams** = CAD volume × 1.21 g/cm³ (generic TPU density, my estimate).

### v5 finger pad designs (P2a … P2e, P4)

These are built by **padsv5's own design functions** (`DESIGN_FNS`, the same code as the finger pads) on the proximal at
depth 4.5. Only the envelope is swapped, inside the generator's own process (`padsv5.py` is not edited):

- the proximal envelope becomes a rectangle 20.5 wide (the C8 section);
- it has one slot with its bump 7.5 from the slot centre (C8);
- the result is moved rigidly into the coupon frame.

padsv5's own `tongue_poly` on this rectangle gives exactly the frozen C8 tongue; the verifier checks that.

| ID | Tally | PN | Design (v5 concept) | What it is here | TPU (g, CAD) | Section |
|---|---|---|---|---|---|---|
| P2a (9) | ▮•••• | GRIP-0251 | P2a lattice A (slicer gyroid) | Solid 4.5 block in CAD. **The lattice is the slicer's infill:** the TPU plate carries per-object settings for this part (gyroid 15 %, 2 walls, no bottom shell, 1.0 back skin). Printed **grip face down**, so the open gyroid is the grip face. | 2.21 solid; printed less | ![P2a](docs/sections/P2a.png) |
| P4a (10) | ▮▮ | GRIP-0252 | P4 fin-ray split, +X half | The P1 fin-ray section, 8.8 long (X 0.1 … 8.9), **with the snap bump**. | 0.69 | ![P4a](docs/sections/P4a.png) |
| P4b (10) | ▮▮ | GRIP-0253 | P4 fin-ray split, −X half | The same section, 8.8 long (X −8.9 … −0.1), **no bump**. | 0.68 | ![P4b](docs/sections/P4b.png) |
| P2b (11) | ▮▮• | GRIP-0254 | P2b lattice B (sheet) | Sinusoidal sheet core between a 1.0 back skin and a 0.9 front skin; sheet 0.9, period 6.0 (thin set). | 1.61 | ![P2b](docs/sections/P2b.png) |
| P2c (12) | ▮▮•• | GRIP-0255 | P2c chevron | 3.8 solid base with chevron ridges 0.9 wide × 0.7 high, pitch 2.7, V 100°. | 2.00 | ![P2c](docs/sections/P2c.png) |
| P2d (13) | ▮▮••• | GRIP-0256 | P2d soft pillars | 2.5 base with 44 cone pillars Ø1.2 → 0.9 × 2.0, hex pitch 3.0. | 1.42 | ![P2d](docs/sections/P2d.png) |
| P2e (14) | ▮▮•••• | GRIP-0257 | P2e shallow domes | 2.5 base with 6 hollow domes Ø5.5 × 2.0, wall 0.9, pitch 7. The domes are **closed air pockets** (no vents), as in the v5 concept. | 1.48 | ![P2e](docs/sections/P2e.png) |

How the designs were adapted to the test section:

- **All of them:** the plain 20.5 rectangle replaces the sloped proximal envelope, and one slot replaces two. The
  feature layout (ridge count, pillar and dome grid) is what padsv5 computes for that rectangle, so it differs a
  little from the finger insert.
- **P4:** the C8 block has **one dimple**, at +X. So only the +X half (P4a) has the bump, and P4b is held in the slot by
  the dovetail and by P4a behind it. Test them together: slide **P4b in first**, then P4a, until P4a clicks.
- **P2a:** padsv5 prints lattice A back face down, with the contact face open on top and the tongue on support. Here it
  is flipped, grip face down, so the tongue needs no support. The open face is then the first layer on the bed (no bottom
  shell).
- **P2d / P2e** print on the end face like the others (see Print), not pillars or domes up.

### Rounded structures (R)

My choice of four ideas, one per insert. Each keeps depth 4.5, flank and end wall 1.0, and walls ≥ 0.85.

| ID | Tally | PN | Idea | Section | Min wall (measured) | TPU (g) | Section |
|---|---|---|---|---|---|---|---|
| R1 (15) | ▮▮▮ | GRIP-0258 | round tubes | 5 circles Ø2.5 at mid-depth, pitch 3.7 | 1.000 flank, 1.200 between | 1.68 | ![R1](docs/sections/R1.png) |
| R2 (16) | ▮▮▮• | GRIP-0259 | oval cells leaning 25° | 4 ellipses 4.0 × 2.0, tilted 25° toward +Y, pitch 4.62 | 1.011 / 1.200 | 1.67 | ![R2](docs/sections/R2.png) |
| R3 (17) | ▮▮▮•• | GRIP-0260 | arched fin-ray ribs | FR1 (3 ribs, lean 15°, 0.9), each rib bowed 0.6 toward +Y at mid-depth (parabola); cell corners R0.5 | 1.000 / 0.899 | 1.39 | ![R3](docs/sections/R3.png) |
| R4 (18) | ▮▮▮••• | GRIP-0261 | wavy ribs | 3 ribs 0.9, no lean, one sine wave through the depth (amplitude 0.45); cell corners R0.5 | 1.000 / 0.899 | 1.40 | ![R4](docs/sections/R4.png) |

- R1 and R2 are round tube cells: compare them with FR1 for "rounded vs fin-ray" at about the same mass.
- R3 and R4 keep the fin-ray layout but bend the ribs. A pre-bent rib should buckle sideways sooner and more evenly
  than a straight one (my expectation, not checked).
- R3 and R4 cell-to-cell walls measure 0.899: the rib is 0.9, minus the polyline step of the curve.
- A crowned (convex) grip face was left out of R1 … R4. The pillow pads below (PW1 … PW3) add it.

### Slim-finger pads (S2b 6.5 / 7.5, PW1 … PW3)

These are the deeper pads of the 12 mm slim finger concept
([`articulated_finger/concepts/v5_pads_slim`](../../articulated_finger/concepts/v5_pads_slim/README.md)), at its depths:
proximal and distal 6.5, middle 7.5. FR2 (6.5) and FR3 (8.5) were already on the plate. FR9 above adds the middle's 7.5.
They are built like the P2 designs: the slim finger's own section code, on the C8 rectangle, with one slot.

| ID | Tally | PN | Slim design | What it is here | Depth | TPU (g, CAD) | Section |
|---|---|---|---|---|---|---|---|
| S2b65 (20) | ▮▮▮▮ | GRIP-0263 | S2b lattice B | Sinusoidal sheet core, sheet 0.9, **period 7** (the slim set's; P2b uses 6), amplitude 2.0, 7 cells | 6.5 | 1.82 | ![S2b65](docs/sections/S2b65.png) |
| S2b75 (21) | ▮▮▮▮• | GRIP-0264 | S2b lattice B | The same at 7.5, amplitude 2.5 | 7.5 | 1.95 | ![S2b75](docs/sections/S2b75.png) |
| PW1 (22) | ▮▮▮▮•• | GRIP-0265 | S5 pillow fin-ray | Grip face **crowned 1.0** (full depth in the middle, 1.0 lower at the ends, parabola), corners R 2; FR1's ribs (3, lean 15°) end on a front flank that follows the crown | 6.5 | 1.53 | ![PW1](docs/sections/PW1.png) |
| PW2 (23) | ▮▮▮▮••• | GRIP-0266 | S6 hollow pillow | Crown 1.0, corners R 2; **one air chamber** (14 mm long), walls 1.0, plus a small snap cell under the bump behind a 0.9 web | 6.5 | 1.34 | ![PW2](docs/sections/PW2.png) |
| PW3 (24) | ▮▮▮▮•••• | GRIP-0267 | S7 pillow fin-ray, crown 2 | As PW1 with **crown 2.0**, at the middle's 7.5 | 7.5 | 1.60 | ![PW3](docs/sections/PW3.png) |

- **Why pillows** (user: *"That will also allow for some more room to curl"*): on the slim finger the crown and the
  round ends move the first pad-to-pad contact from PIP 94.5° (box pads) to 96.25° (crown 1) or 97.25° (crown 2). At
  the finger's PIP stop (92.8°) the proximal-to-distal pad gap grows from 0.83 to 2.11 / 2.77 mm. Numbers and method:
  the slim concept README.
- **Crown on the coupon vs on the finger** (my choice): the C8 section is 20.5 long, like the proximal pad. PW1 and PW2
  carry the proximal pad's crown 1.0. PW3 carries crown 2.0, which the slim finger uses only on the short middle
  (5.5 mm grip face) and the distal wrap. On 20.5 mm the crown is gentler than on the middle (face radius ~26 vs
  ~1.9). So PW3 tests a crown-2 face, not the middle pad's exact shape.
- **The crown prints without support:** the inserts stand on their −X end face, so every layer is the whole section,
  crown and round corners included. There is no overhang (islands check in the verify log).
- **ID marks on the pillows:** the round corner toward the grip face shortens the flat −Y end face (PW1 / PW2 from
  z 2.67, PW3 from z 3.40). The tally sits on the flat part (verify log).
- **Press test on a pillow:** press the middle of the grip face (its highest point) and also 5 mm from each end. A
  pillow touches first in the middle; that is the point of it.

All 25 sections at the same scale. Red is the exported STL cut, drawn over the generator's polygons. For P2d and P2e
the cut goes through a pillar or dome row, so the features show:

![Sections](docs/finray-pad-tests_sections.png)

## How to test

Hold the slot block in your hand with the insert's grip face pointing away from you. Do every test on all inserts with
the same block, then repeat the best two side by side in the two blocks. P4a + P4b always go in together.

1. **Slide in.** Go in at the block's `IN` end (+X), tongue up into the dovetail. The bump end of the insert goes in last
   (the bump sits on the back face 2.1 mm from that end). Push along −X until the bump clicks into the dimple; the
   insert is then flush with both block ends (0.1 inside).
2. **Hold.** Shake the block hard, grip face down. Pull on the insert along the slot with two fingers.
3. **Press with a fingertip** in the middle of the grip face, then near one end. Rank the inserts from soft to stiff.
   For a number:
   - put the block on a kitchen scale, insert up;
   - press a pen's flat end into the middle of the grip face until it has moved about 1 mm (check with calipers, or by
     eye against a ruler);
   - read the scale (grams).
4. **Wrap around a pen** (the fin-ray effect).
   - Colour a Ø8–10 pen or rod with a whiteboard marker.
   - Press it across the grip face (pen along X) with a steady force, about the same each time, for example 300 g on
     the scale.
   - Measure the width of the ink mark on the grip face.
   - While you press, look along X at the open cells: do the ribs tilt and does the grip face curl around the pen, or
     does it only dent locally? For P2c … P2e and P2a, look at how much of the face touches.
5. **Friction.** Put the block insert-down on a book cover, press with ~300 g and tilt the book until the block slides.
   Note the angle; the higher the angle, the better the grip.
6. **Compare side by side.** Put the two candidates in the two blocks and press both onto the same object, such as a
   pen, a ball or a box edge.
7. **Push out.** Push on the insert's −X end face toward +X until the bump leaves the dimple and the insert slides out.
   Note whether a thumb is enough or you need a tool.
8. **Durability.** Do 20 hard presses and 5 slide in / out cycles. Look for:
   - torn ribs, pillars or domes;
   - layer splits (the layers run square to the slot);
   - a loose tongue;
   - domes that stay dented (P2e).

## Recording the results

Write this down for each ID:

| ID | Slides in (1 = jams … 5 = smooth) | Click (y/n) | Holds when shaken (y/n) | Push-out (thumb / tool) | Stiffness rank (1 = softest) | Scale g at ~1 mm | Ink width on the pen (mm) | Wraps / dents | Slide angle (°) | Damage after 20 presses |
|---|---|---|---|---|---|---|---|---|---|---|
| FR1 | | | | | | | | | | |
| … | | | | | | | | | | |

Where the results go:

- **Depth** (FR1 / FR2 / FR9 / FR3: 4.5 / 6.5 / 7.5 / 8.5) goes to the pad depth of the slim-finger concept
  (`articulated_finger/concepts/v5_pads_slim`) and to the v5 pad sets.
- **Pillow vs box** (PW1 vs FR2, PW3 vs FR9, PW2 vs both): does the crowned face still grip a flat object well, and
  does the hollow pillow (PW2) conform more? That decides whether the slim finger gets pillow pads (S5 … S7).
- **Ribs, lean and walls** go to `padsv5.py` `FR` (flank, rib, pitch, lean).
- **The P2 / P4 / R results** go to the design choice for the finger pads (the v5_pads ranking).
- **Slide and snap feel** go to the C8 / padsv5 `FIT`, `BUMP` and `DIMPLE`.

The snap feel also depends on what is under the bump. The bump sits on the back skin, over the last cell in most
inserts (verify log summary). It sits over solid material in P2a, P2c, P2d, P2e and R2. So the snap stiffness differs
per insert as well as the grip.

## Print

- **Plates** (Bambu Studio projects, X2D 0.4, Textured PEI, made by `tools/plates.py`):
  - [`exports/plates/GRIP-9030_assy-finray-pad-tests_plate2-tpu-90a_X1.3mf`](exports/plates/GRIP-9030_assy-finray-pad-tests_plate2-tpu-90a_X1.3mf):
    - all 25 inserts in **TPU 90A** (preset `Bambu TPU 90A @BBL X2D 0.4 nozzle`, 0.20 mm Standard), one plate;
    - per-object settings from [`../tools/plate_settings_finray.py`](../tools/plate_settings_finray.py), run after
      `tools/plates.py`: P2a gets the lattice A settings, the other 24 get **100 % infill**;
    - Bambu estimate **~37.4 g, ~330 min**; slicer warnings: none.
  - [`exports/plates/GRIP-9030_assy-finray-pad-tests_plate1-petg_X1.3mf`](exports/plates/GRIP-9030_assy-finray-pad-tests_plate1-petg_X1.3mf):
    2 × GRIP-0234 slot block in **PETG HF**. Bambu estimate **~3 g, ~8 min**. Slicer warnings: none.
  - **After any `tools/build.sh` / `tools/plates.py` run, re-run `plate_settings_finray.py`.** plates.py rewrites the TPU
    plate without the per-object settings.
- **Infill: my assumption.** The plate default is 15 % grid infill, which would hollow the tongue and the solid bases
  (P2c 3.8, P2d / P2e 2.5, the solid parts of R1 / R2). The CAD models them as solid TPU, so every insert except P2a is
  set to 100 %. With the plate default the TPU plate is ~36.6 g.
- **TPU grade: 90A is my assumption.**
  - The v5 pad concepts README says "print P1 fin-ray … in 90A", so I used 90A.
  - The v1 C8 flat insert (GRIP-0235) is listed as TPU 95A.
  - If you only have 95A, change the filament in Bambu Studio. The inserts will then be stiffer, and the slide fit may
    differ a little from 90A.
- **Orientation** ([`print_orient.json`](print_orient.json)):
  - **24 inserts stand on their −X end face**, 17.8 tall (P4a / P4b 8.8). Each layer is the section, so the ribs, cells,
    sheets and flanks print as upright walls with no bridges. The grip load (pressing the grip face, along Z) and the
    bending both lie in the layer plane.
  - **P2d pillars and P2e domes on the end face.** I compared the orientations on the STLs:

    | Insert | Grip face down: overhang > 75° | End face: overhang > 75° | End face: overhang > 45° |
    |---|---|---|---|
    | P2d | ~316 mm² (the base hangs over the pillars) | 23 mm² (pillar undersides) | 74 mm² |
    | P2e | ~289 mm² | 0 | 30 mm² (dome rims) |

    On the end face the pillars are short horizontal 2 mm cantilevers. Their first layers may droop: NEEDS PRINT TEST.
  - **P2a prints grip face down** (see the P2a adaptation above). Its grip load runs across the layers, which is
    compression. **Its first layer is the open gyroid on the PEI with no bottom shell: adhesion NEEDS PRINT TEST.** If it
    lifts, set `bottom_shell_layers` 1 on that object in Bambu Studio. That closes the grip face with 0.2 of skin.
  - **Exception for all:** sliding the insert in or out pulls the tongue along X, across the layers (P2a: along them).
    That is a small load, and TPU bonds its layers well; check for layer splits in test 8.
  - The plate tool gives these tall parts brim room. Keep the slicer's brim on for TPU.
  - The slot blocks print palm face (slot mouth) down, as in v1.
- [Sorting sheet](docs/GRIP-9030_assy-finray-pad-tests_sort-sheet_A4.pdf) (1:1 outlines, print at 100 %). The outlines
  are the sections, seen as printed, so you can also tell the inserts apart by laying them on the sheet:

  [![Sorting sheet](docs/GRIP-9030_assy-finray-pad-tests_sort-sheet_A4_p1.png)](docs/GRIP-9030_assy-finray-pad-tests_sort-sheet_A4.pdf)

## Print list and fasteners

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**27 prints from 26 STL files.** Quantities counted from the assembly `cad/GRIP-9030_assy-finray-pad-tests.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 2 | `GRIP-0234_fit-coupon-pad-slot_X1.stl` | COUPON, FIT, PAD SLOT, V5 PROXIMAL DOVETAIL + DIMPLE (C8) | PETG, FDM |
| 1 | `GRIP-0243_finray-pad-fr1-baseline_X1.stl` | PAD, TPU, FIN RAY TEST, FR1 BASELINE (P1): DEPTH 4.5, 3 RIBS, LEAN 15, FLANK 1.0, RIB 0.9, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0244_finray-pad-fr2-depth65_X1.stl` | PAD, TPU, FIN RAY TEST, FR2: AS FR1 WITH DEPTH 6.5, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0245_finray-pad-fr3-depth85_X1.stl` | PAD, TPU, FIN RAY TEST, FR3: AS FR1 WITH DEPTH 8.5 (12 MM SLIM FINGER PREVIEW), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0246_finray-pad-fr4-ribs5_X1.stl` | PAD, TPU, FIN RAY TEST, FR4: AS FR1 WITH 5 RIBS, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0247_finray-pad-fr5-lean0_X1.stl` | PAD, TPU, FIN RAY TEST, FR5: AS FR1 WITH RIBS SQUARE TO THE FACES (LEAN 0), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0248_finray-pad-fr6-lean30_X1.stl` | PAD, TPU, FIN RAY TEST, FR6: AS FR1 WITH LEAN 30, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0249_finray-pad-fr7-wall085_X1.stl` | PAD, TPU, FIN RAY TEST, FR7: AS FR1 WITH FLANKS AND RIBS 0.85, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0250_finray-pad-fr8-wall12_X1.stl` | PAD, TPU, FIN RAY TEST, FR8: AS FR1 WITH FLANKS AND RIBS 1.2, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0251_pad-test-p2a-lattice-gyroid_X1.stl` | PAD, TPU, PAD TEST 9 (P2A): LATTICE A, SOLID 4.5 BLOCK, SLICER GYROID 15 % PER-OBJECT SETTING, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0252_pad-test-p4a-split-bump_X1.stl` | PAD, TPU, PAD TEST 10 (P4A): FIN RAY P1 SPLIT, +X HALF 8.8 LONG, C8 TONGUE + SNAP BUMP, 8.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0253_pad-test-p4b-split-plain_X1.stl` | PAD, TPU, PAD TEST 10 (P4B): FIN RAY P1 SPLIT, -X HALF 8.8 LONG, NO BUMP (C8 HAS ONE DIMPLE), C8 TONGUE, 8.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0254_pad-test-p2b-lattice-sheet_X1.stl` | PAD, TPU, PAD TEST 11 (P2B): LATTICE B, SINUSOIDAL SHEET CORE PERIOD 6, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0255_pad-test-p2c-chevron_X1.stl` | PAD, TPU, PAD TEST 12 (P2C): CHEVRON TREAD 0.9 X 0.7 PITCH 2.7 ON A 3.8 BASE, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0256_pad-test-p2d-pillars_X1.stl` | PAD, TPU, PAD TEST 13 (P2D): SOFT PILLARS D1.2-0.9 X 2 HEX PITCH 3 ON A 2.5 BASE, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0257_pad-test-p2e-domes_X1.stl` | PAD, TPU, PAD TEST 14 (P2E): HOLLOW DOMES D5.5 X 2 WALL 0.9 ON A 2.5 BASE, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0258_pad-test-r1-round-tubes_X1.stl` | PAD, TPU, PAD TEST 15 (R1): 5 ROUND TUBE CELLS D2.5 ALONG THE SLOT, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0259_pad-test-r2-oval-cells_X1.stl` | PAD, TPU, PAD TEST 16 (R2): 4 OVAL TUBE CELLS LEANING 25 DEG, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0260_pad-test-r3-arched-ribs_X1.stl` | PAD, TPU, PAD TEST 17 (R3): FIN RAY FR1 WITH 3 ARCHED RIBS (BOW 0.6), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0261_pad-test-r4-wavy-ribs_X1.stl` | PAD, TPU, PAD TEST 18 (R4): 3 WAVY RIBS (SINE, AMPLITUDE 0.45, ONE WAVE), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0262_finray-pad-fr9-depth75_X1.stl` | PAD, TPU, FIN RAY TEST, FR9: AS FR1 WITH DEPTH 7.5 (SLIM FINGER MIDDLE), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0263_pad-test-s2b-sheet-d65_X1.stl` | PAD, TPU, PAD TEST 20 (S2B 6.5): SLIM FINGER LATTICE B, SHEET CORE PERIOD 7, DEPTH 6.5, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0264_pad-test-s2b-sheet-d75_X1.stl` | PAD, TPU, PAD TEST 21 (S2B 7.5): SLIM FINGER LATTICE B, SHEET CORE PERIOD 7, DEPTH 7.5, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0265_pad-test-pw1-pillow-finray_X1.stl` | PAD, TPU, PAD TEST 22 (PW1): PILLOW FIN RAY, GRIP FACE CROWN 1, CORNERS R2, DEPTH 6.5 (SLIM S5), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0266_pad-test-pw2-pillow-hollow_X1.stl` | PAD, TPU, PAD TEST 23 (PW2): HOLLOW PILLOW, CROWN 1, CORNERS R2, DEPTH 6.5, SNAP CELL + ONE AIR CHAMBER (SLIM S6), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
| 1 | `GRIP-0267_pad-test-pw3-pillow-finray-c2_X1.stl` | PAD, TPU, PAD TEST 24 (PW3): PILLOW FIN RAY, CROWN 2, CORNERS R2, DEPTH 7.5 (SLIM S7), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | TPU 90A, FDM |
<!-- printlist:end -->
<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the slot blocks and TPU inserts are test pieces held by the dovetail and the snap bump.

<!-- fasteners:end -->

## Build plan

There is nothing to assemble apart from sliding an insert into a block. Directions:

- **+X** = the block's `IN` end (debossed on its top);
- **+Y** = the label / dimple side (the side with the `C8` / `IN` labels and the dimple). "Bump end" below always means the insert's +X end, the end that goes in last;
- **+Z** = from the block's palm face up to its labelled top. The insert hangs under the palm face, grip face down.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this to the loose parts before step 1, so every insert can be slid in and compared without stopping.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Sharp knife: TPU strings; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0234 fit-coupon-pad-slot ×2
- [ ] **Clean up:** brim off; the block printed palm face (slot mouth) down: scrape the first-layer lip off both slot mouth edges and the two slot ends. Tool: flush cutter, deburring knife. Check: an insert's tongue enters the slot at the IN end by hand.
- [ ] **Test-fit:** FR1 (GRIP-0243) slid in from the IN end until it clicks, then pushed out. Tool: fingers. Check: it slides with thumb force, clicks into the dimple and pushes out with a thumb.
#### TPU inserts GRIP-0243 … GRIP-0267 (one each, 25 parts)
- [ ] **Clean up:** brim and strings off with a sharp knife (TPU stretches: cut, do not pull); keep the ID dots and bars. Tool: flush cutter, deburring knife. Check: the tongue's flanks and the bump are clean; the ID marks are readable.
- [ ] **Lay out:** sort them by ID (FR, P, R, S/PW) on the sorting sheet. Check: each insert on its own outline.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9030_assy-finray-pad-tests_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

1. Take a GRIP-0234 slot block and an insert, for example FR1 (GRIP-0243, one dot).
   - Hold the insert tongue up, with the ID face (−Y) on the side away from the labels.
   - At the `IN` end (+X), put the tongue into the dovetail and slide the insert along −X.
   - The bump starts to ride on the palm face about 2 mm before the end. It clicks into the dimple when the insert is
     flush with both block ends.
   - For P4, slide P4b in first, then P4a behind it, until P4a clicks.

   ![Step 1](docs/step1_slide-in.png)

2. For a side-by-side comparison, put the second insert (here FR2, GRIP-0244, two dots) into the second block the same
   way.

   ![Step 2](docs/step2_compare.png)

3. To change inserts, push on the insert's −X end face toward +X until it is out.

   ![Step 3](docs/step3_push-out.png)

| Part | Size (mm, X × Y × Z, generator bbox = STL bbox) | How to tell it apart |
|---|---|---|
| GRIP-0234 slot block | 18.0 × 21.5 × 5.0 | PETG, `C8` and `IN` on top |
| FR1, FR4 … FR8, P2a … P2e, R1 … R4 | 17.8 × 21.0 (with the ID marks) × 6.3 (with the tongue) | tally on the −Y face; section on the X end |
| FR2 | 17.8 × 21.0 × 8.3 | two dots |
| FR3 | 17.8 × 21.0 × 10.3 | three dots |
| S2b65, PW1, PW2 | 17.8 × 21.0 × 8.3 | four bars + 0 / 2 / 3 dots; PW1 / PW2 have a rounded grip face |
| FR9, S2b75, PW3 | 17.8 × 21.0 × 9.3 | three bars + 4 dots / four bars + 1 / 4 dots |
| P4a / P4b | 8.8 × 21.0 × 6.3 | two bars; P4a has the bump |

## CAD and checks

- **Generator:** [`../tools/gen_finray_pads.py`](../tools/gen_finray_pads.py). It writes one assembly script,
  [`cad/GRIP-9030_assy-finray-pad-tests.json`](cad/GRIP-9030_assy-finray-pad-tests.json). The script:
  - builds the two slot blocks (GRIP-0234's own v1 commands) and the 25 inserts, each in its own component;
  - exports each insert in its build frame before anything is moved;
  - then seats FR1 in block A and FR2 in block B and parks the rest.
  - The v2 GRIP-0234 exports are **byte copies** of v1's.
  - Shared parameters: `ins_len`, `ins_t`, `bump_d`, `bump_h`, `dot_d`, `dot_h`. Per FR insert: `fr<n>_depth`,
    `_flank`, `_rib`, `_lean`, `_ribs`. The cell outlines are computed by the generator from those values: change them
    there, not in the script.
  - P2 / P4 / S2b / PW inserts are built in the finger frame by padsv5's design functions (the PW pillows by
    [`articulated_finger/tools/pillowpads.py`](../../articulated_finger/tools/pillowpads.py), registered into padsv5),
    then moved into the coupon frame with one `solid.move` (as gen_v5_pads builds them). The move puts the grip face at
    z 0 for every depth (x + 8.1 + depth).
- **C8 numbers frozen from v1.** The slot, tongue, bump and dimple are read from the v1 scripts of GRIP-0234 / GRIP-0235,
  not from `padsv5.py`.
  - After v1 was built, padsv5 moved to the two-slot interface (two 4.9 floors, `SLOTSETS`). v1's
    `gen_fit_coupons.pad_geometry()` no longer runs against it (`padsv5.BUMP_AT` is gone).
  - The generator asserts the frozen values (17.8 × 20.5, bump Ø1.8 × 0.45 at (6.8, 7.5), dimple Ø2.2 × 0.6).
- **Slicer settings:** [`../tools/plate_settings_finray.py`](../tools/plate_settings_finray.py).
  - It rebuilds the TPU plate the way plates.py packs it and adds the per-object keys (`gen_finray_pads.slicer_keys`).
    The Bambu CLI cannot re-slice the X2D project it exports ("No valid nozzle found"), so the keys go into the plain
    3MF before the conversion.
  - It slices it as a check and confirms the keys are in the saved project.
- **Verifier:** [`../tools/verify_finray_pads.py`](../tools/verify_finray_pads.py), log
  [`cad/finray-pad-tests.verify.log`](cad/finray-pad-tests.verify.log): **473/473 PASS** (2026-12-14, all 25 inserts; committed log. The working-tree rebuild currently ends 472/473 with `FAIL GRIP-0234 exports in v2 byte-identical to v1`: the known fit_coupons v2 regression, held back, not a build-plan change). Per insert, it checks:
  - every solid feature (section, each cell, each chevron ridge, pillar and dome, the move into the coupon frame, tongue,
    bump, each ID mark) changes the volume by its analytic amount; volume and bbox;
  - **seat** in GRIP-0234: no interference, exact min distance 0.1;
  - the **slide-in path**: 27 steps from seated to fully out. The only overlap with the block is the snap bump riding
    over the palm: at most 0.414 mm³, under the 0.441 mm³ bump cap above the palm, ≤ 0.35 high, inside the bump's
    footprint. P4b (no bump) touches nothing;
  - 2D:
    - walls ≥ 0.84 (cells, and padsv5 feature sizes);
    - tongue to slot 0.1 on the floor and all four flanks; padsv5's tongue equal to the frozen one;
    - tongue neck and bump base inside the solid back;
    - ID marks on the solid −Y face;
    - which cell the bump sits over;
  - exports newer than the script; STL bbox; STL volume (tessellation < 0.3 %); for prism designs, the STL section area
    equals the generator's; no layer islands in the print orientation (`tools/islands.py`).

  Assembly checks:
  - 27 bodies; placement;
  - both blocks equal v1's GRIP-0234 (volume 1726.7524 and bbox); exports byte-identical;
  - `print_orient.json`; the TPU plate carries the per-object settings;
  - a rebuild with `ins_len` 17.6 and `bump_d` 1.85 runs.

  The matrix check confirms each FR insert differs from FR1 in exactly one variable, that the IDs run 1 … 24, and
  that IDs 9 … 18 have depth 4.5 and the slim inserts (19 … 24) 6.5 or 7.5. The pillows (PW1 … PW3) also get a crown
  check: grip face at z 0 in the middle, ≥ the crown higher at both ends.

### Spec vs measured (CAD)

| Item | Spec | Measured (verify log) |
|---|---|---|
| Footprint | 17.8 × 20.5 (= GRIP-0235); P4 halves 8.8 | bbox x ±8.9 (P4a 0.1 … 8.9, P4b −8.9 … −0.1), y −10.0 … 10.5 (−10.5 with the ID marks), all 25 |
| Depth (grip to back face) | 4.5 (FR2, S2b65, PW1, PW2 6.5; FR9, S2b75, PW3 7.5; FR3 8.5) | bbox z 0 … 6.3 / 8.3 / 9.3 / 10.3 = depth + 1.8 tongue |
| Tongue to slot | 0.1 per face (FIT) | 0.1000 floor and 4 flanks (2D); exact 3D min distance 0.1000 seated, all 25 |
| Seated interference | 0 | 0 (count 0, 0 unchecked), all 25 |
| Snap bump ride over the palm | 0.35 (bump 0.45 − seat 0.1) | overlap ≤ 0.35 high, peak 0.414 mm³, only at the bump; P4b 0 |
| Walls (TPU, 2 lines) | ≥ 0.84 | min measured 0.850 (FR7); R3 / R4 0.899; padsv5 features: ridge 0.9, pillar tip Ø0.9, dome wall 0.9, sheet 0.9 |
| Volume | generator | = analytic within 0.01 mm³ (e.g. FR1 1141.9, P2a 1824.5, P2e 1225.0, R1 1389.1, PW2 1103.6, PW3 1320.7); STL within 0.3 % |
| Pillow crown (PW1 / PW2 / PW3) | grip face z 0 in the middle, ≥ crown at the ends | z 0.000; ends 2.67 / 2.67 / 3.40 (crown 1 / 1 / 2 + the R 2 corners); a 0.5 indent touches ±7.1 / ±7.1 / ±4.9 about the middle (parabola ±7.25 / ±5.12) |
| Slot block | GRIP-0234 unchanged | volume 1726.7524 = v1, exports sha256-identical |
| Islands in print orientation | none | none (islands.py, all 25; pillow crowns included) |
| Slicer | no warnings | none on either plate |

## Not checked

- **Every fit, force and stiffness (NEEDS PRINT TEST):**
  - the slide fit in TPU 90A;
  - the snap click and the push-out force. No estimate made: the bump sits on a different back structure per insert;
  - grip stiffness, wrap and friction. There is no TPU model: the ranking is what the print test is for;
  - P4: whether P4b stays put when held only by the dovetail and P4a.
- **Printing (NEEDS PRINT TEST):**
  - P2d pillar undersides on the end face (short horizontal cantilevers);
  - P2e dome rims, and the closed dome air pockets (sealed in the print; may not recover after snapping through);
  - P2a first layer of open gyroid on the bed (no bottom shell), and whether 15 % gyroid in TPU 90A holds its shape;
  - whether 17.8 mm tall TPU walls of 0.85 print straight, and whether the brim is needed;
  - whether the 0.5 mm dots and bars are easy to read on TPU.
- **Not a check:** the 100 % infill for the other inserts is my assumption (CAD = solid). The slicer was only asked
  whether it accepts the plate, not to show the toolpaths.
- **The slot is the old v5 single-slot proximal interface** (floor 7.0, mouth 4.92), as GRIP-0234 was built. The current
  v5 pad interface has two 4.9 slots. The structure results carry over; the slide and snap feel do not, one to one.
- **The pillows (PW1 … PW3) on a straight 20.5 section:** the slim finger's middle pad face is 5.5 long and the distal
  is a tip wrap, so their crowns are much rounder than PW3's. The coupon tests a crowned face and the hollow chamber,
  not the exact finger pads. The pillow curl benefit is a 2D CAD number from the slim concept, not something this
  plate tests.
- **PW2's snap cell** is short, so its skin over the cell is stiffer than FR1's; its click and push-out may be firmer.
  No estimate for the coupon: NEEDS PRINT TEST.
- **The test section is a plain rectangle 20.5 wide.** The real proximal inserts have sloped envelope ends and two
  tongues, so the P2 feature layouts differ a little from the finger pads. The bump position (6.8, 7.5) is C8's, not the
  current v5's.
- **Bambu's time estimate** (~250 min for 28 g of TPU) comes mostly from the slicer's TPU speeds.
- **The fit check ran on scratch copies** (block + one insert). The saved assembly only places FR1 / FR2 in the blocks;
  it was checked for volumes and placement, not with a second clearance run.
- **Mesh export notes:** SolidCraft reported mesh-quality notes (smallest triangle angle 12–18°, "stopped by: Rounds")
  on the P2b and P2e STL / 3MF. The STL volume and section checks pass, and the slicer accepts them.
