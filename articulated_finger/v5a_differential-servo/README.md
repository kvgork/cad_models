# v5a: differential knuckle, three SCS0009 (GRIP-9027)

Concept C3 "brick" (`../concepts/v5_3dof`) turned into a print kit (user 2026-12-06: "turn the concept in v5a"). One finger with three independent motions: **rotate** at the knuckle (MCP flexion), **sway** side to side, **close** (PIP with DIP following). Three Feetech SCS0009 stand on edge in one frame behind the palm line; nothing electrical rides on a moving part. The finger, knuckle, rods and pins are the same part numbers as the manual version [v5b](../v5b_differential-manual/README.md).

X1, CAD-checked, **NEEDS PRINT TEST**. Generator `tools/gen_v5.py`, check `tools/verify_v5.py a`, pictures `tools/build_guide_v5.py a`.

![done](docs/build/step12_done.png)

## What changed from concept C3, and why

| C3 | v5a |
|---|---|
| Curl crank arm (Q to E) 6 mm: 1.6 … 1.9 N at the tip. | **9 mm**: 2.8 … 2.9 N (stall). The curl horn turns 71° for PIP 90 (C3: 54°). The longer arm moves E ±7 mm across the horn plane, so the curl rod tilts 15° on its horn pin: 0.8 gaps beside its eye, an 18° flare, and the bar is as thin as the eye for 7 mm above it. |
| 0.044 mm left between a knuckle rod eye and its lug pin. | It was the hourglass waist: a Ø3.1 pin tilted 21.5° fills 3.33 of a Ø3.4 waist. **Waist Ø3.5** on the lug and E pins: 0.08 left. The lug pin heads also stand 1.9 from the eye (C3: 1.4). |
| No physical stops (joint limits only). | **MCP**: heels on the cheeks (−2°), lug pin shanks on lobe lips (90°). **Sway**: fork underside on two 20° pads. **PIP / DIP**: v3's spurs and creases. All found by `joint.find_limits` and set as the joint limits. |
| DIP 0.9 × PIP (v3's link). | Unchanged: a ratio of 0.67 … 0.8 needs the D1 pivot about 5.7 mm from the DIP axis, which leaves 0.7 mm of tongue wall. v3's link GRIP-0165 and its pivots are kept. |
| Fork: two 2 mm strips to the bridge. | Cheeks 2 mm at the knuckle, then **ribs out to y ±11 and in to ±4.5** behind the finger; one flat face (cheeks, ribs, bridge, journal flat) is the bed face. |
| Frame: massing block. | Spine with three pockets, sway tower, stop pads and the tester dovetail in one part that **prints on its back**: pockets, bores and the dovetail are vertical prisms. A window in the 1.1 mm side wall of each pocket lets the servo lead out. |
| Knuckle rods: horn eye 2.7 behind the lug eye. | Horn pins at x −7.0 (C3: −4.3) so both eyes and the bars share one face: the rod **prints flat** on it. Upper horn radius 10.5 (C3: 9.8) to keep the transmission angle (worst cos 0.51). |
| Horns: plain bore. | M2 screw seat (1.2 web over the spline top), lead-in on the pin hole. |

## Spec

| Item | Value |
|---|---|
| Finger | v3's phalanges and inner DIP link: proximal 45, middle 25, distal 22 (92 mm), 16 × 18 section; MCP axis 79 mm above the frame bottom (91 above the dovetail bottom). |
| Rotate (MCP flexion) | **−2 … 90°**. Stops: the proximal's two heels land flat on the fork cheeks at −2.0°; the two lug pins' shanks land on the lips of the fork lobes at 90.0° (CAD first contact −1.9 … 90.0). |
| Sway (side to side) | **±20°** about X through the MCP centre. Stops: the fork's underside on two 20° pads of the frame. Free of other contacts: ±20° up to MCP 20°, then less (model envelope ±15.7° at 45°, ±8° at 90°; CAD first contact −20.2 … +19.6 at MCP 45 / PIP 38, ±13.9 at MCP 89.5, −8.9 … +13.9 at MCP 89.5 / PIP 90). At MCP 90 a sway is a twist about the finger's axis. |
| Close (PIP, DIP follows) | **PIP −2 … 92.8°**, DIP −0.6 … 83.4° (v3's spur and crease between middle and proximal; DIP by v3's inner link, 80.8° at PIP 90). Bell crank −1.72 … 59.47° (58.3° for PIP 90). |
| Differential knuckle | Two rods with ball ends (hourglass bores on straight pins) from horns 0 and 1 to the proximal's lugs (R 7.5 from the flexion axis at 135°, ±8.5 from the centre plane): the two rods moving the same way = flexion, opposite = sway (so the two horns turn opposite ways for flexion and the same way for sway: Input angles row). Rod lengths 55.16 / 38.73. |
| Curl path | Rod (26.50) from horn 2 to pin E of a bell crank on the proximal (pivot Q, E arm **9.0**, C3: 6); E sits on the knuckle centre when the finger is straight, so flexion and sway leave a straight finger straight. Dorsal link 44.44 from the crank's B pin to the middle's ears. |
| Input angles | Flexion 0 → 90°: inputs 0 / 1 turn -60.8 / +60.9°. Sway +20° (tip toward +Y): +18.6 / +19.1°. PIP 0 → 90°: input 2 turns +70.6°. Joint limits -80.6 … 21.8 / -22.1 … 80.7 / -4.4 … 87.6°. |
| Coupling | Curl is only decoupled while the finger is straight. With the curl input held, flexing 0 → 90° takes PIP 45 → 36.8°, and from PIP 90 it would push PIP past its stop: at MCP 90 / PIP 90 the curl input is at 59.6° instead of 70.6°. The inverse model corrects this. |
| Play (drawn fits) | Ball ends 0.15 per side on the horn pins, 0.2 on the lug and E pins (waist Ø3.5: a pin tilted 21.5° still has 0.08). Lost motion from the model at 0.15: flexion 4.6°, sway 4.0°, PIP 9.6°; a little more with the Ø3.5 waists. |
| Servos | 3 × Feetech SCS0009 (`base/feetech_scs0009`, LIB-0010) on edge, output axis along X, spline tops at x 1.5; pockets 0.25 around the case, tabs on the frame front with Ø1.6 pilots. Outputs at y +6.2 / −6.2 / +6.2, 55 / 38.5 / 22 below the MCP; horn radii 10.5 / 10.5 / 6.5. |
| Tip force (stall 2.3 kg·cm, model) | Flexion 3.3 / 3.5 / 2.6 N at MCP 0 / 45 / 90 (both knuckle servos). Sway 4.7 / 5.6 N at MCP 0 / 45. Curl 2.8 / 2.9 / 2.9 N at PIP 10 / 45 / 80. Rod force at stall 21.5 N (knuckle), 34.8 N (curl). |
| Frame | 27 wide (lane pitch 28), x 13.2 … 35.8, 70.5 high + sway tower; tester dovetail (GRIP-0002 numbers) under it. |
| Envelope | x −9 … 39, y ±13.5 (dovetail ±17), z −30.5 (dovetail bottom) … 152.5 (fingertip). |

## Checks (`python3 articulated_finger/tools/verify_v5.py a`, 19/19 PASS)

| Check | Result |
|---|---|
| no feature errors / warnings (vendor STEP tolerance note ignored) | PASS: none; 17 sweep steps cut nothing (v3 slots, by design) |
| dovetail numbers == GRIP-0002 | PASS: {'dt_len': 40.0, 'dt_bot': 34.0, 'dt_top': 28.0, 'dt_h': 6.0, 'head_h': 4.0} |
| joints solve: no conflicts, nothing floating; 3 SCS0009 STEPs placed | PASS: {'ball': 6, 'perpendicular': 3, 'revolute': 12, 'rigid': 19, 'printed bodies': 33} |
| SWAY driven -20.0 .. 20.0 (4 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.000 None; end: SWAY 20.0 MCP 0.0 PIP 0.0 DIP 0.0 |
| MCP driven 15.0 .. 90.0 (6 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.000 None; end: SWAY 0.0 MCP 90.0 PIP 0.0 DIP 0.0 |
| CRANK driven 9.7 .. 58.3 (6 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.001 (38.9, 'DIP', 44.73, 44.73); end: SWAY 0.0 MCP 0.0 PIP 90.0 DIP 80.8 |
| horn angles at 32 driven poses == inverse model (<= 0.5 deg) | PASS: max err 0.002 ((-15.7, 45.0, 90.0), 'HORN2', 82.89, 82.89) |
| each horn driven alone (12 steps of 6 deg, the other two locked): the finger moved, sway / MCP / crank == forward model (<= 0.5 deg) | PASS: max err 0.000 ((-31.4, 31.9, 49.3), 'CRANK', 33.56, 33.56); largest move 4.6 |
| MCP range to first contact == (-2.0, 90.0) (<= 0.3 deg), stopped by proximal heels on fork / lug pins on fork lips | PASS: -1.921 .. 90.015; stops ('fork-sway-knuckle', 'phalanx-proximal-diff') / ('fork-sway-knuckle', 'pin-2f-lug-head'); curled (PIP 90): (-1.906, 90.0, ('fork-sway-knuckle', 'phalanx-proximal-diff'), ('fork-sway-knuckle', 'pin-2f-lug-head')) |
| SWAY stop == (-20.0, 20.0): nothing else touches first (find_limits: fork on frame, within its 0.11 mm mesh tolerance = +1.5 deg), and the fork is free of the frame 0.25 deg inside both stops and overlaps its pad 0.25 deg past them (exact) | PASS: find_limits -21.19 .. 21.20; stops ('fork-sway-knuckle', 'frame-brick-servo') / ('fork-sway-knuckle', 'frame-brick-servo'); (side, offset, angle, overlap mm3, unchecked): [(-1, -0.25, -19.75, 0, 0), (-1, 0.25, -20.25, 0.68, 0), (1, -0.25, 19.75, 0, 0), (1, 0.25, 20.25, 0.68, 0)] |
| CRANK range to first contact == CRANK_STOP (-1.72, 59.47) (<= 0.3 deg) by the finger's own stops, also at MCP 89.5 | PASS: -1.716 .. 59.468 = PIP -2.0 .. 92.8; stops ('phalanx-middle-ears', 'phalanx-proximal-diff') / ('phalanx-middle-ears', 'phalanx-proximal-diff'); at MCP 89.5: -1.716 .. 59.468 ('phalanx-middle-ears', 'phalanx-proximal-diff') / ('phalanx-middle-ears', 'phalanx-proximal-diff') |
| sway free when flexed (first contact) >= the sway envelope of the model (MCP 45 / PIP 45, MCP 90, MCP 90 / PIP 90) | PASS: MCP 45.0 PIP 38: -20.176 .. 21.187 (envelope +-15.7) ('phalanx-proximal-diff', 'rod-curl') / ('fork-sway-knuckle', 'frame-brick-servo'); MCP 89.5 PIP 0: -13.964 .. 13.875 (envelope +-8.1) ('fork-sway-knuckle', 'rod-knuckle-short') / ('fork-sway-knuckle', 'rod-knuckle-long'); MCP 89.5 PIP 90: -8.914 .. 13.875 (envelope +-8.1) ('c … |
| a drive 10 deg past each limit stops at the limit | PASS: [('SWAY', -30.0, -20.0), ('SWAY', 30.0, 20.0), ('MCP', -12.0, -2.0), ('MCP', 100.0, 90.0), ('CRANK', -11.72, -1.72), ('CRANK', 69.47, 59.47)] |
| 16 poses (0.5 deg inside the MCP stops, 1.0 inside the sway stops; sway +-19.0 up to MCP 20, +-15.7 at 45, +-8.1 at 89.5) reached by the inverse model: sway / MCP / PIP / DIP == wanted (<= 0.5 deg) | PASS: max err 0.001 ((0.0, 45.0, 45.0), 'DIP', 36.59, 36.59) |
| printed parts at those 16 poses (1.0 deg inside the sway stop): no overlap (clearance + exact interference), 0 unchecked, closest >= 0.04 (pin mouths by interference) | PASS: closest (0.05, 'pin-2f-knuckle-stub_PIPn', 'phalanx-middle-ears_M', (15.7, 45.0, 90.0)); fails [] |
| 3 servos vs printed parts at those 16 poses: no overlap (exact interference), none unchecked | PASS: none |
| 3 servos vs printed parts (straight): no overlap, none unchecked, seats / splines read their drawn gaps (>= 0.04) | PASS: closest [(0.05, 'OUTPUT (2)', 'horn-knuckle-high_S'), (0.05, 'OUTPUT (3)', 'horn-curl_S'), (0.05, 'OUTPUT6_37', 'horn-knuckle-low_S'), (0.05, 'TOPCAS (2)', 'frame-brick-servo_G'), (0.05, 'TOPCAS (3)', 'frame-brick-servo_G')]; overlaps [] unchecked [] |
| every printed pin can be pushed in from outside along its axis (`tools/insertion.py`; added 2026-12-07 after the user found the step 2 Q pins blocked on GRIP-0200 X1): swept path free in the parts already there at its build step, M1 with the middle at PIP 40 | PASS: 24 pin pieces (shanks + heads) free; GRIP-0200 X1 fails exactly the two Q pins (wall 2.5 mm deep in the path) |
| 24 exported STLs: volume == body volume (<= 0.5 %) | PASS: 24 files, worst 0.034 % GRIP-0225 |

`joint.find_limits` reads a pair that already touches at the start with its 0.11 mm mesh tolerance, so the sway pads are proved by exact interference just inside and just past ±20° instead. Clearance poses sit 0.5° inside the MCP stops and 1.0° inside the sway stops, where the stop faces are still apart.

## Parts

| Part | Name | Size x × y × z (mm, model frame) | How to tell it apart |
|---|---|---|---|
| GRIP-0165 | link-dip-inner | 10.7 × 2.4 × 30.3 | P1 to D1 link, as v3 |
| GRIP-0169 | pin-2f-knuckle-stub | 2.6 × 5.9 × 3.1 | stub pin, PIP / DIP (4) |
| GRIP-0170 | pin-2f-tongue-pivot | 2.6 × 11.2 × 3.1 | M1 and D1 pins (2) |
| GRIP-0171 | pin-2f-cheek-pivot | 2.6 × 17.8 × 3.1 | P1 pin (1, the longest) |
| GRIP-0200 | phalanx-proximal-diff | 16.0 × 18.0 × 56.4 | **X3**: MCP snap counterbores Ø3.9 × 1.2 (arm inner faces) + Ø5 × 0.15 thrust rings (arm outer faces), MCP X2. **X2**: round Q-pin access hole through each outer wall (X1 had none, see build step 2); MCP holes to lug holes R 7.5 at 135°, lugs ±8.5 from the centre plane; Q holes at (−3.37, +8.34) from the MCP |
| GRIP-0201 | phalanx-middle-ears | 18.8 × 18.0 × 43.4 | two ears on the back with the M1 hole |
| GRIP-0202 | phalanx-distal-curl90 | 16.0 × 18.0 × 32.4 | as v3 GRIP-0163, slots for PIP 0 … 90 |
| GRIP-0203 | fork-sway-knuckle | 43.7 × 22.0 × 11.2 | cheek holes ±6.5 … 8.5, Ø8 journal with two flats, two lobes with a thin lip under the cheeks |
| GRIP-0204 | cap-journal-d8 | 3.0 × 12.0 × 12.0 | ring Ø12, hole Ø8.1 |
| GRIP-0205 | crank-plate-curl-up1 | 14.2 × 4.1 × 18.8 | **X2**: two collars toward −Y, the small one on E and a Ø5 one on B that reaches over the dorsal link (X1: E collar only, see Crank X2 below); holes Q (turning), E and B (press) |
| GRIP-0206 | crank-plate-curl-up2 | 14.2 × 1.7 × 18.8 | as GRIP-0205 X1 mirrored: E collar only |
| GRIP-0207 | link-dorsal-curl | 9.3 × 2.4 × 51.2 | pin to pin 44.44 |
| GRIP-0208 | rod-knuckle-long | 5.8 × 9.1 × 60.3 | pin to pin 55.16 (the long rod) |
| GRIP-0209 | rod-knuckle-short | 5.8 × 9.2 × 43.8 | pin to pin 38.73 |
| GRIP-0210 | rod-curl | 6.0 × 5.3 × 32.1 | pin to pin 26.50, eyes bored at 90° to each other |
| GRIP-0212 | pin-2f-crank-tie | 2.6 × 7.9 × 3.1 | plain pin 7.9 long (2) |
| GRIP-0213 | pin-2f-lug-head | 2.6 × 7.2 × 5.0 | headed pin along Y, 6.7 under the head (2) |
| GRIP-0226 | pin-snap-mcp | 5.0 × 4.9 × 5.0 | MCP snap pin (2): head Ø5 × 0.8 outside the fork cheek, barb snaps into the arm's counterbore; replaces GRIP-0214 (MCP X2) |
| GRIP-0215 | pin-2f-horn-head | 6.4 × 5.0 × 2.6 | headed pin, 5.9 under the head (3) |
| GRIP-0225 | pin-2f-crank-axle | 2.6 × 12.2 × 3.1 | plain pin 12.2 long (1): the Q axle, through both arms and both crank plates |
| GRIP-0216 | frame-brick-servo | 40.0 × 34.0 × 97.5 | three pockets 12.5 × 23.7, Ø1.6 tab pilots, sway bore Ø8.2 |
| GRIP-0217 | horn-knuckle-low | 9.2 × 15.8 × 12.3 | spline bore to pin 10.5; long hub |
| GRIP-0218 | horn-knuckle-high | 9.2 × 15.7 × 12.3 | spline bore to pin 10.5; long hub (same as GRIP-0217 mirrored in use: see the picture) |
| GRIP-0219 | horn-curl | 3.7 × 11.5 × 11.3 | spline bore to pin 6.5; flat |

The two crank plates are mirror parts with their own numbers (UP1 on the +Y side, UP2 on −Y); they cannot be fitted the wrong way round, because the collars must face the curl rod and the dorsal link.

**Crank X2 (2026-12-08).** Building v5b, the curl crank had so much side play in the proximal that it kept falling out (inside measured 8 mm, crank 6 mm). In X1 the crank could fold together on its tie pins. The curl rod's eye on E is only 2.4 thick between collars 4.6 apart, and those collars cannot reach further because the rod tilts 21° on E. The dorsal link sits on the −Y side only, which left UP1 3 mm of free travel at B. **GRIP-0205 X2** has a Ø5 collar on B that fills that space to 0.15 mm off the link, so the crank keeps its 8.0 mm width (the plates' outer faces are unchanged; a wider crank would not fit the printed 8 mm space). **GRIP-0225** is one 12.2 mm Q axle through both arms and both plates. It replaces the two 3.25 mm GRIP-0211 pins, which reached only 1.15 mm into the plates and could walk out through the X2 wall holes. Fit with the old parts is kept: GRIP-0206 and the tie pins are unchanged (GRIP-0200 has since gone to X3 in MCP X2; old GRIP-0214 stubs would grip only 0.75 mm in an X3 arm, use GRIP-0226); an X1 crank works with the new axle, an X2 crank with the old pins. **NEEDS PRINT TEST.** Joint coordinates at the straight pose (x, z from the MCP centre): lugs (−5.30, +5.30) at y ±8.5; Q (−3.37, +8.34); E (0, 0); B (5.10, -4.71); M1 (7.62, 39.67).

**MCP X2 (2026-12-09).** Building v5b, the user found the proximal–fork joint too weak: the MCP stub pins walked out and the joint wobbled. **GRIP-0200 X3** gets a Ø3.9 × 1.2 counterbore on each arm's inner face and a Ø5 × 0.15 thrust ring on each arm's outer face (axial play to the fork cheek 0.3 → 0.15 per side). A snap pin **GRIP-0226** (head Ø5 × 0.8 outside the cheek, a small barb with 0.25 catch per side in the counterbore, slot 0.8 running 2.6 mm behind the barb so it flexes about 5 % going in) replaces each GRIP-0214. Print one or two spare pins. One pin through the whole knuckle is impossible: the curl rod's pin E sits on the MCP axis when the finger is straight, and the crank plates pass 0.4 inside the arms. The fork GRIP-0203 is unchanged. **NEEDS PRINT TEST** (barb snap-in force and hold).

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**33 prints from 24 STL files.** Quantities counted from the assembly `cad/GRIP-9027_assy-finger-differential-servo.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0165_link-dip-inner_X1.stl` | LINK, INNER, P1 TO D1 (DIP FOLLOWS PIP), 2.4 THICK, ARTICULATED FINGER V3 | PETG, FDM |
| 4 | `GRIP-0169_pin-2f-knuckle-stub_X1.stl` | PIN, PRINTED, D3.1 X 5.95, 2 FLATS, PRESS IN TONGUE, TURNS IN CHEEK | PETG, FDM |
| 2 | `GRIP-0170_pin-2f-tongue-pivot_X1.stl` | PIN, PRINTED, D3.1 X 11.2, 2 FLATS, PRESS IN TWIN TONGUES (M1, D1, L) | PETG, FDM |
| 1 | `GRIP-0171_pin-2f-cheek-pivot_X1.stl` | PIN, PRINTED, D3.1 X 17.8, 2 FLATS, PRESS IN -Y CHEEK (B0, P1) | PETG, FDM |
| 1 | `GRIP-0200_phalanx-proximal-diff_X3.stl` | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT (LUGS, CRANK ROOM, STOP HEELS), ARTICULATED FINGER V5, MCP SNAP COUNTERBORES + THRUST RINGS (X3) | PETG, FDM |
| 1 | `GRIP-0201_phalanx-middle-ears_X1.stl` | PHALANX, MIDDLE 25, TWIN TONGUES + DORSAL EARS (M1), PIP 0-90, ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0202_phalanx-distal-curl90_X1.stl` | PHALANX, DISTAL 22, AS GRIP-0163 WITH LINK SLOTS FOR PIP 0-90, ARTICULATED FINGER V5 | PETG, FDM |
| 1 | `GRIP-0203_fork-sway-knuckle_X1.stl` | FORK, SWAY, MCP CHEEKS + RIBS, D8 JOURNAL WITH 2 FLATS, FLEX STOP LOBES, ARTICULATED FINGER V5 | PETG, FDM |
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
| 1 | `GRIP-0216_frame-brick-servo_X1.stl` | FRAME, 3 X SCS0009 POCKETS (BRICK) WITH CABLE WINDOWS, SWAY TOWER + STOP PADS, TESTER DOVETAIL, ARTICULATED FINGER V5A | PETG, FDM |
| 1 | `GRIP-0217_horn-knuckle-low_X1.stl` | HORN, SCS0009 SPLINE, R 10.5, LOWER KNUCKLE SERVO, M2 SCREW SEAT | PETG, FDM |
| 1 | `GRIP-0218_horn-knuckle-high_X1.stl` | HORN, SCS0009 SPLINE, R 10.5, UPPER KNUCKLE SERVO, M2 SCREW SEAT | PETG, FDM |
| 1 | `GRIP-0219_horn-curl_X1.stl` | HORN, SCS0009 SPLINE, R 6.5, CURL SERVO, M2 SCREW SEAT | PETG, FDM |
| 1 | `GRIP-0225_pin-2f-crank-axle_X1.stl` | PIN, PRINTED, D3.1 X 12.2, 2 FLATS, THROUGH BOTH PROXIMAL ARMS AND CRANK PLATES (Q), REPLACES 2 X GRIP-0211 | PETG, FDM |
| 2 | `GRIP-0226_pin-snap-mcp_X1.stl` | PIN, SNAP, PRINTED, D3.1, HEAD D5 X 0.8, BARB IN PROXIMAL ARM COUNTERBORE, TURNS IN FORK CHEEK (MCP), REPLACES GRIP-0214 | PETG, FDM |
<!-- printlist:end -->

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
Joints and pivots use printed D3.1 pins (pressed into D3.2 holes, turning in D3.4 holes; glue a press fit that is loose). Screws only at the three SCS0009 servos: the horn screw on each spline and the tab screws into the frame (D1.6 pilots).

**Shopping list**

| Qty | Item |
|---|---|
| 3 | M2×4 pan head machine screw (supplied with the SCS0009; NEEDS CHECK: head must be <= D3.9 to enter the knuckle horns' D4.1 bore) |
| 6 | M2×6 self-tapping screw (supplied with the SCS0009; NEEDS CHECK) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 3 | M2×4 pan head machine screw (supplied with the SCS0009; NEEDS CHECK: head must be <= D3.9 to enter the knuckle horns' D4.1 bore) | each horn (GRIP-0217 / 0218 / 0219) onto its SCS0009 spline, from the front (-X); 1.2 mm web under the head |
| 6 | M2×6 self-tapping screw (supplied with the SCS0009; NEEDS CHECK) | SCS0009 tabs onto the frame front (GRIP-0216), 2 per servo, D1.6 pilot holes 7 deep |
<!-- fasteners:end -->

## Print plate

`exports/plates/GRIP-9027_assy-finger-differential-servo_plate1-petg_X1.3mf` holds all 33 parts on one PETG plate (X2D, Textured PEI). Bambu Studio estimates **~40 g, ~106 min**, and its slice gave no warnings. Orientation (`print_orient.json`):
- frame on its back (pockets and bores vertical); fork on its top face (stop lobes up);
- proximal and middle on their palm, distal on its back (as v3, the middle turned over because of its ears);
- links, curl rod and crank plates flat; knuckle rods on their front face;
- knuckle horns on their front face (hub up), curl horn on its back face;
- pins lying on a flat.

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9027_assy-finger-differential-servo_sort-sheet_A4.pdf](docs/GRIP-9027_assy-finger-differential-servo_sort-sheet_A4.pdf). Press fits: push straight with a flat tool or a small vice; a loose one gets a drop of CA glue on the press end.

[![Sorting sheet](docs/GRIP-9027_assy-finger-differential-servo_sort-sheet_A4_p1.png)](docs/GRIP-9027_assy-finger-differential-servo_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 % and lay each part on its outline before you start).*

**Directions** (every picture shows them in its bottom-left corner, seen from the same side as the picture: red +X, green +Y, blue +Z):
- **+Z** is up, toward the fingertip; the frame stands dovetail down.
- **−X** is the palm side: the front of the frame, where the horns and the three rods are. **+X** is the back of the finger.
- **+Y / −Y** are the two sides. The lowest and the top servo sit on the +Y side, the middle one on −Y.

Each picture colours the parts that step adds and names them on the right (part number, name, which one). Arrows show which way a part is pushed. Grey parts are already in place. Steps 1 to 4b build the finger in the hand, steps 5 to 8 the frame, steps 9 to 11 join them; no loose stack waits for a pin.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this to the loose parts before step 1, so the steps never stop for a drill, a knife or a screw that will not start. Press fits: push straight with a flat tool or a small vice. **NEEDS PRINT TEST** (every fit).
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Needle files: bed-edge lips on fit faces; Small vice or a flat tool: press fits (push straight); Drill bits of the drawn hole size, turned by hand in a pin vise (never a power drill): cleaning a tight printed hole; Small Phillips screwdriver (PH0/PH1): SCS0009 tab and horn screws; CA glue (thin or gel) (not in the base/README.md stock list): only a loose Q axle; Feetech bus adapter (URT-1 or FE-URT) + 5 V supply + a PC with FD.exe / a scservo script (not in the base/README.md stock list (the gripper tester's board GRIP-0069 carries an FE-URT-2/1)): setting the three servo IDs and centring them (step 0), and holding them at 512 while the horns go on (step 7); Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0200 phalanx-proximal-diff ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** Q axle GRIP-0225 into the proximal's +Y arm Q hole, by hand, about 1 mm, then pull it out. Tool: fingers. Check: it starts with firm thumb pressure. If it slides through by itself the arm hole is loose: step 2 then puts a drop of CA glue at the +Y arm.
#### GRIP-0200 phalanx-proximal-diff X1 (only if you build with an old X1 print; X2 has the hole)
- [ ] **Cut:** a notch about 3.5 mm wide and 1 mm high into the outer wall's lower edge above each Q hole (the X1 wall covers the top 0.9 mm of the Q axle's path). Do not drill through: the hole in the arm behind the wall is the press fit. Tool: knife or needle file. Check: the Q axle GRIP-0225 slides past the wall to the arm hole.
#### GRIP-0203 fork-sway-knuckle ×1
- [ ] **Clean up:** brim off; deburr the bed-side ends of the cheek holes and the journal. Do not file the journal: X3 has banded bed-side clearance for the elephant foot. Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** the journal in the frame's Ø8.2 sway bore, from the front, then out again. Tool: fingers. Check: it turns freely by hand and slides in past the bore's bed-side edge.
#### GRIP-0204 cap-journal-d8 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the cap's bore is round; it is pressed on in step 8.
#### GRIP-0216 frame-brick-servo ×1
- [ ] **Clean up:** brim off; deburr the servo pockets' front edges and the Ø8.2 sway bore. Tool: flush cutter, deburring knife. Check: an SCS0009 slides into each pocket from the front by hand; no lip in the sway bore.
- [ ] **Tap:** the six Ø1.6 tab pilots on the frame front (2 per servo): drive an M2×6 self-tapping screw (SCS0009 kit) fully into each pilot once and back it out, so the thread is formed before the servos are in the way. Tool: the kit's M2×6 self-tapping screws, small Phillips screwdriver. Check: each screw turns in with moderate, even torque and no pilot boss shows a crack.
#### GRIP-0217 horn-knuckle-low ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** the M2×4 horn screw head into the horn's Ø4.1 bore (fasteners.json NEEDS CHECK: head ≤ Ø3.9). Tool: fingers. Check: the head drops into the bore to the spline seat.
#### GRIP-0218 horn-knuckle-high ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** the M2×4 horn screw head into the horn's Ø4.1 bore. Tool: fingers. Check: the head drops into the bore to the spline seat.
#### GRIP-0219 horn-curl ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
#### GRIP-0226 pin-snap-mcp ×2
- [ ] **Check:** snap pin printed lying on a flat: barb prongs whole, slot open, flats clean. Tool: deburring knife. Check: both prongs spring back when squeezed; no crack at the slot end.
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
#### Servos: three Feetech SCS0009 (LIB-0010)
- [ ] **Check:** give the three servos IDs 1 (lowest pocket, horn GRIP-0217), 2 (middle, GRIP-0218), 3 (top, curl, GRIP-0219) one at a time on the bus, drive each to its centre (position 512) and mark the ID on each case. Do this row last in step 0; an unpowered output turns by hand, so step 7 commands 512 again with torque on before the horns go on. Tool: Feetech bus adapter + 5 V supply + PC (see tools). Check: each servo answers on its own ID and moves to 512.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9027_assy-finger-differential-servo_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**1. Bench: the curl crank.** Lay crank plate UP2 (GRIP-0206) down with its collar up. Put the curl rod (GRIP-0210) on the collar by its big eye (the one bored across the bar) and the dorsal link (GRIP-0207) beside it, lay crank plate UP1 (GRIP-0205) on top, collars down: its big B collar sits on the dorsal link's eye and holds the crank at its full 8 mm width. Press the two crank tie pins (GRIP-0212) through from +Y: one through the E holes and the rod eye, one through the B holes and the link. Rod and link must swing freely. The plates cannot be swapped: the collars only fit facing each other.

![step1_crank-bench](docs/build/step1_crank-bench.png)

**2. Bench: crank into the proximal.** Slide the crank between the two root arms of the proximal (GRIP-0200) from the back (+X side), curl rod hanging down between the arms, dorsal link up inside the phalanx. Line up the plates' Q holes with the arms' Q holes and push the Q axle (GRIP-0225, the plain 12.2 mm pin) in from +Y through the round hole in the outer wall (GRIP-0200 X2): through the +Y arm, both crank plates and into the −Y arm, until its end is flush with the +Y arm's face (push it the last mm with a Ø3 rod or a 2.5 mm Allen key through the wall hole). It is a press fit in both arms; the plates turn on it. If step 0 found the axle loose in the arm hole, put a drop of CA glue at the +Y arm (prepared in step 0: the test fit). An old **GRIP-0200 X1** print has no hole in the outer wall; its notches are cut in step 0 (prepared in step 0).

![step2_proximal-bench](docs/build/step2_proximal-bench.png)

**3. Bench: middle.** Set the middle (GRIP-0201, ears to the back, +X) into the proximal's fork from above (−Z) and press a knuckle stub pin (GRIP-0169) in from each side. Then curl the middle about 40° (PIP 30 … 50°: straight, the proximal's walls beside the ears close the way in from both sides) and press the M1 pin (GRIP-0170) through the two ears and the dorsal link's top eye, from +Y.

![step3_middle-bench](docs/build/step3_middle-bench.png)

**4a. Bench: DIP link on the distal.** Put the DIP link (GRIP-0165) between the distal's (GRIP-0202) tongues and press the D1 pin (GRIP-0170) through, from +Y.

![step4a_distal-bench](docs/build/step4a_distal-bench.png)

**4b. Bench: distal.** Set the distal into the middle's fork from above (−Z), the DIP link running down inside the middle into the proximal. Press a knuckle stub pin (GRIP-0169) in from each side. Then press the P1 pin (GRIP-0171, the longest pin) from +Y through the proximal's cheeks and the DIP link's lower eye. The finger is now complete; closing the crank by hand curls PIP and DIP.

![step4b_distal](docs/build/step4b_distal.png)

**5. Frame.** Slide the frame (GRIP-0216) onto the tester's dovetail (it slides along X), or stand it on the bench.

![step5_frame](docs/build/step5_frame.png)

**6. Servos.** Push the three SCS0009 into the pockets from the front (toward +X), output shaft at the top of each pocket as shown, lead out through the side window. Two tab screws each into the Ø1.6 pilots, whose threads were formed in step 0 (prepared in step 0; see the fastener list).

![step6_servos](docs/build/step6_servos.png)

**7. Horns.** Connect the bus and the 5 V supply and command each servo to its centre (position 512) with torque on (an unpowered output turns by hand, so a centring done earlier may be lost). Push the horns onto the splines with the arms in the finger's straight pose: GRIP-0217 (low knuckle horn, long hub) on the lowest servo, arm toward −Y and about 31° up; GRIP-0218 (high knuckle horn, long hub) on the **middle** servo, arm toward +Y and about 32° up; GRIP-0219 (curl horn, flat) on the top servo, arm toward −Y and about 43° down (gen_v5 `M_A`: horn mid-stroke direction minus the straight-pose offset). The bore is plain, with no teeth: set each arm by eye, hold it there and drive one M2 × 4 screw into each spline from the front; the screw's clamp alone holds the horn (**NEEDS PRINT TEST**: slip under load). Then torque off.

![step7_horns](docs/build/step7_horns.png)

**8. Fork.** Push the fork's (GRIP-0203) journal into the sway bore at the top of the frame from the front (toward +X), stop lobes down. Press the cap (GRIP-0204) onto the journal's end from behind (toward −X) until it is 0.2 from the tower: the fork must still turn freely between the two stop pads.

![step8_fork](docs/build/step8_fork.png)

**9. Finger into the fork.** Lower the finger (from 4b) between the fork cheeks, curl rod hanging down in front of the frame, and push an MCP snap pin (GRIP-0226) in from each side, barb first, through the cheek into the proximal's arm until it clicks and the head sits on the cheek (the barb catches in the counterbore on the arm's inner face; the pin turns in the cheek). Taking it apart is not designed: the barb sits 0.4 mm from the crank plate, so the pin has to be destroyed (bored out) and replaced by a spare.

![step9_finger](docs/build/step9_finger.png)

**10. Knuckle rods on the lugs.** Hold the long rod (GRIP-0208) with its small cross-bored eye against the proximal's −Y lug and press a headed lug pin (GRIP-0213) through the eye into the lug from −Y (toward +Y). Same with the short rod (GRIP-0209) on the +Y lug, pin from +Y. Press the lug pins in with their flats facing front and back, as drawn (the round side of the shank is the flexion stop). The rods hang down and cross toward the middle.

![step10_lug-rods](docs/build/step10_lug-rods.png)

**11. Rods onto the horns.** Lay each rod's lower eye on its horn arm and press a headed K pin (GRIP-0215) through the eye into the arm from the front (toward +X): curl rod on the top one **first** (once the short rod is pinned to its horn it hangs in front of that pin), then the long rod on the lowest horn and the short rod on the middle one.

![step11_horn-pins](docs/build/step11_horn-pins.png)

**12. Done.** Horns 0 and 1 (low and middle servo) turned the same way = sway, opposite ways = flexion; horn 2 (top) = curl (Input angles row of the spec). Sweep each servo slowly through its range before powering the three together; use the inverse model (`gen_v5.M.inverse` / `M.horns`) for the horn angles.

Warning: stay inside the joint limits of the spec (inputs −80.6 … 21.8 / −22.1 … 80.7 / −4.4 … 87.6°); move each servo by ±20 steps first to see which way it turns.

![step12_done](docs/build/step12_done.png)


## Not checked

- **MCP X2 (GRIP-0200 X3 + GRIP-0226):** the insertion check sweeps only the pin's shank and head, so the barb squeezing through the Ø3.4 cheek hole and the Ø3.2 arm bore is not modelled. Snap-in force, hold and whether the barb survives (insertion strain about 5 %, estimate) are **NEEDS PRINT TEST**. The 0.15 thrust ring is thinner than one line and its 0.15 gap is drawn only. Radial play (Ø3.1 pin in the Ø3.4 cheek hole) is unchanged, and the slot runs 1.5 mm into the cheek bearing, so the pin is a little softer there. The pin now grips the arm over 0.75 mm (0.6 bore + 0.15 ring) instead of 1.7. Head clearance to the rod eyes, lug pin heads and heel is checked at the 16 clearance poses only (no continuous sweep). Removal is not designed.
- **Crank X2 (GRIP-0205 X2 + GRIP-0225), NEEDS PRINT TEST:** the drawn space for the crank is 8.5 (proximal centre, ±4.25) to 8.8 (between the arms) against an 8.0 crank; on a print whose space measures 8.0 the crank has no side play left and may bind on Q: sand the plates' outer faces lightly if it does. The B collar's 0.15 gap to the dorsal link is drawn, not measured; the axle and the collar are covered by the 16-pose overlap check, which accepts pin pairs from 0 to 0.04 without a per-pair figure. The E side still has 1.1 per side between the collars and the 2.4 rod eye (the rod tilts there), so the plates stay parallel only through the tie pins' press fit. The force to push a 12.2 press pin through the +Y arm into the −Y arm, and the old-part combinations (X1 crank with the axle: still folds at B but cannot fall out), are not tested.
- Nothing is printed yet: every fit (press Ø3.2 for Ø3.1 pins, turning Ø3.4, ball ends, journal Ø8 in Ø8.2, cap press) is the CLAUDE.md default and **NEEDS PRINT TEST**.
- Strength and stiffness: no FEA. The flexion stop is two Ø3.1 printed pins in shear against 0.7 mm lips; the curl rod is 2.0 × 2.4 near its horn eye (Euler load of the whole rod about 80 N against 35 N at stall).
- The model is rigid: play, bending of the rods and the fork, and friction in the ball ends are not in the angles above. Lost motion is an estimate from the drawn clearances.
- Sway beyond the model's envelope at high flexion is only known as the first-contact values in the checks table, at three poses.
- The lug pins can be pressed in with a flat toward the stop lip: the flexion stop then comes about 2° later.
- Bambu Studio sliced the plate without warnings; overhang quality (rod eyes standing on a 2.4 mm foot, the fork's round cheek noses on the bed, the horn pins' heads) was not judged beyond that and the island scan (`tools/islands.py`: none).
- Servo side: the SCS0009's lead exit (which end of the case) is not in the vendor model: the side windows span the pocket's length, **NEEDS CHECK** on a real servo. Horn screw length and head diameter (the knuckle horns' screw sits 5.5 deep in a Ø4.1 bore) and the tab screws are from the listing, **NEEDS CHECK**. Spline fit Ø4.1 plain bore on a 20T Ø3.95 spline: NEEDS PRINT TEST (the screw holds it; no torque test).
- Servo travel: the horns need −80.6 … +21.8 / −22.1 … +80.7 / −4.4 … +87.6° from the straight pose; fit the horns near mid travel. No software, no calibration.
- Tip forces are model values at stall torque without friction.
- A hand: neighbours at pitch 28 were checked for the concept (C3), not again for this kit (the frame is the same 27 wide, the cable windows open into the 1 mm gap).
