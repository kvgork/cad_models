# v5b: differential knuckle, hand levers, fully printed (GRIP-9028)

The v5 finger without servos (user 2026-12-06: "make a v5b that is manually controlled (so without servos) and fully 3d printable"). Same finger, knuckle, rods and pins as [v5a](../v5a_differential-servo/README.md); where v5a has a servo output, v5b has a printed **hand shaft** with the same horn arm, turned by a lever behind the frame. Every part is printed: **no screws, no bought parts** (37 prints, one plate).

X1, CAD-checked, **NEEDS PRINT TEST**. Generator `tools/gen_v5.py`, check `tools/verify_v5.py b`, pictures `tools/build_guide_v5.py b`, animations `tools/anim_v5.py`.

| Rotate (both side levers the same way) | Close (top lever) | Sway (side levers opposite ways) |
|---|---|---|
| ![rotate](docs/anim/v5b_rotate.gif) | ![close](docs/anim/v5b_close.gif) | ![sway](docs/anim/v5b_sway.gif) |

All three one after the other: [docs/anim/v5b_all.gif](docs/anim/v5b_all.gif). The captions give the finger angle and what each lever does (side levers: pad up / down from the straight pose; curl lever: degrees). Seen from behind, where the levers are.

## How it is driven and how it holds a pose

- **Three hand shafts** (GRIP-0221 / 0222 / 0223) turn in Ø12.3 bores of the frame, on the axes where v5a's servo outputs are. Each carries the same horn arm and K pin as v5a's horn, so rods, pins and the whole finger are v5a's parts and the lever angles are the servo angles.
- **Three identical levers** (GRIP-0224) press onto the shafts' square ends behind the frame. The two side levers (knuckle inputs) point outward, left and right; the top lever (curl) points up.
  - Both side pads **up** = the finger rotates toward the palm (61° of lever for 90° of flexion; the levers are level at MCP 45).
  - One pad up, the other down (see-saw, 19° each) = sway; the tip goes toward the side whose pad goes down.
  - Top lever toward +Y (71°) = close.
- **Holding a pose: a friction brake on every shaft.** Beside each bore the frame has a printed leaf (1.35 × 8 mm, as deep as the frame) with a round shoe drawn **0.4 mm into the Ø12 drum**. The drum has 0.15 mm of play per side in its Ø12.3 bore, so the shoe first pushes it onto the far wall and the leaf bends 0.25 mm, not 0.4: about 79 N/mm → 20 N → **~71 N·mm of friction per shaft** (friction at the shoe and at the far wall: µ·N·D; estimate, PETG E 2100 MPa, µ 0.3, leaf strain 0.8 %). That is about 3 N at a lever pad. At the fingertip it holds about **1.0 / 1.1 / 0.8 N in flexion** (MCP 0 / 45 / 90), 1.5 / 1.8 N in sway and 0.9 N in curl: the model's stall-torque tip forces (fingerv5, as v5a's table) scaled by 71 / 226 N·mm (`gen_v5.brake_numbers()`; corrected 2026-12-06 from 114 N·mm / 1.7 N, which ignored the bore play). Enough to hold the finger's own weight, not a grip. For more hold, raise `brake_squeeze` (0.55 gives the 0.4 bend first meant, ~114 N·mm). Any position holds (no detents), and a harder push simply slips. PETG creeps, so the grip will relax with time: **NEEDS PRINT TEST**; the squeeze is the parameter `brake_squeeze`.
- **No mixer.** A flex / sway mixer would be a rocker between the two side levers: three more parts and two more joints of play on top of the 4.6° the ball ends already give. The two pads sit left and right of the frame, 16.5 mm apart in height, in reach of thumb and finger of one hand, and the gesture is already the mix: both up, or see-saw. Separate levers also show what each servo of v5a has to do, which is what this version is for.
- **Coupling to know about:** curl is only independent while the finger is straight (see Spec). Flexing a fully closed finger needs the top lever to follow by about 11°; otherwise PIP runs into its stop and blocks the flexion.

Differences from v5a: the frame (GRIP-0220: 30 wide, three bores with brakes, no pockets), the three shafts and the levers. The shafts' flanges sit on the frame front and the levers behind it keep them in. The frame is wider than a hand lane and the levers stick out ±36 mm: this is a bench version, not a hand module.

## Spec

| Item | Value |
|---|---|
| Finger | v3's phalanges and inner DIP link: proximal 45, middle 25, distal 22 (92 mm), 16 × 18 section; MCP axis 79 mm above the frame bottom (91 above the dovetail bottom). |
| Rotate (MCP flexion) | **−2 … 90°**. Stops: the proximal's two heels land flat on the fork cheeks at −2.0°; the two lug pins' shanks land on the lips of the fork lobes at 90.0° (CAD first contact −1.9 … 90.0). |
| Sway (side to side) | **±20°** about X through the MCP centre. Stops: the fork's underside on two 20° pads of the frame. Free of other contacts: ±20° up to MCP 20°, then less (model envelope ±15.7° at 45°, ±8° at 90°; CAD first contact −20.2 … +21.2 at MCP 45 / PIP 38 (+21.2: find_limits reads the fork-pad stop ~1° late, see the sway-stop check), −14.0 … +13.9 at MCP 89.5, −8.9 … +13.9 at MCP 89.5 / PIP 90; verify log check 12). At MCP 90 a sway is a twist about the finger's axis. |
| Close (PIP, DIP follows) | **PIP −2 … 92.8°**, DIP −0.6 … 83.4° (v3's spur and crease between middle and proximal; DIP by v3's inner link: `fingerv5.dip_of_pip` at PIP −2 / 92.8; CAD 80.8° at PIP 90, verify log check 6). Bell crank −1.72 … 59.47° (58.3° for PIP 90). |
| Differential knuckle | Two rods with ball ends (hourglass bores on straight pins) from hand shafts 0 and 1 to the proximal's lugs (R 7.5 from the flexion axis at 135°, ±8.5 from the centre plane): same way = flexion, opposite = sway. Rod lengths 55.16 / 38.73. |
| Curl path | Rod (26.50) from hand shaft 2 to pin E of a bell crank on the proximal (pivot Q, E arm **9.0**, C3: 6); E sits on the knuckle centre when the finger is straight, so flexion and sway leave a straight finger straight. Dorsal link 44.44 from the crank's B pin to the middle's ears. |
| Input angles | Flexion 0 → 90°: inputs 0 / 1 turn -60.8 / +60.9°. Sway +20° (tip toward +Y): +18.6 / +19.1°. PIP 0 → 90°: input 2 turns +70.6°. Joint limits -80.6 … 21.8 / -22.1 … 80.7 / -4.4 … 87.6°. |
| Coupling | Curl is only decoupled while the finger is straight. With the curl input held, flexing 0 → 90° takes PIP 45 → 36.8°, and from PIP 90 it would push PIP past its stop: at MCP 90 / PIP 90 the curl input is at 59.6° instead of 70.6°. Let the top lever follow when you flex a curled finger. |
| Play (drawn fits) | Ball ends 0.15 per side on the horn pins, 0.2 on the lug and E pins (waist Ø3.5: a pin tilted 21.5° still has 0.08). Lost motion from the model at 0.15: flexion 4.6°, sway 4.0°, PIP 9.6°; a little more with the Ø3.5 waists. |
| Hand shafts | Ø12 drums in Ø12.3 bores 31.3 long, axes at y +6.2 / −6.2 / +6.2, 55 / 38.5 / 22 below the MCP (v5a's servo outputs); horn radii 10.5 / 10.5 / 6.5; flange Ø14.4 on the frame front; 7 mm square end. |
| Levers | 24 mm from the shaft to the pad centre, square hole 7.1 (press, NEEDS PRINT TEST). Side levers in one plane 0.5 behind the frame, the curl lever 4.5 further back so it passes behind them and the journal cap. |
| Brake | Leaf 1.35 × 8 × 31.3, shoe R 1.6, squeeze 0.4, slot 1.0 behind the leaf: 0.25 mm leaf bend after the 0.15 bore play, ~71 N·mm per shaft (estimate, `gen_v5.brake_numbers()`). |
| Frame | 30 wide, x 4.5 … 35.8, 70.5 high + sway tower; tester dovetail (GRIP-0002 numbers) under it. |
| Envelope | x −9 … 45, y ±36 (lever pads), z −30.5 (dovetail bottom) … 152.5 (fingertip). |

## Checks (`python3 articulated_finger/tools/verify_v5.py b`, 18/18 PASS)

| Check | Result |
|---|---|
| no feature errors / warnings (vendor STEP tolerance note ignored) | PASS: none; 17 sweep steps cut nothing (v3 slots, by design) |
| dovetail numbers == GRIP-0002 | PASS: {'dt_len': 40.0, 'dt_bot': 34.0, 'dt_top': 28.0, 'dt_h': 6.0, 'head_h': 4.0} |
| joints solve: no conflicts, nothing floating; no servo | PASS: {'ball': 6, 'perpendicular': 3, 'revolute': 12, 'rigid': 23, 'printed bodies': 37} |
| SWAY driven -20.0 .. 20.0 (4 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.000 None; end: SWAY 20.0 MCP 0.0 PIP 0.0 DIP 0.0 |
| MCP driven 15.0 .. 90.0 (6 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.000 None; end: SWAY 0.0 MCP 90.0 PIP 0.0 DIP 0.0 |
| CRANK driven 9.7 .. 58.3 (6 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.001 (38.9, 'DIP', 44.73, 44.73); end: SWAY 0.0 MCP 0.0 PIP 90.0 DIP 80.8 |
| hand shaft angles at 32 driven poses == inverse model (<= 0.5 deg) | PASS: max err 0.002 ((-15.7, 45.0, 90.0), 'HORN2', 82.89, 82.89) |
| each hand shaft driven alone (12 steps of 6 deg, the other two locked): the finger moved, sway / MCP / crank == forward model (<= 0.5 deg) | PASS: max err 0.000 ((-31.4, 31.9, 49.3), 'CRANK', 33.56, 33.56); largest move 4.6 |
| MCP range to first contact == (-2.0, 90.0) (<= 0.3 deg), stopped by proximal heels on fork / lug pins on fork lips | PASS: -1.921 .. 90.015; stops ('fork-sway-knuckle', 'phalanx-proximal-diff') / ('fork-sway-knuckle', 'pin-2f-lug-head'); curled (PIP 90): (-1.906, 90.0, ('fork-sway-knuckle', 'phalanx-proximal-diff'), ('fork-sway-knuckle', 'pin-2f-lug-head')) |
| SWAY stop == (-20.0, 20.0): nothing else touches first (find_limits: fork on frame, within its 0.11 mm mesh tolerance = +1.5 deg), and the fork is free of the frame 0.25 deg inside both stops and overlaps its pad 0.25 deg past them (exact) | PASS: find_limits -21.19 .. 21.20; stops ('fork-sway-knuckle', 'frame-brick-manual') / ('fork-sway-knuckle', 'frame-brick-manual'); (side, offset, angle, overlap mm3, unchecked): [(-1, -0.25, -19.75, 0, 0), (-1, 0.25, -20.25, 0.68, 0), (1, -0.25, 19.75, 0, 0), (1, 0.25, 20.25, 0.68, 0)] |
| CRANK range to first contact == CRANK_STOP (-1.72, 59.47) (<= 0.3 deg) by the finger's own stops, also at MCP 89.5 | PASS: -1.716 .. 59.468 = PIP -2.0 .. 92.8; stops ('phalanx-middle-ears', 'phalanx-proximal-diff') / ('phalanx-middle-ears', 'phalanx-proximal-diff'); at MCP 89.5: -1.716 .. 59.468 ('phalanx-middle-ears', 'phalanx-proximal-diff') / ('phalanx-middle-ears', 'phalanx-proximal-diff') |
| sway free when flexed (first contact) >= the sway envelope of the model (MCP 45 / PIP 45, MCP 90, MCP 90 / PIP 90) | PASS: MCP 45.0 PIP 38: -20.176 .. 21.187 (envelope +-15.7) ('phalanx-proximal-diff', 'rod-curl') / ('fork-sway-knuckle', 'frame-brick-manual'); MCP 89.5 PIP 0: -14.027 .. 13.875 (envelope +-8.1) ('fork-sway-knuckle', 'rod-knuckle-short') / ('fork-sway-knuckle', 'rod-knuckle-long'); MCP 89.5 PIP 90: -8.914 .. 13.875 (envelope +-8.1) (' … |
| a drive 10 deg past each limit stops at the limit | PASS: [('SWAY', -30.0, -20.0), ('SWAY', 30.0, 20.0), ('MCP', -12.0, -2.0), ('MCP', 100.0, 90.0), ('CRANK', -11.72, -1.72), ('CRANK', 69.47, 59.47)] |
| 16 poses (0.5 deg inside the MCP stops, 1.0 inside the sway stops; sway +-19.0 up to MCP 20, +-15.7 at 45, +-8.1 at 89.5) reached by the inverse model: sway / MCP / PIP / DIP == wanted (<= 0.5 deg) | PASS: max err 0.001 ((0.0, 45.0, 45.0), 'DIP', 36.59, 36.59) |
| printed parts at those 16 poses (1.0 deg inside the sway stop): no overlap (clearance + exact interference), 0 unchecked, closest >= 0.04 (pin mouths by interference); brake shoe / shaft pairs left out: checked below | PASS: closest (0.05, 'crankshaft-knuckle-high_S', 'lever-hand-square7_V1', (15.7, 45.0, 90.0)); fails [] |
| brake: each shoe overlaps its shaft by the drawn 0.4 mm squeeze at all 16 poses (lens x length = 16.36 mm3, +-15 %): the leaf bends by that much in the print | PASS: 16.08 .. 16.36 mm3 |
| every printed pin can be pushed in from outside along its axis (`tools/insertion.py`; added 2026-12-07 after the user found the step 2 Q pins blocked on GRIP-0200 X1): swept path free in the parts already there at its build step, M1 with the middle at PIP 40 | PASS: 23 pin pieces (shanks + heads) free; GRIP-0200 X1 fails exactly the two Q pins (wall 2.5 mm deep in the path) |
| 25 exported STLs: volume == body volume (<= 0.5 %) | PASS: 25 files, worst 0.033 % GRIP-0170 |

`joint.find_limits` reads a pair that already touches at the start with its 0.11 mm mesh tolerance, so the sway pads are proved by exact interference just inside and just past ±20° instead. Clearance poses sit 0.5° inside the MCP stops and 1.0° inside the sway stops, where the stop faces are still apart.

## Parts

| Part | Name | Size x × y × z (mm, model frame) | How to tell it apart |
|---|---|---|---|
| GRIP-0165 | link-dip-inner | 10.7 × 2.4 × 30.3 | P1 to D1 link, as v3 |
| GRIP-0169 | pin-2f-knuckle-stub | 2.6 × 5.9 × 3.1 | stub pin, PIP / DIP (4) |
| GRIP-0170 | pin-2f-tongue-pivot | 2.6 × 11.2 × 3.1 | M1 and D1 pins (2) |
| GRIP-0171 | pin-2f-cheek-pivot | 2.6 × 17.8 × 3.1 | P1 pin (1, the longest) |
| GRIP-0200 | phalanx-proximal-diff | 16.0 × 18.0 × 56.4 | **X2**: round Q-pin access hole through each outer wall (X1 had none, see build step 2); MCP stub holes to lug holes R 7.5 at 135°, lugs ±8.5 from the centre plane; Q holes at (−3.37, +8.34) from the MCP |
| GRIP-0201 | phalanx-middle-ears | 18.8 × 18.0 × 43.4 | two ears on the back with the M1 hole |
| GRIP-0202 | phalanx-distal-curl90 | 16.0 × 18.0 × 32.4 | as v3 GRIP-0163, slots for PIP 0 … 90 |
| GRIP-0203 | fork-sway-knuckle | 43.7 × 22.0 × 11.2 | cheek holes ±6.5 … 8.5, Ø8 journal with two flats, two lobes with a thin lip under the cheeks |
| GRIP-0204 | cap-journal-d8 | 3.0 × 12.0 × 12.0 | ring Ø12, hole Ø8.1 |
| GRIP-0205 | crank-plate-curl-up1 | 14.2 × 1.7 × 18.8 | collar toward −Y; holes Q (turning), E and B (press) |
| GRIP-0206 | crank-plate-curl-up2 | 14.2 × 1.7 × 18.8 | mirror of GRIP-0205 |
| GRIP-0207 | link-dorsal-curl | 9.3 × 2.4 × 51.2 | pin to pin 44.44 |
| GRIP-0208 | rod-knuckle-long | 5.8 × 9.1 × 60.3 | pin to pin 55.16 (the long rod) |
| GRIP-0209 | rod-knuckle-short | 5.8 × 9.2 × 43.8 | pin to pin 38.73 |
| GRIP-0210 | rod-curl | 6.0 × 5.3 × 32.1 | pin to pin 26.50, eyes bored at 90° to each other |
| GRIP-0211 | pin-2f-crank-pivot | 2.6 × 3.2 × 3.1 | the shortest pin (2) |
| GRIP-0212 | pin-2f-crank-tie | 2.6 × 7.9 × 3.1 | plain pin 7.9 long (2) |
| GRIP-0213 | pin-2f-lug-head | 2.6 × 7.2 × 5.0 | headed pin along Y, 6.7 under the head (2) |
| GRIP-0214 | pin-2f-mcp-stub | 2.6 × 3.9 × 3.1 | plain pin 3.9 long (2) |
| GRIP-0215 | pin-2f-horn-head | 6.4 × 5.0 × 2.6 | headed pin, 5.9 under the head (3) |
| GRIP-0220 | frame-brick-manual | 40.0 × 34.0 × 97.5 | three Ø12.3 bores, each with a leaf and shoe beside it; sway bore Ø8.2 |
| GRIP-0221 | crankshaft-knuckle-low | 45.5 × 18.8 × 15.3 | pin 10.5 from the axis; foot disc Ø13 |
| GRIP-0222 | crankshaft-knuckle-high | 45.5 × 18.7 × 15.3 | as GRIP-0221 (same shape; kept as two numbers: the square is clocked differently) |
| GRIP-0223 | crankshaft-curl | 43.3 × 14.5 × 14.4 | pin 6.5 from the axis; 4.5 longer |
| GRIP-0224 | lever-hand-square7 | 4.0 × 33.5 × 25.5 | square hole 7.1, pad 24 from the hole |

The two crank plates are mirror parts with their own numbers (UP1 on the +Y side, UP2 on −Y); they cannot be fitted the wrong way round, because the collar round the E hole must face the curl rod. Joint coordinates at the straight pose (x, z from the MCP centre): lugs (−5.30, +5.30) at y ±8.5; Q (−3.37, +8.34); E (0, 0); B (5.10, -4.71); M1 (7.62, 39.67).

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**37 prints from 25 STL files.** Quantities counted from the assembly `cad/GRIP-9028_assy-finger-differential-manual.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0165_link-dip-inner_X1.stl` | LINK, INNER, P1 TO D1 (DIP FOLLOWS PIP), 2.4 THICK, ARTICULATED FINGER V3 | PETG, FDM |
| 4 | `GRIP-0169_pin-2f-knuckle-stub_X1.stl` | PIN, PRINTED, D3.1 X 5.95, 2 FLATS, PRESS IN TONGUE, TURNS IN CHEEK | PETG, FDM |
| 2 | `GRIP-0170_pin-2f-tongue-pivot_X1.stl` | PIN, PRINTED, D3.1 X 11.2, 2 FLATS, PRESS IN TWIN TONGUES (M1, D1, L) | PETG, FDM |
| 1 | `GRIP-0171_pin-2f-cheek-pivot_X1.stl` | PIN, PRINTED, D3.1 X 17.8, 2 FLATS, PRESS IN -Y CHEEK (B0, P1) | PETG, FDM |
| 1 | `GRIP-0200_phalanx-proximal-diff_X2.stl` | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT (LUGS, CRANK ROOM, STOP HEELS), ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0201_phalanx-middle-ears_X1.stl` | PHALANX, MIDDLE 25, TWIN TONGUES + DORSAL EARS (M1), PIP 0-90, ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0202_phalanx-distal-curl90_X1.stl` | PHALANX, DISTAL 22, AS GRIP-0163 WITH LINK SLOTS FOR PIP 0-90, ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0203_fork-sway-knuckle_X1.stl` | FORK, SWAY, MCP CHEEKS + RIBS, D8 JOURNAL WITH 2 FLATS, FLEX STOP LOBES, ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0204_cap-journal-d8_X1.stl` | CAP, RETAINING, PRESS ON D8 JOURNAL END | PETG, FDM |
| 1 | `GRIP-0205_crank-plate-curl-up1_X1.stl` | PLATE, BELL CRANK, CURL, +Y SIDE (UP1), E ARM 9, COLLAR TOWARD -Y | PETG, FDM |
| 1 | `GRIP-0206_crank-plate-curl-up2_X1.stl` | PLATE, BELL CRANK, CURL, -Y SIDE (UP2, MIRROR OF GRIP-0205), COLLAR TOWARD +Y | PETG, FDM |
| 1 | `GRIP-0207_link-dorsal-curl_X1.stl` | LINK, DORSAL, BELL CRANK TO MIDDLE EARS, 2.4 THICK | PETG, FDM |
| 1 | `GRIP-0208_rod-knuckle-long_X1.stl` | ROD, KNUCKLE, 55 LONG, BALL ENDS (HOURGLASS), LOWER HORN TO -Y LUG | PETG, FDM |
| 1 | `GRIP-0209_rod-knuckle-short_X1.stl` | ROD, KNUCKLE, 39 LONG, BALL ENDS (HOURGLASS), UPPER HORN TO +Y LUG | PETG, FDM |
| 1 | `GRIP-0210_rod-curl_X1.stl` | ROD, CURL, 26.5 LONG, BALL ENDS (HOURGLASS), CURL HORN TO BELL CRANK E | PETG, FDM |
| 2 | `GRIP-0211_pin-2f-crank-pivot_X1.stl` | PIN, PRINTED, D3.1 X 3.25, 2 FLATS, PRESS IN PROXIMAL ARM, CRANK PLATE TURNS ON IT (Q) | PETG, FDM |
| 2 | `GRIP-0212_pin-2f-crank-tie_X1.stl` | PIN, PRINTED, D3.1 X 7.9, 2 FLATS, PRESS IN BOTH CRANK PLATES (E, B) | PETG, FDM |
| 2 | `GRIP-0213_pin-2f-lug-head_X1.stl` | PIN, PRINTED, D3.1, HEAD D5, 2 FLATS, PRESS IN PROXIMAL LUG, KNUCKLE ROD BALL END ON IT | PETG, FDM |
| 2 | `GRIP-0214_pin-2f-mcp-stub_X1.stl` | PIN, PRINTED, D3.1 X 3.9, 2 FLATS, PRESS IN PROXIMAL ARM, TURNS IN FORK CHEEK (MCP) | PETG, FDM |
| 3 | `GRIP-0215_pin-2f-horn-head_X1.stl` | PIN, PRINTED, D3.1 X 5.9, HEAD D5, 2 FLATS, ALONG X, PRESS IN HORN, ROD BALL END ON IT | PETG, FDM |
| 1 | `GRIP-0220_frame-brick-manual_X1.stl` | FRAME, 3 X D12 SHAFT BORES WITH PRINTED BRAKE SHOES, SWAY TOWER + STOP PADS, TESTER DOVETAIL, ARTICULATED FINGER V5B | PETG, FDM |
| 1 | `GRIP-0221_crankshaft-knuckle-low_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (LOWER KNUCKLE INPUT), SQUARE 7 END | PETG, FDM |
| 1 | `GRIP-0222_crankshaft-knuckle-high_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (UPPER KNUCKLE INPUT), SQUARE 7 END | PETG, FDM |
| 1 | `GRIP-0223_crankshaft-curl_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 6.5 (CURL INPUT), SQUARE 7 END, 4.5 LONGER | PETG, FDM |
| 3 | `GRIP-0224_lever-hand-square7_X1.stl` | LEVER, HAND, 30 LONG, SQUARE 7 PRESS HOLE, THUMB PAD | PETG, FDM |
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners.

<!-- fasteners:end -->

## Print plate

`exports/plates/GRIP-9028_assy-finger-differential-manual_plate1-petg_X1.3mf` holds all 37 parts on one PETG plate (X2D, Textured PEI). Bambu Studio estimates **~59 g, ~140 min**, and its slice gave no warnings. Orientation (`print_orient.json`):
- frame on its back (bores, brake leaves and the dovetail are vertical prisms); fork on its top face (stop lobes up);
- proximal and middle on their palm, distal on its back (as v3, the middle turned over because of its ears);
- links, curl rod, crank plates and levers flat; knuckle rods on their front face;
- hand shafts standing on the arm's front face (drum and square up, 45 mm tall: keep the slicer's brim on these three);
- pins lying on a flat.

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4.pdf](docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4.pdf). Press fits: push straight with a flat tool or a small vice; a loose one gets a drop of CA glue on the press end.

[![Sorting sheet](docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4_p1.png)](docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 % and lay each part on its outline before you start).*

**Directions** (every picture shows them in its bottom-left corner, seen from the same side as the picture: red +X, green +Y, blue +Z):
- **+Z** is up, toward the fingertip; the frame stands dovetail down.
- **−X** is the palm side: the front of the frame, where the shaft arms and the three rods are. **+X** is the back of the finger, where the levers are.
- **+Y / −Y** are the two sides. The lowest and the top shaft sit on the +Y side, the middle one on −Y.

Each picture colours the parts that step adds and names them on the right (part number, name, which one). Arrows show which way a part is pushed. Grey parts are already in place. Steps 1 to 4b build the finger in the hand, steps 5 to 8 the frame, steps 9 to 11 join them; no loose stack waits for a pin.

**1. Bench: the curl crank.** Lay crank plate UP2 (GRIP-0206) down with its collar up. Put the curl rod (GRIP-0210) on the collar by its big eye (the one bored across the bar) and the dorsal link (GRIP-0207) beside it, lay crank plate UP1 (GRIP-0205) on top, collar down. Press the two crank tie pins (GRIP-0212) through from +Y: one through the E holes and the rod eye, one through the B holes and the link. Rod and link must swing freely. The plates cannot be swapped: the collars only fit facing each other.

![step1_crank-bench](docs/build/step1_crank-bench.png)

**2. Bench: crank into the proximal.** Slide the crank between the two root arms of the proximal (GRIP-0200) from the back (+X side), curl rod hanging down between the arms, dorsal link up inside the phalanx. Press one crank pivot pin (GRIP-0211, the shortest pin) from each side through the arm into the plate's Q hole (it is a press fit in the arm, the plate turns on it): push it in through the round hole in the outer wall, on the Q axis (GRIP-0200 X2). **A printed X1** has no hole there: its wall comes down to 0.7 mm above the Q axis and covers the top 0.9 mm of the pin's path. Cut a small notch, about 3.5 mm wide and 1 mm high, into the wall's lower edge above each Q hole (knife or needle file) until the pin slides past; do not drill through, the hole in the arm behind the wall is the press fit.

![step2_proximal-bench](docs/build/step2_proximal-bench.png)

**3. Bench: middle.** Set the middle (GRIP-0201, ears to the back, +X) into the proximal's fork from above (−Z) and press a knuckle stub pin (GRIP-0169) in from each side. Then curl the middle about 40° (PIP 30 … 50°: straight, the proximal's walls beside the ears close the way in from both sides) and press the M1 pin (GRIP-0170) through the two ears and the dorsal link's top eye, from +Y.

![step3_middle-bench](docs/build/step3_middle-bench.png)

**4a. Bench: DIP link on the distal.** Put the DIP link (GRIP-0165) between the distal's (GRIP-0202) tongues and press the D1 pin (GRIP-0170) through, from +Y.

![step4a_distal-bench](docs/build/step4a_distal-bench.png)

**4b. Bench: distal.** Set the distal into the middle's fork from above (−Z), the DIP link running down inside the middle into the proximal. Press a knuckle stub pin (GRIP-0169) in from each side. Then press the P1 pin (GRIP-0171, the longest pin) from +Y through the proximal's cheeks and the DIP link's lower eye. The finger is now complete; closing the crank by hand curls PIP and DIP.

![step4b_distal](docs/build/step4b_distal.png)

**5. Frame.** Slide the frame (GRIP-0220) onto the tester's dovetail (it slides along X), or stand it on the bench.

![step5_frame](docs/build/step5_frame.png)

**6. Hand shafts.** Push the three shafts into the Ø12.3 bores from the front (toward +X), past the brake shoes (a firm push; the lead-in cone opens the leaf): GRIP-0221 in the lowest bore (+Y side), GRIP-0222 in the middle one (−Y side), GRIP-0223 (the one without a foot disc) in the top one (+Y side). Each stops with its flange on the frame front.

![step6_shafts](docs/build/step6_shafts.png)

**7. Levers.** Turn each shaft so its arm points as in the picture of step 6 (finger straight). Press a hand lever (GRIP-0224) onto each square end from behind (toward −X): the two lower levers point outward and about 30° down (the low one toward +Y, the middle one toward −Y), the top lever points up and about 45° toward −Y. The lever is what keeps the shaft in the frame.

![step7_levers](docs/build/step7_levers.png)

**8. Fork.** Push the fork's (GRIP-0203) journal into the sway bore at the top of the frame from the front (toward +X), stop lobes down. Press the cap (GRIP-0204) onto the journal's end from behind (toward −X) until it is 0.2 from the tower: the fork must still turn freely between the two stop pads.

![step8_fork](docs/build/step8_fork.png)

**9. Finger into the fork.** Lower the finger (from 4b) between the fork cheeks, curl rod hanging down in front of the frame, and press an MCP stub pin (GRIP-0214) in from each side through the cheek into the proximal's arm (press fit in the arm, it turns in the cheek).

![step9_finger](docs/build/step9_finger.png)

**10. Knuckle rods on the lugs.** Hold the long rod (GRIP-0208) with its small cross-bored eye against the proximal's −Y lug and press a headed lug pin (GRIP-0213) through the eye into the lug from −Y (toward +Y). Same with the short rod (GRIP-0209) on the +Y lug, pin from +Y. Press the lug pins in with their flats facing front and back, as drawn (the round side of the shank is the flexion stop). The rods hang down and cross toward the middle.

![step10_lug-rods](docs/build/step10_lug-rods.png)

**11. Rods onto the hand shafts.** Lay each rod's lower eye on its hand shaft arm and press a headed K pin (GRIP-0215) through the eye into the arm from the front (toward +X): curl rod on the top one **first** (once the short rod is pinned to its shaft it hangs in front of that pin), then the long rod on the lowest hand shaft and the short rod on the middle one.

![step11_horn-pins](docs/build/step11_horn-pins.png)

**12. Done.** Both side levers the same way = flex, opposite ways = sway, top lever = curl; each lever stays where you leave it.

![step12_done](docs/build/step12_done.png)


## Not checked

- Nothing is printed yet: every fit (press Ø3.2 for Ø3.1 pins, turning Ø3.4, ball ends, journal Ø8 in Ø8.2, cap press) is the CLAUDE.md default and **NEEDS PRINT TEST**.
- Strength and stiffness: no FEA. The flexion stop is two Ø3.1 printed pins in shear against 0.7 mm lips; the curl rod is 2.0 × 2.4 near its horn eye (Euler load of the whole rod about 80 N; by hand there is no limit: a 20 N push on the top lever pad, 24 mm out, puts ~74 N in the rod through the R 6.5 horn, so close the finger gently and let its own stops take the end of the stroke).
- The model is rigid: play, bending of the rods and the fork, and friction in the ball ends are not in the angles above. Lost motion is an estimate from the drawn clearances.
- Sway beyond the model's envelope at high flexion is only known as the first-contact values in the checks table, at three poses.
- The lug pins can be pressed in with a flat toward the stop lip: the flexion stop then comes about 2° later.
- Bambu Studio sliced the plate without warnings; overhang quality (rod eyes standing on a 2.4 mm foot, the fork's round cheek noses on the bed, the horn pins' heads) was not judged beyond that and the island scan (`tools/islands.py`: none).
- The brake is a calculation (beam formula, µ 0.3): real grip, wear of the shoe and creep of the leaf are unknown. In the CAD the shoe overlaps the shaft by the drawn squeeze (checked by volume: 16.1 … 16.4 mm³ per shoe); a rigid model cannot bend the leaf.
- Pushing a shaft past its shoe at assembly (0.4 mm of leaf travel over the 1 mm lead-in cone) and the lever's press fit on the square are not simulated.
- Lever reach and feel with one hand are a judgement from the CAD, not tested.
