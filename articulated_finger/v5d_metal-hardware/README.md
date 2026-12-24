# v5d: the v5b finger with metal hardware (GRIP-9031)

The print kit of the [v5m concept](../concepts/v5_materials/README.md): the working v5b X2 finger (user 2026-12-12: "I assembled the v5b and it is good!") with **steel dowels at every pin joint and bought M2 ball joints on threaded rod** in place of the printed rods, plus the user's choice for the sway joint (2026-12-14, asked "where is the shaft used? ... can that be turned in a printed part?", answered "yes go for A"): **option A, v5b's printed Ø8 journal on the fork + pressed cap GRIP-0204**, so the concept's Ø6 shaft, two igus bushings, clamp collar and its screw are gone. The fork is GRIP-0203 X3's shape (bigger elephant-foot chamfers, user 2026-12-14: the X2 "now needs to be filed down to fit").

X1 kit, CAD-checked, **not printed: NEEDS PRINT TEST on every metal fit, every tapped hole, the ball joints and the brake.** The fit coupons GRIP-0227 … 0235 ([fit_coupons/v1](../../fit_coupons/v1_metal-hardware/README.md)) are not measured yet: print and measure them first, then fix the drawn sizes in the generator.

- Generator `tools/gen_v5d.py` (drives `gen_v5.build('b')` with `gen_v5m.py`'s hardware hooks, patched during the build and restored after: v5b, v5m and the other scripts regenerate byte-identical), relief data `tools/v5d_reliefs.json`.
- Check `python3 articulated_finger/tools/verify_v5d.py` → [cad/GRIP-9031_assy-finger-metal-hardware.verify.log](cad/GRIP-9031_assy-finger-metal-hardware.verify.log) (26/26 PASS).
- Collision scan with play `python3 articulated_finger/tools/scan_v5d.py` → [cad/GRIP-9031_assy-finger-metal-hardware.scan.verify.log](cad/GRIP-9031_assy-finger-metal-hardware.scan.verify.log).
- Pictures `tools/build_guide_v5d.py`, plate support settings `tools/plate_settings_v5d.py`.

## What changed against v5b X2

Kinematics, stops, frame, brake and levers are v5b's. Every change comes from the bought hardware (concept v5m, same lane model `gen_v5m.M`) or the sway choice:

| Area | v5b X2 (printed) | v5d |
|---|---|---|
| Plain pins | 12 printed pins with 2 flats | 13 steel dowels (ISO 8734 m6): PIP / DIP 4 × Ø3 × 6, M1 / D1 2 × Ø3 × 10, P1 Ø3 × 16 (was × 18, not in stock; 2026-12-19), B Ø3 × 8, E Ø2 × 8 (cut from an in-stock Ø2 × 12, see below), Q 2 × Ø3 × 4 stubs (the through-axle GRIP-0225 would cross the curl rod's E socket at MCP 89.5 / PIP 90), MCP 2 × Ø3 × 4 |
| Press / turning holes | printed-pin fits | **press Ø3.1** (pin + 0.1), **turning Ø3.02 = print, then ream Ø3.0 H7** and run the pin in, E Ø2.1 press |
| Rods | GRIP-0208 / 0209 / 0210 printed bars with ball eyes | M2 threaded rod + 2 M2 L19 ball joints each, length set on the threads ([Rod zeroing](#rod-zeroing-length-set-by-the-threads)) |
| Headed pins (lugs, horns) | GRIP-0213 × 2, GRIP-0215 × 3 | ball studs: the joint's Ø5 ball on an M2 × 8 button screw into M2 tapped in the print (Ø1.6 drill), an M2 washer under the 2 lug screws |
| MCP pins | GRIP-0237, glued in the arm, turning in the cheek | Ø3 × 4 dowels **pressed and glued in the fork cheek** (Ø3.1, 0.25 proud of its outer face), **turning in the proximal's arm** (Ø3.02): the inner end where v5b's ends would touch the E socket at sway 20 / MCP 20 / PIP 90. Thrust rings Ø5 × 0.15 on the arms kept |
| Sway joint | Ø8 journal with flats on the fork, cap GRIP-0204 | **the same** (option A): fork GRIP-0275 has GRIP-0203 X3's journal and bed-edge chamfers, cap GRIP-0204 is v5b's part |
| Fork cheeks | lip under each lobe = MCP flexion stop at 90° | lip removed and lobes narrowed (the lug balls sit where the stop was), cheek palm side cut flat at x −2.8 for the socket shanks. **No printed flexion stop** ([open decision](#open-user-decision-mcp-flexion-stop)) |
| Hand shafts | GRIP-0221 X2 / 0222 X2 / 0223, K pin holes | GRIP-0276 / 0277 / 0278: M2 taps for the ball studs at v5m's horn positions (knuckle balls 2.95 in front of the arm; **K1 on a Ø3.4 boss 2.2 proud (3.1 past the set-back arm front)** (v5m: Ø6; smaller so the curl horn's K2 stud screw stays ≥ 0.5 from it with play, plus a flat on its root side) so its socket clears rod 0's and the curl stud's screw); a Ø1.9 pilot in each square end for the lever screw |
| Levers | pressed on the square 7 | v5b's GRIP-0224 × 2 / GRIP-0236 unchanged, plus a PT 2.5 × 6 screw + DIN 9021 washer in each shaft end so they cannot walk off |
| Lugs | printed pin square to the arm | ball-stud axes tilted about X (−6.5° / −9.5°) so the ball swing at sway ±20 is shared by both ends; lug balls at y ±9.1 (v5b 8.5) |
| Clearance | – | proximal outer wall cut Ø8.6 round each lug ball, M1 notch for a round dowel (insert M1 at PIP 35), Q access holes Ø3.4 in the walls, dorsal link cut round the E socket, plus 11 scanned relief prisms (0.25 clear of every touch at 3 pose grids, `gen_v5d.py --scan-reliefs`) and one print relief (below) |
| Bed edges | – | 0.3 × 45° lead-ins on every fit hole that opens on a bed face (crank plates E / B / Q, link holes B / M1 / P1 / D1, hand-shaft stud taps) |

**Print relief (v5d only):** the scanned relief that clears the long rod's top socket cut the −Y arm's MCP lobe back to x −2.75 above z 59.0, which left the lobe's lower arc hanging under it with nothing below when the proximal prints on its palm (`tools/islands.py`: one island at 4.6 above the bed; Bambu "floating regions"). `GRIP-0268_…_print_relief_n` cuts the lobe to the same x from the arc down to the MCP height: more clearance only, MCP bore wall ≥ 1.2.

### Part numbers

New numbers for every printed part whose fit differs from v5b X2 (dowel holes, taps, reliefs); v5b's parts that fit unchanged keep theirs, and verify_v5d proves their STLs byte-identical to v5b's exports.

| v5b X2 | v5d | Why new |
|---|---|---|
| GRIP-0238 proximal | GRIP-0268 phalanx-proximal-dowel | dowel holes (P1 / PIP turn, Q press, MCP turn), M2 lug taps, reliefs |
| GRIP-0201 middle | GRIP-0269 phalanx-middle-dowel | PIP press, M1 press |
| GRIP-0202 distal | GRIP-0270 phalanx-distal-dowel | DIP press, D1 press |
| GRIP-0165 DIP link | GRIP-0271 link-dip-inner-dowel | P1 / D1 turning holes Ø3.02 |
| GRIP-0207 dorsal link | GRIP-0272 link-dorsal-curl-dowel | B / M1 turning, E-socket cut |
| GRIP-0205 X2 crank plate UP1 | GRIP-0273 crank-plate-curl-up1-dowel | E Ø2.1, B press, Q turning, reliefs |
| GRIP-0206 crank plate UP2 | GRIP-0274 crank-plate-curl-up2-dowel | as 0273 |
| GRIP-0203 X3 fork | GRIP-0275 fork-sway-knuckle-dowel | MCP holes Ø3.1 press + glue, lips off, cheek flats (journal = X3) |
| GRIP-0221 X2 low hand shaft | GRIP-0276 crankshaft-knuckle-low-stud | M2 stud tap, lever screw pilot |
| GRIP-0222 X2 high hand shaft | GRIP-0277 crankshaft-knuckle-high-stud | M2 stud tap on the K1 boss (Ø3.4, K2 clearance flat), lever screw pilot, reliefs, play reliefs |
| GRIP-0223 curl hand shaft | GRIP-0278 crankshaft-curl-stud | M2 stud tap, lever screw pilot |
| GRIP-0220, 0204, 0224, 0236 | same | unchanged (frame, cap, levers) |

Dropped: all printed pins (0169, 0170, 0171, 0212, 0213, 0215, 0225, 0237) and rods (0208, 0209, 0210).

## Spec

| Item | Value |
|---|---|
| Finger, joints, ranges | v5b's: MCP −2 … 90°, sway ±20° (fork on the frame's pads; envelope ±20 to MCP 20, ±15.7 at 45, ±8.1 at 89.5), PIP −2 … 92.8 (crank −1.72 … 59.47), DIP follows; differential knuckle from hand shafts 0 / 1, curl from shaft 2 |
| Rods (ball centre to ball centre) | knuckle 0: 55.21, knuckle 1: 38.90, curl: 26.57 (v5b 55.16 / 38.73 / 26.50 between eye pins; ball centres moved for the bought sockets) |
| Ball joint swing | worst 22.2° (curl rod at sway +19) against a joint limit of 25.9° that is **from the listing, UNVERIFIED** |
| Fits | dowel press Ø3.1, turning Ø3.02 (ream H7), E Ø2.1; M2 taps Ø1.6 (engagement 1.76 in the lugs: the weak point; 1.95 / 1.84 / 1.95 in the horn studs K0 / K1 / K2); PT 2.5 pilots Ø1.9 (5.15 engagement); journal Ø8 in Ø8.2 (v5b) |
| Envelope | as v5b: x −10.3 … 44.8, y ±36 (lever pads), z −30.5 … 152.5 |
| Printed | 16 prints from 15 STLs, ~58 g PETG (~59 g PLA) |

## Checks (`python3 articulated_finger/tools/verify_v5d.py`, 26/26 PASS)

verify_v5m's checks on the v5d build (joints solve, every drive matches the analytic model, ranges to first contact, 62 bodies (printed + bought) without overlap at 16 poses, brake lens, thread engagement of 14 threaded stacks, 13 dowel seats read their drawn fit, ball-joint swing, dowel insertion paths, hardware counts), plus v5d's: 15 parts exported; frame / cap / levers byte-identical to v5b's; no layer islands in any part in its print direction; fork journal bed-edge gaps; `fasteners.json` == the assembly's bought parts. The full table is the log.

| Check (short) | Result |
|---|---|
| MCP / crank / sway ranges | MCP −1.94 … 90 free (no flexion stop, below), crank −1.72 … 59.47, sway stop ±20 on the frame pads |
| 62 bodies at 16 poses, exact interference | no overlap; closest 0.05 (lever V1 to the high hand shaft at sway 15.7 / MCP 45 / PIP 90); at one pose (sway −19 / MCP 20 / PIP 90) the kernel could not intersect the MCP dowel p in its Ø3.02 turning bore of the proximal: accepted as the designed seat only because the gap it reports is the drawn 0.01 turn fit (listed in the log) |
| threaded stacks | lug studs 1.74 / 1.76 mm in Ø1.6 (≥ 1.5), horn studs K0 / K1 / K2 1.95 / 1.84 / 1.95, lever PT screws 5.15, rods 5.99 / 5.95 / 4.47 in their sockets |
| ball joint swing | ≤ 22.2° at 25 poses (spec 25.9°, UNVERIFIED) |
| fork journal bed edge (X3 chamfers) | gap to the frame bore 0.369 / 0.260 / 0.104 / 0.095 in the 0.2 mm bands below the bed face |
| frame, cap, levers | STL byte-identical to v5b's |
| layer islands | none in 15 parts (after the proximal print relief) |

**Play reliefs (2026-12-14/15):** the first full scan found overlaps that only appear with the hand shafts at the ends of their play (up to 0.074 mm: rod 0's lock nut, socket and rod on the high hand shaft GRIP-0277's arm front, the curl socket and nut 2a on the proximal GRIP-0268, the curl socket on crank plate GRIP-0273), and the curl horn's K2 stud screw came within 0 of the K1 boss (inputs must stay ≥ 0.5 apart after play). Fixes: `scan_v5d.py --play-reliefs` takes, at every overlapping pose, the points of either part inside the other (winding number) into `tools/v5d_play_reliefs.json`; `gen_v5d.play_reliefs` cuts them 0.25 clear, clustered per (printed, bought) pair, kept apart from the drawn-pose reliefs (shallow pockets ≤ 1.0 deep in 0277's arm front, ≤ 0.5 in 0268 / 0273). The K1 boss went from Ø6 to **Ø3.4** (still carries the ball's Ø2.8 collar; 0.9 wall round the Ø1.6 tap) with a **flat on its root side** toward the K2 screw tip (chord 1.45 from the boss axis, x −6.9 … −5.0; wall to the tap 0.65 on the flat's centre line): Those pockets split 0277's arm front (its bed side, on tree support) into two regions, one starting as a layer island (audit --geometry), so the **arm front is set back 0.9** (x −5.2 → −4.3, past the pockets' depth: one region again) and the boss root is joined back over the recess, its tap and flat cut again. K2 screw to 0277 is now **0.547** with play (was 0.0); K1 stud engagement 1.84 mm. A relief hull around the screw's path was tried first and reached the tapped hole. Several rounds of reliefs (2026-12-14 … 15); each rescan reran only the changed parts' pairs (`--pairs-with`) after checking every other scan STL byte-identical. **NEEDS PRINT TEST:** the Ø3.4 boss with its flat (stud screw torque on 0.65–0.9 walls).

**Collision scan with play:** see the scan log (scan_v5d.py: every body of the .sc, printed and bought, 17 sway × 21 MCP × 24 crank = 8568 poses per case, case 0 drawn and 4 cases with the three hand shafts at the ends of their −0.5 / +0.1 axial play; bought parts move with the part that holds them: dowels with their press host, the MCP dowels with the fork, balls / stud screws / washers with their stud's part, each rod with its sockets and nuts).

## Rod zeroing (length set by the threads)

| Rod | Ball centres (mm) | Joints | Threaded rod, length | Thread in each socket | Gap between sockets |
|---|---|---|---|---|---|
| knuckle rod 0 (K0 to −Y lug) | 55.21 | 2 × LIB-0018 | LIB-0020 36.7 | 5.99 | 24.71 |
| knuckle rod 1 (K1 to +Y lug) | 38.90 | 2 × LIB-0018 | LIB-0021 20.3 | 5.95 | 8.40 |
| curl rod (K2 to E) | 26.57 | 2 × LIB-0019 (shank 12 long) | LIB-0022 11.5 | 4.47 | 2.57 |

1. (prepared in step 0: steps 1 to 3 are its Cut and Pre-glue items; step 4 is build step 12) Cut the rods from M2 × 300 stock to the lengths above, deburr, run a nut over each cut end. Saw the two curl-rod sockets' shanks to 12 mm from the ball centre (LIB-0019).
2. Knuckle rods: a nut on each end, then both sockets on equally (~6 mm each). Curl rod: one nut at the horn end only.
3. (prepared in step 0: its Pre-glue item) Hold the rod and turn one socket on it until the ball centres are at the distance above, then lock the nuts. Turning the rod in both sockets does not change the length: both ends are right-hand M2, so the rod screws into one socket as far as it leaves the other. Turn a socket by half turns only (0.2 mm each, M2 pitch 0.4), so its eye stays in its plane: the two eyes of a rod sit at 90° to each other (horn-end eye facing the front, −X, its stud along X; lug / E-end eye facing the side, stud along Y). Measure **over the two socket heads: centres + 7.5 = 62.71 / 46.40 / 34.07** (or across the ball collars, centres + 2.8 = 58.01 / 41.70 / 29.37). **USER CHECK:** confirm on a real ball joint (head Ø7.5 and collars Ø2.8 come from Pollen's simulation mesh, [base/m2_ball-joint/SOURCE.md](../../base/m2_ball-joint/SOURCE.md), not a vendor drawing). The curl rod's E-end socket has no room for a nut: its own self-tapped thread holds it (the socket is plastic: vault Workshop-Hardware-Stock); if it turns too easily on the rod, a small drop of gel CA on the rod thread before you screw the socket on. No Loctite: an anaerobic thread locker may not cure in a plastic thread and can craze it. **USER CHECK** the socket material and its grip on a real joint.
4. On the finger (build step 12) fine-tune with the finger straight and the levers at their straight-pose angles: take that rod's horn-end socket off (unscrew its M2 × 8 stud screw from the front, −X: ball and socket come off the arm together), slacken its lock nut, turn **the socket** on the rod by half turns (0.2 mm each, M2 pitch 0.4: about 1.1° at a 10.5 knuckle horn, 1.75° at the 6.5 curl horn), lock the nut with the eye back at 90° to the other end's eye, refit. Turning the rod itself does not change its length: both ends are right-hand thread, so it screws into one socket as far as out of the other. The curl rod can only be set at its horn end (its E end is inside the finger). 0.2 mm is the finest step, so ±0.1 is the limit, not a tolerance to chase.

## Holes and fits (all NEEDS PRINT TEST)

| What | Drawn | Note |
|---|---|---|
| Ø3 dowel press | Ø3.1 | pin + 0.1; a loose one gets thin CA; coupons GRIP-0227 … first |
| Ø3 dowel turning | Ø3.02 | print, ream Ø3.0 H7, run the pin in |
| Ø2 E dowel press | Ø2.1 | |

**Hardware in stock (2026-12-19).** The hardware delivered on 2026-12-18 has Ø3 dowels × 4 … 16 and Ø2 only × 12 (base/README.md "In stock"). Two lines changed:
- **P1: Ø3 × 16 (LIB-0033) in place of × 18 (LIB-0016).** It sits centred in the proximal's cheek holes (y ±9, cheeks 5.95 … 9.0 thick 3.05): 2.05 mm pressed into each cheek (was 3.05), both ends 1.0 under the cheek faces, still through both middle tongues (\|y\| 2.95 … 5.65) and the DIP link (y 0.25 … 2.65). No printed part changes. **NEEDS PRINT TEST** (press hold over 2.05; CA if loose).
- **E: still a Ø2 × 8 (LIB-0017 shape), made from a Ø2 × 12 (LIB-0034).** A × 12 cannot fit: E lies on the MCP axis when straight, the crank plates end at \|y\| 4.0, the proximal arms start at 4.4 and the MCP dowels end at \|y\| 4.75, so a centred × 12 (±6.0) would run 1.6 into each arm and 1.25 into each MCP dowel. Cut a × 12 to 8.0 with an abrasive cut-off disc (hardened steel: a saw will not cut it), chamfer the cut end ~0.3 and press it in cut end last. Alternative: an 8.0 piece of M2 threaded rod (LIB-0035 stock) pressed with CA (same Ø2 envelope; the ball does not turn on it). **NEEDS PRINT TEST.**
| MCP dowels | Ø3.1 in the fork cheek (press + glue), Ø3.02 in the arm (turn) | glue only on the outer (trailing) 1.5 mm of the dowel, so none reaches the arm; build step 9 |
| M2 tapped (ball studs) | Ø1.6 | drill Ø1.6, tap M2; 1.74 / 1.76 mm in the lugs (weak point), 1.95 / 1.84 / 1.95 in the horn studs K0 / K1 / K2; M2 heat-set inserts if they strip (new geometry needed) |
| PT 2.5 pilot (lever screws) | Ø1.9 | 5.15 engagement |
| Sway journal | Ø8 (flats) in Ø8.2 | v5b X3 chamfers on the bed edge |
| Square 7 levers | 7.1 | v5b press, now also screwed |

## Open user decision: MCP flexion stop

As in the concept: v5b stops flexion at 90° with the lug pin shank on a lip of the fork lobe; with the bought lug balls that lip cannot stay (the ball sits where it was). **v5d has no printed flexion stop**: the hand levers are the limit (the verifier shows the finger free to 90.5° and reports the first contact past it). Options: (a) accept it (hand-driven test finger), (b) a stop on the levers, (c) printed knuckle rods for the knuckle pair only. Built as (a), **my assumption, not a user decision**.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**16 prints from 15 STL files.** Quantities counted from the assembly `cad/GRIP-9031_assy-finger-metal-hardware.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0204_cap-journal-d8_X1.stl` | CAP, RETAINING, PRESS ON D8 JOURNAL END | PETG, FDM |
| 1 | `GRIP-0220_frame-brick-manual_X1.stl` | FRAME, 3 X D12 SHAFT BORES WITH PRINTED BRAKE SHOES, SWAY TOWER + STOP PADS, TESTER DOVETAIL, ARTICULATED FINGER V5B | PETG, FDM |
| 2 | `GRIP-0224_lever-hand-square7_X1.stl` | LEVER, HAND, 30 LONG, SQUARE 7 PRESS HOLE, THUMB PAD | PETG, FDM |
| 1 | `GRIP-0236_lever-hand-curl-hub_X1.stl` | LEVER, HAND, CURL, SQUARE 7 PRESS HOLE, D14.2 HUB SLEEVE OVER THE DRUM TO 0.5 FROM THE FRAME (CURL SHAFT RETENTION), THUMB PAD, REPLACES ONE GRIP-0224 | PETG, FDM |
| 1 | `GRIP-0268_phalanx-proximal-dowel_X1.stl` | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT FOR D3 STEEL DOWELS (PRESS 3.1 / TURN 3.02) + M2 BALL STUDS (TILTED LUG SEATS TAPPED M2), Q ACCESS 3.4, M1 NOTCH, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0269_phalanx-middle-dowel_X1.stl` | PHALANX, MIDDLE 25, AS GRIP-0201 WITH D3 STEEL DOWEL HOLES (PRESS 3.1 / TURN 3.02), ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0270_phalanx-distal-dowel_X1.stl` | PHALANX, DISTAL 22, AS GRIP-0202 WITH D3 STEEL DOWEL HOLES (PRESS 3.1), ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0271_link-dip-inner-dowel_X1.stl` | LINK, DIP, INNER, AS GRIP-0165 WITH D3 DOWEL TURNING HOLES 3.02 + BED LEAD-INS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0272_link-dorsal-curl-dowel_X1.stl` | LINK, DORSAL, AS GRIP-0207 WITH D3 DOWEL TURNING HOLES 3.02, CUT ROUND THE E BALL SOCKET, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0273_crank-plate-curl-up1-dowel_X1.stl` | PLATE, BELL CRANK, CURL, +Y SIDE (UP1), AS GRIP-0205 X2 WITH D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0274_crank-plate-curl-up2-dowel_X1.stl` | PLATE, BELL CRANK, CURL, -Y SIDE (UP2, MIRROR OF GRIP-0273), D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0275_fork-sway-knuckle-dowel_X1.stl` | FORK, SWAY, AS GRIP-0203 X3 (D8 JOURNAL, BED-EDGE CHAMFERS) WITH MCP DOWELS PRESSED + GLUED IN THE CHEEKS (3.1), NO FLEX STOP LIP, NARROW LOBES, CHEEK FLATS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0276_crankshaft-knuckle-low-stud_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (LOWER KNUCKLE INPUT), M2 TAPPED BALL STUD, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0277_crankshaft-knuckle-high-stud_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (UPPER KNUCKLE INPUT), D3.4 BOSS 2.2 PROUD WITH M2 TAPPED BALL STUD AND K2 CLEARANCE FLAT, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0278_crankshaft-curl-stud_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 6.5 (CURL INPUT), M2 TAPPED BALL STUD, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

All bought hardware, counted from the assembly (`gen_v5d.write_fasteners`, checked against the script by verify_v5d). CAD models of every item: [base/](../../base/README.md) (LIB-0011 … LIB-0025, LIB-0029, LIB-0030). Not in v5d (v5m concept only): Ø6 × 22 shaft LIB-0027, igus GFM-0608-04 bushings LIB-0026, PT 2.5 × 8 LIB-0028. Consumables: thin + gel CA glue, Loctite 222.

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
All bought hardware of v5d (counted from the assembly script, gen_v5d.write_fasteners). Buy stock, not cut lengths: one M2 x 300 threaded rod covers all three rods (cut, deburr, run a nut over each cut end). Dowel holes: press 3.1 (prints ~3.0; CA glue if loose), turning 3.02 (ream 3.0 H7 after printing, run the pin in). M2 ball studs: drill 1.6, tap M2. MCP dowels: CA glue in the fork cheek (they turn in the proximal arm). Curl rod: its E-end socket has no room for a nut and holds on its own self-tapped plastic thread (gel CA only if it turns easily; no Loctite on the plastic sockets). Fits from the concept, not printed yet: NEEDS PRINT TEST (fit coupons GRIP-0227..0235 first).

**Shopping list**

| Qty | Item |
|---|---|
| 2 | Ball joint M2 L19, shank sawn to 12 from the ball centre (LIB-0019) |
| 4 | Ball joint M2 L19, socket + D5 ball (LIB-0018) |
| 5 | Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024) |
| 1 | Dowel pin D2 x 8, hardened, m6, ISO 8734 (LIB-0017): not in stock, cut a D2 x 12 to 8.0 |
| 4 | Dowel pin D3 x 4, hardened, m6 (LIB-0011) |
| 4 | Dowel pin D3 x 6, hardened, m6, ISO 8734 style (LIB-0012) |
| 1 | Dowel pin D3 x 8, hardened, m6, ISO 8734 (LIB-0013) |
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) |
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) |
| 5 | Hex nut M2, ISO 4032 / DIN 934 (LIB-0023) |
| 3 | PT screw 2.5 x 6, pan washer head, WN 1411 (LIB-0029) |
| 1 | Threaded rod M2 x 11.5, cut from M2 x 300 stock (LIB-0022) |
| 1 | Threaded rod M2 x 20.3, cut from M2 x 300 stock (LIB-0021) |
| 1 | Threaded rod M2 x 36.7, cut from M2 x 300 stock (LIB-0020) |
| 2 | Washer M2, ISO 7089 (LIB-0025) |
| 3 | Washer M2.5 large, OD 8, DIN 9021 (LIB-0030) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 4 | Dowel pin D3 x 6, hardened, m6, ISO 8734 style (LIB-0012) | PIP / DIP stub axles: pressed in the middle (PIP) / distal (DIP) tongues 3.1, turning in the parent cheeks 3.02 (ream 3.0 H7) |
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) | M1 (middle ears, dorsal link turns) and D1 (distal, DIP link turns) |
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) | P1: through the proximal cheeks (2.05 pressed in each, ends 1.0 under the cheek faces), the DIP link turns on it |
| 4 | Dowel pin D3 x 4, hardened, m6 (LIB-0011) | Q crank pivot (2 stubs, pressed in the proximal arms, crank plates turn) + MCP (2, pressed and glued (CA) in the fork cheeks, the proximal arms turn on them) |
| 1 | Dowel pin D3 x 8, hardened, m6, ISO 8734 (LIB-0013) | B: pressed in both crank plates, the dorsal link turns on it |
| 1 | Dowel pin D2 x 8, hardened, m6, ISO 8734 (LIB-0017): not in stock, cut a D2 x 12 to 8.0 | E: pressed in both crank plates 2.1, carries the curl rod's ball. Make it from a D2 x 12 (LIB-0034, in stock): abrasive cut-off disc, then chamfer the cut end ~0.3 (no x 12 fits: E lies on the MCP axis between the MCP dowels, which start at y +-4.75; the plates end at y +-4.0). Alternative: an 8.0 piece of M2 threaded rod (LIB-0035 stock) with CA |
| 4 | Ball joint M2 L19, socket + D5 ball (LIB-0018) | knuckle rods: 2 per rod (horn end + lug end) |
| 2 | Ball joint M2 L19, shank sawn to 12 from the ball centre (LIB-0019) | curl rod: both ends (horn K2 + crank E) |
| 1 | Threaded rod M2 x 36.7, cut from M2 x 300 stock (LIB-0020) | long knuckle rod (lower horn K0 to the -Y lug) |
| 1 | Threaded rod M2 x 20.3, cut from M2 x 300 stock (LIB-0021) | short knuckle rod (upper horn K1 to the +Y lug) |
| 1 | Threaded rod M2 x 11.5, cut from M2 x 300 stock (LIB-0022) | curl rod (curl horn K2 to E) |
| 5 | Hex nut M2, ISO 4032 / DIN 934 (LIB-0023) | lock nuts on the rods: 2 per knuckle rod, 1 on the curl rod (horn end) |
| 5 | Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024) | ball studs: 2 lugs (proximal) + 3 horns (hand shafts), into M2 tapped 1.6 holes |
| 2 | Washer M2, ISO 7089 (LIB-0025) | under the 2 lug stud screw heads |
| 3 | PT screw 2.5 x 6, pan washer head, WN 1411 (LIB-0029) | levers: into the 1.9 pilot in each hand shaft's square end |
| 3 | Washer M2.5 large, OD 8, DIN 9021 (LIB-0030) | levers: under each lever screw head |
<!-- fasteners:end -->

## Print plates

All in `exports/plates/` (X2D, Textured PEI), orientation from `print_orient.json` (load direction for each part noted there):
- `GRIP-9031_assy-finger-metal-hardware_plate1-petg_X1.3mf`: the whole kit, 16 parts, PETG HF, **~58 g, ~135 min** (sliced 2026-12-16; see support note below).
- `GRIP-9031_assy-finger-metal-hardware_test_plate1-pla_X1.3mf`: the same 16 parts in PLA Basic for the test print (the user prints test bodies in PLA), **~59 g, ~125 min** (sliced 2026-12-16; see support note below). There are no printed pins in v5d, so no PETG pin plate.
- **Support on one part only:** GRIP-0277 (high knuckle hand shaft) stands on its arm front like every hand shaft (drum round, no support), but its K1 stud boss stands 3.1 proud of the set-back arm front, so the arm floats 3.1 above the bed. `tools/plate_settings_v5d.py` (run after `tools/plates.py`) gives that object tree support from the build plate in both projects (per-object setting, checked in the written 3MF); everything else prints without support. Clean the support off the arm's front face; the face only has to clear the rods (≥ 0.17).
- Hand shafts stand 45 mm tall: keep the slicer's brim on them.

## Build plan

Sorting sheet with 1:1 outlines of the printed parts: [docs/GRIP-9031_assy-finger-metal-hardware_sort-sheet_A4.pdf](docs/GRIP-9031_assy-finger-metal-hardware_sort-sheet_A4.pdf). All preparation (reaming the Ø3.02 turning holes, tapping the five M2 stud holes, cutting the E dowel and the rods, test-fitting every press hole) is **step 0** below; the verify log's dowel-seat check lists each dowel's press and turning host.

[![Sorting sheet](docs/GRIP-9031_assy-finger-metal-hardware_sort-sheet_A4_p1.png)](docs/GRIP-9031_assy-finger-metal-hardware_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 %).*

**Directions** (every picture shows them in its bottom-left corner): **+Z** up toward the fingertip; **−X** the palm side, the front of the frame where the shaft arms and the rods are; **+X** the back, where the levers are; **±Y** the two sides (lowest and top shaft on +Y, middle on −Y).

Each picture colours the parts that step adds and names them on the right; arrows show which way a part is pushed; grey parts are already in place.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do all of this to the loose parts before step 0b, so the build never stops for a reamer, a tap, a cut or glue, and a part that fails its check shows up now. Every fit here is drawn, not printed: **NEEDS PRINT TEST** (fit coupons GRIP-0227 … 0235 first). No dowel can be pressed in beforehand: each one passes through the part it turns in, so the press fits are only started 1 mm and pulled out again. The picture colours 8 of the parts with reaming, tapping or fit work (the most it shows); the checklist below is the full list.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Needle files: bed-edge lips on fit faces (never on a drum or brake face); Hand reamer Ø3.0 H7 + tap wrench (NOT confirmed in stock: base/README.md says not stated; ask or buy before the build. Without it the Ø3.02 turning holes stay as printed, about 2.9, and bind; NEEDS PRINT TEST with fit coupon GRIP-0228. If a dowel binds in a reamed hole: open it by hand with a Ø3.05 drill (coupon GRIP-0228 decides; USER CHECK)): the dowel turning holes; M2 tap + tap wrench (base/README.md In stock: yes): the five ball-stud holes; Ø1.6 drill bit in a pin vise (by hand) (not in the base/README.md stock list; which tap drills came with the taps is not stated): opening the stud holes before tapping; Rotary tool with an abrasive cut-off disc, safety glasses (not in the base/README.md stock list): cutting the hardened Ø2 dowel (a saw will not cut it) and the M2 rod; Fine file or a deburring tool for metal: chamfering the cut dowel, deburring rod ends; 2 × M2 nut (LIB-0023): running over each cut rod end to clean the thread; Small vice or a flat tool: press fits (push straight); a spare Ø3 × 4 dowel or a Ø2.5 … 3 pin punch as punch for the Q, M1 and P1 depths; 1 × PT 2.5 × 6 (LIB-0029) (not in the base/README.md stock list): pre-forming the lever-screw threads; Thin + gel (medium) CA glue, toothpick (not in the base/README.md stock list): loose press fits, the MCP dowels (step 9), the curl rod's E-end socket only if it turns too easily (no Loctite: the sockets are plastic); Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0268 phalanx-proximal-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the PIP cheek holes (2) and the MCP arm holes (2), all drawn Ø3.02 (the turning holes; do NOT ream the P1 cheek holes or the Q arm holes: those hold their dowels). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: a Ø3 dowel turns in each reamed hole by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
- [ ] **Test-fit:** a Ø3 dowel about 1 mm into each Q arm hole (from outside, through the Ø3.4 wall access hole) and each P1 cheek hole (−Y drawn Ø3.1, +Y drawn Ø3.02: both hold the P1 dowel, do not ream them). Tool: spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
- [ ] **Tap:** the two lug ball-stud holes (Ø1.6, M2): drill Ø1.6 by hand through, then tap M2 (only 1.74 / 1.76 mm of thread: go gently). Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw (LIB-0024) turns in by hand and holds; no stripped thread (NEEDS PRINT TEST).
#### GRIP-0269 phalanx-middle-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the two DIP holes (Ø3.02, turning; the DIP dowels are pressed in the distal). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: a Ø3 dowel turns in each by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
- [ ] **Test-fit:** a Ø3 dowel about 1 mm into each PIP tongue hole and each M1 ear hole (Ø3.1 press). Tool: spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
#### GRIP-0270 phalanx-distal-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** a Ø3 dowel about 1 mm into each DIP tongue hole and the D1 hole (Ø3.1 press). Tool: spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
#### GRIP-0271 link-dip-inner-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the P1 and D1 eyes (Ø3.02, turning). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: the link turns on a Ø3 dowel in each eye by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
#### GRIP-0272 link-dorsal-curl-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the B and M1 eyes (Ø3.02, turning). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: the link turns on a Ø3 dowel in each eye by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
#### GRIP-0273 crank-plate-curl-up1-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the Q hole (Ø3.02, turning on the Q stub dowel). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: the plate turns on a Ø3 dowel by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
- [ ] **Test-fit:** the cut E dowel (Ø2.1 press, cut end last) and a Ø3 dowel (B, Ø3.1 press) about 1 mm into their holes. Tool: the cut E dowel, a spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
#### GRIP-0274 crank-plate-curl-up2-dowel ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Ream:** the Q hole (Ø3.02, turning on the Q stub dowel). Tool: hand reamer Ø3.0 H7 in a tap wrench, by hand, straight, from the side the dowel enters (reamer NOT confirmed in stock: without one see the tools list). Check: the plate turns on a Ø3 dowel by hand without play you can feel. If the dowel binds after reaming (base/README.md: an m6 dowel in an H7 hole is a tight fit; a running fit is F7 / G7): open that hole by hand with a Ø3.05 drill and try again, never a press hole; the right size comes from fit coupon GRIP-0228 (3.00 / 3.02 / 3.05 holes): USER CHECK.
- [ ] **Test-fit:** the cut E dowel (Ø2.1 press, cut end last) and a Ø3 dowel (B, Ø3.1 press) about 1 mm into their holes. Tool: the cut E dowel, a spare Ø3 dowel, fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
#### GRIP-0275 fork-sway-knuckle-dowel ×1
- [ ] **Clean up:** brim off; deburr the bed-side ends of the cheek holes. Do not file the journal: it has banded bed-side clearance for the elephant foot. Tool: flush cutter, deburring knife. Check: no first-layer lip in the cheek holes.
- [ ] **Test-fit:** a Ø3 × 4 dowel about 1 mm into each MCP cheek hole (Ø3.1 press; it is glued there in step 9). Tool: Ø3 × 4 dowel (LIB-0011), fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
- [ ] **Test-fit:** the journal into the frame's (GRIP-0220) Ø8.2 sway bore from the front, then out again. Tool: fingers. Check: it slides in past the bore's bed-side edge and turns freely, without filing; if you have to file, note how much (NEEDS PRINT TEST).
#### GRIP-0204 cap-journal-d8 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the bore is round; it is pressed onto the journal in step 8.
#### GRIP-0220 frame-brick-manual ×1
- [ ] **Clean up:** brim off; deburr the bed-side edges of the three Ø12.3 shaft bores and the Ø8.2 sway bore; the brake leaves stay as printed (no filing on the shoes). Tool: flush cutter, deburring knife. Check: no lip in the bores; each brake leaf moves when pressed and is not cracked.
#### GRIP-0276 crankshaft-knuckle-low-stud ×1
- [ ] **Clean up:** brim off (keep the brim on in print: they stand 45 tall); the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
- [ ] **Tap:** the K0 ball-stud hole on the arm (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Tap:** the Ø1.9 lever-screw pilot in the square end: run a PT 2.5 × 6 (LIB-0029) in once and out. Tool: one PT 2.5 × 6 (LIB-0029) and a screwdriver (forms the thread; screw not in the base/README.md stock list). Check: it turns in to the depth by hand with even torque and comes out clean; no split at the hole wall.
- [ ] **Test-fit:** the shaft into its Ø12.3 frame bore from the front past the brake shoe, then out. Tool: fingers. Check: it turns with the brake's even drag and no tight spot.
#### GRIP-0277 crankshaft-knuckle-high-stud ×1
- [ ] **Clean up:** remove the tree support from the arm's front face (the only supported part), then brim off; scrape the face smooth, keep the K1 boss whole. Tool: flush cutter, deburring knife. Check: the arm front is flat enough to clear the rods; the boss is not cracked.
- [ ] **Tap:** the K1 ball-stud hole on the Ø3.4 boss (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. The boss wall is 0.65 on its flat: drill and tap very gently. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Tap:** the Ø1.9 lever-screw pilot in the square end: run a PT 2.5 × 6 (LIB-0029) in once and out. Tool: one PT 2.5 × 6 (LIB-0029) and a screwdriver (forms the thread; screw not in the base/README.md stock list). Check: it turns in to the depth by hand with even torque and comes out clean; no split at the hole wall.
- [ ] **Test-fit:** the shaft into its Ø12.3 frame bore from the front past the brake shoe, then out. Tool: fingers. Check: it turns with the brake's even drag and no tight spot.
#### GRIP-0278 crankshaft-curl-stud ×1
- [ ] **Clean up:** brim off (keep the brim on in print: they stand 45 tall); the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
- [ ] **Tap:** the K2 ball-stud hole on the arm (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Tap:** the Ø1.9 lever-screw pilot in the square end: run a PT 2.5 × 6 (LIB-0029) in once and out. Tool: one PT 2.5 × 6 (LIB-0029) and a screwdriver (forms the thread; screw not in the base/README.md stock list). Check: it turns in to the depth by hand with even torque and comes out clean; no split at the hole wall.
- [ ] **Test-fit:** the shaft into its Ø12.3 frame bore from the front past the brake shoe, then out. Tool: fingers. Check: it turns with the brake's even drag and no tight spot.
#### GRIP-0224 lever-hand-square7 ×2
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** start each lever on a square end by hand (about 1 mm), then pull it off. Tool: fingers. Check: it goes on with thumb pressure and does not wobble on the square.
#### GRIP-0236 lever-hand-curl-hub ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** start it on the curl shaft's square end (GRIP-0278), sleeve first over the drum end, about 1 mm, then pull it off. Tool: fingers. Check: the sleeve slides over the drum end; the lever does not wobble.
#### Steel: the E dowel (Ø2 × 8, made from a Ø2 × 12 LIB-0034)
- [ ] **Cut:** a Ø2 × 12 dowel (LIB-0034, in stock) to 8.0 long (a × 12 does not fit: E lies on the MCP axis between the MCP dowels). Clamp it in the vice, cut with the abrasive disc, cool it in water. Tool: rotary tool + abrasive cut-off disc (not in the base/README.md stock list), small vice, safety glasses. Check: length 8.0 (7.9 … 8.1) with calipers.
- [ ] **Chamfer:** the cut end about 0.3 × 45°, no burr left (it is pressed in cut end last). Tool: fine file or the disc's edge, then deburring tool. Check: the cut end slides into a Ø2 bore without catching; the ball (LIB-0018, Ø2 bore) slides over the dowel.
- [ ] **Check:** alternative if no cut-off disc: an 8.0 piece of M2 threaded rod (LIB-0035 stock), pressed with CA in step 1 (the ball does not turn on it). Tool: calipers. Check: 8.0 long, ends deburred.
#### Steel: the three M2 rods (LIB-0035 stock) and the curl-rod sockets
- [ ] **Cut:** M2 rod to 36.7 (knuckle rod 0, LIB-0020), 20.3 (knuckle rod 1, LIB-0021) and 11.5 (curl rod, LIB-0022) as in [Rod zeroing](#rod-zeroing-length-set-by-the-threads); deburr and run an M2 nut over each cut end. Tool: rotary tool + cut-off disc (or a fine hacksaw), file, M2 nut. Check: lengths ±0.2 with calipers; a nut runs over both ends by hand.
- [ ] **Cut:** the shanks of the two curl-rod sockets (LIB-0019) to 12 mm from the ball centre. Tool: fine saw or the cut-off disc, knife. Check: 12.0 from the ball centre (measure to the ball collar + 2.5); the bore is still open (the rod starts in it).
- [ ] **Pre-glue:** make up the rods as in [Rod zeroing](#rod-zeroing-length-set-by-the-threads) steps 2 … 3: knuckle rods with a lock nut at each end, curl rod with one nut at the horn end. Set each length by holding the rod and turning one socket on it, by half turns (0.2 mm each, M2 pitch 0.4): turning the rod itself screws it into one socket as far as out of the other (both ends right-hand), so the length does not change. Ball centres 55.21 / 38.90 / 26.57 = **over the two socket heads 62.71 / 46.40 / 34.07** (centres + 7.5, head Ø7.5; or across the ball collars, centres + 2.8: 58.01 / 41.70 / 29.37). The two eyes of each rod sit at 90° to each other: the horn-end eye faces the front (−X, its stud runs along X), the lug / E-end eye faces the side (stud along Y); half turns keep that. Lock the nuts. The curl rod's E-end socket has no room for a nut: its own self-tapped thread holds it (the socket is plastic: vault Workshop-Hardware-Stock); if it turns too easily on the rod, a small drop of gel CA on the rod thread before you screw the socket on. No Loctite: an anaerobic thread locker may not cure in a plastic thread and can craze it. Tool: calipers, 2 small spanners or pliers, gel CA if needed. Check: over the socket heads 62.71 / 46.40 / 34.07 within ±0.1 (0.2 mm, one half turn, is the finest step); eyes at 90°; **USER CHECK:** confirm on a real ball joint that the head is Ø7.5 and the collars Ø2.8 (the figures come from Pollen's simulation mesh, base/m2_ball-joint/SOURCE.md, not a vendor drawing); the balls snap in and swivel; the rods are not touched again until they go on the finger (curl rod in step 1, knuckle rods in step 10); USER CHECK the socket material and that its thread grips. Wait 10 min (gel CA handling time, if you used it: my assumption, the time on your bottle wins) before you use the part.
#### Glue for step 9 (MCP dowels, gel CA)
- [ ] **Test-fit:** the two Ø3 × 4 MCP dowels (LIB-0011) dry, loose parts: through a fork cheek hole into a reamed proximal arm hole; pull them out again. Tool: fingers. Check: the arm turns on the dowel; the dowel grips in the cheek.
- [ ] **Pre-glue:** put the gel CA and a toothpick next to the bench and read the bottle's open time; step 9 glues only the outer 1.5 mm of each dowel in the cheek, during assembly (the dowel passes the cheek into the arm, so it cannot be glued before). Tool: gel (medium) CA, toothpick. Check: the nozzle is not blocked: a drop comes out on scrap.
#### Hardware count
- [ ] **Check:** count the bought parts against the Fastener BOM shopping list: dowels Ø3 × 4 (4), × 6 (4), × 8 (1), × 10 (2), × 16 (1), the cut E dowel, 6 ball joints, 5 M2 nuts (rod lock nuts), the M2 × 300 rod stock, 5 M2 × 8 button screws, 2 M2 washers, 3 PT 2.5 × 6, 3 large M2.5 washers. Tool: the sorting sheet. Check: every line of the shopping list is on the bench.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9031_assy-finger-metal-hardware_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**0b. Bench: rods.** The three rods are made up in step 0 (prepared in step 0: cut, sockets on, ball centres set, nuts locked, the curl rod's E-end socket set). Check them once more against [Rod zeroing](#rod-zeroing-length-set-by-the-threads), over the two socket heads (centres + 7.5): knuckle rod 0 62.71, knuckle rod 1 46.40, curl rod 34.07 (ball centres 55.21 / 38.90 / 26.57; ±0.1), the two eyes of each rod at 90° to each other (**USER CHECK:** confirm the Ø7.5 head on a real ball joint; it comes from Pollen's simulation mesh, not a vendor drawing), and lay them beside the frame.

![step0_rods](docs/build/step0_rods.png)

**1. Bench: the curl crank.** Snap the curl rod's E-end socket (the one without a lock nut) onto a ball, lay crank plate UP2 (GRIP-0274) down, put the ball on its E hole with the dorsal link (GRIP-0272) beside it on B, lay crank plate UP1 (GRIP-0273) on top, and press the E dowel (Ø2 × 8 made in step 0, chamfered end last) through both plates and the ball, then the B dowel (Ø3 × 8) through the plates and the link (both from +Y; press fits in both plates). Rod and link must swing freely (prepared in step 0: E dowel cut and chamfered, the turning holes reamed, the press holes test-fitted).

![step1_crank-bench](docs/build/step1_crank-bench.png)

**2. Bench: crank into the proximal.** Slide the crank between the proximal's (GRIP-0268) root arms from the back, curl rod hanging down. Line up the Q holes and press one Ø3 × 4 dowel into each arm from outside through the Ø3.4 access hole in the wall until its end is **2.85 below the wall's outer face** (0.05 under the arm's outer face, as drawn): set the caliper depth rod to 2.85, or push with a spare Ø3 × 4 dowel and stop when it still stands 1.15 out of the wall face (4.0 − 2.85): pressed in the arm, the crank plate turns on it. Press the +Y one first and check that the crank turns, then the −Y one.

Warning: do not push the Q dowels deeper; nothing stops the dowel, and past this depth it leaves its tight seat in the arm and sticks further into the crank gap; check the crank still turns freely.

![step2_proximal-bench](docs/build/step2_proximal-bench.png)

**3. Bench: middle.** Middle (GRIP-0269, ears to the back) into the proximal's fork, a Ø3 × 6 dowel into each PIP hole from outside (press in the middle's tongue, turn in the proximal's cheek) until it is flush with the cheek's outer face (drawn 0.075 under it), never deeper. Curl the middle to about 35° (PIP 35: the round dowel passes the Ø3.4 notches in the proximal's walls there; straight, the wall covers the ear hole) and press the M1 dowel (Ø3 × 10) through the ears and the dorsal link from +Y until it is centred: its end 4.0 below the proximal's wall face (0.65 under each ear face). Push the last part with a spare Ø3 × 4 dowel as punch: stop when the punch is flush with the wall face.

Warning: the PIP stubs have no stop: pressed deeper than flush, a stub's inner end (drawn 0.275 from the DIP link's lane) rubs the DIP link.

![step3_middle-bench](docs/build/step3_middle-bench.png)

**4a. Bench: DIP link on the distal.** DIP link (GRIP-0271) between the distal's (GRIP-0270) tongues, D1 dowel (Ø3 × 10) from +Y until it is centred (0.65 under each tongue face; nothing stops it, so measure both ends).

![step4a_distal-bench](docs/build/step4a_distal-bench.png)

**4b. Bench: distal.** Distal into the middle's fork, a Ø3 × 6 dowel into each DIP hole from outside until flush with the middle's cheek face (never deeper: same lane as the PIP stubs), then the P1 dowel (Ø3 × 16) from +Y through the proximal's cheeks and the DIP link's lower eye until both ends sit 1.0 under the cheek faces (push the last mm with a spare dowel as punch).

![step4b_distal](docs/build/step4b_distal.png)

**5. Frame.** Frame (GRIP-0220, v5b's) onto the tester's dovetail, or on the bench.

![step5_frame](docs/build/step5_frame.png)

**6. Hand shafts.** Push the three shafts into the Ø12.3 bores from the front, past the brake shoes: GRIP-0276 low (+Y), GRIP-0277 middle (−Y, the one with the boss on its arm), GRIP-0278 top (+Y).

![step6_shafts](docs/build/step6_shafts.png)

**7. Levers.** With the arms as in step 6 (finger straight), press the knuckle levers (GRIP-0224) onto the two lower square ends and the curl lever with the hub sleeve (GRIP-0236) onto the top one. Straight-pose angles (v5b's clocking, gen_v5 `LEVER_MID` − `LEVER_A0`): the low knuckle lever points to +Y and about 31° down, the middle one to −Y and about 32° down, the curl lever up and about 43° from vertical toward −Y. These angles are the zero reference for the rods (step 12). Then a large washer and a PT 2.5 × 6 screw into each shaft end (Ø1.9 pilot, thread pre-formed in step 0): snug, the lever must not be pulled tighter against the frame.

![step7_levers](docs/build/step7_levers.png)

**8. Fork.** Fork (GRIP-0275) journal into the sway bore from the front, stop lobes down; press the cap (GRIP-0204) onto the journal from behind until the fork just turns freely. **The journal must slide in without filing** (X3 chamfers): if it still binds at the bed edge, note how much you removed. Easier alternative for step 9's dowel press: do step 9 first on the bench with the loose fork (fork cheeks on the vice jaws), then this step with fork and finger as one unit: journal in from the front, cap on from behind (the unit slides into this frame: v5f's swap check, scan_v5f, pulls the same unit off GRIP-0220 with no overlap).

![step8_fork](docs/build/step8_fork.png)

**9. Finger into the fork, MCP dowels.** Dry-fit: lower the finger between the fork cheeks (curl rod hanging in front of the frame), push a Ø3 × 4 dowel in from each side through the cheek into the arm until 0.25 stands proud of the cheek, check the finger turns freely, and pull them again. Then put a small drop of gel CA on the **outer 1.5 mm** of each dowel only (the end that stays in the cheek) and press it home from outside: pressed and glued in the cheek, turning in the arm. Turn the finger a few times while the glue sets, then wait 10 min before step 10 (gel CA handling time: my assumption, the time on your bottle wins). **NEEDS PRINT TEST** (glue hold, whether the press alone holds). (prepared in step 0: the arm holes reamed, the dowels dry-fitted, the gel CA put ready; this glue join is made here because the dowel passes the cheek into the arm.)

Warning: do not push one dowel against the fork while it hangs on its journal: press both at once across the two cheeks (small clamp or parallel pliers, one dowel on each side), or use the bench alternative in step 8. Stop at 0.25 proud of the cheek.

![step9_finger](docs/build/step9_finger.png)

**10. Knuckle rods on the lugs.** Snap the long rod's lug-end socket onto a ball and fix that ball to the proximal's −Y lug with an M2 × 8 button screw and an M2 washer (from −Y, into the tapped hole; snug, the ball must not turn). Same with the short rod on the +Y lug (prepared in step 0: lug holes drilled Ø1.6 and tapped M2).

![step10_lug-rods](docs/build/step10_lug-rods.png)

**11. Rods onto the hand shafts.** Curl rod first: snap its horn-end socket (the one with the lock nut) onto a ball and screw the ball onto the top shaft's arm with an M2 × 8 from the front (−X). Then the long rod onto the lowest shaft (K0) and the short rod onto the middle one (K1, on its boss). (prepared in step 0: the three stud holes drilled Ø1.6 and tapped M2.)

![step11_horn-balls](docs/build/step11_horn-balls.png)

**12. Done.** Both side levers the same way = flex, opposite = sway, top lever = curl. Check straight: with the finger straight the levers should sit at their straight-pose angles from step 7 (low knuckle lever +Y and about 31° down, middle −Y and about 32° down, curl lever up and about 43° toward −Y); if one is off, adjust that rod at its horn end as in Rod zeroing step 4: take that rod's horn-end socket off (unscrew its M2 × 8 stud screw from the front, −X: ball and socket come off the arm together), slacken its lock nut, turn **the socket** on the rod by half turns (0.2 mm each, M2 pitch 0.4: about 1.1° at a 10.5 knuckle horn, 1.75° at the 6.5 curl horn), lock the nut with the eye back at 90° to the other end's eye, refit. Turning the rod itself does not change its length: both ends are right-hand thread, so it screws into one socket as far as out of the other. The curl rod can only be set at its horn end (its E end is inside the finger). 0.2 mm is the finest step, so ±0.1 is the limit, not a tolerance to chase.

![step12_done](docs/build/step12_done.png)

### Part sizes

| Part | Name | Size x × y × z (mm, model frame) | Tell apart |
|---|---|---|---|
| GRIP-0204 | cap-journal-d8 | 3.0 × 12.0 × 12.0 |  |
| GRIP-0220 | frame-brick-manual | 40.0 × 34.0 × 97.5 |  |
| GRIP-0224 | lever-hand-square7 | 4.0 × 33.5 × 25.5 |  |
| GRIP-0236 | lever-hand-curl-hub | 8.5 × 29.6 × 30.6 |  |
| GRIP-0268 | phalanx-proximal-dowel | 16.0 × 18.0 × 56.4 |  |
| GRIP-0269 | phalanx-middle-dowel | 18.8 × 18.0 × 43.4 |  |
| GRIP-0270 | phalanx-distal-dowel | 16.0 × 18.0 × 32.4 |  |
| GRIP-0271 | link-dip-inner-dowel | 10.7 × 2.4 × 30.3 |  |
| GRIP-0272 | link-dorsal-curl-dowel | 8.6 × 2.4 × 51.2 |  |
| GRIP-0273 | crank-plate-curl-up1-dowel | 14.2 × 4.1 × 18.8 | two collars (E, B) toward −Y; +Y side |
| GRIP-0274 | crank-plate-curl-up2-dowel | 14.2 × 1.2 × 18.8 | thin plate, E collar only; −Y side |
| GRIP-0275 | fork-sway-knuckle-dowel | 41.8 × 22.0 × 11.2 | no lip under the lobes, flats on the cheeks |
| GRIP-0276 | crankshaft-knuckle-low-stud | 45.5 × 18.7 × 15.3 | foot disc, lowest bore |
| GRIP-0277 | crankshaft-knuckle-high-stud | 47.7 × 17.7 × 15.0 | the one with the Ø3.4 boss on its arm |
| GRIP-0278 | crankshaft-curl-stud | 43.3 × 14.5 × 14.4 | shortest arm, top bore |

## Not checked

- **Scan cases 1–4 are merged partial rescans:** after the play reliefs only the pairs with the changed parts (GRIP-0268, 0273, 0277) were rescanned (`scan_v5.py --pairs-with`) and merged into the earlier cases; every other scan STL was compared byte-identical before each merge (`.agent-state/scan_v5d/case*.json` "merged").
- **Ball-in-socket pairs left out of the mesh scan:** shown to turn about the socket centre at 2 poses only; neck/stud against the socket lip at other swing angles rests on the analytic swing check (22.2° vs the listing's unverified 25.9°).
- **Socket-to-socket touch:** the rod-end sockets of rods 0 and 1 come within 0.017 mm (inside the 0.02 mesh tolerance) at sway 19°, from listing dimensions; the M2 nut on rod 2 sits 0.002 from the proximal. NEEDS PRINT TEST.
- **Slicer:** the Bambu CLI flags GRIP-0277 as a floating cantilever on the plain plate; `plate_settings_v5d.py` then writes tree support for that object only. The CLI cannot re-slice its own X2D project; on 2026-12-17 the plain plate with those per-object settings was sliced to G-code instead: both plates slice with **0 warnings** (PETG ~58 g / 136 min, PLA ~59 g / 126 min). How the tree support comes off the arm is not checked (print test).

- **Every metal fit** (dowel press Ø3.1, turning Ø3.02 + reaming, E Ø2.1, MCP press + glue in the cheek, M2 taps Ø1.6, PT pilots Ø1.9) in PETG or PLA: the fit coupons GRIP-0227 … 0235 are not measured. **NEEDS PRINT TEST.**
- K1 stud boss on GRIP-0277: Ø3.4 with a flat (0.65 wall to the tap on the flat): strength under the stud screw's torque and the rod load; the play-relief pockets' print quality (they sit on the tree-supported arm front). **NEEDS PRINT TEST.**
- The scan models axial play only (−0.5 / +0.1 per hand shaft); radial play of the shafts in their bores and of the dowels is not scanned.
- Ball joint M2 L19 dimensions and swing limit (25.9°): from listings, not measured parts. Curl-rod sockets cut to 12 mm: not tried.
- Lug stud thread engagement 1.74 / 1.76 mm in printed M2: may strip; inserts would need new geometry.
- Fork X3 journal entering the frame without filing (the change is checked on the mesh, not printed).
- No printed MCP flexion stop (open decision above).
- Brake hold with the bought hardware: unchanged from v5b's estimate (~71 N·mm per shaft), not measured.
- GRIP-0277's tree support: removal and the arm face after it.
- PLA for the hand shafts: the test plate prints them in PLA (like every body); for a finger to keep, print them in PETG.
