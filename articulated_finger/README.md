# articulated_finger: single articulated test finger (hand-driven first, then a Feetech SCS0009)

One human-size finger (92 mm, three joints) that slides onto the gripper tester baseplates (GRIP-0001 / GRIP-0069) on the GRIP-0002 dovetail. It is driven by hand first and later by an SCS0009 micro bus servo (`base/feetech_scs0009`).

## Versions

### Printable test versions (X1, CAD-checked, NEEDS PRINT TEST)

| Version | Picture | Assembly | What | Plate | Generator / check |
|---|---|---|---|---|---|
| [v1_raptor-cord](v1_raptor-cord/README.md) | <img src="v1_raptor-cord/docs/build/step6_done_front.png" width="180" alt="v1"> | GRIP-9020 assy-finger-raptor-cord | C5 made printable: 3 pin joints with stop spurs (−2 … 93° per joint, MCP to 114°), palm cord to a pull ring, elastic on the back. The servo slides in later and drives a spool on its spline. 9 prints. | `plate1-petg` ~35 g, ~108 min | `tools/gen_v1.py` / `tools/verify_v1.py` (14/14) |
| [v2_rod-fourbar](v2_rod-fourbar/README.md) | <img src="v2_rod-fourbar/docs/build/step11_curled.png" width="180" alt="v2"> | GRIP-9021 assy-finger-rod-fourbar | C6 made printable: one DOF, coupled. Horn → push rod → MCP lever; crossed links make PIP and DIP follow (horn 0 → 96° gives MCP 80°, PIP 90°, DIP 70°). Hand first: a printed dummy servo carries the horn, which has a hand lever. 18 prints. | `plate1-petg` ~42 g, ~126 min | `tools/fingerlinks.py` + `tools/gen_v2.py` / `tools/verify_v2.py` (14/14) |
| [v3_inner-links](v3_inner-links/README.md) | <img src="v3_inner-links/docs/build/step10_curled.png" width="180" alt="v3"> | GRIP-9022 assy-finger-inner-links | v2's coupled drive with **every link inside the finger** (user 2026-11-28: v2's links got in the way of grasping). Twin-tongue knuckles with stub pins leave the centre free for two link layers; pivots ~5 mm from the joints (arc slots). 18 mm wide everywhere, nothing past the palm; only the MCP lever and the horn pad sit behind. Horn 0 → 98°: MCP 86°, PIP 79°, DIP 70°. 21 prints. | `plate1-petg` ~36 g, ~110 min | `tools/fingerlinks3.py` + `tools/gen_v3.py` / `tools/verify_v3.py` (15/15) |

**Both fingers on one plate:** `exports/plates/articulated_finger_v1-v2_plate1-petg_X1.3mf` holds the full v1 kit (bottom block, 9 parts) and the full v2 kit (top block, 18 parts) with 20 mm between the blocks, so the two kits stay apart on the bed. Bambu Studio estimates ~77 g and ~196 min (X2D, PETG HF, Textured PEI), and the slice gave no warnings. Made with `python3 articulated_finger/tools/combo_plate.py`.

### Wave versions (v4, side to side ±20°, X1, CAD-checked, NEEDS PRINT TEST)

User 2026-11-29: "make a version which can wave the finger side to side" (one sub version per wave joint, ±20°, own hand lever), then "I want to print all three and try them". v4a and v4c keep every v3 curl part. Each has a rear bearing or a low axle, because the curl drive fills the centre layers behind the knuckle. `tools/gen_v4.py` / `tools/verify_v4.py` / `tools/build_guide_v4.py`.

| Version | Picture | Assembly | Wave joint | Curl vs wave | Tip swing / height | Plate | Checks |
|---|---|---|---|---|---|---|---|
| [v4a_wave-yoke](v4a_wave-yoke/README.md) | <img src="v4a_wave-yoke/docs/build/wave20.png" width="150" alt="v4a"> | GRIP-9023 | whole v3 base (yoke) on an X axis at z 46.5: palm stub axle + rear axle behind the horn pad; rear leg in a stop window; lever on the cradle | independent (0.002°) | ±36 mm / +9.2 mm | 24 prints, ~49 g, ~129 min | 10/10 |
| [v4b_wave-knuckle](v4b_wave-knuckle/README.md) | <img src="v4b_wave-knuckle/docs/build/wave20.png" width="150" alt="v4b"> | GRIP-9024 | knuckle block only, z 46.5; servo + horn fixed; centred rod with hourglass (ball) bores; curl by a side lever on the horn shaft; handle between ears | slightly coupled: MCP 85.8 → 87.1° at ±20 (both ways alike) | ±36 mm / ±0 | 25 prints, ~46 g, ~129 min | 10/10 (redesign of the clashing study) |
| [v4c_wave-turntable](v4c_wave-turntable/README.md) | <img src="v4c_wave-turntable/docs/build/wave20.png" width="150" alt="v4c"> | GRIP-9025 | whole v3 base (carrier) on one low X axle at z 7; its bottom corners are the stops; lever on the cradle | independent (0.002°) | ±50 mm / +13 mm | 23 prints, ~41 g, ~122 min | 10/10 |

**v4b was not built: it is superseded by v5 (user 2026-12-06).** Its files stay as they are.

### v5: three motions with a differential knuckle (X1, CAD-checked, NEEDS PRINT TEST)

User 2026-12-06: "Turn the concept in v5a and then make a v5b that is manually controlled (so without servos) and fully 3d printable". Concept C3 "brick" (`concepts/v5_3dof`) as two print kits that share the finger, the sway fork, the rods and the pins (GRIP-0200 … 0215): rotate at the knuckle −2 … 90°, sway ±20°, close PIP −2 … 92.8° (DIP follows), each with printed stops. `tools/gen_v5.py` / `tools/verify_v5.py` / `tools/build_guide_v5.py` / `tools/anim_v5.py`.

| Version | Picture | Assembly | Drive | Holds a pose by | Plate | Checks |
|---|---|---|---|---|---|---|
| [v5a_differential-servo](v5a_differential-servo/README.md) | <img src="v5a_differential-servo/docs/build/step12_done.png" width="200" alt="v5a"> | GRIP-9027 | 3 × SCS0009 on edge in one 27 mm frame; two knuckle rods (same way = flex, opposite = sway) and a curl rod to a bell crank (arm 9: 2.8 N at the tip, C3 had 1.6) | the servos | 34 prints, ~40 g, ~106 min | 18/18 |
| [v5b_differential-manual](v5b_differential-manual/README.md) | <img src="v5b_differential-manual/docs/anim/v5b_all.gif" width="200" alt="v5b"> | GRIP-9028 | 3 printed hand shafts with the same horn arms where the servo outputs are, a lever on each behind the frame (both side levers the same way = flex, opposite = sway, top lever = close); no screws, no bought parts | a printed friction brake on each shaft (leaf + shoe in the frame, ~71 N·mm, ~1 N at the tip, estimate) | 36 prints, ~60 g, ~143 min (X2 2026-12-11: curl lever with hub sleeve GRIP-0236, knuckle arms 1 mm toward the palm, glued MCP pins GRIP-0237 in proximal GRIP-0238, fork X2 with elephant-foot chamfers) | 19/19 + collision scan with play |
| [v5c_thumb-manual](v5c_thumb-manual/README.md) | <img src="v5c_thumb-manual/docs/build/step12_done.png" width="200" alt="v5c"> | GRIP-9029 | the T1 thumb (user 2026-12-12: "Work on the thumb version of v5b"): v5b X2 finger and hand shafts unchanged on a 27 wide brick (GRIP-0239), three knobs behind it instead of levers (GRIP-0240 x2, curl knob with sleeve GRIP-0241), fixed wedge base GRIP-0242 at the concept pose with the 2 palm-face M3 inserts; brick screwed to the base with 3 M3 x 30 into inserts | v5b's printed brakes | 37 prints, ~59 g, ~155 min (PETG; test plates: bodies PLA, pins PETG) | [23/23](v5c_thumb-manual/cad/GRIP-9029_assy-thumb-manual.verify.log) + collision scan with play [9/9](v5c_thumb-manual/cad/GRIP-9029_assy-thumb-manual.scan.verify.log) |
| [v5d_metal-hardware](v5d_metal-hardware/README.md) | <img src="v5d_metal-hardware/docs/build/step12_done.png" width="200" alt="v5d"> | GRIP-9031 | the v5m concept as a print kit on the v5b X2 parts: 13 steel dowels, M2 ball joints on cut threaded rod (3 rods), 5 M2 ball studs tapped into the print, lever screws; sway journal printed as v5b (option A, user 2026-12-14: "yes go for A"; no shaft, bushings or collar); fork with GRIP-0203 X3's bed-edge chamfers; no printed MCP flexion stop (open decision) | v5b's printed brakes | 16 prints, ~58 g, ~136 min (PETG; PLA test plate ~59 g, ~127 min; tree support on GRIP-0277 only) | [26/26](v5d_metal-hardware/cad/GRIP-9031_assy-finger-metal-hardware.verify.log) + collision scan with play [log](v5d_metal-hardware/cad/GRIP-9031_assy-finger-metal-hardware.scan.verify.log) |
| [v5e_flex-sway](v5e_flex-sway/README.md) | <img src="v5e_flex-sway/docs/build/step7_flexure.png" width="200" alt="v5e"> | GRIP-9032 | v5d with the sway journal + cap replaced by a printed comb cross-spring flexure (XSC, user 2026-12-17) on a fork-flexure-foot part GRIP-0280 dropped into a slot of frame GRIP-0279 and held by 2 PT 2.5 x 8 (placement A); side walls so the MCP loads stay within 1.0 / 4.4 MPa across the layers; pivot shift 0.233 mm, 66 N·mm spring at 20°; buckles under a hard push (~43 N, user: "accept for now but note it"); NEEDS PRINT TEST | v5b's printed brakes | 15 prints, ~60 g, ~142 min (PETG; PLA test plate ~61 g, ~134 min; tree support on GRIP-0277 only) | [40/40](v5e_flex-sway/cad/GRIP-9032_assy-finger-flex-sway.verify.log) + scan with play and FE shift [log](v5e_flex-sway/cad/GRIP-9032_assy-finger-flex-sway.scan.verify.log) |
| [v5f_metal-servo](v5f_metal-servo/README.md) | <img src="v5f_metal-servo/docs/build/step11_done.png" width="200" alt="v5f"> | GRIP-9036 | v5d's finger (same parts and files: steel dowels, M2 ball joints on threaded rod, printed sway journal) on v5a's servo frame GRIP-0216 with 3 × SCS0009 and new horns GRIP-0304 / 0305 / 0306 carrying the M2 ball studs where v5d's hand shafts do; one finger, two bases (user 2026-12-20): 3 stud screws + the cap off and the finger moves between the v5d manual base and the servo base, rods unchanged; no printed MCP flexion stop (servo software limits); NEEDS PRINT TEST | the servos | 13 prints, ~38 g, ~99 min (PETG; PLA ~39 g, ~86 min); **test-both plate** (finger + servo base + v5d manual base + spare cap, PLA) 21 prints, ~81 g, ~169 min, 0 warnings | [26/26 PASS](v5f_metal-servo/cad/GRIP-9036_assy-finger-metal-servo.verify.log) + servo-base scan and swap check [log](v5f_metal-servo/cad/GRIP-9036_assy-finger-metal-servo.scan.verify.log) |
| [v5g_slim-pads](v5g_slim-pads/README.md) | <img src="v5g_slim-pads/docs/build/step5_pads.png" width="200" alt="v5g"> | GRIP-9041 | v5d's finger with the phalanges slimmed to 12 mm (concept v5_pads_slim option A, user 2026-12-27: "Slim 12 mm v5d") and slide-in TPU pads (dovetail + snap bump): 4 full sets of the coupon designs the user found most compliant (GRIP-0251 lattice, 0265 / 0266 / 0267 pillows: "Those have the most compliance"); one finger for both bases ("Fits both": v5d manual, v5f servo; bases not in the kit); NEEDS PRINT TEST | the base's brakes / servos | finger 9 prints PLA ~15 g, ~45 min (support on the proximal only) + **12 pads on one TPU 90A plate** ~15 g, ~121 min, 0 warnings | verify 38/38 (v5d manual base) + 22/22 (v5f servo base); collision scans with play 8/8 + 8/8 (swap off both bases) |

### Concepts

All seven are **concepts** (massing models, no part numbers, no print kit yet); details, pros/risks and checks in [`concepts/README.md`](concepts/README.md) (57/57 CAD checks).

| Concept | Picture | Based on | How it moves | Model |
|---|---|---|---|---|
| **C1 Geared coupled** | <img src="concepts/docs/C1_geared-coupled.png" width="180" alt="C1"> | new | Servo spline is the MCP; idler-gear chains turn PIP and DIP by the same angle (fixed 1:1:1 curl, driven both ways). Gears m0.5 z17: too small for FDM at 18 mm width. | [`C1_geared-coupled.json`](concepts/cad/C1_geared-coupled.json) |
| **C2 Push-pull spine** | <img src="concepts/docs/C2_push-pull-spine.png" width="180" alt="C2"> | new | Flexible band in a palm-side channel; servo crank pulls to curl, pushes to extend. Underactuated, no spring. | [`C2_push-pull-spine.json`](concepts/cad/C2_push-pull-spine.json) |
| **C3 Rolling contact** | <img src="concepts/docs/C3_rolling-contact.png" width="180" alt="C3"> | new | Pinless rolling joints held by crossed straps; palm tendon to a spool, elastic dorsal straps return it. | [`C3_rolling-contact.json`](concepts/cad/C3_rolling-contact.json) |
| **C4 OpenHand flexure** | <img src="concepts/docs/C4_openhand-flexure.png" width="180" alt="C4"> | Yale OpenHand T42/M2 | Rigid PETG segments on one TPU flexure strip; one tendon to a spool, flexure springs it open. Fewest parts. | [`C4_openhand-flexure.json`](concepts/cad/C4_openhand-flexure.json) |
| **C5 Raptor cord + elastic** | <img src="concepts/docs/C5_raptor-cord-elastic.png" width="180" alt="C5"> | e-NABLE Raptor Reloaded | Pin joints, Dyneema cord palm side to a spool, elastic cord on the back. **Recommended first build.** | [`C5_raptor-cord-elastic.json`](concepts/cad/C5_raptor-cord-elastic.json) |
| **C6 Amazing rod + four-bar** | <img src="concepts/docs/C6_amazing-rod-fourbar.png" width="180" alt="C6"> | Pollen Amazing Hand + BiDexHand | Servo horn → push rod → MCP lever; four-bar couplers make PIP and DIP follow. Rigid, both ways. **Recommended second build.** | [`C6_amazing-rod-fourbar.json`](concepts/cad/C6_amazing-rod-fourbar.json) |
| **C7 Raptor + fin-ray pads** | <img src="concepts/docs/C7_raptor-finray-pads.png" width="180" alt="C7"> | C5 + finray_tests | C5 with a swappable clip-on TPU fin-ray pad on each phalanx (finger flesh). | [`C7_raptor-finray-pads.json`](concepts/cad/C7_raptor-finray-pads.json) |

C5 and C6 were picked (2026-11-22) and are now the printable versions above; the other concepts stay as massing models.

#### v5: three motions (rotate, close, sway), concept stage

**C3 became the print kits v5a (servos) and v5b (manual), see above (2026-12-06).**

A finger with an independent knuckle swing (0 to 90°), curl (PIP 0 to 90°) and sway (±20°), three SCS0009, **in a lane so that fingers fit next to each other** (user, 2026-12-05; servo packing after Pollen Robotics' AmazingHand): C2 at a human pitch of 22 mm with a 118.5 mm palm, C3 at 28 mm with an 85.5 mm palm (after "the palm is now too high"). No part numbers, no print kit. Comparison, lane requirement, four-lane palm sketch and recommendation in [`concepts/v5_3dof/README.md`](concepts/v5_3dof/README.md); research in [`concepts/v5_3dof/RESEARCH.md`](concepts/v5_3dof/RESEARCH.md).

| Concept | Picture | Lane | Palm height | Curl drive | Coupling | Checks |
|---|---|---|---|---|---|---|
| **C3 differential knuckle, servos as bricks in two columns** (recommended) | <img src="concepts/v5_3dof/docs/C5C3_differential-brick_hand3_mixed.png" width="220" alt="v5 C3, three fingers"> | 27.0 of 28 mm | 85.5 | as C2, horn radius 6.5 (curl tip force 1.6 to 1.9 N) | as C2 | 17/17 |
| **C2 differential knuckle, servos in single file** | <img src="concepts/v5_3dof/docs/C5C2_differential-single-file_hand3_mixed.png" width="220" alt="v5 C2, three fingers"> | 21.5 of 22 mm | 118.5 | all servos on edge in the palm; rod through the knuckle centre to a bell crank | none when straight, grows with curl (inverse model) | 17/17 |

The first three concepts were too wide for a hand and are kept for the record: A coaxial rocker (52 mm, `_superseded/`), B servo in the proximal (49 mm, rejected by the user, `_rejected/`), C differential with a ring gimbal (84 mm, `_superseded/`).

#### v5 hand: thumb + 2- and 3-finger hands, concept stage

User 2026-12-07: "Now based on v5b create a concept for a thumb to use with a hand consisting of v5b fingers. Then create a concept of a complete hand that can be attached to the gripper tester and my so-101 arm" (drive "Manual now, servo-ready"; "Start with a 2+thumb and then a 3+thumb"). Massing models on the v5 finger (fingertip parts = GRIP-0200 X2 … unchanged), no part numbers, no print kit. Overview, comparison, limits and recommendation in [`concepts/v5_hand/README.md`](concepts/v5_hand/README.md); thumb details in [`concepts/v5_hand/THUMB.md`](concepts/v5_hand/THUMB.md).

| Concept | Picture | Width × height | Mass (est.) | Inputs | Pinch / tripod | Mount | Checks |
|---|---|---|---|---|---|---|---|
| **T1 thumb, 3 DOF, fixed angled base** (recommended) / **T2, + turning base** | <img src="concepts/v5_hand/docs/T1_pinch-index.png" width="180" alt="T1 thumb"> | module | – | 3 / 4 knobs | both pinches, normals 17.8° / 11.7° (T1) | thumb base on the palm side | 37/37 |
| **H2: index + middle + thumb** (recommended first, with T1) | <img src="concepts/v5_hand/docs/H2_T1_open.png" width="180" alt="H2 hand"> | 110.8 × 182.1 (T1) | 198 g (T1), 211 g (T2) | 9 / 10 knobs | pinches + tripod reached | STS3215 horn (GRIP-0002 numbers): SO-101 wrist roll in place of the follower, or GRIP-0002 on the tester | see log |
| **H3: index + middle + ring + thumb** | <img src="concepts/v5_hand/docs/H3_T1_open.png" width="180" alt="H3 hand"> | 138.8 × 182.1 (T1) | 262 g (T1), 274 g (T2) | 12 / 13 knobs | pinches + tripod reached | same | see log |

Hand checks: [`concepts/v5_hand/cad/hand.verify.log`](concepts/v5_hand/cad/hand.verify.log). Neighbouring fingers touch when swayed toward each other by more than ~2–6°: in a hand, sway is a spread one way (details in the concept README).

#### v5 TPU grip pads: slide-in inserts for v5b, concept stage

User 2026-12-08: "I want an concept based on v5b that has finray inserts for each finger section, this should slide in from the side so they can be easily swapped for different designs. These finray sections are used to increase surface area and grip on the item that is too be grabbed." (lock "TPU snap bump", coverage "Palm side + fingertip wrap"; depth "Do both, also check if fingers can be thinner to allow for thicker pads"; hand swap "Concept of both bending and two part"). Each v5b phalanx gets a dovetail slot along Y and a snap dimple in its palm face (every v5 interface kept, checked by volume and bbox); TPU inserts slide in from the side, the distal one wraps the fingertip. Massing models, no part numbers, no print kit. Comparison, depth study, hand swap and recommendation in [`concepts/v5_pads/README.md`](concepts/v5_pads/README.md); research in [`concepts/v5_pads/RESEARCH.md`](concepts/v5_pads/RESEARCH.md); depth in [`concepts/v5_pads/DEPTH.md`](concepts/v5_pads/DEPTH.md).

| Set | Picture | Depth P / M / D (mm) | Notes | Checks |
|---|---|---|---|---|
| **P1 fin-ray** (reference) | <img src="concepts/v5_pads/docs/P1_finray_straight.png" width="160" alt="P1"> | 4.5 / 5 / 4 (full curl) | fist sets the depth; middle insert has 0 ribs | 19/19 |
| **P2a–e: lattice A (slicer gyroid), lattice B (2.5D sheet core), chevron, pillars, domes** | <img src="concepts/v5_pads/docs/P2b_lattice-sheet_straight.png" width="160" alt="P2b"> | 4.5 / 5 / 4 | same slots; RESEARCH.md numbers adapted to 4–5 mm | 5 × 19 |
| **P3: 6 mm fin-ray + lattice B, PIP capped at 85°** | <img src="concepts/v5_pads/docs/P3_finray-deep6_curled.png" width="160" alt="P3"> | 6 / 6 / 6 | thinner phalanges instead: [v5_pads_thin](concepts/v5_pads_thin/README.md) | 2 × 19 |
| **P4: two-part fin-ray** (hand at pitch 28) | <img src="concepts/v5_pads/docs/P4_finray-split_straight.png" width="160" alt="P4"> | 4.5 / 5 / 4 | halves slide out to each side; a one-piece bend-out strains ~45 % (no for the distal) | 19 |
| **Thinner finger** ([concepts/v5_pads_thin](concepts/v5_pads_thin/README.md)): F1 fin-ray, F2b lattice sheet, F4 two-part | <img src="concepts/v5_pads_thin/docs/F1_finray_recess-side.png" width="160" alt="F1"> | 6.5 / 5 / 6 (full curl) | same 18 mm width and linkage; proximal and distal palm faces recessed 2 mm (proximal from z 76.2); distal one slot at 118°; thin proximal prints on its back (assumption, not confirmed) | 3 × 20 |
| **12 mm finger** ([concepts/v5_pads_slim](concepts/v5_pads_slim/README.md)): S1 fin-ray, S2b lattice sheet, S4 two-part; pillow pads S5 / S6 / S7 (2026-12-14, crowned faces, pads touch at PIP 96–97° vs 94.5°) | <img src="concepts/v5_pads_slim/docs/S1_finray_side-straight.png" width="160" alt="S1"> | 6.5 / 7.5 / 6.5 (full curl) | user 2026-12-13: "The structure should be smaller in x diretion": phalanges 16 → 12 deep (palm −6, back +6, R 8 humps on the back), DIP link re-fitted (≤ 1.93° from v5), v5b crank kept (proximal x −8 below z 76.2), PIP stop block; no PNs | [log](concepts/v5_pads_slim/cad/pads_slim.verify.log) |

Since 2026-12-10 (user): the proximal has **two dovetail slots**, the middle one (its dimple moved above the slot, z 121.75), the distal **one** (two on the tip round cannot print without support: a dovetail on a round prints island-free on its back only at φ ≥ 90° + flank angle). Walls ≥ 1.35 to voids, ≥ 1.2 between own cuts; every slotted phalanx prints island-free in its v5b orientation.

Checks: [`concepts/v5_pads/cad/pads.verify.log`](concepts/v5_pads/cad/pads.verify.log) (171/171), [`concepts/v5_pads_thin/cad/pads_thin.verify.log`](concepts/v5_pads_thin/cad/pads_thin.verify.log) (60/60), [`concepts/v5_pads_slim/cad/pads_slim.verify.log`](concepts/v5_pads_slim/cad/pads_slim.verify.log) (159/159). All fits, snaps and grip numbers: NEEDS PRINT TEST.

#### v5m: v5b with metal hardware, concept stage

**Print kit: [v5d_metal-hardware](v5d_metal-hardware/README.md) (GRIP-9031, 2026-12-14)**, with the printed sway journal (option A) instead of the shaft and bushings below.

User 2026-12-08: "Research a new concept to make the fingers from better materials, check the BOM from the amazinghand for ideas", then "ok go for m3, then make the design in cad. Make sure to add the materials also as separate parts so they can be reused, like the pins and the ball-joint rods". The v5b finger with bought hardware: hardened Ø3 / Ø2 dowels instead of printed pins, M2 ball joints on cut M2 threaded rod (length set by the threads, zeroing procedure in the README), a Ø6 steel shaft in two igus GFM-0608-04 bushings for the sway, a clamp collar with a PT screw instead of the press-fit journal cap (the levers stay pressed and get a PT screw added), 0.3 × 45° lead-ins on bed-face fit holes; no printed MCP flexion stop (decision open). 44 bought items of 19 kinds, base parts LIB-0011 … 0030 (`base/`, reusable; LIB-0015 built but not used). PA6-CF is a material note only. No PNs for printed parts, no print kit.

| Picture | Details | Checks |
|---|---|---|
| <img src="concepts/v5_materials/docs/v5m_straight.png" width="160" alt="v5m"> | [`concepts/v5_materials/README.md`](concepts/v5_materials/README.md), research [`RESEARCH.md`](concepts/v5_materials/RESEARCH.md); `tools/gen_v5m.py` / `tools/verify_v5m.py` | [21/21](concepts/v5_materials/cad/v5m_metal-hardware.verify.log) |

All fits, taps, screw engagements and the ball-joint swing: NEEDS PRINT TEST.

#### v5 flexure sway: v5d's sway journal as a flexure, concept stage

**Print kit: [v5e_flex-sway](v5e_flex-sway/README.md) (GRIP-9032, 2026-12-17)**: XSC, placement A, PLA test first (user decisions 2026-12-17).

User 2026-12-16: "Make a new concept based on v5d but then instead of a big axle for swaying the arm use a flexible hinge to make it more robust with less moving parts." (type "Try and compare different methods, but the point of rotation must stay at the same place as much as possible."; placement "compare both"; material "PLA test first"). The Ø8 journal, its bore, the tower and the cap GRIP-0204 are replaced by a flexure behind the MCP (x 16.5 … 35.8); the rest of v5d stays. Three flexures (comb cross-spring XSC, cartwheel CW, single leaf LH) × two placements (A: separate fork-flexure part screwed into a frame slot, B: one print with the frame), plus model-only variants. Massing models, no part numbers, no print kit.

| Picture | Details | Checks |
|---|---|---|
| <img src="concepts/v5_flex_sway/docs/XSC_A_separate_section.png" width="160" alt="XSC flexure"> | [`concepts/v5_flex_sway/README.md`](concepts/v5_flex_sway/README.md); `tools/gen_v5_flex.py`, model `tools/flexsway.py`, `tools/verify_v5_flex.py`. Recommended: **XSC (5-strip comb cross-spring ±30°), placement A, PLA first**: pivot shift 0.23 mm over ±20° (v5d journal float 0.41), strain 0.86 %, 60 N·mm at the stop (brakes hold ~121) | [`flex_sway.verify.log`](concepts/v5_flex_sway/cad/flex_sway.verify.log) |

Leaf stiffness, strain, creep, the bridged strips, the foot fit and its screws: NEEDS PRINT TEST. Open: hard pushes (~60 N) buckle the XSC leaves (catcher not drawn).
