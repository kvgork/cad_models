# v5e: v5d with a flexure sway joint (GRIP-9032)

The print kit of the [flexure sway concept](../concepts/v5_flex_sway/README.md). The user asked on 2026-12-16: "Make a new concept based on v5d but then instead of a big axle for swaying the arm use a fleible hinge to make it more robust with less moving parts". When asked how, the user answered: "Try and compare different methods, but the point of rotations must stay at the same place as much as possible."

The user made four decisions on 2026-12-17:
- flexure **XSC** (comb cross-spring, ±30°, 5 strips 1 2 1 2 1, L 20, t 0.9);
- placement **A**: one printed part holds the fork, the flexure and a foot; the foot sits in a slot of a modified frame, and a flange is held by 2 × PT 2.5 × 8;
- hard-push buckling: "accept for now but note it" (see [Known risk](#known-risk-the-leaves-buckle-under-a-hard-push));
- PLA test print first, as a full print kit.

Everything else is [v5d](../v5d_metal-hardware/README.md) (GRIP-9031): the finger, dowels, ball-joint rods, hand shafts, brake and levers. Hardware as v5d since 2026-12-19: P1 is a **Ø3 × 16** dowel (LIB-0033, in stock; was × 18), and the E axle a Ø2 × 8 **cut from an in-stock Ø2 × 12** (a × 12 does not fit, see v5d's "Hardware in stock"). The frame GRIP-0220 becomes **GRIP-0279**, the fork GRIP-0275 and its cap GRIP-0204 become one part, **GRIP-0280**, and v5d's sway tower, its Ø8.2 bore and the cap are gone.

This is an X1 kit. It is CAD-checked but **not printed**. Every fit, the leaf stiffness and the leaf life are **NEEDS PRINT TEST** (see [Not checked](#not-checked)).

**Tools**
- Generator: `tools/gen_v5e.py`. It runs `gen_v5d.build()` with `finish_e` and leaves v5d's script byte-identical.
- Flexure model: `tools/flexsway_v5e.py` writes `tools/flexsway_v5e_results.json`.
- Free-space probe for the side walls: `tools/probe_v5e.py`.
- Split of the flexure part (rigid fork / leaves / clamped foot): `tools/split_v5e.py`.
- Check: `python3 articulated_finger/tools/verify_v5e.py` writes [cad/GRIP-9032_assy-finger-flex-sway.verify.log](cad/GRIP-9032_assy-finger-flex-sway.verify.log) (40/40 PASS).
- Collision scan with play and the FE pivot shift: `python3 articulated_finger/tools/scan_v5e.py` writes [cad/GRIP-9032_assy-finger-flex-sway.scan.verify.log](cad/GRIP-9032_assy-finger-flex-sway.scan.verify.log) (8/8 PASS).
- Pictures: `tools/build_guide_v5e.py`. Plate support settings: `tools/plate_settings_v5e.py`.

## Spec (written before the build)

| Item | Requirement | Measured / computed | Source |
|---|---|---|---|
| Sway range | ±20°, ended by rigid stops (the fork's arms on two frame pads), never by the flexure | first contact at **+20.0 / −20.0°** with the FE pivot shift (rigid fork vs frame, foot and flange screws); ≥ 0.303 mm clear for \|sway\| ≤ 18 | v5d |
| Point of rotation | stays at v5d's sway axis (x 0, y 0, z 60.5); shift smaller than the v5d journal's float (0.41) | pivot shift **0.233 mm** over ±20 (PLA, unloaded); 0.220 at Fz 14 N, 0.172 at Fz 60 N | user ("point of rotations must stay at the same place") |
| Restoring torque | below what the brakes hold (2 shafts × 71.1 N·mm × 0.85 = 121 N·mm) | **65.8 N·mm PLA** (0.54 × hold), 37.6 N·mm PETG | v5d brake estimate |
| Leaf strain | ≤ 1.0 % PLA | **0.86 %** | my assumption for long life |
| Hold load Fz 14 N (rods at the brake limit) | no buckling | ratio **0.32–0.78** depending on how the sway is held (below 1: no buckling) | eigenanalysis below |
| Hard push Fz 60 N | – | **buckles** (ratio 1.39 / 1.41; leaf stress 46 MPa ≈ PLA strength) | user: "accept for now but note it" |
| Print rule | layers never sheared or peeled by the main load | leaves: bend axis = build Z (fine). MCP side: loaded across the layers, so side walls were added. Worst layer interface **1.03 MPa at Fz 14, 4.42 MPa at Fz 60** (targets 1.5 / 5.0) | user rule 2026-12-11 |
| Space | no other body reaches the new geometry over the v5d pose grid (with shaft play and the swept fork) | scan_v5e (8/8 PASS: no overlap in 301 scanned pairs, cases 0–4), leaf-zone check | v5d scan |
| Foot fit | foot in slot 0.1 per side; bed-face mouth relief 0.3 / 0.2 for elephant foot | drawn | NEEDS PRINT TEST |
| Mass (PLA 1.24 g/cm³, solid volume) | – | GRIP-0280 **6.41 cm³ ≈ 8.0 g**; GRIP-0279 64.78 cm³ ≈ 80.3 g (v5d: fork 2.50 + cap 0.18 + frame 67.78 cm³) | CAD volume × density; slicer grams under [Print plates](#print-plates) |

## What changed against v5d

| | v5d (GRIP-9031) | v5e |
|---|---|---|
| Sway joint | Ø8 journal on the fork GRIP-0275, turning in the frame's Ø8.2 bore, cap GRIP-0204 pressed on behind | **XSC flexure**: five 0.9 × 20 leaf strips (two directions at ±30°, crossing on the sway axis), between the fork block and a foot. **No sliding surfaces** |
| Printed parts in the sway joint | fork + cap + frame (3) | flexure part GRIP-0280 + frame GRIP-0279 (2), plus 2 PT 2.5 × 8 screws |
| Kit | 16 prints from 15 STLs | 15 prints from 14 STLs |
| Stops | fork arms on the frame pads at ±20 | the same idea: the pads are the arms' undersides at ±20, **plus the FE pivot shift at the stop**, so the arms land flat |
| Fork MCP side | GRIP-0275 | the same up to x 15.5 (checked against the mesh). Changes: MCP teardrops point −X, the lobes have a 45° underside, and there are **side walls** (below) |
| Frame | GRIP-0220 with sway tower, bore and pads | GRIP-0279: tower and bore gone; a flexure frame block with the pads, a foot slot, 2 Ø1.9 × 7.5 pilots |
| Pivot accuracy | 0.1 radial play, tilting on the lands: ≤ 0.41 float | no play; the pivot moves 0.233 on a fixed curve over ±20 |
| Feel | free (friction) | springs back toward straight: 65.8 N·mm at 20° in PLA. The brakes hold 121, so a swayed finger stays where you put it, but the levers feel a spring. **NEEDS PRINT TEST** |

### Part numbers

| v5d | v5e | Why new |
|---|---|---|
| GRIP-0220 frame | **GRIP-0279** frame-brick-flex-slot | tower, bore and pads gone; flexure block, foot slot, pilots |
| GRIP-0275 fork + GRIP-0204 cap | **GRIP-0280** fork-flexure-xsc | journal → flexure + foot + flange; side walls |
| all other parts (0224, 0236, 0268 … 0274, 0276 … 0278) | same | unchanged; verify_v5e shows their STLs are byte-identical to v5d's exports |

Assembly: **GRIP-9032**. Allocated 2026-12-17: GRIP-0279, GRIP-0280, GRIP-9032.

## The flexure part GRIP-0280

![build step 7](docs/build/step7_flexure.png)

- **Leaves:** 5 strips along X, 1 2 1 2 1. Direction 1 (+30°) is 3 strips, 2.68 + 2.68 + 4.18 = 9.55 wide in total. The bed-most strip runs on to the flange back at x 37.3 because the part prints on that face. Direction 2 (−30°) is 2 × 4.03 = 8.05. Each strip is 0.9 thick (2 perimeters at 0.4) and 20 long, with 0.8 gaps between strips, so the two directions never touch. Both directions cross on the sway axis.
- **Print:** the +X face (flange back) goes on the bed. The sway axis (X) is then build Z, so each leaf is a stack of full layers in its own bending plane. The four strips that do not touch the bed start on a 20 mm bridge between the fork block and the foot. `tools/islands.py` finds no island (each strip joins both blocks in its first layer). Bridge quality is **NEEDS PRINT TEST**.
- **Side walls (checker finding, 2026-12-17):** with +X on the bed, the cheeks and ribs that carry the MCP loads back to the flexure block are loaded **across** the layers. The concept's ribs had 2.6 MPa at Fz 14 and 11.0 MPa at Fz 60 on the worst layer interface (x 16.45), which breaks the user's rule "layers never sheared". v5e adds a wall on each side, `gen_v5e.WALL_XZ`:
  - It spans \|y\| 8.4 … 12 and x 2 … 16.6. Its height runs from z −5.7 (−3.2 at x 13 … 14.3, −1.9 next to the arms, where the stop pads come close at ±20) up to +2.0, and up to the block top (+12.66) from x 10.
  - The inner part starts 45° in from the arm, so no layer starts in mid-air.
  - The walls sit only in space that no other body reaches. `probe_v5e.py` checked this over all 8568 poses, with 0.5 clearance, the shaft play and an FE-shift margin; verify_v5e checks every new wall surface point against the probe.
  - Interlayer stress with the walls, from `flexsway_v5e.interlayer` on the exported STL (normal stress from N and biaxial bending per section):

| Load (at the MCP centre) | worst section | σ max (MPa) | target |
|---|---|---|---|
| Fz 14 N (hold) | x 16.45, A 132.2 mm² | **1.03** | ≤ 1.5 |
| Fz 60 N (hard push) | x 16.45 | **4.42** | ≤ 5.0 |
| Fy 5 N / Mz 100 N·mm / Fx 5 N | | 0.08 / 0.76 / 0.02 | |
| Block x 16.5 … 37 (all load through the block, upper bound) | x 37.0 | 0.89 / 3.81 | |

  The targets assume ~15 MPa PLA layer bonding (low end), so the safety factors are ~10 at hold and ~3 at peak (my assumption). The alternative would have been to **split** the fork from the flexure: the cheeks would print flat as in v5d and be screwed or pinned to a flexure part. That costs one more part and a joint with play in the pivot path, so I did not build it. **Open decision** if the walls are unwanted.
- **Foot and flange:** the foot (\|y\| ≤ 6.02, z −13 … −8.66 about the MCP) sits in a frame slot with 0.1 per side. The slot is **open above the foot**, so the part goes **in from above**. It cannot slide in from behind: the fork's MCP lobes (z −7.2) run into the frame's stop pads 16.8 mm out, and the foot is 19.4 long (verify_v5e logs both paths). The 1.5 flange lies on the frame back. Two PT 2.5 × 8 go through Ø2.7 holes into Ø1.9 × 7.5 pilots, engaging 6.5 mm. The slot mouth on the frame's bed face is relieved 0.3 per side (first 0.2 mm) and 0.2 (next 0.2 mm) against elephant foot. Next to the mouth, the pilot wall is 0.5 / 0.6 (0.8 deeper in). **NEEDS PRINT TEST:** the foot fit, the screw length (the tip ends 1.0 above the pilot bottom), and the pilot wall at the mouth.

## Known risk: the leaves buckle under a hard push

The user accepted this on 2026-12-17: "accept for now but note it". There is **no catcher**.

Linear buckling eigenanalysis (`flexsway_v5e.buckle`): the 3D leaf frame with a consistent geometric stiffness per beam, K + λ K_g = 0, under the MCP loads. Self-test: a clamped-free column gives π²EI/4L² (ratio 1.000). The concept used 4π²EI/L² per strip (clamped-clamped). That only matches here when the sway rotation is held rigidly. The checker asked for the effective-length factor to be justified, so three boundary conditions were run:

| How the sway rotation is held | critical Fz | Fz 14 N (hold) | Fz 60 N (hard push) |
|---|---|---|---|
| leaves only (fork free to sway: brakes released, rods slack) | 18.1 N | **0.78**, no buckling (thin margin) | 3.32 |
| rods, 5000 N·mm/rad (my estimate of the lug / horn / ball path) | 42.5 N | 0.33 | 1.41 |
| held rigidly | 43.3 N | 0.32 | 1.39 |

At the hold load the leaves do not buckle in any case. A push of about 43 N (18 N with the sway completely free) buckles the comb sideways. The MCP centre then moves ~1 mm or more and the leaf stress reaches ~46 MPa, about PLA's strength. Do not push the fingertip hard in PLA. If it buckles in use, the later options are:
- a **catcher lip** on the frame under the fork arms (a gap of ~0.3 over the sway range, so the frame takes the overload);
- **PETG leaves at 1.2 mm**: buckling load × ~1.4 (t³, E 2000 vs 3500), with strain 1.15 % (PETG allows 2 %) and the torque at 20° rising to ~89 N·mm.

## Checks

`verify_v5e.py` (40/40 PASS) runs verify_v5d's checks on the v5e build:
- joints solve, and every drive matches the analytic model;
- MCP / crank ranges, and sway free to the stops with GRIP-0280 / frame left out;
- 63 bodies at 16 poses without overlap; thread engagement (flange screws 6.5); 13 dowel seats; ball-joint swing; dowel insertion.

On top of that:
- 14 parts exported; v5d's 12 byte-identical;
- no layer islands;
- `fasteners.json` == script;
- the flexure checks.

The full table is in the log.

| Check (short) | Result |
|---|---|
| leaves exist (part − rigid fork − foot/flange) | 316.8 mm³ = t × L × (9.55 + 8.05) |
| MCP side = v5d's GRIP-0275 (x < 15.5) except teardrops, lobe cuts, side walls | 0 / 0 points off |
| side walls in probed free space | 26096 new wall surface points, 0 in a voxel any other body reaches |
| interlayer stress | 1.03 / 4.42 MPa (Fz 14 / 60) |
| flange screw pilot walls | 0.8 solid round each pilot, 0.5 in the 0.4 mm bed-face mouth (0 of 384 / 128 ring points outside) |
| foot slot mouth (frame to foot, bands 0–0.2 / 0.2–0.4 / 0.4–0.6 / 0.6–0.8 mm in front of the bed face) | 0.4 / 0.3 / 0.1 / 0.1 |
| rigid fork vs frame, foot, flange screws, ±18 with FE shift / first contact | ≥ 0.303 / ±20.0 |
| deformed leaves (2D FE, unloaded + Fz 14) vs both blocks | ≥ 1.27 |
| part goes in from above, frame + shafts in place | no contact (flange slides 0.05 off the frame back); from behind the MCP lobes hit the frame 16.55 mm out (foot 19.4 long) |
| flange screws reachable from behind with a Ø5 driver | 3.5 / 2.85 mm clear |

**Collision scan with play and the FE shift** (`scan_v5e.py`, 8/8 PASS):
- Grid: v5d's 17 sway × 21 MCP × 24 crank poses, case 0 drawn plus 4 play cases.
- GRIP-0280 is split into its rigid fork part, which moves with the fork group, and its foot + flange, a FOOT body that stays with the frame.
- The fork group is translated at each pose by the FE pivot shift (kin sway s = flexure φ −s), so the whole finger rides on the shifted fork.
- Scanned pairs:
  - every pair with GRIP-0279, the rigid GRIP-0280, FOOT and the LIB-0028 screws;
  - every pair between the fork chain and the frame / shaft / rod side that v5d's scan found closer than 0.40.
- Every other pair reuses v5d's results. Those bodies' STLs are byte-identical to v5d's scan STLs, which the log checks. v5d's drawn case 0 held only 8 named pairs, so for the drawn pose the reuse rests on v5d's play cases 1–4. The closest reused pair is v5d's M2 nut on rod 2 at 0.002 from the proximal (GRIP-0268), as in v5d's Not checked.
- The leaf zone (between the fork block and the foot) is checked separately: it is taken both frame-fixed and moving with the shifted fork at every pose, and no other body comes within 0.3 of it.
- The log records the sha256 of the script, the .sc and every scanned STL.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**15 prints from 14 STL files.** Quantities counted from the assembly `cad/GRIP-9032_assy-finger-flex-sway.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 2 | `GRIP-0224_lever-hand-square7_X1.stl` | LEVER, HAND, 30 LONG, SQUARE 7 PRESS HOLE, THUMB PAD | PETG, FDM |
| 1 | `GRIP-0236_lever-hand-curl-hub_X1.stl` | LEVER, HAND, CURL, SQUARE 7 PRESS HOLE, D14.2 HUB SLEEVE OVER THE DRUM TO 0.5 FROM THE FRAME (CURL SHAFT RETENTION), THUMB PAD, REPLACES ONE GRIP-0224 | PETG, FDM |
| 1 | `GRIP-0268_phalanx-proximal-dowel_X1.stl` | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT FOR D3 STEEL DOWELS (PRESS 3.1 / TURN 3.02) + M2 BALL STUDS (TILTED LUG SEATS TAPPED M2), Q ACCESS 3.4, M1 NOTCH, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0269_phalanx-middle-dowel_X1.stl` | PHALANX, MIDDLE 25, AS GRIP-0201 WITH D3 STEEL DOWEL HOLES (PRESS 3.1 / TURN 3.02), ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0270_phalanx-distal-dowel_X1.stl` | PHALANX, DISTAL 22, AS GRIP-0202 WITH D3 STEEL DOWEL HOLES (PRESS 3.1), ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0271_link-dip-inner-dowel_X1.stl` | LINK, DIP, INNER, AS GRIP-0165 WITH D3 DOWEL TURNING HOLES 3.02 + BED LEAD-INS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0272_link-dorsal-curl-dowel_X1.stl` | LINK, DORSAL, AS GRIP-0207 WITH D3 DOWEL TURNING HOLES 3.02, CUT ROUND THE E BALL SOCKET, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0273_crank-plate-curl-up1-dowel_X1.stl` | PLATE, BELL CRANK, CURL, +Y SIDE (UP1), AS GRIP-0205 X2 WITH D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0274_crank-plate-curl-up2-dowel_X1.stl` | PLATE, BELL CRANK, CURL, -Y SIDE (UP2, MIRROR OF GRIP-0273), D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0276_crankshaft-knuckle-low-stud_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (LOWER KNUCKLE INPUT), M2 TAPPED BALL STUD, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0277_crankshaft-knuckle-high-stud_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 10.5 (UPPER KNUCKLE INPUT), D3.4 BOSS 2.2 PROUD WITH M2 TAPPED BALL STUD AND K2 CLEARANCE FLAT, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0278_crankshaft-curl-stud_X1.stl` | SHAFT, HAND, D12 DRUM + HORN R 6.5 (CURL INPUT), M2 TAPPED BALL STUD, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | PETG, FDM |
| 1 | `GRIP-0279_frame-brick-flex-slot_X1.stl` | FRAME, AS GRIP-0220 WITHOUT SWAY TOWER / D8.2 BORE / PADS: FLEXURE FRAME BLOCK WITH SWAY STOP PADS (FE PIVOT SHIFT AT 20 DEG), FOOT SLOT 0.1 PER SIDE, 2 PT 2.5 PILOTS D1.9 X 7.5, ARTICULATED FINGER V5E | PETG, FDM |
| 1 | `GRIP-0280_fork-flexure-xsc_X1.stl` | FORK, SWAY FLEXURE: GRIP-0275 MCP SIDE + COMB CROSS-SPRING XSC (5 STRIPS 1 2 1 2 1, +-30 DEG, L 20, T 0.9) + FOOT + FLANGE FOR 2 PT 2.5 X 8, ARTICULATED FINGER V5E | PLA/PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

All bought hardware, counted from the assembly by `gen_v5e.write_fasteners` and checked against the script by verify_v5e. It is v5d's list without the cap, plus the 2 flange screws. CAD models of every item are in [base/](../../base/README.md).

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
All bought hardware of v5e (counted from the assembly script, gen_v5e.write_fasteners): v5d's list plus the 2 flange screws of the flexure part; the cap GRIP-0204 is gone (it was printed). Buy stock, not cut lengths: one M2 x 300 threaded rod covers all three rods. Dowel holes: press 3.1 (CA glue if loose), turning 3.02 (ream 3.0 H7). M2 ball studs: drill 1.6, tap M2. MCP dowels: CA in the fork cheek. Curl rod: its E-end socket has no room for a nut and holds on its own self-tapped plastic thread (gel CA only if it turns easily; no Loctite on the plastic sockets). Fits not printed yet: NEEDS PRINT TEST (fit coupons GRIP-0227..0235 first).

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
| 2 | PT screw 2.5 x 8, pan washer head, WN 1411 (LIB-0028) |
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
| 2 | PT screw 2.5 x 8, pan washer head, WN 1411 (LIB-0028) | flexure part GRIP-0280: through the flange (D2.7) into the frame back (D1.9 x 7.5 pilots), 6.5 mm in the frame. Length NEEDS CHECK against the pilot (tip 1.0 above its bottom) |
<!-- fasteners:end -->

## Print plates

All plates are in `exports/plates/` (X2D, Textured PEI). Orientation comes from `print_orient.json`, which notes each part's load direction.
- `GRIP-9032_assy-finger-flex-sway_plate1-petg_X1.3mf`: the whole kit, 15 parts, PETG HF, **~60 g, ~142 min**. Sliced on 2026-12-17 with 0 slicer warnings after the support settings below (plain plate + per-object settings sliced to G-code with the Bambu CLI by the main session: 59.8 g / 142 min; the project file itself holds no slice data).
- `GRIP-9032_assy-finger-flex-sway_test_plate1-pla_X1.3mf`: the same 15 parts in PLA Basic for the test print (the user prints test bodies in PLA), **~61 g, ~134 min**, 0 warnings (G-code slice 2026-12-17: 60.6 g / 134 min). GRIP-0280 in PLA is the part to try first: leaf feel, bridges, foot fit.
- **Support on one part only**, as in v5d: GRIP-0277 gets tree support from the build plate, set by `tools/plate_settings_v5e.py` after `tools/plates.py`. Before that step the Bambu CLI printed "It seems object GRIP-0277_crankshaft-knuckle-high-stud_X1#1 has floating cantilever" on both plates. After it, the re-slice reports 0 warnings.
- **GRIP-0280 prints on its flange back (+X)**, leaves vertical. It stands 40 mm tall on a 24 × 26 mm footprint (the flange, the foot and the bed-most strip touch the bed): keep the slicer brim on.
- Nothing was uploaded and no print was started. A human starts every print.

## Build plan

Sorting sheet with 1:1 outlines of the printed parts: [docs/GRIP-9032_assy-finger-flex-sway_sort-sheet_A4.pdf](docs/GRIP-9032_assy-finger-flex-sway_sort-sheet_A4.pdf). All preparation (reaming the Ø3.02 turning holes, tapping the five M2 stud holes, pre-forming the screw threads, cutting the E dowel and the rods, test-fitting every press hole and the flexure foot in the frame slot) is **step 0** below.

[![Sorting sheet](docs/GRIP-9032_assy-finger-flex-sway_sort-sheet_A4_p1.png)](docs/GRIP-9032_assy-finger-flex-sway_sort-sheet_A4.pdf)

*Sorting sheet (click for the PDF; print at 100 %).*

**Directions** (every picture shows them in its bottom-left corner):
- **+Z** is up, toward the fingertip.
- **−X** is the palm side: the front of the frame, where the shaft arms and the rods are.
- **+X** is the back, where the levers are.
- **±Y** are the two sides.

Each picture colours the parts that step adds and names them on the right. Arrows show which way a part is pushed. Grey parts are already in place.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do all of this to the loose parts before step 0b, so the build never stops for a reamer, a tap, a cut or glue, and a part that fails its check shows up now. Every fit here is drawn, not printed: **NEEDS PRINT TEST** (fit coupons GRIP-0227 … 0235 first). No dowel can be pressed in beforehand: each one passes through the part it turns in, so the press fits are only started 1 mm and pulled out again. The picture colours 8 of the parts with reaming, tapping or fit work (the most it shows); the checklist below is the full list.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Needle files: bed-edge lips on fit faces (never on a drum or brake face); Hand reamer Ø3.0 H7 + tap wrench (NOT confirmed in stock: base/README.md says not stated; ask or buy before the build. Without it the Ø3.02 turning holes stay as printed, about 2.9, and bind; NEEDS PRINT TEST with fit coupon GRIP-0228. If a dowel binds in a reamed hole: open it by hand with a Ø3.05 drill (coupon GRIP-0228 decides; USER CHECK)): the dowel turning holes; M2 tap + tap wrench (base/README.md In stock: yes): the five ball-stud holes; Ø1.6 drill bit in a pin vise (by hand) (not in the base/README.md stock list; which tap drills came with the taps is not stated): opening the stud holes before tapping; Rotary tool with an abrasive cut-off disc, safety glasses (not in the base/README.md stock list): cutting the hardened Ø2 dowel (a saw will not cut it) and the M2 rod; Fine file or a deburring tool for metal: chamfering the cut dowel, deburring rod ends; 2 × M2 nut (LIB-0023): running over each cut rod end to clean the thread; Small vice or a flat tool: press fits (push straight); a spare Ø3 × 4 dowel or a Ø2.5 … 3 pin punch as punch for the Q, M1 and P1 depths; 1 × PT 2.5 × 8 (LIB-0028) and 1 × PT 2.5 × 6 (LIB-0029) (not in the base/README.md stock list): pre-forming the screw threads; Thin + gel (medium) CA glue, toothpick (not in the base/README.md stock list): loose press fits, the MCP dowels (step 9), the curl rod's E-end socket only if it turns too easily (no Loctite: the sockets are plastic); Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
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
#### GRIP-0280 fork-flexure-xsc ×1
- [ ] **Clean up:** brim off the flange, foot and bed-most strip with a knife only; never file or bend a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: all five leaf strips whole and straight, none touching another, the block or the foot; the bridged strips have no sagging loops.
- [ ] **Test-fit:** the foot down into the frame's (GRIP-0279) slot from above, by hand, before anything else is on the frame; then lift it out. Tool: fingers. Check: it drops in by hand and the flange lies flat on the frame back. If it binds, note where and how much you removed (NEEDS PRINT TEST).
#### GRIP-0279 frame-brick-flex-slot ×1
- [ ] **Clean up:** brim off; deburr the bed-side edges of the three Ø12.3 shaft bores and the foot slot; the brake leaves stay as printed (no filing on the shoes). Tool: flush cutter, deburring knife. Check: no lip in the bores or the slot; each brake leaf moves when pressed and is not cracked.
- [ ] **Tap:** the two Ø1.9 × 7.5 flange-screw pilots in the frame back: run a PT 2.5 × 8 (LIB-0028) in about 6 mm (tape flag on the screw) and out again, flexure part NOT on. Never to the head here: the pilot is 7.5 deep and the screw 8 long (the flange takes the rest; screw length NEEDS CHECK). Step 7 then only follows the thread. Tool: one PT 2.5 × 8 (LIB-0028) and a screwdriver (forms the thread; screw not in the base/README.md stock list). Check: it turns in to the depth by hand with even torque and comes out clean; no split at the hole wall.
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
- [ ] **Cut:** M2 rod to 36.7 (knuckle rod 0, LIB-0020), 20.3 (knuckle rod 1, LIB-0021) and 11.5 (curl rod, LIB-0022) as in [Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads); deburr and run an M2 nut over each cut end. Tool: rotary tool + cut-off disc (or a fine hacksaw), file, M2 nut. Check: lengths ±0.2 with calipers; a nut runs over both ends by hand.
- [ ] **Cut:** the shanks of the two curl-rod sockets (LIB-0019) to 12 mm from the ball centre. Tool: fine saw or the cut-off disc, knife. Check: 12.0 from the ball centre (measure to the ball collar + 2.5); the bore is still open (the rod starts in it).
- [ ] **Pre-glue:** make up the rods as in [Rod zeroing](../v5d_metal-hardware/README.md#rod-zeroing-length-set-by-the-threads) steps 2 … 3: knuckle rods with a lock nut at each end, curl rod with one nut at the horn end. Set each length by holding the rod and turning one socket on it, by half turns (0.2 mm each, M2 pitch 0.4): turning the rod itself screws it into one socket as far as out of the other (both ends right-hand), so the length does not change. Ball centres 55.21 / 38.90 / 26.57 = **over the two socket heads 62.71 / 46.40 / 34.07** (centres + 7.5, head Ø7.5; or across the ball collars, centres + 2.8: 58.01 / 41.70 / 29.37). The two eyes of each rod sit at 90° to each other: the horn-end eye faces the front (−X, its stud runs along X), the lug / E-end eye faces the side (stud along Y); half turns keep that. Lock the nuts. The curl rod's E-end socket has no room for a nut: its own self-tapped thread holds it (the socket is plastic: vault Workshop-Hardware-Stock); if it turns too easily on the rod, a small drop of gel CA on the rod thread before you screw the socket on. No Loctite: an anaerobic thread locker may not cure in a plastic thread and can craze it. Tool: calipers, 2 small spanners or pliers, gel CA if needed. Check: over the socket heads 62.71 / 46.40 / 34.07 within ±0.1 (0.2 mm, one half turn, is the finest step); eyes at 90°; **USER CHECK:** confirm on a real ball joint that the head is Ø7.5 and the collars Ø2.8 (the figures come from Pollen's simulation mesh, base/m2_ball-joint/SOURCE.md, not a vendor drawing); the balls snap in and swivel; the rods are not touched again until they go on the finger (curl rod in step 1, knuckle rods in step 10); USER CHECK the socket material and that its thread grips. Wait 10 min (gel CA handling time, if you used it: my assumption, the time on your bottle wins) before you use the part.
#### Glue for step 9 (MCP dowels, gel CA)
- [ ] **Test-fit:** the two Ø3 × 4 MCP dowels (LIB-0011) dry, loose parts: through a fork cheek hole into a reamed proximal arm hole; pull them out again. Tool: fingers. Check: the arm turns on the dowel; the dowel grips in the cheek.
- [ ] **Pre-glue:** put the gel CA and a toothpick next to the bench and read the bottle's open time; step 9 glues only the outer 1.5 mm of each dowel in the cheek, during assembly (the dowel passes the cheek into the arm, so it cannot be glued before). Tool: gel (medium) CA, toothpick. Check: the nozzle is not blocked: a drop comes out on scrap.
#### Hardware count
- [ ] **Check:** count the bought parts against the Fastener BOM shopping list: dowels Ø3 × 4 (4), × 6 (4), × 8 (1), × 10 (2), × 16 (1), the cut E dowel, 6 ball joints, 5 M2 nuts (rod lock nuts), the M2 × 300 rod stock, 5 M2 × 8 button screws, 2 M2 washers, 3 PT 2.5 × 6, 3 large M2.5 washers, 2 PT 2.5 × 8. Tool: the sorting sheet. Check: every line of the shopping list is on the bench.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9032_assy-finger-flex-sway_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

The bench steps 0b to 4b build the finger (rods, crank, proximal, middle, distal) exactly as in v5d; the parts and dowels are the same, so the text is repeated here in full.

**0b. Bench: rods.** The three rods are made up in step 0 (prepared in step 0: cut, sockets on, ball centres set, nuts locked, the curl rod's E-end socket set). Check them once more with calipers over the two socket heads (centres + 7.5): knuckle rod 0 62.71, knuckle rod 1 46.40, curl rod 34.07 (ball centres 55.21 / 38.90 / 26.57; ±0.1), the two eyes of each rod at 90° to each other (**USER CHECK:** confirm the Ø7.5 head on a real ball joint; it comes from Pollen's simulation mesh, not a vendor drawing), and lay them beside the frame.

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

**5. Frame.** Put the frame (GRIP-0279) onto the tester's dovetail, or on the bench.

![step5_frame](docs/build/step5_frame.png)

**6. Hand shafts.** Push the three shafts into the Ø12.3 bores from the front, past the brake shoes:
- GRIP-0276 low (+Y);
- GRIP-0277 middle (−Y, the one with the boss);
- GRIP-0278 top (+Y).

![step6_shafts](docs/build/step6_shafts.png)

**7. Flexure fork (new).**

Warning: do this **before the levers** (step 8): they would block the flange and its screws.
1. Hold the flexure part (GRIP-0280) above the frame, flange to the back.
2. Lower the foot straight down into the slot behind the shafts, until the flange lies flat on the frame back and the foot sits on the slot bottom.
3. Drive the two PT 2.5 × 8 screws through the flange into the frame from behind (+X). Stop when they are snug: they follow the thread pre-formed in the Ø1.9 pilots (prepared in step 0: pilots threaded, the foot test-fitted in the slot).
4. Sway the fork by hand to both stops. It should spring back to straight and land on both pads flat.
5. **Check the leaves:** none may touch another, the block or the frame.

**NEEDS PRINT TEST:**
- the foot fit;
- the screw length;
- whether the flange pulls the foot tight without bending the frame back.

![step7_flexure](docs/build/step7_flexure.png)

**8. Levers.** With the arms as in step 6 (finger straight):
1. Press the knuckle levers (GRIP-0224) onto the two lower square ends, and the curl lever with the hub sleeve (GRIP-0236) onto the top one. Straight-pose angles (v5b's clocking, gen_v5 `LEVER_MID` − `LEVER_A0`): low knuckle lever to +Y and about 31° down, middle one to −Y and about 32° down, curl lever up and about 43° from vertical toward −Y; they are the zero reference for the rods (step 12).
2. Put a large washer and a PT 2.5 × 6 screw into each shaft end (Ø1.9 pilot, thread pre-formed in step 0): snug, the lever must not be pulled tighter against the frame.

![step8_levers](docs/build/step8_levers.png)

**9. Finger into the fork, MCP dowels** (prepared in step 0: arm holes reamed, dowels dry-fitted, gel CA ready; the glue join is made here because the dowel passes the cheek into the arm). Dry-fit: lower the finger between the fork cheeks (curl rod hanging in front of the frame), push a Ø3 × 4 dowel in from each side through the cheek into the arm until 0.25 stands proud of the cheek, check the finger turns freely, and pull them again. Then put a small drop of gel CA on the **outer 1.5 mm** of each dowel only (the end that stays in the cheek) and press it home from outside: pressed and glued in the cheek, turning in the arm. Turn the finger a few times while the glue sets, then wait 10 min before step 10 (gel CA handling time: my assumption, the time on your bottle wins). **NEEDS PRINT TEST** (glue hold, whether the press alone holds). Pressing on the bench (finger into the loose flexure part before step 7) is not checked for v5e: **USER CHECK** whether the finger can go on GRIP-0280 first and the unit then drop into the frame.

Warning: hold the fork while you press: the flexure is not a stop in Y. Push against the cheek you are pressing, not against the leaves; stop at 0.25 proud of the cheek.

![step9_finger](docs/build/step9_finger.png)

**10. Knuckle rods on the lugs.** Snap the long rod's lug-end socket onto a ball and fix that ball to the proximal's −Y lug with an M2 × 8 button screw and an M2 washer (from −Y, into the tapped hole; snug, the ball must not turn). Same with the short rod on the +Y lug (prepared in step 0: lug holes drilled Ø1.6 and tapped M2).

![step10_lug-rods](docs/build/step10_lug-rods.png)

**11. Rods onto the hand shafts.** Curl rod first: snap its horn-end socket (the one with the lock nut) onto a ball and screw the ball onto the top shaft's arm with an M2 × 8 from the front (−X). Then the long rod onto the lowest shaft (K0) and the short rod onto the middle one (K1, on its boss) (prepared in step 0: the three stud holes drilled Ø1.6 and tapped M2).

![step11_horn-balls](docs/build/step11_horn-balls.png)

**12. Done.** Both side levers the same way = flex, opposite = sway, top lever = curl. With the finger straight, the flexure holds the sway at 0 by itself. Check straight: with the finger straight the levers should sit at their straight-pose angles (v5b's clocking, gen_v5 `LEVER_MID` − `LEVER_A0`: low knuckle lever +Y and about 31° down, middle −Y and about 32° down, curl lever up and about 43° from vertical toward −Y); if one is off, adjust that rod at its horn end: take that rod's horn-end socket off (unscrew its M2 × 8 stud screw from the front, −X: ball and socket come off the arm together), slacken its lock nut, turn **the socket** on the rod by half turns (0.2 mm each, M2 pitch 0.4: about 1.1° at a 10.5 knuckle horn, 1.75° at the 6.5 curl horn), lock the nut with the eye back at 90° to the other end's eye, refit. Turning the rod itself does not change its length: both ends are right-hand thread, so it screws into one socket as far as out of the other. The curl rod can only be set at its horn end (its E end is inside the finger). 0.2 mm is the finest step, so ±0.1 is the limit, not a tolerance to chase. Zero the rods **without** pre-loading the flexure.

![step12_done](docs/build/step12_done.png)

### Part sizes

| Part | Name | Size x × y × z (mm, model frame) | Tell apart |
|---|---|---|---|
| GRIP-0224 | lever-hand-square7 | 4.0 × 33.5 × 25.5 |  |
| GRIP-0236 | lever-hand-curl-hub | 8.5 × 29.6 × 30.6 |  |
| GRIP-0268 | phalanx-proximal-dowel | 16.0 × 18.0 × 56.4 |  |
| GRIP-0269 | phalanx-middle-dowel | 18.8 × 18.0 × 43.4 |  |
| GRIP-0270 | phalanx-distal-dowel | 16.0 × 18.0 × 32.4 |  |
| GRIP-0271 | link-dip-inner-dowel | 10.7 × 2.4 × 30.3 |  |
| GRIP-0272 | link-dorsal-curl-dowel | 8.6 × 2.4 × 51.2 |  |
| GRIP-0273 | crank-plate-curl-up1-dowel | 14.2 × 4.1 × 18.8 | two collars (E, B) toward −Y; +Y side |
| GRIP-0274 | crank-plate-curl-up2-dowel | 14.2 × 1.2 × 18.8 | thin plate, E collar only; −Y side |
| GRIP-0276 | crankshaft-knuckle-low-stud | 45.5 × 18.7 × 15.3 | foot disc, lowest bore |
| GRIP-0277 | crankshaft-knuckle-high-stud | 47.7 × 17.7 × 15.0 | the one with the Ø3.4 boss on its arm |
| GRIP-0278 | crankshaft-curl-stud | 43.3 × 14.5 × 14.4 | shortest arm, top bore |
| GRIP-0279 | frame-brick-flex-slot | 40.0 × 34.0 × 84.8 | no sway tower; slot at the back top |
| GRIP-0280 | fork-flexure-xsc | 40.1 × 24.0 × 25.7 | the leaves between block and foot; flange with 2 holes |

## Not checked

- **Leaf stiffness, strain and life in printed PLA.** Model values: E 3500, t 0.9 as drawn. A printed 2-perimeter leaf may come out 0.8–1.0, and the stiffness goes with t³. Creep under a held sway and fatigue over many cycles in PLA are not modelled. **NEEDS PRINT TEST.** Print the leaf thickness as measured into `flexsway.T_LEAF` and re-run.
- **Bridged first layers** of the 4 strips that do not touch the bed (20 mm spans): **NEEDS PRINT TEST**.
- **Lever feel** with 65.8 N·mm of spring torque at 20° against the 121 N·mm brake hold: computed, not felt. The brake hold is still v5d's estimate. **NEEDS PRINT TEST.**
- **Buckling at a hard push** (above): accepted by the user, not tested.
- **Foot fit** 0.1 per side and the mouth relief, **screw length** PT 2.5 × 8 (NEEDS CHECK against the 7.5 pilot), the **pilot wall** 0.5 at the slot mouth: **NEEDS PRINT TEST**.
- **The CAD models the sway as a rigid revolute** of the whole GRIP-0280 (foot included). Fork-to-frame contacts at swayed poses are checked on the split part with the FE pivot shift from the 2D model, with the leaves unloaded. Under load the fork also moves (Fz 14: 0.24 mm at the MCP centre; Fz 60: 1.03), and that is not in the scan.
- **verify_v5e's 16-pose exact interference leaves out GRIP-0280 against the frame, the flange screws and the levers / lever screws.** In the CAD, the foot and flange swing with the sway; at sway 19 the flange went 0.36 into the curl lever's hub. Those pairs are checked only by scan_v5e, on the split part: the rigid fork moves with the sway and FOOT stays in the frame.
- **Rods with the FE shift:** the scan hangs the whole finger on the shifted fork. The horn angles come from the unshifted model, so the rods follow the shifted lugs (≤ 0.233 mm) and the horns do not.
- **Reused v5d scan pairs:** pairs between bodies whose STLs are unchanged, and fork-chain vs frame-side pairs that v5d found ≥ 0.40 apart (more than the 0.233 shift), keep v5d's results (`plan.json`).
- **Side-wall free space** comes from a voxel probe (0.25 voxels, 0.5 clearance, play and shift margins) over v5d's pose grid, plus the mesh scan of the rigid part.
- **Interlayer strength** of PLA (~15 MPa assumed) is not measured. The stress model is a beam section per layer, which ignores stress concentration at the wall corners.
- The rest as in [v5d](../v5d_metal-hardware/README.md#not-checked): metal fits, the K1 boss, radial play, ball-joint listing data, the brake, GRIP-0277's tree support, PLA for the hand shafts.

## Assumptions (mine, not user decisions)

- Load cases Fz 60 N, Fx / Fy 5 N, Mz 100 N·mm (from the concept). The rod stiffness of 5000 N·mm/rad for the buckling case. Interlayer targets 1.5 / 5 MPa.
- Side walls instead of splitting the part (see the open decision above).
- The part goes in from above (from behind is not possible), and the levers go on after it (v5d had the levers before the fork).
- The restoring torque check uses 0.6 × brake hold. The concept used 0.5, and the kit's wider bed-most strip gives 0.54.
