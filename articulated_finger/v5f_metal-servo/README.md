# v5f: the v5d finger on a servo base with three SCS0009 (GRIP-9036)

User 2026-12-20: "Create a plate in bambulab that has the finger design with the ordered parts, both for a manual control and a base that can use the SCS0009 servos so I can test both." User decisions (2026-12-20): **one finger, two bases** (the v5d finger moves between the v5d hand-lever base and this servo base), **v5d's printed sway journal**, **PLA bodies + PETG pins**.

What v5f is: **v5d's finger, unchanged** (steel dowels, M2 L19 ball joints on M2 threaded rod, Ø8 printed sway journal + pressed cap; the same part numbers and the same files) on **v5a's servo frame GRIP-0216** (unchanged) with three Feetech SCS0009 and **three new servo horns** (GRIP-0304 / 0305 / 0306) that carry the M2 ball studs exactly where v5d's hand shafts carry them. So the three rods, their lengths and the ball positions are the same on both bases: the finger comes off one base and goes on the other without re-zeroing a rod ([Swapping the finger between bases](#swapping-the-finger-between-bases)).

X1 kit, CAD-checked, **not printed: NEEDS PRINT TEST on every fit, every tapped hole, the horn-on-spline fit, the ball joints and the swap.**

- Generator `tools/gen_v5f.py` (drives `gen_v5d.build()` with v5a's frame and horns: `gen_v5.horn_a` + v5d's stud features, patched during the build and restored after; v5d regenerates byte-identical).
- Check `python3 articulated_finger/tools/verify_v5f.py` → [cad/GRIP-9036_assy-finger-metal-servo.verify.log](cad/GRIP-9036_assy-finger-metal-servo.verify.log) (26/26 PASS).
- Collision scan of the servo base + swap check `python3 articulated_finger/tools/scan_v5f.py` → [cad/GRIP-9036_assy-finger-metal-servo.scan.verify.log](cad/GRIP-9036_assy-finger-metal-servo.scan.verify.log) (8/8 PASS: 8568 poses, 1102 pairs with a base body, no overlap; swap off both bases clean).
- Pictures `tools/build_guide_v5f.py`, plates `tools/plate_settings_v5f.py` (support settings + the "test both" plate).

## What is new against v5d and v5a

| Area | v5d (manual base) | v5a (servo, printed pins) | v5f |
|---|---|---|---|
| Finger (phalanges, links, cranks, fork, cap) | GRIP-0268 … 0275, 0204 | printed pins and rods | **v5d's parts and files** (same solids, checked) |
| Frame | GRIP-0220, hand-shaft bores + brakes | GRIP-0216, three SCS0009 pockets | **GRIP-0216 unchanged** (same solid as v5a's export, checked) |
| Inputs | hand shafts GRIP-0276 / 0277 / 0278 + levers | horns GRIP-0217 / 0218 / 0219 with printed K pins | **horns GRIP-0304 / 0305 / 0306**: v5a's horn (spline bore, M2 screw seat, same arm outline) with v5d's M2 tapped ball stud; 0305 has v5d 0277's Ø3.4 stud boss 2.2 proud with its K2 clearance flat, arm recess and play reliefs |
| Rods | M2 threaded rod + ball joints | printed | v5d's (same lengths) |
| Fasteners | v5d's + PT 2.5 lever screws | servo screws | v5d's finger set + the servo screws; no lever screws |

The horns' arm layer is v5d's hand-shaft arm layer (`gen_v5.ARM_A`, the same for v5a and v5d), and every bit of a horn in that layer and in front of it lies inside the matching v5d hand shaft (verify: exact boolean, 0 mm³ outside), but the curl horn's Ø5 screw web 0.3 … 1.5 in front of its arm (from v5a). So v5d's play scans of the arm region carry over, and the web, the servo cases and the frame are scanned new (scan_v5f).

### Part numbers (allocated 2026-12-20)

| PN | Name | Why |
|---|---|---|
| GRIP-0304 | horn-knuckle-low-stud | v5a's GRIP-0217 with v5d's K0 M2 stud tap (fit differs from both) |
| GRIP-0305 | horn-knuckle-high-stud | v5a's GRIP-0218 with v5d 0277's K1 boss, flat, arm recess and play reliefs |
| GRIP-0306 | horn-curl-stud | v5a's GRIP-0219 with v5d's K2 M2 stud tap |
| GRIP-9036 | assy-finger-metal-servo | the assembly |
| GRIP-0204, 0216, 0268 … 0275 | unchanged | v5d's / v5a's parts, used here as they are |

## Spec

| Item | Spec | Measured / checked |
|---|---|---|
| Finger, joints, ranges | v5d's: MCP −2 … 90°, sway ±20° (fork on the frame's pads), crank −1.72 … 59.47 (PIP −2.5 … 93.3) | verify: MCP −1.95 (heels on fork) … free past 90.5 (first contact 92.2 at sway −8.1, 103.6 at sway 0; no designed stop); sway ±20.03 (fork on frame pads); crank −1.72 … 59.47; joints == model ≤ 0.001° |
| Ball stud positions | = v5d's K0 / K1 / K2 (so the rods fit both bases) | horn arm layer inside v5d's shaft (exact boolean, 0 mm³ outside); kin_v5 == SolidCraft at 2 driven poses ≤ 0.01 |
| Rods (ball centre to ball centre) | v5d's: 55.21 / 38.90 / 26.57 | same generator values (info['rods']) |
| Servo outputs | v5a's: y +6.2 / −6.2 / +6.2, 55 / 38.5 / 22 below the MCP, spline top x 1.5 | the three output gears centred on the drive axes (scan report) |
| Horn bore | plain Ø4.1 on the 20-tooth Ø3.95 spline + M2 × 4 screw through a 1.2 web (v5a) | as drawn; **NEEDS PRINT TEST** (no printed teeth: slip under load) |
| Frame | GRIP-0216, 40.0 × 34.0 × 97.5 | same solid as v5a's export |
| Printed | 13 parts (finger 10 + frame + 3 horns) | 13 STLs, one plate |

### Servo horn angles (software limits)

v5f has **no printed MCP flexion stop** (as v5d: the bought lug balls took v5b's lip): the servos are the limit. Keep each horn inside the range of the model (`gen_v5.limits()['HORN']`, horn angle about −X from the straight pose, `gen_v5m.M.horns(sway, MCP, crank)`); outside it the finger hits its own stops or the rods bind.

| Servo (suggested ID) | Horn | Horn range from straight (deg) | Straight pose | at sway +20 / −20, MCP 90, crank 59 (PIP ~92) (deg) |
|---|---|---|---|---|
| 1, K0 lower knuckle (+Y) | GRIP-0304 | −82.1 … +24.3 | 0 | +20.9 / −20.3, −60.9, 0 |
| 2, K1 upper knuckle (−Y) | GRIP-0305 | −26.2 … +82.3 | 0 | +20.7 / −22.1, +61.3, 0 |
| 3, curl (top, +Y) | GRIP-0306 | −4.5 … +87.0 | 0 | 0 / 0, 0, +74.2 |

Both knuckle horns the same way = sway, opposite ways = flex; the curl horn alone = curl (at MCP 0). The SCS0009 turns 300° over 0 … 1023 (about 0.29° per step): with the horns put on at position 512 (step 0 centres the servos), every range above fits. **Which way a rising position turns each horn, and the exact step per degree, are NOT CHECKED**: move each servo by ±20 steps first and note the direction. Use the inverse model (`gen_v5.M.inverse` / `M.horns`) for poses; drive slowly the first time (no flexion stop).

## Swapping the finger between bases

One finger, two bases (user decision 2026-12-20). The finger is everything from the fork up, with the three rods.

**Comes off (3 screws + the cap):**
1. Unscrew the **three horn ball-stud screws** (M2 × 8 button, LIB-0024 K0 / K1 / K2) from the front (−X), curl stud last. The three balls stay snapped in the rods' lower sockets and come away with the rods: keep the screws.
2. Pull the **journal cap GRIP-0204** off the journal end behind the frame (+X).
3. Pull the finger straight out of the Ø8.2 sway bore toward the front (−X).

**Stays on the finger (nothing else is taken apart):** all 13 dowels (the MCP dowels are glued in the fork cheeks), the three rods with both sockets, their lock nuts and the three horn-end balls, the two lug ball studs (M2 × 8 + washer), the fork.

**Goes on the other base:** journal into its sway bore from the front, cap pressed on from behind (a spare cap is on the test-both plate in case the press fit loosens), then the three balls onto the base's studs with the same screws: curl first (K2 on the top input), then K0 (lowest, long rod), then K1 (middle, short rod, on its boss). On the manual base the inputs are the hand shafts GRIP-0276 / 0277 / 0278 (build step 4c below, levers at their straight-pose angles); on the servo base the horns (step 6 below, servos at 512). Never adjust a rod on the servo base: the rods are zeroed on the manual base (step 9b).

Checked in CAD (scan_v5f, swap stage): with the 3 stud screws and the cap off, the finger (45 bodies: fork, finger, dowels, rods, sockets, nuts, K balls, lug studs) slides −X 45 mm in 0.1 mm steps off **both** bases (v5f servo base: frame, 3 horns, 3 servos; v5d manual base from v5d's scan meshes: frame, 3 hand shafts, levers, lever screws) with no overlap; closest along the way: the balls leaving their horn / shaft faces (0.05, the drawn gap), the journal in its bore (0.09). Not checked: the rods' sockets snapped on and off many times, the cap's press fit after several swaps (**NEEDS PRINT TEST**).

## Holes and fits (all NEEDS PRINT TEST)

v5d's fits for the finger (dowel press Ø3.1, turning Ø3.02 + ream Ø3.0 H7, E Ø2.1, MCP dowels pressed + CA in the fork cheeks, M2 taps Ø1.6 for the ball studs, journal Ø8 in Ø8.2) and v5a's for the servo base:

| What | Drawn | Note |
|---|---|---|
| Horn on the SCS0009 spline | plain Ø4.1 bore on the Ø3.95 20-tooth spline, M2 × 4 horn screw on a 1.2 web | no teeth printed (v5a): the screw clamps it; it can slip under a hard load. **NEEDS PRINT TEST** |
| Horn screw head in the knuckle horns' bore | Ø4.1 | head must be ≤ Ø3.9: **NEEDS CHECK** with the screws in the servo bag |
| Ball studs on the horns | M2 tapped Ø1.6 | engagement 1.95 / 1.84 / 1.95 (K0 / K1 / K2, as v5d); K1 on the Ø3.4 boss (0.65 wall on its flat): tap gently |
| Servo tabs | 2 × Ø1.6 pilot, 7 deep per servo | the servo's self-tapping screws, size **NEEDS CHECK** |
| Servo in its pocket | 0.25 around the case (v5a) | |

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**13 prints from 13 STL files.** Quantities counted from the assembly `cad/GRIP-9036_assy-finger-metal-servo.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0204_cap-journal-d8_X1.stl` | CAP, RETAINING, PRESS ON D8 JOURNAL END | PETG, FDM |
| 1 | `GRIP-0216_frame-brick-servo_X1.stl` | FRAME, 3 X SCS0009 POCKETS (BRICK) WITH CABLE WINDOWS, SWAY TOWER + STOP PADS, TESTER DOVETAIL, ARTICULATED FINGER V5A | PETG, FDM |
| 1 | `GRIP-0268_phalanx-proximal-dowel_X1.stl` | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT FOR D3 STEEL DOWELS (PRESS 3.1 / TURN 3.02) + M2 BALL STUDS (TILTED LUG SEATS TAPPED M2), Q ACCESS 3.4, M1 NOTCH, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0269_phalanx-middle-dowel_X1.stl` | PHALANX, MIDDLE 25, AS GRIP-0201 WITH D3 STEEL DOWEL HOLES (PRESS 3.1 / TURN 3.02), ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0270_phalanx-distal-dowel_X1.stl` | PHALANX, DISTAL 22, AS GRIP-0202 WITH D3 STEEL DOWEL HOLES (PRESS 3.1), ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0271_link-dip-inner-dowel_X1.stl` | LINK, DIP, INNER, AS GRIP-0165 WITH D3 DOWEL TURNING HOLES 3.02 + BED LEAD-INS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0272_link-dorsal-curl-dowel_X1.stl` | LINK, DORSAL, AS GRIP-0207 WITH D3 DOWEL TURNING HOLES 3.02, CUT ROUND THE E BALL SOCKET, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0273_crank-plate-curl-up1-dowel_X1.stl` | PLATE, BELL CRANK, CURL, +Y SIDE (UP1), AS GRIP-0205 X2 WITH D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0274_crank-plate-curl-up2-dowel_X1.stl` | PLATE, BELL CRANK, CURL, -Y SIDE (UP2, MIRROR OF GRIP-0273), D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0275_fork-sway-knuckle-dowel_X1.stl` | FORK, SWAY, AS GRIP-0203 X3 (D8 JOURNAL, BED-EDGE CHAMFERS) WITH MCP DOWELS PRESSED + GLUED IN THE CHEEKS (3.1), NO FLEX STOP LIP, NARROW LOBES, CHEEK FLATS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0304_horn-knuckle-low-stud_X1.stl` | HORN, SCS0009 SPLINE, R 10.5, LOWER KNUCKLE SERVO, M2 SCREW SEAT, M2 TAPPED BALL STUD (ARM AS GRIP-0276), ARTICULATED FINGER V5F | PETG, FDM |
| 1 | `GRIP-0305_horn-knuckle-high-stud_X1.stl` | HORN, SCS0009 SPLINE, R 10.5, UPPER KNUCKLE SERVO, M2 SCREW SEAT, D3.4 BOSS 2.2 PROUD WITH M2 TAPPED BALL STUD AND K2 CLEARANCE FLAT (ARM AS GRIP-0277), ARTICULATED FINGER V5F | PETG, FDM |
| 1 | `GRIP-0306_horn-curl-stud_X1.stl` | HORN, SCS0009 SPLINE, R 6.5, CURL SERVO, M2 SCREW SEAT, M2 TAPPED BALL STUD (ARM AS GRIP-0278), ARTICULATED FINGER V5F | PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

The three Feetech SCS0009 servos (LIB-0010, `base/feetech_scs0009`) are bought parts but not fasteners: 3 × SCS0009 with their horn screws and tab screws (both listed below). A Feetech bus adapter and a 5 V supply drive them (not in this BOM).

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
All bought hardware of v5f: the v5d finger's (counted from the assembly script, gen_v5f.write_fasteners) plus the SCS0009 screws. If you already built v5d, the finger's hardware is the same set: only the servo screws are new (the 3 horn ball-stud screws move with the balls from the hand shafts to the horns). The 3 servos (LIB-0010) are listed in the README, not here. Dowel holes: press 3.1 (CA glue if loose), turning 3.02 (ream 3.0 H7). M2 ball studs: drill 1.6, tap M2. MCP dowels: CA in the fork cheek. Curl rod: its E-end socket has no room for a nut and holds on its own self-tapped plastic thread (gel CA only if it turns easily; no Loctite on the plastic sockets). Fits not printed yet: NEEDS PRINT TEST (fit coupons GRIP-0227..0235 first). Test both, manual base first: the v5d manual base also needs v5d's 3 PT screws 2.5 x 6 (LIB-0029) and 3 large M2.5 washers (LIB-0030) for its levers; they are not counted here.

**Shopping list**

| Qty | Item |
|---|---|
| 2 | Ball joint M2 L19, shank sawn to 12 from the ball centre (LIB-0019) |
| 4 | Ball joint M2 L19, socket + D5 ball (LIB-0018) |
| 5 | Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024): in stock not stated, check or buy |
| 1 | Dowel pin D2 x 8, hardened, m6, ISO 8734 (LIB-0017): not in stock, cut a D2 x 12 to 8.0 |
| 4 | Dowel pin D3 x 4, hardened, m6 (LIB-0011) |
| 4 | Dowel pin D3 x 6, hardened, m6, ISO 8734 style (LIB-0012) |
| 1 | Dowel pin D3 x 8, hardened, m6, ISO 8734 (LIB-0013) |
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) |
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) |
| 5 | Hex nut M2, ISO 4032 / DIN 934 (LIB-0023): in stock not stated, check or buy |
| 3 | M2 x 4 pan head machine screw, horn screw (supplied with the SCS0009; NEEDS CHECK: head must be <= D3.9 to enter the knuckle horns' D4.1 bore) |
| 6 | M2 x 6 self-tapping screw, servo tab screw (supplied with the SCS0009; NEEDS CHECK) |
| 1 | Threaded rod M2 x 11.5, cut from M2 x 300 stock (LIB-0022) |
| 1 | Threaded rod M2 x 20.3, cut from M2 x 300 stock (LIB-0021) |
| 1 | Threaded rod M2 x 36.7, cut from M2 x 300 stock (LIB-0020) |
| 2 | Washer M2, ISO 7089 (LIB-0025): in stock not stated, check or buy |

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
| 5 | Hex nut M2, ISO 4032 / DIN 934 (LIB-0023): in stock not stated, check or buy | lock nuts on the rods: 2 per knuckle rod, 1 on the curl rod (horn end) |
| 5 | Button head screw M2 x 8, hex socket, ISO 7380 style (LIB-0024): in stock not stated, check or buy | ball studs: 2 lugs (proximal) + 3 horns (servo horns GRIP-0304 / 0305 / 0306), into M2 tapped 1.6 holes. The 3 horn studs are the screws you take out to move the finger between bases |
| 2 | Washer M2, ISO 7089 (LIB-0025): in stock not stated, check or buy | under the 2 lug stud screw heads |
| 3 | M2 x 4 pan head machine screw, horn screw (supplied with the SCS0009; NEEDS CHECK: head must be <= D3.9 to enter the knuckle horns' D4.1 bore) | each horn (GRIP-0304 / 0305 / 0306) onto its SCS0009 spline, from the front (-X) through the horn's D4.1 bore; 1.2 mm web under the head (v5a's horn seat) |
| 6 | M2 x 6 self-tapping screw, servo tab screw (supplied with the SCS0009; NEEDS CHECK) | SCS0009 mounting tabs onto the frame GRIP-0216 front (2 per servo, D1.6 pilots 7 deep) |
<!-- fasteners:end -->

## Print plates

All in `exports/plates/` (X2D, Textured PEI), orientation from `print_orient.json` (load direction noted there). v5d and v5f have **no printed pins** (every pin is a steel dowel), so the user's "PETG pins" rule gives no PETG plate: everything prints in PLA for the test.

- **`GRIP-9036_assy-finger-metal-servo_test-both_plate1-pla_X1.3mf` — the plate to print for testing both bases:** ONE finger + the servo base + the v5d manual base + 1 spare cap, **21 parts on one plate**, PLA Basic, **~81 g, ~169 min**, sliced with **0 warnings**. Parts: finger GRIP-0268 … 0275, cap GRIP-0204 × 2 (one spare); servo base GRIP-0216 + horns GRIP-0304 / 0305 / 0306; manual base GRIP-0220 + hand shafts GRIP-0276 / 0277 / 0278 + levers GRIP-0224 × 2 / 0236 (v5d's files, v5d's orientation). The v5d manual base needs no plate of its own. Preview: `…_test-both_plate1-pla_X1.png`.
- `GRIP-9036_assy-finger-metal-servo_test_plate1-pla_X1.3mf`: the v5f kit only (finger + servo base), 13 parts, PLA, **~39 g, ~86 min**, 0 warnings.
- `GRIP-9036_assy-finger-metal-servo_plate1-petg_X1.3mf`: the same 13 parts in PETG HF (the PARTS.md material), **~38 g, ~99 min**, 0 warnings.
- **Support on two parts only:** GRIP-0305 (and on the test-both plate also v5d's GRIP-0277) prints on its arm front and stands on its K1 stud boss, so its arm floats 2.2 above the bed: `tools/plate_settings_v5f.py` gives those objects per-object tree support from the build plate (checked in the written 3MF; without it Bambu warns "floating cantilever"). Everything else prints without support. Remove the support from the arm's front face and keep the boss whole.
- Hand shafts (manual base) stand 45 mm tall: keep the brim on them.
- Copies of the plate files are in `~/snap/bambu-studio/common/open/` for Bambu Studio. Nothing was sent to a printer.

## Build plan

Sorting sheet with 1:1 outlines of the printed parts: [docs/GRIP-9036_assy-finger-metal-servo_sort-sheet_A4.pdf](docs/GRIP-9036_assy-finger-metal-servo_sort-sheet_A4.pdf) (v5f's 13 parts; the manual base's parts are on v5d's sheet). All preparation (reaming, tapping the five M2 stud holes, cutting the E dowel and the rods, servo IDs and centring) is **step 0**. **Order: test both, manual base first** (user decision 2026-12-24, "Manual base first"): build the finger on the bench (steps 0b … 4b), build the v5d manual base and test the finger on it first (step 4c, then steps 7 … 9 on that base, then steps 9b and 9c: no power needed, and the rods are checked against the lever angles there), then move it to the servo base (9c, then step 10). The servo base itself (steps 5 and 6) can be built any time before the move and set aside. If the finger is already built and tested on the manual base, start at step 5 and take it off as in [Swapping](#swapping-the-finger-between-bases). Building only the servo base: skip 4c, 9b and 9c, and do steps 7 … 9 on the servo frame.

[![Sorting sheet](docs/GRIP-9036_assy-finger-metal-servo_sort-sheet_A4_p1.png)](docs/GRIP-9036_assy-finger-metal-servo_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 %).*

**Directions** (every picture shows them in its bottom-left corner): **+Z** up toward the fingertip; **−X** the palm side, the front of the frame where the horns and the rods are; **+X** the back; **±Y** the two sides (lowest and top servo on +Y, middle on −Y).

Each picture colours the parts that step adds and names them on the right; arrows show which way a part is pushed; grey parts are already in place.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do all of this to the loose parts before step 0b, so the build never stops for a reamer, a tap, a cut or glue, and a part that fails its check shows up now. The finger parts and their prep are v5d's (same files): if the finger is already built for the v5d manual base, only the servo base rows (GRIP-0216, the three horns, the servos) are new. Test both, manual base first (user decision 2026-12-24): the rows marked "v5d manual base" are v5d's base parts, prepared here too. Every fit here is drawn, not printed: **NEEDS PRINT TEST** (fit coupons GRIP-0227 … 0235 first). No dowel can be pressed in beforehand: each one passes through the part it turns in, so the press fits are only started 1 mm and pulled out again. The picture colours 8 of the parts with reaming, tapping or fit work (the most it shows); the checklist below is the full list.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Needle files: bed-edge lips on fit faces (never on a drum or brake face); Hand reamer Ø3.0 H7 + tap wrench (NOT confirmed in stock: base/README.md says not stated; ask or buy before the build. Without it the Ø3.02 turning holes stay as printed, about 2.9, and bind; NEEDS PRINT TEST with fit coupon GRIP-0228. If a dowel binds in a reamed hole: open it by hand with a Ø3.05 drill (coupon GRIP-0228 decides; USER CHECK)): the dowel turning holes; M2 tap + tap wrench (base/README.md In stock: yes): the five ball-stud holes (2 lugs, 3 horns); Ø1.6 drill bit in a pin vise (by hand) (not in the base/README.md stock list; which tap drills came with the taps is not stated): opening the stud holes before tapping; Rotary tool with an abrasive cut-off disc, safety glasses (not in the base/README.md stock list): cutting the hardened Ø2 dowel (a saw will not cut it) and the M2 rod; Fine file or a deburring tool for metal: chamfering the cut dowel, deburring rod ends; 2 × M2 nut (LIB-0023): running over each cut rod end to clean the thread; Small vice or a flat tool: press fits (push straight); a spare Ø3 × 4 dowel or a Ø2.5 … 3 pin punch as punch for the Q, M1 and P1 depths; Thin + gel (medium) CA glue, toothpick (not in the base/README.md stock list): loose press fits, the MCP dowels (step 8), the curl rod's E-end socket only if it turns too easily (no Loctite: the sockets are plastic); Digital calipers: checks; Screwdriver for the PT 2.5 pan heads (drive type NOT CHECKED: base/ejot_pt-screw-k25/SOURCE.md has none): pre-forming the three lever-screw threads and fitting the levers (v5d manual base); Small Phillips screwdriver (PH0 / PH00) for the SCS0009 screws (the screws come with the servo; which driver fits is NOT CHECKED): the horn screws and the six tab screws; Feetech bus adapter (URT-1 or FE-URT) + 5 V supply + a PC with FD.exe / a scservo script (not in the base/README.md stock list (the gripper tester's board GRIP-0069 carries an FE-URT-2/1)): setting the three servo IDs and centring them before the horns go on; The sorting sheet printed at 100 %: laying the parts out.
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
- [ ] **Test-fit:** a Ø3 × 4 dowel about 1 mm into each MCP cheek hole (Ø3.1 press; it is glued there in step 8). Tool: Ø3 × 4 dowel (LIB-0011), fingers. Check: it starts with firm thumb pressure and does not wobble; pull it out again. If it slides in by itself, the hole is loose: a drop of thin CA at that press fit during assembly (NEEDS PRINT TEST).
- [ ] **Test-fit:** the journal into the servo frame's (GRIP-0216) Ø8.2 sway bore from the front, then out again. Tool: fingers. Check: it slides in past the bore's bed-side edge and turns freely, without filing; if you have to file, note how much (NEEDS PRINT TEST).
- [ ] **Test-fit:** if you test both bases: the same journal into the manual frame's (GRIP-0220, v5d) sway bore too. Tool: fingers. Check: it slides in and turns freely in both bores (the same Ø8.2 bore and fork, so one finger fits both; NEEDS PRINT TEST).
#### GRIP-0204 cap-journal-d8 ×1
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the bore is round; it is pressed onto the journal in step 7. Moving the finger between bases pulls it off: the plate set has a spare cap in case it loosens (NEEDS PRINT TEST).
#### GRIP-0216 frame-brick-servo ×1
- [ ] **Clean up:** brim off; deburr the bed-side edges of the three servo pockets, the three horn openings and the Ø8.2 sway bore. Tool: flush cutter, deburring knife. Check: no lip in the pockets or the bore.
- [ ] **Test-fit:** each SCS0009 into its pocket from the front (toward +X), output spline at the front, lead out through the pocket's side window, then out again. Tool: fingers. Check: it slides in without force, the tabs sit flat on the frame face; the six Ø1.6 tab pilots line up with the tab holes (NEEDS PRINT TEST).
- [ ] **Tap:** the six Ø1.6 tab-screw pilots: run one of the servo's own self-tapping tab screws in once and out (forms the thread). Tool: a servo tab screw (supplied with the SCS0009, size NEEDS CHECK) and the small screwdriver. Check: it turns in with even torque and comes out clean; no split at the pilot.
#### GRIP-0304 horn-knuckle-low-stud ×1
- [ ] **Clean up:** brim off; deburr the arm front (bed face) edges and the bed-side end of the K0 hole; clear the Ø4.1 spline bore of strings. Tool: flush cutter, deburring knife. Check: the horn lies flat on its sort-sheet outline; no lip in the spline bore.
- [ ] **Tap:** the K0 ball-stud hole on the arm (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Test-fit:** the horn onto a servo's output spline (plain Ø4.1 bore on the 20-tooth Ø3.95 spline, no teeth printed), then off. Tool: a servo, fingers. Check: it pushes on by hand and does not rock; the M2 × 4 horn screw head drops into the Ø4.1 bore to the web (head ≤ Ø3.9 NEEDS CHECK) and reaches the spline's thread (NEEDS PRINT TEST: a plain bore can slip under load, see README).
#### GRIP-0305 horn-knuckle-high-stud ×1
- [ ] **Clean up:** remove the tree support from the arm's front face (the only supported part), then brim off; scrape the face smooth, keep the K1 boss whole. Tool: flush cutter, deburring knife. Check: the arm front is flat enough to clear the rods; the boss is not cracked.
- [ ] **Tap:** the K1 ball-stud hole on the Ø3.4 boss (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. The boss wall is 0.65 on its flat: drill and tap very gently. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Test-fit:** the horn onto a servo's output spline, then off. Tool: a servo, fingers. Check: it pushes on by hand and does not rock (NEEDS PRINT TEST).
#### GRIP-0306 horn-curl-stud ×1
- [ ] **Clean up:** brim off; deburr the back face (bed face) edges; clear the Ø4.1 spline bore and the horn-screw hole of strings. Tool: flush cutter, deburring knife. Check: no lip in the spline bore.
- [ ] **Tap:** the K2 ball-stud hole on the arm (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Test-fit:** the horn onto a servo's output spline, then off. Tool: a servo, fingers. Check: it pushes on by hand and does not rock (NEEDS PRINT TEST).
#### GRIP-0220 frame-brick-manual ×1 (v5d manual base, test both)
- [ ] **Clean up:** brim off; deburr the bed-side edges of the three Ø12.3 shaft bores and the Ø8.2 sway bore; the brake leaves stay as printed (no filing on the shoes). Tool: flush cutter, deburring knife. Check: no lip in the bores; each brake leaf moves when pressed and is not cracked.
#### GRIP-0276 crankshaft-knuckle-low-stud ×1 (v5d manual base, test both)
- [ ] **Clean up:** brim off (keep the brim on in print: they stand 45 tall); the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
- [ ] **Tap:** the K0 ball-stud hole on the arm (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Tap:** the Ø1.9 lever-screw pilot in the square end: run a PT 2.5 × 6 (LIB-0029) in once and out. Tool: one PT 2.5 × 6 (LIB-0029) and a screwdriver (forms the thread; screw not in the base/README.md stock list). Check: it turns in to the depth by hand with even torque and comes out clean; no split at the hole wall.
- [ ] **Test-fit:** the shaft into its Ø12.3 frame bore from the front past the brake shoe, then out. Tool: fingers. Check: it turns with the brake's even drag and no tight spot.
#### GRIP-0277 crankshaft-knuckle-high-stud ×1 (v5d manual base, test both)
- [ ] **Clean up:** remove the tree support from the arm's front face (the only supported part), then brim off; scrape the face smooth, keep the K1 boss whole. Tool: flush cutter, deburring knife. Check: the arm front is flat enough to clear the rods; the boss is not cracked.
- [ ] **Tap:** the K1 ball-stud hole on the Ø3.4 boss (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. The boss wall is 0.65 on its flat: drill and tap very gently. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Tap:** the Ø1.9 lever-screw pilot in the square end: run a PT 2.5 × 6 (LIB-0029) in once and out. Tool: one PT 2.5 × 6 (LIB-0029) and a screwdriver (forms the thread; screw not in the base/README.md stock list). Check: it turns in to the depth by hand with even torque and comes out clean; no split at the hole wall.
- [ ] **Test-fit:** the shaft into its Ø12.3 frame bore from the front past the brake shoe, then out. Tool: fingers. Check: it turns with the brake's even drag and no tight spot.
#### GRIP-0278 crankshaft-curl-stud ×1 (v5d manual base, test both)
- [ ] **Clean up:** brim off (keep the brim on in print: they stand 45 tall); the drum face stays as printed (brake surface). Tool: flush cutter, deburring knife. Check: no blob or seam bump on the drum.
- [ ] **Tap:** the K2 ball-stud hole on the arm (Ø1.6, M2): drill Ø1.6 through by hand, then tap M2. Tool: Ø1.6 drill bit in a pin vise (by hand), then the M2 tap in its wrench (in stock); back off every half turn, no oil. Check: an M2 × 8 button screw turns in by hand and holds (NEEDS PRINT TEST).
- [ ] **Tap:** the Ø1.9 lever-screw pilot in the square end: run a PT 2.5 × 6 (LIB-0029) in once and out. Tool: one PT 2.5 × 6 (LIB-0029) and a screwdriver (forms the thread; screw not in the base/README.md stock list). Check: it turns in to the depth by hand with even torque and comes out clean; no split at the hole wall.
- [ ] **Test-fit:** the shaft into its Ø12.3 frame bore from the front past the brake shoe, then out. Tool: fingers. Check: it turns with the brake's even drag and no tight spot.
#### GRIP-0224 lever-hand-square7 ×2 (v5d manual base, test both)
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** start each lever on a square end by hand (about 1 mm), then pull it off. Tool: fingers. Check: it goes on with thumb pressure and does not wobble on the square.
#### GRIP-0236 lever-hand-curl-hub ×1 (v5d manual base, test both)
- [ ] **Clean up:** brim off, then deburr the bed-face edges and the bed-side ends of the holes (elephant foot, about 0.2). Tool: flush cutter, deburring knife. Check: the part lies flat on its sort-sheet outline and no first-layer lip sits inside a hole.
- [ ] **Test-fit:** start it on the curl shaft's square end (GRIP-0278), sleeve first over the drum end, about 1 mm, then pull it off. Tool: fingers. Check: the sleeve slides over the drum end; the lever does not wobble.
#### Steel: the E dowel (Ø2 × 8, made from a Ø2 × 12 LIB-0034)
- [ ] **Cut:** a Ø2 × 12 dowel (LIB-0034, in stock) to 8.0 long (a × 12 does not fit: E lies on the MCP axis between the MCP dowels). Clamp it in the vice, cut with the abrasive disc, cool it in water. Tool: rotary tool + abrasive cut-off disc (not in the base/README.md stock list), small vice, safety glasses. Check: length 8.0 (7.9 … 8.1) with calipers.
- [ ] **Chamfer:** the cut end about 0.3 × 45°, no burr left (it is pressed in cut end last). Tool: fine file or the disc's edge, then deburring tool. Check: the cut end slides into a Ø2 bore without catching; the ball (LIB-0018, Ø2 bore) slides over the dowel.
- [ ] **Check:** alternative if no cut-off disc: an 8.0 piece of M2 threaded rod (LIB-0035 stock), pressed with CA in step 1 (the ball does not turn on it). Tool: calipers. Check: 8.0 long, ends deburred.
#### Steel: the three M2 rods (LIB-0035 stock) and the curl-rod sockets
- [ ] **Cut:** M2 rod to 36.7 (knuckle rod 0, LIB-0020), 20.3 (knuckle rod 1, LIB-0021) and 11.5 (curl rod, LIB-0022) as in [Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads); deburr and run an M2 nut over each cut end. Tool: rotary tool + cut-off disc (or a fine hacksaw), file, M2 nut. Check: lengths ±0.2 with calipers; a nut runs over both ends by hand.
- [ ] **Cut:** the shanks of the two curl-rod sockets (LIB-0019) to 12 mm from the ball centre. Tool: fine saw or the cut-off disc, knife. Check: 12.0 from the ball centre (measure to the ball collar + 2.5); the bore is still open (the rod starts in it).
- [ ] **Pre-glue:** make up the rods as in [Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads) steps 2 … 3: knuckle rods with a lock nut at each end, curl rod with one nut at the horn end. Set each length by holding the rod and turning one socket on it, by half turns (0.2 mm each, M2 pitch 0.4): turning the rod itself screws it into one socket as far as out of the other (both ends right-hand), so the length does not change. Ball centres 55.21 / 38.90 / 26.57 = **over the two socket heads 62.71 / 46.40 / 34.07** (centres + 7.5, head Ø7.5; or across the ball collars, centres + 2.8: 58.01 / 41.70 / 29.37). The two eyes of each rod sit at 90° to each other: the horn-end eye faces the front (−X, its stud runs along X), the lug / E-end eye faces the side (stud along Y); half turns keep that. Lock the nuts. The curl rod's E-end socket has no room for a nut: its own self-tapped thread holds it (the socket is plastic: vault Workshop-Hardware-Stock); if it turns too easily on the rod, a small drop of gel CA on the rod thread before you screw the socket on. No Loctite: an anaerobic thread locker may not cure in a plastic thread and can craze it. Tool: calipers, 2 small spanners or pliers, gel CA if needed. Check: over the socket heads 62.71 / 46.40 / 34.07 within ±0.1 (0.2 mm, one half turn, is the finest step); eyes at 90°; **USER CHECK:** confirm on a real ball joint that the head is Ø7.5 and the collars Ø2.8 (the figures come from Pollen's simulation mesh, base/m2_ball-joint/SOURCE.md, not a vendor drawing); the balls snap in and swivel; the rods are not touched again until they go on the finger (curl rod in step 1, knuckle rods in step 9); USER CHECK the socket material and that its thread grips. Wait 10 min (gel CA handling time, if you used it: my assumption, the time on your bottle wins) before you use the part.
#### Glue for step 8 (MCP dowels, gel CA)
- [ ] **Test-fit:** the two Ø3 × 4 MCP dowels (LIB-0011) dry, loose parts: through a fork cheek hole into a reamed proximal arm hole; pull them out again. Tool: fingers. Check: the arm turns on the dowel; the dowel grips in the cheek.
- [ ] **Pre-glue:** put the gel CA and a toothpick next to the bench and read the bottle's open time; step 8 glues only the outer 1.5 mm of each dowel in the cheek, during assembly (the dowel passes the cheek into the arm, so it cannot be glued before). Tool: gel (medium) CA, toothpick. Check: the nozzle is not blocked: a drop comes out on scrap.
#### Servos: three Feetech SCS0009 (LIB-0010)
- [ ] **Check:** give the three servos IDs 1 (K0, lower knuckle), 2 (K1, upper knuckle), 3 (curl) one at a time on the bus, then drive each to its centre (position 512) and mark the ID on each case. Do this row after the other prep rows (just before the hardware count); an unpowered output turns by hand, so step 6 commands 512 again with torque on before the horns go on. Tool: Feetech bus adapter + 5 V supply + PC (see tools). Check: each servo answers on its own ID and sits at 512; the horns go on in this position (step 6), so the drawn straight pose is near the centre (README horn angle table).
#### Hardware count
- [ ] **Check:** count the bought parts against the Fastener BOM shopping list: dowels Ø3 × 4 (4), × 6 (4), × 8 (1), × 10 (2), × 16 (1), the cut E dowel, 6 ball joints, 5 M2 nuts (rod lock nuts), the M2 × 300 rod stock, 5 M2 × 8 button screws, 2 M2 washers, the three SCS0009 with their horn screws (3) and tab screws (6); test both (v5d manual base): also 3 PT 2.5 × 6 (LIB-0029) and 3 large M2.5 washers (LIB-0030). Tool: the sorting sheet. Check: every line of the shopping list is on the bench.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9036_assy-finger-metal-servo_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**0b. Bench: rods.** The three rods are made up in step 0 (prepared in step 0: cut, sockets on, ball centres set, nuts locked, the curl rod's E-end socket set), lengths as v5d's [Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads). Check them once more with calipers over the two socket heads (centres + 7.5): knuckle rod 0 62.71, knuckle rod 1 46.40, curl rod 34.07 (ball centres 55.21 / 38.90 / 26.57; ±0.1), the two eyes of each rod at 90° to each other (**USER CHECK:** confirm the Ø7.5 head on a real ball joint; it comes from Pollen's simulation mesh, not a vendor drawing). Lay them beside the frame.

![step0_rods](docs/build/step0_rods.png)

**1. Bench: the curl crank.** Snap the curl rod's E-end socket (the one without a lock nut) onto a ball, lay crank plate UP2 (GRIP-0274) down, put the ball on its E hole with the dorsal link (GRIP-0272) beside it on B, lay crank plate UP1 (GRIP-0273) on top, and press the E dowel (Ø2 × 8 made in step 0, chamfered end last) through both plates and the ball, then the B dowel (Ø3 × 8) through the plates and the link (both from +Y; tight seats in both plates). Rod and link must swing freely (prepared in step 0: E dowel cut and chamfered, the turning holes reamed, the press holes test-fitted).

![step1_crank-bench](docs/build/step1_crank-bench.png)

**2. Bench: crank into the proximal.** Slide the crank between the proximal's (GRIP-0268) root arms from the back, curl rod hanging down. Line up the Q holes and press one Ø3 × 4 Q dowel pressed into each arm from outside through the Ø3.4 access hole in the wall, until its end is **2.85 below the wall's outer face** (0.05 under the arm's outer face, as drawn): set the caliper depth rod to 2.85, or push with a spare Ø3 × 4 dowel and stop when it still stands 1.15 out of the wall face (4.0 − 2.85). Pressed in the arm, the crank plate turns on it. Press the +Y one first and check that the crank turns, then the −Y one.

Warning: do not push the Q dowels deeper; nothing stops the dowel, and past this depth it leaves its tight seat in the arm and sticks further into the crank gap; check the crank still turns freely.

![step2_proximal-bench](docs/build/step2_proximal-bench.png)

**3. Bench: middle.** Middle (GRIP-0269, ears to the back) into the proximal's fork, a Ø3 × 6 dowel into each PIP hole from outside (press in the middle's tongue, turn in the proximal's cheek) until it is flush with the cheek's outer face (drawn 0.075 under it), never deeper. Curl the middle to about 35° (PIP 35: the round dowel passes the Ø3.4 notches in the proximal's walls there; straight, the wall covers the ear hole) and press the M1 dowel (Ø3 × 10) through the ears and the dorsal link from +Y until it is centred: its end 4.0 below the proximal's wall face (0.65 under each ear face). Push the last part with a spare Ø3 × 4 dowel as punch: stop when the punch is flush with the wall face.

Warning: the PIP stubs have no stop: pressed deeper than flush, a stub's inner end (drawn 0.275 from the DIP link's lane) rubs the DIP link.

![step3_middle-bench](docs/build/step3_middle-bench.png)

**4a. Bench: DIP link on the distal.** DIP link (GRIP-0271) between the distal's (GRIP-0270) tongues, D1 dowel (Ø3 × 10) from +Y until it is centred (0.65 under each tongue face; nothing stops it, so measure both ends).

![step4a_distal-bench](docs/build/step4a_distal-bench.png)

**4b. Bench: distal.** Distal into the middle's fork, a Ø3 × 6 dowel into each DIP hole from outside until flush with the middle's cheek face (never deeper: same lane as the PIP stubs), then the P1 dowel (Ø3 × 16) from +Y through the proximal's cheeks and the DIP link's lower eye until both ends sit 1.0 under the cheek faces (push the last mm with a spare dowel as punch). The finger is now complete.

![step4b_distal](docs/build/step4b_distal.png)

**4c. Manual base first (v5d's base, no picture here; the parts are on v5d's sort sheet and in v5d's step pictures 5 … 7).** The test-both plate prints it; its prep is in step 0 (frame, hand shafts, levers).
1. Frame GRIP-0220 onto the tester's dovetail, or stand it on the bench.
2. Push the three hand shafts into the Ø12.3 bores from the front, past the brake shoes: GRIP-0276 low (+Y), GRIP-0277 middle (−Y, the one with the boss on its arm), GRIP-0278 top (+Y). Their arms point as in the finger's straight pose (as the horns in step 6).
3. Press the knuckle levers (GRIP-0224) onto the two lower square ends and the curl lever with the hub sleeve (GRIP-0236) onto the top one, sleeve first. Straight-pose angles (v5b's clocking, gen_v5 `LEVER_MID` − `LEVER_A0`): low knuckle lever to +Y and about 31° down, middle one to −Y and about 32° down, curl lever up and about 43° from vertical toward −Y; they are the zero reference for the rods (step 9b).
4. A large M2.5 washer (LIB-0030) and a PT 2.5 × 6 screw (LIB-0029) into each shaft end: snug, the lever must not be pulled tighter against the frame (prepared in step 0: the Ø1.9 pilots threaded with a PT screw once). These 3 screws and 3 washers are not in v5f's fastener list (see its note).
5. Then steps 7, 8 and 9 below on this frame (the same Ø8.2 sway bore and the same cap; the pictures show the servo frame), then step 9b.

**5. Servo frame and servos** (build it now and set it aside, or after the manual-base test). Servo frame (GRIP-0216) onto the tester's dovetail or on the bench. Push the three SCS0009 into the pockets from the front (toward +X), output spline at the front and the output shaft at the top (+Z) end of each pocket as in the picture (v5a step 6; upside down the axis is about 11 mm off), lead out through each pocket's side window: ID 1 in the lowest pocket (+Y), ID 2 in the middle (−Y), ID 3 at the top (+Y). Two tab screws each into the Ø1.6 pilots (threads formed in step 0; prepared in step 0).

![step5_frame-servos](docs/build/step5_frame-servos.png)

**6. Horns.** Connect the bus and the 5 V supply, and command each servo to position 512 with torque on (an unpowered output turns by hand, so the centring of step 0 may be lost by now). Push the horns onto the splines with the arms in the finger's straight pose: GRIP-0304 on the lowest servo, arm toward −Y and about 32° up; GRIP-0305 (the one with the boss on its arm) on the middle one, arm toward +Y and about 34° up; GRIP-0306 on the top one, arm toward −Y and about 44° down (gen_v5m `M`: horn mid-stroke direction minus the straight-pose offset). The horn bore is a plain Ø4.1, with no teeth: nothing indexes the arm, so set it by eye. Hold the horn at that angle and drive one M2 × 4 horn screw each from the front through the Ø4.1 bore into the spline; the screw's clamp alone holds the horn (**NEEDS PRINT TEST**: slip under load). Then torque off. The exact zero is set later by clamping (step 11).

![step6_horns](docs/build/step6_horns.png)

**7. Fork** (test both: on the manual base GRIP-0220 first). Fork (GRIP-0275) journal into the sway bore from the front, stop lobes down; press the cap (GRIP-0204) onto the journal from behind until the fork just turns freely. **The journal must slide in without filing** (v5d's X3 chamfers): if it still binds at the bed edge, note how much you removed. Easier alternative for step 8's dowel press: do step 8 first on the bench with the loose fork (fork cheeks on the vice jaws), then this step with fork and finger as one unit (scan_v5f's swap check slides the same unit off both frames with no overlap).

![step7_fork](docs/build/step7_fork.png)

**8. Finger into the fork, MCP dowels** (test both: on the manual base first). Dry-fit: lower the finger between the fork cheeks (curl rod hanging in front of the frame), push a Ø3 × 4 dowel in from each side through the cheek into the arm until 0.25 stands proud of the cheek, check the finger turns freely, and pull them again. Then put a small drop of gel CA on the **outer 1.5 mm** of each dowel only (the end that stays in the cheek) and press it home from outside, again to 0.25 proud: pressed and glued in the cheek, turning in the arm. Turn the finger a few times while the glue sets, then wait 10 min before step 9 (gel CA handling time: my assumption, the time on your bottle wins). (prepared in step 0: arm holes reamed, dowels dry-fitted, gel CA ready; this glue join is made here because the dowel passes the cheek into the arm.) **NEEDS PRINT TEST** (glue hold, whether the press alone holds). On a swap the fork stays on the finger, so steps 7 and 8 become: journal in, cap on.

Warning: do not push one dowel against the fork while it hangs on its journal: press both at once across the two cheeks (small clamp or parallel pliers, one dowel on each side), or use the bench alternative in step 7.

![step8_finger](docs/build/step8_finger.png)

**9. Knuckle rods on the lugs** (test both: on the manual base first). Snap the long rod's lug-end socket onto a ball and fix that ball to the proximal's −Y lug with an M2 × 8 button screw and an M2 washer (from −Y, into the tapped hole; snug, the ball must not turn). Same with the short rod on the +Y lug (prepared in step 0: lug holes drilled Ø1.6 and tapped M2).

![step9_lug-rods](docs/build/step9_lug-rods.png)

**9b. Manual base: rods on, test and zero** (test both; no picture here: v5d's steps 11 and 12 show it). Curl rod first: snap its horn-end socket (the one with the lock nut) onto a ball and screw the ball onto the top hand shaft's arm (K2) with an M2 × 8 from the front (−X); then the long rod onto the lowest shaft (K0) and the short rod onto the middle one (K1, on its boss). Test: both side levers the same way = flex, opposite = sway, top lever = curl. With the finger straight the levers must sit at their straight-pose angles from 4c; if one is off, adjust that rod at its horn end as in v5d's [Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads) step 4: horn-end socket off its stud, slacken the lock nut, turn **the socket** on the rod by half turns (0.2 mm each, M2 pitch 0.4), lock the nut with the eye back at 90° to the other end's eye, refit. Turning the rod itself does not change its length (both ends right-hand thread). This is the only place the rods are set.

**9c. Move the finger to the servo base** (test both): as in [Swapping](#swapping-the-finger-between-bases): the three stud screws out from the front, curl stud last (the balls stay in the rods' sockets); pull the cap off behind the frame; pull the finger out of the sway bore toward −X. On the servo base: journal into the sway bore from the front, the cap (or the spare) pressed on from behind until the fork just turns freely (this is step 7 without the fork work).

**10. Rods onto the horns.** Curl rod first: its horn-end socket's ball onto the top horn's stud hole with an M2 × 8 from the front (−X). Then the long rod onto the lowest horn (K0) and the short rod onto the middle one (K1, on its boss). These three screws are the ones that come out to move the finger to the other base. (prepared in step 0: the three horn stud holes drilled Ø1.6 and tapped M2.)

![step10_horn-balls](docs/build/step10_horn-balls.png)

**11. Done.** Servos K0 and K1 the same way = sway, opposite = flex; the curl servo = curl. Note: this is the reverse of v5d's levers (there, side levers the same way = flex). Power one servo at a time first and stay inside the [horn ranges](#servo-horn-angles-software-limits). (The picture looks at the back of the frame; the servos, horns and rods are on the front, −X.)

Warning: v5f has no printed MCP flexion stop: the servos are the only limit. Move each servo by ±20 steps first to see which way it turns, and never command a horn outside its range.

**Zero by clamping** (the horn bores have no teeth): bus on, all three servos at 512 with torque on, hold the finger straight, slacken the horn screw of the servo whose arm is off (the horn then turns on its spline), let the arm settle where the rod puts it, tighten, torque off. **USER CHECK:** whether the three horn screws can be reached from the front with the rods on; if not, take that horn's ball off (stud screw), re-seat the horn by eye, refit. A software offset is the fallback. Never adjust a rod on the servo base if the rods were zeroed on the manual base (9b): they fit both bases as they are. Servo base only: zero the rods as in v5d Rod zeroing before this step.

![step11_done](docs/build/step11_done.png)

### Part sizes

| Part | Name | Size x × y × z (mm, model frame) | Tell apart |
|---|---|---|---|
| GRIP-0204 | cap-journal-d8 | 3.0 × 12.0 × 12.0 |  |
| GRIP-0216 | frame-brick-servo | 40.0 × 34.0 × 97.5 | three servo pockets |
| GRIP-0268 | phalanx-proximal-dowel | 16.0 × 18.0 × 56.4 |  |
| GRIP-0269 | phalanx-middle-dowel | 18.8 × 18.0 × 43.4 |  |
| GRIP-0270 | phalanx-distal-dowel | 16.0 × 18.0 × 32.4 |  |
| GRIP-0271 | link-dip-inner-dowel | 10.7 × 2.4 × 30.3 |  |
| GRIP-0272 | link-dorsal-curl-dowel | 8.6 × 2.4 × 51.2 |  |
| GRIP-0273 | crank-plate-curl-up1-dowel | 14.2 × 4.1 × 18.8 |  |
| GRIP-0274 | crank-plate-curl-up2-dowel | 14.2 × 1.2 × 18.8 |  |
| GRIP-0275 | fork-sway-knuckle-dowel | 41.8 × 22.0 × 11.2 |  |
| GRIP-0304 | horn-knuckle-low-stud | 9.2 × 15.7 × 12.3 | long hub, plain arm (no boss) |
| GRIP-0305 | horn-knuckle-high-stud | 11.4 × 14.7 × 12.0 | long hub, Ø3.4 boss on the arm |
| GRIP-0306 | horn-curl-stud | 3.7 × 11.5 × 11.3 | flat, short arm (R 6.5) |

The v5d manual base's parts (GRIP-0220, 0276 … 0278, 0224, 0236) are in [v5d's part sizes](../v5d_metal-hardware/README.md#part-sizes).

## Not checked

- **Every fit** (v5d's dowel fits, M2 taps, MCP glue; the horn on its plain-bore spline; the servo tab screws; the cap after several swaps): fit coupons GRIP-0227 … 0235 not measured. **NEEDS PRINT TEST.**
- **Servo screws:** sizes from v5a's assumption (M2 × 4 horn screw, M2 × 6 self-tapping tab screws, supplied with the SCS0009), not checked against the servo bag: **NEEDS CHECK**. The horn screw head must be ≤ Ø3.9.
- **Servo direction and scale:** which way a rising position turns each horn and the degrees per step are not checked; the straight pose at 512 depends on the spline teeth (offset in software).
- **Servo force and backlash:** v5a's model gives the stall forces (tip ~3 N flexion, ~2.9 N curl); with v5d's ball joints the lever arms are the same, the friction is not known. Servo backlash and the spline play are not modelled (the scan has no play case on the servo base).
- **No printed MCP flexion stop:** the servos are the limit (software). A wrong command can drive the finger past MCP 90 until a part touches (v5d's verify lists the first contact past 90.5).
- **Finger-side pairs** are not rescanned here (they are v5d's parts at v5d's kinematics, scanned by scan_v5d); the scan here has every pair with a base body in it (frame, servos, horns, horn hardware).
- **Swap** checked as a straight pull at the straight pose on the meshes; handling (snapping sockets on and off, the cap's hold) is a print test.
- K1 stud boss on GRIP-0305 (0.65 wall on its flat) under the screw torque and the rod load; tree-support removal from its arm. **NEEDS PRINT TEST.**
- PLA for horns and hand shafts on the test plates: fine for a test; for a finger to keep, print them in PETG.
- Ball joint dimensions and the 25.9° swing limit are from listings (as v5d).
- **v5d's play reliefs on the horns:** the generator cuts v5d's play-relief boxes into the horns where v5d cut them into the hand shafts; one of them (GRIP-0305 `play_relief_0020_R_0`: the K0 rod LIB-0020 against v5d's GRIP-0277) lies where the horn has no material and cuts nothing. The verifier lists it instead of failing it; the horn-in-shaft boolean and the servo-base scan cover that region.
