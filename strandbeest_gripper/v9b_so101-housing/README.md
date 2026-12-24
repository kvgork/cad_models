# Strandbeest gripper v9b: v9 on a printed SO-101 housing (GRIP-9038)

X1, CAD-checked, not printed yet. **NEEDS PRINT TEST.** This is [v9](../v9_so101-servo/README.md)'s four-bar gripper, unchanged, on a new printed **housing GRIP-0313 that replaces the SO-101 gripper body**. User request (2026-12-20): "Design an adapter for the latest strandbeest gripper so that it does not need a part of the so-101 gripper." The housing sits on the wrist-roll horn exactly like the stock gripper body (follower LIB-0005), holds the gripper's STS3215 so that its horn axis is crank A1's axis (as in v9), and carries the v9 frame directly: no L bracket, no stock fixed jaw, no stock moving jaw. The same interface screws straight onto the gripper tester's adapter GRIP-0002 (user, same day: "Also make able to attach to the gripper testing plate", "Either directly or with a small adapter plate").

| On the SO-101 wrist (iso) | On the gripper tester |
|---|---|
| ![done](docs/build/done_iso.png) | ![tester](docs/build/done_tester.png) |

## What stays of the SO-101, what goes

| | Kept | Not needed any more |
|---|---|---|
| Arm | wrist bracket LIB-0006, wrist-roll STS3215 and its horn | |
| Gripper | the gripper **STS3215** (LIB-0009) with its horn and horn centre screw, its cable | printed **gripper body / fixed jaw** (follower LIB-0005), printed **moving jaw** (LIB-0003) |
| Screws | the 4 roll-horn screws (stock M3×6) and 2 of the 4 servo screws of the stock body | the other 2 servo screws, the moving jaw's 4 horn screws |

## What changed from v9

| | v9 (GRIP-9026) | v9b (GRIP-9038) |
|---|---|---|
| Mount | hangs on the stock SO-101 gripper body: L bracket GRIP-0199 on the follower's −Y wall | **housing GRIP-0313** on the wrist-roll horn in place of the gripper body; frame tab screwed to the housing wing (2 × M3×14 + nuts) |
| Gripper servo | in the stock body | in the housing pocket, slid in from the rear, 2 stock screws through the bulkhead |
| Mechanism, hub, frame, pins | | **unchanged, same part numbers** (GRIP-0120, 0121, 0122, 0139, 0187 … 0198) |
| Clamp line vs wrist-roll axis | about 50 mm in front of and 22 mm beside it | **parallel to the roll axis**, centred on it in the closing direction, **28.8 mm** beside it; jaw tips 101.9 mm above the roll-horn top (stock fixed jaw: about 104) |
| Gripper tester | follower on GRIP-0002 | housing on GRIP-0002 directly (4 × M3×8) |
| Prints / fasteners | 37 / 4 + 4 M3 + 4 nuts | 37 / 6 M3 + 2 nuts bought, 6 stock screws reused |

**v9's servo placement is wrong (found while doing this, v9 left untouched).** v9 put the gripper STS3215 in the follower with its output axis along the follower's +X. Measured here with SolidCraft's exact `inspect.interference`: that placement overlaps the follower by **2121.7 mm³** (v9's README says 0). The follower's own servo-screw holes (Ø2 with Ø4 counterbores, 20.5 apart, at x −12.6 / −8.8 = the servo's −20.3 / −16.5 hole rows) and the moving jaw's horn clevis show the real servo axis runs along the follower's **Y**, horn toward −Y (overlap ~10 mm³ there, contact only). So on a real SO-101 v9's hub would not meet the horn. v9b does not depend on this: the housing places the servo itself, at v9's servo-to-leg position (asserted in `gen_v9b.py`). **NEEDS CHECK on v9** before anyone builds it.

## How it sits on the SO-101 (mount frame)

Mount frame M (as `articulated_finger/tools/handv5.py`): origin on the wrist-roll axis at the roll-horn top (= the floor of the Ø20 recess), +Z along the roll axis into the gripper; same axes as the stock follower (LIB-0005 = M + (0, −0.22, 0.95)): servo axis along Y with the horn toward −Y, jaws close along X and point +Z.

- **Roll interface (copied from LIB-0005, measured with `model.faces`):** hub r 12, M z −1 … 5; recess Ø20.3 × 1 (stock 20.0); 4 × Ø3.4 (stock 3.2) at (±4.95, ±4.95) = Ø14 at 45°, Ø6.5 counterbores (stock 6.0) with the floor at M z 3.0 (stock 3.0), so the stock M3×6 screws reach as deep into the horn as before; centre hole Ø5.6 (stock 5.4: the roll servo's centre screw head sits in it, 0.5 above the horn). Same 45° pattern orientation as the stock body, so the roll calibration should not change. **NEEDS PRINT TEST.**
- **Gripper servo:** case M x −32.16 … 13.24, top rails at M y 1.10 against the bulkhead (drawn 0.05), z 11.05 … 35.85 on the floor (drawn 0.05); horn axis at M (x −21.96, z 23.45), horn toward −Y in the Ø24 bulkhead bore. Screws: Ø2.2 through 2.2 mm of bulkhead (as the stock wall) into its far-end top-face holes, at M (7.04, z 13.2 / 33.7), Ø4.4 counterbores from the front.
- **Module (v9 leg frame → M):** X = −y − 21.96, Y = −z − 10.8, Z = x + 23.45. The clamp line (leg y −21.96) is on the roll axis in X; the frame base sits on the bulkhead front (M y −10.75, drawn 0.05); the frame tab holes meet the wing holes at M (−47.89, z 18.45 / 28.45).
- **Wrist-roll clearance:** the wrist bracket LIB-0006 reaches up to M z 2.9 between radius 15 and 27 of the roll axis; the housing has nothing below M z 5 outside its r 12 hub. Checked over a full roll turn: closest 2.07 mm (bracket to housing).
- **Tool frame:** set the grip point 28.8 mm beside the roll axis (M −Y) and about 90 mm above the roll-horn top; turning the wrist swings the clamp line on that 28.8 mm radius.

## Why the tester mount needs no adapter plate

The housing's roll interface is the stock body's (recess over a Ø20 boss, 4 × M3 on Ø14 at 45°), and GRIP-0002 is a copy of the roll horn (boss Ø19.6 × 0.9, 4 inserts on Ø14 at 45°). So it bolts on directly with 4 × M3×8 (the stock M3×6 reach only about 2.9 mm into the inserts, gripper_tester README). An adapter plate would add a part and a joint and move the gripper 3+ mm away from where it sits on the arm, for no gain. Checked with the GRIP-0069 X2 baseplate and GRIP-0002 STEP exports placed as in GRIP-9013, plus the FE-URT-2 envelope box (55.8 × 39 × 11.5), at 12 crank angles: no overlap, the board envelope 21.8 mm from the nearest v9b part. **Not checked:** the FE-URT-2's real plugs and the servo cable route (the cable leaves the housing's open rear toward the board).

## Spec vs measured

| Item | Spec | Measured (`verify_v9b.py`, `model.faces`, eval) |
|---|---|---|
| Servo in the pocket | no overlap, drawn 0.05 | exact interference 0.000 mm³; closest 0.050 mm (rails on the bulkhead, case on the floor) |
| Servo insertion | slides out to the rear with the horn on | free over 40 mm in 2 mm steps, closest 0.050 |
| Bore on the horn axis | coaxial with the horn and crank A1 | 0.0000 mm off both |
| Roll recess / holes | = LIB-0005 / GRIP-0002 (Ø14 at 45°, bc_half 4.9497) | 0.0000 / 0.0004 mm off |
| Servo screw holes | on the servo's own top-face holes | 0.0 mm off (2 holes) |
| Frame tab holes | on the frame GRIP-0187 tab holes | 0.0 mm off (2 holes) |
| Roll screw access | Ø5.5 head / key column free, 36 mm | free (housing 0.05 at the counterbore floor) |
| Wrist roll | nothing of v9b inside the bracket's reach over a full turn | 24 rolls (crank 0) + 8 rolls at 3 crank angles: 0 overlaps, closest 2.07 mm |
| Tester | no overlap, seat reads 0.05 when lifted 0.05 | 0 overlaps, seat 0.050, board envelope 21.8 mm |
| Mechanism | as v9 | as v9: traces 0.00009 mm, gap 10.00 … 17.25, stroke 10.6, meshes ≥ 0.117, sweeps ≥ 0.44 (hub to housing bore) |
| Housing size | | 39.5 × 66.9 × 45.5 mm (model x × y × z), 33.0 cm³ solid |

## Checks (`python3 strandbeest_gripper/tools/verify_v9b.py`, 40/40 PASS, about 7 min)

Log: [cad/GRIP-9038_assy-strandbeest-so101-housing.verify.log](cad/GRIP-9038_assy-strandbeest-so101-housing.verify.log). It runs v9's whole check set (joints, traces vs `fourbar9.py`, jaws, gear meshes, collision sweeps over a full crank turn with the housing in every sweep, pins at 12 angles, every part vs the gripper servo), then the housing checks above, the wrist-roll overlay (LIB-0006 + roll STS3215) and the tester overlay (GRIP-0069 X2 + GRIP-0002 + FE-URT-2 envelope). The full crank turn covers the 211° servo travel.

Printability: one PETG plate, Bambu Studio sliced it with no warning. The housing prints on its bulkhead front face without support: the bulkhead, the wing and the roll hub's D-flat lie on the bed; the servo pocket, the bore and the screw counterbores open upward; the 2 access bores and the roll holes run sideways (Ø6.5 / Ø3.4, bridged).

## Parts

As [v9](../v9_so101-servo/README.md#parts) for every reused part (GRIP-0199 bracket left out), plus:

| Part | Name | Size x × y × z (mm) | Key dimension |
|---|---|---|---|
| GRIP-0313 | housing-so101-strandbeest | 39.5 × 66.9 × 45.5 | roll hub r 12 with Ø20.3 × 1 recess + 4 × Ø3.4 / Ø6.5 on Ø14 at 45°; bulkhead 11.8 thick with Ø24 bore on the servo horn axis; servo pocket 45.7 long between the end walls (0.15 per side), open at the rear and top; 2 × Ø2.2 servo screws; wing with 2 × Ø3.4 for the frame tab |

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**37 prints from 17 STL files.** Quantities counted from the assembly `cad/GRIP-9038_assy-strandbeest-so101-housing.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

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
| 1 | `GRIP-0313_housing-so101-strandbeest_X1.stl` | HOUSING, SO-101 GRIPPER BODY REPLACEMENT: WRIST-ROLL HORN HUB (D20 RECESS + 4 M3 AS LIB-0005), STS3215 POCKET, BULKHEAD + TAB WING FOR THE V9 FRAME, STRANDBEEST V9B | PETG, FDM |
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
The mechanism is fully printed as v9 (snap pins, press pins, double-D crank shafts). Screws only where it meets the SO-101 hardware: the housing on the wrist-roll horn (the stock gripper body's 4 screws, same D3.4 holes and counterbore floor as LIB-0005), the gripper STS3215 in the housing (2 of its 4 stock servo screws, through a 2.2 mm bulkhead wall as in LIB-0005, so the stock length fits), the horn hub on the STS3215 horn (as v9) and the frame tab on the housing wing (tab 4 + wing 6 + nut 2.4 = 12.4 -> M3x14). On the gripper tester (GRIP-0002 adapter) use M3x8 instead of the stock roll-horn screws: M3x6 reach only about 2.9 mm into its inserts (gripper_tester README). Stock screw sizes: from the SO-101 kit, NEEDS CHECK against your kit.

**Shopping list**

| Qty | Item |
|---|---|
| 2 | M2 self-tapping servo screw, STS3215 / SO-101 stock (length NEEDS CHECK: same 2.2 wall as the stock body) |
| 2 | M3 hex nut (ISO 4032) |
| 4 | M3×6 socket head screw (ISO 4762), SO-101 stock (NEEDS CHECK) |
| 4 | M3×8 socket head screw (ISO 4762) |
| 4 | M3×10 socket head screw (ISO 4762) |
| 2 | M3×14 socket head screw (ISO 4762) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 4 | M3×6 socket head screw (ISO 4762), SO-101 stock (NEEDS CHECK) | housing GRIP-0313 roll hub onto the SO-101 wrist-roll horn, D14 circle at 45 deg, heads in the D6.5 counterbores (2 reached through the bulkhead access bores) - the stock gripper body's screws, reused |
| 2 | M2 self-tapping servo screw, STS3215 / SO-101 stock (length NEEDS CHECK: same 2.2 wall as the stock body) | gripper STS3215 into the housing bulkhead (servo's far-end top-face holes), heads in the D4.4 counterbores on the front face - 2 of the stock body's 4 servo screws, reused |
| 4 | M3×10 socket head screw (ISO 4762) | horn hub (GRIP-0189) onto the STS3215 horn, D14 circle, heads in the hub counterbores (as v9) |
| 2 | M3×14 socket head screw (ISO 4762) + M3 hex nut (ISO 4032) | frame tab (GRIP-0187) on the housing wing, nut on the wing's back face |
| 4 | M3×8 socket head screw (ISO 4762) | OPTIONAL, gripper tester only: housing on the GRIP-0002 adapter inserts instead of the 4 stock M3×6 |
<!-- fasteners:end -->

## Print plate

`exports/plates/GRIP-9038_assy-strandbeest-so101-housing_plate1-petg_X1.3mf` holds all 37 parts on one PETG plate (X2D, Textured PEI). Bambu Studio estimates **~72 g, ~182 min**, no warnings. Orientation (`print_orient.json`): housing on its bulkhead front face (support-free), the rest as v9.

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9038_assy-strandbeest-so101-housing_sort-sheet_A4.pdf](docs/GRIP-9038_assy-strandbeest-so101-housing_sort-sheet_A4.pdf). The housing goes on the wrist first (2 of its roll screws end up under the servo), then the servo, then the hub (its screws end up under crank A1). The mechanism is built on the bench as v9, then put onto the hub as one module.

[![Sorting sheet page 1](docs/GRIP-9038_assy-strandbeest-so101-housing_sort-sheet_A4_p1.png)](docs/GRIP-9038_assy-strandbeest-so101-housing_sort-sheet_A4.pdf) [![Sorting sheet page 2](docs/GRIP-9038_assy-strandbeest-so101-housing_sort-sheet_A4_p2.png)](docs/GRIP-9038_assy-strandbeest-so101-housing_sort-sheet_A4.pdf)

In every picture the parts of that step have their own colour and are named in the legend (parts already in place are grey); the arrows show which way each part goes in. Directions (axis inset bottom left of each picture): **+Z** = along the gripper horn axis, toward the top plate ("from below" = from the base side, −Z); **+X** = toward the jaw tips = along the wrist-roll axis, away from the arm (the wrist is at −X); **−Y** = from finger 1 (A1, B1) toward finger 2 (A2, B2). Animated 3D version: `/manuals/GRIP-9038` on the docs server (`tools/serve_docs.py`).

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this to the loose parts and the bought screws before step 1, so the build never stops for a tight bore, a gear that catches or a missing screw. **NEEDS PRINT TEST** (every fit).
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Needle files: bed-edge lips on fit faces; Drill bits of the drawn hole size, turned by hand in a pin vise (never a power drill): cleaning a tight printed hole; 2.5 mm hex key: M3 socket screws; Screwdriver for the stock SO-101 servo and jaw screws, shaft under Ø4.4 and at least 12 mm long (drive type NOT CHECKED): taking the stock gripper apart; the 2 servo screws at the bottom of the Ø4.4 counterbores (step 2); a magnetised tip keeps them from dropping into the access bore; Fine marker: marking the roll horn before the stock gripper comes off; 5.5 mm nut driver or pliers: M3 nuts; Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### SO-101: take the stock gripper apart (before the test fits below)
- [ ] **Check:** power the arm off. Before you unscrew anything, mark the wrist-roll horn with a marker line where the stock gripper servo's horn faces: step 1 turns the housing so its bulkhead faces that mark (keeps the roll calibration; NEEDS CHECK on the arm). Tool: fine marker or a phone photo. Check: the mark is on the roll horn, not on the stock body.
- [ ] **Check:** take the stock gripper off the roll horn: its 4 roll-horn screws (stock M3×6, keep them). Tool: 2.5 mm hex key. Check: 4 screws kept for step 1.
- [ ] **Check:** take the stock moving jaw (LIB-0003) off the gripper servo's horn: its 4 horn screws are not reused; the horn and its centre screw stay on the servo. Tool: a screwdriver for the stock screws. Check: horn and centre screw still on the servo.
- [ ] **Check:** take the gripper STS3215 out of the stock body (follower LIB-0005), its cable may stay plugged in: keep 2 of its 4 servo screws. Tool: a screwdriver for the stock servo screws. Check: 2 servo screws kept for step 2; the servo is free for the pocket test-fit below.
#### GRIP-0189 hub-horn-sts3215-a1 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** an M3×10 screw through each of the four Ø3.4 hub holes. Tool: fingers. Check: each head sits down in its counterbore; the D4 shaft has no blob.
#### GRIP-0187 frame-four-bar-so101 ×1
- [ ] **Clean up:** brim off; deburr the D4 bearing bore and the idler posts' bed-side edges. Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** the hub's D4 shaft (GRIP-0189) in the frame bearing, and each idler GRIP-0194 over its post; then apart again. Tool: fingers. Check: both turn freely by hand with no wobble you can see.
#### GRIP-0313 housing-so101-strandbeest ×1
- [ ] **Clean up:** brim off, then deburr the bed face (bulkhead front) edges, the bed-side ends of the servo-screw counterbores and tab-screw holes (lead-in drawn) and the roll recess rim. Tool: flush cutter, deburring knife. Check: the housing stands flat on its bulkhead front and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** the gripper STS3215 (horn on, hub off) slid into the pocket from the rear, horn through the D24 bore, then out again. Tool: fingers. Check: it slides in by hand to the bulkhead without forcing the end walls; the horn turns freely in the bore.
- [ ] **Test-fit:** an M3 screw through each roll hole and the 2 tab holes; a 2.5 mm hex key down each of the 2 access bores on the bulkhead top. Tool: 2.5 mm hex key. Check: the screws pass by hand; the key reaches the counterbore floor of the roll holes under the bulkhead.
- [ ] **Test-fit:** the housing's roll recess over the wrist-roll horn (or the GRIP-0002 boss). Tool: fingers. Check: it sits down flat with no rocking.
#### GRIP-0188 top-plate-four-bar-so101 ×1
- [ ] **Clean up:** brim off; deburr the bed-side edges of the 7 barb holes. Tool: flush cutter, deburring knife. Check: a barb pin's shank enters each hole by hand.
#### GRIP-0190 gear-crank-a1-z33-pegs ×1
- [ ] **Clean up:** brim off; deburr the teeth's bed-side edges (elephant foot) and the bore. Tool: flush cutter, deburring knife. Check: it meshes with an idler GRIP-0194 by hand over a full turn without catching.
#### GRIP-0191 gear-crank-b1-z33 ×1
- [ ] **Clean up:** brim off; deburr the teeth's bed-side edges (elephant foot) and the bore. Tool: flush cutter, deburring knife. Check: it meshes with an idler GRIP-0194 by hand over a full turn without catching.
#### GRIP-0192 gear-crank-a2-z33 ×1
- [ ] **Clean up:** brim off; deburr the teeth's bed-side edges (elephant foot) and the bore. Tool: flush cutter, deburring knife. Check: it meshes with an idler GRIP-0194 by hand over a full turn without catching.
#### GRIP-0193 gear-crank-b2-z33 ×1
- [ ] **Clean up:** brim off; deburr the teeth's bed-side edges (elephant foot) and the bore. Tool: flush cutter, deburring knife. Check: it meshes with an idler GRIP-0194 by hand over a full turn without catching.
#### GRIP-0194 gear-idler-z19-post ×2
- [ ] **Clean up:** brim off; deburr the teeth and the bore. Tool: flush cutter, deburring knife. Check: it turns freely on a frame post.
#### GRIP-0195 coupler-eccentric-so101 ×4
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** each coupler ring over a crank's eccentric boss, then off. Tool: fingers. Check: the ring turns freely on the boss.
#### GRIP-0196 rocker-q-b-so101 ×4
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0197 jaw-four-bar-so101 ×2
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0198 shaft-crank-d4-double-d ×3
- [ ] **Test-fit:** each double-D shaft into a crank gear's double-D bore, then out; barb prongs whole. Tool: fingers. Check: it slides in by hand with no turning play; both prongs spring back.
#### GRIP-0120 snap-pin-2f-q-column ×4
- [ ] **Check:** snap pins lying on a flat: barb prongs whole, slot open, flats clean. Tool: deburring knife. Check: both prongs spring back when squeezed.
#### GRIP-0139 snap-pin-2f-idler-cap ×2
- [ ] **Check:** cap snap pins: barb prongs whole, slot open. Tool: deburring knife. Check: both prongs spring back when squeezed.
#### GRIP-0121 pin-press-head-b ×4
- [ ] **Check:** press pins: shank clean, head round. Tool: deburring knife. Check: the shank starts by hand into a coupler's press hole.
#### GRIP-0122 pin-press-head-p ×4
- [ ] **Check:** press pins: shank clean, head round. Tool: deburring knife. Check: the shank starts by hand into a coupler's press hole.
#### Screws and nuts (fasteners.json)
- [ ] **Lay out:** count them out: 4 × M3×10 (hub), 2 × M3×14 + 2 nuts (frame tab on the housing wing); from the stock gripper you take apart: its 4 roll-horn screws (M3×6) and 2 of its 4 servo screws; for the tester 4 × M3×8. Check: 6 bought screws, 2 nuts and 6 stock screws on the sheet.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9038_assy-strandbeest-so101-housing_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
| Step | Picture |
|---|---|
| 0. **Preparation (mise en place).** Before step 1 do the step-0 checklist above: clean up all 17 printed part types (brims, supports, deburr); test-fit GRIP-0189, GRIP-0187, GRIP-0313, GRIP-0195, GRIP-0198; then lay every part out (on the sorting sheet where there is one). | ![0](docs/build/step0_prep.png) |
<!-- prep:end -->

| Step | Picture |
|---|---|
| 1. The stock gripper is already off the wrist and apart, and the roll horn is marked (step 0, "SO-101" group: arm powered off). Put the housing (GRIP-0313) on the roll horn, the horn disc in the recess, turned so the bulkhead (and later the gripper servo's horn) faces the mark, the way the stock gripper servo's horn did, jaws pointing away from the arm (4 positions fit the screws; NEEDS CHECK on the arm that this one keeps your roll calibration). Screw it on with the 4 stock M3×6: the 2 on the open pocket's side (−Z, away from the top plate) straight in from the open pocket, the 2 under the bulkhead down through the 2 access bores in its top face. | ![1](docs/build/step1_housing-on-wrist.png) |
| 1b. Or, on the gripper tester: the same, onto the GRIP-0002 adapter boss, with 4 × M3×8 into its inserts. | ![1b](docs/build/step1b_housing-on-tester.png) |
| 2. Slide the gripper STS3215 (horn on, cable plugged in) into the pocket from the rear, horn first through the Ø24 bore, until its top face is against the bulkhead. Screw it with 2 stock servo screws from the front face into its far-end holes, at the bottom of the two Ø4.4 counterbores (about 9.6 deep). **Warning:** both counterbores open into the roll-screw access bore beside them (gen_v9b: the Ø4.4 counterbores at M x 7.04 overlap the Ø6.5 access bore at M (4.95, −4.95); worked out from the constants, not looked at in the model): hold the screw on a magnetised screwdriver or in tweezers so it cannot drop in. **Tools:** a screwdriver for the stock M2 servo screws, shaft under Ø4.4 and at least 12 mm long (drive type NOT CHECKED) | ![2](docs/build/step2_servo.png) |
| 3. Screw the hub (GRIP-0189) onto the horn through the bore with 4 × M3×10, the horn disc in the hub's recess. | ![3](docs/build/step3_hub.png) |
| 4. Bench: frame base down; idlers on their posts, counterbore up (+Z: the cap pin's head seats in it), cap pins down through them until the barbs click under the base. | ![4](docs/build/step4_idlers.png) |
| 5. Cranks B1, A2, B2 on the base, their shafts (GRIP-0198) pushed up (+Z) from below through base and crank; crank A1 just laid on its bearing. Mesh them with the idlers so that every eccentric boss points to +X (toward the jaw tips) and each crank's debossed letter (A1, B1, A2, B2) sits on the −X side of its shaft (gen_v9 `JP`: every boss centre 5.25 on +X of its crank centre at the build pose, the letter 8.0 on the opposite side). Each crank has its own tooth phase: they are not interchangeable. | ![5](docs/build/step5_cranks.png) |
| 6. The 4 Q column pins (GRIP-0120) in from below (+Z). | ![6](docs/build/step6_column-pins.png) |
| 7. Couplers: ring over each boss (finger 2's are the same part, flipped). | ![7](docs/build/step7_couplers.png) |
| 8. Rockers on the Q journals; press the B pins through rocker into coupler. | ![8](docs/build/step8_rockers.png) |
| 9. Jaws; press the P pins through jaw into coupler (hole at leg A, slot at leg B). **Check** before the top plate (its 7 barbs are hard to undo): turn crank B1 one full turn by hand: both jaws stay parallel, nothing binds, and at the start the four bosses point to +X together. If not, correct that crank's mesh now, before the plate. | ![9](docs/build/step9_jaws.png) |
| 10. Top plate down (−Z) over the 7 barbs (3 shafts, 4 Q pins) until they click. | ![10](docs/build/step10_top-plate.png) |
| 11. Offer the module onto the hub (module down, −Z): the hub's D4 shaft through the frame bearing and crank A1; centre crank A1 over the hole, lower the module until the hub's shaft touches A1, turn crank A1 (or move the jaws) by hand, servo off, until the shaft's flats line up and it slides in, then on until the two pegs drop into A1; press until the barb clicks above the top plate. **Warning:** support the back of the servo and the housing (not the arm) with your other hand while you press: the press pushes the servo toward the open rear of the pocket, and only 2 M2 screws at its far end hold it. The frame base now rests on the bulkhead front and its tab on the housing wing: screw the tab to the wing with 2 × M3×14, nuts on the wing's back face. | ![11](docs/build/step11_module-on.png) |

**Check:** with the servo off, move the jaws by hand through a full crank turn: nothing binds and both jaws stay parallel. Then calibrate the LeRobot gripper range to about 211° (fully open → end of the pull) and set its current limit low. Roll the wrist a full turn by hand: nothing touches the wrist bracket.

## Not checked

- **Everything printed: NEEDS PRINT TEST** (servo fit in the pocket with 0.15 per side at the end walls and 0.05 drawn on the bulkhead and floor, the roll recess over the horn and over GRIP-0002, the Ø2.2 servo-screw holes for the stock self-tapping screws, the 6 mm wing under the tab screws).
- Which way round the stock body sits on the roll horn: v9b keeps the stock body's axes (jaws along +Z, servo along Y, same 45° screw pattern), taken from the vendor STEPs (LIB-0005 / LIB-0006 / LIB-0009 placement as in `articulated_finger/tools/handv5.py`), not from a real arm. Check on the arm before tightening (step 1).
- The stock screw sizes (roll horn M3×6, servo screws M2 self-tapping): taken from the SO-101 kit as the stock body uses them; **NEEDS CHECK** against your kit.
- Servo retention: only 2 screws hold the servo in the housing (the stock body has 4); at the horn end it is held through horn → hub → crank A1 → frame → wing. Loads from pulling a plug go into the bulkhead. **NEEDS PRINT TEST** under load.
- The servo cable route out of the open rear of the pocket on the arm and on the tester (no cable model; the connector is at the servo's rear-boss end, open space there).
- Hub, gears and shafts under servo torque, ring friction: as v9 (set a low current limit, grease the rings).
- v9's own servo placement (see "What changed"): not fixed here; v9 is left untouched.
