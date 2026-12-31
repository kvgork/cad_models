# phone_holder v1: snap-in tripod holder for the iPhone SE 2nd gen (PHON-9001)

User request (2026-12-25): "Make a phone holder for an iphone se model MXCW2LL/A with a standard camera screw mount hole. So I can use my phone for steady filming". User decisions: bare phone (no case); both landscape and portrait; thread: "Nut is it is a standard M size, with a max of m5, otherwise printed" (the camera thread is 1/4"-20 UNC, not metric, so it is **printed**). Later: "I want to screw in the stand that comes with a d435 realsense, so check that thread size": the D435's mount is 1/4"-20 UNC per Intel's product page (see NEEDS CHECK), the same standard camera thread, so both threads take its stud.

![PHON-9001 iso](docs/build/step2_portrait-tripod.png)

## What it is

One printed part, **PHON-0001** (PETG), that the bare phone snaps into, screen up:

- **Left jaw (volume-key side), rigid:** a wall and a lip whose underside follows the phone's rounded edge (Apple detail E) 0.2 mm away and reaches 1.2 mm over the front edge. It runs from the bottom end up to 3 mm below the (−) volume key, so the ring switch and both volume keys are free.
- **Right jaw (side-button side), snap rail:** wall + lip with a 30° lead-in on a U spring (rib hanging from the back plate 10 mm behind the phone, foot, wall). It ends 39 mm below the side button, so the side button and the SIM tray are free.
- **Back plate** 2.4 thick, solid (no window: with one, the strips beside it print as slender towers), under the whole phone except the top-right corner; a strip with a 5 × 9.9 rib behind it carries the top-left cup.
- **Corner cups** at the bottom left, bottom right (on the rail) and top left stop the phone along its length. The **top-right corner (rear camera + flash) is completely open**.
- **Bottom end open** between the cups: Lightning port, speaker and mic holes free. The screen and the Home button are fully free (the lip tips stop 3.19 mm outside the active area: active area 4.385 in from the outline, lip overlap 1.2).
- **Two tripod mounts behind the phone**, each a flat 27 × 27 face with a printed **1/4"-20 UNC-2B** thread, 11 mm deep from the face:
  - **Portrait:** bottom face (the phone stands upright, Lightning end down), centred on the phone's width.
  - **Landscape:** left face (volume-key side down), 4.5 mm below the phone's mid-length so the combined centre of mass sits over the screw (my choice, see Centre of mass).

Why a snap-in cradle and not a sprung clamp: one part, no screws, the phone is held on both long edges by lips (so it cannot fall out when tilted or upside down), and the only flexing member is a long U spring whose strain stays far under the PETG limit (see Checks). A sprung clamp would need a second part and a slide.

Insertion: put the left edge (volume keys) under the rigid lip with the phone tilted about 10°, then press the right edge down; the rail springs out about 1 mm and clicks back. To take it out, pull the rail's top edge outward with a fingertip and lift the right edge.

## Phone data and sources

All phone geometry is in [`../tools/se2.py`](../tools/se2.py), from Apple, *Accessory Design Guidelines for Apple Devices* (release 2020-10-30), section 40.9 "iPhone SE (2nd generation)", page 169, dimensional drawing dated 04/21/20 (archived copy: <https://web.archive.org/web/20201119105215/https://developer.apple.com/accessories/Accessory-Design-Guidelines.pdf>). Size and mass are also on Apple's tech-specs page (138.4 × 67.3 × 7.3 mm, 148 g).

| Feature | Value used | From |
|---|---|---|
| Body | 138.44 × 67.27 × 7.31 | drawing |
| Edge profile (detail E) | inset/height from mid-plane (0, 0), (0.41, 1.76), (1.02, 2.60), (2.46, 3.45), (4.50, 3.655) | drawing |
| Plan corner radius | **9 (estimate) NEEDS CHECK**: not dimensioned; the cups are checked for R9 and R8 | estimate |
| Ring switch / vol+ / vol− (left side, from the top) | 17.56–23.17 / centre 34.56 / centre 47.17 (±5.31) | drawing |
| Side button / SIM tray (right side, from the top) | centre 34.64 (±5.31) / 52.72–68.39 | drawing |
| Lightning keep-out | 13.65 × 6.85, mating plug 14.0 outward | drawing |
| Bottom holes | Ø1.45, 10.26 to 57.01 from the left edge | drawing |
| Rear camera | 10.44 from the side edge, 10.24 from the top; turret Ø9.70 × 0.87; Apple keep-out cone 76.7° | drawing |
| Flash | 22.84 from the side edge; Ø4.16; cone 114° (under 1.44), 158° beyond | drawing |
| Front camera / Home button / active area | cone 77° / Ø10.9, cone 100° / 58.50 × 104.05, 17.19 from the top | drawing |

## Spec (written before the build) and measured

Measured by [`../tools/verify_v1.py`](../tools/verify_v1.py), log [`cad/PHON-9001_assy-phone-holder-se2.verify.log`](cad/PHON-9001_assy-phone-holder-se2.verify.log) (44/44 PASS).

| Item | Spec | Measured |
|---|---|---|
| Envelope | compact, light | 71.37 × 142.64 × 37.51 mm (bbox); 36 g printed (slicer) |
| Lip gap to the phone edge (where it locates) | 0.2–0.4 per side | 0.200 both sides (2D section); wall gap 0.308 |
| Lip overlap over the front edge | ~1–1.5 | 1.200 both sides; lip tips stop 3.19 outside the active area (4.385 − 1.2) |
| 3D fit holder vs phone envelope | no overlap | 0 interferences, 0 mm³, 0 unchecked |
| Length stop (cups) | 0.2–0.4 per end | 0.250 min gap; total play 1.26 (R9) / 0.65 (R8) |
| Insertion | phone goes in without tools | rail spreads at most 1.007 (lip overlap 1.2) while rotating in from 10.5° tilt; slide-in path clear |
| Snap strain (PETG) | under the PETG limit (2.0 %) | U spring 0.46 %; conservative wall-only cantilever 1.46 % (FOS 1.37) |
| Rear camera | Apple cone 76.7° and a 75° cone clear | 0 mm³ overlap with both |
| Flash | clear | 75° and 114° cones 0 mm³; Apple's 158° wide cone (79° half angle, nearly the back plane) reaches the back-plate strip, whose edge is 7.8 beside the flash centre, and the mount blocks (INFO) |
| Buttons, port, holes, screen, Home, front camera | reachable / clear | 0 mm³ overlap with each keep-out body |
| Thread | 1/4"-20 UNC, pitch 1.27, major 6.35, starts at the face, ≥ 8 deep | modelled 1/4-20 UNC-2B, pitch 1.27, major 6.35, right hand, starts 0.000 from the face, 11.00 long, both mounts; 0.15 FDM clearance (STL hole radius 2.709–3.356) |
| Lead-in at the face | ≤ 0.5 | 0.5 chamfer; full thread from ≤ 0.5 below the face |
| Bearing face | flat, ≥ Ø25 | 27 × 27 flat; Ø25 ring 100 % flat on the face plane, nothing proud of it (both) |
| Print | thread axis vertical if possible; load in the layer plane | stands on the bottom end: portrait thread vertical, landscape thread horizontal (90° apart, no pose makes both vertical); rail bends in the layer plane |
| Islands / parameter range | none / rebuilds | no islands, no slender features (audit voxel check, bed −Y); rebuilds at clr_side 0.20 / 0.40, lip_over 1.0 / 1.5, thread_len 8, wall_t 1.35 |

### Centre of mass (phone 148 g + holder 36 g)

| Orientation | CoM above the thread face | CoM beside the screw axis |
|---|---|---|
| Portrait (bottom face on the tripod) | 67.4 mm | 17.5 mm |
| Landscape (left face on the tripod) | 33.7 mm | 17.4 mm |

Almost all the sideways offset is front-to-back (the faces lie behind the phone, so the port and keys stay free and the CoM stays low): the CoM is 17.4 mm in front of the axis. Across the face it is 1.96 mm in portrait (along the phone width) and 0.62 mm in landscape (along its length). The landscape mount was moved 4.5 mm off mid-length for that (my choice).

## Print

- **PETG** (Bambu PETG HF), standing on its bottom end (portrait face on the bed, `print_orient.json`), no supports. Plate: [`exports/plates/PHON-9001_assy-phone-holder-se2_plate1-petg_X1.3mf`](exports/plates/PHON-9001_assy-phone-holder-se2_plate1-petg_X1.3mf) (X2D 0.4, Textured PEI): 36 g, 139 min, no slicer warnings ([log](docs/plates_slice.log)).
- **PLA is not recommended:** the U spring is fine in PLA (0.46 % vs 1.0 %), but the conservative wall-only check fails (FOS 0.69), and PLA snap features have broken in this repo before.
- **Printed thread wears:** a printed 1/4"-20 thread is fine for screwing on and off now and then, but it wears after many screwings and can strip if over-tightened. Tighten the tripod by hand only. If it wears out, reprint the part (or, my suggestion, not checked: tap it with a 1/4"-20 tap, or glue in a 1/4"-20 threaded insert in a later version).
- `tools/audit.py --geometry` warnings kept (checked): **thin** (16 readings under 0.9 mm on the STEP, `inspect.thickness` ray), none a free sliver: (a) 9 readings 0.05–0.72 at x ±33.0…33.6, y −63.3…−64.9, z 4.5 on both bottom cups: the cup's R8.3 arc runs tangent into the 1.8 jaw wall (tangent point y −61.22), a feather edge backed by the wall; (b) 2 readings 0.085 at x ±25.5, y −69.52: the cup start (cup_end_x 25.5) 0.085 short of the arc's tangent point on the end wall (centre x 25.585), backed by the 1.8 end wall; (c) 1 reading 0.30 at (28.6, −65.02, −2.1): where the plate's 45° bottom-right chamfer edge crosses the rail rib's inner face, the 0.3 rib-into-plate overlap step (sharp-edge reading); (d) 4 readings 0.63–0.81 at the two thread mouths (x −35.19 and y −70.82): rays across the 0.5 lead-in chamfer onto the 1/4"-20 thread crests, the thread profile itself. **overhang** 171 mm² is the horizontal landscape thread (the top of a Ø6.35 hole prints as a short bridge). No islands, no slender features.
- The thread mouths have a 0.5 lead-in only (the stud must thread in right at the face). Start the stud straight.

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**1 prints from 1 STL files.** Quantities counted from the assembly `cad/PHON-9001_assy-phone-holder-se2.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `PHON-0001_holder-se2-tripod_X1.stl` | HOLDER, PHONE, IPHONE SE 2ND GEN, SNAP-IN, 2X 1/4-20 UNC PRINTED THREAD | PETG, FDM |
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners to buy: the holder screws straight onto a tripod or the RealSense D435 mini tripod with its own 1/4"-20 UNC stud (not supplied) in one of the two printed threads. The stud length was not measured (NEEDS CHECK): the threads are 11 mm deep from the face, so studs up to ~11 mm do not bottom out.

**Shopping list**

| Qty | Item |
|---|---|
| 1 | 1/4"-20 UNC camera stud of the tripod head (not supplied, user's own) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 1 | 1/4"-20 UNC camera stud of the tripod head (not supplied, user's own) | tripod / RealSense D435 mini-tripod stud into the portrait thread (bottom face) OR the landscape thread (left face); NOT SUPPLIED: the user's tripod screw |
<!-- fasteners:end -->

## Build plan

One part, no fasteners. Step 0 gets it ready; then the phone goes in (Step 1) and the holder goes on the tripod in one of the two orientations (Step 2 or 3). Sorting sheet (1 page, print at 100 %):

[![sort sheet p1](docs/PHON-9001_assy-phone-holder-se2_sort-sheet_A4_p1.png)](docs/PHON-9001_assy-phone-holder-se2_sort-sheet_A4.pdf)

| Part | Size (bbox) | Qty |
|---|---|---|
| PHON-0001 holder-se2-tripod | 71.4 × 142.6 × 37.5 | 1 |
| iPhone SE 2nd gen (yours, bare, no case) | 67.3 × 138.4 × 7.3 | 1 |
| Tripod or RealSense D435 mini tripod with a 1/4"-20 UNC stud (yours, not supplied) | not measured | 1 |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
One printed part and your own phone and tripod. Print PHON-0001 in PETG (PLA is not recommended: the snap-rail check fails in PLA, see Checks). It prints standing on its bottom end; the portrait thread faces the bed.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brim, elephant foot on the bed face; Digital calipers: the phone pocket width and the face flatness; Your tripod or the RealSense D435 mini tripod (1/4"-20 UNC stud, not supplied) (not in the base/README.md stock list (user's own)): the mount test; The sorting sheet printed at 100 % (1 page): checking the outline.
#### PHON-0001 holder-se2-tripod ×1
- [ ] **Clean up:** brim off; deburr the elephant foot (~0.2) around the portrait mount face (the bed face) so the face stays flat and the tripod head seats on all of it. Do not trim the lips, the snap rail or the thread mouths. Tool: flush cutter, deburring knife. Check: the portrait face lies flat on the table without rocking.
- [ ] **Check:** pocket width between the two walls just below the lips. Tool: calipers. Check: about 67.8 (phone 67.27 + 0.25 per side) at mid-height; much less means the phone will not go in: report it.
- [ ] **Check:** both 1/4"-20 threads: screw the tripod stud in by hand, all the way, then out again (first run-in; it will be stiff the first time). Tool: tripod / D435 mini tripod. Check: the stud goes in by hand without cross-threading and the head seats flat on the face; if it cannot be turned by hand, stop (NEEDS PRINT TEST).
#### Lay out
- [ ] **Lay out:** Lay the holder on its outline on the sorting sheet ([PDF](docs/PHON-9001_assy-phone-holder-se2_sort-sheet_A4.pdf), print at 100 %), the phone and the tripod beside it.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

### Step 1: phone in

Put the phone screen up over the holder. Slide its left edge (volume keys) under the rigid left lip with the phone tilted about 10°, then press the right edge down (−Z) until the snap rail clicks over it. Check: the phone lies flat on the back plate and cannot be lifted at either long edge; the rear camera and flash look through the open top-right corner.

![Step 1](docs/build/step1_insert-phone.png)

### Step 2: portrait filming

Screw the tripod stud (+Y) into the thread in the bottom face, by hand, until the tripod head seats flat on the face. Check: the phone stands upright, Lightning port down. The port opening stays free, but a charging cable needs room below the bottom end: the Lightning plug keep-out (13.65 × 6.85, 14.0 long) reaches 11.9 past the holder's bottom face and starts 2.6 mm in front of the mount face's front edge. A tripod head or quick-release plate wider than about Ø32 at the face (centred on the screw) reaches into it and blocks the plug (estimate from Apple's keep-out box and the face position, not a model clearance check).

Warning: in portrait the phone + holder (184 g) has its centre of mass 67.4 mm above the face. On the small RealSense D435 mini tripod it can tip over if bumped or on a slope (tripod footprint not measured, NEEDS CHECK). Landscape (33.7 mm) is the stable choice on that tripod; use portrait on a full-size tripod or test it on the table first.

![Step 2](docs/build/step2_portrait-tripod.png)

### Step 3: landscape filming

Or screw the stud (+X) into the thread in the left face. Check: the phone lies on its long side, volume keys down; the keys are above the mount block and free.

![Step 3](docs/build/step3_landscape-tripod.png)

## NEEDS PRINT TEST

- Lip and wall clearance (0.2 / 0.25), cup clearance (0.3), and whether the phone is held firmly without rattling.
- Snap rail: press-in force (estimate ~21 N), the click, pull-out force (not estimated), and that the U spring does not take a set in PETG.
- Printed 1/4"-20 thread fit (0.15 clearance): the stud should turn by hand; the landscape thread prints horizontal and may be rougher than the portrait one.
- That a tripod head clamped hard on the face does not crack the block.

## NEEDS CHECK

- **Plan corner radius** of the phone (not on Apple's drawing; R9 estimated, cups checked for R9 and R8).
- **RealSense D435 mini-tripod stud length:** not measured. The thread is 1/4"-20 UNC per Intel's D435f product page ("One 1/4‑20 UNC thread mounting point", https://www.intelrealsense.com/depth-camera-d435f; quoted by the checker, the page did not load from here). The holder threads are 11 mm deep from the face. Measure the stud: if it is longer than ~10.5 mm it bottoms out before the head seats.

## Not checked

- Real phone tolerances (Apple's drawing values only; no physical phone measured).
- The generator's sketches are not fully defined (`Plate_sk` dof 14, `JawLeft_sk` dof 212: polylines placed by coordinates from the generator, not constrained); the script is the master and the parameter-range rebuilds pass, but editing those sketches by hand in the GUI is not safe.
- Lightning cable room below the bottom end in portrait (estimate only, see step 2) and tipping on the D435 mini tripod (footprint not measured).
- Holder stiffness and vibration while filming; tipping torque of the tripod head on the face (no FEA).
- Push and pull-out forces are hand estimates (friction 0.3), not measured.
- Apple's 158° far flash cone (it reaches the back-plate strip and the mount blocks behind the phone; the 75° and 114° cones are clear). Flash glare off the blocks in practice is not checked.
- Fit with a case, a screen protector (the lip clears the glass by only 0.2) or other iPhone models.

## Files

- Generator [`../tools/gen_v1.py`](../tools/gen_v1.py) → [`cad/PHON-9001_assy-phone-holder-se2.json`](cad/PHON-9001_assy-phone-holder-se2.json) → `cad/PHON-9001_assy-phone-holder-se2.sc` (holder component + a phone envelope body for the fit checks, no PN).
- Exports: `exports/PHON-0001_holder-se2-tripod_X1.{step,stl,3mf}`; plate in `exports/plates/`.
- Analysis: [`../tools/fit2d.py`](../tools/fit2d.py) (section fit, insertion, spring), [`../tools/verify_v1.py`](../tools/verify_v1.py), build pictures [`../tools/build_guide_v1.py`](../tools/build_guide_v1.py).
