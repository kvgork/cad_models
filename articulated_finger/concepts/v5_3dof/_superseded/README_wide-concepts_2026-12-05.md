# articulated_finger / concepts / v5: finger with three motions (massing stage)

> **Superseded 2026-12-05.** This is the comparison page of the first, wide concept models (A, B, C), kept for the record. The user rejected B and asked for fingers that fit side by side in a hand; see [`../README.md`](../README.md). The models of A and C are in this folder, B in [`../_rejected/`](../_rejected/).

**Concept models only: no part numbers, no exports, no print kit. Every fit, stop and force below is a draft: NEEDS PRINT TEST.**
Brief, anatomy and prior art: [`RESEARCH.md`](../RESEARCH.md). Generator [`../../tools/gen_v5_concepts.py`](../../../tools/gen_v5_concepts.py), analytic models [`../../tools/fingerv5.py`](../../../tools/fingerv5.py), verifier [`../../tools/verify_v5_concepts.py`](../../../tools/verify_v5_concepts.py).

The three motions (user, 2026-12-05):

1. **Rotate**: the straight finger swings 0 to 90° at the knuckle (MCP) without curling.
2. **Close**: PIP + DIP curl, PIP 0 to 90°, independent of the MCP.
3. **Sway**: the knuckle swings ±20° sideways.

## Common to all three

| Item | Value |
|---|---|
| Finger | 18 × 16 section, 45 / 25 / 22 = 92 mm, v3's phalanges and joints (twin tongues on stub pins, crossed link P1/D1 for the DIP). Heights as v3: MCP at z 60.5. |
| DIP : PIP | v3's link gives DIP 80.8° at PIP 90° (ratio 0.90). The target was 0.67 to 0.8: **not met**, the DIP link needs a refit in the next stage. |
| Servos | 3 × Feetech SCS0009 (`base/feetech_scs0009`, LIB-0010), the vendor STEP placed three times. Stall 0.226 N·m. |
| Mount | GRIP-0002 dovetail (34 → 28 wide, 6 tall, 40 long); the verifier compares the numbers with GRIP-0002's script. |
| Frame | Z up along the finger, palm −X, back +X. Flexion about Y, sway about X. Pictures look at the back. |
| Fits | Printed pins Ø3.1 in Ø3.4 turning holes (0.15 per side), press holes Ø3.2, servo seats drawn 0.05 off, spline bores Ø4.1. |
| Colours | grey = frame, dark grey = yoke / ring, orange = phalanges, blue = mechanism, black = servos and pins. |

## The three concepts

| | **A: coaxial curl rocker** | **B: curl servo in the proximal** | **C: differential knuckle, servos in the base** |
|---|---|---|---|
| Mechanism | ![A](docs/C5A_coaxial-rocker_mechanism.png) | ![B](../_rejected/docs/C5B_servo-in-proximal_mechanism.png) | ![C](docs/C5C_differential_mechanism.png) |
| Straight | ![A](docs/C5A_coaxial-rocker_straight.png) | ![B](../_rejected/docs/C5B_servo-in-proximal_straight.png) | ![C](docs/C5C_differential_straight.png) |
| MCP 90, straight | ![A](docs/C5A_coaxial-rocker_mcp90.png) | ![B](../_rejected/docs/C5B_servo-in-proximal_mcp90.png) | ![C](docs/C5C_differential_mcp90.png) |
| Curled (PIP 90) | ![A](docs/C5A_coaxial-rocker_curled.png) | ![B](../_rejected/docs/C5B_servo-in-proximal_curled.png) | ![C](docs/C5C_differential_curled.png) |
| Swayed +20 | ![A](docs/C5A_coaxial-rocker_swayed.png) | ![B](../_rejected/docs/C5B_servo-in-proximal_swayed.png) | ![C](docs/C5C_differential_swayed.png) |
| Model | [`C5A_coaxial-rocker.json`](cad/C5A_coaxial-rocker.json) | [`C5B_servo-in-proximal.json`](../_rejected/cad/C5B_servo-in-proximal.json) | [`C5C_differential.json`](cad/C5C_differential.json) |
| Sway | v4a-style yoke on an X axis at z 46.5 (14 mm below the MCP). Sway servo coaxial behind the rear tower, its spline in the yoke's rear journal. | same as A | Ring gimbal: the ring turns on the frame about Y, the proximal turns in the ring about the ring's X axis. Both axes cross at the MCP centre. Two knuckle servos, each with a rod to a lug on the proximal: opposite = sway. |
| Rotate (MCP) | Servo on the yoke, horn → rod → lever on the proximal (v3's drive, stroke 104° for 90°). | same as A | The same two knuckle servos: same direction = flexion. |
| Close (curl) | Second servo on the yoke, pinion z17 → gear z17 (m 1) turning free on the MCP axis; the gear is the rocker that holds v3's B0 link. PIP follows (MCP − rocker). | Servo dropped into the proximal from the back; horn and one link (17.2 mm, parallelogram) to an ear on the middle: PIP = servo angle. | Third servo in the frame, jackshaft and horn → rod on the sway plane → bell crank on the proximal (rod pin at the knuckle centre when straight) → dorsal link → ears on the middle. |
| Coupling | **Curl follows the MCP 1:1**: with the curl servo held, MCP 0 → 90 curls the PIP to 85°. Software: curl servo = δ(PIP) − MCP. Compensated error 0.0° in the model. Sway does not couple. | **None** (0.0° in model and CAD). | Straight finger: none. Curled: MCP 0 → 90 with the curl servo held moves PIP 45 → 34.5 and 90 → 103; sway 20 moves PIP 90 → 92.6. Needs the full three-input inverse model (`fingerv5.C.horns`). |
| Servo strokes | MCP 104°, curl **183°** (−90 … +93), sway 40° | MCP 104°, curl 90°, sway 40° | knuckle 87° each, curl 76° |
| Range reached in CAD | MCP 0…90, PIP 0…90, sway ±20 at every corner | same | same |
| Sway at MCP 90 | The sway axis stays in the frame, so at MCP 90 "sway" **twists the finger about its own axis** instead of swinging it sideways (as in v4a). | same as A | A true side swing at every flexion (sway axis turns with the ring). |
| Tip force, stall (model) | MCP 2.8 / 2.7 / 3.6 N (MCP 0 / 45 / 90); curl 5.3 / 3.2 / 2.7 N (PIP 10 / 45 / 80); sway 2.1 N | MCP as A; curl 3.7 / 3.4 / 4.0 N; sway 2.1 N | MCP 2.8 / 3.7 / 2.8 N; curl **1.3** / 2.3 / 4.6 N; sway 2.9 N |
| Lost motion from 0.3 mm pin play (model) | PIP 8.2° (gears + two pins), MCP 2.8° | PIP **3.6°**, MCP 2.8° | PIP **12.2°**, MCP 3.1°, sway 4.2° |
| Printed parts (pins included) | 25 (13 pins / axles) | 23 (13 pins / axles) | 35 (20 pins) |
| Envelope X × Y × Z, with servos | 74 × 52 × 164 | 74 × 49 × 164 | 78 × **84** × 153 |
| Finger itself | v3's slim finger; the gear tip stands 1.5 mm past the knuckle round | proximal about 28 wide at the servo, 34.5 with horn, link and pin heads | v3's finger; knuckle 46 wide (ring + cheeks); crank boss about 5 mm behind the back face; window in the palm face at the root |
| Printability | Gear pair m 1 z 17 printable flat. Frame floor overhangs the dovetail head; the yoke's +Y cheek is a cantilever. | Servo pocket open to the back: prints back down. Same frame as A. | Many small flat links and plates (easy), but 20 pins and 6 hourglass bores; frame is one large block (142 cm³ of printed volume in the massing, twice A / B). |
| Main risks | Backlash of gear + two link pins lands on the PIP. Curl servo needs 183° of its 300°. Every MCP move needs a matching curl-servo move (speed and resolution of both add). | 13 g of servo and its cable move with the finger; cable crosses two joints. Link outside the finger in single shear on one side. Wider finger. | Lowest stiffness: five pin joints in series to the PIP. Curl rod to crank transmission falls to cos 0.26 at MCP 90 / PIP 90 / sway 20 (0.41 at MCP 0 / PIP 0). Width. Part count. |
| CAD checks | **10/10 PASS** ([log](cad/C5A_coaxial-rocker.verify.log)) | **10/10 PASS** ([log](../_rejected/cad/C5B_servo-in-proximal.verify.log)) | **12/12 PASS** ([log](cad/C5C_differential.verify.log)) |

## Animations

Each movement alone, the finger otherwise straight and centred (driven on the concept models, 30 / 30 / 32 frames).
Rotate and close are seen from +Y along the joint axes (palm to the right), sway from the palm side, a little from above.

| | Rotate: MCP 0 → 90 → 0° | Close: PIP 0 → 90 → 0° (DIP follows) | Sway: 0 → +20 → −20 → 0° | One after the other |
|---|---|---|---|---|
| **A: coaxial curl rocker** | ![A rotate](docs/anim/C5A_coaxial-rocker_rotate.gif) | ![A close](docs/anim/C5A_coaxial-rocker_close.gif) | ![A sway](docs/anim/C5A_coaxial-rocker_sway.gif) | [all three](docs/anim/C5A_coaxial-rocker_all.gif) |
| **B: curl servo in the proximal** | ![B rotate](../_rejected/docs/anim/C5B_servo-in-proximal_rotate.gif) | ![B close](../_rejected/docs/anim/C5B_servo-in-proximal_close.gif) | ![B sway](../_rejected/docs/anim/C5B_servo-in-proximal_sway.gif) | [all three](../_rejected/docs/anim/C5B_servo-in-proximal_all.gif) |
| **C: differential knuckle, servos in the base** | ![C rotate](docs/anim/C5C_differential_rotate.gif) | ![C close](docs/anim/C5C_differential_close.gif) | ![C sway](docs/anim/C5C_differential_sway.gif) | [all three](docs/anim/C5C_differential_all.gif) |

- The pose goes through `fingerv5.py`'s inverse model, so A's curl servo runs its compensation (curl = δ(PIP) − MCP) in both
  *rotate* and *close*: the pictures show the one movement, not what a single servo does alone in A.
- Before rendering, the joints are read back at all 49 poses per concept: sway / MCP / PIP / DIP match the wanted pose
  (worst 0.002°).
- In C the base cheek hides the rods and servos from this side; the mechanism picture above shows them.
- Made by `python3 articulated_finger/tools/anim_v5_concepts.py anim` (about 2 min; nothing in `cad/` is written).

## What the checks cover

Each `.sc` is built from its script (no export steps: asserted), then `verify_v5_concepts.py` runs:

- no feature errors or warnings (no-op cuts only on v3's `_sweep_` slots; the vendor STEP's tolerance note is ignored);
- dovetail numbers equal to GRIP-0002's;
- joints solve, nothing floating, three servo STEPs present;
- each input driven alone over its range with the other two locked: sway / MCP / PIP / DIP equal the analytic model within 0.5° (largest error 0.001°);
- 12 poses reached through the inverse model (straight; MCP 0 / 90 × PIP 0 / 90 × sway ±20; MCP 45 / PIP 45 × sway −20 / 0 / +20): angles as wanted; printed parts without overlap (clearance and exact interference), none unchecked, closest pair ≥ 0.04 mm (0.047 to 0.05: a pin in its turning hole);
- the three servos against all printed parts at those 12 poses (exact interference) and at the straight pose (clearance: seats 0.05, splines 0.075);
- C only: the pose joints above are not the servos, so the three horn angles are compared with the inverse model at all 28 driven poses, and each horn is driven alone by ±6° with the other two locked and compared with the forward model.

## Construction principles

From the vault notes of 2026-12-05 (`05-Wiki/research/2026-12-05-construction-principles-hub.md`, `-catalogue`, `-exact-constraint-and-kinematic-couplings`, `-flexure-design`, `-force-flow-and-force-loops`, `-wim-van-der-hoek-and-dutch-precision-school`).

**For all three**

- *Flexures instead of pins:* not for these joints. PETG allows σ/E ≈ 0.026; the notes' notch-hinge example gives about 8.5° at datasheet strength and 2.6° at a fatigue allowable, and large folds live under a thousand cycles. A 90° joint is out, and ±20° of sway is too. TPU would bend that far but has no off-axis stiffness and would sit in the position path. All joints stay pins.
- *Play versus preload:* every joint is a printed pin with 0.15 play per side, so force reversals cross a dead band (the lost-motion row above). The notes' answer is a light preload so a joint never leaves one side of its clearance. Not modelled; planned for the print stage as one elastic on the back of the finger (it loads MCP, PIP and DIP chains in the extension direction).
- *Planar loops and layers:* each planar four-bar is exactly constrained in its plane but over-constrained out of plane (Grübler: −2 in space). The pin play releases that, as in v3. All link forces lie in the layer plane of flat-printed parts.
- *Double shear:* joints are v3's twin tongues on two stub pins.

**A: coaxial rocker**

- *Applies:* the sway journal has its own bearing in the tower, so the sway servo's shaft carries torque only; the Ø4.1 spline bore is the floating side of the coupling. Yoke on two bearings 40 mm apart.
- *Changed because of the notes:* the rocker is a gear on one cheek side and a disc on the other, tied by the B0 pin, so the link is held in double shear and the gear load is not on a cantilever.
- *Violations:* longest force loop of the three for the curl (tip → DIP link → middle → link → rocker → gear mesh → servo → yoke → two sway bearings → frame). A gear mesh in a position path adds backlash that preload does not remove without a second gear. The transmission ratio is 1:1, so the stiffness is not reduced by a ratio, but the 183° stroke uses the servo's resolution twice. The MCP and curl servos both hang on the −Y side of the yoke (asymmetric load on the sway bearings).

**B: servo in the proximal**

- *Applies:* shortest curl force loop (tip → middle → one link → horn → servo → proximal), closed inside the proximal. No compensation, so no added error from a second servo. Only two pin joints between servo and PIP.
- *Changed because of the notes:* the servo is seated on its tabs at the proximal's centre plane (load path through the middle of the section, not through a side wall); the proximal around it is a closed box except the open back.
- *Violations:* horn, link and ear sit outside the finger on +Y in single shear (pins bend); the open-backed pocket is an open section, weak in torsion (the notes: closed vs slit section differ by 3 (r/t)²): a snap-on back cover would close it. Moving mass at 20 to 45 mm from the MCP.

**C: differential**

- *Applies:* both knuckle axes cross at one point; the lugs lie on the sway axis and all rods come from behind-below at about 45°, so each rod keeps cos ≥ 0.64 of its force over the whole range. Sway pivots at the front and the rear of the ring (37 mm apart).
- *Changed because of the notes:* (1) the rods turn **and slide** on straight horn pins (0.8 / 2.1 mm float) and have hourglass bores at the finger end: the float releases the out-of-plane over-constraint instead of forcing it into the pins; (2) the curl servo sits outside the −Y rod's plane and drives a jackshaft carried by a frame post next to its arm, so the servo shaft sees torque and not the rod's bending; (3) the crank is two plates round the rod with collars, the rod centred between them; its pivot is two stub pins so nothing crosses the rod's sweep.
- *Violations:* longest series chain to the PIP (rod, crank, dorsal link: five joints, 12° of lost motion). Lug pins stand 1.8 mm free between arm and rod (bending). The curl rod's transmission to the crank depends on the MCP (it must: the rod turns 90° relative to the proximal), down to 0.26. Stiffness of a transmission falls with the square of such a ratio.

## Found while building

- A and B: the sway axis cannot be raised to the MCP: its palm bearing has to stay below the flexed finger.
- C: a curl rod on the sway plane crosses the front sway pivot's bar when the finger flexes. The rod direction (145° instead of 128°) and the crank's zero position were turned together until the rod passes between the front and rear bars at every pose; the bars were slimmed and the rod narrowed to 3.6.
- C: the curl servo's case top first crossed the −Y knuckle rod, so the servo moved outside that rod's plane. Corner poses alone cannot show a crossing that exists only mid-stroke, so three mid-range poses were added to the verifier for all concepts.
- C: with ball joints at both rod ends the solver may spin a flat rod about its own line; a cylindrical joint at the horn pin (what the straight pin really is) makes the pose definite.

## Recommendation

**B first.** It is the only one with no coupling to compensate, has the fewest parts, the shortest force loop and the least lost motion at the PIP (3.6° against 8.2° and 12.2°). Its costs are a wider proximal (about 28 mm at the servo against 18) and a servo cable across the knuckle.

**A second**, if the slim v3 finger matters more than accuracy: same base as B, so both can share frame, yoke and sway drive, and the choice can be made after printing one of each proximal.

**C is not recommended at this size.** It is the only one whose sway stays a side swing when the finger is flexed, but it needs 35 parts, is 84 mm wide for one finger, and its curl path is the weakest of the three. It would make sense with ball-bearing rod ends and a wider hand, not as a fully printed single finger.

## Not checked

- Nothing is printed. No print orientation study, no slicing, no overhang or slender-feature check (the frame floors overhang the dovetail head with flat undersides; A / B's +Y yoke cheek is a cantilever).
- Physical stops are not designed: ranges are joint limits only. No `joint.find_limits` contact ranges.
- Gears in A are plain cylinders at pitch diameter − 0.05 (no teeth, no mesh check); `joint.gear` couples them.
- Assembly paths (servo slide-in, pin order), cables, screws for the servo tabs, the baseplate's lock screw and board bosses under the wider frames.
- Tip forces and lost motion are from the analytic model (stall torque, rigid parts, 0.3 mm play per joint), not measured.
- Clearances were checked at 12 poses, not as continuous sweeps; the vendor STEPs were left out of sweeps and checked by interference at those poses.
- C's rods are modelled as sliding on their horn pins; a rod that tilts instead was not modelled.
- Built with `solidcraft-cli` 0.55.0 (the repo's `CLAUDE.md` / `TOOLS.md` still pin 0.52.0).
