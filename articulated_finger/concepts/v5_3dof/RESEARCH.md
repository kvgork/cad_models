# v5 (3 motions): research and design brief

Research phase only (2026-12-05). No CAD, no part numbers, nothing built. Everything here is a draft for the concept phase.

**User request (2026-12-05):** "I want another separate try at a robotic finger, first do research on hand anatomy to get it completely good, use the lessons of the previous versions. I want to be able to move the finger three ways, rotate the finger at the base of the hand, close the finger, and sway the finger side to side."

**User clarification (2026-12-05):** "rotation means moving the finger into the palm without it curling up. this is only a rotation of about 90 degrees". So: rotate = knuckle (MCP) flexion of the straight finger, close = PIP + DIP curl, sway = MCP side to side.

**Full anatomy and prior-art note (with sources):** `/home/koen/Documents/Vaults/Local/05-Wiki/research/2026-12-05-human-finger-anatomy-for-3dof-robotic-finger.md`

Frame used below (as v1 to v4): Z up along the straight finger, X = back of the finger (+) / palm (−), Y = across the finger. The flexion axes run along Y, the sway (wave) axis along X, a twist of the finger would be about Z.

## A. Anatomy in short

| Topic | Finding | Evidence |
|---|---|---|
| Active motions of a finger | Three: knuckle (MCP) flexion, knuckle sway, and the curl of the two outer joints (PIP + DIP, coupled). The knuckle flexes independently of the curl (flat pinch vs hook). | textbook anatomy; robot hands that copy the finger with 3 actuators (Shadow, DLR Hand II, ILDA) use this set |
| Twist about the finger's own axis | **Not an active human motion.** Passive only at the MCP (large in 100 subjects, more supination than pronation); nearly absent under muscle load. | Krishnan & Chipchase 1997 (abstract; degree values not obtained); Cooney 1981 |
| Rotation "at the base of the hand" | Exists only in the palm: CMC joints of ring and little finger flex about 20° / 27° and twist about 27° / 22° (palm cupping). Index and middle CMC are nearly rigid (flex 11° / 7°, twist 5°). Plus the thumb base. | El-Shennawy 2001 (abstract; per-joint mapping needs the full text) |
| Segment lengths (bone, X-ray, 66 adults) | Index 39.8 / 22.4 / 15.8 mm, middle 44.6 / 26.3 / 17.4 mm, + about 4 mm soft tip. Metacarpal 68 / 65 mm. | Buryanov & Kotiuk 2010, Table I (read from the PDF) |
| Our finger | 45 / 25 / 22 = 92 mm is a **middle finger** (44.6 / 26.3 / 21.4 with tip). An index would be 40 / 22 / 20 = 82 mm. | same |
| MCP range | Flexion about 90° (index 86° ± 9°). Hyperextension 10° to 45° depending on source. Sway arc 25° to 30° in one source, more in others; **free when extended, nearly locked when flexed** (collateral ligaments over a cam-shaped head). | Kenhub, StatPearls (secondary); no measured sway-vs-flexion curve found |
| PIP / DIP | Hinges. PIP 0 to 100°, DIP 0 to 90° (clinical chart, from memory). Daily use: MCP 19 to 71°, PIP 23 to 87°, DIP 10 to 64°. DIP follows PIP at a slope of 0.57 to 0.77. | Bain 2015, Leijnse 1997 (in the vault hand page) |
| Who drives what | The side muscles (interossei, lumbricals) sway the finger **and** flex the knuckle: together = flex, against each other = sway. The long flexors curl PIP and DIP. | textbook |
| Moment arms | Flexors about 10 to 15 mm at the MCP, 8 to 11 at the PIP, 4 to 8 at the DIP; sway about 6 mm. v3's link pivots sit 4.7 to 5.0 mm from the joints. | Wu 2010, Franko 2011; An 1983 from memory |
| Force and speed | Index tip maximum 27.9 N toward the palm, about half sideways. Daily pinch tasks 1.4 to 31.4 N, 9 of 12 under 10.5 N. Peak joint speeds over 1000 °/s. | Valero-Cuevas 1998; Smaby (abstract); Biomimetics 2023 |
| Pads | Soft pulp backed by a rigid nail. A soft pad per phalanx matters more for grasping than a few degrees of range. | vault hand page §3.5; concept C7 |

## B. Robot prior art in short

The question for v5: a 2-DOF knuckle (flex 90° + sway) plus a separate PIP/DIP curl drive that has to get past both knuckle axes.

| Hand | Knuckle (flex + sway) | How the curl drive passes the knuckle | Coupling knuckle ↔ curl | PIP–DIP | Motors |
|---|---|---|---|---|---|
| ILDA (2021) | **two rods in parallel on a universal joint**: same direction = flex (0…90°), opposite = sway (±35°) | a third rod **inside the triangle** of the first two, to a bell crank whose pivot is on the proximal; crossed four-bar to the PIP (0…90°) | described as independent of the MCP; the three slide positions are solved together | DIP follows PIP through a second crossed four-bar | 3 per finger, fixed in the palm, ball screws; 28 to 34 N tip |
| Shadow Hand E | two serial axes, J3 −15…90°, J4 ±20° | tendons routed close to the joint centres | compensated in the controller | J1, J2 coupled, 0…90° each | forearm, tendons |
| DLR Hand II | bevel-gear differential, two motors | **PIP motor after the knuckle**, in the finger (belt 2:1; motor position from memory) | none | DIP coupled to PIP | in the finger; 30 N tip |
| LEAP / Allegro | two serial motors at the knuckle | **motors in the phalanges** | none | separate motors | in the finger |
| Pollen Amazing Hand | **two SCS0009 in parallel**, ball-joint rods: differential flex + sway | no separate curl (two phalanges) | — | — | palm |
| Inspire RH56, InMoov | flex only | one linkage / one tendon curls everything | fully coupled | linkage / tendon | palm / forearm |

Ways to get the curl past the knuckle, as seen in these hands:
1. **Motor after the knuckle** (in or on the proximal phalanx): no coupling at all; the finger gets thicker and a cable crosses the knuckle.
2. **Rod or tendon through the knuckle centre**: a line through the crossing point of both axes does not change length when the knuckle moves. A tendon can do that; a rigid rod only approximately (it needs a lever arm somewhere).
3. **Rod beside the centre, coupling accepted and compensated**: the curl input is commanded as "knuckle angle + wanted curl" (ILDA solves the three inputs together; Shadow does it for tendons).

Rejected readings of "rotate at the base" (user, 2026-12-05): a twist of the finger about its own axis (not an active human motion, only passive play at the knuckle) and palm cupping at the CMC joints (ring and little finger only). They are documented in the vault note and not used here.

## B2. AmazingHand: space-saving lessons

User, 2026-12-05: "Remember that for a hand there needs to be fingers next to each other. Check for example this design for
some nice space saving tips: https://github.com/pollen-robotics/AmazingHand". Read: the repository's README, the overview and
3D-printing PDFs, the MuJoCo model (`Demo/AHSimulation/.../AH_Right/mjcf/robot.xml`: joint axes, ranges and body positions)
and the bounding boxes of its STLs. Downloaded to a scratch folder only, nothing executed, nothing kept in this repository.
Numbers marked *measured* come from the MJCF / STL files, the rest from the documents.

| Topic | AmazingHand | Use for v5 |
|---|---|---|
| Layout | 4 identical fingers (3 + thumb, the thumb is the same module turned), 8 DOF, 2 phalanges each, 2 × SCS0009 per finger **inside the palm**, none in the forearm. 400 g, about 105 wide × 195 tall. | Same servo, same "all actuators under the finger" idea. We add a third servo and a third phalanx. |
| Finger pitch | *Measured* 32.8 and 32.2 mm between finger bases, the outer fingers fanned 6° and 13.5°. Palm plate 92.8 × 90 × 28 for three fingers. The README says a fifth finger "will increase overall width". | AmazingHand is **not** at human pitch (about 21 to 22 mm): its lane is set by two servos side by side. A human-pitch lane needs the servos in single file. |
| Servo packing | Both servos of a finger stand on edge, **output axes along the palm normal**, side by side on their thin sides: axes 12.1 mm apart (*measured*), 24.2 mm for the pair. The knuckle is 32.4 mm above the servo axes. | Taken: servos on edge with the output along the palm normal, so a lane only has to hold the 12.1 mm thickness. Changed: three servos in single file along the palm instead of a pair, which makes the palm long (112 mm below the knuckle) instead of wide. |
| Parallel (differential) knuckle | Each horn carries a ball 5 mm from its axis; an M2 rod with ball joints (33 mm ball to ball) goes up to a lug on the proximal, ±8.05 mm from the finger axis and 6.2 mm on the palm side of the flexion axis (*measured*). Same direction = flex (86°), opposite = sway (±20°). Both servos work together on flexion. | Taken as it is (lugs ±8.3, 7.5 from the axis, horn radius 9.8 because our finger is longer and must reach 90°). The horns turn in planes parallel to the lane, so their sweep costs no width. |
| Gimbal order | Sway first: a small block (10 × 11.9 × 22.5) turns on a shaft along the palm normal that enters the frame **from behind**; the flexion pin sits in that block. No bearing on the palm side. | Taken: a fork on a journal behind the knuckle (two lands 14 mm apart) keeps the lane free of side bearings (the first concept C had a ring and cheeks: 46 mm wide). Cost, also in AmazingHand: with the finger flexed 90° "sway" is a twist of the finger. |
| Second phalanx | Not actuated: a "transmission link" from the gimbal block to the distal couples it to the flexion (80° for 86°). | **Where we differ.** The user wants the curl independent of the knuckle, so a third input has to cross the two-axis knuckle. AmazingHand has nothing for this; v5 keeps the first concept C's answer (a rod on the sway plane to a bell crank whose rod pin sits at the knuckle centre when the finger is straight). |
| Rod ends | Bought M2 ball joints: no play to speak of, about 25° of tilt. | Ours are printed hourglass bores on straight pins (0.15 play per side): cheap but the main source of lost motion. Bought ball links are the first upgrade if the printed ones are too loose. |
| Widths | Bones 16.2 × 14.6 (proximal) and 10 × 12.75 (distal); TPU shells 23.8 and 21.5 wide; finger frames 20 wide × 8 thick. | Our 18 × 16 finger is in the same class. A soft shell must stay inside the lane too: 22 − 18 leaves 2 mm per side. |
| Printing | PLA, 0.2 mm layers, 80 to 100 % infill; supports for gimbal, link and both phalanges; 2 mm steel pins as axles. | We keep printed Ø3.1 pins for now; steel pins for the knuckle are a cheap stiffness upgrade. |

**Summary.** What saves space in AmazingHand is (1) servos on edge with the output along the palm normal, (2) two servos
sharing the knuckle through ball-ended rods, so no actuator or gear sits beside the knuckle, and (3) a sway shaft from
behind instead of side bearings. What it does not solve is human finger pitch (32 mm against 22) or an independent curl.

## C. Lessons from v1 to v4 that constrain v5

Status first: v2 was built and works. v1, v3 and v4a/b/c are CAD-checked only (**NEEDS PRINT TEST**); the v4b knuckle GRIP-0181 X1 failed in print twice. Nothing is committed. Sources: `CLAUDE.md`, the version READMEs, `concepts/README.md`.

**Size, mount, servo**

1. Finger: 18 wide (Y) × 16 thick (X), joints 45 / 25 / 22 mm apart, 92 mm from MCP to tip. Keep it: the anatomy check says it is a correct middle finger.
2. Mount: the finger base carries its own GRIP-0002 dovetail (34 → 28 wide, 6 tall, 40 long, 0.2 per side; slides in from −X, M3 thumb-screw wedge on +Y) and goes on the tester baseplates GRIP-0001 / GRIP-0069. The verifier compares the numbers with GRIP-0002's script.
3. Parts on the dovetail print dovetail down. Anything past the 28 mm head is over air: centre the dovetail under the footprint and give overhangs a 45° underside from z 6.2 (0.2 above the rails).
4. Not yet checked on the real baseplate: lock screw head and board bosses when the base is wider than the dovetail or off the slot axis. A wider v5 base makes this more urgent.
5. Servo: SCS0009 (LIB-0010), case 23.3 × 12.1 × 25.25 mm, tabs 32.5 tip to tip, 13.2 g, 300°, stall 0.226 N·m, rated 0.074 N·m. Keep 0.5 mm around the case. Tabs reach lower than the case (4.6 mm): supports stay below the tab tips.
6. Keep the servo slide-in path open (v1 to v3: slides along Y between the fork posts) and check it as a swept clearance. Every stiffening of the base was limited by this path (GRIP-0160 X2/X3).
7. Hand first: a dummy servo (envelope 0.1 per side smaller, Ø3.7 stub) and a hand lever or pad let the mechanism be tried before servos are fitted. v5 needs three hand inputs or three servos; decide early (open question 3).

**Curl mechanism**

8. v1 cord + elastic: the user does not want the tendon. Use rods and links that drive both ways.
9. v2 (built): works, but links, ears, rod and lever beside the finger got in the way of grasping. Rule since v3: nothing past the palm face or the sides at any pose; a little out the back is allowed (v3: at most 6 mm).
10. v3 layout that fits links inside an 18 mm finger: cheeks |y| 5.95…9.0, twin tongues |y| 2.95…5.65, two centre link layers (−2.65…−0.25 and 0.25…2.65), links 2.4 × 5 mm. Twin-tongue knuckles with one stub pin per side, so no joint pin crosses the centre.
11. Link pivots must sit about 5 mm from the joint they drive (in the child's tongues, or held by the parent's cheeks through an arc slot in the child's tongues). Pivots far up a phalanx have no lever arm: about 50 000 such layouts, none curled.
12. Fit each link alone with a continuous cost (`fingerlinks3.py`), then check robustness to ±0.1 mm. v3 result: horn 0 → 98.4° gives MCP 85.8°, PIP 78.7°, DIP 70.1°; worst transmission angle 36.4°.
13. Arc slots are sized from a fixed design range, not from measured stops (the slot end is the stop). Slots are the union of the link at small steps, never a hull of the end positions.
14. Thin tongue webs (1.2 to 1.5 mm between holes) are v3's known weak spot and are still unprinted. Adding a third thing through the knuckle makes them thinner.
15. Knuckle shape: round both ends with R = half the thickness about the pin, clear the child's palm side to R + gap (the crease), extension stop = spur on the tongue in a pocket of the parent, 2° past straight. Flex stops near 93° by itself.

**Second axis (v4 wave)**

16. Map what the existing drive sweeps before placing an axle. Behind v3's knuckle the horn pad (r 25), rod and MCP lever fill the centre layers from z 15 to 72: no axle on y = 0 fits there. v4a used a palm stub axle plus a rear axle behind the horn pad, on tail arms in the cheek layers.
17. v4's wave axis is at z 46.5, which is **14 mm below the MCP** (z 60.5). Anatomically the sway axis passes through the knuckle centre. v5 should move it up if the layout allows.
18. Tilting the whole drive with the finger (v4a yoke, v4c carrier) keeps curl and wave independent (0.002°). Price: the curl servo rides on the wave stage.
19. Tilting only the knuckle (v4b) makes the rod cross the wave joint. What worked in CAD: rod on the plane of the new axis (length change 2 (z_w − z_H)(z_L − z_w)(1 − cos w), even in w, under 0.25 mm; coupling 1.3° MCP instead of 4.9°), hourglass bores as ball ends (flare = worst tilt + 3°, here 21°). Cost: the rod slides along its pins (±1.25 to ±1.45 mm), unknown wear on the narrow waist, most complex parts. **Not printed yet.**
20. A single low axle (v4c) rocks: 0.15 per side over 20 mm gives about 0.9°, about 2 mm at the tip. A fixed axis needs two well-spaced bearings.
21. Stops without extra parts: a leg's foot in a window (union of its section at 1° steps), or bottom corners on flat pads. A stop plate over a handle blocks assembly from above: use an open slot.
22. A frame or arm next to a tilting part starts outside its x range (+0.4).
23. With two inputs, lock the other input in the verifier (`joint.limits` min = max), or the solver moves it. With three inputs this applies twice.
24. Coupled inputs move the finger's stops: set the driver limits to the intersection over the other inputs' ranges and verify "stopped by the finger's own stops".
25. Give every joint its real limits, or a drag in the GUI runs through the stops and reads as "broken" (v2).

**Printability**

26. From study to print kit: every piece starts on the bed plane or on a 45° underside from a supported face. v4a/v4c's first tail arms and v4b's lever hung in the air.
27. Tall slender features fail: the v4b knuckle's 3.5 × 6 handle, 30 mm tall, failed twice. List features with height / smallest width over about 5 and widen their base into space nothing sweeps.
28. Look for necks, not only islands: section the STL and check every overhanging feature has a wide connection below it (GRIP-0160 X1 0.3 mm, X2 1.1 mm, X3 solid). An underside that clears a moving part only has to clear its outline; check the real sweep before keeping a conservative cut.
29. Bambu "floating cantilever" = a flat underside carried at one end. Fix with 45° undersides or a wall to the other side.
30. Pins: Ø3.1 printed with two flats, turning holes Ø3.4 (0.15 per side), press holes Ø3.2 with a lead-in (glue if loose). Axles Ø4 in Ø4.1 press / Ø4.3 turning. Horizontal holes are teardrops; their fit is unproven.
31. Spline: bore Ø4.1 on the Ø4.0 SCS0009 spline, M2 screw into the core. Unproven grip.
32. Build order: nothing loose waits for a pin; bench sub-assemblies (a/b steps); a +Y back post blocks the horn going on (check assembly paths before adding posts).

**Process**

33. Analytic model first, generator from the model, verifier from the generator, result counts asserted, drive really happened.
34. Concept stage: massing models in `concepts/`, no part numbers, real interfaces (dovetail numbers, servo STEP), a comparison page; part numbers only for what the user picks.
35. A design change is a new version folder with new part numbers; earlier versions stay untouched. Re-read `PARTS.md` right before allocating.

## D. Design brief

### D1. The three motions (user, 2026-12-05)

"Rotation means moving the finger into the palm without it curling up. This is only a rotation of about 90 degrees."

| DOF | Motion | Joint | Independent of |
|---|---|---|---|
| 1 "rotate" | the straight finger swings into the palm, about 0 … 90° | MCP flexion | the curl |
| 2 "close" | the finger curls | PIP + DIP, coupled (DIP ≈ 2/3 PIP is fine) | the MCP |
| 3 "sway" | side to side | MCP ab/adduction | — |

This is exactly the human finger's active set (part A) and what ILDA, Shadow and DLR Hand II build. v2 to v4 had DOF 1 and 2 tied together by the B0–M1 link; v5 separates them.

### D2. Requirements (draft)

| Item | Target | Why |
|---|---|---|
| Finger | 18 × 16 mm section, joints 45 / 25 / 22 mm, 92 mm | lesson 1; matches the middle finger |
| DOF 1: MCP flexion | 0° … 90°, stop about 2° past straight | user: "about 90 degrees"; human about 86° ± 9° |
| DOF 2: curl | PIP 0 … 90°, DIP ≈ 0.67 to 0.8 × PIP (0 … 60–70°), at **every** MCP angle | human functional PIP 23 to 87°, slope 0.57 to 0.77; v3's DIP link gives 70° |
| DOF 3: sway | ±20° with the knuckle straight; it may shrink at full MCP flexion (see "Sway when flexed" below) | user's v4 value; Shadow ±20°; the human joint locks in flexion |
| Sway axis position | through or close to the MCP centre | anatomy; v4 had it 14 mm lower (lesson 17) |
| **Lane (finger pitch)** | **target 22 mm, hard maximum 24 mm**: everything of one finger (servos, rods, knuckle, pin heads) inside its lane when straight, at least up to the wrist end of the palm | user 2026-12-05: "for a hand there needs to be fingers next to each other". Human hand breadth at the knuckles about 84 to 90 mm for four fingers (adult male about 90, female about 79; ANSUR-type tables, from memory) = 21 to 22 mm per finger; our 18 mm finger leaves 2 mm per side for a pad. AmazingHand: 32 to 33 mm (part B2). |
| Neighbours | a finger may sway ±20° together with its neighbours or away from them; toward a straight neighbour only until the sides meet (2.5° at pitch 22 with 18 mm fingers, 92 mm long) | geometry; in the human hand the fingers also stop each other |
| Sway when flexed | may shrink with MCP flexion (decided 2026-12-05 for the lane concept: ±20° up to MCP 20°, linear to ±10° at 90°) | the human MCP is nearly locked sideways when flexed (part A); in a sway-first gimbal sway at MCP 90° is a twist anyway |
| Independence | MCP 0 → 90° with the curl input held must change PIP by less than about 3° after compensation | "without it curling up" |
| Actuators | 3 × SCS0009 (in `base/`), hand-first option with dummies | default; see the torque check |
| Outline | nothing past the palm face or the sides of the finger above the knuckle; up to about 6 mm out the back | lesson 9 |
| Mount | GRIP-0002 dovetail on the tester baseplate | lesson 2 |
| Print | PETG, FDM rules in `CLAUDE.md`; pins as lesson 30; no supports | lessons 26 to 32 |
| Soft pads | palm faces kept free for clip-on TPU pads (concept C7) | anatomy; later step |

### D3. Torque check (hand calculation, ideal, no friction)

SCS0009: stall 0.226 N·m, rated 0.074 N·m, no-load 0.1 s / 60° = 600 °/s (listing value).

| Case | Tip force at stall | At rated torque |
|---|---|---|
| MCP alone through v3's rod (horn 10.95, lever 12.2, ratio 0.90), tip at 92 mm | 2.7 N | 0.9 N |
| PIP + DIP curl alone, 1 : 1 drive (tip moves 47 + 22 × 0.7 = 62 mm per rad) | 3.6 N | 1.2 N |
| Sway, servo direct on an axis 14 mm below the MCP (lever 106 mm) | 2.1 N | 0.7 N |
| MCP with two servos adding (differential knuckle) | 5.4 N | 1.8 N |
| For comparison: v3's coupled curl, straight finger (tip moves 109 mm per rad of horn) | 2.1 N | 0.7 N |

- Human index maximum is about 28 N; daily pinch tasks need 1.4 to 31 N. **With SCS0009 the finger is a motion demonstrator that can hold light objects (roughly 100 to 200 g in a pinch at stall, a third of that continuously), not a strong finger.** Other small-servo hands are similar (BiDexHand about 2 N).
- Speed is not a limit: a 90° stroke takes about 0.2 s without load.
- STS3215 (LIB-0009, 45.2 × 24.7 × 35 mm, 55 g): stall torque about 19.5 kg·cm at 7.4 V (**from memory, not in `base/` SOURCE.md; check the datasheet**), about 8 × the SCS0009. Its case is wider than the finger (24.7 vs 18 mm) and 4 × heavier, so it can only sit fixed in the base: that fits architecture C, not A or B.

### D4. The core problem: the curl drive has to pass the knuckle

A curl drive that starts in the base and ends at the PIP crosses the MCP flexion axis and the sway axis. Three facts decide the architecture:

1. **A rod or cord at distance $r_m$ from the MCP flexion axis** changes its free length by $\Delta l = r_m\,\theta_{MCP}$ when the knuckle flexes. At a PIP lever $r_p$ that is an unwanted curl of $\Delta\theta_{PIP} = (r_m / r_p)\,\theta_{MCP}$. Only $r_m = 0$ (through the axis) gives none.
2. **v3's own PIP link is this case with $r_m \approx r_p$:** its base pivot B0 sits 4.98 mm from the MCP axis, and the finger curls 79° when the MCP flexes 86°. To keep the finger straight while the knuckle flexes, B0 has to **turn with the proximal**, about 1 : 1.
3. **Across the sway axis** a rod on the axis plane changes length only by $2\,(z_w - z_H)(z_L - z_w)(1 - \cos w)$ (lesson 19): under 0.25 mm at ±20°, the same both ways. Sway coupling is the small problem; flexion coupling is the big one.

**Compensation, when coupling is accepted.** Command the curl servo with the knuckle angle added: $\theta_{curl\,servo} = f(\theta_{MCP}) + g(\text{curl})$, with $f$ and $g$ from the analytic model as lookup tables (the bus servos take a synchronised position write). The cost is stroke: the curl input must cover the knuckle's 90° **plus** the curl's own stroke, and a backlash or model error in one shows up in the other.

### D5. Candidate architectures

All four use v3's finger above the knuckle (twin tongues, stub pins, centre link layers, DIP link P1–D1) and v3's rod drive for the MCP unless stated.

**A. Curl rocker on the knuckle axis (rods only, coupling compensated).**
- Sway: v4a's yoke (serial), sway servo fixed on the frame, pushing the yoke's rear leg through a horn and short rod.
- MCP flexion: servo 1 on the yoke, v3's horn → rod → MCP lever.
- Curl: servo 2 on the yoke turns a small **rocker coaxial with the MCP** that carries the PIP link's base pivot B0 (today B0 is fixed in the base cheeks).
- Coupling MCP ↔ curl: full, by construction. PIP depends on (MCP angle − rocker angle). Finger straight: the rocker follows the MCP 0 … 90°. Full curl at MCP 0°: the rocker turns about 86° the other way. **Rocker stroke about 176°.**
- Compensation: software, as in D4. Mechanical help: drive the rocker from a link on the MCP lever through a small differential lever, so servo 2 only adds the curl part (to be studied).
- Coupling to sway: none (both drives tilt with the yoke; v4a measured 0.002°).
- Risks: one rod and crank cannot turn a rocker 176° (toggle beyond about 120°): needs a sector gear pair on the yoke (module ≥ 1, z ≥ 17 fits outside the finger), a two-stage linkage, or a smaller workspace (no full curl with the knuckle straight). The rocker needs a pivot at the MCP, where there is no through pin (lesson 10), and thins the tongue webs (lesson 14). Two servos on the yoke make it about 60 mm wide; the +Y side is v3's horn assembly path (lesson 32). The sway axis stays below the knuckle unless the yoke bearings move up (lessons 16, 17).
- Keeps: the slim finger (lesson 9), no ball joints.

**B. Curl servo on the proximal phalanx (no coupling).**
- Sway and MCP flexion as in A (yoke + v3 rod), or the differential of C.
- Curl: an SCS0009 rides on the back of the proximal. B0 becomes a pin on its horn; the PIP link and DIP link stay v3's. Stroke about 86°, as v3.
- Coupling MCP ↔ curl: **none**, nothing to compensate. Coupling to sway: none.
- Risks: the servo is 28.45 mm along its output axis, and that axis must lie along Y: the proximal becomes about 30 mm wide and 20 mm or more thick at the back, against lesson 9 (v2's side parts were in the way of grasping). 13 g on the moving link is no problem for the MCP servo (about 3 mN·m of 226). The bus cable crosses the knuckle and the sway axis and must flex 90°. The servo must slide out of the proximal (lesson 6).
- Keeps: v3's fitted links almost unchanged; the simplest model and verifier.

**C. Differential knuckle, all three servos fixed in the base (ILDA / Amazing Hand style).**
- Knuckle: a universal joint at the MCP centre, built as a **ring gimbal around the knuckle** (not a centre cross), so the centre link layers stay free and the sway axis goes through the knuckle, as in the hand.
- Two servos left and right behind the finger; each horn pushes a rod with ball ends to a lug on the proximal at ±Y. Same direction = flexion (torques add: about 5 N at the tip), opposite = sway.
- Curl: the third servo's rod runs **between the two knuckle rods, on the sway axis plane (y = 0)**, to a bell crank or to the MCP-coaxial rocker of A (ILDA's layout).
- Coupling MCP ↔ curl: as A if it ends on a rocker (full, compensated in software, same stroke problem); less if the bell crank's pivot sits on the proximal and the rod's upper ball end is placed close to the flexion axis ($r_m$ small, D4 fact 1). Coupling to sway: the small even term of D4 fact 3. Sway range shrinks as the knuckle flexes, depending on the lug geometry.
- Compensation: one three-input model solved together (two knuckle servos + curl), as ILDA does.
- Risks: six printed ball ends of the v4b hourglass type, which is still unprinted and has ±1.3 mm slide play (lesson 19), or bought M2 ball-joint rods as Pollen uses. A new spatial model and a three-input verifier (lessons 23, 24). The gimbal ring adds width at the knuckle.
- Keeps: nothing rides on anything; the path to a real hand and to stronger servos.

**D. Cord through the knuckle centre (reference only).**
- A pull cord (plus return elastic or a second cord) for the curl, guided through the crossing point of the flexion and sway axes. $r_m = 0$ for both axes: no coupling and no compensation.
- Rejected as the main route: the user did not want the tendon finger (lesson 8), and a cord needs tensioning and a return. Listed because it is the textbook way to decouple, and a cord could replace only the curl rod in A or C if the rod solutions fail.

**Ranking**

| Rank | Architecture | MCP ↔ curl coupling | Why this rank |
|---|---|---|---|
| 1 | **A. Curl rocker on the knuckle axis** | full, compensated in software; rocker stroke about 176° | Keeps the slim v3 finger and uses only proven building blocks (v4a yoke, v3 rod and links). One hard new item: turning the rocker far enough. |
| 2 | **B. Curl servo on the proximal** | none | Fewest unknowns in the mechanism and the control; the price is a 30 mm wide proximal, which the user disliked in v2. Good fallback, and a quick way to try the three motions. |
| 3 | **C. Differential knuckle, fixed servos** | full or reduced, solved as one model | Closest to the hand and the only one that scales to a palm and to stronger servos. Highest print and modelling risk; wait for the v4b ball-end rod print result. |
| 4 | **D. Cord through the centre** | none | Decouples perfectly but is the drive the user rejected. |

Suggested concept phase (lesson 34): first a 2-D model of A's rocker drive (stroke, transmission angle, compensation table) to see whether it closes; then massing models of A, B and C on the real dovetail and servo STEPs with a comparison page; then the user picks.

### D5b. After the first concept round (2026-12-05)

A, B and C were built as massing models (kept in `_superseded/` and `_rejected/`). The user rejected B and added the
requirement that fingers stand next to each other (lane, D2). Checked against a 22 mm lane:

| Architecture | Narrowest possible lane | Why |
|---|---|---|
| A. Curl rocker on the knuckle axis | about 36 mm | the rocker's 183° needs a gear stage, so a servo axis parallel to the MCP axis: 28.45 mm of servo across the lane; MCP and curl servos ride on the swaying yoke |
| B. Curl servo on the proximal | about 36 mm | the same 28.45 mm, inside the finger |
| C. Differential, ring gimbal | 46 mm at the knuckle | ring and base cheeks beside the knuckle, servos beside each other |
| **C2. Differential, servos in single file (AmazingHand packing, part B2)** | **21.5 mm** | servos on edge with the output along the palm normal, fork on a journal behind the knuckle, all rods in the lane's plane |

C2 is the model in `cad/`; its numbers and checks are in `README.md`. New facts found while building it:

1. **A rod that crosses a swaying knuckle needs a wedge of ± the sway angle** wherever it passes parts that sway (crank
   plates, root arms, lug pins). The wedge grows with the depth the rod runs through the knuckle, so the sway that fits
   falls with MCP flexion and curl: ±20° up to MCP 20°, ±8° at MCP 90° in a 22 mm lane.
2. **Width is paid in palm length:** three SCS0009 in single file put the lowest output axis 88 mm below the knuckle
   (palm 118.5 mm), with knuckle rods of 88 and 55 mm that only work in tension when printed.
3. **Between neighbours the knuckle is the widest place** (lug pin heads at ±10.75), not the finger (±9).

### D5c. Second feedback: palm height before pitch (2026-12-05)

User on C2: "You can leave some space between the fingers, so place some servos next to each other? the palm is now too high".

- Packing study (`fingerv5.packing_study()`, table in `README.md`): palm height is set by the number of servos standing above each other: three 118.5, two 85.5, one about 53. Pitch for those: 22, 28 (brick) or 33 (AmazingHand pair + third on top), 35 to 40.
- Chosen: **two columns as bricks, pitch 28, palm 85.5 (C3)**. Same height as AmazingHand's pair layout with a third servo, 5 mm less pitch, and under AmazingHand's own 32 mm. One servo high would put a four-finger hand at 140 to 160 mm.
- Price found in the model: curl horn radius 6.5 instead of 4 (servo 6.2 off the sway plane), curl tip force 1.6 to 1.9 N instead of 3.1 to 3.3; knuckle rods lean 5 to 9° across the lane.
- Gain: rods 55 / 39 instead of 88 / 55 (buckling estimate about 22 N instead of 9 N; stall push 23 N), 10 mm between fingers, sway toward a straight neighbour 6.3° instead of 2.5°.
- C3 passes the same 17 checks as C2, hand of three at pitch 28 included.

### D6. Open questions for the user

1. Keep the 92 mm middle-finger size, or make an index (82 mm)?
2. Three servos from the start, or hand levers first as in v2 to v4?
3. Is about 2 to 3 N at the fingertip (SCS0009) enough for this try, or is force a goal (then STS3215, fixed in the base, architecture C)?
4. May the sway shrink when the knuckle is fully flexed (as in the human hand), or must ±20° hold at every flexion? *(C2 assumes it may: ±8° at MCP 90°.)*
5. May servos ride on moving parts (yoke, proximal), or must all three sit fixed in the base, as they would in a palm? Is a multi-finger hand the goal (then about 22 mm pitch per finger matters)? *(Answered 2026-12-05: yes, fingers next to each other.)*
6. Is a wider or thicker proximal acceptable (architecture B), or does v3's rule "nothing beside the finger" stand?
7. Still fully printed, or are bought parts allowed (M2 ball-joint rods, steel pins, small bearings)?
8. Is software compensation between the knuckle and the curl acceptable, or must the two be independent mechanically (matters for hand-lever operation: with A, one lever alone would also curl the finger)?
9. Which of v3 / v4a / v4b / v4c have been printed since, and how did they do? The yoke and the ball-end rod are building blocks v5 would reuse.
10. Should v5 carry the clip-on TPU pad interface (C7) from the start?

## Not checked in this research

- Degree values for passive MCP twist and the exact per-joint CMC ranges (full papers not reachable).
- Sway range against flexion angle in people (no measured curve found).
- STS3215 torque (from memory).
- Hand breadth per finger (21 to 22 mm) is from memory of anthropometric tables; no source was read for it.
- AmazingHand: numbers marked *measured* were read from its MuJoCo model and STL bounding boxes, not from its STEP assembly; its build was not reproduced. The "about 36 mm" lanes for A and B in D5b are estimates (servo length + walls), not models.
- All architecture statements are reasoning from the earlier versions' READMEs; no geometry was drawn or solved. The 176° rocker stroke in A comes from v3's motion table (MCP 86° ↔ PIP 79°), not from a new model.
- ILDA's claim that its PIP input is independent of the MCP was read from a summary of the paper, not checked on its kinematics.
