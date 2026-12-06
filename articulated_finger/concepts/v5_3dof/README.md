# articulated_finger / concepts / v5: finger with three motions, one lane of a hand (massing stage)

**2026-12-06: concept C3 became two print kits, [v5a](../../v5a_differential-servo/README.md) (three SCS0009) and [v5b](../../v5b_differential-manual/README.md) (hand levers, fully printed). This page stays as the concept record; the kits' changes from C3 are listed in the v5a README.**

**Status 2026-12-06: parked at concept stage (user): v3 and v4b are assembled first to check what to improve; C3 is the lead concept. Their findings feed the next v5 round.**

**Concept model only: no part numbers, no exports, no print kit. Every fit, stop and force below is a draft: NEEDS PRINT TEST.**
Brief, anatomy, prior art and the AmazingHand study: [`RESEARCH.md`](RESEARCH.md). Generator [`../../tools/gen_v5_concepts.py`](../../tools/gen_v5_concepts.py), analytic model [`../../tools/fingerv5.py`](../../tools/fingerv5.py) (`class Lane`), verifier [`../../tools/verify_v5_concepts.py`](../../tools/verify_v5_concepts.py), animations [`../../tools/anim_v5_concepts.py`](../../tools/anim_v5_concepts.py).

The three motions (user, 2026-12-05):

1. **Rotate**: the straight finger swings 0 to 90° at the knuckle (MCP) without curling.
2. **Close**: PIP + DIP curl, PIP 0 to 90°, independent of the MCP.
3. **Sway**: the knuckle swings ±20° sideways.

User feedback on the first three concepts (2026-12-05): "B is the worst. Remember that for a hand there needs to be fingers
next to each other. Check for example this design for some nice space saving tips: https://github.com/pollen-robotics/AmazingHand".
So the **width per finger (the lane = finger pitch) became the first requirement**, and C2 was built at a human pitch of 22 mm.

User feedback on C2 (2026-12-05): "You can leave some space between the fingers, so place some servos next to each other?
the palm is now too high". So **palm height now comes before pitch**: gaps between the fingers are fine. The answer is **C3**
(pitch 28, palm 85.5 instead of 118.5); C2 stays as the human-pitch alternative.

## C2 against C3

| | **Lane / pitch** | **Palm height** | Hand of 4 (W × H × D) | Gap between fingers | Rods (knuckle, knuckle, curl) | Range | Sway toward a straight neighbour | Tip force MCP / curl / sway (N) | Printed parts | Checks |
|---|---|---|---|---|---|---|---|---|---|---|
| **C2** single file | 21.5 in **22** | **118.5** | 87.5 × 118.5 × 47 | 4 | 88 / 55 / 25 | MCP −2…90, PIP 0…90, sway ±20 (envelope) | 2° checked (2.5° by geometry) | 3.2…3.8 / 3.1…3.3 / 4.9 | 34 + adapter | 17/17 |
| **C3** brick, two columns | 27.0 in **28** | **85.5** | 111 × 85.5 × 47 | 10 | 55 / 39 / 25 | same | **5° checked (6.3° by geometry)** | 2.9…3.6 / **1.6…1.9** / 4.9…5.8 | 34 + adapter | 17/17 |

Same finger, knuckle, fork, bell crank and coupling in both; only the servo packing and the rods differ. C3 costs 6 mm
of pitch (24 mm of hand width) and about 40 % of the curl force; it gains 33 mm of palm height, shorter rods and more sway room.

## Trade study: palm height against pitch

Three SCS0009 per finger (12.1 thick, 23.3 across the case, 32.5 with tabs, 28.45 along the output), all fixed in the
palm, finger 18 wide. Packing estimate from `fingerv5.packing_study()` (clearances and walls as built in C2); only the
first two rows are CAD models. AmazingHand's pitch (32 to 33 mm, two servos per finger) is the upper reference.

| Layout | Lane | Pitch | **Palm height** | Depth | Hand of 4 wide | Gap between fingers | Rods | Buckling of the longest rod (PETG, estimate) | Note |
|---|---|---|---|---|---|---|---|---|---|
| 1 file of 3 (**C2**, built) | 21.5 | 22 | 118.5 | 47 | 87.5 | 4 | 88 / 55 / 25 | 9 N | human pitch, tallest palm |
| **2 columns as bricks: curl + knuckle beside knuckle (C3, built)** | 27.0 | **28** | **85.5** | 47 | 111 | 10 | 55 / 39 / 25 | 22 N | knuckle horns point inward and cross at different heights |
| 2 columns, knuckle pair level under a centred curl servo | 27 | 28 | 97.5 | 47 | 111 | 10 | 67 / 55 / 25 | 15 N | crossing horns at one height collide, so 12 mm of stagger: taller than the brick |
| Pair side by side, horns outward (AmazingHand) + curl servo on top | 32.3 | 33 | 85.5 | 47 | 131 | 15 | 55 / 55 / 25 | 22 N | no lower than the brick, 5 mm more pitch |
| 3 lying across the lane, stacked | 35 | 35 | 55.5 | 47 | 140 | 17 | 41 / 29 / 16 | 40 N | outputs 5.7 off centre; pitch over AmazingHand |
| 3 side by side | 39.6 | 40 | 52.5 | 47 | 160 | 22 | 25 / 25 / 25 | > 100 N | lowest palm; hand nearly twice a human's width |
| 2 in file + curl servo behind them (two deep) | 21.5 | 22 | 85.5 | 78 | 87.5 | 4 | 55 / 22 / 60 | 22 N | human pitch, but a 78 mm thick palm; curl rod has to pass the sway journal |

- The palm height is set by how many servos stand above each other: three = 118.5, two = 85.5, one = about 53.
- **Two high is the sweet spot.** Going from three to two saves 33 mm for 6 mm of pitch; going from two to one saves
  another 30 mm but costs 7 to 12 mm more pitch and puts the hand at 140 to 160 mm (a human hand is about 85, four fingers at AmazingHand's pitch about 120 to 130).
- Among the two-high layouts the brick is the narrowest: the single knuckle servo sits beside the gap between the other
  two, so its horn crosses the centre line between their horns. 28 mm is under AmazingHand's 32, with one servo more per finger.
- Human palm for scale: about 85 wide, 100 to 110 long. C3's palm is shorter than a human's and 26 mm wider.

## Lane requirement

| Item | Value | Source |
|---|---|---|
| Lane (finger pitch) | C2: **target 22 mm, hard maximum 24 mm**. C3 (after the second feedback): **28 mm**, upper reference AmazingHand's 32 | Human hand breadth at the knuckles is about 84 to 90 mm for four fingers, 21 to 22 mm each (anthropometric tables, from memory; `RESEARCH.md` D2). Our finger is 18 wide, which leaves 2 mm per side for a soft pad. AmazingHand's own pitch is 32 to 33 mm (measured in its MuJoCo model). |
| Inside the lane | servos, horns, rods, knuckle, pin heads of one finger, from the knuckle down the whole palm, with the finger straight | "fingers next to each other" |
| Neighbours | sway ±20° together or apart; toward a straight neighbour only until the sides meet | geometry: 2.5° for 18 mm fingers 92 mm long at pitch 22, 6.3° at pitch 28 |
| Sway when flexed | ±20° up to MCP 20°, then linear down to ±8° at MCP 90° (15.7° at MCP 45°) | see "Sway envelope" below |

## Outcome for the first three concepts

| Concept | Width of one finger | Decision |
|---|---|---|
| **B: curl servo in the proximal** | finger itself 28 to 34.5 wide, frame 49 | **Rejected by the user** ("B is the worst"). Also the widest finger: the servo's 28.45 mm length lies across the finger, so no pitch under about 36 mm. Files kept in [`_rejected/`](_rejected/). |
| **A: coaxial curl rocker** | 52 | **Retired: cannot be made to fit a lane.** Its rocker needs 183° of stroke, which a rod and crank cannot give (toggle past about 120°), so it needs the gear stage with the servo axis parallel to the MCP axis: 28.45 mm of servo across the lane plus the gear. Its MCP and curl servos also ride on the yoke and swing out of the lane with the sway. Files kept in [`_superseded/`](_superseded/). |
| **C: differential knuckle, ring gimbal** | 84 (knuckle 46) | **Superseded by C2**: same mechanism, repacked for a lane (below). Files kept in [`_superseded/`](_superseded/); the old comparison page is [`_superseded/README_wide-concepts_2026-12-05.md`](_superseded/README_wide-concepts_2026-12-05.md). |

AmazingHand suggested no second layout that reaches 22 mm: its own packing (two servos side by side) needs about 27 mm
with our clearances and still has to place the third servo. With the pitch relaxed that became C3.

## C3: differential knuckle, servos as bricks in two columns

| | |
|---|---|
| Mechanism (palm side) | ![C3 mechanism](docs/C5C3_differential-brick_mechanism.png) |
| Model | [`cad/C5C3_differential-brick.json`](cad/C5C3_differential-brick.json) (script, source of truth), `.sc` built from it; three fingers side by side: `cad/C5C3_differential-brick_hand3.sc` (built by the verifier) |

| Straight | MCP 90, straight | Curled (PIP 90) | Swayed +20 |
|---|---|---|---|
| ![straight](docs/C5C3_differential-brick_straight.png) | ![mcp90](docs/C5C3_differential-brick_mcp90.png) | ![curled](docs/C5C3_differential-brick_curled.png) | ![swayed](docs/C5C3_differential-brick_swayed.png) |

**Three fingers at 28 mm pitch** (10 mm between the fingers, 1 mm between the frames):

| All straight | Mixed: one swayed, one flexed and curled, one curled | From the palm side: neighbours spread ±20° |
|---|---|---|
| ![hand straight](docs/C5C3_differential-brick_hand3_straight.png) | ![hand mixed](docs/C5C3_differential-brick_hand3_mixed.png) | ![hand front](docs/C5C3_differential-brick_hand3_front.png) |

### What differs from C2

Finger, fork and sway journal, lugs, bell crank, dorsal link, rod ends and fits are C2's (table under C2 below). Changed:

| Item | C3 |
|---|---|
| Servos | Still on edge with the output along the palm normal (X), but in **two columns at y ±6.2**. Column +Y: curl servo on top (output 22 below the knuckle) and knuckle servo 0 under it (55 below). Column −Y: knuckle servo 1 alone, at 38.5 below: beside the gap between the other two, like a brick. |
| Knuckle horns | Point **inward** and cross the centre line: horn 0 (radius 10.5) drives the −Y lug, horn 1 (radius 9.8) the +Y lug. They cross 16.5 mm apart in height, so the horns and rod eyes pass each other. |
| Knuckle rods | 55.3 and 38.9 mm (C2: 88 and 55). They **lean 5 to 9° across the lane** (from a horn pin 2 to 4 mm off centre to a lug at 8.5). Lower bar 2.4 × 2.4 in the horn eye's layer, upper bar 1.3 × 2.2 on the outer face of the lug eye. |
| Curl horn and rod | Horn radius **6.5** (C2: 4), because the curl servo sits 6.2 off the sway plane and its pin has to reach that plane. Rod 25 mm as C2, still on the sway plane. Servo stroke 54° (C2: 95°). **Tip force of the curl drops to 1.6 to 1.9 N** (C2: 3.1 to 3.3). |
| Lugs | at ±8.5 (C2: ±8.3); rod eyes 7.7 to 9.3 |
| Frame | 27.0 wide, from 79 below the knuckle axis to 6.5 above it |

### Numbers

| Item | C3 |
|---|---|
| **Width of one finger (lane)** | **27.0 mm static** (the frame) in a 28 mm pitch; knuckle and finger 22.4 over the lug pin heads |
| **Palm height** | **85.5** (C2: 118.5; AmazingHand's palm plate is about 90) |
| Depth (palm normal) | 47 (x −8.2 to 39.0) |
| Envelope X × Y × Z with servos, without the tester adapter | 47 × 27.0 × 171 |
| Range reached in CAD | MCP −2…90°, PIP 0…90°, sway ±20° up to MCP 20°, ±15.7° at MCP 45°, ±8° at MCP 90° (C2's envelope) |
| Sway with neighbours | together or apart: ±20° (checked). Toward a straight neighbour: **5° checked, 6.3° by geometry** (C2: 2 / 2.5). |
| Coupling | As C2: none when straight (PIP stays 0.0° over MCP 0 → 90° with the curl servo held); curled, the curl servo must follow (held: PIP 45 → 36°, 90 → past the range). Sway 20° moves PIP 90 → 95.5°. CAD agrees with the inverse model within 0.001°. |
| Servo strokes | knuckle servos 98° and 108°, curl servo 54° |
| Tip force at stall (model) | MCP 3.3 / 3.6 / 2.9 N (MCP 0 / 45 / 90, both servos); curl 1.6 / 1.9 / 1.9 N (PIP 10 / 45 / 80); sway 4.9 N (MCP 0), 5.8 N (MCP 45) |
| Lost motion from 0.3 mm pin play (model) | MCP 4.6°, sway 4.0°, PIP 12.4° |
| Rod forces at stall | knuckle rods 23 N, curl rod 35 N (C2: 56) |
| Rod buckling (hand estimate, PETG) | longest rod 55 mm: about 22 N for a uniform 2.4 × 2.8 bar against 23 N of stall push, and less for the real stepped bar. C2's 88 mm rod: about 9 N. **Better, not solved** (see Recommendation). The 25 mm curl rod is far from buckling at 35 N. |
| Printed parts | 34 + the tester adapter (18 of them pins) |
| CAD checks | **17/17 PASS** (12 on the finger, 5 on the lane and the hand of three) ([log](cad/C5C3_differential-brick.verify.log)) |
| Smallest clearances | 0.044 lug pin head against its rod eye tilted 22° (as C2: to be opened up); 0.14 curl horn to curl rod and upper knuckle rod to the proximal; hand of three: 1.0 between the frames at every pose |

### Four lanes: a palm

```
        |<----------------------- 111 mm (3 x 28 + 27) ----------------------->|
        +-----------------+-----------------+-----------------+-----------------+   knuckle axis (z 0)
 z   0  |    finger 1     |    finger 2     |    finger 3     |    finger 4     |   18 wide, 10 mm apart
 z -22  |        | curl   |        | curl   |        | curl   |        | curl   |
 z -38  | knuckle|        | knuckle|        | knuckle|        | knuckle|        |
 z -55  |        | knuckle|        | knuckle|        | knuckle|        | knuckle|
 z -79  +-----------------+-----------------+-----------------+-----------------+   wrist end
        |<---- 28 mm ---->|
```

- **111 wide, 85.5 high, 47 deep**, 12 servos. Human palm about 85 × 105; four AmazingHand fingers at its 32 to 33 mm pitch span about 120 to 130.
- The column with the single knuckle servo has free space above and below it (about 12 wide, 16 high each): room for cables or a board.

## C2: differential knuckle, three servos in single file (the 22 mm alternative)


| | |
|---|---|
| Mechanism (palm side) | ![C2 mechanism](docs/C5C2_differential-single-file_mechanism.png) |
| Model | [`cad/C5C2_differential-single-file.json`](cad/C5C2_differential-single-file.json) (script, source of truth), `.sc` built from it; three fingers side by side: `cad/C5C2_differential-single-file_hand3.sc` (built by the verifier) |

| Straight | MCP 90, straight | Curled (PIP 90) | Swayed +20 |
|---|---|---|---|
| ![straight](docs/C5C2_differential-single-file_straight.png) | ![mcp90](docs/C5C2_differential-single-file_mcp90.png) | ![curled](docs/C5C2_differential-single-file_curled.png) | ![swayed](docs/C5C2_differential-single-file_swayed.png) |

**Three fingers at 22 mm pitch** (the same model inserted three times, each with its own joints):

| All straight | Mixed: one swayed, one flexed and curled, one curled | From the palm side: neighbours spread ±20° |
|---|---|---|
| ![hand straight](docs/C5C2_differential-single-file_hand3_straight.png) | ![hand mixed](docs/C5C2_differential-single-file_hand3_mixed.png) | ![hand front](docs/C5C2_differential-single-file_hand3_front.png) |

### How it works

| Item | Value |
|---|---|
| Finger | v3's 18 × 16 finger, 45 / 25 / 22 = 92 mm, twin tongues on stub pins, crossed link P1/D1 for the DIP. MCP at z 60.5 above the tester rail as before. |
| Servos | 3 × Feetech SCS0009 (`base/feetech_scs0009`, LIB-0010), **on edge, output axis along the palm normal (X), in single file under the knuckle** (AmazingHand's orientation, RESEARCH B2). Across the lane only their 12.1 mm thickness counts. Output axes 22, 55 and 88 mm below the knuckle, 2 to 3 mm off the centre line so each horn pin swings to its own side. |
| Sway | Sway first, as AmazingHand: a fork carries the MCP stub pins and turns on a Ø8 journal **behind** the knuckle (two lands 14 mm apart in a tower on the frame, cap on the end). No bearing beside the knuckle. |
| Rotate + sway (knuckle) | Two servos (bottom and middle), horn radius 9.8, each with a rod up to a lug on the proximal (±8.3 from the centre, 7.5 from the flexion axis on the palm side). Same direction = flexion, opposite = sway. Rods 88 and 55 mm. |
| Close (curl) | Top servo, horn radius 4, rod 25 mm on the sway plane up to a bell crank on the proximal; the crank's rod pin E sits **at the knuckle centre** when the finger is straight (old C's curl path). Dorsal link from the crank to an ear on the middle. Crank stroke 59° for PIP 90°. |
| Rod ends | Printed ball ends: hourglass bores on straight Ø3.1 pins. At the horns the pin lies along X (rod swings in the lane's plane, tilt ≤ 10°), at the finger along Y (tilt ≤ 22° with sway). The rods are "twisted": lower eye bored along X, upper eye along Y. |
| Layers across the knuckle (half width) | curl rod 0 to 1.2, crank plates 2.8 to 4.0, proximal root arms 4.4 to 6.2, fork cheeks 6.5 to 8.5, rod eyes 7.5 to 9.1, lug pin heads to 10.75. Frame 21.0 wide. |
| Mount | GRIP-0002 dovetail on a separate adapter block under the frame (34 wide: wider than the lane, used only for the single test finger; left out of the hand checks). |
| Frame | Z up along the finger, palm −X, back +X. Flexion about Y, sway about X. |
| Fits | Printed pins Ø3.1 in Ø3.4 turning holes (0.15 per side), press holes Ø3.2, servo seats drawn 0.05 off, spline bores Ø4.1, sway journal Ø8.0 in Ø8.2. |
| Colours | grey = frame and adapter, dark grey = fork, orange = phalanges, blue = mechanism, black = servos and pins. |

### Numbers

| Item | C2 |
|---|---|
| **Width of one finger (lane)** | **21.5 mm static** (lug pin heads, measured on the model) in a 22 mm lane; frame 21.0 |
| Depth (palm normal) | 47 at the knuckle (finger palm face x −8 to the sway cap x 39); 42 over the servos (rod pin heads x −6.6 to the frame's back x 35.8) |
| Envelope X × Y × Z with servos, without the tester adapter | 47 × 21.5 × 204 |
| Palm length | 118.5 (frame from 112 below the knuckle axis to 6.5 above it). A human palm is about 100 to 110 long: **this is the price of single file.** |
| Range reached in CAD | MCP −2…90°, PIP 0…90°, sway ±20° up to MCP 20°, ±15.7° at MCP 45°, ±8° at MCP 90° |
| Sway with neighbours | together or apart: ±20° (checked). Toward a straight neighbour: 2° checked, 2.5° by geometry (the fingers' sides meet). |
| Sway at MCP 90 | A twist of the finger about its own axis (sway axis first, as in AmazingHand and v4a). |
| Coupling | Straight finger: none (MCP 0 → 90° with the curl servo held leaves PIP at 0.0°). Curled: the curl servo must follow the knuckle (held servo: PIP 45 → 36°, PIP 90 → past the range). Sway 20° moves PIP 90 → 94.6°. The three-input inverse model gives the horn angles; the CAD agrees within 0.001°. |
| Servo strokes | knuckle servos 106° each, curl servo 95° |
| Tip force at stall (model) | MCP 3.2 / 3.8 / 3.2 N (MCP 0 / 45 / 90, both servos); curl 3.3 / 3.1 / 3.1 N (PIP 10 / 45 / 80); sway 4.9 N |
| Lost motion from 0.3 mm pin play (model) | MCP 4.6°, sway 4.1°, PIP 12.4° |
| Rod forces at stall | knuckle rods 23 N, curl rod 56 N |
| Printed parts | 34 + the tester adapter (18 of them pins) |
| CAD checks | **17/17 PASS** (12 on the finger, 5 on the lane and the hand of three) ([log](cad/C5C2_differential-single-file.verify.log)) |

### Sway envelope

The curl rod stays in the palm's plane while the knuckle sways round it, so inside the knuckle it needs a wedge of ± the
sway angle between the crank plates and the proximal's root arms. The deeper the rod runs through the knuckle (MCP flexed,
finger curled), the wider that wedge gets: at MCP 90° and full curl ±20° would need 5.8 mm of free half width, and the lane
gives 4.4. The envelope is therefore **±20° up to MCP 20°, linear down to ±8° at MCP 90°**. Reasons this is acceptable:

- the human MCP is free sideways when extended and nearly locked when flexed (collateral ligaments, `RESEARCH.md` A);
- with the sway axis first, "sway" at MCP 90° is a twist of the finger, not a side swing;
- flexed fingers in a fist sit side by side anyway.

It is a limit in the inverse model (`Lane.sway_max`), **not a hard stop**: the CAD joint still allows ±20° everywhere.

### Four lanes: a palm

```
        |<------------------ 87 mm (3 x 22 + 21) ------------------>|
        +--------------+--------------+--------------+--------------+   knuckle axis (z 0)
 z   0  |   finger 1   |   finger 2   |   finger 3   |   finger 4   |   fork + sway journal behind each knuckle
 z -22  |  curl servo  |  curl servo  |  curl servo  |  curl servo  |
 z -55  | knuckle srv  | knuckle srv  | knuckle srv  | knuckle srv  |
 z -88  | knuckle srv  | knuckle srv  | knuckle srv  | knuckle srv  |
 z-112  +--------------+--------------+--------------+--------------+   wrist end
        |<-- 22 mm --->|
```

- Four parallel lanes: 3 × 22 + 21 = **87 mm wide, 118.5 long, 47 deep** at the knuckles (42 over the servos), 12 servos.
  A human palm is about 85 wide and 100 to 110 long, so the width fits and the length is 10 to 20 mm over.
- The four frames would become one palm block; the 1 mm gaps between them are free for cable runs.
- A thumb is not part of this study (AmazingHand uses the same module turned).
- Fanning the fingers a few degrees, as AmazingHand does (6° and 13.5°), would give more room at the wrist end but costs
  width at the knuckles; not needed here.

## Animations

Each movement alone, the finger otherwise straight and centred. Rotate and close are seen from the side (palm to the
right), sway from the palm side.

| Rotate: MCP 0 → 90 → 0° | Close: PIP 0 → 90 → 0° (DIP follows) | Sway: 0 → +20 → −20 → 0° | One after the other |
|---|---|---|---|
| C3: ![C3 rotate](docs/anim/C5C3_differential-brick_rotate.gif) | ![C3 close](docs/anim/C5C3_differential-brick_close.gif) | ![C3 sway](docs/anim/C5C3_differential-brick_sway.gif) | [all three](docs/anim/C5C3_differential-brick_all.gif) |
| C2: ![C2 rotate](docs/anim/C5C2_differential-single-file_rotate.gif) | ![C2 close](docs/anim/C5C2_differential-single-file_close.gif) | ![C2 sway](docs/anim/C5C2_differential-single-file_sway.gif) | [all three](docs/anim/C5C2_differential-single-file_all.gif) |

- The pose goes through `fingerv5.py`'s inverse model, so all three horns move in every clip (the knuckle servos together
  for rotate, against each other for sway, and the curl servo follows the knuckle).
- Before rendering, the joints are read back at every pose: sway / MCP / PIP / DIP match the wanted pose (49 poses, worst 0.001°).
- Made by `python3 articulated_finger/tools/anim_v5_concepts.py anim [C2|C3]` (nothing in `cad/` is written).

## What the checks cover

The same 17 checks for C2 and C3 (numbers below are C2's; C3's differences at the end). The `.sc` is built from its script (no export steps: asserted), then `verify_v5_concepts.py` runs:

- no feature errors or warnings (no-op cuts only on v3's `_sweep_` slots; the vendor STEP's tolerance note is ignored);
- dovetail numbers equal to GRIP-0002's;
- joints solve, nothing floating, three servo STEPs present (6 ball joints, 3 "perpendicular" relations that stop the rods spinning about their own line);
- each pose input (sway, MCP, crank) driven alone over its range with the other two locked: sway / MCP / PIP / DIP equal the analytic model within 0.5°;
- the three horn angles compared with the inverse model at every driven pose, and each horn driven alone by ±6° with the other two locked and compared with the forward model (the pose joints are not the servos);
- 16 poses reached through the inverse model (straight; MCP 0 / 90 × PIP 0 / 90, MCP 45 × PIP 45 / 90 and MCP 20 × PIP 90, each at both ends of the sway envelope; MCP 45 / PIP 45 centred): angles as wanted; printed parts without overlap (clearance and exact interference), none unchecked, closest pair ≥ 0.04 mm (smallest: 0.041, a lug pin head against its rod eye tilted 22°: too little for a print, to be opened up in the next stage);
- the three servos against all printed parts at those 16 poses (exact interference) and at the straight pose (clearance: seats 0.05, splines 0.075);
- **lane:** every body except the tester adapter inside ±11 mm at the straight pose;
- **hand of three** at 22 mm pitch (`_hand3.sc`): joints solve, each finger has its own joints; 13 poses (all straight; all swayed +20 and −20; neighbours spread 20° away; neighbours 2° toward the straight centre finger; centre MCP 90, MCP 90 + PIP 90, PIP 90, MCP 90 + PIP 90 twisted ±8°, each with straight neighbours; all three in a fist; all three at MCP 45 / PIP 45 swayed 15.7°; centre straight between two fists): every finger's angles read back, the centre finger's printed parts and servos against both neighbours without overlap, unchecked pairs counted (0);
- one pose that **must** overlap (a neighbour swayed 8° into the centre finger), so the hand check is known to see neighbours.
- **C3:** lane ±14 mm, pitch 28; neighbours **5°** toward the straight centre finger; the pose that must overlap is a neighbour at 12°; closest finger-internal pair 0.044; closest pair between fingers 1.0 (the frames) at all 13 poses.

## Construction principles

From the vault notes of 2026-12-05 (`05-Wiki/research/2026-12-05-construction-principles-hub.md` and its pages), applied to C2; C3 shares all of it, with shorter rods (violation 4: 55 and 39 mm, about 22 N instead of 9 N) and one more: its knuckle rods lean 5 to 9° across the lane, so the horn pins see a small side load:

- *Applies:* both knuckle servos work together on flexion; nothing rides on a moving part, so no cable crosses a joint; every rod swings in the plane of its horn (X pins), so the horn pins see no side load from the swing; the sway journal has two lands 14 mm apart and carries the fork alone (the servos see rod forces only through their horns).
- *Changed because of the notes:* rod ends are ball ends on straight pins with room to tilt (hourglass) instead of forcing the out-of-plane motion into the pins; a "perpendicular" relation in the model stands for the straight pin (it stops the spin a ball pair would leave free).
- *Violations:* (1) the fork is **cantilevered** from behind the knuckle: the MCP stub pins sit 18 mm in front of the journal on two cheeks 2 mm thick, so the knuckle's side stiffness is that of two thin strips; (2) the MCP stubs turn in the cheeks on only 2 mm of bearing length; (3) longest series chain to the PIP (rod, crank, dorsal link: five printed joints, 12.4° of lost motion); (4) the knuckle rods are long and slender (88 and 55 mm, 2.2 × 2.8 section below the knuckle): Euler buckling of the long one in PETG is about 9 N, under the 23 N the servo can push, so they carry load **in tension** (flexion pulls); extension against a load and the pushed rod in sway are limited by this; (5) the horn pins are in single shear.
- *Flexures instead of pins:* not for these joints (PETG allows about 8° on a notch hinge; these need 20 to 90°).
- *Play versus preload:* an elastic on the back of the finger (extension direction) would keep all three chains on one side of their play and keep the long rods in tension. Not modelled.

## Found while building

- **The lane decides the mechanism, not the other way round.** With the servo's long side (28.45) forbidden across the lane, every drive has to come up from below through rods; a gear on the MCP axis (A) or a servo in the finger (B) is out at 22 mm.
- **A rod through a swaying knuckle needs a wedge, not a slot.** The curl rod stays in the palm plane while crank plates, root arms and lug pins sway round it: clearances have to be checked as "face at distance c, rim radius r, tilt t: c·cos t − r·sin t", for every part the rod passes, at every flexion. This set the layer plan and the sway envelope.
- The same holds at the lugs: the knuckle rod swings from "down" to "palm side" round its lug and tilts ±22°, so the root arm is cut away in that quadrant and only a round boss holds the lug pin.
- A bar that leans 0.3 mm over its length stood 0.02 mm past its eye's face next to the bore, enough to touch the tilted pin: the flare cones now start 0.6 mm outside the faces.
- The dorsal link first sat in the centre layer and ran into v3's DIP link at full curl; it is back in v3's link layer A.
- Three copies of the finger (`component.insert_design`, `flexible: true`) give a hand whose fingers pose independently. The joints of such copies keep the finger's limits (they cannot be locked from the hand file), so the hand poses are driven joint by joint and proved by reading every angle back.
- **C3: horns that cross the centre line need a height stagger.** Two knuckle horns pointing inward at one height collide; 16.5 mm apart they pass. The rod of the lower horn then passes the upper horn's rod eye: with both at opposite extremes (sway 20°) they met, cured by a larger lower horn radius (10.5, the rod stands further out) and a narrower lower bar.
- **C3: a bar that leans across the lane must be drawn off-centre on its eye.** The leaning upper bar stood inboard of the lug eye's face and hit the lug pin and its boss; it now sits on the eye's outer face, and the eye is bored along the pin at the built pose.
- **C3: a curl servo off the sway plane pays in force.** Its horn has to reach the plane (radius 6.5 instead of 4), so the same torque gives 40 % less rod force.
- In the C2 hand, the closest parts of two neighbours are the lug pin heads (0.5 mm apart when straight, 0.23 with both neighbours 2° toward the centre finger) and, with all fingers half flexed and swayed, the knuckle rods where they pass the neighbour's horn (the bars were narrowed for this).

## Recommendation

**Go on with C3** if palm height matters more than a human pitch (the user's second feedback): 85.5 mm palm at 28 mm
pitch, all servos fixed in the palm, shorter rods, more sway room between the fingers. **C2 stays the choice only if the
hand must be 88 mm wide.** Before a print kit of C3:

1. Get the curl force back: a longer crank arm at the knuckle with the same horn (stroke is free: the curl servo uses 54°, the knuckle servos about 100°), or move the curl servo's output closer to the sway plane.
2. Stiffen the knuckle: steel Ø2 or Ø3 pins for the MCP and the lugs, a longer stub bearing, and either a front tie between the fork cheeks under the proximal or a thicker fork.
3. Rods: the shorter rods lift the buckling estimate from about 9 N to about 22 N, level with the 23 N stall push, so printed rods are still only safe in tension. Steel rod or M2 ball-joint links (as AmazingHand) remove the limit and most of the play.
4. Open up the lug pin head clearance (0.044) and refit the DIP link (DIP is 80.8° at PIP 90°, target 60 to 70°).
5. Print the knuckle alone first (fork, proximal root, crank, three rods on dummy horns) to learn the real play of the hourglass ends.
6. If 111 mm is too wide for the hand: fan the fingers, or use C3 for two fingers and C2 for two.

## Not checked

- Nothing is printed. No print orientation study, no slicing, no overhang or slender-feature check (the fork cheeks, the rods and the sway tower are slender; the frame is a massing block without screw bosses).
- Physical stops are not designed: ranges are joint limits only, and the sway envelope is a software limit. No `joint.find_limits` contact ranges.
- Clearances were checked at 16 poses of one finger and 13 poses of three fingers, not as continuous sweeps. Neighbour poses in which **two** fingers are both swayed and at different flexion were not searched systematically.
- The two outer fingers of the hand of three were not checked against each other (two lanes apart), and no four-finger palm or thumb was built.
- Rod buckling, fork stiffness and pin bending are hand estimates, not simulated.
- Assembly paths (servo slide-in from the palm side, horn screws, pin order), cables, servo tab screws.
- Tip forces and lost motion are from the analytic model (stall torque, rigid parts, 0.3 mm play per joint), not measured.
- The hand breadth figures are from memory of anthropometric tables, not from a source read for this study.
- The trade study rows other than C2 and C3 are packing estimates (servo boxes, clearances and walls as built), not models.
- C3's leaning rods: the side load on the horn pins and the stepped bar's real buckling load are not calculated.
- Built with `solidcraft-cli` 0.55.0 (the repo's `CLAUDE.md` / `TOOLS.md` still pin 0.52.0).
