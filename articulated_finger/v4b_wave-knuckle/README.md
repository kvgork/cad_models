# v4b: wave in a 2-axis knuckle (GRIP-9024)

X1, CAD-checked, not printed yet. **NEEDS PRINT TEST.** Siblings: [v4a_wave-yoke](../v4a_wave-yoke/README.md), [v4c_wave-turntable](../v4c_wave-turntable/README.md).

[v3](../v3_inner-links/README.md)'s inner-link finger that can also **wave side to side ±20°**. Only a **knuckle block** (MCP cheeks, B0 pivot, extension stop) tilts, on an X axis at z 46.5. The servo, the dummy and the horn stay on the fixed frame, so at the servo stage neither servo rides on the other. The rod crosses the wave joint, which makes this the hardest of the three: it is the redesign of the mechanism study, which clashed (user 2026-11-29: "Redesign for full ±20").

**Hand first:** push the handle on the rear boss sideways to wave. Curl with the **hand lever on the +Y side** (on the horn's shaft): push its knob up. **Servo later:** the SCS0009 replaces the dummy; the lever can stay on.

| As built (from −Y) | Wave −20°, horn 60° (from +X) | Wave +20°, horn 60° (from +X) |
|---|---|---|
| ![done](docs/build/done_front.png) | ![-20](docs/build/wave-20.png) | ![+20](docs/build/wave20.png) |

## What changed from the study, and why

| Study problem | Fix |
|---|---|
| The rod sat in layer B (y 1.45): wave changed the curl by up to 4.9° MCP, one way more than the other. | **Rod on the centre plane** (y −1.5 … 1.5). Rotating L about the wave axis then changes the H–L length by 2 (z_w − z_H)(z_L − z_w)(1 − cos w): even in w and < 0.25 mm. CAD: MCP 85.8 → 87.1° at full horn at wave ±20, the same both ways. |
| The rod tilts (up to 17.5° against the horn, 16.2° against the proximal) and hit the tongues and the horn. | **Hourglass bores**, a printed ball joint on a straight pin, flared to 21°. The rod is 3.0 thick: tilted, its boss reaches 2.42 off centre, inside the tongues (2.95) and the horn face (2.75). The proximal's rod slot runs through the whole centre zone (new GRIP-0182). |
| The horn arm sat beside the rod. | **Servo, dummy and horn moved 2.5 toward −Y**: horn layer −5.65 … −2.75 (hub and arm one slab, prints flat). The horn's H boss is now the rod's size (r 3.4). |
| The horn's hand pad sat under the tilting rod at full curl. | **No pad.** The horn has a shaft out to +Y (Ø7, clear of the rod by 1.0) with a hex. A separate **hand lever** (GRIP-0185) presses onto the hex outside the finger. |
| The knuckle's tail arms floated in the air in print, and the −Y one would swing into the moved horn. | The tail runs in the **+Y cheek layer** (y 6.3 … 9.3) to a rear boss. Everything starts on the knuckle's bed plane (z 43.2), so it prints bottom down. The −Y back post moved behind the horn's reach (x 13 … 16.5), plus a thin outer post. The −Y cheek's inner bottom edge has a 1.5 chamfer, so tilted it stays out of the horn layer. |
| **Knuckle X1 failed in print twice (user 2026-11-29).** Its handle was a 3.5 × 6 column 30 mm tall on a 4.5 wide boss, tied to the cheeks only by the 3 × 7.3 tail. | **GRIP-0181 X2**, same interfaces (axle holes, handle faces at the ears, tail layer), material added only where nothing moves: rear boss and handle grow toward −X to x 23 (handle 7.5 × 6 instead of 3.5 × 6, boss 8 × 13.8 on the bed instead of 4.5 × 13.8); the +Y cheek disc, which stood on a sliver (x −1 … 0 at z 52.5), now stands on the base wall grown up under it (x −2.5 … 10, from the bed to 1 mm under the MCP pin hole); the whole +Y side (tail, that wall, boss, web) is one even 3.05 wall in the cheek's own layer (y 5.95 … 9.0, X1's tail was 6.3 … 9.3), flush with the disc; from x 10 the tail rises from z 50.5 to 57 into a deep beam; a web joins tail and handle above the boss. Volume 4038 → 5678 mm³; outer size unchanged. Clearances to every other part read as X1 at the 9 check poses (closest 0.18 to the frame = handle 0.5° before its ear stop), except the H pin head at wave +19.5 / full curl: 0.26 (X1 0.59). **NEEDS PRINT TEST.** |
| The slot plate stopped the handle but closed over it. | Two **ears** on the rear tower with an open slot: the knuckle drops in from above, and the handle's sides meet the ears' top edges at ±20°. |

## Spec

| Item | Value |
|---|---|
| Wave | ±20° (user), axis X at z 46.5. Fingertip moves ±36 mm sideways. |
| Curl | Horn 0 → 98.4°: MCP / PIP / DIP 85.8 / 78.7 / 70.1° at wave 0; 87.1 / 80.6 / 71.9° at wave ±20 (model `gen_v4.b_solve`, matched by the CAD within 0.002°). |
| Horn range | Joint limits −2.29 … 104.5°. With the wave the finger's own stops move a little: straight stop at horn −4.18 at wave ±20, curled stop (P1 at its slot end) at 104.66. The finger joints' limits cover the coupled range. |
| Axles | GRIP-0175 / GRIP-0176 as v4a: palm stub axle in a narrow frame post, rear axle in the rear tower behind the horn. |
| Rod | 3.0 thick, Ø6.8 bosses, pin to pin 25.31 (as v3). Hourglass bores Ø3.4 at the waist, Ø4.55 at the faces. |
| Frame | v3's base with the servo 2.5 further −Y and the knuckle cut away above z 39.7, plus palm post, rear arm, rear tower and ears. The dovetail is v3's (GRIP-0002 numbers checked); everything past the head is on 45° undersides. |

## Checks (`python3 articulated_finger/tools/verify_v4.py b`, 10/10 PASS)

| Check | Result |
|---|---|
| no feature errors or warnings; dovetail numbers == GRIP-0002; joints solve (2 ball joints), nothing floating | PASS |
| curl at wave −20 / 0 / +20 == model (`b_solve`, rod with ball ends across the wave joint) | PASS, max error 0.002° |
| wave range to first contact at horn 0 and at full curl == ±20 | PASS, −19.99 … +19.98 / −19.95 … +19.94 (handle on the ears) |
| horn range at wave ±20: stopped by the finger's own stops, at or past the joint limits | PASS, −4.18 … 104.66° (proximal spur on the knuckle / P1 pin in the middle) |
| 9 poses: clearance + exact interference | PASS, nothing below 0.05 except pin mouths and the lever's hex seat (exact interference empty) |
| drive the wave to ±30 | PASS, stops at ±20 |

Printability: the plate slices with no Bambu warning; `tools/islands.py` finds no floating region in the new parts. The knuckle first got a "floating cantilever": the cheek chamfer started at x 0, which left the strip in front of it held at one end. The chamfer now starts at the palm post.

## Parts

Part sizes (overall, from the STL, model frame). Parts not listed are v3's; see [v3's table](../v3_inner-links/README.md#parts).

| Part | Name | Size x × y × z (mm) | Key dimension |
|---|---|---|---|
| GRIP-0180 | frame-finger-wave-knuckle | 57.0 × 46.5 × 65.0 | press holes in post (x −16 … −10.4) and tower (x 31.3 … 37) at z 46.5; ears' slot ±9.93 |
| GRIP-0181 | knuckle-finger-wave | 41.0 × 18.3 × 36.8 | palm and rear axle holes at z 46.5 (bottom 43.2); MCP at 60.5 |
| GRIP-0182 | phalanx-proximal-wave | 19.6 × 18.0 × 65.7 | as GRIP-0161, rod slot through the centre zone |
| GRIP-0183 | rod-push-wave | 7.8 × 3.0 × 32.1 | pin to pin 25.31, 3.0 thick |
| GRIP-0184 | horn-wave-scs0009 | 14.9 × 20.2 × 16.3 | spline bore to H 10.95; hex AF 6 |
| GRIP-0185 | lever-curl-hand | 17.8 × 10.4 × 19.5 | hex hole AF 6.1 to knob 13 |
| GRIP-0186 | pin-2f-horn-rod-wave | 2.6 × 9.9 × 5.5 | Ø3.1 × 8.4 + head Ø5.5 × 1.5 |
| GRIP-0175 / 0176 | axles | as v4a | Ø4 × 9.2 / 10.3 |

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**25 prints from 17 STL files.** Quantities counted from the assembly `cad/GRIP-9024_assy-finger-wave-knuckle.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0162_phalanx-middle-inner_X1.stl` | PHALANX, MIDDLE 25, TWIN TONGUES + CHEEKS, INNER LINK SLOTS, M1 PIVOT, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0163_phalanx-distal-inner_X1.stl` | PHALANX, DISTAL 22, TWIN TONGUES, ROUND TIP, D1 PIVOT, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0164_link-pip-inner_X1.stl` | LINK, INNER, B0 TO M1 (PIP FOLLOWS MCP), 2.4 THICK, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0165_link-dip-inner_X1.stl` | LINK, INNER, P1 TO D1 (DIP FOLLOWS PIP), 2.4 THICK, ARTICULATED FINGER V3 | PETG, FDM |
| 1 | `GRIP-0168_dummy-servo-scs0009-v3_X1.stl` | DUMMY, SCS0009 ENVELOPE (-Y CRADLE), D3.7 STUB, HAND OPERATION BEARING FOR THE HORN | PETG, FDM |
| 6 | `GRIP-0169_pin-2f-knuckle-stub_X1.stl` | PIN, PRINTED, D3.1 X 5.95, 2 FLATS, PRESS IN TONGUE, TURNS IN CHEEK | PETG, FDM |
| 3 | `GRIP-0170_pin-2f-tongue-pivot_X1.stl` | PIN, PRINTED, D3.1 X 11.2, 2 FLATS, PRESS IN TWIN TONGUES (M1, D1, L) | PETG, FDM |
| 2 | `GRIP-0171_pin-2f-cheek-pivot_X1.stl` | PIN, PRINTED, D3.1 X 17.8, 2 FLATS, PRESS IN -Y CHEEK (B0, P1) | PETG, FDM |
| 1 | `GRIP-0175_axle-2f-wave-palm_X1.stl` | AXLE, PRINTED, D4 X 9.2, 2 FLATS, PALM WAVE BEARING, PRESS IN FRAME POST | PETG, FDM |
| 1 | `GRIP-0176_axle-2f-wave-rear_X1.stl` | AXLE, PRINTED, D4 X 10.3, 2 FLATS, REAR WAVE BEARING, PRESS IN FRAME TOWER | PETG, FDM |
| 1 | `GRIP-0180_frame-finger-wave-knuckle_X1.stl` | FRAME, ARTICULATED FINGER V4B, V3 BASE (SCS0009 CRADLE 2.5 TO -Y) WITH THE KNUCKLE CUT AWAY, PALM POST, REAR TOWER, WAVE STOP EARS | PETG, FDM |
| 1 | `GRIP-0181_knuckle-finger-wave_X2.stl` | KNUCKLE, ARTICULATED FINGER V4B, MCP CHEEKS + B0 + EXTENSION STOP, +Y TAIL, REAR BOSS, WAVE HANDLE | PETG, FDM |
| 1 | `GRIP-0182_phalanx-proximal-wave_X1.stl` | PHALANX, PROXIMAL 45, AS GRIP-0161 WITH THE ROD SLOT THROUGH THE WHOLE CENTRE ZONE (CENTRED TILTING ROD) | PETG, FDM |
| 1 | `GRIP-0183_rod-push-wave_X1.stl` | ROD, PUSH, CENTRED, 3.0 THICK, HOURGLASS BORES (TILTS 18 DEG ON ITS PINS), ARTICULATED FINGER V4B | PETG, FDM |
| 1 | `GRIP-0184_horn-wave-scs0009_X1.stl` | HORN, ON SCS0009 SPLINE OR DUMMY STUB, H ARM, SHAFT TO +Y WITH HEX FOR THE HAND LEVER | PETG, FDM |
| 1 | `GRIP-0185_lever-curl-hand_X1.stl` | LEVER, HAND, CURL, ON THE HORN HEX (+Y SIDE), KNOB | PETG, FDM |
| 1 | `GRIP-0186_pin-2f-horn-rod-wave_X1.stl` | PIN, PRINTED, D3.1, HEAD D5.5, 2 FLATS, PRESS IN HORN, CENTRED ROD TILTS ON IT | PETG, FDM |
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No screws for the hand stage: the wave axles are printed D4 pins pressed into the frame (D4.1 hole, glue if loose) and turning in the knuckle (D4.3); every finger pin is a printed D3.1 pin as in v3; the hand lever presses onto the horn's hex (glue if loose); the dummy servo is a 0.1-per-side slide fit in the cradle. Optional: one M2 screw down the horn shaft's D2.2 bore holds the horn on the dummy's stub (D1.6 pilot) or, at the servo stage, on the SCS0009 spline. Servo stage: the SCS0009 comes with its tab screws.

**Shopping list**

| Qty | Item |
|---|---|
| ~1 | M2 washer |
| 2 | M2×6 self-tapping screw (supplied with the SCS0009) |
| ~1 | M2×20 pan head screw (NEEDS CHECK) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| ~1 | M2×20 pan head screw (NEEDS CHECK) + M2 washer | optional: horn onto the dummy stub (hand) or the SCS0009 spline (servo), down the horn shaft from +Y (head on the hex end) |
| 2 | M2×6 self-tapping screw (supplied with the SCS0009) | servo stage only: SCS0009 tabs into the cradle face (Ø1.6 pilot holes) |
<!-- fasteners:end -->

## Print plate

`exports/plates/GRIP-9024_assy-finger-wave-knuckle_plate1-petg_X1.3mf` holds all 25 parts on one PETG plate (X2D, Textured PEI). Bambu Studio estimates **~47 g, ~130 min**, and its slice gave no warnings. Orientation (`print_orient.json`):
- frame dovetail down; knuckle bottom down;
- horn and hand lever on their −Y faces (horn shaft and lever knob up);
- rod flat; axles and pins on a flat;
- the rest as v3.

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9024_assy-finger-wave-knuckle_sort-sheet_A4.pdf](docs/GRIP-9024_assy-finger-wave-knuckle_sort-sheet_A4.pdf). Press fits: push straight with a flat tool or a small vice; a loose one gets a drop of CA glue on the press end.

[![Sorting sheet](docs/GRIP-9024_assy-finger-wave-knuckle_sort-sheet_A4_p1.png)](docs/GRIP-9024_assy-finger-wave-knuckle_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 % and lay each part on its outline before you start).*

**Directions** (every picture shows them in its bottom-left corner, seen from the same side as the picture: red +X, green +Y, blue +Z):
- **+Z** is up: the frame stands dovetail down.
- **+X** is the back of the finger (the rear tower with the two ears); **−X** is the palm side (the narrow palm post).
- **+Y** is the open side of the frame: the side where the hand lever sits. The servo cradle is on −Y.

Each picture colours the parts that step adds and names them on the right (part number, name, which one). Arrows show which way a part is pushed. Grey parts are already in place.

**Parts per step** (all printed; quantities as the print list):

| Step | Parts |
|---|---|
| 1 | GRIP-0180 frame |
| 2 | GRIP-0168 dummy servo |
| 3 | GRIP-0184 horn, GRIP-0185 hand lever |
| 4 | GRIP-0181 knuckle, GRIP-0175 palm axle, GRIP-0176 rear axle |
| 5a, 5b | GRIP-0182 proximal, GRIP-0183 push rod, 1 × GRIP-0170 tongue pin (L), 2 × GRIP-0169 stub pin (MCP) |
| 6a, 6b | GRIP-0162 middle, GRIP-0164 PIP link, 1 × GRIP-0170 tongue pin (M1), 2 × GRIP-0169 stub pin (PIP) |
| 7a, 7b | GRIP-0163 distal, GRIP-0165 DIP link, 1 × GRIP-0170 tongue pin (D1), 2 × GRIP-0169 stub pin (DIP) |
| 8 | 1 × GRIP-0171 long cheek pin (P1) |
| 9 | 1 × GRIP-0171 long cheek pin (B0) |
| 10 | GRIP-0186 headed pin (H) |

The three pin types look alike; tell them apart by length (sorting sheet): stub pin GRIP-0169 5.95 mm, tongue pin GRIP-0170 11.2 mm, long cheek pin GRIP-0171 17.8 mm, and GRIP-0186 has a head.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Older build plan without metal hardware: only supports, deburring and the pin fits. Do this to the loose parts before step 1, so a tight pin shows up now and not halfway through the build.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Drill bits of the drawn hole size, turned by hand in a pin vise (never a power drill): cleaning a tight printed hole; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0162 phalanx-middle-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0163 phalanx-distal-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0164 link-pip-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0165 link-dip-inner ×1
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
#### GRIP-0175 axle-2f-wave-palm ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### GRIP-0176 axle-2f-wave-rear ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### GRIP-0180 frame-finger-wave-knuckle ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0181 knuckle-finger-wave ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0182 phalanx-proximal-wave ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0183 rod-push-wave ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0184 horn-wave-scs0009 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0185 lever-curl-hand ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0186 pin-2f-horn-rod-wave ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** pin fit, flats clean (no stringing, no blob on the flat). Tool: fingers; a drill of the hole size turned by hand for a tight hole. Check: the pin turns freely in its turning hole and starts by hand into its press hole.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9024_assy-finger-wave-knuckle_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
| Step | Picture |
|---|---|
| **Step 0: Preparation (mise en place).** Before step 1 do the step-0 checklist above: clean up all 17 printed part types (brims, supports, deburr); test-fit GRIP-0169, GRIP-0170, GRIP-0171, GRIP-0175, GRIP-0176, GRIP-0186; then lay every part out (on the sorting sheet where there is one). | ![0](docs/build/step0_prep.png) |
<!-- prep:end -->

| Step | Picture |
|---|---|
| **1. Frame.** Put the frame GRIP-0180 on the tester dovetail (or flat on the bench), dovetail down. | ![1](docs/build/step1_frame.png) |
| **2. Dummy servo.** Slide the dummy servo GRIP-0168 into the cradle from the +Y side, moving it toward −Y, its round stub first. It stops against the cradle wall. | ![2](docs/build/step2_dummy.png) |
| **3. Horn and hand lever.** Push the horn GRIP-0184 onto the dummy's stub from +Y (toward −Y), its long shaft pointing out to +Y. Then press the hand lever GRIP-0185 onto the hex at the end of that shaft, knob facing out (+Y). | ![3](docs/build/step3_horn.png) |
| **4. Knuckle and axles.** Lower the knuckle GRIP-0181 in from above: its handle (the tall post at the back) drops between the two ears on the rear tower, the rear boss sits in front of the tower and the palm wall behind the palm post. Then press the palm axle GRIP-0175 in from the palm side (−X, pushing toward +X) through the palm post into the knuckle, and the rear axle GRIP-0176 in from the back (+X, pushing toward −X) through the tower. The knuckle now tilts left and right. | ![4](docs/build/step4_knuckle.png) |
| **5a. Proximal on the bench.** Hold the proximal GRIP-0182. Put the push rod GRIP-0183's top hole between the two tongues of the proximal's lever (the lower end of the proximal) and press a tongue pin GRIP-0170 (the L pin) through tongues and rod. The rod hangs from the lever. | ![5a](docs/build/step5a_proximal-bench.png) |
| **5b. Proximal into the knuckle.** Lower the proximal (with the rod hanging down) between the knuckle's two round cheeks, the rod going down into the frame. Line up the holes and press a stub pin GRIP-0169 in from the +Y side and a second one from the −Y side, each through the cheek into the proximal's tongue. | ![5b](docs/build/step5b_proximal.png) |
| **6a. Middle on the bench.** Put the PIP link GRIP-0164's top hole between the middle GRIP-0162's two lower tongues and press a tongue pin GRIP-0170 (M1) through. | ![6a](docs/build/step6a_middle-bench.png) |
| **6b. Middle onto the proximal.** Set the middle into the fork at the top of the proximal, the PIP link running down inside the proximal. Press two stub pins GRIP-0169 in, one from +Y and one from −Y. | ![6b](docs/build/step6b_middle.png) |
| **7a. Distal on the bench.** Put the DIP link GRIP-0165's top hole between the distal GRIP-0163's tongues and press a tongue pin GRIP-0170 (D1) through. | ![7a](docs/build/step7a_distal-bench.png) |
| **7b. Distal onto the middle.** Set the distal into the middle's fork, the DIP link running down inside the middle. Press two stub pins GRIP-0169 in, one from +Y and one from −Y. | ![7b](docs/build/step7b_distal.png) |
| **8. P1 pin.** Bend the finger a little until the DIP link's lower hole shows through the curved slots in the middle's tongues. Push a long cheek pin GRIP-0171 in from +Y (toward −Y) through the proximal's +Y cheek, the slots and the link, and press it into the proximal's −Y cheek. | ![8](docs/build/step8_p1-pin.png) |
| **9. B0 pin.** In the same way, line up the PIP link's lower hole with the curved slots in the proximal's tongues and push the second long cheek pin GRIP-0171 in from +Y through the knuckle's +Y cheek, the slots and the link; press it into the knuckle's −Y cheek. | ![9](docs/build/step9_b0-pin.png) |
| **10. H pin.** Turn the hand lever until the horn's H hole lines up with the rod's bottom hole. Press the headed pin GRIP-0186 in from +Y (toward −Y) through the rod into the horn; the head stays on the +Y side. | ![10](docs/build/step10_h-pin.png) |
| **11. Done.** Push the handle at the back sideways (±Y) to wave; it stops at ±20° on the ears. Push the lever knob up to curl the finger. | ![11](docs/build/step11_done.png) |

## Not checked

- **Rod play:** the hourglass bores let the rod slide along its pins: ±1.45 between the tongues at L, ±1.25 between the horn face and the pin head at H. With the wave tilted that slide changes the curl a little (estimated up to ~2° MCP at the wave ends, 0 at wave 0). The CAD holds the rod centred (ball joints). **NEEDS PRINT TEST.**
- The hourglass waist is a narrow bearing line on a Ø3.1 pin: wear unknown.
- Strength of the ears and the lever under a hand load (knuckle tail and handle made stronger in X2, not load tested).
- The axle fits and the servo stage, as v4a.
