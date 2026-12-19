# v5 TPU grip pads on a 12 mm deep finger (concept)

Concept models only: **no part numbers, no exports, no plates, no sort sheet.** Every fit, snap, stop, force,
contact number and print setting on this page is a draft: **NEEDS PRINT TEST**.

Asked for (user, 2026-12-13, after seeing v5_pads_thin): "How is this thinner? The structure should be smaller in x
diretion. so there is more space to slide in larger pads". Chosen: phalanx depth "12 mm" (16 → 12 in X, the
palm-to-back direction; width Y stays 18), output "Concept first".
Layout decision (user, 2026-12-13, option A of the feasibility search): "The body is 12 mm deep: palm face −8 → −6
and back +8 → +6 between the knuckles. Joints keep an R 8 hump on the back. The DIP link is re-fitted from your
search … coupling error ≤ 3° vs v5. This applies to all three phalanges, including the middle." Lugs: "Bumps below
pads" (the lug bosses stay where they are, the pad band ends above them).

Designs: fin-ray, lattice sheet and fin-ray two-part (v5_pads P1 / P2b / P4, v5_pads_thin F1 / F2b / F4), here
**S1 / S2b / S4**. Pillow pads (2026-12-14, section below): **S5** fin-ray pillow crown 1, **S6** hollow pillow
crown 1/2/2, **S7** fin-ray pillow crown 1/2/2. Base concept, interface and design details: [../v5_pads/README.md](../v5_pads/README.md);
research: [../v5_pads/RESEARCH.md](../v5_pads/RESEARCH.md).

CAD checks: [cad/pads_slim.verify.log](cad/pads_slim.verify.log): **159/159 PASS** (26 per design: the v5_pads checks on
the slim bodies, measured against the same finger built without pad cuts, + the slim checks S1–S7; the pillows S5–S7
add P1, 27 each). S1 / S2b / S4 results are unchanged from 2026-12-13. Dense collision scan with shaft play:
[cad/S1_finray.scan.verify.log](cad/S1_finray.scan.verify.log): **8/8 PASS** (8568 poses × 5 cases: drawn + the
three hand shafts at both play ends; no overlap past the 0.02 mesh tolerance; K2 head 0.70 with play, curl lever / cap 1.30).
Its closest contacts are v5b's own, at the same poses and depths (curl rod / proximal 0.015, rod k0 / shaft k1 0.003,
tie pin E / curl rod 0.006: same numbers in v5b's GRIP-9028 scan log). The slim parts add no new near pair: middle /
proximal 0.086 (v5b 0.086), DIP link / middle 0.25, DIP link / distal 0.30, crank / proximal 0.25.

![S1 fin-ray, side](docs/S1_finray_side-straight.png)

## What moved where (against v5b X2)

| Item | v5b X2 | Here | Why |
|---|---|---|---|
| Phalanx depth (X) between the knuckles | 16 (palm −8, back +8) | **12** (palm −6, back +6) | user decision |
| Joint rounds | R 8 | R 8 **hump on the back** about each joint axis; palm side cut to x −6 | user decision ("Joints keep an R 8 hump on the back") |
| Distal tip | R 8 about z 144.5 | **R 6 about z 146.5**: tip still at z 152.5 (finger length unchanged) | 12 mm body |
| Pins | Ø3 | Ø3, unchanged positions (MCP, PIP, DIP, lug, Q) | – |
| DIP link P1 / D1 (fingerlinks3, polar about PIP / DIP) | v5's | **P1 (0.0, 4.75), D1 (−2.75, 4.5)** | re-fitted to fit 12 mm with ≥ 1.35 walls; coupling max 1.93° from v5 (user limit 3°). **Not the points the coordinator quoted** (P1 (−1.95, −4.5), D1 (1.2, −4.5)): those put the P1 pin through the middle's tongue layer in the full CAD. My choice, within the user's 3° rule |
| DIP link bar | 5 wide | **2.4 × 2.4**, bosses r 3.05; its sweep is cut bar-shaped (gen_v3 cut a boss-wide hull) | the middle's slot floor keeps 1.35 to the sweep only with a narrow bar |
| Curl crank (Q, plates, R_E, stops) | v5b | **unchanged** (Q (−3.37, 8.34) about the MCP, crank −1.72 … 59.47) | moving Q into 12 mm failed: curl rod passes 1.88 from the Q pin (v5b 3.54) and the transmission (cos ≥ 0.25) holds only at one point that collides; see "Crank" below |
| Proximal palm below z 76.2 | x −8 | **x −8 kept** (palm step at z 76.2, as v5_pads_thin) | MCP root, lug bosses (−5.30, MCP+5.30) and the crank room (x > −6.2, top z 74.84) need it; "Bumps below pads" |
| Proximal back below z 70 | +8 | +8 kept (heels, MCP root) | brick interface |
| PIP flexion stop | middle's crease corner on the proximal's −8 palm face (92.8°) | **stop block on the proximal**, x −8.35 … −5.95, z 93.0 … 99.10 | with both palms at −6 the corner stop moves to 108.9° (tan(θ/2) = 8.4 / half depth); the block puts the stop back at 92.8 (verifier: CRANK stop 59.44 by middle / proximal) |
| Brick / frame interface | v5b | **unchanged**: same MCP fork, lugs, rods, levers, crank B-ear max x 12.19 (v5b 12.19) | – |

### Crank

Moving the crank pivot Q into the 12 mm body was searched (Q.x −3.8 … 0, R_E 6 … 10): every point fails
fingerv5's transmission assert (curl-rod/crank cos ≥ 0.25) except Q (−1.8, 6.25) with R_E 6.5, and there the MCP
stops at 79.6° on the Q pin hitting the curl rod (1.88 from the rod line, v5b 3.54). So the crank stays exactly
v5b's, and the proximal keeps x −8 below the palm step at z 76.2 (the crank room's front is 1.78 behind the −8 face,
its top 1.36 under the step).

## Pads

Pad depth = front face to the slot floor side (palm face). The front face is limited by the fist (padsv5.fist_check,
full curl, gap 0.4). With the palm face 2 mm further in, every insert can grow; I picked **6.5 / 7.5 / 6.5**
(fist limits found per phalanx with the others fixed: proximal 7.0, middle 7.5, distal 6.5; 7.0 / 7.5 / 6.0 also
clears). That choice is **my assumption**, not a user decision.

| Phalanx | Palm face | Insert depth: v5_pads → thin → **slim** | Slots | Dimples / bumps |
|---|---|---|---|---|
| proximal | x −6 above z 76.2 (as thin) | 4.5 → 6.5 → **6.5** (front at x −12.5, fist-limited; a 7.0 option exists) | 2: z 78.65 / 84.8 | z 73.8 / 88.7 |
| middle | x −6 (thin: −8) | 5.0 → 5.0 → **7.5** | 1: z 117.65 | z 121.75 |
| distal | x −6, tip R 6 about z 146.5 | 4.0 → 6.0 → **6.5** | 1 at 118° (supportless on its back) | 170° |

The proximal gains nothing over v5_pads_thin: thin already recessed it to x −6 there. The gain of the slim finger
is the middle (+2.5, +50 %) and the distal (+0.5), plus 4 mm less back on all three.

## Spec vs measured (S1 fin-ray, built CAD / verifier)

| Spec | Wanted | Measured |
|---|---|---|
| Phalanx depth between the knuckles | 12 (x −6 … +6) | palm x min −6.000 above z 76.2 (proximal) and on middle / distal; back inside x 6 + R 8 humps: 0 vertices outside (S1) |
| Width | 18 (|y| ≤ 9) | proximal / middle / distal ±9.0, inserts ±8.9 |
| MCP | −2 … 90 | −1.94 … 90.0 (S5, PIP 0 and curled; fork / pin_lug, as v5b) |
| Sway | ±20 | ±21.2 by fork / frame (as v5b) |
| PIP (crank stop) | −2 … 92.8 (crank −1.72 … 59.47) | crank −1.72 … 59.44 by middle / proximal at MCP 0 and 89.5 (the stop block) |
| DIP coupling | ≤ 3° from v5 | max 1.93° (12 poses driven, DIP == model 0.000°) |
| Walls to voids | ≥ 1.35 | slot walls min 1.35 (proximal slot 0 undercut corner), middle floor 1.48; DIP link web 1.35, rim 1.45, D1 1.65 / 1.97, P1 hump 1.55; crank room 1.78 / 1.36 (S3); face walls: S2 |
| Walls between own cuts | ≥ 1.2 | slot / slot 1.27, slot 1 / dimple 1 1.23, dimple 0 / step 1.33 |
| Insert seat / play | 0.1 | 0.1 all slots (2D), ≥ 0.095 in 3D |
| Inserts vs everything (48 poses) | no overlap, ≥ 0.1 | closest 0.344 (middle insert / proximal at MCP 90, PIP 92.8) |
| Printability (chosen direction) | 0 islands | 0 / 0 / 0 (proximal back down, middle palm down, distal back down) |
| Curl crank | v5b's numbers | stroke 58.3, cos 0.36, tip force 2.7 / 2.9 / 3.0 N, horn 2 −43.3 … 40.9: all == v5b |
| Phalanx volume (slotted, mm³) | – | 6896.8 / 3673.8 / 3649.8 (v5b bare 8542.0 / 4762.1 / 4767.1) |

## Comparison: v5b, v5_pads_thin, slim

Order proximal / middle / distal. TPU from CAD volumes (ρ 1.21). Push-out and contact are **estimates**
(`padsv5.bump_numbers`, `padsv5.contact`).

| | v5_pads P1 (v5b + slots) | v5_pads_thin F1 | **slim S1** | slim S2b lattice B | slim S4 two-part |
|---|---|---|---|---|---|
| Phalanx depth (mm) | 16 | 16 (palm recessed 2 on proximal / distal) | **12** (proximal −8 kept below z 76.2) | 12 | 12 |
| Pad depth (mm) | 4.5 / 5 / 4 | 6.5 / 5 / 6 | **6.5 / 7.5 / 6.5** | 6.5 / 7.5 / 6.5 | 6.5 / 7.5 / 6.5 |
| Phalanx volume (mm³) | 8542.0 / 4762.1 / 4767.1 (v5b bare, before slots) | 7709.8 / 4665.6 / 4191.2 (slotted) | **6896.8 / 3673.8 / 3649.8** (slotted) | 6896.8 / 3673.8 / 3649.8 | 6894.3 / 3672.5 / 3648.6 (two dimples per slot) |
| TPU (g) | 1.31 / 0.55 / 1.59 | 1.53 / 0.55 / 1.73 | **1.53 / 0.65 / 1.84** | 1.66 / 0.81 / 1.91 | 2 × 0.76 / 2 × 0.32 / 2 × 0.91 |
| Push-out per piece, 90A–95A (N) | 4.6–9.8 / 2.5–5.4 / 5.0–10.9 | 4.3–9.5 / 2.5–5.4 / 5.0–10.8 | **4.3–9.5 / 1.8–3.8 / 5.6–12.2** | 10.8–23.3 / 1.8–3.8 / 5.4–11.8 | per half as S1 |
| Contact flat / Ø30 (mm²) | 294/98/175 · 195/98/130 | same | 294/98/179 · 195/98/132 | same | same |
| Min phalanx wall | 1.39 | 1.35 | 1.35 | 1.35 | 1.35 |
| Kinematics | v5 | v5 | v5 crank, DIP link re-fitted (≤ 1.93°), PIP stop block | same | same |

What it says:

- The middle pad is 50 % deeper (5 → 7.5): its cell grows, it still has no fin-ray ribs (one cell, a bag). Its
  push-out drops to 1.8–3.8 N (plate model, thicker TPU under the bump). **NEEDS PRINT TEST**: it may slide out.
- The proximal pad stays 6.5 (fist limit with the others at these depths). The distal gains 0.5.
- The phalanges are 12–23 % lighter than v5b (slotted vs bare) and 4 mm shallower in the back. Stiffness: not
  checked (no FEM).

## Pillow pads (S5 / S6 / S7)

Asked for (user, 2026-12-14): "The pads are all very box like, what about more rounded pads, like pillows? That will
also allow for some more room to curl". Concept only, no part numbers. **Everything here is NEEDS PRINT TEST.** Test
inserts of all three are on the TPU test plate (fit_coupons v2, PW1 … PW3).

**What a pillow is here** (`tools/pillowpads.py`). It keeps the box insert's interface exactly: back face, slots,
tongues, bumps, width and the peak depth 6.5 / 7.5 / 6.5. Only the grip side changes:

- **Crown:** the grip face is the box's in the middle and curves back (parabola) to `crown` lower at the box's front
  corners. On the distal tip wrap the same drop is applied along the arc (45 … 180°).
- **Round ends:** every corner of that crowned outline is rounded R 2.
- **Shape:** the result is the box envelope cut by one convex "pillow" region, so a pillow always lies inside the box
  envelope. Every envelope-based check of the box designs (fist, seat, insertion path) still holds.
- **Inside:**
  - fin-ray pillows (S5, S7): S1's ribs, ending on a front flank (1.0) that follows the crown;
  - hollow pillow (S6): a small snap cell under each bump behind a 0.9 web, square to the faces. The rest of the pad
    is one air chamber (the distal has two, split at mid-arc).
- **Bumps:** every bump keeps a cell under it (rule D4). The middle bump sits on solid TPU, as in all slim designs
  (user decision 2026-12-10).

| Design | Crown (proximal / middle / distal) | Inside | TPU (g, proximal / middle / distal) | Push-out 90A–95A (N, estimate) |
|---|---|---|---|---|
| S1 fin-ray (box, for comparison) | 0 / 0 / 0, square corners | fin-ray, 2 / 0 / 4 ribs | 1.53 / 0.65 / 1.84 | 4.3–9.5 / 1.8–3.8 / 5.6–12.2 |
| **S5 pillow fin-ray** | 1 / 1 / 1, R 2 | fin-ray, 2 / 0 / 4 ribs | 1.50 / 0.63 / 1.68 | 4.5–9.6 / 1.8–3.8 / 5.6–12.2 |
| **S6 hollow pillow** | 1 / 2 / 2, R 2 | snap cells + 1 / 1 / 2 chambers | 1.38 / 0.61 / 1.43 | **11.7–25.3** / 1.8–3.8 / 4.3–9.2 |
| **S7 pillow fin-ray, crown 2** | 1 / 2 / 2, R 2 | fin-ray, 2 / 0 / 4 ribs | 1.50 / 0.61 / 1.61 | 4.5–9.6 / 1.8–3.8 / 5.6–12.2 |

- **Why the proximal crown stays 1.0 in S6 / S7:** its lower bump (z 73.8) sits below the palm step, where the pad is
  only 4.5 deep. From crown 1.5 up, the cell under that bump gets too small: its base is no longer 0.9 inside the cell
  (rule D4, checked in the study). A crown-2 proximal would put that bump on solid TPU, as on the middle. That rule was
  waived only for the middle (user, 2026-12-10), so I kept 1.0.
- **S6 proximal push-out is ~2.7× S1's** (padsv5's skin-over-cell model): its snap cell under the bump is short, so the
  1.0 skin over it is stiffer. It
  may be hard to slide in. NEEDS PRINT TEST (test insert PW2 has the same snap cell).

### Room to curl (2D fist model, `pillowpads.study`)

Method: padsv5's fist model (the plane of flexion, DIP coupled to PIP by the slim DIP link). The PIP scan runs past
the stop: fingerv5's DIP table ends at PIP 96°, so the closed-form four-bar of the slim link is used instead (same
values on the table, asserted). "Touch" = first PIP where any pad meets another pad or phalanx; gap 0.4 = padsv5's
design gap.

| | Box S1 / S2b / S4 | S5 (crown 1) | S6 / S7 (crown 1 / 2 / 2) |
|---|---|---|---|
| Pad gap at the PIP stop (92.8°): proximal–middle / proximal–distal / middle–distal | 0.88 / **0.83** / 3.10 | 1.45 / **2.11** / 3.89 | 1.56 / **2.77** / 4.40 |
| PIP where two pads touch (DIP coupled) | **94.5°** (proximal pad z ~86 / distal pad) | **96.25°** | **97.25°** |
| PIP where any pad comes within 0.4 | 93.75° (proximal / distal pad) | 95.5° (middle pad back end / proximal) | 95.5° (same) |
| Deeper peak still clear at the stop (one phalanx at a time, others fixed, 0.25 steps) | 0 / 0.25 / 0 | +1.25 / +0.75 / +1.25 | +2.0 / +1.0 / +2.0 (crown 2 everywhere) |
| Grip face within 1 mm of the peak (contact on a flat at 1 mm indentation) | 16.5 / 5.5 mm / 135° | 16.0 / 5.3 mm / 125° | 16.0 / 3.9 mm / 95° |

What it says:

- **The finger does not curl further by itself.** Its PIP flexion stop is mechanical (the stop block, 92.8°). What the
  pillows buy is room: the fist closes with 2.1–2.8 mm between the proximal and distal pads instead of 0.8. That room
  can go one of two ways:
  - a softer squeeze on a small object in a full fist;
  - a later stop: the pads would allow ~96° (crown 1) or ~97° (crown 2) before they touch. That needs a new stop block
    and a re-check of the middle insert's back end against the proximal, which comes next at 95.5°.
- **Or deeper pillows at the same stop:** crown 1 would let the proximal and distal peaks grow 1.25 mm each (one at a
  time), crown 2 even 2.0. That is an option, not built.
- **The cost:** a crowned face touches a flat object over a shorter band first (the last row), and the S6 / S7 middle
  pad (crown 2 on a 5.5 mm face) is close to a half-round. Whether that grips worse or better (it should press harder
  in the middle) is what the test plate is for.
- Which of these to take is the user's decision.

CAD checks (verify log): every check of the box designs, plus **P1**:

- the fist check run on the real pillow outlines (the inherited fist check uses the box envelope);
- the outlines inside the envelope, with the whole back side kept;
- the crown as designed;
- the pads touch later, and every pad-to-pad gap at the stop is ≥ the box's.

CAD numbers (built inserts, verify log; S1 for comparison):

| | S1 box | S5 | S6 | S7 |
|---|---|---|---|---|
| Insert volume P / M / D (mm³, CAD = generator) | 1267.4 / 540.4 / 1523.8 | 1237.4 / 517.0 / 1389.6 | 1139.9 / 504.1 / 1183.1 | 1237.4 / 504.6 / 1326.9 |
| TPU total (g, 1.21) | 4.03 | 3.80 | 3.42 | 3.71 |
| Seat gap insert / own phalanx, 48 poses (drawn 0.1) | 0.095 – 0.1 | 0.095 – 0.1 | 0.095 – 0.1 | 0.095 – 0.1 |
| Push-out estimate P / M / D, 90A (N) | 4.3 / 1.8 / 5.6 | 4.5 / 1.8 / 5.6 | 11.7 / 1.8 / 4.3 | 4.5 / 1.8 / 5.6 |

The log's "contact estimate" line (padsv5.contact) works on the box envelope, so it reads the same for all
designs. The pillow contact band is the "within 1 mm of the peak" row above.

## Wall check on the slim faces (S2), how it counts

Rays (±45° fans) go from samples on the x −6 palm face, the x +6 back face, the palm step and the tip round into the
bare part. A sample under 1.35 is left out only if (a) the same finger built **without the 12 mm trims** (v5b's
outline, slim DIP link) has an opening at the same place, rays from its x −8 / +8 face (the proximal's back channel
z 71 … 99.9, the middle / distal crease edges), or (b) the face itself is open within 1.5 mm in both parts: the wedge
corner where such an opening (the cleared R 8.4 disc about the PIP / DIP, the back channel's floor) meets the new
face. In S1: 4 samples (proximal back z 92.9, wall 0.99), 45 (middle back z 111.1 … 120.5) and 27 (distal back
z 136.1 … 137.7). Elsewhere the minima are 1.35 (palm step) to 1.36 (distal palm). Whether those corners are strong
enough as printed: **NEEDS PRINT TEST**; they are my reading, not a user decision.

## Print directions (my assumption, not confirmed by the user)

Six bed directions were scanned with `islands.py` (S7). Island-free: proximal only **+X back down**; middle −X
palm down or on a side; distal +X back down or on a side. The verifier uses proximal back down, middle palm down,
distal back down. The user rule "build Z perpendicular to load" was not re-judged for these; on its back the proximal
has its slot layers across the pad load.

## Pictures

Teal = inserts, orange = slim phalanges.

| Design | Pad face | Side | Curled (PIP 92) | Section |
|---|---|---|---|---|
| S1 fin-ray | ![](docs/S1_finray_straight.png) | ![](docs/S1_finray_side-straight.png) | ![](docs/S1_finray_curled.png) | ![](docs/S1_finray_sections.png) |
| S2b lattice B | ![](docs/S2b_lattice-sheet_straight.png) | ![](docs/S2b_lattice-sheet_side-straight.png) | ![](docs/S2b_lattice-sheet_curled.png) | ![](docs/S2b_lattice-sheet_sections.png) |
| S4 fin-ray two-part | ![](docs/S4_finray-split_straight.png) | ![](docs/S4_finray-split_from-below.png) | ![](docs/S4_finray-split_curled.png) | ![](docs/S4_finray-split_sections.png) |
| S5 pillow fin-ray, crown 1 | ![](docs/S5_pillow-finray_straight.png) | ![](docs/S5_pillow-finray_side-straight.png) | ![](docs/S5_pillow-finray_curled.png) | ![](docs/S5_pillow-finray_sections.png) |
| S6 hollow pillow, crown 1/2/2 | ![](docs/S6_pillow-hollow_straight.png) | ![](docs/S6_pillow-hollow_side-straight.png) | ![](docs/S6_pillow-hollow_curled.png) | ![](docs/S6_pillow-hollow_sections.png) |
| S7 pillow fin-ray, crown 1/2/2 | ![](docs/S7_pillow-finray-c2_straight.png) | ![](docs/S7_pillow-finray-c2_side-straight.png) | ![](docs/S7_pillow-finray-c2_curled.png) | ![](docs/S7_pillow-finray-c2_sections.png) |

S1 extras: [bare side (stop block, palm step)](docs/S1_finray_side-bare.png), [slots without inserts](docs/S1_finray_slots.png),
[back](docs/S1_finray_back.png), [knuckle flexed + curled](docs/S1_finray_flexed-curled.png).

Closing animations (view files, not in git): `python3 articulated_finger/tools/gen_v5_slim.py --anim` writes
`anim_<design>.gif` + `anim_all-pads.gif` (all six: box designs on the top row, pillows below) to `~/Documents/cad_view/articulated_finger_v5_pads_slim/` (with the `.sc`).

## NEEDS PRINT TEST

- Everything in v5_pads' list: dovetail play 0.1, seat 0.1, snap bumps, grip, TPU 90A vs 95A.
- The PIP stop block (x −8.35 … −5.95, z 93 … 99.1): the stop lands on a 6.1 mm block instead of the palm face;
  strength of the block and the stop angle as printed.
- The 2.4 × 2.4 DIP link bar (v5: 5 wide): bending and buckling under the curl load.
- The 12 mm phalanges: stiffness under grip load; the palm step at z 76.2 is a notch; 1.35 walls at the proximal
  slot 0 corner and the DIP link web.
- The deeper middle insert (7.5, one cell, bump on solid TPU, 1.8–3.8 N): retention.
- Print directions above (proximal on its back).
- Pillows (S5 – S7): grip on flat and round objects against the box pads; the hollow pillow's chamber (S6, walls 1.0,
  webs 0.9) collapsing or buckling under grip; S6's short proximal snap cell (~2.7× S1's push-out estimate). A test
  insert of each is on the fit_coupons v2 TPU plate (PW1 … PW3, GRIP-0265 … 0267).

## Not checked

- The inherited v5_pads check "thin finger: the recess …" is dropped by `verify_v5_slim.py` (it always fails on the slim body, whose palm is cut back everywhere); the slim checks S1 outline and S2 face walls replace it. Raw per-design runs therefore show 27 PASS + 1 FAIL before the filter.

- No FEM (phalanges, link bar, stop block), no slicer run (concept), no print.
- The dense collision scan covers S1 only (S2b / S4 inserts are the same envelope; their 48-pose check passes). The
  pillows lie inside the S1 envelope (checked in P1), so they can only be farther from everything; no own scan.
- The pillow curl numbers are 2D (plane of flexion, PIP scanned past the stop). A real stop past 92.8° is not built.
- v5a's servo variant and the v5 hand with slim fingers.
- Walls on the slim faces (S2) leave out openings v5b has at the same place and wedge corners within 1.5 mm of an
  opening's edge (listed in the log).

## Files

- Generator: [`tools/gen_v5_slim.py`](../../tools/gen_v5_slim.py) (patches gen_v5 / fingerlinks3 / padsv5 on import)
  writes `cad/<design>.json`; `--pictures`, `--anim`, `--report`.
- Verifier: [`tools/verify_v5_slim.py`](../../tools/verify_v5_slim.py) `<design>`; `--merge` writes
  [cad/pads_slim.verify.log](cad/pads_slim.verify.log).
- Collision scan: [`tools/scan_v5_slim.py`](../../tools/scan_v5_slim.py) `S1_finray` (scan_v5's grid and play cases).
- Feasibility search: [`tools/depth_v5_slim.py`](../../tools/depth_v5_slim.py).
- Pillow geometry and the curl study: [`tools/pillowpads.py`](../../tools/pillowpads.py) (registers the pillow designs
  into padsv5; `study()`, `depth_room()`).
- CAD: `cad/S1_finray`, `cad/S2b_lattice-sheet`, `cad/S4_finray-split`, `cad/S5_pillow-finray`, `cad/S6_pillow-hollow`,
  `cad/S7_pillow-finray-c2` (`.json` / `.sc`). Bodies `proximal-slim_P`,
  `middle-slim_M`, `distal-slim_D`.
