# v3: links inside the finger (GRIP-9022)

X1, CAD-checked. **Printed and assembled 2026-12-06 (user): "looks good! nice range of movement and sturdiness"**, hand-driven, base GRIP-0160 X3 (2026-12-04, see below). Fits, forces and servo drive are not measured yet: **NEEDS PRINT TEST** for those.

**GRIP-0160 X3 (user 2026-12-04: "the base has one of the rounds on a too thin piece, make it more sturdy"):** X2's +Y MCP round still hung on a ~1.1 × 3 mm neck between the palm block and the round's block. Three changes, nothing else moved (same holes, same faces against the proximal, same servo path):

1. **Lower underside past the servo tab.** X2's one 45° line from the palm post only had to clear the servo's top tab (x −5.55 … −4.0, z 45.05) while the servo slides out along +Y; past the tab the servo is at most z 44.4. So the underside now rises at 45° only to x −3.5, then at 35° (a 55° overhang, short span; Bambu reports no warning). The neck grows from **1.06 to 2.01 mm**.
2. **Brace in the +Y tongue layer** (y 2.95 … 6.25, the mirror of the −Y extension stop's place): from the palm wall to a ray at −84° about the MCP axis, between the new underside and the palm block top. The proximal's spur and MCP lever only sweep from −82° upward, its tongue stays inside r 8.4, the H pin head stays at x > 3.5. It doubles the neck's depth to **6.3 mm** (was 3.05).
3. **Palm-side fill under both rounds** (user: "make them symmetrical in −x … there can be material there when you fully actuate the finger"). The palm side of each round was cut down to z 51.7 for the proximal's palm face. But that face only starts past the proximal's crease: at full curl it lies at z ≈ 52.3 only where x < −8.4, and the swept proximal never enters x > −8.1 below the axis. So both cheeks (±Y) are now solid from x −7.7 to the +X block, from the palm block up to the axis (z 60.5). That removes the notch under the round: **the round now sits on a solid block on both sides, with no neck.** A square block out to x −10 like the +X side does not fit: the curled proximal's palm face lies there (it stopped the finger at MCP 60° in an early try). Gap to the swept proximal: 0.39 mm at MCP 92.3° (1° past the curl stop).

Volume 26 958 → 27 236 mm³. Servo slide-out margin unchanged (0.379, at the tab). A +Y back post would still block the horn going on from +Y.

![GRIP-0160 X2 vs X3](docs/GRIP-0160_X3_cheek-neck.png)

*XZ sections of the +Y cheek: X2 (left), X3 cheek layer with the palm fill and lower underside (middle; the −Y cheek has the same fill), and the new brace in the tongue layer (right). Orange: the servo's outline seen along Y, which has to pass under the cheek. Blue: where the proximal's palm face lies at full curl.*

<details><summary>Earlier: X2 (2026-11-30)</summary>

**GRIP-0160 X2 (user 2026-11-30: "the base has a very thin part next to the round"):** on +Y the MCP cheek's round stood with only its bottom point on X1's 45° strip (narrowest section ~0.3 × 3 mm). X2 puts one block under the whole back half of the round, as on −Y, its underside at 45° from the palm post (z 43.9) up to (x 10, MCP). The round now sits on that block along an ~8 mm chord. Nothing else changed: same holes, same faces against the proximal; volume 26 911 → 26 958 mm³. **Limit:** the round's lower palm side must stay open (the proximal's palm face sweeps down to z 52.5), and the 45° underside cannot go lower because the servo slides out along +Y under it (margin now 0.38, minimum 0.3). So the narrowest section between the palm block and the round's block is now ~1.1 × 3 mm (it was ~0.3 × 3); each print layer is continuous (no island, ≥ 1.8 mm wide at z 52). A stronger +Y cheek needs a back post there, and that blocks the horn going on from +Y: a design change, not done.

</details>

This is [v2](../v2_rod-fourbar/README.md)'s coupled drive with every link moved **inside** the finger. One input (the horn) curls all three joints along a fixed path:
- the horn pushes a **rod** up to a lever on the proximal, which flexes the MCP;
- a **PIP link** from the base (B0) to the middle (M1) makes the PIP follow;
- a **DIP link** from the proximal (P1) to the distal (D1) makes the DIP follow.

**Why:** v2 was built (2026-11-28) and works, but "some of the linkage are in the way of grasping": the links, ears, rod and hand lever stuck out of the palm side and the sides (35 mm wide). The user picked "links inside the finger" and added: "keep the links inside the gripper, it can stick out a bit on the back". In v3 nothing passes the palm face or the sides at any point of the stroke: the finger is 18 mm wide everywhere, and only the MCP lever and the horn's hand pad sit behind the finger.

**Hand first:** the dummy servo (GRIP-0168) slides into the cradle, the horn turns on its Ø3.7 stub, and you push the round pad at the end of the horn (behind the base). **Servo later:** the SCS0009 slides in instead, and the same horn goes on its spline.

| As built (straight, from −Y) | Horn at 60° | Links inside (horn 60°, finger see-through) |
|---|---|---|
| ![done](docs/build/step9_done_front.png) | ![curled](docs/build/step10_curled.png) | ![links](docs/build/xray_links.png) |

## How the links fit inside

- **Layers across the finger (Y):** cheeks |y| 5.95 … 9.0, tongues |y| 2.95 … 5.65, link layer A −2.65 … −0.25 (PIP link, horn), link layer B 0.25 … 2.65 (DIP link, rod). The links are 2.4 thick and 5 wide, with Ø6.8 bosses at the pins.
- **Twin-tongue knuckles:** each joint has two tongues on the child, one each side, between the parent's two cheeks. Two stub pins hold it, one each side, each pressed into a tongue and turning in a cheek. So no joint pin crosses the centre where the links run.
- **Pivots about 5 mm from the joints:** a link needs a lever arm about the joint it drives. With a pivot far up a phalanx, the link line runs through the joint axis; a search of about 50 000 such layouts found none that curled the finger. So:
  - M1 and D1 sit in the child's tongues (r 4.7 / 4.79), where the parent's cheeks cover the pin ends;
  - B0 and P1 are held by the parent's cheeks (r 4.98 / 4.70) and pass through an **arc slot** in the child's tongues.
- **Crossing on the inside of the curl:** a link that crossed a joint on the palm side would cut across the inside of the curl. Near the axes it stays inside the knuckle discs. `fingerlinks3.py` checks the side outline over the whole stroke: nothing past the palm face, at most 6 mm out the back.
- **Slots:** the phalanges are hollowed in the link layers only where a link sweeps, from the model over the whole joint range, plus 0.4 clearance. They stay solid elsewhere.

## Spec

| Item | Value |
|---|---|
| Finger | 18 wide × 16 thick, joints 45 / 25 / 22 mm apart (MCP → PIP → DIP → tip), as v1/v2. |
| Motion (model `fingerlinks3.py`, matched by the CAD within 0.002°) | Horn 0 → 98.4°: MCP 0 → 85.8°, PIP 0 → 78.7°, DIP 0 → 70.1°, all rising monotonically. PIP and DIP start slowly and catch up (see the table below). Worst transmission angle 36.4°. With any one link 0.1 mm off, the end angles move by at most PIP 1.75°, DIP 1.67° and horn 0.9°. |
| Range (CAD, joint.find_limits on the horn, every printed part) | −2.29 … 106.47°. The straight end stops on the proximal's spurs against the base stop. The curled end (MCP 91.3°, PIP 87.3°, DIP 78.2°) stops where the P1 pin reaches the end of its arc slot in the middle. The joints have these limits in the CAD, so a drag in SolidCraft stops where the print does. |
| Link lengths (pin to pin) | rod 25.31, PIP link 42.27, DIP link 23.82, horn radius 10.95 (pad at r 20) |
| Pivots (straight pose, polar about their joint: r, angle from +X toward +Z) | B0 4.98 / 80.8° (base); M1 4.70 / 156.5° (middle); P1 4.70 / 86.4° (proximal); D1 4.79 / 138.1° (distal); L = MCP + (8.05, −9.12) on the lever; H on the horn at −50.2° |
| Pins | All Ø3.1 with two flats, printed. Press holes are drawn Ø3.2 (CLAUDE.md: pin + 0.1; glue if loose) and turning holes Ø3.4. Knuckle stubs 5.95 long ×6; tongue pivots 11.2 (M1, D1, L); cheek pivots 17.8 (B0, P1, press in the −Y cheek); horn-rod pin with a Ø5.5 head that keeps the rod on it. No heads elsewhere: the pivot holes sit too close to the joint axes for counterbores. |
| Base | GRIP-0002 dovetail (numbers checked), centred under the footprint with 45° undersides. Servo turned: case on −Y (pocket −29.6 … −12.2), spline pointing +Y, ending in layer A where the horn sits. The MCP cheeks are inside the finger's width (|y| 5.95 … 9); their palm half stops below the knuckle (the proximal's palm sweeps there). The +Y side has no back post, so the horn and its pin go on from +Y. |
| Horn | Layer A, one bar from the hub past H (press hole + lead-in) to a Ø10 pad at r 20, which stays behind the base over the whole stroke. Bore Ø4.1 on the Ø4.0 spline / Ø3.7 stub. |
| Dummy servo | The SCS0009 envelope, 0.1 per side smaller than the pocket, plus a front block and a Ø3.7 stub where the spline is. Parked 60 mm +X in the CAD (it shares the servo's place). |

Motion table (`python3 articulated_finger/tools/fingerlinks3.py`):

| Horn | 0 | 19.2 | 38.1 | 57.2 | 76.9 | 98.4 |
|---|---|---|---|---|---|---|
| MCP | 0 | 17.2 | 34.3 | 51.5 | 68.6 | 85.8 |
| PIP | 0 | 8.9 | 22.4 | 38.7 | 57.1 | 78.7 |
| DIP | 0 | 4.3 | 14.6 | 30.2 | 48.9 | 70.1 |

## Parts

Part dimensions (generator values; overall size from the STL):

| Part | Name | Size x × y × z (mm, model frame) | Key dimension |
|---|---|---|---|
| GRIP-0160 | base-finger-inner | 40.0 × 40.6 × 68.5 | dovetail 40 long; MCP at z 60.5 |
| GRIP-0161 | phalanx-proximal-inner | 19.6 × 18.0 × 65.7 | MCP to PIP 45; L 12.2 from the MCP |
| GRIP-0162 | phalanx-middle-inner | 16.0 × 18.0 × 43.4 | PIP to DIP 25 |
| GRIP-0163 | phalanx-distal-inner | 16.0 × 18.0 × 32.4 | DIP to tip 22 |
| GRIP-0164 | link-pip-inner | 11.9 × 2.4 × 48.8 | pin to pin 42.27 |
| GRIP-0165 | link-dip-inner | 10.7 × 2.4 × 30.3 | pin to pin 23.82 |
| GRIP-0166 | rod-push-inner | 7.8 × 2.4 × 32.1 | pin to pin 25.31 |
| GRIP-0167 | horn-inner-scs0009 | 22.3 × 2.9 × 24.9 | spline bore to H 10.95, to pad 20.0 |
| GRIP-0168 | dummy-servo-scs0009-v3 | 12.9 × 28.9 × 24.1 | stub Ø3.7 |
| GRIP-0169 | pin-2f-knuckle-stub | 2.6 × 5.9 × 3.1 | Ø3.1 × 5.95 |
| GRIP-0170 | pin-2f-tongue-pivot | 2.6 × 11.2 × 3.1 | Ø3.1 × 11.2 |
| GRIP-0171 | pin-2f-cheek-pivot | 2.6 × 17.8 × 3.1 | Ø3.1 × 17.8 |
| GRIP-0172 | pin-2f-horn-rod | 2.6 × 6.9 × 5.5 | Ø3.1 × 5.3 + head Ø5.5 × 1.5 |

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**21 prints from 13 STL files.** Quantities counted from the assembly `cad/GRIP-9022_assy-finger-inner-links.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0160_base-finger-inner_X3.stl` | BASE, ARTICULATED FINGER V3, CENTRED DOVETAIL, SCS0009 CRADLE (-Y), MCP CHEEKS, B0 PIVOT, OPEN +Y BACK | PETG, FDM |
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
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No screws for the hand stage: every joint and pivot uses a printed D3.1 pin (pressed into a D3.2 hole, turning in a D3.4 hole; glue a press fit that is loose), and the dummy servo is a 0.1-per-side slide fit in the cradle. Optional: one M2 screw with a washer holds the horn on the dummy's stub (D1.6 pilot) or, at the servo stage, on the spline; its head sits on the horn's +Y face in layer B, 7 mm from the rod. Servo stage: the SCS0009 comes with its tab screws.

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

`exports/plates/GRIP-9022_assy-finger-inner-links_plate1-petg_X1.3mf` holds all 21 parts on one PETG plate (X2D, Textured PEI). Bambu Studio estimates **~36 g, ~110 min**, and its slice gave no warnings. (A first version of the base got a "floating cantilever" warning: the +Y cheek and the extension stop had flat undersides with nothing below them. Now a palm wall joins the cheeks, every +Y underside rises at 45°, and the stop sits on the −Y cheek only.)

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9022_assy-finger-inner-links_sort-sheet_A4.pdf](docs/GRIP-9022_assy-finger-inner-links_sort-sheet_A4.pdf). Press fits: push a pin in straight with a flat tool or a small vice; if one is loose, a drop of CA glue on the press end.

[![Sorting sheet](docs/GRIP-9022_assy-finger-inner-links_sort-sheet_A4_p1.png)](docs/GRIP-9022_assy-finger-inner-links_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 % and lay each part on its outline before you start).*

**Directions:** +Z is up (away from the dovetail), +Y is the open side of the base (where the servo and horn go in; the cradle is on −Y), +X is the back of the finger (the horn pad side), −X the palm. Each picture colours the new parts, names them, shows push arrows and an axis inset seen from the same side.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Older build plan without metal hardware: only supports, deburring and the pin fits. Do this to the loose parts before step 1, so a tight pin shows up now and not halfway through the build.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Drill bits of the drawn hole size, turned by hand in a pin vise (never a power drill): cleaning a tight printed hole; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0160 base-finger-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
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
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9022_assy-finger-inner-links_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
| Step | Picture |
|---|---|
| 0. **Preparation (mise en place).** Before step 1 do the step-0 checklist above: clean up all 13 printed part types (brims, supports, deburr); test-fit GRIP-0169, GRIP-0170, GRIP-0171, GRIP-0172; then lay every part out (on the sorting sheet where there is one). | ![0](docs/build/step0_prep.png) |
<!-- prep:end -->

| Step | Picture |
|---|---|
| 1. Slide the base GRIP-0160 onto the tester dovetail. | ![1](docs/build/step1_base.png) |
| 2. Slide the dummy servo GRIP-0168 into the cradle along −Y (enter from the +Y side), stub first, until it sits on the cradle face. | ![2](docs/build/step2_dummy.png) |
| 3a. On the bench: put the top hole of the push rod GRIP-0166 between the two tongues of the proximal GRIP-0161's lever and press the L pin GRIP-0170 through along −Y. The rod hangs from the lever. | ![3a](docs/build/step3a_proximal-bench.png) |
| 3b. Lower the proximal (with the rod) along −Z between the base cheeks, rod hanging down behind the servo. Press one MCP stub pin GRIP-0169 in from +Y (along −Y) and one from −Y (along +Y), each through the base cheek into the proximal's tongue. | ![3b](docs/build/step3b_proximal.png) |
| 4a. On the bench: put the M1 end of the PIP link GRIP-0164 between the middle GRIP-0162's tongues and press an M1 pin GRIP-0170 through along −Y. | ![4a](docs/build/step4a_middle-bench.png) |
| 4b. Lower the middle (with the link) along −Z into the proximal's fork, the link running down inside the proximal. Press in the two PIP stub pins GRIP-0169, one from each side. | ![4b](docs/build/step4b_middle.png) |
| 5a. On the bench: put the D1 end of the DIP link GRIP-0165 between the distal GRIP-0163's tongues and press a D1 pin GRIP-0170 through along −Y. | ![5a](docs/build/step5a_distal-bench.png) |
| 5b. Lower the distal (with the link) along −Z into the middle's fork, the link running down inside the middle. Press in the two DIP stub pins GRIP-0169, one from each side. | ![5b](docs/build/step5b_distal.png) |
| 6. P1: move the finger until the DIP link's lower hole shows through the arc slots in the middle's tongues. Push the long pin GRIP-0171 along −Y from the +Y side through the proximal's cheek, the slots and the link; press it into the −Y cheek. | ![6](docs/build/step6_p1-pin.png) |
| 7. B0: line up the PIP link's lower hole with the arc slots in the proximal's tongues and push the second long pin GRIP-0171 along −Y through the +Y base cheek, the slots and the link; press it into the −Y base cheek. | ![7](docs/build/step7_b0-pin.png) |
| 8. Push the horn GRIP-0167 along −Y onto the dummy's stub, pad behind the base (+X). Turn it until its H hole lines up with the rod's bottom hole. | ![8](docs/build/step8_horn.png) |
| 9. Press the headed H pin GRIP-0172 along −Y through the rod into the horn. | ![9](docs/build/step9_h-pin.png) |
| 10. Done. Push the pad (behind the base) up and the finger curls; all three joints move together. | ![10](docs/build/step10_done.png) |

**Servo stage:** pull the H pin, take off the horn, slide out the dummy and slide the SCS0009 in from +Y (tabs on the cradle face, 2 supplied screws). Put the horn on the spline (optional M2 screw and washer) and press the H pin back in. Centre the servo first: horn 0° (finger straight) is the stop on the spurs, and the stroke is 98.4° of the servo's 300°.

## Checks (`python3 articulated_finger/tools/verify_v3.py`)

Run on the built `.sc` on 2026-12-04 (base X3, SolidCraft 0.52.0): 15 checks, **15 PASS**. The linkage model `python3 articulated_finger/tools/fingerlinks3.py` asserts its own targets (links inside the outline, pins clear, tongue webs, robustness) and is run by the generator.

| Check | Result |
|---|---|
| No feature errors or warnings (vendor STEP tolerance note ignored) | PASS: none. SolidCraft 0.52 notes 9 link-sweep steps in the middle / distal that cut nothing (the slot is the union of the link at small steps; some steps lie inside earlier ones); accepted for `_sweep_` cuts only |
| Dovetail parameters == GRIP-0002 | PASS |
| Joints solve: no conflicts, nothing floating | PASS: 10 revolute, 21 rigid |
| Horn driven 0 … 98.4° in 10 steps: everything moved, nothing held, MCP / PIP / DIP match fingerlinks3.py within 0.5° | PASS: max error 0.002°; end MCP 85.8, PIP 78.7, DIP 70.1 |
| Horn range to first contact (joint.find_limits, every printed part, finger joint limits cleared for it) | PASS: −2.29 … 106.47°. Straight: the proximal's spur on the base stop. Curled: the P1 pin at the end of its slot in the middle. |
| Horn joint limits (`gen_v3.HORN_STOP`) == that range, within 0.2° | PASS |
| Printed parts at horn 0 / 33 / 66 / 98°: clearance plus exact boolean interference, nothing unchecked, ≥ 0.04 | PASS ×4: closest 0.050 each time (the press-fit pins, drawn 0.05 per side); interference 0 |
| Finger parts inside \|y\| ≤ 9 | PASS: nothing beside the finger |
| SCS0009, lifted 0.05: tab seat 0.05; horn ≥ 0.05 (bore on the spline); everything else ≥ 0.3 | PASS: seat 0.050, spline in horn 0.075, horn face to collar 0.25 |
| Servo slides out along +Y between the posts with the horn off (46 mm, 23 steps): no overlap, ≥ 0.3 to the base | PASS: closest 0.379 (X1: 0.499; X2 and X3: at the servo's top tab under the +Y cheek's 45° start) |
| Dummy servo in the pocket (0.1 per side): exact interference none; stub in the horn bore ≥ 0.15 | PASS: interference 0, stub 0.20 |
| Drive past the ends (horn −20° / 150°): stops at the horn limits, finger joints inside theirs | PASS: −2.3° and 106.5° (MCP 91.3, PIP 87.3, DIP 78.2) |

**One clearance reading is exempted, and proven another way.** The kernel reads 0 between the base and the B0 pin at a hole mouth. The pin is 0.05 / 0.15 inside its press / turning holes by construction, and the exact `inspect.interference` check at the same poses finds no overlap (the CLAUDE.md mouth-edge lesson).

**The links stay inside the finger's side outline** over the whole stroke: `fingerlinks3.check()` tests every link and boss outline against the outline (palm face, knuckle discs, at most 6 mm out the back), and the CAD follows the model within 0.002°.

## Not checked

- **Forces:** the links are 2.4 × 5 mm PETG and push (compression) for flexion. Buckling, pin bending and press-fit hold under load were not checked.
- **Base cheek strength:** X3's rounds sit on solid blocks on both sides (palm fill, see top; X2 had a 1.06 × 3.05 neck). Prints without islands, no slicer warning. Printed and assembled 2026-12-06: the user found the finger sturdy by hand; no load was measured.
- **Thin tongue walls:** the arc slots and pivot holes leave about 1.2–1.5 mm of tongue between holes. That is the weak spot to watch in the print test.
- **Print fit:** press holes Ø3.2 for the Ø3.1 pins are horizontal teardrops in the phalanges and base. The CLAUDE.md value comes from vertical holes, so horizontal ones may be tighter or looser. Glue a loose one.
- **The slicer view of the hollowed phalanges:** the link slots open some inner areas; the plate slice reports no floating regions, but the slots' overhangs were not checked by eye.
- **Fit on the real tester baseplate**, as for v1/v2.
- **The horn screw** M2×6 length (NEEDS CHECK).
- **Servo control:** the horn's zero and direction on the real SCS0009.
