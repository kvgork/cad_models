# v5c: thumb T1 print kit, v5b X2 finger on a manual brick with knobs (GRIP-9029)

The T1 thumb of the hand concept ([`../concepts/v5_hand/THUMB.md`](../concepts/v5_hand/THUMB.md)) as a print kit, built on the parts of **v5b X2**, the version the user assembled and found working (2026-12-12: "I assembled the v5b and it is good!"). Asked for (user, 2026-12-12): "Work on the thumb version of v5b"; chosen: a printable thumb kit, thumb "T1 fixed base", inputs "Knobs (concept)".

X1, CAD-checked, **NEEDS PRINT TEST** on every fit, force and the brake. Generator `tools/gen_v5c.py` (it drives `gen_v5.py`'s v5b X2 build and swaps in the v5c frame, knobs and base), check `tools/verify_v5c.py`, collision scan with play `tools/scan_v5c.py`, pictures `tools/build_guide_v5c.py`.

![done](docs/build/step12_done.png)

## What it is

- **The v5b X2 finger and hand shafts, unchanged.** 23 of the 27 part files are v5b X2's own (same PN, same revision, the STL byte for byte the v5b export; checked): finger, fork X2, cap, crank X2 + axle, rods, pins (glued MCP pins GRIP-0237), proximal GRIP-0238 and the three hand shafts GRIP-0221 X2 / 0222 X2 / 0223. Joints, stops, rods and angles are v5b's (same analytic model `gen_v5.M_B`).
- **New: frame GRIP-0239** (the brick). v5b's frame GRIP-0220 at the hand's lane width: **27 wide** (y ±13.5, v5b 30), as the concept; same three Ø12.3 bores with brake leaf and shoe, same sway tower and stop pads, **no dovetail** (the thumb is held by its base), and three M3 through holes along Y below the lowest bore (Ø3.4 teardrops, counterbored Ø6.2 × 3.5 on the −Y face) for the base screws.
- **New: knobs instead of levers.** v5b's levers reach ±36 mm beside the frame; in a hand there is no room for that (each digit has its own lane). Each shaft gets a fluted knob behind the brick, all three inside the lane:
  - **GRIP-0240** (2, the knuckle shafts): Ø14 × 8, six Ø3 flutes, blind 7.1 square hole (press on the 7 square, as v5b's levers), 0.5 off the frame back.
  - **GRIP-0241** (1, the curl shaft): Ø14.2 × 10; its front half is a sleeve (bore Ø12.4) over the drum end, as v5b X2's curl lever GRIP-0236, so all three shafts keep v5b X2's axial play −0.5 / +0.1 (knob or sleeve 0.5 off the frame back, flange on the frame front).
  - Same knob directions as v5b's levers: **both knuckle knobs the same way = swing the thumb (v5 MCP flexion), opposite ways = spread (v5 sway); the top knob = curl.** Knobs turn the shafts 1 : 1, so the angles are v5b's lever angles (61° of knob for 90° of swing, 71° for PIP 90).
- **New: base GRIP-0242** (T1 fixed base). The concept's wedge between the brick's +Y face and the palm's thumb-side face, at the concept's pose (`thumbv5.POSE`: CMC (−27.58, 21.94, 31.44) in the index lane's frame, opp 34°, tilt 31°, pitch 13°, turn −35°), with the concept's two M3 heat-set insert holes on the palm face (palm (x, z) (18, −8) and (30, 2), Ø4.0 × 6). It touches the brick only between local x 13.7 and 35.3 (as the concept, where v5a's servo brick is solid too). **Brick-to-base fastening (the concept left it open):** three M3 × 30 socket screws from the brick's −Y face through the frame into three M3 heat-set inserts in the base's brick face (Ø4.0 × 8 holes, 1.6 below the screw tip). The base reaches 10.7 further behind the palm's back than the concept's wedge (palm x 13.7 … 46.0, concept 35.3): with the concept's outline the wedge is too thin below the lowest bore (where the screws must go, clear of the bores and brakes) to hold an insert with a wall round it.

How the knobs move the thumb is v5b's lever table: see [v5b's spec](../v5b_differential-manual/README.md#spec) (rotate −2 … 90°, sway ±20°, PIP −2 … 92.8°, coupling, brake ~71 N·mm per shaft, about 1 N at the tip, estimate). In the thumb pose, v5 "MCP flexion" is the thumb's opposition swing (90 = open beside the palm), sway its spread, curl its MCP + IP (THUMB.md, Mapping).

**Desk test (no stand part).** Screw the base's palm face to a flat board (≥ 5 mm plywood or a printed plate) with two M3 screws from the board's back into the palm inserts (holes 15.6 apart: drill two Ø3.4 holes in the board at the palm positions, e.g. with the sort sheet's base outline as a template; screw length = board + 4, **NEEDS CHECK**), then clamp the board to the desk or in a vice. Turning a knob against its brake takes about 10 N at the rim (~71 N·mm on a 7 mm radius, estimate; v5b's 24 mm levers needed about 3 N), so the board must be held, not only stood. The palm face is the same plane the H2 / H3 palm side face will take later.

## Spec

| Item | Value |
|---|---|
| Finger, knuckle, curl, stops, angles | v5b X2 unchanged (same parts, same model `gen_v5.M_B`): MCP −2 … 90°, sway ±20°, PIP −2 … 92.8°, horn limits −80.6 … 22.0 / −22.4 … 80.7 / −4.4 … 87.6° |
| Frame GRIP-0239 | 27 wide (y ±13.5), x 4.5 … 35.8 (31.3 deep), z −18.5 … 67.0 from the brick datum; bores, brakes and tower as GRIP-0220 |
| Base screws | 3 × M3 × 30 ISO 4762 along +Y at local (x, z) (19.5, −6.0), (28.5, −6.0), (24.0, −12.5); hole Ø3.4 (teardrop, apex −X), counterbore Ø6.2 × 3.5; tip 6.4 into the base, 1.6 short of the hole bottom |
| Base inserts | brick face 3 × Ø4.0 × 8 (insert 4 long, then room for the screw tip), palm face 2 × Ø4.0 × 6, each with a 0.5 lead-in cone; wall round each brick insert to the base's outside ≥ 3.7 / 2.4 / 3.3 over its depth (analytic, `gen_v5c.screw_checks`) |
| Base GRIP-0242 | seat 0.1 off the brick's +Y face and 0.1 off the palm's side face (palm y 13.6); palm face inside palm x 13.7 … 46.0, z −15 … 45; nothing past palm y 13.6 or below palm z −15 (the H2 / H3 palm and riser) |
| Knobs | GRIP-0240 Ø14 × 8 (x 36.3 … 44.3), GRIP-0241 Ø14.2 × 10 (x 36.3 … 46.3, sleeve to x 40.8); square hole 7.1 (press, as v5b's levers), 4.0 on the square |
| Shaft axial play | −0.5 / +0.1 on all three (knob or sleeve 0.5 off the frame back, flange on the frame front), as v5b X2 |
| Envelope (local) | x −10.3 … 46.3 (curl knob), y −13.5 … 43.0 (base), z −18.5 … 152.5 |

## Checks (`python3 articulated_finger/tools/verify_v5c.py`, 23/23 PASS; collision scan with play `scan_v5c.py`, 9/9 PASS)

| Check | Result |
|---|---|
| no feature errors / warnings | PASS: none; 17 sweep steps cut nothing (v3 slots, by design) |
| shared parts are v5b X2's own files: every shared STL byte-identical to the v5b export, STEP equal apart from its header | PASS: 23 same; differ []; step differ [] |
| joints solve: no conflicts, nothing floating; no servo | PASS: {'ball': 6, 'perpendicular': 3, 'revolute': 12, 'rigid': 23, 'printed bodies': 37} |
| SWAY driven -20.0 .. 20.0 (4 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.000 None; end: SWAY 20.0 MCP 0.0 PIP 0.0 DIP 0.0 |
| MCP driven 15.0 .. 90.0 (6 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.000 None; end: SWAY 0.0 MCP 90.0 PIP 0.0 DIP 0.0 |
| CRANK driven 9.7 .. 58.3 (6 steps), the other two locked: it moved, sway / MCP / PIP / DIP == model (<= 0.5 deg) | PASS: max err 0.001 (38.9, 'DIP', 44.73, 44.73); end: SWAY 0.0 MCP 0.0 PIP 90.0 DIP 80.8 |
| hand shaft angles at 32 driven poses == inverse model (<= 0.5 deg) | PASS: max err 0.002 ((-15.7, 45.0, 90.0), 'HORN2', 82.89, 82.89) |
| each hand shaft driven alone (12 steps of 6 deg, the other two locked): the finger moved, sway / MCP / crank == forward model (<= 0.5 deg) | PASS: max err 0.000 ((-31.6, 32.3, 49.3), 'CRANK', 33.56, 33.56); largest move 4.6 |
| MCP range to first contact == (-2.0, 90.0) (<= 0.3 deg; brake shoe / shaft pairs left out of find_limits), stopped by proximal heels on fork / lug pins on fork lips | PASS: -1.9373878761574077 .. 90.015625; stops ('fork-sway-knuckle', 'phalanx-proximal-diff-glue') / ('fork-sway-knuckle', 'pin-2f-lug-head'); curled (PIP 90): (-1.9375000000000004, 90.0, ('fork-sway-knuckle', 'phalanx-proximal-diff-glue'), ('fork-sway-knuckle', 'pin-2f-lug-head')) |
| SWAY stop == (-20.0, 20.0): nothing else touches first (find_limits: fork on frame, within its 0.11 mm mesh tolerance = +1.5 deg), and the fork is free of the frame 0.25 deg inside both stops and overlaps its pad 0.25 deg past them (exact) | PASS: find_limits -19.99 .. 19.98; stops ('fork-sway-knuckle', 'frame-brick-thumb') / ('fork-sway-knuckle', 'frame-brick-thumb'); (side, offset, angle, overlap mm3, unchecked): [(-1, -0.25, -19.75, 0, 0), (-1, 0.25, -20.25, 0.68, 0), (1, -0.25, 19.75, 0, 0), (1, 0.25, 20.25, 0.68, 0)] |
| CRANK range to first contact == CRANK_STOP (-1.72, 59.47) (<= 0.3 deg) by the finger's own stops, also at MCP 89.5 | PASS: -1.716073375207641 .. 59.468749999999986 = PIP -2.0 .. 92.8; stops ('phalanx-middle-ears', 'phalanx-proximal-diff-glue') / ('phalanx-middle-ears', 'phalanx-proximal-diff-glue'); at MCP 89.5: -1.716073375207641 .. 59.468749999999986 ('phalanx-middle-ears', 'phalanx-proximal-diff-glue') / ('phalanx-middle-ears', 'phalanx-proximal-diff-glue') |
| sway free when flexed (first contact) >= the sway envelope of the model (MCP 45 / PIP 45, MCP 90, MCP 90 / PIP 90) | PASS: MCP 45.0 PIP 38: -19.974343039772723 .. 19.96875 (envelope +-15.7) ('fork-sway-knuckle', 'frame-brick-thumb') / ('fork-sway-knuckle', 'frame-brick-thumb'); MCP 89.5 PIP 0: -13.96469740634006 .. 13.875 (envelope +-8.1) ('fork-sway-knuckle', 'rod-knuckle-short') / ('fork-sway-knuckle', 'rod-knuckle-long'); MCP 89.5 PIP 90: -8.914963076368876 .. 13.875 (envelope +-8.1) ('crank-plate-curl-up2', 'rod-curl') / ('fork-sway-knuckle', 'rod-knuckle-long') |
| a drive 10 deg past each limit stops at the limit | PASS: [('SWAY', -30.0, -20.0), ('SWAY', 30.0, 20.0), ('MCP', -12.0, -2.0), ('MCP', 100.0, 90.0), ('CRANK', -11.72, -1.72), ('CRANK', 69.47, 59.47)] |
| 16 poses (0.5 deg inside the MCP stops, 1.0 inside the sway stops; sway +-19.0 up to MCP 20, +-15.7 at 45, +-8.1 at 89.5) reached by the inverse model: sway / MCP / PIP / DIP == wanted (<= 0.5 deg) | PASS: max err 0.001 ((0.0, 45.0, 45.0), 'DIP', 36.59, 36.59) |
| printed parts (frame, base, knobs included) at those 16 poses: no overlap (clearance + exact interference), 0 unchecked, closest >= 0.04 (pin mouths by interference); brake shoe / shaft pairs left out: checked below | PASS: closest (0.05, 'GRIP-0222_crankshaft-knuckle-high_S', 'GRIP-0240_knob-hand-square7_V1', (15.7, 45.0, 90.0)); nearest to the v5c parts {'GRIP-0240_knob-hand-square7_V1': (0.05, 'GRIP-0222_crankshaft-knuckle-high_S', (15.7, 45.0, 90.0)), 'GRIP-0240_knob-hand-square7_V0': (0.05, 'GRIP-0221_crankshaft-knuckle-low_S', (15.7, 45.0, 90.0)), 'GRIP-0241_knob-hand-curl-sleeve_V2': (0.05, 'GRIP-0223_crankshaft-curl_S', (15.7, 45.0, 90.0)), 'GRIP-0239_frame-brick-thumb_G': (0.069, 'GRIP-0203_fork-sway-knuckle_U', (-19.0, 0.0, 0.0)), 'GRIP-0242_base-thumb-t1_B': (1.077, 'GRIP-0240_knob-hand-square7_V0', (-19.0, 0.0, 0.0))}; fails [] |
| brake: each shoe overlaps its shaft by the drawn 0.4 mm squeeze at all 16 poses (lens x length = 16.36 mm3, +-15 %): the leaf bends by that much in the print | PASS: 16.08 .. 16.36 mm3 |
| base seat: base to the brick's +Y face reads its drawn 0.1 (+-0.02), no overlap (the screws pull it on) | PASS: [(0.1, 'GRIP-0239_frame-brick-thumb_G')] |
| palm interface (hand frame thumbv5.POSE): the base stays at palm y >= 13.6 and z >= -15.0 (the H2 / H3 palm side face and riser lie beyond), its palm face is the plane y 13.6 inside x (13.700000000000001, 46.0), z (-15.0, 45.0) | PASS: {'ymin': 13.6, 'zmin': -15.0, 'xmax': 46.0, 'face_area': 630.407, 'face_x': (13.7, 46.0), 'face_z': (-15.0, 9.43)} |
| holes: D3.9 probes in the 3 brick inserts and the 2 palm inserts (at the concept's palm (x, z) [(18.0, -8.0), (30.0, 2.0)]) read 0.05; M3 x 30 screws through the frame: head 0.05 off the counterbore floor, shank >= 0.2 from frame and base; no overlap, none unchecked | PASS: bad []; overlaps []; screw_0 [(0.2, 'GRIP-0239_frame-brick-thumb_G'), (0.5, 'GRIP-0242_base-thumb-t1_B')]; head_0 [(0.05, 'GRIP-0239_frame-brick-thumb_G'), (23.65, 'GRIP-0242_base-thumb-t1_B')]; brick_insert_0 [(0.05, 'GRIP-0242_base-thumb-t1_B'), (0.1, 'GRIP-0239_frame-brick-thumb_G')]; screw_1 [(0.2, 'GRIP-0239_frame-brick-thumb_G'), (0.5, 'GRIP-0242_base-thumb-t1_B')]; head_1 [(0.05, 'GRIP-0239_frame-brick-thumb_G'), (23.65, 'GRIP-0242_base-thumb-t1_B')]; brick_insert_1 [(0.05, 'GRIP-0242_base-thumb-t1_B'), (0.1, 'GRIP-0239_frame-brick-thumb_G')]; screw_2 [(0.2, 'GRIP-0239_frame-brick-thumb_G'), (0.5, 'GRIP-0242_base-thumb-t1_B')]; head_2 [(0.05, 'GRIP-0239_frame-brick-thumb_G'), (23.65,  … |
| knobs: each 0.5 off the frame back (+-0.02; the stop that holds its shaft's axial play to -0.5 / +0.1) | PASS: {'GRIP-0240_knob-hand-square7_V0': 0.5, 'GRIP-0240_knob-hand-square7_V1': 0.5, 'GRIP-0241_knob-hand-curl-sleeve_V2': 0.5} |
| 27 exported STLs: volume == body volume (<= 0.5 %) | PASS: 27 files, worst 0.034 % GRIP-0225 |
| 24 pin pieces (shanks + heads) can be pushed in from outside along their axis: swept path free in the parts already there at its build step (tools/insertion.py, straight pose; M1 at PIP 40; base present from step 5) | PASS: 24 free |
| 4 knob pieces (rings outside the square, curl sleeve outside the drum) slide on from behind (-X) at step 7: path free in the frame, base and the three shafts (tools/insertion.py, straight pose) | PASS: 4 free |

`joint.find_limits` leaves the three brake pairs out (shoe drawn 0.4 into the drum, proved by lens volume): with them in, the MCP sweep ran out of its work budget at 61°. Pin mouths read 0 … 0.04 by design and are proved by exact interference, as in v5b.

**Fork X3 (2026-12-14):** after the fork GRIP-0203 went to X3 (bigger bed-edge chamfers, [v5b Fork X3](../v5b_differential-manual/README.md#fork-x3-2026-12-14)), `verify_v5c.py` 23/23 PASS and the scan was re-run for every pair with the fork (`scan_v5c.py --pairs-with GRIP-0203`; the other 36 bodies' STLs byte-identical to the last scan) and merged: 9/9 PASS.

**Collision scan with play** (`python3 articulated_finger/tools/scan_v5c.py`, log [`cad/GRIP-9029_assy-thumb-manual.scan.verify.log`](cad/GRIP-9029_assy-thumb-manual.scan.verify.log)): 9/9 PASS. v5b X2's method on this kit: 17 sway × 21 MCP × 24 crank = 8568 poses per case (steps ≤ 2.4 / 4.6 / 2.6°, sway inside the design envelope), case 0 drawn and cases 1 … 4 with the three hand shafts at the ends of their axial play (−0.5 / +0.1) in a covering array; rigid-body model `kin_v5.py` matches SolidCraft's bounding boxes at 2 driven poses (≤ 0.0075 mm). Frame and base move as one; knobs ride with their shafts. No overlap deeper than the 0.02 mesh tolerance between parts that move relative to each other. Min gaps (drawn / worst with play): K2 head to the 0222 arm **1.30 / 0.70** (as v5b X2); curl knob to cap 0204 9.76; knobs to each other ≥ 6.54; **base to any moving part 0.64** (knob V0 with shaft 0 at −0.5; drawn 1.08 in verify_v5c); the knob-to-frame play-end stops are face contacts (frame and base x ≤ 35.8, knobs x ≥ 36.3), proved from extents. **Open point carried over from v5b X2, NEEDS PRINT TEST (user decision 2026-12-11: print and test as is):** the long rod 0208 passes 0.09 drawn in front of the 0222 arm (at MCP 89.5) and touches it (0.000, depth 0.003, inside mesh tolerance) when shaft 1 sits at its −0.5 end (cases 1 and 3), as in v5b. Other touches within tolerance are v5b's (curl rod / proximal 0.015, E tie pin in the curl rod eye 0.006).


## Parts

Shared parts are v5b X2's (same files); notes from the v5b README. The base's size is in the brick's frame (it is printed on its palm face, see the plates).

| Part | Name | Size x × y × z (mm, model frame) | How to tell it apart |
|---|---|---|---|
| GRIP-0165 | link-dip-inner | 10.7 × 2.4 × 30.3 | P1 to D1 link, as v3 |
| GRIP-0169 | pin-2f-knuckle-stub | 2.6 × 5.9 × 3.1 | stub pin, PIP / DIP (4) |
| GRIP-0170 | pin-2f-tongue-pivot | 2.6 × 11.2 × 3.1 | M1 and D1 pins (2) |
| GRIP-0171 | pin-2f-cheek-pivot | 2.6 × 17.8 × 3.1 | P1 pin (1, the longest) |
| GRIP-0201 | phalanx-middle-ears | 18.8 × 18.0 × 43.4 | two ears on the back with the M1 hole |
| GRIP-0202 | phalanx-distal-curl90 | 16.0 × 18.0 × 32.4 | as v3 GRIP-0163, slots for PIP 0 … 90 |
| GRIP-0203 | fork-sway-knuckle | 43.7 × 22.0 × 11.2 | **X3** (2026-12-14): bigger elephant-foot chamfers on the bed edges, journal 0.6 × 0.6 (in on the flat × down the round; X2 0.3 × 0.3) and cheek inner faces 0.5 (X2 0.3), because the printed X2 still had to be filed at its bed edge to enter the frame (user 2026-12-14); fit kept, X2 exports in `_superseded/`. X2: cheek holes Ø3.3 (X1 3.4); cheek holes ±6.5 … 8.5, Ø8 journal with two flats, two lobes with a thin lip under the cheeks |
| GRIP-0204 | cap-journal-d8 | 3.0 × 12.0 × 12.0 | ring Ø12, hole Ø8.1 |
| GRIP-0205 | crank-plate-curl-up1 | 14.2 × 4.1 × 18.8 | **X2**: two collars toward −Y, the small one on E and a Ø5 one on B that reaches over the dorsal link (X1: E collar only, see Crank X2 in the v5b README); holes Q (turning), E and B (press) |
| GRIP-0206 | crank-plate-curl-up2 | 14.2 × 1.7 × 18.8 | as GRIP-0205 X1 mirrored: E collar only |
| GRIP-0207 | link-dorsal-curl | 9.3 × 2.4 × 51.2 | pin to pin 44.44 |
| GRIP-0208 | rod-knuckle-long | 5.8 × 9.1 × 60.3 | pin to pin 55.16 (the long rod) |
| GRIP-0209 | rod-knuckle-short | 5.8 × 9.2 × 43.8 | pin to pin 38.73 |
| GRIP-0210 | rod-curl | 6.0 × 5.3 × 32.1 | pin to pin 26.50, eyes bored at 90° to each other |
| GRIP-0212 | pin-2f-crank-tie | 2.6 × 7.9 × 3.1 | plain pin 7.9 long (2) |
| GRIP-0213 | pin-2f-lug-head | 2.6 × 7.2 × 5.0 | headed pin along Y, 6.7 under the head (2) |
| GRIP-0215 | pin-2f-horn-head | 6.4 × 5.0 × 2.6 | headed pin, 5.9 under the head (3) |
| GRIP-0221 | crankshaft-knuckle-low | 46.5 × 18.7 × 15.3 | **X2**: arm layer 1.0 further toward the palm (hub 1 mm longer); pin 10.5 from the axis; foot disc Ø13 |
| GRIP-0222 | crankshaft-knuckle-high | 46.5 × 18.7 × 15.4 | as GRIP-0221 X2 (same shape; kept as two numbers: the square is clocked differently) |
| GRIP-0223 | crankshaft-curl | 43.3 × 14.5 × 14.4 | pin 6.5 from the axis; 4.5 longer |
| GRIP-0225 | pin-2f-crank-axle | 2.6 × 12.2 × 3.1 | plain pin 12.2 long (1): the Q axle, through both arms and both crank plates |
| GRIP-0237 | pin-2f-mcp-glue | 2.6 × 4.9 × 5.0 | MCP pin (2): solid Ø3.1 with two flats, head Ø5 × 0.8 on the fork cheek, no slot or barb; glued (CA) in the proximal's arm; replaces GRIP-0226 (X2) |
| GRIP-0238 | phalanx-proximal-diff-glue | 16.0 × 18.0 × 56.4 | as GRIP-0200 X3 without the MCP counterbores (X2 2026-12-11: the glued MCP pin grips the full 1.95 arm; Ø5 × 0.15 thrust rings kept); Q-pin access holes; MCP holes to lug holes R 7.5 at 135°, lugs ±8.5 from the centre plane; Q holes at (−3.37, +8.34) from the MCP |
| GRIP-0239 | frame-brick-thumb | 31.3 × 27.0 × 85.5 | the brick: 27 wide, three Ø12.3 bores with leaf + shoe, sway tower, three M3 counterbores on the −Y face; no dovetail |
| GRIP-0240 | knob-hand-square7 | 8.0 × 13.7 × 14.0 | knob Ø14 × 8, six flutes, blind square 7.1 (2: the knuckle shafts) |
| GRIP-0241 | knob-hand-curl-sleeve | 10.0 × 14.2 × 14.2 | knob Ø14.2 × 10 with a sleeve (bore Ø12.4) in front: the curl knob (1) |
| GRIP-0242 | base-thumb-t1 | 21.6 × 29.4 × 42.0 | wedge with two flat faces at an angle: 3 insert holes (brick face), 2 (palm face, printed on the bed) |

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**37 prints from 27 STL files.** Quantities counted from the assembly `cad/GRIP-9029_assy-thumb-manual.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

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
| 1 | `GRIP-0221_crankshaft-knuckle-low_X2.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (LOWER KNUCKLE INPUT), SQUARE 7 END; X2: ARM LAYER 1.0 TOWARD THE PALM | PETG, FDM |
| 1 | `GRIP-0222_crankshaft-knuckle-high_X2.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (UPPER KNUCKLE INPUT), SQUARE 7 END; X2: ARM LAYER 1.0 TOWARD THE PALM | PETG, FDM |
| 1 | `GRIP-0223_crankshaft-curl_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 6.5 (CURL INPUT), SQUARE 7 END, 4.5 LONGER | PETG, FDM |
| 1 | `GRIP-0225_pin-2f-crank-axle_X1.stl` | PIN, PRINTED, D3.1 X 12.2, 2 FLATS, THROUGH BOTH PROXIMAL ARMS AND CRANK PLATES (Q), REPLACES 2 X GRIP-0211 | PETG, FDM |
| 2 | `GRIP-0237_pin-2f-mcp-glue_X1.stl` | PIN, PRINTED, D3.1 X 4.15, HEAD D5 X 0.8, 2 FLATS, ELEPHANT-FOOT CHAMFERS, GLUED (CA) IN PROXIMAL ARM, TURNS IN FORK CHEEK D3.3 (MCP), REPLACES GRIP-0226 | PETG, FDM |
| 1 | `GRIP-0238_phalanx-proximal-diff-glue_X1.stl` | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT, AS GRIP-0200 X3 WITHOUT MCP SNAP COUNTERBORES (GLUED MCP PINS GRIP-0237), ARTICULATED FINGER V5B | PETG, FDM |
| 1 | `GRIP-0239_frame-brick-thumb_X1.stl` | FRAME, THUMB BRICK, 27 WIDE, 3 X D12 SHAFT BORES WITH PRINTED BRAKE SHOES, SWAY TOWER + STOP PADS, NO DOVETAIL, 3 X M3 THROUGH HOLES TO THE BASE, ARTICULATED FINGER V5C | PETG, FDM |
| 2 | `GRIP-0240_knob-hand-square7_X1.stl` | KNOB, HAND, D14 X 8, 6 FLUTES, SQUARE 7 PRESS HOLE, ON THE KNUCKLE HAND SHAFTS (GRIP-0221 / 0222) | PETG, FDM |
| 1 | `GRIP-0241_knob-hand-curl-sleeve_X1.stl` | KNOB, HAND, CURL, D14.2 X 10, SLEEVE OVER THE D12 DRUM TO 0.5 FROM THE FRAME (CURL SHAFT RETENTION), SQUARE 7 PRESS HOLE, ON GRIP-0223 | PETG, FDM |
| 1 | `GRIP-0242_base-thumb-t1_X1.stl` | BASE, THUMB T1, WEDGE FROM THE BRICK TO THE PALM SIDE FACE, 2 X M3 INSERTS ON THE PALM FACE, 3 X M3 INSERTS FOR THE BRICK SCREWS | PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
Lengths from the model. Brick screws: the counterbore on the frame's -Y face is 3.5 deep, so an M3 x 30 runs 23.5 through the frame, crosses the 0.1 seat and ends 6.4 into the base: through the whole 4 mm insert and 2.4 past it, 1.6 short of the hole bottom (D4.0 x 8). Inserts: M3 heat-set, 4 mm long, OD about 4.5 (NEEDS CHECK against the D4.0 holes; the fit coupons GRIP-0229 test only M2). Set each insert flush with the face it sits in: the brick inserts sit in the base's contact face, so a proud insert would hold the brick off. The palm-face inserts are the hand interface (H2 / H3 palm screws come from inside the palm wall); on the desk they take the two screws that hold the base on a board. The MCP pins are glued (CA), as in v5b.

**Shopping list**

| Qty | Item |
|---|---|
| 5 | M3 heat-set insert, 4 mm long, OD ~4.5 (NEEDS CHECK) |
| ~2 | M3 socket head screw (ISO 4762), length to suit the board |
| ~2 | M3 washer (DIN 125) |
| 3 | M3x30 socket head screw (ISO 4762) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 3 | M3 heat-set insert, 4 mm long, OD ~4.5 (NEEDS CHECK) | base GRIP-0242, brick face (D4.0 x 8 holes): the brick screws go in here |
| 3 | M3x30 socket head screw (ISO 4762) | frame GRIP-0239: from the -Y face (counterbored) through the frame into the base inserts |
| 2 | M3 heat-set insert, 4 mm long, OD ~4.5 (NEEDS CHECK) | base GRIP-0242, palm face (D4.0 x 6 holes): hand interface / desk mount |
| ~2 | M3 socket head screw (ISO 4762), length to suit the board + M3 washer (DIN 125) | desk test only: through a board into the palm-face inserts (length = board thickness + 4, NEEDS CHECK) |
<!-- fasteners:end -->

## Print plates

All in `exports/plates/` (X2D, Textured PEI), orientation from `print_orient.json` (every load direction noted there):
- `GRIP-9029_assy-thumb-manual_plate1-petg_X1.3mf`: the whole kit, 37 parts on one PETG plate, **~59 g, ~154 min**, sliced without warnings (re-made 2026-12-14 with the fork GRIP-0203 X3: bigger elephant-foot chamfers on its bed edges, see [v5b Fork X3](../v5b_differential-manual/README.md#fork-x3-2026-12-14); the test-bodies plate too, ~59 g, ~138 min, no warnings).
- **Test prints** (the user prints finger bodies in PLA and pins in PETG): `GRIP-9029_assy-thumb-manual_test-bodies_plate1-pla_X1.3mf` (the 20 bodies, PLA Basic, ~59 g, ~138 min) and `GRIP-9029_assy-thumb-manual_test-pins_plate1-petg_X1.3mf` (17 pins, PETG HF, ~1 g, ~5 min), both sliced without warnings. Shafts in PLA for the fit test only: for a thumb to keep, PETG (they print standing and carry knob torque and brake friction across the layers, as in v5b).
- Every pin lies on a flat (laid height 2.6 = flat to flat, measured from the laid-flat plate meshes for all 17 pins: 0169, 0170, 0171, 0212, 0213, 0215, 0225, 0237); none stands on its head.
- Frame on its back (+X: bores, leaves and the screw holes are prisms; the screw holes run sideways as teardrops). Knobs on their back face (square hole and sleeve open upward; knob torque lies in the layer plane). Base on its palm face (the hand interface, flattest on the bed; the brick-insert holes then stand about 27° off vertical, the screw pull crosses layers: accepted, see `print_orient.json`). `tools/islands.py`: no islands on base, knobs, frame (and the frame: `tools/audit.py --geometry`, the same voxel test). Audit WARN kept: "slender feature, ratio 6.4" on the base; it is the wedge's sloped top (layer area 660 mm² up to 16 mm, then falling linearly to the top edge at 30 mm), not a column.
- Shared parts print as in v5b (same orientation entries).

## Build plan

Sorting sheet with 1:1 outlines: [docs/GRIP-9029_assy-thumb-manual_sort-sheet_A4.pdf](docs/GRIP-9029_assy-thumb-manual_sort-sheet_A4.pdf). Press fits: push straight with a flat tool or a small vice; a loose one gets a drop of CA glue on the press end. You also need a soldering iron for the five heat-set inserts (step 0), a 2.5 mm hex key for the M3 socket screws and gel CA (step 9).

[![Sorting sheet](docs/GRIP-9029_assy-thumb-manual_sort-sheet_A4_p1.png)](docs/GRIP-9029_assy-thumb-manual_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 % and lay each part on its outline before you start).*

**Directions** (every picture shows them in its bottom-left corner, seen from the same side as the picture: red +X, green +Y, blue +Z), in the thumb's own frame (as v5b's finger frame; the base turns it into the hand pose):
- **+Z** is up the thumb, toward its tip; the frame's bottom is where the base sits low.
- **−X** is the front of the frame, where the shaft arms and the three rods are. **+X** is the back, where the knobs are.
- **+Y / −Y** are the two sides. The base sits on +Y; the screw heads are on −Y. The lowest and the top shaft are on the +Y side, the middle one on −Y.

Each picture colours the parts that step adds and names them on the right (part number, name, which one). Arrows show which way a part is pushed. Grey parts are already in place. Steps 1 to 4b build the finger in the hand (as v5b), steps 5 to 8 the brick, steps 9 to 11 join them.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this to the loose parts before step 1, so the steps never stop for an iron, a drill, a knife or glue. Press fits: push straight with a flat tool or a small vice. The MCP pins are glued in step 9 during assembly (the pin passes the cheek into the arm, so it cannot be glued beforehand): here they are only dry-fitted and the glue is put ready. **NEEDS PRINT TEST** (insert hold, every fit).
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Needle files: bed-edge lips on fit faces; Small vice or a flat tool: press fits (push straight); Drill bits of the drawn hole size, turned by hand in a pin vise (never a power drill): cleaning a tight printed hole; Ø3.3 drill bit: MCP cheek holes if tight; Gel (medium) CA glue and a toothpick (not in the base/README.md stock list): glued pins; Digital calipers: checks; Soldering iron with an insert tip: M3 heat-set inserts; 2.5 mm hex key: M3 socket screws; The sorting sheet printed at 100 %: laying the parts out.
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
#### GRIP-0239 frame-brick-thumb ×1
- [ ] **Clean up:** brim off; deburr the bed-side edges of the three Ø12.3 shaft bores and the Ø8.2 sway bore; the brake leaves stay as printed. Tool: flush cutter, deburring knife. Check: no lip in the bores; each brake leaf moves when pressed and is not cracked.
#### GRIP-0242 base-thumb-t1 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Set heat-set inserts:** the five M3 heat-set inserts: three in the brick face (the flat face with three holes), two in the palm face (two holes, the face it printed on). Push each in straight until it is flush: a proud insert in the brick face holds the frame off the base. Tool: soldering iron with an insert tip; M3 inserts 4 mm long (fasteners.json, NEEDS CHECK). Check: a steel rule laid across each face does not rock; an M3 screw turns into each insert by hand. Wait 5 min (let the inserts cool) before you use the part.
#### GRIP-0221 crankshaft-knuckle-low ×1
- [ ] **Clean up:** brim off; the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
#### GRIP-0222 crankshaft-knuckle-high ×1
- [ ] **Clean up:** brim off; the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
#### GRIP-0223 crankshaft-curl ×1
- [ ] **Clean up:** brim off; the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
#### GRIP-0240 knob-hand-square7 ×2
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** start it on its shaft's square end by hand (about 1 mm), then pull it off. Tool: fingers. Check: it goes on with thumb pressure and does not wobble on the square.
#### GRIP-0241 knob-hand-curl-sleeve ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** start it on its shaft's square end by hand (about 1 mm), then pull it off (sleeve first, over the drum end of GRIP-0223). Tool: fingers. Check: the sleeve slides over the drum end; no wobble.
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
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9029_assy-thumb-manual_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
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

**5. Base on the frame.** The five M3 heat-set inserts are already in the base (GRIP-0242), flush and cool (prepared in step 0). Lay the base's brick face on the frame's (GRIP-0239) +Y face, the three holes over the frame's three holes below the lowest bore, and drive the three M3 × 30 socket screws from the frame's −Y side through the counterbores into the inserts. Snug, not hard: the frame is PLA (test print) or PETG. **NEEDS PRINT TEST** (insert hold, screw reach).

![step5_frame-base](docs/build/step5_frame-base.png)

**6. Hand shafts.** Push the three shafts into the Ø12.3 bores from the front (toward +X), past the brake shoes (a firm push; the lead-in cone opens the leaf): GRIP-0221 in the lowest bore (+Y side), GRIP-0222 in the middle one (−Y side), GRIP-0223 (the one without a foot disc) in the top one (+Y side). Each stops with its flange on the frame front. (The base is already on: it sits on the +Y side, below the lowest bore, and does not cover the bores.)

![step6_shafts](docs/build/step6_shafts.png)

**7. Knobs.** Turn each shaft so its arm points as in the picture of step 6 (finger straight). Press a knob (GRIP-0240, the plain Ø14 one) onto each of the two lower square ends from behind (toward −X), and the curl knob with the sleeve (GRIP-0241) onto the top square end, sleeve first: the sleeve slides over the drum end, and the knob stops on the drum's end face (the square's shoulder). Each knob then sits 0.5 off the frame back (the curl knob's sleeve too); if one touches the frame the brake still works, but pull it back a little. The knobs keep the shafts in the frame. The flutes have no zero mark: the knobs' angle does not matter (the square sets the shaft, every knob is round). **NEEDS PRINT TEST** (press on the square) (prepared in step 0: each knob was test-fitted on its square; a loose one gets a drop of CA on the square's end).

![step7_knobs](docs/build/step7_knobs.png)

**8. Fork.** Push the fork's (GRIP-0203) journal into the sway bore at the top of the frame from the front (toward +X), stop lobes down. Press the cap (GRIP-0204) onto the journal's end from behind (toward −X) until it is 0.2 from the tower: the fork must still turn freely between the two stop pads.

![step8_fork](docs/build/step8_fork.png)

**9. Finger into the fork, MCP pins glued** (prepared in step 0: pins test-fitted loose, gel CA ready). Dry-fit first: lower the finger (from 4b) between the fork cheeks, curl rod hanging down in front of the frame, push an MCP pin (GRIP-0237) in from each side through the Ø3.3 cheek hole into the proximal's arm until the head sits on the cheek, and check the finger rotates freely (0.1 per side in the cheeks; the arm bore is a press fit). Pull the pins and the finger out again. Then with a toothpick put a small drop of **gel (medium) CA glue** into each arm bore from the arm's outer face, lower the finger in and push both pins home at once, within the glue's open time. Wipe off what squeezes out at the cheek and move the finger through its rotation a few times while the glue sets, so no glue holds a pin in its cheek; then wait 10 min before step 10 presses the lug pins across the same knuckle (gel CA handling time: my assumption, the time on your bottle wins). The pins are glued in the arms and turn in the cheeks (the pin end sits 0.05 inside the arm's inner face, 0.4 from the crank plate: there is no way to reach it with glue afterwards). Taking it apart is not designed: drill the pins out. **NEEDS PRINT TEST** (glue hold in PLA / PETG, open time).

![step9_finger](docs/build/step9_finger.png)

**10. Knuckle rods on the lugs.** Hold the long rod (GRIP-0208) with its small cross-bored eye against the proximal's −Y lug and press a headed lug pin (GRIP-0213) through the eye into the lug from −Y (toward +Y). Same with the short rod (GRIP-0209) on the +Y lug, pin from +Y. Press the lug pins in with their flats facing front and back, as drawn (the round side of the shank is the flexion stop). The rods hang down and cross toward the middle.

![step10_lug-rods](docs/build/step10_lug-rods.png)

**11. Rods onto the hand shafts.** Lay each rod's lower eye on its hand shaft arm and press a headed K pin (GRIP-0215) through the eye into the arm from the front (toward +X): curl rod on the top one **first** (once the short rod is pinned to its shaft it hangs in front of that pin), then the long rod on the lowest hand shaft and the short rod on the middle one.

![step11_horn-pins](docs/build/step11_horn-pins.png)

**12. Done.** Both knuckle knobs (low and middle) turned the same way = swing the thumb (v5 flexion), opposite ways = spread (v5 sway), top knob = curl; each knob stays where you leave it (brake). To test on the desk, screw the base's palm face to a board and clamp it (see "Desk test" above).

![step12_done](docs/build/step12_done.png)

## Not checked

- **Every fit is NEEDS PRINT TEST** (drawn to the repo defaults, nothing printed or measured): the knobs' press on the 7 mm square (7.1 hole, as v5b's levers) and their 0.5 gap to the frame back (the curl knob's sleeve over the drum, bore Ø12.4); the M3 heat-set inserts in Ø4.0 holes (insert OD ~4.5, 4 long: **NEEDS CHECK** against the inserts you have; set flush, in PLA at a lower iron temperature); the 0.1 seat of the base on the frame (the screws pull it on); the three M3 × 30 screws' reach (6.4 into the base, through the whole insert; from the model, not tried); the two palm-face inserts (desk board, later the palm).
- **Knob force:** the v5b brake (~71 N·mm per shaft, estimate) on a Ø14 knob needs about 10 N at the rim, three times v5b's lever pad force. Whether that is comfortable with finger and thumb on the flutes is not tested. If it is too stiff: lower `brake_squeeze` (gen_v5.py, shared with v5b: would need new frame revision) or a bigger knob (the lane allows about Ø20 for the top knob, as the concept's T2 turn knob, not for the two lower ones, which sit 20.6 apart diagonally).
- **Base strength:** printed on its palm face, the screw pull of the brick inserts runs about 27° to the layers and the brick hangs off the base as a cantilever (finger loads ~1 N at the tip by the brake, a hand push much more). No FEA. The wall round the brick inserts is 2.4 … 3.7 mm (analytic).
- **Hand interface:** the base keeps the concept's pose, palm face plane (y 13.6, seat 0.1 on the palm's side face) and palm insert positions (checked), but no palm part exists yet: the H2 / H3 palm concepts (`concepts/v5_hand`) are massing models. Their screws from inside the palm wall (reach past the palm servos) are the concept's open point. The v5c base reaches to palm x 46.0 behind the palm's back face (concept wedge 35.3); the curl knob reaches local x 46.3, 1.5 past the concept's brick envelope cut for the hand (44.8): the palm concept must be re-checked against the v5c thumb before it is built.
- **Servo swap:** the concept's T1 `--servo` (v5a's SCS0009 brick on the same base) is not built for v5c; a servo brick would need the same three screw holes below its lowest servo (not checked against the servo pockets).
- **Pinch with the fingers:** the pose is the concept's (checked against `thumbv5.pose_matrix` through the palm interface); the pinch distances and normals (THUMB.md: 0.5 mm, 17.8° / 11.7°) were measured on the concept's v5 parts, not re-measured with v5b X2's re-layered knuckle shafts and the v5c knobs. The finger joints and stops are the same, so the pinch poses should not change; not verified.
- **v5b X2 open points apply unchanged:** the long rod 0208 passes 0.09 in front of the 0222 arm at its closest drawn pose (v5c dense scan; v5b quoted 0.17 … 0.24 from a sparser grid) and touches it within mesh tolerance when shaft 1 sits at its −0.5 play end (user decision 2026-12-11: print-test as is; see [v5b X2](../v5b_differential-manual/README.md#v5b-x2-2026-12-11)); MCP glue hold, fork cheek fit Ø3.3, crank side play, brake grip and creep, lost motion in the ball ends, no sway stop beyond the envelope.
- Strength and stiffness of the finger: as v5b (no FEA).
- The collision scan covers the three shafts' axial play (covering array) and a dense pose grid; the rods' float on their pins, ball-end play and the fork's journal play are not scanned. Meshes are 0.01 mm chords: overlaps below 0.02 mm read as contact.
- Bambu Studio sliced all three plates without warnings; `tools/islands.py` found no islands on the base and the knobs (the frame: none, by `tools/audit.py --geometry`; islands.py timed out on it). Overhang quality of the base's inclined top face (27° past vertical) and the teardrop screw holes is not judged beyond that.
- Knob reach and feel with one hand, and how the thumb behaves clamped on a desk board, are judgements from the CAD.
