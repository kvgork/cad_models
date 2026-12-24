# v5b: differential knuckle, hand levers, fully printed (GRIP-9028)

The v5 finger without servos (user 2026-12-06: "make a v5b that is manually controlled (so without servos) and fully 3d printable"). Same finger, knuckle, rods and pins as [v5a](../v5a_differential-servo/README.md); where v5a has a servo output, v5b has a printed **hand shaft** with the same horn arm, turned by a lever behind the frame. Every part is printed: **no screws, no bought parts** (36 prints, one plate).

X1 kit with the X2 parts of 2026-12-11 (see [v5b X2](#v5b-x2-2026-12-11)), CAD-checked. **Built and working (user 2026-12-12: "I assembled the v5b and it is good!")**, PLA bodies with PETG pins. Individual fits below still say NEEDS PRINT TEST until measured. Generator `tools/gen_v5.py`, check `tools/verify_v5.py b`, pictures `tools/build_guide_v5.py b`, animations `tools/anim_v5.py`.

| Rotate (both side levers the same way) | Close (top lever) | Sway (side levers opposite ways) |
|---|---|---|
| ![rotate](docs/anim/v5b_rotate.gif) | ![close](docs/anim/v5b_close.gif) | ![sway](docs/anim/v5b_sway.gif) |

All three one after the other: [docs/anim/v5b_all.gif](docs/anim/v5b_all.gif). The captions give the finger angle and what each lever does (side levers: pad up / down from the straight pose; curl lever: degrees). Seen from behind, where the levers are.

## How it is driven and how it holds a pose

- **Three hand shafts** (GRIP-0221 / 0222 / 0223) turn in Ø12.3 bores of the frame, on the axes where v5a's servo outputs are. Each carries the same horn arm and K pin as v5a's horn, so rods, pins and the whole finger are v5a's parts and the lever angles are the servo angles.
- **Three levers** press onto the shafts' square ends behind the frame: two GRIP-0224 on the knuckle shafts, and the curl lever GRIP-0236 (same arm and pad, plus a hub sleeve over the drum end that keeps the curl shaft in place, X2). The two side levers (knuckle inputs) point outward, left and right; the top lever (curl) points up.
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
| Input angles | Flexion 0 → 90°: inputs 0 / 1 turn -60.8 / +61.0°. Sway +20° (tip toward +Y): +18.7 / +19.2°. PIP 0 → 90°: input 2 turns +70.6°. Joint limits -80.6 … 22.0 / -22.4 … 80.7 / -4.4 … 87.6° (X2 model; X1: +60.9, +18.6 / +19.1, 21.8 / -22.1). |
| Coupling | Curl is only decoupled while the finger is straight. With the curl input held, flexing 0 → 90° takes PIP 45 → 36.8°, and from PIP 90 it would push PIP past its stop: at MCP 90 / PIP 90 the curl input is at 59.6° instead of 70.6°. Let the top lever follow when you flex a curled finger. |
| Play (drawn fits) | Ball ends 0.15 per side on the horn pins, 0.2 on the lug and E pins (waist Ø3.5: a pin tilted 21.5° still has 0.08). Lost motion from the model at 0.15: flexion 4.6°, sway 4.0°, PIP 9.6°; a little more with the Ø3.5 waists. |
| Hand shafts | Ø12 drums in Ø12.3 bores 31.3 long, axes at y +6.2 / −6.2 / +6.2, 55 / 38.5 / 22 below the MCP (v5a's servo outputs); horn radii 10.5 / 10.5 / 6.5; flange Ø14.4 on the frame front; 7 mm square end. X2: the two knuckle shafts' arm layer sits 1.0 further toward the palm (x −6.2 … −3.9, was −5.2 … −2.9; v5a unchanged). Axial play of every shaft −0.5 / +0.1 (drawn: flange on the frame front, lever or hub 0.5 off the frame back). |
| Levers | 24 mm from the shaft to the pad centre, square hole 7.1 (press, NEEDS PRINT TEST). Side levers in one plane 0.5 behind the frame, the curl lever 4.5 further back so it passes behind them and the journal cap. X2: the curl lever's hub sleeve Ø14.2 (bore Ø12.4 over the Ø12 drum end) reaches forward to 0.5 off the frame back (x 36.3 … 44.8). |
| Brake | Leaf 1.35 × 8 × 31.3, shoe R 1.6, squeeze 0.4, slot 1.0 behind the leaf: 0.25 mm leaf bend after the 0.15 bore play, ~71 N·mm per shaft (estimate, `gen_v5.brake_numbers()`). |
| Frame | 30 wide, x 4.5 … 35.8, 70.5 high + sway tower; tester dovetail (GRIP-0002 numbers) under it. |
| Envelope | x −10.3 … 44.8 (X2: K pin heads on the moved arms), y ±36 (lever pads), z −30.5 (dovetail bottom) … 152.5 (fingertip). |

## Checks (`python3 articulated_finger/tools/verify_v5.py b`, 19/19 PASS; collision scan with play `scan_v5.py b`, 8/8 PASS, see [v5b X2](#v5b-x2-2026-12-11))

| Check | Result |
|---|---|
| no feature errors / warnings (vendor STEP tolerance note ignored) | PASS: none; 17 sweep steps cut nothing (v3 slots, by design) |
| dovetail numbers == GRIP-0002 | PASS: {'dt_len': 40.0, 'dt_bot': 34.0, 'dt_top': 28.0, 'dt_h': 6.0, 'head_h': 4.0} |
| joints solve: no conflicts, nothing floating; no servo | PASS: {'ball': 6, 'perpendicular': 3, 'revolute': 12, 'rigid': 22, 'printed bodies': 36} |
| SWAY driven -20.0 .. 20.0 (4 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.000 None; end: SWAY 20.0 MCP 0.0 PIP 0.0 DIP 0.0 |
| MCP driven 15.0 .. 90.0 (6 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.000 None; end: SWAY 0.0 MCP 90.0 PIP 0.0 DIP 0.0 |
| CRANK driven 9.7 .. 58.3 (6 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.001 (38.9, 'DIP', 44.73, 44.73); end: SWAY 0.0 MCP 0.0 PIP 90.0 DIP 80.8 |
| hand shaft angles at 32 driven poses == inverse model (<= 0.5 deg) | PASS: max err 0.002 ((-15.7, 45.0, 90.0), 'HORN2', 82.89, 82.89) |
| each hand shaft driven alone (12 steps of 6 deg, the other two locked): the finger moved, sway / MCP / crank == forward model (<= 0.5 deg) | PASS: max err 0.000 ((-31.6, 32.3, 49.3), 'CRANK', 33.56, 33.56); largest move 4.6 |
| MCP range to first contact == (-2.0, 90.0) (<= 0.3 deg), stopped by proximal heels on fork / lug pins on fork lips | PASS: -1.9375000000000004 .. 90.0; stops ('fork-sway-knuckle', 'phalanx-proximal-diff-glue') / ('fork-sway-knuckle', 'pin-2f-lug-head'); curled (PIP 90): (-1.9375000000000004, 90.0, ('fork-sway-knuckle', 'phalanx-proximal-diff-glue'), ('fork-sway-knuckle', 'pin-2f-lug-head')) |
| SWAY stop == (-20.0, 20.0): nothing else touches first (find_limits: fork on frame, within its 0.11 mm mesh tolerance = +1.5 deg), and the fork is free of the frame 0.25 deg inside both stops and overlaps its pad 0.25 deg past them (exact) | PASS: find_limits -21.19 .. 21.20; stops ('fork-sway-knuckle', 'frame-brick-manual') / ('fork-sway-knuckle', 'frame-brick-manual'); (side, offset, angle, overlap mm3, unchecked): [(-1, -0.25, -19.75, 0, 0), (-1, 0.25, -20.25, 0.68, 0), (1, -0.25, 19.75, 0, 0), (1, 0.25, 20.25, 0.68, 0)] |
| CRANK range to first contact == CRANK_STOP (-1.72, 59.47) (<= 0.3 deg) by the finger's own stops, also at MCP 89.5 | PASS: -1.716073375207641 .. 59.468749999999986 = PIP -2.0 .. 92.8; stops ('phalanx-middle-ears', 'phalanx-proximal-diff-glue') / ('phalanx-middle-ears', 'phalanx-proximal-diff-glue'); at MCP 89.5: -1.716073375207641 .. 59.468749999999986 ('phalanx-middle-ears', 'phalanx-proximal-diff-glue') / ('phalanx-middle-ears', 'phalanx-proximal-diff-glue') |
| sway free when flexed (first contact) >= the sway envelope of the model (MCP 45 / PIP 45, MCP 90, MCP 90 / PIP 90) | PASS: MCP 45.0 PIP 38: -20.176334347345133 .. 21.187500000000004 (envelope +-15.7) ('phalanx-proximal-diff-glue', 'rod-curl') / ('fork-sway-knuckle', 'frame-brick-manual'); MCP 89.5 PIP 0: -14.027039805475505 .. 13.875 (envelope +-8.1) ('fork-sway-knuckle', 'rod-knuckle-short') / ('fork-sway-knuckle', 'rod-knuckle-long'); MCP 89.5 PIP 90: -8.914963076368876 .. 13.875 (envelope +-8.1) ('crank-plate-curl-up2', 'rod-curl') /  … |
| a drive 10 deg past each limit stops at the limit | PASS: [('SWAY', -30.0, -20.0), ('SWAY', 30.0, 20.0), ('MCP', -12.0, -2.0), ('MCP', 100.0, 90.0), ('CRANK', -11.72, -1.72), ('CRANK', 69.47, 59.47)] |
| 16 poses (0.5 deg inside the MCP stops, 1.0 inside the sway stops; sway +-19.0 up to MCP 20, +-15.7 at 45, +-8.1 at 89.5) reached by the inverse model: sway / MCP / PIP / DIP == wanted (<= 0.5 deg) | PASS: max err 0.001 ((0.0, 45.0, 45.0), 'DIP', 36.59, 36.59) |
| printed parts at those 16 poses (1.0 deg inside the sway stop): no overlap (clearance + exact interference), 0 unchecked, closest >= 0.04 (pin mouths by interference); brake shoe / shaft pairs left out: checked below | PASS: closest (0.05, 'GRIP-0222_crankshaft-knuckle-high_S', 'GRIP-0224_lever-hand-square7_V1', (15.7, 45.0, 90.0)); fails [] |
| brake: each shoe overlaps its shaft by the drawn 0.4 mm squeeze at all 16 poses (lens x length = 16.36 mm3, +-15 %): the leaf bends by that much in the print | PASS: 16.08 .. 16.36 mm3 |
| 26 exported STLs: volume == body volume (<= 0.5 %) | PASS: 26 files, worst 0.034 % GRIP-0225 |
| 24 pin pieces (shanks + heads) can be pushed in from outside along their axis: swept path free in the parts already there at its build step (tools/insertion.py, straight pose; M1 at PIP 40) | PASS: 24 free |
| 19 lever pieces (hub rings outside the square, curl sleeve outside the drum, arm discs, pads) slide on from behind (-X) at step 7: path free in the frame and the three shafts (tools/insertion.py, straight pose) | PASS: 19 free |

`joint.find_limits` reads a pair that already touches at the start with its 0.11 mm mesh tolerance, so the sway pads are proved by exact interference just inside and just past ±20° instead. Clearance poses sit 0.5° inside the MCP stops and 1.0° inside the sway stops, where the stop faces are still apart.

## Parts

| Part | Name | Size x × y × z (mm, model frame) | How to tell it apart |
|---|---|---|---|
| GRIP-0165 | link-dip-inner | 10.7 × 2.4 × 30.3 | P1 to D1 link, as v3 |
| GRIP-0169 | pin-2f-knuckle-stub | 2.6 × 5.9 × 3.1 | stub pin, PIP / DIP (4) |
| GRIP-0170 | pin-2f-tongue-pivot | 2.6 × 11.2 × 3.1 | M1 and D1 pins (2) |
| GRIP-0171 | pin-2f-cheek-pivot | 2.6 × 17.8 × 3.1 | P1 pin (1, the longest) |
| GRIP-0238 | phalanx-proximal-diff-glue | 16.0 × 18.0 × 56.4 | as GRIP-0200 X3 without the MCP counterbores (X2 2026-12-11: the glued MCP pin grips the full 1.95 arm; Ø5 × 0.15 thrust rings kept); Q-pin access holes; MCP holes to lug holes R 7.5 at 135°, lugs ±8.5 from the centre plane; Q holes at (−3.37, +8.34) from the MCP |
| GRIP-0201 | phalanx-middle-ears | 18.8 × 18.0 × 43.4 | two ears on the back with the M1 hole |
| GRIP-0202 | phalanx-distal-curl90 | 16.0 × 18.0 × 32.4 | as v3 GRIP-0163, slots for PIP 0 … 90 |
| GRIP-0203 | fork-sway-knuckle | 43.7 × 22.0 × 11.2 | **X3** (2026-12-14): bigger elephant-foot chamfers on the bed edges, journal 0.6 × 0.6 (in on the flat × down the round; X2 0.3 × 0.3) and cheek inner faces 0.5 (X2 0.3), because the printed X2 still had to be filed at its bed edge to enter the frame (user 2026-12-14); fit kept, X2 exports in `_superseded/`. X2: cheek holes Ø3.3 (X1 3.4); cheek holes ±6.5 … 8.5, Ø8 journal with two flats, two lobes with a thin lip under the cheeks |
| GRIP-0204 | cap-journal-d8 | 3.0 × 12.0 × 12.0 | ring Ø12, hole Ø8.1 |
| GRIP-0205 | crank-plate-curl-up1 | 14.2 × 4.1 × 18.8 | **X2**: two collars toward −Y, the small one on E and a Ø5 one on B that reaches over the dorsal link (X1: E collar only, see Crank X2 below); holes Q (turning), E and B (press) |
| GRIP-0206 | crank-plate-curl-up2 | 14.2 × 1.7 × 18.8 | as GRIP-0205 X1 mirrored: E collar only |
| GRIP-0207 | link-dorsal-curl | 9.3 × 2.4 × 51.2 | pin to pin 44.44 |
| GRIP-0208 | rod-knuckle-long | 5.8 × 9.1 × 60.3 | pin to pin 55.16 (the long rod) |
| GRIP-0209 | rod-knuckle-short | 5.8 × 9.2 × 43.8 | pin to pin 38.73 |
| GRIP-0210 | rod-curl | 6.0 × 5.3 × 32.1 | pin to pin 26.50, eyes bored at 90° to each other |
| GRIP-0212 | pin-2f-crank-tie | 2.6 × 7.9 × 3.1 | plain pin 7.9 long (2) |
| GRIP-0213 | pin-2f-lug-head | 2.6 × 7.2 × 5.0 | headed pin along Y, 6.7 under the head (2) |
| GRIP-0237 | pin-2f-mcp-glue | 2.6 × 4.9 × 5.0 | MCP pin (2): solid Ø3.1 with two flats, head Ø5 × 0.8 on the fork cheek, no slot or barb; glued (CA) in the proximal's arm; replaces GRIP-0226 (X2) |
| GRIP-0215 | pin-2f-horn-head | 6.4 × 5.0 × 2.6 | headed pin, 5.9 under the head (3) |
| GRIP-0225 | pin-2f-crank-axle | 2.6 × 12.2 × 3.1 | plain pin 12.2 long (1): the Q axle, through both arms and both crank plates |
| GRIP-0220 | frame-brick-manual | 40.0 × 34.0 × 97.5 | three Ø12.3 bores, each with a leaf and shoe beside it; sway bore Ø8.2 |
| GRIP-0221 | crankshaft-knuckle-low | 46.5 × 18.7 × 15.3 | **X2**: arm layer 1.0 further toward the palm (hub 1 mm longer); pin 10.5 from the axis; foot disc Ø13 |
| GRIP-0222 | crankshaft-knuckle-high | 46.5 × 18.7 × 15.4 | as GRIP-0221 X2 (same shape; kept as two numbers: the square is clocked differently) |
| GRIP-0223 | crankshaft-curl | 43.3 × 14.5 × 14.4 | pin 6.5 from the axis; 4.5 longer |
| GRIP-0224 | lever-hand-square7 | 4.0 × 33.5 × 25.5 | square hole 7.1, pad 24 from the hole (2: the knuckle levers) |
| GRIP-0236 | lever-hand-curl-hub | 8.5 × 29.6 × 30.6 | as GRIP-0224 with a Ø14.2 hub sleeve (bore Ø12.4) on the front: the curl lever (1, X2) |

The two crank plates are mirror parts with their own numbers (UP1 on the +Y side, UP2 on −Y); they cannot be fitted the wrong way round, because the collars must face the curl rod and the dorsal link.

**Crank X2 (2026-12-08).** Building v5b, the curl crank had so much side play in the proximal that it kept falling out (inside measured 8 mm, crank 6 mm). In X1 the crank could fold together on its tie pins. The curl rod's eye on E is only 2.4 thick between collars 4.6 apart, and those collars cannot reach further because the rod tilts 21° on E. The dorsal link sits on the −Y side only, which left UP1 3 mm of free travel at B. **GRIP-0205 X2** has a Ø5 collar on B that fills that space to 0.15 mm off the link, so the crank keeps its 8.0 mm width (the plates' outer faces are unchanged; a wider crank would not fit the printed 8 mm space). **GRIP-0225** is one 12.2 mm Q axle through both arms and both plates. It replaces the two 3.25 mm GRIP-0211 pins, which reached only 1.15 mm into the plates and could walk out through the X2 wall holes. Fit with the old parts is kept: GRIP-0206 and the tie pins are unchanged (GRIP-0200 has since gone to X3 in MCP X2; old GRIP-0214 stubs would grip only 0.75 mm in an X3 arm, use GRIP-0226); an X1 crank works with the new axle, an X2 crank with the old pins. **NEEDS PRINT TEST.** Joint coordinates at the straight pose (x, z from the MCP centre): lugs (−5.30, +5.30) at y ±8.5; Q (−3.37, +8.34); E (0, 0); B (5.10, -4.71); M1 (7.62, 39.67).

**MCP X2 (2026-12-09).** Building v5b, the user found the proximal–fork joint too weak: the MCP stub pins walked out and the joint wobbled. **GRIP-0200 X3** gets a Ø3.9 × 1.2 counterbore on each arm's inner face and a Ø5 × 0.15 thrust ring on each arm's outer face (axial play to the fork cheek 0.3 → 0.15 per side). A snap pin **GRIP-0226** (head Ø5 × 0.8 outside the cheek, a small barb with 0.25 catch per side in the counterbore, slot 0.8 running 2.6 mm behind the barb so it flexes about 5 % going in) replaces each GRIP-0214. Print one or two spare pins. One pin through the whole knuckle is impossible: the curl rod's pin E sits on the MCP axis when the finger is straight, and the crank plates pass 0.4 inside the arms. The fork GRIP-0203 is unchanged. **NEEDS PRINT TEST** (barb snap-in force and hold).

### v5b X2 (2026-12-11)

Building v5b, the user found two collisions: the K2 pin head on the curl shaft rubbed the 0222 arm / short rod 0209, and the curl lever V2 hit the journal cap 0204. A play analysis found the cause in both: the curl shaft GRIP-0223 could slide up to 5.0 mm toward the palm (its lever sat 5.0 behind the frame back, the flange only stops it the other way); the knuckle shafts have −0.5 / +0.1. User decisions of 2026-12-11, built here:

- **Curl lever GRIP-0236** (new PN; GRIP-0224 stays for the two knuckle levers, qty 3 → 2): GRIP-0224's arm and pad plus a hub sleeve Ø14.2 (0.9 wall; bore Ø12.4 over the Ø12 drum end) that reaches forward to 0.5 off the frame back (x 36.3 … 44.8). The curl shaft's axial play becomes −0.5 / +0.1 drawn, like the knuckle shafts (−0.3 when the lever is pressed fully onto the drum's end). Volume +170.3 mm³ against GRIP-0224 (sleeve computed +170.5).
- **Re-layer: GRIP-0221 X2 / GRIP-0222 X2** (drop-in): the knuckle shafts' arm layer moves 1.0 toward the palm (x −5.2 … −2.9 → −6.2 … −3.9; the hub between arm and flange is 1.0 longer, +55.5 mm³ each). K0 / K1 pins and the rods' lower eyes move with it. The rods GRIP-0208 / 0209 are **unchanged** (same files): their eye-to-eye lengths stay, they tilt about 1.05° / 1.5° and the horns take up the difference: straight-pose horn angles shift +0.27° (K0) / −0.41° (K1), at most 0.42° / 0.66° anywhere in the envelope (analytic model `gen_v5.M_B` against `M_A`; curl unchanged). Every stop is unchanged (checks: MCP −1.94 … 90.0, sway ±20, crank −1.72 … 59.47); the horn joint limits become −80.6 … 22.0 / −22.4 … 80.7. v5a is not changed.
- **MCP pin GRIP-0237** (option M1; replaces the snap pin GRIP-0226, which gripped only 0.75 mm of the 1.8 arm, had its slot in the load path and wobbled the tip about 1.8 mm): solid Ø3.1 pin with two flats, head Ø5 × 0.8, no slot, no barb. It is pressed into the proximal's arm over 1.90 of its 1.95 mm (tip 0.05 short of the inner face) and **glued with CA** (gel CA in the arm bore before the pin goes in, build step 9); it turns in the fork cheek. Printed lying on a flat (`print_orient.json`), so the layers run along the pin and the load never shears a layer line. Bed-edge chamfers 0.3 on the flats' shank edges (elephant foot).
- **Proximal GRIP-0238** (new PN: it breaks fit with GRIP-0226, whose barb needs the counterbore): GRIP-0200 X3 without the Ø3.9 × 1.2 counterbores; thrust rings kept. +10.6 mm³ (the refilled counterbores).
- **Fork GRIP-0203 X2**: cheek holes Ø3.3 (0.10 per side on the Ø3.1 pin; X1 Ø3.4 still takes old pins) and 0.3 elephant-foot chamfers on the bed edges of the journal (equal legs: 0.3 on the flat, 0.3 along the round) and of the cheeks' inner faces, so the first layer no longer widens the Ø8 journal past its 0.1 clearance (the user had to file the X1 down). +0.44 mm³ (holes +2.25, chamfers −1.77).
- **No sway stop** (user decision): sway beyond the design envelope (the full ±20 straight, falling to ±8° at MCP 90) is not stopped by a part; out there the rods brush other parts at 0.02 … 0.06 mm (phase-1 scan). Stay inside the envelope by hand.

**Collision scan with play** (`python3 articulated_finger/tools/scan_v5.py b`, log `cad/GRIP-9028_assy-finger-differential-manual.scan.verify.log`): 8/8 PASS. 17 sway × 21 MCP × 24 crank = 8568 poses per case (steps ≤ 2.4 / 4.6 / 2.6°, sway inside the design envelope), case 0 drawn and cases 1 … 4 with the three hand shafts at the ends of their axial play (−0.5 / +0.1) in a covering array (every pair of shafts sees all four end combinations); rigid-body model `kin_v5.py` checked against SolidCraft bounding boxes at 2 driven poses (≤ 0.0075 mm). No overlap deeper than the 0.02 mesh tolerance between parts of different inputs. Min gaps (drawn / worst with play): **K2 head to 0222 arm 1.30 / 0.70** (target ≥ 1.3 / ≥ 0.7, met exactly; X1 had 0.30 drawn); **curl lever V2 to cap 0204 1.80 / 1.30**; curl lever to the fork 1.30 with play; curl lever / hub to the knuckle levers V0 13.7, V1 6.5; the lever-to-frame play-end stops are face contacts (frame x ≤ 35.8, levers x ≥ 36.3), proved from extents. **Open point, NEEDS PRINT TEST (user decision 2026-12-11: print and test as is):** the long rod 0208 now passes 0.17 … 0.24 in front of the 0222 arm (X1: 0.55) and touches it (0.000, depth 0.003, within mesh tolerance) whenever shaft 1 sits at its −0.5 end (cases 1 and 3, about 2160 poses, sway −19 … 0, MCP near 0): the re-layer that gave K2 its gap took it from the rod. If it rubs (input 0 drags input 1), the fixes worked out but not built are: short hubs on the knuckle levers (0224 X2, shaft play ±0.1) plus a 0.5 relief on the 0222 arm's palm face along the rod band (0222 X3), about 0.5 mm with play. Touches within tolerance, all known or bearing contacts: curl rod / proximal 0.015 at sway −19 (phase 1: 0.013), E tie pin in the curl rod eye 0.006.

### Fork X3 (2026-12-14)

The printed fork GRIP-0203 X2 (0.3 elephant-foot chamfers) still had to be filed at its **bottom edge (bed side)** before its journal went into the frame's sway bore (user 2026-12-14). The fork prints on its +Z face, so that edge is the journal's first layers, which the first-layer squash widens past the 0.1 per side clearance in the Ø8.2 bore. `tools/printer.json` has no elephant-foot compensation. **GRIP-0203 X3** (fit kept, so the same PN; v5b and v5c use it, v5a keeps X1):

- Journal bed edge: chamfer **0.6 in on the flat × 0.6 down the round** (X2 0.3 × 0.3), all along the journal.
- Cheek inner faces' bed edges: **0.5 × 45°** (X2 0.3); the proximal's heels land at y 6.5 … 7.0 on that edge at MCP −2, inside the chamfer, so the MCP extension stop is unchanged (verify: −1.94).
- Nothing else changes (cheek holes, journal Ø8 with flats, lobes and lip as X2).

Measured on the exported STL (journal to the frame bore, smallest surface gap per layer band below the bed face; drawn fit 0.10): **X3 0.369 / 0.260 / 0.104 / 0.095** for bands 0–0.2 / 0.2–0.4 / 0.4–0.6 / 0.6–0.8 mm (X2: 0.095 in every band). Across the layer tops that is 0.76 / 0.58 / 0.37 mm of room per side for the squashed first layers. Checks after the change: `verify_v5.py b` 19/19 PASS; collision scan with play re-run for every pair with the fork (`scan_v5.py b --pairs-with GRIP-0203`, the other 35 bodies' STLs byte-identical to the last scan) and merged: 8/8 PASS, fork gaps unchanged or larger (fork / proximal 0.016 → 0.018, fork / frame 0.069). X2 exports are in `exports/_superseded/`. **NEEDS PRINT TEST** (does it now slide in without filing).

Reprint (PLA, for the kit you already built): `exports/plates/GRIP-9028_assy-finger-differential-manual_reprint-pla_plate1-pla_X1.3mf`, fork X3 only, ~2 g, ~7 min, no slicer warnings. The cap GRIP-0204 and everything else are reused.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**36 prints from 26 STL files.** Quantities counted from the assembly `cad/GRIP-9028_assy-finger-differential-manual.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0165_link-dip-inner_X1.stl` | LINK, INNER, P1 TO D1 (DIP FOLLOWS PIP), 2.4 THICK, ARTICULATED FINGER V3 | PETG, FDM |
| 4 | `GRIP-0169_pin-2f-knuckle-stub_X1.stl` | PIN, PRINTED, D3.1 X 5.95, 2 FLATS, PRESS IN TONGUE, TURNS IN CHEEK | PETG, FDM |
| 2 | `GRIP-0170_pin-2f-tongue-pivot_X1.stl` | PIN, PRINTED, D3.1 X 11.2, 2 FLATS, PRESS IN TWIN TONGUES (M1, D1, L) | PETG, FDM |
| 1 | `GRIP-0171_pin-2f-cheek-pivot_X1.stl` | PIN, PRINTED, D3.1 X 17.8, 2 FLATS, PRESS IN -Y CHEEK (B0, P1) | PETG, FDM |
| 1 | `GRIP-0201_phalanx-middle-ears_X1.stl` | PHALANX, MIDDLE 25, TWIN TONGUES + DORSAL EARS (M1), PIP 0-90, ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0202_phalanx-distal-curl90_X1.stl` | PHALANX, DISTAL 22, AS GRIP-0163 WITH LINK SLOTS FOR PIP 0-90, ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0203_fork-sway-knuckle_X3.stl` | FORK, SWAY, MCP CHEEKS + RIBS, D8 JOURNAL WITH 2 FLATS, FLEX STOP LOBES, ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0204_cap-journal-d8_X1.stl` | CAP, RETAINING, PRESS ON D8 JOURNAL END | PETG, FDM |
| 1 | `GRIP-0205_crank-plate-curl-up1_X2.stl` | PLATE, BELL CRANK, CURL, +Y SIDE (UP1), E ARM 9, COLLAR TOWARD -Y, B COLLAR TO THE DORSAL LINK (X2) | PETG, FDM |
| 1 | `GRIP-0206_crank-plate-curl-up2_X1.stl` | PLATE, BELL CRANK, CURL, -Y SIDE (UP2, MIRROR OF GRIP-0205), COLLAR TOWARD +Y | PETG, FDM |
| 1 | `GRIP-0207_link-dorsal-curl_X1.stl` | LINK, DORSAL, BELL CRANK TO MIDDLE EARS, 2.4 THICK | PETG, FDM |
| 1 | `GRIP-0208_rod-knuckle-long_X1.stl` | ROD, KNUCKLE, 55 LONG, BALL ENDS (HOURGLASS), LOWER HORN TO -Y LUG | PETG, FDM |
| 1 | `GRIP-0209_rod-knuckle-short_X1.stl` | ROD, KNUCKLE, 39 LONG, BALL ENDS (HOURGLASS), UPPER HORN TO +Y LUG | PETG, FDM |
| 1 | `GRIP-0210_rod-curl_X1.stl` | ROD, CURL, 26.5 LONG, BALL ENDS (HOURGLASS), CURL HORN TO BELL CRANK E | PETG, FDM |
| 2 | `GRIP-0212_pin-2f-crank-tie_X1.stl` | PIN, PRINTED, D3.1 X 7.9, 2 FLATS, PRESS IN BOTH CRANK PLATES (E, B) | PETG, FDM |
| 2 | `GRIP-0213_pin-2f-lug-head_X1.stl` | PIN, PRINTED, D3.1, HEAD D5, 2 FLATS, PRESS IN PROXIMAL LUG, KNUCKLE ROD BALL END ON IT | PETG, FDM |
| 3 | `GRIP-0215_pin-2f-horn-head_X1.stl` | PIN, PRINTED, D3.1 X 5.9, HEAD D5, 2 FLATS, ALONG X, PRESS IN HORN, ROD BALL END ON IT | PETG, FDM |
| 1 | `GRIP-0220_frame-brick-manual_X1.stl` | FRAME, 3 X D12 SHAFT BORES WITH PRINTED BRAKE SHOES, SWAY TOWER + STOP PADS, TESTER DOVETAIL, ARTICULATED FINGER V5B | PETG, FDM |
| 1 | `GRIP-0221_crankshaft-knuckle-low_X2.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (LOWER KNUCKLE INPUT), SQUARE 7 END; X2: ARM LAYER 1.0 TOWARD THE PALM | PETG, FDM |
| 1 | `GRIP-0222_crankshaft-knuckle-high_X2.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (UPPER KNUCKLE INPUT), SQUARE 7 END; X2: ARM LAYER 1.0 TOWARD THE PALM | PETG, FDM |
| 1 | `GRIP-0223_crankshaft-curl_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 6.5 (CURL INPUT), SQUARE 7 END, 4.5 LONGER | PETG, FDM |
| 2 | `GRIP-0224_lever-hand-square7_X1.stl` | LEVER, HAND, 30 LONG, SQUARE 7 PRESS HOLE, THUMB PAD | PETG, FDM |
| 1 | `GRIP-0225_pin-2f-crank-axle_X1.stl` | PIN, PRINTED, D3.1 X 12.2, 2 FLATS, THROUGH BOTH PROXIMAL ARMS AND CRANK PLATES (Q), REPLACES 2 X GRIP-0211 | PETG, FDM |
| 1 | `GRIP-0236_lever-hand-curl-hub_X1.stl` | LEVER, HAND, CURL, SQUARE 7 PRESS HOLE, D14.2 HUB SLEEVE OVER THE DRUM TO 0.5 FROM THE FRAME (CURL SHAFT RETENTION), THUMB PAD, REPLACES ONE GRIP-0224 | PETG, FDM |
| 2 | `GRIP-0237_pin-2f-mcp-glue_X1.stl` | PIN, PRINTED, D3.1 X 4.15, HEAD D5 X 0.8, 2 FLATS, ELEPHANT-FOOT CHAMFERS, GLUED (CA) IN PROXIMAL ARM, TURNS IN FORK CHEEK D3.3 (MCP), REPLACES GRIP-0226 | PETG, FDM |
| 1 | `GRIP-0238_phalanx-proximal-diff-glue_X1.stl` | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT, AS GRIP-0200 X3 WITHOUT MCP SNAP COUNTERBORES (GLUED MCP PINS GRIP-0237), ARTICULATED FINGER V5B | PETG, FDM |
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners.

<!-- fasteners:end -->

## Print plate

`exports/plates/GRIP-9028_assy-finger-differential-manual_plate1-petg_X1.3mf` holds all 36 parts on one PETG plate (X2D, Textured PEI; fork X3 since 2026-12-14). Bambu Studio estimates **~60 g, ~142 min**, and its slice gave no warnings. Orientation (`print_orient.json`):
- frame on its back (bores, brake leaves and the dovetail are vertical prisms); fork on its top face (stop lobes up);
- proximal and middle on their palm, distal on its back (as v3, the middle turned over because of its ears);
- links, curl rod, crank plates and levers flat; knuckle rods on their front face;
- hand shafts standing on the arm's front face (drum and square up, 45 mm tall: keep the slicer's brim on these three);
- pins lying on a flat (the glued MCP pins GRIP-0237 too: the load shears the pin across its axis, so its layers run along it; never stand it on its head);
- the curl lever GRIP-0236 flat on its back, hub sleeve up.

**Reprint of the X2 parts only (2026-12-11)**, for a kit already printed: the user prints the finger bodies in PLA and the pins in PETG for test prints, so two plates (`tools/plates.py … --only … --material PLA`):
- `exports/plates/GRIP-9028_assy-finger-differential-manual_reprint-x2-bodies_plate1-pla_X1.3mf` (printed 2026-12-11; it still holds the **old fork X2**: for a new fork use the X3 reprint plate above, see [Fork X3](#fork-x3-2026-12-14)): fork GRIP-0203 X2, proximal GRIP-0238, hand shafts GRIP-0221 X2 / 0222 X2 (4 parts, PLA Basic, ~13 g, ~37 min, no slicer warnings; shafts in PLA for the fit test, PETG for a finger to keep: they print standing and carry lever torque and brake friction across the layers). A PLA proximal also means the crank, middle and Q axle go into the new proximal again (build steps 1 … 4b).
- `exports/plates/GRIP-9028_assy-finger-differential-manual_reprint-x2-petg_plate1-petg_X1.3mf`: 2 MCP pins GRIP-0237 and 3 horn pins GRIP-0215 lying on a flat (5 parts, PETG HF, ~0 g, ~3 min, no slicer warnings). The 0215 pins are in it because the first v5b plate stood them on their head. Add a spare pin or two in the slicer (copy the part).
Reused unchanged: frame 0220, cap 0204, rods 0208 / 0209 / 0210, curl shaft 0223, knuckle levers 0224, every other pin and the finger's other parts. Rods 0208 / 0209 are the same files: in the assembly they only tilt about 1° to the moved K pins.

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4.pdf](docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4.pdf). Press fits: push straight with a flat tool or a small vice; a loose one gets a drop of CA glue on the press end.

[![Sorting sheet](docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4_p1.png)](docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 % and lay each part on its outline before you start).*

**Directions** (every picture shows them in its bottom-left corner, seen from the same side as the picture: red +X, green +Y, blue +Z):
- **+Z** is up, toward the fingertip; the frame stands dovetail down.
- **−X** is the palm side: the front of the frame, where the shaft arms and the three rods are. **+X** is the back of the finger, where the levers are.
- **+Y / −Y** are the two sides. The lowest and the top shaft sit on the +Y side, the middle one on −Y.

Each picture colours the parts that step adds and names them on the right (part number, name, which one). Arrows show which way a part is pushed. Grey parts are already in place. Steps 1 to 4b build the finger in the hand, steps 5 to 8 the frame, steps 9 to 11 join them; no loose stack waits for a pin.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Reference: v5b X2 is built and works (user 2026-12-12); this list is what that build needed before step 1, so the steps never stop for a drill, a knife or glue. Press fits: push straight with a flat tool or a small vice. The MCP pins are glued in step 9 during assembly (the pin passes the cheek into the arm, so it cannot be glued beforehand): here they are only dry-fitted and the glue is put ready.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Needle files: bed-edge lips on fit faces; Small vice or a flat tool: press fits (push straight); Drill bits of the drawn hole size, turned by hand in a pin vise (never a power drill): cleaning a tight printed hole; Ø3.3 drill bit: MCP cheek holes if tight; Gel (medium) CA glue and a toothpick (not in the base/README.md stock list): glued pins; Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0238 phalanx-proximal-diff-glue ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** Q axle GRIP-0225 into the proximal's +Y arm Q hole, by hand, about 1 mm, then pull it out. Tool: fingers. Check: it starts with firm thumb pressure. If it slides through by itself the arm hole is loose: step 2 then puts a drop of CA glue at the +Y arm.
#### GRIP-0200 phalanx-proximal-diff X1 (only if you build with an old X1 print)
- [ ] **Cut:** a notch about 3.5 mm wide and 1 mm high into the outer wall's lower edge above each Q hole (the X1 wall covers the top 0.9 mm of the Q axle's path). Do not drill through: the hole in the arm behind the wall is the press fit. Tool: knife or needle file. Check: the Q axle GRIP-0225 slides past the wall to the arm hole.
#### GRIP-0203 fork-sway-knuckle ×1
- [ ] **Clean up:** brim off; deburr the bed-side ends of the cheek holes and the journal. Do not file the journal: X3 has banded bed-side clearance for the elephant foot. Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the two Ø3.3 MCP cheek holes, only if the MCP pin GRIP-0237 binds in them. Tool: Ø3.3 drill bit turned by hand. Check: MCP pin GRIP-0237 turns in each cheek hole, no play you can feel.
- [ ] **Test-fit:** the journal in the frame's Ø8.2 sway bore, from the front, then out again. Tool: fingers. Check: it turns freely by hand and slides in past the bore's bed-side edge.
#### GRIP-0204 cap-journal-d8 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the cap's bore is round; it is pressed on in step 8.
#### GRIP-0220 frame-brick-manual ×1
- [ ] **Clean up:** brim off; deburr the bed-side edges of the three Ø12.3 shaft bores and the Ø8.2 sway bore; the brake leaves stay as printed (no filing on the shoes). Tool: flush cutter, deburring knife. Check: no lip in the bores; each brake leaf moves when pressed and is not cracked.
#### GRIP-0221 crankshaft-knuckle-low ×1
- [ ] **Clean up:** brim off; the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
#### GRIP-0222 crankshaft-knuckle-high ×1
- [ ] **Clean up:** brim off; the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
#### GRIP-0223 crankshaft-curl ×1
- [ ] **Clean up:** brim off; the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
#### GRIP-0224 lever-hand-square7 ×2
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** start it on its shaft's square end by hand (about 1 mm), then pull it off. Tool: fingers. Check: it goes on with thumb pressure and does not wobble on the square.
#### GRIP-0236 lever-hand-curl-hub ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** start it on its shaft's square end by hand (about 1 mm), then pull it off (sleeve first, over the drum end of GRIP-0223). Tool: fingers. Check: the sleeve slides over the drum end; the lever does not wobble.
#### GRIP-0237 pin-2f-mcp-glue ×2
- [ ] **Check:** pin printed lying on a flat: flats clean, head round. Tool: deburring knife. Check: no blob on the shank.
- [ ] **Test-fit:** each pin dry, loose parts: through a fork cheek hole (Ø3.3, GRIP-0203), then about 1 mm into a proximal arm bore (press fit, GRIP-0238); pull it out again. Tool: fingers. Check: it turns in the cheek with no binding and no play you can feel, and starts into the arm bore with thumb pressure.
#### GRIP-0201 phalanx-middle-ears ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0202 phalanx-distal-curl90 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0165 link-dip-inner ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0205 crank-plate-curl-up1 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: collar flat, the plate lies flat on its outline.
#### GRIP-0206 crank-plate-curl-up2 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: collar flat, the plate lies flat on its outline.
#### GRIP-0207 link-dorsal-curl ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0208 rod-knuckle-long ×1
- [ ] **Clean up:** rod printed on its narrow foot: brim off, the eyes clean. Tool: flush cutter, deburring knife. Check: a Ø3.1 pin turns in each eye.
#### GRIP-0209 rod-knuckle-short ×1
- [ ] **Clean up:** rod printed on its narrow foot: brim off, the eyes clean. Tool: flush cutter, deburring knife. Check: a Ø3.1 pin turns in each eye.
#### GRIP-0210 rod-curl ×1
- [ ] **Clean up:** rod printed on its narrow foot: brim off, the eyes clean. Tool: flush cutter, deburring knife. Check: a Ø3.1 pin turns in each eye.
#### GRIP-0169 pin-2f-knuckle-stub ×4
- [ ] **Check:** pin printed lying on a flat: flats clean, no stringing. Tool: deburring knife. Check: flats clean; the pin turns freely in a Ø3.4 turning hole and starts by hand into a Ø3.2 press hole.
#### GRIP-0170 pin-2f-tongue-pivot ×2
- [ ] **Check:** pin printed lying on a flat: flats clean, no stringing. Tool: deburring knife. Check: flats clean; the pin turns freely in a Ø3.4 turning hole and starts by hand into a Ø3.2 press hole.
#### GRIP-0171 pin-2f-cheek-pivot ×1
- [ ] **Check:** pin printed lying on a flat: flats clean, no stringing. Tool: deburring knife. Check: flats clean; the pin turns freely in a Ø3.4 turning hole and starts by hand into a Ø3.2 press hole.
#### GRIP-0212 pin-2f-crank-tie ×2
- [ ] **Check:** pin printed lying on a flat: flats clean, no stringing. Tool: deburring knife. Check: flats clean; the pin turns freely in a Ø3.4 turning hole and starts by hand into a Ø3.2 press hole.
#### GRIP-0213 pin-2f-lug-head ×2
- [ ] **Check:** pin printed lying on a flat: flats clean, no stringing. Tool: deburring knife. Check: flats clean; the pin turns freely in a Ø3.4 turning hole and starts by hand into a Ø3.2 press hole.
#### GRIP-0215 pin-2f-horn-head ×3
- [ ] **Check:** pin printed lying on a flat: flats clean, no stringing. Tool: deburring knife. Check: flats clean; the pin turns freely in a Ø3.4 turning hole and starts by hand into a Ø3.2 press hole.
#### GRIP-0225 pin-2f-crank-axle ×1
- [ ] **Check:** pin printed lying on a flat: flats clean, no stringing. Tool: deburring knife. Check: flats clean; the pin turns freely in a Ø3.4 turning hole and starts by hand into a Ø3.2 press hole.
#### Glue for step 9 (gel CA)
- [ ] **Pre-glue:** put the gel CA and a toothpick next to the bench and read the bottle's open time (step 9 pushes both pins home within it). Tool: gel (medium) CA. Check: the nozzle is not blocked: a drop comes out on scrap.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9028_assy-finger-differential-manual_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**1. Bench: the curl crank.** Lay crank plate UP2 (GRIP-0206) down with its collar up. Put the curl rod (GRIP-0210) on the collar by its big eye (the one bored across the bar) and the dorsal link (GRIP-0207) beside it, lay crank plate UP1 (GRIP-0205) on top, collars down: its big B collar sits on the dorsal link's eye and holds the crank at its full 8 mm width. Press the two crank tie pins (GRIP-0212) through from +Y: one through the E holes and the rod eye, one through the B holes and the link. Rod and link must swing freely. The plates cannot be swapped: the collars only fit facing each other.

![step1_crank-bench](docs/build/step1_crank-bench.png)

**2. Bench: crank into the proximal.** Slide the crank between the two root arms of the proximal (GRIP-0238) from the back (+X side), curl rod hanging down between the arms, dorsal link up inside the phalanx. Line up the plates' Q holes with the arms' Q holes and push the Q axle (GRIP-0225, the plain 12.2 mm pin) in from +Y through the round hole in the outer wall: through the +Y arm, both crank plates and into the −Y arm, until its end is flush with the +Y arm's face (push it the last mm with a Ø3 rod or a 2.5 mm Allen key through the wall hole). It is a press fit in both arms; the plates turn on it. If step 0 found the axle loose in the arm hole, put a drop of CA glue at the +Y arm (prepared in step 0: the test fit). An old **GRIP-0200 X1** print has no hole in the outer wall; its notches are cut in step 0 (prepared in step 0).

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

**7. Levers.** Turn each shaft so its arm points as in the picture of step 6 (finger straight). Press a knuckle lever (GRIP-0224) onto each of the two lower square ends from behind (toward −X): they point outward and about 30° down (the low one toward +Y, the middle one toward −Y). Press the curl lever with the hub sleeve (GRIP-0236) onto the top square end, sleeve first: the sleeve slides over the drum end, and the lever stops on the drum's end face (the square's shoulder, as the other levers); the sleeve then ends 0.3 … 0.5 mm off the frame back (drawn 0.5 with the lever 0.2 short of the shoulder). If the sleeve touches the frame the brake still works, but pull the lever back a little. It points up and about 45° toward −Y. The levers, and the curl lever's sleeve, keep the shafts in the frame.

![step7_levers](docs/build/step7_levers.png)

**8. Fork.** Push the fork's (GRIP-0203) journal into the sway bore at the top of the frame from the front (toward +X), stop lobes down. Press the cap (GRIP-0204) onto the journal's end from behind (toward −X) until it is 0.2 from the tower: the fork must still turn freely between the two stop pads.

![step8_fork](docs/build/step8_fork.png)

**9. Finger into the fork, MCP pins glued** (prepared in step 0: pins test-fitted loose, gel CA ready). Dry-fit first: lower the finger (from 4b) between the fork cheeks, curl rod hanging down in front of the frame, push an MCP pin (GRIP-0237) in from each side through the Ø3.3 cheek hole into the proximal's arm until the head sits on the cheek, and check the finger rotates freely (0.1 per side in the cheeks; the arm bore is a press fit). Pull the pins and the finger out again. Then with a toothpick put a small drop of **gel (medium) CA glue** into each arm bore from the arm's outer face, lower the finger in and push both pins home at once, within the glue's open time. Wipe off what squeezes out at the cheek and move the finger through its rotation a few times while the glue sets, so no glue holds a pin in its cheek; then wait 10 min before step 10 presses the lug pins across the same knuckle (gel CA handling time: my assumption, the time on your bottle wins). The pins are glued in the arms and turn in the cheeks (the pin end sits 0.05 inside the arm's inner face, 0.4 from the crank plate: there is no way to reach it with glue afterwards). Taking it apart is not designed: drill the pins out. **NEEDS PRINT TEST** (glue hold in PLA / PETG, open time).

![step9_finger](docs/build/step9_finger.png)

**10. Knuckle rods on the lugs.** Hold the long rod (GRIP-0208) with its small cross-bored eye against the proximal's −Y lug and press a headed lug pin (GRIP-0213) through the eye into the lug from −Y (toward +Y). Same with the short rod (GRIP-0209) on the +Y lug, pin from +Y. Press the lug pins in with their flats facing front and back, as drawn (the round side of the shank is the flexion stop). The rods hang down and cross toward the middle.

![step10_lug-rods](docs/build/step10_lug-rods.png)

**11. Rods onto the hand shafts.** Lay each rod's lower eye on its hand shaft arm and press a headed K pin (GRIP-0215) through the eye into the arm from the front (toward +X): curl rod on the top one **first** (once the short rod is pinned to its shaft it hangs in front of that pin), then the long rod on the lowest hand shaft and the short rod on the middle one.

![step11_horn-pins](docs/build/step11_horn-pins.png)

**12. Done.** Both side levers the same way = flex, opposite ways = sway, top lever = curl; each lever stays where you leave it.

![step12_done](docs/build/step12_done.png)


## Not checked

- **X2 (2026-12-11), all NEEDS PRINT TEST:** the CA glue hold of the MCP pin GRIP-0237 in the proximal's arm (PLA or PETG; 1.90 mm of grip, press fit Ø3.1 in the arm bore), the 0.10 per side turning fit in the fork's Ø3.3 cheek hole (elephant foot and hole shrink may close it: ream with a 3.3 drill by hand if it binds), the 0.3 elephant-foot chamfers on the fork journal and cheeks (they replace the file work the user did on the X1 fork; the journal fit in the Ø8.2 bore is not measured), the curl lever's sleeve press on the square and its 0.3 … 0.5 gap to the frame back (a sleeve that touches the frame adds friction to the curl lever), and the glue staying out of the cheek. The re-layered knuckle shafts keep their old rods: the 1.05° / 1.5° rod tilt and the 0.3 … 0.7° horn shift are from the model, not measured. The old MCP snap pin GRIP-0226 notes (barb, counterbore, 0.75 mm grip) apply to v5a only now.
- **Crank X2 (GRIP-0205 X2 + GRIP-0225), NEEDS PRINT TEST:** the drawn space for the crank is 8.5 (proximal centre, ±4.25) to 8.8 (between the arms) against an 8.0 crank; on a print whose space measures 8.0 the crank has no side play left and may bind on Q: sand the plates' outer faces lightly if it does. The B collar's 0.15 gap to the dorsal link is drawn, not measured; the axle and the collar are covered by the 16-pose overlap check, which accepts pin pairs from 0 to 0.04 without a per-pair figure. The E side still has 1.1 per side between the collars and the 2.4 rod eye (the rod tilts there), so the plates stay parallel only through the tie pins' press fit. The force to push a 12.2 press pin through the +Y arm into the −Y arm, and the old-part combinations (X1 crank with the axle: still folds at B but cannot fall out), are not tested.
- Being built by the user (GRIP-0200 X2 found the crank side play, fixed in Crank X2); nothing is measured yet: every fit (press Ø3.2 for Ø3.1 pins, turning Ø3.4, ball ends, journal Ø8 in Ø8.2, cap press) is the CLAUDE.md default and **NEEDS PRINT TEST**.
- Strength and stiffness: no FEA. The flexion stop is two Ø3.1 printed pins in shear against 0.7 mm lips; the curl rod is 2.0 × 2.4 near its horn eye (Euler load of the whole rod about 80 N; by hand there is no limit: a 20 N push on the top lever pad, 24 mm out, puts ~74 N in the rod through the R 6.5 horn, so close the finger gently and let its own stops take the end of the stroke).
- The model is rigid: play, bending of the rods and the fork, and friction in the ball ends are not in the angles above. Lost motion is an estimate from the drawn clearances.
- Sway beyond the design envelope (±20 straight, falling to ±8° at MCP 90) is **not stopped** (user decision 2026-12-11: no sway stop); there the rods brush other parts at 0.02 … 0.06 mm (phase-1 scan) and the CAD first contacts are in the checks table at three poses. The collision scan covers only the envelope.
- The collision scan moves each hand shaft to both ends of its axial play (covering array, 4 of the 8 combinations, every pair of shafts at all four end combinations); the rods' own float on their pins (ball-end play 0.15 … 0.2, spin about their axis) and the fork's journal play are not scanned. Meshes are 0.01 mm chords: overlaps below 0.02 mm are inside the mesh tolerance and read as contact.
- The lug pins can be pressed in with a flat toward the stop lip: the flexion stop then comes about 2° later.
- Bambu Studio sliced the plate without warnings; overhang quality (rod eyes standing on a 2.4 mm foot, the fork's round cheek noses on the bed, the horn pins' heads) was not judged beyond that and the island scan (`tools/islands.py`: none).
- The brake is a calculation (beam formula, µ 0.3): real grip, wear of the shoe and creep of the leaf are unknown. In the CAD the shoe overlaps the shaft by the drawn squeeze (checked by volume: 16.1 … 16.4 mm³ per shoe); a rigid model cannot bend the leaf.
- Pushing a shaft past its shoe at assembly (0.4 mm of leaf travel over the 1 mm lead-in cone) and the lever's press fit on the square are not simulated.
- Lever reach and feel with one hand are a judgement from the CAD, not tested.
