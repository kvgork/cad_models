# v4a: wave on a yoke (GRIP-9023)

X1, CAD-checked, not printed yet. **NEEDS PRINT TEST.** Siblings: [v4b_wave-knuckle](../v4b_wave-knuckle/README.md), [v4c_wave-turntable](../v4c_wave-turntable/README.md).

[v3](../v3_inner-links/README.md)'s inner-link finger that can also **wave side to side ±20°**. The whole v3 base above the dovetail (servo cradle, horn, MCP cheeks) becomes a **yoke** that tilts on an X axis at z 46.5, between the servo top and the knuckle. The curl drive tilts with it, so curl and wave are independent: the curl is exactly v3's at any wave angle. Every curl part is v3's (same part numbers).

**Hand first:** push the lever on top of the cradle sideways to wave, and push the horn pad behind the base to curl. **Servo later:** the SCS0009 replaces the dummy in the cradle (curl); a second servo would drive the yoke (wave).

| As built (from −Y) | Wave −20°, horn 60° (from +X) | Wave +20°, horn 60° (from +X) |
|---|---|---|
| ![done](docs/build/done_front.png) | ![-20](docs/build/wave-20.png) | ![+20](docs/build/wave20.png) |

## How it moves

- **Wave axis:** X axis through y 0, z 46.5. The curl drive fills the centre layers behind the knuckle: horn pad r ≤ 25, rod, and the proximal's lever r ≤ 15.8. So the axis has two bearings:
  - a palm stub axle (GRIP-0175) pressed into a narrow frame post (|y| ≤ 3.5, so the flexed proximal, tilted, passes beside it), turning in the yoke's palm wall;
  - a rear axle (GRIP-0176) behind the horn pad, pressed into the frame's rear tower, turning in the yoke's **rear leg**.
- **Yoke:** v3's base cut at z 10.05, plus:
  - a **tail** in the −Y cheek layer and beyond (y −18 … −5.95, outside every link) from the back of the cradle to the rear leg;
  - the **rear leg** (x 26.5 … 31), standing on the print bed;
  - the **hand lever** up from the cradle top on the −Y back wall, 33 mm above the axis.
- **Stops ±20°:** the rear leg's foot swings in a window of the frame's stop block. The window is the union of the leg's section at 1° steps over ±20° (one hull of the two end positions bulges past the stops). At ±20° the leg's side meets the window end. No separate stop part.
- **Frame:** GRIP-0002 dovetail (numbers checked), centred at y 0, 9.2 mm lower than v3's, so the finger stands 9.2 mm higher. It carries the palm post, a rear deck under the tail and horn pad, the stop block and the rear tower. Everything past the dovetail head sits on 45° undersides that start 0.2 above the tester rails, so it prints dovetail down.

## Spec

| Item | Value |
|---|---|
| Wave | ±20° (user), axis X at z 46.5. Fingertip moves ±36 mm sideways. |
| Curl | v3's: horn 0 → 98.4° gives MCP 85.8°, PIP 78.7°, DIP 70.1° at wave −20, 0 and +20 alike. Horn range −2.29 … 106.47° (v3's stops). |
| Axles | Printed Ø4 with two flats (0.25 deep, normals ±Y). Press holes Ø4.1 in the frame (CLAUDE.md: pin + 0.1; glue if loose); turning holes Ø4.3 in the yoke (0.15 per side). All horizontal teardrops with the point cut flat at the circle top, so the walls above stay ≥ 1.85. Palm 9.2 long (press length 5.6), rear 10.3 (press length 5.7). |
| Height | Finger 9.2 mm higher than v3 on the tester; frame + yoke 57 mm long (X). |
| Clearances | Moving part to fixed part 0.4 (0.3 between the leg and the tower faces, which only slide past each other). |

## Checks (`python3 articulated_finger/tools/verify_v4.py a`, 10/10 PASS)

| Check | Result |
|---|---|
| no feature errors or warnings; dovetail numbers == GRIP-0002; joints solve, nothing floating | PASS |
| curl at wave −20 / 0 / +20 (horn driven over 98.4°) == model | PASS, max error 0.002° |
| wave range to first contact (find_limits, all parts) at horn 0 and at full curl == ±20 | PASS, −19.99 … +19.98 (leg in its window) |
| horn range to first contact at wave ±20 == v3 | PASS, −2.29 … 106.47° |
| 9 poses (wave −19.5 / 0 / 19.5 × horn 0 / half / full): clearance + exact interference | PASS, nothing below 0.05 except pin mouths (exact interference empty) |
| drive the wave to ±30 | PASS, stops at ±20 |

Printability: the plate slices with no Bambu warning, and `tools/islands.py` finds no floating region in the yoke or the frame. A first frame had a "floating cantilever": the stop block's wings started at x 26 with nothing under them. The rear deck now runs as wide as the stop block from over the dovetail head back.

## Parts

Part sizes (overall, from the STL, model frame). Every part not listed here is v3's; see [v3's table](../v3_inner-links/README.md#parts).

| Part | Name | Size x × y × z (mm) | Key dimension |
|---|---|---|---|
| GRIP-0173 | yoke-finger-wave | 41.0 × 40.6 × 69.9 | palm axle hole x −10 … −6.6, rear axle hole x 26.5 … 31, both at z 46.5 (36.6 apart, centres) |
| GRIP-0174 | frame-finger-wave-yoke | 57.0 × 39.4 × 59.7 | press holes in post (x −16 … −10.4) and tower (x 31.3 … 37); dovetail 40 long |
| GRIP-0175 | axle-2f-wave-palm | 9.2 × 3.5 × 4.0 | Ø4 × 9.2 |
| GRIP-0176 | axle-2f-wave-rear | 10.3 × 3.5 × 4.0 | Ø4 × 10.3 |

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**24 prints from 16 STL files.** Quantities counted from the assembly `cad/GRIP-9023_assy-finger-wave-yoke.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0161_phalanx-proximal-inner_X1.stl` | PHALANX, PROXIMAL 45, TWIN TONGUES + CHEEKS, INNER LINK SLOTS, MCP LEVER, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0162_phalanx-middle-inner_X1.stl` | PHALANX, MIDDLE 25, TWIN TONGUES + CHEEKS, INNER LINK SLOTS, M1 PIVOT, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0163_phalanx-distal-inner_X1.stl` | PHALANX, DISTAL 22, TWIN TONGUES, ROUND TIP, D1 PIVOT, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0164_link-pip-inner_X1.stl` | LINK, INNER, B0 TO M1 (PIP FOLLOWS MCP), 2.4 THICK, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0165_link-dip-inner_X1.stl` | LINK, INNER, P1 TO D1 (DIP FOLLOWS PIP), 2.4 THICK, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0166_rod-push-inner_X1.stl` | ROD, PUSH, INNER, HORN TO MCP LEVER, 2.4 THICK, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0167_horn-inner-scs0009_X1.stl` | HORN, CENTRE LAYER, ON SCS0009 SPLINE OR DUMMY STUB, BACK HAND PAD | PETG, FDM |
| 1 | `GRIP-0168_dummy-servo-scs0009-v3_X1.stl` | DUMMY, SCS0009 ENVELOPE (-Y CRADLE), D3.7 STUB, HAND OPERATION BEARING FOR THE HORN | PETG, FDM |
| 6 | `GRIP-0169_pin-2f-knuckle-stub_X1.stl` | PIN, PRINTED, D3.1 X 5.95, 2 FLATS, PRESS IN TONGUE, TURNS IN CHEEK | PETG, FDM |
| 3 | `GRIP-0170_pin-2f-tongue-pivot_X1.stl` | PIN, PRINTED, D3.1 X 11.2, 2 FLATS, PRESS IN TWIN TONGUES (M1, D1, L) | PETG, FDM |
| 2 | `GRIP-0171_pin-2f-cheek-pivot_X1.stl` | PIN, PRINTED, D3.1 X 17.8, 2 FLATS, PRESS IN -Y CHEEK (B0, P1) | PETG, FDM |
| 1 | `GRIP-0172_pin-2f-horn-rod_X1.stl` | PIN, PRINTED, D3.1, HEAD D5.5, 2 FLATS, PRESS IN HORN, ROD TURNS ON IT | PETG, FDM |
| 1 | `GRIP-0173_yoke-finger-wave_X1.stl` | YOKE, ARTICULATED FINGER V4A, V3 BASE ABOVE THE DOVETAIL (SCS0009 CRADLE, MCP CHEEKS), REAR LEG + TAIL, HAND LEVER | PETG, FDM |
| 1 | `GRIP-0174_frame-finger-wave-yoke_X1.stl` | FRAME, ARTICULATED FINGER V4A, GRIP-0002 DOVETAIL, PALM POST, REAR TOWER, WAVE STOP WINDOW | PETG, FDM |
| 1 | `GRIP-0175_axle-2f-wave-palm_X1.stl` | AXLE, PRINTED, D4 X 9.2, 2 FLATS, PALM WAVE BEARING, PRESS IN FRAME POST | PETG, FDM |
| 1 | `GRIP-0176_axle-2f-wave-rear_X1.stl` | AXLE, PRINTED, D4 X 10.3, 2 FLATS, REAR WAVE BEARING, PRESS IN FRAME TOWER | PETG, FDM |
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No screws for the hand stage: the wave axles are printed D4 pins pressed into the frame (D4.1 hole, glue if loose) and turning in the yoke (D4.3). No screws for the hand stage: every joint and pivot uses a printed D3.1 pin (pressed into a D3.2 hole, turning in a D3.4 hole; glue a press fit that is loose), and the dummy servo is a 0.1-per-side slide fit in the cradle. Optional: one M2 screw with a washer holds the horn on the dummy's stub (D1.6 pilot) or, at the servo stage, on the spline; its head sits on the horn's +Y face in layer B, 7 mm from the rod. Servo stage: the SCS0009 comes with its tab screws.

**Shopping list**

| Qty | Item |
|---|---|
| ~1 | M2 washer |
| ~1 | M2×6 pan head screw (NEEDS CHECK) |
| 2 | M2×6 self-tapping screw (supplied with the SCS0009) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| ~1 | M2×6 pan head screw (NEEDS CHECK) + M2 washer | optional: horn onto the dummy stub (hand) or the SCS0009 spline (servo), from +Y |
| 2 | M2×6 self-tapping screw (supplied with the SCS0009) | servo stage only: SCS0009 tabs into the cradle face (Ø1.6 pilot holes) |
<!-- fasteners:end -->

## Print plate

`exports/plates/GRIP-9023_assy-finger-wave-yoke_plate1-petg_X1.3mf` holds all 24 parts on one PETG plate (X2D, Textured PEI). Bambu Studio estimates **~49 g, ~129 min**, and its slice gave no warnings. Orientation (`print_orient.json`): yoke bottom down (rear leg on the bed beside the plinth, tail on a 45° underside), frame dovetail down, axles and pins on a flat, the rest as v3. The yoke and frame are tall: the plate gives them brim room.

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9023_assy-finger-wave-yoke_sort-sheet_A4.pdf](docs/GRIP-9023_assy-finger-wave-yoke_sort-sheet_A4.pdf). Press fits: push straight with a flat tool or a small vice; a loose one gets a drop of CA glue on the press end.

[![Sorting sheet](docs/GRIP-9023_assy-finger-wave-yoke_sort-sheet_A4_p1.png)](docs/GRIP-9023_assy-finger-wave-yoke_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 % and lay each part on its outline before you start).*

**Directions** (every picture shows them in its bottom-left corner, seen from the same side as the picture: red +X, green +Y, blue +Z):
- **+Z** is up: the frame stands dovetail down.
- **+X** is the back of the finger (the frame's rear tower and stop block, later the horn pad); **−X** is the palm side (the narrow palm post).
- **+Y** is the open side of the yoke's servo cradle: the dummy servo, the horn and the long pins go in from there. The cradle's closed wall and the hand lever are on −Y.

Each picture colours the parts that step adds and names them on the right (part number, name, which one). Arrows show which way a part is pushed. Grey parts are already in place.

**Parts per step** (all printed; quantities as the print list):

| Step | Parts |
|---|---|
| 1 | GRIP-0174 frame |
| 2 | GRIP-0173 yoke, GRIP-0175 palm axle, GRIP-0176 rear axle |
| 3 | GRIP-0168 dummy servo |
| 4a, 4b | GRIP-0161 proximal, GRIP-0166 push rod, 1 × GRIP-0170 tongue pin (L), 2 × GRIP-0169 stub pin (MCP) |
| 5a, 5b | GRIP-0162 middle, GRIP-0164 PIP link, 1 × GRIP-0170 tongue pin (M1), 2 × GRIP-0169 stub pin (PIP) |
| 6a, 6b | GRIP-0163 distal, GRIP-0165 DIP link, 1 × GRIP-0170 tongue pin (D1), 2 × GRIP-0169 stub pin (DIP) |
| 7 | 1 × GRIP-0171 long cheek pin (P1) |
| 8 | 1 × GRIP-0171 long cheek pin (B0) |
| 9 | GRIP-0167 horn |
| 10 | GRIP-0172 headed pin (H) |

The pins look alike; tell them apart by length (sorting sheet): stub pin GRIP-0169 5.95 mm, tongue pin GRIP-0170 11.2 mm, long cheek pin GRIP-0171 17.8 mm, and GRIP-0172 has a head. The two wave axles are thicker (Ø4): palm axle GRIP-0175 9.2 mm, rear axle GRIP-0176 10.3 mm.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Older build plan without metal hardware: only supports, deburring and the pin fits. Do this to the loose parts before step 1, so a tight pin shows up now and not halfway through the build.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Drill bits of the drawn hole size, turned by hand in a pin vise (never a power drill): cleaning a tight printed hole; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0161 phalanx-proximal-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0162 phalanx-middle-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0163 phalanx-distal-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0164 link-pip-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0165 link-dip-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0166 rod-push-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0167 horn-inner-scs0009 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0168 dummy-servo-scs0009-v3 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0169 pin-2f-knuckle-stub ×6
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### GRIP-0170 pin-2f-tongue-pivot ×3
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### GRIP-0171 pin-2f-cheek-pivot ×2
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### GRIP-0172 pin-2f-horn-rod ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### GRIP-0173 yoke-finger-wave ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0174 frame-finger-wave-yoke ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0175 axle-2f-wave-palm ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### GRIP-0176 axle-2f-wave-rear ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9023_assy-finger-wave-yoke_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
| Step | Picture |
|---|---|
| **Step 0: Preparation (mise en place).** Before step 1 do the step-0 checklist above: clean up all 16 printed part types (brims, supports, deburr); test-fit GRIP-0169, GRIP-0170, GRIP-0171, GRIP-0172, GRIP-0175, GRIP-0176; then lay every part out (on the sorting sheet where there is one). | ![0](docs/build/step0_prep.png) |
<!-- prep:end -->

| Step | Picture |
|---|---|
| **1. Frame.** Put the frame GRIP-0174 on the tester dovetail (or flat on the bench), dovetail down. | ![1](docs/build/step1_frame.png) |
| **2. Yoke and axles.** Lower the yoke GRIP-0173 onto the frame from above (toward −Z), hand lever up: its rear leg (the foot at the back, +X) goes down into the window of the frame's stop block, in front of the rear tower, and its palm wall sits behind the palm post. Line up the holes, then press the palm axle GRIP-0175 (the shorter one) in from the palm side (−X, pushing toward +X) through the palm post into the yoke, and the rear axle GRIP-0176 in from the back (+X, pushing toward −X) through the rear tower into the rear leg. The yoke now tilts ±20° to the sides (±Y). | ![2](docs/build/step2_yoke.png) |
| **3. Dummy servo.** Slide the dummy servo GRIP-0168 into the yoke's cradle from the +Y side, moving it toward −Y, its round stub first, until it sits on the cradle face. | ![3](docs/build/step3_dummy.png) |
| **4a. Proximal on the bench.** Hold the proximal GRIP-0161. Put the push rod GRIP-0166's top hole between the two tongues of the proximal's lever (the lower end of the proximal) and press a tongue pin GRIP-0170 (the L pin) through tongues and rod, pushing toward −Y. The rod hangs from the lever. | ![4a](docs/build/step4a_proximal-bench.png) |
| **4b. Proximal into the yoke.** Lower the proximal (with the rod hanging down) toward −Z between the two round cheeks on top of the yoke GRIP-0173, the rod going down behind the dummy servo (+X side). Line up the holes and press a stub pin GRIP-0169 in from the +Y side (toward −Y) and a second one from the −Y side (toward +Y), each through the cheek into the proximal's tongue. | ![4b](docs/build/step4b_proximal.png) |
| **5a. Middle on the bench.** Put the PIP link GRIP-0164's top hole between the middle GRIP-0162's two lower tongues and press a tongue pin GRIP-0170 (M1) through, pushing toward −Y. | ![5a](docs/build/step5a_middle-bench.png) |
| **5b. Middle onto the proximal.** Set the middle (toward −Z) into the fork at the top of the proximal, the PIP link running down inside the proximal. Press two stub pins GRIP-0169 in, one from +Y and one from −Y. | ![5b](docs/build/step5b_middle.png) |
| **6a. Distal on the bench.** Put the DIP link GRIP-0165's top hole between the distal GRIP-0163's tongues and press a tongue pin GRIP-0170 (D1) through, pushing toward −Y. | ![6a](docs/build/step6a_distal-bench.png) |
| **6b. Distal onto the middle.** Set the distal (toward −Z) into the middle's fork, the DIP link running down inside the middle. Press two stub pins GRIP-0169 in, one from +Y and one from −Y. | ![6b](docs/build/step6b_distal.png) |
| **7. P1 pin.** Bend the finger a little until the DIP link's lower hole shows through the curved slots in the middle's tongues. Push a long cheek pin GRIP-0171 in from +Y (toward −Y) through the proximal's +Y cheek, the slots and the link, and press it into the proximal's −Y cheek. | ![7](docs/build/step7_p1-pin.png) |
| **8. B0 pin.** In the same way, line up the PIP link's lower hole with the curved slots in the proximal's tongues and push the second long cheek pin GRIP-0171 in from +Y (toward −Y) through the yoke's +Y cheek, the slots and the link; press it into the yoke's −Y cheek. | ![8](docs/build/step8_b0-pin.png) |
| **9. Horn.** Push the horn GRIP-0167 onto the dummy servo's stub from +Y (toward −Y), its pad pointing back (+X), behind the yoke. Turn it until its H hole lines up with the push rod's bottom hole. | ![9](docs/build/step9_horn.png) |
| **10. H pin.** Press the headed pin GRIP-0172 in from +Y (toward −Y) through the push rod's bottom hole into the horn; the head stays on the +Y side. | ![10](docs/build/step10_h-pin.png) |
| **11. Done.** Push the hand lever on top of the cradle sideways (±Y) to wave: the yoke's rear leg stops in its window at ±20°. Push the horn pad behind the yoke (+X side) up to curl the finger; all three joints move together. | ![11](docs/build/step11_done.png) |

## Not checked

- Strength of the tail, the rear leg and the lever under a hand load; the stops take that load at the leg's foot.
- The axle fits (Ø4 in Ø4.1 / Ø4.3 horizontal holes) and the slide of the leg past the tower (0.3): **NEEDS PRINT TEST**.
- The servo stage (the real SCS0009 and its cable, a wave servo).
