# Thumb concepts T1 / T2 from the v5 finger (massing stage)

Concept models only: **no part numbers, no exports, no plates, no sort sheet.** Everything here is a draft until it is printed: **NEEDS PRINT TEST** applies to every fit, stop, brake and force on this page.

Asked for (user, 2026-12-07): "Now based on v5b create a concept for a thumb to use with a hand consisting of v5b fingers. Then create a concept of a complete hand that can be attached to the gripper tester and my so-101 arm". Intake answers (user, 2026-12-07): drive "Manual now, servo-ready"; thumb "One sub version for 1 [v5 finger, 3 DOF, fixed angled base] and one sub version for 2 [v5 + rotating base, 4 DOF]"; fingers "Start with a 2+thumb and then a 3+thumb". This page is the thumb; the hands (2 + thumb, 3 + thumb) and the SO-101 / tester mount come next and use the pose and interface below.

| | **T1 thumb, 3 DOF, fixed angled base** | **T2 thumb, 4 DOF, turning base** |
|---|---|---|
| Open (thumb up beside the palm, fingers curled past it) | ![T1 open](docs/T1_open_fingers-curled.png) | ![T2 open](docs/T2_open_fingers-curled.png) |
| Pinch with the index | ![T1 pinch index](docs/T1_pinch-index.png) | ![T2 pinch index](docs/T2_pinch-index.png) |
| Pinch with the middle finger | ![T1 pinch middle](docs/T1_pinch-middle.png) | ![T2 pinch middle](docs/T2_pinch-middle.png) |
| Base | ![T1 base](docs/T1_base-detail.png) | ![T2 base](docs/T2_base-detail.png) |

More pictures: [T1 open](docs/T1_open.png), [T2 open](docs/T2_open.png), [T2 at its turn stop](docs/T2_turn-ends.png). Colours: orange = thumb phalanges, light grey = thumb brick, dark grey = base, blue = knobs / T2 hub; the two v5a fingers are the reference palm.

Files: model `tools/thumbv5.py`, generator `tools/gen_v5_thumb.py` (`--pictures` renders `docs/`), verifier `tools/verify_v5_thumb.py`, CAD `cad/T1_thumb-3dof.json/.sc`, `cad/T2_thumb-4dof-turn.json/.sc`, log [`cad/thumb.verify.log`](cad/thumb.verify.log).

## What it is

- **The v5 finger, unchanged.** Phalanges, fork (differential knuckle), cap, bell crank, dorsal link, rods and pins are made by `gen_v5.py`'s own functions with its numbers (same geometry as GRIP-0200 … 0215, GRIP-0165/0169/0170/0171; in the CAD they carry concept names like `proximal_P`). The verifier compares each of them with the same part of the inserted v5a fingers: the volumes are equal. This includes GRIP-0200 **X2** (`gen_v5.Q_ACCESS_X2`: access hole for the Q pins through the proximal's outer wall, made after the user found the X1 Q pins could not go in from outside): the thumb was rebuilt on it and the palm fingers are the rebuilt v5a. The Q pin paths are checked by `verify_v5.py` for v5a/v5b (same part, same pose); this verifier checks the paths of the parts the thumb adds.
- **Mapping:**

  | v5 finger | thumb | range (v5 stops) |
  |---|---|---|
  | proximal 45 | metacarpal | |
  | MCP flexion (fork → proximal) | CMC opposition swing | −2 … 90°: 90 = open (up beside the palm), toward 0 = swung forward and across to the fingers |
  | sway (frame → fork) | CMC abduction | ±20° (less when swung, `fingerv5.Lane.sway_max`) |
  | curl (PIP, DIP follows) | thumb MCP + IP | PIP −2 … 92.8°, DIP from v3's link |
  | (T2) turn of the whole module | pronation | T1 fixed at −35°; T2 −37.5 … −30° (stops) |

- **Drive: manual now, servo-ready.** The brick is v5b's: three Ø12 hand shafts with v5b's horn arm, drum and printed friction brake (leaf + shoe, squeeze 0.4, ~71 N·mm each, estimate), on **v5a's servo output axes** (`gen_v5.M.S`: y ±6.2, z −55 / −38.5 / −22 from the CMC) and at **v5a's lane width** (27 in a pitch of 28, v5b's frame is 30). Instead of v5b's side levers (24 mm arms, reaching ±36 mm beside the frame) each shaft ends in a **Ø14 knob behind the brick** (all three on one plane, centres 20.6 apart, inside the lane). Flexing and swaying the thumb is the differential mix: turn knobs 0 and 1 the same way to swing, opposite ways to abduct; knob 2 curls.
  - **Servo swap:** `gen_v5_thumb.py T1 --servo` builds the same thumb with v5a's servo brick (three SCS0009, horns) instead. The verifier builds it, checks that its horn axes are the hand-shaft axes (same points to < 0.01 mm) and that the base fits it. The base only touches the brick between x 13.7 and 35.3 (local), where both bricks are solid, so one base takes either brick.
- **T1 base:** a wedge that fills the gap between the palm's side face and the brick's palm-side face (both seats drawn 0.1 off so the check reads them). Two M3 heat-set insert holes (Ø4.0 × 6) on the palm face; screws come from inside the palm wall (**NEEDS CHECK**: reach past the palm servos; brick-to-base fastening not drawn yet).
- **T2 base:** the module is carried on a turn axis parallel to its long axis, through the metacarpal's plane at the brick's palm-side face (local x 0, y 13.5). A hub under the brick's bottom end carries a Ø12 journal (the turn input) with a Ø20 knob on its end; the fixed base has the bearing block (Ø12.3 bore, 16 long), a v5b-type brake on the journal (leaf 16 wide, ~36 N·mm, estimate) and a groove for a stop lug on the hub (stops at turn −37.5 / −30). A strut and wedge join the bearing block to the palm side face; everything of the base beside the module stays outside its sweep (local y ≥ 23).

## The pose (interface for the hand)

Given in the **index lane's frame** (the v5a lane of the index finger: index MCP centre at (0, 0, 60.5), palm side −X, fingers up +Z, +Y toward the thumb). The thumb-side palm face is y = 13.5 for both the 2- and the 3-finger hand (middle at y −28, ring at −56), so **the same base and pose fit both palms.** The CMC is the v5 MCP centre of the thumb.

| parameter | value | meaning |
|---|---|---|
| CMC x, y, z | −27.58, 21.94, 31.44 | 18.6 in front of the palm face (x −9), 8.4 outside the side face, 29 below the finger MCPs |
| opp | 34° | opposition direction turned from forward (−X) toward the fingers (about palm Z) |
| tilt | 31° | open thumb leaned out from the palm (about palm X) |
| pitch | 13° | opposition direction raised above horizontal (about palm Y) |
| turn | −35° | module turned about its long axis (T1 fixed; T2 joint `TURN` = turn + 35, −2.5 … +5) |

Formula (`thumbv5.pose_matrix`): p_palm = C + Rz(opp) Rx(−tilt) Ry(pitch) R0 Rz(turn) (p_local − (0, 0, 60.5)), with R0 taking local +Z (the metacarpal at MCP 0) to palm −X and local −X (the metacarpal at MCP 90) to palm +Z. T2 adds Rz(turn + 35) about the local axis through (0, 13.5). The values are named parameters in each .sc (`thumb_x` … `thumb_turn`, informational: the generator applies the pose).

**Why the thumb opens upward and opposes forward-down, not the human way round.** I first fitted a pose with the thumb pointing up at MCP 0 (human-like). With the v5 curl the pad of a curled digit faces back along its own palm side, so that thumb's pad faced down like the finger pads and the least-squares fit could not oppose them. Turned round (MCP 90 = open, up; MCP toward 0 = swung forward; curl lifts the tip) the pads meet face to face. The pose was then fitted for both pinches, the open pose and the conservative massing of the brick (`thumbv5.py`, fit notes in its docstring); the CMC was limited to z ≤ 30 … 31 (my assumption: below the finger MCPs, as in a hand).

Human guide, **estimates (no source read for the numbers):** thumb metacarpal ~45, proximal phalanx ~30, distal ~22 mm (v5: 45 / 25 / 22); CMC ~50 below and ~25 in front-beside the index MCP; resting abduction ~30–45°, pronation ~30–40° at full opposition. The pose above is 29 below (not 50), because a lower CMC moved the pinch past the reach of the fingers' pads in the fit.

## Spec vs measured

Log: [`cad/thumb.verify.log`](cad/thumb.verify.log) (37/37 PASS). CAD numbers are measured in the built .sc; "model" is `thumbv5.py`.

| check | spec / threshold | T1 measured | T2 measured |
|---|---|---|---|
| v5 parts unchanged | volume = v5a part (≤ 0.01 %) | 30 / 30 equal | 30 / 30 equal |
| each DOF alone, CAD vs model | ≤ 0.5° (axes ≤ 0.2 mm) | 0.001° max, 0.0001 mm | 0.001° max, 0.0002 mm (incl. TURN) |
| CMC swing (MCP) to first contact | −2 … 90 (v5 stops) | −1.92 … 90.02 | −1.92 … 90.02 |
| CMC abduction (SWAY) to first contact | ±20 | −19.99 … 19.98 | −19.99 … 19.98 |
| curl (CRANK) to first contact | −1.72 … 59.47 = PIP −2 … 92.8 | −1.72 … 59.47 | −1.72 … 59.47 |
| turn range + stops | (T1 fixed −35°) | – | −37.5 … −30: only the brake lens 0.25° inside each stop, lug in groove end 0.25° past (+0.17 / +0.18 mm³) |
| pinch thumb–index | distal–distal ≤ 1.5 mm, no overlap, normals ≤ 30° from opposed | 0.503 mm, 17.8° (model 17.8) | 0.506 mm, 16.3° (turn −37.5) |
| pinch thumb–middle | same | 0.519 mm, 11.7° | 0.510 mm, 11.4° (turn −37.5) |
| clearance thumb + base vs palm, pose grid | no overlap, 0 unchecked | 13 poses: closest 0.1 (designed base seat on the palm face) | 23 poses incl. turn ends: closest 0.1 (same) |
| open pose (MCP 89.5) vs fingers at 6 poses | no overlap, 0 unchecked | clear, closest 0.1 (seat) | clear, closest 0.1 (seat) |
| knob on its shaft | | 0.05 (drawn square fit) | 0.05 |
| insertion paths of added parts (2 mm steps) | nothing in the way except the drawn brake squeeze | 6 parts, 66 positions: no hits | 8 parts, 81 positions: no hits |
| palm insert holes | volume drop 150.8 mm³ | 150.8 | 150.8 |
| servo swap (T1 `--servo`) | horn axes = hand-shaft axes ≤ 0.01 mm, base fits | 0.00000 mm, base nearest 0.1 (frame seat) / 1.35 (servo case) | not built (the T2 base carries the hub, not the brick; a 4th servo for the turn not drawn) |

Pinch poses (sway / MCP / PIP of the thumb; MCP / PIP of the finger), from `thumbv5.pinch_poses` and read back from the CAD: T1 index (−4.06, 33.55, 0) / (57.98, 0); T1 middle (14.48, 9.51, 0) / (79.6, 0); T2 index (−6.0, 33.58, 0) / (57.63, 0); T2 middle (13.78, 10.01, 0) / (79.38, 0). All with straight thumb and finger curl (PIP 0): the pads meet at the tips. The 1.5 mm and 30° thresholds are my choice (pads touch within a TPU pad's compression; a pinch still holds 30° off-axis with µ ≈ 0.5), not a user number. **NEEDS PRINT TEST.**

## T1 vs T2

| | T1 | T2 |
|---|---|---|
| DOF | 3 (CMC swing, CMC abduction, curl) | 4 (+ pronation, −37.5 … −30°) |
| Inputs | 3 knobs behind the brick | 3 knobs + turn knob under the module |
| Index pinch | 0.503 mm, normal 17.8° | 0.506 mm, normal 16.3° (1.5° better) |
| Middle pinch | 0.519 mm, 11.7° | 0.510 mm, 11.4° |
| Extra parts | base (1, 9.7 cm³) | base, hub, turn knob (3); base 20.4 cm³ |
| Risks | pinch only with straight-ish digits | 79 mm module on one 16 mm bearing (stiffness not checked), turn brake ~36 N·mm only, the turn needs a second hand (knob under the module) |

**Why T2's turn is only 7.5°.** I first gave T2 −60 … −30. In that run (an earlier CAD run whose log was not kept; the current log only proves the stops and that −37.5 … −30 is clear) the thumb, open or curled, hit the index finger at turn −59.5, and a curled tip-to-tip index pinch at −55 overlapped the index by 1869 mm³. The model's pose grid (`thumbv5.hits`) is clear only from −37.5 to −30 at this CMC position, so the stops were set there. The best index normal in the model is 14.5° at −45, but that pose collides. In this pose the turn buys about 1.5° of pad alignment.

## Recommendation

**T1** (my recommendation; the user has not chosen). Both pinches pass in T1 with straight digits, and T2 adds 2 parts, a second-hand turn input, a single-bearing joint and a base twice as big for 1.5° of pad alignment. T2 would only pay off if the CMC moved away from the index (more room to pronate). That means a new pose fit and a wider palm side, so it belongs in the hand concept if a curled tip-to-tip pinch is wanted. The pose parameters and the base interface are the same for both, so the hand can start from T1 and switch later.

## Not checked

- Nothing printed: every fit, stop, brake torque and holding force is **NEEDS PRINT TEST**; brake torques are PETG/µ 0.3 estimates (v5b's method).
- Grip force at the pinch, the stiffness of the base, the wedge's printability and orientation, the T2 bearing stiffness (single 16 mm bearing), knob torque by hand (71 N·mm at a Ø14 knob is ~10 N at the rim).
- How the base is screwed to the brick; whether the palm-side insert screws can be reached past the palm's servos (v5a palm) or knobs (v5b-style palm).
- Thumb vs a 3rd finger lane (ring, y −56): not modelled; the thumb works on the index side and never comes nearer than the middle finger.
- The SO-101 / tester mount (next unit): the thumb module reaches down to z −25 and back to x +47 (palm frame); keep that free.
- The pinch model uses the distal's block + tip round, not the knuckle end; the CAD distance check covers the real parts.
- T2 servo variant: not built (the turn input would need a 4th servo; the T1 swap check covers the knuckle brick).
- Insertion paths cover the parts the thumb adds (hand shafts, knobs, T2 turn knob and base). The v5 parts' own pins (incl. the Q pins through GRIP-0200 X2) are checked by `verify_v5.py`, not re-run here.
- Contact pads (TPU) and the pad force direction under load: rigid model only.
