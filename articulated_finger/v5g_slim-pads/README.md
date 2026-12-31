# v5g: slim 12 mm v5d finger with slide-in TPU pads (GRIP-9041)

User 2026-12-27: "Great I want to continue with the 251 latice, the 0267 and the 265 and 266. Those have the most compliance. Make them ready to incorporate into the latest finger model, make 1 plate will all pads on there, then also make a update finger where I can slide them in. I only need one finger as they should be replacable"

User decisions (2026-12-27): finger body **"Slim 12 mm v5d"** (v5d's metal-hardware finger with the phalanges slimmed to 12 mm as concept [`concepts/v5_pads_slim`](../concepts/v5_pads_slim/README.md), option A); base **"Fits both"** (only the finger changes: it goes on the v5d manual base and on the v5f servo base as they are); pads **"4 full sets"** (4 designs × proximal / middle / distal = 12 TPU 90A pads on one plate).

What v5g is: **one finger** (v5d's mechanism: steel dowels, M2 L19 ball joints on M2 threaded rod, Ø8 printed sway journal + pressed cap) whose three phalanges are **12 mm deep** with **dovetail slots + snap dimples** on the palm (proximal 2 slots, middle 1, distal 1), plus **12 slide-in TPU pads**: the four coupon designs the user found most compliant, each as a full set for the slim finger. One set is on the finger, the other three wait in the bag; a pad slides out sideways and the next one slides in without taking anything apart.

X1 kit, CAD-checked, **not printed: NEEDS PRINT TEST on every fit, every pad slide and snap, every tapped hole and the proximal's support.**

- Generator `tools/gen_v5g.py` (drives `gen_v5d.build()` with the slim phalanges of `gen_v5_slim` and the pad interface of `gen_v5_pads`, patched in-process and restored after; `--servo` writes the same finger on v5f's servo base as a check script in `.agent-state/`, no exports).
- Check `python3 articulated_finger/tools/verify_v5g.py` → [cad/GRIP-9041_assy-finger-slim-pads.verify.log](cad/GRIP-9041_assy-finger-slim-pads.verify.log) (VERIFY_MANUAL) on the manual base and [cad/GRIP-9041_assy-finger-slim-pads.servo-base.verify.log](cad/GRIP-9041_assy-finger-slim-pads.servo-base.verify.log) (VERIFY_SERVO) on the servo base.
- Collision scans with play `python3 articulated_finger/tools/scan_v5g.py --base manual|servo` → [cad/GRIP-9041_assy-finger-slim-pads.scan.verify.log](cad/GRIP-9041_assy-finger-slim-pads.scan.verify.log) (SCAN_MANUAL) and [cad/GRIP-9041_assy-finger-slim-pads.servo-base.scan.verify.log](cad/GRIP-9041_assy-finger-slim-pads.servo-base.scan.verify.log) (SCAN_SERVO, with the swap check off both bases).
- Pictures `tools/build_guide_v5g.py`, plate settings `tools/plate_settings_v5g.py` (run by `post_plates.sh`).

## What changed against v5d

| Area | v5d (GRIP-9031) | v5g |
|---|---|---|
| Proximal | GRIP-0268, 16 deep | **GRIP-0326**: trimmed to x −6 … +6 above the palm step z 76.2 (x −8 kept below it: MCP root, lug bosses, crank room), R 8 back hump at the PIP, PIP stop block (x −8.35, z 93 … 99.1), 2 pad slots + 2 dimples, P1 dowel hole at the slim link point (0, 4.75) |
| Middle | GRIP-0269 | **GRIP-0327**: 12 deep, R 8 humps at PIP / DIP, 1 slot + dimple, slim DIP-link sweep |
| Distal | GRIP-0270 | **GRIP-0328**: 12 deep, tip R 6 about z 146.5, 1 slot at 118° + dimple, D1 at (−2.75, 4.5) |
| DIP link | GRIP-0271 (bar 5 × 2.4) | **GRIP-0329**: P1 (0, 4.75) / D1 (−2.75, 4.5), bar 2.4 × 2.4, Ø3.02 dowel eyes |
| Dorsal link, crank plates, fork, cap | GRIP-0272 / 0273 / 0274 / 0275 / 0204 | **the same parts and files** (same solids as v5d's exports: verify) |
| Pads | none (hard palm) | **12 TPU pads**, 4 designs (below), slide in along Y, snap bump |
| Base | GRIP-0220 + hand shafts + levers (in the kit) | **not in this kit**: the v5d manual base or the v5f servo base you already have (reference parts in the CAD) |
| Hardware | v5d's | the same finger set (P1 still a D3 × 16), no lever screws (base) |

The crank, the rods (lengths 36.7 / 20.3 / 11.5), the lugs, the ball positions, the fork and the sway journal are v5d's, so the finger mounts on both bases exactly like v5d's / v5f's finger ([v5f: Swapping the finger between bases](../v5f_metal-servo/README.md#swapping-the-finger-between-bases)).

### Part numbers (allocated 2026-12-27)

| PN | Name | Why |
|---|---|---|
| GRIP-0326 | phalanx-proximal-slim-pads | slim 12 mm, slots, stop block, P1 moved: fit differs from 0268 |
| GRIP-0327 | phalanx-middle-slim-pads | slim, slot, slim DIP-link sweep |
| GRIP-0328 | phalanx-distal-slim-pads | slim, tip slot, D1 moved |
| GRIP-0329 | link-dip-inner-slim | new link points and bar |
| GRIP-0330 / 0331 / 0332 | pad-slim-{proximal, middle, distal}-lattice-gyroid | lattice set (from coupon GRIP-0251) |
| GRIP-0333 | pad-slim-proximal-pillow-finray-c1 | S5 **and** S7 proximal (both crown 1, the same solid): printed ×2 |
| GRIP-0334 / 0335 | pad-slim-{middle, distal}-pillow-finray-c1 | S5 set (coupon GRIP-0265) |
| GRIP-0336 / 0337 / 0338 | pad-slim-proximal-pillow-hollow, -{middle, distal}-pillow-hollow-c2 | S6 set (coupon GRIP-0266) |
| GRIP-0339 / 0340 | pad-slim-{middle, distal}-pillow-finray-c2 | S7 set (coupon GRIP-0267) |
| GRIP-9041 | assy-finger-slim-pads | the assembly |
| GRIP-0204, 0272 … 0275 | unchanged | v5d's parts, used as they are |

## The four pad sets

The user's result on the coupons (fit_coupons v2, recorded in its README): GRIP-0251 lattice, GRIP-0265 PW1, GRIP-0266 PW2, GRIP-0267 PW3: "Those have the most compliance". Each becomes a full set on the slim pad shapes (concept `v5_pads_slim`, `tools/padsv5.py` envelope set "slimfinger", pillows `tools/pillowpads.py`). Pads are 17.8 wide (|y| ≤ 8.9), depth 6.5 / 7.5 / 6.5 (proximal 4.5 below the palm step).

| Set | From coupon | Inside | Crown (P / M / D) | Pads | CAD volume (mm³, P / M / D) |
|---|---|---|---|---|---|
| **L lattice** (on the finger in the CAD) | GRIP-0251 (P2a), 4.5 deep | solid block on the box envelope; the lattice is the slicer's gyroid 15 % (per-object setting in the plate) | box | GRIP-0330 / 0331 / 0332 | 2214.1 / 1021.2 / 2746.6 (solid; printed ~15 %) |
| **S5** pillow fin-ray | GRIP-0265 (PW1) | fin-ray ribs 2 / 0 / 4, front flank 1.0 | 1 / 1 / 1, corners R 2 | GRIP-0333 / 0334 / 0335 | 1237.4 / 517.0 / 1389.6 |
| **S6** hollow pillow | GRIP-0266 (PW2) | snap cells + 1 / 1 / 2 air chambers | 1 / 2 / 2, R 2 | GRIP-0336 / 0337 / 0338 | 1139.9 / 504.1 / 1183.1 |
| **S7** pillow fin-ray crown 2 | GRIP-0267 (PW3) | fin-ray ribs 2 / 0 / 4 | 1 / 2 / 2, R 2 | GRIP-0333 / 0339 / 0340 | 1237.4 / 504.6 / 1326.9 |

- **Depth differs from the coupons.** The coupons were cut to fit the 17.8 × 20.5 test socket: the lattice coupon GRIP-0251 was **4.5 deep**; on the slim finger every set has the slim depth **6.5 / 7.5 / 6.5** (the box envelope of `v5_pads_slim`). So the slim lattice pads are 2 … 3 mm thicker than the coupon and will feel softer. The pillow coupons PW1 … PW3 were already slim-depth proximal sections (6.5); their middle and distal pads are new shapes of the same design. **NEEDS PRINT TEST** (compare with the coupon by hand).
- **Lattice slicer settings, as the coupon really had them** (fit_coupons `gen_finray_pads.LATTICE_A_SLICER`, read from there): gyroid 15 %, **2 walls**, **no bottom shell** (the open gyroid is the grip face: proximal / middle print grip face down), **5 top layers** (1.0 skin under the tongues). The request said "0 walls / top / bottom"; the coupon's plate had 2 walls and 5 top layers, so I copied those. The distal lattice pad (curved tip wrap) cannot lie grip face down: it stands on its end face, its grip face is the 2 walls, top / bottom shells 0 (both end faces open): my assumption, **NEEDS PRINT TEST**.
- **Pillows print solid** (100 % infill per object, as their coupons): the plate default 15 % would hollow the ribs and the crown.
- Every pillow pad lies inside the lattice pad of its phalanx (verify: exact interference = the pillow's volume), so every clearance checked with the lattice set on the finger holds for the other sets too.
- No ID marks on the pads (my assumption): the four sets look different (solid block, ribs, chambers, crown); keep each set in its own bag and use the sort sheet.

## Spec

| Item | Spec | Measured / checked |
|---|---|---|
| Phalanx depth between the knuckles | 12 (x −6 … +6), R 8 back humps, tip R 6 | palm x min −6.000 on all three, 0 back vertices outside x 6 + the R 8 humps, tip radius 6.000 (verify) |
| Width | 18 (|y| ≤ 9); pads 17.8 | phalanges ±9.0, pads ±8.9 (CAD bbox) |
| Joints, ranges (manual base) | v5d's: MCP −2 … 90, sway ±20, crank −1.72 … 59.47 (PIP −2 … 92.8 by the stop block) | MCP extension stop −1.95 (heels on the fork), flexion free to 90.5 (no printed stop, as v5d; first contact 92.2 at sway −8.1), sway −19.99 … 19.98, crank −1.72 … 59.44 by the finger's own stops, also at MCP 89.5 (verify) |
| DIP coupling | ≤ 3° from v5 (user rule 2026-12-13) | max 1.93° from v5 over PIP 0 … 92.8; build table vs closed form 0.0002 (verify) |
| Walls at the pad slots | ≥ 1.35 (3 perimeters) | min 1.35 (proximal slot 0 undercut corner); middle 1.39, distal 1.72 (verify) |
| Walls between own cuts | ≥ 1.2 (user floor 2026-12-10) | min 1.23 (proximal slot 1 / dimple 1, user floor 1.2 − 0.02) (verify) |
| Pads seated | gap ≥ 0.08, no overlap; drawn fit 0.1 per face (tongue to slot, seat 0.1: padsv5 FIT / SEAT) | all 12 pads: no overlap, gap 0.100 (distal 0.095, tip-wrap tessellation) (verify) |
| Snap retention | ±1 mm moves only the bump into the dimple wall | overlap 0.275 mm³ per bump at ±1 mm (proximal 2 bumps 0.550), nothing else (verify) |
| Slide-out path | out along +Y, finger fitted, nothing in the way | 13 copies to 19.5 mm: only the bump touches its phalanx, all 12 pads (verify) |
| Pads at the fist | PIP 92.5 at 5 MCP / sway poses: no contact, ≥ 0.1 | no overlap, closest 0.375 (middle pad GRIP-0331 to the proximal) at all 5 poses (verify) |
| Kept v5d parts | same solids as v5d's exports | 0272 / 0273 / 0274 same solid, 0275 / 0204 STL bytes identical (verify) |
| Collision with play, manual base | no overlap > 0.02 at 8568 poses × 5 play cases | 8568 poses × 5 cases (drawn + 4 play-end cases), 1894 / 1469 pairs: no overlap > 0.02; deepest touch 0.017 (two ball-joint sockets, case 2, within mesh tolerance), closest finger pair 0.018 (fork / proximal heel at the extension stop); curl lever to cap 1.3 with play (SCAN_MANUAL, 8/8) |
| Servo base + swap | no overlap with base bodies; finger slides out of both bases | 8568 poses, 1168 pairs with a base body (frame, 3 SCS0009, horns, horn hardware): no overlap > 0.02, inputs ≥ 0.547 apart, servos ≥ 1.76 from the finger side; swap: the finger slides −X 45 mm off both bases with no overlap (SCAN_SERVO, 8/8) |
| Print | 0 islands in the print direction, 0 slicer warnings | islands.py: 0 on every kit part (verify); plates: 0 warnings (below) |
| Phalanx volume (mm³, P / M / D, slotted) | concept S1 6896.8 / 3673.8 / 3649.8 (on v5b) | 6907.2 / 3692.0 / 3655.5 (v5d holes and reliefs) |

## Changing pads

**Out:** finger straight (or curled a little), thumb on the pad's −Y end, push it toward +Y: the snap bump clicks out of its dimple, then it slides out along its dovetail. **In:** the new pad from the +Y side, tongue(s) into the slot(s), slide toward −Y until it clicks (bump in the dimple) and sits flush with the phalanx's sides. Proximal has two tongues, middle and distal one; the distal tip pad slides along the tip's slot at 118°. Nothing else comes off; the finger stays on its base. Snap push-out estimates (padsv5 model, 90A … 95A): S5 / S7 / lattice ~4.5 … 9.6 N proximal, 1.8 … 3.8 N middle, 5.6 … 12.2 N distal; S6 proximal **11.7 … 25.3 N** (short snap cell: may be hard by thumb). **NEEDS PRINT TEST** (the coupons give the feel).

## Holes and fits (all NEEDS PRINT TEST)

v5d's dowel layout and fits are unchanged (press Ø3.1 + CA if loose, turning Ø3.02 reamed 3.0 H7, M2 stud taps Ø1.6, MCP dowels glued in the fork cheeks): see [v5d: Holes and fits](../v5d_metal-hardware/README.md). New: the slim DIP link's P1 / D1 holes (same Ø3.1 press in the phalanx, Ø3.02 turning in the link), and the pad dovetails (slot depth 1.8 proximal / distal, 1.35 middle; seat gap 0.1 per side drawn, as the coupons).

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**21 prints from 20 STL files.** Quantities counted from the assembly `cad/GRIP-9041_assy-finger-slim-pads.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0204_cap-journal-d8_X1.stl` | CAP, RETAINING, PRESS ON D8 JOURNAL END | PETG, FDM |
| 1 | `GRIP-0272_link-dorsal-curl-dowel_X1.stl` | LINK, DORSAL, AS GRIP-0207 WITH D3 DOWEL TURNING HOLES 3.02, CUT ROUND THE E BALL SOCKET, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0273_crank-plate-curl-up1-dowel_X1.stl` | PLATE, BELL CRANK, CURL, +Y SIDE (UP1), AS GRIP-0205 X2 WITH D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0274_crank-plate-curl-up2-dowel_X1.stl` | PLATE, BELL CRANK, CURL, -Y SIDE (UP2, MIRROR OF GRIP-0273), D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0275_fork-sway-knuckle-dowel_X1.stl` | FORK, SWAY, AS GRIP-0203 X3 (D8 JOURNAL, BED-EDGE CHAMFERS) WITH MCP DOWELS PRESSED + GLUED IN THE CHEEKS (3.1), NO FLEX STOP LIP, NARROW LOBES, CHEEK FLATS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0326_phalanx-proximal-slim-pads_X1.stl` | PHALANX, PROXIMAL, AS GRIP-0268 TRIMMED TO 12 MM DEEP ABOVE Z 76.2 (R 8 BACK HUMP AT THE PIP), 2 PAD DOVETAIL SLOTS + 2 SNAP DIMPLES, PIP STOP BLOCK, SLIM DIP LINK P1, ARTICULATED FINGER V5G | PLA, FDM |
| 1 | `GRIP-0327_phalanx-middle-slim-pads_X1.stl` | PHALANX, MIDDLE, AS GRIP-0269 TRIMMED TO 12 MM DEEP (R 8 BACK HUMPS AT PIP / DIP), 1 PAD DOVETAIL SLOT + SNAP DIMPLE, SLIM DIP LINK SWEEP, ARTICULATED FINGER V5G | PLA, FDM |
| 1 | `GRIP-0328_phalanx-distal-slim-pads_X1.stl` | PHALANX, DISTAL, AS GRIP-0270 TRIMMED TO 12 MM DEEP, TIP R 6 ABOUT Z 146.5, 1 PAD DOVETAIL SLOT AT 118 DEG + SNAP DIMPLE, SLIM DIP LINK D1, ARTICULATED FINGER V5G | PLA, FDM |
| 1 | `GRIP-0329_link-dip-inner-slim_X1.stl` | LINK, DIP, INNER, SLIM FINGER: P1 (0, 4.75) / D1 (-2.75, 4.5), BAR 2.4 X 2.4, D3 DOWEL TURNING HOLES 3.02, ARTICULATED FINGER V5G | PLA, FDM |
| 1 | `GRIP-0330_pad-slim-proximal-lattice-gyroid_X1.stl` | PAD, TPU, SLIM PROXIMAL, LATTICE A: SOLID BOX ENVELOPE 6.5 DEEP (4.5 BELOW THE PALM STEP), SLICER GYROID 15 % PER-OBJECT SETTING (AS GRIP-0251), 2 DOVETAIL TONGUES + SNAP BUMPS | TPU 90A, FDM |
| 1 | `GRIP-0331_pad-slim-middle-lattice-gyroid_X1.stl` | PAD, TPU, SLIM MIDDLE, LATTICE A: SOLID BOX ENVELOPE 7.5 DEEP, SLICER GYROID 15 % PER-OBJECT SETTING (AS GRIP-0251), DOVETAIL TONGUE + SNAP BUMP | TPU 90A, FDM |
| 1 | `GRIP-0332_pad-slim-distal-lattice-gyroid_X1.stl` | PAD, TPU, SLIM DISTAL TIP WRAP, LATTICE A: SOLID BOX ENVELOPE 6.5 DEEP, SLICER GYROID 15 % PER-OBJECT SETTING, DOVETAIL TONGUE + SNAP BUMP | TPU 90A, FDM |
| 2 | `GRIP-0333_pad-slim-proximal-pillow-finray-c1_X1.stl` | PAD, TPU, SLIM PROXIMAL, PILLOW FIN RAY CROWN 1, CORNERS R 2, 6.5 DEEP (SLIM S5 / S7 PROXIMAL, AS GRIP-0265), 2 DOVETAIL TONGUES + SNAP BUMPS | TPU 90A, FDM |
| 1 | `GRIP-0334_pad-slim-middle-pillow-finray-c1_X1.stl` | PAD, TPU, SLIM MIDDLE, PILLOW FIN RAY CROWN 1, CORNERS R 2, 7.5 DEEP (SLIM S5, AS GRIP-0265), DOVETAIL TONGUE + SNAP BUMP | TPU 90A, FDM |
| 1 | `GRIP-0335_pad-slim-distal-pillow-finray-c1_X1.stl` | PAD, TPU, SLIM DISTAL TIP WRAP, PILLOW FIN RAY CROWN 1, CORNERS R 2, 6.5 DEEP (SLIM S5), DOVETAIL TONGUE + SNAP BUMP | TPU 90A, FDM |
| 1 | `GRIP-0336_pad-slim-proximal-pillow-hollow_X1.stl` | PAD, TPU, SLIM PROXIMAL, HOLLOW PILLOW CROWN 1, CORNERS R 2, 6.5 DEEP, SNAP CELLS + AIR CHAMBER (SLIM S6, AS GRIP-0266), 2 DOVETAIL TONGUES + SNAP BUMPS | TPU 90A, FDM |
| 1 | `GRIP-0337_pad-slim-middle-pillow-hollow-c2_X1.stl` | PAD, TPU, SLIM MIDDLE, HOLLOW PILLOW CROWN 2, CORNERS R 2, 7.5 DEEP, SNAP CELL + AIR CHAMBER (SLIM S6), DOVETAIL TONGUE + SNAP BUMP | TPU 90A, FDM |
| 1 | `GRIP-0338_pad-slim-distal-pillow-hollow-c2_X1.stl` | PAD, TPU, SLIM DISTAL TIP WRAP, HOLLOW PILLOW CROWN 2, CORNERS R 2, 6.5 DEEP, SNAP CELL + 2 AIR CHAMBERS (SLIM S6), DOVETAIL TONGUE + SNAP BUMP | TPU 90A, FDM |
| 1 | `GRIP-0339_pad-slim-middle-pillow-finray-c2_X1.stl` | PAD, TPU, SLIM MIDDLE, PILLOW FIN RAY CROWN 2, CORNERS R 2, 7.5 DEEP (SLIM S7, AS GRIP-0267), DOVETAIL TONGUE + SNAP BUMP | TPU 90A, FDM |
| 1 | `GRIP-0340_pad-slim-distal-pillow-finray-c2_X1.stl` | PAD, TPU, SLIM DISTAL TIP WRAP, PILLOW FIN RAY CROWN 2, CORNERS R 2, 6.5 DEEP (SLIM S7), DOVETAIL TONGUE + SNAP BUMP | TPU 90A, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
The finger's bought hardware (counted from the assembly script, gen_v5g.write_fasteners), the same set as v5d's / v5f's finger: if you built one of those, reuse its dowels, rods and ball joints (the P1 dowel moves to the slim link's point, same D3 x 16). The pads need no hardware (TPU, slide in, snap bump). Not listed: the base hardware (v5d manual base: 3 PT screws 2.5 x 6 LIB-0029 + 3 large M2.5 washers LIB-0030 for the levers; v5f servo base: the SCS0009 screws), see those versions. Dowel holes: press 3.1 (CA glue if loose), turning 3.02 (ream 3.0 H7). M2 ball studs: drill 1.6, tap M2. MCP dowels: CA in the fork cheek. Fits not printed yet: NEEDS PRINT TEST.

**Shopping list**

| Qty | Item |
|---|---|
| 2 | Ball joint M2 L19, shank sawn to 12 from the ball centre (LIB-0019) |
| 4 | Ball joint M2 L19, socket + D5 ball (LIB-0018) |
| 5 | Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024) |
| 1 | Dowel pin D2 x 8, hardened, m6, ISO 8734 (LIB-0017): not in stock, cut a D2 x 12 to 8.0 |
| 4 | Dowel pin D3 x 4, hardened, m6 (LIB-0011) |
| 4 | Dowel pin D3 x 6, hardened, m6, ISO 8734 style (LIB-0012) |
| 1 | Dowel pin D3 x 8, hardened, m6, ISO 8734 (LIB-0013) |
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) |
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) |
| 5 | Hex nut M2, ISO 4032 / DIN 934 (LIB-0023) |
| 1 | Threaded rod M2 x 11.5, cut from M2 x 300 stock (LIB-0022) |
| 1 | Threaded rod M2 x 20.3, cut from M2 x 300 stock (LIB-0021) |
| 1 | Threaded rod M2 x 36.7, cut from M2 x 300 stock (LIB-0020) |
| 2 | Washer M2, ISO 7089 (LIB-0025) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 4 | Dowel pin D3 x 6, hardened, m6, ISO 8734 style (LIB-0012) | PIP / DIP stub axles: pressed in the middle (PIP) / distal (DIP) tongues 3.1, turning in the parent cheeks 3.02 (ream 3.0 H7) |
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) | M1 (middle ears, dorsal link turns) and D1 (slim distal, DIP link GRIP-0329 turns) |
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) | P1: through the slim proximal's cheeks at the re-fitted DIP link point (0, 4.75 above the PIP), the DIP link GRIP-0329 turns on it |
| 4 | Dowel pin D3 x 4, hardened, m6 (LIB-0011) | Q crank pivot (2 stubs, pressed in the proximal arms, crank plates turn) + MCP (2, pressed and glued (CA) in the fork cheeks, the proximal arms turn on them) |
| 1 | Dowel pin D3 x 8, hardened, m6, ISO 8734 (LIB-0013) | B: pressed in both crank plates, the dorsal link turns on it |
| 1 | Dowel pin D2 x 8, hardened, m6, ISO 8734 (LIB-0017): not in stock, cut a D2 x 12 to 8.0 | E: pressed in both crank plates 2.1, carries the curl rod's ball. Make it from a D2 x 12 (LIB-0034, in stock): abrasive cut-off disc, then chamfer the cut end ~0.3 (no x 12 fits: E lies on the MCP axis between the MCP dowels, which start at y +-4.75; the plates end at y +-4.0). Alternative: an 8.0 piece of M2 threaded rod (LIB-0035 stock) with CA |
| 4 | Ball joint M2 L19, socket + D5 ball (LIB-0018) | knuckle rods: 2 per rod (horn end + lug end) |
| 2 | Ball joint M2 L19, shank sawn to 12 from the ball centre (LIB-0019) | curl rod: both ends (horn K2 + crank E) |
| 1 | Threaded rod M2 x 36.7, cut from M2 x 300 stock (LIB-0020) | long knuckle rod (lower horn K0 to the -Y lug) |
| 1 | Threaded rod M2 x 20.3, cut from M2 x 300 stock (LIB-0021) | short knuckle rod (upper horn K1 to the +Y lug) |
| 1 | Threaded rod M2 x 11.5, cut from M2 x 300 stock (LIB-0022) | curl rod (curl horn K2 to E) |
| 5 | Hex nut M2, ISO 4032 / DIN 934 (LIB-0023) | lock nuts on the rods: 2 per knuckle rod, 1 on the curl rod (horn end) |
| 5 | Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024) | ball studs: 2 lugs (proximal) + 3 inputs (v5d hand shafts or v5f servo horns), into M2 tapped 1.6 holes; the 3 input studs are the screws you take out to move the finger between bases |
| 2 | Washer M2, ISO 7089 (LIB-0025) | under the 2 lug stud screw heads |
<!-- fasteners:end -->

## Print plates

All in `exports/plates/` (X2D, Textured PEI), orientation from `print_orient.json` (load direction for each part noted there). v5g has **no printed pins** (every pin is a steel dowel), so the user rule "PLA bodies, PETG pins" means: **print every rigid part in PLA**.

- **`GRIP-9041_assy-finger-slim-pads_finger_plate1-pla_X1.3mf` — the finger to print:** all 9 rigid finger parts (GRIP-0326 … 0329 + v5d's 0204, 0272 … 0275), PLA Basic, **~15.4 g, ~45 min, 0 slicer warnings (sliced 2026-12-27, with the proximal's support)**.
- **`GRIP-9041_assy-finger-slim-pads_plate3-tpu-90a_X1.3mf` — all 12 pads on one plate:** TPU 90A, **~14.6 g, ~121 min, 0 slicer warnings (plate defaults would be ~14.9 g, ~123 min)**, with per-object settings (lattice pads: gyroid 15 % as the coupon; pillows: 100 %).
- `GRIP-9041_assy-finger-slim-pads_plate2-pla_X1.3mf` (the 4 new rigid parts, PLA, ~12.2 g, ~36 min, 0 warnings) and `GRIP-9041_assy-finger-slim-pads_plate1-petg_X1.3mf` (v5d's 5 kept parts in their PARTS.md material PETG, ~3 g, ~12 min, 0 warnings): what `tools/plates.py` makes per material; use the finger plate instead.
- **Support on one part only:** the slim proximal GRIP-0326 prints on its back (+X) and its x +6 back face starts 2 mm above the R 8 PIP humps and the MCP heels, so it gets **tree support from the build plate** (per-object, `tools/plate_settings_v5g.py`, checked in the written 3MF); without support Bambu really does flag "floating regions" on this part (and also on its palm and on either side: sliced 2026-12-27); the tree support is the fix, and with it the slice has 0 warnings. Separate from that: `tools/audit.py --geometry` once reported a voxel island on GRIP-0326 at z 0.2; that was an audit artefact (a narrow crest notch at the PIP hump, x 7.6 vs 7.935, below its 0.3 mm grid), and audit now re-checks islands on a 0.1 mm grid: 0 islands. Remove the support from the back face (step 0). Every other part prints without support. The distal prints on its −Y side (on its back Bambu warns "floating cantilever").
- **Thin readings (`audit.py --geometry`, SolidCraft `inspect.thickness` ray):** the new parts' thinnest readings at or above 0.3 mm are proximal GRIP-0326 0.30 at (−2.81, 4.25, 61.28), middle 0327 0.38 at (1.17, 0.00, 122.18), distal 0328 0.46 at (−0.78, 9.00, 152.45) and pad 0338 0.34 at (104.31, −8.90, 150.81). These are lower than the v5d parents' thinnest readings (0268 0.32, 0269 0.60, 0270 0.60). Checked on the STLs (2026-12-27): every reading on the new parts and on the parents lies within 0.1 mm of a sharp (90°) edge, except one, 0326 0.55 at 0.33 mm. For local thickness I took 2 × the deepest inside point within radius r of the reading (voxel grid + surface distance). The new readings grow with r: r 0.75 / 1.5 mm reads 0326 0.88 / 1.58 (the 0.55 point 0.88 / 1.42), 0327 0.86 / 1.69, 0328 0.73 / 1.14 (2.53 at r 3: the top corner of the R 6 tip), 0338 0.85 / 1.67. So the material widens away from each point: these are **edge readings, not thin walls**. For comparison, v5d's 0268 at its 0.32 reading measures 0.62 / 0.77 / 0.77 (r 0.75 / 1.5 / 3), a real 0.77 mm feature of the parent that the slim proximal does not have; 0269 / 0270 read 1.44 / 2.56. No geometry changed.
- Slicer output (grams, minutes, warnings, per-object keys): [plates.log](plates.log) (`tools/plates.py` then `post_plates.sh`; the first finger-plate warning in it is from plates.py before the support key is added, the re-slice after it has 0).
- Copies of the plate files are in `~/snap/bambu-studio/common/open/` for Bambu Studio. Nothing was sent to a printer.

## Build plan

Sorting sheet with 1:1 outlines of the printed parts: [docs/GRIP-9041_assy-finger-slim-pads_sort-sheet_A4.pdf](docs/GRIP-9041_assy-finger-slim-pads_sort-sheet_A4.pdf) (the PETG / PLA labels are the PARTS.md materials; print them all in PLA, plates above). All preparation is **step 0**. The finger on the bench is v5d's order (steps 0b … 4b); then the pads (5); then the finger goes on the base you already have (6 … 10: the same steps as v5d's 8 … 11 / v5f's 7 … 10); then a pad swap (11).

[![Sorting sheet](docs/GRIP-9041_assy-finger-slim-pads_sort-sheet_A4_p1.png)](docs/GRIP-9041_assy-finger-slim-pads_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 %).*

**Directions** (every picture shows them in its bottom-left corner): **+Z** up toward the fingertip; **−X** the palm side (the pads), the front of the frame where the inputs and the rods are; **+X** the back; **±Y** the two sides (the pads slide in from +Y).

Each picture colours the parts that step adds and names them on the right; arrows show which way a part is pushed; grey parts are already in place.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do all of this to the loose parts before step 0b, so the build never stops for a reamer, a tap, a cut or glue, and a part that fails its check shows up now. The finger's work is v5d's (same holes, same dowels: v5d README step 0); new are the slim parts' numbers, the proximal's support and the pads. The base (v5d manual or v5f servo) is not in this kit: it is the one you already built. Every fit here is drawn, not printed: **NEEDS PRINT TEST** (fit coupons GRIP-0227 … 0235 for the dowel holes; the pad slide and snap as on the pad coupons GRIP-9030). No dowel can be pressed in beforehand: each one passes through the part it turns in, so the press fits are only started 1 mm and pulled out again.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Needle files: bed-edge lips on fit faces (never on a drum or brake face); Hand reamer Ø3.0 H7 + tap wrench (NOT confirmed in stock: base/README.md says not stated; ask or buy before the build. Without it the Ø3.02 turning holes stay as printed, about 2.9, and bind; NEEDS PRINT TEST with fit coupon GRIP-0228. If a dowel binds in a reamed hole: open it by hand with a Ø3.05 drill (coupon GRIP-0228 decides; USER CHECK)): the dowel turning holes; M2 tap + tap wrench (base/README.md In stock: yes): the five ball-stud holes; Ø1.6 drill bit in a pin vise (by hand) (not in the base/README.md stock list; which tap drills came with the taps is not stated): opening the stud holes before tapping; Rotary tool with an abrasive cut-off disc, safety glasses (not in the base/README.md stock list): cutting the hardened Ø2 dowel (a saw will not cut it) and the M2 rod; Fine file or a deburring tool for metal: chamfering the cut dowel, deburring rod ends; 2 × M2 nut (LIB-0023): running over each cut rod end to clean the thread; Small vice or a flat tool: press fits (push straight); a spare Ø3 × 4 dowel or a Ø2.5 … 3 pin punch as punch for the Q, M1 and P1 depths; Thin + gel (medium) CA glue, toothpick (not in the base/README.md stock list): loose press fits, the MCP dowels (step 8), the curl rod's E-end socket only if it turns too easily (no Loctite: the sockets are plastic); Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out; Hobby knife with a fresh blade: TPU strings and the pads' first-layer lip on the tongues (never on the lattice pads' open gyroid face).
#### GRIP-0326 phalanx-proximal-slim-pads ×1
- [ ] **Clean up:** remove the tree support from the back face (x +6, the only supported part: it prints on its back), then the brim; deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Keep the two palm dovetail slots clean: no string or lip in them. Tool: flush cutter, deburring knife. Check: the back face is smooth enough to slide past the fork bridge; the pad slots take a pad (test below).
- [ ] **Ream:** the PIP cheek holes (2) and the MCP arm holes (2), all drawn Ø3.02 (the turning holes; do NOT ream the P1 cheek holes or the Q arm holes: those hold their dowels). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: a Ø3 dowel turns in each reamed hole by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
- [ ] **Test-fit:** a Ø3 dowel about 1 mm into each Q arm hole (from outside, through the Ø3.4 wall access hole) and each P1 cheek hole (−Y drawn Ø3.1, +Y drawn Ø3.02: both hold the P1 dowel, do not ream them). Tool: spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
- [ ] **Tap:** the two lug ball-stud holes (Ø1.6, M2): drill Ø1.6 by hand through, then tap M2 (only 1.74 / 1.76 mm of thread: go gently). Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw (LIB-0024) turns in by hand and holds; no stripped thread (NEEDS PRINT TEST).
#### GRIP-0327 phalanx-middle-slim-pads ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the two DIP holes (Ø3.02, turning; the DIP dowels are pressed in the distal). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: a Ø3 dowel turns in each by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
- [ ] **Test-fit:** a Ø3 dowel about 1 mm into each PIP tongue hole and each M1 ear hole (Ø3.1 press). Tool: spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
#### GRIP-0328 phalanx-distal-slim-pads ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** a Ø3 dowel about 1 mm into each DIP tongue hole and the D1 hole (Ø3.1 press). Tool: spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
#### GRIP-0329 link-dip-inner-slim ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the P1 and D1 eyes (Ø3.02, turning). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: the link turns on a Ø3 dowel in each eye by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
#### GRIP-0272 link-dorsal-curl-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the B and M1 eyes (Ø3.02, turning). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: the link turns on a Ø3 dowel in each eye by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
#### GRIP-0273 crank-plate-curl-up1-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the Q hole (Ø3.02, turning on the Q stub dowel). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: the plate turns on a Ø3 dowel by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
- [ ] **Test-fit:** the cut E dowel (Ø2.1 press, cut end last) and a Ø3 dowel (B, Ø3.1 press) about 1 mm into their holes. Tool: the cut E dowel, a spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
#### GRIP-0274 crank-plate-curl-up2-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the Q hole (Ø3.02, turning on the Q stub dowel). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: the plate turns on a Ø3 dowel by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
- [ ] **Test-fit:** the cut E dowel (Ø2.1 press, cut end last) and a Ø3 dowel (B, Ø3.1 press) about 1 mm into their holes. Tool: the cut E dowel, a spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
#### GRIP-0275 fork-sway-knuckle-dowel ×1
- [ ] **Clean up:** brim off; deburr the bed-side ends of the cheek holes. Do not file the journal: it has banded bed-side clearance for the elephant foot. Tool: flush cutter, deburring knife. Check: no first-layer lip in the cheek holes.
- [ ] **Test-fit:** a Ø3 × 4 dowel about 1 mm into each MCP cheek hole (Ø3.1 press; it is glued there in step 8). Tool: Ø3 × 4 dowel (LIB-0011), fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
- [ ] **Test-fit:** the journal into the sway bore of the base you use (manual frame GRIP-0220 Ø8.2, or servo frame GRIP-0216), from the front, then out again. Tool: fingers. Check: it slides in past the bore's bed-side edge and turns freely, without filing; if you have to file, note how much (NEEDS PRINT TEST).
#### GRIP-0204 cap-journal-d8 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the bore is round; it is pressed onto the journal in step 8.
#### Steel: the E dowel (Ø2 × 8, made from a Ø2 × 12 LIB-0034)
- [ ] **Cut:** a Ø2 × 12 dowel (LIB-0034, in stock) to 8.0 long (a × 12 does not fit: E lies on the MCP axis between the MCP dowels). Clamp it in the vice, cut with the abrasive disc, cool it in water. Tool: rotary tool + abrasive cut-off disc (not in the base/README.md stock list), small vice, safety glasses. Check: length 8.0 (7.9 … 8.1) with calipers.
- [ ] **Chamfer:** the cut end about 0.3 × 45°, no burr left (it is pressed in cut end last). Tool: fine file or the disc's edge, then deburring tool. Check: the cut end slides into a Ø2 bore without catching; the ball (LIB-0018, Ø2 bore) slides over the dowel.
- [ ] **Check:** alternative if no cut-off disc: an 8.0 piece of M2 threaded rod (LIB-0035 stock), pressed with CA in step 1 (the ball does not turn on it). Tool: calipers. Check: 8.0 long, ends deburred.
#### Steel: the three M2 rods (LIB-0035 stock) and the curl-rod sockets
- [ ] **Cut:** M2 rod to 36.7 (knuckle rod 0, LIB-0020), 20.3 (knuckle rod 1, LIB-0021) and 11.5 (curl rod, LIB-0022) as in [Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads); deburr and run an M2 nut over each cut end. Tool: rotary tool + cut-off disc (or a fine hacksaw), file, M2 nut. Check: lengths ±0.2 with calipers; a nut runs over both ends by hand.
- [ ] **Cut:** the shanks of the two curl-rod sockets (LIB-0019) to 12 mm from the ball centre. Tool: fine saw or the cut-off disc, knife. Check: 12.0 from the ball centre (measure to the ball collar + 2.5); the bore is still open (the rod starts in it).
- [ ] **Pre-glue:** make up the rods as in [Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads) steps 2 … 3: knuckle rods with a lock nut at each end, curl rod with one nut at the horn end. Set each length by holding the rod and turning one socket on it, by half turns (0.2 mm each, M2 pitch 0.4): turning the rod itself screws it into one socket as far as out of the other (both ends right-hand), so the length does not change. Ball centres 55.21 / 38.90 / 26.57 = **over the two socket heads 62.71 / 46.40 / 34.07** (centres + 7.5, head Ø7.5; or across the ball collars, centres + 2.8: 58.01 / 41.70 / 29.37). The two eyes of each rod sit at 90° to each other: the horn-end eye faces the front (−X, its stud runs along X), the lug / E-end eye faces the side (stud along Y); half turns keep that. Lock the nuts. The curl rod's E-end socket has no room for a nut: its own self-tapped thread holds it (the socket is plastic: vault Workshop-Hardware-Stock); if it turns too easily on the rod, a small drop of gel CA on the rod thread before you screw the socket on. No Loctite: an anaerobic thread locker may not cure in a plastic thread and can craze it. Tool: calipers, 2 small spanners or pliers, gel CA if needed. Check: over the socket heads 62.71 / 46.40 / 34.07 within ±0.1 (0.2 mm, one half turn, is the finest step); eyes at 90°; **USER CHECK:** confirm on a real ball joint that the head is Ø7.5 and the collars Ø2.8 (the figures come from Pollen's simulation mesh, base/m2_ball-joint/SOURCE.md, not a vendor drawing); the balls snap in and swivel; the rods are not touched again until they go on the finger (curl rod in step 1, knuckle rods in step 9); USER CHECK the socket material and that its thread grips. Wait 10 min (gel CA handling time, if you used it: my assumption, the time on your bottle wins) before you use the part.
#### Glue for step 8 (MCP dowels, gel CA)
- [ ] **Test-fit:** the two Ø3 × 4 MCP dowels (LIB-0011) dry, loose parts: through a fork cheek hole into a reamed proximal arm hole; pull them out again. Tool: fingers. Check: the arm turns on the dowel; the dowel grips in the cheek.
- [ ] **Pre-glue:** put the gel CA and a toothpick next to the bench and read the bottle's open time; step 8 glues only the outer 1.5 mm of each dowel in the cheek, during assembly (the dowel passes the cheek into the arm, so it cannot be glued before). Tool: gel (medium) CA, toothpick. Check: the nozzle is not blocked: a drop comes out on scrap.
#### Hardware count
- [ ] **Check:** count the bought parts against the Fastener BOM shopping list: dowels Ø3 × 4 (4), × 6 (4), × 8 (1), × 10 (2), × 16 (1), the cut E dowel, 6 ball joints, 5 M2 nuts (rod lock nuts), the M2 × 300 rod stock, 5 M2 × 8 button screws, 2 M2 washers (the same set as v5d's / v5f's finger: reuse it). Tool: the sorting sheet. Check: every line of the shopping list is on the bench.
#### GRIP-0330 pad-slim-proximal-lattice-gyroid ×1
- [ ] **Clean up:** brim off; cut TPU strings off the tongues and the snap bump with the knife; do NOT trim the open gyroid grip face (it is the lattice) . Tool: flush cutter, hobby knife. Check: the tongues are clean along their whole length; the bump is whole.
- [ ] **Test-fit:** slide the pad into its own slot(s) on the loose phalanx from the +Y side until the bump clicks into the dimple, then push it out again toward +Y (thumb on the -Y end). Tool: fingers. Check: it slides in with light thumb pressure, clicks, and does not fall out when shaken; it comes out by thumb. Too tight: clean the tongue; loose: note it (NEEDS PRINT TEST, drawn fit 0.1 per side as the coupons).
#### GRIP-0331 pad-slim-middle-lattice-gyroid ×1
- [ ] **Clean up:** brim off; cut TPU strings off the tongues and the snap bump with the knife; do NOT trim the open gyroid grip face (it is the lattice) . Tool: flush cutter, hobby knife. Check: the tongues are clean along their whole length; the bump is whole.
- [ ] **Test-fit:** slide the pad into its own slot(s) on the loose phalanx from the +Y side until the bump clicks into the dimple, then push it out again toward +Y (thumb on the -Y end). Tool: fingers. Check: it slides in with light thumb pressure, clicks, and does not fall out when shaken; it comes out by thumb. Too tight: clean the tongue; loose: note it (NEEDS PRINT TEST, drawn fit 0.1 per side as the coupons).
#### GRIP-0332 pad-slim-distal-lattice-gyroid ×1
- [ ] **Clean up:** brim off; cut TPU strings off the tongues and the snap bump with the knife; do NOT trim the open gyroid grip face (it is the lattice) . Tool: flush cutter, hobby knife. Check: the tongues are clean along their whole length; the bump is whole.
- [ ] **Test-fit:** slide the pad into its own slot(s) on the loose phalanx from the +Y side until the bump clicks into the dimple, then push it out again toward +Y (thumb on the -Y end). Tool: fingers. Check: it slides in with light thumb pressure, clicks, and does not fall out when shaken; it comes out by thumb. Too tight: clean the tongue; loose: note it (NEEDS PRINT TEST, drawn fit 0.1 per side as the coupons).
#### The 9 pillow pads (GRIP-0333 ×2, 0334 … 0340)
- [ ] **Clean up:** brim off; cut TPU strings off the tongues and the snap bump with the knife. Tool: flush cutter, hobby knife. Check: the tongues are clean along their whole length; the bump is whole.
- [ ] **Test-fit:** slide the pad into its own slot(s) on the loose phalanx from the +Y side until the bump clicks into the dimple, then push it out again toward +Y (thumb on the -Y end). Tool: fingers. Check: it slides in with light thumb pressure, clicks, and does not fall out when shaken; it comes out by thumb. Too tight: clean the tongue; loose: note it (NEEDS PRINT TEST, drawn fit 0.1 per side as the coupons).
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet (print at 100 %), the prepared ones with their checks done; the pads in four rows by design (lattice, S5, S6, S7) so they do not get mixed up. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**0b. Bench: rods.** The three rods are made up in step 0 (prepared in step 0: cut, sockets on, ball centres set, nuts locked, the curl rod's E-end socket set), exactly as v5d's ([v5d: Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads)): over the two socket heads knuckle rod 0 62.71, knuckle rod 1 46.40, curl rod 34.07 (±0.1), eyes at 90°. If you already have v5d's / v5f's finger, reuse its rods as they are.

![step0_rods](docs/build/step0_rods.png)

**1. Bench: the curl crank.** As v5d step 1: curl rod's E-end socket on a ball, crank plate UP2 (GRIP-0274) down, ball on its E hole with the dorsal link (GRIP-0272) on B, crank plate UP1 (GRIP-0273) on top, E dowel (Ø2 × 8, chamfered end last) through both plates and the ball, then the B dowel (Ø3 × 8), both from +Y. Rod and link must swing freely (prepared in step 0).

![step1_crank-bench](docs/build/step1_crank-bench.png)

**2. Bench: crank into the proximal.** Crank between the slim proximal's (GRIP-0326) root arms from the back, curl rod hanging down; a Ø3 × 4 Q dowel into each arm from outside through the Ø3.4 access hole until its end is **2.85 below the wall's outer face** (as v5d: a spare dowel as punch stands 1.15 out). +Y first, check the crank turns.

Warning: do not push the Q dowels deeper; nothing stops them, and past this depth they stick into the crank gap.

![step2_proximal-bench](docs/build/step2_proximal-bench.png)

**3. Bench: middle.** Slim middle (GRIP-0327, ears to the back) into the proximal's fork, a Ø3 × 6 dowel into each PIP hole from outside until flush with the cheek's outer face, never deeper. Curl the middle to about 35° and press the M1 dowel (Ø3 × 10) through the ears and the dorsal link from +Y until centred (as v5d step 3).

Warning: the PIP stubs have no stop: pressed deeper than flush, a stub's inner end rubs the DIP link.

![step3_middle-bench](docs/build/step3_middle-bench.png)

**4a. Bench: DIP link on the distal.** Slim DIP link (GRIP-0329, bar 2.4 × 2.4: thinner than v5d's, handle it gently) between the slim distal's (GRIP-0328) tongues, D1 dowel (Ø3 × 10) from +Y until centred (nothing stops it: measure both ends).

![step4a_distal-bench](docs/build/step4a_distal-bench.png)

**4b. Bench: distal.** Distal into the middle's fork, a Ø3 × 6 dowel into each DIP hole until flush, then the P1 dowel (Ø3 × 16) from +Y through the proximal's cheeks and the DIP link's lower eye (now 4.75 above the PIP axis) until both ends sit under the cheek faces (push the last mm with a spare dowel). Curl the finger by hand: PIP stops on the stop block at about 93°, the DIP follows.

![step4b_distal](docs/build/step4b_distal.png)

**5. Bench: pads.** Pick a set (the lattice set is drawn). Each pad from the **+Y side**: its tongue(s) into the slot(s), slide toward −Y until the bump clicks into the dimple and the pad is flush with both sides of the phalanx. Proximal (2 tongues) first, then middle, then the distal tip pad along its slot at 118°.

![step5_pads](docs/build/step5_pads.png)

**5b. The other three sets.** Put the S5 pillow fin-ray (GRIP-0333 / 0334 / 0335), S6 hollow pillow (GRIP-0336 / 0337 / 0338) and S7 pillow crown 2 (GRIP-0333 / 0339 / 0340) pads each in their own labelled bag: they look alike from the outside (S5 and S7 share the proximal GRIP-0333; the S7 middle and distal have the stronger crown, the S6 pads are hollow). In the CAD they sit behind the frame so the print list counts them.

![step5b_other-sets](docs/build/step5b_other-sets.png)

**6. Your base.** The v5d manual base (frame GRIP-0220, hand shafts GRIP-0276 / 0277 / 0278, levers GRIP-0224 ×2 + GRIP-0236, built as v5d steps 5 … 7) is drawn; the v5f servo base (GRIP-0216 + 3 SCS0009 + horns GRIP-0304 / 0305 / 0306, v5f steps 5 … 6) takes the finger the same way. If a finger is on it: the three horn stud screws out (K0 / K1 / K2, balls stay in the rods), cap off, fork out to the front ([v5f: Swapping the finger between bases](../v5f_metal-servo/README.md#swapping-the-finger-between-bases)).

![step6_base](docs/build/step6_base.png)

**7. Fork.** Fork (GRIP-0275) journal into the sway bore from the front, journal cap (GRIP-0204) pressed on from behind.

![step7_fork](docs/build/step7_fork.png)

**8. Finger.** Finger (with its pads) between the fork cheeks, a Ø3 × 4 MCP dowel into each cheek (press, 0.25 proud), gel CA on the outer 1.5 mm of each dowel in the cheek (prepared in step 0: glue and toothpick at hand). The arms must turn on the dowels.

![step8_finger](docs/build/step8_finger.png)

**9. Knuckle rods on the lugs.** Top socket of each knuckle rod on its ball, M2 × 8 + washer through the ball into the tapped lug (prepared in step 0): long rod on the −Y lug, short rod on the +Y lug.

![step9_lug-rods](docs/build/step9_lug-rods.png)

**10. Inputs.** Lower sockets on their balls, an M2 × 8 through each ball into the shaft arm (manual base) or horn (servo base) from the front: curl rod first (K2, top), then K0 (lowest, long rod), then K1 (middle, short rod, on its boss). Manual base: both side levers the same way = flex, opposite = sway, top lever = curl. Servo base: v5f's horn limits.

![step10_horn-balls](docs/build/step10_horn-balls.png)

**11. Swap a pad.** Finger straight on its base: thumb on the pad's −Y end, push it toward +Y until the bump clicks out, slide it out; the next design goes in from +Y until it clicks (as step 5). Keep each set in its own bag.

![step11_swap-pads](docs/build/step11_swap-pads.png)

### Part sizes

| Part | Name | Size x × y × z (mm, model frame) |
|---|---|---|
| GRIP-0204 | cap-journal-d8 | 3.0 × 12.0 × 12.0 |
| GRIP-0272 | link-dorsal-curl-dowel | 8.6 × 2.4 × 51.2 |
| GRIP-0273 | crank-plate-curl-up1-dowel | 14.2 × 4.1 × 18.8 |
| GRIP-0274 | crank-plate-curl-up2-dowel | 14.2 × 1.2 × 18.8 |
| GRIP-0275 | fork-sway-knuckle-dowel | 41.8 × 22.0 × 11.2 |
| GRIP-0326 | phalanx-proximal-slim-pads | 16.4 × 18.0 × 56.4 |
| GRIP-0327 | phalanx-middle-slim-pads | 16.8 × 18.0 × 43.4 |
| GRIP-0328 | phalanx-distal-slim-pads | 14.0 × 18.0 × 32.4 |
| GRIP-0329 | link-dip-inner-slim | 8.8 × 2.4 × 30.8 |
| GRIP-0330 | pad-slim-proximal-lattice-gyroid | 8.3 × 17.8 × 20.5 |
| GRIP-0331 | pad-slim-middle-lattice-gyroid | 8.9 × 17.8 × 8.5 |
| GRIP-0332 | pad-slim-distal-lattice-gyroid | 21.5 × 17.8 × 14.1 |
| GRIP-0333 | pad-slim-proximal-pillow-finray-c1 | 8.3 × 17.8 × 20.5 |
| GRIP-0334 | pad-slim-middle-pillow-finray-c1 | 8.8 × 17.8 × 8.5 |
| GRIP-0335 | pad-slim-distal-pillow-finray-c1 | 19.1 × 17.8 × 14.0 |
| GRIP-0336 | pad-slim-proximal-pillow-hollow | 8.3 × 17.8 × 20.5 |
| GRIP-0337 | pad-slim-middle-pillow-hollow-c2 | 8.8 × 17.8 × 8.5 |
| GRIP-0338 | pad-slim-distal-pillow-hollow-c2 | 17.9 × 17.8 × 13.9 |
| GRIP-0339 | pad-slim-middle-pillow-finray-c2 | 8.8 × 17.8 × 8.5 |
| GRIP-0340 | pad-slim-distal-pillow-finray-c2 | 17.9 × 17.8 × 13.9 |

The base's parts (v5d manual: GRIP-0220, 0276 … 0278, 0224, 0236; v5f servo: GRIP-0216, 0304 … 0306) are in [v5d's](../v5d_metal-hardware/README.md#part-sizes) and [v5f's](../v5f_metal-servo/README.md#part-sizes) part sizes.

## Not checked

- **Every fit** (v5d's dowel fits, M2 taps, MCP glue; the slim DIP link's eyes; the pad dovetails, seats and snap bumps on the slim phalanges): fit coupons GRIP-0227 … 0235 and the pad coupons give hints, nothing on this finger is printed. **NEEDS PRINT TEST.**
- **Pad grip and compliance on the finger:** the user's ranking is from the coupons; the slim sets are deeper (lattice 6.5 / 7.5 / 6.5 vs the coupon's 4.5) and the middle / distal pads are new shapes. **NEEDS PRINT TEST.**
- **Lattice slicer settings on the distal pad** (end face down, 2 walls as grip skin, open end faces): my assumption. **NEEDS PRINT TEST.**
- **Snap push-out forces** are model estimates (padsv5); S6 proximal ~2.7× the others.
- **Proximal support** (tree from the plate under the back face): removal and the back-face finish, the ridge between the slots and the slot lips printed across the layers. **NEEDS PRINT TEST.**
- **Strength of the slim phalanges** (12 mm instead of 16, slots in the palm): not computed (no FE); the walls behind every slot are ≥ 1.35 (verify). **NEEDS PRINT TEST** under load.
- **Servo base**: v5f's own Not-checked list applies (servo screws, direction, backlash, no printed MCP stop).
- Ball joint dimensions and the 25.9° swing limit are from listings (as v5d).
- Pads with the finger moving fast or against an object (TPU friction while sliding along the slot under load) are not modelled.
