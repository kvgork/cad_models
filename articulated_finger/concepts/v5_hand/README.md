# v5 hand concepts: H2 (2 fingers + thumb) and H3 (3 fingers + thumb), each with thumb T1 or T2

Concept models only: **no part numbers, no exports, no plates, no sort sheet.** Every fit, stop, brake, screw length and force on this page is a draft: **NEEDS PRINT TEST**.

Asked for (user, 2026-12-07): "Now based on v5b create a concept for a thumb to use with a hand consisting of v5b fingers. Then create a concept of a complete hand that can be attached to the gripper tester and my so-101 arm". Intake answers (user, 2026-12-07): drive "Manual now, servo-ready"; thumb "One sub version for 1 [v5 finger, 3 DOF, fixed angled base] and one sub version for 2 [v5 + rotating base, 4 DOF]"; fingers "Start with a 2+thumb and then a 3+thumb".

- **Thumb:** [THUMB.md](THUMB.md) (T1 = v5 finger on a fixed angled base, 3 DOF; T2 = plus a turning base, 4 DOF; 37/37 checks in [`cad/thumb.verify.log`](cad/thumb.verify.log)). Summary: the v5 finger maps onto a thumb unchanged (metacarpal = proximal, CMC swing = MCP flexion, abduction = sway, curl = MCP + IP). It opens upward beside the palm and opposes forward-down, so the pads meet face to face. T2's turn is only −37.5 … −30° (the index finger is in the way beyond) and gains ~1.5° of pad alignment, so T1 is recommended there.
- **Hands (this page):** both thumbs built into both hands, so four assemblies. Building and checking each hand with both thumbs was the coordinator's assumption, not a user decision.

| | **H2: index + middle + thumb** | **H3: index + middle + ring + thumb** |
|---|---|---|
| Open, thumb T1 | ![H2 T1 open](docs/H2_T1_open.png) | ![H3 T1 open](docs/H3_T1_open.png) |
| Open, thumb T2 | ![H2 T2 open](docs/H2_T2_open.png) | ![H3 T2 open](docs/H3_T2_open.png) |
| Pinch thumb–index (T1) | ![H2 pinch index](docs/H2_T1_pinch-index.png) | ![H3 pinch index](docs/H3_T1_pinch-index.png) |
| Pinch thumb–middle (T1) | ![H2 pinch middle](docs/H2_T1_pinch-middle.png) | ![H3 pinch middle](docs/H3_T1_pinch-middle.png) |
| Tripod thumb + index + middle (T1) | ![H2 tripod](docs/H2_T1_tripod.png) | ![H3 tripod](docs/H3_T1_tripod.png) |
| Fingers swayed away from the thumb (MCP 45, PIP 90, at their sway envelope − 1°) | ![H2 swayed](docs/H2_T1_fingers-swayed.png) | ![H3 swayed](docs/H3_T1_fingers-swayed.png) |
| On the SO-101 wrist (roll 0) | ![H2 on SO-101](docs/H2_T1_on-so101.png) | ![H3 T2 on SO-101](docs/H3_T2_on-so101.png) (T2) |
| On the gripper tester (GRIP-0002 on GRIP-0001) | ![H2 on tester](docs/H2_T1_on-tester.png) | ![H3 T2 on tester](docs/H3_T2_on-tester.png) (T2) |

Colours: orange = thumb phalanges, grey = finger lanes and thumb brick, dark grey = palm, blue = knobs; vendor parts in their own colours.

Files: model `tools/handv5.py` (lanes, palm/mount numbers, wrist and tester frames, mass, tripod fit), generator `tools/gen_v5_hand.py` (`--pictures` renders `docs/`), verifier `tools/verify_v5_hand.py`, CAD `cad/H2_hand-2f_T1/T2.json/.sc`, `cad/H3_hand-3f_T1/T2.json/.sc`, module files `cad/F_lane-manual`, `cad/F_lane-servo`, `cad/T1_thumb-3dof_module`, `cad/T2_thumb-4dof-turn_module` (.json/.sc), log [`cad/hand.verify.log`](cad/hand.verify.log).

## What it is

- **Finger lanes = the v5 finger (unchanged parts) on a new concept brick.** Each lane is the v5 finger with v5b's manual brick at v5a's lane width (27 in a pitch of 28): three Ø12 hand shafts with printed friction brakes on **v5a's servo output axes**, ending in three Ø14 knobs behind the brick (the same drive as the thumb, THUMB.md). Lanes at pitch **28**: index y 0, middle y −28, ring y −56 (hand frame = the index lane's frame: index MCP at (0, 0, 60.5), palm side −X, fingers +Z, +Y toward the thumb). The verifier compares every lane's v5 parts with the same parts of the v5a finger (GRIP-0200 X2 … 0215, GRIP-0165/0169/0170/0171, concept names in the CAD): volumes equal. The brick (frame), the three hand shafts and the knobs are new concept parts: they match neither v5a's nor v5b's by volume (v5b's frame is 30 wide and its levers stick out ±36).
- **Servo-ready, the swap shown on one lane:** `F_lane-servo` is v5a's servo brick (3 SCS0009). The verifier builds H2 T1 with the index lane swapped for it, checks that its horn axes are the manual lane's shaft axes (0.00000 mm) and that it fits the palm next to the middle lane and the thumb (no overlap). The palm only holds the brick bottom, where both bricks are the same.
- **Thumb:** the T1 or T2 module from THUMB.md at the same pose (CMC (−27.58, 21.94, 31.44), opp 34°, tilt 31°, pitch 13°, turn −35°). The thumb-side palm face is y 13.5 in both hands, so H3 needed no new pose fit: the ring lane is on the far side.
- **One palm part per hand** (`palm_P`, PETG): a 5 mm floor under all lanes (x 4.5 … 35.8, z −23.6 … −18.6) and under the thumb brick, with a riser on the thumb side up to the thumb brick's bottom. Each brick (and, for T2, the module at every 0.5° of its turn range, plus the arm space in front of it) is cut out of the palm with 0.5 mm room, so the palm never reaches into a moving part. Under the floor is a pedestal (Ø22 × 6) with the mount.
- **Mount (same on both placements):** the STS3215 horn interface of GRIP-0002, copied from its script: **recess Ø20.0 × 1.0** for the horn boss Ø19.6 × 0.9 (0.2 per side, 0.1 deep play), **4 × Ø3.4 on a Ø14 circle (R 7, ±4.9497) at 45°**, Ø6.5 counterbores from the floor top (the screws go in from above before the lanes, a Ø7 × 2 pocket clears the horn screw head). Mount point (hand frame): H2 (20, −6, −28.6), H3 (20, −20, −28.6), under the lanes near the centre of mass.
  - **SO-101:** the palm replaces the follower (LIB-0005) on the wrist-roll horn; 4 × M3 into the horn (**M3 × 6 assumed, NEEDS CHECK**: horn thread depth not measured).
  - **Tester:** GRIP-0002 (unchanged) slides into the GRIP-0001 baseplate dovetail as in GRIP-9001, its horn boss in the palm recess, 4 × M3 down through the palm into its Ø4 inserts (**M3 × 10 assumed, NEEDS CHECK**). No new tester part.
- **Fastenings not drawn yet:** lane bricks to the palm floor and the thumb brick/base to the riser (concept: the palm is drawn as a seat only; screws or a dovetail for each brick come with the print kit).

## Comparison

Volumes, bounding boxes and body counts measured on the built .sc; mass = printed volume × PETG 1.27 g/cm³ × 0.55 effective fill (my assumption: walls + 15 % infill on parts this small; screws not counted). Size = as built (thumb at its as-built pose swung across the front, which sets the x depth; the palm + lanes block alone is 53.6 deep, x −9.3 … 44.3).

| | H2 + T1 | H2 + T2 | H3 + T1 | H3 + T2 |
|---|---|---|---|---|
| Width (y) | 110.8 | 113.0 | 138.8 | 141.0 |
| Height (z, palm bottom to fingertips) | 182.1 | 182.1 | 182.1 | 182.1 |
| Depth (x, as built) | 158.5 | 190.5 | 158.5 | 190.5 |
| Palm part volume | 13.6 cm³ | 12.9 cm³ | 18.0 cm³ | 17.3 cm³ |
| Printed volume / mass | 283.8 cm³ / 198 g | 301.6 cm³ / 211 g | 375.1 cm³ / 262 g | 392.8 cm³ / 274 g |
| Bodies in the model (palm + modules; incl. printed pins) | 113 | 115 | 150 | 152 |
| Hand inputs (knobs) | 9 | 10 | 12 | 13 |
| Pinch thumb–index (≤ 1.5 mm, ≤ 30°) | 0.492 mm, 17.8° | 0.495 mm, 16.3° | 0.492 mm, 17.8° | 0.495 mm, 16.3° |
| Pinch thumb–middle | 0.506 mm, 11.7° | 0.496 mm, 11.5° | 0.506 mm, 11.7° | 0.496 mm, 11.5° |
| Tripod thumb + index + middle | **reached**: 0.489 mm / 12.1°, 0.499 mm / 8.6° | **reached**: 0.485 / 12.0°, 0.488 / 8.6° | **reached** (as H2 T1) | **reached** (as H2 T2) |
| Moment about the wrist pitch axis (worst pose) | 0.232 N·m = 2.37 kg·cm, 47 % of rated | 0.246 N·m, 50 % | 0.312 N·m = 3.18 kg·cm, 64 % | 0.326 N·m, 66 % |
| SO-101 wrist, roll −180 … 165° (15° steps) | clear, closest 2.07 mm | clear, 2.07 | clear, 2.07 | clear, 2.07 |
| Tester (GRIP-0002 on GRIP-0001) | seat 0.05 (designed), baseplate 5.16 | same | same | same |

The tripod is not a designed pose: the model searched thumb (sway, MCP, PIP) + index + middle for both pad pairs at once (40 random starts, `handv5.tripod`); the found pose was then driven in the CAD and measured. The ring finger does not take part (H3 adds a third finger for wrapping, not for the tripod).

**Torque:** STS3215 (C001, 7.4 V) 19.5 kg·cm stall, 5 kg·cm rated (**UNVERIFIED**: distributor listings, not in `base/feetech_sts3215/SOURCE.md`; [Seeed](https://www.seeedstudio.com/STS3215-19kg-cm-7-4V-Serial-Servo-p-6338.html), [DFRobot](https://www.dfrobot.com/product-2961.html), [RobotShop](https://www.robotshop.com/products/magnetic-encoding-servo-sts3215-74v-19kgcm), [Waveshare](https://docs.waveshare.com/ST3215_Servo); some give 19.5 at 6 V). Moment = hand mass × g × the distance from its centre of mass to the pitch axis, taken in the worst direction (lever 119–122 mm). It counts only the hand, not the wrist servo and bracket the pitch servo also carries, nor a held object. The margin rests on the 0.55 fill guess: printed solid, H3 + T2 would be about 0.59 N·m = 6.0 kg·cm, above the rated 5 kg·cm. Weigh the print (or take the slicer weight) before trusting the percentages.

## Limits found (reported, not hidden)

The checks split into poses that must be clear and scans that report where contact starts:

- **Neighbours swaying toward each other** touch early (both at the same angle, thumb open): index/middle and middle/ring clear up to 2° / first contact 4° at MCP 0, 4° / 6° at MCP 45, 6° / 8° at MCP 45 + PIP 90, no contact up to 6° at MCP 89.5. All fingers swayed the same way, **away from the thumb**, to their sway envelope − 1° (`min(model envelope, 20) − 1`, so ±19° only up to MCP 20) is clear; the other direction (toward the thumb) is not checked as a set. So in a hand **sway is a "spread one way" motion**, not ±20° per finger; a controller (or the hand) must keep neighbours from converging more than ~2–6°.
- **Index swaying toward the open thumb:** clear up to 6°, first contact 8° (MCP 0, 45, 45 + PIP 90); none at MCP 89.5 up to 6°.
- **Full fist (MCP 89.5, PIP 90) with all fingers swayed away from the thumb:** clear at sway 0 up to 3°, first contact at 4° (the index distal reaches the open thumb's metacarpal and fork near the CMC; at 7.1° 13.5 mm³). A full fist is fine straight; spread it only after the thumb has moved.
- **Thumb crossing curled fingers** (fingers at MCP 45 / PIP 90): 8 of 13 thumb poses clear (T2: 15 of 23 incl. the turn ends); the rest touch the fingers (the thumb is meant to meet them; listed in the log).
- With the fingers straight, all 13 (T2: 23) thumb poses are clear.

## Spec vs measured

Log: [`cad/hand.verify.log`](cad/hand.verify.log) (73/73 PASS: 4 modules, 17 checks per hand × thumb, the servo swap). Each hand × thumb was run on its own (`verify_v5_hand.py H2_T1` …, capped); the combined log re-reads those saved results (`HAND_REUSE=1`).

| check | spec / threshold | measured (all four unless noted) |
|---|---|---|
| feature errors / warnings | none | none |
| joints | solve, 21 per module copy | 21 per copy, no conflicts |
| lane v5 parts unchanged | volume = v5a part ≤ 0.01 % | 60 (H2) / 90 (H3) parts equal |
| fingers at the sway envelope − 1° away from the thumb, 5 MCP/PIP poses (0/0, 45/0, 45/90, 89.5/0, 0/90), thumb open | no overlap, 0 unchecked, read-back ≤ 0.3° | clear, read-back 0.008° |
| full fist (MCP 89.5 / PIP 90), fingers swayed away from the thumb 0 … 7.1° | sway 0 clear; first contact reported | clear up to 3°, first contact 4° (index distal vs thumb) |
| thumb pose grid, fingers straight | no overlap, 0 unchecked | 13 (T2: 23) poses clear; closest 0.1 (designed thumb-base seat) |
| pinches, tripod | distal–distal ≤ 1.5 mm, no overlap, normals ≤ 30° (my thresholds, THUMB.md) | table above |
| horn interface vs GRIP-0002 script | recess Ø20 × 1 for Ø19.6 × 0.9, holes ±4.9497 at 45° | `model.faces`: recess r 10.000, faces z −29.6 / −28.6, holes (±4.9497, ±4.9497) |
| SO-101 wrist (LIB-0006 + roll STS3215 LIB-0009), roll −180 … 165° in 15° steps (full turn) | no overlap, 0 unchecked | clear, closest 2.072 mm (bracket vs palm at roll 165°); servo horn in the recess at 0.0 by design, no overlap |
| tester (GRIP-0002 lifted 0.05) | no overlap, adapter reads 0.05 | 0.05 adapter, 5.16 baseplate, 10.25 to the finger frames |
| insertion paths | 4 mount screws (head Ø6 + shank Ø3) in the palm first; each lane, then the thumb unit, lowered −Z in 15 × 2 mm onto the palm vs parts already in | H2 53 / H3 68 positions, no hits, 0 unchecked |
| moment vs STS3215 | < rated (5 kg·cm, UNVERIFIED) | 47 … 66 % of rated, 12 … 17 % of stall |
| servo swap (H2 T1, index lane) | horn axes = shaft axes ≤ 0.01 mm, fits | 0.00000 mm, no overlap |
| modules | build, no errors | 4 modules build |

### How the wrist was placed (my estimate)

The SO-101 STEPs (LIB-0005 follower, LIB-0006 wrist bracket) carry no servo. From their faces: roll axis = the follower's recess axis; the roll STS3215 (LIB-0009) sits in LIB-0006's box (walls y ±15, floor z ≈ −34.4) output down, so the horn top is 34.9 below the bracket frame and the pitch axis (horn holes at x ±21.1) is 62.9 below the horn top. With the vendor servo at that pose 854 mm³ still overlaps the bracket's floor ribs (vendor model vs printed part mismatch), and the follower's underside suggests my height may be ~1.3 mm high, which makes the clearance check conservative. The wrist-pitch servo, the lower arm and the joint below were not modelled.

## Recommendation

My recommendation (the user has not chosen): **H2 + T1 first, then H3 + T1.**

- Both hands pass the pinches and the tripod with the same thumb pose. The ring lane in H3 adds 28 mm width, 64 g and 3 knobs, and does not change any pinch.
- T1 over T2 as in THUMB.md: T2 adds a turn knob, a base 2 × bigger and 13 g, for ~1.5° of pad alignment.
- H3 + T2 is the heaviest at 66 % of the (unverified) rated torque, with nothing held yet. On the SO-101, H2 leaves the most margin.
- Before a print kit: decide whether the sway limits above are acceptable (spread one way only), and draw the brick-to-palm fastening.

## Not checked

- Nothing printed: every fit, brake, stop, screw length and the horn recess play are **NEEDS PRINT TEST** / **NEEDS CHECK**.
- Fastening of the lane bricks and the thumb base to the palm (not drawn), and the palm's stiffness under a pinch load.
- Screw lengths: M3 × 6 into the SO-101 horn and M3 × 10 into the GRIP-0002 inserts are assumed (no stack measured).
- The SO-101 wrist-pitch servo, lower arm and the pitch range: only the wrist bracket and the roll servo turn with the roll joint, and those were checked; a hand pitched down against the forearm was not.
- The roll servo's placement inside LIB-0006 is my estimate (see above, 854 mm³ vendor mismatch).
- STS3215 torque figures are distributor numbers (UNVERIFIED); grip force, held-object load and dynamic moments are not included.
- The v2 tester baseplate (GRIP-0069) was not checked; only GRIP-0001 as used in GRIP-9001.
- Mass uses a guessed fill (0.55); the slicer weight was not taken (no plates at concept stage).
- The servo swap is checked on the index lane of H2 T1 only (the brick bottoms are the same for every lane).
- Contact pads (TPU), wiring for a servo version, and the knob reach by hand with the hand mounted.
