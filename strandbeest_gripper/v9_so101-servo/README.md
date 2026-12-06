# Strandbeest gripper v9: small four-bar on the SO-101 gripper (GRIP-9026)

X1, CAD-checked, not printed yet. **NEEDS PRINT TEST.** This is [v8b](../v8b_idler-post/README.md)'s four-bar gripper, made as small as the real parts allow and built **onto the SO-101 follower gripper**. It is **driven by the gripper's own STS3215**: take the stock moving jaw off, screw the hub onto the servo horn, and hang the module on the gripper's −Y wall. LeRobot drives it like the normal gripper, one servo, no extra wiring. It is sized for **RJ45 / UTP plugs**: the jaws close to a 10 mm clamp gap (the plug is 11.7 wide) and open to 17.25 mm. The flat clamp-and-pull stroke (10.6 mm) can pull a plug out of a socket.

| On the SO-101 (iso) | Side (from the gripper's +Y) |
|---|---|
| ![done](docs/build/done_iso.png) | ![front](docs/build/done_front.png) |

## What changed from v8b

| | v8b | v9 |
|---|---|---|
| Drive | thumb knob on crank A1 | **STS3215 of the SO-101 gripper**: hub on the horn = crank A1 axis, 1:1 |
| Mount | none (bench) | frame in front of the follower (x ≥ 30.5), **L bracket** on its −Y wall (2 existing M3 holes); hub turns in a D23.3 bearing in the frame |
| Leg | four-bar r 8.77 / a 16.75 / c 25.07 / g 28.27 | **new fit** r 5.25 / a 12.33 / c 14.93 / g 19.77, coupler point u 5.01 / v −14.34, branch −1 (`../tools/fourbar9.py`) |
| Gears | Z46 cranks, Z24 idlers, module 1 | **Z33 cranks, Z19 idlers, module 0.8** |
| Crank shafts | D5 double-D | **D4** double-D (A1: grows out of the hub) |
| Links | 7 wide, ring wall 2.2 | 6 wide, ring wall 1.8, boss wall 1.0 |
| Jaws | 11 wide, 105 long, clamp gap 1.53, open 19.4 | **7 wide**, 67 long, **clamp gap 10.0, open 17.25** |
| Frame | 97 × 135 mm | **60 × 96 mm** (with the bracket tab; −56 % area) |
| Prints / fasteners | 37 / none | 37 / 4 M3 at the horn, 4 M3 + nuts at the bracket |
| Same as v8b | | z stack, Q columns, D8 idler posts, snap / press pins: **GRIP-0120, 0121, 0122, 0139 are v8's parts** |

## How it sits on the SO-101

Found on the vendor STEPs (`lib/so101/LIB-0005` follower, `lib/sts3215/LIB-0009` servo), follower frame:

- **Gripper servo:** output axis along +X through (y 0.13, z 24.35), case against the plate at x −15 (rear boss in its D10 hole), case y −10 … 35, z 12 … 36.7 (the cradle floor and ceiling are 24.8 apart = the case width). Placed by interference: the other orientations overlap the follower by 500–3500 mm³, this one by 0. Horn top face at x 21.4.
- **Module:** leg frame → follower: X = z + 30.5, Y = 0.13 − y, Z = x + 24.35. Crank A1 is on the horn axis; the jaws point +Z, next to the stock fixed jaw, the clamp line at follower y +22.1, the jaw tips at z 102.8 (the fixed jaw ends at 105).
- **Wrist roll:** the SO-101 wrist bracket (`LIB-0006`) reaches radius 38 from the roll axis up to about follower z +2 … 4, so nothing of the module may come lower. The module's lowest point is z 10.2. (Driving the middle idler from the horn would centre the clamp line on the wrist but put the A gears at z −3.)
- **Offset:** the gripping line is ~50 mm in front of and 22 mm beside the wrist roll axis (stock: about 8 mm). Set the tool frame accordingly.

## Spec

| Item | Value |
|---|---|
| Jaw gap | 10.00 (clamp flat) … 17.25 mm; jaws stay parallel (0.0000°) |
| Clamp-and-pull stroke | 10.6 mm with the gap within +0.4 (model: 10.8 mm within 0.2); gap error over 10 mm 0.138 per jaw, 0.168 with any length ±0.1 |
| Servo range | 1:1. Fully open → clamp start 105.75° of horn, clamp 105.25° more: **211°** from open to the end of the pull (STS3215: 360°) |
| Transmission angle | ≥ 47.0° |
| Torque | STS3215 at the crank directly: far more than the jaws need. Set a current limit in LeRobot. |

## Checks (`python3 strandbeest_gripper/tools/verify_v9.py`, 29/29 PASS, 4.5 min)

| Check | Result |
|---|---|
| joints solve; a full turn driven from O_A1 moves at every 30° step | PASS (20 revolute, 2 pin-slot, 22 rigid) |
| 12 joint traces (J1, B, P of 4 legs) vs `fourbar9.py` | PASS, 0.00009 mm |
| jaws: orientation, parallel faces, clamp gap, opening, pull stroke, leg-B pin in its 2 mm slot | PASS (above) |
| 5 gear meshes over one pitch + full turn | PASS, 0.117 … 0.119 mm |
| collision sweeps over a full turn: gears, hub, couplers, rockers, jaws vs everything they can reach | PASS, all ≥ 0.5 mm (hub 0.90) |
| 17 pins / shafts vs all parts at 12 crank angles | PASS, 0 overlaps, 0 unchecked |
| close pairs left out of the sweeps (rings on bosses, rocker eyes on journals, idlers on posts, hub in its bearings), 12 angles | PASS, 0 overlaps |
| **every v9 part vs the SO-101 follower + its STS3215**, 12 angles | PASS, 0 overlaps; closest 0.05 (hub recess on the horn, drawn 0.05), bracket 0.08 from the wall, frame 0.72 from the base rim |

Printability: one PETG plate, Bambu Studio sliced it with no warning; `tools/islands.py` finds no floating region in the frame, top plate, hub, cranks, bracket and coupler.

## Parts

Overall size measured on the STL (model frame). Hole positions come from the generator (`gen_v9.py`, leg frame): O_A1 (0, 0), O_B1 (30.09, 0), idler X1 (15.04, −14.36); Q at (9.60, 17.28) from each O; clamp line y −21.96.

| Part | Name | Size x × y × z (mm) | Key dimension |
|---|---|---|---|
| GRIP-0187 | frame-four-bar-so101 | 59.8 × 95.6 × 18.0 | hub bearing Ø23.3; legs 30.09 apart; bracket tab with 2 × Ø3.4 |
| GRIP-0188 | top-plate-four-bar-so101 | 51.7 × 90.5 × 12.5 | 4 × Ø4.3 crank bearings on Ø7 stubs, 4 × Ø3.4 Q |
| GRIP-0189 | hub-horn-sts3215-a1 | 23.0 × 23.0 × 38.3 | Ø20.3 × 1 horn recess, 4 × Ø3.4 on Ø14 at 45°, 2 pegs Ø3.8, D4 shaft |
| GRIP-0190 | gear-crank-a1-z33-pegs | 28.0 × 28.0 × 9.0 | Z33 m0.8, boss Ø16.8 at e 5.25, 2 peg holes Ø4.1 |
| GRIP-0191 … 0193 | gear-crank-b1 / a2 / b2-z33 | 28.0 × 28.0 × 9.0 | as A1 without peg holes, label B1 / A2 / B2 |
| GRIP-0194 | gear-idler-z19-post | 16.8 × 16.7 × 4.5 | Z19 m0.8, bore Ø8.3 |
| GRIP-0195 | coupler-eccentric-so101 | 24.9 × 25.1 × 3.5 | ring bore Ø17.1, press holes Ø3.2 at B and P |
| GRIP-0196 | rocker-q-b-so101 | 15.2 × 21.1 × 3.5 | Q–B 14.93, eye bore Ø5.7 |
| GRIP-0197 | jaw-four-bar-so101 | 67.1 × 7.0 × 8.0 | hole at A, 2 mm slot at B, 30.09 apart |
| GRIP-0198 | shaft-crank-d4-double-d | 7.0 × 3.2 × 27.7 | Ø4, flats 3.2 apart, snap barb Ø4.8 |
| GRIP-0199 | bracket-so101-wall | 18.0 × 7.0 × 39.4 | wall holes 8.1 apart along the arm |
| GRIP-0120, 0121, 0122, 0139 | v8 / v8b pins | as v8 | |

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**37 prints from 17 STL files.** Quantities counted from the assembly `cad/GRIP-9026_assy-strandbeest-so101.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 4 | `GRIP-0120_snap-pin-2f-q-column_X1.stl` | PIN, SNAP, PRINTED, D3, 2 FLATS, Q COLUMN + TOP PLATE | PETG, FDM |
| 4 | `GRIP-0121_pin-press-head-b_X1.stl` | PIN, PRESS, HEADED, D3, 2 FLATS, B (COUPLER-ROCKER) | PETG, FDM |
| 4 | `GRIP-0122_pin-press-head-p_X1.stl` | PIN, PRESS, HEADED, D3, 2 FLATS, P (COUPLER-JAW) | PETG, FDM |
| 2 | `GRIP-0139_snap-pin-2f-idler-cap_X1.stl` | PIN, SNAP, PRINTED, D3, 2 FLATS, D10 CAP HEAD HOLDS Z24 IDLER ON POST | PETG, FDM |
| 1 | `GRIP-0187_frame-four-bar-so101_X1.stl` | FRAME, FOUR-BAR, 4 Q COLUMNS, 2 D8 IDLER POSTS, HORN-HUB BEARING, BRACKET TAB, STRANDBEEST V9 SO-101 | PETG, FDM |
| 1 | `GRIP-0188_top-plate-four-bar-so101_X1.stl` | PLATE, TOP, CRANK + ROCKER BEARINGS, SLOT WINDOW, STRANDBEEST V9 SO-101 | PETG, FDM |
| 1 | `GRIP-0189_hub-horn-sts3215-a1_X1.stl` | HUB, ON THE STS3215 HORN (4 M3), 2 DRIVE PEGS, D4 DOUBLE-D A1 SHAFT WITH SNAP, STRANDBEEST V9 | PETG, FDM |
| 1 | `GRIP-0190_gear-crank-a1-z33-pegs_X1.stl` | GEAR, CRANK, A1, Z33 M0.8, ECCENTRIC BOSS, 2 PEG HOLES FOR THE HORN HUB, STRANDBEEST V9 | PETG, FDM |
| 1 | `GRIP-0191_gear-crank-b1-z33_X1.stl` | GEAR, CRANK, B1, Z33 M0.8, ECCENTRIC BOSS, STRANDBEEST V9 | PETG, FDM |
| 1 | `GRIP-0192_gear-crank-a2-z33_X1.stl` | GEAR, CRANK, A2, Z33 M0.8, ECCENTRIC BOSS, STRANDBEEST V9 | PETG, FDM |
| 1 | `GRIP-0193_gear-crank-b2-z33_X1.stl` | GEAR, CRANK, B2, Z33 M0.8, ECCENTRIC BOSS, STRANDBEEST V9 | PETG, FDM |
| 2 | `GRIP-0194_gear-idler-z19-post_X1.stl` | GEAR, IDLER, Z19 M0.8, D8.3 BORE ON FRAME POST, FINGER SYNC, STRANDBEEST V9 | PETG, FDM |
| 4 | `GRIP-0195_coupler-eccentric-so101_X1.stl` | COUPLER, ECCENTRIC RING, FOUR-BAR, 6 WIDE (FINGER 2 FLIPPED), STRANDBEEST V9 | PETG, FDM |
| 4 | `GRIP-0196_rocker-q-b-so101_X1.stl` | ROCKER, Q-B, FOUR-BAR, 6 WIDE, D10 EYE, STRANDBEEST V9 | PETG, FDM |
| 2 | `GRIP-0197_jaw-four-bar-so101_X1.stl` | JAW, PARALLEL, 7 WIDE, HOLE + SHORT SLOT, RJ45 CLAMP GAP 10, STRANDBEEST V9 | PETG, FDM |
| 3 | `GRIP-0198_shaft-crank-d4-double-d_X1.stl` | SHAFT, CRANK, D4, DOUBLE-D, SNAP, STRANDBEEST V9 | PETG, FDM |
| 1 | `GRIP-0199_bracket-so101-wall_X1.stl` | BRACKET, L, FRAME TAB TO THE SO-101 GRIPPER -Y WALL (2 M3), STRANDBEEST V9 | PETG, FDM |
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
The mechanism is fully printed as v8b (snap pins, press pins, double-D crank shafts). Screws only where it meets the SO-101: the horn hub on the gripper's STS3215 horn, and the L bracket on the frame and on the follower's -Y wall (the two existing D3.2 holes at the wall, nuts inside the servo pocket between wall and servo). Horn screw length: hub seat to horn top 7.5 + 2.5 into the horn; wall screw: bracket 4 + wall 6.8 + nut 2.4 (wall thickness from the vendor STEP, NEEDS CHECK on the printed follower).

**Shopping list**

| Qty | Item |
|---|---|
| 4 | M3 hex nut (ISO 4032) |
| 4 | M3×10 socket head screw (ISO 4762) |
| 2 | M3×12 socket head screw (ISO 4762) |
| 2 | M3×14 socket head screw (ISO 4762) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 4 | M3×10 socket head screw (ISO 4762) | horn hub (GRIP-0189) onto the STS3215 horn, D14 circle, heads in the hub counterbores |
| 2 | M3×12 socket head screw (ISO 4762) + M3 hex nut (ISO 4032) | L bracket flange under the frame tab (2 x D3.4) |
| 2 | M3×14 socket head screw (ISO 4762) + M3 hex nut (ISO 4032) | L bracket arm on the follower -Y wall, nut inside the servo pocket (NEEDS CHECK: wall 6.8 thick) |
<!-- fasteners:end -->

## Print plate

`exports/plates/GRIP-9026_assy-strandbeest-so101_plate1-petg_X1.3mf` holds all 37 parts on one PETG plate (X2D, Textured PEI). Bambu Studio estimates **~52 g, ~136 min**, no warnings. Orientation (`print_orient.json`): frame base down, top plate on its top face, hub on its horn end (the 1 mm recess is bridged), cranks gear face down, bracket on its arm; the rest by the lay-flat guess as v8.

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9026_assy-strandbeest-so101_sort-sheet_A4.pdf](docs/GRIP-9026_assy-strandbeest-so101_sort-sheet_A4.pdf). The hub goes on first: its screws end up under crank A1. The mechanism is built on the bench as v8b, then put onto the hub as one module.

| Step | Picture |
|---|---|
| 1. Take the stock moving jaw off the gripper (its 4 horn screws). Screw the hub (GRIP-0189) onto the horn with 4 × M3×10, the horn disc in the hub's recess. | ![1](docs/build/step1_hub.png) |
| 2. Bench: screw the L bracket under the frame tab with 2 × M3×12 + nuts. | ![2](docs/build/step2_frame.png) |
| 3. Idlers on their posts, cap pins down through them until the barbs click under the base. | ![3](docs/build/step3_idlers.png) |
| 4. Cranks B1, A2, B2 on their shafts (in from below, through the base); crank A1 just laid on its bearing. Mesh them with the idlers, every eccentric boss the same way, as the top view. | ![4](docs/build/step4_cranks.png) ![4t](docs/build/step4_cranks_top.png) |
| 5. The 4 Q column pins in from below. | ![5](docs/build/step5_column-pins.png) |
| 6. Couplers: ring over each boss (finger 2's are the same part, flipped). | ![6](docs/build/step6_couplers.png) |
| 7. Rockers on the Q journals; press the B pins through rocker into coupler. | ![7](docs/build/step7_rockers.png) |
| 8. Jaws; press the P pins through jaw into coupler (hole at leg A, slot at leg B). | ![8](docs/build/step8_jaws.png) |
| 9. Top plate down over the 7 barbs (3 shafts, 4 Q pins) until they click. | ![9](docs/build/step9_top-plate.png) |
| 10. Offer the module onto the hub: the hub's D4 shaft through the frame bearing and crank A1. Turn the horn by hand (servo off) until the two pegs drop into A1. Press until the barb clicks above the top plate. Screw the bracket to the follower's −Y wall with 2 × M3×14, nuts inside the servo pocket. | ![10](docs/build/step10_on-the-so101.png) |

**Check:** with the servo off, turn the horn by hand a full turn: nothing binds and both jaws stay parallel. Then calibrate the LeRobot gripper range to about 211° (fully open → end of the pull) and set its current limit low.

## Not checked

- The STS3215 horn's holes taken as M3 threads (as the stock moving jaw). If they are clearance holes, use M3×12 with nuts behind the horn instead.
- The follower wall thickness at the M3 holes (6.8 in the STEP) and room for the nuts between wall and servo (~7 mm in the STEP).
- Module 0.8 printed gears and D4 printed shafts under servo torque: set a low current limit.
- The SO-101 wrist bracket's real position under the follower (taken from the STEP: horn top on the roll servo, rear against the pocket ceiling). The module stays above z 10, 6 mm over the bracket's reach.
- Friction of the 4 eccentric rings (Ø17.1 on Ø16.8): grease them.
